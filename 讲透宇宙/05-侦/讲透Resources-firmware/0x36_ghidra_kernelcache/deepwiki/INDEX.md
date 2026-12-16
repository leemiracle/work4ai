# DeepWiki 索引 — 0x36/ghidra_kernelcache

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 20 页 · 全文 124148 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started & Installation](1.1-getting-started-installation.md)
  - [1.2 Analysis Workflows](1.2-analysis-workflows.md)
- [2 Core Engine](2-core-engine.md)
  - [2.1 iometa Metadata Parsing](2.1-iometa-metadata-parsing.md)
  - [2.2 kernelCache Class Reconstruction](2.2-kernelcache-class-reconstruction.md)
  - [2.3 macOS Kext and Custom Class Modes](2.3-macos-kext-and-custom-class-modes.md)
  - [2.4 Reference and Type Propagation](2.4-reference-and-type-propagation.md)
- [3 Ghidra Scripts](3-ghidra-scripts.md)
  - [3.1 IOKit External Method Fixers](3.1-iokit-external-method-fixers.md)
  - [3.2 Signature and Struct Loading Scripts](3.2-signature-and-struct-loading-scripts.md)
  - [3.3 Symbol Import Helpers](3.3-symbol-import-helpers.md)
- [4 Signature Database](4-signature-database.md)
  - [4.1 Kernel Core Signatures](4.1-kernel-core-signatures.md)
  - [4.2 IOKit Class Signatures](4.2-iokit-class-signatures.md)
  - [4.3 libkern OS* Container Signatures](4.3-libkern-os-container-signatures.md)
- [5 Shared Utilities](5-shared-utilities.md)
  - [5.1 helpers.py: Types, Decompiler, Logging](5.1-helpers.py-types-decompiler-logging.md)
  - [5.2 methods.py: Namespaces and Symbol Fixing](5.2-methods.py-namespaces-and-symbol-fixing.md)
- [6 Glossary](6-glossary.md)

## 附：结构清单外的页
- [PAC Exploration](x1-pac-exploration.md)
- [Vtable Fixing and Signature Application](x2-vtable-fixing-and-signature-application.md)
