# 讲透 aerial-cuda-accelerated-ran

> NVIDIA aerial（CUDA 加速 5G RAN 软件栈）知识库。NVIDIA org 638 仓 understand 队列产物（2026-11-19~20，kylin-fusion-search 会话认领）。

## 全链状态

| 阶段 | 状态 |
|---|---|
| understand 图谱 | ✅ **12341 节点 / 19794 边 / 13 层 / 16 步 tour**，双 validator 0 issues 0 warnings（内置+独立 cjs），fingerprints 3990 文件基线@4f65f97c（图谱在仓内 `.understand-anything/knowledge-graph.json`）——**舰队/会话史上最大图谱**（258 批/3990 文件） |
| ONBOARDING | ✅ 5998 不计空格字符 8 节 60 锚（主会话独立抽验 12/12；含新甄别 ch_est 双引擎）`onboarding/ONBOARDING.md` |
| explain | ✅ 12 篇合计 **56769 字符 / 387 唯一锚**，全量终验 0 真坏（4 假阳人工归位：行内容逐字吻合；1 文件名简写已改全路径）`explain/` |

## 仓库一句话

NVIDIA aerial——GPU 加速 5G RAN 全栈参考实现：**cuPHY**（L1 物理：LDPC 译码 ldpc2_* 模板族/信道估计双引擎/MMSE 均衡/软解调/tensor_desc 统一张量抽象/nvlog 日志框架）+ **cuMAC**（上行调度与矩阵算力，4T4R/64T64R+ML 强化学习示例）+ **cuPHY-CP**（控制面：FAPI 适配/slot_command 时隙协议/O-RAN 前传驱动/nvIPC）+ **pyaerial**（pybind11 Python 门面+算法包+notebooks）+ **5GModel**（MATLAB 黄金参考模型）+ **testBenches**（gpu3GPPChan 信道仿真+perf 基床）。cuBB 一键部署脚本族收口。

## 勘误与甄别清单（源码级实证）

1. **attic 422 特化宿主双死亡**（explain 04 实证）：`CUPHY_LDPC_INCLUDE_ALL_LIFTING`/`CUPHY_LDPC_INCLUDE_LEVEL` 全仓 cmake/CMakeLists/CMakePresets **无任何定义点**——`#if` 恒假，全部编译成返回 NOT_SUPPORTED 的空壳；且 attic 目录不在任何 add_subdirectory 链上（其 CMakeLists.txt 只是 SRCS 清单）。读构建系统勿被 attic 的 CMakeLists 误导。
2. **ch_est 双引擎甄别**（ONBOARDING 钉版）：`ch_est_graph_mgr.cpp` 是 **CUDA Graph driver API**（`cuGraphAddKernelNode`）非 TensorRT；真 TRT 集成=接口三件 IModule/IStream/IGraph_mgr + `trtengine_chest.hpp`（二级 phase 三节点 Pre→TrtEngine→Post）+ `trt_engine/trt_engine.hpp:43` trtLogger。
3. **nrLDPC_templates.cuh 两份分叉拷贝**（error_correction/ 与 util/ldpc/ 内容不同）；nvlog.hpp 同名异构双份（nvlog 正式版 vs e3agent-standalone 70 行极简版）。
4. **ldpc2_kernel.cuh 整文件 76 行全注释**——泛型 kernel 蓝图试过又放弃的活证据。
5. **G_CRC_\*/GOLD_\* LUT 头是构建期生成物**（`cuPHY/src/cuphy/CMakeLists.txt:33` genLUT → ${CMAKE_CURRENT_BINARY_DIR}/LUTS），仓内不存在——静态索引悬空属预期。
6. **cuMAC-CP 固定 `-O0 -g` 是预期**（`cuMAC-CP/AGENTS.md:78` 注释钉版）勿"修复"。
7. **`ldpc2_decoder_bands.yaml` 命名陷阱**（文件头自澄清）：扫描范围清单非能力注册表，C++ 不读，唯一消费者 llr_check_sweep.py。
8. **Kb==22 是输出缓冲安全前置条件**（test_ldpc_band_decoder_gates.cpp:22-28 契约注释）。
9. **ILLA 四级阶梯默认停第三级有实证注释**（la_env_config.yaml:96-99：第四级与 OLLA 叠用重复计数漏零、损失两位数百分比频谱效率）。
10. **方向陷阱**：`cubb_scripts/launch_pattern_nrSim.yaml` 是 auto_lp.py 的输入模板非被加载配置；dlc_test_bench README 与实际脚本名脱节。
11. pyaerial **Demapper = ModulationMapper 别名**（demapper.py 末行）；channel_api_ref.py 属性名是 Python snake_case 非 C++ 字段名。
12. 悬空引用族（历史遗留，均不发边）：cfg_HARQ DLMIX 34+ULMIX 12 槽位文件、update_yaml.py/perf_yaml、nv_ipc_config.h、`_debug_mode_extensions`。

## 语言盲区钉版（C++/CUDA 深水区谱系）

- **.cu/.cuh tree-sitter 全盲**（multiCellSrsScheduler.cu/multiCellUeSelection.cuh 实证）——kernel 与 host 函数全靠源码手补；4k 行大 .cu 逐 kernel 抽验
- **纯 C 声明头零提取**（scf_5g_fapi.h 610 行结构性盲区，含零长数组尾随 payload 惯用法）
- **条件编译块**：`#ifdef SCF_FAPI_10_04` 整文件包裹（uci_config_parser）/`CUPHY_LDPC_INCLUDE_ALL_LIFTING` 宏门控
- **前置声明甄别**（prach_offload_reconfig.hpp 类体只声明 Cell/Mutex——不建误节点）
- **Python notebook 魔法行剥离后 ast 重扫**救回 8 簿 aerial.* 导入
- **LDPC 重载族规范**：同名函数 ID 碰撞由类节点承载（OSMO/Vela 先例镜像）

## 工程坑钉版（本仓新三条）

- **1308 墙杀组 2 于 11 篇中途**：死前 4 篇（07-10）盘上验收采纳（锚抽验全过），缺的 11/12 由主会话亲笔补写——「每写完一篇立即落盘」+盘上独立验收=零最终损失（1308 处置三步第 N 次验证）
- **裸 basename 锚大碰撞假阳性**：`__init__.py:18`/`main.cpp:418` 类锚终验先 basename 消歧再判死，行内容逐字比对才是终判（4 假阳全此口径救回）
- **pagerank 枢纽谱预产**=explain 选题的科学依据（top40 覆盖率 40/40 成为 tour 验收指标）
