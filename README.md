# Veridex AI Content Detection Engine

This project is an offline AI text detection prototype designed for educational assessment support. It scans submitted text and estimates whether the writing looks human-written, mixed, or AI-generated.

The system uses statistical natural language processing features, a lightweight classifier, perplexity-style analysis, sentence-level scoring, and model fingerprinting. It also includes a Flask web interface for testing assignment text through a browser.

## Main features

- Web-based text scanning interface using Flask.
- Offline detection without sending text to external APIs.
- AI probability score and verdict.
- Sentence-level analysis.
- Feature-based explanation of the result.
- Model-family fingerprinting for common LLM writing styles.
- JSON output support through the local command-line package.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
pip install -r requirements.txt
python app.py
```

On Windows PowerShell use:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .
pip install -r requirements.txt
python app.py
```

Then open the local Flask URL shown in the terminal.

## Run tests

```bash
PYTHONPATH=src python -m pytest -q
```

## Responsible use

This system should be used as a support tool only. It should not be treated as final proof that a student used AI. The result should be reviewed together with human judgement, assignment context, and other evidence.
