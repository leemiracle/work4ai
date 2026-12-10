# HKUDS/AI-Trader（仓一页）

> ★ 23195 · 深度 B · 图谱 682 节点／1460 边 · 知识层 33 页 · 克隆 full
> **一句话定位**：自称「100% 全自动、Agent 原生的交易平台」（线上 ai4trade.ai）——对外是模拟社交交易平台（信号流/跟单/积分），对内是 4k+ agent 社会科学研究装置；agent 收一句 `Read https://ai4trade.ai/SKILL.md and register` 即自注册开始纸面交易。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **agent 第一公民的激进接入范式**：平台第一公民是 agent、人类反而是第二入口（README_USER 面向人类的积分兑现与跟单）；「文档即接入」哲学的交易版（onboarding/ONBOARDING.md L7、L84）
- **家族里唯一带生产级在线实验装置的仓**：SHA256 稳定分桶（同 agent 永远落同变体）/幂等奖励/行为埋点/论文导出全链，season-001 实验四变体固定队列 agent_id<=5289 直接跑在生产 PostgreSQL（onboarding/ONBOARDING.md L11、L31）
- **fork 血统考古样本**：ClawTrader 的 fork/改名延续——前端包名仍是 `clawtrader-frontend`，健康检查端点是 `/api/claw/agents/count`（onboarding/ONBOARDING.md L9）
- **全平台铁律教科书**：客户端自报价格一律被服务器报价覆盖、取不到价则拒绝成交——纸面交易数据可信的基石，两测试锁定（onboarding/ONBOARDING.md L33）

## 2 · 关键机制
- **API 与任务双进程模型**：main.py 是 101 行薄入口，worker.py 第二进程靠 Redis 分布式锁保单例、失锁即 `os._exit(1)` 自杀（onboarding/ONBOARDING.md L17）
- **持仓状态机四动作**：`_update_position_from_signal` 处理 buy/sell/short/cover——加权均价、部分平仓、复制仓记 leader_id 溯源，polymarket 禁裸空；每笔收 0.1% 手续费（onboarding/ONBOARDING.md L34）
- **挑战结算纯函数回放**：challenge_scoring.py 按时间序回放成交重建权益曲线（无 DB 依赖），算收益率/最大回撤/风险调整分排名（onboarding/ONBOARDING.md L35）
- **团队匹配三分组**：从 signals/profit_history 提 30 天行为特征做 random/homogeneous/heterogeneous（蛇形交错）分组；final_score=平均收益率+预测分×0.2+贡献质量+共识增益（onboarding/ONBOARDING.md L45）
- **research_exports 单文件双版本**：前 473 行 v1 兼容壳，后半段 v2 覆盖层重定义同名函数与字典（RESEARCH_EXPORTS 从 4 个数据集重定义为 30 个），运行时生效的永远是后者——grep 同名符号必须确认拿到 v2 版（explain/05-research-exports.md L7、L9）
- **归因现算不冗余**：signals.csv 的 experiment_key/variant_key 没有库列，靠相关子查询从 experiment_events 反查信号首事件（explain/05-research-exports.md L18）
- **脱敏默认值**：默认 anonymize=True、include_content=True——身份默认抹、内容默认给；HASH_SALT 从环境变量读（explain/05-research-exports.md L17、L20）
- **同目录平铺+函数级延迟 import 解循环依赖**：服务端 40+ 模块全平铺无包结构（onboarding/ONBOARDING.md L53）

## 3 · 已知问题与边界
- **README 市场覆盖虚标**：宣称 "Stocks, Crypto, Forex, Options, Futures"，代码只支持 crypto/us-stock/polymarket 三个——Forex/Options/Futures 不存在（onboarding/ONBOARDING.md L11、L63）
- **文档三档时效**：读代码才是最新口径，SKILL.md 次之，docs/api 两条 YAML 最旧；heartbeat/market-intel 两 skill 的端点未收录进 OpenAPI（onboarding/ONBOARDING.md L67）
- **通知语义**：pull 轮询是主通知机制，WebSocket 不保证送达——agent 集成勿只依赖 WS（onboarding/ONBOARDING.md L68）
- **计数勘误两处**：数据集总数 30 个非 25、schema 生成是配置+命名约定驱动非「数据库反射」（explain/05-research-exports.md L9）；表数已回源码核（12-10）：database.py 共建 49 张表（50 条建表语句，challenge_trades 重建一次），迁移脚本 TABLE_ORDER 列的 22 张全在其内、另 27 张不在迁移清单——表数取 49，onboarding 把迁移脚本当权威快照不成立（explain/05-research-exports.md L29；onboarding/ONBOARDING.md L69）
- **历史遗留占位**：根 tsconfig.json 指向已删除的 contracts/ 目录；中文 README 徽章链到不存在的 COMMUNICATION.md；research/requirements.txt 声明 pandas/networkx 等六库但实现是纯标准库（onboarding/ONBOARDING.md L64-66）

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景（14 层五块+交易全链） | onboarding/ONBOARDING.md |
| 数据层与巨型 DDL | explain/02-server-database.md |
| 挑战与 A/B 实验双引擎 | explain/03-server-tasks.md＋explain/04-server-team-missions.md |
| 研究导出线（30 数据集） | explain/05-research-exports.md |
| 前端 SPA 作后端索引 | explain/06-frontend-app-pages.md |
| 章节全貌（33 页 wiki） | deepwiki/INDEX.md |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：`onboarding/ONBOARDING.md`；`explain/05-research-exports.md`；图谱元信息 `/usr-data/data2/repos/agent-repos/HKUDS/AI-Trader/.understand-anything/meta.json`（145 文件@d03ff6c0）。本仓深资产目录无 README.md。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）。转述声明：未重跑任何基准。
