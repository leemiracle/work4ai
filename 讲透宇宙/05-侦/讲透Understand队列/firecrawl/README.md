# 讲透 firecrawl（队列 driver #7 · 2026-11-21）

> firecrawl/firecrawl @8e7e588（2026-11-17）· 202953★ · 网页抓取与结构化 API 平台（TS 主体+Rust native+Go 微服务）
> understand 全链：图谱在仓内 `.understand-anything/knowledge-graph.json`

## 状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| 裁剪 | ✅ 945→737 文件（裁 9 语言 SDK 生成物群+test-site/siem/local/examples） | `.understandignore` |
| prepare | ✅ 42 批/737 文件 | batches.json |
| 批分析 | ✅ 14 组 worker 零事故（**TS scanner 健康仓**——788 条 100% AST 确认） | 42 批产物 |
| merge | ✅ 3135n/7400e **零 drop** | assembled-graph.json |
| layers/tour | ✅ 16 层/15 步/759 全覆盖 | layers.json/tour.json |
| finalize | ✅ 双 validator 0/0+fingerprints 737@8e7e5887 | knowledge-graph.json |
| onboarding | ✅ 8 节 12244 字符/63 锚（口径修正两处） | onboarding/ONBOARDING.md |
| explain | ✅ 12 篇 58312 字符/401 锚（204 全界内零坏） | explain/01-12 |
| **能力卡** | ✅ CAPABILITY 25 条（a6/b5/c4/d4/e6）+**9/10 直列 9（队列最多）** | CAPABILITY.md+CAPABILITY-SKILL-CANDIDATES.md |

## 勘误清单（精选）

1. **truncatedHandoff 非 Range 续传**：整文件重新直连下载+头 64KB/尾 4KB 双窗口字节续接验证+灰度百分比（truncatedHandoff.ts:151/90）
2. **RabbitMQ 双角色辨析**：NuQ 中是通知/预取传输非作业真源（PG 行锁/FDB 键才是——50s 消息过期注释"DB 是真源消息只是提示"）；siem 的 RabbitMQ 是审计真源（跨篇反转）
3. **"PubSub+PG 双写"不实**：API 进程内只写 PubSub 单通道（"Pub/Sub is the store of record"），PG/ClickHouse 双仓在下游 ClickPipes
4. redis 三重叙事脱节（目录名/app 名 firecrawl-dragonfly/实际引擎 redis:8.8.3）；go.mod 两处 replace 锚点不一致（差一周）
5. **mock 图谱孤岛结构性现象**（fixture 保留而 *.test.ts 裁剪——消费链断裂入 notes）；napi-rs 模板残留（Yarn 1.x 指引 vs Yarn 4）；_FO 非 _F0 源码拼写
6. nuq-fdb 实八文件（barrel 汇出五模块）；三层边界精确实测 751/464/146；firebill 2100 次误告警事故复盘（:407）
7. **fn:/cls: 前缀坑图谱级坐实**：2246 function 节点仅 200 calls 边（对照 imports 密度 4.8/文件）——中间批丢弃已静默发生

## 深读发现精选

- **引擎竞速瀑布**：15 变体+WaterfallNextEngineSignal 控制流信号（非故障）
- **NuQ 自研 FDB 队列**：keyspace tuple+位掩码 flags+lease/stall+sweeper 选主
- **SSRF 双层防御**：dispatch 拦截器+socket 级 TOCTOU 终裁（safeFetch.ts:49/:117-133）
- **canonicalize 同源性防线**：本地黑名单与 Web Risk 必须共用（否则 IP 十进制绕过）
- **FF1 格式保留加密**：NIST SP 800-38G 零依赖实现（radix 32+AES-128）
- **设计论证注释考古六金矿**（FNV cohort/tokio OOM/lockdown/FDB 分块/tinyvec/DFS 文档序）
- **fail-open vs fail-closed 四对镜像**（伤害可逆性判据）
