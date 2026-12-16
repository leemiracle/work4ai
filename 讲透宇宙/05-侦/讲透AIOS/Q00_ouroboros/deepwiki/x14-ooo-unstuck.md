<!-- source: DeepWiki mcp.deepwiki.com · repo Q00/ouroboros · extra page ooo unstuck · fetched 2026-11-16 -->

# ooo unstuck

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/evolution-loop.md](docs/guides/evolution-loop.md)
- [docs/guides/tui-usage.md](docs/guides/tui-usage.md)
- [docs/runtime-guides/opencode.md](docs/runtime-guides/opencode.md)
- [skills/evaluate/SKILL.md](skills/evaluate/SKILL.md)
- [skills/evolve/SKILL.md](skills/evolve/SKILL.md)
- [skills/interview/SKILL.md](skills/interview/SKILL.md)
- [skills/ralph/SKILL.md](skills/ralph/SKILL.md)
- [skills/run/SKILL.md](skills/run/SKILL.md)
- [skills/seed/SKILL.md](skills/seed/SKILL.md)
- [skills/status/SKILL.md](skills/status/SKILL.md)
- [skills/unstuck/SKILL.md](skills/unstuck/SKILL.md)
- [skills/welcome/SKILL.md](skills/welcome/SKILL.md)
- [src/ouroboros/cli/commands/uninstall.py](src/ouroboros/cli/commands/uninstall.py)
- [src/ouroboros/cli/opencode_config.py](src/ouroboros/cli/opencode_config.py)
- [src/ouroboros/core/ac_tree.py](src/ouroboros/core/ac_tree.py)
- [src/ouroboros/mcp/tools/evaluation_handlers.py](src/ouroboros/mcp/tools/evaluation_handlers.py)
- [src/ouroboros/opencode/plugin/ouroboros-bridge.test.ts](src/ouroboros/opencode/plugin/ouroboros-bridge.test.ts)
- [src/ouroboros/opencode/plugin/ouroboros-bridge.ts](src/ouroboros/opencode/plugin/ouroboros-bridge.ts)
- [src/ouroboros/resilience/__init__.py](src/ouroboros/resilience/__init__.py)
- [src/ouroboros/resilience/lateral.py](src/ouroboros/resilience/lateral.py)
- [src/ouroboros/resilience/recovery.py](src/ouroboros/resilience/recovery.py)
- [src/ouroboros/resilience/stagnation.py](src/ouroboros/resilience/stagnation.py)
- [src/ouroboros/routing/tiers.py](src/ouroboros/routing/tiers.py)
- [tests/unit/cli/test_uninstall.py](tests/unit/cli/test_uninstall.py)
- [tests/unit/mcp/tools/test_lateral_think_handler.py](tests/unit/mcp/tools/test_lateral_think_handler.py)
- [tests/unit/resilience/__init__.py](tests/unit/resilience/__init__.py)
- [tests/unit/resilience/test_lateral.py](tests/unit/resilience/test_lateral.py)
- [tests/unit/resilience/test_recovery.py](tests/unit/resilience/test_recovery.py)
- [tests/unit/resilience/test_stagnation.py](tests/unit/resilience/test_stagnation.py)

</details>



## Purpose and Scope

The `ooo unstuck` command breaks through stagnation by applying lateral thinking personas to reframe blocked problems. It provides 5 distinct cognitive approaches—each embodied by a specialized agent—that challenge assumptions, simplify complexity, or restructure the problem space entirely. This skill is critical for the "Evolutionary Loop" [skills/welcome/SKILL.md:129-131](), particularly when the system detects patterns like oscillation or diminishing returns during autonomous execution.

This page documents the unstuck command's mechanics, persona selection logic, and integration with the evolutionary loop's stagnation detection. For the broader evolutionary workflow context, see [4.1.5](). For the MCP tool architecture that powers unstuck in Full Mode, see [5.2.5]().

**Sources:** [skills/unstuck/SKILL.md:1-10](), [skills/welcome/SKILL.md:129-131](), [src/ouroboros/resilience/lateral.py:1-30]()

---

## The Five Lateral Thinking Personas

Each persona represents a different mode of attacking stuck situations. The system selects the appropriate persona based on failure patterns detected in the `ExecutionHistory` or via explicit user request.

| Persona | Style | When to Use | Cognitive Strategy |
|---------|-------|-------------|-------------------|
| **hacker** | "Make it work first, elegance later" | When overthinking blocks progress | Unconventional, finds workarounds |
| **researcher** | "What information are we missing?" | When the problem is unclear | Seeks additional information |
| **simplifier** | "Cut scope, return to MVP" | When complexity is overwhelming | Reduces complexity, removes assumptions |
| **architect** | "Restructure the approach entirely" | When the current design is wrong | Restructures fundamentally |
| **contrarian** | "What if we're solving the wrong problem?" | When assumptions need challenging | Inverts assumptions, questions everything |

**Sources:** [src/ouroboros/resilience/lateral.py:50-80](), [src/ouroboros/resilience/__init__.py:20-26]()

---

## Execution Flow

### Lateral Thinking Decision Process

```mermaid
graph TB
    Invoke["User: ooo unstuck"]
    ToolSearch["ToolSearch query: '+ouroboros lateral'"]
    MCPCheck{"MCP tool<br/>loaded?"}
    
    ContextAnalysis["Analyze context:<br/>- Recent failures<br/>- Approaches tried<br/>- Stagnation Pattern"]
    
    PersonaRequest{"Persona<br/>requested?"}
    AutoSelect["Auto-select persona:<br/>- SPINNING → hacker/contrarian<br/>- NO_DRIFT → researcher/architect<br/>- DIMINISHING → simplifier/researcher<br/>- OSCILLATION → architect/simplifier"]
    
    UseRequested["Use requested<br/>persona"]
    
    MCPCall["ouroboros_lateral_think<br/>problem_context<br/>current_approach<br/>persona<br/>failed_attempts"]
    
    FallbackAgent["Delegate to agent:<br/>ouroboros:contrarian<br/>ouroboros:hacker<br/>ouroboros:simplifier<br/>ouroboros:researcher<br/>ouroboros:architect"]
    
    Present["Present:<br/>- Approach summary<br/>- Reframing prompt<br/>- Questions to consider"]
    
    Invoke --> ToolSearch
    ToolSearch --> MCPCheck
    
    MCPCheck -->|Yes| ContextAnalysis
    MCPCheck -->|No| FallbackAgent
    
    ContextAnalysis --> PersonaRequest
    PersonaRequest -->|Yes| UseRequested
    PersonaRequest -->|No| AutoSelect
    
    UseRequested --> MCPCall
    AutoSelect --> MCPCall
    MCPCall --> Present
    
    FallbackAgent --> Present
```

**Diagram: Unstuck Command Execution Flow**

The command begins with discovery of the `ouroboros_lateral_think` MCP tool. If MCP is unavailable, it falls back to internal persona strategies defined in `skills/unstuck/SKILL.md`. Persona selection is either explicit or automatically derived using `suggest_lateral_persona_for_pattern`.

**Sources:** [skills/unstuck/SKILL.md:15-45](), [src/ouroboros/resilience/lateral.py:196-210](), [src/ouroboros/resilience/recovery.py:46-47]()

---

## MCP Tool Integration

### Tool Loading Pattern

```mermaid
graph LR
    subgraph "MCP Tool Discovery"
        TS["ToolSearch tool"]
        Query["query: '+ouroboros lateral'"]
        DeferredTool["ouroboros_lateral_think"]
    end
    
    subgraph "Tool Call"
        Args["Arguments:<br/>- problem_context: str<br/>- current_approach: str<br/>- persona: str<br/>- failed_attempts: list[str]"]
        Response["Response:<br/>- approach_summary<br/>- reframing_prompt<br/>- questions"]
    end
    
    TS --> Query
    Query --> DeferredTool
    DeferredTool --> Args
    Args --> Response
```

**Diagram: ouroboros_lateral_think MCP Tool Structure**

The `LateralThinkHandler` [src/ouroboros/mcp/tools/evaluation_handlers.py:218-260]() manages the tool interface. It validates inputs and can handle multiple personas simultaneously when dispatched via the bridge plugin. In `ooo auto` mode, the `EVALUATE → UNSTUCK_LATERAL` recovery loop uses these tools to automatically resolve blockers [src/ouroboros/mcp/tools/evaluation_handlers.py:6-7]().

**Sources:** [src/ouroboros/mcp/tools/evaluation_handlers.py:218-260](), [src/ouroboros/mcp/tools/evaluation_handlers.py:6-7]()

---

## Persona Implementations

### Code Entity Mapping

```mermaid
graph TB
    subgraph "Core Resilience"
        LateralThinker["LateralThinker (src/ouroboros/resilience/lateral.py)"]
        StagnationDetector["StagnationDetector (src/ouroboros/resilience/stagnation.py)"]
        LateralThinkHandler["LateralThinkHandler (src/ouroboros/mcp/tools/evaluation_handlers.py)"]
        RecoveryPlanner["RecoveryPlanner (src/ouroboros/resilience/recovery.py)"]
    end
    
    subgraph "Bridge Plugin Space"
        BridgeTS["ouroboros-bridge.ts (src/ouroboros/opencode/plugin/ouroboros-bridge.ts)"]
        SubagentParser["parse() / build()"]
    end
    
    subgraph "Agent Logic"
        ThinkingPersona["ThinkingPersona Enum"]
        PersonaStrategy["PersonaStrategy Data Class"]
    end
    
    LateralThinkHandler -->|"calls"| LateralThinker
    LateralThinker -->|"uses"| PersonaStrategy
    LateralThinker -->|"maps"| ThinkingPersona
    
    LateralThinkHandler -->|"if plugin mode"| BridgeTS
    BridgeTS -->|"dispatches"| SubagentParser
    
    StagnationDetector -.->|"provides pattern to"| RecoveryPlanner
    RecoveryPlanner -.->|"selects persona for"| LateralThinker
```

**Diagram: Persona Implementation Architecture**

The implementation is split between the high-level `LateralThinker` [src/ouroboros/resilience/lateral.py:32-114]() which manages the cognitive strategies and the `LateralThinkHandler` [src/ouroboros/mcp/tools/evaluation_handlers.py:218-260]() which handles the execution backend.

**Sources:** [src/ouroboros/resilience/lateral.py:32-114](), [src/ouroboros/resilience/stagnation.py:153-196](), [src/ouroboros/mcp/tools/evaluation_handlers.py:218-260](), [src/ouroboros/opencode/plugin/ouroboros-bridge.ts:1-200]()

---

## Persona Deep Dive

### 1. Contrarian
**Purpose:** Challenge core assumptions when repeated failures suggest the wrong problem is being solved.
**Affinity Patterns:** `SPINNING`, `OSCILLATION`, `NO_DRIFT`, `DIMINISHING_RETURNS`.
**Sources:** [src/ouroboros/resilience/lateral.py:61-68](), [src/ouroboros/resilience/lateral.py:107-112]()

### 2. Hacker
**Purpose:** Overcome analysis paralysis by prioritizing working code over perfect design.
**Affinity Patterns:** `SPINNING`.
**Sources:** [src/ouroboros/resilience/lateral.py:64](), [src/ouroboros/resilience/lateral.py:94]()

### 3. Simplifier
**Purpose:** Cut complexity when too many options or features overwhelm the execution path.
**Affinity Patterns:** `DIMINISHING_RETURNS`, `OSCILLATION`.
**Sources:** [src/ouroboros/resilience/lateral.py:66](), [src/ouroboros/resilience/lateral.py:99-102]()

### 4. Researcher
**Purpose:** Stop coding and gather missing information when the problem is unclear.
**Affinity Patterns:** `NO_DRIFT`, `DIMINISHING_RETURNS`.
**Sources:** [src/ouroboros/resilience/lateral.py:65](), [src/ouroboros/resilience/lateral.py:95-98]()

### 5. Architect
**Purpose:** Identify structural causes and propose foundational redesigns.
**Affinity Patterns:** `OSCILLATION`, `NO_DRIFT`.
**Sources:** [src/ouroboros/resilience/lateral.py:67](), [src/ouroboros/resilience/lateral.py:103-106]()

---

## Stagnation Detection Integration

The `StagnationDetector` [src/ouroboros/resilience/stagnation.py:1-15]() identifies when to suggest `ooo unstuck` by analyzing `ExecutionHistory`. This is particularly visible in `ooo ralph` mode, where "the boulder never stops" and failures are used as data for subsequent attempts [skills/ralph/SKILL.md:151-154]().

| Pattern | Detection Criteria | Typical Persona Affinity |
|---------|-------------------|--------------------------|
| **SPINNING** | Same output/error repeated (Default: 3 times) | Hacker, Contrarian |
| **OSCILLATION** | A→B→A→B alternating pattern (Default: 2 cycles) | Architect, Simplifier |
| **NO_DRIFT** | Drift score delta < 0.01 for 3 iterations | Researcher, Architect |
| **DIMINISHING_RETURNS** | Improvement rate < 0.01 | Simplifier, Researcher |

**Sources:** [skills/ralph/SKILL.md:151-154](), [src/ouroboros/resilience/stagnation.py:58-82](), [src/ouroboros/resilience/stagnation.py:168-172](), [src/ouroboros/resilience/lateral.py:83-114]()

---

## Multi-Persona Fan-out

The `LateralThinkHandler` supports a multi-persona fan-out path [tests/unit/mcp/tools/test_lateral_think_handler.py:23-49](). When `opencode_mode="plugin"` is active, it emits a `_subagents` envelope for the bridge plugin [src/ouroboros/opencode/plugin/ouroboros-bridge.ts:193-200]() to consume. This allows the system to generate multiple reframing strategies in parallel.

**Key Implementation Details:**
- **Plugin Mode:** Emits JSON containing `_subagents` key [tests/unit/mcp/tools/test_lateral_think_handler.py:41-47]().
- **Subprocess/Fallback Mode:** Concatenates persona prompts inline with delimiters (`\n\n---\n\n`) [tests/unit/mcp/tools/test_lateral_think_handler.py:73-77]().
- **Recovery Integration:** On non-plugin job termination, Ralph may suggest `ooo unstuck` if progress has stalled [skills/ralph/SKILL.md:133-135]().

**Sources:** [skills/ralph/SKILL.md:133-135](), [src/ouroboros/mcp/tools/evaluation_handlers.py:218-260](), [tests/unit/mcp/tools/test_lateral_think_handler.py:1-11](), [src/ouroboros/opencode/plugin/ouroboros-bridge.ts:193-200]()

---

## Related Components

- **[4.1.5 ooo evolve]()** - Integrates `StagnationDetector` to trigger recovery loops.
- **[4.1.7 ooo ralph]()** - Uses lateral thinking when session wall-clocks are exhausted or progress stalls [skills/ralph/SKILL.md:133-135]().
- **[5.2.6 Evaluation Pipeline]()** - Provides the drift metrics [src/ouroboros/mcp/tools/evaluation_handlers.py:70-123]() that feed into stagnation detection.

**Sources:** [skills/ralph/SKILL.md:133-135](), [src/ouroboros/mcp/tools/evaluation_handlers.py:70-123](), [src/ouroboros/resilience/stagnation.py:1-15]()

---

