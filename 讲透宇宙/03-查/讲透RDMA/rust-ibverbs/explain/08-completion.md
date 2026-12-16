# 08 · completion.rs：完成层——事件通道、双 poll 路径与懒读 WC

> 源码：`ibverbs/src/completion.rs`（1347 行，全库第二大；裸 `:N` 均指此文件）｜行号锚全源码核实

## ① 角色定位

完成层是 RDMA 的"收割子系统"：每个 work request 的结局（成功/失败/冲刷）以 Work Completion 形式落进 CQ，本文件把 `ibv_cq_ex` 扩展接口包成三件套——**CompletionChannel**（通知的 fd 通道）、**CompletionQueue + 双 poll 路径**（懒读 `poll` :1117 / 批量 `poll_into` :1193）、**WorkCompletion 借用句柄**（字段懒读，:733）。同时承载纯类型层：25 态 `WcStatus`（:464）、22 态 `WcOpcode`（:609）、`WcFields`/`WcFlags`（:413/:436），以及被 rdmacm 复用的两个私有工具 `wait_readable`（:24）与 `set_nonblocking`（:50，rdmacm.rs:431 引用）。

## ② 内部结构

- **通道族**：`CompletionChannel`（:93，`Arc<CompletionChannelInner>`）→ inner（:97-101，`_ctx` 反向延寿 + `cc` 裸指针）→ Drop（:106-114）`ibv_destroy_comp_channel`。`new`（:120-134）创建即设非阻塞（:132），失败靠半成品 drop 回滚（:131）。
- **队列族**：`CompletionQueueBuilder`（:235-244，五字段：容量/cq_context/comp_vector/wc_flags/comp_channel）；`build`（:321-374）三道前置检查——容量 0 与 >i32::MAX 拒绝（:324-329，**provider 对 u32 容量做无符号算术回绕，mlx5 会把 u32::MAX 当一条队列** ：322-323 注释）、跨 Context 通道拒绝（:332-339，内核查创建方文件表只回 EBADF）、通道引用计数防抢先销毁（:340-342）；随后**无条件请求四个标准字段**（BYTE_LEN/IMM/QP_NUM/SRC_QP，:346-350）保证懒读访问器永远可用，再叠用户 extras，走 sys shim 的 `ibv_create_cq_ex`（:362-365，shim 详见组1 01 篇）。`CompletionQueueInner`（:377-381）Drop（:383-399）`ibv_destroy_cq`，**通道引用在 destroy 之后才释放**（:395-398，provider 要求的顺序）。
- **类型层**：`WcStatus`（:464-516，RD 专属四态 + TM 两态 + `Unknown(u32)` 兜底 :515）+ From（:518-549）+ Display 人类可读（:551-582）；`WcError{status,vendor_err}`（:587-592）；`WcOpcode`（:609-652）同构，Display 输出 **C 头原名**（:683-712）。
- **WC 读取层**：`wc_reader!` 宏（:717-725）——可选字段经 provider 懒读函数指针读，**未请求该字段的队列上 reader 为 None，读即 panic 并点名字段**；`WorkCompletion<'iter>`（:733-736）借 `Completions` 迭代器（:735，生命周期钉死"下一条 next 前必须丢弃"）。

## ③ 外部连接（图谱节点）

| 邻居 | 关系 |
|---|---|
| context.rs:125/:142 | `create_cq` 产 builder；`create_comp_channel` 产通道（唯一入口）|
| qp.rs | QP 持 `&cq` 双向关联；`SendOp::solicited`（:1225 文档）决定 solicited-only 通知；`Completions` 死锁条款（:992-1012）点名 mlx5/hns/ionic 锁序 |
| rdmacm.rs | `wait_readable`/`set_nonblocking`/`deadline_after`（:14）被复用（rdmacm.rs:431/:504/:1726）|
| ibverbs-sys lib.rs | `start_poll/next_poll/end_poll` 函数指针、`ibv_poll_cq` shim（sys lib.rs:525）|
| tests/loopback.rs | `wait_for_completion` :575、`event_driven_completion` :1810、`shared_completion_channel` :2140、`completion_timestamps` :1685、`extended_wc_fields` :1732 |
| address.rs | `addressing()`（:948-965，pub(crate)）把 ex WC 回填经典 ibv_wc 供 `AddressHandleAttribute::from_wc` 派 UD 回程路由 |

## ④ 数据流：三条收割路径

**A. 纯轮询（loopback.rs:54-72 主路径）**：`cq.poll()`（:1117-1151）调 `start_poll`（:1125）——返回 0 即定位首个 WC（`open:true,first:true` :1127-1133）；**ENOENT = 空队列且不欠 end_poll**（:1135-1143）；**EBUSY = wallclock 队列上内核正在刷时钟信息，自旋重试**（:1144，mlx5/ionic 特有）；负码（非 errno）→ `provider_poll_failure`（:1147→:61-67，mlx5/hns 报畸形完成项）。`Completions::next`（:1039-1054）首条免 next_poll（:1043-1044），后续 next_poll 非 0 即 `done`（:1045-1048）；Drop 调 end_poll（:1057-1066，`#[inline]` 免多余调用）。**lending iterator**：借出句柄与推进互斥（:983-985）故无法实现 `Iterator`，只能 `while let`。

**B. 事件驱动（loopback.rs:575-631 范式）**：`create_comp_channel` → `create_cq(64).set_comp_channel(&ch).set_context(id)` → 循环：**先 arm 后 drain**（loopback.rs:604-606 注释：arm 之后再 poll，堵住"poll 与 arm 之间落完成"的竞态窗口；反向顺序会出现永远等不到的通知）→ `drop(completions)` 释放 poll 锁再阻塞（loopback.rs:614，**live Completions 持锁，阻塞即死锁**）→ `channel.wait(timeout)`（:183-200）**先白拿一次 get_event**（:186-188，已挂起的通知零成本直取），否则 poll(2) fd 可读后再取，**被其它线程抢先就回炉再等**（:190-199）。`get_event`（:151-165）：EAGAIN→None（:157-159）、成功即**自动 ack**（:163，每个 `ibv_get_cq_event` 必须配对 ack）、返回值是建队时的 `set_context` cookie（:164）——**多 QP 共享一通道靠 cookie 分流**（测试 loopback.rs:2140-2259：CTX_A/CTX_B 两个 CQ 一个 fd，:2218-2231 按 context 分派后再 re-arm+drain）。`req_notify`（:1238-1257）：**无通道的队列直接 Ok**（:1241-1243——EFA 会打不存在的门铃、ionic 报 ENOENT，行为分歧干脆短路）；EOPNOTSUPP→`Error::Unsupported`（:1246-1252，EFA 不能 solicited-only）。

**C. 批量 poll_into（:1193-1205）**：经典 `ibv_poll_cq` 一次拷整条 WC 进调用者数组（`cq.poll_into(&mut wc)`），字段变普通结构体访问。**负数返回时 errno 是陈旧的**（:1199-1202 注释：事件循环里通常是上一次 get_event 的 EAGAIN，绝不能当"重试"解读）——报 provider 返回码本身。选型依据（:1156-1163）：多字段高吞吐选 into（免每字段间接调用），单条少字段选 poll。

**懒读细节**：`wr_id`/`status` 是 ibv_cq_ex 内联字段直读（:743/:750）；`imm_data` 先查 WITH_IMM 标志再 `from_be` 转主机序（:778-786）；`invalidated_rkey` 与 imm_data**共享同一个字段**（:886-892，一次完成至多其一）；TM 信息走 `read_tm_info` 填 `TagMatchingInfo{tag,private}`（:924-936/:970-976）。

## ⑤ 设计决策

1. **懒读换零成本**：扩展接口每字段一个函数指针调用，按需付费——文档明言"只为读的字段买单"（:1086-1087）；代价是未请求字段 panic（宏 :722 点名字段），契约前移到 build 时的 `set_wc_flags`。
2. **arm→drain→wait 顺序是正确性核心**（:1214-1221 文档）：反向会出现"完成落在 drain 与 arm 之间→通知永不至→waiter 永眠"；正序保证通知可能发现队列已空（:1218-1219），这不是异常。
3. **标准四字段无条件请求**（:344-350）：让 `len/imm_data/qp_num/src_qp` 在任何队列免 flag 可用，API 一致性优先于每条 WC 几字节的带宽。
4. **ack 自动化 + 死锁条款文档化**：get_event 内嵌 ack（:163）消化 C API 最常见泄漏；Completions 存活期的禁令（:987-1013：不得再 poll/不得 drop-QP/队满边缘不得 post；hns 在 poll 锁内转 ERR、ionic 整个 batch 期持锁）**不编码进类型，全部写进文档**——provider 差异走"诚实的运行时契约"路线。

## ⑥ 新人提示

- 读序：WcStatus/WcOpcode（:462-712，纯类型）→ loopback.rs:53-72 路径 A → event_loop 示例 + 测试 :575 → 再啃死锁条款（:987-1013）。
- **CQ overrun 是致命的**（:1089-1091）：超过 capacity 触发 IBV_EVENT_CQ_ERR 后 CQ 不可用——用 inflight work request 数约束；hns 报容量少一（:1266-1269，要 64 给 63）。
- `poll` 不阻塞不切换（:1093）；要等就上通道，别自旋烧核（:1094-1095 文档明言）。
- 时间戳两档：`COMPLETION_TIMESTAMP`（HCA 自由跑钟，:810）与 `..._WALLCLOCK`（纳秒墙钟，:827）不同 flag；Soft-RoCE 两样都不支持，测试用 `optional_feature` 断言拒绝（loopback.rs:1688-1700）。
