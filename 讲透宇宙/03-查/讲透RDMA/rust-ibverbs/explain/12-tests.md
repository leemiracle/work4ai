# 12 · tests/：集成测试矩阵与 Miri 假 provider——正确性的证明层

> 源码：`ibverbs/tests/`（loopback.rs 2619 行 58 测 / rdmacm.rs 1464 行 23 测 / mlx5.rs 55 行 1 测 / common/mod.rs 65 行）+ `ibverbs-sys/tests/miri_verbs_get_ctx.rs`（83 行 3 测）；裸 `:N` 指所在主文件，跨文件另注｜行号锚全源码核实
>
> **前提甄别（任务书 vs 源码）**：任务书称 miri 层"在无真网卡下跑通数据面"。实证不成立——`miri_verbs_get_ctx.rs` **不 post 不 poll**，它在 Miri 下构造 v39..v63 各代假 `verbs_context` 内存布局，验证 sys shim 的 ops 表分发**指针不越 allocation**（模块文档 :1-10）。真正"无网卡跑数据面"的是 Soft-RoCE：集成测试 `#[ignore]` + CI 现场 modprobe rxe（onboard ⑧-5），两层证据互补：rxe 证语义、Miri 证内存安全。

## ① 角色定位

tests/ 是 crate 三承诺（onboard ①）的证明层：每个安全层 API 的行为断言、每条 provider 差异的负向固化（Soft-RoCE 拒绝什么/支持什么被逐项钉死）。**全员 `#[ignore]`**（模块文档 loopback.rs:6-8：普通 `cargo test` 跳过但仍编译检查——CI 的免费类型测试），`cargo test -- --ignored` 配 rxe 才跑。例外四测试免 ignore：rdmacm.rs:1330（端口空间校验不碰设备）与 :1345（197 字节 panic，#[should_panic]）以及 mlx5/src 内嵌 tests.rs 三个纯逻辑测试。图谱侧勘误（onboard ⑧-1）：merge 的 tested_by 以 basename 判归属对 Rust tests/ 全盲，**18 条手补**。

## ② 内部结构：common 基建四件套

`common/mod.rs` 是三个测试 crate 的共享层（`#![allow(dead_code)]` :2，各 crate 只用子集）：

- `test_device`（:13-26）：IBVERBS_TEST_DEVICE 按名找否则取首个，**panic 而非 skip**（:12 注释：显式要求运行时缺设备是真实的 setup 错误）。
- `open_test_device`（:29-34）：devices→open 一条龙。
- `poll_until`（:40-56）：轮询到谓词真，5 秒上限（:41，"loopback 微秒级完成"是时间假设的根据），途中 WC 失败即 panic（:45-47）。
- `mr`（:61-64）：PERMISSIVE 注册 + #[track_caller]，测试缓冲统一入口。

loopback.rs 自建十件工具（:23-208）：`Loopback<T>`（:23-27，qp+cq+pd 资源束）；`SOFT_ROCE_VENDOR_ID=0xff_ffff`（:30，内核 RXE_VENDOR_ID）；**`optional_feature`**（:36-50）——可选特性的三分支仲裁器：rxe 上 Unsupported→断言后返回 None、rxe 上 Ok→**panic 要求把特性从"预期拒绝"清单除名**（:44-46）、真机必须支持（:47）——测试永不静默跳过；`gid_index`/`generous`/`connect_self`（:76-91，自连工厂）/`activate_self`（:95-110，UD 版）；`Completed`（:135-151，**所有权快照**：借用的 WorkCompletion 出不了 poll 循环，drain 把 wr_id/len/imm_data 拷出来）；`drain`（:155-171）/`drain_into`（:175-203）双路径成对覆盖扩展/经典 poll。

## ③ 外部连接（图谱节点）

| 测试文件 | 消费面 |
|---|---|
| loopback.rs | L07-L10 全模块：设备/CQ/PD/MR/QP 三传输/SRW/原子/inline/UD-GRH/时间戳/双 poll——58 测是 API 行为的事实清单（onboard step-14："查 API 行为先看 tests/loopback.rs"）|
| rdmacm.rs | 第 10 篇双层 API 全覆盖：阻塞 helper 13 测 + 低层 CmId 6 测 + 共享通道 1 测 + 参数/限额 3 测 |
| mlx5.rs | rxe 负向：两 dv 动词必须 Unsupported（第 9 篇）|
| miri_verbs_get_ctx.rs | sys shim 层（ibverbs-sys/src/lib.rs:230-546）的版本适配——与 completion.rs:362 的 `ibv_create_cq_ex`、qp.rs:805 的 `ibv_create_qp_ex` 同源（都经 shim 分发）|

## ④ 数据流：三类证据链

**A. 自连数据面（loopback 主形态）**：`loopback()`（:129-131）= PERMISSIVE+REMOTE_ATOMIC 的 RC 自连。语义断言层层递进：基本收发（send_recv :222）→ 长度/散射（send_recv_large :344、scatter_gather :374——**不等长切片是故意的** :370-371：只按首 sge 定长的 provider（rdma-core 63.1 前 rxe）只能对等长案例糊弄）→ 单边读写（:408/:463）→ imm/write-with-imm（:429）→ 原子（:1036，**字节序双兼容断言** :1063-1065：RDMA 原子的内存字节序实现定义）→ 批量/多未决（:484/:533）→ inline 三态（:1529/:1570 容量 panic + :2028 聚合列表）。UD 线：40 字节 GRH 前置（:998-1002/:1017-1021）+ **从 WC 派生回程路由**（:2509-2601 两轮问答，round1 经典 ibv_wc、round2 懒读 WorkCompletion——`AddressHandleAttribute::from_wc/from_completion` 双入口各证一遍）。

**B. 防御性负向**：跨 Context 对象拒绝（:874-916，CQ/SRQ 双向）+ 跨 PD 地址句柄 panic（:922/:952）；inline/SGE 超容 panic（:1570/:1624，**panic 后批次已 abort、QP 仍可发** :1566-1567）；post 溢出报 posted 计数（:1288-1317，QP 与 SRQ 各半）；GID 陷阱三连（roce_handshake_needs_a_gid :2364、gid_index_above_255 :2390——**地址向量 8 位存 GID index，rxe 表 1024 项，截断会路由到别的条目**、empty_gid_slot ENODATA :1914）；librdmacm 崩溃面拦截（rdmacm.rs:1310-1327）。**内核表对照**：manual_bringup_via_modify（:1983-2022）裸驱 RESET→INIT→RTR→RTS 证明 modify 原语自足；diagnose 的 EINVAL 翻译在 roce_route_failure_diagnostic（:2266-2298）验证诊断文案含 "RoCE"+GID index。

**C. Miri 假 provider**：`runtime_context(slots)`（:31-53）手搓 `Vec<*mut c_void>` 当 calloc'd provider 上下文——`slots+1+ctx_words` 词（:34）、`sz` 按 verbs_init_context 语义写入（:36-41）、**query_rt_values 指针放在该运行时布局的正确索引**（:44-47：vendored 45 槽减前插差 `vendored_slots - slots`）、`abi_compat = usize::MAX` 标记扩展上下文（:51）。三测：同版本 45 槽（:56-63，**45 断言即 vendored rdma-core v65 的钉版** :58）、未标记上下文不得向后读（:66-74，Miri 把越界读直接判 UB）、旧运行时 39 槽（:77-83，v39..v58=Ubuntu 22.04 系，:78 注释）。运行方式 `cargo +nightly miri test -p ibverbs-sys --test miri_verbs_get_ctx`（:10）——**普通 cargo test 也编译但 cfg 门 64 位**（:13）；shim 对旧运行时缺失槽返 EOPNOTSUPP 的行为在同 shim 单测覆盖（onboard ⑥-4）。

## ⑤ 设计决策

1. **#[ignore] 而非 cfg 门**（loopback.rs:6-8）：测试始终参与编译——58+23 个测试文件是全 API 的持续编译期回归（含 compile_fail 之外的借用检查实操），只把"需要设备"的运行段挂起。
2. **optional_feature 三分支**（:36-50）：CI 设备（rxe）与真机的差异被显式建模，"rxe 突然支持了"是 panic 而非惊喜——预期清单是活文档。
3. **双 poll 路径成对测试**（drain/drain_into）：扩展接口的懒读正确性靠经典 ibv_wc 字段对照锚定。
4. ** Completed 快照模式**：绕开 lending iterator 的借用限制——库的 API 形状直接塑形了测试工具的形状。
5. **Miri 只测 shim 不测数据面**：provider 函数指针在 Miri 里无法执行真实现，测试范围收敛到"分发本身是否内存安全"——这是 Miri 能给出的全部，也是恰恰只有 Miri 能给的（越界读在真机静默、在 Miri 是硬错误）。

## ⑥ 新人提示

- 跑法：`cargo test -- --ignored`（rdmacm 加 `--features rdmacm`，模块文档 rdmacm.rs:7）；先 `rdma link add rxe0 type rxe netdev <网卡>` + `IBVERBS_TEST_DEVICE=rxe0`。CI 侧 configure-ci.sh 现场起 rxe（onboard L01）。
- **查 API 行为先翻本目录**：一个行为断言胜过十行文档——例如"UD 接收含 GRH 吗"看 :1017-1021，"二次 Init 何时"看 rdmacm.rs:704-714。
- rdmacm 测试的线程骨架值得抄：`connect_pair`（rdmacm.rs:132-171）的 ready/done channel + `join` 重抛 panic（:77-81）+ BIND_RETRY 抗 ENODEV（:89-110，**rxe 刚 attach 时内核 CM 落后 GID 表一拍**）。
- Miri 栈需 nightly（onboard ⑧-10）；它与集成测试零重叠——补测试时先问"这是语义（进 tests/）还是内存安全（进 miri）"。
