---
unit: verify-02-ai-hedge-fund
title: 验证 2：ai-hedge-fund（finance）
type: record
source: verify/2-ai-hedge-fund.md
level: 工程
topics: [验证记录, finance 线, ai-hedge-fund, 分层验证, 智谱 Anthropic 传输, ANTHROPIC_BASE_URL, langchain 版本墙, PIP_INDEX_URL, Textual TUI, 独立 venv]
related: [verify-01-tradingagents, verify-15-finance-weekly, verify-05-akshare, card-finance]
---
# 验证 2：ai-hedge-fund 2.7.2 零代码改动接上智谱——Layer A（import＋结构）与 Layer B（单次真实 LLM 调用）PASS，Layer C 未跑（43 行）
2026-11-13 的分层验证记录（L3）：ai-hedge-fund 2.7.2（MIT，poetry，Textual TUI）在智谱通道可跑通 agent 投资决策这一假设（L6），验到通道＋框架层为止。对 agent 的用处：拿三个环境变量把该仓接到智谱，并避开 langchain 版本墙、pip 镜像不继承、无 CLI 入口三个坑。

## 根本价值
回答「ai-hedge-fund 能否不改代码接智谱」。独特之处是给出了源码级的接入面证据——未列入清单的模型 id 默认走 Anthropic 传输（L19），所以配 env 即可（L20）。

## 关键结论
- 假设（RATING #2）：ai-hedge-fund 2.7.2（MIT，poetry，Textual TUI）在智谱通道可跑通 agent 投资决策（L6）。
- 安装：venv＝`~/aiplus-venvs/hedgefund`；该仓 pin langchain-anthropic 0.3.5／langchain-openai ^0.3.5，与 TradingAgents 的 ≥1.6.5 互斥，不可共 venv（L11）。
- 安装坑：`pip install -e` 一次失败，因 build isolation 子进程不继承命令行 `-i` 镜像；`export PIP_INDEX_URL=清华镜像` 全局继承后 OK（L12）。
- Layer A PASS：`import hedge_fund`、`hedge_fund.llm.client.make_llm`、`hedge_fund.fund.spec.FundSpec` 全过（0.8s）（L15）。
- 形态是 Textual TUI 应用（`hedge_fund.tui.app:HedgeFundApp`）——自动化脚本要走 `make_llm`＋`fund/` 底层 API，不是 CLI（L16）。
- 接入面（源码证据）：`registry.py` 按 `api_models.json` 三元组判 provider，glm-5.3 不在清单→provider=None→默认 Anthropic 传输（L19）；ChatAnthropic 尊重 `ANTHROPIC_API_KEY`／`ANTHROPIC_BASE_URL` env（L20）。
- 配方：`HEDGE_FUND_LLM_MODEL=glm-5.3`＋`ANTHROPIC_API_KEY=<智谱 token>`＋`ANTHROPIC_BASE_URL=https://open.bigmodel.cn/api/anthropic`（L21-25）。
- 备选 OpenAI 传输：`api_models.json` 加一行 `{"glm-5.3","glm-5.3","OpenAI"}`＋`OPENAI_API_BASE=https://open.bigmodel.cn/api/coding/paas/v4`（L26）。
- Layer B PASS（2026-11-13 10:2x）：`make_llm('glm-5.3')` 得到 ChatLLM（Anthropic 传输，零代码改动）（L30）；`llm.complete(system, user)` 7.0s 返回「夏普比率衡量每承担一单位风险所获得的超额收益。」（准确、中文）（L31）。
- 终判：★核心弹药「已验证」（通道＋框架层），RATING #2 假设成立；Layer C（完整 agent 组合辩论）留给 finance 线按需深跑（L35）。
- 互补定位：TradingAgents＝脚本化分析流水线（已全链验证），ai-hedge-fund＝交互式终端＋回测引擎（通道已验证）（L35）。
- 三坑：①langchain 版本墙→每仓独立 venv（模板 `~/aiplus-venvs/<仓名>`）（L38）；②`PIP_INDEX_URL` env 是唯一可靠镜像传递法（L39）；③2.7.2 无 CLI 入口，README 老版本的 `poetry run src/main.py` 已过时，只有 TUI＋programmatic 双形态（L40）。

## 去哪查
- L1-3 文首：日期、实践类型（实验·分层验证）、状态
- L5-7 问题（RATING #2 假设）
- L8-9 实施过程与证据（H2）
- L10-13 安装 ✅：venv 隔离与 pip 镜像坑
- L14-17 Layer A：import+结构 ✅ PASS
- L18-28 LLM 接入面（源码证据）——零代码改动接智谱的路径已找到：含 L21-25 配方代码块
- L29-33 Layer B：真实 LLM 调用 ✅ PASS（2026-11-13 10:2x）
- L34-36 终判：升格范围、Layer C 去向、与 TradingAgents 的互补定位
- L37-41 坑钉版（本轮新增）：三条
- L42-43 初判：工程细节质量评价，写于 Layer B 终判之前

## 何时来查
- 问「ai-hedge-fund 接智谱要改代码吗、配哪几个环境变量」→ 先读本 digest，再读 L18-33
- 问「两个 langchain 仓装不进同一个 venv、pip -e 换镜像不生效」→ 读 L11-12、L38-39
- 问「ai-hedge-fund 和 TradingAgents 怎么分工、各自验到哪一层」→ 读 L35，再读 verify-01-tradingagents 的 L32-35

## 局限与勘误
- Layer C（完整 agent 组合辩论）未跑，源件把它「留给 finance 线按需深跑」（L35）；Layer B 的证据是一次 `llm.complete(system, user)` 调用（L31）。
- 文末「初判」一节仍写「Layer B 终判 pending」（L43），是 Layer B 之前的历史判断；现状以文首状态行「Layer A+B 全 PASS」为准（L3）。
- 备选 OpenAI 传输路径（L26）是否实测，源件未说明。
- TUI 是交互式、不适合无人值守验证（L27），无人值守只能走 signals/fund API。
- 源件未见验收 caveat。
