<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 2 Architecture · fetched 2026-11-13 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [packages/mcp/src/index.ts](packages/mcp/src/index.ts)
- [packages/mcp/src/lib/encryption.ts](packages/mcp/src/lib/encryption.ts)
- [packages/mcp/src/lib/mcp-body-error-handler.ts](packages/mcp/src/lib/mcp-body-error-handler.ts)
- [packages/mcp/src/lib/subscriptions.ts](packages/mcp/src/lib/subscriptions.ts)
- [packages/mcp/test/encryption.test.ts](packages/mcp/test/encryption.test.ts)
- [packages/mcp/test/integration.test.ts](packages/mcp/test/integration.test.ts)
- [packages/mcp/test/subscriptions.test.ts](packages/mcp/test/subscriptions.test.ts)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



This document provides an overview of the Context7 system architecture. Context7 is a distributed system consisting of open-source client packages in this monorepo and private backend services. The system enables AI coding assistants to access up-to-date, version-specific documentation through the Model Context Protocol (MCP) and REST API.

## Related Pages

For detailed information on specific architectural components, see:

- **[System Components](#2.1)** — Major system components including the MCP server, CLI, and SDKs.
- **[MCP Server Implementation](#2.2)** — Internal architecture of the MCP server including tool registration, `AsyncLocalStorage` usage [packages/mcp/src/index.ts:114-114](), and the `maybeElicitAuthSignIn` logic [packages/mcp/src/lib/auth/auth-prompt.ts:66-91]().
- **[Transport Layer](#2.3)** — Details on `StdioServerTransport` and `StreamableHTTPServerTransport` implementations [packages/mcp/src/index.ts:4-17]().
- **[Monorepo Structure](#2.4)** — pnpm workspace organization and package dependencies [pnpm-workspace.yaml:1-2]().
- **[Package Overview](#2.5)** — Detailed description of `@upstash/context7-mcp`, `-cli`, `-sdk`, `-tools-ai-sdk`, and `-pi`.
- **[Security Architecture](#2.6)** — Privacy boundaries, JWT validation [packages/mcp/src/lib/jwt.ts:74-120](), and the OAuth 2.0 flow.

## High-Level Architecture

Context7 follows a distributed client-server architecture with three integration layers:

1.  **MCP Protocol** — `@upstash/context7-mcp` server for AI coding assistants.
2.  **REST API** — Direct HTTP access to `api.context7.com/api` endpoints [packages/mcp/src/lib/constants.js:14-14]().
3.  **SDK Libraries** — TypeScript SDK (`@upstash/context7-sdk`) and AI SDK tools (`@upstash/context7-tools-ai-sdk`).

**Context7 System Architecture**

```mermaid
graph TB
    subgraph PublicRepo["Public Monorepo @ github.com/upstash/context7"]
        MCPPkg["@upstash/context7-mcp<br/>packages/mcp/src/index.ts<br/>McpServer class<br/>Tools: resolve-library-id, query-docs"]
        SDKPkg["@upstash/context7-sdk<br/>packages/sdk/src/client.ts<br/>Context7 class<br/>searchLibrary(), getContext()"]
        AISDKPkg["@upstash/context7-tools-ai-sdk<br/>packages/tools-ai-sdk/src/index.ts<br/>resolveLibraryId, queryDocs"]
        CLIPkg["ctx7 CLI<br/>packages/cli/<br/>Skills management<br/>ctx7 setup, ctx7 skills"]
        PIPkg["@upstash/context7-pi<br/>packages/pi/<br/>Pi coding agent extension"]
    end
    
    subgraph MCPClients["30+ MCP Clients"]
        Cursor["Cursor<br/>mcp.json"]
        ClaudeCode["Claude Code<br/>stdio or HTTP"]
        VSCode["VS Code<br/>settings.json"]
    end
    
    subgraph PrivateBackend["Private Backend Infrastructure"]
        MCPEndpoint["mcp.context7.com<br/>StreamableHTTPServerTransport"]
        APIEndpoint["api.context7.com/api<br/>GET /v2/libs/search<br/>GET /v2/context"]
        VectorDB[("Vector Database<br/>Documentation embeddings<br/>LLM reranking engine")]
    end
    
    Cursor -->|"StdioServerTransport"| MCPPkg
    ClaudeCode -->|"stdio or HTTP"| MCPPkg
    VSCode -->|"stdio or HTTP"| MCPPkg
    
    MCPPkg -->|"searchLibraries()<br/>fetchLibraryContext()<br/>packages/mcp/src/lib/api.ts"| APIEndpoint
    SDKPkg -->|"fetch() requests"| APIEndpoint
    AISDKPkg -.->|"uses"| SDKPkg
    CLIPkg -->|"uses"| SDKPkg
    
    MCPEndpoint -->|"proxies to"| APIEndpoint
    APIEndpoint <-->|"semantic search"| VectorDB
```

**Sources:** [packages/mcp/src/index.ts:3-13](), [packages/mcp/src/lib/api.js:110-175](), [packages/mcp/src/lib/constants.js:10-16]()

## Public vs Private Components

The Context7 system separates open-source client components from proprietary backend services.

### Public Components (This Repository)

The monorepo contains multiple packages managed via `pnpm` workspaces [pnpm-workspace.yaml:1-2]().

| Package | Entry Point | Key Entities | Purpose |
| :--- | :--- | :--- | :--- |
| `@upstash/context7-mcp` | `packages/mcp/src/index.ts` | `McpServer`, `StdioServerTransport` | MCP protocol implementation |
| `@upstash/context7-sdk` | `packages/sdk/src/client.ts` | `Context7` class | TypeScript SDK for direct API access |
| `@upstash/context7-tools-ai-sdk` | `packages/tools-ai-sdk/src/index.ts` | `resolveLibraryId`, `queryDocs` | Vercel AI SDK integration |
| `ctx7` CLI | `packages/cli/src/index.ts` | CLI commands | Skills and setup management |
| `@upstash/context7-pi` | `packages/pi/src/index.ts` | Pi tool registration | Extension for Pi coding agent |

### Private Components (External)

Backend infrastructure handles documentation processing, embedding, and semantic search. The `McpServer` interacts with these via the `searchLibraries` and `fetchLibraryContext` functions [packages/mcp/src/lib/api.js:110-175]().

**Backend Component Responsibilities**

```mermaid
graph TB
    subgraph PrivateInfra["Private Infrastructure"]
        HTTPServer["mcp.context7.com<br/>OAuth 2.0 flow<br/>JWT validation"]
        RESTServer["api.context7.com/api<br/>GET /v2/libs/search<br/>GET /v2/context"]
        
        subgraph Processing["Processing & Storage"]
            Parser["Parser Engine<br/>context7.json config"]
            VectorDB[("Vector Database<br/>Code snippet embeddings")]
        end
    end
    
    HTTPServer --> RESTServer
    RESTServer --> Parser
    Parser --> VectorDB
```

**Sources:** [packages/mcp/src/index.ts:16-22](), [packages/mcp/src/lib/api.js:116-151](), [packages/mcp/src/lib/constants.js:14-16]()

## Repository Structure

The codebase uses a `pnpm` workspace structure [pnpm-workspace.yaml:1-2](). It includes shared configuration for linting and formatting at the root level.

**Monorepo Dependency Graph**

```mermaid
graph TB
    subgraph Root["Root Workspace"]
        RootPkg["pnpm-workspace.yaml<br/>packages: ['packages/*']"]
    end
    
    subgraph Pkgs["packages/"]
        MCP["mcp/<br/>@upstash/context7-mcp"]
        SDK["sdk/<br/>@upstash/context7-sdk"]
        AISDK["tools-ai-sdk/<br/>@upstash/context7-tools-ai-sdk"]
        CLI["cli/<br/>ctx7"]
        PI["pi/<br/>@upstash/context7-pi"]
    end
    
    RootPkg --> MCP
    RootPkg --> SDK
    RootPkg --> AISDK
    RootPkg --> CLI
    RootPkg --> PI
    
    AISDK -.-> SDK
    CLI -.-> SDK
```

**Sources:** [pnpm-workspace.yaml:1-2]()

## Communication Patterns

### 1. MCP Protocol (Tool-Based)
The `McpServer` registers two core tools that AI coding assistants invoke [packages/mcp/src/index.ts:183-267]():
- `resolve-library-id`: Maps library names to Context7 IDs using `searchLibraries` [packages/mcp/src/lib/api.js:110-114]().
- `query-docs`: Retrieves documentation using `fetchLibraryContext` [packages/mcp/src/lib/api.js:144-147]().

### 2. SDK Integration (Programmatic)
Applications use the `Context7` class from `@upstash/context7-sdk` to interact with the API directly. The SDK provides methods like `searchLibrary` and `getContext`.

## Transport Mechanisms

The MCP server supports two transport protocols selected via the `--transport` CLI flag [packages/mcp/src/index.ts:68-68]().

- **stdio**: Uses `StdioServerTransport` for local process communication [packages/mcp/src/index.ts:4-4](). This is the default mode [packages/mcp/src/index.ts:90-90]().
- **http**: Uses `StreamableHTTPServerTransport` with an Express server for remote connections [packages/mcp/src/index.ts:16-17]().

**Transport Implementation**

| Transport | Implementation Class | Context Management |
| :--- | :--- | :--- |
| **stdio** | `StdioServerTransport` | Global variables (`stdioApiKey`, `stdioSessionId`) [packages/mcp/src/index.ts:119-122]() |
| **http** | `StreamableHTTPServerTransport` | `AsyncLocalStorage<ClientContext>` [packages/mcp/src/index.ts:114-114]() |

**Sources:** [packages/mcp/src/index.ts:3-17](), [packages/mcp/src/index.ts:68-122]()

## Authentication and Elicitation

Context7 uses a tiered authentication system:

1.  **API Key**: Standard authentication using the `ctx7sk-` prefix. In `stdio` mode, this is passed via `--api-key` [packages/mcp/src/index.ts:40-40]().
2.  **OAuth 2.0**: Supported in `http` mode via JWT validation against multiple issuers including Clerk, Microsoft Entra, and Context7's own EMA [packages/mcp/src/lib/jwt.ts:74-120]().
3.  **Auth Elicitation**: If a user is anonymous, the server can nudge them to sign in via the `maybeElicitAuthSignIn` function, which uses the MCP `elicitInput` capability [packages/mcp/src/lib/auth/auth-prompt.ts:66-91]().

**Sources:** [packages/mcp/src/index.ts:15-29](), [packages/mcp/src/lib/auth/auth-prompt.ts:1-40](), [packages/mcp/src/lib/jwt.ts:1-120]()

## Build and Release

The monorepo uses `changesets` for versioning and publishing.

- **Build**: `pnpm build` runs the build script across all packages using `tsup`.
- **Test**: `pnpm test` executes tests using `vitest` [packages/mcp/test/integration.test.ts:1-1]().
- **Release**: Handled via `changeset publish` which updates versions and publishes to npm.

**Sources:** [packages/mcp/test/integration.test.ts:1-1]()

---

