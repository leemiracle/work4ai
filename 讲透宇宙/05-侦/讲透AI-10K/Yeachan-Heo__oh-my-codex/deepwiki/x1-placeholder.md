<!-- source: DeepWiki mcp.deepwiki.com · repo Yeachan-Heo/oh-my-codex · extra page placeholder · fetched 2026-11-19 -->

# placeholder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hooks/__tests__/notify-hook-session-scope.test.ts](src/hooks/__tests__/notify-hook-session-scope.test.ts)
- [src/hooks/__tests__/session.test.ts](src/hooks/__tests__/session.test.ts)
- [src/hooks/__tests__/sunset-routing-contract.test.ts](src/hooks/__tests__/sunset-routing-contract.test.ts)
- [src/hooks/session.ts](src/hooks/session.ts)
- [src/hooks/sunset-stub.ts](src/hooks/sunset-stub.ts)
- [src/scripts/notify-hook.ts](src/scripts/notify-hook.ts)
- [src/scripts/notify-hook/state-io.ts](src/scripts/notify-hook/state-io.ts)

</details>



## Overview and Scope

Section 7.0.1 serves as the designated architectural placeholder within the `oh-my-codex` hook system (`src/hooks/`) [src/hooks/sunset-stub.ts:1-6](). While structurally positioned as an unallocated or reserved leaf slot in the hook pipeline, this space governs stub patterns, deprecated hook routing, and fail-safe handlers that intercept unassigned or retired workflow tokens [src/hooks/sunset-stub.ts:1-127](). 

This page details how the codebase manages placeholder slots, legacy fallback routes, and sunset registries to ensure that unmapped or retired hook entry points cleanly degrade without corrupting active agent state or runtime execution logs [src/hooks/__tests__/sunset-routing-contract.test.ts:80-140]().

Sources: `src/hooks/sunset-stub.ts`, `src/hooks/__tests__/sunset-routing-contract.test.ts`

---

## Stub and Placeholder Routing Architecture

When legacy or unassigned tokens enter the hook dispatch pipeline, they are intercepted by uniform stub resolvers rather than executing uninitialized logic [src/hooks/sunset-stub.ts:1-6](). The primary implementation resides in `src/hooks/sunset-stub.ts`, which maintains the `REMOVED_SKILLS` mapping dictionary [src/hooks/sunset-stub.ts:15-123]().

```mermaid
graph TD
    sub-natural["Natural Language Space"]
    user_input["User Input Token e.g. $ralph, $ultrawork"]:::input
    
    sub-code["Code Entity Space"]
    detector["detectPrimaryKeyword() src/hooks/keyword-detector.ts"]:::code
    stub_resolver["getRemovedSkillInfo() src/hooks/sunset-stub.ts"]:::code
    refusal_recorder["recordSkillActivation() src/hooks/keyword-detector.ts"]:::code
    
    user_input --> detector
    detector -.->|Unrecognized/Retired Token| stub_resolver
    stub_resolver --> refusal_recorder
    
    classDef input fill:none,stroke:#000,stroke-width:1px;
    classDef code fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for stub and placeholder interception.*

Sources: `src/hooks/sunset-stub.ts`, `src/hooks/__tests__/sunset-routing-contract.test.ts`

---

## Key Data Structures and Fallback Flow

The placeholder and sunset mechanisms rely on structured refusal metadata rather than throwing unhandled exceptions. The system guarantees that invocation of retired features records a diagnostic refusal [src/hooks/__tests__/sunset-routing-contract.test.ts:80-140]().

```mermaid
graph TD
    input_eval["Evaluate Trigger Token"]:::code
    is_sunset{"Exists in REMOVED_SKILLS?"}:::code
    emit_diagnostic["Emit Actionable Diagnostic Message"]:::code
    persist_refusal["Record Refusal in skill-active-state.json"]:::code
    bypass_state["Bypass Mode State Projections"]:::code
    
    input_eval --> is_sunset
    is_sunset -->|Yes| emit_diagnostic
    emit_diagnostic --> persist_refusal
    persist_refusal --> bypass_state
    
    classDef code fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Execution flow for placeholder and sunset stub evaluation.*

### Key Interfaces and Functions

- `RemovedSkillInfo`: Interface defining the replacement skill mapping and human-readable diagnostic message [src/hooks/sunset-stub.ts:8-13]().
- `REMOVED_SKILLS`: A frozen record mapping deprecated skill identifiers (such as `ralph`, `ultrawork`, and `deepsearch`) to their modern equivalents or null replacements [src/hooks/sunset-stub.ts:15-123]().
- `getRemovedSkillInfo(token: string)`: Function returning the structured replacement metadata for any given trigger string [src/hooks/sunset-stub.ts:125-127]().

Sources: `src/hooks/sunset-stub.ts`, `src/hooks/__tests__/sunset-routing-contract.test.ts`

---

