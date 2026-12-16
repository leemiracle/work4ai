# DeepWiki 索引 — mrphrazer/binary-ninja-headless-mcp

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 23 页 · 全文 159700 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started and Configuration](1.1-getting-started-and-configuration.md)
  - [1.2 Repository Layout and Docs](1.2-repository-layout-and-docs.md)
- [2 MCP Server Layer](2-mcp-server-layer.md)
  - [2.1 JSON-RPC Protocol and Transports](2.1-json-rpc-protocol-and-transports.md)
  - [2.2 Tool Catalog and Definitions](2.2-tool-catalog-and-definitions.md)
  - [2.3 Tool Handler Routing](2.3-tool-handler-routing.md)
- [3 Binary Ninja Backend](3-binary-ninja-backend.md)
  - [3.1 Sessions, Modes and Safety](3.1-sessions-modes-and-safety.md)
  - [3.2 Analysis and Task Lifecycle](3.2-analysis-and-task-lifecycle.md)
  - [3.3 Inspection Capabilities](3.3-inspection-capabilities.md)
  - [3.4 Mutation Capabilities](3.4-mutation-capabilities.md)
  - [3.5 Generic API Bridge (binja.call / binja.eval)](3.5-generic-api-bridge-binja.call-binja.eval.md)
- [4 binja_cli Command-Line Client](4-binja-cli-command-line-client.md)
  - [4.1 Commands, Flags and Schema Coercion](4.1-commands-flags-and-schema-coercion.md)
  - [4.2 Transports and Managed Servers](4.2-transports-and-managed-servers.md)
  - [4.3 CLI Verification Harness](4.3-cli-verification-harness.md)
- [5 Testing, Fuzzing and CI](5-testing-fuzzing-and-ci.md)
  - [5.1 Fake Binary Ninja Backend](5.1-fake-binary-ninja-backend.md)
  - [5.2 Feature Fuzzer](5.2-feature-fuzzer.md)
  - [5.3 Lifecycle Fuzzer and Adversarial Tests](5.3-lifecycle-fuzzer-and-adversarial-tests.md)
  - [5.4 Test Suite Organization and CI](5.4-test-suite-organization-and-ci.md)
- [6 Glossary](6-glossary.md)
