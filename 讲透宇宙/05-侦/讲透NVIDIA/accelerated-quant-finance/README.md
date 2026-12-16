# 讲透 accelerated-quant-finance（NVIDIA）

> NVIDIA accelerated-quant-finance——**ISO C++ 标准并行（stdpar）量化金融双示例**：Black-Scholes 三维期权网格（87³ 波动率×到期×价差，CPU OpenMP 基线 vs stdpar 版对照）+Gamma-Theta P&L 路径模拟（几何布朗运动）；nvc++ -fast -mp -std=c++20 双开关编译。

## 全链状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| understand 图谱 | ✅ 2026-11-18 | 仓内 `.understand-anything/knowledge-graph.json`：**34n/60e/2 层/7 步 tour**，双 validate 0/0，fingerprints 12@119e4f2d |
| README（自含微仓口径） | ✅ 2026-11-18 | 本文件（12 文件微仓） |

## 甄别精选（源码级实证）

1. **scanner 引号 include 全漏**（6 条重扫补齐：BSM→greek 链/helper_cuda 条件包含）
2. GREEK 六枚举（PREM/DELTA/GAMMA/VEGA/VANNA/VOL…）；normCDF/normPDF 数值近似
3. CPU 基线（OpenMP parallel for）vs stdpar 双版本对照教学
4. Dockerfile nvhpc:23.11-devel-cuda_multi；helper_cuda/string 为 CUDA Samples vendored

## 分层速览（2 层，12 文件节点）

量化模型双示例(7) → 构建与文档(5)

*2026-11-18 · cuda-stack-第七轮会话（舰队 · 双微仓 XI）*
