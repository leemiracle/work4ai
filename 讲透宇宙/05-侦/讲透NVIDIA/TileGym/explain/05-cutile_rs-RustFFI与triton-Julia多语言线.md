# 05 cutile_rs Rust FFI 与 Triton/Julia 多语言线

## 角色定位

三个语言移植线并置：**ops/cutile_rs/**（19 件）把 cuTile kernel 用 Rust 重写并经 C-ABI 回接 Python 分派；**ops/triton/**（6 件）是 triton-tileir 路线的算子集；**julia/**（9 件）是独立 cuTile.jl 包（add/matmul/softmax 三内核）。三者与技能群四语言转换链一一对应——skills 的 converting-cutile-to-triton/-julia/-rs 就是以这些目录为落地目标。这条线证明 cuTile 编程模型的跨语言可移植性：同一 tile 抽象，Python/Rust/Triton/Julia 四种宿主。

## 内部结构（带行号）

**cutile_rs**。组织法：每算子一个 `<op>_kernel/` 目录（ffi.rs 定义导出符号+kernel.rs 实现），五算子=attention_sink/bmm/matmul/silu_and_mul/swiglu；全部编进**一个** cdylib——`ops/cutile_rs/cutile_kernels/` 是聚合 crate（Cargo.toml+src/lib.rs），产物 `target/release/libcutile_kernels.so`（backend/cutile_rs/utils.py:44-57 钉版 "One crate → one .so"，无共享 checkout、无 CUTILE_RS_DIR 环境变量）。共享编组层 ffi_util.rs（238 行）：`pub const MAX_DIMS: usize = 5`（ffi_util.rs:21）、`#[repr(C)] pub struct TensorDesc`（ffi_util.rs:26-31，shape/strides 按元素计的定长数组）、dtype 码表含 NVFP4 打包对（ffi_util.rs:33：6=f4e2m1fnx2 走 torch.uint8，7=f8e4m3fn）、辅助 dim/shape_i32（ffi_util.rs:39/43）。Python 侧基础设施 utils.py（370 行）：`_kernels_crate_dir`（cutile_rs/utils.py:51）定位 crate、`_shared_so_path`（:72）算 .so 路径、`_autobuild_enabled`（:78，CUTILE_RS_AUTOBUILD=0 关）、`_so_stale`（:85，.so 比任一 .rs/.toml 旧即过期）、`_build_kernels`（:127-188，cargo build --release，cargo 绝对路径防 PATH 劫持 :163，超时 900s :183）、`bind_kernel_function_cffi` cffi 绑定入口。算子 wrapper 范例 ops/cutile_rs/matmul.py：docstring 钉死两结构变体（cutile_rs/matmul.py:7-19，non_persistent 平铺网格 vs static_persistent 网格步进循环）；`_FFI_CDEF` 字符串是 C 边界的声明源头（cutile_rs/matmul.py:31-39），注释明言须与 matmul_kernel/ffi.rs 手工同步；num_ctas 调参 {1,2,4} 经 `num_cta_in_cga` 参数让 CGA cluster 真生效。调参器 backend/cutile_rs/autotuner.py：`_bench_config_cupti` 用 CUPTI kernel 时间逐配置计时（绕开事件开销），autotune_launch 带磁盘+内存两级缓存。selector 侧宽松探测见 selector.py:149-181。

**triton 线**（ops/triton/）：rms_norm/rope/layer_norm_legacy/attention_variant/dropout 五算子+__init__（导入即注册）；走的不是普通 triton 而是 triton-tileir 后端——selector.py:20-27 判定 `triton.backends.tileir` 可导入且 ENABLE_TILE=1，get_available_triton_backend()（selector.py:222-226）据此返回 "nvt"（NVIDIA tileir）/“oait”。ops.py 里 RoPE/归一化族的 fallback_backend="triton" 就落到这条线。

**julia 线**（julia/）：Project.toml/Manifest.toml 声明依赖（CUDA+cuTile.jl），kernels/ 三件——matmul.jl（87 行）是教材级样本：列主序布局注释（matmul.jl:9-11 "Standard Julia layout (column-major)"）、`@inline swizzle_2d`（matmul.jl:16，L2 分组 swizzle 的 Julia 表达，与 Python 版 ops/cutile/matmul.py:43 同构）、`matmul_kernel(A::ct.TileArray{T,2},...)`（matmul.jl:33）、TFloat32 上 tensor core 的显式转换（matmul.jl:56-57 `convert(ct.Tile{ct.TFloat32}, a)`）、宿主侧 `matmul!`+ct.launch（matmul.jl:78/83）。add.jl（75 行）最简入门、softmax.jl（189 行）归约范本；test/ 三组对应测试。

## 外部连接

上游：ops.py 的 @dispatch 名字（bmm/matmul/silu_and_mul/swiglu/attention_sink→cutile_rs；rms_norm/rope 等→triton）。注册条件：ops/__init__.py:47-58（cutile_rs 导入失败会把自己从 _AVAILABLE_BACKENDS discard）。skills 侧：tilegym-converting-cutile-triton-to-cutile-rs 的 preflight+A→B→D→E 流水线产出落到 `<op>_kernel/` 目录结构；tilegym-converting-cutile-to-julia 的 examples/（01_add/02_matmul/03_softmax）与 julia/kernels 一一对应。构建依赖：cargo 工具链（.so 自动构建）或预编译 .so（CUTILE_RS_AUTOBUILD=0）。julia 线独立于 tilegym 包，不进 dispatcher——它是语言示范而非生产后端。

## 数据流

cutile_rs 一次调用：ops.matmul(...,backend="cutile-rs") →wrapper 检查 dtype 集合 →bind_kernel_function_cffi 拿 (ffi,lib)（首调触发 _ensure_built_and_path：_so_stale→cargo build）→torch.Tensor 经 make_tensor_desc 打包成 TensorDesc（指针+shape+strides+dtype 码）→C 函数 `cutile_matmul(c,a,b,bm,bn,bk,group_size_m,num_programs,num_cta_in_cga,occupancy,persistent,device_id,raw_stream)` →Rust 侧 tileiras 启动 kernel。triton 线：算子模块用 triton.jit+tileir 后端编译执行。julia 线：matmul! 校验尺寸→算 grid→ct.launch。

## 设计决策

①**一 crate 聚合而非每算子一 crate**：五个 .so 会带来五份构建状态与版本漂移，聚合单 .so 让「可用性=单文件存在且未过期」可判定（selector 探测因此才敢宽松）。②**FFI 契约双份维护（_FFI_CDEF ↔ ffi.rs）**：没有 codegen，靠注释互相指向——规模小（五算子）时代价低于引入绑定生成器；代价是新增算子必须两头改。③**TensorDesc 借用而非拥有**：C-ABI 视图借 PyTorch 指针，不 refcount 不拷贝，strides 按元素统一口径——编组层 238 行换来零拷贝边界。④**triton 双模（nvt/oait）**：tileir 可用时走 NVIDIA tile IR，否则普通 AI Triton——同一算子模块两栖。⑤**julia 教材定位**：列主序/1-index 是刻意保留的「翻译练习原味」，技能卡的 0/1 索引转换规则正源于此。

## 新人提示

跑 cutile_rs 前确认 cargo 在 PATH（或预编译 .so 且 CUTILE_RS_AUTOBUILD=0）；首次构建可能 900s（cutile_rs/utils.py:183 超时线），CI 上预烤 .so 更稳。新增 Rust 算子照 matmul.py 三件套：<op>_kernel/{ffi.rs,kernel.rs}+wrapper .py，cdef 与 ffi.rs 签名逐字段核对（dtype 码表在 ffi_util.rs:33）。读多语言线建议顺序：ops/cutile/matmul.py（原版）→julia/kernels/matmul.jl（同构翻译）→ops/cutile_rs/matmul.py（FFI 化）——三份对照正是技能卡教的核心练习。triton 线若 import 报错先查 ENABLE_TILE 环境变量，普通环境也能跑（oait 兜底）。
