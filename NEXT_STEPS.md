# GenderLens-NLP - Next Steps Execution Order

Project Directory: C:\Users\HP\AppData\Local\Temp\GenderLens-NLP
Python: C:\Program Files\MySQL\MySQL Shell 8.0\lib\Python3.13\Lib\venv\scripts\nt\python.exe

---

## Phase 0: Prerequisites (Run Once)

### 0.1 Install Dependencies (when network available)
cd C:\Users\HP\AppData\Local\Temp\GenderLens-NLP
python -m pip install -r requirements.txt

Expected: pandas, numpy, scikit-learn, pydantic, pydantic-settings, torch, transformers, discord.py, fastapi, shap, captum, pytest, etc.

### 0.2 Verify Install
python -c "import pandas, numpy, sklearn, torch, transformers; print('OK')"

---

## Phase 1: Milestone 2 - Data Engineering

### 1.1 Create/Verify Validator
Check if validator.py exists and works:
python -c "from src.datasets.validator import ExtendedValidator; print('OK')"
If missing, recreate src/datasets/validator.py from MILESTONE_1_SUMMARY.md spec.

### 1.2 Add Synthetic Dataset
Place the 450K synthetic Discord-style messages in:
data/raw/synthetic_discord_450k.csv (or .jsonl, .parquet)

Required columns:
- message_id, conversation_id, domain, message_text, language
- bias_label, bias_type, target, context_available
- data_source, annotation_method, is_real_discord_data
- Optional: template_id, annotator_id, annotation_confidence, timestamp, platform, channel_id, user_id_hash

Provenance values:
- data_source = synthetic_discord_style
- annotation_method = template_assigned_synthetic_label
- is_real_discord_data = False

### 1.3 Run Dataset Audit
python scripts/audit_dataset.py
Output: reports/dataset_audit_report.json

### 1.4 Run EDA & Quality Checks
After audit, run duplicate detection and splitting.

### 1.5 Create EDA Notebooks
- notebooks/01_dataset_audit.ipynb
- notebooks/02_eda.ipynb

### 1.6 Save Processed Splits
Save train/val/test splits to data/processed/

---

## Phase 2: Milestone 3 - Baseline NLP

### 2.1 Create Training Script
Create scripts/train_baseline.py using BaselineTrainer from src/models/baseline.py

### 2.2 Run Training
python scripts/train_baseline.py

### 2.3 Compare Models & Save Report
Output: reports/model_evaluation.md with per-model CV scores, test set evaluation, confusion matrices, per-class metrics, feature importance.

---

## Phase 3: Milestone 4 - Transformer Models

### 3.1 Create Transformer Module
Create src/models/transformer.py with TransformerTrainer class (DistilBERT for 4GB GPU)

### 3.2 Create Fine-tuning Script
Create scripts/train_transformer.py

### 3.3 Run Fine-tuning
python scripts/train_transformer.py
Expected time: 10-30 min on RTX 3050 4GB

### 3.4 Compare with Baselines
Add transformer results to reports/model_evaluation.md

---

## Phase 4: Milestone 5 - Context & Explainability

### 4.1 Context Model
Create src/models/context_model.py

### 4.2 Explainability Module
Create src/explainability/explanations.py

### 4.3 Run Comparison
Update reports/model_evaluation.md with context comparison

---

## Phase 5: Milestone 6 - Fairness & Robustness

### 5.1 Robustness Module
Create src/fairness/robustness.py

### 5.2 Run Fairness Evaluation
Generate reports/fairness_report.md

---

## Phase 6: Milestone 7 - Discord Bot

### 6.1 Create Bot Modules
- src/discord_bot/bot.py
- src/discord_bot/commands.py
- src/discord_bot/message_analyser.py
- src/discord_bot/permissions.py

### 6.2 Create Entry Point
Create scripts/run_discord_bot.py

### 6.3 Configure Discord
1. Create app at https://discord.com/developers/applications
2. Enable Message Content Intent
3. Copy token to .env as DISCORD_BOT_TOKEN
4. Invite bot to test server

### 6.4 Test Bot
python scripts/run_discord_bot.py

---

## Phase 7: Milestone 8 - Final Validation

### 7.1 Create Test Suite
tests/test_preprocessing.py, test_dataset.py, test_models.py, test_api.py, test_discord_bot.py

### 7.2 API Implementation
Create src/api/main.py with FastAPI endpoints

### 7.3 Run Full Tests
python -m pytest tests/ -v

### 7.4 Final Reports
- reports/final_research_report.md
- reports/literature_review.md
- reports/gap_analysis.md

---

## Execution Checklist

Step | Command | Expected Output
0.1 | pip install -r requirements.txt | All packages installed
1.3 | python scripts/audit_dataset.py | reports/dataset_audit_report.json
1.6 | Split script | data/processed/train.parquet, val.parquet, test.parquet
2.2 | python scripts/train_baseline.py | models/baseline/*.joblib, reports/model_evaluation.md
3.3 | python scripts/train_transformer.py | models/transformers/best_model/, updated eval report
6.4 | python scripts/run_discord_bot.py | Bot online, responds to commands
7.3 | pytest tests/ -v | All tests pass
