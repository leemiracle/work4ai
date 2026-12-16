# DeepWiki 索引 — VoidSec/DriverBuddyReloaded

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 19 页 · 全文 113615 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started: Installation & Usage](1.1-getting-started-installation-usage.md)
  - [1.2 Output Artifacts & Reporting](1.2-output-artifacts-reporting.md)
- [2 Plugin Architecture](2-plugin-architecture.md)
  - [2.1 Plugin Entry Point & UI Hooks](2.1-plugin-entry-point-ui-hooks.md)
  - [2.2 Analysis Orchestration (utils.py)](2.2-analysis-orchestration-utils.py.md)
- [3 Driver Framework Analysis](3-driver-framework-analysis.md)
  - [3.1 WDM Driver Analysis (wdm.py)](3.1-wdm-driver-analysis-wdm.py.md)
  - [3.2 WDF Driver Analysis (wdf.py & wdf_structs.py)](3.2-wdf-driver-analysis-wdf.py-wdf-structs.py.md)
- [4 IOCTL Decoding](4-ioctl-decoding.md)
  - [4.1 IOCTL Bit-Field Decoder (ioctl_decoder.py)](4.1-ioctl-bit-field-decoder-ioctl-decoder.py.md)
  - [4.2 IOCTL Discovery Heuristics](4.2-ioctl-discovery-heuristics.md)
- [5 Vulnerability & Security Scanning](5-vulnerability-security-scanning.md)
  - [5.1 Vulnerable Function Signature Lists](5.1-vulnerable-function-signature-lists.md)
  - [5.2 Opcode & Instruction Pattern Scanner (find_opcodes.py)](5.2-opcode-instruction-pattern-scanner-find-opcodes.py.md)
- [6 Metadata Extraction Utilities](6-metadata-extraction-utilities.md)
  - [6.1 Device Name Finder (device_name_finder.py)](6.1-device-name-finder-device-name-finder.py.md)
  - [6.2 Pool Tag Extractor (dump_pool_tags.py)](6.2-pool-tag-extractor-dump-pool-tags.py.md)
- [7 Glossary](7-glossary.md)
