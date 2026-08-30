# Receipts Manager

Telegram bot + FastAPI web app for managing receipts (house, office, villa) with deadline reminders.

## Features
- Telegram Login authentication
- Web app inside Telegram (WebApp)
- FastAPI + Jinja2 frontend
- Webhook-based bot

## Setup

```bash
# Create venv
python -m venv venv
venv\Scripts\activate  # Windows

# Install
pip install -e .

# Configure
cp .env.example .env
# Edit .env with your bot token

# Run
uvicorn main:app --reload
```

## Deploy

### Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY pyproject.toml .
RUN pip install -e .
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Fly.io
```bash
fly launch
fly secrets set BOT_TOKEN=... BOT_USERNAME=... WEBAPP_URL=https://your-app.fly.dev
fly deploy
```

### Railway/Render
- Connect repo
- Set env vars from `.env`
- Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`