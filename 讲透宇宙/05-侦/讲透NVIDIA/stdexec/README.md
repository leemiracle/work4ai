# 讲透 NVIDIA/stdexec

stdexec——C++26 `std::execution`（P2300 senders/receivers）参考实现的知识库产物索引。三库一体：`stdexec`（协议核心）/`exec`（工程实用层）/`nvexec`（CUDA 流后端）+ asioexec/tbbexec/execpools 弃用垫片。

- 仓库本地路径：`/usr-data/data2/repos/agent-repos/NVIDIA/stdexec`
- 图谱：仓内 `.understand-anything/knowledge-graph.json`

## 产物状态表

| 产物 | 状态 | 规模/位置 | 备注 |
|---|---|---|---|
| DeepWiki | 未做 | — | 本轮图谱直达（NVIDIA 线按需补） |
| understand 图谱 | ✅ 完成 | 836 节点 / 2449 边 / 12 层 / 14 步 tour / validator 0 issues / fingerprints 512 文件 @ `7b0141db`（2026-11-12） | commit 7b0141dbef56e8eff8bd6e3f0165a5792187a8d6（2026-09-30） |
| NOTES-DIGEST | ✅ 完成 | 8 条甄别笔记，仓内 `.understand-anything/NOTES-DIGEST.md` | 重模板零提取/静态断言伪类甄别实录 |
| ONBOARDING | ✅ 完成 | `onboarding/ONBOARDING.md`，8 节，11918 字符（不计空格），唯一验证行号锚 94 | 全锚点脚本核验（BAD=0） |
| explain 系列 | ✅ 完成 | `explain/` 4 篇（01 核心抽象 / 02 算法与调度器 / 03 nvexec CUDA 与桥接 / 04 测试体系与 __detail），每篇 2557-3109 字符、六节结构、唯一行号锚 16/26/18/17 | 行号锚逐条对源码验证 |
| README（本文件） | ✅ 完成 | 状态表 + 勘误 8 条 | — |

## 源码级勘误与钉版（8 条，全部源码实证）

1. **`examples/hello_world.cpp` 不打印 "hello world"**。`:31-33` 是 when_all 三个平方数、`:36` sync_wait、`:38` 注释明写 `// prints "0 1 4"`；`:24` 用的是新 API `stdexec::get_parallel_scheduler()`。图谱摘要"sync_wait(schedule|then) 打印 hello world"是旧版残留——教学引用时别再当"hello world 文案"讲。
2. **`on` 并未弃用**。`include/stdexec/__detail/__on.hpp:374` 是现役 `inline constexpr on_t on{}`，`:79-81` 显示新语义 = starts_on+continues_on 组合并注入 `get_start_scheduler` 环境（"跑完回起始调度器"）；图谱摘要"on 已弃用被 starts_on/continues_on 取代"混淆了 P2300 历史演进与当前源码。真正弃用的更名族在 `__deprecations.hpp:25-48`：`start_on_t`→`starts_on_t`、`in_place_stop_token`→`inplace_stop_token`、`empty_env`→`env<>`。
3. **`exec::get_parallel_scheduler` 本身已弃用**。`include/exec/system_context.hpp:36-37` 标注 deprecated，转发到 `stdexec::get_parallel_scheduler`——系统级并行入口已从 exec 命名空间下沉到 stdexec 主命名空间（C++26 std::execution 对齐）。
4. **静态断言消息伪类型**。`include/exec/static_thread_pool.hpp:76-80` 的 `CANNOT_DISPATCH_THE_BULK/ITERATE_ALGORITHM_*` 与 `include/exec/thread_pool_base.hpp:52` 的 `CANNOT_DISPATCH_BULK_*` 是把编译错误变成可读类型名的伪类，无定义体、无成员——tree-sitter 会把它们提取成假类（NOTES-DIGEST 8 条甄别实录，图谱已剔除），人读时也别去找实现。
5. **execpools/、asioexec/、tbbexec/ 三目录是纯弃用垫片**。`include/execpools/asio/asio_thread_pool.hpp:23-35` 与 `include/asioexec/use_sender.hpp:25-35` 均为 `#warning`+`[[deprecated]]` 重定向层，活代码在 `exec/asio/`、`exec/tbb/` 等新家——从垫片文件读起会得出"这里有个线程池实现"的错误结论。
6. **tree-sitter 对重模板 C++ 大面积零提取**。`__meta.hpp`（1119 行类型级函数库）、`__any.hpp`（2271 行手写类型擦除）、`sequence_senders.hpp`、`bwos_lifo_queue.hpp` 等头文件符号提取为零，图谱语义靠 include 边与文件名锚定（NOTES-DIGEST）；全仓 `#include` 实测 1685 条（include/+src 639、test 881、examples 165），图谱 imports 边以流水线 1126 条手扫 include 记录为准回填——引用图谱边数时注意口径。
7. **全库唯一 .cpp 是刻意的**。`src/parallel_scheduler/parallel_scheduler.cpp` 仅 18 行，`:17` 把 `STDEXEC_PARALLEL_SCHEDULER_INLINE` 置空以集中实例化默认后端——这不是"遗漏头文件化"，而是控制头文件库代码体积的编译单元锚点。
8. **split 与 ensure_started 的差异以 shared.hpp 头注释为准**。`include/exec/detail/shared.hpp:41-53` 明文：split 惰性连接（首个订阅才 start、sender 可复制）、ensure_started 立即启动；`__shared_state` 公共件在 `:148-159`。两者对外 API（`exec/split.hpp:31/61`、`exec/ensure_started.hpp`）行为差异极易被讲反，引用时直接对这段注释。

## 其他钉版要点

- **三库分层读法**：协议宪法（`include/stdexec/execution.hpp`，96 行装配头，fanIn=194）→ 工程层（`include/exec/`：async_scope/split/序列/task 协程/io_uring 1363 行/windows 1035 行）→ CUDA 层（`include/nvexec/stream_context.cuh`，203 行 22 include 总装）。
- **体量双巨头**：`__any.hpp` 2271 行（类型擦除）与 `static_thread_pool.hpp` 1882 行（BWOS 池）是全库最大两文件，均在图谱 tour 步 9/10。
- **Relacy 测试区** `test/rrd/` 六件（bwos/mpsc/scope/split/remote_poll/sync_wait）是无锁正确性的模型检查背书，README 57 行。
- **CI 矩阵**：gcc11-15 / llvm16-22 / NVHPC × 12 devcontainer（gcc11-cuda12.9 至 llvm22-cuda13.2、nvhpc26.1/26.3）——C++26 库的兼容性工程量可视。

## 产物目录

```
讲透NVIDIA/stdexec/
├── README.md            # 本文件
├── onboarding/
│   └── ONBOARDING.md    # 8 节导览（≥4000 字，行号锚 55+）
└── explain/             # 4 篇精讲（六节结构，每篇锚 15+）
    ├── 01-核心抽象sender-receiver.md
    ├── 02-算法与调度器.md
    ├── 03-nvexec-CUDA与桥接.md
    └── 04-测试体系与__detail.md
```
