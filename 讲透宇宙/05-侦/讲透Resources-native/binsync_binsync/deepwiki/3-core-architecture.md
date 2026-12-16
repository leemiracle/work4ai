<!-- source: DeepWiki mcp.deepwiki.com · repo binsync/binsync · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binsync/__init__.py](binsync/__init__.py)
- [binsync/controller.py](binsync/controller.py)
- [binsync/core/client.py](binsync/core/client.py)
- [binsync/core/scheduler.py](binsync/core/scheduler.py)
- [binsync/core/state.py](binsync/core/state.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_client.py](tests/test_client.py)
- [tests/test_state.py](tests/test_state.py)

</details>



This document provides a deep dive into BinSync's core technical components and their interactions. It covers the fundamental systems that enable collaborative reverse engineering through synchronized artifact management, Git-based version control, and multi-decompiler plugin integration.

For information about specific decompiler integrations, see [Decompiler Integration](#4). For user interface components, see [User Interface](#5). For command-line tools and installation, see [Command Line Tools](#6).

## Central Orchestrator: BSController

The `BSController` class serves as the central orchestrator for all BinSync operations, managing synchronization between decompiler interfaces, Git operations, and user interface updates.

### BSController Core Components

```mermaid
graph TB
    subgraph "BSController"
        CTRL["BSController"]
        ARTIFACT_MAPS["Artifact Mapping System"]
        CHANGE_WATCHERS["Change Watchers"]
        CALLBACKS["Callback System"]
    end
    
    subgraph "Artifact Processing"
        SET_MAP["ARTIFACT_SET_MAP"]
        GET_MAP["ARTIFACT_GET_MAP"]
        COMMIT["commit_artifact()"]
        FILL["fill_artifact()"]
    end
    
    subgraph "External Systems"
        DECI["DecompilerInterface"]
        CLIENT["Client"]
        UI["UI Callbacks"]
        SCHED["Job Schedulers"]
    end
    
    CTRL --> ARTIFACT_MAPS
    CTRL --> CHANGE_WATCHERS
    CTRL --> CALLBACKS
    
    ARTIFACT_MAPS --> SET_MAP
    ARTIFACT_MAPS --> GET_MAP
    
    CHANGE_WATCHERS --> COMMIT
    CALLBACKS --> FILL
    
    CTRL --> DECI
    CTRL --> CLIENT
    CTRL --> UI
    CTRL --> SCHED
```

The `BSController` maintains two critical mapping dictionaries that define how artifacts flow through the system:

| Artifact Type | Set Method | Get Method | Storage Location |
|---------------|------------|------------|------------------|
| `Function` | `State.set_function` | `State.get_function` | `deci.functions` |
| `FunctionHeader` | `State.set_function_header` | `State.get_function_header` | `deci.functions` |
| `StackVariable` | `State.set_stack_variable` | `State.get_stack_variable` | `deci.functions` |
| `Comment` | `State.set_comment` | `State.get_comment` | `deci.comments` |
| `GlobalVariable` | `State.set_global_var` | `State.get_global_var` | `deci.global_vars` |
| `Struct` | `State.set_struct` | `State.get_struct` | `deci.structs` |
| `Enum` | `State.set_enum` | `State.get_enum` | `deci.enums` |

Sources: [binsync/controller.py:93-121]()

### Threading and Job Management

The `BSController` uses multiple threading systems to handle concurrent operations:

```mermaid
graph LR
    subgraph "Main Thread"
        UI_THREAD["UI Thread"]
        DECI_CALLBACKS["Decompiler Callbacks"]
    end
    
    subgraph "Background Threads"
        UPDATER["user_states_update_thread"]
        PUSH_SCHED["push_job_scheduler"]
        UI_SCHED["_ui_updater_worker"]
    end
    
    subgraph "Synchronization"
        SEMAPHORE["sync_semaphore"]
        WATCHERS["artifact_change_callbacks"]
    end
    
    UI_THREAD --> PUSH_SCHED
    DECI_CALLBACKS --> PUSH_SCHED
    UPDATER --> UI_SCHED
    
    SEMAPHORE --> DECI_CALLBACKS
    WATCHERS --> SEMAPHORE
```

Sources: [binsync/controller.py:137-139](), [binsync/controller.py:359-373]()

## Client: Git Operations and State Management

The `Client` class handles all Git repository operations, state caching, and multi-user branch management through an atomic scheduling system.

### Client Architecture

```mermaid
graph TB
    subgraph "Client Core"
        CLIENT["Client"]
        SCHEDULER["Scheduler"]
        CACHE["Cache"]
        REPO_LOCK["repo_lock"]
    end
    
    subgraph "Git Operations"
        COMMIT["_commit_state()"]
        PULL["_pull()"]
        PUSH["_push()"]
        BRANCH_MGT["Branch Management"]
    end
    
    subgraph "State Management"
        MASTER_STATE["master_state"]
        USER_STATES["User States"]
        ATOMIC_OPS["@atomic_git_action"]
    end
    
    subgraph "Repository Structure"
        ROOT_BRANCH["binsync/__root__"]
        USER_BRANCHES["binsync/{username}"]
        TOML_FILES["*.toml files"]
    end
    
    CLIENT --> SCHEDULER
    CLIENT --> CACHE
    CLIENT --> REPO_LOCK
    
    SCHEDULER --> COMMIT
    SCHEDULER --> PULL
    SCHEDULER --> PUSH
    SCHEDULER --> BRANCH_MGT
    
    CACHE --> MASTER_STATE
    CACHE --> USER_STATES
    ATOMIC_OPS --> CACHE
    
    COMMIT --> ROOT_BRANCH
    COMMIT --> USER_BRANCHES
    USER_BRANCHES --> TOML_FILES
```

### Atomic Git Operations

All Git operations in the `Client` are wrapped with the `@atomic_git_action` decorator to ensure thread-safe execution and proper caching:

```mermaid
sequenceDiagram
    participant Caller
    participant atomic_git_action as "@atomic_git_action"
    participant Cache
    participant Scheduler
    participant Git as "Git Operation"
    
    Caller->>atomic_git_action: Call git operation
    atomic_git_action->>Cache: check_cache_()
    alt Cache Hit
        Cache-->>atomic_git_action: Return cached data
        atomic_git_action-->>Caller: Return result
    else Cache Miss
        atomic_git_action->>Scheduler: schedule_and_wait_job()
        Scheduler->>Git: Execute operation
        Git-->>Scheduler: Return result
        Scheduler-->>atomic_git_action: Return result
        atomic_git_action->>Cache: _set_cache()
        atomic_git_action-->>Caller: Return result
    end
```

Sources: [binsync/core/client.py:36-71](), [binsync/core/client.py:333-361]()

### Repository Branch Structure

The `Client` manages a specific Git branch structure for multi-user collaboration:

| Branch Pattern | Purpose | Example |
|----------------|---------|---------|
| `binsync/__root__` | Root metadata branch | `binsync/__root__` |
| `binsync/{username}` | User-specific branches | `binsync/alice`, `binsync/bob` |

Sources: [binsync/core/client.py:26-27](), [binsync/core/client.py:325-327]()

## State: Artifact Storage and Serialization

The `State` class manages collections of reverse engineering artifacts with automatic dirty tracking and TOML-based serialization.

### State Data Structure

```mermaid
graph TB
    subgraph "State Class"
        STATE["State"]
        USER["user: str"]
        VERSION["version: str"]
        DIRTY["_dirty: bool"]
        CLIENT_REF["client: Client"]
    end
    
    subgraph "Artifact Collections"
        FUNCTIONS["functions: Dict[int, Function]"]
        COMMENTS["comments: Dict[int, Comment]"]
        STRUCTS["structs: Dict[str, Struct]"]
        PATCHES["patches: SortedDict[int, Patch]"]
        GLOBALS["global_vars: Dict[int, GlobalVariable]"]
        ENUMS["enums: Dict[str, Enum]"]
        TYPEDEFS["typedefs: Dict[str, Typedef]"]
    end
    
    subgraph "Persistence Layer"
        METADATA["metadata.toml"]
        FUNC_FILES["functions/*.toml"]
        STRUCT_FILES["structs/*.toml"]
        OTHER_FILES["comments.toml<br/>patches.toml<br/>global_vars.toml<br/>enums.toml<br/>typedefs.toml"]
    end
    
    STATE --> USER
    STATE --> VERSION
    STATE --> DIRTY
    STATE --> CLIENT_REF
    
    STATE --> FUNCTIONS
    STATE --> COMMENTS
    STATE --> STRUCTS
    STATE --> PATCHES
    STATE --> GLOBALS
    STATE --> ENUMS
    STATE --> TYPEDEFS
    
    FUNCTIONS --> FUNC_FILES
    STRUCTS --> STRUCT_FILES
    COMMENTS --> OTHER_FILES
    PATCHES --> OTHER_FILES
    GLOBALS --> OTHER_FILES
    ENUMS --> OTHER_FILES
    TYPEDEFS --> OTHER_FILES
    
    USER --> METADATA
    VERSION --> METADATA
```

### State Decorators and Change Tracking

The `State` class uses decorators to automatically track changes and maintain dirty flags:

```mermaid
graph LR
    subgraph "Decorator Chain"
        UPDATE_DIRTY["@update_dirty_flag"]
        UPDATE_CHANGE["@update_last_change"]
        SET_METHOD["set_artifact()"]
    end
    
    subgraph "Side Effects"
        DIRTY_FLAG["state._dirty = True"]
        TIMESTAMP["artifact.last_change = now()"]
        COMMIT_MSG["state.last_commit_msg"]
    end
    
    UPDATE_DIRTY --> UPDATE_CHANGE
    UPDATE_CHANGE --> SET_METHOD
    
    SET_METHOD --> DIRTY_FLAG
    SET_METHOD --> TIMESTAMP
    SET_METHOD --> COMMIT_MSG
```

Sources: [binsync/core/state.py:57-66](), [binsync/core/state.py:68-103]()

## Scheduler: Background Job Processing

The `Scheduler` class provides prioritized job execution for Git operations and UI updates.

### Job Scheduling System

```mermaid
graph TB
    subgraph "Scheduler Components"
        SCHED["Scheduler"]
        QUEUE["PriorityQueue"]
        WORKER["Worker Thread"]
    end
    
    subgraph "Job Types"
        JOB["Job"]
        FUNCTION["function"]
        ARGS["args, kwargs"]
        EVENT["finish_event"]
    end
    
    subgraph "Priority Levels"
        FAST["SchedSpeed.FAST (1)"]
        AVERAGE["SchedSpeed.AVERAGE (2)"]
        SLOW["SchedSpeed.SLOW (3)"]
    end
    
    SCHED --> QUEUE
    SCHED --> WORKER
    
    JOB --> FUNCTION
    JOB --> ARGS
    JOB --> EVENT
    
    QUEUE --> FAST
    QUEUE --> AVERAGE
    QUEUE --> SLOW
    
    WORKER --> QUEUE
```

Sources: [binsync/core/scheduler.py:9-13](), [binsync/core/scheduler.py:20-47](), [binsync/core/scheduler.py:48-101]()

## Data Flow and Synchronization

The core architecture orchestrates data flow between decompilers, Git storage, and user interfaces through a well-defined pipeline.

### Artifact Lifecycle

```mermaid
sequenceDiagram
    participant Decompiler
    participant BSController
    participant State
    participant Client
    participant Git
    
    Note over Decompiler,Git: User modifies artifact in decompiler
    
    Decompiler->>BSController: artifact_change_callback()
    BSController->>BSController: _commit_hook_based_changes()
    BSController->>BSController: commit_artifact()
    BSController->>State: ARTIFACT_SET_MAP[type]()
    State->>State: @update_dirty_flag
    State->>State: @update_last_change
    BSController->>Client: master_state = state
    Client->>Client: Cache.queued_master_state_changes
    
    Note over Client,Git: Background commit process
    
    Client->>Client: commit_master_state()
    Client->>State: state.dump()
    Client->>Git: repo.index.commit()
    
    Note over Client,Git: Background sync process
    
    Client->>Git: _pull()
    Client->>Git: _push()
    Client->>Client: _update_cache()
```

### Multi-User Synchronization

```mermaid
sequenceDiagram
    participant User1 as "User 1 (Alice)"
    participant BSController1 as "BSController 1"
    participant Client1 as "Client 1"
    participant Git as "Git Repository"
    participant Client2 as "Client 2"
    participant BSController2 as "BSController 2"
    participant User2 as "User 2 (Bob)"
    
    User1->>BSController1: Modify function
    BSController1->>Client1: commit_artifact()
    Client1->>Git: Push to binsync/alice
    
    Note over Client2: Periodic updater_routine()
    Client2->>Git: Pull all branches
    Git-->>Client2: New changes from alice
    Client2->>BSController2: _update_ui()
    
    User2->>BSController2: fill_artifact(user="alice")
    BSController2->>Client2: get_state(user="alice")
    BSController2->>BSController2: merge_artifacts()
    BSController2->>User2: Update decompiler view
    BSController2->>Client1: commit merged changes
    Client2->>Git: Push to binsync/bob
```

Sources: [binsync/controller.py:292-335](), [binsync/controller.py:461-472](), [binsync/controller.py:534-641]()

## Plugin Integration Points

The core architecture provides standardized integration points for decompiler plugins through the `create_plugin()` function and decompiler interface system.

### Plugin Creation Flow

```mermaid
graph TB
    subgraph "Plugin Entry"
        PLUGIN_FILE["Plugin File<br/>(ida_binsync.py, plugin.json, etc.)"]
        CREATE_PLUGIN["create_plugin()"]
    end
    
    subgraph "Decompiler Detection"
        DISCOVER["DecompilerInterface.find_current_decompiler()"]
        IDA_CHECK["IDA_DECOMPILER"]
        BINJA_CHECK["BINJA_DECOMPILER"]
        ANGR_CHECK["ANGR_DECOMPILER"]
        GHIDRA_CHECK["GHIDRA_DECOMPILER"]
    end
    
    subgraph "Interface Creation"
        IDA_IF["IDABSInterface"]
        BINJA_IF["BinjaBSInterface"]
        INTERFACE["DecompilerInterface"]
    end
    
    subgraph "Core Initialization"
        BSCONTROLLER["BSController"]
        UI_COMPONENTS["GUI Components"]
    end
    
    PLUGIN_FILE --> CREATE_PLUGIN
    CREATE_PLUGIN --> DISCOVER
    
    DISCOVER --> IDA_CHECK
    DISCOVER --> BINJA_CHECK
    DISCOVER --> ANGR_CHECK
    DISCOVER --> GHIDRA_CHECK
    
    IDA_CHECK --> IDA_IF
    BINJA_CHECK --> BINJA_IF
    
    IDA_IF --> INTERFACE
    BINJA_IF --> INTERFACE
    
    INTERFACE --> BSCONTROLLER
    INTERFACE --> UI_COMPONENTS
```

Sources: [binsync/__init__.py:23-56]()

The core architecture enables BinSync's collaborative reverse engineering capabilities by providing thread-safe Git operations, automated artifact synchronization, and standardized decompiler integration points. The `BSController` orchestrates all operations while the `Client` and `State` classes handle persistence and caching, creating a robust foundation for multi-user collaboration.

---

