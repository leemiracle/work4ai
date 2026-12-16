# DeepWiki 索引 — marcosd4h/DeepExtractIDA

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 27 页 · 全文 186450 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started & Installation](1.1-getting-started-installation.md)
  - [1.2 Execution Modes: GUI vs Headless](1.2-execution-modes-gui-vs-headless.md)
  - [1.3 Configuration and CLI Flags](1.3-configuration-and-cli-flags.md)
- [2 Extraction Pipeline](2-extraction-pipeline.md)
  - [2.1 Pipeline Orchestration and Function Extraction](2.1-pipeline-orchestration-and-function-extraction.md)
  - [2.2 PE Metadata and Imports/Globals](2.2-pe-metadata-and-imports-globals.md)
  - [2.3 Code Analysis Modules](2.3-code-analysis-modules.md)
- [3 Data Storage Layer](3-data-storage-layer.md)
  - [3.1 Database Schema and Migrations](3.1-database-schema-and-migrations.md)
  - [3.2 Connection Management and PRAGMAs](3.2-connection-management-and-pragmas.md)
  - [3.3 JSON Safety and Field Limits](3.3-json-safety-and-field-limits.md)
- [4 Output Generation](4-output-generation.md)
  - [4.1 C++ Generator and Documentation](4.1-c-generator-and-documentation.md)
  - [4.2 Assembly Generator](4.2-assembly-generator.md)
  - [4.3 Function Index and Module Profile](4.3-function-index-and-module-profile.md)
- [5 Batch Automation](5-batch-automation.md)
  - [5.1 headless_batch_extractor.ps1 Reference](5.1-headless-batch-extractor.ps1-reference.md)
  - [5.2 Symbols and Incremental State Tracking](5.2-symbols-and-incremental-state-tracking.md)
  - [5.3 AI Runtime Integration](5.3-ai-runtime-integration.md)
- [6 Reference Data and Constants](6-reference-data-and-constants.md)
  - [6.1 constants.py Tunables and Heuristics](6.1-constants.py-tunables-and-heuristics.md)
  - [6.2 Bundled Data and Dependencies](6.2-bundled-data-and-dependencies.md)
- [7 Development and Release](7-development-and-release.md)
  - [7.1 Test Suite](7.1-test-suite.md)
  - [7.2 CI and Release Workflow](7.2-ci-and-release-workflow.md)
- [8 Glossary](8-glossary.md)

## 附：结构清单外的页
- [Control Flow, Loops and Stack Frames](x1-control-flow-loops-and-stack-frames.md)
- [Cross-References, Thunks and Dangerous APIs](x2-cross-references-thunks-and-dangerous-apis.md)
- [Experimental: VTables, Indirect Calls, Interprocedural Flow](x3-experimental-vtables-indirect-calls-interprocedural-flow.md)
- [String Analysis](x4-string-analysis.md)
