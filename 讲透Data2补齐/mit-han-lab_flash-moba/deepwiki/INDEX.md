# DeepWiki 索引 — mit-han-lab/flash-moba

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-22
> 结构 20 页 · 全文 138891 字符

- [1 FlashMoBA Overview](1-flashmoba-overview.md)
  - [1.1 Getting Started: Installation & Configuration](1.1-getting-started-installation-configuration.md)
  - [1.2 Algorithm: Mixture-of-Blocks Attention (MoBA)](1.2-algorithm-mixture-of-blocks-attention-moba.md)
- [2 Python API](2-python-api.md)
  - [2.1 Core Attention Functions](2.1-core-attention-functions.md)
  - [2.2 Triton Mean Pooling Kernel](2.2-triton-mean-pooling-kernel.md)
  - [2.3 Utility Modules](2.3-utility-modules.md)
- [3 CUDA Kernel Architecture](3-cuda-kernel-architecture.md)
  - [3.1 Flash MoBA Attention Kernels (csrc/flash_moba)](3.1-flash-moba-attention-kernels-csrc-flash-moba.md)
  - [3.2 Flash TopK Kernels (csrc/flash_topk)](3.2-flash-topk-kernels-csrc-flash-topk.md)
- [4 Testing](4-testing.md)
  - [4.1 Attention Correctness Tests](4.1-attention-correctness-tests.md)
  - [4.2 Top-K and Auxiliary Tests](4.2-top-k-and-auxiliary-tests.md)
- [5 Benchmarks](5-benchmarks.md)
  - [5.1 End-to-End and Attention Benchmarks](5.1-end-to-end-and-attention-benchmarks.md)
  - [5.2 Component Benchmarks](5.2-component-benchmarks.md)
- [6 CI/CD and Release Pipeline](6-ci-cd-and-release-pipeline.md)
  - [6.1 Wheel Build Workflow](6.1-wheel-build-workflow.md)
  - [6.2 Publish & Release Workflow](6.2-publish-release-workflow.md)
- [7 Glossary](7-glossary.md)

## 附：结构清单外的页
- [Auxiliary Kernel Headers](x1-auxiliary-kernel-headers.md)
- [Kernel Instantiation Matrix & Code Generation](x2-kernel-instantiation-matrix-code-generation.md)
