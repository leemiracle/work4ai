# 讲透 rust-ibverbs

[jonhoo/rust-ibverbs](https://github.com/jonhoo/rust-ibverbs) @82e8e65 · ibverbs 的 Rust 安全绑定（双 crate：ibverbs 安全层 + ibverbs-sys FFI，RAII/零成本抽象，Rust 生态访问 RDMA 的主流入口）

| 产物 | 状态 | 明细 |
|---|---|---|
| deepwiki | ✅ | 30 页 TRUE_100 |
| understand 图谱 | ✅ | 273n/451e/14 层/16 步 tour · validator 0 issues 0 warnings · fingerprints 52 files@82e8e65（merge 误杀 18 条 tested_by 手补回，工具缺陷钉版） |
| onboarding | ✅ | 6213 字 8 节 · 77 锚 0 坏（16 处内容级抽验全中） |
| explain | ✅ | 12 篇 53,686 字符 · 763 锚（组1 273+组2 490）抽验全命中 |

## 源码级勘误精选

- **Cargo 依赖重命名陷阱**：`ffi = { package = "ibverbs-sys" }`（ibverbs/Cargo.toml:38）——全库零 `ibverbs_sys` 字符串，12 个 src 文件走 `ffi::*` 被 scanner 当外部包滤掉，12 条 FFI depends_on 手补；Bazel `aliases` 同款别名对齐
- **`Arc<RawIbvMr>` 共享注册内存不存在**（任务书甄别）：实际共享走 `Arc<ContextInner>`（context.rs:44）与 `Arc<SharedReceiveQueueInner>`（srq.rs:45），**MR 不共享**——`MemoryRegion<O>` 泛型所有权 + ManuallyDrop 顺序 Drop（先 dereg 后释放，失败故意泄漏缓冲）
- **verbs.rs 不存在**：shim 分发函数（`___ibv_query_port` 等）与手写 `ibv_wc` 全在 ibverbs-sys/src/lib.rs（614 行）
- **async mr 不存在**：全库无 `ibv_reg_mr_async`，三注册入口均同步 `ibv_reg_mr`（pd.rs:214）；"异步语义"的实际对应物是 ODP（`ON_DEMAND`+`advise_mr` 预取）
- **wrapper.h 非磁盘文件**：build.rs:105-114 内存构造（`String::from("#include <infiniband/verbs.h>")` 动态 push efa/mlx5 dv 头）经 `header_contents` 喂 bindgen
- **mlx5 模块无 Tag matching**（组2 甄别）：只暴露 Data Direct DMA-BUF 注册一条特性（lib.rs:313-314 feature 门控，链接门槛 rdma-core 54+/Linux 6.12+ 写进文档 lib.rs:88-90）；全文件零 struct，只有两个 impl 块
- **miri 测试不跑数据面**（组2 甄别）：`ibverbs-sys/tests/miri_verbs_get_ctx.rs` 只验 shim 分发内存安全，无真网卡数据路径
- 工具链缺陷：merge-batch-graphs.py tested_by 判定只认 basename（JS/TS 惯例），Rust `tests/` 目录约定全盲——18 条合法 production→test 边误杀后全数手补（rdma 台账钉版）
