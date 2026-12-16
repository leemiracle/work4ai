# DeepWiki 索引 — ald3ns/copy-as-yara

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 19 页 · 全文 104536 字符

- [1 Overview](1-overview.md)
  - [1.1 Installation and Plugin Manifest](1.1-installation-and-plugin-manifest.md)
  - [1.2 Usage and Output Formats](1.2-usage-and-output-formats.md)
- [2 Plugin Entry Point and Export Flow](2-plugin-entry-point-and-export-flow.md)
  - [2.1 Command Registration (__init__.py)](2.1-command-registration-init-.py.md)
  - [2.2 Selection Context](2.2-selection-context.md)
  - [2.3 YaraExporter and Clipboard](2.3-yaraexporter-and-clipboard.md)
- [3 Core Generation Engine](3-core-generation-engine.md)
  - [3.1 YaraGenerator Pipeline](3.1-yaragenerator-pipeline.md)
  - [3.2 InstructionInfo Data Model](3.2-instructioninfo-data-model.md)
- [4 Architecture-Specific Wildcarding](4-architecture-specific-wildcarding.md)
  - [4.1 WildcardHandler Base and Factory](4.1-wildcardhandler-base-and-factory.md)
  - [4.2 x86 / x86_64 Wildcarding](4.2-x86-x86-64-wildcarding.md)
  - [4.3 ARM and MIPS Wildcarding](4.3-arm-and-mips-wildcarding.md)
- [5 Output Formatters](5-output-formatters.md)
  - [5.1 BaseFormatter and Factory](5.1-baseformatter-and-factory.md)
  - [5.2 Default and Compact Formatters](5.2-default-and-compact-formatters.md)
  - [5.3 Complete Rule Formatter](5.3-complete-rule-formatter.md)
- [6 Glossary](6-glossary.md)
