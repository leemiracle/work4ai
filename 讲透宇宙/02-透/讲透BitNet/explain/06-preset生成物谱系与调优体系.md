# 06 · preset 生成物谱系与调优体系：codegen、ini 与 tune 的三角

## 角色定位

BitNet CPU 性能体系的「编译器 + 预编译库 + 调优器」三角：`utils/codegen_tl1.py`/`codegen_tl2.py` 是生成器（把 GEMM 切块参数编译成特化 C++ 头），`preset_kernels/` 是预生成产物库（三模型 × 双代 = 6 头 6 ini），`utils/tune_gemm_config.py` 是另一条 mad 路线的自动调优器。三者共同体现本项目最独特的工程主张：**性能参数不进配置文件，直接进源码**。

## 内部结构

**生成器**（codegen_tl1.py 441 行 / codegen_tl2.py 756 行，同构）：`ModelShapeDict` 内置三模型形状表（tl1.py:371-382；large=[[1536,4096],[1536,1536],[4096,1536]]，3B=[[3200,8640],...]，Llama3-8B 四对含 [1024,4096] 即 GQA kv 投影）→ CLI 传 `--BM/--BK/--bm` 逗号序列 → 断言 M%BM==0、K%BK==0、bm∈[32,64]（:404-406）→ 拼装 gen_ctor_code（静态前缀）+ gen_tbl_impl（每形状特化内核）+ gen_top_api（形状分发）+ gen_transform_code（权重入座）→ 写 `include/bitnet-lut-kernels.h` 与 `include/kernel_config.ini`（:421-441，ini 键 M/K/BM/BK/**bmm**）。TL2 独有 `get_three_k_two_k`（tl2.py:676-680）：three_k=(K//bk)*bk 走 3-bit 索引表，two_k 余量走 2-bit 表——docs/codegen.md:43 的 BK%6==0 约束即源于此。

**preset 库**：`preset_kernels/{model}/{bitnet-lut-kernels-tl1.h, -tl2.h, kernel_config_tl1.ini, -tl2.ini}`。`setup_env --use-pretuned` 直接 `shutil.copyfile` 进 include/（setup_env.py:174-178 ARM 双代都拷；:190-196 x86 只拷 tl2）；不加 pretuned 则按模型查表现生成（:179-204，硬编码每模型的已调优参数，如 3B 用 `--BM 160,320,320 --BK 64,128,64 --bm 32,64,32`）。

**调优器**：`tune_gemm_config.py` 的 GemmTuner 闭环——备份 gemm-config.h（时间戳后缀，:36-45）→ generate_config 改写 ACT_PARALLEL/ROW/COL/PARALLEL 宏（:47-70）→ cmake --build llama-bench 重编（:72-81）→ 跑分 → CSV 记录 → 网格扫描 → 还原。它调的是 **mad 路线**的块大小，与 codegen 调 LUT 路线切块互补。

## 外部连接

- 头文件落点 `include/bitnet-lut-kernels.h` 被 `src/ggml-bitnet-lut.cpp:16-18` 条件 include；`kernel_config.ini` 无运行时消费者——它是**调优参数的存档**（人读/对比用），真实参数已固化进生成的代码。
- preset 头与根头的 depends_on 边（图谱）标注了谱系：`preset_kernels/*/bitnet-lut-kernels-tl*.h → utils/codegen_tl*.py`。
- setup_env 串起一切：gen_code（拷 preset 或现生成）→ compile（cmake，注意 :72-75 恒传 BITNET_*_TL*=OFF）→ prepare_model 转出对应 outtype 的 gguf。

## 数据流

调优数据流两条：① LUT 线：benchmark 结果 → 人工选定 BM/BK/bm → codegen 生成头+ini →（可选）存入 preset_kernels → setup_env 下次直接拷贝。② mad 线：tune_gemm_config 网格扫描 → 直接改写 gemm-config.h → 重编 llama-bench 验证 → CSV 留档。两条都以「重编译」为参数生效手段。

## 设计决策

1. **形状特化即编译**：三值 GEMM 的最优 tile 与 (N,K) 强相关，运行时分发做不到模板常量传播，索性为每个投影形状生成专属函数（`three_qgemm_lut_3200_8640` 等，头 :276 起）。
2. **preset 固化已调优知识**：把「调参结论」以源码形式入库，普通用户 `--use-pretuned` 免 Python 依赖获得最优内核——代价是库的代际漂移（见下）。
3. **ini 是档案不是配置**：代码不读 ini，避免「改 ini 不生效」的假象——参数只活在代码里。

## 新人提示

1. **三个 tl1 preset 头不是合法 C++**：gen_ctor_code 模板串（tl1.py:5-188）从未被 .format()，`{{`/`}}` 直漏产物——每头恰 14 处（7 函数 × 开合），从 preset_kernels/*/bitnet-lut-kernels-tl1.h:7 的 `{{` 可证。tl2 生成器写的是单花括号所以干净。用 pretuned+tl1 前必须手工替换或改生成器。
2. **根头与 preset 不同代**：preset tl2 多 `backend==GGML_BACKEND_TYPE_CPU` 检查（preset:1125 vs 根:1127）、`vec_lut` 用 `__m256`（preset:101）而非 `__m256i`（根:103）、qweights 尺寸纯 2-bit `k*m/4`（preset:1155）vs 根头混合公式（:1157-1159）。
3. ini 的键是 `bmm`（tl1.py:439）不是 `bm`——写脚本解析时别想当然。
4. 2B-4T 在 setup_env 里复用 3B 形状表（:185-186/:203-204），属已知近似；新模型想全速需自己扩 ModelShapeDict + 调参 + 生成。
