# T7 · P2P 与新型网络协议

> 一句话定位：当"无中心服务器、无可信第三方"成为硬约束，查找、路由、信任与激励都要被重新发明——P2P 谱系给出传统答案，Lightning 把密码学合约、博弈惩罚与市场定价组装成自研协议栈，堪称"协议思想博物馆"。｜主要来源：[14]｜次要：[01][03]｜前置：Bitcoin 基础（UTXO/多签/脚本，[14] 附录 A 有回顾）｜配套实验：[labs/T7-p2p-labs.md](../../labs/T7-p2p-labs.md)

## A 区 · 体系叙述（理解用）

### A1 概念阶梯

从问题出发，每一级都在回答上一级暴露的缺陷：

1. **P2P 原问题：没有服务器怎么找资源**。Napster=**中心目录**（查找中心化，单点即命门）；Gnutella=**泛洪查询**（彻底去中心但查询全网放大、扩展性差）；**DHT**=结构化拓扑、确定性散列定位 [01]。
2. **DHT 两种几何**：Chord=一致性散列环、顺时针找后继；Kademlia=**XOR 距离**+k-bucket——两套度量不互通，都把查找压到 O(log n) 跳 [01]。
3. **激励是第二问题**：BitTorrent 稀缺优先（rarest first）+扼杀机制（tit-for-tat）让"上传换下载"成为占优策略 [01]。
4. **覆盖网络是统一框架 [03]**：路由覆盖、P2P、CDN 都是架在 IP 之上的应用层网络——不改底层、自建封装/命名/路由；CDN=集中部署边缘缓存+DNS 重定向/任意播（"部署换性能"），是 LN"用合约换信任"的参照系；LN 只是把"底层"从 IP 换成 Bitcoin L1 [01][03][14]。
5. **LN 扩容：区块链当法庭，不当账本 [14]**：主链 ~7 tx/s、6 确认≈1 小时；绝大多数支付进链下通道、只在开/关通道上链——**N 笔支付压缩为 2 笔链上事务**。
6. **支付通道=两端状态同步 [14]**：funding 锁 **2-of-2 多签**（P2WSH）；签 funding 前先交换预签名退款事务（refund before funding）；每次余额更新=一对互相预签、不广播的**承诺事务**轮换。
7. **惩罚：用罚没替代信任 [14]**：**不对称承诺**——每方持有的版本中，对方输出立即可花、自己输出等 to_self_delay（如 144 块 CSV）；每轮 `revoke_and_ack` 交出旧 per-commitment secret；广播被撤销旧承诺者，被对方用撤销密钥**罚没全部通道资金**——惩罚≫争议金额→无人作弊。
8. **HTLC：原子多跳 [14]**：hashlock（出示原像可领）+timelock（到期退回）双分支；沿途**递减金额、递减 timelock**（每跳扣 cltv_expiry_delta）；原像**反向传播**逐跳结算——任一环失败整体回滚。
9. **路由：源路由+洋葱 [14]**：发送方用通道图离线算完整路径；Sphinx 定长 onion 逐跳剥离——中间节点只知下一跳、金额、timelock。
10. **gossip 与流动性市场 [14]**：channel_announcement/channel_update≈**市场化 LSA**；费率（base+proportional）=路由价格；rebalancing≈流量工程；watchtower=把在线监视外包。
11. **简化提案 [14][延伸]**：eltoo 用更新序号覆盖取代惩罚——失误只回滚不罚没，至今未激活（需 SIGHASH_ANYPREVOUT）。

### A2 原理深化

**通道构造全程（[14] Ch.7，全书最核心）** [2021·本书]：
- 开通道：funding（2-of-2 P2WSH）→ 交换预签名退款事务 → funding 上链——**refund before funding** 保证预签名链起点安全。每次支付：构造一对新承诺事务（各持一个版本）→ `commitment_signed` → `revoke_and_ack`——两轮握手构成**原子更新**，与链路层"发送-确认"同构（[14] 自类比：承诺/撤销≈滑动窗口确认机制）。
- **方向性**：我签的版本给对方持有；对方广播它时，**我的输出立即可花、他的等 to_self_delay**（B4#6）。关闭：合作（一笔上链）vs 单方（广播者等 CSV）。
- **通道储备+SegWit**：储备强制最低余额保证惩罚"有肉可罚"（1% 是 LND 等实现默认，BOLT #2 只要求 ≥ dust_limit〔待核〕）；延展性使预签名链断裂，SegWit 把签名移出 txid 才可预签名——2015 白皮书因此 2017 年后才可部署。

**HTLC 多跳的定量结构（[14] Ch.8–9）**：
- 两分支：成功分支=preimage+对方签名立即可花；超时分支=timelock 过退回付款方；并发 HTLC 独立输出堆叠。消息级：`update_add_htlc` / `update_fulfill_htlc` / `update_fail_htlc` + 承诺/撤销握手。
- **decrementing timelocks**：绝对到期高度沿路径递减（首跳最远）；每跳至少扣对端通告的 **cltv_expiry_delta**——BOLT #2 合理下限 **18 块**、实现常见几十块：给转发节点留上链超时窗口，防超时套利。
- 防截留根源：每跳**独立双边 HTLC 合约**，中间节点收到的金额比转发的**多**（差=路由费）、原像只在终点产生——拿不走本金〔修正口径："签名绑定"非 BOLT 术语〕；转发指令由 onion 载荷写明，**preimage 是结算凭证、不参与转发决策**〔修正口径〕。

**Sphinx 洋葱（[14] Ch.10）**：逐跳 ECDH 派生密钥加密包裹 hop payload；**定长 1366 字节+filler**——每跳剥层左移填充、包长不变，中间节点看不到前后层、**不知自己是第几跳**；HMAC 链防篡改；错误加密原路返回。**keysend**：无发票、preimage 放 TLV 字段。

**gossip、寻路与传输（[14] Ch.11–14）**：
- 发现：P2P 引导（DNS 种子+SRV）。**通道图=有向图**。三类消息：`node_announcement`（别名/地址/feature bits）、`channel_announcement`（多签签名+链上 UTXO 证明）、`channel_update`（**每方向** base_fee/fee_rate、min_htlc、timelock delta、enabled）。**私有通道不进 gossip**，靠发票 routing hints。
- 寻路根本困难：gossip 只知**容量**不知**余额分布**→概率问题；用期望成本代替贪心最低费率；**试错循环**；**MPP** 拆多路径并行小 HTLC。
- 传输不用 TLS：**Noise_XK 三幕握手**——信任根=通道图（去中心化 PKI：公钥即身份）。线协议〔口径：BOLT #1 type=2 字节大端；BOLT #8 密文分帧另附 16B MAC〕+**TLV**+**Feature Bits**（无硬分叉演进：large_channel/keysend/MPP 皆后加）。

**发票与安全面（[14] Ch.15–16）**：BOLT #11=前缀（lnbc/lntb/lnbcrt 区分主网/测试网/regtest）+bech32；**金额在前缀：lnbc20m=0.02 BTC**（0.002 BTC=lnbc2m）；数据段含 timestamp、payment hash、描述、cltv 过期、目标公钥、签名；单次性〔口径：防同一 payment hash 二次支付；MPP+payment_secret 允许同支付并行多部分〕。攻击面：**probing**（必败 HTLC 绘余额分布）、**jamming**（占满对手 HTLC 槽致瘫，未彻底解决）、**跨层去匿名**（链上×链下聚类）；防御=私有通道/多路径/避免金额取整。

### A3 跨书视角差

TOPICS.md T7 节的四样本+传统对照在书架上的落点：

- **P2P 谱系的两种讲法**：[2011·01] 给**进化史**（Napster→Gnutella→DHT+BitTorrent 激励+CDN）；[2011·03] 给**分类学**——Ch.9 §9.4 把路由覆盖、P2P、CDN 统一收进"覆盖网络"（应用层重新发明网络层）。
- **gossip≈链路状态通告的市场化版本**（样本一）：[01] 的 OSPF/LS 是理论原形——泛洪 LSA、建 LSDB、独立算最短路；[14] 的 gossip 逐点同构（泛洪≈扩散、LSDB≈通道图）。**根本差异是激励**：LSA 是域内义务（无偿），channel_update 直接带 base_fee/fee_rate——拓扑通告与定价表合一；且 OSPF 每路由器独立算路，LN **只在源端**算。
- **源路由+洋葱 vs IP 逐跳**（样本二）：[01] 的 IP=逐跳、无状态、每分组独立；[14] 的 LN=发送方显式定路径、中间节点无路由决策权（类比 SR/MPLS）；[03] Ch.3 **三种交换模型**（数据报/虚电路/源路由，"状态放哪"三答案）是理论原形——LN 把路由状态加密塞进 onion，"状态放边缘"的极致。
- **流动性市场：费用=路由价格**（样本三）：[03] Ch.6 把拥塞控制讲成资源分配（公平队列、max-min、定价思想）；[14] 对应**定价式资源控制**——费率=价格信号、timelock=租期上限、MPP=分流、"超时退款≈丢包重传"；rebalancing=自发流量工程。
- **watchtower：委托监视的隐私设计**（样本四）：传统"委托"是 [01] 的 KDC/CA——交出**授权能力**；watchtower 委托**监视+触发惩罚**：不保管资金、拿不到私钥，只能代你响应旧承诺广播。隐私权衡：监视者可见通道相关状态〔延伸：lnd 已内置 watchtower 客户端〕。
- **CDN 与 LN：两种 overlay 经济学**：CDN=集中部署+DNS 重定向/任意播+边缘缓存（"部署换性能"）；LN=无许可市场+密码学合约保证结算（"合约换信任"）。并置后"overlay 解决什么问题、谁买单"被照透。

### A4 工程细节与边界条件

**年代双层标注**——[2021·本书] 成书时 LN 主网已运行数年（三实现并存），协议行为多数仍有效：

- **eltoo 至今未部署**〔延伸〕：需 SIGHASH_ANYPREVOUT（BIP-118）软 fork，[2026] 未激活——现行 LN 仍是惩罚式承诺；channel factories 亦同（Ch.17）。
- **规范与实现持续演进**〔延伸〕：taproot 通道、splicing 等在 [2023–2026] 逐步进入各实现；MPP/keysend 已普及默认。
- **口径修正落地**（[14] 笔记勘误以此为准）：①lnbc20m=0.02 BTC；②cltv_expiry_delta=每跳扣减量（下限 18 块）；③type=2 字节大端（BOLT #1）、密文分帧另附 16B MAC（BOLT #8）；④防截留根源=独立双边 HTLC+onion 只披露下一跳；⑤preimage 不参与转发决策；⑥"防重放"="同一 payment hash 不可二次支付"。
- **channel reserve 归属**：1% 是实现默认，协议只要求 ≥ dust_limit——勿把实现默认当协议常数 [14][待核标注]。
- **传统 P2P 的年代感**：[2011·01][2011·03] 的 Napster/Gnutella 已是历史考古，但 DHT 思想活在其后一切系统〔延伸〕。
- **实验口径**：协议行为观察需 regtest+lnd 容器（本机替代见实验集）；主网数据只读可用公开浏览器 API〔延伸〕。

## B 区 · 速查（查阅用）

### B1 考点级事实表

| # | 事实 | 来源 |
|---|---|---|
| 1 | P2P 三代：Napster（中心目录）→ Gnutella（泛洪）→ DHT（结构化定位 O(log n)） | [01] |
| 2 | Chord=散列环顺时针后继；Kademlia=XOR 距离；BitTorrent=稀缺优先+tit-for-tat | [01] |
| 3 | CDN：DNS 重定向/任意播+边缘缓存；命中率 vs 部署成本 | [01][03] |
| 4 | 覆盖网络=底层之上自建封装/命名/路由（路由覆盖/P2P/CDN） | [03] |
| 5 | LN：区块链当法庭——N 笔链下支付压缩为 2 笔链上事务 | [14] |
| 6 | funding 锁 2-of-2 多签；先交换预签名退款再签 funding；SegWit 是前提 | [14] |
| 7 | 不对称承诺：对方输出立即可花、自己输出等 to_self_delay（如 144 块 CSV） | [14] |
| 8 | 旧承诺被广播→撤销密钥罚没**全部**资金；轮换=commitment_signed→revoke_and_ack | [14] |
| 9 | channel reserve 保证"有肉可罚"（1% 为实现默认非协议值） | [14][待核] |
| 10 | HTLC 两分支：preimage+签名立即可花 / timelock 过退回；并发 HTLC 独立输出堆叠 | [14] |
| 11 | 多跳递减金额+递减 timelock；每跳至少扣 cltv_expiry_delta（下限 18 块） | [14] |
| 12 | 原像反向传播逐跳结算；任一环失败整体退款（原子性） | [14] |
| 13 | 源路由：发送方算定完整路径，中间节点只知下一跳/金额/timelock——与 IP 逐跳相反 | [14][03] |
| 14 | Sphinx：定长 1366 字节+filler；中间节点不知前后层、不知第几跳 | [14] |
| 15 | gossip≈市场化 LSA：channel_update 每方向带 base_fee/fee_rate、min_htlc、cltv delta | [14] |
| 16 | 通道图=有向图；私有通道不进 gossip，靠发票 routing hints | [14] |
| 17 | gossip 只知容量不知余额→概率寻路+试错循环；MPP 拆多路径 | [14] |
| 18 | Noise_XK（非 TLS）：通道图=去中心化 PKI；TLV+Feature Bits=无硬分叉演进 | [14] |
| 19 | BOLT11：lnbc20m=0.02 BTC；单次性（同一 payment hash 只能收一次） | [14] |
| 20 | 攻击面：probing（必败 HTLC 探余额）、jamming（占满 HTLC 槽）、跨层去匿名 | [14] |
| 21 | watchtower：委托监视旧承诺；不保管资金只触发惩罚；代价=监视者可见通道信息 | [14][延伸] |
| 22 | eltoo：ANYPREVOUT 序号覆盖取代惩罚——失误回滚不罚没；至今未激活 | [14][延伸] |

### B2 排错决策路径

**症状：发票支付失败/不可达**（错误码为 BOLT #4 枚举〔延伸〕）
```
payinvoice 失败
 ├─ TEMPORARY_CHANNEL_FAILURE ──→ 沿途通道余额不足/临时禁用 → 重试换路 / MPP 拆小
 ├─ PERMANENT_CHANNEL_FAILURE / UNKNOWN_NEXT_PEER ──→ 节点下线或通道已关（gossip 滞后）→ 剔边重算
 ├─ INCORRECT_OR_UNKNOWN_PAYMENT_DETAILS ──→ 终点不认此 hash：发票过期/重复支付（B1#19）
 ├─ MPP_TIMEOUT ──→ 部分路径成功其余超时 → 退款后整体重试
 └─ 反复同跳失败 ──→ 余额分布问题（B1#17）→ 概率寻路
```

**症状：通道对端长期离线 / 疑似作弊**
```
对端离线且急需资金 ──→ 单方关闭：广播最新承诺 → 自己的 to_local 输出等 CSV（B1#7）
离线期间怕旧状态被广播 ──→ watchtower 委托监视（B1#21），否则自己在线盯块
发现旧承诺被广播 ──→ 惩罚窗口=对方 to_self_delay 内，用撤销密钥罚没全部（B1#8）
支付中途卡住 ──→ pendingchannels 看 HTLC limbo → cltv 到期走超时分支退款（B1#10/#11）
图不完整 ──→ routing hints（B1#16）；费率异常 ──→ 比对两方向费率
```

### B3 横向对比表

（P2P 三代速记：Napster 中心目录/有单点 → Gnutella 泛洪/全网放大 → DHT 结构化 O(log n) [01]）

| | IP 逐跳转发 [01] | LN 源路由+onion [14] |
|---|---|---|
| 路径决策 | 每跳独立查表 | 发送方离线一次算定 |
| 中间节点状态 | 无状态（每分组独立） | 无路由状态（指令在加密载荷） |
| 中间节点所见 | 源/目的全可见 | 只见下一跳/金额/timelock |
| 理论原形 | [03] 数据报模型 | [03] 源路由模型 |

| | OSPF LSA [01] | LN channel_update [14] |
|---|---|---|
| 通告内容 | 链路/邻居状态 | 通道+每方向费率/min_htlc/cltv delta |
| 激励 | 域内义务（无偿） | 明码标价（费率即价格表） |
| 拓扑视图 | LSDB（每路由器同构） | 通道图（有向图，仅源端算路） |
| 背书 | 区域认证 | 多签+链上 UTXO 证明 |

### B4 陷阱清单

1. **lnbc20m=0.02 BTC**（m=毫比特币）——不是 20 BTC；0.002 BTC=lnbc2m [14 修正口径]。
2. **cltv_expiry_delta 是每跳扣减量**，绝对到期高度沿路径递减（首跳最远）——记反会推出"终点最先过期"的悖论 [14 修正口径]。
3. "中间节点能截留 HTLC"是伪问题：每跳独立双边合约、收到的金额比转发的多、原像只在终点产生——只能挣费率差 [14 修正口径]。
4. gossip 告知**容量**不告知**余额**——寻路失败第一因是流动性分布，不是拓扑缺失 [14]。
5. 惩罚罚没的是作弊方**该通道全部**资金，不是争议 HTLC 金额——威慑力正来自"全部" [14]。
6. 不对称承诺方向：对方广播"我签给他的版本"时，**我的**输出立即可花、**他的**等 CSV——高频搞反点 [14]。
7. watchtower **非托管**：动不了你的钱，只能代你触发惩罚——"委托监视"≠"委托保管" [14]。
8. 私有通道不进 gossip：全网路由器都不知道它，除非发票带 routing hints [14]。
9. 发票单次性：preimage 揭示后同一 payment hash 不可再收；MPP 的多部分是**同一支付**的并行切分，不是多次收款 [14 修正口径]。
10. LN 无 IP 式全局地址：转发指令在 onion 载荷逐跳写明；preimage 是结算凭证不参与转发决策 [14 修正口径]。
11. Chord 距离=顺时针环、Kademlia=XOR，不互通；Gnutella 泛洪放大正是 DHT 动因 [01]。
12. Noise_XK 防中间人依赖 gossip 公钥公示——获得对端公钥的信道不可信则一切归零 [14]。
13. channel reserve 的 1% 是实现默认不是协议常数（BOLT #2 只要求 ≥ dust_limit）[14][待核]。

## 关联

**复习三角**：
1. 路由三角：[01]（IP 逐跳+LS/DV）+ [03]（数据报/虚电路/源路由="状态放哪"三答案）+ [14]（源路由+onion 实例）
2. 信任三角（TOPICS 高频三角 #4）：[01]/[02]（密码学工具箱）+ [12]（零信任架构）+ [14]（经济惩罚式信任）
3. overlay 三角：[03]（覆盖网络分类学）+ [01]（CDN/P2P/DHT 谱系）+ [14]（底层换成 Bitcoin L1 的货币 overlay）

**深读链接**：
- LN 协议内部 → [../books/14-lightning-network.md](../books/14-lightning-network.md)（Ch.7 通道、Ch.8–9 HTLC、Ch.10 onion、Ch.11 gossip、Ch.16 安全；书两部分结构：Part I 理解 Ch.1–5 / Part II 协议深入 Ch.6–17）
- P2P/CDN 谱系 → [../books/01-tanenbaum-computer-networks.md](../books/01-tanenbaum-computer-networks.md)（第 7 章 7.5；第 5 章路由作 LS 对照）
- 覆盖网络视角 → [../books/03-peterson-systems-approach.md](../books/03-peterson-systems-approach.md)（Ch.9 §9.4；Ch.3 三种交换模型）

**主题间衔接**：承诺/撤销握手与链路层可靠传输的同构 → T1；费率定价式资源控制 vs AIMD → T2；[14] 经济惩罚样本是 T5 安全第四条路线。

**动手验证**：核心考点配 3 个 E 级实验 → [T7-p2p-labs.md](../../labs/T7-p2p-labs.md)（开通道支付、HTLC 双路径、gossip 费率；每实验附本机替代）。

**前沿延伸**：新型协议设计的当代样本群（语义通信"传意义不传比特"的 6G 主张与争议）→ [decade 主题读法·语义通信](../frontier/decade/README.md)。
