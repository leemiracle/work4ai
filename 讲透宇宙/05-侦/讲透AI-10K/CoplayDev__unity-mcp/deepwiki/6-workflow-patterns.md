<!-- source: DeepWiki mcp.deepwiki.com · repo CoplayDev/unity-mcp · page 6 Workflow Patterns · fetched 2026-11-19 -->

# Workflow Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/unity-mcp-skill/SKILL.md](.claude/skills/unity-mcp-skill/SKILL.md)
- [.claude/skills/unity-mcp-skill/references/tools-reference.md](.claude/skills/unity-mcp-skill/references/tools-reference.md)
- [.claude/skills/unity-mcp-skill/references/workflows.md](.claude/skills/unity-mcp-skill/references/workflows.md)
- [unity-mcp-skill/SKILL.md](unity-mcp-skill/SKILL.md)
- [unity-mcp-skill/references/tools-reference.md](unity-mcp-skill/references/tools-reference.md)
- [unity-mcp-skill/references/workflows.md](unity-mcp-skill/references/workflows.md)

</details>



## Purpose and Scope

This page describes the fundamental workflow patterns used when automating Unity Editor operations via MCP tools. A workflow pattern is a repeatable sequence of tool calls and resource reads that accomplishes a specific task while ensuring safety, correctness, and efficiency.

Understanding these patterns is essential for:
- Preventing compilation errors and state corruption.
- Achieving optimal performance (10-100x speedups).
- Handling errors gracefully.
- Building reliable automation scripts.

**Specific workflow examples:** For detailed step-by-step procedures covering script development, scene creation, UI Toolkit, and AI asset generation, see the child pages:
- [Resource-First Pattern](#6.1) — Reading state before operations.
- [Script Development Workflow](#6.2) — Creating and validating C# scripts.
- [Scene Creation Workflow](#6.3) — Multi-phase scene generation.
- [UI Toolkit Workflow](#6.4) — UXML/USS-based UI creation.
- [AI Asset Generation Workflow](#6.5) — End-to-end asset generation using `asset_gen` tools.

**Tool reference:** For individual tool parameters and schemas, see [Tools and Resources Reference](#5).

---

## Core Workflow Principles

All MCP for Unity workflows follow four fundamental principles:

### 1. Resource-First Pattern

**Always read relevant resources before executing tools.** Resources provide read-only snapshots of Unity's state and are essential for validating preconditions.

**System Bridge: Natural Language to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt[""Check if the project is ready""]
        UserPrompt2[""What render pipeline is this?""]
    end

    subgraph "Code Entity Space"
        StateResource["mcpforunity://editor/state"]
        InfoResource["mcpforunity://project/info"]
        
        StateResource -.-> EditorState["EditorState.cs"]
        InfoResource -.-> ProjectInfo["ProjectInfo.cs"]
        
        ReadyFlag["ready_for_tools"]
        RPField["renderPipeline"]
    end

    UserPrompt --> StateResource
    UserPrompt2 --> InfoResource
    StateResource --> ReadyFlag
    InfoResource --> RPField
```
Sources: [unity-mcp-skill/SKILL.md:18-28](), [unity-mcp-skill/references/workflows.md:23-55](), [unity-mcp-skill/references/tools-reference.md:28-48]()

**Key resources to check:**
- `mcpforunity://editor/state` — Editor readiness, compilation status, and blocking reasons [unity-mcp-skill/SKILL.md:132-140]().
- `mcpforunity://project/info` — Installed packages (uGUI, UI Toolkit, Input System), render pipeline, and Unity version [unity-mcp-skill/references/tools-reference.md:28-48]().
- `mcpforunity://instances` — List of available Unity Editor instances for routing [unity-mcp-skill/references/workflows.md:38-40]().

---

### 2. Compilation Safety Pattern

Unity requires script compilation before new C# types are usable. Tools like `create_script` and `script_apply_edits` trigger compilation automatically, but the assistant must poll for completion before attempting to attach components.

```mermaid
graph TD
    CreateScript["create_script or script_apply_edits"] --> PollState["Read mcpforunity://editor/state"]
    PollState --> CheckCompiling{"is_compiling == false?"}
    CheckCompiling -->|No| Wait["Wait and Poll again"]
    Wait --> PollState
    CheckCompiling -->|Yes| ReadConsole["read_console(types=['error'])"]
    ReadConsole --> CheckErrors{"Errors present?"}
    CheckErrors -->|Yes| FixErrors["Fix compilation errors"]
    CheckErrors -->|No| AttachComponent["Safe to attach components"]
```
Sources: [unity-mcp-skill/SKILL.md:32-47](), [unity-mcp-skill/references/workflows.md:209-225]()

**Critical:** Calling `refresh_unity` after script tools is redundant as they already trigger imports [unity-mcp-skill/SKILL.md:46-47](). Always check `read_console` to ensure the new code is valid before attempting to use it [unity-mcp-skill/SKILL.md:42-43]().

---

### 3. Batch Execution Pattern

Individual tool calls have overhead due to round-trips. **Use `batch_execute` for multiple operations** to achieve significant performance gains [unity-mcp-skill/SKILL.md:48-52]().

**System Bridge: Execution Flow**
```mermaid
graph LR
    subgraph "Client Space"
        BatchCall["batch_execute(commands=[...])"]
    end

    subgraph "Server Space (Python)"
        FastMCP["FastMCP Server"]
        Registry["PluginHub / Registry"]
    end

    subgraph "Unity Editor Space (C#)"
        Dispatcher["TransportCommandDispatcher.cs"]
        Handler["HandleCommand() in Tool Classes"]
    end

    BatchCall --> FastMCP
    FastMCP --> Registry
    Registry --> Dispatcher
    Dispatcher --> Handler
```
Sources: [unity-mcp-skill/SKILL.md:48-71](), [unity-mcp-skill/references/tools-reference.md:60-77]()

**Batch execution characteristics:**
- **Max size:** 25 commands by default (configurable up to 100) [unity-mcp-skill/SKILL.md:62]().
- **Fail-fast mode:** If `fail_fast=True`, execution stops on the first error [unity-mcp-skill/references/tools-reference.md:71]().
- **Parallel hint:** Advisory only; Unity's main thread usually processes sequentially [unity-mcp-skill/references/tools-reference.md:70]().

---

### 4. Error Recovery Pattern

Unity operations can fail due to compilation state or invalid parameters. **Always verify results and handle errors gracefully.**

| Error Pattern | Cause | Recovery |
|--------------|-------|----------|
| `ready_for_tools: false` | Editor is busy/compiling | Wait for `recommended_retry_after_ms` [unity-mcp-skill/references/workflows.md:32-34]() |
| Compilation Error | Syntax or API mismatch | `read_console` with `include_stacktrace=True` [unity-mcp-skill/SKILL.md:43]() |
| "Multiple instances" | More than one Editor open | Call `set_active_instance` [unity-mcp-skill/references/tools-reference.md:78-86]() |
| Visual mismatch | Scene state different than expected | Use `manage_camera(action="screenshot", include_image=True)` [unity-mcp-skill/SKILL.md:79-80]() |

Sources: [unity-mcp-skill/SKILL.md:132-140](), [unity-mcp-skill/references/workflows.md:24-55]()

---

## Common Workflow Structures

### Multi-Phase Scene Generation
Complex scene generation should be broken into stages with intermediate validation:
1. **Setup:** Create fresh scene with `manage_scene(action="create")` to avoid conflicts with default objects [unity-mcp-skill/references/workflows.md:64-68]().
2. **Environment:** Batch create camera, lights, and static geometry.
3. **Validation:** Use `manage_camera(action="screenshot", include_image=True)` to verify the base layout [unity-mcp-skill/SKILL.md:79-80]().
4. **Logic:** Create scripts, poll `editor_state` until `is_compiling == false`, and check console for errors [unity-mcp-skill/SKILL.md:32-47]().
5. **Wiring:** Use `manage_components(action="set_property")` to wire object references between GameObjects [unity-mcp-skill/references/workflows.md:77-80]().

### Multi-Instance Routing
When multiple Unity projects are open, use `set_active_instance` to target specific editors:
- Discover IDs (e.g., `ProjectName@abc123`) via `mcpforunity://instances` [unity-mcp-skill/references/workflows.md:38-40]().
- Set the session default using `set_active_instance(instance="ProjectName@abc123")` [unity-mcp-skill/references/tools-reference.md:78-86]().

### AI Asset Generation Workflow
Generative workflows for assets use a specific async polling pattern:
1. **Key Setup:** Ensure API keys are in `SecureKeyStore` [unity-mcp-skill/references/tools-reference.md:5.16]().
2. **Trigger:** Start generation with `generate_model`, `generate_image`, or `generate_audio`.
3. **Polling:** Use `get_asset_gen_job` to check status until complete.
4. **Import:** Use `import_model` (Sketchfab) or `import_model_file` (local) to bring the asset into the Unity Project.

---

## Summary of Child Pages

- [Resource-First Pattern](#6.1) — Explains using `mcpforunity://editor/state` and `project/info` to validate capabilities and readiness before executing tools.
- [Script Development Workflow](#6.2) — Details the safe flow for script creation, compilation polling, and component attachment using `create_script` and `validate_script`.
- [Scene Creation Workflow](#6.3) — Demonstrates phased generation using `batch_execute` to optimize performance and `manage_scene` for setup.
- [UI Toolkit Workflow](#6.4) — Covers UXML/USS creation, stylesheet linking, and `UIDocument` setup using the `manage_ui` toolset.
- [AI Asset Generation Workflow](#6.5) — Details end-to-end generative AI asset creation, including provider configuration and async job management.

Sources: [unity-mcp-skill/SKILL.md:1-174](), [unity-mcp-skill/references/workflows.md:1-230](), [unity-mcp-skill/references/tools-reference.md:1-100]()

---

