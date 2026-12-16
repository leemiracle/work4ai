<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code · extra page MCP Protocol Integration · fetched 2026-11-18 -->

# MCP Protocol Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/ui/commands/mcpCommand.test.ts](packages/cli/src/ui/commands/mcpCommand.test.ts)
- [packages/cli/src/ui/commands/mcpCommand.ts](packages/cli/src/ui/commands/mcpCommand.ts)
- [packages/cli/src/ui/components/mcp/MCPManagementDialog.tsx](packages/cli/src/ui/components/mcp/MCPManagementDialog.tsx)
- [packages/cli/src/ui/components/mcp/constants.ts](packages/cli/src/ui/components/mcp/constants.ts)
- [packages/cli/src/ui/components/mcp/index.ts](packages/cli/src/ui/components/mcp/index.ts)
- [packages/cli/src/ui/components/mcp/steps/AuthenticateStep.tsx](packages/cli/src/ui/components/mcp/steps/AuthenticateStep.tsx)
- [packages/cli/src/ui/components/mcp/steps/ServerDetailStep.tsx](packages/cli/src/ui/components/mcp/steps/ServerDetailStep.tsx)
- [packages/cli/src/ui/components/mcp/steps/ServerListStep.tsx](packages/cli/src/ui/components/mcp/steps/ServerListStep.tsx)
- [packages/cli/src/ui/components/mcp/steps/ToolDetailStep.tsx](packages/cli/src/ui/components/mcp/steps/ToolDetailStep.tsx)
- [packages/cli/src/ui/components/mcp/steps/ToolListStep.tsx](packages/cli/src/ui/components/mcp/steps/ToolListStep.tsx)
- [packages/cli/src/ui/components/mcp/types.ts](packages/cli/src/ui/components/mcp/types.ts)
- [packages/cli/src/ui/components/mcp/utils.ts](packages/cli/src/ui/components/mcp/utils.ts)
- [packages/core/src/mcp/constants.ts](packages/core/src/mcp/constants.ts)
- [packages/core/src/mcp/google-auth-provider.test.ts](packages/core/src/mcp/google-auth-provider.test.ts)
- [packages/core/src/mcp/google-auth-provider.ts](packages/core/src/mcp/google-auth-provider.ts)
- [packages/core/src/mcp/oauth-provider.test.ts](packages/core/src/mcp/oauth-provider.test.ts)
- [packages/core/src/mcp/oauth-provider.ts](packages/core/src/mcp/oauth-provider.ts)
- [packages/core/src/mcp/oauth-token-storage.test.ts](packages/core/src/mcp/oauth-token-storage.test.ts)
- [packages/core/src/mcp/oauth-token-storage.ts](packages/core/src/mcp/oauth-token-storage.ts)
- [packages/core/src/mcp/oauth-utils.test.ts](packages/core/src/mcp/oauth-utils.test.ts)
- [packages/core/src/mcp/oauth-utils.ts](packages/core/src/mcp/oauth-utils.ts)
- [packages/core/src/mcp/sa-impersonation-provider.ts](packages/core/src/mcp/sa-impersonation-provider.ts)
- [packages/core/src/tools/mcp-client-manager.test.ts](packages/core/src/tools/mcp-client-manager.test.ts)
- [packages/core/src/tools/mcp-client-manager.ts](packages/core/src/tools/mcp-client-manager.ts)
- [packages/core/src/tools/mcp-client.test.ts](packages/core/src/tools/mcp-client.test.ts)
- [packages/core/src/tools/mcp-client.ts](packages/core/src/tools/mcp-client.ts)
- [packages/core/src/tools/mcp-lazy-spawn-registration.test.ts](packages/core/src/tools/mcp-lazy-spawn-registration.test.ts)
- [packages/core/src/tools/mcp-tool.test.ts](packages/core/src/tools/mcp-tool.test.ts)
- [packages/core/src/tools/mcp-tool.ts](packages/core/src/tools/mcp-tool.ts)
- [packages/core/src/tools/tool-registry.test.ts](packages/core/src/tools/tool-registry.test.ts)
- [packages/core/src/tools/tool-registry.ts](packages/core/src/tools/tool-registry.ts)
- [packages/core/src/utils/editHelper.test.ts](packages/core/src/utils/editHelper.test.ts)
- [packages/core/src/utils/editHelper.ts](packages/core/src/utils/editHelper.ts)
- [packages/core/src/utils/secure-browser-launcher.test.ts](packages/core/src/utils/secure-browser-launcher.test.ts)
- [packages/core/src/utils/secure-browser-launcher.ts](packages/core/src/utils/secure-browser-launcher.ts)
- [packages/core/src/utils/subagentGenerator.ts](packages/core/src/utils/subagentGenerator.ts)

</details>



This page documents how qwen-code integrates with external [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) servers: how connections are established via `McpClient` (stdio/SSE/StreamableHTTP), how `McpClientManager` coordinates server lifecycles, how tools and prompts (`DiscoveredMCPTool`) are discovered and registered, and how OAuth authentication is handled.

For information on how discovered MCP tools are executed and approved at runtime, see the Tool Execution and Scheduling page ([4.5.4]()). For the user-facing `/mcp` command and management dialog reference, see [6.5]() and [[packages/cli/src/ui/components/mcp/MCPManagementDialog.tsx:52-54]()] respectively. For how `ToolRegistry` aggregates all tool sources, see the Tool System Architecture overview ([4.5]()).

---

## Core Concepts

MCP is a JSON-RPC protocol for exposing tools, prompts, and resources from external processes or HTTP endpoints to LLM clients. qwen-code acts as an MCP **client**: it connects to configured servers, asks each server what tools and prompts it offers, and registers those items into the central `ToolRegistry` and `PromptRegistry` so they are available to the LLM as function declarations.

The integration spans several files in `packages/core/src/`:

| Component | File | Responsibility |
|---|---|---|
| `McpClient` | `tools/mcp-client.ts` | Manages one MCP server connection [[packages/core/src/tools/mcp-client.ts:8-21]()] |
| `McpClientManager` | `tools/mcp-client-manager.ts` | Lifecycle and budget management of all `McpClient` instances [[packages/core/src/tools/mcp-client-manager.ts:10-45]()] |
| `DiscoveredMCPTool` | `tools/mcp-tool.ts` | `DeclarativeTool` wrapper for a discovered MCP tool [[packages/core/src/tools/mcp-tool.ts:188-196]()] |
| `ToolRegistry` | `tools/tool-registry.ts` | Central registry; owns tool collection and routing [[packages/core/src/tools/tool-registry.ts:21-22]()] |
| `MCPOAuthProvider` | `mcp/oauth-provider.ts` | PKCE OAuth flow for remote servers [[packages/core/src/mcp/oauth-provider.ts:154-159]()] |
| `MCPOAuthTokenStorage` | `mcp/oauth-token-storage.ts` | Persists OAuth credentials to disk [[packages/core/src/mcp/oauth-token-storage.ts:1-20]()] |

Sources: [[packages/core/src/tools/mcp-client.ts:1-60]()] [[packages/core/src/tools/mcp-client-manager.ts:1-50]()] [[packages/core/src/tools/mcp-tool.ts:1-35]()] [[packages/core/src/tools/tool-registry.ts:1-25]()]

---

## Architecture Overview

**Diagram: MCP Integration Component Map (Code Entity Space)**

```mermaid
graph TD
    subgraph "packages/core/src/tools"
        TR["ToolRegistry\n(tool-registry.ts)"]
        MCM["McpClientManager\n(mcp-client-manager.ts)"]
        MC["McpClient\n(mcp-client.ts)"]
        DT["DiscoveredMCPTool\n(mcp-tool.ts)"]
    end

    subgraph "packages/core/src/mcp"
        OAP["MCPOAuthProvider\n(oauth-provider.ts)"]
        OATS["MCPOAuthTokenStorage\n(oauth-token-storage.ts)"]
        OU["OAuthUtils\n(oauth-utils.ts)"]
    end

    subgraph "@modelcontextprotocol/client"
        STdio["StdioClientTransport"]
        SSSE["SSEClientTransport"]
        SHTTP["StreamableHTTPClientTransport"]
        Client["Client"]
    end

    TR -->|"owns"| MCM
    MCM -->|"creates"| MC
    MC -->|"uses"| Client
    MC -->|"instantiates"| STdio
    MC -->|"instantiates"| SSSE
    MC -->|"instantiates"| SHTTP
    MC -->|"registers"| DT
    MC -->|"on 401"| OAP
    OAP -->|"stores via"| OATS
    OAP -->|"discovers via"| OU
```

Sources: [[packages/core/src/tools/mcp-client.ts:8-21]()] [[packages/core/src/tools/mcp-client-manager.ts:10-22]()] [[packages/core/src/tools/mcp-tool.ts:188-196]()] [[packages/core/src/mcp/oauth-provider.ts:154-159]()]

---

## Transport Types and Server Configuration

`createTransport()` in [[packages/core/src/tools/mcp-client.ts]()] selects the appropriate MCP SDK transport based on the `MCPServerConfig` fields:

| Config field | Transport class | Protocol |
|---|---|---|
| `command` (+ optional `args`, `env`, `cwd`) | `StdioClientTransport` | stdio (child process) [[packages/core/src/tools/mcp-client.ts:21-21]()] |
| `url` | `SSEClientTransport` | HTTP Server-Sent Events [[packages/core/src/tools/mcp-client.ts:10-10]()] |
| `httpUrl` | `StreamableHTTPClientTransport` | Streamable HTTP [[packages/core/src/tools/mcp-client.ts:11-11]()] |

For stdio servers, environment variables are sanitized and normalized via `sanitizeChildEnv` and `normalizePathEnvForWindows` [[packages/core/src/tools/mcp-client.ts:79-80]()].

**Diagram: Transport Selection Flow**

```mermaid
flowchart TD
    start(["createTransport()"])
    isSdk{"isSdkMcpServerConfig()"}
    isHttp{"config.httpUrl present"}
    isSse{"config.url present"}
    isCmd{"config.command present"}

    SdkTransport["SdkControlClientTransport"]
    StreamHttp["StreamableHTTPClientTransport"]
    SseTransport["SSEClientTransport"]
    StdioTransport["StdioClientTransport"]

    start --> isSdk
    isSdk -->|"yes"| SdkTransport
    isSdk -->|"no"| isHttp
    isHttp -->|"yes"| StreamHttp
    isHttp -->|"no"| isSse
    isSse -->|"yes"| SseTransport
    isSse -->|"no"| isCmd
    isCmd -->|"yes"| StdioTransport
```

Sources: [[packages/core/src/tools/mcp-client.ts:1-50]()] [[packages/core/src/tools/mcp-client.test.ts:45-70]()]

---

## Connection, Discovery, and Lazy Spawn Registration

`McpClientManager` [[packages/core/src/tools/mcp-client-manager.ts:12-21]()] oversees client initialization, maintaining health metrics, and budgeting. During discovery passes, `McpClient` queries connected servers for prompts, resources, and tool declarations.

Tools are wrapped using `mcpToTool` from `@google/genai` and exposed as `DiscoveredMCPTool` instances [[packages/core/src/tools/mcp-tool.ts:188-196]()]. When lazy spawn or deferred registration is active, tools can be cataloged and instantiated dynamically upon first invocation or search.

Sources: [[packages/core/src/tools/mcp-client-manager.ts:10-45]()] [[packages/core/src/tools/mcp-tool.ts:188-196]()] [[packages/core/src/tools/tool-registry.ts:50-58]()]

---

## OAuth Authentication for MCP Servers

Remote MCP servers (SSE and StreamableHTTP) may require OAuth authentication using PKCE.

### MCPOAuthProvider Flow

When a `401` response is encountered, `MCPOAuthProvider` handles discovery and token exchange:
1. `OAuthUtils.discoverOAuthConfig()` fetches authorization metadata [[packages/core/src/mcp/oauth-provider.ts:210-215]()].
2. `MCPOAuthProvider` generates PKCE parameters (`codeVerifier`, `codeChallenge`, `state`) [[packages/core/src/mcp/oauth-provider.ts:222-226]()].
3. A local callback listener captures the authorization code [[packages/core/src/mcp/oauth-provider.ts:7-10]()].
4. Tokens are persisted securely via `MCPOAuthTokenStorage` [[packages/core/src/mcp/oauth-token-storage.ts:1-20]()].

Sources: [[packages/core/src/mcp/oauth-provider.ts:154-226]()] [[packages/core/src/mcp/oauth-token-storage.ts:1-20]()]

---

