# DeepWiki 索引 — rtfmkiesel/advantage

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 19 页 · 全文 100381 字符

- [1 Overview](1-overview.md)
  - [1.1 Background & Security Research Context](1.1-background-security-research-context.md)
  - [1.2 Build & Setup](1.2-build-setup.md)
- [2 Architecture & Execution Flow](2-architecture-execution-flow.md)
  - [2.1 Controller & Entry Point (main.go)](2.1-controller-entry-point-main.go.md)
  - [2.2 Process Discovery & Signature Verification](2.2-process-discovery-signature-verification.md)
  - [2.3 Shellcode Injection (injector package)](2.3-shellcode-injection-injector-package.md)
  - [2.4 Payload Server & Stage Communication](2.4-payload-server-stage-communication.md)
  - [2.5 Shellcode Stub (stub/main.go)](2.5-shellcode-stub-stub-main.go.md)
- [3 User Interfaces](3-user-interfaces.md)
  - [3.1 CLI Mode](3.1-cli-mode.md)
  - [3.2 Web UI Mode](3.2-web-ui-mode.md)
- [4 Frida Instrumentation Scripts](4-frida-instrumentation-scripts.md)
  - [4.1 rpc_dump_contracts.js — Contract Discovery](4.1-rpc-dump-contracts.js-contract-discovery.md)
  - [4.2 rpc_dump_requests.js — Full Request Logging](4.2-rpc-dump-requests.js-full-request-logging.md)
- [5 Registry & Diagnostic Helpers](5-registry-diagnostic-helpers.md)
  - [5.1 enable_vantage_cdp.reg — Debug Port](5.1-enable-vantage-cdp.reg-debug-port.md)
  - [5.2 enable_vantage_logs.reg — Verbose Logging](5.2-enable-vantage-logs.reg-verbose-logging.md)
- [6 Glossary](6-glossary.md)
