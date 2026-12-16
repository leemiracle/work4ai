# DeepWiki 索引 — SymbioticSec/hermes-decomp

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 23 页 · 全文 237019 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started: Installation and Quick Start](1.1-getting-started-installation-and-quick-start.md)
  - [1.2 Workspace Structure and Crates](1.2-workspace-structure-and-crates.md)
- [2 Core Library: hbc-decomp](2-core-library-hbc-decomp.md)
  - [2.1 Bytecode Parsing and File Structure](2.1-bytecode-parsing-and-file-structure.md)
  - [2.2 IR Generation: Bytecode to Intermediate Representation](2.2-ir-generation-bytecode-to-intermediate-representation.md)
  - [2.3 Analysis Passes](2.3-analysis-passes.md)
  - [2.4 Transformation Passes](2.4-transformation-passes.md)
  - [2.5 Decompilation Pipeline and Caching](2.5-decompilation-pipeline-and-caching.md)
- [3 Write Path: Bytecode Modification](3-write-path-bytecode-modification.md)
  - [3.1 HASM: Hermes Assembly Format](3.1-hasm-hermes-assembly-format.md)
  - [3.2 Patching, Injection, and File Creation](3.2-patching-injection-and-file-creation.md)
- [4 CLI: hbc-decomp-cli](4-cli-hbc-decomp-cli.md)
  - [4.1 CLI Commands Reference](4.1-cli-commands-reference.md)
  - [4.2 Interactive TUI](4.2-interactive-tui.md)
  - [4.3 Self-Update Mechanism](4.3-self-update-mechanism.md)
- [5 MCP Server: hermes-mcp](5-mcp-server-hermes-mcp.md)
  - [5.1 MCP Server Architecture and Session Management](5.1-mcp-server-architecture-and-session-management.md)
  - [5.2 MCP Tools Reference](5.2-mcp-tools-reference.md)
- [6 Build System and CI/CD](6-build-system-and-ci-cd.md)
  - [6.1 Build-Time Code Generation](6.1-build-time-code-generation.md)
  - [6.2 CI/CD and Release Pipeline](6.2-ci-cd-and-release-pipeline.md)
- [7 Glossary](7-glossary.md)

## 附：结构清单外的页
- [Closure and Environment Analysis](x1-closure-and-environment-analysis.md)
- [Code Generation (Codegen)](x2-code-generation-codegen.md)
- [Control Flow and Pattern Recovery](x3-control-flow-and-pattern-recovery.md)
- [Generator and Async Reconstruction](x4-generator-and-async-reconstruction.md)
- [Inter-Procedural Analysis (IPA)](x5-inter-procedural-analysis-ipa.md)
- [Metro Module Detection and Propagation](x6-metro-module-detection-and-propagation.md)
- [SSA, Propagation, and Simplification](x7-ssa-propagation-and-simplification.md)
