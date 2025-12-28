from telentfy.util.network import async_request

async def send_ntfy_message(url: str, message: str, token: str | None = None) -> None:
    """
    发送消息到 ntfy 服务器。

    Args:
        url: ntfy 服务器的 URL, 例如 "https://ntfy.sh"。
        message: 要发送的消息内容。
        token: ntfy 服务器的认证 token。如果为 None，则不进行认证。
    """

    await async_request(
        "POST",
        f"{url}/telentfy",
        data=message.encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}"
        } if token and token.strip() else None
    )