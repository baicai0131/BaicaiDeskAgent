from __future__ import annotations

import asyncio
import json
import sys
import time

import kama_claude
from kama_claude.core.bus.commands import PongResult
from kama_claude.core.bus.envelope import JsonRpcError, JsonRpcSuccess
from kama_claude.core.config import KamaConfig


# 同步入口：运行 ping 协程，连接失败时打印错误并退出
def cmd_ping(config: KamaConfig) -> None:
    try:
        # 在普通函数中启动运行一个异步项目
        asyncio.run(_ping(config))
    except (ConnectionRefusedError, OSError):
        print(f"error: core not running ({config.host}:{config.port})", file=sys.stderr)
        sys.exit(1)


# 向 core 守护进程发送 ping 请求，打印 pong 响应及延迟
# async 异步函数
async def _ping(config: KamaConfig) -> None:
    # 记录开始时间
    t0 = time.monotonic()
    # await关键字：这一步完成再继续运行，asy
    # asyncio.open_connection：TCP 异步连接host:port，返回一个reader和writer
    # reader从服务端读取数据，writer向服务端写入数据
    reader, writer = await asyncio.open_connection(config.host, config.port)

    # 创建一个请求，请求内容为jsonrpc2.0协议，id为cli-1，method为core.ping，params为client的版本号
    req = {
        "jsonrpc": "2.0",
        "id": "cli-1",
        "method": "core.ping",
        "params": {"client": f"cli/{kama_claude.__version__}"},
    }
    # 将请求写入writer，并等待writer缓冲区 flush 完成
    # json.dumps:字典-->JSON字符串，.encode()：字符串-->字节，
    writer.write((json.dumps(req) + "\n").encode())
    # 等待缓冲区真正发送出去
    await writer.drain()
    # 等待响应并读取一行，超时10秒
    line = await asyncio.wait_for(reader.readline(), timeout=10.0)
    # 计算延迟时间，客户端测的往返时间
    latency_ms = int((time.monotonic() - t0) * 1000)
    # 关闭writer，并等待writer关闭完成
    writer.close()
    await writer.wait_closed()
    # 将响应字符串转换为字典
    raw = json.loads(line)
    # 如果响应中有error，则打印错误信息并退出
    if "error" in raw:
        # 将响应转换为JsonRpcError对象
        err = JsonRpcError.model_validate(raw)
        print(f"error: {err.error.code} {err.error.message}", file=sys.stderr)
        sys.exit(1)

    # 将响应转换为JsonRpcSuccess对象
    resp = JsonRpcSuccess.model_validate(raw)
    # 将响应转换为PongResult对象
    result = PongResult.model_validate(resp.result)
    print(f"pong server={result.server_version} uptime={result.uptime_ms}ms latency={latency_ms}ms")
