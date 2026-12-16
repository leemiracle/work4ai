<!-- source: DeepWiki mcp.deepwiki.com · repo erincatto/box2d · page 4 Multithreading · fetched 2026-11-12 -->

# Multithreading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/constraint_graph.c
- src/platform.h
- src/scheduler.c

</details>



## Purpose and Scope

This page provides a high-level overview of Box2D's multithreading and task-based parallelism model. Box2D distributes physics workloads across multiple CPU cores using an external task scheduler integration, avoiding self-spawned threads while maintaining simulation determinism.

For deep technical details on configuring schedulers and worker thread guidelines, see [Task System Integration](#4.1). For details on work stealing, parallel solver stages, and constraint coloring, see [Parallel Solving](#4.2).

Sources: [src/scheduler.c:171-199](), [src/constraint_graph.c:15-18]()

## Task System Integration

Box2D integrates with external task systems through callback functions and structures that manage worker distribution. The engine provides a default internal scheduler (`b2Scheduler`) that can be used, or an application can provide its own task enqueue and finish callbacks via `b2SetTaskCallbacks` [src/scheduler.c:226-247]().

The internal `b2Scheduler` creates worker threads (`b2SchedulerWorkerMain`) that continuously try to claim and execute pending tasks [src/scheduler.c:136-169](). Tasks are enqueued using `b2SchedulerEnqueueTask` and waited upon using `b2SchedulerFinishTask` [src/scheduler.c:226-261](). The main thread can also assist in executing tasks while waiting for a specific task to complete [src/scheduler.c:259-261]().

**Diagram: Task System Code Entity Bridge**

```mermaid
graph TD
    subgraph "Box2D Core"
        b2SetTaskCallbacks["b2SetTaskCallbacks"]
        b2EnqueueTaskCallback["b2EnqueueTaskCallback"]
        b2FinishTaskCallback["b2FinishTaskCallback"]
    end

    subgraph "Internal Scheduler (src/scheduler.c)"
        b2CreateScheduler["b2CreateScheduler"] --> b2Scheduler["b2Scheduler"]
        b2Scheduler --> b2SchedulerWorkerMain["b2SchedulerWorkerMain (Worker Thread)"]
        b2SchedulerWorkerMain --> b2SchedulerExecuteOne["b2SchedulerExecuteOne"]
        b2SchedulerExecuteOne --> b2SchedulerTask["b2SchedulerTask"]
        b2SchedulerTask -- "status: b2_schedulerPending, b2_schedulerClaimed, b2_schedulerComplete" --> b2AtomicInt["b2AtomicInt status"]
        b2SchedulerEnqueueTask["b2SchedulerEnqueueTask"] --> b2SchedulerTask
        b2SchedulerFinishTask["b2SchedulerFinishTask"] --> b2SchedulerTask
    end

    subgraph "Platform Primitives (src/platform.h)"
        b2AtomicInt
        b2Semaphore["b2Semaphore"]
        b2Thread["b2Thread"]
        b2Pause["b2Pause"]
    end

    b2SetTaskCallbacks -- "configures" --> b2EnqueueTaskCallback
    b2SetTaskCallbacks -- "configures" --> b2FinishTaskCallback
    b2EnqueueTaskCallback -- "uses" --> b2SchedulerEnqueueTask
    b2FinishTaskCallback -- "uses" --> b2SchedulerFinishTask
    b2SchedulerWorkerMain -- "uses" --> b2Semaphore
    b2SchedulerWorkerMain -- "uses" --> b2Pause
    b2CreateScheduler -- "creates" --> b2Thread
```
Sources: [src/scheduler.c:25-55](), [src/scheduler.c:136-169](), [src/scheduler.c:171-199](), [src/scheduler.c:226-261](), [src/platform.h:60-120]()

For details, see [Task System Integration](#4.1).

## Parallel Solving

The physics solver leverages parallel execution, particularly through constraint graph coloring. This technique assigns constraints (contacts and joints) to different "colors" such that constraints of the same color do not share bodies [src/constraint_graph.c:15-18](). This allows all constraints of a single color to be solved in parallel without data races.

The `b2ConstraintGraph` manages these colors, each containing a `b2BitSet` of bodies and arrays of `b2ContactSim` and `b2JointSim` [src/constraint_graph.c:37-72](). Contacts are added to the graph and assigned a color based on the bodies they connect, with dynamic-dynamic and static-dynamic constraints handled differently to optimize coloring [src/constraint_graph.c:92-159](). The `B2_FORCE_OVERFLOW` macro can be used for debugging to assign all constraints to an overflow color, disabling graph coloring [src/constraint_graph.c:28]().

**Diagram: Constraint Graph Coloring**

```mermaid
graph TD
    subgraph "b2World"
        ConstraintGraph["b2ConstraintGraph"]
    end

    subgraph "Constraint Graph (src/constraint_graph.c)"
        ConstraintGraph --> Colors["colors[B2_GRAPH_COLOR_COUNT]"]
        Colors --> b2GraphColor["b2GraphColor"]
        b2GraphColor --> BodySet["bodySet (b2BitSet)"]
        b2GraphColor --> ContactSims["contactSims (b2ContactSim array)"]
        b2GraphColor --> JointSims["jointSims (b2JointSim array)"]
    end

    subgraph "Constraint Assignment"
        b2AddContactToGraph["b2AddContactToGraph"] --> ConstraintGraph
        b2AddContactToGraph -- "assigns colorIndex" --> b2Contact["b2Contact"]
        b2Contact -- "references" --> b2Body["b2Body"]
        b2Body -- "type: b2_dynamicBody, b2_staticBody" --> b2BodyType["b2BodyType"]
    end

    b2AddContactToGraph -- "updates" --> BodySet
    b2AddContactToGraph -- "adds to" --> ContactSims
```
Sources: [src/constraint_graph.c:15-18](), [src/constraint_graph.c:28](), [src/constraint_graph.c:37-72](), [src/constraint_graph.c:92-159]()

For details, see [Parallel Solving](#4.2).

---

