# DeepWiki 索引 — mit-han-lab/sparserefine

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-22
> 结构 21 页 · 全文 175815 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started](1.1-getting-started.md)
  - [1.2 End-to-End Training Flow](1.2-end-to-end-training-flow.md)
- [2 Model Architecture](2-model-architecture.md)
  - [2.1 Selectors](2.1-selectors.md)
  - [2.2 Featurizers](2.2-featurizers.md)
  - [2.3 Sparse Backbone](2.3-sparse-backbone.md)
  - [2.4 Ensemblers](2.4-ensemblers.md)
- [3 Data Pipeline](3-data-pipeline.md)
  - [3.1 Cityscapes Dataset](3.1-cityscapes-dataset.md)
  - [3.2 Transforms and Augmentation](3.2-transforms-and-augmentation.md)
  - [3.3 DataModule and Loaders](3.3-datamodule-and-loaders.md)
- [4 Training System](4-training-system.md)
  - [4.1 ModelModule (LightningModule)](4.1-modelmodule-lightningmodule.md)
  - [4.2 Losses](4.2-losses.md)
  - [4.3 Metrics](4.3-metrics.md)
  - [4.4 Trainer, Callbacks and Loggers](4.4-trainer-callbacks-and-loggers.md)
- [5 Configuration System](5-configuration-system.md)
  - [5.1 Config Groups and Composition](5.1-config-groups-and-composition.md)
  - [5.2 Experiment Configs per Baseline](5.2-experiment-configs-per-baseline.md)
- [6 Glossary](6-glossary.md)

## 附：结构清单外的页
- [Sparse Backend Wrapper](x1-sparse-backend-wrapper.md)
- [TorchSparseUNet and Table Modules](x2-torchsparseunet-and-table-modules.md)
