import os
from pydantic import BaseModel
from dotenv import load_dotenv, set_key
from pathlib import Path
from typing import Literal, cast
from telentfy.core.log import config_log

NotifyMode = Literal["telegram", "ntfy", "gotify"]
env_path = Path(__file__).parents[2] / ".env"

load_dotenv(env_path)

if not os.getenv("TELENTFY_NOTIFY_MODE"):
    set_key(env_path, "TELENTFY_NOTIFY_MODE", "telegram")
if not os.getenv("TELENTFY_TELEGRAM_TOKEN"):
    set_key(env_path, "TELENTFY_TELEGRAM_TOKEN", "")
if not os.getenv("TELENTFY_TELEGRAM_NOTIFY_ID"):
    set_key(env_path, "TELENTFY_TELEGRAM_NOTIFY_ID", "")

class Settings(BaseModel):
    notify_mode: NotifyMode = "telegram"
    notify_url: str | None = None
    notify_token: str | None = None
    telegram_token: str = ""
    telegram_notify_id: int | None = None

try:
    cfg = Settings(
        notify_mode=cast(NotifyMode, os.getenv("TELENTFY_NOTIFY_MODE", "telegram")),
        notify_url=os.getenv("TELENTFY_NOTIFY_URL"),
        notify_token=os.getenv("TELENTFY_NOTIFY_TOKEN"),
        telegram_token=os.getenv("TELENTFY_TELEGRAM_TOKEN", ""),
        telegram_notify_id=int(os.getenv("TELENTFY_TELEGRAM_NOTIFY_ID", "0")) if os.getenv("TELENTFY_TELEGRAM_NOTIFY_ID") else None,
    )
except ValueError as e:
    config_log.error(f"Invalid configuration: {e}")
    raise
