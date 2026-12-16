<!-- source: DeepWiki mcp.deepwiki.com · repo ApolloAuto/apollo · page 3 Core Runtime Framework (Cyber RT) · fetched 2026-11-19 -->

# Core Runtime Framework (Cyber RT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cyber/scheduler/policy/scheduler_choreography.cc](cyber/scheduler/policy/scheduler_choreography.cc)
- [cyber/scheduler/policy/scheduler_choreography.h](cyber/scheduler/policy/scheduler_choreography.h)
- [cyber/scheduler/policy/scheduler_classic.cc](cyber/scheduler/policy/scheduler_classic.cc)
- [cyber/scheduler/policy/scheduler_classic.h](cyber/scheduler/policy/scheduler_classic.h)
- [cyber/scheduler/processor.cc](cyber/scheduler/processor.cc)
- [cyber/scheduler/processor.h](cyber/scheduler/processor.h)
- [cyber/scheduler/processor_context.cc](cyber/scheduler/processor_context.cc)
- [cyber/scheduler/processor_context.h](cyber/scheduler/processor_context.h)
- [cyber/scheduler/scheduler.cc](cyber/scheduler/scheduler.cc)
- [cyber/scheduler/scheduler.h](cyber/scheduler/scheduler.h)
- [cyber/scheduler/scheduler_test.cc](cyber/scheduler/scheduler_test.cc)

</details>



Apollo's Cyber RT is a real-time framework that provides task scheduling, inter-process communication, and resource management capabilities for autonomous driving components. It serves as the foundation for all Apollo modules, managing the execution of tasks (called CRoutines) across multiple processors with configurable scheduling policies.

This document covers the core scheduling and task execution infrastructure. For specific scheduling policies, see [Task Scheduler](#3.1). For broader system integration details, see [Overview](#1).

## Architecture Overview

Cyber RT implements a multi-layered architecture with pluggable scheduling policies, processor pools, and task management capabilities.

```mermaid
graph TB
    subgraph "Application Layer"
        APP1["Module A"]
        APP2["Module B"] 
        APP3["Module C"]
    end
    
    subgraph "Cyber RT Framework"
        SCHED["Scheduler"]
        FACTORY["SchedulerFactory"]
        
        subgraph "Scheduling Policies"
            CHOREO["SchedulerChoreography"]
            CLASSIC["SchedulerClassic"]
        end
        
        subgraph "Execution Layer"
            PROC1["Processor 1"]
            PROC2["Processor 2"]
            PROC3["Processor N"]
        end
        
        subgraph "Context Layer"
            CTX1["ChoreographyContext"]
            CTX2["ClassicContext"]
        end
        
        subgraph "Task Layer"
            CR1["CRoutine 1"]
            CR2["CRoutine 2"]
            CR3["CRoutine N"]
        end
    end
    
    APP1 --> SCHED
    APP2 --> SCHED
    APP3 --> SCHED
    
    FACTORY --> CHOREO
    FACTORY --> CLASSIC
    
    SCHED --> CHOREO
    SCHED --> CLASSIC
    
    CHOREO --> PROC1
    CLASSIC --> PROC2
    CLASSIC --> PROC3
    
    PROC1 --> CTX1
    PROC2 --> CTX2
    PROC3 --> CTX2
    
    CTX1 --> CR1
    CTX2 --> CR2
    CTX2 --> CR3
```

Sources: [cyber/scheduler/scheduler.h:58-104](), [cyber/scheduler/policy/scheduler_choreography.h:36-62](), [cyber/scheduler/policy/scheduler_classic.h:37-53]()

## Core Components

### Scheduler Base Class

The `Scheduler` class provides the foundational interface for task management and execution control. It maintains collections of processors and processor contexts while abstracting scheduling policy details.

| Component | Type | Purpose |
|-----------|------|---------|
| `id_cr_` | `std::unordered_map<uint64_t, std::shared_ptr<CRoutine>>` | Maps task IDs to CRoutine instances |
| `processors_` | `std::vector<std::shared_ptr<Processor>>` | Collection of execution processors |
| `pctxs_` | `std::vector<std::shared_ptr<ProcessorContext>>` | Processor execution contexts |
| `inner_thr_confs_` | `std::unordered_map<std::string, InnerThread>` | Thread configuration mappings |

Key operations include:

- **Task Creation**: `CreateTask()` converts functions into `CRoutine` objects and dispatches them
- **Task Notification**: `NotifyTask()` signals processors when tasks become ready
- **Resource Control**: `ProcessLevelResourceControl()` manages CPU affinity and scheduling policies

Sources: [cyber/scheduler/scheduler.h:58-104](), [cyber/scheduler/scheduler.cc:37-70]()

### Processor Execution Model

The `Processor` class implements the core execution loop that continuously pulls and executes tasks from its associated context.

```mermaid
graph TB
    START["Processor::Run()"]
    CHECK_RUNNING{"running_.load()"}
    CHECK_CONTEXT{"context_ != nullptr"}
    GET_ROUTINE["context_->NextRoutine()"]
    CHECK_ROUTINE{"croutine available?"}
    EXEC_START["Record execute_start_time"]
    RESUME["croutine->Resume()"]
    RELEASE["croutine->Release()"]
    CLEAR_TIME["Clear execute_start_time"]
    WAIT["context_->Wait()"]
    WAIT_CTX["Wait for context binding"]
    
    START --> CHECK_RUNNING
    CHECK_RUNNING -->|true| CHECK_CONTEXT
    CHECK_RUNNING -->|false| END["Exit"]
    CHECK_CONTEXT -->|true| GET_ROUTINE
    CHECK_CONTEXT -->|false| WAIT_CTX
    GET_ROUTINE --> CHECK_ROUTINE
    CHECK_ROUTINE -->|true| EXEC_START
    CHECK_ROUTINE -->|false| CLEAR_TIME
    EXEC_START --> RESUME
    RESUME --> RELEASE
    RELEASE --> CHECK_RUNNING
    CLEAR_TIME --> WAIT
    WAIT --> CHECK_RUNNING
    WAIT_CTX --> CHECK_RUNNING
```

Each processor maintains execution snapshots through the `Snapshot` structure for monitoring and debugging:

```cpp
struct Snapshot {
  std::atomic<uint64_t> execute_start_time = {0};
  std::atomic<pid_t> processor_id = {0};
  std::string routine_name;
};
```

Sources: [cyber/scheduler/processor.cc:40-62](), [cyber/scheduler/processor.h:39-43]()

### ProcessorContext Interface

`ProcessorContext` defines the abstract interface for task scheduling contexts. Different scheduling policies implement this interface to provide their specific task selection and waiting behaviors.

```mermaid
classDiagram
    class ProcessorContext {
        <<abstract>>
        +NextRoutine() std::shared_ptr~CRoutine~
        +Wait() void
        +Shutdown() void
        #stop_ atomic~bool~
    }
    
    class ChoreographyContext {
        +NextRoutine() std::shared_ptr~CRoutine~
        +Wait() void
        +Enqueue(cr) void
        +RemoveCRoutine(crid) bool
        +Notify() void
    }
    
    class ClassicContext {
        +NextRoutine() std::shared_ptr~CRoutine~
        +Wait() void
        +static cr_group_ map~string,vector~
        +static rq_locks_ map~string,vector~
        +static Notify(group_name) void
        +static RemoveCRoutine(cr) bool
    }
    
    ProcessorContext <|-- ChoreographyContext
    ProcessorContext <|-- ClassicContext
```

Sources: [cyber/scheduler/processor_context.h:33-41](), [cyber/scheduler/policy/scheduler_choreography.cc:99-100](), [cyber/scheduler/policy/scheduler_classic.cc:99]()

## Scheduling Policies

### Choreography Scheduler

`SchedulerChoreography` implements a hybrid scheduling approach that combines dedicated choreography processors with a shared task pool. This policy is designed for deterministic real-time execution.

**Configuration Structure**:
- **Choreography Processors**: Dedicated processors for specific high-priority tasks
- **Pool Processors**: Shared processors using classic priority scheduling
- **Task Assignment**: Tasks can be pinned to specific choreography processors

**Processor Creation**:
```cpp
// Choreography processors with ChoreographyContext
for (uint32_t i = 0; i < proc_num_; i++) {
  auto proc = std::make_shared<Processor>();
  auto ctx = std::make_shared<ChoreographyContext>();
  proc->BindContext(ctx);
}

// Pool processors with ClassicContext  
for (uint32_t i = 0; i < task_pool_size_; i++) {
  auto proc = std::make_shared<Processor>();
  auto ctx = std::make_shared<ClassicContext>();
  proc->BindContext(ctx);
}
```

**Task Dispatch Logic**:
- Tasks with `processor_id < proc_num_` go to choreography processors
- Other tasks go to the priority-based pool with classic scheduling

Sources: [cyber/scheduler/policy/scheduler_choreography.cc:96-121](), [cyber/scheduler/policy/scheduler_choreography.cc:123-180]()

### Classic Scheduler

`SchedulerClassic` implements a traditional priority-based scheduling system organized by task groups. Each group can have multiple processors and priority levels.

**Task Organization**:
- Tasks are organized into named groups (e.g., "perception", "planning")
- Each group has configurable processor count and policies
- Priority-based task selection within groups

**Configuration Example**:
```cpp
// Group configuration from classic_conf
for (auto& group : classic_conf_.groups()) {
  auto& group_name = group.name();
  auto proc_num = group.processor_num();
  // Create processors for this group
}
```

Sources: [cyber/scheduler/policy/scheduler_classic.cc:84-110](), [cyber/scheduler/policy/scheduler_classic.cc:112-161]()

## Task Lifecycle Management

### Task Creation and Dispatch

Task creation follows a consistent pattern across both scheduling policies:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Sched as "Scheduler"
    participant CR as "CRoutine"
    participant Proc as "Processor"
    participant Ctx as "ProcessorContext"
    
    App->>Sched: CreateTask(func, name)
    Sched->>CR: Create CRoutine
    Sched->>Sched: DispatchTask(cr)
    Sched->>Ctx: Enqueue/Add to runqueue
    Sched->>Proc: Notify processor
    Proc->>Ctx: NextRoutine()
    Ctx-->>Proc: Return CRoutine
    Proc->>CR: Resume()
    CR->>CR: Execute function
    CR-->>Proc: Yield/Complete
    Proc->>CR: Release()
```

### Task Removal and Cleanup

Task removal involves coordinating between the scheduler's global task registry and the specific scheduling context:

1. **Lookup**: Find task by ID in `id_cr_` mapping
2. **Stop**: Mark `CRoutine` as stopped 
3. **Remove from Registry**: Remove from global `id_cr_` map
4. **Context Cleanup**: Remove from specific scheduling context (choreography queue or classic runqueue)

Sources: [cyber/scheduler/scheduler.cc:37-70](), [cyber/scheduler/policy/scheduler_choreography.cc:191-228](), [cyber/scheduler/policy/scheduler_classic.cc:193-220]()

## Configuration and Resource Management

### CPU Affinity and Scheduling Policies

Cyber RT provides extensive control over processor affinity and kernel scheduling policies:

```cpp
// Process-level CPU affinity
void ProcessLevelResourceControl() {
  std::vector<int> cpus;
  ParseCpuset(process_level_cpuset_, &cpus);
  cpu_set_t set;
  CPU_ZERO(&set);
  for (const auto cpu : cpus) {
    CPU_SET(cpu, &set);
  }
  pthread_setaffinity_np(pthread_self(), sizeof(set), &set);
}
```

**Thread Configuration Options**:
- **CPU Sets**: Pin threads to specific CPU cores
- **Scheduling Policies**: SCHED_FIFO, SCHED_RR, SCHED_OTHER
- **Priorities**: Kernel-level thread priorities
- **Affinity Types**: Range-based or specific core assignment

### Configuration File Structure

Scheduler behavior is controlled through protocol buffer configuration files:

- **Choreography Configuration**: `choreography_conf` with processor assignments and task mappings
- **Classic Configuration**: `classic_conf` with group definitions and processor pools
- **Thread Configuration**: `threads` array with per-thread CPU and priority settings

Sources: [cyber/scheduler/scheduler.cc:79-100](), [cyber/scheduler/policy/scheduler_choreography.cc:43-94](), [cyber/scheduler/policy/scheduler_classic.cc:41-82]()

## Monitoring and Diagnostics

### Execution Snapshots

The framework provides real-time execution monitoring through processor snapshots:

```cpp
void CheckSchedStatus() {
  auto now = Time::Now().ToNanosecond();
  for (auto processor : processors_) {
    auto snap = processor->ProcSnapshot();
    if (snap->execute_start_time.load()) {
      auto execute_time = (now - snap->execute_start_time.load()) / 1000000;
      // Log processor_id:routine_name:execute_time
    }
  }
}
```

**Snapshot Data**:
- `execute_start_time`: Timestamp when current task started
- `processor_id`: Processor thread ID  
- `routine_name`: Name of currently executing task

This enables detection of long-running tasks and performance analysis.

Sources: [cyber/scheduler/scheduler.cc:102-123](), [cyber/scheduler/processor.h:39-43]()

---

