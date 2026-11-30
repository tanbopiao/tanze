# tanze · 探赜

> 探赜索隐，钩深致远 ——《周易·系辞上》

轻量深研算子，提炼自 bytedance/deer-flow 的「规划 → 研究 → 成稿」编排思路。
零第三方依赖（纯 Python 标准库），单进程运行，内存占用几十 MB 量级。

## 与 deer-flow 的取舍

| deer-flow 完整形态 | tanze 轻量复刻 |
| --- | --- |
| FastAPI 网关 + LangGraph 编排 | 单文件状态机，函数直调 |
| Next.js 前端 | 无界面，输出 Markdown |
| Redis 会话存储 | 无状态，一次一研 |
| Playwright 无头浏览器（250–500M/实例） | Bing 检索 + 按需正文抓取 |
| Docker 沙箱体系 | 复用宿主现有执行边界 |
| 内存 800M–1.2G | 几十 MB |

## 用法

```bash
export TANZE_LLM_KEY=<密钥，不入档>
python3 tanze.py --mem "研究问题"
```

环境变量：`TANZE_LLM_BASE`（默认 ModelScope 推理 API）、`TANZE_LLM_MODEL`、
`TANZE_FETCH_LIMIT`（正文抓取页数上限，默认 3）。

## 流程

1. **plan**：问题拆成 2–4 个互补搜索查询（LLM，JSON）；
2. **search**：逐查询 Bing 中国检索，取标题、链接、摘要；
3. **fetch**：按序抓取正文（去脚本样式，单页截断 4000 字符，总量受 `TANZE_FETCH_LIMIT` 约束）；
4. **report**：材料汇总成稿，只用材料内信息，不足处明确标注，引用带来源编号。

## 边界

- 搜索依赖 Bing 中国页面结构（`b_algo` 结果块），结构变更时需适配；
- 正文抓取为单次拉取，无渲染引擎，动态页面拿不到的内容以摘要代替；
- LLM 密钥经环境变量注入，不写入任何存储。
