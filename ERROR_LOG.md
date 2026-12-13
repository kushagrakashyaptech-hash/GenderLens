# GenderLens-NLP - Error Log & Known Limitations

Last Updated: 2026-12-13

---

## Unresolved Errors

### 1. Network Blocked - pip install Fails
Error: [WinError 10013] An attempt was made to access a socket in a way forbidden by its access permissions
Context: Running pip install -r requirements.txt in the MySQL Shell Python environment
Affected: All external dependencies (pandas, numpy, scikit-learn, torch, transformers, discord.py, etc.)
Workaround: None available in current environment. Must run when network access is permitted.
Status: BLOCKER - Cannot proceed with Milestone 2+ without dependencies.

### 2. Missing validator.py Module
Error: ModuleNotFoundError: No module named 'src.datasets.validator'
Context: File was created during development but may have been lost or not properly written.
Verification: Running python -c "from src.datasets.validator import ExtendedValidator" fails.
Action Required: Recreate src/datasets/validator.py from MILESTONE_1_SUMMARY.md specification.
Status: NEEDS FIX - Blocker for dataset quality reporting.

### 3. Settings Import Fails (Missing pydantic)
Error: ModuleNotFoundError: No module named 'pydantic'
Context: config/settings.py uses pydantic_settings.BaseSettings
Affected: Any code importing from config.settings import settings
Resolution: Install pydantic and pydantic-settings when network available.
Status: DEPENDENCY - Will resolve with pip install.

### 4. Dataset Loader Import Fails (Missing pandas)
Error: ModuleNotFoundError: No module named 'pandas'
Context: src/datasets/loader.py imports pandas
Affected: DataLoader, audit script, all dataset operations
Resolution: Install pandas when network available.
Status: DEPENDENCY - Will resolve with pip install.

### 5. Baseline Models Import Fails (Missing numpy/scikit-learn)
Error: ModuleNotFoundError: No module named 'numpy' / 'sklearn'
Context: src/models/baseline.py imports numpy and scikit-learn
Affected: BaselineTrainer, all baseline model operations
Resolution: Install numpy and scikit-learn when network available.
Status: DEPENDENCY - Will resolve with pip install.

---

## Known Limitations (By Design)

### 1. No Real Dataset Available
Limitation: The 450K synthetic Discord-style messages dataset does not exist in data/raw/.
Impact: Cannot run dataset audit, EDA, or training until dataset is provided.
Note: This is expected - synthetic data must be generated or provided by research team.

### 2. Synthetic Data Generalizability
Limitation: Template-generated synthetic data has limited linguistic diversity.
Impact: Models trained on synthetic data will NOT generalize to real Discord communities.
Mitigation: Explicit provenance tracking; never claim real-world performance; plan for real data evaluation in Milestone 8.

### 3. Validator Module Not Verified
Limitation: src/datasets/validator.py was created but import not tested (missing pandas).
Impact: Quality reporting functionality unknown.
Action: Verify after dependencies installed.

### 4. Discord Bot Not Tested
Limitation: Bot modules (src/discord_bot/) are stubs only (__init__.py).
Impact: Full bot implementation required in Milestone 7.
Action: Implement bot.py, commands.py, message_analyser.py, permissions.py.

### 5. Transformer Module Not Implemented
Limitation: src/models/transformer.py does not exist.
Impact: Milestone 4 cannot start until module created.
Action: Create TransformerTrainer with DistilBERT configuration.

### 6. Explainability Module Not Implemented
Limitation: src/explainability/explanations.py does not exist.
Impact: Milestone 5 cannot start until module created.

### 7. Fairness Module Not Implemented
Limitation: src/fairness/robustness.py does not exist.
Impact: Milestone 6 cannot start until module created.

### 8. API Module Not Implemented
Limitation: src/api/main.py does not exist.
Impact: Milestone 8 API endpoint requirement not met.

### 9. Test Suite Not Created
Limitation: tests/ only contains __init__.py.
Impact: No automated testing; Milestone 8 validation cannot run.

### 10. EDA Notebooks Not Created
Limitation: notebooks/01_dataset_audit.ipynb, 02_eda.ipynb, 03_baseline_models.ipynb, 04_model_evaluation.ipynb do not exist.
Impact: No interactive analysis environment for research.

### 11. Windows Path Handling
Limitation: Project uses Windows paths; ensure Pathlib used throughout (already done).
Impact: Cross-platform compatibility not tested.

### 12. No CI/CD Pipeline
Limitation: No GitHub Actions or similar for automated testing.
Impact: Manual verification required for each change.

---

## Verified Working (No External Deps)

Module: config.labels - Status: Working - Tested: All 6 labels, definitions, examples
Module: src.preprocessing.clean_text - Status: Working - Tested: TextCleaner, CleanedText, metadata
Module: src.preprocessing.discord_text - Status: Working - Tested: DiscordTextProcessor, DiscordMessage

---

## Resolution Priority

1. CRITICAL: Network access for pip install -r requirements.txt
2. HIGH: Recreate src/datasets/validator.py
3. HIGH: Obtain/generate synthetic dataset (450K messages)
4. HIGH: Run dataset audit script
5. MEDIUM: Implement missing modules (transformer, explainability, fairness, discord_bot, api)
6. MEDIUM: Create test suite and EDA notebooks
7. LOW: CI/CD pipeline, cross-platform testing
