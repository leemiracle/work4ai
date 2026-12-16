<!-- source: DeepWiki mcp.deepwiki.com · repo reversenseorg/dexcalibur · page 4 Dynamic Instrumentation & Hooking · fetched 2026-11-16 -->

# Dynamic Instrumentation & Hooking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HookSession.ts](src/HookSession.ts)
- [src/hook/HookManager.ts](src/hook/HookManager.ts)
- [src/hook/HookMessageV2.ts](src/hook/HookMessageV2.ts)
- [src/hook/HookScriptBuilder.ts](src/hook/HookScriptBuilder.ts)
- [src/hook/HookWorkspace.ts](src/hook/HookWorkspace.ts)
- [src/hook/RuntimeEvent.ts](src/hook/RuntimeEvent.ts)
- [src/webapi/hook.web.api.ts](src/webapi/hook.web.api.ts)

</details>



This page provides an overview of Dexcalibur's dynamic instrumentation and hooking subsystem, which leverages the Frida framework to instrument target applications at runtime, capture runtime events, manage hooking sessions, and execute automated fuzzing campaigns. 

Dexcalibur abstracts Frida's low-level APIs into structured Java and native hooks, compiling modular TypeScript/JavaScript agents that communicate bidirectionally with the central engine.

Sources: `src/hook/HookManager.ts:1-70`

---

## Architecture Overview

The dynamic instrumentation layer bridges static analysis data models with live execution environments. The core orchestration is handled by `HookManager` [src/hook/HookManager.ts:136-177], which coordinates hook definitions, script generation via `HookScriptBuilder` [src/hook/HookScriptBuilder.ts:44-56], execution workspaces (`HookWorkspace`) [src/hook/HookWorkspace.ts:109-130], and active tracing sessions (`HookSession`) [src/HookSession.ts:107-115]. Runtime events are captured and normalized into `RuntimeEvent` [src/hook/RuntimeEvent.ts:69-126] nodes for persistent storage or real-time inspection via the `HOOK_WEB_API` REST endpoints [src/webapi/hook.web.api.ts:51-84].

Title: Hooking Subsystem Architecture

```mermaid
graph TD
    HM["HookManager (src/hook/HookManager.ts)"] --> HS["HookSession (src/HookSession.ts)"]
    HM --> HSB["HookScriptBuilder (src/hook/HookScriptBuilder.ts)"]
    HM --> HWS["HookWorkspace (src/hook/HookWorkspace.ts)"]
    HSB --> RE["RuntimeEvent (src/hook/RuntimeEvent.ts)"]
    API["HOOK_WEB_API (src/webapi/hook.web.api.ts)"] --> HM
    API --> HS
```
Sources: `src/hook/HookManager.ts:136-177`, `src/HookSession.ts:107-115`, `src/hook/HookScriptBuilder.ts:44-56`, `src/hook/HookWorkspace.ts:109-130`, `src/hook/RuntimeEvent.ts:69-126`, `src/webapi/hook.web.api.ts:51-84`

---

## 4.1 Hook Manager & Sessions

The `HookManager` class is responsible for managing Java method hooks (`JavaMethodHook`), native function hooks (`NativeFunctionHook`), and system call hooks (`SystemCallHook`), maintaining collections of hook sets and lifecycle callbacks [src/hook/HookManager.ts:136-185]. Sessions are represented by `HookSession` [src/HookSession.ts:107-115], which tracks Frida bindings (`FridaBindings`), message logs, and cache policies (`HOOKSESSION_CACHE_POLICY`) [src/hook/HookManager.ts:95-99].

HTTP routing and web control interfaces for hooks and process management (such as `/app/detach`, `/app/kill`, and `/frida/exec`) are exposed through `HOOK_WEB_API` [src/webapi/hook.web.api.ts:51-168]. 

For details, see [Hook Manager & Sessions](#4.1).

Sources: `src/hook/HookManager.ts:136-185`, `src/HookSession.ts:107-115`, `src/webapi/hook.web.api.ts:51-168`

---

## 4.2 Hook Model, Builders & Script Generation

Dexcalibur abstracts code instrumentation targets using classes extending `AbstractHook`. The script generation pipeline relies on `HookScriptBuilder` [src/hook/HookScriptBuilder.ts:44-56] to assemble target-language specific scripts (TypeScript/JavaScript), incorporating native library resolution (`_writeNativeHook`) [src/hook/HookScriptBuilder.ts:115-136] and template fragments.

The compilation workspace (`HookWorkspace`) [src/hook/HookWorkspace.ts:109-130] manages output bundling and interacts with `frida-compile` to produce minified instrumentation agents loaded onto target devices during a `HookSession`.

For details, see [Hook Model, Builders & Script Generation](#4.2).

Title: Runtime Event and Hook Lifecycle Flow

```mermaid
sequenceDiagram
    participant API as "HOOK_WEB_API (src/webapi/hook.web.api.ts)"
    participant HM as "HookManager (src/hook/HookManager.ts)"
    participant HSB as "HookScriptBuilder (src/hook/HookScriptBuilder.ts)"
    participant HS as "HookSession (src/HookSession.ts)"
    participant RE as "RuntimeEvent (src/hook/RuntimeEvent.ts)"

    API->>HM: "buildAgentScript()"
    HM->>HSB: "generate script bundle"
    HSB-->>HM: "ScriptCompilerOutput"
    HM->>HS: "spawn/attach & load script"
    HS->>RE: "emit RuntimeEvent (HookMessageV2)"
```
Sources: `src/hook/HookScriptBuilder.ts:44-56`, `src/hook/HookWorkspace.ts:109-130`, `src/HookSession.ts:107-115`, `src/hook/RuntimeEvent.ts:69-126`, `src/webapi/hook.web.api.ts:125-149`

Sources: `src/hook/HookScriptBuilder.ts:44-136`, `src/hook/HookWorkspace.ts:109-130`, `src/webapi/hook.web.api.ts:125-149`

---

## 4.3 Fuzzing

Automated fuzzing capabilities in Dexcalibur are managed through dedicated managers and sessions that integrate with the hooking pipeline. Fuzzing test cases, dictionary generators, and parameter mutations leverage active `HookSession` instances to exercise Java and native entry points systematically.

For details, see [Fuzzing](#4.3).

Sources: `src/hook/HookManager.ts:136-177`, `src/HookSession.ts:107-115`

---

