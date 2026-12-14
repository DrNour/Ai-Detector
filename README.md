# AI Text Indicator

A lightweight Streamlit app that screens English and Arabic text for stylistic patterns sometimes associated with AI-generated writing.

## Important limitation

This is a screening tool, not proof of AI authorship. AI detectors can produce false positives, especially with multilingual writers, edited text, short passages, and formulaic academic writing. Do not use the score as the sole basis for academic or disciplinary decisions.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Create a GitHub repository and upload `app.py`, `requirements.txt`, `.gitignore`, and this README.
2. Go to [share.streamlit.io](https://share.streamlit.io/) and sign in with GitHub.
3. Choose **Create app**, select the repository and branch, and set the main file to `app.py`.
4. Click **Deploy**.

## Research development

The current score is a transparent heuristic. For a publishable detector, collect a balanced, representative corpus of human-written and AI-generated English/Arabic texts, split it into train/validation/test sets, and evaluate a calibrated classifier using accuracy, macro-F1, precision, recall, ROC-AUC, and subgroup analysis. Keep the present heuristic as an explanation layer rather than presenting it as a validated probability.
