import subprocess
import json
import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = genai.GenerativeModel("gemini-2.5-flash")



GITHUB_OWNER = os.getenv("GITHUB_OWNER", "")
GITHUB_REPO  = os.getenv("GITHUB_REPO", "")

USE_CACHE  = os.getenv("USE_CACHE", "false").lower() == "true"
CACHE_PATH = "cache/facts.json"



QUERIES = {
    "release_readiness": f"""
        SELECT
            li.identifier,
            li.title AS ticket,
            li.state_name,
            li.priority,
            li.assignee_name,
            (SELECT COUNT(*) FROM github.pulls
              WHERE owner = '{GITHUB_OWNER}' AND repo = '{GITHUB_REPO}'
                AND state = 'open')                                AS open_prs_in_repo,
            (SELECT COUNT(*) FROM github.pulls
              WHERE owner = '{GITHUB_OWNER}' AND repo = '{GITHUB_REPO}'
                AND merged_at >= NOW() - INTERVAL '7 days')        AS prs_merged_this_week,
            (SELECT COUNT(*) FROM sentry.issues
              WHERE last_seen >= NOW() - INTERVAL '7 days')        AS recent_errors_7d
        FROM linear.issues li
        WHERE li.project_name = 'Launch' AND li.state_name != 'Done'
        ORDER BY li.priority, li.state_name
    """,

    
    "blockers": f"""
        SELECT
            li.identifier,
            li.title AS ticket,
            li.state_name,
            li.priority,
            li.assignee_name,
            (SELECT COUNT(*) FROM github.pulls
              WHERE owner = '{GITHUB_OWNER}' AND repo = '{GITHUB_REPO}'
                AND state = 'open')                                AS open_prs_in_repo,
            (SELECT COUNT(*) FROM github.pulls
              WHERE owner = '{GITHUB_OWNER}' AND repo = '{GITHUB_REPO}'
                AND state = 'open'
                AND created_at <= NOW() - INTERVAL '3 days')       AS stale_prs
        FROM linear.issues li
        WHERE li.project_name = 'Launch' AND li.state_name = 'In Progress'
        ORDER BY li.priority
    """,

    
    "bug_status": """
        SELECT
            s.short_id,
            s.title       AS error,
            s.count,
            s.user_count,
            s.last_seen,
            s.level,
            s.status,
            (SELECT COUNT(*) FROM linear.issues
              WHERE project_name = 'Launch' AND state_name = 'In Progress') AS tickets_in_progress,
            (SELECT COUNT(*) FROM linear.issues
              WHERE project_name = 'Launch' AND state_name != 'Done')       AS tickets_remaining
        FROM sentry.issues s
        WHERE s.last_seen >= NOW() - INTERVAL '14 days'
        ORDER BY s.count DESC
        LIMIT 10
    """,

    
    "project_status": """
        SELECT identifier, title, state_name, priority, assignee_name
        FROM linear.issues
        WHERE project_name = 'Launch'
        ORDER BY priority, state_name
    """,

    "account_issue": """
        SELECT title, count, last_seen, level, short_id
        FROM sentry.issues
        ORDER BY count DESC
        LIMIT 5
    """,
}

SOURCES_FOR = {
    "release_readiness": ["Linear", "GitHub", "Sentry"],
    "blockers":          ["Linear", "GitHub"],
    "bug_status":        ["Sentry", "Linear"],
    "project_status":    ["Linear"],
    "account_issue":     ["Sentry"],
}

VALID_LABELS = list(QUERIES.keys()) + ["skip"]


def coral_query(sql):
    out = subprocess.run(
        ["coral", "sql", sql, "--format", "json"],
        capture_output=True,
        text=True,
    )
    if out.returncode != 0:
        raise RuntimeError(f"Coral error: {out.stderr.strip()}")
    return json.loads(out.stdout) if out.stdout.strip() else []


def get_facts(label):
    if USE_CACHE:
        print(f"[CACHE]  {label}")
        with open(CACHE_PATH) as f:
            return json.load(f).get(label, [])
    print(f"[LIVE CORAL]  {label}")
    return coral_query(QUERIES[label])


def classify(email):
    prompt = f"""You route incoming professional emails to the right data lookup.
Choose ONE label whose query would best answer the email.

LABELS (prefer multi-source when applicable):
- release_readiness : "Are we ready to ship/launch?" / "Is X on track for date Y?"
                      Uses Linear tickets + GitHub PR counts + Sentry error counts.
- blockers          : "What's blocking us?" / "What's stuck?"
                      Uses in-progress Linear tickets + open/stale GitHub PRs.
- bug_status        : "Are you fixing this crash?" / "ETA on this bug?"
                      Uses Sentry errors + Linear ticket context.
- project_status    : Generic "how's the project going?" — Linear only.
- account_issue     : Customer reports a generic crash/error — Sentry only.
- skip              : Anything else (greetings, thanks, marketing, off-topic).

Prefer multi-source over single-source when either could apply.
Reply with ONLY the label, lowercase, no other text.

Email:
\"\"\"{email}\"\"\"
"""
    raw = MODEL.generate_content(prompt).text.strip().lower()
    for label in VALID_LABELS:
        if label in raw:
            return label
    return "skip"


def draft(email, facts, sources):
    prompt = f"""You are drafting a professional email reply on behalf of a busy person.

STRICT RULES:
1. Use ONLY the verified facts below. NEVER invent dates, names, statuses,
   numbers, or commitments.
2. If the facts do not fully answer the question, plainly say what you can
   confirm and what you cannot.
3. Keep the tone warm but concise. No emojis. No filler. No subject line.
4. Weave facts into natural sentences — do not list raw data.
5. Do not mention "Coral", "the database", or "the query" — just the answer.

Incoming email:
\"\"\"{email}\"\"\"

Verified facts pulled live from {", ".join(sources)}:
{json.dumps(facts, indent=2, default=str)}

Write only the reply body."""
    return MODEL.generate_content(prompt).text.strip()

def _friendly_error(e):
    """Turn raw exceptions into messages safe to show in the UI."""
    msg = str(e).lower()
    if any(k in msg for k in ["quota", "rate limit", "resource exhausted", "429", "exceeded"]):
        return ("The drafting service has reached today's free-tier quota. "
                "Please try again in a few minutes — the limit resets quickly.")
    if "api key" in msg or "authentication" in msg or "unauthorized" in msg:
        return "The drafting service is not authenticated. Please check the API key."
    if "deadline" in msg or "timeout" in msg or "connection" in msg:
        return "The drafting service timed out. Please try again."
    return "The drafting service is temporarily unavailable. Please try again shortly."


def handle(email):
    
    try:
        label = classify(email)
    except Exception as e:
        return {
            "label": None, "sources": [], "facts": None, "draft": None,
            "error_kind": "drafting",
            "note": _friendly_error(e),
        }

    if label == "skip":
        return {
            "label": "skip", "sources": [], "facts": None, "draft": None,
            "note": "No connected source can answer this email — it needs a manual reply.",
        }

    
    try:
        facts = get_facts(label)
    except Exception as e:
        return {
            "label": label, "sources": SOURCES_FOR[label], "facts": None, "draft": None,
            "error_kind": "coral",
            "note": f"Couldn't reach Coral right now: {e}",
        }

    
    try:
        reply = draft(email, facts, SOURCES_FOR[label])
    except Exception as e:
        return {
            "label": label, "sources": SOURCES_FOR[label],
            "facts": facts, "draft": None,
            "error_kind": "drafting",
            "note": _friendly_error(e),
        }

    return {
        "label": label, "sources": SOURCES_FOR[label],
        "facts": facts, "draft": reply,
    }