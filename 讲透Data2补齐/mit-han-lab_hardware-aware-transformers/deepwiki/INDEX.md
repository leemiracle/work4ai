# DeepWiki 索引 — mit-han-lab/hardware-aware-transformers

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-22
> 结构 21 页 · 全文 141096 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started](1.1-getting-started.md)
  - [1.2 Repository Structure](1.2-repository-structure.md)
- [2 Core Architecture: SuperTransformer](2-core-architecture-supertransformer.md)
  - [2.1 TransformerSuper Model](2.1-transformersuper-model.md)
  - [2.2 Super Modules](2.2-super-modules.md)
  - [2.3 Search Space Configuration](2.3-search-space-configuration.md)
- [3 Training Pipeline](3-training-pipeline.md)
  - [3.1 train.py: SuperTransformer and SubTransformer Training](3.1-train.py-supertransformer-and-subtransformer-training.md)
  - [3.2 Fairseq Framework Internals](3.2-fairseq-framework-internals.md)
  - [3.3 Checkpoint Management](3.3-checkpoint-management.md)
- [4 Latency Modeling](4-latency-modeling.md)
  - [4.1 Latency Dataset Generation](4.1-latency-dataset-generation.md)
  - [4.2 Latency Predictor Training](4.2-latency-predictor-training.md)
- [5 Evolutionary Architecture Search](5-evolutionary-architecture-search.md)
  - [5.1 evo_search.py and the Evolution Algorithm](5.1-evo-search.py-and-the-evolution-algorithm.md)
  - [5.2 Pre-Searched SubTransformer Configurations](5.2-pre-searched-subtransformer-configurations.md)
- [6 Dataset Configurations and Evaluation](6-dataset-configurations-and-evaluation.md)
  - [6.1 WMT Datasets (En-De and En-Fr)](6.1-wmt-datasets-en-de-and-en-fr.md)
  - [6.2 WMT'19 En-De and IWSLT'14 De-En Datasets](6.2-wmt-19-en-de-and-iwslt-14-de-en-datasets.md)
- [7 Glossary](7-glossary.md)
