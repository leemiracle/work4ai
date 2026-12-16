<!-- source: DeepWiki mcp.deepwiki.com · repo Alpha-Dojo/DojoAgents · page 7 Skills and Memory · fetched 2026-11-12 -->

# Skills and Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/cron/jobs.py](dojoagents/cron/jobs.py)
- [dojoagents/dashboard/static/index.html](dojoagents/dashboard/static/index.html)
- [dojoagents/memory/manager.py](dojoagents/memory/manager.py)
- [dojoagents/memory/provider.py](dojoagents/memory/provider.py)
- [dojoagents/skills/built_in/plan/SKILL.md](dojoagents/skills/built_in/plan/SKILL.md)
- [dojoagents/skills/built_in/subagent-driven-development/SKILL.md](dojoagents/skills/built_in/subagent-driven-development/SKILL.md)
- [dojoagents/skills/built_in/writing-plans/SKILL.md](dojoagents/skills/built_in/writing-plans/SKILL.md)
- [dojoagents/tools/plugin_manage.py](dojoagents/tools/plugin_manage.py)
- [dojoagents/tools/registry.py](dojoagents/tools/registry.py)

</details>



The **Skills** and **Memory** subsystems provide DojoAgents with reusable programmatic workflows and long-term contextual awareness. While tools allow agents to perform atomic actions, **Skills** represent higher-level methodologies (like TDD or structured planning) that guide the agent's behavior across multiple turns. **Memory** ensures that relevant context from past interactions or skill executions is available to the LLM during the current session.

### System Interaction Overview

The following diagram illustrates how the `SkillManager` and `MemoryManager` bridge the gap between high-level natural language instructions and concrete code execution.

**Skills and Memory Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query"]
        SkillManifest["SKILL.md (Manifest)"]
    end

    subgraph "Code Entity Space"
        SM["SkillManager"]
        MM["MemoryManager"]
        AL["AgentLoop"]
        SPP["SkillSummaryMemoryProvider"]
        LM["LocalMemory"]
    end

    UserQuery --> AL
    SkillManifest -- "Loaded by" --> SM
    SM -- "Injects Prompt Blocks" --> AL
    
    AL -- "Syncs Turns" --> MM
    MM -- "Delegates to" --> SPP
    MM -- "Delegates to" --> LM
    
    SPP -- "Summarizes Skills" --> AL
    LM -- "Retrieves Context" --> AL
```
Sources: [dojoagents/memory/manager.py:8-12](), [dojoagents/memory/manager.py:26-28](), [dojoagents/memory/manager.py:36-41]()

---

## 7.1 Skills System

Skills are encapsulated workflows defined via a `SKILL.md` manifest. They allow the agent to adopt specific personas or follow strict operational procedures. The system supports built-in skills, user-generated skills, and external skill directories.

### Key Components
*   **SkillManager**: Responsible for discovery, lazy loading, and caching of skills from multiple directories.
*   **SKILL.md**: A standardized format containing YAML metadata (name, version, tags) and Markdown instructions that are injected into the agent's system prompt.
*   **SkillManagerTool**: A specialized tool that allows the agent to discover and inspect available skills during a session.

### Built-in Skills
DojoAgents ships with several core skills that define its standard operating procedures:
*   **`plan`**: Forces the agent into a non-mutating planning mode, saving markdown plans to `.hermes/plans/` [dojoagents/skills/built_in/plan/SKILL.md:1-50]().
*   **`writing-plans`**: Guides the agent in creating "bite-sized" implementation tasks (2-5 minutes each) following TDD principles [dojoagents/skills/built_in/writing-plans/SKILL.md:14-46]().
*   **`subagent-driven-development`**: A complex workflow for executing plans by dispatching fresh subagents for implementation and two-stage review (Spec Compliance and Code Quality) [dojoagents/skills/built_in/subagent-driven-development/SKILL.md:14-151]().

For more details, see [Skills System](#7.1).

---

## 7.2 Memory Providers

The Memory subsystem is orchestrated by the `MemoryManager`, which manages a collection of `MemoryProvider` implementations. These providers are responsible for persisting and retrieving context to keep the LLM's prompt relevant and within token limits.

### Memory Architecture
The `MemoryManager` uses a hook-based system (`MemoryHookProvider`) to intercept `AgentLoop` events, such as `BeforeInvocationEvent` to inject context and `AfterInvocationEvent` to save new turns [dojoagents/memory/manager.py:77-86]().

| Provider | Role | Key File |
| :--- | :--- | :--- |
| **`MemoryManager`** | Orchestrates multiple providers and builds the final system prompt block. | [dojoagents/memory/manager.py:8-12]() |
| **`SkillSummaryMemoryProvider`** | Generates and injects summaries of active or relevant skills into the context. | [dojoagents/memory/manager.py:15-16]() |
| **`LocalMemory`** | Handles session-specific storage and retrieval of recent interactions. | [dojoagents/memory/manager.py:59-71]() |

### Context Assembly
Before each LLM call, the `MemoryManager` performs a `prefetch_all` operation. This gathers prompt blocks from all active providers and joins them into a single system message that is prepended to the conversation history [dojoagents/memory/manager.py:26-34]().

**Memory Context Injection**
```mermaid
sequenceDiagram
    participant AL as AgentLoop
    participant MHP as MemoryHookProvider
    participant MM as MemoryManager
    participant P as MemoryProvider

    AL->>MHP: Trigger BeforeInvocationEvent
    MHP->>MM: initialize(session_id)
    MHP->>MM: prefetch_all(query)
    MM->>P: prefetch(query)
    P-->>MM: prompt_block
    MM-->>MHP: joined_blocks
    MHP->>AL: insert_system_message(joined_blocks)
```
Sources: [dojoagents/memory/manager.py:87-109](), [dojoagents/memory/manager.py:30-34]()

For more details, see [Memory Providers](#7.2).

---

