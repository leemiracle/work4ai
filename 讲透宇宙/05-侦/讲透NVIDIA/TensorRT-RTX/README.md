# 讲透 TensorRT-RTX（NVIDIA）

> NVIDIA TensorRT-RTX——**RTX 平台 TRT 运行时+flux 演示+managed weights**：VMM 块池（[x][xx][xxxxx] 边界切分）+pinned 双阶段缓存+调度器 8 执行类/3 dataclass+ModelRegistry 四表 fail-fast+Pipeline ABC max-workspace 策略+flux1.dev FluxPipeline 1111 行+flux2 原生 DSL（28 助手）双步 FP8 编译+PathManager lean/full 清理+samples C++/Python 对等三件套。

## 全链状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| understand 图谱 | ✅ 2026-11-17 | 仓内 `.understand-anything/knowledge-graph.json`：**307n/402e/6 层/9 步 tour**，双 validate 0/0，fingerprints 95@cbffacf0 |
| onboarding | ✅ 2026-11-17 | `onboarding/ONBOARDING.md`（8 节 5499 字不计空格，79 锚） |
| explain 6 篇 | ✅ 2026-11-17 | `explain/01-06` 合计 **25398 字符**，474 锚（全形式锚界内终验 0 坏） |

## 战况（11 批 14 件，跨 1308 一次+1302 两次零损失）

批 worker 自纠三处（8 条裸路径补 file: 前缀/step 节点 type 对齐白名单/typo 字段剔除）；samples .cpp #include 全为 SDK 头（零项目内引用实证）；两本 notebook cell 级解析入图（33/27 cells）。

## 甄别精选（源码级实证）

1. **engine_metadata.py:58 双分支同值死参数**+`is_compatible_with` 全仓无调用方
2. **model_registry.py:281 onnx_path 恒 None**——本地 ONNX 死路
3. **managed_weights 默认 manifest 名（.bin.json）不在 PathManager sidecar 枚举内**——清理死角
4. pipeline.py:94 assert 缺 f 前缀；base_model.py:20 绝对导入依赖 sys.path 注入
5. VMM 块池 [x][xx][xxxxx] 三档边界切分；pinned 双阶段缓存；ModelRegistry 四表 fail-fast
6. flux2 双步编译：torch.export→dynamo.compile；flux_network 28 助手 DSL
7. PathManager `.cache_state.json` 累积记账+lean 差集清算+shape_mode 感知 ONNX 保留

## 分层速览（6 层，95 文件节点）

治理 CI(14) → flux1.dev(15) → flux2+utils(16) → managed_weights 内核 → samples(16) → 测试(27)

*2026-11-17 · cuda-stack-第七轮会话（舰队 · 双仓 VIII 终局）*
