# DeepWiki 索引 — mahdamin/esp-idf-injection-ng

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 17 页 · 全文 94674 字符

- [1 Project Overview](1-project-overview.md)
  - [1.1 Background and Motivation](1.1-background-and-motivation.md)
  - [1.2 Repository Structure and Build Environment](1.2-repository-structure-and-build-environment.md)
- [2 The Patch System](2-the-patch-system.md)
  - [2.1 patch_libnet80211.sh Script Internals](2.1-patch-libnet80211.sh-script-internals.md)
  - [2.2 Linker-Level Bypass Analysis](2.2-linker-level-bypass-analysis.md)
- [3 Example Firmware (injection_demo)](3-example-firmware-injection-demo.md)
  - [3.1 Build, Flash, and Configuration](3.1-build-flash-and-configuration.md)
  - [3.2 Frame Variants and main.c Architecture](3.2-frame-variants-and-main.c-architecture.md)
- [4 Verification Evidence](4-verification-evidence.md)
  - [4.1 Serial Log and ESP32 Output Verification](4.1-serial-log-and-esp32-output-verification.md)
  - [4.2 Over-the-Air Capture and tshark Analysis](4.2-over-the-air-capture-and-tshark-analysis.md)
  - [4.3 Hostapd SAE Roundtrip Verification](4.3-hostapd-sae-roundtrip-verification.md)
- [5 Caveats, Limitations, and Ethical Use](5-caveats-limitations-and-ethical-use.md)
  - [5.1 Technical Limitations and Downstream Constraints](5.1-technical-limitations-and-downstream-constraints.md)
  - [5.2 Ethical Use and Legal Considerations](5.2-ethical-use-and-legal-considerations.md)
- [6 Glossary](6-glossary.md)
