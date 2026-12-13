# T7 · P2P 与新型网络协议实验集

> 对应主题：[T7-p2p-and-novel-protocols.md](../knowledge/topics/T7-p2p-and-novel-protocols.md)（覆盖知识点指其 B1 表条目号）。环境准备见 [README.md](README.md)。本主题实验以 **bitcoin regtest + lnd 容器**为主要形态〔需扩展环境〕，每个实验附**无 docker 的纯本机替代**（语义等价观察）；替代路径已内置于同目录 `scripts/t7-*.sh`（`--parse-tx` / `--sim` / `--parse-update` 模式）。

## 环境准备（一次性）

```bash
# 形态一（本实验集默认）〔需扩展环境〕：docker compose 起 bitcoind + 两个 lnd（alice/bob）
#   推荐起点：[14] 配套仓库 lnbook 的 docker 环境，或 Polar（图形化 regtest 编排，github.com/lightningPolar/polar）
#   容器名可用环境变量覆盖：BITCOIND / ALICE / BOB（脚本默认 bitcoind / alice / bob）
# 形态二（纯本机替代）：bash + python3 即可运行全部替代模式；可选 bitcoin-cli（decoderawtransaction 可离线用）
# 预检：
command -v docker >/dev/null && echo "OK: docker〔需扩展环境〕" || echo "NOTE: 无 docker → 用各实验替代路径"
command -v python3 >/dev/null && echo "OK: python3" || echo "MISSING: python3"
command -v bitcoin-cli >/dev/null && echo "OK: bitcoin-cli（替代解码用）" || echo "NOTE: 无 bitcoin-cli → 脚本用 python 解码"
```

纪律提醒：本机/容器实验结论止于**行为观察级**（README 规则 1）；lncli 子命令的旗标随 lnd 版本略有差异（如 `getchaninfo --chan_id` 与位置参数并存），以 `lncli <cmd> --help` 为准——观察目标不变。

## E7.1 · 支付通道全流程：开通道—发票—支付—余额〔需扩展环境〕

- **覆盖知识点**：B1#5（N 笔支付压缩为 2 笔链上事务）、B1#6（funding 2-of-2 多签）、B1#19（lnbcrt 金额前缀与单次性）；替代路径观察 B1#7（承诺事务输出结构）。
- **目的**：亲手把"区块链当法庭不当账本"走一遍——funding 上链（第 1 笔链上事务）、通道内多笔支付零上链、合作关闭（第 2 笔链上事务）；同时看清发票前缀的金额编码。
- **原理预告**：开通道=双方资金锁入 2-of-2 P2WSH；通道内支付只轮换承诺事务（链下）；发票 bech32 前缀 `lnbcrt<数量><单位>` 编码金额；payinvoice 成功即揭示 preimage（单次性）。
- **环境**：docker〔需扩展环境〕；替代：bash + python3（bitcoin-cli 可选，无需 docker、无需同步主网节点——raw tx 经公开浏览器 API 用 curl 获取）。
- **步骤**：
  1. 容器形态：`bash labs/scripts/t7-openchannel.sh`（脚本完成：给 alice/bob 水龙头注资 → connect → openchannel → 挖 6 块确认 → bob addinvoice → alice payinvoice → 前后两次 `listchannels` 对比 → 合作关闭）。
  2. 关键手工命令（理解脚本用）：
     ```bash
     docker exec alice lncli --network=regtest openchannel --node_key=<bob公钥> --local_amt=5000000   # sat
     docker exec bitcoind bitcoin-cli -regtest generatetoaddress 6 <矿工地址>
     docker exec bob   lncli --network=regtest addinvoice --amt=100000                              # msat
     docker exec alice lncli --network=regtest payinvoice <pay_req>
     ```
  3. **替代（无 docker）**：`bash labs/scripts/t7-openchannel.sh --parse-tx <承诺事务txid|rawhex>`——从公开浏览器 API（blockstream.info / mempool.space）curl 一笔**单方关闭广播出的承诺事务** raw hex（在浏览器搜 "force close"/闪电通道相关地址可找到；或用 E7.1 容器里 closechannel 的产物），用 bitcoin-cli decoderawtransaction（或脚本内建 python 解码器）读输出结构。
- **预期观察**：
  ```
  通道内支付前后：listchannels 的 local_balance/remote_balance 此消彼长；bitcoind 交易池无新交易（零上链）
  payinvoice 输出：payment_hash、payment_preimage（原像在支付方日志/返回值可见——对应"反向传播"终点）
  发票字符串：以 lnbcrt 开头（regtest 网络）；--amt=100000(msat) 对应发票中的 m 量级单位
  --parse-tx：承诺事务 = 1 个输入（花 funding 的 P2WSH）+ 2 个输出：
    to_remote：P2WPKH（对方立即可花，script 0x0014+20B 公钥哈希）
    to_local ：P2WSH（脚本哈希 0x0020+32B——CSV 延迟藏在脚本里，解码器只见哈希）
    locktime 非零（承诺序号编码于此）；有在途 HTLC 时输出数 >2（每个 HTLC 独立输出）
  ```
- **判读与排错**：若 openchannel 后 listchannels 为空 → funding 未确认（挖 6 块）；若 payinvoice 报 INCORRECT_OR_UNKNOWN_PAYMENT_DETAILS → 发票已被支付过（单次性实证，对照 B4#9）或复制不完整；`--parse-tx` 若输出仅 1 个 → 拿到的是 funding（2-of-2 多签）而非承诺事务——funding 输出是单个 P2WSH，承诺事务才有 to_remote/to_local 两输出。**可证伪标准**：容器路径必须看到"通道内余额变动 + 链上无新交易"同时成立。
- **优化与变体**：Q1：`addinvoice --amt=2000000`（2,000,000 msat=0.002 BTC）后，发票前缀的数额段是什么量级？（体会 lnbc20m=0.02 BTC 的毫单位编码——B4#1）；V：`lncli --network=regtest walletbalance` 观察 alice 链上余额在开通道后减少（锁进 funding）；Q2：连续付 3 笔再 closechannel——链上事务总数是否仍是 2？（是——N 笔压缩为 2 的直接验证）；V：`docker exec alice lncli --network=regtest wtclient` 观察 watchtower 客户端状态（未配置则报错，恰说明它是可选外包组件）。

## E7.2 · HTLC 成功与超时双路径〔需扩展环境〕

- **覆盖知识点**：B1#10（两分支：preimage 立即可花/timelock 退回）、B1#11（cltv_expiry_delta 每跳扣减）、B1#12（原子性：失败整体退款）。
- **目的**：把 HTLC 合约的两个分支各触发一次——成功路径（preimage 揭示→结算）与失败路径（无人能出示原像→失败退回），并观察"卡住的 HTLC"形态。
- **原理预告**：成功分支要求哈希原像；随机 payment_hash 无人知晓原像 → 接收方立即失败回传（这就是 probing 攻击用的"必败 HTLC"，B1#20 的机制基础）；对端离线则支付挂起直至超时参数/ cltv 到期——"超时退款"分支的活体。
- **环境**：docker〔需扩展环境〕；替代：bash + python3（`--sim` 模式模拟合约脚本分支，无需任何链上环境）。
- **步骤**：
  1. 容器形态：`bash labs/scripts/t7-htlc-timeout.sh`——脚本复用 E7.1 的通道，先走**成功路径**（bob addinvoice → alice payinvoice → 观察 settled 与余额），再走**失败路径**（alice 用随机 32 字节 payment_hash 直接 sendpayment 给 bob——无对应发票，必败）。
  2. 挂起变体（选做，改动容器状态）：`docker stop bob` 后再发一笔 → 支付停留在 in-flight（`lncli listchannels` 的 pending_htlcs / listpayments 状态 pending）直至超时；`docker start bob` 后观察其失败回传。
  3. **替代（无 docker）**：`bash labs/scripts/t7-htlc-timeout.sh --sim`——python 模拟 HTLC 合约分支（附教学简化版 Script 文本：`OP_IF <SHA256 hash> OP_EQUALVERIFY <收款方> OP_CHECKSIG OP_ELSE <expiry> OP_CLTV OP_DROP <付款方> OP_CHECKSIG OP_ENDIF`；BOLT #3 实际脚本另含 revocation 分支与多签细节），沿块高推进两条时间线：到期前出示原像 vs 到期后无原像退款。
- **预期观察**：
  ```
  成功路径：payinvoice → "status: SUCCEEDED"，payment_preimage 返回；bob 侧 invoice state=settled
  失败路径：sendpayment → "status: FAILED"，失败码含 INCORRECT_OR_UNKNOWN_PAYMENT_DETAILS；
           alice 通道余额不变（整体退款，无部分损失）
  --sim 输出：块高 < cltv_expiry 且原像匹配 → "success: payee +N msat"；
           块高 ≥ cltv_expiry 且无原像   → "timeout: refund to payer"；
           原像不匹配                    → 两个分支都不成立（谁也拿不走钱，直到超时退款）
  ```
- **判读与排错**：失败路径若返回 SUCCEEDED → payment_hash 撞上了真实发票（重跑换新随机数）；sendpayment 旗标不被识别 → lnd 版本差异（新旧版本 `--payment_hash`/`--dest` 语义一致但 `--amt` 单位可能不同，先 `sendpayment --help`）；`--sim` 无输出 → python3 缺失。**可证伪标准**：两条路径必须在同一合约参数下产出互斥结果（成功结算 vs 超时退款），且失败路径付款方余额无损。
- **优化与变体**：Q3：把 `--final_cltv_delta` 从默认（如 40 块）改为 20 再走失败路径，行为有何差别？（失败回传与 delta 无关——delta 是给"链上超时"留的窗口，在线失败根本不上链——对照 B1#11 的 18 块下限论证）；Q4：为什么 probing 攻击正是用这种必败 HTLC？（失败与否/失败码泄露通道可用余额信息——B1#20）；V：`lncli --network=regtest listpayments` 对比两条路径的条目状态；Q5：三跳路径中若中跳对端离线，哪些 HTLC 走超时分支？（离线段及其上游——原像未传到之处，对照 B1#12 原子性）。

## E7.3 · gossip 消息结构与费率观察〔需扩展环境〕

- **覆盖知识点**：B1#15（channel_update≈市场化 LSA：每方向费率字段）、B1#16（有向图、私有通道）、B1#17（容量≠余额）。
- **目的**：亲眼看到"拓扑通告与定价表合一"——同一条通道两个方向各有一条 channel_update，费率/cltv delta 独立设定；并按 BOLT #7 格式逐字段解析一条 channel_update。
- **原理预告**：getchaninfo 返回 node1_policy/node2_policy 两套路由参数（time_lock_delta、min_htlc、fee_base_msat、fee_rate_msat、disabled）；channel_update 报文按 BOLT #7 定长字段排布（chain_hash→short_channel_id→timestamp→flags→cltv delta→min_htlc→费率两字段→max_htlc→签名 64B）。
- **环境**：docker〔需扩展环境〕；替代：bash + python3（`--parse-update` 模式，按 BOLT #7 解析自造样例 hex——只验结构不验签）。
- **步骤**：
  1. 容器形态：`bash labs/scripts/t7-gossip-inspect.sh`——从 listchannels 取 chan_id，`lncli getchaninfo <chan_id>`（旧版位置参数/新版 `--chan_id=`），脚本解析 JSON 并排打印两个方向的 policy；再 `describegraph` 统计节点/边数（每条公开通道=2 条有向边）。
  2. **替代（无 docker）**：`bash labs/scripts/t7-gossip-inspect.sh --parse-update`——脚本按 BOLT #7 字段表构造一条 channel_update 样例 hex 再逐字段解码（short_channel_id 的 8 字节拆出 块高|交易序号|vout，对应 funding 的 chan_point）。
  3. 主网只读延伸〔延伸〕：`curl -s "https://mempool.space/api/v1/lightning/channels?limit=1"` 观察真实通道的容量与两节点 policy（无本地节点也可看市场费率分布）。
- **预期观察**：
  ```
  getchaninfo：node1_policy 与 node2_policy 两块字段对称出现，数值各自独立——
    time_lock_delta（如 40）、fee_base_msat（如 1000）、fee_rate_msat（百万分比费率）、min_htlc、disabled
  describegraph：edges 数 ≈ 2×公开通道数（有向图，B1#16）
  --parse-update：逐字段打印 type=0x0102、chain_hash(32B)、short_channel_id=块高|txidx|vout、
    cltv_expiry_delta、htlc_minimum_msat、fee_base_msat、fee_proportional_millionths、
    htlc_maximum_msat、signature(64B, 样例为占位不可验)
  ```
- **判读与排错**：getchaninfo 查无此通道 → gossip 未同步（等数秒重试）或通道未确认；node1/node2 policy 一模一样 → 两端实现默认值恰好相同（regtest 新装节点的常态），用 `lncli updatechanpolicy --base_fee_msat 5000 ...` 主动改一侧再观察（变体）；`--parse-update` 字段错位 → 忘了 htlc_maximum_msat 是可选字段（老节点不发送），检查 flags。**可证伪标准**：必须看到"同一条通道、两个方向、可独立修改的费率"。
- **优化与变体**：Q6：`updatechanpolicy` 把费率改高 10 倍，describegraph 里这条边的路由吸引力会怎么变？（源端寻路按费率算期望成本——B1#17 与 A3"定价式资源控制"）；V：`lncli --network=regtest addinvoice` 默认不把私有通道写入 routing hints（无私有通道时），对照 B1#16；Q7：对照 OSPF——LSA 里有"价格"字段吗？没有（域内义务 vs 明码标价，A3 样本一）；Q8：gossip 知道这条通道的容量，但知道余额分布吗？（不知道——B1#17 概率寻路的根源）。

---

## 实验与知识点的对齐总结

| 实验 | 覆盖 B1 条目 |
|---|---|
| E7.1 | #5 #6 #7（替代路径）#19 |
| E7.2 | #10 #11 #12（#20 的机制基础） |
| E7.3 | #15 #16 #17 |

未覆盖条目说明：#1–4（Napster/Gnutella/DHT/CDN 谱系）为 [01][03] 教材史实，无本机运行形态；#8/#9（惩罚罚没、channel reserve）需故意广播被撤销的旧承诺——主网=真实资金风险，regtest 需手工保存并重放旧承诺事务（超出行为观察级，其输出结构已由 E7.1 替代路径的 to_local/to_remote 观察);
#13/#14（源路由与 Sphinx 定长 onion）为发送方密码学内部结构，观察需 lnd debug 日志，留作日志考古变体；#18（Noise_XK）同理；#21/#22（watchtower/eltoo）——前者在 E7.1 变体中有 wtclient 状态观察，后者未激活无运行环境〔延伸〕。以上均已在主题文件标注衔接与出处。
