# 讲透 fastai（fastai/fastai）

> PyTorch 快速训练框架：Learner 训练循环核心 + DataBlock 声明式数据管线 + Callback 事件协议 + vision/text/tabular/collab 四应用层 + nbdev 笔记本双源结构。
> 源仓：/usr-data/data2/repos/pytorch-landscape/repos/fastai @ 46231bdc

## 全链状态

| 阶段 | 状态 | 产物 |
|---|---|---|
| understand 图谱 | ✅ | 仓内 `.understand-anything/knowledge-graph.json`：1125 节点 / 2501 边 / 15 层 / 16 步 tour，validator 0 issues 0 warnings，fingerprints 234 文件基线 @46231bdc |
| onboarding | ✅ | `onboarding/ONBOARDING.md`（4817 不计空格字符，8 节，23 行号锚全源码核实） |
| explain | ✅ | `explain/` 6 篇（2227/2082/2220/2356/2537/2590 不计空格字符，六节结构，合计 14012 字符） |

## explain 索引

1. `01-learner-训练循环心脏.md` —— Learner 事件驱动 fit 链（fit→_with_events→_do_epoch）、_end_cleanup、GetAttr 委托
2. `02-torch-core-互操作基座.md` —— TensorBase 语义子类型系统、to_detach 卫生工具、fastcore 依赖边界
3. `03-data-管线与DataBlock.md` —— Datasets/TfmdDL/DataLoaders 三件套、after_item/after_batch 两级流水线、DataBlock DSL
4. `04-callback-协议与调度.md` —— Callback 五类属性协议、fit_one_cycle/lr_find 的 @patch 注入、tracker 早停
5. `05-vision-应用层全线.md` —— ImageDataLoaders 工厂、GPU 批级增强（affine 合并）、XResNet/DynamicUnet
6. `06-text-ULMFiT与tabular.md` —— LMDataLoader 拼流、AWD_LSTM drop_mult、TabularPandas procs、EmbeddingDotBias

## 分层结构（15 层速览）

L01 仓库门面与工程配置（29）· L02 fastai 基座 torch 互操作（9）· L03 模型构造与损失基元（8）· L04 训练核心 Learner/优化器/指标/解释（4）· L05 数据管线基座（8）· L06 回调体系核心（12）· L07 实验追踪与云平台回调（7）· L08 视觉应用层（9）· L09 文本应用层（8）· L10 表格/协同/医学（10）· L11 分布式与测试（2）· L12-L14 nbdev 源笔记本三段（8+33+29）· L15 教程示例与开发资产（65）

## 图谱甄别要点（工人实证）

- **nbdev 双源结构**：`nbs/*.ipynb` 是源正本，`fastai/*.py` 是导出产物（HEAD commit 即 re-export _modidx）；nbs→包内模块的 documents 边 40 条
- **@patch 模式**：大量"自由函数"实为注入 torch 类/Learner 的方法，图谱表现为 function 节点+related 边
- **encodes 类体外定义**：TypeDispatch 类型分派方法在类体外注册，tree-sitter 只见 `__init__`（API 面完整保留）
- **scanner notebook 批全空**：234 文件中 116 个 nbs 笔记本 import 提取全空，工人已手补 257 条 documents 边
- fastcore 是重依赖：L/TypeDispatch/@patch/Transform/GetAttr 原语均来自外部库，图内无其定义属预期

## 验收记录（2026-11-18）

- merge：31 分片全收，dangling drop 3 条（批内 2504→2501），imports recovery 0（工人预补齐）
- finalize：一次过，`validate: {totalNodes: 1125, totalEdges: 2501, totalLayers: 15, tourSteps: 16} issues=0 warnings=0`
- 锚终验：ONBOARDING+explain 共 74 个行号锚内容级抽验，0 坏（36+38 两轮，含类/函数定义文本匹配）
- 字数口径：不计空格总字符（explain 2000-3500/篇达标，onboarding 4817）
