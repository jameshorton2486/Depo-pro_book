# legal_transcription_book

AI-assisted editorial system for writing *Mastering Legal Transcription*.

## Python Version
- Python 3.11+

## Core Workflow
1. Stage 1 (`draft`): Claude produces chapter draft prose.
2. Stage 2 (`verify`): ChatGPT verifies factual claims with web search enabled.
3. Stage 3 (`refine`): Gemini polishes editorial quality and formatting.
4. Cross-checks: consistency and legal-accuracy agents validate manuscript quality.
5. Memory: ChromaDB stores chapter embeddings for retrieval-grounded rewriting.

## PyCharm Setup
1. Open project folder: `C:\Users\james\PycharmProjects\book_architect`.
2. Configure interpreter:
   - `File > Settings > Project > Python Interpreter`
   - Select `.venv\Scripts\python.exe` (or create a new venv).
3. Install dependencies:
   - Open PyCharm terminal and run: `pip install -r requirements.txt`
4. Configure environment:
   - Copy `.env.example` to `.env`
   - Fill API keys (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`)
5. Mark project root as working directory for run configurations.

## CLI Commands
- `python app/main.py draft --chapter 01`
- `python app/main.py verify --chapter 01`
- `python app/main.py refine --chapter 01`
- `python app/main.py run --chapter 01`
- `python app/main.py audit`
- `python app/main.py export --chapter 01 --format markdown`
- `python app/main.py export --chapter 01 --format pdf`

## Chapter Workflow
1. Add or seed content in `book/chapters/01.md`.
2. Run full pipeline:
   - `python app/main.py run --chapter 01`
3. Review generated logs in `logs/`:
   - Agent logs (`*_draft_*.log`, etc.)
   - Structured event stream (`pipeline_events.jsonl`)
4. Run repository health audit:
   - `python app/main.py audit`
   - Review `repo_audit_report.md`
5. Export deliverables:
   - Markdown for AI/editing flows
   - PDF for layout handoff (Pandoc + XeLaTeX required)

## Export Notes
- Markdown export includes callout examples compatible with editorial conversion workflows:
  - `PRO TIP`
  - `JURISDICTION WATCH`
  - `COMMON PITFALL`
- PDF export uses Pandoc with `--from gfm` and `--pdf-engine=xelatex`.
- Outputs are suitable for import into Affinity Publisher and Adobe InDesign workflows.

## Structured Logging
- Pipeline and CLI actions append JSONL records to:
  - `logs/pipeline_events.jsonl`

## Prompt Governance
- All agent prompts are loaded dynamically from `prompts/`.
- Governance constraints are loaded from `governance/style_sheet.md` and `governance/banned_phrases.md`.

## Troubleshooting
- Missing SDK errors: install `requirements.txt` dependencies.
- API key errors: verify `.env` values.
- PDF export errors: install Pandoc and XeLaTeX, then rerun export.
