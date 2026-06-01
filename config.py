from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import List

from dotenv import load_dotenv


load_dotenv()


@dataclass(slots=True)
class Settings:
    bot_token: str
    admin_ids: List[int]
    required_channels: List[str]
    instagram_url: str
    regulation_file_path: str
    competition_latitude: float
    competition_longitude: float
    database_path: str = "bot.db"
    telegram_webhook_url: str = ""
    telegram_webhook_path: str = "/webhook/telegram"
    telegram_webhook_secret: str = ""
    flask_host: str = "0.0.0.0"
    flask_port: int = 8000


def load_config() -> Settings:
    bot_token = os.getenv("BOT_TOKEN", "").strip()
    if not bot_token:
        raise ValueError("BOT_TOKEN is not set in environment")

    admin_ids_raw = os.getenv("ADMIN_IDS", "")
    admin_ids = [int(item.strip()) for item in admin_ids_raw.split(",") if item.strip()]

    required_channels_raw = os.getenv("REQUIRED_CHANNELS", "@TURON_UZCTF")
    required_channels = [item.strip() for item in required_channels_raw.split(",") if item.strip()]
    unique_channels = list(dict.fromkeys(channel.strip() for channel in required_channels if channel.strip()))
    instagram_url = os.getenv("INSTAGRAM_URL", "https://www.instagram.com/turon_usctf").strip()
    database_path = os.getenv("DATABASE_PATH", "bot.db").strip() or "bot.db"
    regulation_file_path = str(Path(__file__).resolve().parent / "tgbot" / "New Regulation World Cup 2026 (1).pdf")

    return Settings(
        bot_token=bot_token,
        admin_ids=admin_ids,
        required_channels=unique_channels,
        instagram_url=instagram_url,
        regulation_file_path=regulation_file_path,
        competition_latitude=41.3213550,
        competition_longitude=69.2341290,
        database_path=database_path,
        telegram_webhook_url=os.getenv("TELEGRAM_WEBHOOK_URL", "").strip(),
        telegram_webhook_path=os.getenv("TELEGRAM_WEBHOOK_PATH", "/webhook/telegram").strip() or "/webhook/telegram",
        telegram_webhook_secret=os.getenv("TELEGRAM_WEBHOOK_SECRET", "").strip(),
        flask_host=os.getenv("FLASK_HOST", "0.0.0.0").strip() or "0.0.0.0",
        flask_port=int(os.getenv("PORT", os.getenv("FLASK_PORT", "8000"))),
    )
