import streamlit as st
from logic import handle, SOURCES_FOR

# ============================================================
# Page setup
# ============================================================
st.set_page_config(
    page_title="EaseDay - Grounded Email Replies",
    layout="centered",
)

# ============================================================
# Vintage-editorial styling
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,500;0,700;1,500;1,700&family=EB+Garamond:wght@400;500;700&family=JetBrains+Mono:wght@400;500&display=swap');


.stApp {
    font-family: 'EB Garamond', Georgia, serif;
    color: #2b1d12;
    background:
      radial-gradient(at 10% 0%, rgba(255, 224, 178, 0.45), transparent 50%),
      radial-gradient(at 90% 100%, rgba(122, 44, 31, 0.08), transparent 50%),
      #f6ead0;
}
.stMarkdown, .stMarkdown p, .stMarkdown li {
    font-family: 'EB Garamond', Georgia, serif;
    color: #2b1d12;
}


.material-icons,
.material-symbols-outlined,
.material-symbols-rounded,
[class*="material-symbols"],
[class*="material-icons"],
[data-baseweb*="icon"] {
    font-family: 'Material Symbols Outlined', 'Material Symbols Rounded',
                 'Material Icons' !important;
}


h1, h2, h3, h4, h5 {
    font-family: 'Playfair Display', serif !important;
    color: #2b1d12 !important;
    letter-spacing: -0.01em;
}
h1 { font-weight: 700; font-size: 3.2rem; margin-bottom: 0.2rem; }
h2, h3 { font-style: italic; font-weight: 500; }

.subtitle {
    font-family: 'EB Garamond', Georgia, serif;
    font-size: 1.08rem;
    color: #5a4030;
    margin: -0.4rem 0 1.8rem;
    line-height: 1.5;
}


[data-testid="stSidebar"] {
    background: rgba(255, 240, 207, 0.55);
    border-right: 1px solid rgba(122, 44, 31, 0.18);
}
[data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {
    font-style: italic;
    font-family: 'Playfair Display', serif !important;
}


.stButton > button {
    background: rgba(255, 240, 207, 0.7);
    color: #2b1d12;
    border: 1px solid rgba(122, 44, 31, 0.3);
    font-family: 'EB Garamond', Georgia, serif !important;
    font-size: 1rem;
    border-radius: 4px;
    transition: all 150ms ease;
}
.stButton > button:hover {
    background: rgba(122, 44, 31, 0.1);
    border-color: #7a2c1f;
    color: #2b1d12;
}


.stButton > button[kind="primary"],
.stButton > button[data-testid="baseButton-primary"] {
    background: #7a2c1f !important;
    border: none !important;
    font-family: 'Playfair Display', serif !important;
    font-style: italic;
    font-size: 1.2rem;
    padding: 0.7rem 1.5rem;
    letter-spacing: 0.02em;
}
.stButton > button[kind="primary"],
.stButton > button[kind="primary"] *,
.stButton > button[data-testid="baseButton-primary"],
.stButton > button[data-testid="baseButton-primary"] * {
    color: #f6ead0 !important;
}
.stButton > button[kind="primary"]:hover,
.stButton > button[data-testid="baseButton-primary"]:hover {
    background: #5e1f15 !important;
}


.stTextArea textarea {
    background: rgba(255, 250, 235, 0.6) !important;
    border: 1px solid rgba(122, 44, 31, 0.25) !important;
    color: #2b1d12 !important;
    font-family: 'EB Garamond', Georgia, serif !important;
    font-size: 1.05rem;
}


.streamlit-expanderHeader, [data-testid="stExpander"] summary {
    font-family: 'EB Garamond', Georgia, serif !important;
    color: #5a4030;
    font-style: italic;
}


hr {
    border: none;
    border-top: 1px solid rgba(122, 44, 31, 0.2);
    margin: 2rem 0;
}


.detected-pill {
    display: inline-block;
    border: 1px dashed #7a2c1f;
    color: #7a2c1f;
    padding: 0.5rem 1.1rem;
    border-radius: 999px;
    background: rgba(122, 44, 31, 0.05);
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.95rem;
    margin: 0.5rem 0 1rem;
}

.source-tag {
    display: inline-block;
    background: #2b1d12;
    color: #f6ead0;
    padding: 0.3rem 0.85rem;
    border-radius: 3px;
    margin-right: 0.4rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.85rem;
    letter-spacing: 0.03em;
}

.proof-line {
    color: #5a4030;
    font-style: italic;
    margin: 0.85rem 0 1.5rem;
    font-size: 1rem;
}

.honesty-card {
    background: rgba(78, 92, 41, 0.1);
    border-left: 3px solid #4e5c29;
    padding: 1rem 1.2rem;
    margin: 1.3rem 0;
    color: #2b1d12;
    font-family: 'EB Garamond', Georgia, serif;
    font-size: 1rem;
}

.skip-card {
    background: rgba(184, 134, 11, 0.12);
    border-left: 3px solid #b8860b;
    padding: 1rem 1.2rem;
    margin: 1.3rem 0;
    color: #5a4030;
    font-style: italic;
}

.footer {
    color: #7a5d3f;
    font-style: italic;
    font-size: 0.95rem;
    text-align: center;
    margin-top: 3rem;
    padding-top: 1.5rem;
    border-top: 1px solid rgba(122, 44, 31, 0.15);
}
            

[data-testid="collapsedControl"] {
    top: 0.5rem !important;
    left: 0.5rem !important;
}


[data-testid="stSidebar"][aria-expanded="true"] {
    min-width: 280px;
}


[data-testid="stMain"] > .block-container,
section.main > .block-container {
    margin-left: auto !important;
    margin-right: auto !important;
}


section[data-testid="stSidebar"][aria-expanded="false"] ~ section[data-testid="stMain"],
section[data-testid="stSidebar"][aria-expanded="false"] ~ section.main {
    margin-left: 0 !important;
}
</style>
""", unsafe_allow_html=True)




st.markdown("# EaseDay")
st.markdown(
    "<div class='subtitle'>Drafts email replies grounded in real facts from "
    "Linear, GitHub, and Sentry - powered by <strong>Coral's cross-source SQL</strong>. "
    "Refuses to hallucinate.</div>",
    unsafe_allow_html=True,
)


with st.sidebar:
    st.markdown("### Connected via Coral")
    st.markdown(
        "- **Linear** -  tickets, projects\n"
        "- **GitHub** - pull requests, releases\n"
        "- **Sentry** - production errors"
    )
    st.divider()
    st.markdown("### How it works")
    st.markdown(
        "1. **Classify** the email\n"
        "2. Run a **cross-source SQL join** via Coral\n"
        "3. **Draft** a reply using only the verified facts\n"
        "4. **Skip** anything the connected tools can't answer"
    )
    st.divider()
    st.markdown("### Honest by design")
    st.markdown(
        "<span style='color:#5a4030;font-size:0.98rem;line-height:1.5'>"
        "The agent never claims anything Coral didn't return. "
        "If the data doesn't answer the question, it says so.</span>",
        unsafe_allow_html=True,
    )
    st.divider()
    st.markdown(
        "<div style='font-style:italic;color:#7a5d3f;font-size:0.88rem'>"
        "Built for WeMakeDevs × Coral &middot; Coral + Gemini</div>",
        unsafe_allow_html=True,
    )


SAMPLES = {
    "Release ready?":   "Hi team! quick check, is the launch still on track for next week? I need to update the customers on our waitlist. Thanks!",
    "What's blocking?": "Hey, I'm prepping the all-hands for tomorrow. What's currently blocking the Launch project, anything I should flag?",
    "Crash fixed?":     "Hi, I reported the login crash a few days back, my users are still complaining. Is there a fix in progress and any ETA?",
    "Off-topic":        "Thanks for the quick turnaround on yesterday's call!",
}

st.markdown(
    "<div style='margin-top:0.5rem;color:#5a4030;font-style:italic;font-size:1.05rem'>"
    "Try a sample, or paste your own:</div>",
    unsafe_allow_html=True,
)

cols = st.columns(len(SAMPLES))
for i, (label, body) in enumerate(SAMPLES.items()):
    if cols[i].button(label, use_container_width=True, key=f"sample_{i}"):
        st.session_state["email_input"] = body

email = st.text_area(
    "Email",
    value=st.session_state.get("email_input", ""),
    height=150,
    placeholder="Paste an incoming professional email…",
    label_visibility="collapsed",
)


if st.button("✦  Draft grounded reply", type="primary", use_container_width=True):
    if not email.strip():
        st.markdown(
            "<div class='skip-card'>Paste an email or click a sample above first.</div>",
            unsafe_allow_html=True,
        )
    else:
        with st.spinner("Querying your tools via Coral…"):
            result = handle(email)

        st.markdown("<hr>", unsafe_allow_html=True)

        
        if result["label"] == "skip":
            st.markdown(
                f"<div class='skip-card'>{result['note']}<br><br>"
                f"<em>An honest agent: it tells you when no connected source "
                f"can verify an answer, instead of making one up.</em></div>",
                unsafe_allow_html=True,
            )

        
        elif result.get("draft") is None:
            heading = ("Drafting paused" if result.get("error_kind") == "drafting"
                       else "Could not reach Coral")
            st.markdown(
                f"<div class='skip-card'><strong>{heading}.</strong><br>"
                f"{result.get('note', 'Something went wrong.')}</div>",
                unsafe_allow_html=True,
            )
            if result.get("facts") is not None and result.get("sources"):
                tags_html = "".join(
                    f"<span class='source-tag'>{s}</span>" for s in result["sources"]
                )
                st.markdown(
                    f"<div style='margin-top:1rem'><strong>Coral did successfully query:</strong> "
                    f"&nbsp; {tags_html}</div>",
                    unsafe_allow_html=True,
                )
                with st.expander("See the verified facts Coral returned"):
                    st.json(result["facts"])

        else:
            
            st.markdown(
                f"<div class='detected-pill'>● Detected &nbsp; {result['label']}</div>",
                unsafe_allow_html=True,
            )

            
            tags_html = "".join(
                f"<span class='source-tag'>{s}</span>" for s in result["sources"]
            )
            st.markdown(
                f"<div style='margin-top:0.5rem'>"
                f"<strong>Coral joined live data from:</strong> &nbsp; {tags_html}</div>",
                unsafe_allow_html=True,
            )

            if len(result["sources"]) >= 2:
                st.markdown(
                    f"<div class='proof-line'>✦ This was a <strong>cross-source query</strong> "
                    f"across {len(result['sources'])} live tools - impossible without Coral.</div>",
                    unsafe_allow_html=True,
                )

            st.markdown("### Drafted reply")
            st.text_area(
                "Draft",
                value=result["draft"],
                height=260,
                label_visibility="collapsed",
            )

            
            d = result["draft"].lower()
            honesty_signals = [
                "cannot confirm", "can't confirm", "unable to confirm",
                "cannot provide", "can't provide", "unable to provide",
                "i don't have", "i do not have", "i cannot verify",
                "no estimated", "no eta", "no data", "not available",
                "cannot give", "can't give", "we cannot", "we can't",
            ]
            if any(sig in d for sig in honesty_signals):
                st.markdown(
                    "<div class='honesty-card'>"
                    "<strong>Honesty mode.</strong> The agent refused to claim "
                    "anything not verified by Coral's results. It said what it "
                    "could confirm - and what it couldn't - instead of making it up."
                    "</div>",
                    unsafe_allow_html=True,
                )

            with st.expander("See the verified facts Coral returned (proof of grounding)"):
                st.json(result["facts"])


st.markdown(
    "<div class='footer'>EaseDay &middot; Built for the Coral hackathon &middot; "
    "Grounded by Coral, written by Gemini</div>",
    unsafe_allow_html=True,
)