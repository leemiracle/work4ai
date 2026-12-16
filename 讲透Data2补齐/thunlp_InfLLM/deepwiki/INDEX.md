# DeepWiki 索引 — thunlp/InfLLM

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-22
> 结构 23 页 · 全文 221812 字符

- [1 Overview](1-overview.md)
- [2 Core System Architecture](2-core-system-architecture.md)
  - [2.1 Context Manager](2.1-context-manager.md)
  - [2.2 Attention Forward Interface](2.2-attention-forward-interface.md)
- [3 Attention Mechanisms](3-attention-mechanisms.md)
  - [3.1 Infinite LM Attention](3.1-infinite-lm-attention.md)
  - [3.2 Stream LM Attention](3.2-stream-lm-attention.md)
  - [3.3 Dot Product Attention Implementations](3.3-dot-product-attention-implementations.md)
- [4 Model Integration](4-model-integration.md)
  - [4.1 HuggingFace Model Patching](4.1-huggingface-model-patching.md)
  - [4.2 Rotary Position Embeddings](4.2-rotary-position-embeddings.md)
  - [4.3 Attention Utilities](4.3-attention-utilities.md)
- [5 User Interfaces](5-user-interfaces.md)
  - [5.1 Chat Interface](5.1-chat-interface.md)
- [6 Benchmarking and Evaluation](6-benchmarking-and-evaluation.md)
  - [6.1 Prediction Pipeline](6.1-prediction-pipeline.md)
  - [6.2 Distributed Evaluation](6.2-distributed-evaluation.md)
  - [6.3 Evaluation Metrics](6.3-evaluation-metrics.md)
- [7 Configuration and Setup](7-configuration-and-setup.md)
  - [7.1 Model Configurations](7.1-model-configurations.md)
  - [7.2 Dataset Configurations](7.2-dataset-configurations.md)
- [8 Development Guide](8-development-guide.md)
  - [8.1 Architecture Internals](8.1-architecture-internals.md)

## 附：结构清单外的页
- [PyTorch Implementation](x1-pytorch-implementation.md)
- [Triton Implementation](x2-triton-implementation.md)
