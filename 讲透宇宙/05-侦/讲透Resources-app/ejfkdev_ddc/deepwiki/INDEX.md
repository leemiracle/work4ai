# DeepWiki 索引 — ejfkdev/ddc

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 23 页 · 全文 152235 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started and Usage](1.1-getting-started-and-usage.md)
  - [1.2 Workspace and Build Configuration](1.2-workspace-and-build-configuration.md)
- [2 CLI Layer (ddc-cli)](2-cli-layer-ddc-cli.md)
  - [2.1 Entrypoint, Argument Routing and Decompile Pipeline](2.1-entrypoint-argument-routing-and-decompile-pipeline.md)
  - [2.2 Input Handling: APK/ZIP/Container Loading](2.2-input-handling-apk-zip-container-loading.md)
  - [2.3 Progressive Query Subcommands](2.3-progressive-query-subcommands.md)
  - [2.4 Android Resource and Manifest Decoding](2.4-android-resource-and-manifest-decoding.md)
  - [2.5 Localization (lang.rs)](2.5-localization-lang.rs.md)
- [3 DEX Parsing Layer (ddc-dex)](3-dex-parsing-layer-ddc-dex.md)
  - [3.1 DEX File Format and Pools](3.1-dex-file-format-and-pools.md)
  - [3.2 Instruction Decoding and Code Items](3.2-instruction-decoding-and-code-items.md)
- [4 Decompiler Engine (ddc-dec)](4-decompiler-engine-ddc-dec.md)
  - [4.1 Method Decompilation Pipeline](4.1-method-decompilation-pipeline.md)
  - [4.2 Instruction Lifting and IR](4.2-instruction-lifting-and-ir.md)
  - [4.3 Refinement Passes](4.3-refinement-passes.md)
  - [4.4 Class Emission and Java Name Sanitization](4.4-class-emission-and-java-name-sanitization.md)
  - [4.5 Platform Symbols and IntDef Rendering](4.5-platform-symbols-and-intdef-rendering.md)
- [5 Testing, Benchmarks and Release](5-testing-benchmarks-and-release.md)
  - [5.1 Integration and Fixture Tests](5.1-integration-and-fixture-tests.md)
  - [5.2 Validation Corpus, Benchmarks and Optimization History](5.2-validation-corpus-benchmarks-and-optimization-history.md)
  - [5.3 CI/CD and Release Pipeline](5.3-ci-cd-and-release-pipeline.md)
- [6 Glossary](6-glossary.md)

## 附：结构清单外的页
- [Cross-Reference Search (findrefs)](x1-cross-reference-search-findrefs.md)
