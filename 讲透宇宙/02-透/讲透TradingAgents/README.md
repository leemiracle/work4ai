# 讲透 TradingAgents

> TauricResearch/TradingAgents —— LLM 多 Agent 股票交易框架（分析员/研究员辩手/交易员/风险分层 + trading_graph 编排，LangGraph 实现，论文 arXiv 2412.20138）
> 本地仓：`/usr-data/data2/repos/agent-repos/agent-projects/TradingAgents` @f362a160

## 全链状态

| 阶段 | 状态 | 产物 |
|---|---|---|
| understand 图谱 | ✅ 2026-11-12 | 仓内 `.understand-anything/knowledge-graph.json`：**189 节点 / 416 边 / 14 层 / 15 步 tour**，validator 0 issues 0 warnings，fingerprints 65 文件基线 |
| onboarding | ✅ | `onboarding/ONBOARDING.md`（8 节，不计空格 5188 字符，源码行号锚 30+，全量终验 0 坏） |
| explain | ✅ 6 篇 | `explain/`（每篇六节结构，不计空格 2015-2189 字符） |

## explain 索引

1. `01-trading_graph.md` —— TradingAgentsGraph 装配与 propagate/反思/信号三生命周期
2. `02-graph-setup-flow.md` —— LangGraph 拓扑装配（setup.py）与六个 should_continue_* 流转方向盘
3. `03-debate-mechanism.md` —— 多空辩论 + 双裁判 + 三风险辩手：9 个闭包工厂的灵魂机制
4. `04-state-memory-reflection.md` —— 共享黑板（三 TypedDict）/ BM25 金融记忆 / 四段式反思闭环
5. `05-dataflows-routing.md` —— VENDOR_METHODS 双供应商路由、仅限流降级、stockstats 指标管线
6. `06-cli-main.md` —— Typer CLI 产品层与星号导入遮蔽、Portfolio Manager 别名两处暗坑

## 源码级实证勘误精选（全部行号核实，216 锚终验 0 坏）

1. **`validate_model()` 是死代码**：anthropic_client.py:25 / google_client.py:63 / openai_client.py:68 三处实现全仓零调用方，上游 TODO.md Issue 1 自认；VALID_MODELS 白名单（validators.py:10）完全不生效。
2. **CLI 星号导入遮蔽死代码**：cli/main.py:29 `from cli.utils import *` 后又在 cli/main.py:592/:597 本地定义 get_ticker/get_analysis_date（typer.prompt 简化版），遮蔽 cli/utils.py:18/:38 的 questionary 版（带日期校验循环）——后者沦为死代码。
3. **"Portfolio Manager" 是展示别名**：README/CLI 宣传五团队（cli/main.py:49），图里无此节点——风险裁判节点叫 Risk Judge（setup.py:127），其裁决在展示层被冠名 "Portfolio Manager Decision"（cli/main.py:1113）。
4. **循环导入地雷**：agent_states.py:5 `from tradingagents.agents import *` 与 agents/__init__.py:2 互为环，靠 Python 部分初始化侥幸工作；该文件 :4-7 的 ChatOpenAI/ToolNode/StateGraph 导入全未使用（bull_researcher.py:2-3 的 time/json 同病）。
5. **9 个代理文件零项目内 import**：全是 create_* 闭包工厂（bull_researcher.py:6 典型），代理间只经共享黑板（AgentState）协作——图谱中无项目内 imports 边属设计而非缺陷。
6. **记忆分配不对称是刻意设计**：三风险辩手不接收记忆（setup.py:101-103 只传 llm），双裁判/研究员/交易员带记忆（五份 FinancialSituationMemory，trading_graph.py:98-102）；LLM 分层——仅双裁判用 deep_thinking_llm（setup.py:96/:105），其余全 quick。
7. **`.env.zhipu` 是本地智谱接入配置非上游文件**（OpenAI 兼容双通道，backend_url 指向 open.bigmodel.cn）。
8. **相对路径陷阱**：cli/main.py:465 读 `./cli/static/welcome.txt`、trading_graph.py:257 状态日志写 `eval_results/` 均相对 cwd，非仓根启动即断。

## 复现

```bash
# 图谱校验（独立复核）
node ~/ai/pipeline-bin/understand/ua-inline-validate.cjs \
  /usr-data/data2/repos/agent-repos/agent-projects/TradingAgents/.understand-anything/knowledge-graph.json /tmp/ta-validate.json
# 锚终验：onboarding+explain 7 文档 216 行号锚全量界内（抽验 10 处行内容全命中）
```
