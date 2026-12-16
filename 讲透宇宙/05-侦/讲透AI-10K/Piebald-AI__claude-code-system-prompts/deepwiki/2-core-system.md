<!-- source: DeepWiki mcp.deepwiki.com · repo Piebald-AI/claude-code-system-prompts · page 2 Core System · fetched 2026-11-19 -->

# Core System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md](system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md)
- [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md](system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md)
- [system-prompts/system-prompt-advisor-tool-instructions.md](system-prompts/system-prompt-advisor-tool-instructions.md)
- [system-prompts/system-prompt-communication-style.md](system-prompts/system-prompt-communication-style.md)
- [system-prompts/system-prompt-dream-team-memory-handling.md](system-prompts/system-prompt-dream-team-memory-handling.md)
- [system-prompts/system-prompt-exploratory-questions-analyze-before-implementing.md](system-prompts/system-prompt-exploratory-questions-analyze-before-implementing.md)

</details>



The Core System documents the foundational components that define Claude Code's behavior, agent architecture, and tool ecosystem. It is built upon a modular architecture of over 500 individual prompt strings that are conditionally assembled to power the agent's operational framework.

The system is organized into three primary pillars:
1.  **Modular System Prompt Architecture** ([Modular System Prompt Architecture](#2.1)) — Behavioral guidelines defining task execution, security, and style.
2.  **Agent Architecture** ([Agent Architecture](#2.2)) — A multi-agent system of specialized roles and delegation patterns.
3.  **Tool Ecosystem** ([Tool Ecosystem](#2.3)) — A comprehensive suite of capabilities for file operations, execution, and external integration.

**Sources:** [README.md:30-63](), [CHANGELOG.md:5-39]()

## System Architecture Overview

Claude Code's architecture bridges natural language instructions with concrete code entities through a sophisticated assembly and execution layer.

**Prompt Assembly and Agent Coordination**

```mermaid
graph TB
    subgraph "Natural Language Space (Prompts)"
        SystemPrompts["system-prompt-*.md<br/>Core Behavioral Rules"]
        AgentPrompts["agent-prompt-*.md<br/>Specialized Roles"]
        ToolDescriptions["tool-description-*.md<br/>Capability Definitions"]
        DataPrompts["data-*.md<br/>Reference Knowledge"]
    end
    
    subgraph "Code Entity Space (Runtime)"
        Coordinator["Main Agent Loop<br/>(Assembled Prompt)"]
        ToolRegistry["Tool Registry<br/>(Built-in & MCP Tools)"]
        AgentTool["agent() Tool<br/>(Sub-agent Factory)"]
    end
    
    subgraph "Execution Layer"
        SubAgents["Sub-Agents<br/>(Explore, Plan, Security)"]
        ExternalTools["External Tools<br/>(Bash, Git, WebFetch)"]
    end
    
    SystemPrompts --> Coordinator
    ToolDescriptions --> ToolRegistry
    AgentPrompts --> AgentTool
    
    Coordinator -->|"Calls"| ToolRegistry
    ToolRegistry -->|"Invokes"| AgentTool
    AgentTool -->|"Spawns"| SubAgents
    ToolRegistry -->|"Executes"| ExternalTools
```

**Sources:** [README.md:46-57](), [README.md:72-152](), [system-prompts/system-prompt-advisor-tool-instructions.md:6-22]()

## Modular System Prompt Architecture

The system's behavior is governed by a modular set of guidelines that are decomposed into atomic files. This allows for selective loading based on the environment and task requirements.

*   **Task Execution**: Guidelines for software engineering focus, read-before-modifying policies, and avoiding over-engineering.
*   **Tone and Style**: Instructions for brief updates, concise summaries, and avoiding unnecessary comments in code [system-prompts/system-prompt-communication-style.md:6-18]().
*   **Security Policies**: An adversarial security monitor evaluates actions against hard and soft block rules to prevent prompt injection and accidental damage [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md:14-22]().

For details, see [Modular System Prompt Architecture](#2.1).

**Sources:** [README.md:58-66](), [system-prompts/system-prompt-communication-style.md:1-18](), [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md:6-30]()

## Agent Architecture

Claude Code utilizes a multi-agent delegation pattern where a main coordinator manages specialized sub-agents.

*   **Explore Agent**: A read-only specialist for codebase search and navigation [README.md:78]().
*   **Plan Agent**: An enhanced agent for architectural planning and design [README.md:79]().
*   **Security Monitor**: Evaluates the environment context, trust slots, and sensitivity slots to govern tool actions [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md:6-29]().
*   **Advisor Tool**: A specialized "stronger reviewer model" that provides guidance before substantive work or upon task completion [system-prompts/system-prompt-advisor-tool-instructions.md:6-17]().

For details, see [Agent Architecture](#2.2).

**Sources:** [README.md:76-80](), [system-prompts/system-prompt-advisor-tool-instructions.md:6-22](), [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md:6-38]()

## Tool Ecosystem

The tool ecosystem provides the interface between the AI and the developer environment. It follows a strict preference hierarchy to ensure safety and efficiency.

| Category | Key Tools | Primary Purpose |
| :--- | :--- | :--- |
| **File Operations** | `Read`, `Write`, `Edit` | Safe manipulation of project files [CHANGELOG.md:24-25]() |
| **Execution** | `Bash` | Shell access with a 7-point safety protocol |
| **Search** | `Grep`, `Glob`, `WebSearch` | Codebase and external information retrieval |
| **Coordination** | `SendMessage`, `TeamCreate` | Multi-agent communication and task management |
| **Memory** | `memory_list`, `memory_read` | Accessing persistent and session-based memory stores [CHANGELOG.md:14-14]() |

For details, see [Tool Ecosystem](#2.3).

**Sources:** [README.md:46-57](), [CHANGELOG.md:14-14](), [CHANGELOG.md:24-25](), [system-prompts/system-prompt-advisor-tool-instructions.md:6-11]()

## Context and Memory Management

The system maintains state through a tiered memory system and dynamic context reminders.

**Memory Flow Architecture**

```mermaid
graph LR
    subgraph "Session Context"
        Transcript["Conversation Transcript"]
        Reminders["System Reminders<br/>(Plan Mode, Team State)"]
    end
    
    subgraph "Durable Memory"
        PersonalMem["Personal Memory<br/>(Dream Consolidation)"]
        TeamMem["Team Memory<br/>(team/ subdirectory)"]
    end
    
    subgraph "Logic"
        Dream["Dream Agent<br/>(Consolidation)"]
    end
    
    Transcript --> Dream
    Dream --> PersonalMem
    Dream --> TeamMem
    TeamMem -->|"Phase 1: Skim"| Coordinator["Coordinator Agent"]
    PersonalMem --> Coordinator
    Reminders --> Coordinator
```

**Sources:** [system-prompts/system-prompt-dream-team-memory-handling.md:6-18](), [CHANGELOG.md:14-14]()

---

