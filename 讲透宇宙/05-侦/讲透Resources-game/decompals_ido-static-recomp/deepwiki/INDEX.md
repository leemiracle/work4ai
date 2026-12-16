# DeepWiki 索引 — decompals/ido-static-recomp

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 23 页 · 全文 143989 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started](1.1-getting-started.md)
  - [1.2 Path Redirection and Runtime Configuration](1.2-path-redirection-and-runtime-configuration.md)
- [2 Build System](2-build-system.md)
  - [2.1 Makefile Reference](2.1-makefile-reference.md)
  - [2.2 CI/CD Workflow](2.2-ci-cd-workflow.md)
- [3 Static Recompiler (recomp)](3-static-recompiler-recomp.md)
  - [3.1 ELF Parsing and Instruction Disassembly](3.1-elf-parsing-and-instruction-disassembly.md)
  - [3.2 Analysis Passes and Control Flow Graph](3.2-analysis-passes-and-control-flow-graph.md)
  - [3.3 C Code Generation](3.3-c-code-generation.md)
- [4 IRIX Emulation Layer](4-irix-emulation-layer.md)
  - [4.1 Guest Memory Model and Initialization](4.1-guest-memory-model-and-initialization.md)
  - [4.2 Memory Management Wrappers](4.2-memory-management-wrappers.md)
  - [4.3 File I/O and System Call Wrappers](4.3-file-i-o-and-system-call-wrappers.md)
  - [4.4 String, Math, and Variadic Wrappers](4.4-string-math-and-variadic-wrappers.md)
- [5 rabbitizer: MIPS Instruction Decoder](5-rabbitizer-mips-instruction-decoder.md)
  - [5.1 Instruction Decoding API](5.1-instruction-decoding-api.md)
  - [5.2 Register Tracking and Analysis Utilities](5.2-register-tracking-and-analysis-utilities.md)
- [6 IDO Toolchain Binaries](6-ido-toolchain-binaries.md)
  - [6.1 IDO 5.3 Components](6.1-ido-5.3-components.md)
  - [6.2 IDO 7.1 Components](6.2-ido-7.1-components.md)
  - [6.3 Diagnostic Message Catalog (err.english.cc)](6.3-diagnostic-message-catalog-err.english.cc.md)
- [7 Glossary](7-glossary.md)
