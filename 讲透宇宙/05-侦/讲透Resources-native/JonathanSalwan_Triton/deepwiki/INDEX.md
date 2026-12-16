# DeepWiki 索引 — JonathanSalwan/Triton

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 25 页 · 全文 611637 字符

- [1 Overview](1-overview.md)
  - [1.1 Installation and Building](1.1-installation-and-building.md)
  - [1.2 Quick Start Guide](1.2-quick-start-guide.md)
- [2 Core Architecture](2-core-architecture.md)
  - [2.1 TritonContext](2.1-tritoncontext.md)
  - [2.2 Architecture Support](2.2-architecture-support.md)
  - [2.3 Instruction Representation](2.3-instruction-representation.md)
  - [2.4 IR Builder](2.4-ir-builder.md)
- [3 Symbolic Execution System](3-symbolic-execution-system.md)
  - [3.1 SymbolicEngine](3.1-symbolicengine.md)
  - [3.2 AST System](3.2-ast-system.md)
  - [3.3 Symbolic Simplification](3.3-symbolic-simplification.md)
  - [3.4 Taint Engine](3.4-taint-engine.md)
  - [3.5 Solver Engine](3.5-solver-engine.md)
- [4 Python API](4-python-api.md)
  - [4.1 PyTritonContext](4.1-pytritoncontext.md)
  - [4.2 Instruction and Operand Bindings](4.2-instruction-and-operand-bindings.md)
  - [4.3 AST Node Bindings](4.3-ast-node-bindings.md)
  - [4.4 Symbolic Execution Bindings](4.4-symbolic-execution-bindings.md)
  - [4.5 Python Namespaces](4.5-python-namespaces.md)
- [5 Build System and Development](5-build-system-and-development.md)
  - [5.1 CMake Configuration](5.1-cmake-configuration.md)
  - [5.2 Dependencies](5.2-dependencies.md)
  - [5.3 CI/CD Workflows](5.3-ci-cd-workflows.md)
  - [5.4 Testing Framework](5.4-testing-framework.md)

## 附：结构清单外的页
- [AArch64 Architecture](x1-aarch64-architecture.md)
- [ARM32 Architecture](x2-arm32-architecture.md)
- [AST Context and Optimizations](x3-ast-context-and-optimizations.md)
- [AST Node Types](x4-ast-node-types.md)
- [CPU Interface and Specifications](x5-cpu-interface-and-specifications.md)
- [x86/x86_64 Architecture](x6-x86-x86-64-architecture.md)
