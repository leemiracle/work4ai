# DeepWiki 索引 — databricks/megablocks

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-28
> 结构 24 页 · 全文 246706 字符

- [1 Overview](1-overview.md)
- [2 Core Architecture](2-core-architecture.md)
  - [2.1 Mixture of Experts (MoE)](2.1-mixture-of-experts-moe.md)
  - [2.2 Dropless Mixture of Experts (dMoE)](2.2-dropless-mixture-of-experts-dmoe.md)
  - [2.3 Configuration System](2.3-configuration-system.md)
- [3 Layer Implementations](3-layer-implementations.md)
  - [3.1 MLP Variants](3.1-mlp-variants.md)
  - [3.2 GLU Variants](3.2-glu-variants.md)
  - [3.3 Router System](3.3-router-system.md)
- [4 Parallelism and Efficiency](4-parallelism-and-efficiency.md)
  - [4.1 Expert Model Parallelism](4.1-expert-model-parallelism.md)
  - [4.2 Memory Optimization](4.2-memory-optimization.md)
- [5 Backend Operations](5-backend-operations.md)
  - [5.1 Gather and Scatter Operations](5.1-gather-and-scatter-operations.md)
  - [5.2 Sparse Matrix Operations](5.2-sparse-matrix-operations.md)
  - [5.3 Grouped GEMM Operations](5.3-grouped-gemm-operations.md)
- [6 Training and Integration](6-training-and-integration.md)
  - [6.1 Megatron-LM Integration](6.1-megatron-lm-integration.md)
  - [6.2 Training Scripts](6.2-training-scripts.md)
  - [6.3 Benchmarking](6.3-benchmarking.md)
- [7 Development and Testing](7-development-and-testing.md)
  - [7.1 Testing Framework](7.1-testing-framework.md)
  - [7.2 CI/CD Pipeline](7.2-ci-cd-pipeline.md)
  - [7.3 Development Environment](7.3-development-environment.md)
