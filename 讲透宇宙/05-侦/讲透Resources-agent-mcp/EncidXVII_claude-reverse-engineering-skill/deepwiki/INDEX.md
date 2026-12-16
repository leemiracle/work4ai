# DeepWiki 索引 — EncidXVII/claude-reverse-engineering-skill

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 24 页 · 全文 181314 字符

- [1 Overview](1-overview.md)
  - [1.1 Installation and Distribution](1.1-installation-and-distribution.md)
  - [1.2 Safety, Scope and Privacy](1.2-safety-scope-and-privacy.md)
- [2 Skill Architecture and Workflow](2-skill-architecture-and-workflow.md)
  - [2.1 SKILL.md Routing Table](2.1-skill.md-routing-table.md)
  - [2.2 Reporting and Findings Template](2.2-reporting-and-findings-template.md)
- [3 Analysis Scripts](3-analysis-scripts.md)
  - [3.1 triage.py — Artifact Identification](3.1-triage.py-artifact-identification.md)
  - [3.2 app_inspect.py — Platform Metadata](3.2-app-inspect.py-platform-metadata.md)
  - [3.3 extract_endpoints.py — Network and Crypto Surface](3.3-extract-endpoints.py-network-and-crypto-surface.md)
  - [3.4 check_tools.py — Environment Discovery](3.4-check-tools.py-environment-discovery.md)
  - [3.5 Ghidra Headless Export Scripts](3.5-ghidra-headless-export-scripts.md)
- [4 Reference Playbooks](4-reference-playbooks.md)
  - [4.1 Native Binaries and Managed Bytecode](4.1-native-binaries-and-managed-bytecode.md)
  - [4.2 Mobile: Android and iOS](4.2-mobile-android-and-ios.md)
  - [4.3 Web, Frameworks and Packagers](4.3-web-frameworks-and-packagers.md)
  - [4.4 Firmware and Embedded](4.4-firmware-and-embedded.md)
  - [4.5 Dynamic Analysis, Malware and Diffing](4.5-dynamic-analysis-malware-and-diffing.md)
  - [4.6 MCP Server Integrations](4.6-mcp-server-integrations.md)
- [5 Quality Assurance](5-quality-assurance.md)
  - [5.1 Test Suite (tests/test_scripts.py)](5.1-test-suite-tests-test-scripts.py.md)
  - [5.2 CI: validate.yml](5.2-ci-validate.yml.md)
  - [5.3 Evals (trigger and behavioral)](5.3-evals-trigger-and-behavioral.md)
- [6 Glossary](6-glossary.md)
