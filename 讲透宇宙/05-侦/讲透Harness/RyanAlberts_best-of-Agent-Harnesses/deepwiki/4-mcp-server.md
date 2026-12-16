<!-- source: DeepWiki mcp.deepwiki.com · repo RyanAlberts/best-of-Agent-Harnesses · page 4 MCP Server · fetched 2026-11-13 -->

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp/README.md](mcp/README.md)
- [mcp/server.py](mcp/server.py)
- [tests/test_mcp_server.py](tests/test_mcp_server.py)

</details>



## Purpose and Scope

The `agent-harnesses` Model Context Protocol (MCP) server exposes the curated list of AI agent harnesses to coding agents via the standard MCP protocol over `stdio` [mcp/README.md:1-7](). Built using the `mcp` SDK's `FastMCP` class [mcp/server.py:22-26](), the server operates without requiring a local repository clone by fetching `harnesses.json` directly from GitHub or falling back to a local workspace path [mcp/README.md:7](), [mcp/server.py:31-40]().

This is a parent page providing a high-level overview of the MCP server architecture. For detailed technical specifications, see the child pages:
- [Tools and Recommendation Logic](#4.1) — covers `server.py` implementation, ranking algorithms, tools like `recommend`, `pick_harness`, `compare`, and live discovery.
- [Packaging, Registry, and Release](#4.2) — covers `mcp/pyproject.toml`, `server.json` registry manifests, version pinning tests, and the PyPI publication pipeline.

Sources: [mcp/README.md:1-7](), [mcp/server.py:22-40]()

---

## Architecture and Big Picture

The MCP server acts as an intelligent query and retrieval bridge between large language model clients (such as Claude Code, Cursor, or Gemini CLI) and the structured static artifacts of the `best-of-Agent-Harnesses` repository. 

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["Agent User Query: 'What tool should I use for sandboxed execution?'"]
        TaskPrompt["Task Intent / Natural Language"]
    end

    subgraph "Code Entity Space"
        FastMCPApp["FastMCP server instance: mcp [mcp/server.py:26]"]
        DataLayer["DataLoader function: data() [mcp/server.py:31-40]"]
        RankingEngine["Ranking & Scoring: _ranked() [mcp/server.py:84-122]"]
        ToolPick["Tool Handler: pick_harness() [mcp/server.py:126-157]"]
        ToolRec["Tool Handler: recommend() [mcp/server.py:161-170]"]
        ArtifactStore["JSON Dataset: harnesses.json [mcp/README.md:7]"]
    end

    UserQuery --> FastMCPApp
    TaskPrompt --> ToolPick
    TaskPrompt --> ToolRec
    FastMCPApp --> DataLayer
    DataLayer --> ArtifactStore
    ToolPick --> RankingEngine
    ToolRec --> RankingEngine

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram: Bridging Natural Language queries to code execution paths inside `mcp/server.py`.*

Sources: [mcp/README.md:1-7](), [mcp/server.py:26-40](), [mcp/server.py:84-157]()

---

## Child Pages Overview

### 4.1 Tools and Recommendation Logic

The server exposes a robust suite of tools designed to move agents past generic lists and toward specific technical choices. Key functions implemented in `mcp/server.py` include:
- **`recommend()`**: Provides an opinionated single recommendation, listing primary picks, alternatives, components to avoid (such as graveyard or flagged entries), and relevant decision guides [mcp/README.md:40]().
- **`pick_harness()`**: Scores and filters projects based on complexity, autonomy tiers, and recovery resilience [mcp/README.md:41](), [mcp/server.py:126-157]().
- **`pick_infrastructure()`**: Combines curated picks with a live discovery pass querying GitHub and Hacker News for fresh, unvetted repositories [mcp/README.md:42]().
- **`compare()` & `compare_for()`**: Performs side-by-side comparative analysis of 2 to 4 frameworks across structured axes like sandboxing and memory [mcp/README.md:43-44](), [tests/test_mcp_server.py:115-165]().

For deep technical details on token matching, ranking, and test coverage, see [Tools and Recommendation Logic](#4.1).

Sources: [mcp/README.md:36-50](), [mcp/server.py:84-170](), [tests/test_mcp_server.py:115-165]()

### 4.2 Packaging, Registry, and Release

Distribution of the MCP server relies on standard Python packaging tools and OIDC-secured deployment pipelines:
- **`mcp/pyproject.toml`**: Defines dependencies (`mcp>=1.2`) and entry points for the package `agent-harnesses-mcp` [mcp/README.md:63-65]().
- **`server.json`**: Root-level manifest required by the official Model Context Protocol registry under the namespace `io.github.RyanAlberts/agent-harnesses` [mcp/README.md:63-65]().
- **Publish Workflow**: Managed via `.github/workflows/publish-mcp.yml`, leveraging GitHub OIDC and Trusted Publishers to automate PyPI and registry releases upon pushing an `mcp-v*` git tag [mcp/README.md:67-75]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        ReleaseTag["Git Release Tag: mcp-v* [mcp/README.md:69]"]
    end

    subgraph "Code Entity Space"
        CIWorkflow["GitHub Action: publish-mcp.yml [mcp/README.md:69]"]
        PyPIPkg["PyPI Package: agent-harnesses-mcp [mcp/README.md:63]"]
        RegistryManifest["Registry Manifest: server.json [mcp/README.md:65]"]
        MCPRegistry["Official MCP Registry: io.github.RyanAlberts/agent-harnesses [mcp/README.md:65]"]
    end

    ReleaseTag --> CIWorkflow
    CIWorkflow --> PyPIPkg
    CIWorkflow --> RegistryManifest
    RegistryManifest --> MCPRegistry

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram: Release pipeline mapping release tags to registry publication targets.*

For configuration specifics, version pinning requirements, and maintainer runbooks, see [Packaging, Registry, and Release](#4.2).

Sources: [mcp/README.md:63-77]()

---

