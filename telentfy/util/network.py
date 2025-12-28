import httpx
from typing import Any

async def async_request(
    method: str,
    url: str,
    *,
    params: dict[str, Any] | None = None,
    data: Any | None = None,
    json: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
    cookies: dict[str, str] | None = None,
    files: Any | None = None,
    auth: Any | None = None,
    timeout: float | httpx.Timeout | None = 10.0,
    follow_redirects: bool = True,
    verify: bool | str = True,
    **kwargs
) -> httpx.Response:
    """
    异步 HTTP 请求封装函数，尽可能兼容 requests 的使用习惯。

    Args:
        method: 请求方法 (GET, POST, PUT, DELETE 等)。
        url: 请求 URL。
        params: (可选) URL 查询参数。
        data: (可选) 字典、字节序列 or 文件对象，作为请求体发送（通常用于表单）。
        json: (可选) 可序列化为 JSON 的对象，作为请求体发送。
        headers: (可选) HTTP 请求头。
        cookies: (可选) 请求携带的 Cookie。
        files: (可选) 用于分块多部分上传的文件。
        auth: (可选) 身份验证元组 or 对象。
        timeout: (可选) 超时设置，默认为 10.0 秒。
        follow_redirects: (可选) 是否允许重定向, 默认为 True。
        verify: (可选) SSL 证书验证，默认为 True。
        **kwargs: 其他传递给 httpx.AsyncClient().request 的参数。

    Returns:
        httpx.Response: 响应对象。
    """
    async with httpx.AsyncClient(verify=verify) as client:
        response = await client.request(
            method=method,
            url=url,
            params=params,
            data=data,
            json=json,
            headers=headers,
            cookies=cookies,
            files=files,
            auth=auth,
            timeout=timeout,
            follow_redirects=follow_redirects,
            **kwargs
        )
        # 默认检查响应状态码
        response.raise_for_status()
        return response
