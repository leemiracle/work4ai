# 讲透BitNet（microsoft/BitNet）

> 微软官方 1-bit LLM 推理框架 bitnet.cpp：CPU 三值 GEMM 双内核路线（mad 乘加 i2_s + LUT 查表 TL1/TL2）+ 形状特化 codegen + GPU int8×int2 参考线（FastGen/CUDA Graph）。

## 全链状态表

| 阶段 | 状态 | 产物 | 数据 |
|---|---|---|---|
| understand 图谱 | ✅ 2026-11-12 | 仓内 `.understand-anything/knowledge-graph.json` | **265 节点 / 457 边 / 14 层 / 14 步 tour**，validator 0 issues 0 warnings，fingerprints 62 文件 @0b341e58 |
| merge | ✅ | 6/6 批（batch-6 三分片） | 1 条 tested_by 孤儿边修正，0 悬空 |
| onboarding | ✅ | `onboarding/ONBOARDING.md` | 8 节，锚 40+（全部主会话源码核实） |
| explain | ✅ 6 篇 | `explain/01..06` | 六节结构（角色定位/内部结构/外部连接/数据流/设计决策/新人提示） |
| 图谱副本 | ✅ | `knowledge-graph.json`（本目录） | 与仓内同源 |

## explain 索引

1. `01-总体架构-寄生fork的三路线推理框架.md` —— 宿主寄生形态、四层结构、装配/构建/内核/GPU 分层
2. `02-lut-vs-mad-双内核路线.md` —— mad 直算 vs LUT 查表：15/11 档 LUT、batch=1 限制、threeK/twoK
3. `03-BitLinearKernel与ctypes-GPU线.md` —— ctypes 跨界、lop3+dp4a ladder 内核、10 形状硬编码分发器
4. `04-int2权重打包pack_weight.md` —— WMMA ldmatrix 排布→4 值/字节→位交错三步曲与解码端契约
5. `05-FastGen与CUDA-Graph采样链.md` —— 双模型双图捕获、kv_seqlen.add_ 免重捕推进、top_p 采样
6. `06-preset生成物谱系与调优体系.md` —— codegen 生成器、preset 库代差、ini 档案、tune 闭环

## 源码级勘误精选（主会话实证）

1. **tl1 preset 头不可编译**：`codegen_tl1.py` 的 `gen_ctor_code`（:5-188）模板串从未 `.format()`，`{{`/`}}` 直漏产物——三个 `preset_kernels/*/bitnet-lut-kernels-tl1.h` 各 14 处双花括号（7 函数×开合）；tl2 生成器单花括号干净。
2. **quant_type 与编译开关断链**：`setup_env.py:72-75` COMPILER_EXTRA_ARGS 恒传 `BITNET_ARM_TL1=OFF`/`BITNET_X86_TL2=OFF`，`--quant-type tl1/tl2` 只影响 GGUF 不联动宏，跑 LUT 需手动 cmake。
3. **根头与 preset 不同代**：`include/bitnet-lut-kernels.h` vs preset tl2 三处分歧（`__m256i/__m256`、backend CPU 检查有无、qweights 尺寸公式 `k*m/4` vs 混合打包）。
4. **CUDA 形状未命中=静默零输出**：`bitnet_kernels.cu:34-36` else 只打印不计算；且分发器仅 M==1——FastGen prefill 走 fp16 模拟路线的根因。
5. **generate.py 死参数**：GenArgs.temperature/top_p（:33-34）未消费，采样写死 0.7/0.95（:253/:274）；num_layers=13（:47）未用。
6. **2B-4T 复用 3B 形状表**（setup_env.py:185-186/:203-204）；kernel_config.ini 键名是 `bmm` 非 `bm`（codegen_tl1.py:439）。
7. **双构建入口分叉**：compile.sh 产 libbitnet.so（被 model.py:19 CDLL 加载）；setup.py 产 bitlinear_cuda（无人加载）。
8. `src/CMakeLists.txt:2-3` GGML_SOURCES_BITNET 双 set（mad 被 lut 覆盖，路线切换痕迹）；:5 include_directories 指向不存在的 src/3rdparty（静默死路径）；mad.cpp:1033 中文注释「合并结果并写回」。

## 复现

```
python3 /home/lwz/.agents/skills/understand/merge-batch-graphs.py <repo>
python3 ~/ai/pipeline-bin/understand/phase4_prep.py <repo>
# 手写 layers.json/tour.json → intermediate/
python3 ~/ai/pipeline-bin/understand/finalize_graph.py <repo>
```

仓：/usr-data/data2/repos/agent-repos/microsoft/BitNet @0b341e58 · 完成于 2026-11-12
