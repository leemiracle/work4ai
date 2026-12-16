# DeepWiki 索引 — mooncat-greenpy/Ghidra_GolangAnalyzerExtension

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 14 页 · 全文 230926 字符

- [1 Overview](1-overview.md)
- [2 Architecture and Components](2-architecture-and-components.md)
- [3 Core Analysis Pipeline](3-core-analysis-pipeline.md)
  - [3.1 Analyzer Entry Point and Configuration](3.1-analyzer-entry-point-and-configuration.md)
  - [3.2 Go Binary Parsing](3.2-go-binary-parsing.md)
  - [3.3 Function Analysis and Modification](3.3-function-analysis-and-modification.md)
- [4 Function Name Guessing](4-function-name-guessing.md)
  - [4.1 FuncNameGuesser - Guessing Orchestrator](4.1-funcnameguesser-guessing-orchestrator.md)
  - [4.2 BSim-Based Guessing](4.2-bsim-based-guessing.md)
  - [4.3 Call Pattern Resources](4.3-call-pattern-resources.md)
  - [4.4 Guessed Name Storage and Confidence](4.4-guessed-name-storage-and-confidence.md)
- [5 Resource Generation Tools](5-resource-generation-tools.md)
  - [5.1 BSim Database and Call Data Extraction](5.1-bsim-database-and-call-data-extraction.md)
  - [5.2 Multi-Version Go Build Scripts](5.2-multi-version-go-build-scripts.md)

## 附：结构清单外的页
- [Architecture-Specific Function Implementations](x1-architecture-specific-function-implementations.md)
- [Source File and Line Mapping](x2-source-file-and-line-mapping.md)
