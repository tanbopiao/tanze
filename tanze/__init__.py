# -*- coding: utf-8 -*-
"""探赜 tanze —— 轻量深研算子

道统铭文：探赜索隐，钩深致远（《周易·系辞上》）
提炼自 bytedance/deer-flow 的「规划→研究→成稿」编排思路，
零第三方依赖（纯标准库），单进程内存占用为几十 MB 量级。
"""
from .core import (  # noqa: F401
    gather,
    fetch_text,
    llm,
    mem_peak_mb,
    plan,
    report,
    research,
    search,
)

__version__ = "0.1.1"
