import subprocess
import json

import os
from dotenv import load_dotenv

load_dotenv()
import google.generativeai as genai

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL = genai.GenerativeModel("gemini-2.5-flash")

def coral_query(sql):
    out = subprocess.run(
        ["coral", "sql", sql, "--format", "json"],
        capture_output=True,
        text=True
    )

    if out.returncode != 0:
        raise RuntimeError(out.stderr)

    return json.loads(out.stdout)

def get_project_status():
    return coral_query("""
        SELECT title, state_name, priority
        FROM linear.issues
        WHERE project_name='Launch'
        AND state_name!='Done'
    """)

def get_recent_errors():
    return coral_query("""
        SELECT title, count, last_seen
        FROM sentry.issues
        ORDER BY count DESC
        LIMIT 5
    """)



def summarize_project():
    facts = get_project_status()

    prompt = f"""
    Summarize the current Launch project status.

    Tasks:
    {facts}

    Keep it short and professional.
    """

    return MODEL.generate_content(prompt).text

def classify(email):
    prompt = f"""
You classify emails.

Return ONLY one of:

project_status
account_issue
skip

Examples:

'Is the launch on track?'
-> project_status

'My account keeps crashing'
-> account_issue

'Thanks for your help'
-> skip

Email:
{email}
"""

    return MODEL.generate_content(prompt).text.strip()


def draft(email, facts):
    prompt = f"""
Write a concise professional email reply.

Customer email:
{email}

Verified facts:
{facts}

Use only the verified facts.
Do not invent information.
"""

    return MODEL.generate_content(prompt).text

def handle(email):
    label = classify(email)

    if label == "project_status":
        facts = get_project_status()

    elif label == "account_issue":
        facts = get_recent_errors()

    else:
        return {
            "label": "skip",
            "draft": None
        }

    return {
        "label": label,
        "facts": facts,
        "draft": draft(email, facts)
    }