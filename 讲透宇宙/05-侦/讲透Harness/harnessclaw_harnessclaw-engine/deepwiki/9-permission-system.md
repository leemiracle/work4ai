<!-- source: DeepWiki mcp.deepwiki.com · repo harnessclaw/harnessclaw-engine · page 9 Permission System · fetched 2026-11-13 -->

# Permission System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [internal/engine/l1.go](internal/engine/l1.go)
- [internal/engine/queryloop.go](internal/engine/queryloop.go)
- [internal/tool/specialists/specialists.go](internal/tool/specialists/specialists.go)

</details>



The Permission System in `harnessclaw-engine` provides a robust, multi-stage pipeline for gating tool execution. It ensures that LLM-generated tool calls are evaluated against user-defined rules, session modes, and tool-specific constraints before any side effects occur.

The system is built around a modular **6-step pipeline** that replaces monolithic logic with testable, discrete steps. This architecture allows the engine to handle diverse scenarios, from "Ask-Every-Time" manual confirmation to "Bypass" modes for trusted autonomous operations.

## Permission Pipeline

The core of the system is the `PipelineChecker`, which executes a sequence of `PipelineStep` implementations [internal/permission/outer.go:10-14](). Each step evaluates a `PermissionRequest` and returns a `Result` (Allow, Deny, or Ask) or `nil` to pass the decision to the next step [internal/permission/steps.go:8-12]().

### Pipeline Execution Flow
The sequence of steps is strictly ordered to prioritize security (hard denies) and tool-specific logic before falling back to general modes.

| Step | Component | Description |
| :--- | :--- | :--- |
| 1 | `DenyRuleStep` | Checks for explicit "deny" rules. If a rule matches, the tool is blocked immediately [internal/permission/steps.go:33-50](). |
| 2 | `ToolCheckPermStep` | Invokes `CheckPermission` on tools that implement the `permPreChecker` interface, allowing domain-specific logic [internal/permission/steps.go:52-91](). |
| 3 | `BypassModeStep` | If the session is in `ModeBypass`, all subsequent checks are skipped and the tool is allowed [internal/permission/steps.go:93-102](). |
| 4 | `AlwaysAllowRuleStep`| Checks for explicit "allow" rules defined by the user or system [internal/permission/steps.go:104-116](). |
| 5 | `ReadOnlyAutoAllowStep`| Automatically allows tools marked as `isReadOnly` in most operational modes [internal/permission/steps.go:118-126](). |
| 6 | `ModeDefaultStep` | The final fallback that applies logic based on the active `Mode` (e.g., `ModePlan`, `ModeAcceptEdits`) [internal/permission/steps.go:128-162](). |

For a deep dive into each step and the reason codes returned, see **[Permission Pipeline Steps](#9.1)**.

Sources: [internal/permission/steps.go:33-162](), [internal/permission/outer.go:10-14](), [README.md:41-41]().

## Permission Modes and Behaviors

The system behavior is governed by the `Mode` assigned to the session or agent.

*   **ModePlan**: Optimistic read-only execution; write operations default to `Ask` [internal/permission/steps.go:133-138]().
*   **ModeAcceptEdits**: Specialized for coding; allows reads and file-editing tools (like `file_edit` or `file_write`) while asking for other write operations [internal/permission/steps.go:139-144]().
*   **ModeBypass**: Complete trust; no rules are checked and all calls are allowed [internal/permission/steps.go:98-100]().
*   **ModeDontAsk**: Autonomous mode; any decision that would result in `Ask` is converted to `Deny` by the `OuterChecker` to prevent blocking in headless environments [internal/permission/outer.go:100-108]().

### Entity Mapping: Pipeline to Code

The following diagram maps the logical permission concepts to the specific Go types and interfaces used in the implementation.

**Permission Logic to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Permission Request"]
        B["Hard Block"]
        C["Tool Logic"]
        D["Global Bypass"]
        E["Manual Approval"]
    end

    subgraph "Code Entity Space (internal/permission)"
        A1["PermissionRequest struct"]
        B1["DenyRuleStep struct"]
        C1["permPreChecker interface"]
        D1["ModeBypass constant"]
        E1["DecisionAsk constant"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
```
Sources: [internal/permission/steps.go:15-26](), [internal/permission/steps.go:33-35](), [internal/permission/steps.go:62-64](), [internal/permission/outer.go:31-31]().

## Inherited Permissions

When an L1 agent (like Emma) spawns a sub-agent (L2 or L3), the sub-agent does not necessarily have a blank slate. The system uses an `InheritedChecker` to pass down permissions from the parent session. 

L1 Emma is restricted to a small set of tools (`Specialists`, `WebSearch`, etc.) via `MainAgentAllowedTools` [internal/engine/l1.go:82-87](). However, when she spawns a specialist, the engine manages session-level tool allow lists to prevent redundant prompts [internal/engine/queryloop.go:122-123]().

*   **Session Scoping**: Permissions can be restricted to specific session IDs or tool subsets via `PermissionScopeSession`.
*   **Command Granularity**: For shell tools, the system can extract the specific command identity to apply rules to `npm install` differently than `rm -rf`.

For details on how permissions flow through the agent hierarchy, see **[Inherited Permissions and Session Scopes](#9.2)**.

Sources: [internal/engine/l1.go:82-87](), [internal/engine/queryloop.go:122-123]().

## Tool Execution Gating

The `QueryEngine` integrates the `OuterChecker` into the query loop. Before a `ToolCall` is dispatched to the `ToolPool` for execution, the engine calls `Check()` [internal/permission/outer.go:89-92](). If the result is `DecisionAsk`, the engine pauses execution and sends a `permission.request` event over the WebSocket channel [README_zh.md:169-170]().

**Tool Execution Gate Sequence**
```mermaid
sequenceDiagram
    participant E as "QueryEngine (internal/engine/queryloop.go)"
    participant OC as "OuterChecker (internal/permission/outer.go)"
    participant PC as "PipelineChecker (internal/permission/steps.go)"
    participant T as "ToolInstance (internal/tool/tool.go)"

    E->>OC: "Check(toolName, input, isReadOnly)"
    OC->>PC: "CheckWithTool(req)"
    loop "Pipeline Steps"
        PC->>PC: "Execute Step (1-6)"
        alt "ToolCheckPermStep"
            PC->>T: "CheckPermission(input)"
            T-->>PC: "PermissionPreResult"
        end
    end
    PC-->>OC: "Result (Allow/Deny/Ask)"
    OC->>OC: "postProcess (e.g., ModeDontAsk conversion)"
    OC-->>E: "Final Decision"
```
Sources: [internal/permission/outer.go:39-50](), [internal/permission/outer.go:89-92](), [internal/permission/steps.go:56-70](), [internal/engine/queryloop.go:116-118]().

## Related Pages
*   **[Permission Pipeline Steps](#9.1)** — Detailed breakdown of every step and logic branch.
*   **[Inherited Permissions and Session Scopes](#9.2)** — How sub-agents and shell commands are restricted.
*   **[Tool System](#4)** — Overview of the tools being gated by this system.

---

