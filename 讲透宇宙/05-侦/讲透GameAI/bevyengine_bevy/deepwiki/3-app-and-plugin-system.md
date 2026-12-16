<!-- source: DeepWiki mcp.deepwiki.com · repo bevyengine/bevy · page 3 App and Plugin System · fetched 2026-11-12 -->

# App and Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_app/src/app.rs
- crates/bevy_app/src/sub_app.rs
- crates/bevy_ecs/src/schedule/condition.rs
- crates/bevy_ecs/src/schedule/config.rs
- crates/bevy_ecs/src/schedule/mod.rs
- crates/bevy_ecs/src/schedule/schedule.rs
- crates/bevy_ecs/src/schedule/set.rs
- crates/bevy_ecs/src/schedule/stepping.rs

</details>



This page introduces the `App` structure as the main entry point for Bevy applications, the plugin system for modular functionality, and the schedule-based execution model. 

As a parent page, this section provides a high-level architectural overview. For deep technical details, refer to the child pages linked throughout.

## Overview and Core Structure (`App` and `SubApp`)

The `App` struct is the primary API for writing user applications [crates/bevy_app/src/app.rs:58-60](). It automates the setup of standard application lifecycles and manages one or more `SubApp` instances [crates/bevy_app/src/app.rs:58-63](). While a single `App` can contain multiple `SubApp` instances, most app-level methods affect the primary ("main") sub-app.

Title: App and SubApp Composition
```mermaid
graph TB
    App["App (crates/bevy_app/src/app.rs)"]
    SubApps["SubApps (crates/bevy_app/src/sub_app.rs)"]
    MainSubApp["SubApp (crates/bevy_app/src/sub_app.rs)"]
    OtherSubApps["HashMap<InternedAppLabel, SubApp>"]
    Runner["RunnerFn (run_once)"]
    World["World (bevy_ecs::world::World)"]
    Schedules["Schedules (bevy_ecs::schedule::schedule::Schedules)"]

    App -->|"sub_apps"| SubApps
    App -->|"runner"| Runner
    SubApps -->|"main"| MainSubApp
    SubApps -->|"sub_apps"| OtherSubApps
    MainSubApp -->|"world"| World
    World -->|"resources"| Schedules
```

**Diagram: App Composition and Ownership**

The `App` owns a `SubApps` container holding the main `SubApp` and secondary sub-apps, a `RunnerFn` managing execution, and an ECS `World` inside each `SubApp` containing the `Schedules` resource [crates/bevy_app/src/app.rs:85-96](), [crates/bevy_app/src/sub_app.rs:66-82](), [crates/bevy_ecs/src/schedule/schedule.rs:47-60]().

Applications are typically created via `App::new()` or `App::empty()` [crates/bevy_app/src/app.rs:139-146]().

Sources: [crates/bevy_app/src/app.rs:58-96](), [crates/bevy_app/src/sub_app.rs:66-82](), [crates/bevy_ecs/src/schedule/schedule.rs:47-60]()

## Plugin System and Architecture

Plugins encapsulate modular units of functionality, registering systems, resources, and event types into an `App`. Plugins implement the `Plugin` trait and navigate a lifecycle consisting of `build`, `ready`, `finish`, and `cleanup` stages [crates/bevy_app/src/app.rs:58-60](), [crates/bevy_app/src/sub_app.rs:66-72]().

Related configuration and groups can be composed using plugin groups and ordering mechanisms. For details, see [Plugin Architecture](#3.2) and [DefaultPlugins and MinimalPlugins](#3.3).

Sources: [crates/bevy_app/src/app.rs:58-60](), [crates/bevy_app/src/sub_app.rs:66-72]()

## Schedule-Based Execution and Schedules

Bevy organizes and executes systems using `Schedule` objects stored within the `Schedules` resource [crates/bevy_ecs/src/schedule/schedule.rs:47-50](). Systems run in parallel by default, governed by dependency rules (`.before()`, `.after()`, and `.in_set()`) [crates/bevy_ecs/src/schedule/config.rs:114-159](). Deferred operations and command buffers are automatically synchronized into the schedule graph [crates/bevy_ecs/src/schedule/auto_insert_apply_deferred.rs:12-25]().

For details on main app schedules like `Update` and `FixedUpdate`, schedule executors, graph building, and stepping behavior, see [App Lifecycle and Schedules](#3.1).

Sources: [crates/bevy_ecs/src/schedule/schedule.rs:47-50](), [crates/bevy_ecs/src/schedule/config.rs:114-159](), [crates/bevy_ecs/src/schedule/auto_insert_apply_deferred.rs:12-25]()

## SubApps and RenderApp

Secondary application worlds (`SubApp`) allow isolated workloads such as the `RenderApp` to run concurrently or pipeline rendering tasks [crates/bevy_app/src/sub_app.rs:21-25](). Data is synchronized between worlds using custom extract functions (`set_extract`) [crates/bevy_app/src/sub_app.rs:165-180]().

For complete details on sub-app architecture and pipelined rendering, see [SubApps and RenderApp](#3.4).

Sources: [crates/bevy_app/src/sub_app.rs:21-25](), [crates/bevy_app/src/sub_app.rs:165-180]()

## States and Run Conditions

Systems can be gated dynamically using **Run Conditions**, which are read-only systems returning a boolean [crates/bevy_ecs/src/schedule/condition.rs:10-15](), [crates/bevy_ecs/src/schedule/condition.rs:75-77]().

Title: Conditional System Execution
```mermaid
graph LR
    SystemNode["ScheduleSystem / System"]
    ConditionNode["SystemCondition (bevy_ecs::schedule::condition::SystemCondition)"]
    Combinator["CombinatorSystem / AndThen"]
    WorldNode["World (bevy_ecs::world::World)"]

    WorldNode --> ConditionNode
    ConditionNode --> Combinator
    Combinator -->|"true"| SystemNode
    Combinator -->|"false"| SkipNode["SkipExecution"]
```

**Diagram: Conditional System Execution**

Conditions evaluate against the ECS `World` via `SystemCondition` and can be chained or combined using combinators like `and_then` and `and_eager` [crates/bevy_ecs/src/schedule/condition.rs:75-143]().

For details on application states, state transitions, `StateScoped` entities, and computed sub-states, see [States and Run Conditions](#3.5).

Sources: [crates/bevy_ecs/src/schedule/condition.rs:10-15](), [crates/bevy_ecs/src/schedule/condition.rs:75-143]()

## Time, Tasks, and Concurrency

Bevy provides primitives for measuring time (such as real, virtual, and fixed time sources), multithreaded task pools for asynchronous compute operations via `bevy_tasks`, and logging utilities via `bevy_log`. 

For details, see [Time, Tasks, and Concurrency](#3.6).

Sources: [crates/bevy_app/src/app.rs:1-3]()

## Child Pages

- [App Lifecycle and Schedules](#3.1) — Document main app schedules, FixedUpdate, schedule ordering, executors, graph building
- [Plugin Architecture](#3.2) — Explain the Plugin trait, build/ready/finish lifecycle, plugin groups and ordering
- [DefaultPlugins and MinimalPlugins](#3.3) — Document DefaultPlugins/MinimalPlugins, conditional composition, PluginGroup::set
- [SubApps and RenderApp](#3.4) — Explain SubApp architecture, RenderApp world, extract schedule, bevy_extract, pipelined rendering
- [States and Run Conditions](#3.5) — Document bevy_state, State/NextState, transitions, StateScoped, computed/sub-states, run conditions
- [Time, Tasks, and Concurrency](#3.6) — Document bevy_time, bevy_tasks task pools, async compute, and bevy_log

---

