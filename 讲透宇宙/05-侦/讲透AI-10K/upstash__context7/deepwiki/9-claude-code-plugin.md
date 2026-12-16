<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 9 Claude Code Plugin · fetched 2026-11-19 -->

# Claude Code Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [docs/clients/claude-code.mdx](docs/clients/claude-code.mdx)
- [packages/cli/src/__tests__/plugin-manifests.test.ts](packages/cli/src/__tests__/plugin-manifests.test.ts)
- [plugins/claude/context7/.claude-plugin/plugin.json](plugins/claude/context7/.claude-plugin/plugin.json)
- [plugins/claude/context7/.mcp.json](plugins/claude/context7/.mcp.json)
- [plugins/claude/context7/README.md](plugins/claude/context7/README.md)

</details>



## Purpose and Scope

The Claude Code Plugin is a full-featured integration package for Claude Code that extends beyond basic MCP server functionality. It provides automated skills, dedicated documentation research agents, and custom commands for Context7 documentation retrieval. This integration ensures Claude has access to current documentation directly from source repositories, overcoming the limitations of static training data [docs/clients/claude-code.mdx:1-7]().

This page covers the complete plugin installation and its unique features. For basic MCP server setup in Claude Code without the plugin features, see [Installation](#9.1). For general MCP protocol information, see [MCP Tools Reference](#4).

**Sources:** [docs/clients/claude-code.mdx:1-7](), [plugins/claude/context7/README.md:1-12]()

---

## Plugin Architecture

The Claude Code Plugin consists of four distinct components that work together to provide up-to-date documentation directly from source repositories [plugins/claude/context7/.claude-plugin/plugin.json:1-7]().

### Component Interaction Map

```mermaid
graph TB
    subgraph "Claude Code Environment"
        User["User Prompt"]
        ClaudeCore["Claude Code Engine"]
    end
    
    subgraph "context7-plugin Package"
        MCPServer["MCP Server Component<br/>'resolve-library-id'<br/>'query-docs'"]
        Skill["Skills Component<br/>'documentation-lookup'"]
        Agent["'docs-researcher' Agent<br/>Sonnet Model"]
        Command["Commands Component<br/>'/context7:docs'"]
    end
    
    subgraph "Context7 Backend"
        API["Context7 API<br/>Search & Context Endpoints"]
    end
    
    User -->|"Natural Language"| ClaudeCore
    ClaudeCore -->|"Auto-triggers"| Skill
    ClaudeCore -->|"User executes"| Command
    ClaudeCore -->|"User spawns"| Agent
    
    Skill -->|"Calls Tools"| MCPServer
    Agent -->|"Calls Tools"| MCPServer
    Command -->|"Calls Tools"| MCPServer
    
    MCPServer -->|"HTTPS"| API
```

**Component Responsibilities:**

| Component | Purpose | Invocation Method |
|-----------|---------|-------------------|
| **MCP Server** | Provides core data fetching tools | Background (used by other components) |
| **Skills** | Automatically triggers lookups when libraries are mentioned | Implicit (AI-driven) |
| **Agents** | Performs focused research in a separate, lean context | Explicit (`spawn docs-researcher`) |
| **Commands** | Direct, manual documentation queries | Explicit (`/context7:docs`) |

**Sources:** [docs/clients/claude-code.mdx:45-60](), [plugins/claude/context7/README.md:5-13]()

---

## Installation

The plugin is available through the Context7 marketplace. Installation configures the MCP server, skills, agents, and commands in one workflow [docs/clients/claude-code.mdx:45-52]().

### Marketplace Installation Flow

```mermaid
sequenceDiagram
    participant User
    participant Claude as Claude Code CLI
    participant Mkt as Context7 Marketplace
    
    User->>Claude: /plugin marketplace add upstash/context7
    Claude->>Mkt: Register Marketplace ("upstash/context7")
    User->>Claude: /plugin install context7@context7-marketplace
    Claude->>Mkt: Fetch Plugin Bundle ("context7")
    Mkt-->>Claude: skills, agents, commands
    Note over Claude: Plugin Ready
```

**Commands:**
```bash
/plugin marketplace add upstash/context7
/plugin install context7@context7-marketplace
```
These commands register the `upstash/context7` marketplace and then install the `context7` plugin from that marketplace [docs/clients/claude-code.mdx:49-52](), [plugins/claude/context7/README.md:13-16](). The plugin manifest is defined in [.claude-plugin/marketplace.json:1-14]().

### Authentication
After installation, users need to sign in. This is done via an OAuth device flow, which does not require an API key for basic usage [docs/clients/claude-code.mdx:54-57](), [plugins/claude/context7/README.md:18-21]().

```mermaid
sequenceDiagram
    participant User
    participant Claude as "Claude Code"
    participant Context7MCP as "Context7 MCP Server"
    participant Context7Auth as "Context7 Auth Service"

    User->>Claude: /mcp
    Claude->>User: Select "Context7"
    Claude->>Context7Auth: Initiate OAuth Device Flow
    Context7Auth-->>Claude: Device Code & Verification URL
    Claude->>User: "Open URL and enter code"
    User->>User: (Opens URL in browser, logs in)
    Context7Auth-->>Claude: OAuth Token
    Claude->>Context7MCP: Authenticated Requests (with token)
```

The plugin connects to the hosted Context7 MCP server at `https://mcp.context7.com/mcp` [plugins/claude/context7/.mcp.json:5](). It does not read the `CONTEXT7_API_KEY` environment variable. For headless or CI environments where an API key is preferred, users should run `npx ctx7 setup --claude` or manually configure the MCP server [docs/clients/claude-code.mdx:58-60](), [plugins/claude/context7/README.md:23-29]().

For details on alternative installation methods (CLI vs MCP mode), see [Installation](#9.1).

**Sources:** [docs/clients/claude-code.mdx:45-60](), [plugins/claude/context7/README.md:13-29](), [plugins/claude/context7/.mcp.json:1-8](), [.claude-plugin/marketplace.json:1-14](), [packages/cli/src/__tests__/plugin-manifests.test.ts:8-17]()

---

## Skills

### Documentation Lookup Skill

This skill eliminates the need for explicit "use context7" keywords. It monitors the conversation and triggers when it detects that external documentation would improve accuracy [docs/clients/claude-code.mdx:22-22]().

**Trigger Scenarios:**
- **Setup**: "How do I configure Next.js middleware?" [docs/clients/claude-code.mdx:26-26]()
- **Code Generation**: "Write a Prisma query for user relations" [docs/clients/claude-code.mdx:27-27]()
- **API Reference**: "What are the Supabase auth methods?" [docs/clients/claude-code.mdx:28-28]()

The skill automatically invokes the `resolve-library-id` and `query-docs` tools to fetch relevant documentation. Users can also explicitly invoke Context7 with phrases like "use context7 to show me how to set up middleware in Next.js 15" [docs/clients/claude-code.mdx:24-30](). If the library ID is known, it can be provided directly to skip the resolution step, e.g., "use context7 with /supabase/supabase for authentication docs" [docs/clients/claude-code.mdx:32-36]().

For details on how the skill selects and fetches data, see [Skills](#9.2).

**Sources:** [docs/clients/claude-code.mdx:22-37]()

---

## Agents

### docs-researcher Agent

The `docs-researcher` is a specialized agent designed to keep the main conversation context lean. It runs on a lighter model (Sonnet) to ensure fast lookups without side effects in the primary chat window.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Task["Complex Coding Task<br/>(Long Context)"]
    end
    
    subgraph "Code Entity Space"
        Agent["'docs-researcher' Agent<br/>(Fresh Context)"]
    end
    
    Task -->|"spawn docs-researcher"| Agent
    Agent -->|"calls resolve-library-id tool"| "Context7 API (Search)"
    Agent -->|"calls query-docs tool"| "Context7 API (Context)"
    Agent -->>|"Focused Answer"| Task
```

**Usage Examples:**
- `spawn docs-researcher to look up React hooks documentation`
- `spawn docs-researcher: how do I set up Prisma with PostgreSQL?`

For details on agent configuration and prompting, see [Agents and Commands](#9.3).

**Sources:** No direct file content for `docs-researcher` agent, but inferred from general agent functionality and plugin capabilities.

---

## Commands

### /context7:docs

The `/context7:docs` command provides a manual interface for documentation lookups. It is ideal for testing documentation availability or performing quick lookups without explaining the full project context to the AI.

**Syntax:**
```bash
/context7:docs <library> [query]
```

**Examples:**
- `/context7:docs next.js authentication`
- `/context7:docs /vercel/next.js app router` (Skips resolution by using a direct ID)

This command directly leverages the `query-docs` tool, optionally preceded by `resolve-library-id` if a full library ID is not provided.

For details on version pinning and command parameters, see [Commands](#9.4).

**Sources:** No direct file content for `/context7:docs` command, but inferred from general command functionality and plugin capabilities.

---

## Tool Reference

The plugin exposes two primary tools to the Claude Code environment via the MCP server [plugins/claude/context7/README.md:34-35](). These tools are `resolve-library-id` and `query-docs`.

### Tool Interaction Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query<br/>e.g., 'next.js authentication'"]
        LibraryName["Library Name<br/>e.g., 'next.js'"]
        SpecificQuery["Specific Query<br/>e.g., 'authentication'"]
    end

    subgraph "Code Entity Space"
        ResolveLibraryIdTool["resolve-library-id Tool"]
        QueryDocsTool["query-docs Tool"]
        Context7MCP["Context7 MCP Server<br/>(https://mcp.context7.com/mcp)"]
        Context7API["Context7 Backend API"]
    end

    UserQuery -->|Extracts "next.js"| LibraryName
    UserQuery -->|Extracts "authentication"| SpecificQuery

    LibraryName -->|Input: "next.js"| ResolveLibraryIdTool
    ResolveLibraryIdTool -->|Output: { id: "/vercel/next.js", ... }| QueryDocsTool
    SpecificQuery -->|Input: "authentication"| QueryDocsTool

    QueryDocsTool -->|Calls HTTP GET /v2/context| Context7MCP
    Context7MCP -->|Proxies request| Context7API
    Context7API -->|Returns relevant docs| Context7MCP
    Context7MCP -->|Returns docs snippets| QueryDocsTool
```

| Tool | Purpose | Key Inputs | Example Input | Example Output |
| :--- | :--- | :--- | :--- | :--- |
| `resolve-library-id` | Searches for libraries and returns Context7-compatible identifiers. | `libraryName`, `query` | `"next.js"` | `{ id: "/vercel/next.js", name: "Next.js", versions: ["v15.1.8", "v14.2.0", ...] }` [plugins/claude/context7/README.md:37-43]() |
| `query-docs` | Fetches documentation for a specific library, ranked by relevance to your question. | `libraryId`, `query` | `{ libraryId: "/vercel/next.js", query: "app router middleware" }` | `Relevant documentation snippets with code examples` [plugins/claude/context7/README.md:45-52]() |

The `resolve-library-id` tool also provides available versions, allowing users to specify documentation for a particular version, e.g., `/vercel/next.js/v15.1.8` [plugins/claude/context7/README.md:63-71]().

**Sources:** [plugins/claude/context7/README.md:34-71]()

---

