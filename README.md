# Maxim Cinema Telegram Bot

A small Telegram bot starter for the **НЕ ВЕРЬ СВОИМ ГЛАЗАМ** project.

## Current features
- Responds to /start and /help.
- Shows a simple Russian menu.
- Accepts a character reference photo and a scene description.
- Exposes /healthz for hosting health checks.

**Important:** this starter does not generate video yet. A video model/API must be connected separately. Do not promise unlimited free video generation; free services usually have quotas, queues, or usage restrictions.

## Environment variable
Set `TELEGRAM_BOT_TOKEN` in the hosting provider's secret/environment settings. Never commit the token to GitHub or send it in chat.

## Render
- Runtime: Python
- Build command: `pip install -r requirements.txt`
- Start command: `python bot.py`
- Health check path: `/healthz`
- Environment variable: `TELEGRAM_BOT_TOKEN` (secret)
