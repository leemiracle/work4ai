<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-obsidian · page 8 MCP & REST API Integration · fetched 2026-11-19 -->

# MCP & REST API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/wiki/references/mcp-setup.md](skills/wiki/references/mcp-setup.md)
- [skills/wiki/references/rest-api.md](skills/wiki/references/rest-api.md)

</details>



This page provides a high-level overview of the integration paths available to connect Claude Code (or other LLM agents) to an Obsidian vault. By leveraging the **Model Context Protocol (MCP)** or the **Local REST API**, the agent gains the ability to read and search your knowledge base programmatically.

### Integration Overview

The `claude-obsidian` system supports two primary methods for interacting with the vault:
1.  **MCP (Model Context Protocol):** A standardized protocol that exposes vault operations as "tools" directly to the LLM.
2.  **REST API:** Direct HTTP-based interaction with the Obsidian application via the **Local REST API** community plugin.

#### Selection Policy & Safety
The system prioritizes **direct filesystem reads** for portability and least privilege [skills/wiki/references/mcp-setup.md:9](). MCP or REST adapters are considered only when specific capabilities (like complex searches or remote access) are required and explicitly approved [skills/wiki/references/mcp-setup.md:12-13](). Importantly, all vault mutations must remain within a `claude-obsidian` transaction to ensure journaling and recovery are enforced; external transports must not bypass these safety mechanisms [skills/wiki/references/mcp-setup.md:14-15]().

#### System Integration Flow

The following diagram illustrates how the Claude agent bridges the gap between natural language requests and the underlying code entities/files via these integration paths.

**Integration Path Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt: 'Search my vault for research'"]
    end

    subgraph "Claude Agent Space"
        Claude["Claude Code / Agent"]
        BashTool["Bash Tool (Standard)"]
    end

    subgraph "Code Entity Space (Integration Layer)"
        MCP_Srv["MCP Server (mcp-obsidian / MCPVault)"]
        REST_Plugin["Local REST API Plugin (Port 27124)"]
        ObsidianCLI["Obsidian CLI (v1.12+)"]
    end

    subgraph "Vault Filesystem Space"
        IndexFile["wiki/index.md"]
        RawDir[".raw/"]
        Ledger["wiki/meta/ledgers/source-ledger.json"]
    end

    User --> Claude
    Claude -- "Calls Tool" --> MCP_Srv
    Claude -- "Executes curl" --> BashTool
    Claude -- "Executes command" --> BashTool

    MCP_Srv -- "HTTPS Request" --> REST_Plugin
    BashTool -- "curl -s" --> REST_Plugin
    BashTool -- "cli read" --> ObsidianCLI

    REST_Plugin --> IndexFile
    ObsidianCLI --> IndexFile
    MCP_Srv -.-> Ledger
```
Sources: [skills/wiki/references/mcp-setup.md:1-15](), [skills/wiki/references/rest-api.md:3-5](), [skills/wiki/references/mcp-setup.md:37-42]()

---

### MCP Setup

The Model Context Protocol (MCP) allows the agent to treat your notes as a structured database. 

There are four main options for integration:
*   **Option A: mcp-obsidian (REST API based):** Connects to the Local REST API plugin. Requires careful TLS handling [skills/wiki/references/mcp-setup.md:30]().
*   **Option B: MCPVault (Filesystem based):** Interacts directly with vault files on disk, bypassing the need for a running Obsidian instance.
*   **Option C: Direct REST API:** Using `curl` commands directly via the agent's bash capabilities [skills/wiki/references/rest-api.md:15]().
*   **Option D: Obsidian CLI:** The official read surface for Obsidian v1.12+ [skills/wiki/references/mcp-setup.md:10-11]().

For a step-by-step configuration guide for each option, see **[MCP Setup (mcp-obsidian & MCPVault)](#8.1)**.

Sources: [skills/wiki/references/mcp-setup.md:1-42]()

---

### REST API Quick Reference

The **Local REST API** is an optional third-party plugin. `claude-obsidian` uses it primarily as a **read and search transport** [skills/wiki/references/rest-api.md:3-4, 20-21](). It is never used as a mutation transport for creating or deleting files, as those actions must be governed by the `claude_obsidian.transaction` engine [skills/wiki/references/rest-api.md:25-28]().

**REST API Entity Mapping**
```mermaid
graph LR
    subgraph "HTTP Request (Code Entity)"
        REQ_GET["GET /vault/wiki/index.md"]
        REQ_SEARCH["POST /search/"]
    end

    subgraph "Local REST API Plugin"
        Auth["Authorization: Bearer <KEY>"]
        TLS["TLS Verification"]
    end

    subgraph "Vault Action"
        Read["Read File"]
        Query["Search/Dataview"]
    end

    REQ_GET --> Auth
    REQ_SEARCH --> Auth
    Auth --> TLS
    TLS --> Read
    TLS --> Query
```
Sources: [skills/wiki/references/rest-api.md:1-32](), [skills/wiki/references/mcp-setup.md:24-36]()

For a complete list of `curl` patterns and safety requirements, see **[REST API Quick Reference](#8.2)**.

---

### Key Integration Files

| Path | Purpose |
| :--- | :--- |
| `skills/wiki/references/mcp-setup.md` | Policy and verification for external read transports [skills/wiki/references/mcp-setup.md:1-42](). |
| `skills/wiki/references/rest-api.md` | Safety contract and allowed roles for the REST adapter [skills/wiki/references/rest-api.md:1-32](). |

Sources: [skills/wiki/references/mcp-setup.md:1-5](), [skills/wiki/references/rest-api.md:1-5]()

---

