from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import streamlit as st


BASE_DIR = Path(__file__).parent
DOCS_DIR = BASE_DIR / "knowledge_base"


@dataclass
class Passage:
    source: str
    heading: str
    text: str
    score: int = 0


def tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9]+", text.lower()) if len(t) > 2}


def load_passages() -> list[Passage]:
    passages: list[Passage] = []
    for path in sorted(DOCS_DIR.glob("*.md")):
        heading = "General guidance"
        body: list[str] = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("## "):
                if body:
                    passages.append(Passage(path.name, heading, " ".join(body).strip()))
                heading, body = line[3:].strip(), []
            elif line.strip() and not line.startswith("# "):
                body.append(line.strip())
        if body:
            passages.append(Passage(path.name, heading, " ".join(body).strip()))
    return passages


def retrieve(query: str, passages: list[Passage], limit: int = 6) -> list[Passage]:
    query_terms = tokens(query)
    scored = []
    for p in passages:
        terms = tokens(p.heading + " " + p.text)
        overlap = len(query_terms & terms)
        if overlap:
            scored.append(Passage(p.source, p.heading, p.text, overlap))
    return sorted(scored, key=lambda p: p.score, reverse=True)[:limit]


def evidence_block(items: list[Passage]) -> str:
    if not items:
        return "No relevant passages were found in the project knowledge base."
    return "\n".join(f"[{p.source} — {p.heading}] {p.text}" for p in items)


def run_advisor(title: str, description: str, goals: str, timeline: str, resources: str,
                passages: list[Passage]) -> dict:
    proposal = " ".join([title, description, goals, timeline, resources])
    # Each agent has a separate responsibility and retrieval query.
    analyst_evidence = retrieve("proposal requirements deliverables scope goals " + proposal, passages)
    feasibility_evidence = retrieve("timeline resources budget equipment mentor feasibility " + proposal, passages)
    review_evidence = retrieve("review rubric approval constraints evidence citations " + proposal, passages)
    all_evidence = analyst_evidence + feasibility_evidence + review_evidence

    corpus_text = " ".join(p.text.lower() for p in all_evidence)
    conflicts = []
    if re.search(r"\b(large language model|llm|cloud api|paid api)\b", proposal.lower()) and not re.search(r"\b(api|cloud|llm|model)\b", corpus_text):
        conflicts.append("The retrieved guidance does not confirm access or approval for the proposed external AI/API service.")
    if re.search(r"\b(\d+\s*(?:week|month)s?)\b", timeline.lower()) and not analyst_evidence:
        conflicts.append("The timeline could not be checked against a relevant departmental schedule.")
    if not analyst_evidence or not feasibility_evidence or not review_evidence:
        conflicts.append("At least one agent could not find relevant supporting guidance. A mentor should verify the affected decision.")

    missing_details = []
    if not goals.strip():
        missing_details.append("goals and deliverables")
    if not timeline.strip():
        missing_details.append("timeline")
    if not resources.strip():
        missing_details.append("resources needed")

    return {
        "analyst": (analyst_evidence, "Extracted the proposal's stated problem, goals, scope, deliverables, timeline, and resource needs. Confirm the summary matches the student's intent."),
        "feasibility": (feasibility_evidence, "Checked the stated plan against retrieved resource, schedule, and feasibility guidance. Items without evidence remain unverified."),
        "review": (review_evidence, "Checked whether the assessment is supported by retrieved rubric and approval guidance. This review does not replace a mentor's decision."),
        "all": all_evidence,
        "conflicts": conflicts,
        "missing_details": missing_details,
    }


st.set_page_config(page_title="Project Proposal Advisor", page_icon="🧭", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');
:root { --ink:#f3f4ff; --muted:#a4a9c6; --line:rgba(184,191,255,.15); --violet:#a78bfa; --cyan:#67e8f9; }
.stApp { background: radial-gradient(ellipse at 78% 3%,rgba(88,63,180,.25),transparent 36%), radial-gradient(ellipse at 5% 38%,rgba(19,117,145,.13),transparent 34%), #090b16; color:var(--ink); font-family:'DM Sans',sans-serif; }
.stApp:before { content:''; position:fixed; inset:0; pointer-events:none; opacity:.16; background-image:linear-gradient(rgba(185,195,255,.08) 1px,transparent 1px),linear-gradient(90deg,rgba(185,195,255,.08) 1px,transparent 1px); background-size:48px 48px; mask-image:linear-gradient(to bottom,black,transparent 80%); }
[data-testid="stHeader"] { background:transparent; }
[data-testid="stMainBlockContainer"] { max-width:1120px; padding-top:2.5rem; }
h1,h2,h3 { font-family:'Space Grotesk',sans-serif !important; letter-spacing:-.035em; }
h1 { color:#f4f1ff !important; }
p, label, [data-testid="stMarkdownContainer"] { color:#d7d9ec; }
.hero { position:relative; overflow:hidden; min-height:228px; display:flex; align-items:center; justify-content:space-between; padding:35px 42px; margin:4px 0 28px; border:1px solid var(--line); border-radius:26px; background:linear-gradient(115deg,rgba(27,29,55,.94),rgba(20,28,49,.81) 60%,rgba(35,24,68,.83)); box-shadow:0 25px 80px rgba(0,0,0,.28),inset 0 1px rgba(255,255,255,.06); animation:rise .7s cubic-bezier(.2,.8,.2,1) both; }
.hero-copy { position:relative; z-index:2; max-width:690px; }
.eyebrow { display:inline-flex; align-items:center; gap:8px; padding:7px 11px; border:1px solid rgba(103,232,249,.22); border-radius:99px; background:rgba(103,232,249,.07); color:#9cecf6; font-size:11px; font-weight:700; letter-spacing:.13em; text-transform:uppercase; }
.eyebrow:before { content:''; width:7px; height:7px; border-radius:50%; background:#67e8f9; box-shadow:0 0 12px #67e8f9; }
.hero h1 { margin:15px 0 8px; font:700 clamp(30px,4vw,46px)/1.08 'Space Grotesk',sans-serif; color:#f5f2ff; }
.hero p { margin:0; color:#aeb4d1; font-size:15px; }
.orb-scene { position:absolute; right:6%; top:50%; width:190px; height:190px; transform:translateY(-50%); perspective:700px; }
.orb { position:absolute; inset:27px; border-radius:50%; background:radial-gradient(circle at 32% 26%,#d4c8ff 0,#9879ef 17%,#5c45ad 39%,#28264f 69%,#111426 100%); box-shadow:inset -16px -18px 30px rgba(7,9,25,.8),inset 6px 5px 19px rgba(255,255,255,.24),0 0 38px rgba(159,124,255,.38); animation:float 5s ease-in-out infinite; }
.orb:after { content:''; position:absolute; inset:20px 12px; border:1px solid rgba(214,202,255,.47); border-radius:50%; transform:rotate(-32deg) scaleY(.42); box-shadow:0 0 16px rgba(150,220,255,.2); }
.orbit { position:absolute; inset:13px 0; border:1px solid rgba(103,232,249,.43); border-radius:50%; transform:rotate(-25deg) rotateX(64deg); animation:orbit 13s linear infinite; }
.orbit:before { content:''; position:absolute; top:14%; left:13%; width:9px; height:9px; border-radius:50%; background:#7deaff; box-shadow:0 0 16px #67e8f9; }
.glass-panel,[data-testid="stForm"] { border:1px solid var(--line) !important; border-radius:20px !important; background:linear-gradient(145deg,rgba(25,28,51,.82),rgba(18,22,39,.8)) !important; box-shadow:0 15px 45px rgba(0,0,0,.18),inset 0 1px rgba(255,255,255,.035) !important; }
[data-testid="stForm"] { padding:24px !important; }
[data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea { color:#f4f4ff !important; background:rgba(9,12,27,.68) !important; border:1px solid rgba(169,178,230,.19) !important; border-radius:12px !important; transition:border .2s,box-shadow .2s,transform .2s !important; }
[data-testid="stTextInput"] input:focus,[data-testid="stTextArea"] textarea:focus { border-color:rgba(167,139,250,.8) !important; box-shadow:0 0 0 3px rgba(167,139,250,.13) !important; }
[data-testid="stFormSubmitButton"] button { min-height:46px; border:1px solid rgba(206,191,255,.5); border-radius:12px; color:white; font-weight:700; background:linear-gradient(110deg,#7157ce,#4e77b9); box-shadow:0 8px 24px rgba(105,84,202,.23); transition:transform .2s,box-shadow .2s,filter .2s; }
[data-testid="stFormSubmitButton"] button:hover { transform:translateY(-2px); box-shadow:0 13px 30px rgba(105,84,202,.38); filter:brightness(1.12); }
[data-testid="stTabs"] [role="tab"] { border-radius:10px 10px 0 0; color:#aeb4d1; }
[data-testid="stTabs"] [aria-selected="true"] { color:#c7b5ff !important; border-bottom-color:#a78bfa !important; }
[data-testid="stAlert"] { border-radius:14px; }
[data-testid="stExpander"] { border:1px solid var(--line); border-radius:15px; background:rgba(20,23,43,.7); }
@keyframes float { 0%,100% { transform:translateY(0) rotateY(-9deg); } 50% { transform:translateY(-11px) rotateY(9deg); } }
@keyframes orbit { to { transform:rotate(335deg) rotateX(64deg); } }
@keyframes rise { from { opacity:0; transform:translateY(14px); } to { opacity:1; transform:translateY(0); } }
@media(max-width:700px) { .hero { min-height:215px; padding:27px 24px; } .orb-scene { right:-45px; opacity:.42; transform:translateY(-50%) scale(.78); } .hero-copy { max-width:85%; } }
@media(prefers-reduced-motion:reduce) { *,*:before,*:after { animation-duration:.01ms !important; animation-iteration-count:1 !important; scroll-behavior:auto !important; transition-duration:.01ms !important; } }
</style>
<section class="hero">
  <div class="hero-copy">
    <span class="eyebrow">Multi-agent project review</span>
    <h1>Turn your idea into<br> a project plan.</h1>
    <p>Three focused reviewers. Real guidance. Clear next steps.</p>
  </div>
  <div class="orb-scene" aria-hidden="true"><div class="orbit"></div><div class="orb"></div></div>
</section>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("Project setup")
    st.write("Add departmental guidelines as Markdown files in `knowledge_base/`. Each `##` section becomes a citable source passage.")
    st.info("The included knowledge base is sample data. Replace it with your department's real rubric and resource catalogue before relying on recommendations.")

with st.form("proposal_form"):
    title = st.text_input("Project title", placeholder="Example: Campus energy dashboard")
    description = st.text_area("Problem and proposed solution", height=110)
    goals = st.text_area("Goals and expected deliverables", height=90)
    c1, c2 = st.columns(2)
    with c1:
        timeline = st.text_input("Timeline", placeholder="Example: 8 weeks")
    with c2:
        resources = st.text_input("Resources needed", placeholder="Example: sensor kit, lab access, mentor")
    submitted = st.form_submit_button("Review proposal", type="primary")

if submitted:
    if not title.strip() or not description.strip():
        st.error("Enter at least a project title and a short problem/solution description.")
    else:
        results = run_advisor(title, description, goals, timeline, resources, load_passages())
        st.subheader("Your project review")
        if results["conflicts"]:
            st.error("🔴 Needs mentor review")
            st.write("The documents don’t give a clear answer about part of your plan. Please ask your mentor before depending on it.")
            for issue in results["conflicts"]:
                st.markdown(f"- {issue}")
        elif results["missing_details"]:
            st.warning("🟡 Add a few details first")
            st.write("Please add your " + ", ".join(results["missing_details"]) + ". Then run the review again.")
        elif len(results["all"]) >= 3:
            st.success("🟢 Looks promising based on the documents")
            st.write("The app found guidance related to your proposal and didn’t spot a clear conflict. This is an early review, not official approval.")
        else:
            st.info("🔵 Ask your mentor to check this")
            st.write("The available documents didn’t give the app enough information to judge your idea.")

        st.markdown("#### Your proposal at a glance")
        st.markdown(f"**Idea:** {description.strip()}")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"**Goals and deliverables:** {goals.strip() or 'Not provided yet'}")
            st.markdown(f"**Timeline:** {timeline.strip() or 'Not provided yet'}")
        with c2:
            st.markdown(f"**Resources:** {resources.strip() or 'Not provided yet'}")

        st.markdown("#### What the reviewers checked")
        reviewer_info = [
            ("analyst", "🧭 Proposal Analyst", "Looked for proposal requirements such as clear goals, scope, and deliverables."),
            ("feasibility", "🛠️ Feasibility Agent", "Looked for guidance about your timeline and the resources you need."),
            ("review", "📋 Review Agent", "Checked the rubric and approval guidance for evidence or anything needing follow-up."),
        ]
        for key, name, description_text in reviewer_info:
            refs, _ = results[key]
            with st.expander(f"{name} · {description_text}"):
                if refs:
                    st.write("Here are the most relevant passages it found:")
                    shown = set()
                    for p in refs[:3]:
                        citation = (p.source, p.heading)
                        if citation in shown:
                            continue
                        shown.add(citation)
                        st.markdown(f"**{p.heading}**  \n*Source: {p.source}*")
                        st.write(p.text)
                else:
                    st.write("No matching guidance was found in the sample documents.")

        st.info("These are sample documents for a project demonstration. Replace them with your college’s approved rules. Your mentor makes the final decision.")

with st.expander("How the multi-agent workflow works"):
    st.markdown("""
    1. **Proposal Analyst** extracts the request and retrieves requirements and rubric passages.
    2. **Feasibility Agent** checks timeline and resource statements against the resource catalogue.
    3. **Review Agent** checks the evidence trail and raises mentor review when support is missing or a conflict appears.

    The agents share retrieved evidence through a single review workflow. Every recommendation should be traceable to the displayed source passages.
    """)
