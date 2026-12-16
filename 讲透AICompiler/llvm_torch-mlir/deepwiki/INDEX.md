# DeepWiki 索引 — llvm/torch-mlir

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-17
> 结构 23 页 · 全文 486413 字符

- [1 Overview](1-overview.md)
- [2 Architecture](2-architecture.md)
  - [2.1 Torch Dialect and Operations](2.1-torch-dialect-and-operations.md)
  - [2.2 Type System and Value Semantics](2.2-type-system-and-value-semantics.md)
  - [2.3 Shape and Dtype Calculations](2.3-shape-and-dtype-calculations.md)
  - [2.4 Lowering Passes and Pipelines](2.4-lowering-passes-and-pipelines.md)
- [3 Frontend Systems](3-frontend-systems.md)
  - [3.1 FX Importer](3.1-fx-importer.md)
  - [3.2 ONNX Importer](3.2-onnx-importer.md)
  - [3.3 JIT IR Importer](3.3-jit-ir-importer.md)
  - [3.4 Lazy Tensor Core Backend](3.4-lazy-tensor-core-backend.md)
- [4 Conversion Pipelines](4-conversion-pipelines.md)
  - [4.1 Torch to Linalg](4.1-torch-to-linalg.md)
  - [4.2 Torch to TOSA](4.2-torch-to-tosa.md)
  - [4.3 Torch to StableHLO](4.3-torch-to-stablehlo.md)
  - [4.4 Torch to Arith and Tensor](4.4-torch-to-arith-and-tensor.md)
  - [4.5 Torch to TMTensor](4.5-torch-to-tmtensor.md)
  - [4.6 RefBackend](4.6-refbackend.md)
- [5 End-to-End Testing](5-end-to-end-testing.md)
- [6 Building and Deployment](6-building-and-deployment.md)
  - [6.1 Build System](6.1-build-system.md)
  - [6.2 CI/CD and PyTorch Dependencies](6.2-ci-cd-and-pytorch-dependencies.md)
- [7 Development Guide](7-development-guide.md)
