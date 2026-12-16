<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/plugins · extra page Ralph Loop Plugin · fetched 2026-11-19 -->

# Ralph Loop Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [continual-learning/.cursor-plugin/plugin.json](continual-learning/.cursor-plugin/plugin.json)
- [continual-learning/LICENSE](continual-learning/LICENSE)
- [continual-learning/README.md](continual-learning/README.md)
- [continual-learning/agents/agents-memory-updater.md](continual-learning/agents/agents-memory-updater.md)
- [continual-learning/assets/avatar.png](continual-learning/assets/avatar.png)
- [continual-learning/hooks/continual-learning-stop.ts](continual-learning/hooks/continual-learning-stop.ts)
- [continual-learning/hooks/hooks.json](continual-learning/hooks/hooks.json)
- [continual-learning/skills/continual-learning/SKILL.md](continual-learning/skills/continual-learning/SKILL.md)

</details>



## Purpose and Scope

This document covers the Ralph Loop Plugin (`ralph-loop`), a meta-plugin that enables continuous self-referential AI loops for iterative development [ralph-loop/.cursor-plugin/plugin.json:1-5](). The plugin implements the "Ralph Wiggum technique" pioneered by Geoffrey Huntley, feeding the same prompt back to the AI agent after every turn until task completion criteria are met [ralph-loop/skills/ralph-loop-help/SKILL.md:14-18]().

Sources: [ralph-loop/.cursor-plugin/plugin.json:1-30]()

---

## Core Concept: The Ralph Wiggum Technique

The Ralph Loop implements an iterative development pattern where the AI agent receives the **same prompt** repeatedly [ralph-loop/skills/ralph-loop/SKILL.md:10-11](). The "self-referential" aspect comes from the agent observing its own previous work in the file system and git history rather than feeding tool outputs back as direct message inputs [ralph-loop/skills/ralph-loop-help/SKILL.md:17-18]().

Each iteration follows this cycle:
1. The agent receives the identical original prompt [ralph-loop/skills/ralph-loop-help/SKILL.md:21-22]().
2. The agent modifies source files based on the current workspace state [ralph-loop/skills/ralph-loop-help/SKILL.md:23-24]().
3. The agent attempts to complete the turn [ralph-loop/hooks/stop-hook.sh:4-5]().
4. The stop hook (`stop-hook.sh`) intercepts the completion event [ralph-loop/hooks/stop-hook.sh:9-10]().
5. The hook feeds the identical prompt back as a `followup_message` [ralph-loop/hooks/stop-hook.sh:79-84]().
6. The agent observes its previous modifications in the working tree and iterates further [ralph-loop/skills/ralph-loop-help/SKILL.md:25-26]().

Sources: [ralph-loop/skills/ralph-loop-help/SKILL.md:14-27](), [ralph-loop/skills/ralph-loop/SKILL.md:10-44](), [ralph-loop/hooks/stop-hook.sh:44-55]()

---

## Architecture Overview

### Component Structure and Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space: User Intents"
        INTENT_START["Start Iterative Loop"]
        INTENT_CANCEL["Cancel Active Loop"]
        INTENT_HELP["Explain Ralph Technique"]
    end

    subgraph "Code Entity Space: Skill Files"
        SKILL_RALPH["ralph-loop/skills/ralph-loop/SKILL.md"]
        SKILL_CANCEL["ralph-loop/skills/cancel-ralph/SKILL.md"]
        SKILL_HELP["ralph-loop/skills/ralph-loop-help/SKILL.md"]
    end

    subgraph "Code Entity Space: Hook Config & Scripts"
        HOOKS_JSON["ralph-loop/hooks/hooks.json"]
        STOP_SH["ralph-loop/hooks/stop-hook.sh"]
        CAPTURE_SH["ralph-loop/hooks/capture-response.sh"]
    end

    subgraph "State Entity Space: Scratchpad & Flags"
        SCRATCHPAD[".cursor/ralph/scratchpad.md"]
        DONE_FLAG[".cursor/ralph/done"]
    end

    INTENT_START --> SKILL_RALPH
    INTENT_CANCEL --> SKILL_CANCEL
    INTENT_HELP --> SKILL_HELP

    SKILL_RALPH -->|"writes frontmatter+prompt"| SCRATCHPAD
    SKILL_CANCEL -->|"rm -rf"| SCRATCHPAD
    SKILL_CANCEL -->|"rm -rf"| DONE_FLAG

    HOOKS_JSON -->|"registers afterAgentResponse"| CAPTURE_SH
    HOOKS_JSON -->|"registers stop"| STOP_SH

    CAPTURE_SH -->|"touches when promise met"| DONE_FLAG
    STOP_SH -->|"reads iteration and limits"| SCRATCHPAD
    STOP_SH -->|"checks presence"| DONE_FLAG
    STOP_SH -->|"updates iteration count"| SCRATCHPAD
```

**Diagram: Natural Language to Code Entity Space for Ralph Loop Components**

Sources: [ralph-loop/.cursor-plugin/plugin.json:28-29](), [ralph-loop/hooks/hooks.json:1-16](), [ralph-loop/skills/ralph-loop/SKILL.md:18-28]()

---

### State Management

The plugin maintains execution state within the `.cursor/ralph/` directory [ralph-loop/skills/ralph-loop/SKILL.md:18]() using two primary files:

| File Path | Purpose | Created By | Consumed By |
|-----------|---------|------------|-------------|
| `.cursor/ralph/scratchpad.md` | Stores YAML frontmatter (`iteration`, `max_iterations`, `completion_promise`) and the raw user prompt body | `ralph-loop` skill [ralph-loop/skills/ralph-loop/SKILL.md:18-28]() | `stop-hook.sh` [ralph-loop/hooks/stop-hook.sh:16]() |
| `.cursor/ralph/done` | Flag file indicating the completion promise was detected in an agent response | `capture-response.sh` [ralph-loop/hooks/capture-response.sh:16](), [ralph-loop/hooks/capture-response.sh:43]() | `stop-hook.sh` [ralph-loop/hooks/stop-hook.sh:17](), [ralph-loop/hooks/stop-hook.sh:44]() |

Sources: [ralph-loop/skills/ralph-loop/SKILL.md:18-39](), [ralph-loop/hooks/stop-hook.sh:14-17](), [ralph-loop/hooks/capture-response.sh:14-16]()

---

## Hook System Implementation

### Hook Registration

The plugin declares its event bindings in `ralph-loop/hooks/hooks.json`:
- **`afterAgentResponse`**: Triggers `ralph-loop/hooks/capture-response.sh` [ralph-loop/hooks/hooks.json:4-8]().
- **`stop`**: Triggers `ralph-loop/hooks/stop-hook.sh` [ralph-loop/hooks/hooks.json:9-14]().

Sources: [ralph-loop/hooks/hooks.json:1-16]()

---

### Stop Hook Script Execution and State Machine

```mermaid
stateDiagram-v2
    [*] --> CheckStateFile: "stop event triggers stop-hook.sh"
    
    CheckStateFile --> ExitNormal: "scratchpad.md missing (exit 0)"
    CheckStateFile --> ParseFrontmatter: "scratchpad.md exists"
    
    ParseFrontmatter --> ValidateNumeric
    ValidateNumeric --> CorruptedExit: "invalid iteration/max_iterations"
    ValidateNumeric --> CheckDoneFlag: "numeric validation passes"
    
    CheckDoneFlag --> PromiseFulfilled: "done flag exists (.cursor/ralph/done)"
    CheckDoneFlag --> CheckMaxIterations: "no done flag present"
    
    CheckMaxIterations --> MaxLimitReached: "iteration >= max_iterations"
    CheckMaxIterations --> ExtractPrompt: "under max limit"
    
    ExtractPrompt --> CorruptedExit: "prompt text empty"
    ExtractPrompt --> IncrementIteration: "prompt text valid"
    
    IncrementIteration --> BuildFollowupMessage
    BuildFollowupMessage --> OutputJson: "jq -n --arg msg FOLLOWUP"
    
    OutputJson --> [*]
    PromiseFulfilled --> CleanupAndExit: "rm scratchpad.md done"
    MaxLimitReached --> CleanupAndExit: "rm scratchpad.md done"
    CorruptedExit --> CleanupAndExit: "rm scratchpad.md done"
    
    CleanupAndExit --> [*]
    ExitNormal --> [*]
```

**Diagram: stop-hook.sh Execution State Machine**

Sources: [ralph-loop/hooks/stop-hook.sh:1-86]()

---

### Completion Promise Detection (`capture-response.sh`)

The `afterAgentResponse` hook executes `ralph-loop/hooks/capture-response.sh` to monitor assistant outputs [ralph-loop/hooks/hooks.json:4-8](). 
- It reads response data via standard input [ralph-loop/hooks/capture-response.sh:12]().
- It checks for the `<promise>` tag matching the configured completion criteria [ralph-loop/hooks/capture-response.sh:40-43]().

Sources: [ralph-loop/hooks/capture-response.sh:1-46]()

---

## Skills Reference

### `ralph-loop` Skill
- **File:** `ralph-loop/skills/ralph-loop/SKILL.md` [ralph-loop/skills/ralph-loop/SKILL.md:1-54]()
- **Trigger:** User requests an iterative loop or autonomous task execution [ralph-loop/skills/ralph-loop/SKILL.md:10-11]().

### `cancel-ralph` Skill
- **File:** `ralph-loop/skills/cancel-ralph/SKILL.md` [ralph-loop/skills/cancel-ralph/SKILL.md:1-28]()
- **Trigger:** User asks to stop, abort, or cancel an active Ralph loop [ralph-loop/skills/cancel-ralph/SKILL.md:10]().

### `ralph-loop-help` Skill
- **File:** `ralph-loop/skills/ralph-loop-help/SKILL.md` [ralph-loop/skills/ralph-loop-help/SKILL.md:1-81]()
- **Trigger:** User asks what Ralph Loop is or requests usage guidance [ralph-loop/skills/ralph-loop-help/SKILL.md:10]().

Sources: [ralph-loop/skills/ralph-loop/SKILL.md:1-54](), [ralph-loop/skills/cancel-ralph/SKILL.md:1-28](), [ralph-loop/skills/ralph-loop-help/SKILL.md:1-81]()

---

## Complete Iteration Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant Skill as "ralph-loop/skills/ralph-loop/SKILL.md"
    participant Scratchpad as ".cursor/ralph/scratchpad.md"
    participant Capture as "ralph-loop/hooks/capture-response.sh"
    participant DoneFlag as ".cursor/ralph/done"
    participant StopHook as "ralph-loop/hooks/stop-hook.sh"
    
    User->>Agent: "Start ralph loop..."
    Agent->>Skill: Invoke skill execution
    Skill->>Scratchpad: Write frontmatter & task prompt
    Skill-->>Agent: Confirm loop active
    
    loop Iteration N
        Agent->>Agent: Work on task, modify source files
        Agent->>Capture: Trigger afterAgentResponse hook
        Capture->>Scratchpad: Read completion_promise
        Capture->>Capture: Scan text for <promise>...</promise>
        
        alt Promise found
            Capture->>DoneFlag: touch .cursor/ralph/done
        end
        
        Agent->>StopHook: Trigger stop hook event
        StopHook->>Scratchpad: Read iteration, max_iterations, promise
        StopHook->>DoneFlag: Check if done flag exists
        
        alt Done flag exists
            StopHook->>Scratchpad: Remove state files
            StopHook-->>Agent: Exit loop
        else Max iterations reached
            StopHook->>Scratchpad: Remove state files
            StopHook-->>Agent: Exit loop
        else Continue Loop
            StopHook->>Scratchpad: Increment iteration
            StopHook-->>Agent: Return followup message
        end
    end
```

**Diagram: Complete Sequence of a Ralph Loop Iteration**

Sources: [ralph-loop/hooks/stop-hook.sh:1-86](), [ralph-loop/hooks/capture-response.sh:1-46](), [ralph-loop/skills/ralph-loop/SKILL.md:18-44]()

---

## Usage Patterns and Best Practices

### Writing Effective Prompts
- **Define explicit completion criteria:** Vague objectives prevent automated convergence [ralph-loop/skills/ralph-loop-help/SKILL.md:61-68]().
- **Set safety limits:** Always configure `--max-iterations N` to prevent runaway loops [ralph-loop/skills/ralph-loop/SKILL.md:49]().

Sources: [ralph-loop/skills/ralph-loop/SKILL.md:45-51](), [ralph-loop/skills/ralph-loop-help/SKILL.md:61-73]()

---

