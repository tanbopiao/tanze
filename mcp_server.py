#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tanze MCP 服务：JSON-RPC 2.0 over stdio（零依赖，照道统算子谱模式）。

启动：python3 mcp_server.py
工具：research(question) —— 深研一个问题，返回 Markdown 报告。

密钥来源（按序尝试，均不回显不入档）：
  1. 环境变量 TANZE_LLM_KEY / TANZE_LLM_BASE / TANZE_LLM_MODEL
  2. /opt/yuanshu/.secrets/llm.env（YUANSHU_LLM_* 字段）
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import tanze  # noqa: E402


def _load_secrets() -> None:
    if os.environ.get("TANZE_LLM_KEY"):
        return
    for path in ("/opt/yuanshu/.secrets/llm.env",):
        try:
            with open(path) as fh:
                for line in fh:
                    line = line.strip()
                    if "=" not in line or line.startswith("#"):
                        continue
                    k, v = line.split("=", 1)
                    if k == "YUANSHU_LLM_KEY":
                        os.environ.setdefault("TANZE_LLM_KEY", v)
                    elif k == "YUANSHU_LLM_BASE":
                        os.environ.setdefault("TANZE_LLM_BASE", v)
                    elif k == "YUANSHU_LLM_MODEL":
                        os.environ.setdefault("TANZE_LLM_MODEL", v)
        except OSError:
            pass


TOOLS_META = {
    "research": {
        "desc": "探赜深研：把问题拆解为搜索查询，检索并抓取公开网页，综合成带来源的 Markdown 报告。适合前沿技术架构、安全治理等公开可查的事实题。",
        "schema": {"type": "object",
                   "properties": {"question": {"type": "string", "description": "研究问题（公开可查的事实题）"}},
                   "required": ["question"]},
    },
}


def tool_research(args: dict) -> dict:
    question = str(args.get("question", "")).strip()
    if not question:
        return {"ok": False, "error": "question required"}
    result = tanze.research(question, verbose=False)
    return {"ok": True, "question": question, "queries": result["queries"],
            "elapsed_s": result["elapsed"], "report": result["report"]}


DISPATCH = {"research": tool_research}


def handle(req: dict) -> dict | None:
    method, rid = req.get("method"), req.get("id")
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": rid, "result": {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "tanze", "version": tanze.__version__}}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {
            "tools": [{"name": n, "description": m["desc"], "inputSchema": m["schema"]}
                      for n, m in TOOLS_META.items()]}}
    if method == "tools/call":
        params = req.get("params") or {}
        name = params.get("name")
        # MCP 规范字段为 params.arguments；兼容历史 params.args
        args = params.get("arguments") or params.get("args") or {}
        is_error = False
        try:
            out = DISPATCH[name](args)
            if out.get("ok"):
                text = out.get("report") or json.dumps(out, ensure_ascii=False)
            else:
                text = json.dumps(out, ensure_ascii=False)
                is_error = True
        except Exception as exc:  # 工具内异常转文本，不中断服务
            text = f"research failed: {exc}"
            is_error = True
        result = {"content": [{"type": "text", "text": text}]}
        if is_error:
            result["isError"] = True
        return {"jsonrpc": "2.0", "id": rid, "result": result}
    if method == "notifications/initialized":
        return None
    if rid is not None:
        return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "method not found"}}
    return None


def main() -> None:
    _load_secrets()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = handle(req)
        if resp is not None:
            print(json.dumps(resp, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
