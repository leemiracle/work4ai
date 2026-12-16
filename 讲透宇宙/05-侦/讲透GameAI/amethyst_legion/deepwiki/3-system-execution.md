<!-- source: DeepWiki mcp.deepwiki.com · repo amethyst/legion · page 3 System Execution · fetched 2026-11-12 -->

# System Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/internals/entity.rs
- src/internals/systems/command.rs
- src/internals/systems/schedule.rs
- src/internals/systems/system.rs
- src/lib.rs
- src/query.rs
- src/storage.rs

</details>



System execution in Legion provides the computational framework for processing entity data within the ECS architecture. This document covers how systems are defined, organized into schedules, executed (potentially in parallel), and how they interact with world data through queries and command buffers.

For information about defining individual systems and their scheduling, see [System Definition and Scheduling](#3.1). For details about the procedural macros that simplify system creation, see [Code Generation and Macros](#3.2). For managing shared global data that systems access, see [Resource Management](#3.3).

## System Overview

In Legion, a system is a unit of computational logic that operates on entity data. Systems are implemented as functions that receive access to queries, resources, and command buffers. The core system abstraction is defined by the `Runnable` trait in [src/internals/systems/schedule.rs:43-78]().

**System Architecture**

```mermaid
graph TB
    subgraph "System Definition"
        SystemBuilder["SystemBuilder"]
        SystemFn["SystemFn trait"]
        System["System&lt;R,Q,F&gt;"]
    end
    
    subgraph "System Organization"
        Schedule["Schedule"]
        Builder["Builder"]
        Executor["Executor"]
        Step["Step enum"]
    end
    
    subgraph "Execution Interface"
        Runnable["Runnable trait"]
        ParallelRunnable["ParallelRunnable trait"]
        SystemBox["SystemBox"]
    end
    
    subgraph "Data Access"
        QuerySet["QuerySet trait"]
        ResourceSet["ResourceSet trait"]
        CommandBuffer["CommandBuffer"]
        SubWorld["SubWorld"]
    end
    
    SystemBuilder --> System
    SystemFn --> System
    System -.-> Runnable
    Runnable -.-> ParallelRunnable
    
    Builder --> Schedule
    Schedule --> Step
    Step --> Executor
    Executor --> SystemBox
    SystemBox --> ParallelRunnable
    
    System -.-> QuerySet
    System -.-> ResourceSet
    System -.-> CommandBuffer
    System -.-> SubWorld
```

Sources: [src/internals/systems/system.rs:126-134](), [src/internals/systems/schedule.rs:42-78](), [src/internals/systems/schedule.rs:415-494]()

## System Definition

Systems are created using the `SystemBuilder` pattern, which provides a fluent API for specifying system dependencies and behavior. The builder accumulates queries and resource access requirements before constructing the final `System` instance.

**System Construction Flow**

```mermaid
graph LR
    subgraph "Builder Pattern"
        SB_new["SystemBuilder::new()"]
        SB_query["with_query()"]
        SB_read["read_resource()"]
        SB_write["write_resource()"]
        SB_build["build()"]
    end
    
    subgraph "Generated System"
        SystemStruct["System&lt;R,Q,F&gt;"]
        SystemAccess["SystemAccess"]
        Permissions["Permissions"]
    end
    
    subgraph "Runtime Components"
        ArchetypeAccess["ArchetypeAccess"]
        CommandBufferMap["HashMap&lt;WorldId, CommandBuffer&gt;"]
    end
    
    SB_new --> SB_query
    SB_query --> SB_read
    SB_read --> SB_write
    SB_write --> SB_build
    
    SB_build --> SystemStruct
    SB_build --> SystemAccess
    SystemAccess --> Permissions
    
    SystemStruct --> ArchetypeAccess
    SystemStruct --> CommandBufferMap
```

The `SystemBuilder` tracks component and resource access patterns through `Permissions<ComponentTypeId>` and `Permissions<ResourceTypeId>` as seen in [src/internals/systems/system.rs:260-266](). This information is used for dependency analysis during schedule construction.

Sources: [src/internals/systems/system.rs:233-452](), [src/internals/systems/system.rs:82-87]()

## System Organization and Scheduling

Systems are organized into `Schedule` instances, which define the execution order and manage parallelization. The schedule builder collects systems and creates `Executor` instances that handle the actual execution coordination.

**Schedule Structure**

```mermaid
graph TB
    subgraph "Schedule Building"
        ScheduleBuilder["Schedule::builder()"]
        BuilderAddSystem["Builder::add_system()"]
        BuilderFlush["Builder::flush()"]
        BuilderBuild["Builder::build()"]
    end
    
    subgraph "Schedule Steps"
        StepSystems["Step::Systems(Executor)"]
        StepFlush["Step::FlushCmdBuffers"]
        StepThreadLocal["Step::ThreadLocalSystem"]
        StepThreadLocalFn["Step::ThreadLocalFn"]
    end
    
    subgraph "Executor Components"
        ExecutorSystems["Vec&lt;SystemBox&gt;"]
        StaticDeps["static_dependants"]
        DynamicDeps["dynamic_dependants"]
        DependencyCounts["static_dependency_counts"]
    end
    
    ScheduleBuilder --> BuilderAddSystem
    BuilderAddSystem --> BuilderFlush
    BuilderFlush --> BuilderBuild
    
    BuilderBuild --> StepSystems
    BuilderBuild --> StepFlush
    BuilderBuild --> StepThreadLocal
    BuilderBuild --> StepThreadLocalFn
    
    StepSystems --> ExecutorSystems
    StepSystems --> StaticDeps
    StepSystems --> DynamicDeps
    StepSystems --> DependencyCounts
```

The `Executor` performs dependency analysis by examining resource and component access patterns from each system's `reads()` and `writes()` methods as implemented in [src/internals/systems/schedule.rs:146-158]().

Sources: [src/internals/systems/schedule.rs:415-494](), [src/internals/systems/schedule.rs:496-506](), [src/internals/systems/schedule.rs:86-413]()

## Execution Model

System execution follows a multi-phase process: preparation, dependency resolution, parallel execution, and command buffer flushing. The execution model differs based on whether the `parallel` feature is enabled.

**Parallel Execution Flow**

```mermaid
graph TD
    subgraph "Preparation Phase"
        PrepareCall["system.prepare(world)"]
        FilterArchetypes["filter_archetypes()"]
        ArchetypeAccess["ArchetypeAccess::Some(bitset)"]
    end
    
    subgraph "Dependency Analysis"
        StaticDeps["Static Dependencies"]
        DynamicDeps["Dynamic Dependencies"]
        ArchetypeIntersect["Archetype Intersection"]
        DependencyCount["Dependency Counting"]
    end
    
    subgraph "Parallel Execution"
        RayonJoin["rayon::join()"]
        RunRecursive["run_recursive()"]
        SystemExecution["system.run_unsafe()"]
        DependencyDecrement["awaiting.fetch_sub()"]
    end
    
    subgraph "Command Processing"
        CommandFlush["flush_command_buffers()"]
        WorldWritable["WorldWritable::write()"]
    end
    
    PrepareCall --> FilterArchetypes
    FilterArchetypes --> ArchetypeAccess
    
    ArchetypeAccess --> StaticDeps
    StaticDeps --> DynamicDeps
    DynamicDeps --> ArchetypeIntersect
    ArchetypeIntersect --> DependencyCount
    
    DependencyCount --> RayonJoin
    RayonJoin --> RunRecursive
    RunRecursive --> SystemExecution
    SystemExecution --> DependencyDecrement
    DependencyDecrement --> RunRecursive
    
    SystemExecution --> CommandFlush
    CommandFlush --> WorldWritable
```

The parallel execution implementation uses atomic counters for dependency tracking and recursive execution to cascade through the dependency graph as seen in [src/internals/systems/schedule.rs:401-412]().

Sources: [src/internals/systems/schedule.rs:314-383](), [src/internals/systems/schedule.rs:401-412](), [src/internals/systems/schedule.rs:385-394]()

## Command Buffers

Command buffers provide deferred write operations to avoid conflicts during parallel system execution. Systems queue operations like entity creation, deletion, and component modifications through the `CommandBuffer` API.

**Command Buffer Architecture**

| Command Type | Implementation | Purpose |
|--------------|----------------|---------|
| `InsertBufferedCommand<T>` | Entity creation with pre-allocated IDs | Bulk entity insertion |
| `DeleteEntityCommand` | Single entity removal | Entity deletion |
| `AddComponentCommand<C>` | Component addition to entity | Component attachment |
| `RemoveComponentCommand<C>` | Component removal from entity | Component detachment |
| `ExecMutWorld` | Arbitrary world mutation | Custom operations |

```mermaid
graph LR
    subgraph "System Execution"
        SystemRun["system.run_unsafe()"]
        CommandQueue["command.push()"]
        CommandBuffer["CommandBuffer"]
    end
    
    subgraph "Command Types"
        WorldWritable["WorldWritable trait"]
        InsertCmd["InsertBufferedCommand"]
        DeleteCmd["DeleteEntityCommand"]
        AddCompCmd["AddComponentCommand"]
        RemoveCompCmd["RemoveComponentCommand"]
    end
    
    subgraph "Flush Process"
        FlushCall["command_buffer.flush()"]
        WorldWrite["WorldWritable::write()"]
        WorldUpdate["world.extend() / world.remove()"]
    end
    
    SystemRun --> CommandQueue
    CommandQueue --> CommandBuffer
    
    CommandBuffer --> WorldWritable
    WorldWritable -.-> InsertCmd
    WorldWritable -.-> DeleteCmd
    WorldWritable -.-> AddCompCmd
    WorldWritable -.-> RemoveCompCmd
    
    CommandBuffer --> FlushCall
    FlushCall --> WorldWrite
    WorldWrite --> WorldUpdate
```

Command buffers maintain entity allocation state through the `Allocate` iterator and track pending insertions in a `SmallVec<[Entity; 64]>` as shown in [src/internals/systems/command.rs:260-265]().

Sources: [src/internals/systems/command.rs:234-387](), [src/internals/systems/command.rs:36-40](), [src/internals/systems/command.rs:283-300]()

## Data Access Patterns

Systems access world data through three primary mechanisms: queries for component data, resource fetching for global state, and subworld splitting for fine-grained access control.

**Access Control Flow**

```mermaid
graph TB
    subgraph "System Access Declaration"
        ResourceAccess["Permissions&lt;ResourceTypeId&gt;"]
        ComponentAccess["Permissions&lt;ComponentTypeId&gt;"]
        SystemAccess["SystemAccess"]
    end
    
    subgraph "Runtime Access"
        SubWorldSplit["SubWorld::new_unchecked()"]
        ComponentAccessAllow["ComponentAccess::Allow"]
        ResourceFetch["ResourceSet::fetch_unchecked()"]
        QueryExecution["query.iter_mut()"]
    end
    
    subgraph "Safety Guarantees"
        ArchetypeBitset["ArchetypeAccess::bitset()"]
        PermissionCheck["component_access validation"]
        BorrowChecking["ECS-level borrow checking"]
    end
    
    ResourceAccess --> SystemAccess
    ComponentAccess --> SystemAccess
    
    SystemAccess --> SubWorldSplit
    SystemAccess --> ResourceFetch
    
    SubWorldSplit --> ComponentAccessAllow
    ComponentAccessAllow --> QueryExecution
    
    SubWorldSplit --> ArchetypeBitset
    ArchetypeBitset --> PermissionCheck
    PermissionCheck --> BorrowChecking
```

The system execution model ensures safety through compile-time dependency analysis and runtime access validation. The `SubWorld` abstraction provides controlled access to world data based on the system's declared permissions as implemented in [src/internals/systems/system.rs:186-188]().

Sources: [src/internals/systems/system.rs:174-196](), [src/internals/systems/system.rs:28-31](), [src/internals/systems/system.rs:82-87]()

---

