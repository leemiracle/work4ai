<!-- source: DeepWiki mcp.deepwiki.com · repo Q00/ouroboros · extra page ooo ralph · fetched 2026-11-16 -->

# ooo ralph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/evolution-loop.md](docs/guides/evolution-loop.md)
- [docs/guides/tui-usage.md](docs/guides/tui-usage.md)
- [docs/runtime-guides/opencode.md](docs/runtime-guides/opencode.md)
- [scripts/ralph-rewind.py](scripts/ralph-rewind.py)
- [scripts/ralph.py](scripts/ralph.py)
- [scripts/ralph.sh](scripts/ralph.sh)
- [skills/evaluate/SKILL.md](skills/evaluate/SKILL.md)
- [skills/evolve/SKILL.md](skills/evolve/SKILL.md)
- [skills/interview/SKILL.md](skills/interview/SKILL.md)
- [skills/ralph/SKILL.md](skills/ralph/SKILL.md)
- [skills/run/SKILL.md](skills/run/SKILL.md)
- [skills/seed/SKILL.md](skills/seed/SKILL.md)
- [skills/status/SKILL.md](skills/status/SKILL.md)
- [skills/unstuck/SKILL.md](skills/unstuck/SKILL.md)
- [skills/welcome/SKILL.md](skills/welcome/SKILL.md)
- [src/ouroboros/evolution/convergence.py](src/ouroboros/evolution/convergence.py)
- [src/ouroboros/mcp/tools/ralph_handlers.py](src/ouroboros/mcp/tools/ralph_handlers.py)
- [src/ouroboros/mcp/tools/subagent.py](src/ouroboros/mcp/tools/subagent.py)
- [src/ouroboros/ralph_loop.py](src/ouroboros/ralph_loop.py)
- [tests/unit/mcp/tools/test_ralph_handler.py](tests/unit/mcp/tools/test_ralph_handler.py)
- [tests/unit/mcp/tools/test_subagent.py](tests/unit/mcp/tools/test_subagent.py)
- [tests/unit/scripts/test_ralph_shell_project_dir.py](tests/unit/scripts/test_ralph_shell_project_dir.py)
- [tests/unit/test_convergence.py](tests/unit/test_convergence.py)
- [tests/unit/test_ralph_loop_timeout.py](tests/unit/test_ralph_loop_timeout.py)
- [tests/unit/test_ralph_parser.py](tests/unit/test_ralph_parser.py)
- [tests/unit/test_ralph_shell.py](tests/unit/test_ralph_shell.py)

</details>



This page documents the persistent loop mode for evolutionary workflows in Ouroboros. It focuses on the **`ooo ralph`** command, the **`RalphLoopRunner`** architecture, and the convergence logic that governs autonomous execution across sessions.

---

## Purpose and Scope

`ooo ralph` provides a persistent, self-referential loop that runs until completion across sessions. Unlike `ooo evolve`, which performs a single evolutionary step, Ralph mode automates the repeated cycle of `evolve_step` generations until a terminal condition—such as convergence, QA success, or a hard cap—is reached [skills/ralph/SKILL.md:27-30]().

In Ouroboros, Ralph is the implementation of the "Relentless" principle: "The boulder never stops." [skills/ralph/SKILL.md:11](). The system continues to question and refine its own output until the ontology stabilizes or requirements are fully satisfied [skills/ralph/SKILL.md:151-155]().

**Sources:** [skills/ralph/SKILL.md:11-34](), [skills/ralph/SKILL.md:151-155]()

---

## How It Works

Ralph is owned by the `ouroboros_ralph` MCP tool [src/ouroboros/mcp/tools/ralph_handlers.py:80](). The behavior differs based on the runtime environment:

1.  **Job-Backed Runtimes (CLI/Desktop):** The tool starts a background `RalphLoopRunner` job [src/ouroboros/mcp/tools/ralph_handlers.py:250-265](). The server manages the loop via a `JobManager`, and the client monitors progress via job IDs [src/ouroboros/mcp/tools/ralph_handlers.py:85-86]().
2.  **OpenCode Plugin Mode:** The tool returns a `delegated_to_plugin` envelope [src/ouroboros/mcp/tools/ralph_handlers.py:87-88](). The Ouroboros bridge plugin then dispatches a native OpenCode child Task session to own the loop using a `_subagent` payload [src/ouroboros/mcp/tools/subagent.py:8-18]().

### Ralph Control Flow

The loop executes generations of the evolutionary cycle (Interview → Seed → Execute → Evaluate → Wonder → Reflect).

| Step | Action | Logic |
| :--- | :--- | :--- |
| **1** | **QA Check** | Stop if `skip_qa` is false and QA verdict is "pass" [src/ouroboros/ralph_loop.py:218-223](). |
| **2** | **Convergence** | Stop if ontology similarity meets threshold [src/ouroboros/ralph_loop.py:230-235](). |
| **3** | **Stagnation** | Apply `lateral_think` if no progress is made [scripts/ralph.py:179-195](). |
| **4** | **Iteration** | Call `ouroboros_evolve_step` for the next generation [src/ouroboros/mcp/tools/ralph_handlers.py:207-215](). |

**Sources:** [src/ouroboros/mcp/tools/ralph_handlers.py:78-88](), [src/ouroboros/ralph_loop.py:125-143](), [scripts/ralph.sh:2-12]()

---

## Implementation Detail

### RalphLoopRunner and Configuration

The `RalphLoopRunner` (defined in `src/ouroboros/ralph_loop.py`) is the core engine for persistent execution. It consumes an `EvolveStepLike` handler to perform mutations and executions [src/ouroboros/ralph_loop.py:130-135]().

**Ralph Configuration Parameters (`RalphLoopConfig`):**

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `lineage_id` | Required | Unique identifier for the evolutionary history [src/ouroboros/ralph_loop.py:44](). |
| `max_generations` | 10 | Hard cap on the number of iterations [src/ouroboros/mcp/tools/ralph_handlers.py:133](). |
| `per_iteration_timeout` | 1800s | Wall-clock bound for a single generation [src/ouroboros/mcp/tools/ralph_handlers.py:153](). |
| `oscillation_window` | 3 | Number of trailing iterations whose findings must match to detect cycles [src/ouroboros/mcp/tools/ralph_handlers.py:167](). |

**Sources:** [src/ouroboros/mcp/tools/ralph_handlers.py:91-170](), [src/ouroboros/ralph_loop.py:43-58]()

### Data Flow: Natural Language to Code

When a user triggers Ralph via natural language (e.g., "don't stop until it works"), the system must first pass the **Ambiguity Gate** via `ooo interview` and `ooo seed` before starting the mutation loop [skills/ralph/SKILL.md:78-83](). If raw text is provided instead of a `lineage_id` and validated Seed, the handler returns structured input guidance [skills/ralph/SKILL.md:41-44]().

**Bridge to Code Diagram: Command Dispatch**
Title: Natural Language Trigger to "RalphHandler" Dispatch
```mermaid
graph TD
    User["User Input: 'ooo ralph'"] -- "Natural Language Trigger" --> Skill["skills/ralph/SKILL.md"]
    Skill -- "Tool Search" --> MCP_Discovery["mcp__plugin_ouroboros__ouroboros_ralph"]
    MCP_Discovery -- "Invoke with lineage_id" --> Handler["RalphHandler.handle()"]
    
    subgraph "src/ouroboros/mcp/tools/ralph_handlers.py"
        Handler --> JobGate{"is OpenCode?"}
        JobGate -- "No" --> JobMgr["JobManager.start_job()"]
        JobGate -- "Yes" --> Subagent["build_ralph_subagent()"]
    end
    
    JobMgr --> Runner["RalphLoopRunner.run()"]
    Subagent --> Bridge["OpenCode Subagent Bridge"]
```
**Sources:** [skills/ralph/SKILL.md:50-67](), [src/ouroboros/mcp/tools/ralph_handlers.py:175-200](), [src/ouroboros/mcp/tools/subagent.py:189-195]()

---

## Convergence and Termination

The loop terminates based on logic that evaluates the `OntologyLineage` to determine if the system has reached a stable state.

### Termination Signals

1.  **QA Success:** If `skip_qa` is false and the latest generation returns a "pass" verdict [src/ouroboros/ralph_loop.py:218-223]().
2.  **Convergence:** Similarity between the current and previous generation meets the stability threshold (typically $\ge 0.95$) [src/ouroboros/ralph_loop.py:230-235]().
3.  **Oscillation Detection:** The system detects if findings toggle between known states within the `oscillation_window` [src/ouroboros/mcp/tools/ralph_handlers.py:156-168]().
4.  **Max Generations:** Reaches the `max_generations` limit (default 10) [src/ouroboros/mcp/tools/ralph_handlers.py:133]().

### Lateral Thinking Recovery
If the loop detects stagnation (repeated similarity scores without convergence), it can invoke `ouroboros_lateral_think` with a `contrarian` persona to break the pattern before retrying the evolution step [scripts/ralph.py:179-195]().

**Sources:** [src/ouroboros/mcp/tools/ralph_handlers.py:131-170](), [src/ouroboros/ralph_loop.py:215-245](), [scripts/ralph.py:179-195]()

---

## OpenCode Plugin Delegation

In OpenCode environments, the Ralph loop is delegated to a child Task session to ensure the TUI remains responsive and the loop can persist even if the main session is interrupted [skills/ralph/SKILL.md:31-34]().

**Bridge to Code Diagram: Subagent Delegation**
Title: Ralph Subagent Delegation Flow
```mermaid
graph LR
    subgraph "MCP Entity Space"
        H["RalphHandler"] --> B["build_subagent_payload"]
        B --> P["SubagentPayload"]
        P --> R["build_subagent_result"]
    end
    
    subgraph "OpenCode Runtime"
        R -- "meta._subagent" --> Bridge["Bridge Plugin"]
        Bridge -- "spawn" --> Child["Child Task Session"]
        Child -- "runs" --> Loop["RalphLoopRunner"]
    end
```

The `_ralph_timeout_metadata` function ensures that the bridge enforces a session-wide ceiling based on `max_total_seconds` while the child session self-enforces per-iteration bounds [src/ouroboros/mcp/tools/subagent.py:153-187]().

**Sources:** [src/ouroboros/mcp/tools/subagent.py:8-31](), [src/ouroboros/mcp/tools/subagent.py:153-187](), [src/ouroboros/mcp/tools/ralph_handlers.py:231-247]()

---

## Code Entity Reference

| Entity | Location | Role |
| :--- | :--- | :--- |
| `RalphHandler` | [src/ouroboros/mcp/tools/ralph_handlers.py:59]() | Entry point for the `ouroboros_ralph` MCP tool. |
| `RalphLoopRunner` | [src/ouroboros/ralph_loop.py:125]() | Orchestrates the multi-generation loop. |
| `RalphLoopConfig` | [src/ouroboros/ralph_loop.py:43]() | Configuration schema for the loop (timeouts, windows, caps). |
| `build_ralph_subagent` | [src/ouroboros/mcp/tools/subagent.py:280]() | Wraps Ralph parameters for OpenCode delegation. |
| `ralph.sh` | [scripts/ralph.sh:1]() | Shell wrapper for running Ralph loops in CLI environments. |
| `ralph.py` | [scripts/ralph.py:1]() | Standalone MCP client that executes single Ralph cycles. |

**Sources:** [src/ouroboros/mcp/tools/ralph_handlers.py:59-75](), [src/ouroboros/ralph_loop.py:125-135](), [src/ouroboros/mcp/tools/subagent.py:280-290](), [scripts/ralph.sh:1-18](), [scripts/ralph.py:1-13]()

---

