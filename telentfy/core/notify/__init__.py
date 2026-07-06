import asyncio
from typing import Callable, Any, Coroutine
from telentfy.core.config import NotifyMode
from telegram_markdown_converter import convert_markdown
from telegram_text_splitter import split_markdown_into_chunks
from .gotify import send_gotify_message
from .ntfy import send_ntfy_message
from telentfy.core.log import notify_log

# 删掉：from .telegrambot import bot, commands

class Notification:
    def __init__(self, mode: NotifyMode, chat_id: int | None = None, notify_token: str | None = None, url: str | None = None):
        self.mode: NotifyMode = mode
        self.chat_id: int | None = chat_id
        self.notify_token: str | None = notify_token
        self.url: str | None = url
        self._daemon_event = asyncio.Event()
        self._select_mode: dict[str, Callable[..., Coroutine[Any, Any, None]]] = {
            "telegram": self._send_telegram_message,
            "ntfy": self._send_ntfy_message,
            "gotify": self._send_gotify_message,
        }

    async def _telegram_start(self) -> None:
        from .telegrambot import bot, commands  # ← 加在这里
        await bot.set_my_commands(commands)
        while True:
            try:
                await bot.polling()
            except Exception as e:
                notify_log.exception(f"Error polling bot: {e}")
                await asyncio.sleep(3)
            else:
                break
    
    async def _telegram_stop(self) -> None:
        from .telegrambot import bot  # ← 加在这里
        await bot.close_session()
    
    async def _send_telegram_message(self, message: str) -> None:
        from .telegrambot import bot  # ← 加在这里
        if not self.chat_id:
            notify_log.warning("Telegram chat ID is not set.")
            return
        msg = split_markdown_into_chunks(message)
        for m in msg:
            await bot.send_message(
                self.chat_id,
                convert_markdown(m),
                parse_mode="MarkdownV2"
            )
    
    def _check_url_token(self, mode: NotifyMode) -> bool:
        if not self.url or not self.notify_token:
            notify_log.warning(f"{mode} URL or token is not set.")
            return False
        else:
            return True

    async def _send_ntfy_message(self, message: str) -> None:
        if not self._check_url_token("ntfy"):
            return
        await send_ntfy_message(url=self.url, message=message, token=self.notify_token)

    async def _send_gotify_message(self, message: str) -> None:
        if not self._check_url_token("gotify"):
            return
        await send_gotify_message(url=self.url, message=message, token=self.notify_token)
    
    async def send_notification(self, message: str) -> None:
        send_func = self._select_mode.get(self.mode)
        if send_func:
            await send_func(message)
        else:
            notify_log.warning(f"Unknown notification mode: {self.mode}")

    async def start(self) -> None:
        if self.mode == "telegram":
            await self._telegram_start()
        else:
            await self._daemon_event.wait()
    
    async def stop(self) -> None:
        if self.mode == "telegram":
            await self._telegram_stop()
        else:
            self._daemon_event.set()
