# 讲透 UCCL（多厂商 GPU 统一集合通信库）

> 仓：/usr-data/data2/kylin/uccl @**30cd98a** · NVIDIA CUDA/沐曦 MACA/天数 CoreX/海光 DTK 四栈统一集合通信库，C ABI 三前缀 nccl*/mccl*/uccl*，域内原厂直转+跨域自建 xplane。
> 一轮 2026-11-19 @2749cb7（243n/496e）→ **二轮同日 @30cd98a（L874 bug 修复触发增量重跑）→ 266n/626e/15 层/16 步**，全产物按新基线刷新。

## 全链状态表

| 环节 | 状态 | 产出 |
|---|---|---|
| prepare（scan+import-map+batches） | ✅ | 66 文件 9 批（.understandignore 裁 /tests/ /docs/ /infra-analysis/） |
| 批分析 | ✅ | 9/9 批零重派：239n/496e（worker #include 重扫+盲区补齐，imports 1:1 对账多批全过） |
| merge | ✅ | assembled-graph 243n/496e 零悬空（前缀错位 9 修回+4 函数节点补建+5 calls 回补） |
| layers+tour | ✅ | 15 层/15 步/66 文件全覆盖零重复；**社区检测（Louvain 10 社区）两轮交叉校验驱动归层微调** |
| finalize | ✅ | knowledge-graph.json **243n/496e/15层/15步** validate 0 issues 0 warnings，fingerprints 66@2749cb73 |
| onboard | ✅ | onboarding/ONBOARDING.md 6000 字 8 节 31 锚（初稿 8804 压缩收敛） |
| explain | ✅ | explain/ 12 篇（01-12）合计 ~48k 字符/130 锚全量终验 **0 真坏**（4 处跨仓 PyTorch 引用合法）；**PageRank Top15 客观选篇**全映射 |
| CAPABILITY | ✅ | CAPABILITY.md 五类 31 条（💎 写手增量合并）+ CAPABILITY-SKILL-CANDIDATES.md（9/10 直列 3 条） |
| **bug 修复（追加轮）** | ✅ | 勘误 1 已闭环：L874 判据反转修复+childMain4 补 RD 段（红→绿→ci-local ALL GREEN）→ **commit 30cd98a**（2026-11-19） |
| 实践记录 | ✅ | PRACTICE-RECORD.md 十字段+八问 |
| **二轮 @30cd98a** | ✅ | 同日增量重跑：9 批（总控）→merge **266n/626e 零悬空**（3 补建+上轮人工资产 56 节点搬回）→15 层/16 步独立复核→finalize 0/0+fingerprints 66@30cd98a2→ONBOARDING 6448 字 42 锚→explain 12 篇全重写校准（**L 式锚补充终验合计 121 锚 0 真坏**）→CAPABILITY 38 条 |

## 产物索引

- 图谱：仓内 `.understand-anything/knowledge-graph.json`（+NOTES-DIGEST.md 73 条/PROGRESS.md 台账/onboard-input.json）
- `onboarding/ONBOARDING.md`——8 节：定位/七层架构/ncclAllReduce 旅程/机制深潜/构建 CI/远程矩阵/坑勘误/第一周路径
- `explain/`——01 类型契约 · 02 core 编排 · 03 provider 装载 · 04 混合域算法 · 05 wire 协议 · 06 bootstrap/KV · 07 设备与拓扑 · 08 三前缀门面 · 09 xchan/ibv 传输 · 10 GPU 归并 kernel · 11 工具链与 CI 门 · 12 远程实验矩阵
- `CAPABILITY.md` + `CAPABILITY-SKILL-CANDIDATES.md`——能力提炼（处理仓库=提升自己）

## 源码级勘误精选（全量见 NOTES-DIGEST/各 explain 篇）

1. **真 bug（已闭环）**：`src/xplane/coll_mixed.cpp:874` syncUser 判据写反（`!= ucclSystemError` 应为 `!= ucclSuccess`，同构 L694/L823 对照）——explain 04 篇发现+主会话独立核实+TDD 红绿+ci-local ALL GREEN → **commit 30cd98a 已修**。二轮 04 篇含完整 bug 脉络（对照孤立差异法/测试矩阵漏格根因）。
2. 身份帧 230B→**308B**（proto_v3.h:43，M1/M2/多 QP 三次尾追，protoVer 不变）——引用旧口径的文档全需更新。
3. AGENTS.md:36/39 引用的 docs/SOURCES.md 与 docs/ADR/ **盘上不存在**（悬空引用）；README "D1-D23" 实为 D1-D27、目录漏 router.cpp。
4. `tools/vendor_probe.md:17-18` 声称 UCCL_INFO_JSON=1 输出 JSON——uccl_info.cpp 全文无此分支（文档/代码漂移）。
5. mixed22.sh:8 注释称 UCCL_KERNEL_LIB_A/B 分端指定，代码 L39 只透传统一 UCCL_KERNEL_LIB。
6. `NCCL_VERSION_CODE` 打包 (2,28,0) 非注释的 2.28.9——冻结的是 API 形状，版本号运行时透传原厂实测。
7. placeholder.cpp 构建外孤儿（add_library 未收录+零消费者）；device_cuda_family.cpp:4 冗余 include（零日志宏调用）。
8. kvstore.cpp:17 resolveHost 与 net_help.h ucclResolveHost 双实现演化债（新代码应走后者）。
9. ncclAlltoAll 符号拼写是小写 to（nv 面）vs mcclAllToAll（大写 T）——两门面拼写差。
10. tree-sitter C/C++ 盲区七类全实证（纯声明头/宏两段式/条件编译/void* 线程主函数/extern "C" 块/指针返回型/普通导出函数）——understand 流水线 C/C++ 派发模板资产。

## 二轮新勘误精选（@30cd98a，onboard/explain 写手💎，主会话独立抽验 4/4 成立）

11. **mixed22.sh 口径污染（重要）**：L2 头注宣称「2+1+1 三域三栈、三厂商同场」，runRank L43-47 实为 .14×2+.11×2——**沐曦从未参与**，L51 读 C 节点 r3.log 必空；引用该脚本结论必须按 2+2 双域双栈口径。
12. README「沤曦」错字×3（L3/L41/L95，应为「沐曦」，字节级验证）；router.cpp:L4 注释定标 7.86 vs L18 代码 8.32；nccl_compat.h:8 ABI 基线 22800 与 :18 打包口径 22809 矛盾。
13. bootstrap.cpp L30-35 三段注释互相打架（20ms/次 2s-10s vs 代码 retries∈[100,6000]×10ms=1s-60s vs 120s 口径）——以代码为准，连接上界按 60s 预期。
14. AGENTS.md:L39 悬空引用 docs/SOURCES.md **上轮记过至今仍在**（真身 docs/specs/2026-11-05-uccl-design.md:253 附录 A）；旧版 explain「14 脚本」实为 13。
15. proto_v3.h:L9 注释 230B 化石（真值 L43 常量 308）；bootstrap 版本协商纪律（protoVer 点名拒绝根治 kccl 互等死锁）见 06 篇。

## 字数口径

一轮：ONBOARDING 6000/explain 2988-5431（不计空格字符）。**二轮**：ONBOARDING 6448（8 节 42 锚，超上限 7.5% 取舍保内容）；explain 12 篇 3958-4958（组 2 超 4800 上限 1.3%-3.3%，在系列漂移先例区间）；锚验收口径=anchor_verify 全量（38 冒号式）+**L 式锚补充验证器（83 个，正则盲区补齐）**，合计 121 锚 0 真坏（5 非本仓锚均合法跨仓引用/IP 误报）。
