# DeepWiki 索引 — CalebFenton/dex-oracle

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 21 页 · 全文 119141 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started & CLI Usage](1.1-getting-started-cli-usage.md)
  - [1.2 Deobfuscation Pipeline](1.2-deobfuscation-pipeline.md)
- [2 Smali Input & Parsing Layer](2-smali-input-parsing-layer.md)
  - [2.1 SmaliInput: Disassembly and Recompilation](2.1-smaliinput-disassembly-and-recompilation.md)
  - [2.2 Smali Object Model](2.2-smali-object-model.md)
  - [2.3 Oracle Orchestrator](2.3-oracle-orchestrator.md)
- [3 Plugin System](3-plugin-system.md)
  - [3.1 Plugin Base Class & CommonRegex](3.1-plugin-base-class-commonregex.md)
  - [3.2 Undexguard Plugin](3.2-undexguard-plugin.md)
  - [3.3 Unreflector & String Decryptor Plugins](3.3-unreflector-string-decryptor-plugins.md)
  - [3.4 Indexed Lookup & Bitwise Plugins](3.4-indexed-lookup-bitwise-plugins.md)
- [4 Device Execution Subsystem](4-device-execution-subsystem.md)
  - [4.1 Ruby Driver (ADB Orchestration)](4.1-ruby-driver-adb-orchestration.md)
  - [4.2 Java Driver (org.cf.oracle)](4.2-java-driver-org.cf.oracle.md)
  - [4.3 Invocation Targets & Batch Protocol](4.3-invocation-targets-batch-protocol.md)
  - [4.4 Building the Driver DEX](4.4-building-the-driver-dex.md)
- [5 Development & Testing](5-development-testing.md)
  - [5.1 Test Suite & Fixtures](5.1-test-suite-fixtures.md)
  - [5.2 CI, Linting, and Release](5.2-ci-linting-and-release.md)
- [6 Glossary](6-glossary.md)
