<!-- source: DeepWiki mcp.deepwiki.com · repo SuperClaude-Org/SuperClaude_Framework · page 8 Version History and Roadmap · fetched 2026-11-19 -->

# Version History and Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [docs/Development/ARCHITECTURE.md](docs/Development/ARCHITECTURE.md)
- [docs/Development/PROJECT_STATUS.md](docs/Development/PROJECT_STATUS.md)
- [docs/Development/ROADMAP.md](docs/Development/ROADMAP.md)
- [docs/Development/TASKS.md](docs/Development/TASKS.md)
- [docs/Development/installation-flow-understanding.md](docs/Development/installation-flow-understanding.md)
- [docs/Development/pm-agent-ideal-workflow.md](docs/Development/pm-agent-ideal-workflow.md)
- [docs/Development/project-structure-understanding.md](docs/Development/project-structure-understanding.md)

</details>



## Purpose and Scope

This document provides a comprehensive history of SuperClaude Framework releases, tracking architectural evolution, feature additions, breaking changes, and migration guidance. It covers the transition from the initial persona-based system to the current agent-driven architecture and outlines the future development roadmap, including the planned v5.0 capability-driven model.

**Coverage**: This page documents version progression, component evolution, breaking changes, migration paths, and future development priorities based on the project's changelog and roadmap.

**Sources**: [CHANGELOG.md:1-10](), [docs/Development/ROADMAP.md:1-10](), [pyproject.toml:1-10]()

---

## Release Timeline Overview

SuperClaude has evolved through several major iterations, moving from a collection of instruction files to a sophisticated Python-based framework with deep Claude Code integration.

### Framework Evolution Timeline

```mermaid
timeline
    title "SuperClaude Framework Evolution"
    section v3.x Foundation
        2024 : Persona-based system
             : 15 Commands
             : 4 MCP Servers
    section v4.0.x Agents
        2025-01 : Agent Architecture
                : Namespace Migration (/sc:)
                : 25 Commands
    section v4.1.x Polish
        2025-09 : Documentation Integration
                : MCP Auto-detection
                : v4.1.5 Release
    section v4.2.x Advanced
        2026-01 : AIRIS MCP Gateway
                : 30 Commands
                : 8 MCP Servers
    section v4.3.x Quality
        2026-03 : SHA-256 Verification
                : 20 Agent Files
                : Comprehensive Tests
```

**Sources**: [CHANGELOG.md:1-115](), [docs/Development/PROJECT_STATUS.md:35-56]()

---

## Detailed Version History

### v4.3.0 - Quality & Integrity (2026-03-22)

The most recent release focuses on security, test coverage, and deeper integration with Claude Code's native extension points.

**Key Additions**:
*   **Agent Installation**: `superclaude install` now deploys 20 specialized agent files to `~/.claude/agents/` [CHANGELOG.md:12-12]().
*   **Integrity Verification**: Implementation of SHA-256 hashes for downloaded `docker-compose` and `mcp-config` files [CHANGELOG.md:13-13]().
*   **Testing Expansion**: 62 new tests for `ParallelExecutor`, `ReflectionEngine`, and `SelfCorrectionEngine`, bringing the total to 136 [CHANGELOG.md:14-14]().
*   **Gap Analysis**: Documentation of critical migration paths for skills and hooks in `KNOWLEDGE.md` [CHANGELOG.md:16-16]().

**Security Fixes**:
*   **Shell Injection Prevention**: Replaced `shell=True` with list-based `subprocess.run` using the user-controlled `$SHELL` environment variable [CHANGELOG.md:19-19]().
*   **Logic Hardening**: Replaced `ConfidenceChecker` stubs with real implementations for codebase search and root cause specificity [CHANGELOG.md:20-20]().

**Sources**: [CHANGELOG.md:10-35]()

### v4.2.0 - AIRIS Gateway & Boundaries (2026-01-18)

Introduced the unified MCP solution and clarified command responsibilities.

*   **AIRIS MCP Gateway**: Optional unified gateway providing 60+ tools with 98% token reduction via HOT/COLD tool management [CHANGELOG.md:38-41]().
*   **Command Boundaries**: Explicit scope definitions and handoff instructions for all 30 slash commands [CHANGELOG.md:43-43]().
*   **New Servers**: Integration of `Airis Agent` and `MindBase` MCP servers [CHANGELOG.md:42-42]().

**Sources**: [CHANGELOG.md:36-53]()

### v4.1.9 - Framework Restoration (2026-01-15)

A critical maintenance release that restored the full framework capabilities.

*   **Restoration**: Complete SuperClaude framework restored from stable commit `d4a17fc` [CHANGELOG.md:56-56]().
*   **Command Expansion**: All 30 slash commands restored with full documentation [CHANGELOG.md:57-57]().
*   **Tavily Integration**: Web search capabilities via Tavily MCP [CHANGELOG.md:60-60]().

**Sources**: [CHANGELOG.md:54-71]()

---

## Architectural Evolution: v3 to v4

The transition from v3 to v4 represented a fundamental shift in how Claude Code interacts with the framework.

```mermaid
graph TD
    subgraph "v3.0 (Persona Model)"
        P["11 Personas"]
        C_v3["15 Commands"]
        M_v3["4 MCP Servers"]
    end

    subgraph "v4.0+ (Agent Model)"
        A["20 Specialized Agents"]
        C_v4["30 Slash Commands"]
        M_v4["8 MCP Servers"]
        PM["PM Agent Meta-Layer"]
    end

    P -->|"Split into"| A
    C_v3 -->|"Expanded to"| C_v4
    M_v3 -->|"Integrated with"| M_v4
    A -->|"Orchestrated by"| PM
```

**Key Structural Changes**:
1.  **Namespace Migration**: Commands moved from root to `/sc:` prefix to avoid user collisions [CHANGELOG.md:117-117]().
2.  **Deployment Logic**: Transitioned from manual file copying to the `superclaude install` CLI command [docs/Development/installation-flow-understanding.md:7-18]().
3.  **Context Loading**: Implementation of the `@import` strategy in `CLAUDE.md` [docs/Development/ARCHITECTURE.md:71-89]().

**Sources**: [CHANGELOG.md:114-138](), [docs/Development/ARCHITECTURE.md:19-44](), [docs/Development/installation-flow-understanding.md:7-45]()

---

## Development Roadmap

The roadmap is divided into five phases, focusing on turning SuperClaude into a self-improving platform.

### Phase 1: Documentation Structure (Completed)
Establish the foundation for systematic development.
*   **Deliverables**: `ARCHITECTURE.md`, `ROADMAP.md`, `TASKS.md` [docs/Development/ROADMAP.md:24-56]().

### Phase 2: PM Agent Integration (In Progress)
Integrating the PM Agent as an always-active meta-layer.
*   **Implementation**: `session_lifecycle.py`, `pdca_engine.py`, and `memory_ops.py` [docs/Development/ROADMAP.md:59-116]().
*   **Goal**: Automated Plan-Do-Check-Act (PDCA) cycles [docs/Development/ARCHITECTURE.md:131-136]().

### Phase 3: Serena MCP Integration (Planned)
Full persistence across sessions.
*   **Capability**: Cross-session context restoration and semantic memory [docs/Development/ROADMAP.md:119-172]().
*   **Logic**: `list_memories()`, `read_memory()`, and `write_memory()` hooks [docs/Development/ARCHITECTURE.md:197-219]().

### Phase 4: Documentation Strategy (Planned)
Systematic knowledge management.
*   **Structure**: Templates for `hypothesis`, `experiment`, `lessons`, and `patterns` [docs/Development/ROADMAP.md:174-215]().
*   **Automation**: 7-day temporary file cleanup and knowledge graph visualization [docs/Development/ROADMAP.md:199-208]().

### Phase 5: Auto-Activation (Research)
Intelligent initialization.
*   **Goal**: PM Agent mode loads automatically at session start without manual command [docs/Development/ROADMAP.md:217-238]().

**Sources**: [docs/Development/ROADMAP.md:1-238](), [docs/Development/PROJECT_STATUS.md:9-18]()

---

## Future: Capability-Driven Architecture (v5.0)

Planned v5.0 changes involve collapsing the complex command set into a simplified, intent-based model.

### Mapping Code Entities to Capabilities

The following diagram bridges the current command implementation (Code Space) to the future capability model (Natural Language Space).

```mermaid
graph LR
    subgraph "Code Entity Space (v4.x)"
        C1["/sc:implement"]
        C2["/sc:analyze"]
        C3["/sc:research"]
        C4["/sc:test"]
        C5["/sc:save"]
    end

    subgraph "Natural Language Space (v5.0)"
        V1["edit"]
        V2["summarize"]
        V3["search"]
        V4["execute"]
        V5["record"]
    end

    C1 -.-> V1
    C2 -.-> V2
    C3 -.-> V3
    C4 -.-> V4
    C5 -.-> V5

    style V1 font-weight:bold
    style V2 font-weight:bold
    style V3 font-weight:bold
    style V4 font-weight:bold
    style V5 font-weight:bold
```

**Architectural Goals for v5.0**:
1.  **Intent Routing**: Claude Code will detect the user's intent and route it to one of 7 canonical capabilities.
2.  **Plugin Collapsing**: The 30 current `.md` command files will be refactored into modular skill plugins.
3.  **Unified Gateway**: Mandatory use of the AIRIS Gateway for all tool orchestration.

**Sources**: [docs/Development/ARCHITECTURE.md:93-148](), [CHANGELOG.md:15-16](), [docs/Development/pm-agent-ideal-workflow.md:300-316]()

---

