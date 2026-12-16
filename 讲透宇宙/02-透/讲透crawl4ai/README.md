# 讲透 crawl4ai（AI 友好网页爬取 agent 库）

> 仓：unclecode/crawl4ai @**cae74b2** · 87.5k★ A 层 · Python。async 爬取/Playwright 双引擎/内容剪裁/智能分块/LLM 抽取/深度爬取/缓存/CLI+CrawlerHub 生态。
> understand 全链 2026-11-20 06:0x-09:3x（单窗+1308 一次中断恢复）。

## 全链状态表

| 环节 | 状态 | 产出 |
|---|---|---|
| prepare | ✅ | 97 文件 9 批（两轮 ignore 收敛：首轮 11 批含 .github/.claude 杂项 35） |
| 批分析 | ✅ | 9/9 四并发滚动零重派（06:0x-07:1x）：487n/1107e；file-level=批文件数全 PASS |
| merge | ✅ | assembled **490n/1108e 零悬空**（4 悬空修：3 函数补建+setup.py 前缀统一 config:） |
| layers+tour | ✅ | 14 层/16 步/97 全覆盖零重复（独立复核全绿；归层依赖边实证）；社区检测 7 社区锚定——**community_layers 自适应版首战** |
| finalize | ✅ | knowledge-graph.json **490n/1108e/14层/16步** validate 0/0，fingerprints 97@cae74b20 |
| onboard | ✅ | 8 节 7075 字/141 锚（14/14 抽验吻合；任务书 3 处被源码纠正） |
| explain | ✅ | **B 套 12 篇正位**（01-06 核心链路/07-12 策略外围）：**2069 锚 0 真坏**（anchor_verify 升级版终验：显式锚多候选回退+池宽化后全绿；早前 94.7% 坏指控系 basename 歧义假坏，已实证）。A 套 12 篇归档 `_archive-prev-run/run-a-parallel/` |
| CAPABILITY | ✅ | 五类 29 条（主会话 23+写手💎6） |
| NOTES | ✅ | NOTES-DIGEST 85 条 |

## 源码级勘误精选（全量见各 explain 篇+NOTES-DIGEST）

1. **import 即 NameError**（01 篇，主会话独立坐实）：async_webcrawler.py:7 只导入 `Optional, List` 而 `Union[` 运行时求值 4 处——Python ≤3.13 不可导入，pyproject 却声明 ≥3.10。
2. **browser_mode "cdp" 幽灵**（onboard，主会话独立坐实）：docstring:945 教传 "cdp"、代码:1180 比较 "custom"——传 cdp 静默落 dedicated。
3. **legacy 断链死代码**：legacy/ 下五条相对导入目标全不存在（重构迁入未改路径，批 1/5/9 三次独立撞见）；仅 database.py 可独立导入。
4. amazon crawler `json` 未 import（错误路径必 NameError）+成功路径硬编码占位。
5. crazy.py 作者自述实验件（重名类+BloomFilter 玩具+numpy 依赖，零消费）。
6. `nl.toknize` 拼写 bug（chunking_strategy.py:122 一调即炸）；`<<goael>>` 哨兵不匹配（c4a_compile.py:347）。
7. LXML 过滤器自称 drop-in 但缺 preserve_classes/tags 两参（静默丢语义）；ignore_cache 形参被无条件覆盖。
8. 双 dispatcher run_urls 参数序相反（L374 vs L762），靠关键字调用调和。
9. stdlib `types` 与包内 types.py 同名碰撞（scanner 假阳，批 2 剔除）；model_loader.py:5 自 import 怪味。
10. PDFCrawlerStrategy 纯占位（真身 PDFContentScrapingStrategy）；ProxyConfig 同名异类×2（shim vs 真身）。

## 双实例说明（2026-11-20）

~~两套并存公告~~ **终裁已执行（09:4x）**：driver 主会话合并裁决——B 套（01-utils/02-双配置巨头…任务书命名）正位、A 套（爬取门面/双配置巨类…）归档保留；「94.7% 坏」为 basename 多候选歧义假坏（utils.py 仓内 4 处/__init__.py 遍地），anchor_verify 当日三次升级（显式锚多候选回退+池宽化）后 2069/2069 全绿。裁决书在 _archive-prev-run/run-a-parallel/MERGE-VERDICT.md。

## 产物索引

- 图谱：仓内 `.understand-anything/knowledge-graph.json`（+PROGRESS.md 台账/NOTES-DIGEST.md/onboard-input.json）
- `onboarding/ONBOARDING.md`——8 节
- `explain/`——01 utils 工具枢纽 · 02 双配置巨头 · 03 async_webcrawler 编排核心 · 04 浏览器线 manager/profiler · 05 content_scraping 抓取策略 · 06 extraction LLM 抽取 · 07 content_filter 剪枝过滤 · 08 chunking 智能分块 · 09 deep_crawling 深度爬取 · 10 dispatcher 并发派发 · 11 c4ai_script 领域脚本编译器 · 12 vendored 与生态线
- `CAPABILITY.md`——29 条五类


## explain 双实例合并裁决（2026-11-20 09:4x 终局）

explain 目录曾两套 12 篇并存（并行线 08:47-55 先手+driver 会话组 1/2 09:00-3x）——终裁：**B 套（任务书命名）12 篇正位**（锚密度 668+2069 终验 0 真坏+勘误 15+ 条），A 套完整归档 `_archive-prev-run/run-a-parallel/`（含 MERGE-VERDICT.md 裁决书），未删任何文件。onboarding 亦为双实例手术合流版（8 节 7382 字 110 锚）。
