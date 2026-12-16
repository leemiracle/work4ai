<!-- source: DeepWiki mcp.deepwiki.com · repo SanderMertens/flecs · page 5 Systems and Pipeline · fetched 2026-11-12 -->

# Systems and Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/DesignWithFlecs.md
- docs/FAQ.md
- docs/Manual.md
- docs/ObserversManual.md
- docs/Queries.md
- docs/Quickstart.md
- docs/Relationships.md
- docs/Systems.md
- include/flecs/addons/http.h
- include/flecs/addons/rest.h
- src/addons/pipeline/pipeline.c
- src/addons/pipeline/pipeline.h
- src/addons/pipeline/worker.c
- src/addons/rest.c
- src/addons/system/system.c
- test/addons/project.json
- test/addons/src/Pipeline.c
- test/addons/src/Rest.c
- test/addons/src/main.c

</details>



This document covers the system and pipeline functionality in Flecs, which provides automated scheduling and execution of queries with callbacks. Systems are queries combined with functions that can be invoked manually or automatically scheduled within a pipeline. Pipelines organize systems into ordered execution phases and manage synchronization points for deferred operations.

For information about creating and using queries directly, see [Queries and Iteration](#3). For information about event-driven reactive behavior, see [Observers and Events](#6). For multithreading details specific to query execution, see [Multithreading and Staging](#5.3).

## Overview

A system combines three core elements:
1. A **query** that matches entities with specific components.
2. A **callback function** (`ecs_iter_action_t`) invoked with matching entities [[src/addons/system/system.c:108-109]]().
3. **Ordering information** that determines when the system executes [[docs/Systems.md:116-117]]().

Systems can be executed manually via `ecs_run` [[src/addons/system/system.c:187-201]]() or automatically by adding them to a pipeline. The pipeline addon schedules systems based on their assigned phase and declaration order, automatically inserting synchronization points where needed to merge deferred operations [[src/addons/pipeline/pipeline.c:131-216]]().

**Sources:** [docs/Systems.md:1-185](), [src/addons/system/system.c:22-163](), [src/addons/pipeline/pipeline.c:6-11]()

## System Definition

### Basic System Creation
Systems are created by specifying a query descriptor and a callback function. The callback receives an `ecs_iter_t` iterator containing matched entities and component arrays.

```mermaid
graph TB
    subgraph "System Definition Space"
        SystemDesc["ecs_system_desc_t"]
        QueryDesc["ecs_query_desc_t"]
        Callback["ecs_iter_action_t"]
        Phase["EcsOnUpdate / EcsPreUpdate"]
    end
    
    subgraph "Code Entity Space"
        SystemEntity["ecs_entity_t (System)"]
        SystemData["ecs_system_t"]
        QueryObj["ecs_query_t"]
        DependsOn["(DependsOn, Phase)"]
    end
    
    SystemDesc -->|contains| QueryDesc
    SystemDesc -->|contains| Callback
    
    SystemEntity -->|has| SystemData
    SystemData -->|owns| QueryObj
    SystemEntity -->|has relationship| DependsOn
```
**Diagram: System Definition and Code Entities**

Systems are entities with the `ecs_system_t` component, which stores the query and callback [[src/addons/system/system.c:13-18]]().

**Sources:** [docs/Systems.md:1-81](), [src/addons/system/system.c:168-201](), [src/addons/system/system.h:1-20]()

### System Callbacks and Iteration
System callbacks follow the same iteration pattern as queries. The engine handles the table iteration and invokes the `action` callback [[src/addons/system/system.c:107-152]]().

```mermaid
sequenceDiagram
    participant Pipeline as "ecs_progress"
    participant System as "ecs_run_system"
    participant Query as "ecs_query_next"
    participant Callback as "system_data->action"
    
    Pipeline->>System: Invoke system
    System->>Query: Iterate matched tables
    loop For each table
        Query->>Callback: Invoke callback(it)
        Note right of Callback: User logic: p[i].x += v[i].x
    end
    Callback-->>Pipeline: Return interrupted_by
```
**Diagram: System Execution Flow**

**Sources:** [docs/Systems.md:186-221](), [src/addons/system/system.c:84-163]()

For details on defining queries and managing system lifecycles, see [System Definition](#5.1).

## Pipeline and Phases

### Pipeline Architecture
A pipeline is an entity that manages the execution of systems. The default pipeline includes built-in phases like `EcsOnUpdate`, `EcsPostUpdate`, and `EcsPreFrame` [[docs/Systems.md:116-147]]().

| Phase | Built-in Constant | Purpose |
|-------|-------------------|---------|
| Pre Frame | `EcsPreFrame` | Preparation before logic |
| On Update | `EcsOnUpdate` | Main game logic |
| Post Update| `EcsPostUpdate` | Corrections/cleanup |

**Sources:** [docs/Systems.md:116-147](), [src/addons/pipeline/pipeline.c:1-11]()

### System Ordering and Sync Points
The pipeline analyzes component access (`[in]`, `[out]`) to determine when sync points (merges) are needed [[src/addons/pipeline/pipeline.c:131-216]](). If a system writes to a component that a subsequent system reads, a merge is automatically inserted [[src/addons/pipeline/pipeline.c:152-160]]().

```mermaid
graph LR
    subgraph "Pipeline Execution"
        S1["SysA: Write Position"]
        Sync["Sync Point (Merge)"]
        S2["SysB: Read Position"]
    end
    
    S1 --> Sync
    Sync --> S2
```
**Diagram: Automatic Sync Point Insertion**

**Sources:** [src/addons/pipeline/pipeline.c:57-101](), [test/addons/src/Pipeline.c:70-99]()

For details on phase hierarchy and ordering logic, see [Pipeline and Phases](#5.2).

## Multithreading and Staging

### Thread Execution
Flecs supports multithreaded system execution via worker threads or tasks [[src/addons/system/system.c:102-105]](). When running multithreaded, each thread has its own stage (`ecs_stage_t`) to defer operations [[src/addons/system/system.c:76-80]]().

**Sources:** [src/addons/system/system.c:168-185](), [test/addons/src/main.c:59-65]()

### Staging Behavior
Operations like `ecs_add` or `ecs_set` performed inside a system are deferred to a stage to ensure thread safety [[src/addons/system/system.c:179-184]](). These changes are merged back to the main world at the next sync point [[src/addons/pipeline/pipeline.c:154-160]]().

For details on worker coordination and staging, see [Multithreading and Staging](#5.3).

## Timer and Periodic Systems

Systems can be rate-limited or set to run at specific intervals using `EcsTickSource` [[src/addons/system/system.c:41-45]](). The system check logic determines if enough time has elapsed before invoking the callback [[src/addons/system/system.c:48-50]]().

```c
// Example timer logic in system execution
if (tick_source) {
    const EcsTickSource *tick = ecs_get(world, tick_source, EcsTickSource);
    if (tick && !tick->tick) {
        return 0; // Don't run system yet
    }
}
```
[[src/addons/system/system.c:41-50]]()

For details on rate limiting and time management, see [Timer and Periodic Systems](#5.4).

---

