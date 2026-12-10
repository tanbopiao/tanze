#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""探赜 tanze —— 轻量深研算子

道统铭文：探赜索隐，钩深致远（《周易·系辞上》）
提炼自 bytedance/deer-flow 的「规划→研究→成稿」编排思路，
零第三方依赖（纯标准库），单进程内存占用为几十 MB 量级。

流程：plan（问题拆解）→ search（逐查询检索）→ fetch（正文抓取）
      → report（综合成稿）。LLM 走 OpenAI 兼容接口。

环境变量：
  TANZE_LLM_BASE   OpenAI 兼容接口地址（默认 ModelScope 推理 API）
  TANZE_LLM_KEY    API 密钥（不入档、不回显）
  TANZE_LLM_MODEL  模型名
  TANZE_FETCH_LIMIT  正文抓取页数上限（默认 3）

用法：
  python3 tanze.py "研究问题"
  python3 tanze.py --mem "研究问题"   # 结束时输出内存峰值
"""
from __future__ import annotations

import json
import re
import resource
import sys
import time
import urllib.parse
import urllib.request

LLM_BASE = "https://api-inference.modelscope.cn/v1"
LLM_MODEL = "deepseek-ai/DeepSeek-V4.1-Flash-1017"
FETCH_LIMIT = 3
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
TIMEOUT = 30


# ---------- 基础层 ----------

def _http(url: str, data: bytes | None = None, headers: dict | None = None) -> str:
    req = urllib.request.Request(url, data=data, headers={"User-Agent": UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        return resp.read().decode("utf-8", "replace")


def llm(messages: list[dict], max_tokens: int = 2000) -> str:
    import os
    base = os.environ.get("TANZE_LLM_BASE", LLM_BASE).rstrip("/")
    key = os.environ.get("TANZE_LLM_KEY")
    if not key:
        raise RuntimeError(
            "未设置 TANZE_LLM_KEY 环境变量。请先：export TANZE_LLM_KEY=<你的 LLM API Key>"
            "（可选：TANZE_LLM_BASE 指定接口地址、TANZE_LLM_MODEL 指定模型）")
    model = os.environ.get("TANZE_LLM_MODEL", LLM_MODEL)
    body = json.dumps({"model": model, "messages": messages, "max_tokens": max_tokens,
                       "temperature": 0.3}).encode()
    out = _http(f"{base}/chat/completions", body,
                {"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    return json.loads(out)["choices"][0]["message"]["content"]


# ---------- 搜索层 ----------

def search(query: str, top: int = 4) -> list[dict]:
    """Bing 中国网页检索，返回 [{title,url,snippet}]。"""
    html = _http("https://cn.bing.com/search?" + urllib.parse.urlencode({"q": query, "count": top}))
    out, seen = [], set()
    # 结果块：<li class="b_algo"> ... <h2><a href="URL">TITLE</a></h2> ... <p>SNIPPET</p>
    for block in re.findall(r'<li class="b_algo".*?</li>', html, re.S)[:top * 2]:
        m = re.search(r'<h2[^>]*><a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', block, re.S)
        if not m:
            continue
        url, title = m.group(1), re.sub(r"<[^>]+>", "", m.group(2)).strip()
        if url.startswith("http") and url not in seen:
            snip = re.search(r"<p[^>]*>(.*?)</p>", block, re.S)
            out.append({"title": title, "url": url,
                        "snippet": re.sub(r"<[^>]+>", "", snip.group(1)).strip() if snip else ""})
            seen.add(url)
        if len(out) >= top:
            break
    return out


def fetch_text(url: str, limit: int = 4000) -> str:
    """抓取网页正文文本（去脚本样式，截断）。"""
    try:
        html = _http(url)
    except Exception:
        return ""
    html = re.sub(r"<(script|style|noscript)[^>]*>.*?</\1>", " ", html, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit]


# ---------- 编排层：plan → search → fetch → report ----------

def plan(question: str) -> list[str]:
    raw = llm([{"role": "system", "content":
                "把研究问题拆成 3 个具体的中文搜索查询。要求：每个查询是独立的搜索词组"
                "（不是完整句子），必须包含具体技术名词或实体；"
                "严禁以年份开头（如「2026 年…」），年份一律放查询末尾或省略，避免命中日历类页面。"
                "只输出 JSON 字符串数组，例如："
                '["LangGraph CrewAI Agent 框架对比","MCP 协议 智能体 标准化","Deep Research 多智能体 实现"]。'},
               {"role": "user", "content": question}], max_tokens=500)
    m = re.search(r"\[.*\]", raw, re.S)
    try:
        queries = json.loads(m.group(0)) if m else []
    except Exception:
        queries = []
    return [q for q in queries if isinstance(q, str) and q.strip()][:4] or [question]


def gather(question: str, queries: list[str]) -> list[dict]:
    """检索并抓取正文，返回材料列表。"""
    sources, fetched = [], 0
    for q in queries:
        for hit in search(q):
            hit["query"] = q
            sources.append(hit)
    # 去重后按序抓正文，直到抓满 FETCH_LIMIT 页
    for s in sources:
        if fetched >= FETCH_LIMIT:
            break
        s["text"] = fetch_text(s["url"])
        if len(s["text"]) > 500:
            fetched += 1
        else:
            s["text"] = ""
        time.sleep(0.3)
    return sources


def report(question: str, sources: list[dict]) -> str:
    material = "\n\n".join(
        f"【来源{i+1}】{s['title']}（{s['url']}）\n{s['snippet']}\n{s.get('text', '')[:3000]}"
        for i, s in enumerate([x for x in sources if x.get("text") or x["snippet"]][:8]))
    return llm([{"role": "system", "content":
                 "你是深研报告员。基于给定材料写中文 Markdown 报告："
                 "先给三行以内的核心结论，再分小节展开，末尾列要点清单。"
                 "只用材料中的信息，材料不足处明确标注「材料未覆盖」。引用来源用【来源N】。"},
                {"role": "user", "content": f"研究问题：{question}\n\n材料：\n{material}"}],
               max_tokens=3000)


def research(question: str, verbose: bool = True) -> dict:
    t0 = time.time()
    queries = plan(question)
    if verbose:
        print(f"[plan] {queries}", file=sys.stderr)
    sources = gather(question, queries)
    if verbose:
        ok = sum(1 for s in sources if s.get("text"))
        print(f"[search] {len(sources)} 条结果，{ok} 页正文入料", file=sys.stderr)
    text = report(question, sources)
    return {"question": question, "queries": queries, "sources": sources,
            "report": text, "elapsed": round(time.time() - t0, 1)}


def mem_peak_mb() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024  # Linux: KB


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--mem"]
    show_mem = "--mem" in sys.argv
    if not args:
        print(__doc__)
        sys.exit(1)
    result = research(" ".join(args))
    print(result["report"])
    print(f"\n--- 耗时 {result['elapsed']}s", file=sys.stderr)
    if show_mem:
        print(f"--- 内存峰值 {mem_peak_mb():.1f} MB", file=sys.stderr)
