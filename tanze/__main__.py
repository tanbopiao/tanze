# -*- coding: utf-8 -*-
"""python -m tanze "研究问题" / tanze 命令行入口。"""
import sys

from . import core


def main() -> None:
    args = [a for a in sys.argv[1:] if a != "--mem"]
    show_mem = "--mem" in sys.argv
    if not args:
        print("用法: tanze \"研究问题\"  （加 --mem 输出内存峰值）")
        sys.exit(1)
    result = core.research(" ".join(args))
    print(result["report"])
    print(f"\n--- 耗时 {result['elapsed']}s", file=sys.stderr)
    if show_mem:
        print(f"--- 内存峰值 {core.mem_peak_mb():.1f} MB", file=sys.stderr)


if __name__ == "__main__":
    main()
