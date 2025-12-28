from dataclasses import dataclass, field
from typing import Any, Callable
from enum import Enum
import importlib.util
import sys
from pathlib import Path
from telentfy.core.log import plugin_log

class TriggerType(Enum):
    """
    可用的任务触发器类型。
    """
    INTERVAL = "interval"
    CRON = "cron"
    DATE = "date"

@dataclass
class JobDef:
    func: Callable[..., Any]
    id: str
    trigger: TriggerType | str
    kwargs: dict[str, Any] = field(default_factory=dict)

REGISTRY: list[JobDef] = []

class job:
    """
    任务注册装饰器类。
    用于将普通函数标记为可调度的任务，并记录其触发规则。

    使用示例:
        @job(id="my_task", trigger=TriggerType.INTERVAL, seconds=10)
        async def my_function():
            ...
    """
    def __init__(self, *, id: str | None = None, trigger: TriggerType | str, **kwargs: Any) -> None:
        """
        初始化装饰器参数。
        
        Args:
            id: 任务的唯一标识。如果未提供，将自动生成 "模块名.函数名"。
            trigger: 任务触发器类型，使用 TriggerType 枚举或字符串。
            **kwargs: 透传给 APScheduler 触发器的额外参数 (如 seconds, minutes, hour, run_date 等)。
        """
        self.id = id
        self.trigger = trigger.value if isinstance(trigger, TriggerType) else trigger
        self.kwargs = kwargs

    def __call__(self, func: Callable[..., Any]) -> Callable[..., Any]:
        """
        装饰器核心逻辑：在模块加载时被调用。
        """
        # 1. 确定任务 ID：优先使用用户自定义 ID，否则使用 "模块名.函数名"
        job_id = self.id or f"{func.__module__}.{func.__name__}"
        
        # 2. 创建任务定义并存入全局注册表 REGISTRY
        REGISTRY.append(JobDef(func=func, id=job_id, trigger=self.trigger, kwargs=self.kwargs))
        
        # 3. 返回原始函数，保持函数的原本行为和调用能力
        return func

def load_plugins(plugins_dir: str = "plugins", namespace: str = "plugins") -> None:
    """
    加载指定目录下的所有插件模块。
    由于是同步函数, 尽量在程序启动时调用, 避免在运行时调用
    
    Args:
        plugins_dir: 插件所在的目录名称，默认为 "plugins"。
        namespace: 插件模块的命名空间，默认为 "plugins"。
    """

    # 获取项目根目录 (仓库根目录，即包含 telentfy/ 包的目录)
    # __file__ 是 .../telentfy/core/plugin.py
    # parents[0] 是 .../telentfy/core/
    # parents[1] 是 .../telentfy/
    # parents[2] 是 仓库根目录/
    project_root = Path(__file__).resolve().parents[2]
    
    # 拼接插件目录的绝对路径 (仓库根目录/plugins/)
    base = project_root / plugins_dir

    # 确保插件目录存在
    if not base.exists():
        base.mkdir(parents=True)
        plugin_log.info(f"Created plugins directory: {base.absolute()}")
    
    # 遍历目录下的所有 .py 文件
    for py in base.glob("*.py"):
        # 忽略以下划线开头的文件（如 __init__.py 或私有模块）
        if py.name.startswith("_"):
            continue

        # 构造模块的全名 (例如: plugins.my_plugin)
        name = f"{namespace}.{py.stem}"
        # 创建模块规范，这一步是为了加载模块的代码
        spec = importlib.util.spec_from_file_location(name, py)
        if spec is None or spec.loader is None:
            continue

        # 根据规范创建新模块实例
        mod = importlib.util.module_from_spec(spec)
        # 将模块注入 sys.modules 以便支持跨模块导入和避免重复加载
        sys.modules[name] = mod
        # 执行模块代码，以触发装饰器来注册任务
        # 这一步会执行模块中的所有代码，包括定义函数、类、装饰器等
        # 装饰器会将任务注册到全局 REGISTRY 中
        try:
            spec.loader.exec_module(mod)
        except Exception as e:
            plugin_log.exception(f"Error loading plugin {name}: {e}")
            continue
