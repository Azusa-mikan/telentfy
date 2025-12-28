import sys
import subprocess
from importlib.util import find_spec

def pip_install(package: str) -> bool:
    """
    安装指定的 Python 包。
    推荐在导入模块前调用此函数，以确保所需的包已安装。

    Args:
        package: 要安装的包名，作为字符串传递。

    Returns:
        如果安装成功则返回 True，否则返回 False。
    """
    # 检查 pip 是否已安装
    if find_spec("pip") is None:
        try:
            subprocess.check_call([sys.executable, "-m", "ensurepip", "--upgrade"])
        except subprocess.CalledProcessError:
            return False

    if find_spec(package) is not None:
        return True

    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        return True
    except subprocess.CalledProcessError:
        return False
