# DeepWiki 索引 — bytedance/appshark

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 18 页 · 全文 240932 字符

- [1 Overview](1-overview.md)
- [2 Core Architecture](2-core-architecture.md)
  - [2.1 APK Processing](2.1-apk-processing.md)
  - [2.2 Static Analysis Preprocessing](2.2-static-analysis-preprocessing.md)
- [3 Taint Analysis System](3-taint-analysis-system.md)
  - [3.1 Pointer Analysis](3.1-pointer-analysis.md)
  - [3.2 Taint Path Finding](3.2-taint-path-finding.md)
  - [3.3 Sanitizer System](3.3-sanitizer-system.md)
- [4 Rule Definition](4-rule-definition.md)
  - [4.1 Analysis Modes](4.1-analysis-modes.md)
  - [4.2 Source, Sink, and Sanitizer Definition](4.2-source-sink-and-sanitizer-definition.md)
- [5 Usage and Configuration](5-usage-and-configuration.md)
  - [5.1 Command Line Interface](5.1-command-line-interface.md)
  - [5.2 Engine Configuration](5.2-engine-configuration.md)
- [6 Results and Reporting](6-results-and-reporting.md)
  - [6.1 Vulnerability Report Format](6.1-vulnerability-report-format.md)
- [7 Performance Monitoring](7-performance-monitoring.md)
- [8 Troubleshooting and FAQ](8-troubleshooting-and-faq.md)
