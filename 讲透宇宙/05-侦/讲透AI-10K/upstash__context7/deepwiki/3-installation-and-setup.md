<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 3 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adding-libraries.mdx](docs/adding-libraries.mdx)
- [docs/contact.mdx](docs/contact.mdx)
- [docs/installation.mdx](docs/installation.mdx)
- [docs/overview.mdx](docs/overview.mdx)
- [docs/plans-pricing.mdx](docs/plans-pricing.mdx)
- [docs/resources/troubleshooting.mdx](docs/resources/troubleshooting.mdx)
- [packages/mcp/src/lib/auth/auth-prompt.ts](packages/mcp/src/lib/auth/auth-prompt.ts)

</details>





This page provides a high-level guide for installing and configuring Context7 across different environments. Context7 can be deployed as a remote MCP server, run locally via CLI/Docker, or integrated directly into applications using the TypeScript SDK and AI SDK tools.

---

## Installation Methods Overview

Context7 offers multiple ways to connect your AI tools to up-to-date documentation.

| Method | Best For | Quick Command / URL |
|:---|:---|:---|
| **Remote MCP** | Fastest setup, no local Node.js required | `https://mcp.context7.com/mcp` |
| **Automated CLI** | Guided setup for Cursor, Claude Code, etc. | `npx ctx7 setup` |
| **Local MCP** | Air-gapped or custom local environments | `npx @upstash/context7-mcp` |
| **Docker** | Consistent containerized deployments | `docker pull upstash/context7-mcp` |

**System Deployment Architecture**

```mermaid
graph TD
    subgraph "AI Clients (Code Entity Space)"
        Cursor["Cursor IDE<br/>(~/.cursor/mcp.json)"]
        Claude["Claude Code CLI<br/>(claude mcp add)"]
        VSCode["VS Code + Copilot<br/>(context7.apiKey)"]
        Codex["OpenAI Codex<br/>(~/.codex/config.toml)"]
    end

    subgraph "Connection Methods (Transport Layer)"
        Remote["Remote MCP Server<br/>(https://mcp.context7.com/mcp)"]
        Local["Local MCP Process<br/>(@upstash/context7-mcp)"]
        DirectCLI["ctx7 CLI Commands<br/>(ctx7 docs / ctx7 library)"]
    end

    subgraph "Context7 Backend (Public API)"
        API["REST API v2<br/>(/v2/context, /v2/libs/search)"]
        Registry["Library Registry<br/>(context7.json schema)"]
    end

    Cursor --> Remote
    Claude --> Local
    VSCode --> Remote
    Codex --> Remote
    Remote --> API
    Local --> API
    DirectCLI --> API
```

Sources: [docs/overview.mdx:42-45]()

---

## Automated Setup (`ctx7 setup`)

The recommended way to install Context7 for supported AI agents is using the `ctx7 setup` command. This interactive utility detects your installed editors and automatically configures the necessary MCP settings and system rules. The command can also be used to prompt users to authenticate and unlock higher rate limits [packages/mcp/src/lib/auth/auth-prompt.ts:30-34]().

- **Global Setup**: Configures the agent for all projects (e.g., modifying `~/.cursor/mcp.json`).
- **Project Setup**: Configures settings only for the current directory.
- **Modes**: Choose between **MCP Server** (automatic tool calling) or **CLI + Skills** (manual command execution by the agent via `ctx7` commands).

For a step-by-step walkthrough, see **[ctx7 Setup Command](#3.7)**.

Sources: [packages/mcp/src/lib/auth/auth-prompt.ts:30-34]()

---

## Remote Server Configuration

You can connect directly to the managed Context7 MCP server without installing any local packages. This is the most stable method and avoids Node.js version conflicts [docs/resources/troubleshooting.mdx:16-18]().

- **Endpoint**: `https://mcp.context7.com/mcp`
- **OAuth Endpoint**: `https://mcp.context7.com/mcp/oauth`
- **Authentication**: Supports `CONTEXT7_API_KEY` in HTTP headers [docs/resources/troubleshooting.mdx:177-179]().

For configuration snippets for various IDEs, see **[Remote Server Configuration](#3.2)**.

Sources: [docs/resources/troubleshooting.mdx:16-18](), [docs/resources/troubleshooting.mdx:177-179]()

---

## Local Server Configuration

If you prefer to run the MCP server on your own machine, you can use `npx`, `bunx`, or `deno`. This runs a local process that communicates with the client via `stdio` [docs/resources/troubleshooting.mdx:37-61]().

```bash
# Example local execution
npx -y @upstash/context7-mcp@latest --api-key YOUR_API_KEY
```

**Local Runtime Mapping**

```mermaid
graph LR
    subgraph "Local Runtime (Code Entity Space)"
        NPX["npx -y @upstash/context7-mcp"]
        BUNX["bunx -y @upstash/context7-mcp"]
        DENO["deno run --allow-net npm:@upstash/context7-mcp"]
    end

    subgraph "Process Arguments"
        API_KEY["--api-key <ctx7sk_... >"]
        TRANS["--transport stdio"]
    end

    NPX --> API_KEY
    BUNX --> API_KEY
    DENO --> TRANS
```

For details on local runtimes and arguments, see **[Local Server Configuration](#3.3)**.

Sources: [docs/resources/troubleshooting.mdx:25-61]()

---

## Client-Specific Setup

Each AI client has a unique configuration format and specific file locations. Context7 supports over 30+ clients including Cursor, Claude Code, VS Code, and OpenAI Codex.

| Client | Config File / Method | Format |
|:---|:---|:---|
| **Cursor** | `~/.cursor/mcp.json` | JSON |
| **Claude Code** | `claude mcp add` | CLI Command |
| **VS Code** | Extension Settings | GUI / JSON |
| **Codex** | `~/.codex/config.toml` | TOML |
| **Opencode** | `opencode.json` | JSON |

For detailed examples and file paths, see **[Client-Specific Setup](#3.4)**.

Sources: [docs/resources/troubleshooting.mdx:219-237]()

---

## Authentication and API Keys

While Context7 offers a free tier, an API key is recommended for higher rate limits and accessing private repository documentation [docs/overview.mdx:48-50]().

1. **Get a Key**: Create a key starting with `ctx7sk_` at [context7.com/dashboard](https://context7.com/dashboard) [docs/resources/troubleshooting.mdx:189-189]().
2. **Configure**: Add the key via the `--api-key` flag in local setups [docs/resources/troubleshooting.mdx:205-208]() or the `Authorization` header in remote setups [docs/resources/troubleshooting.mdx:196-199]().

For advanced auth topics like OAuth 2.0 and JWT validation, see **[Authentication Configuration](#3.6)**.

Sources: [docs/overview.mdx:48-50](), [docs/resources/troubleshooting.mdx:164-182](), [docs/resources/troubleshooting.mdx:189-189](), [docs/resources/troubleshooting.mdx:196-199](), [docs/resources/troubleshooting.mdx:205-208]()

---

## Library Configuration (`context7.json`)

If you are a library owner, you can control how Context7 indexes your documentation by adding a `context7.json` file to your repository root. This allows you to define included folders, exclusions, and rules for AI agents [docs/adding-libraries.mdx:21-23]().

- **Manual Submission**: Use the [Add a Library](https://context7.com/add-library) web interface [docs/adding-libraries.mdx:10-12]().
- **Automatic Refresh**: Popular libraries are refreshed automatically; owners can use GitHub Actions for instant updates [docs/adding-libraries.mdx:54-58]().

For the full schema and configuration options, see **[Library Management](#16)**.

Sources: [docs/adding-libraries.mdx:10-12](), [docs/adding-libraries.mdx:21-23](), [docs/adding-libraries.mdx:54-58]()

---

