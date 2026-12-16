# 03 · turbovec/src/encode.rs——编码管线与 TQ+ 校准

## 角色定位

encode.rs（395 行）是写入路径的核心：把一批原始向量变成位平面打包的量化码 + 长度归一化尺度。它对论文 TurboQuant 的关键增量——TQ+ 逐坐标校准（compute_tqplus_calibration）就住在这里：用首批数据拟合 shift/scale，把理论 Beta 分布与实际经验分布对齐，白捡一截召回。

## 内部结构

顶层 `pub fn encode`（`encode.rs:55`）8 参签名：vectors/n/dim/rotation/boundaries/centroids/bit_width/existing_calibration，返回 (packed_codes, scales, tqplus_shift, tqplus_scale) 四元组。常量块 `:36-45`：TQPLUS_P_LO=0.05、TQPLUS_P_HI=0.95、TQPLUS_MIN_SAMPLES=1000。私有函数 compute_tqplus_calibration（`:141`）+ SIMD 辅助族（simd_norm/simd_scale 等），后者以 `#[cfg(target_arch)]` 分叉：aarch64 在 `:187/:208/:260`，非 aarch64 在 `:229/:235/:357`——与 pack.rs/search.rs 同款的"同名多实现"。

## 外部连接

被 lib.rs 的 add_2d 调用；encode.rs 与 tqplus_calibration.rs 两个测试文件直接覆盖（前者验形状/恒等式，后者是 0.8.0 冻死 bug 的回归防线）。旋转矩阵来自 rotation.rs、边界质心来自 codebook.rs——encode 是三者的汇合点。

## 数据流

encode 五步（`:55` 起）：①Rayon par_iter_mut 并行归一化（simd_norm + simd_scale，行间独立；零向量保护 `inv = if n_val > 1e-10 {1.0/n_val} else {0.0}`——零向量编为零码而非除零 NaN）；②ndarray GEMM 整批旋转（unit_mat.dot(&rot_mat.t())）；③TQ+ 决策——existing_calibration 有值则复用（增量编码跨批一致），否则现拟合；④物化校准后值进边界扫描路径（`:100` 附近注释坦承内存代价：n·dim·4 字节，d=3072/n=100k 时 1.2GB，但"编码是一次性的，吃这次分配胜过逐行内联重算"）；⑤逐坐标边界扫描量化（对 boundaries 有序数组找桶号，落桶即得 centroids 码）+ 位平面打包出 Vec&lt;u8&gt;。compute_tqplus_calibration 内部（`:141`）：n&lt;TQPLUS_MIN_SAMPLES(1000) 返回恒等 (0,1)；否则算理论 Beta(a,a) 的 5%/95% 分位（statrs inverse_cdf，`:159-161`，[0,1] 域平移回 [-1,1]），再 Rayon 按坐标并行（shift.par_iter_mut().zip(scale.par_iter_mut())）排序取经验同分位（`:172-180`），按线性映射解出 scale=qc_span/qe_span、shift=qc_lo/scale−qe_lo——span 过小（&lt;1e-6）的坐标回退恒等，避免病态放大。

## 设计决策

- **分位数对齐而非最大最小**：5%-95% 分位天然抗离群点，比 min/max 稳健；
- **首批拟合终身复用**：existing_calibration 参数保证增量 add 与首批同分布编码——检索端只有一套校准可逆变换可用，这是正确性约束不是优化；
- **Rayon 两条并行轴**：归一化按行、TQ+ 按坐标，各自选数据布局最友好的轴（TQ+ 每坐标要独立排序，按坐标切分天然无锁）；
- **TQ+ 完全可关**：空 shift/scale 即恒等——v2 旧文件加载后自动补恒等校准就是靠这个语义（io.rs 降级路径），也让基线对比实验（带/不带 TQ+ 的召回差）可以零改动切换。

## 新人提示

改动前必跑 encode.rs 测试（5 项：产出形状按位宽——2/3/4bit 字节数各不同、scales 满足 RaBitQ 恒等式 ||v||/<u,x̂>、输出确定性、零向量处理）+ tqplus_calibration.rs（2 项历史 bug 防线：空首加不冻死、v2 加载自动补恒等）。注意 encode 返回的 shift/scale 必须与 lib.rs 索引的 tqplus_shift/tqplus_scale 字段同步写回——只改批内不写回会造成"按旧校准编码、按新校准检索"的静默失配。3bit 路径不走这里而走 pack.rs 的 repack_3bit 拆双数组，别在 encode 里找。
