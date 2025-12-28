# Telentfy Automation Task Platform

Telentfy is a plugin-based asynchronous task scheduler. After startup, it automatically loads the `plugins/` directory under the repository root, registers tasks decorated by the built-in decorator, schedules them for execution, and pushes execution results/errors through notification channels.

[中文文档](README_zh.md)

## Overview

- Async scheduling based on APScheduler (interval/cron/date)
- Plugin-based task loading: auto-discover and load `plugins/*.py`
- Task execution status notifications
  - Success: push the task return value (or indicate no return value)
  - Failure: push exception info and traceback
- Notification channels: Telegram / ntfy / Gotify
- Telegram Bot commands: list tasks, get user ID

## Quick Start

### 1) Install Dependencies

Python version requirement: `>= 3.11`

Using uv:

```bash
uv sync
```

Or using pip (recommended in a virtual environment):

```bash
pip install -r requirements.txt
```

### 2) Run

From the repository root:

```bash
python -m telentfy
```

On first run, it will automatically create:

- `.env` (if any of `TELENTFY_NOTIFY_MODE/TELENTFY_TELEGRAM_TOKEN/TELENTFY_TELEGRAM_NOTIFY_ID` is missing, it will write/complete these keys under the repository root)
- `plugins/` directory (for task plugins)

## Configuration (.env)

Configuration is loaded from `.env` under the repository root by default (and will not override existing system environment variables).

### Common

- `TELENTFY_NOTIFY_MODE`: notification mode, supports `telegram` / `ntfy` / `gotify`
- `TELENTFY_NOTIFY_URL`: required for `ntfy/gotify` mode
- `TELENTFY_NOTIFY_TOKEN`: required for `ntfy/gotify` mode

### Telegram Mode

- `TELENTFY_TELEGRAM_TOKEN`: Bot token
- `TELENTFY_TELEGRAM_NOTIFY_ID`: chat id (integer) to receive notifications

Example:

```dotenv
TELENTFY_NOTIFY_MODE=telegram
TELENTFY_TELEGRAM_TOKEN=123456:ABCDEF...
TELENTFY_TELEGRAM_NOTIFY_ID=123456789
```

How to get `TELENTFY_TELEGRAM_NOTIFY_ID`:

- After starting, send `/userid` to the bot and it will reply with an ID.

### ntfy Mode

It sends a POST to `{TELENTFY_NOTIFY_URL}/telentfy` (topic is fixed to `telentfy`).

Example:

```dotenv
TELENTFY_NOTIFY_MODE=ntfy
TELENTFY_NOTIFY_URL=https://ntfy.example.com
TELENTFY_NOTIFY_TOKEN=tk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

The repository root provides a helper script `geneate_ntfy_token.py` to generate a random token and write it to `TELENTFY_NOTIFY_TOKEN` in `.env` (it also prints an ntfy server configuration example).

### Gotify Mode

It sends a request to `{TELENTFY_NOTIFY_URL}/message?token=...` (the first line is used as the title).

Example:

```dotenv
TELENTFY_NOTIFY_MODE=gotify
TELENTFY_NOTIFY_URL=https://gotify.example.com
TELENTFY_NOTIFY_TOKEN=APP_TOKEN_HERE
```

## Writing Task Plugins (plugins/)

### Minimal Example

Create `plugins/demo.py` under the repository root:

```python
from telentfy.core.plugin import job, TriggerType
from telentfy.core.log import get_plugin_logger

log = get_plugin_logger()

@job(trigger=TriggerType.INTERVAL, seconds=60)
async def heartbeat():
    log.info("heartbeat")
    return "ok"
```

After startup, Telentfy loads all `*.py` files under `plugins/` (ignoring files starting with `_`) and registers tasks via decorators during import.

### Triggers and Parameters

`@job(..., trigger=..., **kwargs)` passes `trigger/kwargs` directly to APScheduler `add_job(...)`. Common examples:

```python
from telentfy.core.plugin import job, TriggerType

@job(trigger=TriggerType.CRON, hour=3, minute=0)
async def every_day_3am():
    ...

@job(trigger=TriggerType.DATE, run_date="2026-01-01 00:00:00")
async def once():
    ...
```

## Notification Behavior

- When a task runs successfully: it pushes the return value; if the return value is falsy (e.g., `None`, empty string, `0`), it will show “No result returned.”
- When a task raises an exception: it pushes exception info and traceback

## Logging

By default, logs are printed to stdout and include the following loggers:

- `MAIN`: main flow
- `PLUGIN` / `PLUGIN_<name>`: plugin loading and plugin logs
- `NOTIFY`: notifications
- `CONFIG`: configuration

## Directory Structure

```text
telentfy/
  telentfy/                 Python package
    __main__.py             Entry (load plugins, start scheduler, send notifications)
    core/
      config.py             Read/generate .env configuration
      plugin.py             Task decorator and plugin loader
      notify/               Telegram / ntfy / gotify notification implementations
    util/                   Network requests, command execution, etc.
  plugins/                  Your task plugins (auto-created, gitignored by default)
  .env                      Config file (auto written/completed when missing or incomplete)
```
