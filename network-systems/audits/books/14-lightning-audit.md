# 审计报告：14-lightning-network.md

- 审计对象：`C:\workspace\network\knowledge\books\14-lightning-network.md`（147 行）
- 审计角色：独立事实审计员（不读 PDF 原书；基准为领域知识 + 公开源核验：lnbook/lnbook 官方书稿仓库、lightning/bolts 规范仓库）
- 日期：2026-09-23

## 统计

- 通读全文，共审计知识性断言约 70 条（通道/承诺事务/惩罚、HTLC、onion、gossip、发票、传输层、书籍元信息与结构）。
- ❌ 错误 3 条：BOLT11 金额换算差 10 倍（最严重）、HTLC timelock"每跳 -1 块"与规范矛盾、"三部分"结构与书稿不符（且与笔记自身列表矛盾）。
- ⚠️ 存疑 5 条：帧格式"16B type"写法歧义、channel reserve"默认 1%"归属层不精确、"signature binding"非标准术语、发票"单次性"与 MPP 表述有张力、类比表"靠 preimage 路由"不准确。
- 💡 补充 3 条。
- 元信息核对（外部源）：书名/三位作者/O'Reilly 2021-12/ISBN 9781492054863/CC BY-NC-ND/17 章标题与 4 附录（A Bitcoin 基础、B Docker、C 协议消息、D 许可）全部与 [lnbook/lnbook 官方仓库](https://github.com/lnbook/lnbook)（develop 分支 atlas.json + 章节文件 + part divider 文件）及 O'Reilly 书目一致——仅"三部分"一处错。
- 协议知识面总体质量高：不对称承诺方向（to-local 延迟/to-remote 即时可花）、撤销密钥惩罚语义、refund-before-funding、SegWit 依赖、1366 字节定长 onion 与 filler、HMAC 链、错误回传、gossip 三消息族与 UTXO 证明、routing hints、Noise_XK 三幕握手、TLV/Feature Bits、probing/jamming 等关键断言均正确。
- 未发现除"三部分"之外的内部硬矛盾。

## ❌ 错误

### 1. BOLT11 金额换算：`lnbc20m` = 0.020 BTC，不是 0.002 BTC【置信 [V]，规范原文】

- 原文（L101）：「金额编码在前缀（`lnbc20m` = 0.002 BTC）」
- 问题：BOLT #11 规定乘数 `m` = milli = ×0.001，规范自己的示例明确标注 `20m` = "20 milli-bitcoin" = 0.020 BTC。笔记写成 0.002 BTC，差 10 倍。这是任务重点区域（发票）内的硬数值错误。
- 更正：`lnbc20m = 0.02 BTC`（20 毫比特币）；`0.002 BTC` 应写 `lnbc2m`。
- 来源：[BOLT #11](https://github.com/lightning/bolts/blob/master/11-payment-encoding.md)（multiplier 表 L58 `m (milli): multiply by 0.001`；示例 L456/L461）

### 2. HTLC 递减 timelock "每跳 -1 块"：与规范矛盾，且数值上不安全【置信 [V]，规范矛盾】

- 原文（L62）：「沿途每跳建立递减金额、递减 timelock（decrementing timelocks，每跳 -1 块，防中间人超时套利）的 HTLC」
- 问题：递减方向正确，但每跳的扣减量是转发节点在 `channel_update` 中通告的 `cltv_expiry_delta`（u16，逐节点策略值），不是固定 1 块。BOLT #2 论证合理下限为 18 块（要覆盖 HTLC-timeout 交易确认 + 可能的区块链重组等链上反应窗口），实现常见取值为几十块；若真按每跳 -1 块设计，转发节点在上游超时前根本来不及上链反应，机制不成立。附带说明：BOLT #7 还指出 cltv delta 总和会泄露发送者与接收者在路径中的位置——这正是"每跳固定小步长"不可取的另一面。
- 更正：「每跳 timelock 至少减少该跳节点通告的 cltv_expiry_delta（BOLT #2 论证合理下限 18 块，实现常见几十块），为转发节点留出链上超时/结算窗口」。
- 来源：[BOLT #7 L520/L1031-1047](https://github.com/lightning/bolts/blob/master/07-routing-gossip.md)、[BOLT #2 L2700 "18 blocks is reasonable"](https://github.com/lightning/bolts/blob/master/02-peer-protocol.md)

### 3. "三部分 17 章"：实际全书只有两部分，且与笔记自身列表矛盾【置信 [V]，书稿仓库佐证；兼内部矛盾】

- 原文（L15）：「三部分 17 章 + 4 附录」；随后 L17/L23 只列出 Part I（Ch.1–5）与 Part II（Ch.6–17）两个部分标签。
- 问题：官方书稿构建清单中只有 `part_1_divider`（Ch.1–5 之前）和 `part_2_divider`（Ch.6 之前）两个分部页，没有第三部分。实际结构：Part I "Understanding the Lightning Network"（Ch.1–5）、Part II "The Lightning Network in Detail"（Ch.6–17），附录 A–D 随后。笔记正文列的两个 Part 与范围（6–17）其实都对，唯独开头"三部分"计数错误，且与自身列表自相矛盾。
- 更正：「两部分 17 章 + 4 附录」；Part II 标题可补为 "The Lightning Network in Detail"（协议深入）。
- 来源：[lnbook/lnbook develop 分支 atlas.json](https://github.com/lnbook/lnbook/blob/develop/atlas.json)（含 `print_isbn13: 9781492054863`）、`part_1_divider.asciidoc` / `part_2_divider.asciidoc`、01–17 章与 4 个附录文件名

## ⚠️ 存疑

### 1. 帧格式 "16B type + 2B len"：写法歧义，两种读法一错一对【[R]】

- 原文（L95）：「帧格式：`16B type + 2B len + payload`，大端」
- 若 "16B" 指 16 字节，则错：BOLT #1 明确 "`type`: a 2-byte big-endian field"。若指 16-bit（=2 字节）则对，但与同行 "2B len"（字节制）记法不一致，易误导。另注：2 字节长度前缀属于 BOLT #8 加密传输层的密文分帧（外层还有 16 字节 Poly1305 MAC，每个分节两个——这可能是 "16" 的真正来源），BOLT #1 明文消息本身是 `type(2B) + payload(+TLV extension)`，无显式 len 字段。建议改写为「type 2 字节大端；加密传输层以 2 字节密文长度 + 每节 16 字节 Poly1305 MAC 分帧」。
- 来源：[BOLT #1 L47](https://github.com/lightning/bolts/blob/master/01-messaging.md)、[BOLT #8 分帧图与 L449](https://github.com/lightning/bolts/blob/master/08-transport.md)

### 2. 通道储备 "默认 1%"：协议无默认值，1% 是实现侧约定【[R]】

- 原文（L53）：「强制每方保留最低余额（默认 1%）」
- BOLT #2 只要求 `channel_reserve_satoshis ≥ dust_limit`，具体值逐通道协商；"1%" 是 LND 等实现的常见默认（c-lightning 等另取值），不是协议默认。表述应归属到实现层。

### 3. "签名绑定（signature binding）防止中间节点截留他人 HTLC"：非标准术语/机制，疑为转述失真【[R]，需回原书核对】

- 原文（L63）。
- LN 规范与文献中无此标准机制名。中间节点无法"截留他人 HTLC"的根本原因：每跳是独立的双边 HTLC 合约，且 onion 载荷只向该跳披露 next_node_id——与某个"签名绑定"机制无关。若原书确有此措辞（如指 HTLC 输出脚本把原像分支/超时分支与承诺事务签名绑定的做法），笔记也未把机制说清。建议改写为「HTLC 输出的两个花费分支都需相应方签名，承诺事务签名将 HTLC 绑定到具体状态；中间节点只能转交、无法截留」或删除。

### 4. 发票"单次性……不可重复收款"与 §6 MPP 存在轻微张力【[R]，轻微】

- 原文（L103）：「一个 preimage 只能用一次——发票天然防重放，但不可重复收款」。
- 两个小问题：(a) "防重放"用词不贴切——一次性的是 preimage（结算凭证），防的不是"重放"而是二次支付/复用同一 hash；(b) MPP（笔记 §6 自己列出）引入 payment_secret 后，同一张发票可同时承载多笔部分 HTLC，"不可重复收款"应限定为"不可用于第二次独立支付"。

### 5. 类比表「网络层 IP 转发……靠 preimage 路由」不准确【[R]，轻微】

- 原文（L129）。转发决策依据是发送方在 onion 载荷中逐跳写明的 next node / 短通道 ID 指令；preimage 是结算凭证，不参与转发决策。该格应改为「逐跳转发，但无全局地址，路由指令由 onion 载荷逐跳给出」。

## 💡 补充

### 1. eltoo 状态可明示"提案未落地"（2026 视角）

笔记 L117 的 eltoo 描述本身无误（SIGHASH_ANYPREVOUT 替代惩罚、失误只回滚），但可补一句时效标注：截至 2021 成书（及 2026 今日）eltoo 仍是提案，依赖的 BIP-118 SIGHASH_ANYPREVOUT(ANYSCRIPT) 软分叉始终未激活；Taproot 2021-11 激活但不含 APO，主流实现至今使用 LN-Penalty（taproot 通道是另一条渐进路线）。这样读者不会误以为 eltoo 已可用。

### 2. 任务重点区域存在覆盖缺口：watchtower、流动性管理、dual funding

笔记正文未覆盖：watchtower（外包监视+惩罚执行、隐私权衡）、循环支付 rebalancing 与潜艇交换 swap（仅在 Ch.5 目录行出现"再平衡"三字）、dual funding。这些是书中有讨论（通道管理/安全章节）且属于本笔记体系重点区域的内容，建议补一小节。

### 3. gossip 与费率可补两个细节

(a) `channel_announcement` 之前双方需先交换 `announcement_signatures`（通道达到确认深度后），用于构造"节点签名 + 比特币密钥签名"的通道存在证明；(b) 路由费公式可明写 `fee = base_fee_msat + amount_msat × fee_rate_millionths / 10^6`（笔记只列了字段名），`channel_update` 还含 `htlc_maximum_msat` 上限。

## 结构与引用检查

- **[nn] 书号引用（维度④）**：全文 0 处 `[nn]` 交叉引用。无越界引用（无 >15 或 <01 的编号），但与 13 号笔记同样属于"零引用"状态——作为网络协议域的 LN 笔记，至少可关联 [01]（分层模型类比已在正文做了 TCP/IP 对照表，却未用 [01]/[04] 编号固化）、[03]（overlay 网络/封装视角）。
- **结构六要素（维度⑤）**：5/6——① 书籍元信息 ✓（书名/作者/出版/ISBN/定位/配套，且 ISBN 等经外部源核实为真）② 全书结构脉络 ✓（17 章逐章一行概括 + 附录，唯一错误是"三部分"计数）③ 核心知识提炼 ✓（10 小节）④ 独特视角块 ✓（「与传统网络协议栈的类比」对照表，即系列模板第四要素）⑤ **与其他书目的关联：缺失**（兄弟笔记 04/07/09/11 均有该节；12 号审计曾以本篇的类比表作为第四要素的参照，本篇自身却缺第六"跨书关联"节）⑥ 推荐精读章节 ✓。措辞变体在系列内被认可为齐。
- **元信息外部核验小结**：作者三人及身份、O'Reilly 2021-12 出版、ISBN 978-1-492-05486-3、CC BY-NC-ND 4.0 开放许可、17 章标题、4 附录（A Bitcoin 基础/B Docker/C 协议消息清单/D 许可）均与官方书稿仓库及 O'Reilly 书目一致；"配套 GitHub 代码仓库/Docker/Regtest"亦与书稿仓库内容相符。
