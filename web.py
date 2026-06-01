from __future__ import annotations

import asyncio
import logging
import sys
import threading
from pathlib import Path
from typing import Any

from flask import Flask, abort, request

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from config import Settings, load_config
from tgbot.app import create_bot_app
from tgbot.database.repository import Database


logger = logging.getLogger(__name__)


class AsyncBotRuntime:
    def __init__(self, config: Settings) -> None:
        self.config = config
        self.loop = asyncio.new_event_loop()
        self.bot = None
        self.dispatcher = None
        self.db: Database | None = None
        self._ready = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    def start(self) -> None:
        self._thread.start()
        self._ready.wait(timeout=20)
        if not self._ready.is_set():
            raise RuntimeError("Bot runtime did not start")

    def run(self, coroutine: Any) -> Any:
        future = asyncio.run_coroutine_threadsafe(coroutine, self.loop)
        return future.result(timeout=20)

    def _run(self) -> None:
        asyncio.set_event_loop(self.loop)
        self.loop.run_until_complete(self._bootstrap())
        self._ready.set()
        self.loop.run_forever()

    async def _bootstrap(self) -> None:
        self.bot, self.dispatcher, self.db = await create_bot_app(self.config)
        if self.config.telegram_webhook_url:
            webhook_url = self.config.telegram_webhook_url.rstrip("/") + self.config.telegram_webhook_path
            await self.bot.set_webhook(
                webhook_url,
                secret_token=self.config.telegram_webhook_secret or None,
                allowed_updates=self.dispatcher.resolve_used_update_types(),
            )

    async def feed_telegram_update(self, payload: dict[str, Any]) -> None:
        if self.bot is None or self.dispatcher is None:
            raise RuntimeError("Bot runtime is not ready")
        await self.dispatcher.feed_raw_update(self.bot, payload)

def create_app() -> Flask:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    config = load_config()
    runtime = AsyncBotRuntime(config)
    runtime.start()

    app = Flask(__name__)

    @app.get("/health")
    def health() -> tuple[dict[str, str], int]:
        return {"status": "ok"}, 200

    @app.post(config.telegram_webhook_path)
    def telegram_webhook() -> tuple[dict[str, str], int]:
        if config.telegram_webhook_secret:
            token = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
            if token != config.telegram_webhook_secret:
                abort(403)
        payload = request.get_json(silent=True) or {}
        runtime.run(runtime.feed_telegram_update(payload))
        return {"status": "ok"}, 200

    return app


app = create_app()


if __name__ == "__main__":
    config = load_config()
    app.run(host=config.flask_host, port=config.flask_port)
