# 01 · turbovec/src/lib.rs——索引门面与生命周期状态机

## 角色定位

lib.rs（852 行）是核心 crate 的入口与唯一状态承载者：定义 `TurboQuantIndex` 主结构（`lib.rs:96`）、`SearchResults`（`lib.rs:133`），并以 `pub mod` 挂出全部子模块（rotation/codebook/encode/pack/search/id_map/io/error），对外 `pub use IdMapIndex` 与错误类型。所有功能都从这一个结构的方法出发，其余文件是无状态的纯函数组件——这是"一个有状态门面 + 一群纯函数"的经典 Rust 库形态。

## 内部结构

主结构字段分三组：量化主体（`packed_codes/scales`）、TQ+ 校准（`tqplus_shift/tqplus_scale`）、五个 `OnceLock` 派生缓存（rotation/boundaries/centroids/blocked）。文件头一组常量定义关键行为：`ROTATION_SEED: u64 = 42`（`lib.rs:52`）、`BLOCK: usize = 32`、`FLUSH_EVERY: usize = 256`、`MAX_INPUT_MAGNITUDE: f32 = 1e16`（`lib.rs:61`，注释给出 dim=2^16 时 sqrt(f32::MAX/dim)≈7e16 的 7 倍安全余量论证）。方法面：`new`（`:158`，急切定维）/`new_lazy`（`:187`，不定维）/`add`（`:221`）/`add_2d`（`:325`，返回 AddError 的安全版）/`search`（`:375`）/`search_with_mask`（`:393`）/`prepare`（`:494`）/`write`/`load`（`:511/:529`）/`swap_remove`（`:674`）。

## 外部连接

lib.rs 被 PyO3 绑定 `turbovec-python/src/lib.rs` 直接包装成 Python 类（imports 边），被 downstream-smoke 与 kernel_xtest 两个示例消费，14 个集成测试全部 import 它。 OnceLock 缓存以 `(dim, ROTATION_SEED)` 为键（`lib.rs:125`、`:300` 两处注释）——同参数索引间共享派生数据，跨实例零重复计算。write/load 直接委托 io.rs 模块函数（`:511/:529`），检索委托 search::search，编码委托 encode::encode——门面只管状态与失效语义，不写算法。

## 数据流

生命周期三阶段：①new_lazy 构造空索引（bit_width 仅允许 2/3/4，`:189` 校验）；②首个 add_2d 锁定 dim 并触发派生数据惰性构建（旋转矩阵、码本、TQ+ 拟合）；③检索路径读 blocked 缓存——**检索后再 add 令缓存失效**，下次检索重建（lazy_init.rs 测试覆盖此迁移）。add 内部对空批的处理有一段教科书级注释（`lib.rs:232-240`）：0.8.0 曾因空首加命中 `n < TQPLUS_MIN_SAMPLES` 分支返回恒等校准并被终身锁死，后续百万向量也静默跳过拟合——修复后空加是真 no-op。检索产出 SearchResults（`:133`）是按查询分块的紧凑结构，配套访问器 scores_for_query/indices_for_query（`:141/:145`）切出每查询的等长视图；自省三件套 len/is_empty/dim/dim_opt/bit_width（`:708/:712/:721/:727/:731`）支撑 PyO3 侧的属性上报与惰性 dim=None 语义。prepare（`:494`）幂等且多线程安全——concurrent_search.rs 测试钉死"跳过 prepare 的惰性初始化安全"与"prepare 双跑无害"两条性质。

## 设计决策

- **位置式 + swap_remove 而非删除标记**：`lib.rs:674` 删除是 O(1) 换位，代价是 slot 不稳定，于是把稳定 ID 语义上移到 IdMapIndex 层——两层 API 各司其职；
- **OnceLock 而非构造时计算**：new(dim) 只存参数，首次 add 才构建旋转/码本，使 new_lazy 生命周期成为可能；
- **add panic vs add_2d 返回 Result**：`lib.rs:221` 的 add 对未定维/坏值直接 panic，`:325` 的 add_2d 返回类型化 AddError——文档明示"处理不可信输入请用 add_2d"；
- **prepare 独立方法**：允许用户在首检索前显式预热派生数据，避免首查延迟毛刺。

## 新人提示

读这个文件先看 `lib.rs:96-131` 结构定义与 `:52-61` 常量块，再看 add/search 两个入口即可掌握全貌。改动生命周期相关代码必跑 lazy_init.rs（24 项）与 state_sequences.rs（三阶段交互）；碰 TQ+ 相关分支必跑 tqplus_calibration.rs——那两项就是 0.8.0 冻死 bug 的回归防线。注意 add 与 add_2d 的 panic/Result 语义差是刻意的，不要"顺手统一"。
