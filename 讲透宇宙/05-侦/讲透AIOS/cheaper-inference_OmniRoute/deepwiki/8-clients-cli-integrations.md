<!-- source: DeepWiki mcp.deepwiki.com · repo cheaper-inference/OmniRoute · page 8 Clients, CLI & Integrations · fetched 2026-11-16 -->

# Clients, CLI & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/cli/commands/backup.mjs](bin/cli/commands/backup.mjs)
- [bin/cli/commands/eval.mjs](bin/cli/commands/eval.mjs)
- [bin/cli/commands/fcc-claude.mjs](bin/cli/commands/fcc-claude.mjs)
- [bin/cli/commands/keys.mjs](bin/cli/commands/keys.mjs)
- [bin/cli/commands/logs.mjs](bin/cli/commands/logs.mjs)
- [bin/cli/commands/oauth.mjs](bin/cli/commands/oauth.mjs)
- [bin/cli/commands/providers.mjs](bin/cli/commands/providers.mjs)
- [bin/cli/commands/registry.mjs](bin/cli/commands/registry.mjs)
- [bin/cli/commands/test-provider.mjs](bin/cli/commands/test-provider.mjs)
- [bin/cli/commands/tunnel.mjs](bin/cli/commands/tunnel.mjs)
- [bin/cli/locales/en.json](bin/cli/locales/en.json)
- [bin/cli/locales/pt-BR.json](bin/cli/locales/pt-BR.json)
- [bin/cli/provider-node-key.mjs](bin/cli/provider-node-key.mjs)
- [bin/cli/tui/EvalWatch.jsx](bin/cli/tui/EvalWatch.jsx)
- [bin/cli/tui/OAuthFlow.jsx](bin/cli/tui/OAuthFlow.jsx)
- [bin/cli/tui/ProvidersTestAll.jsx](bin/cli/tui/ProvidersTestAll.jsx)
- [bin/cli/utils/claudeWindowEnv.mjs](bin/cli/utils/claudeWindowEnv.mjs)
- [changelog.d/fixes/19465-backup-restore-zero-files.md](changelog.d/fixes/19465-backup-restore-zero-files.md)
- [changelog.d/fixes/19465-claude-compact-window-per-model.md](changelog.d/fixes/19465-claude-compact-window-per-model.md)
- [changelog.d/fixes/19465-pid-identity-before-signal.md](changelog.d/fixes/19465-pid-identity-before-signal.md)
- [open-sse/mcp-server/__tests__/advancedTools.test.ts](open-sse/mcp-server/__tests__/advancedTools.test.ts)
- [open-sse/mcp-server/__tests__/essentialTools.test.ts](open-sse/mcp-server/__tests__/essentialTools.test.ts)
- [open-sse/mcp-server/__tests__/lazyApiKeyDb.test.ts](open-sse/mcp-server/__tests__/lazyApiKeyDb.test.ts)
- [open-sse/mcp-server/__tests__/radarCatalogTool.test.ts](open-sse/mcp-server/__tests__/radarCatalogTool.test.ts)
- [open-sse/mcp-server/analyticsShape.ts](open-sse/mcp-server/analyticsShape.ts)
- [open-sse/mcp-server/catalog.ts](open-sse/mcp-server/catalog.ts)
- [open-sse/mcp-server/httpAuthContext.ts](open-sse/mcp-server/httpAuthContext.ts)
- [open-sse/mcp-server/internalFetch.ts](open-sse/mcp-server/internalFetch.ts)
- [open-sse/mcp-server/mcpCallerIdentity.ts](open-sse/mcp-server/mcpCallerIdentity.ts)
- [open-sse/mcp-server/radarCatalog.ts](open-sse/mcp-server/radarCatalog.ts)
- [open-sse/mcp-server/schemas/index.ts](open-sse/mcp-server/schemas/index.ts)
- [open-sse/mcp-server/schemas/listModelsCatalog.ts](open-sse/mcp-server/schemas/listModelsCatalog.ts)
- [open-sse/mcp-server/schemas/tools.ts](open-sse/mcp-server/schemas/tools.ts)
- [open-sse/mcp-server/server.ts](open-sse/mcp-server/server.ts)
- [open-sse/mcp-server/tools/advancedTools.ts](open-sse/mcp-server/tools/advancedTools.ts)
- [open-sse/mcp-server/tools/pickFastestModel.ts](open-sse/mcp-server/tools/pickFastestModel.ts)
- [src/shared/constants/mcpScopes.ts](src/shared/constants/mcpScopes.ts)
- [tests/unit/cli-eval-commands.test.ts](tests/unit/cli-eval-commands.test.ts)
- [tests/unit/cli-expanded-commands.test.ts](tests/unit/cli-expanded-commands.test.ts)
- [tests/unit/cli-keys-api-key-fallback.test.ts](tests/unit/cli-keys-api-key-fallback.test.ts)
- [tests/unit/cli-oauth-commands.test.ts](tests/unit/cli-oauth-commands.test.ts)
- [tests/unit/cli-provider-node-key-13452.test.ts](tests/unit/cli-provider-node-key-13452.test.ts)
- [tests/unit/cli-provider-test-routes-10570.test.ts](tests/unit/cli-provider-test-routes-10570.test.ts)
- [tests/unit/cli-providers-metrics.test.ts](tests/unit/cli-providers-metrics.test.ts)
- [tests/unit/cli-tunnel-create-command.test.ts](tests/unit/cli-tunnel-create-command.test.ts)
- [tests/unit/cli/fcc-claude.test.ts](tests/unit/cli/fcc-claude.test.ts)
- [tests/unit/compression/ccr-mcp-principal-5649.test.ts](tests/unit/compression/ccr-mcp-principal-5649.test.ts)
- [tests/unit/mcp-advanced-tools-error-sanitization-15159.test.ts](tests/unit/mcp-advanced-tools-error-sanitization-15159.test.ts)
- [tests/unit/mcp-analytics-shape.test.ts](tests/unit/mcp-analytics-shape.test.ts)
- [tests/unit/mcp-internal-hop-caller-auth-15159.test.ts](tests/unit/mcp-internal-hop-caller-auth-15159.test.ts)
- [tests/unit/mcp-internal-hop-error-sanitization-15159.test.ts](tests/unit/mcp-internal-hop-error-sanitization-15159.test.ts)
- [tests/unit/mcp-internal-hop-single-source-15159.test.ts](tests/unit/mcp-internal-hop-single-source-15159.test.ts)
- [tests/unit/mcp-model-catalog.test.ts](tests/unit/mcp-model-catalog.test.ts)
- [tests/unit/mcp-tool-caller-owner.test.ts](tests/unit/mcp-tool-caller-owner.test.ts)
- [tests/unit/nvidia-cli-diagnostics-12849.test.ts](tests/unit/nvidia-cli-diagnostics-12849.test.ts)
- [tests/unit/oauth-device-flow-11164.test.ts](tests/unit/oauth-device-flow-11164.test.ts)
- [tests/unit/probe-12413-antigravity-oauth-redirect-hint.test.ts](tests/unit/probe-12413-antigravity-oauth-redirect-hint.test.ts)
- [tests/unit/provider-node-local-dispatch-13452.test.ts](tests/unit/provider-node-local-dispatch-13452.test.ts)
- [vitest.mcp.config.ts](vitest.mcp.config.ts)

</details>



## Purpose and scope

OmniRoute can be driven from its CLI, exposed to agent clients through MCP, and used through a desktop application and OpenCode plugins. This page summarizes how those entry points relate to the gateway; implementation details are covered by the child pages. The CLI command registry groups operational, provider, key, backup, tunnel, MCP, and agent-related commands [bin/cli/commands/registry.mjs:30-90](), while the MCP server registers tools that expose gateway capabilities to agent clients [open-sse/mcp-server/server.ts:4-7]().  
Sources: [bin/cli/commands/registry.mjs:30-90](), [open-sse/mcp-server/server.ts:4-7]()

## CLI

The `omniroute` CLI is a broad management and integration surface: its registry includes commands for serving and stopping the gateway, provider and key management, backups, tunnels, MCP, A2A, and client setup flows [bin/cli/commands/registry.mjs:30-90](). For example, the keys command supports adding, listing, removing, rotating, and managing policies for keys [bin/cli/commands/keys.mjs:29-49](), and tunnel commands expose list, create, stop, status, logs, info, and rotate operations [bin/cli/commands/tunnel.mjs:7-80](). CLI messages are localized; the supplied English and Brazilian Portuguese catalogs include setup, diagnostics, provider, and key labels [bin/cli/locales/en.json:1-30](), [bin/cli/locales/pt-BR.json:1-30]().

**Diagram: CLI user intent mapped to command registrations**

```mermaid
flowchart LR
    U["Start or manage gateway"] --> S["registerServe / registerStop"]
    U2["Manage credentials"] --> K["registerKeys / registerOAuth"]
    U3["Manage provider connections"] --> P["registerProviders / registerProvider"]
    U4["Expose or inspect a tunnel"] --> T["registerTunnel"]
    R["registerCommands(program)"] --> S
    R --> K
    R --> P
    R --> T
```

Sources: [bin/cli/commands/registry.mjs:4-5](), [bin/cli/commands/registry.mjs:30-41](), [bin/cli/commands/registry.mjs:92-99](), [bin/cli/commands/registry.mjs:122-130](), [bin/cli/commands/registry.mjs:146-149](), [bin/cli/commands/tunnel.mjs:7-80]()

For command groups, TUI components, setup generators, and CLI behavior, see [CLI (bin/omniroute)](#8.1).

## MCP Server & Agent Frameworks

The `open-sse/mcp-server` integrates with the Model Context Protocol using `McpServer` and `StdioServerTransport`; it imports tool schemas and handlers, as well as scope-enforcement and audit functionality [open-sse/mcp-server/server.ts:4-7](), [open-sse/mcp-server/server.ts:43-51](). Tool definitions use Zod schemas and specify scopes, audit levels, and source endpoints—for example, `omniroute_get_health` declares the `read:health` scope and health-related endpoints [open-sse/mcp-server/schemas/tools.ts:108-118](). The tool catalog also includes operational, inference, web, skills, plugin, memory, and compression tool modules [open-sse/mcp-server/server.ts:78-105]().

**Diagram: Agent intent mapped to MCP code entities**

```mermaid
flowchart LR
    A["Ask for gateway health"] --> T["omniroute_get_health"]
    B["Inspect configured routing combos"] --> C["omniroute_list_combos"]
    D["Simulate a routing decision"] --> E["omniroute_simulate_route"]
    T --> S["MCP_TOOLS and getHealthInput"]
    C --> S2["listCombosInput"]
    E --> S3["simulateRouteInput"]
    S --> M["McpServer in server.ts"]
    S2 --> M
    S3 --> M
    M --> G["scope enforcement and audit"]
```

Sources: [open-sse/mcp-server/schemas/tools.ts:38-39](), [open-sse/mcp-server/schemas/tools.ts:108-118](), [open-sse/mcp-server/schemas/tools.ts:120-164](), [open-sse/mcp-server/server.ts:4-7](), [open-sse/mcp-server/server.ts:43-51](), [open-sse/mcp-server/server.ts:53-69]()

**Diagram: MCP server modules mapped to agent-facing capabilities**

```mermaid
flowchart LR
    U["Agent client"] --> S["open-sse/mcp-server/server.ts"]
    S --> O["opsTools.ts handlers"]
    S --> I["inferenceTools.ts handlers"]
    S --> X["advancedTools.ts handlers"]
    S --> SK["skillTools and agentSkillTools"]
    O --> H["health and combo operations"]
    I --> R["route requests and model catalog"]
    X --> Q["simulate, explain, and recommend routes"]
    SK --> K["skill-related tools"]
```

Sources: [open-sse/mcp-server/server.ts:53-69](), [open-sse/mcp-server/server.ts:78-105](), [open-sse/mcp-server/tools/advancedTools.ts:1-17]()

For MCP transport, schemas, scopes, auditing, A2A/AgentBridge, and skills, see [MCP Server & Agent Frameworks](#8.2).

## Electron Desktop App & OpenCode Plugins

The desktop app and OpenCode plugins provide additional ways to work with OmniRoute alongside the CLI and agent-facing MCP tools. The provided CLI localization catalogs describe setup support for installing and configuring the bundled `@omniroute/opencode-plugin` [bin/cli/locales/en.json:17-30](), [bin/cli/locales/pt-BR.json:17-30](). The CLI registry also includes setup commands for OpenCode and other client tools [bin/cli/commands/registry.mjs:67-82](). For Electron lifecycle and packaging, and plugin package details, see [Electron Desktop App & OpenCode Plugins](#8.3).

Sources: [bin/cli/locales/en.json:17-30](), [bin/cli/locales/pt-BR.json:17-30](), [bin/cli/commands/registry.mjs:67-82]()

---

