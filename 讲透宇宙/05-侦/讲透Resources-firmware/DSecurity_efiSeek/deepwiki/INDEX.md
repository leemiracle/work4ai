# DeepWiki 索引 — DSecurity/efiSeek

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 22 页 · 全文 419497 字符

- [1 efiSeek Overview](1-efiseek-overview.md)
  - [1.1 Getting Started](1.1-getting-started.md)
  - [1.2 UEFI and Firmware Analysis Concepts](1.2-uefi-and-firmware-analysis-concepts.md)
- [2 Architecture Overview](2-architecture-overview.md)
  - [2.1 Analysis Pipeline](2.1-analysis-pipeline.md)
  - [2.2 Metadata Storage System](2.2-metadata-storage-system.md)
- [3 Core Components](3-core-components.md)
  - [3.1 EfiSeekAnalyzer - Plugin Entry Point](3.1-efiseekanalyzer-plugin-entry-point.md)
  - [3.2 EfiSeek - Analysis Engine](3.2-efiseek-analysis-engine.md)
  - [3.3 EfiUtils - Utility Layer](3.3-efiutils-utility-layer.md)
- [4 Analysis Components](4-analysis-components.md)
  - [4.1 FuncParamForwarding - Parameter Tracking](4.1-funcparamforwarding-parameter-tracking.md)
  - [4.2 VarnodeConverter - Pcode Analysis](4.2-varnodeconverter-pcode-analysis.md)
  - [4.3 Guid - GUID Representation](4.3-guid-guid-representation.md)
- [5 Automation and Scripts](5-automation-and-scripts.md)
  - [5.1 TransferEfiFilesToProject - SMI Module Sorter](5.1-transferefifilestoproject-smi-module-sorter.md)
- [6 Data Resources](6-data-resources.md)
  - [6.1 GDT Type Definition Archives](6.1-gdt-type-definition-archives.md)
  - [6.2 GUID Database](6.2-guid-database.md)
- [7 Development Guide](7-development-guide.md)
  - [7.1 Build System](7.1-build-system.md)
  - [7.2 Project Structure](7.2-project-structure.md)

## 附：结构清单外的页
- [GUID Discovery and Categorization](x1-guid-discovery-and-categorization.md)
- [Protocol Analysis](x2-protocol-analysis.md)
- [SMI Handler Detection](x3-smi-handler-detection.md)
