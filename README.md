# GenderLens-NLP

**Context-Aware Gender Bias Detection and Classification System for Discord Communities**

A research-grade NLP system for identifying and classifying gender-related bias in online communities, particularly Discord communities and gaming environments.

## Research Objective

Develop an NLP model capable of identifying six categories of gender-related discourse:

1. **explicit_sexism** - Overt, direct sexist language
2. **implicit_sexism** - Subtle, indirect sexist language
3. **gender_stereotyping** - Reinforcing gender stereotypes
4. **gender_exclusion** - Excluding or marginalizing based on gender
5. **counterspeech_support** - Counterspeech or supportive responses to gender bias
6. **neutral** - No gender-related bias detected

## Project Structure

`
GenderLens-NLP/
├── README.md
├── requirements.txt
├── pyproject.toml
├── .env.example
├── .gitignore
├── config/
│   ├── settings.py
│   └── labels.py
├── data/
│   ├── raw/
│   ├── processed/
│   ├── external/
│   └── annotations/
├── src/
│   ├── preprocessing/
│   ├── datasets/
│   ├── models/
│   ├── evaluation/
│   ├── explainability/
│   ├── fairness/
│   ├── discord_bot/
│   ├── api/
│   └── utils/
├── tests/
├── notebooks/
├── models/
├── reports/
└── scripts/
`

## Installation

`powershell
# Create virtual environment (recommended)
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
`

## Configuration

Copy .env.example to .env and configure:

`env
DISCORD_BOT_TOKEN=your_bot_token_here
MODEL_PATH=models/transformers/best_model
MODEL_VERSION=1.0.0
CONFIDENCE_THRESHOLD=0.7
`

## Running the Discord Bot

`powershell
python scripts/run_discord_bot.py
`

## Running Tests

`powershell
pytest tests/ -v
`

## Research Methodology

This project follows scientific best practices:
- Leakage-resistant data splitting (conversation-level, template-grouped)
- Honest reporting of synthetic vs. real data limitations
- Reproducible experiments with fixed random seeds
- Comprehensive evaluation (macro F1, per-class metrics, calibration, robustness)
- Explainable AI for model transparency
- Fairness and bias evaluation

## Important Notes

- The development dataset (450,000 messages) is **synthetic and template-generated**
- **Never** describe synthetic messages as genuine Discord messages
- **Never** use template-generated labels as proof of real-world performance
- High performance on synthetic data ≠ generalisation to real Discord communities

## License

Research project - see LICENSE file for details.
