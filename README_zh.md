# Telentfy 自动化任务平台

Telentfy 是一个基于插件的异步任务调度器：启动后会自动加载仓库根目录下的 `plugins/` 目录，把其中通过装饰器注册的任务加入调度器执行，并将执行结果/错误通过通知渠道推送。

## 功能概览

- 基于 APScheduler 的异步调度（interval/cron/date）
- 插件化任务加载：`plugins/*.py` 自动发现与加载
- 任务执行状态通知
  - 成功：推送任务返回值（或提示无返回值）
  - 失败：推送异常信息与 traceback
- 通知渠道：Telegram / ntfy / Gotify
- Telegram Bot 指令：查看任务列表、获取用户 ID

## 快速开始

### 1) 安装依赖

Python 版本要求：`>= 3.11`

使用 uv：

```bash
uv sync
```

或使用 pip（建议在虚拟环境中）：

```bash
pip install -r requirements.txt
```

### 2) 启动

在仓库根目录执行：

```bash
python -m telentfy
```

首次启动时会自动创建：

- `.env`（当缺少 `TELENTFY_NOTIFY_MODE/TELENTFY_TELEGRAM_TOKEN/TELENTFY_TELEGRAM_NOTIFY_ID` 任一变量时，会在仓库根目录写入/补全这些键）
- `plugins/` 目录（用于放置任务插件）

## 配置（.env）

配置默认从仓库根目录下的 `.env` 加载（不会覆盖已存在的系统环境变量）。

### 通用配置

- `TELENTFY_NOTIFY_MODE`：通知模式，支持 `telegram` / `ntfy` / `gotify`
- `TELENTFY_NOTIFY_URL`：`ntfy/gotify` 模式需要
- `TELENTFY_NOTIFY_TOKEN`：`ntfy/gotify` 模式需要

### Telegram 模式

- `TELENTFY_TELEGRAM_TOKEN`：Bot token
- `TELENTFY_TELEGRAM_NOTIFY_ID`：用于接收推送的 chat id（整数）

示例：

```dotenv
TELENTFY_NOTIFY_MODE=telegram
TELENTFY_TELEGRAM_TOKEN=123456:ABCDEF...
TELENTFY_TELEGRAM_NOTIFY_ID=123456789
```

获取 `TELENTFY_TELEGRAM_NOTIFY_ID`：

- 启动后给 Bot 发送 `/userid`，Bot 会回复一个 ID。

### ntfy 模式

会向 `{TELENTFY_NOTIFY_URL}/telentfy` 发送 POST（topic 固定为 `telentfy`）。

示例：

```dotenv
TELENTFY_NOTIFY_MODE=ntfy
TELENTFY_NOTIFY_URL=https://ntfy.example.com
TELENTFY_NOTIFY_TOKEN=tk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

仓库根目录提供了一个辅助脚本 `geneate_ntfy_token.py`，用于生成随机 token，并写入 `.env` 的 `TELENTFY_NOTIFY_TOKEN`（同时打印 ntfy 服务端的配置示例）。

### Gotify 模式

会向 `{TELENTFY_NOTIFY_URL}/message?token=...` 发送请求（首行作为标题）。

示例：

```dotenv
TELENTFY_NOTIFY_MODE=gotify
TELENTFY_NOTIFY_URL=https://gotify.example.com
TELENTFY_NOTIFY_TOKEN=APP_TOKEN_HERE
```

## 编写任务插件（plugins/）

### 最小示例

在仓库根目录创建 `plugins/demo.py`：

```python
from telentfy.core.plugin import job, TriggerType
from telentfy.core.log import get_plugin_logger

log = get_plugin_logger()

@job(trigger=TriggerType.INTERVAL, seconds=60)
async def heartbeat():
    log.info("heartbeat")
    return "ok"
```

启动后，Telentfy 会加载 `plugins/` 下的所有 `*.py` 文件（忽略以下划线开头文件），并在导入时触发装饰器注册任务。

### 触发器与参数

`@job(..., trigger=..., **kwargs)` 的 `trigger/kwargs` 会原样传给 APScheduler 的 `add_job(...)`，常用示例：

```python
from telentfy.core.plugin import job, TriggerType

@job(trigger=TriggerType.CRON, hour=3, minute=0)
async def every_day_3am():
    ...

@job(trigger=TriggerType.DATE, run_date="2026-01-01 00:00:00")
async def once():
    ...
```

## 通知行为

- 任务执行成功时：会推送返回值；若返回值为 falsy（如 `None`、空字符串、`0`），会提示 “No result returned.”
- 任务执行异常时：会推送异常信息与 traceback

## 日志

默认输出到标准输出，包含以下 logger：

- `MAIN`：主流程
- `PLUGIN` / `PLUGIN_<name>`：插件加载与插件日志
- `NOTIFY`：通知相关
- `CONFIG`：配置相关

## 目录结构

```text
telentfy/
  telentfy/                 Python 包
    __main__.py             主入口（加载插件、启动调度器、发送通知）
    core/
      config.py             读取/生成 .env 配置
      plugin.py             任务装饰器与插件加载器
      notify/               Telegram / ntfy / gotify 通知实现
    util/                   网络请求、命令执行等工具
  plugins/                  你的任务插件（自动创建，默认 gitignored）
  .env                      配置文件（缺失或未补全时自动写入/补全）
```


