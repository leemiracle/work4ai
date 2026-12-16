# 04 · turbovec/src/codebook.rs + rotation.rs——数据无关的数学基座

## 角色定位

这两个小文件（126 + 51 行）是整个算法的理论支点，也是"数据无关"卖点的全部来源：rotation.rs 造随机正交旋转，codebook.rs 对旋转后的固定理论分布求最优标量量化。它们不接触任何用户数据——索引一旦确定 dim 和 bit_width，这两块产出就唯一确定，所以能被 OnceLock 全局缓存（lib.rs:125 以 (dim, ROTATION_SEED) 为键）。

## 内部结构

rotation.rs 极简：`make_rotation_matrix(dim)`（`rotation.rs:15`）——ChaCha8Rng::seed_from_u64(ROTATION_SEED)（`:16`，种子常量定义在 lib.rs:52，本文件 `:11` use 引入）造高斯矩阵，faer QR 分解取薄 Q（`:27-29`），再做符号修正（`:31-37`）：按 diag(R) 的符号翻转 Q 列，消除 QR 的符号二义性，保证**跨平台位级确定**。codebook.rs：`pub fn codebook(bits, dim)`（`:10`）返回 (boundaries, centroids) 二元组；核心 `lloyd_max`（`:14`）迭代求解；数值积分靠 `adaptive_simpson`（`:91`）+ 递归版 `adaptive_simpson_rec`（`:100`，tol/2 递归细分）。分布用 statrs 的 Beta(a,a)，a=(d-1)/2，从 [0,1] 平移到 [-1,1]（loc=-1, scale=2，`:16-17` 注释），标准差公式在 `:22`。

## 外部连接

rotation/codebook 被 encode.rs 消费（旋转在 encode 主流程、边界质心在量化步），dump_state.rs 示例把两者中间量 dump 成可读文本；rotation.rs/codebook.rs/distortion.rs 三个测试文件做数学性质验证。lib.rs 的 OnceLock 缓存把两者产出挂在索引实例上。

## 数据流

初始化链：new(dim) → 首次 add 触发 make_rotation_matrix(dim)（确定性：同 dim 同矩阵）→ codebook(bit_width, dim) 内 lloyd_max 迭代——每轮按当前边界分桶（Beta CDF 变换到 [0,1] 求，`:45` 注释）、自适应 Simpson 算桶均值做新质心（`:55`）、相邻质心中点做新边界，收敛即停（max_iter/tol 双保险）。产出直接进 encode 的边界扫描量化：每坐标在有序 boundaries 里找桶号即得量化码。数学性质由测试三重把关：rotation.rs（9 项，正交性 Q·Qᵀ=I 跨多 dim/保范数/转置即逆往返/dim² 尺寸）、codebook.rs（6 项，质心严格递增/边界严格介于相邻质心/关于零对称——Beta(a,a) 对称性的直接推论/每级计数正确/同参数确定性）、distortion.rs（9 项，码本 MSE 与论文高维值吻合、距 Shannon 率失真下界因子 2.7 内且用自适应 Simpson 复算核对、管线自打分无偏）。

## 设计决策

- **量化理论分布而非数据分布**：这就是与 PQ（k-means 学数据）的根本分野——零训练、建库即用、增量数据无需重训；代价是对理论分布偏离大的数据（如未归一化的原始向量）失真更大，所以 encode 第一步强制归一化；
- **QR+符号修正而非直接 SVD/正交化**：保证不同 faer 版本/平台跑出同一矩阵——文件持久化（io.rs）的旋转矩阵只是缓存，重算必须得到相同结果；
- **自适应 Simpson 而非解析积分**：Beta 一阶矩其实有解析式，但自适应数值积分让代码对分布形状变化（未来换分布）零改动，且 tol 可控精度——distortion.rs 测试用独立复算交叉验证；
- **i64 索引与 f32 存储分离**：内部 f64 迭代、输出 f32，精度算在 f64 里、内存省在 f32 上——128 维以下位宽分桶数极小，迭代开销可忽略。

## 新人提示

rotation.rs 测试（9 项）与 codebook.rs 测试（6 项）是改动的硬门槛：正交性 Q·Qᵀ=I、保范数、质心严格递增、边界严格介于相邻质心、关于零对称、同参数确定性、质心落在 [-1,1] 内。要加新位宽（如 5bit）时 lloyd_max 本身无需改（bits 参数化），但要过 pack.rs 布局与 search.rs LUT 尺寸两关。Beta 参数 a=(d-1)/2 在 d=2 时退化（a=0.5），相关数值行为看 distortion.rs 的低维用例。切记 ROTATION_SEED 一旦发布就不能改——改了所有已存索引的编码全部作废（io.rs 不校验这一点，静默失配）。
