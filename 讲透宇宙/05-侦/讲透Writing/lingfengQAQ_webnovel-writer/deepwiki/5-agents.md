<!-- source: DeepWiki mcp.deepwiki.com · repo lingfengQAQ/webnovel-writer · page 5 Agents · fetched 2026-11-12 -->

# Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/agents/context-agent.md
- webnovel-writer/agents/data-agent.md
- webnovel-writer/agents/deconstruction-agent.md
- webnovel-writer/agents/reviewer.md

</details>



## Purpose and Scope

This page provides a comprehensive overview of the **agent layer** in the webnovel-writer system. Agents are specialized AI components that perform focused tasks within the chapter creation workflow, operating on top of the data layer and below the user-facing skills layer.

This page covers:
- Agent architecture and classification (Core vs. Review agents)
- Agent invocation patterns and execution flow
- Mapping of agents to underlying Python modules and code entities
- Model inheritance and configuration

For detailed documentation of individual agents, see:
- Context Agent implementation: [Context Agent (Context Package Engineer)](#5.1)
- Data Agent implementation: [Data Agent (Data Chain Engineer)](#5.2)
- High-point Checker: [High-point Checker](#5.3)
- Other Review Agents: [Other Review Agents](#5.4)

For information on how agents are invoked during chapter writing, see [webnovel-write](#4.1).

**Sources:** [webnovel-writer/README.md:9-20](), [webnovel-writer/README.md:94-115]()

---

## Agent Taxonomy

The system implements **7 specialized agents** organized into two categories based on their roles in the v5.1 dual-agent architecture. All agents by default use `model: inherit`, meaning they inherit the model used by the active Claude Code session [webnovel-writer/agents/context-agent.md:5](), [webnovel-writer/agents/data-agent.md:5](), [webnovel-writer/agents/reviewer.md:5](), [webnovel-writer/agents/deconstruction-agent.md:5]().

### Agent Classification Diagram

```mermaid
graph TB
    subgraph "Agent Layer (7 Agents)"
        direction TB
        
        subgraph "Core Agents (v5.1 Dual Architecture)"
            CA["Context Agent<br/>上下文包工程师<br/>READ ONLY<br/>context-agent.md"]
            DA["Data Agent<br/>数据链工程师<br/>WRITE ONLY<br/>data-agent.md"]
        end
        
        subgraph "Review Agents (5 Parallel Checkers)"
            REV["Reviewer<br/>统一审查 agent<br/>reviewer.md"]
            %% The reviewer agent is a unified agent that performs 5 dimensions of checks.
            %% The individual checkers (High-point, Consistency, Pacing, OOC, Continuity)
            %% are conceptual dimensions within the reviewer, not separate agent files.
            %% For this diagram, we'll represent the reviewer as the single agent file.
        end

        subgraph "Utility Agents"
            DECON["Deconstruction Agent<br/>参考书拆解<br/>deconstruction-agent.md"]
        end
    end
    
    subgraph "Operational Constraints"
        R1["Context Agent: NO writes to disk"]
        R2["Data Agent: NO content generation"]
        R3["Reviewer: Strict output format"]
        R4["Deconstruction Agent: NO canon writes"]
    end
    
    CA -.enforces.-> R1
    DA -.enforces.-> R2
    REV -.enforces.-> R3
    DECON -.enforces.-> R4
```

**Sources:** [webnovel-writer/agents/context-agent.md:1-7](), [webnovel-writer/agents/data-agent.md:1-7](), [webnovel-writer/agents/reviewer.md:1-7](), [webnovel-writer/agents/deconstruction-agent.md:1-7]()

---

## Agent-to-Code Entity Mapping

This diagram bridges the natural language agent names to concrete code entities in the codebase:

```mermaid
graph LR
    subgraph "Agent Definitions (webnovel-writer/agents/)"
        CA_MD["context-agent.md"]
        DA_MD["data-agent.md"]
        REV_MD["reviewer.md"]
        DECON_MD["deconstruction-agent.md"]
    end
    
    subgraph "Python Logic (webnovel-writer/scripts/)"
        direction TB
        
        subgraph "Context Agent Pipeline"
            WNV_MEM_LOAD["webnovel.py<br/>memory-contract load-context"]
            WNV_MEM_QUERY["webnovel.py<br/>memory-contract query-entity/rules/timeline"]
            WNV_INDEX_READER["webnovel.py<br/>index get-reader-signals"]
        end
        
        subgraph "Data Agent Pipeline"
            WNV_INDEX_GET_ENTITIES["webnovel.py<br/>index get-core-entities"]
            WNV_INDEX_RECENT_APP["webnovel.py<br/>index recent-appearances"]
            WNV_INDEX_GET_ALIASES["webnovel.py<br/>index get-aliases/get-by-alias"]
        end
        
        subgraph "Reviewer Agent Pipeline"
            WNV_STATE_GET_ENTITY["webnovel.py<br/>state get-entity"]
            WNV_INDEX_GET_STATE_CHANGES["webnovel.py<br/>index get-state-changes"]
        end

        subgraph "Deconstruction Agent Pipeline"
            READ_TOOL["Read<br/>(tool)"]
            GREP_TOOL["Grep<br/>(tool)"]
            BASH_TOOL["Bash<br/>(tool)"]
        end
    end
    
    CA_MD --> WNV_MEM_LOAD
    CA_MD --> WNV_MEM_QUERY
    CA_MD --> WNV_INDEX_READER
    
    DA_MD --> WNV_INDEX_GET_ENTITIES
    DA_MD --> WNV_INDEX_RECENT_APP
    DA_MD --> WNV_INDEX_GET_ALIASES
    
    REV_MD --> WNV_STATE_GET_ENTITY
    REV_MD --> WNV_INDEX_GET_STATE_CHANGES

    DECON_MD --> READ_TOOL
    DECON_MD --> GREP_TOOL
    DECON_MD --> BASH_TOOL
```

**Sources:** [webnovel-writer/agents/context-agent.md:21-34](), [webnovel-writer/agents/data-agent.md:16-22](), [webnovel-writer/agents/reviewer.md:24-31](), [webnovel-writer/agents/deconstruction-agent.md:33-35]()

---

## Core Agents (v5.1 Dual Architecture)

The v5.1 architecture enforces strict **read/write separation** between the two core agents to prevent data corruption and enable safe concurrent operations.

### Context Agent (上下文包工程师)

**Role:** Assemble comprehensive context for chapter generation without modifying any persistent state. It acts as a "Context Compressor" that researches and outputs a five-paragraph writing brief for the drafting stage [webnovel-writer/agents/context-agent.md:11-13]().

**File Reference:** `webnovel-writer/agents/context-agent.md`

**Invoked By:** `/webnovel-write` Step 1 (implicitly, as part of context assembly)

**Key Operations:**

| Operation | Data Source | Logic Component |
|-----------|-------------|---------------|
| Load context base package | `story_contracts`, `recent_summaries`, `urgent_loops`, `active_rules`, `protagonist`, `memory_pack`, `genre_profile_excerpt` | `webnovel.py memory-contract load-context` [webnovel-writer/agents/context-agent.md:24-25](), [webnovel-writer/agents/context-agent.md:36]() |
| Query entities | `index.db` | `webnovel.py memory-contract query-entity` [webnovel-writer/agents/context-agent.md:29-30]() |
| Query rules | `index.db` | `webnovel.py memory-contract query-rules` [webnovel-writer/agents/context-agent.md:30-31]() |
| Get timeline | `index.db` | `webnovel.py memory-contract get-timeline` [webnovel-writer/agents/context-agent.md:31-32]() |
| Get reader signals | `index.db` | `webnovel.py index get-reader-signals` [webnovel-writer/agents/context-agent.md:32-33]() |
| Redline validation | Internal logic | `context-agent.md:63-67` |

**Constraints:**
- **READ ONLY**: Does not write to disk [webnovel-writer/agents/context-agent.md:13]().
- **Stateless**: Multiple invocations with same chapter number produce identical output.
- Does not modify outlines, create data, or change nodes [webnovel-writer/agents/context-agent.md:64]().

For details, see [Context Agent (Context Package Engineer)](#5.1).

**Sources:** [webnovel-writer/agents/context-agent.md:11-13](), [webnovel-writer/agents/context-agent.md:24-33](), [webnovel-writer/agents/context-agent.md:63-67]()

---

### Data Agent (数据链工程师)

**Role:** Extract structured information from chapter text and generate commit artifacts. It is responsible for processing the chapter content to update the system's knowledge base [webnovel-writer/agents/data-agent.md:11-13]().

**File Reference:** `webnovel-writer/agents/data-agent.md`

**Invoked By:** `/webnovel-write` Step 5 (implicitly, as part of data agent processing)

**Key Operations:**

| Step | Operation | Description |
|------|-----------|-------------|
| A | Load | Reads chapter text and queries entity index/aliases [webnovel-writer/agents/data-agent.md:28](). |
| B | Extraction & Disambiguation | Extracts facts and resolves ambiguities with confidence thresholds (>0.8 auto, 0.5-0.8 warn, <0.5 manual) [webnovel-writer/agents/data-agent.md:30](). |
| C | Generate Artifacts | Produces three JSON artifacts (`fulfillment_result.json`, `disambiguation_result.json`, `extraction_result.json`) to `.webnovel/tmp/` [webnovel-writer/agents/data-agent.md:32](), [webnovel-writer/agents/data-agent.md:73-77](). |
| D | Summary & Scene Chunking | Writes `summary_text` and `scenes` fields to `extraction_result.json` [webnovel-writer/agents/data-agent.md:34-35](). |

**Constraints:**
- **WRITE ONLY**: Does not generate additional LLM calls [webnovel-writer/agents/data-agent.md:64]().
- Does not directly write to `state/index/summaries/memory/vectors/projection` (these are handled by the chapter-commit projection chain) [webnovel-writer/agents/data-agent.md:65]().
- Only generates temporary artifacts [webnovel-writer/agents/data-agent.md:65]().

For details, see [Data Agent (Data Chain Engineer)](#5.2).

**Sources:** [webnovel-writer/agents/data-agent.md:11-13](), [webnovel-writer/agents/data-agent.md:28-35](), [webnovel-writer/agents/data-agent.md:64-65](), [webnovel-writer/agents/data-agent.md:73-77]()

---

## Review Agents (Five-Dimensional Parallel Quality Gates)

The system uses a unified `reviewer` agent that performs checks across five dimensions: setting consistency, timeline, narrative continuity, character consistency, and logic [webnovel-writer/agents/reviewer.md:14-16](). This agent executes during `/webnovel-write` Step 3.

### Review Agent Execution Flow

```mermaid
stateDiagram-v2
    [*] --> DraftGenerated: Step 2 complete
    
    state ReviewProcess {
        direction LR
        REV["Reviewer Agent<br/>(reviewer.md)"]
    }
    
    DraftGenerated --> REV: Perform 5-dimensional checks
    REV --> AllChecksComplete: All dimensions checked
    AllChecksComplete --> Step4: Proceed to Polish
    
    note right of ReviewProcess
        CRITICAL GATE:
        Step 3 enforces boundary.
        Reviewer must report on all 5 dimensions.
    end note
```

**Sources:** [webnovel-writer/agents/reviewer.md:14-16](), [webnovel-writer/agents/reviewer.md:70-74]()

---

### Review Agent Dimensions

The `reviewer` agent checks the chapter against the following five dimensions, outputting a conclusion for each:

| Dimension | Description | Key Checks |
|-----------|-------------|------------|
| **Setting Consistency** | Matches established world rules, character abilities, and item usage [webnovel-writer/agents/reviewer.md:43-46](). | Character abilities vs. realm, location descriptions, item rules. |
| **Timeline** | Ensures temporal coherence and correct progression of events [webnovel-writer/agents/reviewer.md:48-51](). | Chapter time vs. previous, countdowns, character locations. |
| **Narrative Continuity** | Checks for smooth transitions and resolution of previous hooks [webnovel-writer/agents/reviewer.md:53-56](). | Response to previous chapter's hook, scene transitions, emotional arcs. |
| **Character Consistency** | Verifies character dialogue, behavior, and knowledge boundaries [webnovel-writer/agents/reviewer.md:58-61](). | Dialogue style, actions vs. personality/motivation, character knowledge. |
| **Logic** | Assesses causality, character motivations, and power balance [webnovel-writer/agents/reviewer.md:63-66](). | Cause-effect, rational decisions, combat outcomes. |

The agent must provide a conclusion for each of these five dimensions, even if no issues are found [webnovel-writer/agents/reviewer.md:70-74]().

For details, see [High-point Checker](#5.3) and [Other Review Agents](#5.4).

**Sources:** [webnovel-writer/agents/reviewer.md:14-16](), [webnovel-writer/agents/reviewer.md:43-66](), [webnovel-writer/agents/reviewer.md:70-74]()

---

## Utility Agents

### Deconstruction Agent

**Role:** Analyzes reference novels to extract transferable creative patterns and initialization candidates for `/webnovel-init`, without contaminating the new project's canon [webnovel-writer/agents/deconstruction-agent.md:11-13]().

**File Reference:** `webnovel-writer/agents/deconstruction-agent.md`

**Invoked By:** `/webnovel-init` (as a sub-agent)

**Key Operations:**
- Identifies reader promises, opening hooks, cool-point loops, protagonist/antagonist pressure models, pacing structures, and genre fulfillment methods [webnovel-writer/agents/deconstruction-agent.md:15-16]().
- Extracts conditional frameworks, emotional chains, core trope boundaries, and display/comparison methods [webnovel-writer/agents/deconstruction-agent.md:17]().
- Provides `init_reference_research` JSON containing transferable patterns and differentiation requirements [webnovel-writer/agents/deconstruction-agent.md:18]().

**Constraints:**
- **NO CANON WRITES**: Absolutely forbidden from writing any files to `.story-system/`, `.webnovel/`, `设定集/`, `大纲/`, `正文/`, or any other project canon [webnovel-writer/agents/deconstruction-agent.md:39-40]().
- Does not directly write reference characters, settings, or plot facts into the new project's canon [webnovel-writer/agents/deconstruction-agent.md:19]().
- Only returns structured JSON results, does not write any files [webnovel-writer/agents/deconstruction-agent.md:37]().

**Sources:** [webnovel-writer/agents/deconstruction-agent.md:11-19](), [webnovel-writer/agents/deconstruction-agent.md:37](), [webnovel-writer/agents/deconstruction-agent.md:39-40]()

---

## Agent Invocation Architecture

### Agent Lifecycle in Chapter Writing Workflow

```mermaid
 sequenceDiagram
    participant Write_Skill as /webnovel-write
    participant CA as Context Agent
    participant Writer as Claude (Writer)
    participant Reviewer as Reviewer Agent
    participant DA as Data Agent
    
    Write_Skill->>CA: Step 1: Assemble Context
    CA-->>Write_Skill: context_pack.json
    
    Write_Skill->>Writer: Step 2: Write Chapter
    Writer-->>Write_Skill: Chapter Draft
    
    Write_Skill->>Reviewer: Step 3: Perform 5-dimensional Review
    Reviewer-->>Write_Skill: Review Reports (JSON)
    
    Note over Write_Skill: Step 4: Polish
    
    Write_Skill->>DA: Step 5: Data Extraction
    DA->>DA: Generate tmp artifacts (JSON)
    DA-->>Write_Skill: Artifacts Paths
```

**Sources:** [webnovel-writer/agents/context-agent.md:11-13](), [webnovel-writer/agents/data-agent.md:11-13](), [webnovel-writer/agents/reviewer.md:11-16]()

---

## Agent Configuration

All agents respect centralized configuration and environment variables.

### Model Settings
Individual agents can be assigned specific models in their frontmatter [webnovel-writer/agents/context-agent.md:5]():
```yaml
---
name: context-agent
model: inherit
---
```
The `model: inherit` setting means the agent will use the Claude model currently active in the main Claude Code session.

### Environment Integration
Agents utilize settings from the project `.env` for various operations. For example, the Data Agent's vector embedding process would rely on an embedding API key.

**Sources:** [webnovel-writer/agents/context-agent.md:5](), [webnovel-writer/agents/data-agent.md:5](), [webnovel-writer/agents/reviewer.md:5](), [webnovel-writer/agents/deconstruction-agent.md:5]()

---

