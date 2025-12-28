from telebot.async_telebot import AsyncTeleBot
from telebot.types import BotCommand
from telentfy.core.config import cfg
from telentfy.core.plugin import REGISTRY

bot = AsyncTeleBot(cfg.telegram_token)
commands = [
    BotCommand("/start", "Start the bot"),
    BotCommand("/task", "Get the task list"),
    BotCommand("/userid", "Get your user ID"),
]

@bot.message_handler(commands=["start"])
async def start(message):
    await bot.send_message(message.chat.id, "Hello! I am Telentfy bot.")

@bot.message_handler(commands=["task"])
async def get_task(message):
    if not REGISTRY:
        await bot.send_message(message.chat.id, "No tasks found.")
        return
    task_list = "\n".join([f"{job.id}: {job.trigger}" for job in REGISTRY])
    await bot.send_message(message.chat.id, f"Task list:\n{task_list}")

@bot.message_handler(commands=["userid"])
async def get_userid(message):
    await bot.send_message(message.chat.id, f"Your user ID is: `{message.from_user.id}`", parse_mode="MarkdownV2")
