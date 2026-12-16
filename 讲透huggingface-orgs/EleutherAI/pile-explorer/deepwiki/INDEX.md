# DeepWiki 索引 — EleutherAI/pile-explorer

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-18
> 结构 14 页 · 全文 81494 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started](1.1-getting-started.md)
  - [1.2 Repository Structure and Governance](1.2-repository-structure-and-governance.md)
- [2 Topic Modeling Pipeline](2-topic-modeling-pipeline.md)
  - [2.1 Stage 1 — Dictionary Construction (topic_analysis_01.py)](2.1-stage-1-dictionary-construction-topic-analysis-01.py.md)
  - [2.2 Stage 2 — Per-Component LDA Training (topic_analysis_02.py)](2.2-stage-2-per-component-lda-training-topic-analysis-02.py.md)
  - [2.3 Stage 3 — Cross-Corpus Evaluation (topic_analysis_03.py)](2.3-stage-3-cross-corpus-evaluation-topic-analysis-03.py.md)
- [3 Content Analysis — Profanity Detection](3-content-analysis-profanity-detection.md)
  - [3.1 Profanity Metric and N-Gram Strategy](3.1-profanity-metric-and-n-gram-strategy.md)
  - [3.2 Output Format and Extensibility](3.2-output-format-and-extensibility.md)
- [4 Shared Infrastructure and Utilities](4-shared-infrastructure-and-utilities.md)
  - [4.1 Language Detection and Filtering](4.1-language-detection-and-filtering.md)
  - [4.2 Data Streaming with lm_dataformat](4.2-data-streaming-with-lm-dataformat.md)
- [5 Glossary](5-glossary.md)
