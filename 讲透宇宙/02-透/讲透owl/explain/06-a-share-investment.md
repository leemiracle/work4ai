# a_share_investment：串行 10 代理流水线与"辩论制衡"的 A 股决策机器

## ① 角色定位

`community_usecase/a_share_investment_agent_camel/`（src/ 22 个 py、3345 行）是社区用例里最大的一役：仿照人类投研流程，多代理串行流水线对单只 A 股给出 buy/sell/hold 决策。它不走 owl 主线的 OwlRolePlaying 也不用 Workforce，而是回到 camel 最原始的积木：每个角色一个裸 ChatAgent，由 `src/main.py` 纯 Python 顺序调度。README 自述"10 个专业角色代理协作"（README.md:33），`src/agents/__init__.py` 实际导出 11 类——多出的 InvestmentAgent 是 350 行孤儿（详见⑤）。入口 `main()` 在 `src/main.py:278`，argparse 于 `src/main.py:282-290`：`--ticker` 必填，`--start-date`/`--end-date` 圈回看窗口，`--cash`/`--stock` 设初始组合（默认 10 万现金零持仓），`--model` 三选一 gemini/openai/qwen（默认 qwen），`--news` 定新闻条数。

## ② 内部结构

骨架三层。`src/agents/base_agent.py:25` 定义抽象基类：构造时持有一个 camel ChatAgent（`base_agent.py:36`），核心资产 `parse_json_response()`（`base_agent.py:68`）三级兜底——直接 `json.loads`（:81）→剥 markdown 代码块（:86）→贪婪匹配大括号（:97），全败返回空字典。`src/roles.py` 是中文提示词工厂：10 段角色提示（`roles.py:31-148`），`get_model_config()`（`roles.py:151`）把 gemini 映射 GEMINI_1_5_FLASH（:165）、openai GPT_4O（:172）、qwen QwenConfig temperature 0.1+QWEN_MAX（:179/:187），`create_role_agent()`（`roles.py:194`）查角色表（`roles.py:208-219`）造 ChatAgent 注系统提示。`src/models.py` 是 pydantic 契约层：StockData（:10，行情/财务/指标/新闻四舱）、AnalysisSignal（:19）、TradingDecision（:36，action/quantity/agent_signals）、Portfolio（:58）、RiskAnalysis（:71）、ResearchReport（:81，stance 多/空）——六个类型即各环节的接口语言。数据侧 `src/tools/api.py:12` 的 `get_price_data()` 用 akshare 的 `ak.stock_zh_a_hist`（`api.py:32`，前复权 :37）拉日线，`market_data_agent.py:193` 起补算 MA5-200、RSI、MACD（:234/:240/:244）。

## ③ 外部连接

向上只依赖 camel 的 ChatAgent/BaseMessage/ModelFactory 三件套与 akshare/pandas；向下无 owl 主线依赖——它是自包含的移植样本（连 Dockerfile 都自带）。外部服务三路：行情走 akshare 免费接口（东方财富源），新闻走 akshare 财经新闻，LLM 按 `--model` 三选一走各家 API，密钥全部经 `.env` 读入 `roles.py:20-28`。可观测性是 `logging_utils` + 每代理 `log_message()`（`base_agent.py:41`，show_reasoning 开关控制推理过程打印）。MarketDataAgent（`market_data_agent.py:18`，`process()` 在 :32）是唯一摸外部数据的环节，其余九个代理只消费它汇编的 StockData 与彼此的结构化产物。

## ④ 数据流

`run_investment_analysis()`（`main.py:41`）是 10 步串行直线：市场数据（`main.py:102`，拉行情算指标取财务新闻，装配 StockData 于 `market_data_agent.py:72`）→ 技术/基本面/情绪/估值四分析师逐个出 AnalysisSignal（`main.py:115/:124/:133/:143`）→ 多头/空头研究员基于同一份四维分析各写报告（`main.py:156/:169`）→ 辩论室（`main.py:180`）→ 风险评估（`main.py:191`）→ 组合管理出 TradingDecision（`main.py:207`）。辩论室聚合逻辑在 `debate_room.py:29` 的 `process()`：多空两份报告的 dict 塞进一条提示（`debate_room.py:62-66`），要求 JSON 返回 signal/confidence/双方优缺点（`debate_room.py:79-88`），`_create_debate_signal()`（`debate_room.py:118`）收进 AnalysisSignal，details 带多空优缺点四列表（:134-146）。任何环节抛异常，`main.py:217-224` 兜底返回 action="hold"、confidence=0.5 的默认决策——宁可无为，不做错误交易。

## ⑤ 设计决策

对抗辩论机制是全案的思想内核：多空两个研究员（`researcher_bull.py`/`researcher_bear.py` 各 188 行，系统提示在 `roles.py:90-112` 强制单向立场）分权制衡 LLM 单次判断的乐观偏差，再由辩论室仲裁。但要诚实指出三点落差。其一，**"辩论"实为单次仲裁**——多空报告各自独立生成、互不见对方论点，辩论室只在 `debate_room.py:179` 做一次 `self.agent.step()` 汇总，没有迭代交锋，制衡强度弱于名字暗示。其二，**10 步串行的延迟与信号衰减**：每环节一次完整 LLM 调用，各 ChatAgent 互不共享记忆，上游结论靠 prompt 转述、每转述一次失真一次——messages 链虽逐级下传（`main.py:111-114`），消费端基本只读结构化字段。其三，**investment_agent.py 双重孤儿**：`main.py` 不导入，其 :26 的 `create_role_agent("investment_analyst")` 在 `roles.py:208-219` 角色表中不存在——实例化即 ValueError，350 行从未被执行。另有两枚时间胶囊：requirements.txt:7 锁死 `pydantic==1.10.12`（v1 旧版，配套 `main.py:274` 的 `decision.dict()` v1 API），以及 CLI 默认 qwen（`main.py:287`）与函数签名默认 gemini（`main.py:48`）的不一致。

## ⑥ 新人提示

上手顺序：先读 `src/models.py`（六个类型即全系统接口语言），再读 `main.py:41-211`（10 步流水线即全部调度），最后跳角色实现——所有 agent 同一个模式：组 prompt→`self.agent.step`→`parse_json_response`→装 pydantic 对象，读懂一个等于读懂十个。改模型先看 `roles.py:151-190` 的三平台映射；加新角色要同时补 `roles.py` 提示词、角色表两处 dict 和 `main.py` 流水线插桩，漏一处就是下一个 InvestmentAgent。调试用 `--test --ticker 000001`（`main.py:290/:295` 走预设参数加 show_reasoning）。警惕 akshare 接口返回列名随上游改版漂移——`api.py:44-57` 的中文列名映射表就是为吸收这种漂移而存在的补丁层。
