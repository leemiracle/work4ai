# 10 · 5G MATLAB 参考模型：nr_matlab 黄金参考与 Varray 量化语义

## 角色定位

`5GModel/nr_matlab` 是 aerial 栈的**黄金参考**（golden reference）：一个纯 MATLAB 实现的完整 5G NR 物理层链路级仿真器，cuPHY CUDA kernel 的每个 DSP 决策（信道估计滤波器系数、均衡器权重、软解调 LUT、LDPC 译码调度）都能在这里找到可对拍的浮点基准。它不依赖任何 NVIDIA 运行时，却通过测试矢量（TV）生成与 CUDA 实现形成单向验证闭环：MATLAB 产 .h5 矢量 → cuPHY 跑 → 误差统计回传。`aerial_mcore` 则把这套能力打包成 Python wheel（`aerial_mcore/QuickStart.md:3`），让容器内一条 `python3 ./example_5GModel_regression.py allChannels`（QuickStart.md:20）就能批量产 TV。

目录骨架：`nrSimulator.m` 是主入口（`nrSimulator.m:16`，输入 SysPar 结构体输出 UE/gNB），`gNBtransmitter.m`/`gNBreceiver.m`（`:16` 起）分持收发两链，`pxsch/` 是 110 个文件的核心算法库（物理信道 shared 命名来自"P x SCH"），`refGen/` 是参考信号发生器（`hPDSCHGen.m`/`hSRSGen.m` 等每信道一个），`test/` 放回归配置。

## 内部结构

### Varray：在 MATLAB 里模拟 GPU 数值语义

`Varray/Varray.m:16` 是一个 classdef 值类型，也是全仓被引用最广的工具之一。动机：MATLAB 默认 FP64，而 cuPHY kernel 跑 FP32/TF32/FP16/BF16 甚至 FP8——参考模型若不做量化对齐，对拍误差会淹没真实算法差异。构造函数（`Varray.m:24-47`）按 `fp_flag` 把值截断到目标格式：0=FP64、1=FP32（`:35`）、2=TF32（`:37`，`util_quant_fp(val,8,10)`）、3=FP16、4=BF16、5/6=FP8 E4M3/E5M2（`:42-45`）。随后它重载了几乎全部运算符：`plus`（`:57`）、`mtimes`（`:85`）、`pagemtimes`（`:91`）、比较与转置族（`:218` 起的 lt/gt/le/ge、`:279` ctranspose），还有 `chol`/`ldl`/`forward_sub`/`backward_sub`（`:172-197`）等线性代数原语——每步运算后立即按目标精度回灌，构成"逐操作量化"语义。

消费端示例在均衡器：`derive_equalizer_mmse_irc.m:47` 硬编码 `imp_sel_flag=1` 注释"select the Varray version by default"，`:68-69` 把 H_est/nCov/Rxx 包成 Varray 走 `irc_Varray`；`:73-74` 的 lambda 限幅带注释"this limiting is important"——这类参考模型里试出来的数值护栏，往往就是 CUDA 侧同名参数的出处。

### pxsch：物理信道算法库

110 个文件按功能分簇：**调制解调**（`softDemapper.m:16` 的查表式软解调、`cuPhySoftDemapper.m` 的逐位 log-MAP、`modulate_bits.m`）；**LDPC**（`LDPC_encode.m`/`LDPC_decode.m`、`MSA_layering.m` 分层译码、`update_V2C.m`/`update_C2V.m` 变量-校验消息更新）；**信道估计与均衡**（`derive_chest_mmse_coeff.m`、`derive_lower/middle/upper/small_filter.m` 四组 FIR 系数推导、`derive_equalizer_mmse_irc.m`）；**速率匹配**（`rate_match.m`/`derate_match.m`）。数据表走 `loadTable.m:16` 统一装载：`type1_dmrs_table.mat`（`:18`）、`TBS_table.mat`（`:22`）、Tanner 图 BG1/BG2（`:24` 起）等 .mat 全部聚合成一个 table 结构分发。

查表式软解调的表是纯数值文本：`table_QAM4_LLR.txt` 等（勘误钉版：零函数预期形态），经 load 后以 `table.QAM4_LLR` 字段进入 `softDemapper.m:30-31`（`d_qpsk/d_qam16` 距离表）与 `softDemapper_DL.m:29-32`；PRACH 侧还有 `prach/table_NCS_15kplus.txt`，内容对应 3GPP TS 38.211 的 PRACH NCS 规格表。

### 回归与 TV 生成

`runRegression.m:16` 是 CI 骨架：testSet 开关位全零起（`:65` 的 `run_cuphycp_tvs = 0`），switch 分发 'cuPHY-CP_TVs'（`:147-148`）、'perf_TVs' 等 case，随后 `genCfgTV_cuphycp`（`:364`）与 `genLP_cuphycp`（`:372`）生成 cuPHY-CP 消费的控制面 TV 与 launch pattern。`runSim.m:22` 是单配置入口，`SysPar.SimCtrl.genTV.TVname`（`runSim.m:70-72`）指定输出矢量名。`nrSimulator.m:53` 的 CoreFunction 包一层 try-catch 打印错误（`:16` 注释自述），`:579` 的 `L2Scheduler_UpdateSlotConfigBeforeTx` 则内置了一个简化 L2 调度器逐槽改配置——回归能覆盖 HARQ 多进程时序就靠它。

## 外部连接

- **对 cuPHY**：TV 流向 GPU 测试（`testVectors/` 消费）；`cuPhySimplifiedSoftDemapper.m` 文件名直白承认它是 cuPHY 简化算法的复刻，用于对齐 CUDA 实现的取舍。
- **对 cuPHY-CP**：`genCfgTV_cuphycp`/`genLP_cuphycp` 产出的 FAPI 配置与 launch pattern TV 正是 explain 07/08 的 store-replay 数据源。
- **对 pyaerial**：`pxsch/gen_WFreq_h5.m` 生成信道估计频率域系数 h5，被 pyaerial 侧消费（aerial_mcore 也有 `example_genWFreq_h5.py` 对应）。
- **对 CI**：`aerial_mcore/scripts/cicd_build_release.sh` 与 `run5GModelCicd.m` 把回归嵌入容器流水线。
- **对 MATLAB Coder/编译**：`mcc_build.m` 与 `createPythonPackage.m` 支撑打包；aerial_mcore 的 wheel 就是打包产物（QuickStart.md:12 的 pip install 路径）。

## 数据流

单次仿真：YAML cfg（`test/cfg_*.yaml`，含 bug 复现场景如 `cfg_bug5098017_PUSCH_sfn943_15.yaml`）→ SysPar → `nrSimulator` → gNBtransmitter 产发射样本 → 信道模型（`channel/`、CDL 参数 `genCDLparam.m`）→ 加噪 → `gNBreceiver(gNB, rxSamp, rxSamp_prach, ...)`（`gNBreceiver.m:16`）逐 UE 信道估计/均衡/解调/译码 → `outputResult.m` 统计。TV 模式则把中间量落 h5。多槽调度清单是 SCHED 型 YAML（如 `test/cfg_HARQ_DLMIX_list.yaml`）逐槽引用槽位配置——**勘误钉版：这些被引用的槽位 yaml 不在仓内**（DLMIX 34 个、ULMIX 12 个全缺，由 CI/生成器运行时产出），grep 找不到不是坏了。

## 设计决策

- **逐操作量化而非端到端量化**：Varray 在每个运算符边界回灌精度，模拟的是"每个 CUDA kernel 输出即该精度"的真实语义；若只在最终输出截断，中间的误差放大路径（矩阵求逆、除法）就测不到。
- **查表与推导并存**：软解调既有 `softDemapper`（查 LLR 表，快）也有 `cuPhySoftDemapper`（逐位计算，真），作者用两版对拍自信查表误差可控——同名异构是参考模型的自我校验手段。
- **L2 调度器内置**：不为回归单独造桩，直接在仿真器里实现 `L2Scheduler_UpdateSlotConfigBeforeTx`，HARQ/多时序场景因此零额外设施。
- **bug 场景配置入库**：`test/cfg_bug*.yaml` 以 nvbug 号命名，每个都是一次 CUDA/MATLAB 分歧的现场存档，回归即回归这些历史伤疤。
- **Python 化走 wheel 而非重写**：aerial_mcore 用打包脚本把 MATLAB 会话包成 Python API，避免双实现漂移——MATLAB 仍是唯一真相源。

## 新人提示

1. **先读 `Varray.m` 再读任何算法文件**：不了解量化语义就看不懂对拍误差来自算法还是精度；`fp_flag` 在 YAML 里配置，链路里穿透（`derive_equalizer_mmse_irc.m:69` 的第四参就是它）。
2. **pxsch 文件名是缩写字典**：`det*`=检测、`gen*`=生成、`derive_*`=系数推导、`embed_*`=资源映射、`apply_*`=kernel 应用；110 个文件按前缀聚类读效率高得多。
3. **.mat 与 .txt 表是数据不是代码**：tree-sitter 对它们零提取（勘误钉版），改表要跑 `genCrcTable.m` 这类生成器而不是手编。
4. **悬空 YAML 引用是常态**：`cfg_HARQ_DLMIX_list.yaml` 引用的槽位文件不在仓内（勘误钉版），复现前需先跑生成器。
5. **从 aerial_mcore 入门比 MATLAB 快**：`examples/` 里五个 Python 例子（regression/runSim/nrSimulator/genWFreq/perfTVs）覆盖最常用路径，QuickStart 三步即可出 TV。
