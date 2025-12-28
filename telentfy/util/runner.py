from asyncio import create_subprocess_exec, create_subprocess_shell, subprocess

async def run_exec(
        cmd: list[str],
        env: dict[str, str] | None = None,
        raw_output: bool = False
) -> tuple[bytes, bytes] | tuple[str, str]:
    """
    使用 exec 方式执行命令，不经过 shell 解释器。

    Args:
        cmd: 要执行的系统命令，作为字符串列表传递。
        env: (可选) 环境变量，作为字典传递。
        raw_output: (可选) 是否返回原始字节输出，默认 False。

    Returns:
        命令执行的标准输出（stdout）内容和标准错误（stderr）内容。
        如果 raw_output 为 True，则返回原始字节内容。适用于需要自行选择编码解码，或希望在出现乱码时保留原始输出的情况。
    """
    process = await create_subprocess_exec(
        *cmd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    stdout, stderr = await process.communicate()
    if raw_output:
        return stdout, stderr
    return stdout.decode(errors="replace").strip(), stderr.decode(errors="replace").strip()

async def run_shell(
        cmd: str,
        env: dict[str, str] | None = None,
        raw_output: bool = False
) -> tuple[bytes, bytes] | tuple[str, str]:
    """
    异步执行 shell 命令, 但使用 shell 解释器环境。
    cmd 来自不可信输入时有命令注入风险。

    Args:
        cmd: 要执行的 shell 命令，作为字符串传递。
        env: (可选) 环境变量，作为字典传递。
        raw_output: (可选) 是否返回原始字节输出，默认 False。

    Returns:
        命令执行的标准输出（stdout）内容和标准错误（stderr）内容。
        如果 raw_output 为 True，则返回原始字节内容。适用于需要自行选择编码解码，或希望在出现乱码时保留原始输出的情况。
    """
    process = await create_subprocess_shell(
        cmd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    stdout, stderr = await process.communicate()
    if raw_output:
        return stdout, stderr
    return stdout.decode(errors="replace").strip(), stderr.decode(errors="replace").strip()
