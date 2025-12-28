import sys
import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.events import EVENT_JOB_ERROR, EVENT_JOB_EXECUTED
from telentfy.core.plugin import load_plugins, REGISTRY
from telentfy.core.log import main_log
from telentfy.core.config import cfg
from telentfy.core.notify import Notification

notification = Notification(
    mode=cfg.notify_mode,
    chat_id=cfg.telegram_notify_id,
    notify_token=cfg.notify_token,
    url=cfg.notify_url,
)

def error_listener(event):
    """
    监听任务执行过程中的错误事件。

    Args:
        event: APScheduler 抛出的事件对象。
    """
    if event.exception:
        # event.traceback 已经是格式化好的字符串，直接拼接到日志中即可
        loop = asyncio.get_running_loop()
        loop.create_task(
            notification.send_notification(
                f"Job {event.job_id} error: {event.exception}\nTraceback:\n```\n{event.traceback}\n```"
            )
        )
        main_log.error(f"Job {event.job_id} error: {event.exception}\n{event.traceback}")

def send_result(event):
    """
    发送成功结果到指定的聊天ID。

    Args:
        event: APScheduler 抛出的事件对象。
    """
    result = event.retval

    if not result:
        text = f"Job {event.job_id} Executed successfully\nNo result returned."
        main_log.info(text)
    else:
        text = f"Job {event.job_id} Executed successfully\nResult: \n```\n{result}\n```"

    loop = asyncio.get_running_loop()
    loop.create_task(
        notification.send_notification(text)
    )

async def main():
    """
    程序主入口。
    负责加载插件、配置并启动异步调度器。
    """
    # 1. 加载插件
    # 这一步会执行插件代码，触发 @job 装饰器并填充 REGISTRY
    main_log.info("Loading plugins...")
    load_plugins()

    main_log.info(f"Total {len(REGISTRY)} jobs found:")

    # 2. 启动调度器
    # 这一步会根据 REGISTRY 中的任务定义，配置并启动调度器
    scheduler = AsyncIOScheduler()
    scheduler.add_listener(error_listener, EVENT_JOB_ERROR)
    scheduler.add_listener(send_result, EVENT_JOB_EXECUTED)
    
    for job_def in REGISTRY:
        main_log.info(f"[Job ID]: {job_def.id} | [Trigger]: {job_def.trigger}")
        try:
            scheduler.add_job(
                job_def.func,
                trigger=job_def.trigger,
                id=job_def.id,
                **job_def.kwargs
            )
        except Exception as e:
            main_log.error(f"Error adding job {job_def.id}: {e}")

    job_count = len(scheduler.get_jobs())

    if job_count == 0:
        main_log.info("No jobs added to scheduler, nothing will be executed")
    else:
        main_log.info(f"Successfully added {job_count} jobs to scheduler")

    scheduler.start()
    main_log.info("Scheduler started, press Ctrl+C to exit...")
    
    try:
        if cfg.notify_mode == "telegram":
            while True:
                try:
                    await notification.telegram_start()
                except Exception as e:
                    main_log.exception(f"Error polling bot: {e}")
                    await asyncio.sleep(3)
                else:
                    break
        else:
            await asyncio.Event().wait()
    except asyncio.CancelledError:
        raise
    finally:
        main_log.info("Shutting down...")
        scheduler.shutdown()
        await notification.telegram_stop()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    finally:
        sys.exit(0)
