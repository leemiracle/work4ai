# 02 · turbovec/src/search.rs——SIMD 检索内核的三档平台分叉

## 角色定位

search.rs（1828 行，仓内最大文件）是读取路径的全部：把查询旋转到量化域、构建查找表、用 SIMD 内核扫描全部编码块算分、维护 top-k 堆。它也是全仓"同一函数名多套 cfg 门控实现"最密集的地方——grep 任意函数名都会命中多套平台变体，读代码前必须先建立这个心智模型。

## 内部结构

四大段：①`pub fn search`（`search.rs:1473`）15 参入口，签名自带文档：`tqplus_shift/tqplus_scale` 参数注释明写 "empty for v2 indexes (identity calibration)"（`:1480-1481`）；②LUT 构建族——`QueryNeonLut` 结构（`search.rs:1169`）：uint8_luts 每字节组 32 字节 hi/lo nibble 双表（`:1171`）、scale（`:1172`）、bias=各子表 min 之和"只在累加收尾加一次、不逐查表加"（`:1173-1175` 注释）与 `build_query_neon_lut_from_slice`（`:1187`）；③平台内核族——aarch64 NEON（`:37` cfg 门，score_4query_block_neon 四查询交错、score_4bit_block_neon）、x86_64 AVX2（`:158` cfg 门，`:159` target_feature(enable="avx2","fma")，search_multi_query_avx2 + avx2_batch_flush_to_fa/avx2_post_flush_heap_update/avx2_block_epilogue 三段流水）与 AVX-512BW（`:393-394` search_multi_query_avx512bw）；④收尾族——`score_query_into_heap`（`:1354`）、`calibrate_queries`（`:1431`）。另有 `blocks_skipped_by_mask/reset_blocks_skipped_by_mask`（`:27/:33`）一对可观测计数器。

## 外部连接

被 lib.rs 的 search/search_with_mask 调用（imports 边），kernel_correctness.rs 与 filtering.rs 测试它；PyO3 test_filtering.py 通过绑定层间接覆盖。`is_x86_feature_detected!` 运行时探测（`:8` 文档注释明示）让同一 x86 二进制在 SKX 与 Zen 上各选最优内核。

## 数据流

search 入口（`:1473`）的顺序：mask 统计允许数并收缩 k（`:1494` k.min(n_allowed)）→ faer matmul 单次 GEMM 批量旋转查询（`:1505` 附近，注释强调复用旋转矩阵吃满 FMA）→ calibrate_queries 把 TQ+ 逆变换应用到查询（q_calibrated=q_rot/scale，bias_corr=-Σq_rot·shift）→ 每查询并行建 LUT 并把 bias_corr 折进 lut.bias（"内核无需知道 TQ+ 存在"，`:1533` 附近注释）→ 平台分叉扫描：aarch64（`:1540` cfg）/x86_64（`:1679` cfg）/其它走 `:1778` cfg 的纯标量兜底 score_query_into_heap → 返回 (scores, indices)。

## 设计决策

- **FAISS 式 LUT 减 min**：每子表各自减最小值转 u8，避免 u16 加法链的 SIMD 通道浪费——这是 PQFastScan 的标准技巧；
- **AVX2 上 FMA 延迟刷写序**： accus 累加与 fa（f32 汇聚）分离，FLUSH_EVERY（lib.rs:54，=256）周期性把整数累加刷进 f32——回避 int→float 转换在热循环的延迟；
- **运行时探测而非编译期抬基线**：与 .cargo/config.toml 的 v3 基线决策配套——AVX-512 用 `#[target_feature]`+detected! 门，老 CPU 不会 SIGILL；
- **mask 下推到块级**：block_has_allowed/block_pair_has_allowed 跳过整块而非逐向量过滤，blocks_skipped 计数器可验证收益。

## 新人提示

改任何内核前先跑 kernel_xtest.rs（随机正态向量对照参考实现逐查询核对）与 kernel_correctness.rs（自查询 top1/top3 命中+批量与单查询一致性）。注意三个坑：①cfg 门控变体签名相同但实现完全独立，改公共逻辑要同步改三处（NEON/AVX2/AVX-512）+兜底；②TQ+ 校准在 LUT build 之前折进 bias，v2 旧索引传空 shift/scale 即恒等（`:1480-1481` 参数注释）；③attributed 计数器是全局原子，测试并行跑会互相污染——用 reset_blocks_skipped_by_mask 先清零。
