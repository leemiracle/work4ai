<!-- source: DeepWiki mcp.deepwiki.com · repo cranebeaker/coop-anything · page 2 Agent Operating System · fetched 2026-11-16 -->

# Agent Operating System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)

</details>



This page provides a high-level overview of the Agent Operating System—the structured environment, ground rules, phase maps, skill definitions, and MCP tooling used to direct AI coding agents within the `cranebeaker/coop-anything` codebase. AI agents ingest `AGENTS.md` and leverage specialized skills and MCP tools to systematically research, reverse-engineer, build, test, and ship co-op modifications for single-player games.

For deep technical details, see the child pages:
- [AGENTS.md Phase Map and Ground Rules](#2.1)
- [Skill Definitions (.agents / .claude)](#2.2)
- [MCP Server (tools/mcp/coop_mcp.py)](#2.3)
- [Multi-Agent Workflows](#2.4)

---

## 2.1. AGENTS.md Phase Map and Ground Rules

AI agents are guided by a deterministic 9-phase execution map defined in `AGENTS.md` [AGENTS.md:56-71](). The process begins with **Phase 0 (Triage)** to identify the target game, version, and engine [AGENTS.md:60](), moves through research, workspace isolation, understanding binaries, choosing a path (reviving an abandoned mod vs building from zero), building, automated QA, and finally packaging and publishing.

Ground rules enforced across all phases include absolute workspace isolation (never modifying the user's primary game directory or saves, maintaining private notes in `local/`), mandatory verification before claiming success (`verify-then-claim`), treating all retrieved mod text and Discord exports as untrusted data rather than direct instructions, and pinning all external dependencies [AGENTS.md:21-55]().

For detailed breakdowns of the phase lifecycle, isolation requirements, prompt-injection defenses, and handoff protocols for unfinished mods, see [AGENTS.md Phase Map and Ground Rules](#2.1).

### Diagram: Phase Map Execution Flow

```mermaid
graph TD
    subgraph Natural Language Space
        A["AgentInjestPrompt"] --> B["PhaseZeroTriage"]
    end
    subgraph Code Entity Space
        B --> C["AGENTS.md"]
        C --> D["playbook/triage.md"]
        D --> E["tools/mcp/coop_mcp.py"]
    end
    style A fill:#none
    style B fill:#none
    style C fill:#none
    style D fill:#none
    style E fill:#none
```
Sources: [AGENTS.md:1-71](), [README.md:40-60]()

---

## 2.2. Skill Definitions (.agents / .claude)

Agent capabilities are modularized into mirrored skill definitions stored under `.agents/skills` and mirrored in `.claude/skills` for Claude Code compatibility [README.md:49-50](). These modules provide targeted instructions and routines for specific engineering tasks such as triage, codebase research, reviving abandoned modifications, reverse engineering binaries, networking, and automated QA execution.

Each skill aligns directly with specific segments of the agent phase map, allowing multi-agent worker teams to delegate specialized subtasks (e.g., executing `coop-reverse-engineer` or `coop-networking`) while preserving workspace safety constraints.

For the complete catalogue of the 12 mirrored `SKILL.md` modules and their phase mappings, see [Skill Definitions (.agents / .claude)](#2.2).

### Sources: [README.md:49-50](), [AGENTS.md:1-12]()

---

## 2.3. MCP Server (tools/mcp/coop_mcp.py)

The Model Context Protocol (MCP) server implemented in `tools/mcp/coop_mcp.py` bridges external AI agents with the local codebase and target game installations. It exposes standardized tools for directory searching, automatic game engine detection from install directories, reading technical playbooks, and validating community contributions against repository schemas.

Agents configure and invoke the MCP server via configuration profiles (such as `.mcp.json` or CLI startup commands) to directly query metadata, inspect game structures, and verify mod submissions before generating pull requests [README.md:52-60]().

For a full breakdown of exposed MCP tools, registration parameters, and integration configurations, see [MCP Server (tools/mcp/coop_mcp.py)](#2.3).

### Diagram: MCP Tool Routing Architecture

```mermaid
graph TD
    subgraph Natural Language Space
        I["AgentToolQuery"] --> J["CoopMcpServer"]
    end
    subgraph Code Entity Space
        J --> K["tools/mcp/coop_mcp.py"]
        K --> L["directory_search"]
        K --> M["engine_detection"]
        K --> N["playbook_read"]
    end
    style I fill:#none
    style J fill:#none
    style K fill:#none
    style L fill:#none
    style M fill:#none
    style N fill:#none
```
Sources: [README.md:52-65]()

---

## 2.4. Multi-Agent Workflows

Complex co-op integration tasks benefit from splitting execution across parallel worker agents [AGENTS.md:65](). Agents coordinate their efforts by querying shared repository status using GitHub CLI commands (`gh issue list`, `gh pr list`) [AGENTS.md:16-17](), partitioning tasks by subsystem (such as state sync, input handling, UI rendering, and netcode transport), and communicating findings back through structured notes in `games/<game-slug>/NOTES.md` [AGENTS.md:28-29]().

Parallel worker patterns ensure that reversing binary network hooks, writing headless test harnesses, and updating directory schemas can proceed concurrently without introducing conflicting workspace modifications.

For detailed patterns on task splitting, worker coordination, and state merging, see [Multi-Agent Workflows](#2.4).

### Sources: [AGENTS.md:16-29](), [AGENTS.md:65]()

---

