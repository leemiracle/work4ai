# aerial-cuda-accelerated-ran ONBOARDING

> 图谱基线 commit 4f65f97c（12341 节点/19794 边/13 层/16 步 tour）；行号锚均从源码核实。

## 1. 仓库定位与一句话

NVIDIA Aerial CUDA-Accelerated RAN（README.md:1）是 AI Aerial 开源组合核心仓（README.md:8-12）：**把 5G L1（cuPHY）、上行 MAC 调度（cuMAC）与控制面运行时（cuPHY-CP）整体搬上 CUDA GPU**，配 pyAerial 绑定（README.md:20）与 5G MATLAB 参考模型，构成可运行 cuBB SDK。一句话：**FAPI 消息进、O-RAN 前传比特出、中间全在 GPU 算完的软件 gNB L1**。根工程 CMakeLists.txt:107 名为 `cuphy_ctrl_plane` 但聚合全栈（CMakeLists.txt:307-362）。

## 2. 顶层架构地图（五域+公共层）

| 域 | 角色 | 关键锚 |
|---|---|---|
| cuPHY（L01） | 物理 L1 算子库：LDPC/Polar/信道估计/均衡/软解调 CUDA kernel + C API | cuPHY/src/cuphy/cuphy.h:1245 `cuphyCreateContext`、:3971 `cuphyCreateLDPCDecoder`（8128 行、PageRank 第一枢纽） |
| cuMAC/cuMAC-CP（L08） | GPU 上行调度（MU-MIMO 配对、多小区 SRS、PFM 排序） | cuMAC/src/cumac.h:203-226 伞头聚合 4T4R/64T64R 模块；api.h:784-839 MAC_SCH_* 消息 |
| cuPHY-CP（L05-L07） | 控制面集群：cuphycontroller/cuphydriver/aerial-fh-driver/cuphyl2adapter/ru-emulator/testMAC | cuphydriver_api.hpp:125 `cell_phy_info`；aerial-fh-driver api.hpp:82 `FronthaulInfo`、:1641 `CplaneSender` |
| pyaerial（L12） | pybind11 绑定+phy5g 研究 API+notebooks | pycuphy/__init__.py:18 `from ._pycuphy import *`；util/cuda.py:63 `CudaStream` |
| 5GModel（L09-L10） | nr_matlab 黄金参考与测试向量源 | nrSimulator.m:16/:53；pxsch/LDPC_decode.m:16 |
| 公共层 | gt_common_libs（slot_command/nvIPC/aerial_metrics）+nvlog+testBenches | 见 §3/§4 |

边界要点：cuPHY 只认 tensor/描述符不认 FAPI；FAPI（scf_5g_fapi.h 纯 C 声明头）→cuPHY 的翻译全在 cuPHY-CP；testBenches 只做验证不进运行时。

## 3. 核心数据流：slot_command 从 FAPI 到 kernel

中枢结构 `slot_command` 三层嵌套：slot_command.hpp:1990 `struct slot_command` → :1723 `cell_group_command` → :1423 `cell_sub_command`（:1433/:1438 惰性 `get_pusch_params()` 等访问器）。生命周期：

1. **FAPI 到达**：testMAC（testMAC/testMAC/main.cpp:178）发 SCF PDU；scf_5g_slot_commands.cpp:731/:1144 `update_cell_command()` 重载族把各类 PDU 翻译进 cell_sub_command。
2. **环形槽复用**：slot_command.hpp:2007 `reset()` 带 release fence，acquire 侧是 nv_phy_slot_dispatch.cpp:547 `tasks_in_flight[].load(acquire)`——弱序 aarch64/Grace 上靠原子序保证槽位复用安全。
3. **聚合派发**：nv_dl_aggr_tasks.cpp:35/64/93/122/151 按 PDSCH/CSI-RS/PDCCH/SSB/DL-BFW 五路 dispatch table 调 `PHY_module::process_aggr_*_channel`。
4. **H2D**：phypdsch_aggr.cpp:220 `getDynParams()` 返回 `cgcmd->pdsch.get()`——slot_command 的 POD 参数就是 kernel launch 实参（契约 cuphydriver_api.hpp:320 `nic_cfg`/:358 `context_config`）。
5. **kernel 执行**：如 cuphy.h:3971 建解码器，输出走 tensor_desc。
6. **出栈**：`CplaneSender`（api.hpp:1641）发 O-RAN 前传；ru-emulator 反演 O-RU（oran.cpp:29 拆 eCPRI 头）回环验证。

## 4. 关键子系统深潜

### 4.1 LDPC 译码器与 ldpc2_* 模板分裂

LDPC2 用 C++ 模板做编译期代码生成。入口 ldpc2.cuh:32 `namespace ldpc2`、:35 `union half_word_t`。机制：

- **基图描述符**：ldpc2_bg_desc.hpp:303 `template<int BG> struct BG_desc` 把 5G NR BG1/BG2 提升尺寸/行度数做编译期常量（:38 `row_pair_index`、:177 `nzs_row_pair_index` 查 Tanner 拓扑）。
- **正交模板维度**：ldpc2_kernel.cuh:34-35 注释保留的 kernel 签名显示参数=LLR 类型×BG×Kb×Z×调度器×llr_loader；各维度独立成文件再组合：符号传播 ldpc2_sign.cuh:28 `sign_order_base`（:65/:116 LE/BE 特化）；min-sum 更新 ldpc2_min_sum_update_half_0.cuh:32（half2 swizzle 打包）；APP 寻址 ldpc2_app_address.cuh:54；C2V 存取 ldpc2_c2v.cuh:27（:56/:72 按 NUM_WORDS 特化）。
- **attic 遗留层**：422 文件（382 个 .cu）按 BG×Z×精度×寻址模式预生成的特化宿主。attic/ldpc2_reg.cuh:38 `launch_register_kernel` 经 cudaFuncSetAttribute（:69）预约动态共享内存后启动 `ldpc2_kernel<...>`（:79）。**fanIn=224 与 cuphy.h 并列第一**——旧路径仍被现役引用非死档案（ldpc2_shared.cuh 一支才是死代码）。

### 4.2 tensor_desc 与 nvlog

tensor_desc.hpp:42 `cuphyTensorDescriptor`（C 壳）；:148 起 `data_type_traits` 把 CUPHY_R_16I 萃取为 short（:155-157）。C++ RAII 面在 examples/common/cuphy.hpp:233 `class context`、:846 `tensor_desc`、:1537 `tensor_ref`。nvlog：nvlog.hpp:40 `nvlog_fmtlog_init` YAML 驱动 fmtlog 轮转（配置 cuPHY/nvlog/config/nvlog_config.yaml）；根路径从 CUBB_HOME 推导（nvlog.hpp:58-60）。

### 4.3 接收链算子

soft_demapper.cu:93-94 `soft_demapper_kernel`；ch_est_graph_mgr.cpp:24-33 用 `cuGraphAddKernelNode` 组装 **CUDA Graph**（非 TensorRT，见 §8）。

## 5. 构建与运行

- **LUT 头构建期生成（最大"文件不在仓内"陷阱）**：cuPHY/src/cuphy/CMakeLists.txt:33 `add_executable(genLUT ...)`、:39-43 五个 G_CRC/GOLD 产物头只在 build/LUTS——grep 仓内找不到属预期。
- **根序列**：CMakeLists.txt:307-308 aerial_common/cuPHY → :319 pyaerial → :327 cuMAC → :357-361 cuphydriver/cuphyl2adapter/scfl2adapter/cuphycontroller。
- **一键运行**：run_l1.sh:21 `export cuBB_SDK`；:85 拉起 `cuphycontroller_scf`；:22 `CUDA_DEVICE_MAX_CONNECTIONS=8`；:134 钉版 **MPS 与 green contexts 互斥**。
- **cubb_scripts**：README.md:5 指向 install/（当前仅 DGX Spark）；autoconfig/auto_AllConfig.py:19 聚合三方配置；auto_lp.py 吃 launch pattern 模板。
- **特例**：cuMAC-CP/CMakeLists.txt:33-34 固定 `-O0 -g` 属预期（AGENTS.md 钉版）。

## 6. 测试体系（三层）

1. **cuPHY 算子级**：cuphy_ex_ldpc.cpp:568 最简调用教学；HDF5 向量回放读 examples/common/hdf5hpp.hpp:32 `hdf5_native_type`。test_ldpc_band_decoder_gates.cpp:20-26 钉版 **Kb==22 是输出缓冲安全前置条件**（kernel 写死 22 words/warp）。util/ldpc/ldpc2_decoder_bands.yaml:18-24 自澄清是**扫描清单非能力注册表**——能力由运行时 can_decode_config() 判定，C++ 不读它。
2. **组件级**：testMAC 是 L2 替身——main.cpp:418 `load_launch_pattern`；fapi_handler.cpp:28-32 单例；launch_pattern.cpp:2133 多线程解析骨架；traffic_pattern/POC2_101_101a.json:2 `sequence` 定义时隙-PRB 剧本；dlc_test_bench 以 pcap 比对回放。
3. **系统级**：testBenches——gpu3GPPChan 在 GPU 跑 3GPP 衰落（src/fading_chan.cu:24）；perf 做吞吐/时延/CI 门禁；phase4_test_scripts 分步运行与后处理。

## 7. 新人上手路径（tour 16 步）

- **第一周 API 面**：T01 cuphy.h → T02 tensor_desc/cuphy.hpp → T13 examples 跑通最小例。
- **第二周算法**：T03 ldpc2.cuh:32 → T04 模板分裂族 → T15 attic 考古（懂 attic 才懂模板分裂优化的原始问题）→ T05 接收链 → T06 nvlog。
- **第三周控制面**：T09 slot_command.hpp:1990（先于一切）→ T08 controller/driver → T10 FAPI 与前传 → T07 cuMAC。
- **第四周生态**：T11 pyaerial → T12 MATLAB 参考（nrSimulator.m:53、Varray.m:24）→ T14 testMAC/ru-emulator/testBenches → T16 构建收尾。

## 8. 常见坑与勘误（源码核实）

1. **ch_est_graph_mgr 不是 TensorRT**：图谱 tour 摘要称"TensorRT 图引擎"，实际全是 CUDA Graph driver API（ch_est_graph_mgr.cpp:24-38）；真 TRT 在 trt_engine/trt_engine.hpp:43（`trtLogger` 实现 nvinfer1::ILogger），API 是 cuphy.h:2116 `cuphySetupTrtEngine`。
2. **pyaerial Demapper 是别名**：demapper.py:26 类名 `ModulationMapper`，:240 `Demapper = ModulationMapper`——搜 "class Demapper" 搜不到。
3. **scf_5g_fapi.h 纯 C 声明头**：131 typedef 零实现，GNU 零长数组尾随 payload 惯用法密集。
4. **attic 生死混合**：ldpc2_reg.cuh fanIn=224 活跃，ldpc2_shared.cuh 死代码——删改前逐支核实。
5. **README 与脚本脱节**：dlc_test_bench 的 README_run_dlc_tests.md:18 写 `run_dlc_tests.sh`，实际脚本名不同，按语义对应。
6. **遗留引用**：testBenches/perf/perf_func.sh 引用的 update_yaml.py/perf_yaml/ 已不存在；perf/measure/{FDD,TDD}/configure_debug.py:46/48 的 `_debug_mode_extensions` 全仓缺失。
7. **YAML 方向陷阱**：cubb_scripts/launch_pattern_nrSim.yaml:32-45 是 auto_lp.py 输入模板非加载配置；5GModel 的 cfg_HARQ_DLMIX_list.yaml 引用的槽位 yaml 不在仓内（CI 生成）。
8. **tree-sitter 盲区**：.cuh/.cu 函数体零提取（multiCellSrsScheduler.cu 等）、scf_5g_fapi_uci_config_parser.hpp 整文件 #ifdef 块——图谱粒度偏粗，以源码为准。
