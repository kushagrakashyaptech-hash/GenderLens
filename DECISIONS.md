# GenderLens-NLP - Technical & Research Decisions

Last Updated: 2026-12-13

---

## Research Design Decisions

### 1. Six Label Taxonomy
**Decision:** Use six mutually exclusive categories for gender-related discourse.
**Categories:**
- explicit_sexism (overt, direct hostility)
- implicit_sexism (subtle, plausible deniability)
- gender_stereotyping (universal trait assignments)
- gender_exclusion (gatekeeping, belonging denial)
- counterspeech_support (anti-bias, solidarity)
- neutral (no detectable bias)
**Rationale:** Covers spectrum from hostile to benevolent to counter-speech. Based on established sexism frameworks (Glick & Fiske ambivalent sexism, Waseem & Hovy hate speech categories) adapted for Discord/gaming context.
**Trade-off:** More granular than binary (sexist/not) but requires careful annotation guidelines to distinguish implicit vs explicit, stereotyping vs exclusion.

### 2. Synthetic Development Data
**Decision:** Use 450K template-generated messages for development; never claim as real data.
**Provenance Tracking:** Every dataset gets DataSourceInfo with:
- source_type = synthetic_discord_style
- annotation_method = template_assigned_synthetic_label
- is_synthetic = True
- Known limitations documented
**Rationale:** Enables rapid prototyping, known ground truth, reproducible experiments. Real data requires IRB, consent, anonymization.
**Critical Rule:** Never present synthetic results as real-world performance. Always report limitations.

### 3. Leakage-Resistant Splitting
**Decision:** Three splitting strategies minimum:
- Conversation-level (primary): same conversation never in train/test
- Template-grouped: for synthetic data, same template never in train/test
- Domain-held-out: evaluate generalization across gaming/education/tech/streaming
**Rationale:** Random row splits leak template/conversation structure, inflating metrics. Real deployment sees new conversations/domains.
**Implementation:** src/datasets/splitting.py with SplitStrategy enum.

### 4. Context-Aware Classification
**Decision:** Support optional conversational context (previous message, conversation history).
**Comparison:** Message-only vs Message+context models evaluated separately.
**Rationale:** Many bias categories (implicit sexism, exclusion) require context. "Good for a girl" needs speaker/gender context.
**Implementation:** Separate model head or concatenated input with [SEP] token.

### 5. Explainability Requirements
**Decision:** Two-tier explainability:
- Baseline (TF-IDF): Feature coefficients per class (top-k positive/negative)
- Transformer: Integrated Gradients (captum) for token attribution
**Rationale:** Linear models naturally interpretable; transformers need post-hoc. Both must not claim causal reasoning.

### 6. Fairness Evaluation
**Decision:** Dedicated robustness module testing:
- Counterfactual gender term swaps (he/she, man/woman)
- Gaming slang, sarcasm, abbreviations
- Misspellings, typos
- Ambiguous/counterspeech cases
**Rationale:** High overall accuracy masks systematic failures on specific subgroups or linguistic patterns.

---

## Technical Architecture Decisions

### 7. Python Version & Environment
**Decision:** Python 3.13 via MySQL Shell embedded venv.
**Path:** C:\Program Files\MySQL\MySQL Shell 8.0\lib\Python3.13\Lib\venv\scripts\nt\python.exe
**Rationale:** Only working Python on system. No system Python, no conda, no winget/choco.
**Constraint:** Network blocked for pip install (WinError 10013).

### 8. GPU & Model Selection
**Hardware:** NVIDIA RTX 3050 4GB VRAM
**Selected Model:** DistilBERT-base-uncased (66M params)
**Batch Size:** 8-16 with fp16, gradient accumulation
**Rationale:** BERT-base (110M) OOMs on 4GB. DistilBERT retains ~95% performance with 40% fewer params.
**Alternative:** DeBERTa-v3-small if DistilBERT insufficient.

### 9. Discord Bot Architecture
**Decision:** Use discord.py with slash commands (Application Commands).
**Intents:** message_content=True, guilds=True, messages=True
**Privacy:** No raw message storage by default. Configurable retention. Anonymized IDs only.
**Safety:** NO auto-moderation (ban/kick/delete). Human-in-the-loop only. Research tool, not moderation tool.
**Commands:** /genderlens status|analyse|explain|settings|enable|disable|feedback|help

### 10. API Design
**Framework:** FastAPI with Pydantic v2
**Endpoints:** /health, /model/info, /predict, /predict/context, /batch-predict, /metrics, /labels
**Integration:** Bot can use local inference or API. Chose local for simplicity.

### 11. Project Structure
**Decision:** src/ layout with pyproject.toml, modular packages.
**Packages:** config, preprocessing, datasets, models, evaluation, explainability, fairness, discord_bot, api, utils
**Tests:** Mirror src/ structure in tests/

### 12. Configuration Management
**Decision:** Pydantic Settings with .env file.
**Variables:** DISCORD_BOT_TOKEN, MODEL_PATH, MODEL_VERSION, CONFIDENCE_THRESHOLD, API_HOST, API_PORT, LOG_LEVEL, USE_GPU, BATCH_SIZE, MAX_SEQ_LENGTH
**Security:** Never hardcode tokens. .env in .gitignore.

---

## Data Integrity Decisions

### 13. Text Preprocessing Philosophy
**Decision:** Preserve original + create cleaned representation. Never aggressively remove punctuation/emojis.
**Operations:** Unicode NFKC, URL to [URL], mentions to @user/@role/#channel, custom emoji to :name:, repeated char normalization (3+ to 2), contraction expansion.
**Discord-Specific:** Markdown stripping (bold, code, spoilers), component extraction.
**Rationale:** Emojis, punctuation, casing carry sentiment/bias signal.

### 14. Class Imbalance Handling
**Decision:** Class-weighted loss (balanced) for all models. Report macro-F1 as primary metric.
**Rationale:** Neutral likely dominant. Macro-F1 equally weights all classes.

### 15. Confidence Thresholds
**Decision:** Configurable CONFIDENCE_THRESHOLD (default 0.7). Below threshold = "requires review" not "neutral".
**Rationale:** Abstention mechanism for uncertain predictions. Human review queue.

---

## Rejected Alternatives

Alternative | Reason
Binary classification (sexist/not) | Loses nuance between explicit/implicit/stereotyping/exclusion
XLM-RoBERTa | Overkill for English-only; 270M params too large for 4GB
Random row splits | Leaks conversation/template structure
Auto-moderation (ban/kick) | Violates research ethics; bot is decision-support only
Storing raw messages | Privacy violation; Discord ToS; not needed for research
Single monolithic script | Unmaintainable; not reproducible
Hardcoded configuration | Security risk; not portable
