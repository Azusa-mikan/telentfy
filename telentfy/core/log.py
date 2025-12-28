import sys
import logging
import inspect

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    stream=sys.stdout,
    datefmt="%Y-%m-%d %H:%M:%S"
)

plugin_log = logging.getLogger("PLUGIN")
main_log = logging.getLogger("MAIN")
notify_log = logging.getLogger("NOTIFY")
config_log = logging.getLogger("CONFIG")


def get_plugin_logger(name: str | None = None) -> logging.Logger:
    """
    获取插件专属的 Logger 实例。
    
    Args:
        name: (可选) 插件模块名。如果不传，则自动获取调用者的模块名。
        
    Returns:
        logging.Logger: 名字格式为 PLUGIN_{文件名} 的 Logger。
    """
    if not name:
        frame = inspect.currentframe()
        try:
            if frame and frame.f_back:
                name = frame.f_back.f_globals.get("__name__", name)
            else:
                name = "unknown"
        finally:
            # 显式删除 frame 以避免循环引用导致的内存泄漏
            del frame
    name = name or "unknown"
    # 提取模块名（如 plugins.demo -> demo）
    logger_name = name.split(".")[-1]
    return logging.getLogger(f"PLUGIN_{logger_name}")

logging.getLogger("apscheduler").setLevel(logging.CRITICAL)
logging.getLogger("httpx").setLevel(logging.DEBUG)