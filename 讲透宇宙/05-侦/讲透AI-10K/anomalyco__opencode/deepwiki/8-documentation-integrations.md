<!-- source: DeepWiki mcp.deepwiki.com · repo anomalyco/opencode · page 8 Documentation & Integrations · fetched 2026-11-19 -->

# Documentation & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release/render-winget.sh](.github/release/render-winget.sh)
- [.github/workflows/check-docs.yml](.github/workflows/check-docs.yml)
- [packages/core/src/credential.ts](packages/core/src/credential.ts)
- [packages/core/src/instructions/index.ts](packages/core/src/instructions/index.ts)
- [packages/core/src/integration.ts](packages/core/src/integration.ts)
- [packages/core/src/mcp/client.ts](packages/core/src/mcp/client.ts)
- [packages/core/src/mcp/connection.ts](packages/core/src/mcp/connection.ts)
- [packages/core/src/mcp/event-errors.ts](packages/core/src/mcp/event-errors.ts)
- [packages/core/src/mcp/index.ts](packages/core/src/mcp/index.ts)
- [packages/core/src/mcp/oauth.ts](packages/core/src/mcp/oauth.ts)
- [packages/core/src/mcp/pool.ts](packages/core/src/mcp/pool.ts)
- [packages/core/src/tool/AGENTS.md](packages/core/src/tool/AGENTS.md)
- [packages/core/src/tool/mcp.ts](packages/core/src/tool/mcp.ts)
- [packages/core/src/util/canonical-json.ts](packages/core/src/util/canonical-json.ts)
- [packages/core/test/credential.test.ts](packages/core/test/credential.test.ts)
- [packages/core/test/fixture/mcp.ts](packages/core/test/fixture/mcp.ts)
- [packages/core/test/instructions/index.test.ts](packages/core/test/instructions/index.test.ts)
- [packages/core/test/integration.test.ts](packages/core/test/integration.test.ts)
- [packages/core/test/mcp-events.test.ts](packages/core/test/mcp-events.test.ts)
- [packages/core/test/mcp-oauth.test.ts](packages/core/test/mcp-oauth.test.ts)
- [packages/core/test/mcp.test.ts](packages/core/test/mcp.test.ts)
- [packages/plugin/src/effect/integration.ts](packages/plugin/src/effect/integration.ts)
- [packages/plugin/src/promise/integration.ts](packages/plugin/src/promise/integration.ts)
- [packages/protocol/src/groups/integration.ts](packages/protocol/src/groups/integration.ts)
- [packages/schema/src/credential.ts](packages/schema/src/credential.ts)
- [packages/schema/src/integration.ts](packages/schema/src/integration.ts)
- [packages/schema/src/mcp-event.ts](packages/schema/src/mcp-event.ts)
- [packages/schema/src/mcp.ts](packages/schema/src/mcp.ts)
- [packages/server/src/handlers/integration.ts](packages/server/src/handlers/integration.ts)
- [packages/tui/src/component/dialog-integration.tsx](packages/tui/src/component/dialog-integration.tsx)
- [packages/tui/test/cli/cmd/tui/integration-options.test.ts](packages/tui/test/cli/cmd/tui/integration-options.test.ts)
- [packages/tui/test/cli/tui/dialog-integration.test.tsx](packages/tui/test/cli/tui/dialog-integration.test.tsx)
- [patches/@modelcontextprotocol%2Fclient@2.4.0.patch](patches/@modelcontextprotocol%2Fclient@2.4.0.patch)
- [script/upgrade-mcp-sdk.ts](script/upgrade-mcp-sdk.ts)
- [services/site/src/component/site/css-variants.json](services/site/src/component/site/css-variants.json)
- [services/site/src/component/site/docs-lockup.css](services/site/src/component/site/docs-lockup.css)
- [services/site/src/component/site/docs-lockup.tsx](services/site/src/component/site/docs-lockup.tsx)
- [services/site/src/component/site/docs-version-notice.tsx](services/site/src/component/site/docs-version-notice.tsx)
- [services/site/src/component/site/settings-defaults.json](services/site/src/component/site/settings-defaults.json)
- [services/site/src/component/site/settings.ts](services/site/src/component/site/settings.ts)
- [services/site/src/docs/AGENTS.md](services/site/src/docs/AGENTS.md)
- [services/site/src/docs/client.ts](services/site/src/docs/client.ts)
- [services/site/src/docs/layouts/DocsLayout.tsx](services/site/src/docs/layouts/DocsLayout.tsx)
- [services/site/src/docs/script/build.ts](services/site/src/docs/script/build.ts)
- [services/site/src/docs/styles/docs.css](services/site/src/docs/styles/docs.css)
- [services/site/src/lib/status.ts](services/site/src/lib/status.ts)
- [services/site/src/routes/status.json.ts](services/site/src/routes/status.json.ts)

</details>



This page provides a high-level overview of OpenCode's documentation content, editorial pipelines, external editor and platform integrations, and language server protocol (LSP) / formatter configurations. These components extend OpenCode's core capabilities into developer environments, continuous integration workflows, and IDE ecosystems.

For detailed technical specifications, see the child pages:
- [Editor & Platform Integrations](#8.1) — `sdks/vscode` extension, Zed/ACP integration, GitHub Action automation, Salesforce force-app sample, and `packages/identity` ecosystem listing [services/site/src/docs/client.ts:1-15]().
- [LSP & Formatters](#8.2) — LSP server management and diagnostics, formatter configuration and documentation [services/site/src/docs/styles/docs.css:1-18]().

---

## 8.1. Editor & Platform Integrations

OpenCode integrates external editors, collaboration platforms, and CI/CD automation pipelines with its core engine via the TypeScript SDK and standardized protocols like the Agent Client Protocol (ACP). Core integration management is handled through `Integration.Service` (`packages/core/src/integration.ts`) and credential handling through `Credential.Service` (`packages/core/src/credential.ts`), while user-facing connection flows are exposed via the TUI component `DialogIntegration` (`packages/tui/src/component/dialog-integration.tsx`).

### Integration Protocol Mapping

Diagram: Integration Protocol Mapping
```mermaid
graph TD
    subgraph "Natural Language Space [Integrations]"
        VSCode["VSCode Extension"]
        Zed["Zed Editor"]
        GitHub["GitHub Actions"]
    end
    
    subgraph "Code Entity Space [Protocols & SDKs]"
        SDK["createOpencodeClient"]
        ACP["AgentClientProtocol"]
        IntegrationSvc["Integration.Service"]
    end
    
    subgraph "OpenCode Core [Implementation & Entry Points]"
        ServerRoute["packages/server"]
        CliAcp["packages/cli"]
        CredSvc["Credential.Service"]
    end
    
    VSCode --> SDK
    VSCode --> ServerRoute
    Zed --> ACP
    Zed --> CliAcp
    GitHub --> IntegrationSvc
    IntegrationSvc --> CredSvc
```
Sources: [packages/core/src/integration.ts:1-30](), [packages/core/src/credential.ts:1-25](), [packages/tui/src/component/dialog-integration.tsx:99-171]()

This mapping shows how user-facing editors and automation platforms connect through SDKs, protocol handlers, and core services like `Integration.Service` into the OpenCode runtime.

For details, see [Editor & Platform Integrations](#8.1).

Sources: [packages/core/src/integration.ts:1-50](), [packages/core/src/credential.ts:1-40](), [packages/tui/src/component/dialog-integration.tsx:1-100]()

---

## 8.2. LSP & Formatters

OpenCode supports integration with Language Server Protocol (LSP) servers to deliver code intelligence directly within its editing tools and AI workflows, enabling features such as go-to-definition, symbol search, and diagnostics. Formatting configurations ensure that code generated or modified by AI models adheres to project-specific style guidelines. Editorial presentation and documentation styling are maintained via stylesheets and client scripts (`services/site/src/docs/client.ts`) [services/site/src/docs/client.ts:1-20]().

### LSP and Formatter Architecture

Diagram: LSP and Formatter Architecture
```mermaid
graph TD
    subgraph "Natural Language Space [Code Intelligence]"
        LSPFeatures["LSP Diagnostics"]
        CodeFormatting["Code Formatting"]
    end
    
    subgraph "Code Entity Space [Runtime & Config]"
        LSPTool["McpResourceTools"]
        ConfigSystem["ConfigMCP"]
        DocsClient["services/site/src/docs/client.ts"]
    end
    
    LSPFeatures --> LSPTool
    CodeFormatting --> ConfigSystem
    LSPTool --> ConfigSystem
    DocsClient --> LSPFeatures
```
Sources: [services/site/src/docs/client.ts:1-40](), [services/site/src/docs/styles/docs.css:1-30]()

This diagram illustrates how LSP queries and formatting parameters map to runtime tool implementations and configuration management components within the repository.

For details, see [LSP & Formatters](#8.2).

Sources: [services/site/src/docs/client.ts:1-40](), [services/site/src/docs/styles/docs.css:1-30]()

---

This concludes the high-level overview of OpenCode’s documentation content and integrations. For implementation details and configuration guidance, please refer to the child pages as indicated.

---

