# DeepWiki 索引 — airbus-seclab/cpu_rec

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 21 页 · 全文 120730 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started and Usage Modes](1.1-getting-started-and-usage-modes.md)
  - [1.2 Interpreting Results and Limitations](1.2-interpreting-results-and-limitations.md)
- [2 Recognition Engine (cpu_rec.py)](2-recognition-engine-cpu-rec.py.md)
  - [2.1 Statistical Model: N-grams and KL Divergence](2.1-statistical-model-n-grams-and-kl-divergence.md)
  - [2.2 File Analysis: Sliding Window, Heuristics, Merging](2.2-file-analysis-sliding-window-heuristics-merging.md)
  - [2.3 Input Unpacking and Container Parsing](2.3-input-unpacking-and-container-parsing.md)
  - [2.4 Binwalk Integration](2.4-binwalk-integration.md)
  - [2.5 Training Data Loading and stats.pick Cache](2.5-training-data-loading-and-stats.pick-cache.md)
- [3 Corpus (cpu_rec_corpus/)](3-corpus-cpu-rec-corpus.md)
  - [3.1 Supported Architectures Catalog](3.1-supported-architectures-catalog.md)
  - [3.2 Non-CPU and Control Corpora](3.2-non-cpu-and-control-corpora.md)
  - [3.3 Extending the Corpus](3.3-extending-the-corpus.md)
- [4 C Implementation and CI](4-c-implementation-and-ci.md)
  - [4.1 cpu_rec.c Native Engine](4.1-cpu-rec.c-native-engine.md)
  - [4.2 Portability Workflow](4.2-portability-workflow.md)
  - [4.3 CodeQL Static Analysis](4.3-codeql-static-analysis.md)
- [5 Documentation and Licensing](5-documentation-and-licensing.md)
  - [5.1 SSTIC Paper and Slides](5.1-sstic-paper-and-slides.md)
  - [5.2 Licence and Redistribution Constraints](5.2-licence-and-redistribution-constraints.md)
- [6 Glossary](6-glossary.md)
