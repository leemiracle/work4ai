# 讲透 accelerated-computing-hub（NVIDIA）

> NVIDIA 加速计算中心——**CUDA/C++ 教学仓六线**：cuda-cpp 三模块（基础执行模型→异步→内核；ach.h 头文件内嵌 main() 反常设计+Solutions 无防护 vs Sources 修复版对照教学）+accelerated-python（→SWE 浅水方程 81-87 有序案例）+stdpar（stdexec 钉 433dc54 防 nvc++ EDG 崩+GCC13 ranges vendor 10431 行）+fpe（**Ozaki 融合阶梯=.inc include 集合收敛，三变体差异仅两行**）+nvmath 八课+warp；brev Launchable 容器系统四级 dispatch+GTC 演讲实码+博客七步。

## 全链状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| understand 图谱 | ✅ 2026-11-18 | 仓内 `.understand-anything/knowledge-graph.json`：**993n/944e/14 层/16 步 tour**，双 validate 0/0，fingerprints 605@c16da250 |
| onboarding | ✅ 2026-11-18 | `onboarding/ONBOARDING.md`（8 节 7000 字不计空格，79 锚） |
| explain 6 篇 | ✅ 2026-11-18 | `explain/01-06` 合计 **19568 字符**，140 锚（40 锚两轮抽验修正 8 处行号） |

## 战况（49 批，双 worker 零损失）

**id 污染 30 处批量修复（NCCL 同型第三案**，含 3 处无扩展名路径漏网）+101 条 drop 边回补+2 缺失 file 节点补建——本仓是污染最重一例，修复脚本可复用。

## 甄别精选（源码级实证）

1. **Ozaki 融合阶梯独家发现**：2a/2b/2c 三变体差异仅两行——融合演化=.inc include 集合收敛；.inc 由 notebook `%%writefile` cell 7-12 生成
2. **ach.h 内嵌 main()**（:118-136）头文件即可执行的反常设计；练习桩不可编译 `...`（variance.cpp:6）与刻意 CPU median 对照
3. **Solutions 版无边界防护 vs Sources 修复版**——错误答案即教学素材；thrust::reduce 天然 race 检测器（ach.cuh:167-169）
4. **stdexec 钉 commit 433dc54 防 nvc++ 24.3 EDG catastrophic error**（docker-recipe.py:18-24）+ranges vendor 10431 行（:91）
5. **SWE timings.json 依赖链**：81-86 写/87 读——测试必须按序；swe_core.py 747 行 PDE 框架
6. brev 四级 dispatch（entrypoint.bash:123-129→gosu→-user→generate-settings）+CUB<200800 垫片三级演化
7. ach.py 每章复制模板（01.04≡02.02 逐字节 md5）；solutions/swe_* 四件 symlink；UG 目录漏列 cuda.core/cccl.parallel 两长教程

## 分层速览（14 层，605 文件节点）

治理 CI(26) → brev(30) → cuda-cpp 三模块(79/61/79) → accelerated-python(87) → stdpar(65) → fpe(60) → nvmath(22) → warp(16) → User Guide(16) → GTC(18) → 博客(13) → 部署文档(3)

*2026-11-18 · cuda-stack-第七轮会话（舰队 · 冻结窗前收官）*
