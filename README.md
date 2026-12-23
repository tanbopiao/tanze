[![Listed on mcpservers.org](https://mcpservers.org/badge.svg)](https://mcpservers.org/servers/tanbopiao/tanze)
[![tanze PickAPlugin](https://pickaplugin.com/badge/tanze.svg)](https://pickaplugin.com/p/tanze)


> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
<!-- mcp-name: io.github.tanbopiao/tanze -->
# tanze · 探赜

[中文](README.md) | English

Deep Research orchestration for AI agents — plan, search and synthesize through composable MCP tools. Independently rewritten from deer-flow; full credit to the upstream.

[![中文MCP工具目录](https://tanbopiao.github.io/tanbopiao/badge/mcp-mulu.svg)](https://tanbopiao.github.io/tanbopiao/) [![Chinese MCP Directory](https://tanbopiao.github.io/tanbopiao/badge/mcp-mulu-en.svg)](https://tanbopiao.github.io/tanbopiao/en.html)
> 探赜索隐，钩深致远 ——《周易·系辞上》

轻量深研算子：把一个公开可查的研究问题，走完「规划 → 检索 → 抓取 → 成稿」，
产出带来源编号的 Markdown 报告。零第三方依赖（纯 Python 标准库），单进程运行，
内存占用几十 MB 量级，提供脚本、MCP stdio 服务两种形态。

> **理念致谢**：编排思路提炼自 bytedance/deer-flow（MIT）的 Deep Research
> 多智能体设计；本仓库代码为独立重写的轻量化实现，与上游无代码血缘。

## 为什么轻量复刻

deer-flow 完整形态需要 FastAPI 网关、Next.js 前端、Redis、无头浏览器与容器沙箱，
内存 800MB–1.2GB。tanze 只保留其核心编排逻辑，全部由标准库实现：

| deer-flow 完整形态 | tanze 轻量复刻 |
| --- | --- |
| FastAPI 网关 + LangGraph 编排 | 单文件状态机，函数直调 |
| Next.js 前端 | 无界面，输出 Markdown |
| Redis 会话存储 | 无状态，一次一研 |
| Playwright 无头浏览器（250–500M/实例） | Bing 检索 + 按需正文抓取 |
| Docker 沙箱体系 | 复用宿主现有执行边界 |
| 内存 800M–1.2G | 实测峰值 22–24MB |

**复刻哲学**：功能可以复刻、架构可以复刻、逻辑可以复刻——代码算子由自己生成完善，
达到同样的功能与能力，而资源占用降低一个数量级。

## 安装

```bash
pip install tanze          # 算子本体 + MCP 入口 tanze-mcp（stdio JSON-RPC 2.0）
```

命令行：`tanze "研究问题"`（加 `--mem` 输出内存峰值）；MCP 服务：`tanze-mcp`。
密钥经环境变量 `TANZE_LLM_KEY` / `TANZE_LLM_BASE` / `TANZE_LLM_MODEL` 提供，不落盘。

## 用法

```bash
export TANZE_LLM_KEY=<密钥，不入档>
python3 tanze.py --mem "研究问题"
```

环境变量：`TANZE_LLM_BASE`（默认 ModelScope 推理 API，任何 OpenAI 兼容接口均可）、
`TANZE_LLM_MODEL`、`TANZE_FETCH_LIMIT`（正文抓取页数上限，默认 3）。

### MCP stdio 服务

```bash
tanze-mcp                  # pip 安装后直接启动
```

JSON-RPC 2.0 over stdio，工具 `research(question)`，任何 MCP 客户端可接。

## 流程

1. **plan**：问题拆成 3 个互补搜索查询（LLM，JSON；严禁年份开头，避免命中日历类页面）；
2. **search**：逐查询 Bing 中国检索，取标题、链接、摘要；
3. **fetch**：按序抓取正文（去脚本样式，单页截断 4000 字符，总量受 `TANZE_FETCH_LIMIT` 约束）；
4. **report**：材料汇总成稿，只用材料内信息，不足处明确标注，引用带来源编号。

## 边界

- 搜索依赖 Bing 中国页面结构（`b_algo` 结果块），结构变更时需适配；
- 正文抓取为单次拉取，无渲染引擎，动态页面拿不到的内容以摘要代替；
- 仅适合公开可查的事实题；私有概念、需登录的数据不适用；
- LLM 密钥经环境变量注入，不写入任何存储。

## 许可

MIT。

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

*元极恒一 · ZONGYUAN-ROOT · tanbopiao ｜ 体系主页：[github.com/tanbopiao](https://github.com/tanbopiao)*

<!-- ECOSYSTEM:START -->
---
**生态导航**：本作品属于 [元枢工具货架](https://github.com/tanbopiao)（32 件 MCP，自动聚合）。
同门：[pialuo](https://github.com/tanbopiao/pialuo)（网页提取） · [wengu](https://github.com/tanbopiao/wengu)（跨会话记忆） · [jiwei](https://github.com/tanbopiao/jiwei)（像素特效） · [constraint-runtime](https://github.com/tanbopiao/constraint-runtime)（约束治理） · [agent-eval-engine](https://github.com/tanbopiao/agent-eval-engine)（可验证评测） · [全部作品](https://github.com/tanbopiao)
<!-- ECOSYSTEM:END -->


<!-- STAR:START -->
---
💡 如果这个工具对你有用，欢迎给仓库点个 ⭐，让更多开发者找到它。
<!-- STAR:END -->

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">
  🌐 <a href="https://www.huodouai.com">火斗云智AIOS · 官网</a> ｜
  🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">魔搭 · ModelScope</a> ｜
  🧭 <a href="https://github.com/tanbopiao#从这里开始--start-here">更多作品 · 门面导航</a>
</p>

<p align="center"><sub>Portal links auto-appended · 只增不覆盖 · Powered by 火斗云智AIOS</sub></p>
<!-- PORTAL:END -->


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is tanze?**
tanze · 探赜 (tanze) — Deep Research orchestration for AI agents — plan, search and synthesize through composable MCP tools. Independently rewr. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.

## Agent 一键接入

```bash
pip install tanze          # 算子本体 + MCP 入口 tanze-mcp（stdio JSON-RPC 2.0）
```

- 自装手册：[docs/agent-setup.md](docs/agent-setup.md)
- 技能卡：[SKILL.md](SKILL.md)
