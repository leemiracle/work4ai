# DeepWiki 索引 — kernullist/windbg-decompile-ext

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 19 页 · 全文 145997 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started and Configuration](1.1-getting-started-and-configuration.md)
  - [1.2 !decomp Command Reference](1.2-decomp-command-reference.md)
- [2 Extension Module (src/extension)](2-extension-module-src-extension.md)
  - [2.1 Extension Entrypoint and DbgEng Integration](2.1-extension-entrypoint-and-dbgeng-integration.md)
  - [2.2 LLM Client and Transport](2.2-llm-client-and-transport.md)
  - [2.3 Prompt Construction](2.3-prompt-construction.md)
- [3 Shared Analysis Library (decomp_shared)](3-shared-analysis-library-decomp-shared.md)
  - [3.1 Analyzer and AnalysisFacts](3.1-analyzer-and-analysisfacts.md)
  - [3.2 Verifier](3.2-verifier.md)
  - [3.3 Protocol, JSON and Pseudo-Token Utilities](3.3-protocol-json-and-pseudo-token-utilities.md)
- [4 Build System and Tooling](4-build-system-and-tooling.md)
  - [4.1 CMake Targets and Dependency Resolution](4.1-cmake-targets-and-dependency-resolution.md)
  - [4.2 Build Scripts](4.2-build-scripts.md)
  - [4.3 Snapshot Testing](4.3-snapshot-testing.md)
- [5 Third-Party Dependencies](5-third-party-dependencies.md)
  - [5.1 Vendored DbgEng SDK](5.1-vendored-dbgeng-sdk.md)
  - [5.2 Zydis Disassembler](5.2-zydis-disassembler.md)
- [6 Glossary](6-glossary.md)

## 附：结构清单外的页
- [Chunked Multi-Pass Analysis](x1-chunked-multi-pass-analysis.md)
- [Core Data Types](x2-core-data-types.md)
- [Evidence Graph and Control-Flow Regions](x3-evidence-graph-and-control-flow-regions.md)
- [Verifier Feedback Loop](x4-verifier-feedback-loop.md)
- [Zycore Support Library](x5-zycore-support-library.md)
