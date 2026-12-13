# GenderLens-NLP - Persistent Agent Instructions

Project Directory: C:\Users\HP\AppData\Local\Temp\GenderLens-NLP
Python Executable: C:\Program Files\MySQL\MySQL Shell 8.0\lib\Python3.13\Lib\venv\scripts\nt\python.exe
Git Repo: Initialized, clean, on main branch

---

## Core Rules (MUST FOLLOW)

1. Work ONLY in project directory: C:\Users\HP\AppData\Local\Temp\GenderLens-NLP
2. Never overwrite existing files without checking first
3. Never fabricate metrics, citations, or experimental results
4. Never claim synthetic data is real Discord data
5. Never hardcode Discord tokens - use .env
6. Never implement auto-moderation (ban/kick/delete) - bot is research tool only
7. Use modular, maintainable Python code with type hints
8. Use Windows-compatible paths (Pathlib)
9. Check GPU/RAM before selecting training configs (RTX 3050 4GB)
10. Save models and experiment results to models/ and reports/
11. Add automated tests for new functionality
12. Verify every generated file by running it
13. Fix errors before declaring milestone complete
14. Preserve completed work and maintain progress log

---

## Quick Start Commands

### Resume Development
cd C:\Users\HP\AppData\Local\Temp\GenderLens-NLP
& "C:\Program Files\MySQL\MySQL Shell 8.0\lib\Python3.13\Lib\venv\scripts\nt\python.exe" -m pip install -r requirements.txt

### Verify Imports (No Deps Required)
& "C:\Program Files\MySQL\MySQL Shell 8.0\lib\Python3.13\Lib\venv\scripts\nt\python.exe" -c "
from config.labels import BiasLabel, ALL_LABELS, LABEL_DEFINITIONS
from src.preprocessing.clean_text import TextCleaner, CleanedText
from src.preprocessing.discord_text import DiscordTextProcessor, DiscordMessage
print('Core modules OK')
"

### Run Dataset Audit (After Deps + Data)
& "C:\Program Files\MySQL\MySQL Shell 8.0\lib\Python3.13\Lib\venv\scripts\nt\python.exe" scripts/audit_dataset.py

### Run Tests
& "C:\Program Files\MySQL\MySQL Shell 8.0\lib\Python3.13\Lib\venv\scripts\nt\python.exe" -m pytest tests/ -v

---

## Milestone Execution Order

1. Milestone 1 - DONE (Project Audit & Foundation)
2. Milestone 2 - Data Engineering (dataset audit, EDA, splitting)
3. Milestone 3 - Baseline NLP (TF-IDF + LR/SVM/NB)
4. Milestone 4 - Advanced NLP (DistilBERT fine-tuning)
5. Milestone 5 - Context & Explainability
6. Milestone 6 - Fairness & Robustness
7. Milestone 7 - Discord Bot Integration
8. Milestone 8 - Final Validation & Reports

See NEXT_STEPS.md for detailed commands per milestone.

---

## Key Files to Know

### Configuration
- config/settings.py - Pydantic settings, env vars, paths
- config/labels.py - 6 bias labels with definitions
- .env.example - Environment variable template

### Data Pipeline
- src/datasets/loader.py - DataLoader, validation, provenance
- src/datasets/validator.py - Quality reports (NEEDS RECREATION)
- src/datasets/deduplication.py - Exact/near duplicate detection
- src/datasets/splitting.py - Leakage-resistant splits
- scripts/audit_dataset.py - Dataset discovery & validation

### Preprocessing
- src/preprocessing/clean_text.py - TextCleaner (Discord-aware)
- src/preprocessing/discord_text.py - Markdown, component extraction

### Models
- src/models/baseline.py - TF-IDF + LR/SVM/NB with CV
- src/models/transformer.py - NOT YET CREATED (DistilBERT)

### Discord Bot
- src/discord_bot/ - STUBS ONLY (need implementation)

### Reports
- PROJECT_STATUS.md - Current state
- NEXT_STEPS.md - Exact next commands
- DECISIONS.md - Technical/research rationale
- ERROR_LOG.md - Blockers & limitations
- MILESTONE_1_SUMMARY.md - Completed work summary

---

## Research Integrity Reminders

- Synthetic data provenance: Always use DataSourceInfo with is_synthetic=True
- Label definitions: Use config.labels.BiasLabel enum and LABEL_DEFINITIONS
- Leakage prevention: Use split_by_conversation or split_by_template from src.datasets.splitting
- Metrics: Report macro-F1, per-class metrics, confusion matrices
- Explainability: Dont claim causal reasoning from feature attribution
- Fairness: Test counterfactuals, slang, sarcasm, abbreviations
- Discord bot: Decision-support only, no auto-moderation, privacy-first

---

## Hardware Profile

- GPU: NVIDIA GeForce RTX 3050 (4 GB VRAM)
- CUDA: 13.3 (driver 610.91)
- Python: 3.13.12 (MySQL Shell venv)
- Recommended Model: DistilBERT-base-uncased (66M params)
- Batch Size: 8-16 with fp16, gradient accumulation

---

## Common Issues & Fixes

Issue: pip install fails (WinError 10013) | Fix: Network blocked - try different network or offline install
Issue: ModuleNotFoundError: pandas/numpy/sklearn | Fix: Run pip install -r requirements.txt
Issue: ModuleNotFoundError: pydantic | Fix: Run pip install pydantic pydantic-settings
Issue: ImportError: src.datasets.validator | Fix: Recreate validator.py from MILESTONE_1_SUMMARY.md
Issue: Git shows changes | Fix: Check with git status before committing

---

## File Write Pattern (Use apply_patch)

When creating/updating files, use the apply_patch tool.

---

## Verification Before Handoff

Before declaring any task complete:
1. Run the code: python path/to/script.py
2. Check imports work: python -c "from module import Class"
3. Verify output files exist and have content
4. Update PROJECT_STATUS.md if milestone advanced
5. Update ERROR_LOG.md if new blockers found

---

## Contact / Context

This is an academic UROP research project: GenderLens-NLP
Context-Aware Gender Bias Detection for Discord Communities
Research questions in PROJECT_STATUS.md and DECISIONS.md

All work must be scientifically rigorous, reproducible, and honest about limitations.
