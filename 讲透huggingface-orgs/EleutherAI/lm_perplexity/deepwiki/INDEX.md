# DeepWiki 索引 — EleutherAI/lm_perplexity

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-18
> 结构 19 页 · 全文 106763 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started](1.1-getting-started.md)
  - [1.2 Two-Stage Pipeline Architecture](1.2-two-stage-pipeline-architecture.md)
- [2 Core Library (lm_perplexity/)](2-core-library-lm-perplexity.md)
  - [2.1 Model Backends (models.py)](2.1-model-backends-models.py.md)
  - [2.2 Inference Entry Point (save_lm_perplexity_data.py)](2.2-inference-entry-point-save-lm-perplexity-data.py.md)
  - [2.3 Metric Computation (compute_perplexity.py)](2.3-metric-computation-compute-perplexity.py.md)
  - [2.4 Utilities (utils.py)](2.4-utilities-utils.py.md)
- [3 Model Configuration (preset_configs/)](3-model-configuration-preset-configs.md)
  - [3.1 GPT-2 Configs](3.1-gpt-2-configs.md)
  - [3.2 GPT-3 Configs](3.2-gpt-3-configs.md)
- [4 Dataset Assets and Subsample Indices (assets/)](4-dataset-assets-and-subsample-indices-assets.md)
  - [4.1 Index File Format and Reproducibility Design](4.1-index-file-format-and-reproducibility-design.md)
  - [4.2 Supported Pile Subsets](4.2-supported-pile-subsets.md)
  - [4.3 Group Partitioning Scheme (group0–group9)](4.3-group-partitioning-scheme-group0-group9.md)
- [5 Scripts and Testing](5-scripts-and-testing.md)
  - [5.1 Export Test Splits Script (scripts/export_test_splits.py)](5.1-export-test-splits-script-scripts-export-test-splits.py.md)
  - [5.2 Test Suite (tests/)](5.2-test-suite-tests.md)
- [6 Glossary](6-glossary.md)
