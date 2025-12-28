from telentfy.util.network import async_request

async def send_gotify_message(
        url: str,
        message: str,
        token: str,
        priority: int = 5
) -> None:
    """
    发送消息到 gotify 服务器

    Args:
        url: gotify 服务器的 URL, 例如 "https://gotify.example.com"。
        message: 消息内容。
        token: gotify 应用的 token，用于认证。
        priority: 消息优先级，默认 5。
    """
    # 首行作为标题
    title = message.split("\n")[0]

    await async_request(
        "POST",
        f"{url}/message",
        params={"token": token},
        data={
            "title": title,
            "message": message,
            "priority": str(priority),
        },
    )