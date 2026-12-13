# 网络知识库体系化工程 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按 v2 规格完成四阶段：A2 修正 43 处审计错误 → B 读厚 8 份主题文件 → C 实验层（WSL2 可运行）→ D 调和与总验收。

**Architecture:** 主会话单线程合并 + 并行子代理（≤8 并发）分批产出；每阶段有外部化验收命令，exit 0 才算完成；审计/修正/产出三层均执行"生成者与评估者分离"。

**Tech Stack:** Markdown 知识库；git 检查点；grep/bash 验收脚本；WSL2 实验环境（设计态，本计划不要求运行实验）。

**Spec:** `docs/superpowers/specs/2026-09-23-topic-layer-design.md`（执行者必须同时读规格与本计划）

## Global Constraints

- books/ 修正仅限审计判定项（`audits/books/NN-*-audit.md` 的 ❌ 与 [V] 级 ⚠️）；**[R] 级存疑只加 `[待核]` 标注，禁止臆改**
- 归属错误（模式 B）改标"〔笔记作者延伸，非书中内容〕"，不删除内容
- 并行子代理并发 ≤8；遇 429/1302 即写 PROGRESS.md 台账并等待恢复（流程已在 D9 验证）
- 子代理不执行 git；主会话审 diff 后单线程 commit；commit 信息尾部加 `Co-Authored-By: Claude Code <noreply@anthropic.com>`
- 文件名 ASCII kebab-case；中文标题在文内 H1
- 来源层级纪律：主题/实验文件中书外知识标〔延伸〕；老书内容加年代标注（如 [1994·Stevens]）
- 每完成一个 Task 更新 PROGRESS.md（磁盘为唯一真值源）

## File Structure

```
修改： knowledge/books/01..15-*.md          # A2 最小修正（15 份）
修改： README.md, knowledge/TOPICS.md       # A2 索引层修正 + D 重写
创建： knowledge/topics/T1..T8-*.md          # B 主题层（8 份）
创建： labs/README.md                        # C 环境总设置
创建： labs/T1..T8-*-labs.md                 # C 实验文件（8 份）
创建： labs/scripts/*.sh                     # C 实验脚本
修改： PROGRESS.md, DECISIONS.md             # 每阶段更新
创建： audits/recheck/*.md                   # D 独立复检报告
```

主题/labs 文件名对照（全程统一，不得漂移）：

| 主题文件 | 实验文件 |
|---|---|
| knowledge/topics/T1-tcp-connection-management.md | labs/T1-tcp-labs.md |
| knowledge/topics/T2-congestion-control-and-performance.md | labs/T2-congestion-labs.md |
| knowledge/topics/T3-io-models-and-concurrent-servers.md | labs/T3-io-labs.md |
| knowledge/topics/T4-unix-design-philosophy.md | labs/T4-unix-philosophy-labs.md |
| knowledge/topics/T5-network-security.md | labs/T5-security-labs.md |
| knowledge/topics/T6-network-automation.md | labs/T6-automation-labs.md |
| knowledge/topics/T7-p2p-and-novel-protocols.md | labs/T7-p2p-labs.md |
| knowledge/topics/T8-hardware-network-intersection.md | labs/T8-hardware-labs.md |

---

## Phase A2 · 修正

### Task 1: 索引层修正（主会话直改）

**Files:**
- Modify: `README.md`（L3 计数断言）
- Modify: `knowledge/TOPICS.md`（T1 节 ~40ms 表述）

**Interfaces:**
- Produces: 正确的索引层计数（后续 Task 11 重写时不得回退此修正）

- [ ] **Step 1: 修 README 计数**

原文 L3："本知识库提炼自 16 本经典与近年专业书籍（源目录：`~/Documents/工作/网络`），共 15 份深度笔记（两对中英文原/译本各合并为一份）"
改为："本知识库提炼自 15 种经典与近年专业书籍（源目录共 17 个 PDF：`~/Documents/工作/网络`；Tanenbaum、Kurose 各有中英两版，各合并为一份笔记），共 15 份深度笔记"

- [ ] **Step 2: 修 TOPICS.md 平台限定**

T1 节考点级事实中"Nagle+延迟 ACK 组合可造成 ~40ms 停顿（交互协议设 TCP_NODELAY）"改为"Nagle+延迟 ACK 组合可造成显著停顿（Linux 典型 ~40ms；RFC 1122 上限 0.5s，BSD 系常见 ~200ms——交互协议设 TCP_NODELAY）"

- [ ] **Step 3: 验证**

Run: `cd C:/workspace/network && grep -c "15 种" README.md && grep -c "Linux 典型 ~40ms" knowledge/TOPICS.md`
Expected: 两个命令各输出 ≥1

- [ ] **Step 4: Commit**

```bash
git add README.md knowledge/TOPICS.md
git commit -m "fix(a2): 索引层计数与平台限定修正（README 16本→15种/17PDF；TOPICS 40ms 加平台限定）

Co-Authored-By: Claude Code <noreply@anthropic.com>"
```

### Task 2: 修正子代理批次 1（笔记 01–08）

**Files:**
- Modify: `knowledge/books/01..08-*.md`（8 份，各代理只碰自己那份）
- Read-only: `audits/books/01..08-*-audit.md`

**Interfaces:**
- Consumes: 审计报告（每份含行号级 ❌/⚠️/💡 清单）
- Produces: 修正后的 8 份笔记（Task 4 复检与 Phase B 读取对象）

- [ ] **Step 1: 并行派发 8 个 general-purpose 子代理（同一消息）**

统一任务书模板（参数见下表，模板中 `{{NOTE}}`/`{{AUDIT}}` 替换）：

```
你是修正执行者（依据独立审计报告，最小化修正）。对象笔记：{{NOTE}}。依据：{{AUDIT}}（先完整读报告再动手）。

执行规则（严格遵守）：
1. 只修报告 ❌ 错误 与 ⚠️ 中标注 [V] 的条目：按报告"更正"栏改写，保持原笔记行文风格与 markdown 结构；
2. ⚠️ 中标注 [R] 或 [W] 的条目：不动结论，仅在原句后加"〔待核：报告疑点摘录〕"内联标注；
3. 模式 B（归属错误，报告若判明"非书中内容"）：该节标题后加"〔笔记作者延伸，非书中内容〕"，内容保留；
4. 报告"结构与引用检查"中列出的笔误/断词/残句（如 Reacto r、ERN 残句、ADL→ADSL）：一并修复；
5. 若报告指出缺"与其他书关联"节：在"推荐精读章节"节之前补一节"## 与其他书目的关联"（≤10 行，引用系列内其他笔记书名即可）；
6. 禁止：重写未被判错的段落、扩充新知识、改动文件其他部分、执行任何 git 命令、修改 audits/ 下任何文件。

返回：≤150 字摘要（应用了几处修正/几处待核标注/几处归属改标）。
```

参数表：

| # | {{NOTE}} | {{AUDIT}} |
|---|---|---|
| 01 | knowledge/books/01-tanenbaum-computer-networks.md | audits/books/01-tanenbaum-audit.md |
| 02 | knowledge/books/02-kurose-top-down.md | audits/books/02-kurose-audit.md |
| 03 | knowledge/books/03-peterson-systems-approach.md | audits/books/03-peterson-audit.md |
| 04 | knowledge/books/04-tcpip-vol1-protocols.md | audits/books/04-tcpip-vol1-audit.md |
| 05 | knowledge/books/05-tcpip-vol2-implementation.md | audits/books/05-tcpip-vol2-audit.md |
| 06 | knowledge/books/06-tcpip-vol3-ttcp-http-unix.md | audits/books/06-tcpip-vol3-audit.md |
| 07 | knowledge/books/07-unp-vol1-sockets.md | audits/books/07-unp-vol1-audit.md |
| 08 | knowledge/books/08-unp-vol2-ipc.md | audits/books/08-unp-vol2-audit.md |

注意：03 号报告的 ❌1（表示格式三分类）置信为混合（[V]/[R]），按规则 1 执行但保留原意重写分类轴；其"第五版改动"[R] 项按规则 2 标待核。

- [ ] **Step 2: 429 处置预案**

若某代理返回 429/1302：在 PROGRESS.md"事件记录"追加一行（哪个代理、时间），等待下一任务批次时 SendMessage 恢复，勿立即重试。

- [ ] **Step 3: 验证（全部回报后）**

```bash
cd C:/workspace/network
# 1) 变更规模与报告条目同量级（防重写）：每份 diff 行数应在 10-80 行
git diff --stat knowledge/books/
# 2) 高危修正抽查（应全部命中修正后的正确值）
grep -q "20 字节" knowledge/books/02-kurose-top-down.md        # E3: 17→20
grep -q "SOL_SOCKET, SO_ERROR" knowledge/books/07-unp-vol1-sockets.md  # E1
grep -q "0.02 BTC" knowledge/books/14-lightning-network.md 2>/dev/null || true  # 14 号在批次 2，此处应无输出
# 3) 六要素补齐
for n in 04-tcpip-vol1-protocols 05-tcpip-vol2-implementation; do
  grep -q "与其他书" knowledge/books/$n.md || echo "MISSING 关联节: $n"
done
```
Expected: 无 MISSING 输出；diff 行数合理

- [ ] **Step 4: Commit（逐文件，可回溯）**

```bash
for n in 01-tanenbaum-computer-networks 02-kurose-top-down 03-peterson-systems-approach 04-tcpip-vol1-protocols 05-tcpip-vol2-implementation 06-tcpip-vol3-ttcp-http-unix 07-unp-vol1-sockets 08-unp-vol2-ipc; do
  git add knowledge/books/$n.md
  git commit -m "fix(a2): $n 按审计报告最小修正

Co-Authored-By: Claude Code <noreply@anthropic.com>"
done
```

### Task 3: 修正子代理批次 2（笔记 09–15）

**Files:**
- Modify: `knowledge/books/09..15-*.md`（7 份）

**Interfaces:** 同 Task 2（Consumes 09–15 审计报告；Produces 供 Task 4 复检）

- [ ] **Step 1: 并行派发 7 个子代理**

任务书模板与 Task 2 Step 1 完全相同（复制模板原文，勿引用"见 Task 2"）。参数表：

| # | {{NOTE}} | {{AUDIT}} |
|---|---|---|
| 09 | knowledge/books/09-apue.md | audits/books/09-apue-audit.md |
| 10 | knowledge/books/10-taoup.md | audits/books/10-taoup-audit.md |
| 11 | knowledge/books/11-linux-hp-server.md | audits/books/11-linux-hp-server-audit.md |
| 12 | knowledge/books/12-zero-trust-2nd.md | audits/books/12-zero-trust-audit.md |
| 13 | knowledge/books/13-net-automation-2nd.md | audits/books/13-net-automation-audit.md |
| 14 | knowledge/books/14-lightning-network.md | audits/books/14-lightning-audit.md |
| 15 | knowledge/books/15-computer-architecture-2024.md | audits/books/15-computer-architecture-audit.md |

注意：11 号"一致性哈希"节、13 号 §9 LLM 节为模式 B（改标〔笔记作者延伸〕）；13 号元信息年份/作者按报告多源结论直改（2022-07 / Adell）；15 号页数章数按报告双源结论直改（560 页 16 章）。

- [ ] **Step 2: 429 处置预案**

同 Task 2 Step 2（写入 PROGRESS.md，分批恢复）。

- [ ] **Step 3: 验证**

```bash
cd C:/workspace/network
git diff --stat knowledge/books/0[9]*.md knowledge/books/1*.md
grep -q "0.02 BTC" knowledge/books/14-lightning-network.md           # E1 金额
grep -q "2022" knowledge/books/13-net-automation-2nd.md              # E1 年份
grep -q "560" knowledge/books/15-computer-architecture-2024.md       # E1 页数
grep -q "红黑树" knowledge/books/11-linux-hp-server.md                # E1 Nginx 定时器
grep -q "笔记作者延伸" knowledge/books/11-linux-hp-server.md          # 模式 B 改标
grep -q "与其他书" knowledge/books/12-zero-trust-2nd.md || echo "MISSING 关联节 12"
grep -q "与其他书" knowledge/books/13-net-automation-2nd.md || echo "MISSING 关联节 13"
grep -q "七条" knowledge/books/12-zero-trust-2nd.md                  # NIST tenets
```
Expected: 各 grep 命中；无 MISSING

- [ ] **Step 4: Commit（逐文件）**

```bash
for n in 09-apue 10-taoup 11-linux-hp-server 12-zero-trust-2nd 13-net-automation-2nd 14-lightning-network 15-computer-architecture-2024; do
  git add knowledge/books/$n.md
  git commit -m "fix(a2): $n 按审计报告最小修正

Co-Authored-By: Claude Code <noreply@anthropic.com>"
done
```

### Task 4: A2 独立复检（评估者分离）

**Files:**
- Create: `audits/recheck/a2-recheck.md`

**Interfaces:**
- Consumes: 修正后的 15 份笔记 + 原 15 份审计报告
- Produces: 复检结论（Phase B 启动的前置条件）

- [ ] **Step 1: 派发 1 个复检子代理**

任务书：

```
你是 A2 修正的独立复检员（评估者，与修正执行者分离）。对 C:\workspace\network 下 15 份笔记（knowledge/books/01..15）执行抽查复检：

1. 逐份核对"审计报告 ❌ 清单"（audits/books/NN-*-audit.md）中的每一条错误：在修正后的笔记里找到对应位置，判定 已修正/未修正/改错方向（修正引入新错误）；
2. 抽查每份笔记 2 条 [V] 级 ⚠️ 的改写质量；
3. 检查 [待核] 标注存在且未篡改原结论（对照 git：git log/diff 可用，只读）；
4. 检查无人越权重写：git diff ab35493..HEAD --stat 各文件行数量级合理（<100 行/份）。

报告写入 C:\workspace\network\audits\recheck\a2-recheck.md：## 总判定（通过/不通过）→ ## 未修正项清单（笔记号+条目号）→ ## 改错方向项 → ## 抽查质量。返回 ≤150 字摘要。
```

- [ ] **Step 2: 验证**

Run: `grep -q "通过" audits/recheck/a2-recheck.md && echo RECHECK-PASS`
Expected: RECHECK-PASS（若不通过，按"未修正项清单"回 Task 2/3 参数重派对应笔记，最多一轮返工）

- [ ] **Step 3: 更新台账并 Commit**

```bash
# PROGRESS.md：Phase A2 状态改 ✅（含复检结论一行）；DECISIONS.md 追加 D14：A2 修正完成，遗留 [待核] N 处
git add -A && git commit -m "fix(a2): 独立复检通过，Phase A2 完成

Co-Authored-By: Claude Code <noreply@anthropic.com>"
```

---

## Phase B+C · 读厚与实验层

### Task 5: T1 主题范文（主会话）

**Files:**
- Create: `knowledge/topics/T1-tcp-connection-management.md`

**Interfaces:**
- Consumes: 修正后笔记 04/07（主），01/02/05/11（次）
- Produces: 冻结的范文（Task 7 七个代理的任务书附件）；9 节模板实例

- [ ] **Step 1: 通读修正后源笔记**

Read: `knowledge/books/04-tcpip-vol1-protocols.md`、`07-unp-vol1-sockets.md` 全文；`01/02/05/11` 中 TCP 相关章节（A2 修正后的版本）。

- [ ] **Step 2: 按模板写 T1（双区 9 节，目标 20–30KB）**

内容大纲（必须覆盖，行文自定）：
- A1 概念阶梯：为什么需要连接（不可靠信道上的可靠字节流）→ 三次握手为什么够/两次为什么不够 → 状态机全景 → 挥手与半关闭 → TIME_WAIT → RST 语义 → keepalive/persist
- A2 原理深化：每步的报文级细节（选项协商 MSS/WS/SACK/TS、SYN 队列与 accept、FIN 序列、2MSL 推导、RST 五触发、半开检测）——[04] 为事实基线，[07] 给 API 面，[05] 给 4.4BSD 实现面并标 [1995·4.4BSD]，[01][02] 给推导
- A3 跨书视角差：TIME_WAIT 三视角（04 为什么/07 怎么办/11 重启实战）；握手在 02 的 rdt 框架下如何推导；05 的实现约束如何解释 07 的 API 行为
- A4 工程细节与边界条件：年代双层标注（SYN flood 与 syncookies 演进、tcp_tw_reuse/recycle 变迁——[2013] vs [2024·recycle 已移除]）；平台差异（Linux vs BSD 的 SYN 队列行为）
- B1 考点级事实表：≥ TOPICS.md T1 节全部条目 + 04/07 审计修正后的补充事实（表格式）
- B2 排错路径：连接不上（SYN 丢/队列满/防火墙）→ 建立后卡死（窗口/MTU）→ 重置（RST 五源定位）→ TIME_WAIT 占满（reuse/端口范围）——现象→定位命令→判定
- B3 对比表：挥手方向×半关闭；RST vs FIN；SO_REUSEADDR vs SO_REUSEPORT vs SO_LINGER
- B4 陷阱清单：≥10 条（含审计发现：TIME_WAIT 重发的是 ACK 非 FIN+ACK[07 修正]）
- 关联：复习三角（沿用 TOPICS）+ 指回 books/04、07、05 深读链接 + 前置"labs/T1-tcp-labs.md（Task 6 产出）"

- [ ] **Step 3: 验证**

```bash
for s in "A1 概念阶梯" "A2 原理深化" "A3 跨书视角差" "A4 工程细节" "B1 考点级事实" "B2 排错" "B3 横向对比" "B4 陷阱清单" "## 关联"; do
  grep -q "$s" knowledge/topics/T1-tcp-connection-management.md || echo "MISSING: $s"
done
wc -c knowledge/topics/T1-tcp-connection-management.md   # 20000-30000
```
Expected: 无 MISSING；字数在区间

- [ ] **Step 4: 用户冻结点 + Commit**

呈现 T1 给用户（结构+两段样文），获得"冻结"确认后：
```bash
git add knowledge/topics/T1-tcp-connection-management.md
git commit -m "feat(b): T1 主题范文（TCP 连接管理，双区 9 节）

Co-Authored-By: Claude Code <noreply@anthropic.com>"
```

### Task 6: labs 环境总设置 + T1 实验范文（主会话）

**Files:**
- Create: `labs/README.md`
- Create: `labs/T1-tcp-labs.md`
- Create: `labs/scripts/t1-handshake.sh`（E1.1 的脚本化版本）

**Interfaces:**
- Consumes: Task 5 的 T1 主题文件（B1 知识点清单）
- Produces: 实验模板实例 + 环境预检脚本（Task 7 附件）

- [ ] **Step 1: 写 labs/README.md**

内容：WSL2+Ubuntu 环境一次性准备（`sudo apt install tcpdump netcat-openbsd socat iperf3 nmap python3 build-essential`；tcpdump 能力 `sudo setcap cap_net_raw,cap_net_admin+eip $(which tcpdump)` 或直接 sudo）；环境预检命令块（逐项检查并打印 OK/MISSING：wsl 上下文 `/proc/version` 含 microsoft、tc/netem 模块 `modprobe sch_netem`、unprivileged 约束说明）；分级说明（E/V/Q）与规则 12 声明：本机实验结论止于"行为观察"，不作生产性能结论；需要多机/真实设备的实验统一标〔需扩展环境〕。

- [ ] **Step 2: 写 labs/T1-tcp-labs.md（E 级 6 个，每实验 8 节齐全）**

实验清单（每个按规格 §3 模板完整展开，含可复制命令与预期 tcpdump 输出示例）：
- E1.1 三次握手与选项协商（tcpdump -i lo port X；预期 SYN→SYN/ACK→ACK 及 MSS/NOP/WS）＋ 变体：为什么两次不够（kill -STOP 对端观察）
- E1.2 TIME_WAIT 实证（短连接后 `ss -tan state time-wait`；2MSL 计时观察；FIN 重发的是 ACK）
- E1.3 SO_REUSEADDR 重启演示（两个 nc 服务器，bind 同端口对照）
- E1.4 Nagle×延迟 ACK 停顿测量（python 小脚本 write-write-read 模式，TCP_NODELAY 对照组，预期 Linux ~40ms 量级）
- E1.5 RST 触发复现（未监听端口 / SO_LINGER=0 / 已关闭连接再写，三种各一段）
- E1.6 半开连接探测（iptables DROP 单向后的 send 行为与错误报告时点）

- [ ] **Step 3: 写 labs/scripts/t1-handshake.sh**

```bash
#!/usr/bin/env bash
# E1.1 脚本化：抓一次完整握手+挥手，打印关键行。用法：sudo bash t1-handshake.sh [端口]
set -euo pipefail
PORT="${1:-9001}"
IFACE=lo
tcpdump -ni "$IFACE" "tcp port $PORT" -l > /tmp/t1-handshake.txt &
TPID=$!
sleep 0.3
( exec 3<>/dev/tcp/127.0.0.1/$PORT; sleep 0.2; exec 3<&- 3>&- ) 2>/dev/null &
# 注：本机无监听时演示 RST；配合 python -m http.server $PORT 可看握手
sleep 1
kill $TPID 2>/dev/null || true
grep -E "Flags \[S\]|Flags \[S.\]|Flags \[\.\]|Flags \[F" /tmp/t1-handshake.txt | head -12
echo "--- 完整输出在 /tmp/t1-handshake.txt"
```

- [ ] **Step 4: 验证**

```bash
for s in "覆盖知识点" "目的" "原理预告" "环境" "步骤" "预期观察" "判读" "优化与变体"; do
  c=$(grep -c "$s" labs/T1-tcp-labs.md); [ "$c" -ge 6 ] || echo "MISSING $s x6 (got $c)"
done
bash -n labs/scripts/t1-handshake.sh && echo SCRIPT-SYNTAX-OK
```
Expected: 无 MISSING；SCRIPT-SYNTAX-OK

- [ ] **Step 5: Commit**

```bash
git add labs/
git commit -m "feat(c): labs 环境总设置 + T1 实验范文（6 个 E 级实验 + 握手脚本）

Co-Authored-By: Claude Code <noreply@anthropic.com>"
```

### Task 7: T2–T8 主题+实验并行产出（7 个子代理）

**Files:**
- Create: `knowledge/topics/T2..T8-*.md`（7 份，名称见 File Structure 对照表）
- Create: `labs/T2..T8-*-labs.md`（7 份）
- Create: `labs/scripts/`（各代理按需，命名 `<topic>-<实验号>.sh`）

**Interfaces:**
- Consumes: T1 主题范文 + T1 实验范文（风格锚点）；修正后书笔记（读取范围=规格 §8.2 映射表）
- Produces: Phase D 的调和对象

- [ ] **Step 1: 并行派发 7 个子代理（同一消息，并发 7 ≤8）**

任务书模板（`{{TOPIC}}`/`{{FILES}}`/`{{PRIMARY}}`/`{{SECONDARY}}`/`{{TOPICFILE}}`/`{{LABSFILE}}`/`{{E1}}` 替换）：

```
你是知识融合工程师。产出两个文件（顺序：先主题后实验，实验的知识点必须与主题 B1 对齐）：

【文件 1】C:\workspace\network\{{TOPICFILE}} —— 主题"{{TOPIC}}"
【文件 2】C:\workspace\network\{{LABSFILE}} —— 对应实验集

必读（按序）：
1. C:\workspace\network\knowledge\topics\T1-tcp-connection-management.md（冻结范文——结构/详略/[书号]密度/年代标注全部以此为准）
2. C:\workspace\network\labs\T1-tcp-labs.md（实验范文——8 节模板以此为准）
3. 主读书笔记：{{PRIMARY}}
4. 次读书笔记（选读相关节）：{{SECONDARY}}

主题文件要求：双区 9 节（A1 概念阶梯/A2 原理深化/A3 跨书视角差/A4 工程细节与边界条件/B1 考点级事实表/B2 排错决策路径/B3 横向对比表/B4 陷阱清单/关联）；知识句尾标 [书号]；老书内容加年代标注（[1994·Stevens]/[2003·Raymond]/[2013·游双] 等）；书外知识标〔延伸〕；A3 必须覆盖 C:\workspace\network\knowledge\TOPICS.md 对应 Tn 节列出的全部视角，B1 ≥ 其全部考点事实。篇幅：{{SIZE}}。

实验文件要求：E 级实验 {{E1}} 个，每个 8 节（覆盖知识点→指回主题 B1/目的/原理预告/环境/步骤/预期观察/判读/优化与变体）；WSL2 可运行（工具限 tcpdump/ss/nc/socat/iperf3/nmap/python3/gcc）；需多机/真机的标〔需扩展环境〕并给 ip netns 或容器替代；每实验"判读"节区分"行为观察"与"性能结论"。实验方向建议（可调整但需覆盖知识点）：{{EIDEAS}}

禁止：修改 knowledge/books/、knowledge/topics/T1*、labs/T1*、audits/；执行 git；编造书中没有的内容并标为书内容（不确定就标〔延伸〕）。

返回：≤150 字摘要（两文件字节数、E 级实验数、有无〔需扩展环境〕项）。
```

参数表：

| TOPIC | TOPICFILE（knowledge/topics/） | LABSFILE（labs/） | PRIMARY | SECONDARY | SIZE | E1 | EIDEAS |
|---|---|---|---|---|---|---|---|
| T2 拥塞控制与性能 | T2-congestion-control-and-performance.md | T2-congestion-labs.md | 04 | 01,02,03,15 | 20–30KB | 5 | ss -i 看 cwnd 锯齿；netem 丢包下 Reno/CUBIC/BBR 对比；SACK 与乱序恢复；bufferbloat 复现（大 buffer+netem delay）；ECN 观察与关断对照 |
| T3 I/O 模型与高并发服务器 | T3-io-models-and-concurrent-servers.md | T3-io-labs.md | 09,07,11 | 08 | 20–30KB | 7 | 五种 I/O 模型各一最小程序对照；select/poll/epoll 基准；ET 漏读事故复现；EPOLLONESHOT 竞争演示；C10K 每连接内存实测；sendfile vs read+write 的 syscall 计数（strace）；self-pipe 统一事件源 |
| T4 Unix 设计哲学 | T4-unix-design-philosophy.md | T4-unix-philosophy-labs.md | 10 | 06,07,08,09,11 | 10–18KB | 3 | 管道组合 vs 单体程序（时间/代码量对照）；透明性实验（strace/ltrace 观察程序行为可预测性）；微语言案例（sh -c 数据流） |
| T5 网络安全 | T5-network-security.md | T5-security-labs.md | 12 | 01,02,04,14 | 15–22KB | 5 | mTLS 握手观察（openssl s_client 双向认证）；ARP 欺骗隔离演示（ip netns+arpspoof，标〔需扩展环境〕给 netns 替代）；防火墙规则对 PMTUD 黑洞的复现；端口扫描与 SYN cookie 行为；证书链验证失败样例 |
| T6 网络自动化 | T6-network-automation.md | T6-automation-labs.md | 13 | 05 | 10–18KB | 3 | YANG 模型 lint（pyang）；容器内 NETCONF 会话（openconfig/yang 容器，标〔需扩展环境〕）；NetBox 容器 API 增删查〔需扩展环境〕 |
| T7 P2P 与新型协议 | T7-p2p-and-novel-protocols.md | T7-p2p-labs.md | 14 | 01,03 | 10–18KB | 3 | bitcoin regtest+lnd 双节点开通道/支付/发票（docker compose，标〔需扩展环境〕）；HTLC 超时行为观察；gossip 消息 dump（lncli getchaninfo） |
| T8 硬件-网络交叉 | T8-hardware-network-intersection.md | T8-hardware-labs.md | 15 | 03,07,11 | 10–18KB | 3 | 延迟数量级实测（lmbench 风格微基准：内存/磁盘/管道/环回 RTT 各一）；零拷贝路径 CPU 计数（perf stat 对照 sendfile）；中断分布观察（/proc/interrupts + RSS） |

- [ ] **Step 2: 429 处置预案**

同 Task 2 Step 2：PROGRESS.md 记台账，SendMessage 分批恢复，恢复时附原任务书。

- [ ] **Step 3: 验证（全部回报后）**

```bash
cd C:/workspace/network
# 主题 9 节
for f in knowledge/topics/T*.md; do
  for s in "A1 概念阶梯" "A2 原理深化" "A3 跨书视角差" "A4 工程细节" "B1 考点级事实" "B2 排错" "B3 横向对比" "B4 陷阱清单" "## 关联"; do
    grep -q "$s" "$f" || echo "MISSING: $s in $f"
  done
done
# labs 8 节（每文件至少 3 个实验 → 每节 ≥3 次出现）
for f in labs/T*.md; do
  case "$f" in *T1-*) continue;; esac
  for s in "覆盖知识点" "目的" "原理预告" "环境" "步骤" "预期观察" "判读" "优化与变体"; do
    c=$(grep -c "$s" "$f"); [ "$c" -ge 3 ] || echo "MISSING: $s x3 in $f (got $c)"
  done
done
# 脚本语法
for s in labs/scripts/*.sh; do bash -n "$s" || echo "SYNTAX-FAIL: $s"; done
# 源层未被污染
git diff --stat ab35493..HEAD -- knowledge/books/ | tail -1   # 应仅含 A2 修正的行数，无新增
echo CHECK-DONE
```
Expected: 无 MISSING/SYNTAX-FAIL 输出，最后输出 CHECK-DONE

- [ ] **Step 4: Commit（逐主题对：主题+实验+脚本一起）**

```bash
for t in "T2-congestion-control-and-performance T2-congestion-labs" "T3-io-models-and-concurrent-servers T3-io-labs" "T4-unix-design-philosophy T4-unix-philosophy-labs" "T5-network-security T5-security-labs" "T6-network-automation T6-automation-labs" "T7-p2p-and-novel-protocols T7-p2p-labs" "T8-hardware-network-intersection T8-hardware-labs"; do
  set -- $t
  git add "knowledge/topics/$1.md" "labs/$2.md" labs/scripts/ 2>/dev/null
  git commit -m "feat(bc): $1 主题文件 + $2 实验集

Co-Authored-By: Claude Code <noreply@anthropic.com>"
done
```

### Task 8: B+C 独立复检（评估者分离，回应用户"检查所有输出"）

**Files:**
- Create: `audits/recheck/bc-recheck.md`

**Interfaces:**
- Consumes: 8 份主题文件 + 8 份实验文件 + TOPICS.md（覆盖基准）
- Produces: 复检结论（Phase D 启动前置）

- [ ] **Step 1: 派发 2 个复检子代理（并行）**

复检员 A（主题内容）任务书：

```
你是主题层独立复检员。对象：C:\workspace\network\knowledge\topics\T2..T8（T1 已由主会话范文制）。逐份：
1. 对照 knowledge/TOPICS.md 对应 Tn 节：A3 视角覆盖是否齐全、B1 考点事实是否全含（列缺项）；
2. 抽查 10 条事实性断言的正确性（重点：曾审计出错的领域——TCP/拥塞/API 常量/版本年代）；
3. 检查 [书号] 引用合法性（01–15）与年代标注/〔延伸〕纪律；
4. 检查与 T1 范文的结构一致性。
报告写 C:\workspace\network\audits\recheck\bc-recheck-topics.md：## 总判定 → ## 缺项清单 → ## 事实疑点。返回 ≤150 字摘要。
```

复检员 B（实验可用性）任务书：

```
你是实验层独立复检员。对象：C:\workspace\network\labs\（README + T1..T8）。逐实验：
1. 8 节齐全性；命令可复制性（无占位符、路径存在性假设合理）；
2. WSL2 可行性判定：每个命令在标准 WSL2+Ubuntu 是否可跑（root/内核模块/多机需求），不可跑的是否已标〔需扩展环境〕并给了 netns/容器替代；
3. 预期观察与判读是否可证伪（写明了看到什么算失败）；
4. 规则 12 纪律：判读节是否区分"行为观察/性能结论"。
报告写 C:\workspace\network\audits\recheck\bc-recheck-labs.md：## 总判定 → ## 问题清单（按文件）。返回 ≤150 字摘要。
```

- [ ] **Step 2: 验证与返工**

Run: `grep -c "通过" audits/recheck/bc-recheck-topics.md audits/recheck/bc-recheck-labs.md`
Expected: 各 ≥1。缺项/事实疑点按清单 SendMessage 对应产出代理返工（每代理附复检报告对应节），一轮为限；返工后重跑本 Step。

- [ ] **Step 3: Commit**

```bash
git add -A && git commit -m "test(bc): B+C 独立复检通过

Co-Authored-By: Claude Code <noreply@anthropic.com>"
```

---

## Phase D · 调和与总验收

### Task 9: 索引层重写与三方互链

**Files:**
- Modify: `knowledge/TOPICS.md`（重写为主题层索引）
- Modify: `README.md`（导航加入主题层/实验层入口）

**Interfaces:**
- Consumes: 8 主题 + 8 实验文件（摘要从各文件首行引用块提取）
- Produces: 最终导航结构

- [ ] **Step 1: 重写 TOPICS.md**

结构：标题 + 一段定位（主题层入口，指向 topics/T*.md 与 labs/）；T1–T8 每节压缩为：3–5 行摘要（从主题文件提取）+ 链接（主题文件相对路径 `topics/Tn-*.md` + 实验文件 `../labs/Tn-*-labs.md`）+ 保留并核对"高频跨书三角形"5 组（链接化）；文末保留"审计与修正说明"一段（指向 audits/AUDIT-REPORT.md，注明 [待核] 机制）。

- [ ] **Step 2: 更新 README.md**

- §二"主题域交叉地图"改为指向 topics/ 的索引页链接（不重复内容，DRY）；
- §三学习路径中各步骤追加对应主题文件链接；
- 新增"§实验体系"小节：labs/README 链接 + E/V/Q 分级说明一行 + 规则 12 声明一行；
- 核对 §四维护约定与现状一致（编号、模板、来源纪律三句）。

- [ ] **Step 3: 验证（链接可达，per-file 基目录解析）**

```bash
cd C:/workspace/network
status=0
while read -r f p; do
  d=$(dirname "$f"); [ -f "$d/$p" ] || { echo "BROKEN: $p in $f"; status=1; }
done < <(for f in README.md knowledge/TOPICS.md knowledge/topics/*.md labs/*.md; do
  grep -oE '\]\([^)]+\)' "$f" | tr -d ']()' | grep -vE '^(http|#)' | sed "s|^|$f |"
done)
[ $status -eq 0 ] && echo LINKS-OK
```
Expected: LINKS-OK

- [ ] **Step 4: Commit**

```bash
git add knowledge/TOPICS.md README.md
git commit -m "feat(d): TOPICS 重写为主题层索引，README 加主题/实验入口与三方互链

Co-Authored-By: Claude Code <noreply@anthropic.com>"
```

### Task 10: 总验收与收尾

**Files:**
- Modify: `PROGRESS.md`、`DECISIONS.md`
- Create: 无新文件

**Interfaces:**
- Consumes: 全部产出
- Produces: exit 0 的总验收（工程完成判定）

- [ ] **Step 1: 运行总验收命令（规格 §8.4 + labs 合并版）**

```bash
cd C:/workspace/network && status=0
for f in knowledge/topics/T*.md; do
  for s in "A1 概念阶梯" "A2 原理深化" "A3 跨书视角差" "A4 工程细节" "B1 考点级事实" "B2 排错" "B3 横向对比" "B4 陷阱清单" "## 关联"; do
    grep -q "$s" "$f" || { echo "MISSING: $s in $f"; status=1; }
  done
done
for f in labs/T*.md; do
  for s in "覆盖知识点" "目的" "原理预告" "环境" "步骤" "预期观察" "判读" "优化与变体"; do
    grep -q "$s" "$f" || { echo "MISSING: $s in $f"; status=1; }
  done
done
for s in labs/scripts/*.sh; do bash -n "$s" || { echo "SYNTAX: $s"; status=1; }; done
while read -r f p; do
  d=$(dirname "$f"); [ -f "$d/$p" ] || { echo "BROKEN: $p in $f"; status=1; }
done < <(for f in README.md knowledge/TOPICS.md knowledge/topics/*.md labs/*.md; do
  grep -oE '\]\([^)]+\)' "$f" | tr -d ']()' | grep -vE '^(http|#)' | sed "s|^|$f |"
done)
[ $status -eq 0 ] && echo ALL-CHECKS-PASSED
exit $status
```
Expected: `ALL-CHECKS-PASSED`，退出码 0

- [ ] **Step 2: 退出五项自查（全局会话纪律）**

构建（验收命令 exit 0）/ 测试（复检报告 3 份均"通过"）/ 进度（PROGRESS.md 各 Phase ✅）/ 临时工件（/tmp 下实验输出不属仓库；确认无 .bak/中间文件 `git status --porcelain` 为空）/ 启动路径（README 导航可用：从 README 能 3 跳内到达任一主题/实验/书笔记）。

- [ ] **Step 3: 最终 Commit**

```bash
git add -A && git commit -m "chore: 工程收尾——总验收 ALL-CHECKS-PASSED，台账定稿

Co-Authored-By: Claude Code <noreply@anthropic.com>" && git log --oneline | head -5
```

---

## Self-Review 记录

1. **Spec coverage**：A2（Task 1–4 含复检）✓；B 读厚三纪律（Task 5 大纲内嵌年代标注/延伸纪律/深度恢复）✓；C 模板+分级+环境+规则12（Task 6–7）✓；D 调和+总验收+链接（Task 9–10）✓；规格 §6 风险对策（429 预案 Task 2/7 Step 2、越权重写检测 Task 2/3 Step 3、复检分离 Task 4/8）✓；规格 §1 索引层修正（Task 1）✓。
2. **Placeholder 扫描**：无 TBD/TODO；EIDEAS/大纲均为具体内容非占位。
3. **命名一致性**：File Structure 对照表与各 Task 参数表逐一核对一致；commit 信息前缀 fix(a2)/feat(b)/feat(c)/feat(bc)/feat(d)/test/chore 统一。
