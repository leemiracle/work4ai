# DeepWiki 索引 — SetsunaYukiOvO/x64dbg-mcp

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 26 页 · 全文 194962 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started](1.1-getting-started.md)
  - [1.2 Configuration Reference](1.2-configuration-reference.md)
- [2 Architecture Overview](2-architecture-overview.md)
  - [2.1 Plugin Entry Point and Lifecycle](2.1-plugin-entry-point-and-lifecycle.md)
  - [2.2 Core Infrastructure](2.2-core-infrastructure.md)
- [3 Communication Layer](3-communication-layer.md)
  - [3.1 HTTP and SSE Server (MCPHttpServer)](3.1-http-and-sse-server-mcphttpserver.md)
  - [3.2 TCP Server and Connection Manager](3.2-tcp-server-and-connection-manager.md)
- [4 Business Logic Layer](4-business-logic-layer.md)
  - [4.1 Debug Control and Execution](4.1-debug-control-and-execution.md)
  - [4.2 Memory, Register, and Stack Managers](4.2-memory-register-and-stack-managers.md)
  - [4.3 Breakpoint Manager](4.3-breakpoint-manager.md)
  - [4.4 Disassembly Engine and Symbol Resolver](4.4-disassembly-engine-and-symbol-resolver.md)
  - [4.5 Thread Manager](4.5-thread-manager.md)
  - [4.6 Dump Manager and PE Unpacking](4.6-dump-manager-and-pe-unpacking.md)
- [5 Handler Layer](5-handler-layer.md)
  - [5.1 Debug, Register, and State Handlers](5.1-debug-register-and-state-handlers.md)
  - [5.2 Memory, Script, and Stack Handlers](5.2-memory-script-and-stack-handlers.md)
  - [5.3 Disassembly, Symbol, Module, and Thread Handlers](5.3-disassembly-symbol-module-and-thread-handlers.md)
  - [5.4 Dump and Breakpoint Handlers](5.4-dump-and-breakpoint-handlers.md)
- [6 Utilities and SDK Integration](6-utilities-and-sdk-integration.md)
  - [6.1 StringUtils and ThreadPool](6.1-stringutils-and-threadpool.md)
  - [6.2 x64dbg Plugin SDK Integration](6.2-x64dbg-plugin-sdk-integration.md)
- [7 Client Integration and Examples](7-client-integration-and-examples.md)
- [8 Glossary](8-glossary.md)

## 附：结构清单外的页
- [MCP Registries: Tools, Resources, and Prompts](x1-mcp-registries-tools-resources-and-prompts.md)
- [MethodDispatcher and JSON-RPC Pipeline](x2-methoddispatcher-and-json-rpc-pipeline.md)
- [Permission System and Security](x3-permission-system-and-security.md)
