# DeepWiki 索引 — mandiant/STrace

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 21 页 · 全文 229252 字符

- [1 Overview](1-overview.md)
  - [1.1 Architecture](1.1-architecture.md)
  - [1.2 Installation and Usage](1.2-installation-and-usage.md)
- [2 Core Components](2-core-components.md)
  - [2.1 STrace Driver](2.1-strace-driver.md)
  - [2.2 ETW Logging System](2.2-etw-logging-system.md)
  - [2.3 Dynamic Tracing](2.3-dynamic-tracing.md)
  - [2.4 Plugin Interface](2.4-plugin-interface.md)
- [3 Plugins](3-plugins.md)
  - [3.1 Plugin Architecture](3.1-plugin-architecture.md)
  - [3.2 ETW Callback Plugin](3.2-etw-callback-plugin.md)
  - [3.3 File Delete Record Plugin](3.3-file-delete-record-plugin.md)
  - [3.4 Log Syscalls Plugin](3.4-log-syscalls-plugin.md)
  - [3.5 Add New ETW Event Plugin](3.5-add-new-etw-event-plugin.md)
- [4 Tools](4-tools.md)
  - [4.1 PDBReSym](4.1-pdbresym.md)
- [5 Rust Implementation](5-rust-implementation.md)
  - [5.1 WASM Plugin System](5.1-wasm-plugin-system.md)
- [6 Development Guide](6-development-guide.md)
  - [6.1 Building STrace](6.1-building-strace.md)
  - [6.2 Creating Custom Plugins](6.2-creating-custom-plugins.md)
