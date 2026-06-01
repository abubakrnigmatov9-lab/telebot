# JCH Cup Telegram Bot

Async Telegram bot for JCH Cup registration with SQLite, required-channel checks, admin tools, polling mode, and Telegram webhook mode.

## Features

- `/start` opens the registration flow and main menu.
- Users can register, edit their profile, view regulation PDF, and get the competition location.
- Registered users are accepted automatically with `confirmed` status.
- Required Telegram channels and Instagram link are loaded from `.env`.
- SQLite stores registration data.
- `/admin` opens the admin panel.
- `/stats` shows registration statistics by category, weight, and status.
- `/participants` lets admins choose participants by category, gender, age group, and kg.
- `/admin_list` shows the full registered participant list.
- `/admin_export` exports participants to CSV.
- `/setstatus <user_id> <new|confirmed|rejected|weighed>` updates participant status.

## Project Structure

```text
jch_cup/
|-- .env.example
|-- bot.py
|-- config.py
|-- main.py                 # Telegram polling mode
|-- web.py                  # Flask Telegram webhook server
|-- requirements.txt
`-- tgbot/
    |-- app.py
    |-- database/repository.py
    |-- handlers/
    |   |-- admin.py
    |   |-- registration.py
    |   `-- start.py
    |-- keyboards/
    |-- services/
    |   `-- subscription.py
    `-- utils/texts.py
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Fill `.env`:

```env
BOT_TOKEN=your_bot_token_here
ADMIN_IDS=123456789
REQUIRED_CHANNELS=@TURON_UZCTF
INSTAGRAM_URL=https://www.instagram.com/turon_usctf
DATABASE_PATH=bot.db
```

## Run With Polling

```bash
python main.py
```

## Run Telegram Webhook Server

Set:

```env
TELEGRAM_WEBHOOK_URL=https://your-domain.uz
TELEGRAM_WEBHOOK_PATH=/webhook/telegram
TELEGRAM_WEBHOOK_SECRET=change_this_telegram_secret
```

Then run:

```bash
python web.py
```

Production:

```bash
waitress-serve --host=0.0.0.0 --port=8000 web:app
```

## Railway

Railway uses the included `Procfile`:

```text
web: waitress-serve --host=0.0.0.0 --port=$PORT web:app
```

Set these variables in Railway:

```env
BOT_TOKEN=your_bot_token_here
ADMIN_IDS=123456789
REQUIRED_CHANNELS=@TURON_UZCTF
INSTAGRAM_URL=https://www.instagram.com/turon_usctf
DATABASE_PATH=bot.db
TELEGRAM_WEBHOOK_URL=https://your-railway-domain.up.railway.app
TELEGRAM_WEBHOOK_PATH=/webhook/telegram
TELEGRAM_WEBHOOK_SECRET=change_this_telegram_secret
```

Use only one Telegram delivery mode at a time: either `python main.py` for polling or `python web.py` for Telegram webhook.
