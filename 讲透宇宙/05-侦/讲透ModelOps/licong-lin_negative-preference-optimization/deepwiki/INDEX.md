# DeepWiki 索引 — licong-lin/negative-preference-optimization

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-28
> 结构 19 页 · 全文 122001 字符

- [1 Overview](1-overview.md)
  - [1.1 Research Background and Motivation](1.1-research-background-and-motivation.md)
  - [1.2 Repository Structure and Getting Started](1.2-repository-structure-and-getting-started.md)
- [2 TOFU LLM Unlearning Pipeline](2-tofu-llm-unlearning-pipeline.md)
  - [2.1 Fine-Tuning the Base Model](2.1-fine-tuning-the-base-model.md)
  - [2.2 Unlearning with NPO and Other Loss Functions](2.2-unlearning-with-npo-and-other-loss-functions.md)
  - [2.3 Retraining Baseline](2.3-retraining-baseline.md)
  - [2.4 Data Module and Dataset Classes](2.4-data-module-and-dataset-classes.md)
- [3 TOFU Dataset and Evaluation](3-tofu-dataset-and-evaluation.md)
  - [3.1 TOFU Dataset Splits and Structure](3.1-tofu-dataset-splits-and-structure.md)
  - [3.2 Evaluation Scripts and Metrics](3.2-evaluation-scripts-and-metrics.md)
  - [3.3 Aggregate Metrics: Model Utility and Forget Quality](3.3-aggregate-metrics-model-utility-and-forget-quality.md)
- [4 Synthetic Experiments](4-synthetic-experiments.md)
  - [4.1 Synthetic Data Generation](4.1-synthetic-data-generation.md)
  - [4.2 Random Feature Model and Unlearning Algorithms](4.2-random-feature-model-and-unlearning-algorithms.md)
- [5 Configuration and Infrastructure](5-configuration-and-infrastructure.md)
  - [5.1 Hydra Configuration Files](5.1-hydra-configuration-files.md)
  - [5.2 DeepSpeed and Distributed Training](5.2-deepspeed-and-distributed-training.md)
- [6 Glossary](6-glossary.md)
