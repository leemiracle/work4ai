# DeepWiki 索引 — macmade/dyld_cache_extract

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 20 页 · 全文 130533 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started and Usage](1.1-getting-started-and-usage.md)
  - [1.2 Project Layout and Targets](1.2-project-layout-and-targets.md)
- [2 DCE Core Library](2-dce-core-library.md)
  - [2.1 CacheFile Parsing Pipeline](2.1-cachefile-parsing-pipeline.md)
  - [2.2 Mach-O Parsing Subsystem](2.2-mach-o-parsing-subsystem.md)
  - [2.3 Objective-C Bridge Layer](2.3-objective-c-bridge-layer.md)
- [3 Command-Line Tool](3-command-line-tool.md)
  - [3.1 Argument Parsing](3.1-argument-parsing.md)
  - [3.2 Main Execution Flow](3.2-main-execution-flow.md)
- [4 DCE-GUI macOS Application](4-dce-gui-macos-application.md)
  - [4.1 Application Delegate and Window Lifecycle](4.1-application-delegate-and-window-lifecycle.md)
  - [4.2 Main Window](4.2-main-window.md)
  - [4.3 File Inspection Window](4.3-file-inspection-window.md)
  - [4.4 GUI Support Classes and Resources](4.4-gui-support-classes-and-resources.md)
- [5 Build, Tooling and Project Meta](5-build-tooling-and-project-meta.md)
  - [5.1 Xcode Project and Schemes](5.1-xcode-project-and-schemes.md)
  - [5.2 Submodules and Dependencies](5.2-submodules-and-dependencies.md)
  - [5.3 CI and Repository Policies](5.3-ci-and-repository-policies.md)
- [6 Glossary](6-glossary.md)

## 附：结构清单外的页
- [BinaryStream I/O](x1-binarystream-i-o.md)
- [Image Extraction and __LINKEDIT Reconstruction](x2-image-extraction-and-linkedit-reconstruction.md)
- [Load Command Catalog](x3-load-command-catalog.md)
