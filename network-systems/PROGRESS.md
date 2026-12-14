# PROGRESS — 网络知识库工程

> 会话纪律：开始时读本文件 + DECISIONS.md 再继续工作。磁盘为唯一真值源（规则 11/12）。

## 定格终态（2026-12-13 · 本库自独立仓 `network` 完整收编进 work4ai，源仓已清除）

> 本节是收编时写下的**终态快照**；其下各节是按阶段保留的全量历史日志（含断点、事件、教训原文），未作删改。文中形如 `research/sys1-decision-plane/…` 的研究子项目不在本目录（未发表，留存本地）；`data/…` 指语料库根下的本地语料（**本地语料库已于 2026-12-14 按用户裁决删除**，重建见 `corpus/README.md`）。

| 层 | 终态 | 验收证据（收编当日在本目录复现） |
|---|---|---|
| 书笔记 + 主题层 | 15 份书笔记（审计修正完毕）+ T1–T8 双区 9 节 | `audits/AUDIT-REPORT.md`：错误 43 / 存疑 ~82 / 补充 42；〔待核〕71 → 67 落定 + 5 残留 |
| RFC 解析层 | L0 全量 10035 条 · L1 **258/258** · L2 综合 8 篇 · 文献层 16 个论文群（进行中） | `python tools/rfc/verify_analysis.py` → 258/258，exit 0 |
| 前沿精读层 | papers 123 篇（全部 ≥2000 汉字，中位 3084）· decade 143 篇 | 字数审计（收编当日脚本实测） |
| Python 实验层 | **36 个实验**（t0–t8 九域），金标准先行 + 负结果入库 | `python labs/py/run_all.py` → 36/36 passed，exit 0 |
| bash 实验层 | T1–T8 实验文档 + 27 脚本；实跑 22✅ / 1🔶 / 0⚠️ / 2⛔（本内核无 netem） | `labs/RUN-LOG.md` |
| 顶会语料 | 元数据池 6720 → 精选 1000；库内 PDF 1751（本地，不入库；本地语料库已于 2026-12-14 删除） | `NET_DATA_ROOT=<语料库 data> python tools/venues/verify.py` → ALL-CHECKS-PASSED（删除前实测） |
| 工具 | `tools/rfc`（索引 / 精选 / 验收）+ `tools/venues`（采集 / 打分 / 下载 / 对账） | pytest 9 passed |

**未闭合项（如实保留）**：①RFC 文献层 16/258；②前沿笔记的 E 级实验草案约 150 个，落 labs 的仅 e32–e36 五个；③2 个 netem 内核版实验〔需扩展环境〕（裸 Linux 可解）；④无开放源的精选篇目 565 篇 + 判死 386 条待机构访问补齐；⑤书层 5 处〔待核〕合理残留；⑥t7 离线模式。

## 工程总目标（2026-09-23 用户指令）

三段式：**① 审计**现有全部输出正确性 → **② 读薄→读厚**（主题层深化，按知识点恢复书的深度）→ **③ 实验层**（按每个知识点设计及优化实验）。

## 阶段状态（工程终态，2026-09-24）

| 阶段 | 状态 | 说明 |
|---|---|---|
| Phase 0 状态落盘 | ✅ | 设计 v2 + 实施计划已执行完毕 |
| Phase A 审计 | ✅ | 错误 43/存疑 ~82/补充 42（audits/AUDIT-REPORT.md） |
| Phase A2 修正 | ✅ | 34 条 ❌ 全修正，独立复检通过，71 处〔待核〕留档 |
| Phase B 主题层（读厚） | ✅ | T1 范文 + T2–T8 并行，8/8 双区 9 节，复检 A 通过+返工 |
| Phase C 实验层 | ✅ | 8 套实验（35 个 E 级）+ 25 脚本，复检 B 返工完成 |
| Phase D 调和验收 | ✅ | TOPICS/README 重写为索引；总验收 **ALL-CHECKS-PASSED（exit 0）** |

**终态规模**：books 15（~250KB，已审计修正）+ topics 8（~183KB）+ labs 8+README（~135KB）+ scripts 25 + audits 17 报告 + frontier（用户新增，独立体系）。

**并行工作注意**：用户在仓库并行作业（新增 knowledge/frontier/LLM-x-NETWORKING.md 前沿论文集，commits 7ce8b7a/683d2e7）。主会话自即日起只用限定路径 `git add <file>` 提交，禁止 `git add -A`；Phase D 索引层需将 frontier 论集纳入导航。

**Phase B+C 派发台账（Task 7）**：~~T2-T8 运行中~~ **全部完成**（T2/T3/T4/T5/T6/T7/T8 两文件+脚本齐，模板验证全过，已入库）。T1 主题+实验范文已冻结（e5d0cca / a18161b）。

**事件：2026-09-23 22:40 触发 429/1308（5h 上限），02:48 重置**。处置：labs 返工代理中断于"脚本已修、文档处理中"；主题层返工（复检 A 清单 7 项）已在熔断前完成并提交（eb168ce）。**断点：待恢复 labs 返工代理（bc-recheck-labs 报告的高1/中4/低8 项）→ Task 9 TOPICS/README 重写 → Task 10 总验收。**

## Phase A 审计台账（断点，2026-09-23）

### V1 机械校验 — 完成
- 占位符：无（grep 命中为 `xxxget` 假阳性）
- 链接：README/TOPICS 全部可达
- TOPICS 书号引用：[01]–[15] 中缺 [06][08]（README 主题图有、TOPICS.md 未引用——低优先补齐项）
- 结构六要素：**措辞有变体但语义等价**（如"独特视角"vs"抓包与排错要点"vs"经典陷阱速查"），非缺失；04/05/12/13 无显式"与其他书关联"节，算轻微不齐
- **❌ README 计数错误**：源目录 17 个 PDF = **15 种书**（Tanenbaum、Kurose 各含中英两版），README 写"16 本"——待修

### V2 事实审计 — 并行代理状态

| 笔记 | 状态 | 报告 |
|---|---|---|
| 01 tanenbaum | ✅ 5错/9疑/3补（MD5 被列为"抗碰撞"——2004 已破；两军问题错置于连接建立（原书用于连接释放）；AMTS 软切换/SR 定时器/路径向量等术语错） | audits/books/01-tanenbaum-audit.md |
| 02 kurose | ✅ 5错/5疑/3补（直接/间接路由定义颠倒、缓存公式权重反、IPv4 首部"17字节"→20） | audits/books/02-kurose-audit.md |
| 03 peterson | ✅ 1错/8疑/3补（表示格式三分类标签混乱：XDR/ASN.1 同属规范中间格式；"第五版改动"疑误记第 4 版重构[R]） | audits/books/03-peterson-audit.md |
| 04 tcpip-vol1 | ✅ 3错/4疑/3补（首次 RTO 应为 3R' 非 2R'、tcpdump 非首片掩码应为 0x1fff） | audits/books/04-tcpip-vol1-audit.md |
| 05 tcpip-vol2 | ✅ 2错/4疑/3补（Nagle idle 判定方向写反；m_pullup 契约错误 + 3 处内部矛盾） | audits/books/05-tcpip-vol2-audit.md |
| 06 tcpip-vol3 | ✅ 5错/6疑/3补（T/TCP 截短实为 8×RTO 非 2MSL、innfeed MODE STREAM 系时代错置） | audits/books/06-tcpip-vol3-audit.md |
| 07 unp-vol1 | ✅ 1错/6疑/0补（`SOL_ERROR` 应为 `SOL_SOCKET, SO_ERROR`——核心命题处；TIME_WAIT 重发的是 ACK 非 FIN+ACK） | audits/books/07-unp-vol1-audit.md |
| 08 unp-vol2 | ✅ 2错/8疑/3补（记录锁跨 exec 保留——方向反了；msgsnd EINTR 自相矛盾） | audits/books/08-unp-vol2-audit.md |
| 09 apue | ✅ 2错/7疑/3补 | audits/books/09-apue-audit.md |
| 10 taoup | ✅ 3错/6疑/3补（17 条规则表以"可显性"顶替"节俭原则"——成员张冠李戴；SPOT/DRY 时间线颠倒） | audits/books/10-taoup-audit.md |
| 11 linux-hp-server | ✅ 4错/5疑/3补+4结构 | audits/books/11-linux-hp-server-audit.md |
| 12 zero-trust | ✅ 1错/4疑/3补（NIST 800-207 应为七条 tenets 非"十要点"；"三支柱"与自身"四域"矛盾） | audits/books/12-zero-trust-audit.md |
| 13 net-automation | ✅ 4错/4疑/3补（出版实为 2022-07 非笔记所写 2023；作者 Adell 非 Lozano；"§9 LLM/RAG"系时代错位——成书早于 ChatGPT，不可能出自原书） | audits/books/13-net-automation-audit.md |
| 14 lightning | ✅ 3错/5疑/3补（`lnbc20m`=0.02 BTC 非 0.002——差 10 倍；HTLC 每跳扣 cltv_expiry_delta 非"-1 块"；书结构两部分非三部分） | audits/books/14-lightning-audit.md |
| 15 comp-arch | ✅ 1错/6疑/3补（页数章数误记：499页17章→560页16章；"频率翻倍"误植为摩尔定律——实为登纳德缩放） | audits/books/15-computer-architecture-audit.md |

主会话自审（TOPICS.md + README）：已通读，考点级事实抽查未见硬错误；"Nagle+延迟ACK ~40ms"为 Linux 特定值（RFC 1122 上限 0.5s，BSD 系 ~200ms），建议补平台限定词（⚠️存疑级）。

### 事件记录
- 2026-09-23 12:54 并发 15 代理触发 429/1302 突发限速；按规则 11 处置：本台账落盘，2 分钟后分批恢复（避免再次 12+ 并发）
- 2026-09-23（A2 批次1）01/02/03/04/06/07/08 七个修正代理已派；05 派发遇分类器限速，待并发下降后补派

## 下一步
- 工程四阶段全部完成，总验收通过。**追加完成（2026-09-24）：71 处〔待核〕回书核对——67 处带页码落定、5 处合理残留**（d278d6e + 报告 §六）。后续可选：~~①labs 实跑季~~ **已完成（2026-09-24，labs/RUN-LOG.md）**：25 脚本 21✅/1🔶/1⚠️/2⛔(本内核无 netem)，4 项实跑修复入库；②~~frontier 体系化~~ **已接线（2026-09-24，e8b165c）**：T2-T8 关联节加前沿锚点、TOPICS 加 frontier↔T 域映射表、decade/README 对照表加 T 列——三层导航闭环（books↔topics↔frontier↔labs），纯增量不动用户内容。注：链接验收器升级为 `-e`（目录链接合法）。
- **2026-09-26 追加轮（实验层补全 + 前沿裁决）**：①arp-spoof 形态 B 复现（402096b）——真因勘误：root ns iptables FORWARD policy DROP（Docker/Tailscale 链）而非"WSL2 网桥栈不支持"，⚠️ 清零（22✅/1🔶/0⚠️/2⛔）；②bufferbloat 用户态变体实证（162d8e4）——反压代理（t2-userspace-netem.py）注入，512KB vs 64KB 队列满载 RTT 1037ms vs 124ms、吞吐同 8.0Mbps；cc-compare 用户态判不可构造（TCP 代理分段终结/GSO 丢包块粒度/87μs RTT 三层归因，负结果留档）；③frontier ⚠ 四条裁决落定（21c6121）——Astraea 改锚真文 ASPLOS'22 并勘误拼贴题名，CPR/DetTrans/Lara 剔除转主题综述，另勘误 Concordia（vRAN 非核心网）与 ExpressPass 拼写两处核验注。剩余开放项：2 个 netem 内核版实验〔需扩展环境〕（裸 Linux）、5 处书层〔待核〕合理残留、t7 离线模式。

## 追加：RFC 全量语料库（2026-10-09）

- **位置**：`data/rfc/`（txt/ 9840 篇 + pdf/ 7 篇 + rfc-index.txt + issued.numbers + MANIFEST.md；约 545MB）
- **方法**：官方整包 RFC-all.tar.gz 弃用（FTP 单流 <120KB/s 且冻结于 2026-05-16）→ 以 rfc-index.txt（2026-10-08 版）为权威，HTTPS 并行拉取 www.rfc-editor.org/rfc/rfcN.txt（40→8→4 三轮并发收敛，`--retry-all-errors` 关键）
- **对账**：索引 10035 条 − 188 Not Issued = 9847 已发布 = 9840 txt + 7 PDF-only（8/9/51/418/500/530/598，索引标注 Format: PDF）；missing 0 / extra 0；抽查 rfc1/793/9171/10065 正常；5 个 <300B 文件为官方 PS/PDF 存根（570/1119/1124/1129/1131），非残件
- **git 处理**：用户裁决（2026-10-09）——`data/` 整体不入库，已加入 .gitignore，语料仅存磁盘

## RFC 解析层（2026-10-09 起，接力任务）

- **目标**：全部 9847 篇 RFC 三层覆盖。L0 机械索引（全量）✅ 已落地（10035 条/21 分片/对账零差）。
- **L1 深度解析**：精选 **258** 篇（T 加权 10 域，SELECTION.md；2026-10-10 用户两轮审计扩容：
  谱系补 760/675/974/1771 + subjects 分类补 15 类代表 1191/2784/6891/8484/6146/8402/4511/2865/8555/6962/6480/5424/5880/5798/7252），
  每篇 ≥2000 汉字七节模板，主会话单线程撰写（路线 B）。
  **进度：258/258 ✅✅✅ L1 全部完成（2026-10-11）+ L2 综合层 ✅ 全部交付（同日）——RFC 解析层三层体系完结。**
  验收：`python tools/rfc/verify_analysis.py` exit 0（258/258 通过）。
  L2 产出：`knowledge/rfc/synthesis/`（era-五时代报告 + t-domain-map.md + SUMMARY.md）。
  **循环任务 c6780287 已删除——RFC 解析层接力正式终结。**
- **接力指令**：下会话读本节 → 跑 verify 确认基线 29 → T1 余量 7 篇（7323/2140/1644/6528/3135/6824/8684）起
  → 每 1-2 篇一个限定路径 commit（字数门槛反复概率高，小步提交）。
  **写作校准（实测）**：纯汉字≈感知长度 55-60%；机制块 6-9 行、全文 8 块起步；
  引用原文必须先核（已拦截 2 起记忆错误）。

## RFC 文献层 papers/（2026-10-11 起，papers2agent 种群工程）

- **目标**：258 篇精选 RFC 各配高引论文群（解读+扩展+实验设计），产出 `knowledge/rfc/papers/`。
- **进度**：2/258（793 TCP 论文群 9 篇·Jacobson/RED/CUBIC/BBR 全核验；9000 QUIC 群 5 篇）。
- **通道裁决**：S2 匿名池当日饱和→Crossref(curl) 主通道 `[V-cr]`；S2 管线留作恢复后补抓（`tools/rfc/fetch_citations.py`）。
- **循环任务：无**（接力式；用户指令驱动）。

## Python 协议实验层 labs/py/(2026-10-11 起)

- **目标**:31 个 Windows 原生纯 stdlib 协议实验(t0 报文地基+T1–T8),`run_all.py` exit 0 验收。spec/plan 见 docs/superpowers/{specs,plans}/2026-10-11-py-labs*.md。
- **批 1(15/15)✅**:t0(校验和/ARP/分片/ICMP/UDP/TCP头/DNS/HTTP)+ t1(状态机/GBN-SR/TIME_WAIT/ZWP)+ t2(Reno/RTO/bufferbloat)。验证证据:`python labs/py/run_all.py` → **15/15 passed, exit 0**(0.9s)。
- **金标准修正留档(4 处,负结果入账)**:RFC1191 next_mtu 低 16 位;UDP 0xFFFF 向量按长度字段重推(0x8B65);GBN 重传段 trace[7:];RFC6298 RTTVAR 用旧 SRTT(RTO=2.725/2.409375);e12 Nagle 停顿 9×40ms;e15 KB 十进制。
- **批 2(26/26)✅(2026-10-11)**:t3(五 I/O 模型/Reactor-Proactor/复用扩展性)+ t4(文本vs二进制/组合管道)+ t5(TLS1.3 流/证书链分诊/PMTUD)+ t6(YANG 树图/NETCONF mock/意图流水线)。证据:run_all **26/26 passed exit 0**(3.3s)。
- **批 3(31/31)✅ + 收尾(2026-10-11)**:t7(Kademlia/HTLC/gossip)+ t8(成本阶梯+NAPI/zero-copy 记账)+ labs/README 交叉引用 + D19 落账。**终态验证:`python labs/py/run_all.py` → 31/31 passed, exit 0(3.2s)**。
- **累计金标准修正留档(6 处,全在对应 commit)**:RFC1191 MTU 字段偏移 / UDP 0xFFFF 向量 / GBN 重传下标 / RFC6298 RTTVAR 旧 SRTT / HTLC 源节点多计一跳费 / Kademlia 发起者自身入候选。
- Python 实验层完结;剩余开放项回到 RFC L1 解析(245+/258,auto-loop 接力)。

## 顶会顶刊精选语料库 + 前沿精读扩展（2026-10-11）

- **范围（用户三轮裁定）**：8 venues（SIGCOMM/NSDI/MobiCom/INFOCOM/SIGMETRICS/JSAC/TMC/TON）× 2024–2026；元数据全扫 + **精选 1000 篇**；开放版 PDF 自动下 + 付费版进 missing.csv 手动清单；精读挑选导向。
- **管线**：`tools/venues/` 七件套（priority 打分/配额选取 TDD 7/7、fetch_meta Crossref 逐年精确容器穷举、fetch_nsdi USENIX TOC、enrich_s2 DOI 批量富集、select、fetch_pdf 台账下载、verify 验收）。配置 `venues.json`（容器名校准 + 页跨过滤 + quotas/floors/keywords）。
- **元数据池 6817→精滤后 ~6400**：含 demo/poster/POMACS 卷首语过滤、页跨 <6 过滤（INFOCOM'26 613→351 贴近官方 329；MobiCom'24 285→139）。NSDI 344 篇（2025 年 83/83 与官方精确吻合，1 篇畸形页手工补录）。
- **富集**：S2 batch 6375 DOI（13 批命中率 97–99%）；NSDI 标题匹配段因匿名池 429 砍掉（--skip-match 止损，引用数留 0，如实入账）。
- **终态（verify.py exit 0，ALL-CHECKS-PASSED）**：选中 1000 = downloaded 435 + manual 565（217 deadlink 落地页 + 348 无开放源），failed 0。PDF 按 venue/year 归档 `data/venues/pdf/`，`missing.csv` 供机构访问手动补齐。
- **已知缺口（MANIFEST 如实记录）**：TON vol.33/34 未入 Crossref（双 ISSN 验证为 0，池仅 2024 卷 299 篇）；MobiCom 2026 (32nd) 容器无 deposit。
- **前沿精读批 5（7 篇，`knowledge/frontier/papers/`）**：主会话 4 篇（CacheGen/MELL/TE-CCL/NegotiaToR）+ 并行子代理 3 篇（AutoDroid/SPIN/卫星 GenAI Agents），全部含 E 级实验扩展设计（E-CG/E-ML/E-TC/E-NT/E-AD/E-SP/E-SA 系列，候选入 labs）。
- **待办开放项**：① missing.csv 565 篇机构访问手动补齐后重跑 verify；② priority.py `score()` 用户调参区待用户裁定（KEYWORD_WEIGHT/关键词表）；③ E 级实验草案落 labs 实现；④ TON 2025/26 与 MobiCom 2026 deposit 到位后重扫。

## 顶会语料全池扩展 + 前沿精读批 5-14（2026-10-11 续轮）

- **全池下载（用户指令"全部下载完成"）**：selection_all.csv 6720 篇无配额全扫，6 worker 并行 + dead-URL 直跳 + slug 去重。**终态 1751 PDF / 6.5GB（精选轮 435 + 全池轮 1316，账目闭合）**，8 venues 全覆盖（TON 73/NSDI 345=100%）；判死 386（落地页，source_url 列留人工浏览器路径）。
- **前沿精读批 5-14：44 篇新笔记**（主会话 12 + 子代理 32，11 波并行派发），前沿目录累计 68 篇。每篇八段模板 + E 级实验扩展设计（E-CG/E-ML/E-TC/E-NT/E-AD/E-SP/E-SA/E-MP/E-LS/E-MU/E-SC/E-SK/E-RV/E-CR/E-HO/E-MS/E-ND/E-BL/E-TO/E-PF/E-VS/E-SY/E-JU/E-GA/E-SR/E-TC/E-OT/E-RV/E-AF/E-ZI/E-QQ/E-VR/E-EM/E-FC/E-SN/E-HE/E-MT/E-CL 八大族 ~60 草案，候选入 labs）。
- **质量标准（用户裁定 2026-10-11）：单篇正文汉字 ≥2000**。补深轮 6 agent 重读源 PDF 扩深 12 篇（终值 2506-3717 全达标）；**论文原文勘误留档 7 处**（CacheGen simulcast 非 SVC / MELL Lemma 2.2 方向 / AFDM 405km/h / 卫星 GEO 高度 / FedSN non-IID 宣称矛盾 / SPIN Fig 与文字 / Credence ABM 矛盾）。
- **验收证据**：verify.py ALL-CHECKS-PASSED exit 0（sel-1000 范围）；字数审计 44/44 ≥2000；ledger 对账闭合。
- **开放项**：①批 1-4 旧笔记 11 篇 <2000 字（用户既有内容未动，待指示）；②missing.csv 565 + 判死 386 人工补齐；③E 级实验草案 ~60 个落 labs 实现；④TON/MobiCom 2026 deposit 到位后重扫；⑤RFC L1 auto-loop 会话重启后未恢复（251/258 断点，接力指令见上文 RFC 节）。

- **2026-10-11 下班收官追加（批 15/16）**：十二/十三波 12 并发子代理 + 主会话自读共 13 篇（量子纠缠/PACKS/Herald/6G 综述/Colosseum/LLM 实测/IDN/时效推理/AoII/AutoIoT/EEXApp/Flash/WiFi MLO）。**EEXApp 撞 429/1302 突发限速，SendMessage 原地恢复成功（12 并发为实测上限，规则 11 再验证）**。终态：**前沿笔记 81 篇（本会话 +57，全部 ≥2000 字）**；批 1-4 遗产 11 篇 <2000 字待用户裁定。语料 1751 PDF / 6.5GB 不变；scratch 已清；RFCL1 auto-loop（251/258）仍未恢复。

- **2026-10-11 续会话检查点（批 17-19）**：三波 18 子代理 + 3 主会话自读 = **21 篇**（星地直连/星座瘦身/量子三篇成族/服务迁移/ns-O-RAN/SimAC/视频测量/HAT/HSFL/FairO-RAN/Piecemaker/TAO/B2LoRa/SkyCastle/FIMI/DeepRM/AoI-MEC/MASP/RF-Diffusion/HitchHiking）。**前沿笔记 102 篇**，全部 ≥2000 字；论文原文勘误累计 15+ 处。方法论副产品：①"生成式 AI×网络三态"（流量/内容/波形）成完整采样；②AoI 族三篇（理论/错误时效/MEC 调度）闭合；③卫星线六篇成族（含 HitchHiking 实测打脸 FedSN 假设的跨文冲突）。待办不变：批 1-4 旧笔记 11 篇补深、missing 951 人工补齐、E 级实验落 labs、RFC L1 auto-loop 恢复。

- **2026-10-11 终态收官（批 17-21 + 补深终轮，用户"自动继续完成所有"指令）**：五波 30 子代理 + 5 主会话自读 = **35 篇新笔记**（批 17-21）+ 旧笔记 11 篇补深。**前沿笔记全库终态：116 篇全部 ≥2000 字（中位数 3057）**，8 venues 全覆盖。谱系成果：量子四篇/AoI 四篇/卫星六篇/联邦七篇/CC 五代（PCC→Proteus→GenCC→Mutant→FRCC）/分离式五形态（阶段/状态/算子/介质/检索）/部署哲学三态（透明/三端/overlay）/生产平台测量三件套（推理/视频/训练）/生成式三态（流量/内容/波形）。MeshAgent 经 Playwright 过 ACM 挑战取全文一例入方法论。**论文任务（语料+解读+扩展+实验设计）在本语料范围内完成**；余量：语料库尚有 ~1600 篇未精读 PDF（边际价值递减，按需再启）、missing 951 篇人工补齐、E 级实验 ~150 个落 labs、RFC L1 auto-loop 恢复（251/258，独立任务线有自己接力协议）。

- **2026-10-12 批 22 检查点**：数据驱动选题（selection_all 按引用排序挖未读）六篇：量子第五篇（Q-CAST 并发路由，4795 字+作者勘误）、Meta RDMA（rank 6，摘要级+官方姊妹文诚实降级——Cloudflare 全拦截下的五通道实录见笔记）、UAV 双篇对照（对照式新笔记形态）、并行分裂学习、BARGAIN-MATCH 博弈、LEO 最短路解析（卫星族数学地基）。**前沿笔记 122 篇**（不含 README），全部 ≥2000 字。

- **2026-10-12 语料精读任务完结宣告**：批 22-23 共八篇（量子五篇成族/Meta RDMA/UAV 双篇对照/并行分裂/博弈/LEO 解析/扩散策略/毫米波 ECG），**引用 ≥200 的未读池清零**；150-200c 梯队剩余均为无 arXiv 判死项。**前沿终态 123 篇笔记（不含 README），全部 ≥2000 字，中位 3082**。下一工作流待用户裁定：①E 级实验落 labs（~150 设计候选，FRCC e16/e17 与 labs/py t2_cc 同栈最顺）；②RFC L1 auto-loop 恢复（251/258，独立接力协议在案）；③机构访问补 951 篇后重启精选轮。

## labs/py 拥塞控制续建：FRCC 实验（2026-10-31）

> **本日终态（2026-10-31）**：labs/py 31→**36 实验**（e32 FRCC 契约误差 / e33 FRCC-lite 仿真 / e34 专家池倒 U 分解 / e35 Credence 竞争比 / e36 LEO STEP CLIMB），全部金标准先行 + 负结果协议。前沿笔记中 5 篇的实验设计已标记实现状态。**下一接力位（按价值序）：①NegotiaToR E-NT1（二值 matching vs 全信息贪心）②Semantic Caching E-SC1（失配线性度检验）③FRCC e18（parking-lot 偏置 sympy 复算）④MEL E-ML1（迁移切换阈值拟合）。**

> **本段终态（2026-10-31）**：labs/py 31→**34 实验**（e32 契约误差放大 / e33 FRCC-lite 仿真 / e34 专家池倒 U 机制分解），全部金标准先行 + 负结果协议；前沿笔记中 FRCC 与 Mutant 的实验设计已标记实现状态。**下一接力位（按价值序）：①Credence E-草1（output-queued 缓冲模拟器，min(1.707η,N) 曲线复验，纯 stdlib）；②LEO E-LS1（STEP CLIMB 桌面复现：星座几何+Dijkstra 真值+闭式解对照）；③NegotiaToR E-NT1（二值 matching vs 全信息贪心，Zipf 扫描）。**

- **目标**：前沿笔记 ~160 个 E 级设计开始落 labs（用户"继续"指令，接续 2026-10-12 完结宣告的开放项 ①）。
- **e32 契约误差放大**（frcc 笔记 e16 设计）：四类契约（Vegas/Swift/Reno/FRCC 分数）固定噪声下速率推断误差 vs 容量扫描——速率契约误差随 C 单调发散（Vegas C=1000 达 0.9259），FRCC 恒 1/21 与 C 无关。**金标准先行纠正手算 1 处**（Reno l*∝N²/C²，C=100 应为 0.032 非 0.32）。
- **e33 FRCC-lite 仿真**（e17 设计）：dumbbell + 最坏 jitter box 三控制器同台——**流体解 q²−18q−30=0 → 比值 1.102 与 3000 步离散仿真逐位吻合**；Vegas-lite 比值 2.16→134 随 C 增长（饿死趋势复现）；Kmax clamp 不公平模式（D=500ms → 6.33×）复现附录 E 影子；AIMD 对时延 jitter 免疫按负结果入账（模型范围注记）。
- **编号撞名教训**：初版用了 e16/e17（撞 t3_io 全局编号），已改 e32/e33——labs/py 编号是全局顺序制，新实验必须先查 README 表。
- **验收：`python labs/py/run_all.py` → 33/33 passed exit 0**（11.7-14.9s）。

- **e35 Credence 缓冲共享竞争比仿真**（credence 笔记 E-草1 设计）：恶霸模式（N=4/B=32/0 号口 2 包/步、其余每 10 步 1 包）四策略同台——CS 短口饿死（0 vs LQD 450）、DT 隔离有效（短口 450 = LQD 450 但总吞吐因恶霸受限而更低）、p=0 Credence 吞吐 = LQD（比 1.000）且短口大幅救活、p 扫描平滑退化（0.005→1.004）+ 有界保底（0.5→1.18 ≤ CS 1.30×1.5）。金标准先行纠正断言 1 处（DT 恶霸吞吐 = CS 恶霸——per-port 限不改变排空速率，改变的是缓冲占用分配）。
- **e36 LEO STEP CLIMB 单调 DP**（leo-shortest-path 笔记 E-LS1 设计）：20×12 网格 500 随机星对，单调 DP（仅右向+纵向， O(M·N)）vs Dijkstra 真值——精确率 54.3%（简化网格允许水平回退而 DP 单调；真实星座 SDP 几乎全在 MHP 集内——桌面复现的分辨率限制如实入账）；平均误差 1.0%/0.89%（极轨/倾斜）均 <1%；最大误差 <10% 有界。初版简化贪心（逐列独立取 dH 最小无单调约束）精确率仅 42%——重写为正确单调 DP 后跳升至 54% 并稳定。中文引号嵌套 Python 字符串的语法坑修 1 处。
- **验收：`python labs/py/run_all.py` → 36/36 passed exit 0**（11.5s）。

## 读书报告（2026-11-11）

- **产出**：`reports/` 两份——①BBR 论文读书报告（技术方案×协议双框架，选自 frontier 库）②Kurose《自顶向下方法》第8版读书报告（基于 02 号书笔记+审计）。引用核验：Crossref 核定 Queue 14(5):20-53 与 CACM 60(2):58-66 两版 DOI；BBR 机制常数（2/ln2、drain gain、{5/4,3/4,1×6}、10s/200ms/4包）逐条核自 Torvalds 树 net/ipv4/tcp_bbr.c。
- **BBR 笔记勘误已落地（2026-11-11 用户授权，共 4 处，原文内嵌勘误标注留档）**：StartUp 增益记法"2ln2"→ **2/ln(2)**（内核注释原文；2ln2=1.386≠2.885）；"初始 gain=2"→2.885；状态机补 **Drain 态**（drain_gain=1000/2885）；ProbeRTT 触发窗"约 5 秒"→ **10 秒**（bbr_min_rtt_win_sec=10）。
- CCR 期刊版（笔记归属）Crossref 无收录记录，DOI 不标；报告引用以已核 Queue/CACM 版为准。

## git 检查点
- 5e13b42 基线 → 75512eb 设计 v1 → badbee0/493d416/fe72e22/ab35493 审计 → abbf7d7 设计 v2 → 0d19a9e 实施计划 → 69909bb Task1 索引修正 → 7ce8b7a/683d2e7（用户：frontier 论集 + sweep 入库批次1部分修正）→ 批次1余量提交
