<!-- source: DeepWiki mcp.deepwiki.com · repo osaurus-ai/osaurus · page 17 Subagents and Delegation · fetched 2026-11-16 -->

# Subagents and Delegation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Packages/OsaurusCore/Configuration/Declarative/ConfigAppBehaviorSections.swift](Packages/OsaurusCore/Configuration/Declarative/ConfigAppBehaviorSections.swift)
- [Packages/OsaurusCore/Configuration/Declarative/ConfigExporter.swift](Packages/OsaurusCore/Configuration/Declarative/ConfigExporter.swift)
- [Packages/OsaurusCore/Services/AgentDelegation/AgentDelegationDispatcher.swift](Packages/OsaurusCore/Services/AgentDelegation/AgentDelegationDispatcher.swift)
- [Packages/OsaurusCore/Subagent/SpawnDescriptors.swift](Packages/OsaurusCore/Subagent/SpawnDescriptors.swift)
- [Packages/OsaurusCore/Tests/Agent/SpawnConfigurationUISourceTests.swift](Packages/OsaurusCore/Tests/Agent/SpawnConfigurationUISourceTests.swift)
- [Packages/OsaurusCore/Tests/AgentDelegation/AgentDelegationDispatcherTests.swift](Packages/OsaurusCore/Tests/AgentDelegation/AgentDelegationDispatcherTests.swift)
- [Packages/OsaurusCore/Tests/Chat/SpawnGuidanceTests.swift](Packages/OsaurusCore/Tests/Chat/SpawnGuidanceTests.swift)
- [Packages/OsaurusCore/Tests/Subagent/SpawnToolTests.swift](Packages/OsaurusCore/Tests/Subagent/SpawnToolTests.swift)
- [Packages/OsaurusCore/Tools/SpawnAgentTool.swift](Packages/OsaurusCore/Tools/SpawnAgentTool.swift)
- [Packages/OsaurusCore/Views/Agent/SpawnConfigurationEditor.swift](Packages/OsaurusCore/Views/Agent/SpawnConfigurationEditor.swift)

</details>



## Purpose and Scope

The Subagents and Delegation subsystem provides an Orchestrator/subagent runtime model enabling a parent agent (or the built-in main chat Orchestrator) to delegate bounded tasks to specialized child workers. This architecture supports single-turn tool calls (`spawn_agent`) as well as parallel heterogeneous batches.

Because local LLMs require substantial GPU memory, the subsystem coordinates memory safety, residency handoffs, capability scoping, and permission gating to ensure concurrent model residency does not destabilize the runtime host.

For detailed technical specifications, implementation internals, and configuration guides, refer to the child pages:
- [Spawn and Delegation Dispatch](#17.1)
- [Subagent Kinds and Capability Scoping](#17.2)
- [RAM Admission and Residency Handoff](#17.3)

---

## Orchestrator and Subagent Architecture

The delegation model separates parent-orchestrator context from child execution context. When an agent invokes a delegation tool, the system resolves the target agent or bare model, enforces permission gates, handles RAM admission, and executes the task either as a lightweight ephemeral loop (`AgentSubagentRunner`) or a fully dispatched background chat session (`AgentDelegationDispatcher`).

### Architecture: Natural Language to Code Entity Mapping

The following diagram bridges the high-level concepts of parent delegation and child execution to their concrete code entities within `OsaurusCore`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Orchestrator["Parent Orchestrator / Main Chat"] -->|"Delegates Task"| SpawnTool["Spawn Tool (spawn_agent)"]
        SpawnTool -->|"Resolves Target"| ChildWorker["Child Worker (Agent)"]
        ChildWorker -->|"Returns Digest"| Orchestrator
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        ChatEngine["ChatEngine / SystemPromptComposer"] -->|"Invokes"| SpawnAgentTool["SpawnAgentTool.swift"]
        SpawnAgentTool -->|"Dispatches"| AgentDelegationDispatcher["AgentDelegationDispatcher.swift"]
        AgentDelegationDispatcher -->|"Spawns Real Session"| ChatSessionData["ChatSessionData"]
    end

    Orchestrator -.-> ChatEngine
    SpawnTool -.-> SpawnAgentTool
    ChildWorker -.-> AgentDelegationDispatcher
```
*Figure 1: Mapping delegation concepts to core Swift types.*

Sources:
- [Packages/OsaurusCore/Tools/SpawnAgentTool.swift:1-139]()
- [Packages/OsaurusCore/Services/AgentDelegation/AgentDelegationDispatcher.swift:1-136]()

---

## Spawn and Delegation Dispatch

Delegation dispatch handles how orchestration instructions are parsed, verified against allow-lists, queued, and executed.

- **Single Tool**: `SpawnAgentTool` parses user tasks, enforces schema constraints via `SpawnInputContract`, and coordinates concurrency waves (`SpawnWaveGate`) [Packages/OsaurusCore/Tools/SpawnAgentTool.swift:1-139](). The `spawn_agent` tool is the *only* delegation tool; several calls in one message run as one wave [Packages/OsaurusCore/Tools/SpawnAgentTool.swift:7-11]().
- **Dispatcher**: Agent-targeted tasks route through `AgentDelegationDispatcher` to maintain a persisted child `ChatSession` complete with the target agent's tools, system prompt, and working folder configuration [Packages/OsaurusCore/Services/AgentDelegation/AgentDelegationDispatcher.swift:1-136](). The child retains the target agent's tools, temperature, and memory, and its model is resolved by spawn admission [Packages/OsaurusCore/Services/AgentDelegation/AgentDelegationDispatcher.swift:9-12]().
- **Configuration UI**: `SpawnConfigurationEditor` provides a shared configuration surface for custom agents and settings sections, managing allowed targets, permission defaults, and budgets [Packages/OsaurusCore/Views/Agent/SpawnConfigurationEditor.swift:1-154](). This editor is used by both the custom agent's Subagents tab and the Orchestrator's Settings tab [Packages/OsaurusCore/Views/Agent/SpawnConfigurationEditor.swift:5-8]().

For details, see [Spawn and Delegation Dispatch](#17.1).

Sources:
- [Packages/OsaurusCore/Tools/SpawnAgentTool.swift:1-139]()
- [Packages/OsaurusCore/Services/AgentDelegation/AgentDelegationDispatcher.swift:1-136]()
- [Packages/OsaurusCore/Views/Agent/SpawnConfigurationEditor.swift:1-154]()
- [Packages/OsaurusCore/Tests/AgentDelegation/AgentDelegationDispatcherTests.swift:1-154]()
- [Packages/OsaurusCore/Tests/Agent/SpawnConfigurationUISourceTests.swift:1-138]()
- [Packages/OsaurusCore/Tests/Subagent/SpawnToolTests.swift:1-158]()
- [Packages/OsaurusCore/Configuration/Declarative/ConfigAppBehaviorSections.swift:1-143]()

---

## Subagent Kinds and Capability Scoping

Subagents are categorized by their execution capability kind (`SubagentKind`), restricting what tools and environment access they possess.

- **Concrete Kinds**: The system supports various subagent kinds, including text/coding analysis, AppleScript automation, computer use, browser use, and image generation. The `TextSubagentKind` determines the child's toolset, folding in capability-gated built-ins like knowledge tools or web search based on the parent agent's configuration [Packages/OsaurusCore/Tests/Subagent/SpawnToolTests.swift:38-81]().
- **Feeds and Reporting**: Subagent execution streams telemetry and progress updates. The `AgentDelegationDispatcher` harvests artifacts shared by the child session and copies them into the parent session's store, depositing typed `SharedArtifact`s for the parent chat loop to drain [Packages/OsaurusCore/Services/AgentDelegation/AgentDelegationDispatcher.swift:40-49]().

For details, see [Subagent Kinds and Capability Scoping](#17.2).

Sources:
- [Packages/OsaurusCore/Services/AgentDelegation/AgentDelegationDispatcher.swift:40-49]()
- [Packages/OsaurusCore/Subagent/SpawnDescriptors.swift:1-166]()
- [Packages/OsaurusCore/Tests/Subagent/SpawnToolTests.swift:38-81]()
- [Packages/OsaurusCore/Tests/Chat/SpawnGuidanceTests.swift:1-171]()

---

## RAM Admission and Residency Handoff

When local models are involved in delegation, hardware memory limits dictate whether a subagent can run concurrently or whether an exclusive GPU residency handoff must occur.

### Residency and Admission Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        TaskRequest["Delegated Subagent Task"] --> CheckMem["Check Available System/GPU RAM"]
        CheckMem -->|Sufficient| ModelResidency["Manage Model Residency (Unload Parent -> Load Child -> Run -> Restore)"]
        CheckMem -->|Insufficient| RefuseTask["Refuse Admission / Fallback"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        TaskRequest --> SubagentAdmission["SubagentAdmission / SubagentBatchAdmissionPlanner"]
        SubagentAdmission --> ChatResidencyHandoff["ChatResidencyHandoff.swift"]
        ChatResidencyHandoff --> ModelResidencyManager["ModelResidencyManager"]
        ChatResidencyHandoff -->|Lease Execution| ChildRun["Execute Subagent Run"]
    end
```
*Figure 2: RAM Admission and model residency handoff mechanics.*

- **Admission Planning**: `SubagentAdmission` and `SubagentBatchAdmissionPlanner` evaluate system headroom and admission position limits before executing tasks.
- **Residency Handoff**: `ChatResidencyHandoff` manages the single-residency lifecycle (`ChatResidencyLease`), ensuring that when a local orchestrator model differs from a local subagent model, the orchestrator is safely unloaded, the subagent model is loaded, and the orchestrator is restored post-execution. The `localTextEnabled` setting in `DelegationSection` (from `ConfigAppBehaviorSections`) controls whether this RAM-safety sequence is enforced for local text delegation [Packages/OsaurusCore/Configuration/Declarative/ConfigAppBehaviorSections.swift:25-33]().

For details, see [RAM Admission and Residency Handoff](#17.3).

Sources:
- [Packages/OsaurusCore/Configuration/Declarative/ConfigAppBehaviorSections.swift:25-33]()

---

