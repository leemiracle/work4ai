# 讲透 TorchFort（NVIDIA）

> NVIDIA TorchFort——**PyTorch 分布式训练容错库（C/C++/Fortran 三语）**：C API 三头（torchfort.h/rl/enums+config.h.in 模板）+internal RL 核心 25 头（ppo/td3/sac/ddpg 四算法+model_wrapper+replay buffer+RunningNormalizer）+csrc 实现 25 件（损失/调度器/模型工厂）+torchfort_m.F90（bind(c) 反向依赖）+cart_pole 全栈示例（cpp+python pybind11 桥）+tests 三群。

## 全链状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| understand 图谱 | ✅ 2026-11-17 | 仓内 `.understand-anything/knowledge-graph.json`：**336n/650e/8 层/9 步 tour**，双 validate 0/0，fingerprints 177@43a28459 |
| onboarding | ✅ 2026-11-17 | `onboarding/ONBOARDING.md`（8 节 5999 字不计空格，70 锚） |
| explain 6 篇 | ✅ 2026-11-17 | `explain/01-06` 合计 **24061 字符**，189 锚（六节全检 6/6；写手死于终验锚修期，产物全落盘主会话直验通过） |

## 战况（20 批 24 件）

scanner 对 C 系全空实证——292 条 imports 全为 worker 源码重扫（/tmp/tf_rescan.py 含 include 目录表+basename 兜底）；跨语言依赖捕获（python→pybind11 cpp/F90 use torchfort/F90→torchfort.h bind(c) 反向）；merge 4 条悬空规范化回补。

## 甄别精选（源码级实证）

1. **`CMAKE_Fortrain_COMPILER_ID` 拼写笔误**——根 CMakeLists 的 GNU 分支永不生效
2. **ppo.h 注释钉版 stable-baselines 勘误**：torch.min 应为 torch.minimum
3. **base_loss.h 真实自 include**（靠 pragma once 化解）；exceptions.h 反向 include 公共头取枚举
4. PER 权重"必须全局最小归一化"学术约束写在代码注释；RunningNormalizer return 归一化保均值设计动机
5. bind(c) 三语闭环：F90 torchfort_m ↔ torchfort.h；train.f90 use torchfort ↔ simulation.f90
6. cart_pole 跨语言链：visualize.py→py_env.cpp（PyEnvironments pybind11 模块）

## 分层速览（8 层，177 文件节点）

治理 CI(13) → C API(5) → internal RL 核心(25) → csrc 实现(25) → Fortran+Python 侧(2) → examples(29) → tests 三群(43) → docs(14)

*2026-11-17 · cuda-stack-第七轮会话（舰队 · 三连 IX 终局）*
