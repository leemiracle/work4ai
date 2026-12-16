<!-- source: DeepWiki mcp.deepwiki.com · repo openbin-ai/binny · page 2 Agent Engine · fetched 2026-11-16 -->

# Agent Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/build.go](internal/agent/build.go)
- [internal/agent/engine.go](internal/agent/engine.go)
- [internal/agent/engine_test.go](internal/agent/engine_test.go)

</details>



## Purpose and Scope

The Agent Engine drives BINNY's core automated reverse engineering loop over a single conversation session [internal/agent/engine.go:15-18](). It coordinates phase state transitions, tool dispatches, LLM completions, token and round budgets, and context compaction. The engine is stepped one provider round-trip at a time via `Step()`, allowing terminal user interfaces (TUIs) to run the loop asynchronously, surface incremental progress, and pause cleanly on user queries or spend caps [internal/agent/engine.go:15-18](). 

This page provides a high-level overview of the analysis loop, engine lifecycle, and resource governance. For specific implementation details, refer to the child pages:
- Prompt Construction: [Prompt Construction](#2.1)
- Investigation State, Persistence & Context Compaction: [Investigation State, Persistence & Context Compaction](#2.2)
- Agent Tool Surface: [Agent Tool Surface](#2.3)
- Reporting: [Reporting: Malware (MAR) and Vulnerability (VRR) Outputs](#2.4)
- Playbooks & Vulnerability Classes: [Playbooks & Vulnerability Classes](#2.5)

Sources: [internal/agent/engine.go:15-18](), [internal/agent/build.go:12-16]()

---

## State Machine & Analysis Loop

The engine manages an internal phase machine divided into distinct analytical stages: triage, investigation, synthesis, review, and completion [internal/agent/engine.go:88-94](). 

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Triage["TriageSample"] --> Investigate["InvestigateFindings"]
        Investigate --> Synthesize["SynthesizeReport"]
        Synthesize --> Review["InteractiveReview"]
        Review --> Done["EngineComplete"]
    end
    subgraph "CodeEntitySpace"
        ST["agent.stageTriage"] --> SI["agent.stageInvestigate"]
        SI --> SS["agent.stageSynthesize"]
        SS --> SR["agent.stageReview"]
        SR --> SD["agent.stageDone"]
    end
```

1. **`stageTriage`**: Initial classification and intent detection, setting the sample's high-level taxonomy [internal/agent/engine_test.go:41-44]().
2. **`stageInvestigate`**: Deep exploration using read, search, and sandbox tools to uncover findings and satisfy analysis objectives [internal/agent/engine_test.go:45-50]().
3. **`stageSynthesize`**: Assembly and writing of structured report sections [internal/agent/engine_test.go:52-56]().
4. **`stageReview`**: Post-draft conversational Q&A retaining full conversation memory without advancing phases [internal/agent/engine.go:92-92]().
5. **`stageDone`**: Termination of the execution loop.

Sources: [internal/agent/engine.go:88-94](), [internal/agent/engine_test.go:41-58]()

---

## Engine Structure & Step Execution

The `Engine` struct encapsulates session state, investigations, tool registries, LLM providers, and execution budgets [internal/agent/engine.go:19-56](). The `Build` function instantiates the engine by wiring together the API client, project metadata, toolboxes, and output handlers [internal/agent/build.go:16-57]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SessionInit["InitializeSession"] --> ToolConfig["ConfigureToolbox"]
        ToolConfig --> ExecutionLoop["ExecuteProviderStep"]
    end
    subgraph "CodeEntitySpace"
        BS["agent.Build"] --> RG["tools.NewRegistry"]
        BS --> TB["tools.NewToolbox"]
        RG --> NE["agent.NewEngine"]
        NE --> ST["agent.Engine.Step"]
        ST --> PR["llm.Provider"]
    end
```

The execution state is returned via `StepResult`, which indicates whether the engine is awaiting user input, completed a turn, hit a checkpoint, reached a spend cap, or encountered an error [internal/agent/engine.go:124-133]().

| Field / Method | Code Symbol | Description |
| :--- | :--- | :--- |
| Engine Struct | `agent.Engine` | Main driver for the conversation and phase machine [internal/agent/engine.go:19-56]() |
| Initialization | `agent.Build` | Constructs provider, tool registry, and investigation context [internal/agent/build.go:16-57]() |
| Step Execution | `agent.Engine.Step` | Executes a single provider round-trip and processes tool calls [internal/agent/engine.go:16-18]() |
| Step Outcome | `agent.StepResult` | Captures transcript lines, pending questions, and pause states [internal/agent/engine.go:124-133]() |

Sources: [internal/agent/engine.go:19-56](), [internal/agent/build.go:16-57](), [internal/agent/engine.go:124-133]()

---

## Budgets, Limits & Context Compaction

To prevent runaway costs and context window exhaustion, `Engine` enforces strict constraints on round counts, token usage, and history size [internal/agent/engine.go:37-67]().

- **Token & Round Limits**: `maxTokens` tracks cumulative token usage against project settings (defaulting to ~120k tokens), while `maxRounds` bounds investigation turns [internal/agent/engine.go:38-43]().
- **Spend Caps**: When thresholds are breached, `capReason` flags the limit (`"rounds"`, `"tokens"`, or `"synth"`), pausing execution until an analyst grants an explicit extension via `ContinuePastCap` [internal/agent/engine.go:50-52]().
- **Context Compaction**: When conversation byte length exceeds `compactThreshold` (defaulting to 200,000 bytes or scaled down for smaller context window local models), older tool results are elided while retaining the `compactKeepRecent` trailing messages verbatim [internal/agent/engine.go:53-67]().

Sources: [internal/agent/engine.go:37-67]()

---

## Child Pages

For comprehensive details on specific subsystems, consult the following child pages:
- [Prompt Construction](#2.1)
- [Investigation State, Persistence & Context Compaction](#2.2)
- [Agent Tool Surface](#2.3)
- [Reporting: Malware (MAR) and Vulnerability (VRR) Outputs](#2.4)
- [Playbooks & Vulnerability Classes](#2.5)

---

