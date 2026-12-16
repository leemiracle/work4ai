<!-- source: DeepWiki mcp.deepwiki.com · repo Skyvern-AI/skyvern · page 6 Script Generation System · fetched 2026-11-19 -->

# Script Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern-frontend/src/routes/workflows/hooks/useScriptVersionCompareQuery.ts](skyvern-frontend/src/routes/workflows/hooks/useScriptVersionCompareQuery.ts)
- [skyvern-frontend/src/routes/workflows/types/scriptTypes.ts](skyvern-frontend/src/routes/workflows/types/scriptTypes.ts)
- [skyvern/__init__.py](skyvern/__init__.py)
- [skyvern/core/script_generations/generate_script.py](skyvern/core/script_generations/generate_script.py)
- [skyvern/core/script_generations/script_skyvern_page.py](skyvern/core/script_generations/script_skyvern_page.py)
- [skyvern/core/script_generations/skyvern_page.py](skyvern/core/script_generations/skyvern_page.py)
- [skyvern/core/script_generations/transform_workflow_run.py](skyvern/core/script_generations/transform_workflow_run.py)
- [skyvern/forge/sdk/core/skyvern_context.py](skyvern/forge/sdk/core/skyvern_context.py)
- [skyvern/forge/sdk/db/CLAUDE.md](skyvern/forge/sdk/db/CLAUDE.md)
- [skyvern/forge/sdk/db/agent_db.py](skyvern/forge/sdk/db/agent_db.py)
- [skyvern/forge/sdk/db/repositories/scripts.py](skyvern/forge/sdk/db/repositories/scripts.py)
- [skyvern/forge/sdk/routes/scripts.py](skyvern/forge/sdk/routes/scripts.py)
- [skyvern/library/__init__.py](skyvern/library/__init__.py)
- [skyvern/schemas/scripts.py](skyvern/schemas/scripts.py)
- [skyvern/services/script_service.py](skyvern/services/script_service.py)
- [skyvern/services/workflow_script_service.py](skyvern/services/workflow_script_service.py)
- [tests/unit/test_browser_effect_sink_enumeration.py](tests/unit/test_browser_effect_sink_enumeration.py)
- [tests/unit/test_fix_static_actions_in_for_loops.py](tests/unit/test_fix_static_actions_in_for_loops.py)
- [tests/unit/test_get_scripts_query.py](tests/unit/test_get_scripts_query.py)
- [tests/unit/test_partition_cached_blocks_batching.py](tests/unit/test_partition_cached_blocks_batching.py)
- [tests/unit/test_script_skyvern_page.py](tests/unit/test_script_skyvern_page.py)
- [tests/unit/workflow/test_cache_invalidation_on_param_change.py](tests/unit/workflow/test_cache_invalidation_on_param_change.py)

</details>



The Script Generation System transforms successful workflow runs into cacheable Python scripts that can be executed significantly faster than AI-driven workflows on subsequent runs. This system bridges the gap between natural language workflow definitions and deterministic code execution, while maintaining the flexibility to fall back to AI-powered execution when scripts encounter unexpected page changes.

For information about workflow execution and block types, see [Block Type System](#5.2). For details on the ForgeAgent and step execution, see [ForgeAgent and Step Execution](#3.1).

---

## Purpose and Scope

The Script Generation System serves three primary functions:

1.  **Code Generation**: Converts completed workflow runs into executable Python scripts using AST-based code generation via `libcst` [skyvern/core/script_generations/generate_script.py:18-21]().
2.  **Script Execution**: Provides a runtime environment for executing generated scripts with parameter substitution and browser automation via `ScriptSkyvernPage` [skyvern/core/script_generations/script_skyvern_page.py:81-87]().
3.  **Intelligent Fallback**: Automatically switches to AI-powered execution when scripts fail due to page changes or unexpected conditions, managed by `_fallback_to_ai_run` [skyvern/services/script_service.py:759-768]().

This system enables workflows to run 5-10x faster after the first successful execution while maintaining robustness through AI fallback.

**Sources:** [skyvern/core/script_generations/generate_script.py:1-30](), [skyvern/services/script_service.py:1-70]()

---

## Architecture Overview

### High-Level Flow

```mermaid
graph TB
    WorkflowRun["WorkflowService.execute_workflow<br/>AI-Driven Execution"]
    Transform["transform_workflow_run_to_code_gen_input()<br/>CodeGenInput dataclass"]
    Generate["generate_workflow_script_python_code()<br/>libcst Module"]
    Store["build_file_tree()<br/>ScriptFile + Artifact"]
    
    Execute["execute_script()<br/>script_service.py"]
    LoadModule["importlib.util.spec_from_file_location<br/>Dynamic import"]
    SkyvernPage["ScriptSkyvernPage<br/>_decorate_call()"]
    Cache["@skyvern.cached<br/>script_run_context_manager"]
    Fallback["_fallback_to_ai_run()<br/>ForgeAgent.execute_step"]
    
    WorkflowRun -->|"On Success"| Transform
    Transform --> Generate
    Generate --> Store
    
    Store -->|"Next Run"| Execute
    Execute --> LoadModule
    LoadModule --> Cache
    Cache --> SkyvernPage
    SkyvernPage -->|"Exception"| Fallback
    Fallback --> WorkflowRun
```

**Diagram: Script Generation and Execution Flow**

**Sources:** [skyvern/services/script_service.py:313-371](), [skyvern/core/script_generations/transform_workflow_run.py:20-25](), [skyvern/core/script_generations/generate_script.py:1145-1155]()

The system operates in two phases:

**Generation Phase** (after first successful run):
1.  Workflow completes successfully with AI-powered execution.
2.  `transform_workflow_run_to_code_gen_input()` collects block definitions and executed actions [skyvern/core/script_generations/transform_workflow_run.py:20-25]().
3.  `generate_workflow_script_python_code()` uses `libcst` to build a Python AST from actions [skyvern/core/script_generations/generate_script.py:1145-1155]().
4.  Generated script files are stored in the database and S3 via `build_file_tree()` [skyvern/services/script_service.py:129-138]().

**Execution Phase** (subsequent runs):
1.  `execute_script()` loads the script from storage [skyvern/services/script_service.py:313-325]().
2.  The script runs using the `SkyvernPage` API with cached selectors and actions [skyvern/core/script_generations/skyvern_page.py:84-90]().
3.  If the script encounters errors, `_fallback_to_ai_run()` switches to AI execution [skyvern/services/script_service.py:759-768]().
4.  AI execution updates the cache for future runs.

For details on the transformation and AST generation, see [Code Generation Pipeline](#6.1).

**Sources:** [skyvern/services/script_service.py:313-371](), [skyvern/core/script_generations/transform_workflow_run.py:1-25](), [skyvern/core/script_generations/generate_script.py:1-50]()

---

## SkyvernPage API and Script Execution

The `SkyvernPage` class [skyvern/core/script_generations/skyvern_page.py:84-90]() is an AI-enhanced wrapper around Playwright's `Page` class. It provides deterministic execution of browser commands while allowing for AI fallback.

### Core Runtime Entities

| Entity | File | Role |
| :--- | :--- | :--- |
| `SkyvernPage` | [skyvern/core/script_generations/skyvern_page.py:84]() | Base adapter for browser commands and AI fallbacks. |
| `ScriptSkyvernPage` | [skyvern/core/script_generations/script_skyvern_page.py:81]() | Specialized adapter that records `ActionCall` objects for tracing. |
| `RunContext` | [skyvern/core/script_generations/skyvern_page.py:23]() | Holds runtime parameters and the active `SkyvernPage` instance. |
| `script_run_context_manager` | [skyvern/core/script_generations/script_skyvern_page.py:29]() | Singleton managing the lifecycle of `RunContext` during a script run. |

Scripts are executed by dynamically importing the `main.py` file generated during the generation phase. The `run_script` function [skyvern/services/script_service.py:1022-1030]() handles the `importlib` logic to load the module and call the `main` entry point.

For details on the API methods and execution lifecycle, see [SkyvernPage API and Script Execution](#6.2).

**Sources:** [skyvern/core/script_generations/skyvern_page.py:84-110](), [skyvern/core/script_generations/script_skyvern_page.py:81-87](), [skyvern/services/script_service.py:1022-1104]()

---

## Caching and Self-Healing

The system uses a sophisticated caching and self-healing mechanism to maintain script reliability over time.

### Caching Logic
Generated scripts use the `@skyvern.cached` decorator [skyvern/core/script_generations/workflow_wrappers.py:31]() to wrap individual workflow blocks. This allows the system to:
*   Identify which block is currently executing via `cache_key` [skyvern/core/script_generations/workflow_wrappers.py:31]().
*   Skip blocks that have already been successfully executed in a given run context.
*   Associate specific page states and actions with a stable identifier.

### Self-Healing and AI Fallback
When a script action fails (e.g., a CSS selector is no longer valid), the system triggers a fallback to the AI agent. 

```mermaid
graph TD
    Script["Script Execution<br/>main.py"]
    Action["SkyvernPage.click(selector)"]
    Failure["ScriptTerminationException<br/>or ElementNotFound"]
    Fallback["_fallback_to_ai_run()<br/>script_service.py"]
    Agent["ForgeAgent.execute_step()<br/>AI Logic"]
    Review["ScriptReviewer<br/>workflow_script_service.py"]
    Update["New Script Version<br/>with fixed selector"]

    Script --> Action
    Action -->|Error| Failure
    Failure --> Fallback
    Fallback --> Agent
    Agent -->|Success| Review
    Review --> Update
```

**Diagram: Self-Healing via AI Fallback and Script Review**

If the AI successfully completes the block where the script failed, the `ScriptReviewer` [skyvern/forge/sdk/routes/scripts.py:44]() can analyze the successful AI run to regenerate the script with updated selectors, effectively "healing" the script for future runs.

For details on the caching keys and failure recovery, see [Caching and Self-Healing](#6.3).

**Sources:** [skyvern/services/script_service.py:759-780](), [skyvern/services/workflow_script_service.py:175-188](), [skyvern/core/script_generations/workflow_wrappers.py:31-33]()

---

