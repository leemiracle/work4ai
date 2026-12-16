# DeepWiki 索引 — MG1937/ASC

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 21 页 · 全文 150280 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started and CLI Usage](1.1-getting-started-and-cli-usage.md)
  - [1.2 Design Principles and Benchmarks](1.2-design-principles-and-benchmarks.md)
- [2 Client Layer (src/asc_client)](2-client-layer-src-asc-client.md)
  - [2.1 APK Access and DEX Extraction](2.1-apk-access-and-dex-extraction.md)
  - [2.2 AscHandler Orchestration and Workers](2.2-aschandler-orchestration-and-workers.md)
  - [2.3 Android Manifest Handling](2.3-android-manifest-handling.md)
- [3 GUI Application](3-gui-application.md)
  - [3.1 AscGuiApp Main Window and Event Loop](3.1-ascguiapp-main-window-and-event-loop.md)
  - [3.2 GuiDexStore Runtime and Search Pipeline](3.2-guidexstore-runtime-and-search-pipeline.md)
  - [3.3 Editor Utilities: Source Editing, Text Tools](3.3-editor-utilities-source-editing-text-tools.md)
  - [3.4 Widgets, Theme, and Settings](3.4-widgets-theme-and-settings.md)
- [4 Core Engine (src/asc_core)](4-core-engine-src-asc-core.md)
  - [4.1 Minimal DEX Reconstruction Pipeline](4.1-minimal-dex-reconstruction-pipeline.md)
  - [4.2 Reference Finding Subsystem](4.2-reference-finding-subsystem.md)
  - [4.3 DVM Interpretation and Decompilation](4.3-dvm-interpretation-and-decompilation.md)
  - [4.4 Low-level Utilities and Opcode Models](4.4-low-level-utilities-and-opcode-models.md)
- [5 Development and Testing](5-development-and-testing.md)
  - [5.1 Test Harness](5.1-test-harness.md)
  - [5.2 Package Layout and Ignore Rules](5.2-package-layout-and-ignore-rules.md)
- [6 Glossary](6-glossary.md)

## 附：结构清单外的页
- [Code Item Scanning](x1-code-item-scanning.md)
- [DexBuilder: Binary Serialization](x2-dexbuilder-binary-serialization.md)
- [DexHollower: Class Extraction](x3-dexhollower-class-extraction.md)
- [DexIndexMapper: Index Remapping](x4-dexindexmapper-index-remapping.md)
- [InsnLocator: O(1) Offset→Method Mapping](x5-insnlocator-o-1-offset-method-mapping.md)
- [Locators](x6-locators.md)
