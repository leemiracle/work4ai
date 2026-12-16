# cuMAC：GPU 加速上行调度与 ML 链路自适应

## 一、角色定位

cuMAC 把 MAC 层调度决策（谁被调度、分多少资源、几层流、什么 MCS）整体搬上 GPU，与 cuPHY 共享同一台卡的 CUDA stream，让「调度→信道估计→预编码→译码」全链留在 GPU 内存里。代码分三块：`cuMAC/src/` 的 4T4R 与 64T64R 两大调度器家族 + multiCellSrsScheduler（SRS 资源调度）+ cumacSubcontext（编排器）；`cuMAC/src/api.h` 定义对 L2 的公共数据面（MAC_SCH_CONFIG/TTI_REQUEST/TTI_RESPONSE 三段式）；`cuMAC/examples/ml/` 是 ML 前哨——DRL 做 MCS 选择的训练框架与 TensorRT 推理示例。树恢复时 .cu 全盲（kernel 手补），本篇所有 kernel 侧锚点均经 Read 核实。

## 二、内部结构

**公共面**（api.h，893 行）：静态配置 `MAC_SCH_CONFIG_REQUEST` 一次性传入（nMaxCell/nMaxActUePerCell/betaCoeff/blerTarget 等，cuMAC/src/api.h:784）；每 TTI 的 `MAC_SCH_TTI_REQUEST` 携带动态输入——C-RNTI 数组、SRS 信道估计（estH_fr FP32 与 estH_fr_half FP16 双指针，api.h:808）、per-PRG postEqSinr、优先级权重与上次 TB 误码指示；`MAC_SCH_TTI_RESPONSE` 只回四样：选中 UE 集合、PRG 分配、MCS、层选（api.h:839-843）。**编排器** cumacSubcontext 持有九个 GPU 模块句柄 + 六个 CPU 模块句柄（cumacSubcontext.h:71 起的 mcUeSelGpu/mcSchGpu/mcLayerSelGpu/mcMcsSelGpu...），构造参数里 in_schAlg 选算法（0=round-robin、1=多小区比例公平、2=单小区 PF，cumacSubcontext.h:31-46），modulesCalled[4] 标记四模块调用与否（Phase-3 测试硬编码 1111）。**4T4R 家族**每个模块一个类：cellAssociation（cuMAC/src/4T4R/cellAssociation.cuh:43，模板 `<cuComplex>`/`<__half2>` 双精度实例化，:66-67）、multiCellScheduler（multiCellScheduler.cuh:88，5752 行的 .cu）、mcsSelectionLUT（mcsSelectionLUT.cuh:60）、multiCellLayerSel。**SRS 调度器**独立成目录：multiCellSrsSchedulerKernel_v0/v1 双版本（multiCellSrsScheduler.cu:247、331），含 SRS 功控状态机（TPC 调整量在 kernel 内闭环，multiCellSrsScheduler.cu:213 的 srsPowerControlAdjustmentState）。

## 三、外部连接

向上，L2 栈经 cuMAC-CP 走 MAC_SCH 三段式；testBenches 与 examples/muMimoUeGrpL2Integration 直接消费 cumacSubcontext。向下，全部输出写进 cumacSchdSol（api.h:650），其四个解数组（allocSol/setSchdUePerCellTTI/mcsSelSol/layerSelSol）在 setup 期 cudaMalloc（cumacSubcontext.cpp:228-231），下游 cuPHY 的 PuschRx 直接消费这些决策。横向连接 cuPHY 共享 cudaStream_t。**ML 支线**从例程切入：mcsSelectionDRL 类持有 `std::unique_ptr<cumac_ml::trtEngine>`（cuMAC/examples/ml/mcsSelectionDRL.h:273），per-TTI run() 做推理（:197）——DRL 模型经 pt_to_onnx.py 转 TensorRT engine 部署进调度器；训练侧 drlTrainingFramework 是纯 Python（env.py 的 LinkAdaptationEnv，cuMAC/examples/ml/drlTrainingFramework/env.py:63），经 adapter.py 的 SimulatorFactory 挂到任意宿主仿真器（launch.py:65）。

## 四、数据流

一次 TTI 的调度链（cumacSubcontext.cpp:581 run()）：cellAssociation 先算 UE 归属 → UE 选择（mcUeSelGpu，:584）→ 多小区 PF 调度（mcSchGpu，:592）→ 层选（mcLayerSelGpu，:600）→ MCS 查表（mcMcsSelGpu，:604），每步一个 if 判空——modulesCalled 决定装哪些（:343/372/405/418 的四处检查）。核心 kernel 是组合爆炸的正面战场：multiCellScheduler.cu 按「预编码方案×接收机×分配类型×精度×访存序」实例化了十来个 static __global__ 变体——svdMmseIrc（:372）、noPrdMmseIrc（:689）、轻量 PF 两版 noPrdSinrLoad/noPrdSinrCompute（:986、1072）、type1 分配×列主序/行主序（:1270、1915、2413）、FP16 版（:2889）。kernel 里 4KB+ 的 __shared__ 静态数组（DInvMat/CMat/CInvMat 等，multiCellScheduler.cu:384-386）做 4×4 矩阵求逆。启动走 **driver API**：run() 里 cuLaunchKernel 吃预填充的 CUDA_KERNEL_NODE_PARAMS（multiCellScheduler.cu:5721、5734 起）——为 CUDA Graph 集成预留。SRS 侧 kernelSelect 按 kernsl_version_sel 在 v0/v1 间取函数符号（multiCellSrsScheduler.cu:534），CPU 孪生实现 cpuScheduler_v0/v1（:753、846）用于无 GPU 环境与 TV 对拍。

## 五、设计决策

其一，**GPU/CPU 全镜像**：每个模块都有 Cpu 孪生（cellAssociationCpu.h:26 等），代价是双份维护，换来 CI 无卡可跑 + TV 回归对拍能定位「GPU 实现错」还是「算法错」。其二，**driver API 启动参数预打包**：launchCfg_t 把 grid/block/shmem/kernelParams 存成 CUDA_KERNEL_NODE_PARAMS，run() 只剩一次 cuLaunchKernel——这是把调度器嵌进 L1 的 CUDA Graph（cuPHY-CP 图发射）的钥匙。其三，**kernel 变体静态展开而非运行期分支**：十来个 __global__ 各自 __launch_bounds__(1024, MinBlkPerSM_) 钉死 occupancy，寄存器/共享内存布局按变体定制。其四，**ILLA 四级阶梯是本域最有味道的设计**（la_env_config.yaml:72-103）：内环链路自适应按「物理近似逐级叠加」构造 SINR 预测——power_split（等功率分裂）→ +beamforming_gain（估计信道的波束增益）→ +beamforming_and_leakage（预编码泄漏）→ +estimation_error_floor（估计误差地板，env.py:351/355 逐级 if 叠加）；默认停在第三级，注释直言第四级与外环 OLLA 叠用会「重复计数同一批漏零陷」损失两位数百分比的频谱效率（la_env_config.yaml:96-99 的实证记录）。外环 OLLA 参数（offset -2dB 起、ACK +0.1/NACK -1.0 dB 步进、[-20,6]dB 夹断，la_env_config.yaml:112-119）就是 DRL 必须打败的可部署基线。

## 六、新人提示

第一，读调度主线顺序：api.h 三段式 → cumacSubcontext.cpp:581 的 run() → 任一 4T4R 模块的 setup/run 对。第二，MCS 表全部硬编码在 cumac.h:86 起（L1T1B024/minSinrCqi/snrMcs0-27），改表要重编；mcsSelLutType 字段在运行期选哪张。第三，调 kernel 组合先看 static __global__ 的名字后缀（svd/noPrd×mmseIrc、type1×cm/rm、half），setup() 的 precoderType/receiverType/allocType/colMajChanAccess 四个开关决定选哪个（api.h:796-799）。第四，ML 线跑通顺序：drlTrainingFramework 训练（la_staged_training_config.yaml 的 clone→PPO 分阶段）→ pt_to_onnx.py → mcsSelectionDRL 例程加载 trtEngine；ILLA 阶梯选级是环境保真度与稳定性的第一杠杆，换预编码器后必须重扫（yaml:103 注释原话）。第五，.cu 文件的 kernel 在符号索引里缺失（tree-sitter 盲区），用 `grep -n "__global__"` 手工定位；multiCellScheduler.cu 有 5752 行，先读 run() 与 kernelSelect 再下钻。第六，调试对拍用 cuMAC/testVectors 的 H5 TV（cumacSubcontext 构造第一个参数就是 TV 文件名），test/multiCellSrsScheduler/ 有现成 gtest。

