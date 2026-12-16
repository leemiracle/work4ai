# DeepWiki 索引 — MiniMax-AI/MFlashKV

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-12-14
> 结构 23 页 · 全文 145751 字符

- [1 Overview](1-overview.md)
  - [1.1 Architecture and Design Rationale](1.1-architecture-and-design-rationale.md)
  - [1.2 Getting Started and Build System](1.2-getting-started-and-build-system.md)
- [2 Public API](2-public-api.md)
  - [2.1 Shared Batch Descriptors and NVMe Definitions](2.1-shared-batch-descriptors-and-nvme-definitions.md)
  - [2.2 CUDA Host API](2.2-cuda-host-api.md)
  - [2.3 Ascend Host API](2.3-ascend-host-api.md)
  - [2.4 Error Handling and Status Codes](2.4-error-handling-and-status-codes.md)
- [3 CUDA Initiator Backend](3-cuda-initiator-backend.md)
  - [3.1 CUDA Host Setup and Connection](3.1-cuda-host-setup-and-connection.md)
  - [3.2 CUDA Device Kernels and RDMA Queues](3.2-cuda-device-kernels-and-rdma-queues.md)
- [4 Ascend Initiator Backend](4-ascend-initiator-backend.md)
  - [4.1 Link Setup: URMA, HCCP and UDMA](4.1-link-setup-urma-hccp-and-udma.md)
  - [4.2 Queue State and NVMe Protocol](4.2-queue-state-and-nvme-protocol.md)
  - [4.3 AIV UDMA Kernels](4.3-aiv-udma-kernels.md)
- [5 SSD Target (Kernel Module and Control Tool)](5-ssd-target-kernel-module-and-control-tool.md)
  - [5.1 Kernel Module Internals](5.1-kernel-module-internals.md)
  - [5.2 Transports: verbs and URMA](5.2-transports-verbs-and-urma.md)
  - [5.3 target_ctl and the Control UAPI](5.3-target-ctl-and-the-control-uapi.md)
- [6 Examples](6-examples.md)
  - [6.1 CUDA Examples](6.1-cuda-examples.md)
  - [6.2 Ascend Examples](6.2-ascend-examples.md)
- [7 Glossary](7-glossary.md)
