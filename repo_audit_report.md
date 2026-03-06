# Repository Audit Report

Generated: 2026-03-06T16:04:40
Root: `C:\Users\james\PycharmProjects\book_architect`

## Summary
- Total files scanned: 46
- Python files parsed: 23
- Empty files: 0
- Placeholder-only files: 0
- Python files with missing imports: 0
- Python parse errors: 0

## File Inventory (Line Counts)
| File | Lines | Empty | Placeholder-Only |
|---|---:|:---:|:---:|
| `.env` | 17 | no | no |
| `.env.example` | 15 | no | no |
| `README.md` | 69 | no | no |
| `agents/__init__.py` | 1 | no | no |
| `agents/common.py` | 30 | no | no |
| `agents/consistency_agent.py` | 64 | no | no |
| `agents/draft_agent.py` | 36 | no | no |
| `agents/legal_accuracy_agent.py` | 74 | no | no |
| `agents/provider_clients.py` | 90 | no | no |
| `agents/refine_agent.py` | 31 | no | no |
| `agents/verify_agent.py` | 27 | no | no |
| `app/__init__.py` | 1 | no | no |
| `app/config.py` | 60 | no | no |
| `app/main.py` | 186 | no | no |
| `app/module_loader.py` | 18 | no | no |
| `app/structured_logging.py` | 32 | no | no |
| `book/chapters/01.md` | 193 | no | no |
| `exports/markdown/chapter_01.md` | 204 | no | no |
| `governance/banned_phrases.md` | 9 | no | no |
| `governance/style_sheet.md` | 27 | no | no |
| `io/__init__.py` | 1 | no | no |
| `io/book_loader.py` | 34 | no | no |
| `io/exporter.py` | 61 | no | no |
| `logs/20260306_151647_consistency_report.log` | 5 | no | no |
| `logs/20260306_151647_legal_accuracy_chapter_01.log` | 6 | no | no |
| `logs/20260306_160351_draft_chapter_01.log` | 188 | no | no |
| `logs/20260306_160405_verify_chapter_01.log` | 28 | no | no |
| `logs/20260306_160421_consistency_report.log` | 13 | no | no |
| `logs/20260306_160421_legal_accuracy_chapter_01.log` | 7 | no | no |
| `logs/20260306_160421_refine_chapter_01.log` | 200 | no | no |
| `logs/pipeline_events.jsonl` | 30 | no | no |
| `logs/repo_audit_20260306_151647.json` | 26 | no | no |
| `memory/__init__.py` | 1 | no | no |
| `memory/embeddings.py` | 57 | no | no |
| `memory/vector_store.py` | 70 | no | no |
| `pipeline/__init__.py` | 1 | no | no |
| `pipeline/chapter_pipeline.py` | 109 | no | no |
| `prompts/consistency_prompt.md` | 27 | no | no |
| `prompts/draft_prompt.md` | 40 | no | no |
| `prompts/legal_accuracy_prompt.md` | 28 | no | no |
| `prompts/refine_prompt.md` | 38 | no | no |
| `prompts/verify_prompt.md` | 39 | no | no |
| `repo_audit_report.md` | 313 | no | no |
| `requirements.txt` | 7 | no | no |
| `tools/repo_audit.py` | 343 | no | no |
| `tools/test_api_keys.py` | 95 | no | no |

## Python AST Inventory

### `agents/__init__.py`
- Classes:
  - (none)
- Functions:
  - (none)
- Missing imports:
  - (none)

### `agents/common.py`
- Classes:
  - (none)
- Functions:
  - read_governance (line 18)
  - read_prompt (line 11)
  - write_log (line 25)
- Missing imports:
  - (none)

### `agents/consistency_agent.py`
- Classes:
  - ConsistencyAgent (line 19)
  - ConsistencyFinding (line 13)
- Functions:
  - ConsistencyAgent.__init__ (line 20)
  - ConsistencyAgent.run (line 33)
- Missing imports:
  - (none)

### `agents/draft_agent.py`
- Classes:
  - DraftAgent (line 10)
- Functions:
  - DraftAgent.__init__ (line 11)
  - DraftAgent.run (line 17)
- Missing imports:
  - (none)

### `agents/legal_accuracy_agent.py`
- Classes:
  - LegalAccuracyAgent (line 19)
  - LegalFinding (line 13)
- Functions:
  - LegalAccuracyAgent.__init__ (line 20)
  - LegalAccuracyAgent.run (line 27)
- Missing imports:
  - (none)

### `agents/provider_clients.py`
- Classes:
  - AnthropicClient (line 21)
  - GeminiClient (line 71)
  - Message (line 16)
  - OpenAIClient (line 45)
  - ProviderError (line 11)
- Functions:
  - AnthropicClient.__init__ (line 22)
  - AnthropicClient.complete (line 33)
  - GeminiClient.__init__ (line 72)
  - GeminiClient.complete (line 84)
  - OpenAIClient.__init__ (line 46)
  - OpenAIClient.complete (line 57)
- Missing imports:
  - (none)

### `agents/refine_agent.py`
- Classes:
  - RefineAgent (line 10)
- Functions:
  - RefineAgent.__init__ (line 11)
  - RefineAgent.run (line 15)
- Missing imports:
  - (none)

### `agents/verify_agent.py`
- Classes:
  - VerifyAgent (line 10)
- Functions:
  - VerifyAgent.__init__ (line 11)
  - VerifyAgent.run (line 15)
- Missing imports:
  - (none)

### `app/__init__.py`
- Classes:
  - (none)
- Functions:
  - (none)
- Missing imports:
  - (none)

### `app/config.py`
- Classes:
  - AppSettings (line 35)
  - ModelSettings (line 24)
  - ProviderSettings (line 17)
- Functions:
  - ensure_runtime_dirs (line 51)
- Missing imports:
  - (none)

### `app/main.py`
- Classes:
  - (none)
- Functions:
  - build_parser (line 124)
  - main (line 155)
  - run_audit (line 81)
  - run_consistency (line 104)
  - run_draft (line 28)
  - run_export (line 92)
  - run_full (line 66)
  - run_legal_accuracy (line 114)
  - run_refine (line 49)
  - run_verify (line 39)
- Missing imports:
  - (none)

### `app/module_loader.py`
- Classes:
  - (none)
- Functions:
  - load_module (line 11)
- Missing imports:
  - (none)

### `app/structured_logging.py`
- Classes:
  - (none)
- Functions:
  - log_event (line 16)
- Missing imports:
  - (none)

### `io/__init__.py`
- Classes:
  - (none)
- Functions:
  - (none)
- Missing imports:
  - (none)

### `io/book_loader.py`
- Classes:
  - (none)
- Functions:
  - chapter_path (line 11)
  - load_all_chapters (line 30)
  - read_chapter (line 16)
  - write_chapter (line 23)
- Missing imports:
  - (none)

### `io/exporter.py`
- Classes:
  - (none)
- Functions:
  - export_markdown (line 25)
  - export_pdf (line 36)
- Missing imports:
  - (none)

### `memory/__init__.py`
- Classes:
  - (none)
- Functions:
  - (none)
- Missing imports:
  - (none)

### `memory/embeddings.py`
- Classes:
  - Embedder (line 11)
- Functions:
  - Embedder.__init__ (line 12)
  - Embedder._hash_embed (line 51)
  - Embedder.embed (line 35)
- Missing imports:
  - (none)

### `memory/vector_store.py`
- Classes:
  - ManuscriptVectorStore (line 21)
  - RetrievedContext (line 15)
- Functions:
  - ManuscriptVectorStore.__init__ (line 22)
  - ManuscriptVectorStore.embed_all_chapters_on_first_load (line 27)
  - ManuscriptVectorStore.retrieve_relevant_sections (line 51)
  - ManuscriptVectorStore.update_chapter (line 48)
  - ManuscriptVectorStore.upsert_chapters (line 37)
- Missing imports:
  - (none)

### `pipeline/__init__.py`
- Classes:
  - (none)
- Functions:
  - (none)
- Missing imports:
  - (none)

### `pipeline/chapter_pipeline.py`
- Classes:
  - ChapterPipeline (line 53)
  - PipelineResult (line 19)
- Functions:
  - ChapterPipeline.__init__ (line 54)
  - ChapterPipeline.run (line 62)
  - _chapter_path (line 28)
  - _extract_refined_text (line 46)
  - _read_chapter (line 32)
  - _write_chapter (line 39)
- Missing imports:
  - (none)

### `tools/repo_audit.py`
- Classes:
  - FileEntry (line 83)
  - PythonAnalysis (line 74)
  - analyze_python_file.DefinitionVisitor (line 194)
- Functions:
  - analyze_python_file (line 177)
  - analyze_python_file.DefinitionVisitor.__init__ (line 195)
  - analyze_python_file.DefinitionVisitor.visit_AsyncFunctionDef (line 212)
  - analyze_python_file.DefinitionVisitor.visit_ClassDef (line 198)
  - analyze_python_file.DefinitionVisitor.visit_FunctionDef (line 205)
  - analyze_python_files (line 243)
  - collect_file_entries (line 126)
  - count_lines (line 109)
  - declared_requirement_modules (line 45)
  - is_import_resolved (line 144)
  - is_placeholder_only (line 116)
  - iter_project_files (line 90)
  - main (line 337)
  - read_text_safely (line 101)
  - render_report (line 251)
  - resolve_relative_import (line 160)
  - run_audit (line 329)
- Missing imports:
  - (none)

### `tools/test_api_keys.py`
- Classes:
  - (none)
- Functions:
  - main (line 69)
  - test_anthropic (line 16)
  - test_gemini (line 51)
  - test_openai (line 34)
- Missing imports:
  - (none)

## Findings
- No critical repository health issues detected.
