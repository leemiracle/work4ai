# DeepWiki 索引 — bl4ckr0ss3/knife

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 22 页 · 全文 421227 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started and Build Configuration](1.1-getting-started-and-build-configuration.md)
  - [1.2 Release History and Roadmap](1.2-release-history-and-roadmap.md)
- [2 Binary Format Layer](2-binary-format-layer.md)
  - [2.1 PE, ELF and Mach-O Parsers](2.1-pe-elf-and-mach-o-parsers.md)
  - [2.2 Symbols, PDB and Demangling](2.2-symbols-pdb-and-demangling.md)
- [3 Analysis Engine](3-analysis-engine.md)
  - [3.1 Disassembly, Function Recovery and Caching](3.1-disassembly-function-recovery-and-caching.md)
  - [3.2 Graphs and Reachability](3.2-graphs-and-reachability.md)
  - [3.3 Decompiler (Typed IR / pseudo)](3.3-decompiler-typed-ir-pseudo.md)
  - [3.4 Security Analysis](3.4-security-analysis.md)
- [4 Workspace, Database and Stable API](4-workspace-database-and-stable-api.md)
  - [4.1 Session and Annotation Database](4.1-session-and-annotation-database.md)
  - [4.2 src/api Facade Modules](4.2-src-api-facade-modules.md)
- [5 Front Ends](5-front-ends.md)
  - [5.1 Command-Line Interface](5.1-command-line-interface.md)
  - [5.2 Terminal Workstation (TUI)](5.2-terminal-workstation-tui.md)
  - [5.3 MCP Server and Tool Catalog](5.3-mcp-server-and-tool-catalog.md)
- [6 Development, Testing and Release](6-development-testing-and-release.md)
  - [6.1 Testing and Robustness](6.1-testing-and-robustness.md)
  - [6.2 CI, Release and Demo Assets](6.2-ci-release-and-demo-assets.md)
- [7 Glossary](7-glossary.md)

## 附：结构清单外的页
- [Audit: Argument Provenance Bug Finder](x1-audit-argument-provenance-bug-finder.md)
- [Control-Flow Structuring and Type Recovery](x2-control-flow-structuring-and-type-recovery.md)
- [IR Lifting and Dataflow](x3-ir-lifting-and-dataflow.md)
- [Kernel Driver and BYOVD Analysis](x4-kernel-driver-and-byovd-analysis.md)
- [TUI Commands, Navigation and Explorer](x5-tui-commands-navigation-and-explorer.md)
- [TUI Rendering and Layout](x6-tui-rendering-and-layout.md)
- [Triage, Hardening, Capabilities and Signatures](x7-triage-hardening-capabilities-and-signatures.md)
