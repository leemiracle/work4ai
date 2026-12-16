# TradingAgents 上手指南（ONBOARDING）

> 仓库：TauricResearch/TradingAgents（本地 `/usr-data/data2/repos/agent-repos/agent-projects/TradingAgents` @f362a160）
> 图谱：`.understand-anything/knowledge-graph.json`（189n/416e/14 层/15 步 tour，0 issues，fingerprints 65）
> 论文 arXiv 2412.20138。行号锚均从源码核实。

## 1. 这是什么项目：一句话与一图流

TradingAgents 是**用真实交易公司的组织架构组织 LLM 多 Agent 协作**的股票交易决策框架：四类分析师研究 → 多空辩论 → 研究经理裁决 → 交易员提案 → 三方风险辩手辩论 → 风险裁判终裁，全部跑在一张 LangGraph 状态图上（`tradingagents/graph/trading_graph.py:43` `TradingAgentsGraph` 是总入口）。骨架：

```
START → 四分析师串行(各带工具循环) market→social→news→fundamentals
  → Bull⇄Bear 辩论(count驱动) → Research Manager(裁判一,deep LLM)
  → Trader 提案 → Aggressive→Conservative→Neutral 三方轮转
  → Risk Judge(裁判二,deep LLM) → END → process_signal 抽 BUY/SELL/HOLD
```

两条入口汇聚到同一张图：根 `main.py`（脚本示例）与 `cli/main.py:923` Typer CLI（向导+Rich Live 实时渲染）。

## 2. 环境与快速上手

- **依赖**：`pyproject.toml` 21 项依赖（langchain 全家桶/langgraph/yfinance/stockstats/rank-bm25/rich/typer/questionary），入口 `tradingagents=cli.main:app`。
- **API key**：`.env.example` 六家供应商占位。**`.env.zhipu` 是本地接入智谱 GLM 的自定义配置（OpenAI 兼容双通道），非上游文件**——backend_url 指 open.bigmodel.cn 即复用 OpenAIClient。
- **跑一次**：`main.py` 加载 .env → 复制 `DEFAULT_CONFIG` → `TradingAgentsGraph(selected_analysts, config=...)` → `propagate("NVDA", "2024-05-10")`。默认 `gpt-5.2`/`gpt-5-mini`（`default_config.py:12-13`）。
- **CLI**：`pip install -e . && tradingagents`，七步向导（股票/日期/分析师/深度/供应商/双模型/思考参数）。

## 3. 代码地图：三棵子树

| 子树 | 职责 | 关键文件 |
|---|---|---|
| `tradingagents/graph/` | 编排：装配/拓扑/流转/反思/信号 | `trading_graph.py`、`setup.py`、`conditional_logic.py`、`reflection.py` |
| `tradingagents/agents/` | 9 代理+状态+记忆+工具 | `analysts/`4、`researchers/`2、`managers/`2、`risk_mgmt/`3、`trader/`1、`utils/` |
| `dataflows/`+`llm_clients/` | 基础设施：双数据供应商路由、四家 LLM 适配 | `interface.py`、`alpha_vantage_*.py`、`factory.py` |

`agents/__init__.py:22-40` barrel 汇聚 17 个公开符号，`setup.py:8` 与 `trading_graph.py:13` 都星号导入一次拿全。

## 4. 核心机制一：两轮辩论 + 两个裁判

框架的灵魂，也是论文贡献点：

- **多空辩论**：`bull/bear_researcher.py` 是对立立场提示词工程——bull 聚焦成长潜力/竞争优势（`bull_researcher.py:25-43`），发言以 "Bull Analyst: " 前缀追加历史（`:47`）并 count+1（`:54`）。**每个研究员携带 BM25 检索的过往情境反思**（`:19`，n_matches=2）。
- **裁判一（研究经理）**：`research_manager.py:24` 明令禁止和稀泥——"Avoid defaulting to Hold simply because both sides have valid points; commit to a stance"。`setup.py:95-97` 用 **deep_thinking_llm**。
- **风险辩论**：trader 提案必须以 'FINAL TRANSACTION PROPOSAL: **BUY/HOLD/SELL**' 收尾（`trader.py:33`）；三辩手轮转（`aggressive_debator.py:21` 激进方聚焦高回报）。**甄别：三辩手不接收记忆**（`setup.py:101-103` 只传 llm），裁判二带记忆（`:104-106`，同 deep LLM）。
- **裁判二**：`risk_manager.py:63` 写 final_trade_decision，`:54` 置 latest_speaker="Judge"。

轮转数学：多空 `count >= 2*max_debate_rounds` 收口（`conditional_logic.py:50`）；风险 `count >= 3*max_risk_discuss_rounds`（`:60`），默认各 1 轮（`default_config.py:19-20`）。

## 5. 核心机制二：LangGraph 拓扑与共享黑板

- **拓扑**：`setup.py:109` StateGraph(AgentState)；条件边 `getattr(self.conditional_logic, f"should_continue_{analyst_type}")` 动态取方法（`:143`）；末位分析师清消息节点直连 Bull Researcher（`:153`）；Risk Judge → END（`:199`）。
- **共享黑板**：`agent_states.py` 三 TypedDict——InvestDebateState（`:11`）、RiskDebateState（`:25`）、AgentState（`:50`，继承 MessagesState）。所有代理读写同一黑板，代理间零直接通信。
- **工具循环**：分析师 `prompt | llm.bind_tools(tools)`（`market_analyst.py:71`），有 tool_calls 回工具节点，无则 create_msg_delete 清消息注入 "Continue" 占位（`agent_utils.py:22-35`，Anthropic 兼容）。
- **闭环**：propagate 后 `reflect_and_remember(returns_losses)`（`trading_graph.py:267-283`），`reflection.py:15-47` 四段式复盘（Reasoning/Improvement/Summary/Query）对五角色各生成反思写回记忆——下次辩论被检索。

## 6. 数据层：代理不知道背后是谁在供数

四组 `@tool` 包装（`agents/utils/` 四文件）全部薄委托 `dataflows/interface.py:134` route_to_vendor：`VENDOR_METHODS`（`:69-110`）把 10 个方法映射到 yfinance/Alpha Vantage 两套实现，按 `data_vendors`（类级）/`tool_vendors`（方法级优先）构建回退链（`:143-148`），**只有 `AlphaVantageRateLimitError` 触发降级**（`:159-160`）——异常由 `alpha_vantage_common.py:75-78` 检测响应 JSON 的 Information 字段抛出。默认全走 yfinance（`default_config.py:24-29`），指标计算在 `stockstats_utils.py`（15 年日线 CSV 缓存）。

## 7. LLM 客户端层

`llm_clients/factory.py:37-47`：**openai/ollama/openrouter/xai 四家全归并到 OpenAIClient**（OpenAI 兼容端点），anthropic/google 各走专属适配器。`openai_client.py:10-26` `UnifiedChatOpenAI` 子类对 GPT-5 系剥离 temperature/top_p（原生推理模型带参 API 拒绝）。思考参数差异由 `trading_graph.py:136-151` `_get_provider_kwargs` 与 `google_client.py` thinking_level 映射抹平。

## 8. 已知债务、坑与新人建议（源码实证）

1. **`validate_model()` 是死代码**：三家适配器都实现（`anthropic_client.py:25`、`google_client.py:63`、`openai_client.py:68`）但全仓 grep 零调用方——上游在 `llm_clients/TODO.md` Issue 1 自认"never called"，`validators.py:10` `VALID_MODELS` 白名单不生效。
2. **CLI 星号导入遮蔽死代码**：`cli/main.py:29` `from cli.utils import *` 后又在 `:592/:597` 本地定义 `get_ticker()/get_analysis_date()`（typer.prompt 简化版）——**遮蔽 `cli/utils.py:18/:38` 的 questionary 版（带日期校验循环）**，后者沦为死代码；utils 其余七函数正常生效。
3. **"Portfolio Manager" 是展示别名**：README/CLI 宣传五团队（`cli/main.py:49`），但图里无此节点——风险裁判节点叫 `Risk Judge`（`setup.py:127`），其 judge_decision 在展示层被冠名 "Portfolio Manager Decision"（`cli/main.py:1113`）。
4. **循环导入地雷**：`agent_states.py:5` `from tradingagents.agents import *`，而 `agents/__init__.py:2` 又导入 agent_states——靠 Python 部分初始化侥幸工作；`agent_states.py:4-7` 的 ChatOpenAI/ToolNode/StateGraph 导入全未使用（`bull_researcher.py:2-3` time/json 同病）。
5. **9 个代理文件零项目内 import**：全是 `create_*` 闭包工厂（`bull_researcher.py:6`），代理间不互相导入、只经共享黑板协作——图谱里无项目内 imports 边属设计而非缺陷。
6. **相对路径陷阱**：`cli/main.py:465` `./cli/static/welcome.txt` 相对路径，非仓根 cwd 启动 FileNotFoundError；`trading_graph.py:257` 状态日志固定写 eval_results/。
7. **TODO.md 其余债务**：三家参数命名不一致（api_key/google_api_key）、Anthropic/Google 接受 base_url 却不用——接自定义端点只能走 OpenAI 兼容通道。

**新人路线**：按 tour 15 步走一遍；改提示词直接进对应代理文件（每个代理就是长 prompt 模板+状态读写）；加数据源在 `dataflows/` 写实现登记进 `VENDOR_METHODS`，代理侧零改动。
