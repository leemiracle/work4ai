# DeepWiki 索引 — NVIDIA/nccl-extensions

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-22
> 结构 19 页 · 全文 232374 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started and Build Systems](1.1-getting-started-and-build-systems.md)
  - [1.2 Repository Conventions and Docs](1.2-repository-conventions-and-docs.md)
- [2 NCCL EP: Expert Parallelism Library](2-nccl-ep-expert-parallelism-library.md)
  - [2.1 Public API and Host Runtime](2.1-public-api-and-host-runtime.md)
  - [2.2 High-Throughput (HT) Path](2.2-high-throughput-ht-path.md)
  - [2.3 Low-Latency (LL) Path](2.3-low-latency-ll-path.md)
  - [2.4 JIT Compilation Subsystem](2.4-jit-compilation-subsystem.md)
  - [2.5 Quantization Recipes](2.5-quantization-recipes.md)
  - [2.6 EP Testing and Benchmarking](2.6-ep-testing-and-benchmarking.md)
- [3 NCCL M2N: Cross-Group Reshard Library](3-nccl-m2n-cross-group-reshard-library.md)
  - [3.1 M2N Public API and Initialization](3.1-m2n-public-api-and-initialization.md)
  - [3.2 Reshard Engine Internals](3.2-reshard-engine-internals.md)
  - [3.3 M2N Tests and Benchmarks](3.3-m2n-tests-and-benchmarks.md)
- [4 Python Bindings (nccl namespace)](4-python-bindings-nccl-namespace.md)
  - [4.1 nccl.ep Python Facade](4.1-nccl.ep-python-facade.md)
  - [4.2 nccl.m2n Python Facade](4.2-nccl.m2n-python-facade.md)
  - [4.3 Cython Bindings and Build Assets](4.3-cython-bindings-and-build-assets.md)
- [5 Glossary](5-glossary.md)

## 附：结构清单外的页
- [Configuration: Environment Variables and Policies](x1-configuration-environment-variables-and-policies.md)
- [HT Dispatch and Combine Kernels](x2-ht-dispatch-and-combine-kernels.md)
- [HT Metadata Preprocessing and Scan Kernels](x3-ht-metadata-preprocessing-and-scan-kernels.md)
- [LL Host Adapters and Kernel Selection](x4-ll-host-adapters-and-kernel-selection.md)
- [LL Kernels and Layout](x5-ll-kernels-and-layout.md)
- [LSA Primitives and TMA Pipelines](x6-lsa-primitives-and-tma-pipelines.md)
- [Layouts, Handles and Routing Metadata](x7-layouts-handles-and-routing-metadata.md)
- [Test Suites and Harness](x8-test-suites-and-harness.md)
- [ep_test and ep_bench Drivers](x9-ep-test-and-ep-bench-drivers.md)
