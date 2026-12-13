# Democratizing Direct-to-Cell LEO Satellite Networks（NSDI'24）— 精读笔记

## 元信息

- **论文**：Democratizing Direct-to-Cell Low Earth Orbit Satellite Networks（系统名 **MOSAIC** = Multi-Operator Satellite Access via In-band Control）
- **作者**：Lixin Liu、Yuanjie Li、Hewu Li（通信作者）、Jiabo Yang、Wei Liu、Jingyi Lan、Yufeng Wang、Jiarui Li、Jianping Wu、Qian Wu、Jun Liu、Zeqi Lai——清华大学 + 中关村实验室（李煜杰/李贺武组，与 SpaceCore、Starlink 测量系列同源）
- **venue**：USENIX NSDI 2024（pp.791–808；shepherd：Deepak Vasisht）｜**本地 PDF**：`data/venues/pdf/nsdi/2024/0351-democratizing-direct-to-cell-low-earth-orbit-satellite-netwo.pdf`
- **读法**：本地 PDF pypdf 全文通读（19 页：§1–10 主文 + 附录 A 安全分析 + 缩略语表）。评估数字全部取自正文文字；图内曲线未逐点读值处标〔V〕；个别原文符号（≤/≈）被 PDF 提取损坏处已标注。

## 一句话与向外行解释

**一句话**：把 4G/5G 的"逐跳有状态会话"（hop-by-hop stateful session）换成"预付代币"（pay-as-you-go 一次性令牌），让 LEO 卫星变成谁都能租的"自动售货机"——手机用 MNO 预先签发的代币现场"投币上网"，卫星攒下代币事后找 MNO 结算，全程不需要卫星实时联系地面。

**向外行解释**：今天手机上网要求运营商全程"在线陪跑"——你走到哪，基站与核心网就把你的账单、QoS、漫游状态逐跳迁移到哪。卫星跑得太快（Starlink 约 7.6 km/s，对一块区域只有约 3 分钟覆盖），"陪跑"变成信令风暴；偏远地区没有地面站、很多卫星又没有星际链路（ISL），够不着运营商，物理覆盖了也服务不了。MOSAIC 的办法像共享单车 + 预付卡：运营商提前把"漫游规则 + 计费策略 + QoS 档位"用私钥签进一枚枚一次性"硬币"发给你，任何一家（哪怕是竞争对手家的）真卫星收到硬币就能当场给你开网；卫星过顶后拿着硬币找运营商报销。卫星因此近乎无状态（near-stateless），多租户租用像租光纤一样简单——这就是标题里"democratizing（平民化/开放化）"的含义。

## 问题（多租户 D2C LEO 卫星为什么做不成）

1. **多租户是商业必然但技术缺位**：近地轨道槽位稀缺（约 8,300 颗在轨卫星 + 27,000 块空间碎片，每月 3,500–60,000 次交会事件、每年 24,410 次避撞机动，ITU 轨道分配动辄以年计）；SNO（Starlink/AST/Lynk 等）没有 4G/5G 授权频谱（频谱在 MNO 手里，FCC 已开租用/合伙口子）；MNO 造不起整星座——两头互补，多租户租用是唯一合理商业形态（论文类比云计算的规模经济），但 Starlink 与 3GPP NTN 均未支持多租户。
2. **GEO 时代的透明管道（transparent pipe，option-8 split）在 LEO 上功能性死亡**：①要求 UE 与地面站同时处于同一颗星覆盖内，LEO 单星覆盖小，全球可服务面积残缺；②4G/5G IQ 采样 250 µs 送达期限对应约 80 km 星地距离，而 LEO 至少 340 km——用 RIPE 50 台 Starlink 开放碟形天线探针实测，终端到最近地面站的 RTT（含/不含 ISL 多跳）超期限 1–2 个数量级；③5 MHz 信道 IQ 回传需 7.86 Gbps/星，会在典型 ≤20 Gbps〔V：原文符号被提取损坏〕容量的 ISL 上拥塞。
3. **星上蜂窝功能（option-1/2 split，Starlink Gen2 已载 MAC+RLC）"能活但不能共享"**：逐跳有状态会话要求 SNO-MNO-UE 紧功能耦合 + 稳定服务关系，与 LEO 三大本性冲突——快移动、对 MNO 间歇可达（AST/Globalstar/Lynk 无 ISL，Starlink ISL 也仅在有限区域运转）、作为第三方中间节点的不可信。后果：SNO 被会话迁移信令风暴拖垮（实测最多占 ISL 总带宽 15.75%）；MNO 可服务面积被地面站分布锁死（星上功能仍要回源取 UE 状态）；UE/MNO 无法灵活使用竞争 SNO 的卫星（竞争方卫星之间不会直接协调迁移）。
4. **SNO-MNO-UE 动态多对多关系**：卫星过境使三方服务关系高频翻转（论文用自采 Iridium RF 数据刻画可见卫星/波束数与切换间隔），每次翻转都要重建信任、重拉状态，无法扩展到多 SNO 大星座。

## 设计（MOSAIC 三件套）

1. **自服务多租户星上功能（§5.1）**：每颗星跑完整 4G/5G RAN + 核心网用户面（UPF），再加一个"会话状态代理"——通过标准 NGAP/GTP-U 接口向星上 RAN/UPF 假扮核心网控制面，状态不从远端 MNO 拉取，而由 UE 的代币现场注入 → 近无状态卫星。最坏情况（无 ISL、够不着地面站）仍能对覆盖区内 UE 提供最低限度服务（本地语音/短信/应急）。MNO 为每颗授权卫星签"频谱证书"（绑定频谱授权 + 卫星身份 + 地理区域）；动态多租户靠 Earth-fixed 地理小区：继承 SpaceCore 的仿射球面坐标（affine spherical coordinate）对齐轨道参数，把"卫星→覆盖小区"的运行时映射线性化；后继卫星接管小区时保持同一 cell-ID，静态 UE 零切换信令。
2. **策略内嵌的一次性代币（§5.2）**：密码学骨架取自 Brands 的离线电子现金 restrictive blind signature——MNO 持私钥 x，公开 (Gq, g, g1, g2) 与哈希 H/H'；UE 侧 SIM 生成秘密数 o2 参与计算 (A,B)，MNO 把该 UE 的会话状态 p（漫游/QoS/计费/接入控制，支持多阶梯套餐用差异化代币）哈希绑定后签出 sign(A,B)，代币即 <A, B, sign(A,B)>。**双花防线放在 SIM**：卫星运行时挑战-应答必须用到 SIM 内的 o2，消费成功即删除 → 二次投币必然过不了挑战；空中丢包则超时重传。极端情况 SIM 被攻破，MNO 在清算阶段对账检出并拉黑 UE。SNO 侧维护 token bucket，过顶覆盖 MNO 地面站时离线兑付（有 ISL 则在线清算）——代币同时是不可抵赖的服务凭证（防 MNO 少报用量赖账）。
3. **带内控制的本地自服务（§5.3）**：不改 UE 硬件、不改标准 4G/5G UE-网络接口——卫星认证（identity-based cryptography + 频谱证书）、本地密钥协商、代币交付全部搭载标准 ULInformationTransfer/DLInformationTransfer 透明容器。上行：UE 选任意"广播身份可验证"的卫星 → 本地认证协商密钥 → 投币开网。下行：无状态卫星不知道 UE 位置，全小区寻呼又太贵——MOSAIC 给 UE 分配地理编码 IP（PLMN.cell-ID.UE-identity，全局唯一且小区粒度定位），每小区每 MNO 经二部图匹配指派一颗全覆盖卫星负责寻呼与地理路由。
4. **可部署性（§6）**：三原则——对 SNO 是"外挂代理"（plug-and-play proxy，可复用在轨 TT&C 远程软件升级能力，如 Starlink 抗干扰升级先例）；对 MNO 复用既有核心网（HSS/UDM 当订阅库、OCS/OFCS/CHF 当已消费代币库、APDU OTA 空中发代币）；对 UE 只需新 SIM（applet）+ 手机 app（TelephonyManager API 协同）。原型：Amarisoft Callbox NR-4-U Ultimate（市面最早的 3GPP R17 IoT/NR-NTN 全栈 + 标准 LEO RF 信道模拟之一），一节点演 SNO 卫星、一节点演 MNO 地面核心，配商用手机（华为 Mate 60 Pro 走天通 GEO 2G GMR、Mate 50 Pro 走北斗短报文）+ sysmoISIM-SJA2 可编程 SIM + Android app。

## 评估（要点：只写正文读到的数字）

- **实测数据底座（Fig.3）**：TLE 星历 50,922,755 条；自采 IridiumRF 943,003 条链路测量；RIPE 50 台开放 Starlink 碟形天线探针 7,800,177 条 ping + 382,464 条 traceroute；Thuraya X5-Touch 与天通 T900 卫星电话 3,903,065 条 PHY/MAC/RLC/RRC/NAS 日志。评估方法为"定性对比 + 原型微基准 + 真实卫星数据驱动的 what-if 大规模仿真"三层。
- **服务建立时延 vs NTN**：最高降 5.19×（Starlink）/1.33×（Globalstar）/2.33×（Iridium）；比 SpaceCore 慢 0.33×——换 COTS 手机兼容的代价。
- **可服务面积**：以 Starlink Phase II 为例，定义服务比例 = 有功能性卫星 4G/5G 的面积 / 星座物理覆盖总面积；MOSAIC 最高 +116%，在星座覆盖内达 100%；无可靠 ISL 时 NTN 被地面站非均匀分布卡死。
- **动态映射开销**：仿射坐标地理小区 vs H3 六边形（Starlink 疑似采用）与经纬矩形，重映射 CPU 周期降 100×/63×/73×（Starlink/Globalstar/Iridium）。
- **代币系统开销**：消费时延 ≤16.4/41.9/34.8 ms（三星座，原文首项符号损坏按 ≤ 读〔V〕）；商用 SIM（64–384 KB RAM）可存 3,279–19,661 枚 1024 位代币的 160 位元数据 o2（SIM 生命周期 10 万–50 万次读写不构成瓶颈）；单核 Xeon Gold 5218 @2.30 GHz 生成 1,175 枚/s、验证 1,401 枚/s。
- **最坏双花窗口**（SIM 被破解且卫星无 ISL）：0.2–0.88 个轨道周期 = 22.8–87.7 分钟，随后离线清算检出拉黑。
- **寻呼负载**（假设 5 MHz 频段、400 UEs/km²）：比 NTN/SpaceCore 降 23×/4×/8×（三星座）；后两者寻呼负载可超 4G/5G 广播信道容量而无法支撑大量 UE。
- **跨 SNO 竞争星切换**（Starlink + Iridium 双 SNO、带 ISL 假设）：省 850–7,640× 信令开销、4.71–14.25× 服务恢复时延（与摘要口径一致）。
- 对照：§3.2 测得传统架构会话迁移信令最多占 ISL 总带宽 15.75%。Table 1 定性对比五方案（透明管道/Starlink/NR NTN/IoT NTN/SpaceCore），MOSAIC 是唯一同时满足 COTS UE + 4G/5G + 自服务 + 多租户 + 竞争卫星五项的。

## 批判性评估（Reviewer#2 视角）

- **证据结构"两栖"且明星数字靠仿真**：定性优势（Table 1）+ 两节点原型微基准 + 真实数据驱动 what-if 仿真三层混合；116%、100% 服务比例、850–7,640× 等明星数字全部出自仿真外推，原型侧只有 Amarisoft 功能演示。作为"开放化"路线宣言足够，作为系统结论偏早期——没有任何真实星座规模的端到端验证。
- **信任模型把重担全压给 SIM**：一次性消费防线的本质是"SIM 是防篡改硬件且 MNO 可信"。论文以"未见过商用 SIM 遭此类攻击"作论据，这是归纳而非保证；SIM 供应链、侧信道、eSIM 远程配置通道都是单点。22.8–87.7 分钟最坏双花窗口在应急通信场景（每分钟都昂贵）是否可接受，未讨论。
- **经济闭环缺一角：SNO 收币不干活**：代币防 UE 双花、防 MNO 赖账，但 SNO 拿到代币后不提供承诺的 carrier-grade 服务（overbilling）只有引文级方案（two-sided measurement [69,92]），且论文明列为 limitation——在服务不可验证时，"pay-as-you-go"实为"pay-before-you-go"。频谱证书依赖 ITU/FCC 监管执法，跨主权辖区（海洋、他国上空覆盖）的管辖冲突语焉不详。
- **无状态化的代价未充分量化**：近无状态自服务意味着卫星缺少跨 MNO 全局准入控制——代币洪水（大量 UE 同时投币）下的无线资源仲裁、多 MNO 共享频谱的干扰协调均未评估；400 UEs/km² 寻呼假设之外的高密度场景未测；in-band 控制占用 UE-卫星空口带宽（论文明言，token 压缩留作未来）。

## 与知识库关联

- **genai-agents-satellite-jsac24.md**：同属"卫星×网络"域的正交两翼——JSAC 那篇用 LLM 建模 + MoE-PPO 求解做"卫星网智能决策"（学习侧），本文用实测 + 密码协议做"卫星网体系结构"（系统侧）；共享同一痛点：LEO 极端移动性击穿地面协议栈假设。
- **otter-nsdi25.md**：运营商生态视角的延续——Otter 管"5G 多 WAN 编排"（运营商怎么用网），MOSAIC 管"运营商怎么租卫星"（MNO-SNO 商业与信任界面）；两者都把"运营商间协作摩擦"当一等公民问题。
- **wifimlo-ton24.md**：实测方法论同门——本文同为"真实设备 + 开放探针"派（RIPE Starlink 碟形天线、自采 Iridium RF、卫星电话协议栈日志），而非纯仿真；Wi-Fi MLO 用体育场频谱占用驱动，本文用 TLE 星历 + 过顶几何驱动，可对照"测量驱动设计"的写法。
- **TOPICS T7（P2P 与新型协议）**：pay-as-you-go 代币是 Brands 离线电子现金在蜂窝网的转世，与 Lightning 网络的"信任最小化 + 惩罚机制"同源——都是用密码凭证替代对中介的信任；token 的 SIM 删除式双花防线 vs Lightning 的惩罚交易，值得做一张对照卡。
- **TOPICS T6（网络自动化）**：把控制面状态注入从"网元间协议交互"改为"UE 侧带内供给"，本质是把配置自动化下沉到终端侧 credential 预配；SIM OTA（APDU）远程升级即"自动化配置面"在 SIM 载体上的实例；Earth-fixed 小区的线性映射也是"把运维问题变成可预计算几何"的自动化思路。
- 同目录 hitchhiking-leo-sigmetrics24.md 可并读（LEP 搭便车式测量，补充 LEO 网络测量谱系）。

## snowball 待读清单

1. **SpaceCore**（Li et al., "A Case for Stateless Mobile Core Network Functions in Space", SIGCOMM [66]，同组前作）：MOSAIC 的 UE-driven 状态管理与地理小区直接继承自它；对照点：单 MNO 信任假设、需改 RRC 消息故不兼容 COTS UE。
2. **S. Brands, "Untraceable Off-line Cash in Wallets with Observers", CRYPTO [38]**：restrictive blind signature 原始构造，MOSAIC 代币的安全证明根基，也是 T7 电子现金谱系的源头文献。
3. **"A Networking Perspective on Starlink's Self-Driving LEO Mega-Constellation"**（Li et al., MobiCom 2023 [30]，同组）：本文实测数据的上游工作，理解 Starlink 星历/行为假设从何而来。
4. **"Trust-free Service Measurement and Payments for Decentralized..."**（[92]，Katti/Viswanath 系）：补 MOSAIC 自己承认的最大洞——SNO 服务不可验证/overbilling 的双向度量方案。
5. **3GPP TR 38.821（NR NTN solutions）[20]**：MOSAIC 的标准对照系，option-1/2/8 功能切分的规范出处。

## 实验扩展设计（挂 labs，E 级草案）

- **E-A：一次性代币双花状态机（labs/py，挂 T7）**
  - **H1**：SIM 删除 o2 后，同一代币的第二次消费在挑战-应答环节 100% 失败，且失败点在挑战环节而非签名验证环节。
  - **方法**：纯 stdlib Python 实现 token 生命周期状态机（MNO 签发 / SIM 存 o2 / 卫星发挑战 d / UE 应答需含 o2 / ACK 后 SIM 删 o2）；注入空中丢包重传与双花序列各 1,000 次。
  - **判据/证伪**：双花成功率必须为 0；若 ACK 丢失窗口内存在任何双花通过的竞态路径，即证伪"SIM 单点防线充分"，转而登记竞态条件与修复（幂等消费记录）。
- **E-B：LEO 过顶信令风暴量化（labs/py，挂 T6/T7）**
  - **H2**：静态 UE 场景下，hop-by-hop 架构每 UE 每轨道周期产生 O(过顶切换次数 × 每次迁移信令数) 条信令，MOSAIC 降为 0（仅代币消费一条）。
  - **方法**：拉取 celestrak TLE〔需联网，或用论文卫星参数合成星座〕，模拟三个星座对固定地面点的可见性窗口，按论文 Fig.6 的迁移过程计信令条数对比。
  - **判据/证伪**：若 MOSAIC 模拟中仍出现 per-handover 信令（如小区 ID 变更触发重建），则"零切换信令"主张被证伪；同时输出信令量/ISL 带宽占比，与论文 15.75% 上限对数。
- **E-C：Earth-fixed 小区映射开销复测（labs/py，挂 T6）**
  - **H3**：仿射球面坐标的"卫星→覆盖小区"映射比 H3 六边形/经纬矩形重映射便宜 ≥1 个数量级（论文口径 63–100×）。
  - **方法**：Python 实现仿射坐标线性映射 vs 经纬矩形重划分（纯 stdlib；H3 版需 pip 装 h3，标〔需扩展环境〕），10^5 次随机卫星位置查询计 CPU 时间。
  - **判据/证伪**：加速比 <10× 即与论文数量级不符——先排查实现常量开销污染（冷启动、未分摊初始化），排除后仍不符则记录为负结果。
