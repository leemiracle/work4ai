# decade/ 扩写笔记总索引

> CCF-A 十年目录（../CCF-A-decade.md 及 _sigcomm/_nsdi/_infocom/_mobicom/_journals/_systems 分节）中论文的逐篇 2000+ 字扩充笔记。生产方式：子代理分片 + 主会话亲写混合；每篇统一七段结构（元信息/向外行解释/问题/设计/评估/影响谱系/本库关联）。标注 ⚠ 者为摘要级/谱系级证据（细节以原文为准）。

## 这个目录是什么、不是什么

decade/ 是整个知识库的**广度层**：它回答"2016–2026 年 CCF-A 网络方向的重要论文都做了什么、彼此什么关系"。它刻意不追求单篇的极致深度——深度由 `papers/`（22 篇论文的全文级精读）承担；也不承担原理教学——那是 `knowledge/books/`（15 本经典书笔记）的职责。三层的关系是：**books 给你语言，decade 给你地图，papers 给你剖面的标本**。判断一篇论文笔记该读多深，先看它是否同时出现在 decade/ 与 papers/：两者都有时，decade 版聚焦发表格局与产业影响，papers 版聚焦机制细节，文首互为链接。

## 目录与进度

| 目录 | 篇数 | 覆盖 |
|---|---|---|
| sigcomm/ | 37 | _sigcomm-decade.md 全部条目（38 行中 NCCLX+Meta 合写一篇；ToT/BP 全标注） |
| nsdi/ | 34 | _nsdi-decade.md 35 条目（含 Minder 互补扩写；2026 三篇独立） |
| infocom/ | 29 | _infocom-decade.md 31 条目（HealthSense 组与合并项折算；AoI/BOLA 双 ToT 在列） |
| journals/ | 12 | _journals-decade.md 22 条目中的核心 12（JSAC 语义通信专刊主线 + ToN 微突发/ML 架构 + TMC MEC 双作；其余条目为同组系列，未逐篇） |
| mobicom/ | 18 | _mobicom-decade.md 31 条目中的核心 18（历届 BP 主线：背散射三载体/感知/系统组；部分同届多篇获奖未逐篇） |
| systems/ | 10 | _systems-decade.md 16 条目（KV-Direct/DirectCXL/ROLEX/PANIC/CachedAttention/ZeroNIC/Astraea/CrystalNet/Ditto/CPR；Mooncake/Mycroft/DistServe 三条已有 papers/ 深读笔记未重复扩写，FUSEE/Lemonade/CXL-SHM 并入 Ditto 谱系篇） |

**合计 143 篇扩充笔记**（2026-12-13 盘上实测：sigcomm 37 / nsdi 34 / infocom 29 / journals 12 / mobicom 17 / systems 14；初版记「约 120 篇」，上表 mobicom、systems 两行为初版口径，以本行为准），与既有 layers 关系：papers/（123 篇论文的全文级精读）↔ decade/（十年目录的广度扩写）互补。

### 各 venue 子目录导读

- **sigcomm/**：网络方向学术含量最高的会议。这十年的主线是"数据中心十年"——从 Jupiter 的 Clos 总结（2015；勘误 2026-12-13：原记 2017，Crossref 核验）到 AI 智算集群架构爆发（2024–2026 的 HPN/BST/Dragonfly-Ultra/Meta-100K），中间穿插拥塞控制的理论清算（Swift/Starvation）与可编程数据面的语言革命（P4 谱系）。ToT 获奖条目是最高置信度的入口。
- **nsdi/**：系统视角的网络会议，工业界浓度最高。Everflow/LetFlow/eRPC 一线来自微软与字节的生产系统；2024 之后被大模型训练网络（MegaScale/Minder/Holmes/SimAI/ByteCheckpoint）接管——这条时间线本身就是"云网络→AI 基础设施"的范式转移记录。
- **infocom/**：覆盖最广、理论味最重。近十年的两颗 ToT 明珠（AoI 奠基与 BOLA）分别开了"信息新鲜度"与"在线视频控制论"两个方向；无线感知线（WiFall→RF-Mehndi→声学→跨模态）则是它区别于前两个 venue 的独有资产。
- **journals/**：期刊节奏慢但寿命长。JSAC 2022 语义通信专刊五篇是 6G 叙事的源头文献；ToN 的微突发两部曲（ECN 标记分析 + 观测缓解）是数据中心运维的引用基石；TMC 的 MEC 卸载 DRL 化（668+ 引）证明期刊在移动侧的影响力。
- **mobicom/**：移动与泛在计算旗舰。背散射三载体（植入/水下/LoRa）展示"无电池组网"的物理层想象力；端侧 ML（NestDNN/HeadFi）与系统组（SkyCore）维持其"系统会气质"。
- **systems/**：SOSP/OSDI/FAST/ATC 中网络主题论文的集中地。核心叙事是两条池化路线的赛跑——可编程 NIC 上的 KV（KV-Direct→PANIC→CachedAttention）与 CXL 远端内存（DirectCXL→Ditto→ROLEX）——它们在 2025 年前后与大模型 KVCache 需求（papers/ 的 Mooncake/TraCT/Beluga）合流。

## 主题读法（跨目录）

- **自适应流三代**：sigcomm/2014-bba-buffer → infocom/2016-bola → nsdi/2020-puffer（+ mobicom/2018-flare 空间维）
  *为何顺读*：这是"信号选择"演进的完整标本——BBA 证明缓冲占用就够、BOLA 给出最优性证明并被 dash.js 量产、Puffer 用生产环境随机实验重写规则；三代各自的方法论（启发式→控制论→在线实验）比结论更值得学。
- **拥塞控制谱系**：sigcomm/2015-dcqcn → 2019-hpcc → 2020-swift → 2017-bbr → 2022-starvation-cc（+ papers/pcc-hercules-cc.md 七代完整版）
  *为何顺读*：十年里"用什么信号、在哪儿闭环"的每一次改答案都有代表作；Starvation 一篇是理论清算——它解释了为什么后来的路线分叉成网内真值（HPCC）与效用函数（PCC 系）两条。
- **可编程数据面**：sigcomm/2014-p4 → 2017-drmt/silkroad/marple → 2023-activermt（+ infocom/2025-dune-user-plane 终点跳跃）
  *为何顺读*：P4 是"语言改变架构"的罕见成功案例；2017 三连发展示语言红利（LB/遥测/查询下推）；DUNE 把推理搬进用户面是这条线目前的终点，中间的产业挫折（Tofino 停产）同样是教材。
- **AI 集群网络**：sigcomm/2017-jupiter → 2024-hpn → 2026-bst/dragonfly-ultra/meta-100k（+ nsdi/2024-megascale、2025-simai）
  *为何顺读*：十年目录里最陡的曲线——从"给通用流量修路"到"为已知通信模式定制路网"；四路线对照（含证据强度批判）见 ../SYNTHESIS-ai-cluster-topology.md，这条线也是判断未来三年方向的最佳练习题。
- **背散射/泛在感知**：sigcomm/2016-intertech → mobicom/2022-me-backscatter、2023-underwater；infocom/2014-wifall → 2026-bandweave
  *为何顺读*：物理层想象力的十年长跑——从植入设备入网到水下无电池组网再到多频段信道估计，展示"能耗预算改变一切"的跨层设计哲学。
- **CXL/远端内存**：systems/2017-kv-direct → 2022-directcxl → 2023-ditto → papers/tract、beluga
  *为何顺读*：硬件池化思想从芯片内（dRMT）到机架（CXL 交换机）的连续剧；与 AI 推理 KVCache 合流后的三路线之争（RDMA/设备对 CXL/交换机池）是当下未决的赌局。
- **AoI/实时**：infocom/2016-update-or-wait → 2018-aoi-throughput → 2020-randomization-realtime
  *为何顺读*：AoI 用一个新度量（信息年龄）激活了一整片优化理论；从奠基到吞吐联合再到调度随机化，示范"定义一个好指标"的研究范式。
- **语义通信**：journals/2022-semantic-*（专刊四篇）
  *为何顺读*：6G 叙事的源头文献群——专刊宣言到任务泛化、混合传输、视频与资源管理五篇连读，可完整理解"传意义不传比特"的主张、证据与争议。

## 新手入口（如果只读三篇）

以下三篇覆盖三种互补的方法论品味（实验、系统、理论），且互链充分，读完即可自主沿主题线索展开：

1. `nsdi/2020-puffer.md`——测量与在线实验方法论的典范，读后能识别任何论文里的评估水分；
2. `sigcomm/2024-hpn.md`——当下最重要的研究叙事（AI 集群网络）的入口，互链四路线综述；
3. `infocom/2016-update-or-wait-aoi.md`——理论品味的样本：一个定义改变一个领域。
读完这三篇再按上方主题线索展开。

## 与经典书层的对照（books/ ↔ decade/ 双层导航）

读 decade/ 时若发现原理跟不上，按此表回落到 books/ 对应章节，再回来继续：

| decade/ 主题线 | 前置书目与章节 | 主题层锚点 |
|---|---|
| 拥塞控制谱系 | books/02 第 3 章（rdt 推导与 TCP 拥塞控制四件套）+ books/04 第 16 章（TCP 深水区） | **T2**（topics/T2：融合正文与七代谱系锚点） |
| 可编程数据面 | books/03 交换机与桥接设计章 + books/01 网络层设备抽象讨论 | **T4/T6**（原则当代重演 / 自动化视角） |
| AI 集群网络 | books/03 性能量化与拓扑章 + books/15（体系结构的 BDP/互连边界） | **T8**（延迟坐标系与互连谱系） |
| CXL/远端内存 | books/09 APUE 的 mmap/存储映射 + books/07 UNP1 的零拷贝与非阻塞纪律 | **T3+T8**（I/O 模型远亲 / 硬件池化） |
| 背散射/感知 | books/01 物理层章（编码/调制/信道容量）为物理直觉打底 |
| AoI/实时 | books/02 的排队论入门与 Little 定律 |
| 语义通信 | books/01 分层模型讨论 + books/02 应用层与编码基础 | **T7**（新型协议样本） |
| 自适应流三代 | books/02 应用层的 CDN/视频分发节 | **T2**（速率控制论视角） |

反向用法同样成立：读完某本经典书后，用本目录找"这本书的论点在十年间被哪些顶会论文推进/推翻"——例如 books/10 TAOUP 的策略机制分离，在 papers/ 的五路线综述与 systems/ 的 NIC 可编程谱系里各有一次当代重演。

## 阅读约定（证据分级与命名）

- **证据分级**：无标注 = 全文级或高置信领域知识；⚠ = 摘要级/谱系级（关键数字以原文为准）；【推断】= 机制部分的合理重建。引用任何数字前先看文首元信息里的证据等级声明。
- **命名约定**：`年份-slug.md`（如 2024-hpn.md）；互补扩写文首有"深读见 papers/xxx.md"；跨会话新增文件前先 `Get-ChildItem` 查重，历史上已发生并处理过四组命名冲突。
- **互链方向**：decade → papers（深度）、decade → books（原理）、decade → ../SYNTHESIS-*（综述层）。修改任一层的篇名时同步检查另两层的引用，避免悬空链接。

## 维护规范与待办

- 增补模板、字数口径（纯中文 regex ≥2000）与续做方法见 [PROGRESS.md](PROGRESS.md)；实时未达标清单 `_below2000.txt` 可用 `pwsh tools/decade-wordcount.ps1` 重新生成。
- 已精读论文的新增扩写一律走"互补扩写"（文首注明 papers/ 深读链接），禁止复述精读内容。
- 待办：journals 剩余条目（ToN LSync/上行测量、TMC OmniTrack 系）与 mobicom 同届组合条目的逐篇扩写；~~systems/ ⚠ 标注条目（Astraea/Ditto/CPR 等）的全文核验升级~~ **已闭环（2026-09-26）**：Ditto 定谳 SOSP'23（前轮）；Astraea 虚构条目裁决剔除、目录行改锚真文 ASPLOS'22 并勘误拼贴题名；CPR 虚构条目裁决剔除、笔记转主题综述（真锚 NetPilot'12）；sigcomm 的 DetTrans/Lara 同日裁决剔除、笔记转主题综述——**目录初编的 4 条虚构条目全部显形并落定**；重复文件已去重（hybrid-zone/dune/sfc/sleeping-bandits/editorial 组），新增注意命名冲突。
