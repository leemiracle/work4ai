# 04 tilecpp 后端：28 个 .cuh 与 33 个调度 .py

## 角色定位

src/tilegym/ops/tilecpp/ 是 CUDA C++ 路线后端（find 实测 28 个 .cuh kernel 头+33 个 .py 调度层）：.cuh 用 CUDA Tile C++ 写 kernel，同目录的薄 Python 层负责 JIT 编译、调参与把实现注册回 dispatcher。它与 ops/cutile/（Python DSL）构成同一算子族的两种语言表达——README.tilecpp.md 专述此线。对 CUDA 老兵这是最亲切的入口：kernel 逻辑在 .cuh，Python 只是壳。

## 内部结构（带行号）

**编译基建 utils/_cuda_utils.py**：`TileCppKernel` 类持有 source_path+kernel_name（如 tilecpp/matmul.py:68-70 的实例化）；编译即「nvcc 把显式模板实例化成 cubin」——compile 路径构建含 `-tilecubin` 的 nvcc 命令（_cuda_utils.py:289-293），架构 flag 按当前设备选择（_cuda_utils.py:64）。三级缓存：进程内 `_global_kernel_cache: cache_key→(cubin_path,mangled_name,scalar_converter)`（_cuda_utils.py:148-150，缓存路径与名字而非 kernel 对象——后者绑定 CUDA context）；磁盘目录 `~/.cache/tilecpp`（XDG 可覆盖，TILECPP_CACHE_DIR 直改，_cuda_utils.py:68-85）；并发防护=写临时文件+rename 原子落盘、`<cubin_path>.lock` 文件锁序列化多进程编译（_cuda_utils.py:91-129）。nvcc 路径解析 TILECPP_NVCC_PATH 优先（_cuda_utils.py:51）。调试件 utils/_dump_types.py：DUMP_TYPES=1 时把每次 kernel 调用的实参类型（Tensor dtype 或 Python 类型名）追加写文件——模板特化对不上时的定位神器。

**调度层范例 matmul.py（658 行）**：非持久路径 `@autotune(search_space=...)` 包装（tilecpp/matmul.py:335）；持久路径是本篇主角——`_persistent_matmul_kernel = TileCppKernel(source_path="persistent_matmul.cuh", kernel_name="static_persistent_matmul_kernel")`（tilecpp/matmul.py:68-70），**仓库里不存在 persistent_matmul.py 这个同名调度文件**，持久 GEMM 的编译、调参、启动全由 matmul.py 统一承担：`_persistent_matmul_autotune_configs`（tilecpp/matmul.py:107）按架构给配置，注释分层明写 sm120/sm121（tilecpp/matmul.py:82）、sm100+ Blackwell（tilecpp/matmul.py:97）、sm80 A100（tilecpp/matmul.py:122）、sm100 调参陷阱注释（tilecpp/matmul.py:131-138：persistent grid 在 16-32 tile-job 时会饿死多数 SM）；`_get_persistent_kernel`（tilecpp/matmul.py:234）编译/取缓存；`_persistent_grid`（tilecpp/matmul.py:277）计算有界网格；`_launch_persistent_matmul_kernel`（tilecpp/matmul.py:287）组装 launch，先 dump_kernel_types（tilecpp/matmul.py:303）；调参入口 `tilecpp_autotune_persistent_matmul`（tilecpp/matmul.py:390-431，cache_key 含 dtype/M/N/K/转置，tilecpp/matmul.py:404）；公开入口 matmul 按 static_persistent 分流（tilecpp/matmul.py:564-583 默认关、:603-604 走 autotune、:622-623 直接启动），最终 `register_impl("matmul","tilecpp")(matmul)`（tilecpp/matmul.py:658）。其余 32 个调度 .py 同构：attention.py/attention_sink*.py/mla*.py/gemma_attention*.py/flash_decode.py 注意力家族、bmm/softmax/rms_norm/rope/silu_and_mul/swiglu/dropout 常规族、moe/moe_align_block、recurrent/chunk_gated_delta_rule 线性注意力、persistent_layer_norm、activation 子包（geglu/gelu/relu，.cuh+.py 成对）。支撑件 autotuner.py：Config/SearchSpace/TunedResult 数据结构、CUDA 事件计时取截断均值、TileCppAutotuner 两阶段搜索（预编译全部配置再测）。

## 外部连接

上游：ops.py 的 @dispatch 名字（matmul/bmm/softmax…）与 ops/__init__.py:43-44 的条件导入（is_backend_available("tilecpp") 才加载）。横向：selector.py 的两层探测（模块可导入检查 selector.py:89 + nvcc≥13.3 懒探测 selector.py:119，见 01 篇）决定本后端生死；dispatcher.py:91-92 在分派时兜底回退。下游：tests/ops/test_matmul.py 等对照测试与 tests/benchmark/bench_persistent_matmul.py/bench_matrix_multiplication.py 消费；skills/tilegym-cutile-autotuning 的调参方法论对两后端通用。.cuh 与 ops/cutile/ 同名算子互为语义参照——转换链技能（cuTile→Rust/Julia）也常以 .cuh 为中间对照物。

## 数据流

首次调用某算子：调度 .py 的 wrapper →TileCppKernel.get_kernel →查进程缓存 →未命中查磁盘 cubin →未命中则取 nvcc -tilecubin 编译（显式模板实例化+arch flag）→原子落盘+文件锁 →加载 cubin 取 mangled_name →组装标量转换器 →cuLaunch。调参路径先跑 autotuner 两阶段搜索把最优配置写缓存（tilecpp/matmul.py:404 的 key），之后每次调用直接命中 tuned kernel。kernel 数据面：torch.Tensor 指针+shape 经 scalar_converter 打包成 .cuh 模板参数期望的实参。

## 设计决策

①**一 .cuh 一 .py 但允许例外**：persistent_matmul 只有 .cuh 没有同名 .py——持久/非持久是同一算子的两种形态，拆两个注册入口会造成 API 分裂，故 matmul.py 统一调度（这是本仓易被名字误导的第一勘误点）。②**cubin 级缓存而非源码级**：编译产物按 (源文件 hash+模板参数+arch) 键控，进程间可复用磁盘缓存，CI 与本机迭代两提速。③**缓存对象不缓存 kernel 句柄**：kernel 对象绑 CUDA context（多卡/多进程会失效），存路径+名字每次按 context 重建——正确性优先的小代价。④**arch 分层调参显式注释**：sm80/sm90/sm100/sm120 各档 tile 配置差异大，配置表直接按档写死而非运行时推导，可预测性优先。

## 新人提示

改 .cuh 后记得删 `~/.cache/tilecpp` 或改 TILECPP_CACHE_DIR——缓存键若不含你改的维度会吃到旧 cubin。报「模板实例化失败」先开 DUMP_TYPES=1（_dump_types.py）看实参类型是否与 .cuh 期望一致。跑 tilecpp 前确认 nvcc≥13.3 且 TILECPP_NVCC_PATH 指对（selector 只在首次分派探测，失败信息看 UserWarning）。对照学习顺序：softmax.cuh（最简）→matmul.cuh（GEMM 全要素）→persistent_matmul.cuh（持久调度）→flash_decode.cuh（split-KV）。persistent 系 kernel 的网格数是有界的（NUM_SMS 封顶），性能调优先看每 CTA 分到的 tile-job 数是否均衡（tilecpp/matmul.py:131-138 注释的饿死陷阱）。
