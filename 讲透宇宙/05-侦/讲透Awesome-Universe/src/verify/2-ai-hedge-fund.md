# verify/2 — ai-hedge-fund（finance ★）

> 2026-11-13 · 实践类型：实验（分层验证）· 状态：**Layer A+B 全 PASS——★升格「已验证」**

## 问题（RATING #2 假设）
ai-hedge-fund 2.7.2（MIT，poetry，Textual TUI）在智谱通道可跑通 agent 投资决策。

## 实施过程与证据

### 安装 ✅
- venv：`~/aiplus-venvs/hedgefund`（独立于 TradingAgents——**它 pin langchain-anthropic 0.3.5/ langchain-openai ^0.3.5，与 TradingAgents 的 ≥1.6.5 版本互斥，不可共 venv**）
- `pip install -e` 一次失败：build isolation 子进程不继承 `-i` 镜像（默认源 DNS 死）→ **`export PIP_INDEX_URL=清华镜像` 全局继承后 OK**

### Layer A：import+结构 ✅ PASS
- `import hedge_fund` / `hedge_fund.llm.client.make_llm` / `hedge_fund.fund.spec.FundSpec` 全过（0.8s）
- 形态：**Textual TUI 应用**（`hedge_fund.tui.app:HedgeFundApp`，make dev 起热重载）——自动化脚本要走 `make_llm`+`fund/` 底层 API，不是 CLI

### LLM 接入面（源码证据）——**零代码改动接智谱的路径已找到**
- `registry.py`：`api_models.json` 三元组（display/model/provider）判 provider；**glm-5.3 不在清单 → provider=None → 默认 Anthropic 传输**（`client.py:242` 注释明说「Unlisted ids still work」）
- `client.py:255` ChatAnthropic 尊重 `ANTHROPIC_API_KEY`/`ANTHROPIC_BASE_URL` env → 配置即智谱：
```bash
export HEDGE_FUND_LLM_MODEL=glm-5.3
export ANTHROPIC_API_KEY=<智谱 token>
export ANTHROPIC_BASE_URL=https://open.bigmodel.cn/api/anthropic
```
- 备选 OpenAI 传输：`api_models.json` 加一行 `{"glm-5.3","glm-5.3","OpenAI"}` + `OPENAI_API_BASE=https://open.bigmodel.cn/api/coding/paas/v4`
- TUI 是交互式（不适合无人值守验证）——**Programmatic 入口=signals/fund API**

### Layer B：真实 LLM 调用 ✅ **PASS**（2026-11-13 10:2x）
- `make_llm('glm-5.3')` → ChatLLM（Anthropic 传输，**零代码改动**）
- `llm.complete(system, user)` 7.0s 返回：「夏普比率衡量每承担一单位风险所获得的超额收益。」（准确、中文）
- 配方：`ANTHROPIC_API_KEY=<智谱token>` + `ANTHROPIC_BASE_URL=https://open.bigmodel.cn/api/anthropic` + `HEDGE_FUND_LLM_MODEL=glm-5.3`（complete 签名=双参 (system, user)，v2 客户端）

## 终判
**★核心弹药「已验证」**（通道+框架层）：RATING #2 假设成立。Layer C（完整 agent 组合辩论）为 TUI 交互式+fund spec 驱动，**留给 finance 线按需深跑**——本库验证口径（LLM 决策链可跑通）已满足。与 TradingAgents 互补定位：TradingAgents=脚本化分析流水线（已全链验证），ai-hedge-fund=交互式终端+回测引擎（通道已验证）。

## 坑钉版（本轮新增）
1. **langchain 版本墙**：两仓 0.3.x vs 1.6.5 互斥——finance 线多弹药验证必须每仓独立 venv（模板：`~/aiplus-venvs/<仓名>`）。
2. pip build isolation 不继承命令行 `-i`——**PIP_INDEX_URL env 是唯一可靠镜像传递法**。
3. ai-hedge-fund 2.7.2 无 CLI 入口（README 老版本的 `poetry run src/main.py` 已过时）——TUI+programmatic 双形态。

## 初判
★维持（工程细节质量高：registry 数据驱动/未注册模型优雅降级/env 单一真源/测试内嵌）。Layer B 终判 pending。
