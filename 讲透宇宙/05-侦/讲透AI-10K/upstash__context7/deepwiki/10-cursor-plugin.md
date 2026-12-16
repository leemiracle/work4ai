<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 10 Cursor Plugin · fetched 2026-11-19 -->

# Cursor Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/clients/cursor.mdx](docs/clients/cursor.mdx)
- [docs/images/clients/cursor/cloud-agents/01-new-cloud-agent.png](docs/images/clients/cursor/cloud-agents/01-new-cloud-agent.png)
- [docs/images/clients/cursor/cloud-agents/02-open-mcp-servers.png](docs/images/clients/cursor/cloud-agents/02-open-mcp-servers.png)
- [docs/images/clients/cursor/cloud-agents/03-add-custom-mcp.png](docs/images/clients/cursor/cloud-agents/03-add-custom-mcp.png)
- [docs/images/clients/cursor/cloud-agents/04-configure-context7-api-key.png](docs/images/clients/cursor/cloud-agents/04-configure-context7-api-key.png)
- [docs/images/clients/cursor/cloud-agents/05-context7-json-config.png](docs/images/clients/cursor/cloud-agents/05-context7-json-config.png)
- [docs/images/clients/cursor/cloud-agents/06-verify-context7.png](docs/images/clients/cursor/cloud-agents/06-verify-context7.png)
- [plugins/cursor/context7/.cursor/plugin.json](plugins/cursor/context7/.cursor/plugin.json)
- [plugins/cursor/context7/README.md](plugins/cursor/context7/README.md)
- [plugins/cursor/context7/agents/docs-researcher.md](plugins/cursor/context7/agents/docs-researcher.md)
- [plugins/cursor/context7/mcp.json](plugins/cursor/context7/mcp.json)
- [plugins/cursor/context7/rules/use-context7.mdc](plugins/cursor/context7/rules/use-context7.mdc)

</details>



The Context7 plugin for Cursor is a comprehensive integration designed to replace stale LLM training data with real-time, version-specific documentation directly within the Cursor editor [plugins/cursor/context7/README.md:1-4](). It bridges the gap between the IDE's "Code Entity Space" and the "Natural Language Space" of documentation by providing a suite of tools, automated rules, and specialized agents.

The plugin consists of four primary components:
*   **MCP Server**: Connects Cursor to the Context7 documentation service [plugins/cursor/context7/README.md:9-9]().
*   **Rules**: Always-on instructions that nudge the AI to fetch docs when library APIs are unclear [plugins/cursor/context7/README.md:10-10]().
*   **Skills**: Detailed instructions for the AI on how to resolve library IDs and query documentation [plugins/cursor/context7/README.md:11-11]().
*   **Agents**: Specialized "researcher" roles for deep documentation dives [plugins/cursor/context7/README.md:12-12]().

### System Interaction Overview

The following diagram illustrates how Cursor interacts with the Context7 ecosystem to transform a natural language query into specific documentation entities.

**Documentation Retrieval Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query: 'How to use Next.js 15 middleware?'"]
        Rule["use-context7.mdc (Rule)"]
    end

    subgraph "Cursor IDE (Code Entity Space)"
        Cursor["Cursor Composer / Chat"]
        MCP["mcp.json (MCP Client)"]
        Skill["context7-docs-lookup (Skill)"]
    end

    subgraph "Context7 Service"
        Resolve["resolve-library-id (Tool)"]
        Query["query-docs (Tool)"]
        Backend["Context7 API / Vector DB"]
    end

    UserQuery --> Rule
    Rule --> Cursor
    Cursor --> Skill
    Skill --> MCP
    MCP -- "libraryName: 'next.js'" --> Resolve
    Resolve -- "returns '/vercel/next.js'" --> MCP
    MCP -- "libraryId: '/vercel/next.js', query: 'middleware'" --> Query
    Query --> Backend
    Backend -- "Doc Snippets" --> Cursor
```
Sources: [docs/clients/cursor.mdx:68-81](), [plugins/cursor/context7/README.md:15-32](), [plugins/cursor/context7/rules/use-context7.mdc:1-13]()

---

## Installation and Configuration
The plugin can be installed automatically using the `npx ctx7 setup --cursor` command, which handles OAuth authentication and API key generation [docs/clients/cursor.mdx:10-17](). Configuration is primarily managed via `mcp.json`, which defines the connection to the remote MCP server at `https://mcp.context7.com/mcp/oauth` [plugins/cursor/context7/mcp.json:1-5](). Users can choose between global configuration (`~/.cursor/mcp.json`) or project-level configuration (`.cursor/mcp.json`) depending on whether they want to share settings with a team [docs/clients/cursor.mdx:45-60]().

For Cursor Cloud Agents, a separate HTTP server configuration is required, using a `Context7-API-Key` header for authentication to avoid namespace collisions with the OAuth-based plugin [docs/clients/cursor.mdx:85-145]().

For details, see [Installation and Configuration](#10.1).

---

## Rules and Skills
Context7 utilizes Cursor's "Rules" and "Skills" features to automate documentation fetching. The `use-context7.mdc` rule is set to `alwaysApply: true`, ensuring the AI considers external documentation for framework setup, API references, or major version changes (e.g., Next.js 15 or React 19) [plugins/cursor/context7/rules/use-context7.mdc:1-12]().

The `context7-docs-lookup` skill provides the logic for the two-step retrieval process:
1.  **Resolution**: Converting a library name into a unique `libraryId` using the `resolve-library-id` tool [plugins/cursor/context7/README.md:16-23]().
2.  **Querying**: Fetching ranked snippets via the `query-docs` tool based on the user's specific problem [plugins/cursor/context7/README.md:25-32]().

For details, see [Rules and Skills](#10.2).

---

## Docs Researcher Agent
The `docs-researcher` is a dedicated agent designed for focused lookups [plugins/cursor/context7/README.md:12-12](). It is particularly useful when working in long-context sessions where you want to avoid cluttering the main conversation with raw tool outputs or when you need to pin specific versions like `/vercel/next.js/v15.1.8` [plugins/cursor/context7/README.md:42-53]().

**Agent Operation Logic**
```mermaid
sequenceDiagram
    participant U as User
    participant A as docs-researcher (Agent)
    participant T as resolve-library-id
    participant Q as query-docs

    U->>A: "How do I set up Prisma relations?"
    A->>T: libraryName: "prisma"
    T-->>A: returns "/prisma/prisma"
    A->>Q: libraryId: "/prisma/prisma", query: "relations"
    Q-->>A: returns code snippets & docs
    A->>U: Concise answer with code examples
```
Sources: [plugins/cursor/context7/README.md:16-53]()

For details, see [Docs Researcher Agent](#10.3).

---

## Summary of Components

| Component | File / Path | Role |
| :--- | :--- | :--- |
| **Plugin Manifest** | `plugins/cursor/context7/.cursor/plugin.json` | Defines metadata, version, and branding [plugins/cursor/context7/.cursor/plugin.json:1-13]() |
| **MCP Config** | `plugins/cursor/context7/mcp.json` | Endpoint for the documentation tools [plugins/cursor/context7/mcp.json:1-5]() |
| **Global Rule** | `plugins/cursor/context7/rules/use-context7.mdc` | Triggers documentation fetching logic [plugins/cursor/context7/rules/use-context7.mdc:1-4]() |
| **README** | `plugins/cursor/context7/README.md` | Usage documentation and tool reference [plugins/cursor/context7/README.md:1-53]() |
| **Docs Researcher Agent** | `plugins/cursor/context7/agents/docs-researcher.md` | Dedicated agent for focused documentation lookups [plugins/cursor/context7/agents/docs-researcher.md:1-40]() |

Sources: [plugins/cursor/context7/.cursor/plugin.json:1-13](), [plugins/cursor/context7/mcp.json:1-5](), [plugins/cursor/context7/rules/use-context7.mdc:1-4](), [plugins/cursor/context7/README.md:1-53](), [plugins/cursor/context7/agents/docs-researcher.md:1-40]()

---

