# Agentic Final Project: Student Project Proposal Advisor

A small multi-agent RAG project for reviewing student project proposals against departmental guidance. It demonstrates distinct agent roles, retrieval with source citations, and escalation to a human mentor when evidence is missing or constraints are uncertain.

## Run locally

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Use the app

Enter a proposal title, problem/solution, goals and deliverables, timeline, and resources. The review starts with a plain-language verdict and proposal summary. Expand each reviewer to see the relevant passages and their source documents. Missing guidance or unconfirmed resources can trigger a mentor-review notice.

## Add your own documents

Replace the sample Markdown files in `knowledge_base/` with approved departmental guidance. Keep each independently citable rule under a `## Heading`. The app retrieves sections by keyword overlap and cites the filename and heading. The included documents are fictional demo content and are not institutional policy.

## Agent roles

- **Proposal Analyst:** identifies proposal requirements and retrieves relevant rubric guidance.
- **Feasibility Agent:** checks timeline and resource statements against the catalogue.
- **Review Agent:** checks evidence coverage and highlights missing support or conflicts.

Agent outputs and evidence are passed into a shared assessment step. The prototype uses transparent keyword retrieval and deterministic rules, with no external model or API key. A mentor makes the final approval decision.

## Demo cases

1. **Likely supported:** a small web app using standard lab computers and a semester timeline.
2. **Needs mentor review:** a proposal that depends on paid cloud APIs, unconfirmed equipment, or personal data.
3. **Evidence gap:** ask about a specialized resource absent from the sample catalogue; the app should avoid claiming it is available.

## Deploy

Deploy as a hosted Streamlit app by connecting this repository and setting `app.py` as the entry point, or run it in Docker in your target environment. Do not commit credentials. Replace sample guidance with approved documents before deployment for real use.
