# DeepWiki 索引 — 0cyn/ktool

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 24 页 · 全文 153839 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started & Installation](1.1-getting-started-installation.md)
  - [1.2 Repository Layout](1.2-repository-layout.md)
- [2 Mach-O Parsing Core](2-mach-o-parsing-core.md)
  - [2.1 File Format Primitives (macho.py)](2.1-file-format-primitives-macho.py.md)
  - [2.2 Image Loader (loader.py)](2.2-image-loader-loader.py.md)
  - [2.3 Image Model & VM Translation](2.3-image-model-vm-translation.md)
- [3 Metadata Analysis Subsystems](3-metadata-analysis-subsystems.md)
  - [3.1 Objective-C Metadata (objc.py)](3.1-objective-c-metadata-objc.py.md)
  - [3.2 Swift Metadata](3.2-swift-metadata.md)
  - [3.3 Code Signing & Entitlements](3.3-code-signing-entitlements.md)
  - [3.4 Kernel Caches](3.4-kernel-caches.md)
- [4 Output Generation](4-output-generation.md)
  - [4.1 Header Generation](4.1-header-generation.md)
  - [4.2 TBD Stubs and Fat Binaries](4.2-tbd-stubs-and-fat-binaries.md)
- [5 User Interfaces](5-user-interfaces.md)
  - [5.1 Public Python API (ktool.py)](5.1-public-python-api-ktool.py.md)
  - [5.2 Command Line Interface](5.2-command-line-interface.md)
  - [5.3 Terminal GUI (window.py)](5.3-terminal-gui-window.py.md)
- [6 Shared Utilities & Infrastructure](6-shared-utilities-infrastructure.md)
  - [6.1 Utilities, Logging & Error Handling](6.1-utilities-logging-error-handling.md)
  - [6.2 Testing & CI](6.2-testing-ci.md)
  - [6.3 Documentation & Project Meta](6.3-documentation-project-meta.md)
- [7 Glossary](7-glossary.md)

## 附：结构清单外的页
- [Binary Struct Definitions (ktool_macho & lib0cyn.structs)](x1-binary-struct-definitions-ktool-macho-lib0cyn.structs.md)
- [Type Encoding & Struct Reconstruction](x2-type-encoding-struct-reconstruction.md)
- [objc2_* Struct Layouts](x3-objc2-struct-layouts.md)
