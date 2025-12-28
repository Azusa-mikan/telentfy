from telentfy.core.config import NotifyMode
from telegram_markdown_converter import convert_markdown
from .gotify import send_gotify_message
from .telegrambot import bot, commands
from .ntfy import send_ntfy_message
from telentfy.core.log import notify_log

class Notification:
    def __init__(self, mode: NotifyMode, chat_id: int | None = None, notify_token: str | None = None, url: str | None = None):
        self.mode: NotifyMode = mode
        self.chat_id: int | None = chat_id
        self.notify_token: str | None = notify_token
        self.url: str | None = url

    async def telegram_start(self):
        if self.mode == "telegram":
            await bot.set_my_commands(commands)
            await bot.polling()
        else:
            notify_log.warning("Telegram mode is not enabled.")
    
    async def telegram_stop(self):
        if self.mode == "telegram":
            await bot.close_session() # 使用异步时，调用此方法，而不是 bot.stop_polling()
        else:
            pass
    
    async def _send_telegram_message(self, message: str):
        if not self.chat_id:
            notify_log.warning("Telegram chat ID is not set.")
            return
        await bot.send_message(
            self.chat_id,
            convert_markdown(message),
            parse_mode="MarkdownV2"
        )
    
    def _check_url_token(self, mode: NotifyMode) -> bool:
        if not self.url or not self.notify_token:
            notify_log.warning(f"{mode} URL or token is not set.")
            return False
        else:
            return True

    async def _send_ntfy_message(self, message: str):
        if not self._check_url_token("ntfy"):
            return
        await send_ntfy_message(url=self.url, message=message, token=self.notify_token)  # type: ignore
    
    async def _send_gotify_message(self, message: str):
        if not self._check_url_token("gotify"):
            return
        await send_gotify_message(url=self.url, message=message, token=self.notify_token) # type: ignore
    
    _select_mode = {
        "telegram": _send_telegram_message,
        "ntfy": _send_ntfy_message,
        "gotify": _send_gotify_message,
    }
    
    async def send_notification(self, message: str):
        send_func = self._select_mode.get(self.mode)
        if send_func:
            await send_func(self, message)
        else:
            notify_log.warning(f"Unknown notification mode: {self.mode}")
