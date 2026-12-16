<!-- source: DeepWiki mcp.deepwiki.com · repo FrenchYeti/interruptor · extra page Scope Filtering Policies · fetched 2026-11-16 -->

# Scope Filtering Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/DebugUtils.ts](src/common/DebugUtils.ts)
- [src/common/InterruptorAgent.ts](src/common/InterruptorAgent.ts)
- [src/common/Types.ts](src/common/Types.ts)

</details>



This section details the scope filtering architecture within `InterruptorAgent`, covering module, syscall, and numeric range scopes, policy enums (`F`), custom exclusion predicates (`isExcluded`), `Stalker` exclusions, and debugging utilities for inspecting scope configurations.

---

## 1. Scope Data Structures and Configuration

`Interruptor` provides a declarative configuration model for filtering which modules, system calls (interrupts), memory ranges, or custom domains are traced or excluded. The primary structures are defined in `src/common/InterruptorAgent.ts` [src/common/InterruptorAgent.ts:16-78]().

### Scope Filter Types (`ScopeFilter`)
A filter can be a primitive numeric value, a string match, a regular expression, a numeric range structure, or a custom boolean predicate function:
```typescript
export type ScopeFilter = number | string | ((...args: any[])=>boolean) | RegExp | NumericRange;
```
*Cited from [src/common/InterruptorAgent.ts:28-28]().*

### Numeric Ranges (`NumericRange`)
Ranges allow filtering by start and stop boundaries with an optional increment step:
```typescript
export interface NumericRange {
    start: number;
    stop: number;
    inc?: number;
}
```
*Cited from [src/common/InterruptorAgent.ts:22-26]().*

### Scope and ScopeMap Interfaces
The `Scope` interface defines inclusion/exclusion lists, an optional policy override (`_policy`), and an `isExcluded` predicate. `ScopeMap` organizes scopes by domain (`modules`, `syscalls`, `ranges`, or custom string keys):
```typescript
export interface Scope {
    _policy?: F;
    exclude?: ScopeFilter[];
    include?: ScopeFilter[];
    isExcluded?: ((num: number) => boolean);
}

export interface ScopeMap {
    modules?: Scope | null;
    syscalls?: Scope | null;
    ranges?: Scope | null;
    [customScope: string]: Scope | null;
}
```
*Cited from [src/common/InterruptorAgent.ts:53-78]().*

### Diagram: Natural Language Space to Code Entity Space (Scope Configuration)
```mermaid
graph TD
  sub5["Natural Language Space"]
  NL1["User Tracing Configuration"] --> NL2["Module / Syscall / Range Filters"]
  
  subgraph CodeEntitySpace ["Code Entity Space"]
    SA["InterruptorAgentConfig"] --> SM["ScopeMap"]
    SM --> SC["Scope"]
    SC --> SF["ScopeFilter"]
    SC --> F_ENUM["F (Policy Enum)"]
    SC --> PRED["isExcluded((num:number)=>boolean)"]
    SF --> NR["NumericRange"]
  end

  NL2 -.-> CodeEntitySpace
```
**Sources:** `src/common/InterruptorAgent.ts:16-78`, `src/common/Types.ts:215-219`

---

## 2. Filtering Policies (`F` Enum)

Policy determination governs how `include` and `exclude` lists are evaluated. The `F` enumeration defines the core policy modes in `src/common/Types.ts` [src/common/Types.ts:215-219]():

```typescript
export enum F {
    EXCLUDE_ANY,
    INCLUDE_ANY,
    FILTER
}
```
*Cited from [src/common/Types.ts:215-219]().*

* **`EXCLUDE_ANY`**: The default behavior when modules or syscalls are placed in an `exclude` list. Any entity is traced *except* those matching the exclude rules (or conversely, matching the `include` exception list depending on implementation context). If modules are put into `exclude`, the default policy traces *any* module except those specified [src/common/InterruptorAgent.ts:34-35]().
* **`INCLUDE_ANY`**: The default behavior when an `include` list is specified. Tracing is restricted, and nothing is traced *except* authorized modules/syscalls matching the inclusion criteria [src/common/InterruptorAgent.ts:35-36]().
* **`FILTER`**: Custom filtering mode where evaluation is delegated to predicates or advanced filtering logic.

---

## 3. Custom Predicates (`isExcluded`) and Stalker Integration

Beyond static string matching or regular expressions, `Scope` configurations support programmatic evaluation via the `isExcluded` callback function:

```typescript
export interface Scope {
    _policy?: F;
    exclude?: ScopeFilter[];
    include?: ScopeFilter[];
    isExcluded?: ((num: number) => boolean);
}
```
*Cited from [src/common/InterruptorAgent.ts:53-70]().*

When processing intercepted execution flows (such as through Frida's `Stalker` instrumentation engine), `InterruptorAgent` evaluates these scope maps to decide whether to record or skip a hook invocation. Modules and memory ranges excluded via scope policies are omitted from Stalker follower instrumentation or transformation passes.

### Diagram: Scope Evaluation and Filtering Flow
```mermaid
graph TD
  Start["Incoming Syscall / Module Event"] --> CheckScope{"Scope Map Defined?"}
  CheckScope -- No --> Trace["Trace Event"]
  CheckScope -- Yes --> CheckPolicy["Evaluate Policy F & ScopeFilter"]
  CheckPolicy --> CheckPred{"isExcluded Defined?"}
  CheckPred -- Yes --> RunPred["Execute isExcluded(num)"]
  RunPred --> PredResult{Returns true?}
  PredResult -- Yes --> Skip["Drop / Skip Event"]
  PredResult -- No --> Trace
  CheckPred -- No --> MatchList{"Matches Exclude/Include List?"}
  MatchList -- Yes --> Skip
  MatchList -- No --> Trace

  style Start fill:none,stroke:#000,stroke-width:1px
  style Trace fill:none,stroke:#000,stroke-width:1px
  style Skip fill:none,stroke:#000,stroke-width:1px
```
**Sources:** `src/common/InterruptorAgent.ts:53-70`, `src/common/Types.ts:215-219`

---

## 4. Debugging Scope Output (`DebugUtils`)

`Interruptor` includes diagnostic utilities in `src/common/DebugUtils.ts` to inspect active scope policies and print registered filters to the console [src/common/DebugUtils.ts:5-51]().

### Key Functions in `DebugUtils`
* `getPolicyName(pPolicy: any): string`: Maps `F` enum values (`EXCLUDE_ANY`, `INCLUDE_ANY`, `FILTER`) to human-readable strings [src/common/DebugUtils.ts:7-21]().
* `printModuleScopes(pAgent: InterruptorAgent): void`: Prints scope configurations specific to `modules` [src/common/DebugUtils.ts:22-24]().
* `printSyscallScopes(pAgent: InterruptorAgent): void`: Prints scope configurations specific to `syscalls` [src/common/DebugUtils.ts:26-28]().
* `printScope(pAgent: InterruptorAgent, pScope: string): void`: Inspects the policy and include/exclude arrays for a given scope name and logs debug output [src/common/DebugUtils.ts:36-51]().

```typescript
export class DebugUtils {
    static getPolicyName(pPolicy: any): string {
        switch (pPolicy) {
            case F.EXCLUDE_ANY: return "EXCLUDE_ANY";
            case F.INCLUDE_ANY: return "INCLUDE_ANY";
            case F.FILTER: return "FILTER";
        }
        return "OTHER";
    }

    static printScope(pAgent: InterruptorAgent, pScope: string): void {
        if (pAgent != null && pAgent.scope != null && pScope != null && pAgent.scope[pScope] != null) {
            const policy = (pAgent.scope[pScope]._policy != null ? pAgent.scope[pScope]._policy : F.INCLUDE_ANY);
            let m: string;
            if (pAgent.scope[pScope] != null && policy !== F.FILTER) {
                m = `[DEBUG][Scope=${pScope}][Policy=${DebugUtils.getPolicyName(policy)}] Scope `;
                if (policy == F.EXCLUDE_ANY) m += "except :" + JSON.stringify(pAgent.scope[pScope].include);
                if (policy == F.INCLUDE_ANY) m += "except :" + JSON.stringify(pAgent.scope[pScope].exclude);
                console.log(m);
            } else {
                console.log(`[DEBUG][Scope=${pScope}][Policy=${DebugUtils.getPolicyName(policy)}] Scoping not supported`);
            }
        }
    }
}
```
*Cited from [src/common/DebugUtils.ts:5-51]().*

Debug options can be enabled via `InterruptorAgentConfig.debug`, activating scope logging (`debug: { scope: true }`) during initialization [src/common/InterruptorAgent.ts:16-20, 147-160, 207-212]().

**Sources:** `src/common/DebugUtils.ts:5-51`, `src/common/InterruptorAgent.ts:16-78`, `src/common/Types.ts:215-219`

---

