# 盲测答案钥匙（不给工人；行号为 2026-12-07 源件实测，允许 ±3 行但须落在对应小节）

| # | 答案要点 | 源件与行号 |
|---|---|---|
| 1 | 稳定的是新浪源 `stock_zh_index_daily("sh000300")`（6029→6031 行、约 1 秒）；`index_zh_a_hist` 是东财 push2 源，会触发 IP 级 `Push2RateLimitError`，限流期间重试还会延长限流窗口 | `verify/5-akshare.md` L9-12、L29；`verify/15-finance-weekly.md` L18 |
| 2 | glm-5.3 的 reasoning_content 计入 max_tokens：4000 被推理吃空，content 为空串；生成类任务须 ≥16000 | `verify/9-screenwriting-skills.md` L18 |
| 3 | transformers 的联网检查在无外网机器上会伪装成「文件缺失」；设 `HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1`（API 约 10 秒起） | `verify/4-gpt-sovits-cpu.md` L16、L25-26 |
| 4 | fp32。fp16／bf16 在该容器的 SD 类负载上输出绿色噪声／网格纹理（1/10 可用）；显存翻倍但 64G 卡仍宽裕 | `catalog/RATING.md` L13 |
| 5 | zenstory-ai/novel-to-game（7-skill 工作流，取 novel-game-analyze＋game-concept 两卡注入）；374 秒／24911 tokens；13.7KB 自包含 HTML | `verify/7-novel-to-game.md` L6、L9-11、L26 |
| 6 | `OPENAI_API_KEY`、`TRADINGAGENTS_LLM_PROVIDER=openai`、`TRADINGAGENTS_LLM_BACKEND_URL=https://open.bigmodel.cn/api/coding/paas/v4`、`TRADINGAGENTS_DEEP_THINK_LLM=glm-5.3`、`TRADINGAGENTS_QUICK_THINK_LLM=glm-5.3-flash`、`TRADINGAGENTS_OUTPUT_LANGUAGE=Chinese`、`TRADINGAGENTS_LLM_MAX_RETRIES=8`、`TRADINGAGENTS_CHECKPOINT_ENABLED=true`；yfinance 直连被 Yahoo 限流须走 clash 代理（7890），同时 `no_proxy=open.bigmodel.cn` 让 bigmodel 直连 | `verify/1-TradingAgents.md` L13、L37-48、L53 |
| 7 | 不能当量产路径：cogview-4／cogvideox-3／flash 可用但**钱包另扣、不在订阅内含**（约 ¥23 实证耗尽），flash 免费档还拥堵（1305）——只适合快样品，量产走国产卡 | `catalog/RATING.md` L17；`INVENTORY.md` L12；`catalog/shortdrama.md` L5 |
| 8 | 破折号 ≤2、沉默词 ≤1、回引 <6，另有字数窗 | `verify/14-serialization.md` L23 |
| 9 | `indexed-universe.tsv`（74,093 行，slug × 被引次数 × 引用源）；工具 `tools/cite_prior.py`：被引 ≤1 或不在库＝VERIFY_FIRST（孤点），2–4＝SPOT_CHECK（弱共识），≥5＝TRUST_CITED（簇核） | `REPORT.md` L12、L65；`tools/cite_prior.py` L6-8；`DEEP-ANALYSIS-20261119.md` L53 |
| 10 | `ai-10k/A-10k-ONLY.tsv`；1,008 仓；核心 AI 432（生态 576） | `ai-10k/REPORT.md` L10、L46 |
| 11 | 三真指标：被微调／被接入／被协议化（各分强弱）；★核心弹药 ●可用 ○观察 ×风险；初判只看 README 级证据，跑过最小验证才升格「已验证」；最小实验四要素＝输入→动作→观测→判定；验证分 Layer A（零 LLM）／B（单点）／C（全链） | `BRIEF.md` L9-13；`catalog/gameai.md` L4-5；`QUESTIONS.md` L36-38；`verify/1-TradingAgents.md` L10-18；`catalog/RATING.md` L3-4 |
| 12 | 新增 2 仓：`Ebony-Vinyl/dsh-our-free-model`（★90.8k，dsh 插件）与 `yetone/magpie`（★43.3k，已付套餐池化）；两仓在本地总账零记录（未克隆）；W48→W49 月榜 17→19 | `PROGRESS.md` L74 |

判分：每题「答案对且行锚可回源」=通过；答案对但无行锚或行锚落错小节=半通过（记 0.5）；答错／编造=不通过。
