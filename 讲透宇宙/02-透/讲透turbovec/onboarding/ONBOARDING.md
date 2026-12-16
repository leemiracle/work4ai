# turbovec 上手指南（ONBOARDING）

> 仓库：RyanCodrai/turbovec @ fcc1eb8e · 图谱：309 节点/483 边/13 层/12 步 tour（.understand-anything/knowledge-graph.json）
> 口径：字数=不计空格字符；行号锚全部源码核实（2026-11-13）

## 1. 一句话定位

turbovec 是 **Google TurboQuant 量化算法的开源 Rust/Python 实现**——一个"数据无关"的向量压缩检索库：不需要在你的数据上训练（无 k-means、无 PCA），建库即用。算法三步：随机正交旋转 → 每坐标 2/3/4-bit 标量量化 → SIMD 位平面检索。README 的核心卖点：10M 文档 d=1536 从 31GB 压到 4GB，ARM 上较 FAISS PQFastScan 快数倍。

## 2. 仓库形态：一个 workspace，两种发行

Cargo workspace 两个成员（`Cargo.toml`：members=[turbovec, turbovec-python]），**双轨独立发版**（CHANGELOG 可见 Rust crate 0.8.1 与 Python 包 0.7.1 各自演进）：

- `turbovec/`——核心 Rust crate：9 个 src 文件共约 4000 行，`search.rs` 1828 行是仓内最大文件；
- `turbovec-python/`——PyO3 cdylib（`turbovec-python/Cargo.toml` 定 lib 名 `_turbovec`）+ 纯 Python 适配器包：maturin 构建（`turbovec-python/pyproject.toml`），运行依赖仅 numpy；
- `benchmarks/`——25 个脚本 + 23 份结果 JSON 的可复现基准矩阵；
- `examples/downstream-smoke/`——刻意独立于 workspace 的下游 crate（无继承设置），等价真实消费者视角验证链接。

## 3. 核心数据结构：TurboQuantIndex 的状态机

`turbovec/src/lib.rs:96` 定义主结构，五个 OnceLock 派生数据无关组件的惰性缓存：

- `dim: Option<usize>` + `bit_width`（仅 2/3/4，`lib.rs:187` new_lazy 校验）——**惰性生命周期**：new_lazy 不定维，首个 `add_2d`（`lib.rs:325`）锁维；
- `packed_codes + scales`——量化主体与 RaBitQ 式长度归一化尺度；
- `tqplus_shift/tqplus_scale`——TQ+ 逐坐标校准（对论文的增量，见 §4）；
- `rotation/boundaries/centroids` 三个 OnceLock——以 `(dim, ROTATION_SEED)` 为键缓存（`lib.rs:52` 定义 `ROTATION_SEED: u64 = 42`，`lib.rs:125` 注释明说），保证同 dim 跨实例共享、零重复计算；
- `blocked` 缓存——检索路径的阻塞布局缓存，**检索后再 add 令其失效**（lazy_init.rs 24 项测试钉死这条状态机迁移）。

`IdMapIndex`（`turbovec/src/id_map.rs:45`）在位置式索引之上叠双向 id↔slot 映射：外部 u64 ID 在 swap_remove 换位后保持稳定（`id_map.rs:161` remove 返回真假值）。

## 4. 算法主线

**写入路径**（`turbovec/src/encode.rs:55` encode，Rayon 并行）：归一化 → ndarray GEMM 旋转 → TQ+ 校准 → 边界扫描量化 → 位平面打包。其中 TQ+（`encode.rs:141` compute_tqplus_calibration）用首加数据拟合逐坐标 shift/scale 把召回再抬一截——`lib.rs:221` add 附近的大段注释记录了 0.8.0 修复的历史 bug：空首加曾把恒等校准冻死终身（tqplus_calibration.rs 测试是回归防线）。

**数学基座**（数据无关的两块）：
- `turbovec/src/rotation.rs:15`——种子化 ChaCha8 高斯矩阵经 faer QR 取 Q，`rotation.rs:31-37` 按 diag(R) 符号修正保证**跨平台位级确定**的正交性；
- `turbovec/src/codebook.rs:10/14`——对旋转后坐标的 Beta((d-1)/2,(d-1)/2) 分布跑 Lloyd-Max 迭代（`codebook.rs:91` 自适应 Simpson 积分算质心），产出最优量化边界/质心。distortion.rs 测试验证码本 MSE 距 Shannon 率失真下界在因子 2.7 内。

**读取路径**（`turbovec/src/search.rs:1473` search）：faer GEMM 批量旋转查询 → 构建每查询 nibble LUT（FAISS 式子表各自减 min）→ SIMD 内积累加 → 堆 top-k → `search.rs:1431` calibrate_queries 做 TQ+ 校准回乘。

## 5. SIMD 与平台矩阵：cfg 门控的"同名多实现"

这是本仓**最重要的代码组织特征**：encode/pack/search 三个模块都用 `#[cfg(target_arch)]` 门控出多套同签名实现，编译期分叉 + 运行时探测：

- `search.rs:37` aarch64（NEON）vs `search.rs:158` x86_64（`#[target_feature(enable="avx2", enable="fma")]` at `search.rs:159`）；
- x86 内部再分档：AVX-512BW 内核 `search.rs:393-394`（search_multi_query_avx512bw）与 AVX2 内核（search_multi_query_avx2，含 `avx2_batch_flush_to_fa` 的 FMA 刷写序），靠 `is_x86_feature_detected!` 运行时选择（`search.rs:8` 文档注释明示）；
- `search.rs:1778` 纯标量兜底（非 ARM/x86 平台走 score_query_into_heap）；
- `turbovec/src/pack.rs:24` 的 perm0 交错表是 FAISS 式布局：让 AVX2 跨车道 shuffle 也能用；ARM 走顺序布局（`pack.rs:62/90` pack_blocked 双实现）；3bit 码拆双数组在 `pack.rs:119` repack_3bit。

平台基线决策在 `config:.cargo/config.toml`：x86 统一 target-cpu=x86-64-v3（AVX2+FMA），**刻意不升 v4**——AVX-512 已由运行时探测，抬基线会让无 AVX-512 的 CPU 直接 SIGILL。

## 6. Python 边界与四生态适配

**PyO3 绑定**（`turbovec-python/src/lib.rs`，377 行）：两个 pyclass——`lib.rs:11` TurboQuantIndex 与 `lib.rs:172` IdMapIndex；numpy 数组进出（PyReadonlyArray2/f32）、错误转 PyValueError；**双 pyclass 同名方法（new/search/load/prepare…）靠 #2 后缀消歧**是 PyO3 生态常见形态。`__init__.py` 仅 3 行，从 `._turbovec` 重导出两个类收口公开面。

**四适配器**（turbovec-python/python/turbovec/）：langchain.py（555 行，`langchain.py:442` from_texts 维度推断）、llama_index.py（673 行，`llama_index.py:79` BasePydanticVectorStore 子类 + `:92-96` PrivateAttr 注入原生对象；`:214` delete(ref_doc_id) 与 `:222` delete_nodes 双删除签名）、haystack.py（745 行，DuplicatePolicy 三策略）、agno.py（770 行，`agno.py:41` TurboQuantVectorDb + `:140` md5 内容哈希版本化）。共性：全部惰性构造、首加锁维、把框架文档模型翻译到 IdMapIndex 的 u64 ID 空间。

## 7. 测试与基准：两层防线

**Rust 侧 14 个集成测试文件**：数学性质（rotation/codebook/distortion）、生命周期（lazy_init 24 项/state_sequences）、工程语义（swap_remove/filtering 16 项掩码等价/concurrent_search 多线程一致/io_versioning 三代格式/input_validation NaN±Inf 1e16 溢出拒收/kernel_correctness 自查询命中）。

**Python 侧 7 个测试文件 267 项 pytest**：绑定契约（test_index 25 项）+ 四适配器各 50-76 项（含 StubEmbedder/ReverseReranker 桩做框架语义保真）。

**基准矩阵**：benchmarks/suite/ 下 6 recall（vs FAISS IndexPQ，真值暴力 GEMM）+ 16 speed（d1536/d3072 × 2/4bit × ARM/x86 × 单/多线程全组合，RAYON_NUM_THREADS=1 控单线程）+ compression；结果 JSON（seed=42）在 benchmarks/results/，`create_diagrams.py` 手写 SVG 出 8 张图。README 每个数字都能在此找到出处（如 compression.json：GloVe d200 2bit 76.3MB→5.1MB ×14.8）。

## 8. 工程决策与新人坑

1. **BLAS 链接是历史事故区**：`turbovec/build.rs` 按目标 OS 发链接指令（Linux→openblas/macOS→Accelerate/Windows→手工行），CI 的 downstream-smoke 步骤就是防 #69 类 BLAS 链接回归而生的；
2. **文件格式三带**：`turbovec/src/io.rs:29-32` TVPI/TVIM 双魔数 + v3 现行（TQ+ 尾部）；v2 透明降级（空校准=恒等）、v1 拒绝并提示重建（`io.rs:34` REBUILD_HINT）——加载旧文件的知识在 io_versioning.rs；
3. **单人治理门**：CODEOWNERS 全仓归 @RyanCodrai + 邀请制 PR（CONTRIBUTING 直言"好 issue 比 PR 更有价值"）；PR 模板要求附基准前后数字；
4. **发布即冒烟**：release-pypi.yml 五路构建（Linux x86_64/aarch64 各自原生 runner）后立刻装 wheel 跑核心 pytest——拦".so 结构对但 import 即崩"的静默链接 bug；
5. **新增平台/位宽的工作量**：碰 encode/pack/search 的 cfg 分支时，对照 kernel_xtest.rs（xoshiro256ss 随机向量交叉验证）与 kernel_correctness.rs 跑一遍再提交；scanner 对 Rust cfg 门控的同名变体不建独立节点（图谱 languageNotes 有说明），读代码要意识到 grep 同名函数会命中多套实现。

——完。建议阅读顺序：README → docs/api.md → lib.rs → encode.rs → search.rs → 任一适配器。
