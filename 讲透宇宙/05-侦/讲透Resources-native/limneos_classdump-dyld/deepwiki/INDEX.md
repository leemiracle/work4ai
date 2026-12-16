# DeepWiki 索引 — limneos/classdump-dyld

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 17 页 · 全文 86463 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started & CLI Usage](1.1-getting-started-cli-usage.md)
  - [1.2 Runtime Injection with Cycript](1.2-runtime-injection-with-cycript.md)
- [2 Core Dumping Engine](2-core-dumping-engine.md)
  - [2.1 CLI Tool Entrypoint (main.xm)](2.1-cli-tool-entrypoint-main.xm.md)
  - [2.2 parseImage and Runtime Metadata Extraction](2.2-parseimage-and-runtime-metadata-extraction.md)
  - [2.3 Injectable Library (classdumpdyldlib.xm)](2.3-injectable-library-classdumpdyldlib.xm.md)
- [3 Type Parsing & Header Generation](3-type-parsing-header-generation.md)
  - [3.1 Type Encoding Decoder](3.1-type-encoding-decoder.md)
  - [3.2 Structs, Unions, Properties and Protocols](3.2-structs-unions-properties-and-protocols.md)
- [4 Support Utilities & Safety Mechanisms](4-support-utilities-safety-mechanisms.md)
  - [4.1 CommonFunctions: Mach-O checks, help, progress, memory guard](4.1-commonfunctions-mach-o-checks-help-progress-memory-guard.md)
  - [4.2 Forbidden Classes & Paths and Shared Defines](4.2-forbidden-classes-paths-and-shared-defines.md)
- [5 Build & Packaging](5-build-packaging.md)
  - [5.1 Theos Makefiles](5.1-theos-makefiles.md)
  - [5.2 Entitlements and Package Metadata](5.2-entitlements-and-package-metadata.md)
- [6 Glossary](6-glossary.md)

## 附：结构清单外的页
- [dyld Shared Cache Traversal](x1-dyld-shared-cache-traversal.md)
