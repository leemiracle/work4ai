# DeepWiki 索引 — bongtrop/hbctool

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 22 页 · 全文 132300 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started & Installation](1.1-getting-started-installation.md)
  - [1.2 CLI Entry Point and Packaging](1.2-cli-entry-point-and-packaging.md)
- [2 Core Architecture](2-core-architecture.md)
  - [2.1 HBC Version Dispatcher](2.1-hbc-version-dispatcher.md)
  - [2.2 HASM Assembly Format](2.2-hasm-assembly-format.md)
  - [2.3 Bit-level I/O Utilities](2.3-bit-level-i-o-utilities.md)
  - [2.4 Data-Driven Structure and Opcode Definitions](2.4-data-driven-structure-and-opcode-definitions.md)
- [3 Hermes Bytecode File Format](3-hermes-bytecode-file-format.md)
  - [3.1 File Layout, Headers and String Tables](3.1-file-layout-headers-and-string-tables.md)
  - [3.2 Serialized Literal Pool (Arrays, Object Keys/Values)](3.2-serialized-literal-pool-arrays-object-keys-values.md)
  - [3.3 Instruction Set and Operand Types](3.3-instruction-set-and-operand-types.md)
- [4 Version Modules](4-version-modules.md)
  - [4.1 Parser and Exporter Pattern](4.1-parser-and-exporter-pattern.md)
  - [4.2 Translator: disassemble / assemble](4.2-translator-disassemble-assemble.md)
  - [4.3 HBC84 and HBC85 Modules](4.3-hbc84-and-hbc85-modules.md)
  - [4.4 Legacy Modules: HBC59, HBC62, HBC74, HBC76](4.4-legacy-modules-hbc59-hbc62-hbc74-hbc76.md)
  - [4.5 Adding Support for a New Bytecode Version](4.5-adding-support-for-a-new-bytecode-version.md)
- [5 Testing and Example Fixtures](5-testing-and-example-fixtures.md)
  - [5.1 Test Suites](5.1-test-suites.md)
  - [5.2 Example Bundles and Reference Dumps](5.2-example-bundles-and-reference-dumps.md)
- [6 Glossary](6-glossary.md)
