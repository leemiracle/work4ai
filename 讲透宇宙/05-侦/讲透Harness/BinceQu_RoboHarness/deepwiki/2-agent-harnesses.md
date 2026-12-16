<!-- source: DeepWiki mcp.deepwiki.com · repo BinceQu/RoboHarness · page 2 Agent Harnesses · fetched 2026-11-13 -->

# Agent Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page provides an overview of the agent harness infrastructure located in the `harness/` directory [README.md:47-49]. The harness acts as the bridge between the high-level LLM agent and the embodied simulation/execution environment. RoboHarness supports two generations of agent interfaces: **V1 Plugin Harnesses** (used for the paper results with Claude Code and Codex) and **V2 Robot Workspaces** (which adopt a workspace-as-interface design for R1 Pro and ARX X5 robots) [README.md:33-40, README.md:47-49].

As a parent page, this document outlines the high-level architecture and relationships between these systems. For exhaustive technical specifications, implementation details, and deep dives, refer to the respective child pages:
- [V1 Plugin Harnesses (Claude Code / Codex)](#2.1)
- [V2 Robot Workspaces](#2.2)

---

## V1 Plugin Harnesses (Claude Code / Codex)

The V1 architecture (`harness/v1/`) implements a plugin-based harness centered around the `embodied_claude_code` package [README.md:48]. This framework manages agent execution via Model Context Protocol (MCP) servers, hook scripts, profiling configs, and prompt injection bridges that translate 2D visual clicks and trajectory tracking into actionable robot control primitives.

For details, see [V1 Plugin Harnesses (Claude Code / Codex)](#2.1).

### V1 Architecture and Code Mapping

The following diagram bridges the high-level concepts of the V1 plugin harness to their concrete code entities within the `harness/v1/` directory.

```mermaid
graph TD
    subgraph "Natural Language & Agent Space"
        A["Claude Code Agent"] --> B["Model Context Protocol"]
        B --> C["Prompt Injection & Visual Clicks"]
    end

    subgraph "Code Entity Space"
        C --> D["embodied_claude_code/server.py"]
        C --> E["embodied_claude_code/client.py"]
        D --> F["embodied_claude_code/catalog.py"]
        D --> G["embodied_claude_code/skills.py"]
        D --> H["embodied_claude_code/anthropic_prompt_inject.py"]
        F --> I["embodied_claude_code/recorder.py"]
    end

    Sources: ["README.md:47-48", "harness/v1/claude_code/"]
```

---

## V2 Robot Workspaces

The V2 architecture (`harness/v2/`) introduces a workspace-as-interface paradigm where the agent operates directly inside a structured file system environment [README.md:49]. Instead of rigid plugin calls, the agent reads natural language guidance (`AGENTS.md` / `CLAUDE.md`), inspects robot configurations, executes modular Python tool suites (`perception/`, chassis and end-effector controls), and records execution logs locally [README.md:36-37].

For details, see [V2 Robot Workspaces](#2.2).

### V2 Workspace Architecture and Code Mapping

The following diagram illustrates how the V2 robot workspace maps natural language interactions and environmental observations to underlying codebase entities.

```mermaid
graph TD
    subgraph "Agent Workspace Environment"
        J["Agent Context (AGENTS.md / CLAUDE.md)"] --> K["Workspace Interaction Loop"]
        K --> L["Perception & Tool Invocation"]
    end

    subgraph "Code Entity Space"
        L --> M["harness/v2/session.py"]
        L --> N["harness/v2/serve_robot.py"]
        M --> O["harness/v2/perception/"]
        M --> P["harness/v2/tool_call_history/"]
        N --> Q["harness/v2/setup.sh"]
    end

    Sources: ["README.md:36-40", "harness/v2/"]
```

---

## Summary of Harness Selection

| Harness Version | Target Environment / Models | Key Abstraction | Primary Directory |
| --- | --- | --- | --- |
| **V1** | Claude Code, Codex (`Qwen3.8-Flash-Next-FP8`) | MCP Plugins, Tool Catalog, Prompt Injection | `harness/v1/` [README.md:33-34, README.md:48] |
| **V2** | R1 Pro (BEHAVIOR), ARX X5 (RoboDojo) | Robot Workspace, Markdown Instructions, Python Tools | `harness/v2/` [README.md:61] |

Sources: [`README.md:33-61`]

---

