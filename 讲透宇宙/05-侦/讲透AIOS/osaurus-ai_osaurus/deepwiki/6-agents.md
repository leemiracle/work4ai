<!-- source: DeepWiki mcp.deepwiki.com · repo osaurus-ai/osaurus · page 6 Agents · fetched 2026-11-16 -->

# Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Packages/OsaurusCore/Managers/AgentManager.swift](Packages/OsaurusCore/Managers/AgentManager.swift)
- [Packages/OsaurusCore/Models/Agent/Agent.swift](Packages/OsaurusCore/Models/Agent/Agent.swift)
- [Packages/OsaurusCore/Services/Chat/SystemPromptComposer.swift](Packages/OsaurusCore/Services/Chat/SystemPromptComposer.swift)
- [Packages/OsaurusCore/Services/Chat/SystemPromptTemplates.swift](Packages/OsaurusCore/Services/Chat/SystemPromptTemplates.swift)
- [Packages/OsaurusCore/Services/Plugin/PluginHostAPI.swift](Packages/OsaurusCore/Services/Plugin/PluginHostAPI.swift)
- [Packages/OsaurusCore/Tests/Chat/EnabledCapabilitiesManifestTests.swift](Packages/OsaurusCore/Tests/Chat/EnabledCapabilitiesManifestTests.swift)
- [Packages/OsaurusCore/Tests/Chat/PromptTokenTableTests.swift](Packages/OsaurusCore/Tests/Chat/PromptTokenTableTests.swift)
- [Packages/OsaurusCore/Tests/Chat/SystemPromptComposerToolResolutionTests.swift](Packages/OsaurusCore/Tests/Chat/SystemPromptComposerToolResolutionTests.swift)
- [Packages/OsaurusCore/Tests/Chat/SystemPromptDefaultIdentityTests.swift](Packages/OsaurusCore/Tests/Chat/SystemPromptDefaultIdentityTests.swift)
- [Packages/OsaurusCore/Tests/Chat/TotalPromptBudgetTests.swift](Packages/OsaurusCore/Tests/Chat/TotalPromptBudgetTests.swift)
- [Packages/OsaurusCore/Tests/Tool/CapabilityToolsTests.swift](Packages/OsaurusCore/Tests/Tool/CapabilityToolsTests.swift)
- [Packages/OsaurusCore/Tools/CapabilityTools.swift](Packages/OsaurusCore/Tools/CapabilityTools.swift)
- [Packages/OsaurusCore/Tools/ToolRegistry.swift](Packages/OsaurusCore/Tools/ToolRegistry.swift)
- [Packages/OsaurusCore/Views/Agent/AgentsView.swift](Packages/OsaurusCore/Views/Agent/AgentsView.swift)

</details>



This page provides a high-level overview of the Agents subsystem in Osaurus. Agents are customizable AI assistants configured with dedicated system prompts, model preferences, capability assignments, quick actions, memory hooks, schedules, watchers, and per-agent databases.

As a parent overview, this page introduces the major architectural components and links to detailed child pages for specific subsystems:

- For identity, generation parameters, theme, quick actions, and JSON import/export, see [Agent Configuration](#6.1).
- For tool and skill assignments per-agent, see [Capabilities: Tools and Skills](#6.2).
- For the skills system and remote imports, see [Skills](#6.3).
- For per-agent private SQLite databases and self-scheduling, see [Agent DB and Self-Scheduling](#6.4).
- For the iterative tool-calling loop and task states, see [The Agent Loop](#6.5).

---

## Architectural Overview

The agent subsystem integrates configuration stores, runtime registries, and tool executors. Agents serve as independent AI assistants with their own custom system prompt, model preferences, capabilities such as assigned tools and skills, and runtime features.

The diagram below bridges natural language agent concepts to their concrete code entities in the OsaurusCore package to help developers locate the core types and manager classes quickly:

### Diagram: Agent Subsystem Architecture (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Custom Assistant (Agent Concept)"]
        B["Tool & Skill Assignment per Agent"]
        C["Per-Agent Private SQLite Database"]
        D["Iterative Agent Execution Loop"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        E["Agent (Packages/OsaurusCore/Models/Agent/Agent.swift)"]
        F["AgentManager (Packages/OsaurusCore/Managers/AgentManager.swift)"]
        G["ToolRegistry (Packages/OsaurusCore/Tools/ToolRegistry.swift)"]
        H["AgentDatabaseStore (Packages/OsaurusCore/Models/Agent/AgentDatabase.swift)"]
        I["AgentToolLoop (Packages/OsaurusCore/Services/Agent/AgentToolLoop.swift)"]
    end

    A --> E
    A --> F
    B --> G
    C --> H
    D --> I
```

Sources:  
- [Packages/OsaurusCore/Models/Agent/Agent.swift:1-153]()  
- [Packages/OsaurusCore/Managers/AgentManager.swift:53-120]()  
- [Packages/OsaurusCore/Tools/ToolRegistry.swift:127-173]()  

---

## 6.1 Agent Configuration

An **Agent** represents a named, customizable assistant configuration encapsulating identity, a system prompt, model selection preferences, generation parameters, color themes, and quick action prompt templates.  
The built-in Default agent (`Agent.default`) primarily uses global chat settings, while custom agents allow full configuration isolation including unique system prompts and model choices.  
Quick actions serve as prompt templates for frequently used queries and workflows, customizable per agent with built-in fallback defaults.

Agent lifecycle (create, update, delete) and active selection are managed centrally via `AgentManager`. The UI surfaces include `AgentsView` for browsing the agent list, and `AgentDetailView` for deep configuration per agent.

For deep technical details on the `Agent` data model, `AgentStore`, `AgentManager`, `AgentsView`, and `AgentDetailView`, see the child page [Agent Configuration](#6.1).

Sources:  
- [Packages/OsaurusCore/Models/Agent/Agent.swift:5-153]()  
- [Packages/OsaurusCore/Managers/AgentManager.swift:53-120]()  
- [Packages/OsaurusCore/Views/Agent/AgentsView.swift:1-138]()  

---

## 6.2 Capabilities: Tools and Skills

Agents gain functionality by associating capabilities: collections of tools, skills, and compound plugins tailored per agent. This selective assignment controls what each agent can invoke or access during chat or autonomous execution.  
The capability system includes a comprehensive enablement and exposure control mechanism, with indexes and search services to find and assign capabilities efficiently.

Tools and skills differ: tools are code-backed commands or APIs, while skills are markdown-defined procedural helpers. However, both are managed under the broader capability umbrella for assignment and runtime loading.

For details on the UI surfaces like `CapabilitiesTableRepresentable` and `AgentCapabilityManagerView`, plus the underlying data flows in `CapabilityLoadBuffer` and `ToolRegistry`, see the child page [Capabilities: Tools and Skills](#6.2).

Sources:  
- [Packages/OsaurusCore/Tools/CapabilityTools.swift:1-171]()  
- [Packages/OsaurusCore/Tools/ToolRegistry.swift:127-173]()  

---

## 6.3 Skills

Skills represent interpreted procedural prompt fragments and reusable AI behaviors that extend an agent's capabilities without code recompilation. Skills can be imported from GitHub or run as Claude-compatible plugins, enabling a flexible marketplace and rapid extension model.  
This subsystem encompasses skill editing UI, skill stores, runtime loading, and skill update tools. Skills complement tools by providing modular, high-level routines.

For an in-depth look at the skill system, skill import, and runtime loading mechanics, see the dedicated child page [Skills](#6.3).

Sources:  
- [Packages/OsaurusCore/Models/Agent/Agent.swift:12-23]()  

---

## 6.4 Agent DB and Self-Scheduling

Custom agents can opt in to an isolated private SQLite database managed by `AgentDatabaseStore`. This local agent database supports persistent state specific to the agent, including saved views and query caches.  
The database subsystem enforces storage quotas and allows importing/exporting data. It also enables "self-scheduling," where agents autonomously reschedule their next run time via the `schedule_next_run` contract handled by the `NextRunScheduler`.

This provides powerful autonomous workflows and task persistence scoped per agent, enabling complex multi-step logic with stateful continuations.

For schema layout, tool interfaces for database access (`db_*` tools), scheduling contracts, and quota management, see [Agent DB and Self-Scheduling](#6.4).

Sources:  
- [Packages/OsaurusCore/Managers/AgentManager.swift:36-44]()  

---

## 6.5 The Agent Loop

Agents execute tasks via an iterative execution loop called `AgentToolLoop`, which manages tool invocation, error recovery, and budget enforcement. This loop uses the `AgentTaskState` object to track progress, detect invalid argument errors or missing tools, and recover communications with the model gracefully.  
The loop interacts closely with the `ToolRegistry`, dynamically dispatching calls to built-in tools or plugin-provided capabilities, and coordinates with `CapabilityLoadBuffer` to update the available dynamic tool schemas during execution.

### Diagram: Agent Execution Loop (Natural Language to Code Entity Space)

```mermaid
sequenceDiagram
    participant User as "User Query / Task Request"
    participant Loop as AgentToolLoop <br/> (`Packages/OsaurusCore/Services/Agent/AgentToolLoop.swift`)
    participant Registry as ToolRegistry <br/> (`Packages/OsaurusCore/Tools/ToolRegistry.swift`)
    participant Buffer as CapabilityLoadBuffer <br/> (`Packages/OsaurusCore/Tools/CapabilityTools.swift`)

    User->>Loop: Submit prompt & context to run
    Loop->>Registry: Invoke requested tool (e.g., todo, complete, clarify, share_artifact)
    Registry-->>Loop: Return tool result as `ToolEnvelope` string
    Loop->>Buffer: Check for activation triggers to update capabilities
    Buffer-->>Loop: Return new tool schemas loaded dynamically
    Loop->>Loop: Enforce token budget, check tool validity, repeat or finish
```

This loop architecture ensures agents can perform multi-step autonomous work, invoking diverse toolsets while maintaining robust error handling and resource control.

For full technical details on loop internals, task states, tool calling mechanics, and recovery behaviors, see the child page [The Agent Loop](#6.5).

Sources:  
- [Packages/OsaurusCore/Tools/CapabilityTools.swift:41-70]()  
- [Packages/OsaurusCore/Tools/ToolRegistry.swift:127-173]()  

---

# Summary

Agents in Osaurus are modular, customizable AI assistants with dedicated system prompts, runtime preferences, assigned capabilities of tools and skills, autonomous database storage, and a robust execution loop driving multi-step workflows. The subsystem is architected to isolate agent state, support extensible capability assignment, and enable autonomous task execution with scheduling and persistence.

Developers working on or extending agents should begin with the child pages for comprehensive details on agent configuration, capability management, skills ecosystem, agent database features, and the execution loop.

---

# More Information

- [Agent Configuration](#6.1)  
- [Capabilities: Tools and Skills](#6.2)  
- [Skills](#6.3)  
- [Agent DB and Self-Scheduling](#6.4)  
- [The Agent Loop](#6.5)

---

