<!-- source: DeepWiki mcp.deepwiki.com · repo nautilusbits/retrokit · page 6 MCP Server and AI Agent Integration · fetched 2026-11-16 -->

# MCP Server and AI Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/MCP.md](docs/MCP.md)
- [retrokit/formats.py](retrokit/formats.py)
- [retrokit/mcp_server.py](retrokit/mcp_server.py)
- [tests/test_formats.py](tests/test_formats.py)

</details>



The purpose of this section is to provide an overview of the agent-facing Model Context Protocol (MCP) server interface implemented in `retrokit`. This subsystem exposes analyzed game workspaces to AI coding assistants via standard input/output, enabling automated reverse engineering workflows, querying of decompiled structures, recording name proposals, and triggering re-exports.

Sources: [docs/MCP.md:1-7](), [retrokit/mcp_server.py:1-15]()

---

## 6.1 MCP Tools and Protocol

The `retrokit mcp` command runs a local server speaking newline-delimited JSON-RPC 2.0 over `stdin` and `stdout` [docs/MCP.md:32-34](). It requires no external network packages and uses workspace caching to inspect exports safely [docs/MCP.md:32-36](), [retrokit/mcp_server.py:70-83](). Read-only tools inspect the decompiled output (`decomp/*`) for functions, cross-references, strings, and control flow graphs, while mutating tools write safely to the `notes/` directory (`notes/names_<topic>.csv` and `notes/<topic>.md`) [docs/MCP.md:12-14](). 

For full details on transport specifics, workspace caching behavior, individual read parameters, and mutating tools like `propose_names`, `write_note`, and `reexport`, see [MCP Tools and Protocol](#6.1).

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        A["AgentDecompilationQuery"] --> B["IdentifyTargetFunction"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        B --> C["retrokit/mcp_server.py:Workspace.resolve"]
        C --> D["retrokit/mcp_server.py:Workspace.load"]
        D --> E["decomp/functions.csv"]
        D --> F["decomp/_decompiled.c"]
    end

    A:::class
    Sources: [docs/MCP.md:81-100](), [retrokit/mcp_server.py:70-168]()
```

Sources: [docs/MCP.md:32-103](), [retrokit/mcp_server.py:70-182]()

---

## 6.2 Agent Guidance and Prompts

To drive effective reverse engineering sessions, AI agents require explicit behavioral guidelines, naming conventions, and analysis patterns. The repository supplies operational instructions through `AGENTS.md` and systematic prompt recipes in `docs/AGENT_PROMPTS.md`. These guidelines instruct agents on how to systematically traverse pointer tables, analyze library functions, verify confidence markers (`V` for verified vs. `G` for guessed), and stage batch re-exports safely.

For conventions, operational guardrails, and automated recipes for driving multi-step analysis tasks with LLM agents, see [Agent Guidance and Prompts](#6.2).

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        NL1["AgentAnalysisTask"] --> NL2["ReviewLibrarySignatures"]
        NL2 --> NL3["ProposeVerifiedNames"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        NL3 --> CE1["retrokit/mcp_server.py:Workspace.LABEL"]
        CE1 --> CE2["notes/names_topic.csv"]
        CE2 --> CE3["retrokit/mcp_server.py:Workspace.job"]
    end

    Sources: [docs/MCP.md:104-124](), [retrokit/mcp_server.py:70-90]()
```

Sources: [docs/MCP.md:104-124](), [retrokit/mcp_server.py:70-90]()

---

