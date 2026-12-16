# DeepWiki 索引 — ReverseApple/gxpc

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 18 页 · 全文 93769 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started & Installation](1.1-getting-started-installation.md)
  - [1.2 CLI Usage and Flags](1.2-cli-usage-and-flags.md)
- [2 Go Host Application](2-go-host-application.md)
  - [2.1 Command Entrypoint and Frida Session Lifecycle](2.1-command-entrypoint-and-frida-session-lifecycle.md)
  - [2.2 Agent Staging and Compilation](2.2-agent-staging-and-compilation.md)
  - [2.3 Message Handling, Filtering and Output Formatting](2.3-message-handling-filtering-and-output-formatting.md)
  - [2.4 Logging Subsystem](2.4-logging-subsystem.md)
  - [2.5 Offsets Configuration Store](2.5-offsets-configuration-store.md)
- [3 Frida Agent (script.ts)](3-frida-agent-script.ts.md)
  - [3.1 XPC Hooks and CModule Trampolines](3.1-xpc-hooks-and-cmodule-trampolines.md)
  - [3.2 XPC Object Parsing and bplist Decoding](3.2-xpc-object-parsing-and-bplist-decoding.md)
  - [3.3 RPC setup() and Symbol Offset Resolution](3.3-rpc-setup-and-symbol-offset-resolution.md)
- [4 Build, Release and Repository Infrastructure](4-build-release-and-repository-infrastructure.md)
  - [4.1 Release Workflow and GoReleaser](4.1-release-workflow-and-goreleaser.md)
  - [4.2 Frida Devkit Install Action](4.2-frida-devkit-install-action.md)
  - [4.3 Dependencies and Repo Meta](4.3-dependencies-and-repo-meta.md)
- [5 Glossary](5-glossary.md)
