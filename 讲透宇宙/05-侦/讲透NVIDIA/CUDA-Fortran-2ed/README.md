# 讲透 CUDA-Fortran-2ed

> 《CUDA Fortran for Scientists and Engineers, Best Practices for Efficient CUDA Fortran Programming, Second Edition (2024)》配套源码知识库。NVIDIA org 638 仓 understand 队列产物（2026-11-10，kylin-fusion-search 会话认领）。

## 全链状态

| 阶段 | 状态 |
|---|---|
| understand 图谱 | ✅ 380 节点 / 473 边 / 16 层 / 16 步 tour，双 validator 0 issues 0 warnings，fingerprints 173 文件基线@2f1cc859（图谱在仓内 `.understand-anything/knowledge-graph.json`） |
| ONBOARDING | ✅ 10313 不计空格字符 8 节 47 锚（主会话抽验 3/3 命中）`onboarding/ONBOARDING.md` |
| explain | ✅ 6 篇小仓从简档 14656 字符 183 锚（worker 全量回验+主会话抽验语义反转发现坐实）`explain/` |

## 仓库一句话

书配代码仓：12 章（code/ch01-ch12）自包含 CUDA Fortran 示例，每章独立 Makefile（nvfortran/pgnvfortran 工具链，-gpu=cc80/cc90 双档），从设备管理/线程模型一路演进到多 GPU/MPI、FFT 谱方法与光线追踪综合项目。

## 勘误与甄别清单（源码级实证）

1. **rgb_m.F90 语义反转笔误（书源码 bug）**：`r3DivRgb`（rgb_m.F90:105-109）函数体实算 `rgb/r3`、`r3MinusRgb`（:151-155）实算 `rgb−r3`——除/减不可交换故语义与函数名承诺相反，疑复制粘贴笔误；ch12 全 grep 无 r3 在前的调用方，书内构建永不触发（乘/加版同款写法因可交换无恙）。
2. **precision_m 同名 module 四处定义**（ch01/ch09/ch10/ch11）——按目录消歧，各章 Makefile 只编本目录副本（铁证）；图谱同名 module 边按目录归位。
3. **ch12 `use rgbCUDA/rgbHost` 实指 rgb_m.F90 单文件**——module 名经 `#ifdef _CUDA` 宏二选一（rgb_m.F90:1-6 续行定义），Makefile 的 rgb_m.host.o/rgb_m.cuda.o 双编译互证；14 条 use 边收敛到同一目标。
4. **testCompact.cuf 按 Makefile 双目标同时链接 compact_m 与 compactOpt_m 两个同名 module 实现**——两条 imports 边均真实。
5. **scanner 对 Fortran 全盲（方法学）**：prepare 实测 importMap 0/173 文件 0 边；全图 51 条跨文件 use 边全部 worker 手扫（批 1-4 段 5 条+批 5-7 段 46 条），逐条磁盘验证。
6. **ch01-ch05 示例全部 module+program 同文件自包含**——无跨文件 use 属书仓结构预期，非漏扫；全仓 include=0。
7. **ch12 = Ray-Tracing-in-One-Weekend 式增量系列**：每文件各自定义 `module rayTracing` 并在 program 内 use（自引用不建边），系列互不引用。
8. **Makefile~ 为编辑器备份**（diff 仅 MPI_DIR 全路径差异）——建 file 节点+1 条派生边，非构建入口。
9. **工具链档位**：swap.cuf 目标 sm90（-gpu=cc90 集群特性）、parallelismPipeline sm80——书示例分架构双档。
10. ONBOARDING 写作期另有六处 README 实测勘误（见 onboarding/ONBOARDING.md §注）。

## 语言盲区钉版（供后续 Fortran 仓复用）

tree-sitter 无 Fortran 支持：module→`class:` 节点、subroutine/function→`function:` 节点均手扫；`use modname`（大小写不敏感）+ `include 'file'` 是仅有的两类文件级依赖；`attributes(global)`/`!$acc`/`!$cuf` 指令不建边。
