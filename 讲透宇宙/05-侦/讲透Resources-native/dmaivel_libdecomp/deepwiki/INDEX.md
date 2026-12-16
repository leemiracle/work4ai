# DeepWiki 索引 — dmaivel/libdecomp

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 20 页 · 全文 127863 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started](1.1-getting-started.md)
  - [1.2 Public API Reference](1.2-public-api-reference.md)
- [2 Core Architecture and Decompilation Pipeline](2-core-architecture-and-decompilation-pipeline.md)
  - [2.1 Native Layer: Routine and Basic Block Discovery](2.1-native-layer-routine-and-basic-block-discovery.md)
  - [2.2 Intermediate Language (IL) and Instruction Lifting](2.2-intermediate-language-il-and-instruction-lifting.md)
  - [2.3 Control Flow Graph Reconstruction](2.3-control-flow-graph-reconstruction.md)
  - [2.4 Optimization Passes](2.4-optimization-passes.md)
  - [2.5 Internal Utilities: DynArr and Visitor](2.5-internal-utilities-dynarr-and-visitor.md)
- [3 Disassembler Backends](3-disassembler-backends.md)
  - [3.1 DCDisassemblerBackend Interface](3.1-dcdisassemblerbackend-interface.md)
  - [3.2 Capstone Backend](3.2-capstone-backend.md)
  - [3.3 Zydis Backend](3.3-zydis-backend.md)
- [4 Formatter System](4-formatter-system.md)
  - [4.1 DCFormatterContext Interface](4.1-dcformattercontext-interface.md)
  - [4.2 Built-in Language Formatters](4.2-built-in-language-formatters.md)
- [5 Examples and CLI Tool](5-examples-and-cli-tool.md)
  - [5.1 decomp-cli: Command-Line Decompiler](5.1-decomp-cli-command-line-decompiler.md)
  - [5.2 Code Examples](5.2-code-examples.md)
- [6 Glossary](6-glossary.md)
