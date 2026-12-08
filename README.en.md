[![Listed on mcpservers.org](https://mcpservers.org/badge.svg)](https://mcpservers.org/servers/tanbopiao/tanze)
[![tanze PickAPlugin](https://pickaplugin.com/badge/tanze.svg)](https://pickaplugin.com/p/tanze)


<!-- mcp-name: io.github.tanbopiao/tanze -->
# tanze (探赜)

[中文](README.md) | English

Deep Research orchestration for AI agents — plan, search and synthesize through composable MCP tools. Independently rewritten from deer-flow; full credit to the upstream.

> "探赜索隐，钩深致远" — exploring the hidden and reaching the profound (I Ching, Xici I)

A lightweight deep-research operator: take one publicly researchable question through "plan → search → fetch → report" and produce a Markdown report with numbered sources. Zero third-party dependencies (pure Python stdlib), single process, tens of MB of memory, available as a script or an MCP stdio server.

> **Idea credit**: the orchestration approach is distilled from the Deep Research multi-agent design of bytedance/deer-flow (MIT); the code in this repo is an independently rewritten lightweight implementation with no code lineage to upstream.

## Why a lightweight rewrite

deer-flow in full form needs a FastAPI gateway, a Next.js frontend, Redis, headless browsers and container sandboxes — 800MB–1.2GB of memory. tanze keeps only its core orchestration logic, all implemented with the standard library:

| deer-flow full form | tanze lightweight rewrite |
| --- | --- |
| FastAPI gateway + LangGraph orchestration | single-file state machine, direct function calls |
| Next.js frontend | no UI, outputs Markdown |
| Redis session store | stateless, one research per run |
| Playwright headless browsers (250–500M/instance) | Bing search + on-demand page fetch |
| Docker sandbox stack | reuses the host's existing execution boundary |
| 800M–1.2G memory | 22–24MB peak measured |

**Rewrite philosophy**: features can be re-created, architecture can be re-created, logic can be re-created — the code operators are generated and refined in-house to reach the same functionality and capability, at an order of magnitude lower resource footprint.

## Usage

```bash
export TANZE_LLM_KEY=<key, not stored>
python3 tanze.py --mem "research question"
```

Environment variables: `TANZE_LLM_BASE` (defaults to the ModelScope inference API; any OpenAI-compatible endpoint works), `TANZE_LLM_MODEL`, `TANZE_FETCH_LIMIT` (max pages fetched for body text, default 3).

### MCP stdio server

```bash
python3 mcp_server.py
```

JSON-RPC 2.0 over stdio, tool `research(question)`; any MCP client can connect.

## Pipeline

1. **plan**: split the question into 3 complementary search queries (LLM, JSON; queries must never start with a year, to avoid hitting calendar-style pages);
2. **search**: run each query against Bing China, collecting titles, links and snippets;
3. **fetch**: fetch page bodies in order (scripts/styles stripped, single page truncated at 4000 chars, total bounded by `TANZE_FETCH_LIMIT`);
4. **report**: synthesize the material into a report using only information found in the sources, explicitly marking gaps, with numbered source citations.

## Boundaries

- Search depends on Bing China's page structure (`b_algo` result blocks); structure changes require adaptation;
- Body fetching is a single pull with no rendering engine; content behind dynamic pages falls back to snippets;
- Suitable only for publicly researchable factual questions; private concepts and login-walled data are out of scope;
- The LLM key is injected via environment variables and never written to any storage.

## License

MIT.

## Install (PyPI)

```bash
pip install tanze          # the operator itself
pip install tanze          # with the MCP entrypoint: tanze-mcp (stdio JSON-RPC 2.0)
```

CLI: `tanze "research question"` (add `--mem` to print peak memory); MCP server: `tanze-mcp`.
Keys are provided via the `TANZE_LLM_KEY` / `TANZE_LLM_BASE` / `TANZE_LLM_MODEL` environment variables, never persisted.

## MCP Client Configuration

Published on PyPI as `tanze`. For MCP clients (Cline, Cherry Studio, Cursor, etc.):

```json
{
  "mcpServers": {
    "tanze": {
      "command": "uvx",
      "args": ["--from", "tanze", "tanze-mcp"]
    }
  }
}
```

---

*tanbopiao ｜ Works catalog: [github.com/tanbopiao](https://github.com/tanbopiao)*

<!-- ECOSYSTEM:START -->
---
**Ecosystem navigation**: this work belongs to the [Yuanshu tool shelf](https://github.com/tanbopiao) (21 MCP servers, auto-aggregated).
Siblings: [pialuo](https://github.com/tanbopiao/pialuo) (web extraction) · [wengu](https://github.com/tanbopiao/wengu) (cross-session memory) · [jiwei](https://github.com/tanbopiao/jiwei) (pixel effects) · [constraint-runtime](https://github.com/tanbopiao/constraint-runtime) (constraint governance) · [agent-eval-engine](https://github.com/tanbopiao/agent-eval-engine) (verifiable evaluation) · [all works](https://github.com/tanbopiao)
<!-- ECOSYSTEM:END -->


<!-- STAR:START -->
---
💡 If this tool is useful to you, a ⭐ on the repo helps other developers discover it.
<!-- STAR:END -->

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">
  🌐 <a href="https://www.huodouai.com">火斗云智 AIOS · 官网</a> ｜
  🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">魔搭 · ModelScope</a> ｜
  🧭 <a href="https://github.com/tanbopiao#从这里开始--start-here">更多作品 · 门面导航</a>
</p>

<p align="center"><sub>Portal links auto-appended · 只增不覆盖 · Powered by YUANSHU</sub></p>
<!-- PORTAL:END -->
