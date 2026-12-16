# verify/1 — TradingAgents（finance ★）

> 2026-11-13 · 实践类型：实验（分层验证）· 状态：**Layer A/B/C 全 PASS——★升格「已验证」**

## 问题（RATING #1 假设）
TradingAgents 多 agent 金融决策链在智谱 coding plan 通道上可跑通（H1 家族）。

## 实施过程与证据

### Layer A：框架+数据流（零 LLM）✅ PASS
- venv：`~/aiplus-venvs/finance`（pip -e 装本地仓 `finance/repos/TauricResearch/TradingAgents`，INSTALL_OK）
- `import TradingAgentsGraph` 1.4s ✓；`TradingAgentsGraph(debug=False)` 构建成功（**LLM client 初始化通过**——glm-5.3 只触发 RuntimeWarning「not in known model list」，非阻断）✓
- yfinance：直连被 Yahoo 限流（YFRateLimitError）；**走 clash 代理（http://127.0.0.1:7890）后 23 行真实数据**（AAPL 2026-11-11 收盘 355.63）✓

### Layer B：智谱单点 chat ✅（由 guard probe 证明）
- 端点/凭据确认：`/api/coding/paas/v4/chat/completions` + ANTHROPIC_AUTH_TOKEN 作 Bearer——限流期返回 429/1302（认证通过仅限流），**09:45:35 probe#1 即 200**（账户饱和解除瞬间被后台 guard 抓到窗口）。

### Layer C：全链 propagate（NVDA @2026-09-01）✅ **PASS**（09:45→10:10，25 分钟 rc=0）
**产出证据链**（`~/.tradingagents/logs/NVDA/TradingAgentsStrategy_logs/full_states_log_2026-09-01.json`）：
| 环节 | 产物质量 |
|---|---|
| market_report | **中文**技术分析（output_language=Chinese 生效；「探底—主升—高位宽幅震荡」结构化） |
| fundamentals_report | **真实 SEC EDGAR 数据**（cache/sec_edgar/CIK0001045810.json=NVIDIA 申报文件实证） |
| news_report | 诚实披露数据可用性（Reddit 403 如实标注，不编造） |
| investment_debate_state | **多空辩论全记录**（质量高：多方引用「三份报告里经过验证的硬数据」） |
| risk_debate_state | 激进/保守/中性三方风控辩论 |
| trader_investment_plan | 可执行细节（Sell 分批：217-222 现价 1/3 / 挂 225 / 当前价 217.197） |
| **final_rating** | **Underweight**（含配置建议：降至 60% 敞口） |

附带产物：checkpoint（NVDA.db 断点续跑）、memory 层（trading_memory.md）、数据缓存（YFin csv）——工程完备。

## 终判
**★核心弹药「已验证」**：H1 成立——三真初判可信（「被微调·强」=issue #1440 活跃迭代实证）。**finance 线可直接投产**：按本文「配置配方」节 env 即用；成本=一次分析约 25 分钟（几十次 glm-5.3 调用，订阅内含无额外费用）。
注意口径：分析≠执行建议（finance 红线）；Reddit 情绪源 403 可用代理或弃用（框架已优雅降级）。

## 配置配方（钉版，供 finance 线复用）
```bash
export OPENAI_API_KEY=<settings.json env.ANTHROPIC_AUTH_TOKEN>
export TRADINGAGENTS_LLM_PROVIDER=openai
export TRADINGAGENTS_LLM_BACKEND_URL=https://open.bigmodel.cn/api/coding/paas/v4
export TRADINGAGENTS_DEEP_THINK_LLM=glm-5.3
export TRADINGAGENTS_QUICK_THINK_LLM=glm-5.3-flash
export TRADINGAGENTS_OUTPUT_LANGUAGE=Chinese   # 报告中文（内部辩论仍英文）
export TRADINGAGENTS_LLM_MAX_RETRIES=8         # 骑过 429 突发（官方 #1091 建议）
export TRADINGAGENTS_CHECKPOINT_ENABLED=true   # 断点续跑
export https_proxy=http://127.0.0.1:7890       # yfinance 数据走代理
export no_proxy=open.bigmodel.cn               # bigmodel 必须直连（全局钉版）
```
数据供应商默认全 yfinance/polymarket（**无 key 可跑**）；macro_data=fred 需 key（可不启用）。

## 坑钉版（本轮新增）
1. **data2 noexec 连 venv 都不能建**——venv 必须建在 `~/`（本例 ~/aiplus-venvs/）。
2. **yfinance 直连被 Yahoo 限流**——必须走 clash 代理；且与 bigmodel 直连要求并存时用 `no_proxy=open.bigmodel.cn` 精细分流。
3. TradingAgents 2.x 包结构无 `dataflows.yfin_utils`（旧教程路径）——以 `main.py`+`default_config.py` 为准（env 覆盖单表 `_ENV_OVERRIDES` 27 项全可环境化）。

## 初判（H1 部分成立）
★维持：工程成熟度实证高于预期（env 全可配置/checkpoint 断点/retry 预算/多供应商数据层）——**「被微调·强」证据增强**（issue 编号到 #1440 的活跃迭代）。Layer C 出结果后终判。
