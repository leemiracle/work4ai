# 讲透 tensorflow（队列 driver #12 · 2026-11-21~22）

> tensorflow/tensorflow @a3009728（2026-11-17）· 201610★ · 深度学习框架（python API 层+dtensor C++ 核心图谱）
> understand 全链：图谱在仓内 `.understand-anything/knowledge-graph.json`

## 状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| 裁剪 | ✅ 38520→2084 文件（C++ core/lite/compiler/third_party 35617 裁掉——python API+dtensor 核心不可再裁） | `.understandignore` |
| prepare | ✅ 85 批/2084 文件 | batches.json |
| 批分析 | ✅ 25 组 worker（**81 fn:/cls: 污染节点+129 stale 边端点收官修复**） | 85 批产物 |
| merge | ✅ 7921n/22286e 零 drop（**队列第二大图谱**） | assembled-graph.json |
| layers/tour | ✅ 16 层/16 步/2118 全覆盖 | layers.json/tour.json |
| finalize | ✅ 双 validator 0/0+fingerprints 2084@a3009728 | knowledge-graph.json |
| onboarding | ✅ 8 节 12614 字符/100 锚 | onboarding/ONBOARDING.md |
| explain | ✅ 12 篇 57241 字符/531 锚 | explain/01-12 |
| **能力卡** | ✅ CAPABILITY 22 条（a6/b5/c3/d3/e5）+9/10 直列 6 | CAPABILITY.md+CAPABILITY-SKILL-CANDIDATES.md |

## 勘误清单（精选）

1. **docstring 误写双例**：take_op.py:15 写 skip（三重证据实为 take）/directed_interleave_op.py:15 写 shuffle——模块 docstring 与函数名交叉验证法
2. **同名异文件三层错位**：TPUEmbeddingV2 类住在 v3.py:498（v2 文件装无版本号 TPUEmbedding）/debug_mnist 二进制实为 v1.py/CodeGenerator 两语义（AST→源码 vs 随机 fuzz）
3. **training_lib 是 import 别名非文件**（training_v1.py:45——按文件名搜必扑空）；def_function.py 28 行壳→tf.function 真身 polymorphic_function.py:453
4. **v1 幽灵 pass flag**：-dtensor-layout-propagation OSS 全仓零定义（仅 v2 在 Passes.td:150），4 lit 测试仍引用
5. **pass 实现位置与文件名不符**：decompose-controlflow 实在 merge_clusters.cc:633/659；collective_lowering 在 mlir/utils/ 非根
6. **CI lockfile 悬空**：7 个中 4 不存在（3_9 已删+容器目录移除）
7. **口径修正族**：46 头 68 类非"22 派生"/280 注册拆 273 活跃+7 死/workspace2 实 724 非 474/Analyzer 实 5 非 4
8. keras 遗留镜像五重证据链（整个 keras 树=待删快照，现行在 keras-team/keras）；copybara 双后端（USE_OSS 零消费者+raise ImportError 占位桩）

## 深读发现精选

- **fast_module_type 手搓 PyTypeObject**（Py_GIL_DISABLED 80/56 字节布局切换+opaque_base_fields 预留）
- **运行期 __bases__ 注入继承反转**（Model(base_layer.Layer)+Functional(training_lib.Model)——Model.__new__ 换类粘合）
- **QUARANTINED 围栏 shim**（37 行壳圈禁遗留 API，16 消费者零改动）
- **lazy_loader 42 处解环**+RegisterGradient 382 处副作用注册
- **dtensor SPMD 四段编译线**（46 expander→mlir 43 tablegen pass→addPass 48）
- **namedtuple 等值陷阱 live 验证**（Symbol==Literal True 且 hash 同——dict 键碰撞坐实）
