# labs/ 独立复检报告（实验层评估者，与产出代理分离）

- 复检对象：`labs/`（README.md + T1..T8 共 9 份 md + `scripts/` 25 个脚本）
- 复检日期：2026-09-23
- 方法：逐文件通读；8 节齐全性机械核验（grep 计数）；25 个脚本 `bash -n` 全量复核；关键 bash 展开行为在 bash 5.2 实测；E3.5 的 Python GC 行为实测演示；netem/veth 方向问题做静态机理推演（未执行任何 iptables/tc）。全程零写操作（除本报告）、零破坏性命令。
- 证据标注：[V]=本机实测/代码直证；[R]=静态阅读判定（高置信）；[W]=推断，需一次实机验证。

## 总判定

**通过（有条件：1 高 + 4 中需修正后方可作为定稿）。**

- 8 节齐全性：35 个 E 级实验 × 8 节 = 280 个节标题，机械计数 280/280，无一缺失；每份文件末尾附"覆盖 B1 条目对齐表 + 未覆盖条目去向说明"，可追溯性是库内最佳实践水准。
- 命令可复制性：主路径命令均可复制；端口（9001–9602/5301–5305/8300/830/9101–9102）、测试网段（10.5/10.6/10.7/10.99）无冲突、无虚构路径。少数占位符（`<该PID>`、`<pay_req>` 等）均为运行时产出值且附获取方法，可接受。
- WSL2 可行性：主路径（回环/python/gcc/openssl/netem）全部可在标准 WSL2+Ubuntu 执行；需 root 的实验均标明；不可单机完成的（bufferbloat 真实受害面、docker/LN、跨平台 select 方言、ethtool 物理队列、gNMI/NetBox）均已标〔需扩展环境〕并给出 netns/纯本机替代（T7 三个 `--sim/--parse-*` 模式、T6 内嵌 YANG 模型离线回退是范本）。
- 可证伪性：判读节普遍写明"看不到 X → 先查 Y"（E1.3 预判 WSL2 环回 bind 宽松并给替代、E5.3 预判 route cache 干扰、E5.4 预判 martian 检查坑，均为真实坑位）。
- 规则 12 纪律：README 纪律块 + T2 每实验显式"行为观察级/性能结论级"二分、T8 每个判读节以"行为观察级，非生产结论"收尾、T3 对齐表逐实验标级；T5 五个实验全部含"防御映射"，伦理边界块限定回环/netns 自有环境。
- 25 个脚本 `bash -n` 全部通过；但发现 1 个高危脚本逻辑缺陷（t7-gossip-inspect.sh 容器路径）、2 个实测确认的中危缺陷（E3.5 内嵌代码、t3-five-models.sh 默认参数）、2 个静态判定的中危问题（t2-bufferbloat.sh 整形方向、E2.1/E2.4 环回 RTT 口径）。**主路径（WSL2 单机）实验不受高危项影响**，故总体判通过。

## 问题清单（按文件，严重度 高/中/低）

### scripts/t7-gossip-inspect.sh — 高

1. **[V] 容器路径全部 lncli 调用丢失子命令**：L11 定义 `LN() { docker exec "$ALICE" lncli --network=regtest "${@:2}"; }`（容器名内建），但 L62/65/69/79 的调用沿用了另两个 t7 脚本的传参习惯（`LN getinfo`、`LN listchannels`、`LN getchaninfo --chan_id=...`、`LN describegraph`）——子命令落在 `$1` 被 `${@:2}` 丢弃。实际执行 `docker exec alice lncli --network=regtest [--chan_id=...]`，listchannels/getchaninfo/describegraph 三处 JSON 解析必然失败，E7.3 容器形态不可用。`--parse-update` 纯本机替代路径不受影响。对照：t7-openchannel.sh / t7-htlc-timeout.sh 的 `LN() { docker exec "$1" ... "${@:2}"; }` + `LN "$ALICE" getinfo` 是正确写法，仅本文件漏改。

### T3-io-labs.md — 中

2. **[V] E3.5 内嵌代码无法保留连接，实验主体失效**：`ep.register(srv.accept()[0].fileno(), select.EPOLLIN)` 中 accept 返回的 socket 对象是临时对象，语句结束即被 CPython 引用计数回收→fd 立即关闭（已用最小用例实测：`fd = a.fileno(); del a` 后 `os.fstat(fd)` 报句柄无效）。一万个 connfd 全部瞬关，"1 万条空闲连接"不成立，预期观察"RSS 增量 2–6 KB/conn / sockstat tcp mem 上涨"不可能出现；判读节把"RSS 增量为 0"归因于"延迟分配"会误导排查方向（真实原因是对象被 GC）。修法：`conn, _ = srv.accept(); conns.append(conn)` 后再 register。

### scripts/t3-five-models.sh — 中

3. **[V] 默认参数失效，文档主用法只跑模型 1**：L80 `for i in "${@:-1 2 3 4 5}"` 在无参时经 bash 5.2 实测只迭代一次、`i="1 2 3 4 5"`，`atoi` 取 1 → 只运行阻塞模型，与文件头"不带参数则顺序运行全部"及 E3.1 步骤 1"一键编译并顺序运行五种模型"的直接用法矛盾（预期观察的五行输出只剩一行）。修法：`if [ $# -eq 0 ]; then set -- 1 2 3 4 5; fi; for i in "$@"`。

### scripts/t2-bufferbloat.sh — 中

4. **[R] 整形挂错方向，吞吐预期无法复现**：瓶颈 qdisc 挂在 ns2 侧 veth-bb2 的 **egress**，即 ns2→ns1 方向（ACK 与 ping 回程），而 L4 注释断言"ns2 侧 egress（即 ns1→ns2 方向）"——veth 语义恰好相反（对端发包走本端 ingress，不经本端 qdisc）。iperf3 客户端在 ns1、默认正向发数：数据路径（ns1→ns2）完全不受 10mbit 整形，仅 ACK 流被限速。后果：预期观察"吞吐≈10Mbit/s（打满）"失败（会显示数百 Mbit 量级），BDP 拐点判读失真；RTT 膨胀仍会间接出现（ping 回程排在被 ACK 填满的 netem 队列后），但幅度由 ACK 包长决定、与 md 描述的机理不符。E2.4 主路径（lo 单机版，lo 上双向都过 qdisc）不受影响。修法：整形挂 ns1 侧 veth-bb1 egress，或 iperf3 加 `-R`。

### T2-congestion-labs.md — 中

5. **[W] 环回 netem 的 RTT 口径写错（1× 应为 2×）**：E2.1 预期"rtt:~40"与判读"环回上 rtt 显示约 delay 的 1 倍而非 2 倍（netem 只在一个方向作用——lo 的出=入）"、E2.4"基线 ~50ms"。lo 上收发两个方向各过一次 egress qdisc，数据包+ACK 各延迟一次，RTT 应 ≈ 2×delay（40ms→~80ms；E2.4 基线 ~100ms）；该括号理由本身自相矛盾（"只在一个方向作用"若成立才是 1×，而"lo 的出=入"推出的恰是每包各过一次）。后果：学习者实测 ~2× 时会按判读误判实验失败。方向性结论（大缓冲膨胀/小缓冲钳制对照）不受影响。因本复检禁止执行 tc，标 [W]（netem-on-lo 双倍延迟是广泛记录的标准行为，置信度高），建议一次 `tc + ping` 定稿前实测修订。

### 低严重度

6. **[V] scripts/t2-cc-compare.sh**：`CCS=("${@:-}")` 在只传端口时实测得到 1 个空串元素，`[ ${#CCS[@]} -eq 0 ]` 永假，文档默认 `(reno cubic bbr)` 永不生效，并打出"WARN:  当前不可用（modprobe tcp_）"的怪消息。文档示例均显式传算法名，不受影响。
7. **[R] T5 E5.2 步骤 5 手工清理命令** `sudo ip netns del t5-victim t5-gw`：`ip netns del` 只接受一个 NAME，第二个 ns 依 iproute2 版本被忽略或报错 → t5-gw/网桥残留。脚本版本（逐个 del + 删网桥）正确。
8. **[V] labs/README.md 环境总设置**缺 `strace`（E3.1/E3.6/E4.2/E8.2 依赖；脚本均有检测+安装提示、E4.2 环境节给了就地安装命令，属可恢复缺口）；另 `socat` 装了但全库未用到。
9. **[V] 清理残留两处**：t2-cc-compare.sh 退出只删 qdisc，`iperf3 -s -D` 守护进程存留；t5-pmtud-blackhole.sh 开了 `net.ipv4.ip_forward=1` 但清理未保存/恢复原值（其余清理——sysctl backlog、iptables FORWARD 两条、netns/veth/网桥——均到位）。
10. **[R] t6 三个脚本的 `pip3 install --user`**：在 PEP 668（externally-managed，Ubuntu 23.04+）发行版会失败退出；Ubuntu 22.04（WSL2 常配）正常。可加 venv 回退。
11. **[V] scripts/t5-arp-spoof.sh** 未执行 md 预期观察中的"毒化后 ping 对照（DoS/MITM 两形态）"，止步于展示被毒化的 `ip neigh`（手工步骤有、形态说明也打印了）；一键覆盖度略低于文档承诺。
12. **[V] E2.1 预期表**把 cwnd 直接写成段数值（cwnd:10/20），`ss -ti` 实际输出字节数——表头已注明"bytes/MSS≈段数"、脚本已做 /1448 归一化，仅提示阅读时注意。
13. **[V] 占位符检查**：E3.7 `kill -USR1 <该PID>`（附 `jobs -p` 取法）、T5 E5.2/E5.3 拓扑块以注释缩写第二个 netns 的配置（完整命令在对应脚本内）——均为运行时值/有指引的缩写，不构成阻断。

## 好的做法（值得在库内推广的实验设计）

1. **"未覆盖条目也要交代理由"**：每份实验文件的对齐总结表都列出未覆盖 B1 条目并注明原因与衔接去向（纯记忆型/属其他主题/需扩展环境），使"实验↔考点"映射可审计、无暗坑。
2. **规则 12 的操作化**：不只喊口号——T2 逐实验二分"行为观察级/性能结论级"并写明各自"成功判据"；T8 每个判读节固定以"行为观察级，非生产结论"收尾；T3 对齐表逐行标级。这是把元规则变成可检查格式的范本。
3. **失败路径预置**：判读节普遍按"若看不到 X → 先查 Y（具体命令）"书写，且预判的都是真坑：E5.4 的"回环注入本地源 SYN 会被 martian 检查丢弃，必须走 netns 非本地源"、E5.3 的"忘 flush route cache 会得到本地 EMSGSIZE 而非黑洞"、E1.3 的"WSL2 环回对 TIME_WAIT bind 较宽"。可证伪标准落到了排错第一跳。
4. **降级阶梯设计**：每个非 WSL2 依赖都有语义等价替代（docker→`--sim/--parse-tx/--parse-update`；外网→内嵌 YANG 最小模型；arpspoof→scapy 手工帧；netstat→nstat；bitcoin-cli→纯 Python tx 解码器），主实验的"形态级"结论在最低配置下仍可取得。
5. **攻击实验的伦理与清理闭环**：T5 文件级伦理边界块 + 逐实验"防御映射"（机制根源→工程对策）；root 脚本一律 trap 清理（netns/veth/网桥/sysctl 恢复/自加的 iptables 规则撤销），t5-synscan 还保存并恢复 `tcp_max_syn_backlog` 原值。
6. **一键脚本自包含 + 可复现**：脚本内嵌全部产物（C 源码、Makefile、python、mock 服务器），合成数据固定种子（srand(42)/srand(7)），依赖缺失时先检测再给安装命令而非裸崩。
7. **教学点前置到工具选择**：E8.1 把"解释器底噪淹没 L1/L2"本身设计成第一个观察点、E2.2 用环回大 MSS 反向演示"MSS 语义失真"——把环境局限转化为教学内容。

## 附：复检覆盖度

- 9 份 md 全文通读；25 个脚本全文通读 + `bash -n` 全通过。
- 机械核验：35 实验 × 8 节 = 280/280；README 目录表 E 级计数（6/5/7/3/5/3/3/3）与实际一致；文档引用的脚本名与 `scripts/` 实有文件一一对应，无悬空引用。
- 实测验证：bash 5.2 展开行为两项（问题 3/6）、CPython socket GC 关 fd（问题 2）、t1 端口插值 python 片段可执行。
- 未执行：任何 iptables/tc/netns/iperf/scapy 实际命令（按复检纪律只读）；问题 5 因此标 [W] 待一次实机确认。

## 返工记录（2026-09-24，按问题清单逐项）

> 执行环境说明：本次返工在 Windows 主机进行，无法执行 tc/netns/docker 实机命令；验证以 `bash -n`、bash 5.x 展开行为复测、Python `ast.parse`/运行时语义复测、grep 机械核对完成。所有实验文档 8 节结构未动（修改后逐文件机械计数核对：T2 5×8、T3 7×8、T5 5×8、T6 3×8 全齐）。

### 高

1. **t7-gossip-inspect.sh 容器路径 lncli 子命令丢失** → 修复内容：L11 `LN()` 改为报告指明的兄弟脚本写法 `LN() { docker exec "$1" lncli --network=regtest "${@:2}"; }`，L62/65/69（两处）/79 四个调用点全部补传容器名（`LN "$ALICE" getinfo` 等），与 t7-openchannel.sh / t7-htlc-timeout.sh 完全对齐。→ 验证：`bash -n` 通过；用 mock 函数复测 `LN "$ALICE" getchaninfo --chan_id=x` 展开为 `docker exec alice lncli --network=regtest getchaninfo --chan_id=x`（子命令保留）；grep 确认文件内已无裸 `LN <子命令>` 调用。`--parse-update` 纯本机路径未触碰。

### 中

2. **E3.5 connfd 被 GC 即关** → 修复内容：T3-io-labs.md 内嵌代码改为 `conns = []` + `conn, _ = srv.accept(); conns.append(conn)` 后再 `ep.register(conn.fileno(), ...)`；步骤注释与判读节同步改写（"RSS 增量为 0"的排查第一跳改为"确认 conns 持有全部 conn 对象（对象被 GC 会立刻关 fd）"，再谈延迟分配）。→ 验证：改后代码块抽取后 `ast.parse` 语法通过；运行时最小复测：旧写法 `select` 探测 fd 在 GC 后报无效句柄（复现报告机理），新写法持引用后 fd 存活。
3. **t3-five-models.sh 默认参数只跑模型 1** → 修复内容：按报告修法改为 `if [ $# -eq 0 ]; then set -- 1 2 3 4 5; fi; for i in "$@"`（附一行原因注释）。→ 验证：`bash -n` 通过；bash 复测新写法迭代 5 次，旧写法 `"${@:-1 2 3 4 5}"` 复现为单次整串（1 2 3 4 5）。
4. **t2-bufferbloat.sh 整形挂错方向** → 修复内容：按报告修法（两案中取第一案）把 netem 与 fq_codel 的 qdisc 从 ns2 侧 veth-bb2 egress 移到 **ns1 侧 veth-bb1 egress**（数据方向），L4 语义注释改正并补一行 veth 方向语义说明（对端发包走本端 ingress）。→ 验证：`bash -n` 通过；grep 确认三处 `tc qdisc replace` 均为 `"$NS1"/"$V1"`。iperf3 客户端在 ns1、数据流 ns1→ns2 现经过整形队列，"吞吐≈10Mbit/s 打满 + ping RTT 膨胀"的预期与机理一致。
5. **E2.1/E2.4 环回 RTT 口径 1×→2×** → 修复内容：T2-congestion-labs.md 六处——E2.1 预期表 `rtt:~40`→`rtt:~80（=2×40ms）`、翻倍周期注 `≈40ms×2端?`→`环回≈2×40ms=80ms`、判读句改为"约 delay 的 **2 倍**（lo 的出=入：数据包与 ACK 各过一次 egress qdisc、各吃一次 delay）"；E2.4 基线 `~50ms`→`~100ms（2×50ms）`（步骤 4、预期表两行）、判读补"lo 上 RTT 基线即 2×delay，别把翻倍当成实验失败"。→ 验证：grep 六处全部落位；8 节计数不变。报告的 [W] 定级保留：本机无 Linux，netem-on-lo 双倍效应未做实机 `tc+ping` 终验，定稿前建议补一次（30 秒可完成：`tc qdisc add dev lo root netem delay 50ms && ping -c3 127.0.0.1` 应显 ~100ms）。

### 低

6. **t2-cc-compare.sh `CCS=("${@:-}")` 默认失效** → 修复内容：改为 `if [ $# -eq 0 ]; then set -- reno cubic bbr; fi; CCS=("$@")`（附注释）。→ 验证：`bash -n` 通过；bash 复测只传端口时 `n=3: reno cubic bbr`，旧写法复现 `n=1` 空串元素。
7. **T5 E5.2 手工清理一条命令删两个 netns** → 修复内容：T5-security-labs.md 步骤 5 拆为两条 `sudo ip netns del t5-victim` / `sudo ip netns del t5-gw`，并括注"`ip netns del` 一次只接受一个 NAME"。→ 验证：grep 确认全库 md 仅此一处多名字连写、已改正；脚本版本本就逐个删除，未动。
8. **README 工具清单缺 strace / socat 未用** → 修复内容：环境总设置 apt 安装行补 `strace`（E3.1/E3.6/E4.2/E8.2 依赖）、删 `socat`。→ 验证：grep 全库确认 socat 仅存在于该安装行（确无使用）；strace 在 6 个文件（3 md + 3 脚本）被依赖。
9. **清理残留两处** → 修复内容：①t2-cc-compare.sh cleanup 增加 `pkill -f "iperf3 -s -p $PORT"`（按端口限定）并同步头注释；②t5-pmtud-blackhole.sh 仿 t5-synscan 模式，先 `OLDFWD=$(sysctl -n net.ipv4.ip_forward)`（置于首次 cleanup 调用前，避开 set -u），cleanup 中恢复原值。→ 验证：`bash -n` 两脚本通过；grep 确认 pkill/OLDFWD 落位。
10. **t6 三脚本 pip3 --user 的 PEP 668 风险** → 修复内容：三脚本均加 venv 回退：`pip3 install --user` 失败时提示 externally-managed 可能性，回退 `python3 -m venv ~/t6venv` + venv 内 pip 安装（沿用 t6-netconf-mock 既有 ~/t6venv 惯例），两路皆败才报 MISSING（附 apt python3-venv 提示）；t6-config-pipeline 改为经 `$PY` 解释器执行内嵌 Python。T6 md E6.1 环境行同步补一句手工 venv 等价路径。→ 验证：三脚本 `bash -n` 通过；grep 确认各含一处 venv 回退分支。
11. **t5-arp-spoof.sh 缺毒化后 ping 对照** → 修复内容：补"形态 A（DoS）：关 ip_forward → ping 中断"与"形态 B（MITM）：开 ip_forward=1 → ping 恢复但经攻击者"两段实测 ping（紧接毒化结束执行，避免表项先被真网关纠正），前后打印 `ip neigh` 作旁证，ip_forward 保存/恢复原值。→ 验证：`bash -n` 通过；ping 失败路径带 `|| true` 不触 set -e；对照 md E5.2 步骤 4"对照 root 是否 ip_forward=1 各 ping 一次"承诺已兑现。
12. **E2.1 预期表 cwnd 写段数值 vs ss -ti 输出字节** → 处理：核对后**不改动**——表头已注明"cwnd(bytes/MSS≈段数)"，t2-cwnd-trace.sh 输出含 `cwnd_bytes`/`cwnd_x_MSS` 两列且以 MSS=1448 归一化，口径已自洽（报告亦定为阅读提示级）。→ 验证：grep 核对表头与脚本两列输出。
13. **占位符（E3.7 `<该PID>`、T5 拓扑缩写）** → 处理：**不改动**——`<该PID>` 附 `jobs -p`/`echo $!` 取法，T5 缩写均指向脚本内完整命令，报告判定不构成阻断。→ 验证：grep 核对指引文字在位。

### 返工后整体验证

- `bash -n`：scripts/ 全部 25 个脚本一次全量复跑，**全部通过**。
- 文档结构：修改过的 4 份 md（T2/T3/T5/T6）逐文件机械计数 8 节标题，与 E 级实验数一一对应（5/7/5/3 × 8），无缺失。
- knowledge/ 目录零改动；未执行任何 git 操作。
- 遗留一次实机验证项（见问题 5）：netem-on-lo RTT=2×delay 的 `tc+ping` 实测，建议在 WSL2/真机环境定稿前完成（30 秒级操作）。
