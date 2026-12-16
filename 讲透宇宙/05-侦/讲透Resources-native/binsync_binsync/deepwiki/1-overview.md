<!-- source: DeepWiki mcp.deepwiki.com · repo binsync/binsync · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [binsync/__init__.py](binsync/__init__.py)
- [binsync/__main__.py](binsync/__main__.py)
- [binsync/controller.py](binsync/controller.py)
- [pyproject.toml](pyproject.toml)

</details>



BinSync is a collaborative reverse engineering framework that enables multiple analysts to work simultaneously on the same binary using different decompilers while maintaining synchronized changes through Git version control. The system facilitates real-time collaboration by abstracting common reverse engineering artifacts (REAs) across decompiler platforms and automatically managing merge conflicts.

This document covers the high-level architecture, core components, and system integration patterns. For specific decompiler integration details, see [Decompiler Integration](#4). For user interface components, see [User Interface](#5). For installation and setup procedures, see [Getting Started](#2).

## System Architecture

BinSync operates as a distributed system where each analyst runs a local plugin within their preferred decompiler, all synchronized through a shared Git repository. The architecture consists of four primary layers: decompiler plugins, the core synchronization engine, data persistence, and user interfaces.

### Core Component Architecture

```mermaid
graph TB
    subgraph "Decompiler Layer"
        IDA["IDA Pro Plugin"]
        BINJA["Binary Ninja Plugin"] 
        GHIDRA["Ghidra Plugin"]
        ANGR["angr-management Plugin"]
    end
    
    subgraph "BinSync Core Engine"
        BSC["BSController"]
        CLIENT["Client"]
        STATE["State"]
        SCHED["Scheduler"]
    end
    
    subgraph "Data Persistence"
        GIT["Git Repository"]
        TOML["TOML Files"]
        BRANCHES["User Branches"]
    end
    
    subgraph "User Interface"
        CP["ControlPanel"]
        TABLES["Data Tables"]
        CONFIG["Configuration"]
        FORCE["Force Push UI"]
    end
    
    IDA --> BSC
    BINJA --> BSC
    GHIDRA --> BSC
    ANGR --> BSC
    
    BSC --> CLIENT
    BSC --> STATE
    BSC --> SCHED
    BSC --> CP
    
    CLIENT --> GIT
    STATE --> TOML
    GIT --> BRANCHES
    
    CP --> TABLES
    CP --> CONFIG
    CP --> FORCE
```

Sources: [binsync/__init__.py:23-55](), [binsync/controller.py:79-187]()

The `BSController` class serves as the central orchestrator, managing all synchronization operations and coordinating between decompiler interfaces and the Git backend. The `Client` handles Git repository operations including branch management and conflict resolution. The `State` component manages in-memory artifact storage and serialization to TOML format.

### Plugin Integration Architecture

```mermaid
graph TB
    subgraph "Plugin Entry Points"
        CREATE["create_plugin()"]
        IDA_ENTRY["ida_binsync.py"]
        BN_ENTRY["plugin.json"]
        GH_ENTRY["ghidra_binsync.py"]
        AM_ENTRY["BinsyncPlugin"]
    end
    
    subgraph "Interface Layer"
        IDA_IF["IDABSInterface"]
        BN_IF["BinjaBSInterface"]
        GH_IF["GhidraInterface"]
        AM_IF["AngrInterface"]
    end
    
    subgraph "Core Components"
        BSC_CORE["BSController"]
        DECI["DecompilerInterface"]
        LIBBS["LibBS API"]
    end
    
    IDA_ENTRY --> CREATE
    BN_ENTRY --> CREATE
    GH_ENTRY --> CREATE
    AM_ENTRY --> CREATE
    
    CREATE --> IDA_IF
    CREATE --> BN_IF
    CREATE --> GH_IF
    CREATE --> AM_IF
    
    IDA_IF --> BSC_CORE
    BN_IF --> BSC_CORE
    GH_IF --> BSC_CORE
    AM_IF --> BSC_CORE
    
    BSC_CORE --> DECI
    DECI --> LIBBS
```

Sources: [binsync/__init__.py:23-55](), [binsync/controller.py:125-187]()

The `create_plugin()` function serves as the universal entry point across all decompilers, dynamically detecting the current environment and instantiating the appropriate interface class. Each decompiler-specific interface extends the base `DecompilerInterface` from LibBS while providing BinSync-specific UI integration.

## Reverse Engineering Artifacts (REAs)

BinSync synchronizes six primary artifact types that represent the core elements of reverse engineering analysis:

| Artifact Type | Code Class | State Storage | Description |
|---------------|------------|---------------|-------------|
| Function Headers | `FunctionHeader` | `functions/` | Function names, types, arguments |
| Stack Variables | `StackVariable` | `functions/` | Local variable names and types |
| Global Variables | `GlobalVariable` | `global_vars/` | Global symbol definitions |
| Structs | `Struct` | `structs/` | Custom data structures |
| Enums | `Enum` | `enums/` | Enumeration definitions |
| Comments | `Comment` | `comments/` | Code annotations |

Sources: [binsync/controller.py:89-121](), [README.md:13-21]()

### Artifact Lifecycle and Synchronization

```mermaid
sequenceDiagram
    participant U1 as "User 1 (IDA)"
    participant BSC1 as "BSController 1"
    participant GIT as "Git Repository"
    participant BSC2 as "BSController 2"
    participant U2 as "User 2 (Binary Ninja)"
    
    U1->>BSC1: "Modify function name"
    BSC1->>BSC1: "commit_artifact()"
    BSC1->>GIT: "Push to user1 branch"
    
    Note over GIT,BSC2: "Background pull operation"
    GIT->>BSC2: "Pull user1 changes"
    BSC2->>BSC2: "fill_artifact()"
    BSC2->>U2: "Update Binary Ninja view"
    
    U2->>BSC2: "Add comment"
    BSC2->>GIT: "Push to user2 branch"
    GIT->>BSC1: "Pull user2 changes"
    BSC1->>U1: "Display new comment"
```

Sources: [binsync/controller.py:473-523](), [binsync/controller.py:534-641]()

The synchronization process operates through two primary methods: `commit_artifact()` for pushing local changes and `fill_artifact()` for integrating remote changes. The system maintains separate Git branches for each user while automatically merging compatible changes into the master state.

## State Management and Git Integration

BinSync uses a Git repository structure where each user maintains their own branch, enabling independent work with automatic conflict resolution:

```mermaid
graph LR
    subgraph "Git Repository Structure"
        ROOT["binsync/__root__"]
        U1["binsync/user1"]
        U2["binsync/user2"]
        UN["binsync/userN"]
    end
    
    subgraph "Serialization Format"
        META["metadata.toml"]
        FUNCS["functions/*.toml"]
        STRUCTS["structs/*.toml"]
        GLOBALS["global_vars.toml"]
        ENUMS["enums.toml"]
        COMMENTS["comments.toml"]
    end
    
    subgraph "State Objects"
        MASTER["Master State"]
        USER1["User1 State"]
        USER2["User2 State"]
    end
    
    ROOT --> U1
    ROOT --> U2
    ROOT --> UN
    
    U1 --> META
    U1 --> FUNCS
    U1 --> STRUCTS
    U1 --> GLOBALS
    U1 --> ENUMS
    U1 --> COMMENTS
    
    USER1 --> MASTER
    USER2 --> MASTER
```

Sources: [binsync/controller.py:21-24](), [binsync/controller.py:378-388]()

The `Client` class manages Git operations including branch creation, pushing user changes, and pulling updates from other collaborators. The `State` class handles serialization of artifacts to TOML format and maintains in-memory representations for fast access.

## Merge Strategies and Conflict Resolution

BinSync implements three merge strategies for handling conflicting changes:

| Merge Level | Code Constant | Behavior |
|-------------|---------------|----------|
| Overwrite | `MergeLevel.OVERWRITE` | Incoming changes replace existing |
| Non-Conflicting | `MergeLevel.NON_CONFLICTING` | Only merge compatible changes |
| Manual Merge | `MergeLevel.MERGE` | User-guided conflict resolution |

Sources: [binsync/controller.py:69-73](), [binsync/controller.py:1034-1061]()

The `merge_artifacts()` method implements these strategies, with non-conflicting merge as the default to preserve user work while incorporating compatible updates from collaborators.

## Background Processing and Threading

BinSync employs multiple background threads to maintain responsive user interfaces while performing Git operations:

```mermaid
graph TB
    subgraph "Threading Architecture"
        MAIN["Main UI Thread"]
        UPDATE["updater_routine()"]
        PUSH["push_job_scheduler"]
        UI_WORKER["_ui_updater_worker"]
    end
    
    subgraph "Scheduled Operations"
        PULL["Git Pull Operations"]
        COMMIT["Artifact Commits"]
        UI_UPDATE["UI Refresh"]
        SYNC["Background Sync"]
    end
    
    MAIN --> UPDATE
    MAIN --> PUSH
    MAIN --> UI_WORKER
    
    UPDATE --> PULL
    PUSH --> COMMIT
    UI_WORKER --> UI_UPDATE
    UPDATE --> SYNC
```

Sources: [binsync/controller.py:292-335](), [binsync/controller.py:359-373]()

The `updater_routine()` method runs continuously, performing periodic Git pulls and triggering UI updates. The `Scheduler` class manages push operations asynchronously to prevent blocking the user interface during Git operations.

## Installation and Plugin Distribution

BinSync provides automated installation across supported decompilers through the command-line interface:

```bash
pip3 install binsync && binsync --install
```

Sources: [binsync/__main__.py:16-17](), [README.md:32-40]()

The `BinSyncInstaller` class manages plugin stub file deployment to each decompiler's plugin directory, enabling automatic loading when the decompiler starts. The installation system supports both interactive and CLI-based deployment for automated environments.

This architecture enables seamless collaboration across heterogeneous reverse engineering environments while maintaining the familiar interface and capabilities of each analyst's preferred decompiler platform.

---

