# 01 · bitnet.cpp 总体架构：寄生在 llama.cpp fork 上的三路线推理框架

## 角色定位

microsoft/BitNet 官方推理框架 bitnet.cpp 的宿主仓。它不自带推理引擎——CPU 侧的 ggml 图调度、gguf 解析、llama-cli/server 全部来自 `3rdparty/llama.cpp` 子模块（`.gitmodules` 钉在 `isHuangXin/llama.cpp` fork 的 `release-bitnet-embedding-0.6b-270m` 分支）。本仓的角色是**内核供应商 + 工具链**：向 fork 里的 ggml 注入三值权重矩阵乘内核，并供给转换/生成/调优工具。仓库顶层只有 265 个图谱节点中的大部分集中在 src/、include/、utils/、gpu/ 四个目录，就是这种「薄内核层」形态的体现。

## 内部结构

四层结构自顶向下：

1. **装配层**：`setup_env.py`（250 行）一键流水线，main 四步 `setup_gguf → gen_code → compile → prepare_model`（setup_env.py:224-228）。16 模型白名单（:13-65），量化类型按架构耦合：arm64=[i2_s,tl1]、x86_64=[i2_s,tl2]（:67-70）。
2. **构建层**：根 `CMakeLists.txt` 定义 `BITNET_ARM_TL1`/`BITNET_X86_TL2` 两个 option 并转 `GGML_BITNET_*` 宏（CMakeLists.txt:15-33）；`src/CMakeLists.txt:2-3` 把 `GGML_SOURCES_BITNET` set 两次——先 `ggml-bitnet-mad.cpp` 后 `ggml-bitnet-lut.cpp`，后者覆盖前者，是「mad 先诞生、LUT 后接管」的路线切换痕迹。
3. **内核层**：mad 乘加路线（`src/ggml-bitnet-mad.cpp`，i2_s 量化自带）与 LUT 查表路线（`src/ggml-bitnet-lut.cpp` 调度 + `include/bitnet-lut-kernels.h` 生成头）并存，靠宏二选一（ggml-bitnet-lut.cpp:16-18）。
4. **GPU 参考线**：`gpu/` 独立成套（model/generate/kernels/convert），Facebook 版权头 + xformers 依赖，gpt-fast 系谱改造，与 CPU 线互不依赖。

## 外部连接

- **llama.cpp fork**（子模块，本地未检出）：消费 GGML_SOURCES_BITNET/GGML_HEADERS_BITNET 变量与 GGML_BITNET_* 宏——具体消费点在 fork 的 ggml CMake 里，本仓不可见。
- **HuggingFace**：setup_env 用 huggingface-cli 拉模型（setup_env.py:126）；白名单含 1bitLLM、tiiuae Falcon3/Falcon-E、microsoft 自家的 2B4T 与 embedding 模型。
- **xformers**（GPU 线）：RMSNorm/fmha/rope_padded 全部外包（gpu/model.py:13）。

## 数据流

CPU 主线：HF safetensors →（convert-hf-to-gguf-bitnet.py，--outtype i2_s/tl1/tl2）→ gguf → llama-cli 加载 → fork 内 ggml 遇到 I2_S/TL1/TL2 类型张量 → 路由到本仓内核（mul_mat/vec_dot）→ 输出。GPU 线独立：TorchScale .pt →（convert_checkpoint.py + pack_weight.py）→ model_state_int2.pt/fp16.pt 双 checkpoint → FastGen 双模型加载（gpu/generate.py:63-71）→ CUDA Graph 采样。

## 设计决策

1. **宿主寄生而非 fork 全仓**：把改造收敛在 3 个源文件 + 若干头文件，通过变量注入让上游 fork 完成挂载——升级 llama.cpp 时只需移动子模块指针。代价是构建耦合黑盒（见新人提示 3）。
2. **三路线并存的代价控制**：mad 是保底（任何 CPU 可跑），TL1/TL2 是性能档（需 codegen 按形状生成）。开关用编译宏而非运行时分发，避免 LUT 头的体积成本。
3. **形状特化即编译**：LUT 内核对每个 (N,K) 投影形状生成专用代码（如 `three_qgemm_lut_3200_8640`），把循环边界、tile 数全部常量化——这就是需要 codegen 工具链的根本原因。

## 新人提示

1. 先跑通默认 i2_s 路线（`setup_env.py --hf-repo 1bitLLM/bitnet_b1_58-3B -q i2_s`），别一上来就 tl1/tl2——后者有编译开关断链坑（setup_env.py:72-75 恒传 OFF，`--quant-type` 不联动宏）。
2. 读代码从 `src/ggml-bitnet-lut.cpp`（192 行）入手最快，它是整个 LUT 路线的缩略图。
3. `src/CMakeLists.txt:5` 的 include_directories 指向不存在的 src/3rdparty（相对路径错位），属静默死路径，别被它误导去找 include 解析逻辑。
4. 判断「我在跑哪条路线」：看 cmake 命令有没有 `-DBITNET_ARM_TL1=ON`；都没开就是 mad/i2_s。
