# DeepWiki 索引 — QwenLM/FlashQLA

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-18
> 结构 19 页 · 全文 133110 字符

- [1 FlashQLA Overview](1-flashqla-overview.md)
  - [1.1 Getting Started: Installation and Configuration](1.1-getting-started-installation-and-configuration.md)
  - [1.2 Public API Reference](1.2-public-api-reference.md)
- [2 Core Architecture: Gated Delta Rule Operator](2-core-architecture-gated-delta-rule-operator.md)
  - [2.1 Autograd Integration and Orchestration Layer](2.1-autograd-integration-and-orchestration-layer.md)
  - [2.2 Fused Kernels: Hopper (SM90), Blackwell (SM100/SM103), and Blackwell SM120](2.2-fused-kernels-hopper-sm90-blackwell-sm100-sm103-and-blackwell-sm120.md)
  - [2.3 Intra-Card Context Parallelism (CP)](2.3-intra-card-context-parallelism-cp.md)
  - [2.4 Operator Utility Kernels](2.4-operator-utility-kernels.md)
- [3 Utility Library (flash_qla/utils)](3-utility-library-flash-qla-utils.md)
  - [3.1 Tensor Helpers: Packing, Indexing, and Math](3.1-tensor-helpers-packing-indexing-and-math.md)
  - [3.2 Profiling Utilities](3.2-profiling-utilities.md)
- [4 Testing and Validation](4-testing-and-validation.md)
  - [4.1 Reference Implementation (ref_gdr.py)](4.1-reference-implementation-ref-gdr.py.md)
  - [4.2 Test Runner and Settings](4.2-test-runner-and-settings.md)
  - [4.3 Kernel Profiling Tool (profile/profile_gdr.py)](4.3-kernel-profiling-tool-profile-profile-gdr.py.md)
- [5 Benchmarking](5-benchmarking.md)
  - [5.1 Benchmark Script (bench_gated_delta_rule.py)](5.1-benchmark-script-bench-gated-delta-rule.py.md)
  - [5.2 Performance Results: H200, GB200, RTX 5090, and RTX PRO 6000](5.2-performance-results-h200-gb200-rtx-5090-and-rtx-pro-6000.md)
- [6 Glossary](6-glossary.md)
