---
unit: verify-01-tradingagents
title: 验证 1：TradingAgents（finance）
type: record
source: verify/1-TradingAgents.md
level: 工程
topics: [验证记录, finance 线, TradingAgents, 多 agent 金融决策链, 分层验证, 智谱 coding plan, 环境变量配方, yfinance 代理分流, noexec venv 坑, 断点续跑]
related: [verify-02-ai-hedge-fund, verify-15-finance-weekly, card-finance, card-rating]
---
# 验证 1：TradingAgents 多 agent 金融决策链在智谱通道全链跑通——Layer A/B/C 全 PASS，NVDA 一次分析 25 分钟出 Underweight（57 行）
2026-11-13 的分层验证记录（L3）：验「TradingAgents 多 agent 金融决策链在智谱 coding plan 通道上可跑通（H1 家族）」（L6）。对 agent 的用处：这是 finance 线验到全链（Layer C）的一份——要投产直接抄 L36-50 的环境变量配方，要知道边界就读 L34 的口径提醒。

## 根本价值
回答「开源多 agent 投资分析框架能不能在智谱 coding plan 上真跑」。独特之处是全链证据按环节列表（market/fundamentals/news/辩论/风控/交易计划/评级，L20-28），并附一份可复用的 env 配方（L36-50）。

## 关键结论
- Layer A PASS（零 LLM）：`import TradingAgentsGraph` 1.4s，`TradingAgentsGraph(debug=False)` 构建成功；glm-5.3 只触发 RuntimeWarning「not in known model list」，非阻断（L12）；venv＝`~/aiplus-venvs/finance`，pip -e 装本地仓（L11）。
- 数据层：yfinance 直连被 Yahoo 限流（YFRateLimitError），走 clash 代理（http://127.0.0.1:7890）后拿到 23 行真实数据（AAPL 2026-11-11 收盘 355.63）（L13）。
- Layer B PASS（由 guard probe 证明）：端点 `/api/coding/paas/v4/chat/completions`＋`ANTHROPIC_AUTH_TOKEN` 作 Bearer；限流期返回 429/1302（认证通过仅限流），09:45:35 probe#1 即 200（L15-16）。
- Layer C PASS：全链 propagate（NVDA @2026-09-01），09:45→10:10，25 分钟 rc=0（L18）；证据链在 `~/.tradingagents/logs/NVDA/TradingAgentsStrategy_logs/full_states_log_2026-09-01.json`（L19）。
- 各环节产物：market_report 为中文技术分析（output_language=Chinese 生效）（L22）；fundamentals_report 用真实 SEC EDGAR 数据（CIK0001045810.json＝NVIDIA 申报文件）（L23）；news_report 诚实披露数据可用性（Reddit 403 如实标注，不编造）（L24）。
- 决策环节：多空辩论全记录（L25）、激进/保守/中性三方风控辩论（L26）、trader_investment_plan 给出可执行细节（Sell 分批：217-222 现价 1/3／挂 225／当前价 217.197）（L27）、final_rating＝Underweight（含配置建议：降至 60% 敞口）（L28）。
- 附带产物：checkpoint（NVDA.db 断点续跑）、memory 层（trading_memory.md）、数据缓存（YFin csv）（L30）。
- 终判：★核心弹药「已验证」，H1 成立；finance 线可直接投产，成本＝一次分析约 25 分钟（几十次 glm-5.3 调用，订阅内含无额外费用）（L33）。
- 口径提醒（源件原话）：分析≠执行建议（finance 红线）；Reddit 情绪源 403 可用代理或弃用，框架已优雅降级（L34）。
- 配方要点：`TRADINGAGENTS_LLM_PROVIDER=openai`、`TRADINGAGENTS_LLM_BACKEND_URL=https://open.bigmodel.cn/api/coding/paas/v4`、DEEP_THINK_LLM=glm-5.3、QUICK_THINK_LLM=glm-5.3-flash（L39-42）；`TRADINGAGENTS_OUTPUT_LANGUAGE=Chinese`（报告中文，内部辩论仍英文）（L43）；`TRADINGAGENTS_LLM_MAX_RETRIES=8`（骑过 429 突发，官方 #1091 建议）（L44）；`TRADINGAGENTS_CHECKPOINT_ENABLED=true`（断点续跑）（L45）。
- 分流钉版：`https_proxy=http://127.0.0.1:7890` 让 yfinance 走代理（L46），`no_proxy=open.bigmodel.cn` 让 bigmodel 必须直连（L47）。
- 数据供应商默认全 yfinance/polymarket，无 key 可跑；macro_data=fred 需 key，可不启用（L49）。
- 三坑：①data2 noexec 连 venv 都不能建，venv 必须建在 `~/`（L52）；②yfinance 直连被限流必须走代理，与 bigmodel 直连并存时用 `no_proxy` 精细分流（L53）；③TradingAgents 2.x 包结构无 `dataflows.yfin_utils`（旧教程路径），以 `main.py`＋`default_config.py` 为准，env 覆盖单表 `_ENV_OVERRIDES` 27 项全可环境化（L54）。

## 去哪查
- L1-3 文首：日期、实践类型、状态（Layer A/B/C 全 PASS）
- L5-7 问题（RATING #1 假设）
- L8-9 实施过程与证据（H2）
- L10-13 Layer A：框架+数据流（零 LLM）✅ PASS
- L15-16 Layer B：智谱单点 chat ✅（由 guard probe 证明）
- L18-30 Layer C：全链 propagate（NVDA @2026-09-01）✅ PASS：L19 证据链路径，L20-28 环节质量表，L30 附带产物
- L32-35 终判：投产判断、成本、口径提醒
- L36-50 配置配方（钉版，供 finance 线复用）：L37-48 十行 env，L49 数据供应商 key 情况
- L51-55 坑钉版（本轮新增）：三条
- L56-57 初判（H1 部分成立）：写于 Layer C 出结果之前

## 何时来查
- 问「想跑一遍多 agent 投资分析，有没有已验证能直接投产的开源件」→ 先读本 digest，再读 L32-50
- 问「TradingAgents 接智谱要配哪些环境变量」→ 读 L36-50
- 问「yfinance 被限流、bigmodel 又必须直连，代理怎么配」→ 读 L13、L46-47、L53

## 局限与勘误
- 源件自带的口径边界：分析≠执行建议（finance 红线）（L34）。
- 全链只跑了一个标的、一个日期（NVDA @2026-09-01）（L18）；「可直接投产」的判断建立在这一次上（L33）。
- Reddit 情绪源 403，news_report 对此如实标注（L24）；源件给的处置是用代理或弃用（L34）。
- Layer B 由后台 guard probe 的一次 200 证明，非显式调用（L15-16）。
- 文末「初判」仍写「H1 部分成立」「Layer C 出结果后终判」（L56-57），是 Layer C 之前的历史判断；现状以 L3、L33 为准。
- 源件未见验收 caveat。
