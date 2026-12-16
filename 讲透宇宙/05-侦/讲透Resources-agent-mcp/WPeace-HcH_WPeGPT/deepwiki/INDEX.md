# DeepWiki 索引 — WPeace-HcH/WPeGPT

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 19 页 · 全文 117971 字符

- [1 WPeGPT Overview](1-wpegpt-overview.md)
  - [1.1 Getting Started: Installation & Configuration](1.1-getting-started-installation-configuration.md)
  - [1.2 Interactive Usage: IDA Pro UI Integration](1.2-interactive-usage-ida-pro-ui-integration.md)
- [2 Core Architecture](2-core-architecture.md)
  - [2.1 WPeGPT.py: The IDA Plugin](2.1-wpegpt.py-the-ida-plugin.md)
  - [2.2 WPeServer: TCP Command Interface](2.2-wpeserver-tcp-command-interface.md)
  - [2.3 wpe_ai_controller.py: External Orchestration Controller](2.3-wpe-ai-controller.py-external-orchestration-controller.md)
- [3 Automated Analysis Pipeline](3-automated-analysis-pipeline.md)
  - [3.1 Analysis Modes: Light, Full, and Vuln](3.1-analysis-modes-light-full-and-vuln.md)
  - [3.2 Phase 1: Global Scan — String Classification & Network IoC Extraction](3.2-phase-1-global-scan-string-classification-network-ioc-extraction.md)
  - [3.3 Phase 2: Critical Path Analysis — Function Scoring & BFS Traversal](3.3-phase-2-critical-path-analysis-function-scoring-bfs-traversal.md)
  - [3.4 Phase 3: Full Scan & Conclusion Generation](3.4-phase-3-full-scan-conclusion-generation.md)
- [4 AI Integration & LLM Communication](4-ai-integration-llm-communication.md)
  - [4.1 Supported LLM Providers & API Configuration](4.1-supported-llm-providers-api-configuration.md)
  - [4.2 Prompt Templates & Analysis Types](4.2-prompt-templates-analysis-types.md)
- [5 Output & Reporting](5-output-reporting.md)
  - [5.1 IDA Database Annotations](5.1-ida-database-annotations.md)
  - [5.2 WPeAI_Results Report Directory](5.2-wpeai-results-report-directory.md)
- [6 Glossary](6-glossary.md)
