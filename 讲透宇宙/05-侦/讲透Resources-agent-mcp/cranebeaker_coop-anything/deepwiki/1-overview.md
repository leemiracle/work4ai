<!-- source: DeepWiki mcp.deepwiki.com · repo cranebeaker/coop-anything · page 1 Overview · fetched 2026-11-16 -->

# 1. Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/claim-a-game.yml](.github/ISSUE_TEMPLATE/claim-a-game.yml)
- [.github/ISSUE_TEMPLATE/new-coop-mod.yml](.github/ISSUE_TEMPLATE/new-coop-mod.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



Co-op Anything is an agent-driven playbook and registry designed to enable multiplayer co-operative gameplay for single-player games [README.md:1-24](). By directing an AI coding agent (such as Claude Code, Codex, or Gemini CLI) using standardized markdown playbooks and Model Context Protocol (MCP) tools, users can research, revive, reverse-engineer, or build from scratch native co-op experiences for nearly any PC or emulated game [README.md:20-24, README.md:40-65].

The repository acts as both a central knowledge base (`playbook/`) and a machine-readable directory registry (`data/directory.yaml`) tracking co-op project statuses, engine families, and contribution pipelines [README.md:1-17, AGENTS.md:56-70].

Sources: [README.md:1-24](), [AGENTS.md:56-70]()

## Repository Layout and Architecture

The codebase is organized into core operational directories and instructions that direct agent execution through structured phases [AGENTS.md:56-70]:

- `AGENTS.md`: The primary directive file establishing agent ground rules, operating phases (Phase 0 through 8), and git workflow conventions [AGENTS.md:1-103].
- `playbook/`: Comprehensive technical documentation covering triage, research, engine families, reverse engineering, networking models, and automated QA [README.md:75-101].
- `games/`: Per-game write-ups, notes (`NOTES.md`), and documentation structured via templates (`templates/game.md`) [AGENTS.md:83-85].
- `data/`: Contains the structured directory registry (`data/directory.yaml`) and schema definitions (`data/SCHEMA.md`) [AGENTS.md:80-82].
- `tools/`: Operational scripts and server tooling, including the MCP server implementation (`tools/mcp/coop_mcp.py`) and directory builders (`tools/build_directory.py`) [README.md:54-60, AGENTS.md:80-82].
- `.agents/` / `.claude/`: Mirrored skill manifests (`SKILL.md`) providing modular capabilities for agent execution [README.md:49-51].

```mermaid
graph TD
    AGENTS["AGENTS.md"] --> Playbook["playbook/"]
    AGENTS --> RegistryData["data/directory.yaml"]
    AGENTS --> MCPServer["tools/mcp/coop_mcp.py"]
    RegistryData --> BuildScript["tools/build_directory.py"]
    BuildScript --> DirectoryMD["DIRECTORY.md"]
    Playbook --> GameFiles["games/<game-slug>/"]

    style AGENTS fill:#fff,stroke:#333,stroke-width:2px
    style RegistryData fill:#fff,stroke:#333,stroke-width:2px
    style MCPServer fill:#fff,stroke:#333,stroke-width:2px
    style BuildScript fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: High-level architectural data flow between `AGENTS.md`, registry data in `data/directory.yaml`, the build tool `tools/build_directory.py`, and the generated output `DIRECTORY.md`.*

Sources: [README.md:40-60](), [AGENTS.md:1-103]()

## Child Pages Overview

This parent documentation hub delegates specific operational domains to dedicated child pages:

- **Getting Started ([Getting Started](#1.1))**: Covers cloning the repository, pointing an agent at `AGENTS.md`, installing the MCP server (`tools/mcp/coop_mcp.py`), configuring workspace conventions under `local/`, and adhering to safety ground rules. For details, see [Getting Started](#1.1).
- **The Two Paths: Revive vs Build From Zero ([The Two Paths: Revive vs Build From Zero](#1.2))**: Explains the high-level decision flow between taking over an abandoned or stalled co-op mod versus building a new multiplayer integration from scratch. For details, see [The Two Paths: Revive vs Build From Zero](#1.2).

```mermaid
graph TD
    Root["Overview (Section 1)"] --> Child1["1.1 Getting Started"]
    Root --> Child2["1.2 The Two Paths: Revive vs Build From Zero"]

    style Root fill:#fff,stroke:#333,stroke-width:2px
    style Child1 fill:#fff,stroke:#333,stroke-width:2px
    style Child2 fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Hierarchy of the Overview section and its child pages detailing initial setup and core engineering pathways.*

Sources: [README.md:40-80](), [AGENTS.md:1-103]()

---

