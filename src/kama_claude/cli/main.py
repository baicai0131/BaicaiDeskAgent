from __future__ import annotations

import argparse
import sys

from kama_claude.cli.commands.ping import cmd_ping
from kama_claude.cli.commands.version import cmd_version
from kama_claude.core.config import get_config
from kama_claude.core.logging_setup import setup_logging


# CLI 主入口：解析命令行参数并分发到对应子命令
def main() -> None:
    # 创建一个叫做“kama"命令行解析器，解析命令行参数，并分发到对应子命令
    parser = argparse.ArgumentParser(prog="kama", description="KamaClaude CLI")
    # 添加一个版本命令，打印版本号
    parser.add_argument("--version", action="store_true", help="Print version and exit")
    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("ping", help="Ping the core daemon")
# 解析命令行参数，并分发到对应子命令
    args = parser.parse_args()
# 如果版本命令，打印版本号
    if args.version:
        cmd_version()
        return
# 如果ping命令，执行ping命令    
    if args.command == "ping":
        # 获取配置，方便ping知道ping的地址和端口
        config = get_config()
        # 初始化日志，方便ping知道ping的日志
        setup_logging(config)
        # 执行ping命令
        cmd_ping(config)
    else:
        parser.print_help()
        sys.exit(1)
