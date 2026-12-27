# Product description writer

An AI app that turns a few product facts into a ready-to-review listing for online sellers. The AI writes a draft, checks it against your facts and fixes problems once.

## Screenshots

### Home

![Home screen](screenshots/home.png)

### AI response

![Generated listing](screenshots/result.png)

## Features

- Choose Ollama (free, local), Claude or OpenAI
- Pick platform, tone and language
- Automatic check for unsupported claims
- Preview, copy or download the result

## Tech stack

Python 3.9+, Streamlit and Markdown skill files.

## Setup

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    cp .env.example .env

## Run

    python app.py

Or from the terminal:

    python run.py products/example.json ollama   # or claude, openai

## AI models

- **Ollama:** install from ollama.com, then run `ollama pull llama3.2`
- **Claude (paid):** set `ANTHROPIC_API_KEY` in `.env`
- **OpenAI (paid):** set `OPENAI_API_KEY` in `.env`

## Customise

Edit the files in `skills/` to change how listings are written and checked.

## Note

AI can make mistakes. Read every listing before publishing it, and never commit `.env`.
