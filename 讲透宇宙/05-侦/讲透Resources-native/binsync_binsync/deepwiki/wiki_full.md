# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [binsync/__main__.py](binsync/__main__.py)
- [binsync/installer.py](binsync/installer.py)

</details>



This document provides installation instructions, system requirements, and initial setup procedures for BinSync. It covers the basic steps needed to install BinSync across supported decompilers and begin collaborative reverse engineering work. For detailed information about the core architecture and internal components, see [Core Architecture](#3). For advanced features like AI integration, see [Advanced Features](#7).

## Overview and Requirements

BinSync is a collaborative reverse engineering tool that enables fine-grained synchronization of reverse engineering artifacts (REAs) across multiple decompilers using Git as the underlying version control system. The tool supports function headers, stack variables, structs, enums, and comments as synchronizable artifacts.

### System Requirements

| Component | Requirement |
|-----------|-------------|
| Python | >= 3.10 |
| Git | Must be installed and accessible |
| pip | >= 23.0.0 (for editable installs) |

### Supported Decompilers

| Decompiler | Minimum Version | Support Level |
|------------|----------------|---------------|
| IDA Pro | >= 8.4 (v4.10.1 for older versions) | Full |
| Binary Ninja | >= 2.4 | Full |
| angr-management | >= 9.0 | Partial |
| Ghidra | >= 10.1 | Early stage |

Sources: [README.md:44-51]()

## Installation Process

The BinSync installation follows a two-phase approach: first installing the Python package, then deploying plugins to individual decompilers.

### Installation Flow Diagram

```mermaid
flowchart TD
    START["User starts installation"]
    PIP["pip3 install binsync"]
    EXTRAS{"Need extras/AI features?"}
    PIP_EXTRAS["pip3 install binsync[extras]"]
    GHIDRA_CHECK{"Using Ghidra?"}
    PIP_GHIDRA["pip3 install binsync[ghidra]"]
    CLI_INSTALL["binsync --install"]
    INSTALLER["BinSyncInstaller"]
    INTERACTIVE{"Interactive mode?"}
    AUTO_DETECT["Auto-detect decompiler paths"]
    MANUAL_PATH["Manual path specification"]
    COPY_PLUGINS["Copy plugin stub files"]
    COMPLETE["Installation complete"]
    
    START --> PIP
    PIP --> EXTRAS
    EXTRAS -->|Yes| PIP_EXTRAS
    EXTRAS -->|No| GHIDRA_CHECK
    PIP_EXTRAS --> GHIDRA_CHECK
    GHIDRA_CHECK -->|Yes| PIP_GHIDRA
    GHIDRA_CHECK -->|No| CLI_INSTALL
    PIP_GHIDRA --> CLI_INSTALL
    CLI_INSTALL --> INSTALLER
    INSTALLER --> INTERACTIVE
    INTERACTIVE -->|Yes| AUTO_DETECT
    INTERACTIVE -->|No| MANUAL_PATH
    AUTO_DETECT --> COPY_PLUGINS
    MANUAL_PATH --> COPY_PLUGINS
    COPY_PLUGINS --> COMPLETE
```

Sources: [README.md:32-42](), [binsync/__main__.py:16-17](), [binsync/installer.py:8-16]()

### Basic Installation

The standard installation requires two commands:

```bash
pip3 install binsync
binsync --install
```

The first command installs the core BinSync package, while the second triggers the `BinSyncInstaller` class to deploy plugins to detected decompilers.

### Extended Installation Options

For specific use cases, additional installation variants are available:

```bash
# For Ghidra support
pip3 install binsync[ghidra]

# For AI features and extras
pip3 install binsync[extras]

# Combined installation
pip3 install binsync[ghidra,extras]
```

Sources: [README.md:38-39](), [binsync/__main__.py:67-108]()

## Plugin Installation Architecture

### Installation System Components

```mermaid
graph TD
    CLI["binsync --install command"]
    MAIN["__main__.main()"]
    INSTALLER["BinSyncInstaller"]
    LIBBS["LibBSPluginInstaller"]
    
    subgraph "Installation Methods"
        INSTALL_IDA["install_ida()"]
        INSTALL_BINJA["install_binja()"]
        INSTALL_GHIDRA["install_ghidra()"]
        INSTALL_ANGR["install_angr()"]
    end
    
    subgraph "File Operations"
        STUB_FILES["stub_files/ directory"]
        COPY_PLUGIN["_copy_plugin_to_path()"]
        LINK_COPY["link_or_copy()"]
    end
    
    subgraph "Target Locations"
        IDA_PLUGINS["IDA plugins directory"]
        BINJA_PLUGINS["Binary Ninja plugins directory"]
        GHIDRA_SCRIPTS["Ghidra scripts directory"]
        ANGR_PLUGINS["angr-management plugins directory"]
    end
    
    CLI --> MAIN
    MAIN --> INSTALLER
    INSTALLER --> LIBBS
    INSTALLER --> INSTALL_IDA
    INSTALLER --> INSTALL_BINJA
    INSTALLER --> INSTALL_GHIDRA
    INSTALLER --> INSTALL_ANGR
    
    INSTALL_IDA --> COPY_PLUGIN
    INSTALL_BINJA --> STUB_FILES
    INSTALL_GHIDRA --> COPY_PLUGIN
    INSTALL_ANGR --> STUB_FILES
    
    COPY_PLUGIN --> LINK_COPY
    STUB_FILES --> LINK_COPY
    
    LINK_COPY --> IDA_PLUGINS
    LINK_COPY --> BINJA_PLUGINS
    LINK_COPY --> GHIDRA_SCRIPTS
    LINK_COPY --> ANGR_PLUGINS
```

Sources: [binsync/installer.py:8-87](), [binsync/__main__.py:112-138]()

### Decompiler-Specific Installation Details

#### IDA Pro Installation
The `install_ida()` method copies `binsync_plugin.py` to the IDA plugins directory using the `_copy_plugin_to_path()` function with symlink support.

#### Binary Ninja Installation  
The `install_binja()` method creates a `binsync_plugin/` directory and copies multiple stub files including `__init__.py`, `plugin.json`, and `requirements.txt`.

#### Ghidra Installation
Similar to IDA, Ghidra installation uses `_copy_plugin_to_path()` to deploy the main plugin file.

#### angr-management Installation
The `install_angr()` method creates an `angr_binsync/` directory and copies specialized stub files including `plugin.toml` for angr-management integration.

Sources: [binsync/installer.py:55-86]()

## Non-Interactive Installation

For automated deployments, BinSync supports non-interactive installation using CLI parameters:

```bash
binsync --cli-install <decompiler> --install-path <path>
```

This mode bypasses interactive prompts and installs directly to the specified path for the target decompiler.

### CLI Installation Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI["__main__.main()"]
    participant Installer["BinSyncInstaller"]
    participant Target["Target Decompiler"]
    
    User->>CLI: "binsync --cli-install ida --install-path /path"
    CLI->>CLI: "Validate install_path exists"
    CLI->>Installer: "Create BinSyncInstaller()"
    CLI->>CLI: "Select install function based on target"
    
    alt IDA_DECOMPILER
        CLI->>Installer: "install_ida(path, interactive=False)"
    else BINJA_DECOMPILER  
        CLI->>Installer: "install_binja(path, interactive=False)"
    else GHIDRA_DECOMPILER
        CLI->>Installer: "install_ghidra(path, interactive=False)"
    else ANGR_DECOMPILER
        CLI->>Installer: "install_angr(path, interactive=False, force=True)"
    end
    
    Installer->>Target: "Deploy plugin files"
    Target-->>User: "Installation complete"
```

Sources: [binsync/__main__.py:112-137]()

## First Steps After Installation

Once installation is complete, BinSync plugins will be available in the target decompilers. The initial workflow involves:

1. **Plugin Detection**: Each decompiler will detect the installed BinSync plugin on next startup
2. **UI Integration**: The BinSync control panel becomes accessible through decompiler menus
3. **Project Setup**: Users can create or join BinSync projects through configuration dialogs
4. **Git Repository**: BinSync automatically manages Git repositories for version control

For detailed information about using the BinSync interface and setting up projects, see [User Interface](#5) and [Configuration and Setup Dialogs](#5.2).

## Verification

To verify successful installation, check that the appropriate plugin files exist in each decompiler's plugin directory:

- **IDA Pro**: `binsync_plugin.py` in IDA plugins folder
- **Binary Ninja**: `binsync_plugin/` directory with `__init__.py`, `plugin.json`, `requirements.txt`
- **Ghidra**: `binsync_plugin.py` in Ghidra scripts folder  
- **angr-management**: `angr_binsync/` directory with `__init__.py`, `plugin.toml`

The installation process creates these files as symbolic links when possible, allowing for easier updates and development workflows.

Sources: [binsync/installer.py:30-86]()

---

# Page: Core Architecture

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

# Page: BSController

# BSController

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binsync/__init__.py](binsync/__init__.py)
- [binsync/controller.py](binsync/controller.py)
- [pyproject.toml](pyproject.toml)

</details>



The BSController is the central orchestrator class that manages synchronization, artifact handling, and decompiler integration in BinSync. It serves as the main interface between decompiler plugins and the BinSync Client, coordinating Git operations, state management, and UI updates while handling multi-user collaboration workflows.

For information about the underlying Git operations and state serialization, see [Client and State Management](#3.2). For details about how BSController integrates with specific decompilers, see [Decompiler Integration](#4). For the user interface components that BSController coordinates, see [User Interface](#5).

## Core Architecture and Responsibilities

The BSController acts as the central hub that coordinates all major BinSync operations. It maintains connections to the decompiler interface, manages the Git client, and orchestrates synchronization between multiple users working on the same binary.

### BSController System Overview

```mermaid
graph TB
    subgraph "BSController Core"
        BSC["BSController"]
        CLIENT["Client<br/>(Git Operations)"]
        DECI["DecompilerInterface<br/>(libbs)"]
        STATE["State Management"]
    end
    
    subgraph "Threading Components"
        PUSH_SCHED["push_job_scheduler<br/>(Scheduler)"]
        UPDATE_THREAD["user_states_update_thread"]
        UI_UPDATER["_ui_updater_worker<br/>(BSUIScheduler)"]
        SYNC_SEM["sync_semaphore<br/>(Threading.Semaphore)"]
    end
    
    subgraph "Artifact Management"
        ARTIFACT_SET["ARTIFACT_SET_MAP"]
        ARTIFACT_GET["ARTIFACT_GET_MAP"]
        WATCHERS["CHANGE_WATCHERS"]
        DICT_MAP["artifact_dict_map"]
    end
    
    subgraph "UI Integration"
        UI_CALLBACK["ui_callback"]
        CTX_CALLBACK["ctx_change_callback"]
        PROGRESS["Progress Windows"]
    end
    
    BSC --> CLIENT
    BSC --> DECI
    BSC --> STATE
    BSC --> PUSH_SCHED
    BSC --> UPDATE_THREAD
    BSC --> UI_UPDATER
    BSC --> SYNC_SEM
    
    BSC --> ARTIFACT_SET
    BSC --> ARTIFACT_GET
    BSC --> WATCHERS
    BSC --> DICT_MAP
    
    BSC --> UI_CALLBACK
    BSC --> CTX_CALLBACK
    BSC --> PROGRESS
    
    DECI --> WATCHERS
    CLIENT --> STATE
```

Sources: [binsync/controller.py:79-187]()

### Key Class Properties and Initialization

The BSController initializes with several critical components that define its operational behavior:

| Property | Type | Purpose |
|----------|------|---------|
| `deci` | DecompilerInterface | Interface to the current decompiler (IDA, Binary Ninja, etc.) |
| `client` | Client | Handles Git operations and state management |
| `push_job_scheduler` | Scheduler | Manages background push operations |
| `sync_semaphore` | Semaphore | Prevents concurrent artifact synchronization |
| `_run_updater_threads` | bool | Controls background update thread execution |
| `merge_level` | int | Determines artifact merging strategy (OVERWRITE, NON_CONFLICTING, MERGE) |

Sources: [binsync/controller.py:125-187]()

## Artifact Management System

BSController manages various types of reverse engineering artifacts through a sophisticated mapping system that connects artifact types to their corresponding state operations.

### Artifact Type Mappings

```mermaid
graph LR
    subgraph "Artifact Types"
        FUNC["Function"]
        FUNC_HDR["FunctionHeader"]
        STACK_VAR["StackVariable"]
        COMMENT["Comment"]
        GLOBAL["GlobalVariable"]
        STRUCT["Struct"]
        ENUM["Enum"]
        TYPEDEF["Typedef"]
    end
    
    subgraph "State Operations"
        SET_FUNC["State.set_function"]
        SET_HDR["State.set_function_header"]
        SET_STACK["State.set_stack_variable"]
        SET_CMT["State.set_comment"]
        SET_GLOBAL["State.set_global_var"]
        SET_STRUCT["State.set_struct"]
        SET_ENUM["State.set_enum"]
        SET_TYPEDEF["State.set_typedef"]
    end
    
    subgraph "Decompiler Dictionaries"
        DECI_FUNC["deci.functions"]
        DECI_CMT["deci.comments"]
        DECI_GLOBAL["deci.global_vars"]
        DECI_ENUM["deci.enums"]
        DECI_TYPEDEF["deci.typedefs"]
        DECI_STRUCT["deci.structs"]
        DECI_PATCH["deci.patches"]
    end
    
    FUNC --> SET_FUNC
    FUNC_HDR --> SET_HDR
    STACK_VAR --> SET_STACK
    COMMENT --> SET_CMT
    GLOBAL --> SET_GLOBAL
    STRUCT --> SET_STRUCT
    ENUM --> SET_ENUM
    TYPEDEF --> SET_TYPEDEF
    
    FUNC --> DECI_FUNC
    COMMENT --> DECI_CMT
    GLOBAL --> DECI_GLOBAL
    ENUM --> DECI_ENUM
    TYPEDEF --> DECI_TYPEDEF
    STRUCT --> DECI_STRUCT
```

Sources: [binsync/controller.py:93-156]()

### Change Detection and Callbacks

The BSController monitors changes to artifacts in the decompiler through a callback system. When users modify artifacts, the controller automatically commits these changes to the Git repository.

```mermaid
sequenceDiagram
    participant User as "User (Decompiler)"
    participant DECI as "DecompilerInterface"
    participant BSC as "BSController"
    participant SCHED as "push_job_scheduler"
    participant CLIENT as "Client"
    
    User->>DECI: "Modify Function Name"
    DECI->>BSC: "_commit_hook_based_changes()"
    BSC->>BSC: "should_watch_artifacts()"
    alt "Watching Enabled"
        BSC->>BSC: "commit_artifact()"
        BSC->>SCHED: "schedule_job(push)"
        SCHED->>CLIENT: "commit and push to Git"
    else "Syncing in Progress"
        BSC->>BSC: "Skip callback (avoid infinite loop)"
    end
```

Sources: [binsync/controller.py:141-144, 461-472]()

## Multi-Threading and Synchronization

BSController employs a sophisticated threading model to handle background operations without blocking the decompiler's user interface.

### Threading Architecture

```mermaid
graph TB
    subgraph "Main Thread"
        MAIN["BSController Main Operations"]
        DECI_CALLBACKS["Decompiler Callbacks"]
    end
    
    subgraph "Background Threads"
        UPDATE_THREAD["user_states_update_thread<br/>(updater_routine)"]
        PUSH_THREAD["push_job_scheduler<br/>Worker Thread"]
        UI_THREAD["_ui_updater_thread<br/>(QThread)"]
    end
    
    subgraph "Synchronization"
        SYNC_SEM["sync_semaphore<br/>(size=100)"]
        JOB_QUEUE["Job Queue"]
        UI_QUEUE["UI Update Queue"]
    end
    
    MAIN --> SYNC_SEM
    DECI_CALLBACKS --> SYNC_SEM
    
    UPDATE_THREAD --> JOB_QUEUE
    UPDATE_THREAD --> UI_QUEUE
    
    PUSH_THREAD --> JOB_QUEUE
    UI_THREAD --> UI_QUEUE
    
    UPDATE_THREAD -.->|"Every reload_time seconds"| UPDATE_THREAD
    PUSH_THREAD -.->|"Process jobs"| PUSH_THREAD
    UI_THREAD -.->|"Update UI"| UI_THREAD
```

Sources: [binsync/controller.py:177-181, 292-335, 359-374]()

### Synchronization Control

The `sync_semaphore` prevents race conditions during artifact synchronization by ensuring that callbacks from the decompiler don't interfere with ongoing sync operations.

```mermaid
stateDiagram-v2
    [*] --> Watching: "start_artifact_watchers()"
    Watching --> Syncing: "fill_artifact() acquires semaphore"
    Syncing --> Watching: "Release semaphore"
    Watching --> Disabled: "stop_worker_routines()"
    
    state Watching {
        [*] --> CallbackEnabled
        CallbackEnabled --> CallbackProcessed: "User modifies artifact"
        CallbackProcessed --> CallbackEnabled: "commit_artifact()"
    }
    
    state Syncing {
        [*] --> SemaphoreAcquired
        SemaphoreAcquired --> DecompilerUpdate: "Update decompiler view"
        DecompilerUpdate --> StateCommit: "Commit to master state"
        StateCommit --> [*]
    }
```

Sources: [binsync/controller.py:228-230, 458-460, 598-624]()

## Synchronization Operations

BSController provides multiple strategies for synchronizing artifacts between users, ranging from individual artifact fills to comprehensive magic sync operations.

### Fill Operations Workflow

```mermaid
flowchart TD
    START["fill_artifact()"] --> GET_STATE["Get user state"]
    GET_STATE --> GET_ARTIFACTS["Pull artifacts from user & master"]
    GET_ARTIFACTS --> MERGE_CHECK{"do_merge?"}
    
    MERGE_CHECK -->|Yes| MERGE["merge_artifacts()"]
    MERGE_CHECK -->|No| USE_TARGET["Use target artifact"]
    
    MERGE --> TYPE_CHECK{"do_type_search?"}
    USE_TARGET --> TYPE_CHECK
    
    TYPE_CHECK -->|Yes| DISCOVER_TYPES["discover_and_sync_user_types()"]
    TYPE_CHECK -->|No| ACQUIRE_SEM["Acquire sync_semaphore"]
    
    DISCOVER_TYPES --> ACQUIRE_SEM
    ACQUIRE_SEM --> UPDATE_DECI["Update decompiler view"]
    UPDATE_DECI --> COMMIT["commit_artifact()"]
    COMMIT --> RELEASE_SEM["Release sync_semaphore"]
    RELEASE_SEM --> END["Return success"]
```

Sources: [binsync/controller.py:534-641]()

### Merge Strategies

The BSController supports three merge levels for handling conflicts between different users' changes:

| Merge Level | Constant | Behavior |
|-------------|----------|----------|
| Overwrite | `MergeLevel.OVERWRITE` | Replace existing artifact completely |
| Non-Conflicting | `MergeLevel.NON_CONFLICTING` | Merge only non-conflicting changes |
| Manual Merge | `MergeLevel.MERGE` | Manual conflict resolution (not implemented) |

Sources: [binsync/controller.py:69-73, 1034-1061]()

## State Management and Client Integration

BSController acts as a bridge between the Git-based Client and the decompiler interface, managing the flow of artifacts between local and remote states.

### State Access Patterns

```mermaid
graph LR
    subgraph "BSController API"
        GET_STATE["get_state(user, priority)"]
        PULL_ART["pull_artifact(type, identifiers)"]
        COMMIT_ART["commit_artifact(artifact)"]
    end
    
    subgraph "Client Layer"
        MASTER_STATE["client.master_state"]
        USER_STATES["client.all_states()"]
        GIT_OPS["Git push/pull operations"]
    end
    
    subgraph "State Objects"
        STATE1["State(user1)"]
        STATE2["State(user2)"]
        STATEN["State(userN)"]
    end
    
    GET_STATE --> USER_STATES
    PULL_ART --> USER_STATES
    COMMIT_ART --> MASTER_STATE
    
    USER_STATES --> STATE1
    USER_STATES --> STATE2
    USER_STATES --> STATEN
    
    MASTER_STATE --> GIT_OPS
    USER_STATES --> GIT_OPS
```

Sources: [binsync/controller.py:435-456, 473-523]()

## Configuration and Status Management

BSController maintains connection status and configuration settings that control its behavior and integration with the broader BinSync system.

### Connection Status States

```mermaid
stateDiagram-v2
    [*] --> DISCONNECTED: "Initial state"
    DISCONNECTED --> LOADING: "connect() called"
    LOADING --> CONNECTED: "Remote available & first state received"
    LOADING --> CONNECTED_NO_REMOTE: "No remote configured"
    CONNECTED --> DISCONNECTED: "Client connection lost"
    CONNECTED_NO_REMOTE --> CONNECTED: "Remote configured"
    CONNECTED_NO_REMOTE --> DISCONNECTED: "Client connection lost"
    
    note right of CONNECTED: "Green status indicator"
    note right of CONNECTED_NO_REMOTE: "Yellow status indicator"
    note right of LOADING: "Orange status indicator"
    note right of DISCONNECTED: "Red status indicator"
```

Sources: [binsync/controller.py:393-409]()

### Auto-Operation Properties

BSController exposes several properties that control automatic Git operations:

```python
# Property mappings to client settings
auto_commit_enabled -> client.commit_on_update
auto_push_enabled -> client.push_on_update  
auto_pull_enabled -> client.pull_on_update
```

Sources: [binsync/controller.py:199-223]()

## Advanced Features

### Magic Fill Operation

The `magic_fill()` method implements an intelligent synchronization strategy that automatically merges data from multiple users in a non-conflicting manner, with support for user preferences.

```mermaid
flowchart TD
    START["magic_fill(preference_user)"] --> GATHER["Gather all user states"]
    GATHER --> REORDER["Reorder users (preference first)"]
    REORDER --> ARTIFACT_LOOP["For each artifact type"]
    
    ARTIFACT_LOOP --> FIND_CHANGED["Find changed artifacts across users"]
    FIND_CHANGED --> MERGE_LOOP["For each changed artifact"]
    
    MERGE_LOOP --> GET_PREF["Get preference user artifact"]
    GET_PREF --> MERGE_OTHERS["Merge artifacts from other users"]
    MERGE_OTHERS --> FILL["Fill merged artifact"]
    FILL --> NEXT_ARTIFACT{"More artifacts?"}
    
    NEXT_ARTIFACT -->|Yes| MERGE_LOOP
    NEXT_ARTIFACT -->|No| NEXT_TYPE{"More types?"}
    NEXT_TYPE -->|Yes| ARTIFACT_LOOP
    NEXT_TYPE -->|No| COMPLETE["Magic fill complete"]
```

Sources: [binsync/controller.py:738-816]()

### Safe Sync Feature

The `safe_sync_all()` method provides automatic synchronization of function names and comments based on readability scoring and change frequency analysis.

Sources: [binsync/controller.py:818-904, 924-949]()

## Integration Points

BSController integrates with several other BinSync components through well-defined interfaces:

- **Decompiler Plugins**: Through the `deci` DecompilerInterface property
- **Git Client**: Through the `client` property for repository operations  
- **UI Components**: Through `ui_callback` and `ctx_change_callback` functions
- **Configuration**: Through `BinSyncBSConfig` loading and management
- **Background Processing**: Through `Scheduler` and threading components

Sources: [binsync/controller.py:131-134, 158-162, 1198-1213]()

---

# Page: Client and State Management

# Client and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binsync/core/client.py](binsync/core/client.py)
- [binsync/core/scheduler.py](binsync/core/scheduler.py)
- [binsync/core/state.py](binsync/core/state.py)
- [tests/test_client.py](tests/test_client.py)
- [tests/test_state.py](tests/test_state.py)

</details>



This document covers the low-level Git repository operations, state serialization, and multi-user synchronization mechanisms that form the foundation of BinSync's collaborative features. The `Client` class handles all Git operations and branch management, while the `State` class manages artifact storage and TOML serialization. For higher-level coordination and decompiler integration, see [BSController](#3.1).

## Client Architecture

The `Client` class serves as BinSync's Git backend, providing atomic operations for repository management, branch coordination, and remote synchronization. It uses a background scheduler to handle potentially slow Git operations without blocking the UI.

```mermaid
graph TB
    subgraph "Client Core"
        Client["Client<br/>binsync/core/client.py"]
        Scheduler["Scheduler<br/>binsync/core/scheduler.py"]
        Cache["Cache<br/>binsync/core/cache.py"]
    end
    
    subgraph "Git Operations"
        AtomicDecorator["@atomic_git_action<br/>Decorator"]
        GitOps["Git Operations<br/>pull/push/commit"]
        BranchMgmt["Branch Management<br/>user branches"]
    end
    
    subgraph "State Management"
        MasterState["master_state<br/>Property"]
        StateCache["State Caching<br/>per-user states"]
        StateSerialization["State Serialization<br/>TOML files"]
    end
    
    subgraph "Repository Structure"
        RootBranch["binsync/__root__<br/>Base branch"]
        UserBranches["binsync/user1<br/>binsync/user2<br/>User branches"]
        RemoteSync["Remote Sync<br/>SSH/HTTPS"]
    end
    
    Client --> Scheduler
    Client --> Cache
    Client --> AtomicDecorator
    AtomicDecorator --> GitOps
    GitOps --> BranchMgmt
    Client --> MasterState
    MasterState --> StateCache
    StateCache --> StateSerialization
    BranchMgmt --> RootBranch
    BranchMgmt --> UserBranches
    GitOps --> RemoteSync
```

**Sources:** [binsync/core/client.py:73-155](), [binsync/core/scheduler.py:48-101]()

### Atomic Git Operations

All Git operations are protected by the `@atomic_git_action` decorator, which ensures thread-safe execution through the scheduler and provides caching capabilities.

```mermaid
sequenceDiagram
    participant UI as "UI Thread"
    participant Client as "Client"
    participant Cache as "Cache"
    participant Scheduler as "Scheduler"
    participant Git as "Git Repository"
    
    UI->>Client: "get_state(user='user1')"
    Client->>Cache: "check_cache_(get_state, user='user1')"
    
    alt Cache Hit
        Cache-->>Client: "cached_state"
        Client-->>UI: "return cached_state"
    else Cache Miss
        Client->>Scheduler: "schedule_and_wait_job(Job(get_state))"
        Scheduler->>Git: "parse_state_from_commit()"
        Git-->>Scheduler: "state_data"
        Scheduler-->>Client: "new_state"
        Client->>Cache: "_set_cache(get_state, new_state)"
        Client-->>UI: "return new_state"
    end
```

**Sources:** [binsync/core/client.py:36-70](), [binsync/core/client.py:333-361]()

### Repository Initialization

The `Client` supports multiple initialization patterns for both local and remote repositories:

| Scenario | Parameters | Behavior |
|----------|------------|----------|
| Clone existing remote | `remote_url`, `init_repo=False` | Clone and verify `binsync/__root__` branch exists |
| Initialize new remote | `remote_url`, `init_repo=True` | Clone and create initial BinSync structure |
| Use existing local | `repo_root` only | Validate existing BinSync repository |
| Initialize new local | `repo_root`, `init_repo=True` | Create new local Git repo with BinSync structure |

**Sources:** [binsync/core/client.py:212-285]()

## State Management

The `State` class represents a snapshot of reverse engineering artifacts for a specific user at a particular point in time. States are serialized to TOML files and stored in Git for version control and collaboration.

```mermaid
graph LR
    subgraph "State Class Structure"
        State["State<br/>binsync/core/state.py"]
        
        subgraph "Artifact Collections"
            Functions["functions: Dict[int, Function]"]
            Comments["comments: Dict[int, Comment]"]
            Structs["structs: Dict[str, Struct]"]
            GlobalVars["global_vars: Dict[int, GlobalVariable]"]
            Enums["enums: Dict[str, Enum]"]
            Patches["patches: SortedDict[int, Patch]"]
            Typedefs["typedefs: Dict[str, Typedef]"]
        end
        
        subgraph "Metadata"
            User["user: str"]
            Version["version: str"]
            LastPush["last_push_time: datetime"]
            Dirty["_dirty: bool"]
        end
    end
    
    subgraph "Serialization"
        MetadataToml["metadata.toml"]
        FunctionFiles["functions/00400080.toml<br/>functions/00401000.toml"]
        StructFiles["structs/my_struct.toml<br/>structs/another_struct.toml"]
        ArtifactFiles["comments.toml<br/>patches.toml<br/>global_vars.toml<br/>enums.toml<br/>typedefs.toml"]
    end
    
    State --> Functions
    State --> Comments
    State --> Structs
    State --> GlobalVars
    State --> Enums
    State --> Patches
    State --> Typedefs
    State --> User
    State --> Version
    State --> LastPush
    State --> Dirty
    
    Functions --> FunctionFiles
    Structs --> StructFiles
    Comments --> ArtifactFiles
    User --> MetadataToml
    Version --> MetadataToml
```

**Sources:** [binsync/core/state.py:164-192](), [binsync/core/state.py:267-315]()

### State Serialization Format

States are serialized using a directory structure within each user's Git branch:

```
binsync/user1/
├── metadata.toml          # User info, version, timestamps
├── functions/
│   ├── 00400080.toml     # Function at 0x400080
│   └── 00401000.toml     # Function at 0x401000
├── structs/
│   ├── my_struct.toml    # Struct definitions
│   └── safe_name_.toml   # Sanitized struct names
├── comments.toml         # All comments
├── patches.toml          # Binary patches
├── global_vars.toml      # Global variables
├── enums.toml           # Enum definitions
└── typedefs.toml        # Type definitions
```

**Sources:** [binsync/core/state.py:267-315](), [binsync/core/state.py:49-54]()

### Dirty State Tracking

The state system tracks modifications through decorators that automatically set dirty flags and update timestamps:

```mermaid
graph TD
    UserAction["User Modifies Artifact"]
    
    subgraph "Decorator Chain"
        UpdateLastChange["@update_last_change<br/>Sets artifact.last_change"]
        UpdateDirtyFlag["@update_dirty_flag<br/>Sets state._dirty = True"]
    end
    
    subgraph "State Changes"
        SetMethod["set_function_header()<br/>set_struct()<br/>set_comment()"]
        DirtyCheck["Returns True if changed"]
        CommitMsg["Updates state.last_commit_msg"]
    end
    
    UserAction --> UpdateLastChange
    UpdateLastChange --> UpdateDirtyFlag
    UpdateDirtyFlag --> SetMethod
    SetMethod --> DirtyCheck
    DirtyCheck --> CommitMsg
```

**Sources:** [binsync/core/state.py:57-102](), [binsync/core/state.py:372-389]()

## Caching System

The `Cache` class provides thread-safe caching for states and users to minimize expensive Git operations. It uses commit hashes to invalidate stale cache entries.

| Cache Type | Key | Purpose |
|------------|-----|---------|
| State Cache | `(user, commit_hash)` | Avoid re-parsing TOML files |
| User Cache | `branch_set` | Cache user metadata from branches |
| Master State Queue | `queued_master_state_changes` | Buffer pending commits |

**Sources:** [binsync/core/client.py:848-888](), [binsync/core/client.py:135-155]()

## Background Synchronization

The `Scheduler` class manages background Git operations to prevent UI blocking during potentially slow network operations.

```mermaid
graph TB
    subgraph "Scheduler Architecture"
        MainThread["Main Thread<br/>UI Operations"]
        WorkerThread["Worker Thread<br/>Git Operations"]
        JobQueue["PriorityQueue<br/>Ordered by SchedSpeed"]
    end
    
    subgraph "Job Execution"
        Job["Job Class<br/>function + args"]
        Execute["job.execute()"]
        Event["threading.Event<br/>finish_event"]
    end
    
    subgraph "Priority Levels"
        Fast["SchedSpeed.FAST = 1<br/>Critical operations"]
        Average["SchedSpeed.AVERAGE = 2<br/>Normal sync"]
        Slow["SchedSpeed.SLOW = 3<br/>Background tasks"]
    end
    
    MainThread -->|"schedule_and_wait_job()"| JobQueue
    JobQueue -->|"priority order"| WorkerThread
    WorkerThread --> Job
    Job --> Execute
    Execute --> Event
    Event -->|"notify completion"| MainThread
    
    Fast --> JobQueue
    Average --> JobQueue
    Slow --> JobQueue
```

**Sources:** [binsync/core/scheduler.py:9-101](), [binsync/core/client.py:59-68]()

## Multi-User Branch Management

BinSync uses a specific Git branching strategy to enable multi-user collaboration while maintaining isolation between users.

### Branch Structure

```mermaid
graph TD
    subgraph "Git Repository"
        Root["binsync/__root__<br/>Base branch with binary_hash"]
        
        subgraph "User Branches"
            User1["binsync/user1<br/>User 1's artifacts"]
            User2["binsync/user2<br/>User 2's artifacts"]
            UserN["binsync/userN<br/>User N's artifacts"]
        end
        
        subgraph "Remote Tracking"
            OriginRoot["origin/binsync/__root__"]
            OriginUser1["origin/binsync/user1"]
            OriginUser2["origin/binsync/user2"]
        end
    end
    
    Root -.->|"base for"| User1
    Root -.->|"base for"| User2
    Root -.->|"base for"| UserN
    
    User1 -->|"push"| OriginUser1
    User2 -->|"push"| OriginUser2
    Root -->|"push"| OriginRoot
    
    OriginUser1 -.->|"pull"| User1
    OriginUser2 -.->|"pull"| User2
```

**Sources:** [binsync/core/client.py:26-27](), [binsync/core/client.py:196-210]()

### Synchronization Flow

The client performs regular pull/push operations to synchronize with remote users:

1. **Commit Phase**: Dirty states are committed to the user's branch
2. **Pull Phase**: Remote branches are fetched and merged
3. **Push Phase**: Local changes are pushed to remote
4. **Cache Update**: Local caches are invalidated based on new commits

**Sources:** [binsync/core/client.py:479-501](), [binsync/core/client.py:538-578]()

### Branch Discovery and Localization

The client automatically discovers remote user branches and creates local tracking branches:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Remote as "Remote Repository"
    participant Local as "Local Repository"
    
    Client->>Remote: "fetch all refs"
    Remote-->>Client: "origin/binsync/user1<br/>origin/binsync/user2"
    
    loop For each remote branch
        Client->>Local: "check if local branch exists"
        
        alt Local branch missing
            Client->>Local: "git checkout --track origin/binsync/userX"
            Local-->>Client: "created local tracking branch"
        else Local branch exists
            Client->>Local: "merge remote changes"
        end
    end
    
    Client->>Client: "_update_cache()"
```

**Sources:** [binsync/core/client.py:605-642](), [binsync/core/client.py:742-759]()

---

# Page: Decompiler Integration

# Decompiler Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [binsync/__init__.py](binsync/__init__.py)
- [binsync/controller.py](binsync/controller.py)
- [binsync/stub_files/plugin.json](binsync/stub_files/plugin.json)
- [binsync/stub_files/requirements.txt](binsync/stub_files/requirements.txt)
- [pyproject.toml](pyproject.toml)

</details>



This document describes how BinSync integrates with multiple reverse engineering tools through a unified plugin architecture. It covers the plugin detection system, decompiler-specific implementations, and the installation process that enables cross-decompiler collaboration.

For information about the core synchronization engine that these plugins connect to, see [BSController](#3.1). For details about the user interface components provided by these plugins, see [User Interface](#5).

## Plugin Architecture Overview

BinSync uses a multi-layered architecture to support different decompilers through a common interface. The system automatically detects the current decompiler environment and instantiates the appropriate plugin components.

### Plugin Creation Flow

```mermaid
flowchart TD
    ENTRY["Plugin Entry Point<br/>(decompiler-specific)"] --> CREATE["create_plugin()"]
    CREATE --> DETECT["DecompilerInterface.find_current_decompiler()"]
    DETECT --> IDA_CHECK{"IDA_DECOMPILER?"}
    DETECT --> BINJA_CHECK{"BINJA_DECOMPILER?"}
    DETECT --> ANGR_CHECK{"ANGR_DECOMPILER?"}
    DETECT --> GHIDRA_CHECK{"GHIDRA_DECOMPILER?"}
    
    IDA_CHECK -->|Yes| IDA_IF["IDABSInterface"]
    BINJA_CHECK -->|Yes| BINJA_IF["BinjaBSInterface"]
    ANGR_CHECK -->|Yes| ANGR_IF["deci_cls = None"]
    GHIDRA_CHECK -->|Yes| GHIDRA_IF["deci_cls = None"]
    
    IDA_IF --> PLUGIN_INIT["deci_cls(plugin_name='BinSync', init_plugin=True)"]
    BINJA_IF --> PLUGIN_INIT
    ANGR_IF --> PLUGIN_INIT
    GHIDRA_IF --> PLUGIN_INIT
    
    PLUGIN_INIT --> GUI_PLUGIN["return deci.gui_plugin"]
```

The `create_plugin()` function serves as the universal entry point for all decompiler plugins. It performs runtime detection of the current decompiler environment and instantiates the appropriate interface class.

Sources: [binsync/__init__.py:23-56]()

### Decompiler Detection System

The plugin system relies on the libbs library for decompiler detection, which identifies the current runtime environment and returns constants like `IDA_DECOMPILER`, `BINJA_DECOMPILER`, `ANGR_DECOMPILER`, or `GHIDRA_DECOMPILER`.

```mermaid
graph TB
    LIBBS["libbs.api.DecompilerInterface"] --> DETECT["find_current_decompiler()"]
    DETECT --> IDA["IDA_DECOMPILER"]
    DETECT --> BINJA["BINJA_DECOMPILER"] 
    DETECT --> ANGR["ANGR_DECOMPILER"]
    DETECT --> GHIDRA["GHIDRA_DECOMPILER"]
    
    IDA --> IDA_OVERRIDE["binsync.interface_overrides.ida.IDABSInterface"]
    BINJA --> BINJA_OVERRIDE["binsync.interface_overrides.binja.BinjaBSInterface"]
    ANGR --> ANGR_NATIVE["Native angr integration"]
    GHIDRA --> GHIDRA_NATIVE["Native Ghidra integration"]
```

Sources: [binsync/__init__.py:24-43]()

## Interface Overrides and Specialization

BinSync provides specialized interface classes that extend the base libbs functionality with BinSync-specific features for supported decompilers.

### IDA Pro Integration

For IDA Pro, BinSync uses `IDABSInterface` which extends the base IDA interface with additional UI components and synchronization features.

```mermaid
classDiagram
    DecompilerInterface <|-- IDAInterface
    IDAInterface <|-- IDABSInterface
    
    class DecompilerInterface {
        +find_current_decompiler()
        +artifact_change_callbacks
        +start_artifact_watchers()
    }
    
    class IDABSInterface {
        +plugin_name: "BinSync"
        +init_plugin: True
        +gui_init_args
        +gui_init_kwargs
        +gui_plugin
    }
```

The IDA integration creates a plugin instance with specific initialization parameters that configure the BinSync control panel within the IDA Pro interface.

Sources: [binsync/__init__.py:29-31](), [binsync/__init__.py:48-55]()

### Binary Ninja Integration

Binary Ninja uses `BinjaBSInterface` for its integration, following a similar pattern to IDA Pro but with Binary Ninja-specific adaptations.

Sources: [binsync/__init__.py:32-34]()

### angr-management Integration

The angr-management integration is handled differently since BinSync is shipped directly within angr-management. The `deci_cls` is set to `None` for this case, indicating native integration rather than plugin-based installation.

Sources: [binsync/__init__.py:36-38]()

### Ghidra Integration

Like angr-management, Ghidra uses a native integration approach with `deci_cls` set to `None`.

Sources: [binsync/__init__.py:39-41]()

## Plugin Distribution and Metadata

### Binary Ninja Plugin Metadata

Binary Ninja plugins are distributed through a JSON metadata file that defines plugin properties, compatibility, and installation instructions.

| Property | Value |
|----------|-------|
| Name | BinSync |
| Type | sync |
| API | python3 |
| Platforms | Darwin, Linux, Windows |
| Minimum Version | 1200 |
| Version | 5.4.3 |

The plugin metadata specifies cross-platform support and provides platform-specific installation instructions that direct users to install through the Binary Ninja Plugin Manager.

Sources: [binsync/stub_files/plugin.json:1-21]()

### Package Dependencies

BinSync's decompiler integration relies on several key dependencies managed through the project configuration:

```toml
dependencies = [
    "libbs>=2.14.1",  # Core decompiler interfaces
    "PySide6-Essentials>=6.4.2,!=6.7.0",  # GUI components (Ghidra)
]
```

The `libbs` library provides the foundational decompiler interface abstractions, while `PySide6-Essentials` is specifically required for Ghidra integration due to its Qt-based UI components.

Sources: [pyproject.toml:25](), [pyproject.toml:40-42]()

## Controller Integration

### Artifact Change Monitoring

The decompiler integration establishes artifact change callbacks that automatically trigger synchronization when users modify reverse engineering artifacts within the decompiler.

```mermaid
sequenceDiagram
    participant USER as "User in Decompiler"
    participant DECI as "DecompilerInterface"
    participant BSC as "BSController"
    participant CLIENT as "Client"
    
    USER->>DECI: "Modify Function/Comment/etc"
    DECI->>BSC: "artifact_change_callback"
    BSC->>BSC: "_commit_hook_based_changes()"
    BSC->>BSC: "should_watch_artifacts()"
    BSC->>BSC: "commit_artifact()"
    BSC->>CLIENT: "Update master state"
```

The BSController sets up change watchers for specific artifact types including `FunctionHeader`, `StackVariable`, `Comment`, `GlobalVariable`, `Enum`, `Struct`, and `Typedef`.

Sources: [binsync/controller.py:89-91](), [binsync/controller.py:141-144]()

### Artifact Dictionary Mapping

The controller maintains mappings between artifact types and their corresponding decompiler interface dictionaries:

```python
artifact_dict_map = {
    Function: self.deci.functions,
    Comment: self.deci.comments,
    GlobalVariable: self.deci.global_vars,
    Enum: self.deci.enums,
    Typedef: self.deci.typedefs,
    Struct: self.deci.structs,
    Patch: self.deci.patches
}
```

This mapping enables the controller to directly update decompiler artifacts during synchronization operations.

Sources: [binsync/controller.py:147-155]()

## Installation System

### Cross-Platform Distribution

BinSync plugins are distributed through a unified installation system that places plugin stub files in the appropriate decompiler directories. The installation process includes stub files for multiple decompilers and handles platform-specific requirements.

The MANIFEST.in file ensures that all necessary plugin files are included in the distribution package:

```
recursive-include binsync/stub_files *.png *.json *.toml *.txt *.md
```

Sources: [MANIFEST.in:3]()

### Plugin Requirements

Each decompiler plugin maintains a minimal requirements file that specifies the BinSync version dependency:

```
binsync>=4.6.0
```

This ensures that decompiler-specific plugin stubs always have access to compatible BinSync functionality.

Sources: [binsync/stub_files/requirements.txt:1]()

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [binsync/__init__.py](binsync/__init__.py)
- [binsync/controller.py](binsync/controller.py)
- [binsync/stub_files/plugin.json](binsync/stub_files/plugin.json)
- [binsync/stub_files/requirements.txt](binsync/stub_files/requirements.txt)
- [pyproject.toml](pyproject.toml)

</details>



This document covers BinSync's plugin system design, which enables integration across multiple reverse engineering tools. The architecture provides dynamic decompiler detection, standardized plugin installation, and decompiler-specific interface overrides. For specific decompiler implementations, see [IDA Pro Integration](#4.2), [Binary Ninja Integration](#4.3), and [angr-management Integration](#4.4).

## Plugin Entry Point System

BinSync uses a unified entry point that dynamically detects the current decompiler environment and instantiates the appropriate interface. The `create_plugin()` function serves as the central orchestrator for all decompiler integrations.

### Plugin Creation Flow

```mermaid
flowchart TD
    START["create_plugin() called"] --> DETECT["DecompilerInterface.find_current_decompiler()"]
    
    DETECT --> IDA_CHECK{{"current_decompiler == IDA_DECOMPILER"}}
    DETECT --> BINJA_CHECK{{"current_decompiler == BINJA_DECOMPILER"}}
    DETECT --> ANGR_CHECK{{"current_decompiler == ANGR_DECOMPILER"}}
    DETECT --> GHIDRA_CHECK{{"current_decompiler == GHIDRA_DECOMPILER"}}
    
    IDA_CHECK -->|"True"| IDA_IMPORT["from binsync.interface_overrides.ida import IDABSInterface"]
    BINJA_CHECK -->|"True"| BINJA_IMPORT["from binsync.interface_overrides.binja import BinjaBSInterface"]
    ANGR_CHECK -->|"True"| ANGR_SPECIAL["deci_cls = None (special case)"]
    GHIDRA_CHECK -->|"True"| GHIDRA_PASS["deci_cls = None (pass)"]
    
    IDA_IMPORT --> IDA_CREATE["deci_cls = IDABSInterface"]
    BINJA_IMPORT --> BINJA_CREATE["deci_cls = BinjaBSInterface"]
    
    IDA_CREATE --> INSTANTIATE["deci_cls(plugin_name='BinSync', init_plugin=True, ...)"]
    BINJA_CREATE --> INSTANTIATE
    ANGR_SPECIAL --> RETURN_NONE["return None"]
    GHIDRA_PASS --> RETURN_NONE
    
    INSTANTIATE --> RETURN_GUI["return deci.gui_plugin"]
    
    DETECT --> ERROR_CHECK{{"Unknown decompiler"}}
    ERROR_CHECK -->|"True"| RAISE_ERROR["raise ValueError(f'Unknown decompiler {current_decompiler}')"]
```

Sources: [binsync/__init__.py:23-56]()

### Decompiler Detection Constants

The system relies on constants from the `libbs` library to identify decompilers:

| Constant | Decompiler | Interface Override |
|----------|------------|-------------------|
| `IDA_DECOMPILER` | IDA Pro | `IDABSInterface` |
| `BINJA_DECOMPILER` | Binary Ninja | `BinjaBSInterface` |
| `ANGR_DECOMPILER` | angr-management | None (special case) |
| `GHIDRA_DECOMPILER` | Ghidra | None (pass through) |

Sources: [binsync/__init__.py:25](), [binsync/__init__.py:29-42]()

## Plugin Installation Architecture

BinSync provides a CLI-based installation system that deploys stub files to each decompiler's plugin directory. The installation process uses decompiler-specific paths and configuration files.

### Installation System Components

```mermaid
flowchart LR
    CLI["binsync CLI"] --> INSTALLER["BinSyncInstaller"]
    
    INSTALLER --> STUB_FILES["binsync/stub_files/"]
    
    STUB_FILES --> BN_JSON["plugin.json (Binary Ninja)"]
    STUB_FILES --> REQUIREMENTS["requirements.txt"]
    STUB_FILES --> OTHER_STUBS["Other decompiler stubs"]
    
    BN_JSON --> BN_MANAGER["Binary Ninja Plugin Manager"]
    REQUIREMENTS --> PIP_INSTALL["pip install binsync"]
    OTHER_STUBS --> DECOMPILER_DIRS["Decompiler plugin directories"]
    
    BN_MANAGER --> LOAD_PLUGIN["Load BinSync plugin"]
    PIP_INSTALL --> LOAD_PLUGIN
    DECOMPILER_DIRS --> LOAD_PLUGIN
    
    LOAD_PLUGIN --> CREATE_PLUGIN["create_plugin() entry point"]
```

Sources: [pyproject.toml:47-48](), [binsync/stub_files/plugin.json:1-21](), [binsync/stub_files/requirements.txt:1]()

### Binary Ninja Plugin Metadata

The Binary Ninja integration uses a standardized `plugin.json` metadata file:

```json
{
    "pluginmetadataversion": 2,
    "name": "BinSync",
    "type": ["sync"],
    "api": ["python3"],
    "platforms": ["Darwin", "Linux", "Windows"],
    "version": "5.4.3",
    "minimumbinaryninjaversion": 1200
}
```

Sources: [binsync/stub_files/plugin.json:1-21]()

## Interface Override System

BinSync extends the base `DecompilerInterface` from `libbs` with decompiler-specific overrides that provide enhanced functionality and UI integration.

### Interface Hierarchy

```mermaid
classDiagram
    class DecompilerInterface {
        +find_current_decompiler()
        +plugin_name
        +init_plugin
        +gui_plugin
    }
    
    class IDABSInterface {
        +gui_init_args
        +gui_init_kwargs
        +enhanced_ida_features()
    }
    
    class BinjaBSInterface {
        +binja_specific_ui()
        +binary_ninja_integration()
    }
    
    DecompilerInterface <|-- IDABSInterface
    DecompilerInterface <|-- BinjaBSInterface
    
    class BSController {
        +decompiler_interface
        +deci
        +artifact_change_callbacks
    }
    
    IDABSInterface --> BSController : "creates"
    BinjaBSInterface --> BSController : "creates"
    
    note for IDABSInterface "from binsync.interface_overrides.ida"
    note for BinjaBSInterface "from binsync.interface_overrides.binja"
```

Sources: [binsync/__init__.py:30-31](), [binsync/__init__.py:33-34](), [binsync/controller.py:125-134]()

### Plugin Instantiation Process

The interface override classes are instantiated with specific parameters that enable BinSync functionality:

```mermaid
sequenceDiagram
    participant CP as "create_plugin()"
    participant DC as "Decompiler Detection"
    participant IF as "Interface Override"
    participant BS as "BSController"
    participant UI as "GUI Plugin"
    
    CP->>DC: DecompilerInterface.find_current_decompiler()
    DC-->>CP: decompiler_type
    
    CP->>IF: Import appropriate override class
    IF-->>CP: deci_cls (IDABSInterface/BinjaBSInterface)
    
    CP->>IF: deci_cls(plugin_name="BinSync", init_plugin=True, gui_init_args=args, gui_init_kwargs=kwargs)
    IF->>BS: Create BSController with interface
    IF->>UI: Initialize GUI components
    IF-->>CP: deci instance
    
    CP-->>UI: return deci.gui_plugin
```

Sources: [binsync/__init__.py:48-55]()

## Package Distribution and CLI Integration

BinSync is distributed as a Python package with both programmatic API access and command-line tools for installation and management.

### Package Structure

The `pyproject.toml` configuration defines the package structure and entry points:

- **Main Package**: `binsync` with dynamic versioning
- **CLI Entry Point**: `binsync = "binsync.__main__:main"`
- **Dependencies**: Core dependencies include `libbs>=2.14.1`, `GitPython`, `toml`
- **Optional Dependencies**: Platform-specific packages like `PySide6-Essentials` for Ghidra

Sources: [pyproject.toml:6](), [pyproject.toml:47-48](), [pyproject.toml:25-27](), [pyproject.toml:40-45]()

### Manifest and Distribution Files

The `MANIFEST.in` configuration ensures stub files are included in the distributed package:

```
include LICENSE
include README.md
recursive-include binsync/stub_files *.png *.json *.toml *.txt *.md
```

Sources: [MANIFEST.in:1-3]()

---

# Page: IDA Pro Integration

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binsync/configuration.py](binsync/configuration.py)
- [binsync/interface_overrides/ida.py](binsync/interface_overrides/ida.py)
- [binsync/ui/config_dialog.py](binsync/ui/config_dialog.py)
- [binsync/ui/panel_tabs/util_panel.py](binsync/ui/panel_tabs/util_panel.py)
- [binsync/ui/utils.py](binsync/ui/utils.py)

</details>



This document covers BinSync's integration with IDA Pro, including the plugin architecture, UI components, and decompiler interface implementation. For information about the general plugin architecture patterns shared across all decompilers, see [Plugin Architecture](#4.1). For details about the main control panel UI that appears within IDA Pro, see [Control Panel](#5.1).

## Plugin Entry Point and Architecture

BinSync integrates with IDA Pro through a plugin system that extends IDA's native plugin framework. The integration consists of several key components that work together to provide seamless synchronization capabilities within the IDA Pro environment.

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDA_PLUGIN["BinsyncPlugin<br/>(idaapi.PLUGIN_FIX)"]
        IDA_INTERFACE["IDABSInterface<br/>(extends IDAInterface)"]
        GENERIC_BASE["GenericIDAPlugin<br/>(from libbs)"]
    end
    
    subgraph "BinSync Core"
        CONTROLLER["BSController<br/>(Central Orchestrator)"]
        CONFIG_DIALOG["ConfigureBSDialog<br/>(Project Setup)"]
        CONTROL_PANEL["ControlPanel<br/>(Main UI)"]
    end
    
    subgraph "IDA UI Integration"
        WRAPPER["ControlPanelViewWrapper<br/>(Widget Container)"]
        ACTION_HANDLER["AlwaysActiveAction<br/>(Menu Integration)"]
        HOTKEY_HOOK["IdaHotkeyHook<br/>(Keyboard Events)"]
    end
    
    subgraph "IDA API Integration"
        WIDGET_API["idaapi.create_empty_widget()"]
        DOCK_API["idaapi.set_dock_pos()"]
        MENU_API["idaapi.attach_action_to_menu()"]
        HEXRAYS_API["ida_hexrays.open_pseudocode()"]
    end
    
    IDA_PLUGIN --> GENERIC_BASE
    IDA_PLUGIN --> CONTROLLER
    IDA_PLUGIN --> CONFIG_DIALOG
    IDA_PLUGIN --> CONTROL_PANEL
    
    IDA_INTERFACE --> IDA_PLUGIN
    
    WRAPPER --> WIDGET_API
    WRAPPER --> DOCK_API
    ACTION_HANDLER --> MENU_API
    IDA_PLUGIN --> HEXRAYS_API
    
    IDA_PLUGIN --> WRAPPER
    IDA_PLUGIN --> ACTION_HANDLER
    CONFIG_DIALOG --> HOTKEY_HOOK
```

**Sources:** [binsync/interface_overrides/ida.py:102-220]()

The `BinsyncPlugin` class serves as the main entry point, implementing IDA's plugin interface with the following key properties:

| Property | Value | Purpose |
|----------|-------|---------|
| `flags` | `idaapi.PLUGIN_FIX` | Ensures plugin stays loaded |
| `wanted_name` | "BinSync: Configure..." | Menu item text |
| `wanted_hotkey` | "Ctrl-Shift-B" | Keyboard shortcut |
| `comment` | "Syncing user changes between decompilers" | Plugin description |

**Sources:** [binsync/interface_overrides/ida.py:106-111]()

## Core Plugin Implementation

The `BinsyncPlugin` class coordinates between IDA Pro's API and BinSync's core functionality through several key methods:

```mermaid
sequenceDiagram
    participant USER as "IDA Pro User"
    participant PLUGIN as "BinsyncPlugin"
    participant CONTROLLER as "BSController"
    participant CONFIG as "ConfigureBSDialog"
    participant UI as "ControlPanel"
    participant IDA_API as "IDA API"
    
    USER->>PLUGIN: "Press Ctrl-Shift-B or menu click"
    PLUGIN->>PLUGIN: "open_config_dialog()"
    PLUGIN->>CONFIG: "ConfigureBSDialog(controller)"
    CONFIG->>CONFIG: "Setup project connection"
    CONFIG->>CONTROLLER: "connect() to repository"
    CONFIG-->>PLUGIN: "Dialog completed"
    
    PLUGIN->>PLUGIN: "controller.check_client()"
    alt "Client connected successfully"
        PLUGIN->>PLUGIN: "open_control_panel()"
        PLUGIN->>UI: "ControlPanel(controller)"
        PLUGIN->>IDA_API: "create_empty_widget()"
        PLUGIN->>IDA_API: "set_dock_pos()"
        PLUGIN->>IDA_API: "display_widget()"
        IDA_API-->>USER: "Show BinSync panel"
    end
```

**Sources:** [binsync/interface_overrides/ida.py:118-136](), [binsync/interface_overrides/ida.py:137-177]()

The plugin initialization process follows this sequence:

1. **Plugin Loading**: IDA Pro loads the plugin and calls `init()` method [binsync/interface_overrides/ida.py:201-204]()
2. **Action Registration**: Menu items and hotkeys are registered via `install_control_panel_action()` [binsync/interface_overrides/ida.py:178-200]()
3. **Controller Creation**: `BSController` instance is created with `IDABSInterface` [binsync/interface_overrides/ida.py:116]()
4. **User Activation**: When user triggers the plugin, `run()` method opens configuration dialog [binsync/interface_overrides/ida.py:206-208]()

## UI Integration and Widget Management

BinSync integrates deeply with IDA Pro's widget system to provide a native user experience. The integration handles widget creation, docking, and keyboard event management.

```mermaid
graph TB
    subgraph "Widget Hierarchy"
        TWIDGET["idaapi.twidget<br/>(IDA Native Widget)"]
        QWIDGET["QWidget<br/>(Qt Wrapper)"]
        CONTROL_PANEL["ControlPanel<br/>(BinSync UI)"]
    end
    
    subgraph "Docking Strategy"
        FUNCTIONS_VIEW["Functions Window<br/>(Primary Target)"]
        PSEUDOCODE_A["Pseudocode-A<br/>(Secondary Target)"]
        IDA_VIEW_A["IDA View-A<br/>(Fallback Target)"]
    end
    
    subgraph "Event Handling"
        UI_HOOKS["IdaHotkeyHook<br/>(UI_Hooks)"]
        KEY_EVENTS["QKeyEvent<br/>(Qt Key Processing)"]
        ACTION_HANDLER["AlwaysActiveAction<br/>(Menu Actions)"]
    end
    
    TWIDGET --> QWIDGET
    QWIDGET --> CONTROL_PANEL
    
    CONTROL_PANEL -.-> FUNCTIONS_VIEW
    CONTROL_PANEL -.-> PSEUDOCODE_A
    CONTROL_PANEL -.-> IDA_VIEW_A
    
    UI_HOOKS --> KEY_EVENTS
    ACTION_HANDLER --> CONTROL_PANEL
```

**Sources:** [binsync/interface_overrides/ida.py:75-96](), [binsync/interface_overrides/ida.py:137-177]()

### Widget Creation and Docking

The `ControlPanelViewWrapper` class manages widget creation and integration:

- **Widget Creation**: Uses `idaapi.create_empty_widget()` to create IDA-compatible widget [binsync/interface_overrides/ida.py:80]()
- **Qt Integration**: Wraps native widget with `sip.wrapinstance()` for Qt compatibility [binsync/interface_overrides/ida.py:81]()
- **Docking Strategy**: Attempts to dock to Functions window first, then Pseudocode-A, finally IDA View-A [binsync/interface_overrides/ida.py:161-176]()

### Keyboard Event Management

The `IdaHotkeyHook` class handles keyboard events that need to pass through to BinSync UI components:

- **Key Interception**: Hooks into `preprocess_action()` to catch specific keys [binsync/interface_overrides/ida.py:57-68]()
- **Event Forwarding**: Creates new `QKeyEvent` objects and forwards them to UI [binsync/interface_overrides/ida.py:63-65]()
- **Event Consumption**: Returns 1 to consume events and prevent IDA from processing them [binsync/interface_overrides/ida.py:67]()

**Sources:** [binsync/interface_overrides/ida.py:51-69]()

## Configuration Integration

BinSync's configuration system integrates with IDA Pro through dialog management and project setup workflows. The configuration handles both new project creation and existing project connection.

```mermaid
graph LR
    subgraph "Configuration Flow"
        START["Plugin Activation"]
        CONFIG_DIALOG["ConfigureBSDialog"]
        CREATE_DIALOG["CreateBSProjectDialog"]
        OPEN_DIALOG["OpenBSProjectDialog"]
        VALIDATION["Project Validation"]
        CONNECTION["Client Connection"]
        UI_LAUNCH["Control Panel Launch"]
    end
    
    subgraph "Project Data"
        PROJECT_DATA["ProjectData<br/>(Binary metadata)"]
        BINSYNC_CONFIG["BinSyncBSConfig<br/>(User preferences)"]
        RECENT_PROJECTS["recent_projects<br/>(History tracking)"]
    end
    
    START --> CONFIG_DIALOG
    CONFIG_DIALOG --> CREATE_DIALOG
    CONFIG_DIALOG --> OPEN_DIALOG
    CREATE_DIALOG --> VALIDATION
    OPEN_DIALOG --> VALIDATION
    VALIDATION --> CONNECTION
    CONNECTION --> UI_LAUNCH
    
    CREATE_DIALOG --> PROJECT_DATA
    OPEN_DIALOG --> PROJECT_DATA
    PROJECT_DATA --> BINSYNC_CONFIG
    BINSYNC_CONFIG --> RECENT_PROJECTS
```

**Sources:** [binsync/ui/config_dialog.py:245-557](), [binsync/configuration.py:14-102]()

### Project Configuration Dialogs

The configuration system uses specialized dialog classes:

- **`ConfigureBSDialog`**: Main configuration entry point with recent projects table [binsync/ui/config_dialog.py:245-257]()
- **`CreateBSProjectDialog`**: Handles new project creation with repository setup [binsync/ui/config_dialog.py:147-209]()
- **`OpenBSProjectDialog`**: Manages existing project connection [binsync/ui/config_dialog.py:211-242]()

### Configuration Persistence

Project data is persisted through the `BinSyncBSConfig` class which extends the base `BSConfig`:

| Configuration Field | Purpose | Storage Location |
|---------------------|---------|------------------|
| `recent_projects` | Project history by binary hash | `BinSyncBSConfig.toml` |
| `table_coloring_window` | UI display preferences | User config directory |
| `log_level` | Debug/info logging level | Runtime and config file |
| `merge_level` | Synchronization strategy | Runtime preference |

**Sources:** [binsync/configuration.py:51-73]()

## Interface Implementation

The `IDABSInterface` class provides the bridge between BinSync's generic decompiler interface and IDA Pro's specific API. This class extends the `IDAInterface` from libbs and customizes plugin initialization.

```mermaid
classDiagram
    class IDAInterface {
        <<libbs>>
        +binary_path
        +binary_hash
        +decompiler_available
    }
    
    class IDABSInterface {
        +_init_gui_plugin()
        +_plugin_name
    }
    
    class BinsyncPlugin {
        +flags: PLUGIN_FIX
        +wanted_name: str
        +wanted_hotkey: str
        +controller: BSController
        +init()
        +run()
        +term()
        +open_config_dialog()
        +open_control_panel()
    }
    
    class BSController {
        +connect()
        +check_client()
        +stop_worker_routines()
    }
    
    IDAInterface <|-- IDABSInterface
    IDABSInterface --> BinsyncPlugin : creates
    BinsyncPlugin --> BSController : manages
```

**Sources:** [binsync/interface_overrides/ida.py:217-220]()

The interface initialization process:

1. **Interface Creation**: `IDABSInterface` instantiated by BinSync's plugin detection system
2. **Plugin Registration**: `_init_gui_plugin()` creates `BinsyncPlugin` instance [binsync/interface_overrides/ida.py:218-219]()
3. **Controller Binding**: Plugin receives interface reference for decompiler communication [binsync/interface_overrides/ida.py:116]()

## Menu and Action Integration

BinSync integrates with IDA Pro's menu system through action registration and menu attachment. The integration provides both hotkey access and menu-driven functionality.

The `install_control_panel_action()` method handles menu integration:

- **Action Registration**: Creates action descriptor with ID "binsync:control_panel" [binsync/interface_overrides/ida.py:179-186]()
- **Menu Attachment**: Attaches to "View/Open subviews/Hex dump" menu location [binsync/interface_overrides/ida.py:192-196]()
- **Always Active**: Uses `AlwaysActiveAction` handler to ensure action is always available [binsync/interface_overrides/ida.py:36-48]()

**Sources:** [binsync/interface_overrides/ida.py:178-200]()

## Decompiler-Specific Features

BinSync's IDA Pro integration includes several IDA-specific optimizations and features:

### Hexrays Integration

- **Pseudocode Window Management**: Automatically opens pseudocode windows to prevent UI layout issues [binsync/interface_overrides/ida.py:152-154]()
- **Version Compatibility**: Checks for older Hexrays versions that may have compatibility issues [binsync/interface_overrides/ida.py:131]()

### Script Timeout Management

- **Performance Optimization**: Disables IDA's "Running Python script" dialog to prevent UI freezing [binsync/interface_overrides/ida.py:29]()

### Cleanup and Resource Management

The plugin implements proper cleanup in the `term()` method:
- **Worker Thread Termination**: Stops background synchronization processes [binsync/interface_overrides/ida.py:212]()
- **Controller Cleanup**: Properly destroys controller instance [binsync/interface_overrides/ida.py:213]()

**Sources:** [binsync/interface_overrides/ida.py:210-215]()

---

# Page: Binary Ninja Integration

# Binary Ninja Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [binsync/stub_files/plugin.json](binsync/stub_files/plugin.json)
- [binsync/stub_files/requirements.txt](binsync/stub_files/requirements.txt)

</details>



This document covers the Binary Ninja integration for BinSync, focusing on the plugin metadata configuration, installation process, and platform-specific support. The Binary Ninja plugin enables collaborative reverse engineering through BinSync's synchronization framework within the Binary Ninja environment.

For information about the overall plugin architecture and decompiler interface design patterns, see [Plugin Architecture](#4.1). For details about other decompiler integrations, see [IDA Pro Integration](#4.2) and [angr-management Integration](#4.4).

## Plugin Metadata Configuration

The Binary Ninja integration is defined through a standardized plugin metadata file that specifies the plugin's capabilities, requirements, and installation instructions. This metadata follows Binary Ninja's plugin specification format.

### Plugin Specification

```mermaid
graph TD
    PluginJSON["plugin.json<br/>Metadata File"]
    
    subgraph "Core Metadata"
        Name["name: BinSync"]
        Type["type: [sync]"]
        API["api: [python3]"]
        Version["version: 5.4.3"]
    end
    
    subgraph "Platform Support"
        Darwin["Darwin<br/>macOS Support"]
        Linux["Linux Support"]
        Windows["Windows Support"]
    end
    
    subgraph "Requirements"
        MinVersion["minimumbinaryninjaversion: 1200"]
        Dependencies["requirements.txt<br/>binsync>=4.6.0"]
    end
    
    PluginJSON --> Name
    PluginJSON --> Type
    PluginJSON --> API
    PluginJSON --> Version
    
    PluginJSON --> Darwin
    PluginJSON --> Linux
    PluginJSON --> Windows
    
    PluginJSON --> MinVersion
    PluginJSON --> Dependencies
```

The plugin is classified as a `sync` type plugin, indicating its collaborative synchronization capabilities. It requires Python 3 API support and maintains compatibility with Binary Ninja versions 1200 and above.

**Sources:** [binsync/stub_files/plugin.json:1-21]()

### Metadata Structure

| Field | Value | Purpose |
|-------|-------|---------|
| `pluginmetadataversion` | 2 | Binary Ninja metadata format version |
| `name` | "BinSync" | Plugin display name |
| `type` | ["sync"] | Plugin category classification |
| `api` | ["python3"] | Required API compatibility |
| `minimumbinaryninjaversion` | 1200 | Minimum supported Binary Ninja version |
| `version` | "5.4.3" | Current plugin version |

**Sources:** [binsync/stub_files/plugin.json:2-20]()

## Installation and Distribution

The Binary Ninja plugin follows a dual distribution model through both the Binary Ninja Plugin Manager and direct pip installation for updates.

### Installation Flow

```mermaid
sequenceDiagram
    participant User
    participant PluginManager["Binary Ninja<br/>Plugin Manager"]
    participant PyPI["PyPI<br/>Package Repository"]
    participant PluginDir["Plugin Directory"]
    participant Requirements["requirements.txt"]
    
    User->>PluginManager: "Install BinSync Plugin"
    PluginManager->>PyPI: "Download binsync package"
    PyPI-->>PluginManager: "Return package"
    PluginManager->>PluginDir: "Extract plugin.json"
    PluginManager->>Requirements: "Process requirements.txt"
    Requirements->>PyPI: "Install binsync>=4.6.0"
    PyPI-->>PluginDir: "Install dependencies"
    PluginManager-->>User: "Plugin installed successfully"
    
    Note over User,PyPI: For updates: pip install -U binsync
```

The installation process leverages Binary Ninja's native plugin management system while maintaining dependency compatibility through `requirements.txt`.

**Sources:** [binsync/stub_files/plugin.json:13-16](), [binsync/stub_files/requirements.txt:1]()

## Platform Support Matrix

BinSync provides comprehensive cross-platform support for Binary Ninja installations across major operating systems.

### Supported Platforms

| Platform | Installation Method | Update Command |
|----------|-------------------|----------------|
| Darwin (macOS) | Binary Ninja Plugin Manager | `pip install -U binsync` |
| Linux | Binary Ninja Plugin Manager | `pip install -U binsync` |
| Windows | Binary Ninja Plugin Manager | `pip install -U binsync` |

All platforms use identical installation instructions, reflecting the consistent Python-based architecture across Binary Ninja's cross-platform support.

**Sources:** [binsync/stub_files/plugin.json:12-16]()

## Integration Architecture

The Binary Ninja plugin integrates into BinSync's unified decompiler interface system, providing consistent collaboration capabilities across different reverse engineering platforms.

### Plugin Integration Hierarchy

```mermaid
graph TB
    subgraph "BinSync Core"
        CreatePlugin["create_plugin()"]
        BSController["BSController<br/>Central Orchestrator"]
    end
    
    subgraph "Binary Ninja Plugin System"
        PluginJSON["plugin.json<br/>Metadata"]
        PluginManager["Binary Ninja<br/>Plugin Manager"]
        PythonAPI["Python3 API<br/>Integration Layer"]
    end
    
    subgraph "Decompiler Interface"
        DecompilerInterface["DecompilerInterface<br/>Abstract Base"]
        BinaryNinjaInterface["BinaryNinjaInterface<br/>Implementation"]
    end
    
    subgraph "Package Distribution"
        PyPI["PyPI Package<br/>binsync"]
        RequirementsTxt["requirements.txt<br/>binsync>=4.6.0"]
        ManifestIn["MANIFEST.in<br/>Stub Files"]
    end
    
    PluginJSON --> PluginManager
    PluginManager --> PythonAPI
    PythonAPI --> CreatePlugin
    CreatePlugin --> BSController
    CreatePlugin --> BinaryNinjaInterface
    
    DecompilerInterface --> BinaryNinjaInterface
    BinaryNinjaInterface --> BSController
    
    PyPI --> RequirementsTxt
    ManifestIn --> PluginJSON
    RequirementsTxt --> PluginJSON
```

The Binary Ninja plugin follows the standard BinSync plugin architecture pattern, where the `plugin.json` metadata file serves as the entry point for Binary Ninja's plugin system to load the BinSync functionality.

**Sources:** [binsync/stub_files/plugin.json:1-21](), [MANIFEST.in:3](), [binsync/stub_files/requirements.txt:1]()

## Version Compatibility

The Binary Ninja integration maintains strict version requirements to ensure compatibility and feature availability across the BinSync ecosystem.

### Version Requirements

- **Minimum Binary Ninja Version:** 1200
- **Required BinSync Version:** >=4.6.0  
- **API Compatibility:** Python 3
- **Metadata Format:** Version 2

The minimum Binary Ninja version requirement ensures access to necessary API features for collaborative synchronization. The BinSync version requirement maintains compatibility with core synchronization protocols and artifact management systems.

**Sources:** [binsync/stub_files/plugin.json:20](), [binsync/stub_files/requirements.txt:1](), [binsync/stub_files/plugin.json:2]()

## License and Attribution

The Binary Ninja plugin inherits the BSD 2-clause license from the main BinSync project, maintained by the BinSync Team. This licensing ensures compatibility with Binary Ninja's plugin ecosystem while maintaining open-source collaboration principles.

**Sources:** [binsync/stub_files/plugin.json:8-19]()

---

# Page: angr-management Integration

# angr-management Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/core-tests.yml](.github/workflows/core-tests.yml)
- [.github/workflows/gui-tests.yml](.github/workflows/gui-tests.yml)
- [binsync/interface_overrides/angr.py](binsync/interface_overrides/angr.py)
- [tests/ci/setup_gui_ci.sh](tests/ci/setup_gui_ci.sh)

</details>



This document covers BinSync's integration with angr-management, the GUI frontend for the angr binary analysis platform. It details the plugin implementation, UI integration with angr-management's workspace system, and the dock-based control panel architecture.

For information about the overall plugin architecture shared across all decompilers, see [Plugin Architecture](#4.1). For details about the core BSController that orchestrates the integration, see [BSController](#3.1).

## Plugin Architecture

The angr-management integration is implemented through a plugin system that extends angr-management's native plugin infrastructure. The main plugin class `BinsyncPlugin` inherits from `GenericBSAngrManagementPlugin` and serves as the primary entry point for BinSync functionality within angr-management.

### Plugin Entry Point

The `BinsyncPlugin` class manages the complete lifecycle of BinSync integration within an angr-management workspace:

```mermaid
graph TD
    WS["Workspace"] --> BP["BinsyncPlugin"]
    BP --> BSC["BSController"]
    BP --> CPV["ControlPanelView"] 
    BSC --> DECI["AngrInterface"]
    CPV --> CP["ControlPanel"]
    CPV --> WS
    BSC --> CP
    
    BP --> SM["sync_menu"]
    SM --> OCD["open_sync_config_dialog()"]
    SM --> TSP["toggle_sync_panel()"]
```

**Plugin Integration Architecture**

The plugin initializes several key components during workspace startup:
- Creates a `BSController` instance with the angr decompiler interface
- Instantiates a `ControlPanelView` for UI integration
- Establishes menu items for user interaction
- Configures workspace dock management

Sources: [binsync/interface_overrides/angr.py:55-75]()

### Workspace Integration

The `ControlPanelView` class extends angr-management's `BaseView` to provide seamless integration with the workspace's view management system. This view wraps BinSync's standard `ControlPanel` component within angr-management's docking framework.

```mermaid
graph LR
    subgraph "angr-management Workspace"
        VM["ViewManager"]
        DM["DockManager"] 
        SBR["SideBarRight"]
    end
    
    subgraph "BinSync Integration"
        CPV["ControlPanelView"]
        CP["ControlPanel"]
        BSC["BSController"]
    end
    
    VM --> CPV
    CPV --> CP
    CP --> BSC
    DM --> CDW["CDockWidget"]
    CDW --> CPV
    CDW --> SBR
```

**Workspace View Integration**

Sources: [binsync/interface_overrides/angr.py:25-53]()

## UI Integration

### Menu System

The plugin provides two primary menu options accessible through angr-management's interface:

| Menu Option | Function | Purpose |
|-------------|----------|---------|
| "Start Binsync..." | `open_sync_config_dialog()` | Opens configuration dialog for project setup |
| "Toggle Binsync Panel" | `toggle_sync_panel()` | Shows/hides the BinSync control panel |

The menu handling logic maps button indices to specific actions and includes project validation to ensure operations are only available when an angr project is loaded.

Sources: [binsync/interface_overrides/angr.py:85-104]()

### Dock Management

The control panel is integrated as an auto-hiding dock widget positioned on the right sidebar. The dock configuration includes several customizations to provide optimal user experience:

```mermaid
sequenceDiagram
    participant User
    participant Plugin as "BinsyncPlugin"
    participant ConfigDialog as "ConfigureBSDialog"
    participant Workspace
    participant DockManager
    
    User->>Plugin: Click "Start Binsync..."
    Plugin->>ConfigDialog: exec_()
    ConfigDialog->>Plugin: Configuration complete
    Plugin->>Workspace: add_view(control_panel_view)
    Workspace->>DockManager: Create CDockWidget
    DockManager->>DockManager: setAutoHide(True, SideBarRight)
    DockManager->>DockManager: setFeature(DeleteOnClose, False)
    DockManager->>DockManager: setAutoHideConfigFlag(HasCloseButton, False)
```

**Configuration and Dock Setup Flow**

Key dock widget configurations:
- Auto-hide functionality enabled for space efficiency
- Delete-on-close disabled to prevent accidental removal
- Close button removed from auto-hide configuration
- Positioned on right sidebar for easy access

Sources: [binsync/interface_overrides/angr.py:105-122]()

## Installation and Testing

### CLI Installation

The angr-management plugin supports installation through BinSync's CLI installer. The installation process places the plugin files in angr-management's plugin directory:

```bash
binsync --cli-install angr --install-path $AM_INSTALL
```

The `$AM_INSTALL` variable points to the angr-management plugins directory, typically located at:
```
$(python3 -c "import angrmanagement; print(angrmanagement.__file__)")/plugins/
```

Sources: [tests/ci/setup_gui_ci.sh:16-17]()

### Testing Infrastructure

The angr-management integration includes dedicated GUI testing through GitHub Actions CI/CD pipeline. The testing setup requires:

- X11 packages for GUI rendering in headless environments
- Xvfb virtual display server
- Specific angr-management version (9.2.139)
- Offscreen Qt platform for test execution

The test configuration uses `QT_QPA_PLATFORM="offscreen"` to enable GUI testing without a physical display, running tests defined in `test_angr_gui.py`.

Sources: [.github/workflows/gui-tests.yml:1-31](), [tests/ci/setup_gui_ci.sh:1-18]()

## Component Lifecycle

### Plugin Initialization

The plugin follows a specific initialization sequence when angr-management loads:

1. **Interface Creation**: Inherits decompiler interface from `GenericBSAngrManagementPlugin`
2. **Controller Setup**: Instantiates `BSController` with the angr interface
3. **View Creation**: Creates `ControlPanelView` with workspace reference
4. **Cross-References**: Establishes bidirectional references between controller and view
5. **Menu Registration**: Registers menu handlers for user interactions

### Teardown Process

The plugin implements proper cleanup through the `teardown()` method:

```mermaid
graph TD
    TD["teardown()"] --> SWR["stop_worker_routines()"]
    TD --> DDI["del controller.deci"]
    TD --> RV["workspace.remove_view()"]
    
    SWR --> SC["Stop background sync"]
    DDI --> CI["Clean interface references"]  
    RV --> WC["Workspace cleanup"]
```

**Plugin Teardown Sequence**

This ensures all background threads are stopped, interface references are cleaned up, and the workspace is properly restored when BinSync is disabled or angr-management shuts down.

Sources: [binsync/interface_overrides/angr.py:76-79]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binsync/configuration.py](binsync/configuration.py)
- [binsync/interface_overrides/ida.py](binsync/interface_overrides/ida.py)
- [binsync/ui/config_dialog.py](binsync/ui/config_dialog.py)
- [binsync/ui/panel_tabs/activity_table.py](binsync/ui/panel_tabs/activity_table.py)
- [binsync/ui/panel_tabs/ctx_table.py](binsync/ui/panel_tabs/ctx_table.py)
- [binsync/ui/panel_tabs/functions_table.py](binsync/ui/panel_tabs/functions_table.py)
- [binsync/ui/panel_tabs/globals_table.py](binsync/ui/panel_tabs/globals_table.py)
- [binsync/ui/panel_tabs/table_model.py](binsync/ui/panel_tabs/table_model.py)
- [binsync/ui/panel_tabs/util_panel.py](binsync/ui/panel_tabs/util_panel.py)
- [binsync/ui/utils.py](binsync/ui/utils.py)

</details>



This document covers BinSync's user interface system, including the main control panel, configuration dialogs, data visualization tables, and decompiler-specific UI integrations. The UI is built using Qt and provides a unified interface across all supported decompilers for managing collaborative reverse engineering sessions.

For information about the underlying synchronization mechanisms, see [Core Architecture](#3). For details about how the UI integrates with specific decompilers, see [Decompiler Integration](#4).

## Architecture Overview

BinSync's UI follows a modular, tabbed architecture centered around a main control panel that hosts specialized data tables and utility panels. The system is designed to work consistently across different decompiler environments while adapting to each platform's specific UI constraints.

### Main UI Component Structure

```mermaid
graph TB
    subgraph "Main Control Panel"
        CP["ControlPanel<br/>(QTabWidget)"]
        
        subgraph "Data Tables"
            FT["QFunctionTable<br/>Functions View"]
            GT["QGlobalsTable<br/>Globals View"] 
            AT["QActivityTable<br/>Activity View"]
            CT["QCTXTable<br/>Context View"]
        end
        
        subgraph "Utility Panels"
            UP["QUtilPanel<br/>Settings & Actions"]
            FP["ForcePushUI<br/>Selective Sync"]
        end
    end
    
    subgraph "Configuration System"
        CD["ConfigureBSDialog<br/>Project Setup"]
        CREATE["CreateBSProjectDialog<br/>New Project"]
        OPEN["OpenBSProjectDialog<br/>Open Project"]
    end
    
    subgraph "Table Infrastructure"
        BTM["BinsyncTableModel<br/>Abstract Base"]
        BTV["BinsyncTableView<br/>Abstract Base"]
        FLE["BinsyncTableFilterLineEdit<br/>Search Filter"]
    end
    
    subgraph "Decompiler Integration"
        IDA_UI["IDABSInterface<br/>IDA Pro UI"]
        BN_UI["Binary Ninja Plugin"]
        ANGR_UI["angr-management Plugin"]
    end
    
    CP --> FT
    CP --> GT  
    CP --> AT
    CP --> CT
    CP --> UP
    CP --> FP
    
    CD --> CREATE
    CD --> OPEN
    
    FT --> BTM
    GT --> BTM
    AT --> BTM
    CT --> BTM
    
    FT --> BTV
    GT --> BTV
    AT --> BTV
    CT --> BTV
    
    FT --> FLE
    GT --> FLE
    
    IDA_UI --> CP
    BN_UI --> CP
    ANGR_UI --> CP
```

Sources: [binsync/ui/panel_tabs/util_panel.py:26-31](), [binsync/ui/panel_tabs/globals_table.py:232-251](), [binsync/ui/panel_tabs/functions_table.py:164-181](), [binsync/ui/panel_tabs/activity_table.py:172-187](), [binsync/ui/config_dialog.py:245-257]()

### UI Component Lifecycle and Data Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant Config as "ConfigureBSDialog"
    participant Controller as "BSController"
    participant CP as "ControlPanel"
    participant Tables as "Data Tables"
    participant Models as "Table Models"
    
    User->>Config: Launch BinSync
    Config->>Config: Load previous projects
    Config->>Controller: connect()
    Controller->>CP: Initialize control panel
    CP->>Tables: Create table widgets
    Tables->>Models: Initialize table models
    
    loop Background Updates
        Controller->>Models: update_table(states)
        Models->>Models: _update_changed_rows()
        Models->>Tables: emit update_signal
        Tables->>User: Display updated data
    end
    
    User->>Tables: Right-click context menu
    Tables->>Controller: fill_artifact() / sync_all()
    Controller->>Models: Trigger data refresh
```

Sources: [binsync/ui/config_dialog.py:474-495](), [binsync/ui/panel_tabs/table_model.py:157-186](), [binsync/ui/panel_tabs/globals_table.py:64-105]()

## Core UI Components

### Control Panel System

The main UI is organized around a `ControlPanel` that serves as a tabbed container for different data views and utility functions. Each tab provides specialized functionality for different aspects of the collaborative workflow.

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `QFunctionTable` | [binsync/ui/panel_tabs/functions_table.py:164-188]() | Displays function changes across users |
| `QGlobalsTable` | [binsync/ui/panel_tabs/globals_table.py:232-258]() | Shows global variables, structs, enums |
| `QActivityTable` | [binsync/ui/panel_tabs/activity_table.py:172-194]() | User activity and recent changes |
| `QCTXTable` | [binsync/ui/panel_tabs/ctx_table.py:81-129]() | Context-specific function information |
| `QUtilPanel` | [binsync/ui/panel_tabs/util_panel.py:26-165]() | Sync options and developer settings |

### Utility Panel Configuration

The `QUtilPanel` provides comprehensive control over BinSync's behavior through organized setting groups:

**Sync Options Group:**
- Merge level selection (Non-Conflicting, Overwrite, Merge)
- Magic Sync for automated merging
- Force Push for manual artifact selection
- Auto Fast Sync toggle

**Developer Options Group:**
- Debug logging toggle
- Auto-commit/push/pull controls
- Performance and debugging features

**UI Options Group:**
- Table coloring window configuration
- Visual feedback settings

Sources: [binsync/ui/panel_tabs/util_panel.py:37-165]()

## Table System Infrastructure

BinSync implements a sophisticated table system built on Qt's model-view architecture, providing consistent data display and interaction patterns across all table types.

### Table Architecture

```mermaid
graph TD
    subgraph "Abstract Base Classes"
        BTM["BinsyncTableModel<br/>QAbstractTableModel"]
        BTV["BinsyncTableView<br/>QTableView"]
        FLE["BinsyncTableFilterLineEdit<br/>QLineEdit"]
    end
    
    subgraph "Concrete Implementations"
        FTM["FunctionTableModel"]
        GTM["GlobalsTableModel"] 
        ATM["ActivityTableModel"]
        CTM["CTXTableModel"]
        
        FTV["FunctionTableView"]
        GTV["GlobalsTableView"]
        ATV["ActivityTableView"] 
        CTV["QCTXTable"]
    end
    
    subgraph "Qt Infrastructure"
        PROXY["QSortFilterProxyModel"]
        QTM["QAbstractTableModel"]
        QTV["QTableView"]
    end
    
    BTM --> FTM
    BTM --> GTM
    BTM --> ATM
    BTM --> CTM
    
    BTV --> FTV
    BTV --> GTV
    BTV --> ATV
    BTV --> CTV
    
    BTM --> QTM
    BTV --> QTV
    
    FTV --> PROXY
    GTV --> PROXY
    ATV --> PROXY
    CTV --> PROXY
    
    FTV --> FLE
    GTV --> FLE
```

Sources: [binsync/ui/panel_tabs/table_model.py:26-203](), [binsync/ui/panel_tabs/functions_table.py:23-99](), [binsync/ui/panel_tabs/globals_table.py:23-126]()

### Table Model Features

The `BinsyncTableModel` base class provides common functionality for all data tables:

**Data Management:**
- Custom sort/filter roles for proper data type handling
- Background color management for recent changes
- Thread-safe data updates via Qt signals
- Time-based color fading for visual feedback

**Update Mechanism:**
- `_update_changed_rows()` method for efficient updates
- Row coloring based on recency (controlled by `table_coloring_window`)
- Automatic time cell refresh for relative timestamps

Sources: [binsync/ui/panel_tabs/table_model.py:157-198](), [binsync/ui/panel_tabs/table_model.py:187-198]()

### Context Menu System

Each table implements specialized context menus for artifact synchronization:

**Function Table Context Menu:**
- Sync function from current user
- "Sync from..." submenu for other users
- Column visibility controls

**Globals Table Context Menu:**
- Type-specific sync actions (Struct, Variable, Enum, Typedef)
- User selection for global artifacts
- Address-based navigation for variables

Sources: [binsync/ui/panel_tabs/functions_table.py:125-162](), [binsync/ui/panel_tabs/globals_table.py:166-220]()

## Configuration System

BinSync's configuration system provides a multi-dialog approach for project setup and management, with support for both new project creation and existing project access.

### Configuration Dialog Hierarchy

```mermaid
graph TD
    subgraph "Configuration Entry Point"
        CBD["ConfigureBSDialog<br/>Main Configuration"]
    end
    
    subgraph "Project Dialogs"
        BSPD["BSProjectDialog<br/>Base Dialog"]
        CREATE["CreateBSProjectDialog<br/>New Projects"]
        OPEN["OpenBSProjectDialog<br/>Existing Projects"]
    end
    
    subgraph "Configuration Storage"
        CONFIG["BinSyncBSConfig<br/>Settings Storage"]
        PROJ["ProjectData<br/>Project Metadata"]
    end
    
    subgraph "Recent Projects"
        TABLE["QTableWidget<br/>Previous Projects"]
        HASH["Binary Hash Mapping"]
    end
    
    CBD --> CREATE
    CBD --> OPEN
    CBD --> TABLE
    
    BSPD --> CREATE
    BSPD --> OPEN
    
    CREATE --> CONFIG
    OPEN --> CONFIG
    
    CONFIG --> PROJ
    CONFIG --> HASH
    
    TABLE --> PROJ
```

Sources: [binsync/ui/config_dialog.py:245-317](), [binsync/ui/config_dialog.py:34-145](), [binsync/configuration.py:51-95]()

### Project Configuration Options

Both project creation and opening dialogs provide essential configuration options:

**Common Settings:**
- Username specification (cannot be `__root__`)
- Auto-push/pull/commit toggles
- Offline operation support

**Creation-Specific:**
- Save path selection with `.bsproj` extension
- Optional remote URL for Git repository
- Binary path detection and naming

**Opening-Specific:**
- Directory selection for existing projects
- Git repository validation
- Lockfile conflict resolution

Sources: [binsync/ui/config_dialog.py:147-209](), [binsync/ui/config_dialog.py:211-243](), [binsync/ui/config_dialog.py:452-495]()

## Decompiler Integration

The UI system adapts to different decompiler environments while maintaining consistent functionality. Each decompiler requires specific integration approaches due to their unique plugin architectures and UI constraints.

### IDA Pro Integration

IDA Pro integration uses Qt widget wrapping and docking mechanisms to embed BinSync's interface seamlessly:

**Widget Management:**
- `ControlPanelViewWrapper` creates dockable widgets
- Strategic widget attachment to existing IDA views
- Hotkey handling for dialog interactions

**Integration Points:**
- Menu integration under "View/Open subviews"
- Automatic pseudocode window management
- Widget docking preferences (Functions panel priority)

Sources: [binsync/interface_overrides/ida.py:75-177](), [binsync/interface_overrides/ida.py:137-177](), [binsync/interface_overrides/ida.py:178-204]()

### UI Utilities and Helpers

BinSync provides several utility classes to enhance the user experience across all supported decompilers:

**Dialog Components:**
- `QCollapsibleBox` for expandable option groups
- `QProgressBarDialog` for long-running operations
- `BSUIScheduler` for UI thread management

**Data Helpers:**
- `friendly_datetime()` for human-readable timestamps
- `no_concurrent_call` decorator for thread safety
- `QNumericItem` for proper table sorting

Sources: [binsync/ui/utils.py:29-101](), [binsync/ui/utils.py:103-145](), [binsync/ui/utils.py:176-230]()

---

# Page: Control Panel

# Control Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binsync/configuration.py](binsync/configuration.py)
- [binsync/interface_overrides/ida.py](binsync/interface_overrides/ida.py)
- [binsync/ui/config_dialog.py](binsync/ui/config_dialog.py)
- [binsync/ui/panel_tabs/util_panel.py](binsync/ui/panel_tabs/util_panel.py)
- [binsync/ui/utils.py](binsync/ui/utils.py)

</details>



The Control Panel is the main graphical user interface for BinSync, providing a centralized hub for synchronization management, data visualization, and configuration. It serves as the primary interaction point between users and the BinSync system, offering tabbed access to functions, global variables, activity tracking, and utility controls.

For information about the underlying configuration system, see [Configuration and Setup Dialogs](#5.2). For details about the data visualization components, see [Data Visualization Tables](#5.3).

## Architecture Overview

The Control Panel follows a modular tabbed design where each tab provides specialized functionality for different aspects of reverse engineering collaboration. The panel is implemented as a Qt-based widget that integrates seamlessly with decompiler interfaces.

**Control Panel Component Architecture**

```mermaid
graph TB
    subgraph "Control Panel Container"
        CP["ControlPanel<br/>(QTabWidget)"]
        
        subgraph "Core Data Tabs"
            FUNC_TAB["Functions Table Tab"]
            GLOBAL_TAB["Globals Table Tab"] 
            ACTIVITY_TAB["Activity Table Tab"]
            CTX_TAB["Context Table Tab"]
        end
        
        subgraph "Management Tabs"
            UTIL_TAB["QUtilPanel<br/>(Utility Tab)"]
            FORCE_TAB["ForcePushUI<br/>(Force Push Tab)"]
        end
    end
    
    subgraph "Backend Controller"
        BSC["BSController"]
        CLIENT["Client"]
        STATE["State"]
    end
    
    subgraph "Configuration System"
        CONFIG_DLG["ConfigureBSDialog"]
        MAGIC_DLG["MagicSyncDialog"]
        BS_CONFIG["BinSyncBSConfig"]
    end
    
    CP --> FUNC_TAB
    CP --> GLOBAL_TAB
    CP --> ACTIVITY_TAB
    CP --> CTX_TAB
    CP --> UTIL_TAB
    CP --> FORCE_TAB
    
    UTIL_TAB --> BSC
    FORCE_TAB --> BSC
    FUNC_TAB --> BSC
    GLOBAL_TAB --> BSC
    ACTIVITY_TAB --> BSC
    CTX_TAB --> BSC
    
    BSC --> CLIENT
    BSC --> STATE
    
    UTIL_TAB --> CONFIG_DLG
    UTIL_TAB --> MAGIC_DLG
    CONFIG_DLG --> BS_CONFIG
```

Sources: [binsync/ui/panel_tabs/util_panel.py:26-31](), [binsync/ui/config_dialog.py:245-257]()

## Decompiler Integration

The Control Panel integrates with different decompiler environments through a plugin architecture. Each decompiler provides its own integration mechanism while maintaining consistent functionality.

**Decompiler Integration Flow**

```mermaid
graph LR
    subgraph "IDA Pro Integration"
        IDA_PLUGIN["BinsyncPlugin"]
        IDA_WRAPPER["ControlPanelViewWrapper"]
        IDA_WIDGET["idaapi.create_empty_widget"]
    end
    
    subgraph "Control Panel Core"
        CP_INSTANCE["ControlPanel Instance"]
        BSC_IDA["BSController"]
    end
    
    subgraph "Qt Widget System"
        QT_LAYOUT["QVBoxLayout"]
        QT_WIDGET["QWidget"]
    end
    
    IDA_PLUGIN --> IDA_WRAPPER
    IDA_WRAPPER --> IDA_WIDGET
    IDA_WRAPPER --> CP_INSTANCE
    CP_INSTANCE --> BSC_IDA
    CP_INSTANCE --> QT_LAYOUT
    QT_LAYOUT --> QT_WIDGET
```

Sources: [binsync/interface_overrides/ida.py:75-96](), [binsync/interface_overrides/ida.py:137-177]()

## Utility Panel Components

The `QUtilPanel` serves as the primary configuration and control interface within the Control Panel. It organizes functionality into logical groups for easy access.

### Sync Options Group

| Component | Function | Configuration |
|-----------|----------|---------------|
| `_merge_level_combobox` | Controls sync merge behavior | Non-Conflicting, Overwrite, Merge |
| `_magic_sync_button` | Triggers automated merge | Best-effort merge of all user data |
| `_force_push_button` | Opens selective sync interface | Manual function/global selection |
| `_auto_fast_sync` | Enables automatic function grabbing | Auto-grabs renamed functions |

Sources: [binsync/ui/panel_tabs/util_panel.py:38-82]()

### Developer Options Group

The developer options provide fine-grained control over BinSync's background operations:

```mermaid
graph TB
    subgraph "Developer Controls"
        DEBUG_TOGGLE["_debug_log_toggle<br/>(QCheckBox)"]
        AUTO_COMMIT["_auto_commit<br/>(QCheckBox)"]
        AUTO_PUSH["_auto_push<br/>(QCheckBox)"]
        AUTO_PULL["_auto_pull<br/>(QCheckBox)"]
    end
    
    subgraph "Controller Properties"
        COMMIT_ENABLED["controller.auto_commit_enabled"]
        PUSH_ENABLED["controller.auto_push_enabled"]
        PULL_ENABLED["controller.auto_pull_enabled"]
        LOG_LEVEL["logging level DEBUG/INFO"]
    end
    
    DEBUG_TOGGLE --> LOG_LEVEL
    AUTO_COMMIT --> COMMIT_ENABLED
    AUTO_PUSH --> PUSH_ENABLED
    AUTO_PULL --> PULL_ENABLED
```

Sources: [binsync/ui/panel_tabs/util_panel.py:88-115](), [binsync/ui/panel_tabs/util_panel.py:266-285]()

### UI Options Group

UI customization options control the visual behavior of the Control Panel:

- **Table Coloring Window**: Configures the time window (in seconds) for highlighting recently updated table entries
- **Color Window Range**: Accepts values from 0 to 31,536,000 seconds (1 year)

Sources: [binsync/ui/panel_tabs/util_panel.py:122-142]()

## Configuration Dialog Integration

The Control Panel initializes through the `ConfigureBSDialog` system, which handles project setup and connection management.

**Configuration Workflow**

```mermaid
sequenceDiagram
    participant USER as "User"
    participant CONFIG as "ConfigureBSDialog" 
    participant CREATE as "CreateBSProjectDialog"
    participant OPEN as "OpenBSProjectDialog"
    participant BSC as "BSController"
    participant CP as "ControlPanel"
    
    USER->>CONFIG: Launch BinSync
    CONFIG->>CONFIG: Load previous projects
    
    alt Create New Project
        CONFIG->>CREATE: open_create_bs_proj_dialog()
        CREATE->>CREATE: Validate project path
        CREATE->>BSC: connect_client_to_project()
    else Open Existing Project  
        CONFIG->>OPEN: open_open_bs_proj_dialog()
        OPEN->>OPEN: Validate git repository
        OPEN->>BSC: connect_client_to_project()
    else Use Recent Project
        CONFIG->>BSC: use_recent_project_config()
    end
    
    BSC->>CP: Initialize Control Panel
    CP->>USER: Display main interface
```

Sources: [binsync/ui/config_dialog.py:245-257](), [binsync/ui/config_dialog.py:377-446]()

## Event Handling and State Management

The Control Panel maintains synchronization state through event handlers that bridge UI interactions with the underlying `BSController`.

### Critical Event Handlers

| Handler | Purpose | Impact |
|---------|---------|---------|
| `_handle_sync_level_change` | Updates merge strategy | Sets `controller.merge_level` |
| `_handle_magic_sync_button` | Initiates bulk synchronization | Calls `controller.magic_fill()` |
| `_handle_force_push_button` | Opens selective sync UI | Launches `ForcePushUI` |
| `_handle_save_config_button` | Persists configuration | Saves to `BinSyncBSConfig` |

Sources: [binsync/ui/panel_tabs/util_panel.py:240-261](), [binsync/ui/panel_tabs/util_panel.py:212-228]()

## Extras Integration

When BinSync extras are available, the Control Panel extends functionality with additional features:

```mermaid
graph TB
    subgraph "Extras Detection"
        EXTRAS_CHECK["EXTRAS_AVAILABLE"]
    end
    
    subgraph "Additional UI Components"
        EXTRAS_GROUP["_create_extras_group()"]
        PROGRESS_BTN["progress_view_btn"]
        PROGRESS_WIDGET["ProgressGraphWidget"]
    end
    
    subgraph "Backend Integration"
        CALLGRAPH["controller.deci.get_callgraph()"]
    end
    
    EXTRAS_CHECK -->|if True| EXTRAS_GROUP
    EXTRAS_GROUP --> PROGRESS_BTN
    PROGRESS_BTN --> PROGRESS_WIDGET
    PROGRESS_WIDGET --> CALLGRAPH
```

Sources: [binsync/ui/panel_tabs/util_panel.py:162-164](), [binsync/ui/panel_tabs/util_panel.py:171-191]()

The Control Panel serves as the central coordination point for all BinSync functionality, providing users with intuitive access to synchronization controls, data visualization, and system configuration through a unified tabbed interface.

---

# Page: Configuration and Setup Dialogs

# Configuration and Setup Dialogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binsync/configuration.py](binsync/configuration.py)
- [binsync/interface_overrides/ida.py](binsync/interface_overrides/ida.py)
- [binsync/ui/config_dialog.py](binsync/ui/config_dialog.py)
- [binsync/ui/panel_tabs/util_panel.py](binsync/ui/panel_tabs/util_panel.py)
- [binsync/ui/utils.py](binsync/ui/utils.py)

</details>



This page documents BinSync's configuration and setup dialog system, which handles project creation, connection to existing projects, and runtime configuration management. These dialogs provide the primary interface for initializing BinSync sessions and managing project settings.

For information about the main control panel interface, see [Control Panel](#5.1). For details about data visualization and tables, see [Data Visualization Tables](#5.3).

## Purpose and System Overview

The configuration and setup dialogs serve as the entry point for BinSync usage, providing interfaces for:

- Creating new collaborative reverse engineering projects
- Opening and connecting to existing BinSync projects
- Managing user authentication and project settings
- Configuring runtime behavior and synchronization options
- Persisting configuration data across sessions

The system is built around a hierarchy of Qt dialogs that guide users through project setup and provide ongoing configuration management through the utility panel.

## Dialog Class Architecture

The configuration system is organized around several key dialog classes that handle different aspects of project setup and configuration:

```mermaid
classDiagram
    class BSProjectDialog {
        +controller: BSController
        +configured: bool
        +username: str
        +project_path: str
        +disable_push: bool
        +disable_pull: bool
        +_init_username_widget()
        +_init_middle_widgets()
        +_init_option_widgets()
        +_on_ok_clicked()
    }
    
    class CreateBSProjectDialog {
        +remote_url: str
        +_get_speculated_save_path()
        +_on_repo_clicked()
    }
    
    class OpenBSProjectDialog {
        +_on_repo_textchanged()
        +_on_repo_clicked()
    }
    
    class ConfigureBSDialog {
        +open_magic_sync: bool
        +load_config: bool
        +_prev_proj_table: QTableWidget
        +open_create_bs_proj_dialog()
        +open_open_bs_proj_dialog()
        +connect_client_to_project()
        +load_saved_config()
        +save_config()
    }
    
    class QUtilPanel {
        +controller: BSController
        +_merge_level_combobox: QComboBox
        +_auto_fast_sync: QCheckBox
        +_debug_log_toggle: QCheckBox
        +_handle_save_config_button()
        +_handle_sync_level_change()
    }
    
    BSProjectDialog <|-- CreateBSProjectDialog
    BSProjectDialog <|-- OpenBSProjectDialog
    ConfigureBSDialog --> CreateBSProjectDialog
    ConfigureBSDialog --> OpenBSProjectDialog
    QUtilPanel --> BinSyncBSConfig
```

Sources: [binsync/ui/config_dialog.py:34-146](), [binsync/ui/config_dialog.py:147-209](), [binsync/ui/config_dialog.py:211-242](), [binsync/ui/config_dialog.py:245-557](), [binsync/ui/panel_tabs/util_panel.py:26-165]()

## Configuration Flow and Project Setup

The configuration process follows a specific workflow that guides users from initial dialog presentation through project connection and configuration persistence:

```mermaid
sequenceDiagram
    participant User
    participant ConfigureBSDialog as "ConfigureBSDialog"
    participant ProjectDialog as "Project Dialog"
    participant BSController as "BSController"
    participant Client
    participant BinSyncBSConfig as "BinSyncBSConfig"
    
    User->>ConfigureBSDialog: "Open BinSync"
    ConfigureBSDialog->>ConfigureBSDialog: "_fill_table_with_configs()"
    ConfigureBSDialog->>ConfigureBSDialog: "load_saved_config()"
    
    alt "Create New Project"
        User->>ConfigureBSDialog: "Click New"
        ConfigureBSDialog->>ProjectDialog: "CreateBSProjectDialog()"
        ProjectDialog->>User: "Show project creation form"
        User->>ProjectDialog: "Enter project details"
        ProjectDialog->>ConfigureBSDialog: "Return configured=True"
    else "Open Existing Project"
        User->>ConfigureBSDialog: "Click Open"
        ConfigureBSDialog->>ProjectDialog: "OpenBSProjectDialog()"
        ProjectDialog->>User: "Show project selection form"
        User->>ProjectDialog: "Select project path"
        ProjectDialog->>ConfigureBSDialog: "Return configured=True"
    else "Use Recent Project"
        User->>ConfigureBSDialog: "Double-click table entry"
        ConfigureBSDialog->>ConfigureBSDialog: "_get_selected_config_row()"
    end
    
    ConfigureBSDialog->>BSController: "connect(username, path, init_repo)"
    BSController->>Client: "Initialize git operations"
    Client-->>BSController: "Return connection warnings"
    ConfigureBSDialog->>BinSyncBSConfig: "save_project_data()"
    ConfigureBSDialog->>BinSyncBSConfig: "save()"
```

Sources: [binsync/ui/config_dialog.py:377-446](), [binsync/ui/config_dialog.py:452-495](), [binsync/ui/config_dialog.py:519-540](), [binsync/ui/config_dialog.py:542-557]()

## Project Creation Dialog

The `CreateBSProjectDialog` class handles the creation of new BinSync projects, providing interfaces for specifying project location, remote repositories, and initial configuration options.

### Key Features

**Project Path Selection**: The dialog automatically speculates a save path based on the current binary being analyzed:

```python
def _get_speculated_save_path(self):
    binary_path = self.controller.deci.binary_path
    if binary_path is not None:
        binary_path = Path(binary_path)
    
    if binary_path and binary_path.exists():
        return binary_path.with_suffix(".bsproj").absolute()
```

**Remote Repository Configuration**: Users can optionally specify a Git remote URL for collaborative projects. The dialog validates that project paths don't already exist to prevent conflicts.

**Project Options**: The dialog includes collapsible options for:
- Disabling automatic push to remote repositories
- Disabling automatic pull from remote repositories  
- Disabling automatic commit functionality

Sources: [binsync/ui/config_dialog.py:147-209](), [binsync/ui/config_dialog.py:198-208](), [binsync/ui/config_dialog.py:79-112]()

## Project Opening Dialog

The `OpenBSProjectDialog` class provides functionality for connecting to existing BinSync projects with validation to ensure project integrity.

### Validation and Safety Checks

The dialog performs several validation checks before allowing project connection:

- **Project Existence**: Verifies the specified directory exists
- **Git Repository Validation**: Confirms the directory contains a `.git` folder
- **Lock File Management**: Handles repository locks to prevent concurrent access conflicts

**Lock File Handling**: The system prevents multiple BinSync clients from accessing the same repository simultaneously:

```python
lockfile_path = Path(proj_path) / ".git" / "binsync.lock"
if lockfile_path.exists():
    repo_lock = filelock.FileLock(lockfile_path)
    try:
        repo_lock.acquire(timeout=0)
        lock_exists = False
    except filelock.Timeout:
        lock_exists = True
```

Sources: [binsync/ui/config_dialog.py:211-242](), [binsync/ui/config_dialog.py:408-423](), [binsync/ui/config_dialog.py:454-473]()

## Configuration Persistence

BinSync maintains configuration state through the `BinSyncBSConfig` class and associated `ProjectData` structures, enabling users to quickly reconnect to recent projects.

### Configuration Data Structure

```mermaid
classDiagram
    class BinSyncBSConfig {
        +recent_projects: Dict
        +table_coloring_window: int
        +log_level: str
        +merge_level: int
        +save_project_data()
        +add_recent_project_data()
        +save() str
    }
    
    class ProjectData {
        +binary_name: str
        +user: str
        +repo_path: str
        +remote: str
        +__getstate__()
        +__setstate__()
        +get_from_state()
    }
    
    BinSyncBSConfig --> ProjectData
    BinSyncBSConfig --> BSController
```

**Recent Projects Management**: The configuration system maintains a history of recent projects organized by binary hash, allowing users to quickly reconnect to previously used projects. The system limits storage to prevent unbounded growth:

- Maximum 5 recent projects per binary
- Maximum 10 saved binaries total

**Project Data Serialization**: Project information is serialized using the `ProjectData` class which stores essential connection details including binary name, username, repository path, and remote URL.

Sources: [binsync/configuration.py:51-94](), [binsync/configuration.py:14-48](), [binsync/ui/config_dialog.py:519-540]()

## Runtime Configuration Panel

The `QUtilPanel` class provides ongoing configuration management within the main BinSync interface, allowing users to adjust behavior during active sessions.

### Configuration Categories

**Sync Options**:
- **Merge Level Selection**: Controls how conflicts are resolved during synchronization
  - Non-Conflicting: Only syncs artifacts not currently defined by the user
  - Overwrite: Syncs all artifacts regardless of existing definitions
  - Merge: Manual selection through UI (unimplemented)
- **Magic Sync**: Performs best-effort merge of all user data
- **Force Push**: Manual selection of artifacts for forced commits
- **Auto Fast Sync**: Automatically grabs function names from other users

**Developer Options**:
- **Debug Logging**: Toggles detailed logging for development purposes
- **Auto Commit Control**: Enables/disables automatic committing of changes
- **Auto Push Control**: Enables/disables automatic pushing to remote
- **Auto Pull Control**: Enables/disables automatic pulling from remote

**UI Options**:
- **Table Coloring Window**: Configures the time window for highlighting recently updated entries

Sources: [binsync/ui/panel_tabs/util_panel.py:38-82](), [binsync/ui/panel_tabs/util_panel.py:88-115](), [binsync/ui/panel_tabs/util_panel.py:122-142]()

## Integration with Decompilers

Configuration dialogs are integrated into each supported decompiler through plugin-specific entry points that maintain consistent behavior across platforms.

### IDA Pro Integration

The IDA Pro plugin demonstrates the typical integration pattern for configuration dialogs:

```python
@no_concurrent_call
def open_config_dialog(self):
    dialog = ConfigureBSDialog(self.controller)
    
    dialog.dialog_uihook = IdaHotkeyHook([Qt.Key_Return, Qt.Key_Tab, Qt.Key_Backtab], dialog)
    if not dialog.dialog_uihook.hook():
        _l.warning("Failed to hook ida hotkeys for SyncConfig")
    
    dialog.exec_()
    dialog.dialog_uihook.unhook()
```

The integration includes platform-specific UI hooks for keyboard handling and ensures proper cleanup of resources after dialog completion.

Sources: [binsync/interface_overrides/ida.py:118-135](), [binsync/interface_overrides/ida.py:51-68]()

## Error Handling and User Feedback

The configuration system includes comprehensive error handling and user feedback mechanisms to guide users through potential issues:

**Connection Warnings**: The system displays warnings for common issues like binary hash mismatches that might indicate the user is working with a different binary than expected.

**Validation Messages**: Dialogs provide immediate feedback for invalid configurations such as empty usernames, missing project paths, or attempting to create projects in existing locations.

**Lock File Management**: When repository locks are detected, users are presented with options to safely resolve the conflict by removing stale lock files.

Sources: [binsync/ui/config_dialog.py:502-517](), [binsync/ui/config_dialog.py:400-435](), [binsync/ui/config_dialog.py:464-473]()

---

# Page: Data Visualization Tables

# Data Visualization Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binsync/ui/panel_tabs/activity_table.py](binsync/ui/panel_tabs/activity_table.py)
- [binsync/ui/panel_tabs/ctx_table.py](binsync/ui/panel_tabs/ctx_table.py)
- [binsync/ui/panel_tabs/functions_table.py](binsync/ui/panel_tabs/functions_table.py)
- [binsync/ui/panel_tabs/globals_table.py](binsync/ui/panel_tabs/globals_table.py)
- [binsync/ui/panel_tabs/table_model.py](binsync/ui/panel_tabs/table_model.py)

</details>



This document covers BinSync's data visualization table system, which provides tabular views of synchronized reverse engineering artifacts across multiple users. The table system displays functions, global variables, user activity, and context-specific information with real-time updates, filtering, and synchronization capabilities.

For information about the main Control Panel container, see [Control Panel](#5.1). For selective synchronization tools, see [Force Push Interface](#5.4).

## Table Architecture Overview

BinSync's table system is built on a hierarchical architecture with shared base classes that provide common functionality for data display, filtering, sorting, and user interaction.

### Core Table Components

```mermaid
graph TB
    subgraph "Base Classes"
        BTM["BinsyncTableModel<br/>(QAbstractTableModel)"]
        BTV["BinsyncTableView<br/>(QTableView)"]
        BTFLE["BinsyncTableFilterLineEdit<br/>(QLineEdit)"]
    end
    
    subgraph "Specific Table Implementations"
        FTM["FunctionTableModel"]
        FTV["FunctionTableView"]
        QFT["QFunctionTable"]
        
        GTM["GlobalsTableModel"]
        GTV["GlobalsTableView"]
        QGT["QGlobalsTable"]
        
        ATM["ActivityTableModel"]
        ATV["ActivityTableView"]
        QAT["QActivityTable"]
        
        CTM["CTXTableModel"]
        QCT["QCTXTable"]
    end
    
    subgraph "Qt Framework"
        QAT_MODEL["QAbstractTableModel"]
        QTV_VIEW["QTableView"]
        QLE["QLineEdit"]
        QSFPM["QSortFilterProxyModel"]
    end
    
    BTM --> QAT_MODEL
    BTV --> QTV_VIEW
    BTFLE --> QLE
    
    FTM --> BTM
    FTV --> BTV
    GTM --> BTM
    GTV --> BTV
    ATM --> BTM
    ATV --> BTV
    CTM --> BTM
    QCT --> BTV
    
    QFT --> FTV
    QFT --> BTFLE
    QGT --> GTV
    QGT --> BTFLE
    QAT --> ATV
    
    BTV --> QSFPM
```

Sources: [binsync/ui/panel_tabs/table_model.py:26-203](), [binsync/ui/panel_tabs/functions_table.py:23-187](), [binsync/ui/panel_tabs/globals_table.py:23-257](), [binsync/ui/panel_tabs/activity_table.py:23-193](), [binsync/ui/panel_tabs/ctx_table.py:19-129]()

### Data Flow and Update Mechanism

```mermaid
sequenceDiagram
    participant CP as "Control Panel"
    participant Table as "Table Widget"
    participant Model as "Table Model"
    participant Controller as "BSController"
    participant States as "User States"
    
    CP->>Table: "update_table(states)"
    Table->>Model: "update_table(states)"
    Model->>Model: "Process state data"
    Model->>Model: "_update_changed_rows()"
    Model->>Model: "update_signal.emit()"
    Model->>Model: "update_data(new_data, colors)"
    Model->>Table: "Data updated via signals"
    Table->>CP: "UI refreshed"
    
    Note over Model: "Background color computation<br/>based on recency"
    Note over Model: "Context menu cache<br/>for sync operations"
```

Sources: [binsync/ui/panel_tabs/table_model.py:120-182](), [binsync/ui/panel_tabs/table_model.py:283-285]()

## Function Tables

The function table displays synchronized function information across all users, showing addresses, names, ownership, and modification times.

### Function Table Structure

| Column | Data | Description |
|--------|------|-------------|
| `COL_ADDR` (0) | Address | Function address in hexadecimal |
| `COL_NAME` (1) | Remote Name | Function name from remote user |
| `COL_USER` (2) | User | User who last modified the function |
| `COL_DATE` (3) | Last Push | Timestamp of last modification |

The `FunctionTableModel` processes function data from user states and maintains a context menu cache for efficient synchronization operations. Each row represents a function that has been modified by at least one user.

### Function Table Context Operations

```mermaid
graph LR
    subgraph "Context Menu Actions"
        SYNC["Sync<br/>(from current user)"]
        SYNC_FROM["Sync from...<br/>(submenu)"]
    end
    
    subgraph "Cache System"
        CACHE["context_menu_cache<br/>{func_addr: [users]}"]
        FALLBACK["Cache fallback<br/>via client.get_state()"]
    end
    
    subgraph "Controller Operations"
        FILL["controller.fill_artifact()<br/>artifact_type=Function"]
    end
    
    SYNC --> FILL
    SYNC_FROM --> FILL
    CACHE --> SYNC_FROM
    FALLBACK --> SYNC_FROM
```

Sources: [binsync/ui/panel_tabs/functions_table.py:86-162](), [binsync/ui/panel_tabs/functions_table.py:101-124]()

## Global Variables Tables

The globals table displays structures, enums, global variables, and typedefs with their metadata and synchronization status.

### Global Artifact Types

The globals table handles four types of artifacts with different identification schemes:

| Type | Display | Key Format | Address Field |
|------|---------|------------|---------------|
| Struct | "S" | `name(Struct)` | `None` |
| Enum | "E" | `name(Enum)` | `None` |
| Variable | "V" | `addr` | `addr` |
| Typedef | "T" | `name(Typedef)` | `None` |

### Global Table Data Processing

```mermaid
graph TB
    subgraph "State Processing Loop"
        STATES["User States"]
        ARTIFACTS["Extract Artifacts<br/>(structs, enums, gvars, typedefs)"]
        CLASSIFY["Classify by Type<br/>S/E/V/T"]
        KEY_GEN["Generate Artifact Key<br/>name(Type) or addr"]
    end
    
    subgraph "Data Storage"
        DATA_DICT["data_dict<br/>{key: [type, addr, name, user, time]}"]
        CACHE["context_menu_cache<br/>{key: [(user, type)]}"]
    end
    
    subgraph "Update Logic"
        TIME_CHECK["Skip if older<br/>than existing"]
        ROW_UPDATE["Mark for update<br/>updated_row_keys"]
    end
    
    STATES --> ARTIFACTS
    ARTIFACTS --> CLASSIFY
    CLASSIFY --> KEY_GEN
    KEY_GEN --> TIME_CHECK
    TIME_CHECK --> DATA_DICT
    TIME_CHECK --> CACHE
    TIME_CHECK --> ROW_UPDATE
```

Sources: [binsync/ui/panel_tabs/globals_table.py:64-106](), [binsync/ui/panel_tabs/globals_table.py:75-101]()

## Activity Tables

The activity table provides a high-level view of user activity by showing each user's most recent function modification and overall last push time.

### Activity Data Aggregation

The `ActivityTableModel` processes user states to find the most recently modified function for each user:

```mermaid
graph LR
    subgraph "Per-User Processing"
        USER_FUNCS["user_funcs<br/>(Dict[int, Function])"]
        LATEST_SCAN["Find latest_func<br/>by last_change"]
        FALLBACK["Fallback to<br/>state.last_push_time"]
    end
    
    subgraph "Activity Row Data"
        USERNAME["User Name"]
        RECENT_ADDR["Most Recent Function<br/>(-1 if none)"]
        LAST_TIME["Last Change Time"]
    end
    
    subgraph "Context Menu Data"
        FUNC_CACHE["cmenu_cache<br/>{user: [func_addrs]}"]
    end
    
    USER_FUNCS --> LATEST_SCAN
    LATEST_SCAN --> RECENT_ADDR
    LATEST_SCAN --> LAST_TIME
    FALLBACK --> LAST_TIME
    USER_FUNCS --> FUNC_CACHE
    
    USERNAME --> "Row Data"
    RECENT_ADDR --> "Row Data"
    LAST_TIME --> "Row Data"
```

Sources: [binsync/ui/panel_tabs/activity_table.py:58-95](), [binsync/ui/panel_tabs/activity_table.py:63-91]()

## Context Tables

The context table displays function-specific information when a particular function context is selected, showing how different users have named the same function.

### Context-Specific Display

The `CTXTableModel` maintains a `saved_ctx` address and updates the display when the context changes:

```mermaid
graph TB
    subgraph "Context Management"
        SAVED_CTX["saved_ctx<br/>(function address)"]
        NEW_CTX["new_ctx parameter"]
        CTX_CHANGE["Context change<br/>detection"]
    end
    
    subgraph "Data Processing"
        CLEAR_DATA["Clear data_dict<br/>on context change"]
        USER_LOOP["For each user state"]
        GET_FUNC["state.get_function(ctx)"]
        EXTRACT["Extract name and<br/>last_change"]
    end
    
    subgraph "Table Update"
        EMPTY_CHECK["Check if data_dict<br/>is empty"]
        EMPTY_SIGNAL["emit([], [])"]
        UPDATE_ROWS["_update_changed_rows()"]
    end
    
    NEW_CTX --> CTX_CHANGE
    CTX_CHANGE --> CLEAR_DATA
    CTX_CHANGE --> SAVED_CTX
    USER_LOOP --> GET_FUNC
    GET_FUNC --> EXTRACT
    EXTRACT --> EMPTY_CHECK
    EMPTY_CHECK --> EMPTY_SIGNAL
    EMPTY_CHECK --> UPDATE_ROWS
```

Sources: [binsync/ui/panel_tabs/ctx_table.py:52-78](), [binsync/ui/panel_tabs/ctx_table.py:58-78]()

## Common Table Features

All BinSync tables share several common features implemented in the base classes.

### Filtering and Search

The `BinsyncTableFilterLineEdit` provides real-time filtering with special behaviors:

- **Escape key**: Clears the filter
- **Focus loss**: Marks for clearing on next input
- **Filter role**: Uses `FilterRole` data from models for search

```mermaid
graph LR
    subgraph "Filter Input"
        FILTER_EDIT["BinsyncTableFilterLineEdit"]
        TEXT_CHANGE["textChanged signal"]
        ESCAPE["Escape key handling"]
    end
    
    subgraph "Proxy Model"
        PROXY["QSortFilterProxyModel"]
        FILTER_ROLE["FilterRole data"]
        FILTER_STRING["setFilterFixedString()"]
    end
    
    subgraph "Model Data"
        DISPLAY_DATA["DisplayRole<br/>(visible text)"]
        FILTER_DATA["FilterRole<br/>(searchable content)"]
    end
    
    TEXT_CHANGE --> FILTER_STRING
    ESCAPE --> "clear()"
    FILTER_STRING --> PROXY
    PROXY --> FILTER_ROLE
    FILTER_DATA --> PROXY
```

Sources: [binsync/ui/panel_tabs/table_model.py:205-226](), [binsync/ui/panel_tabs/table_model.py:321-323]()

### Color Coding and Visual Feedback

Tables use time-based color coding to highlight recent changes:

| Component | Value | Description |
|-----------|-------|-------------|
| `ACTIVE_FUNCTION_COLOR` | `(100, 255, 100, 70)` | Green color for recent changes |
| `table_coloring_window` | Controller setting | Time window for color fade |
| `_compute_row_color()` | Method | Calculates opacity based on age |

The color opacity decreases linearly from full intensity to transparent over the configured time window.

### Synchronization Context Menus

All tables provide context menus for artifact synchronization:

- **Column visibility**: Toggle display of individual columns
- **Sync actions**: Pull artifacts from specific users
- **Validation**: Check artifact availability before display

Sources: [binsync/ui/panel_tabs/table_model.py:187-198](), [binsync/ui/panel_tabs/table_model.py:31-32](), [binsync/ui/panel_tabs/functions_table.py:125-161](), [binsync/ui/panel_tabs/globals_table.py:166-219]()

---

# Page: Force Push Interface

# Force Push Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binsync/ui/control_panel.py](binsync/ui/control_panel.py)
- [binsync/ui/force_push/force_push.py](binsync/ui/force_push/force_push.py)
- [binsync/ui/force_push/panels/functions_table.py](binsync/ui/force_push/panels/functions_table.py)
- [binsync/ui/force_push/panels/globals_table.py](binsync/ui/force_push/panels/globals_table.py)
- [binsync/ui/force_push/panels/table_model.py](binsync/ui/force_push/panels/table_model.py)

</details>



## Purpose and Scope

The Force Push Interface provides selective synchronization tools for functions and global artifacts with manual override capabilities. This interface allows users to selectively choose which artifacts to push to the shared repository, bypassing the normal automatic synchronization process. Users can filter, select, and push specific functions, global variables, structs, enums, and typedefs independently.

For information about the main Control Panel interface, see [Control Panel](#5.1). For general data visualization tables used in the main interface, see [Data Visualization Tables](#5.3).

## System Architecture

The Force Push Interface is implemented as a standalone dialog widget that provides tabbed access to different artifact types. The interface is built using Qt widgets and follows the same table model architecture as the main BinSync control panel.

```mermaid
graph TD
    ForcePushUI[ForcePushUI] --> QTabWidget[QTabWidget]
    QTabWidget --> FuncTab["Functions Tab"]
    QTabWidget --> GlobalsTab["Globals Tab"]
    
    FuncTab --> QFunctionTable[QFunctionTable]
    GlobalsTab --> QGlobalsTable[QGlobalsTable]
    
    QFunctionTable --> FunctionTableView[FunctionTableView]
    QFunctionTable --> FunctionTableModel[FunctionTableModel]
    QFunctionTable --> CheckboxControls["Checkbox Controls"]
    
    QGlobalsTable --> GlobalsTableView[GlobalsTableView] 
    QGlobalsTable --> GlobalTableModel[GlobalTableModel]
    QGlobalsTable --> CheckboxControls2["Checkbox Controls"]
    
    FunctionTableModel --> BSController[BSController]
    GlobalTableModel --> BSController
    
    FunctionTableView --> force_push_functions["controller.force_push_functions()"]
    GlobalsTableView --> force_push_global_artifacts["controller.force_push_global_artifacts()"]
```

**Sources:** [binsync/ui/force_push/force_push.py:16-75]()

## User Interface Components

The Force Push UI consists of a tabbed interface with shared control elements across both tabs:

| Component | Description | Location |
|-----------|-------------|----------|
| **Select All Checkbox** | Toggles selection state of all visible items | Both tabs |
| **Filter Edit** | Text input for filtering table contents | Both tabs |
| **Table View** | Displays artifacts with checkboxes for selection | Both tabs |
| **Push Button** | Executes force push for selected items | Both tabs |

### Configuration Options

The Functions tab includes additional configuration options:

```mermaid
graph LR
    FuncTab["Functions Tab"] --> ExcludeDefaults["Exclude Default Functions Checkbox"]
    FuncTab --> UseDecompilation["Use Decompilation Checkbox"]
    ExcludeDefaults --> FunctionTableModel
    UseDecompilation --> FunctionTableView
```

**Sources:** [binsync/ui/force_push/force_push.py:32-46]()

## Functions Table

The Functions table displays all functions in the binary and allows selective pushing with additional options for filtering and decompilation usage.

### FunctionTableModel Structure

```mermaid
graph TD
    FunctionTableModel --> BinsyncTableModel
    FunctionTableModel --> data_dict["data_dict: Dict[addr, [addr, name]]"]
    FunctionTableModel --> checks["checks: Dict[addr, bool]"]
    FunctionTableModel --> func_cache["_func_cache: Dict[addr, Function]"]
    
    FunctionTableModel --> update_table["update_table()"]
    update_table --> controller_deci_functions["controller.deci.functions"]
    update_table --> exclude_defaults_logic["Exclude defaults logic"]
    
    FunctionTableModel --> checkState["checkState(index)"]
    FunctionTableModel --> setAllCheckStates["setAllCheckStates(val)"]
```

### Key Operations

The Functions table supports the following operations:

| Operation | Method | Description |
|-----------|--------|-------------|
| **Load Functions** | `update_table()` | Retrieves functions from decompiler interface |
| **Filter Defaults** | `exclude_defaults` | Removes functions with default naming |
| **Toggle Selection** | `setAllCheckStates()` | Selects/deselects all functions |
| **Push Selected** | `push()` | Calls `controller.force_push_functions()` |

**Sources:** [binsync/ui/force_push/panels/functions_table.py:81-106](), [binsync/ui/force_push/panels/functions_table.py:179-196]()

## Globals Table

The Globals table handles multiple artifact types including global variables, structs, enums, and typedefs in a unified interface.

### GlobalTableModel Structure

```mermaid
graph TD
    GlobalTableModel --> BinsyncTableModel
    GlobalTableModel --> data_dict["data_dict: Dict[key, [key, name, type]]"]
    GlobalTableModel --> checks["checks: Dict[key, bool]"]
    GlobalTableModel --> gvar_name_to_addr_map["gvar_name_to_addr_map"]
    
    GlobalTableModel --> update_table["update_table()"]
    update_table --> decompiler_structs["controller.deci.structs"]
    update_table --> decompiler_gvars["controller.deci.global_vars"] 
    update_table --> decompiler_enums["controller.deci.enums"]
    update_table --> decompiler_typedefs["controller.deci.typedefs"]
```

### Artifact Type Handling

The Globals table processes different artifact types with specific handling logic:

| Artifact Type | Key Type | Data Structure |
|---------------|----------|----------------|
| **Global Variables** | Address (int) | `[addr, name, "Variable"]` |
| **Structs** | Name (str) | `[name, "", "Struct"]` |
| **Enums** | Name (str) | `[name, "", "Enum"]` |
| **Typedefs** | Name (str) | `[name, "", "Typedef"]` |

**Sources:** [binsync/ui/force_push/panels/globals_table.py:90-101]()

## Data Flow and Operations

### Force Push Workflow

```mermaid
sequenceDiagram
    participant User
    participant ForcePushUI
    participant TableView
    participant TableModel
    participant BSController
    participant Client
    
    User->>ForcePushUI: Open Force Push Dialog
    ForcePushUI->>TableModel: update_table()
    TableModel->>BSController: Get artifacts from deci
    BSController-->>TableModel: Return artifact data
    TableModel-->>TableView: Display in table
    
    User->>TableView: Select artifacts via checkboxes
    User->>TableView: Click Push button
    TableView->>TableView: Collect checked items
    TableView->>BSController: force_push_functions() or force_push_global_artifacts()
    BSController->>Client: Push selected artifacts to git
```

### Selection Management

Both tables implement consistent selection management through shared methods:

```mermaid
graph LR
    UserAction["User Action"] --> CheckboxState["Checkbox State Change"]
    CheckboxState --> setData["setData(index, value, CheckStateRole)"]
    setData --> checks_dict["checks[item_key] = value"]
    
    SelectAll["Select All Button"] --> setAllCheckStates["setAllCheckStates(bool)"]
    setAllCheckStates --> checks_dict
    
    PushButton["Push Button"] --> CollectChecked["Collect checked items"]
    CollectChecked --> checks_dict
    CollectChecked --> ControllerMethod["Controller force_push method"]
```

**Sources:** [binsync/ui/force_push/panels/functions_table.py:60-79](), [binsync/ui/force_push/panels/globals_table.py:62-81]()

### Table Model Integration

The Force Push interface reuses the core table model infrastructure but extends it with checkbox functionality:

```mermaid
graph TD
    BinsyncTableModel --> FunctionTableModel
    BinsyncTableModel --> GlobalTableModel
    
    BinsyncTableModel --> update_signal["update_signal: Signal"]
    BinsyncTableModel --> data_bgcolors["data_bgcolors: List"]
    BinsyncTableModel --> filter_cols["filter_cols: List"]
    
    FunctionTableModel --> checkState["checkState(index)"]
    GlobalTableModel --> checkState2["checkState(index)"]
    
    checkState --> Qt_CheckStateRole["Qt.CheckStateRole handling"]
    checkState2 --> Qt_CheckStateRole
    
    Qt_CheckStateRole --> ItemIsUserCheckable["Qt.ItemIsUserCheckable flag"]
```

**Sources:** [binsync/ui/force_push/panels/table_model.py:26-65](), [binsync/ui/force_push/panels/functions_table.py:35-39](), [binsync/ui/force_push/panels/globals_table.py:29-33]()

---

# Page: Command Line Tools

# Command Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [binsync/__main__.py](binsync/__main__.py)

</details>



BinSync provides a comprehensive command-line interface for installation, project management, AI integration, and headless operations. The CLI enables automated deployment, server operations, and advanced features that complement the decompiler plugins.

For information about the underlying decompiler plugin architecture that the CLI manages, see [Plugin Architecture](#4.1). For details about AI-powered analysis features, see [AI Integration](#7.1).

## CLI Entry Point and Architecture

The BinSync CLI is implemented as a Python module entry point through `binsync.__main__.py`, providing a unified interface for all command-line operations.

### CLI Command Structure

```mermaid
graph TB
    subgraph "CLI Interface"
        MAIN["__main__.py<br/>main()"]
        PARSER["ArgumentParser"]
        
        subgraph "Core Commands"
            INSTALL["--install<br/>Interactive Installation"]
            CLI_INSTALL["--cli-install<br/>Non-interactive Installation"] 
            SERVER["--server<br/>Headless Server Mode"]
            VERSION["--version<br/>Version Information"]
        end
        
        subgraph "AI Commands (Extras)"
            AI_USER["--ai<br/>Add AI User"]
            OPENAI_KEY["--openai-api-key"]
            PROJ_PATH["--proj-path"]
            BINARY_PATH["--binary-path"]
        end
    end
    
    subgraph "Implementation Functions"
        INSTALLER_FUNC["install()"]
        CLI_INSTALLER["BinSyncInstaller"]
        GHIDRA_SERVER["start_ghidra_remote_ui()"]
        AI_FUNC["add_ai_user_to_project()"]
    end
    
    MAIN --> PARSER
    PARSER --> INSTALL
    PARSER --> CLI_INSTALL
    PARSER --> SERVER
    PARSER --> VERSION
    PARSER --> AI_USER
    
    INSTALL --> INSTALLER_FUNC
    CLI_INSTALL --> CLI_INSTALLER
    SERVER --> GHIDRA_SERVER
    AI_USER --> AI_FUNC
    
    CLI_INSTALLER --> INSTALLER_FUNC
```

*Sources: [binsync/__main__.py:29-171]()*

## Installation Commands

The CLI provides both interactive and non-interactive installation modes for deploying BinSync plugins across supported decompilers.

### Interactive Installation

The standard installation command launches an interactive prompt:

```bash
binsync --install
```

This command calls the `install()` function which creates a `BinSyncInstaller` instance and runs the interactive installation process.

### Non-Interactive Installation

For automated deployments and container environments, BinSync supports CLI-based installation:

```bash
binsync --cli-install <decompiler> --install-path <path>
```

Supported decompiler targets include:
- `ida` - IDA Pro plugin installation
- `binja` - Binary Ninja plugin installation  
- `ghidra` - Ghidra plugin installation
- `angr` - angr-management plugin installation

### Installation Flow

```mermaid
graph TD
    subgraph "CLI Installation Process"
        START["CLI Command"]
        CHECK_ARGS["Validate Arguments"]
        CREATE_INSTALLER["BinSyncInstaller()"]
        
        subgraph "Target Selection"
            IDA_TARGET["IDA Pro Target"]
            BINJA_TARGET["Binary Ninja Target"]
            GHIDRA_TARGET["Ghidra Target"]
            ANGR_TARGET["angr Target"]
        end
        
        subgraph "Installation Functions"
            IDA_INSTALL["install_ida()"]
            BINJA_INSTALL["install_binja()"]
            GHIDRA_INSTALL["install_ghidra()"]
            ANGR_INSTALL["install_angr()"]
        end
    end
    
    START --> CHECK_ARGS
    CHECK_ARGS --> CREATE_INSTALLER
    CREATE_INSTALLER --> IDA_TARGET
    CREATE_INSTALLER --> BINJA_TARGET
    CREATE_INSTALLER --> GHIDRA_TARGET
    CREATE_INSTALLER --> ANGR_TARGET
    
    IDA_TARGET --> IDA_INSTALL
    BINJA_TARGET --> BINJA_INSTALL
    GHIDRA_TARGET --> GHIDRA_INSTALL
    ANGR_TARGET --> ANGR_INSTALL
```

*Sources: [binsync/__main__.py:112-137](), [binsync/__main__.py:16-27]()*

## AI Integration Commands

When BinSync is installed with extras dependencies (`pip install binsync[extras]`), the CLI provides AI-powered analysis capabilities.

### AI User Addition

The `--ai` command adds an AI-powered user to an existing BinSync project:

```bash
binsync --ai --proj-path <project_path> --binary-path <binary_path> --openai-api-key <key>
```

Required parameters:
- `--proj-path`: Path to the BinSync project directory
- `--binary-path`: Path to the target binary file
- `--openai-api-key`: OpenAI API key (can also be set via `OPENAI_API_KEY` environment variable)

Optional parameters:
- `--username`: Custom username for the AI user
- `--decompiler`: Specific decompiler backend to use

### AI Integration Architecture

```mermaid
graph LR
    subgraph "CLI AI Commands"
        AI_CMD["--ai command"]
        VALIDATION["Parameter Validation"]
        API_KEY_CHECK["OpenAI Key Check"]
    end
    
    subgraph "AI Processing"
        AI_FUNC["add_ai_user_to_project()"]
        OPENAI_API["OpenAI API Integration"]
        PROJECT_MOD["Project Modification"]
    end
    
    subgraph "BinSync Core"
        BSCONTROLLER["BSController"]
        STATE_MGR["State Management"]
        GIT_OPS["Git Operations"]
    end
    
    AI_CMD --> VALIDATION
    VALIDATION --> API_KEY_CHECK
    API_KEY_CHECK --> AI_FUNC
    AI_FUNC --> OPENAI_API
    AI_FUNC --> PROJECT_MOD
    PROJECT_MOD --> BSCONTROLLER
    BSCONTROLLER --> STATE_MGR
    BSCONTROLLER --> GIT_OPS
```

*Sources: [binsync/__main__.py:148-167](), [binsync/__main__.py:67-109]()*

## Headless Server Operations

BinSync supports headless server mode for remote decompiler operations, currently limited to Ghidra.

### Ghidra Server Mode

The server functionality enables headless Ghidra operations:

```bash
binsync --server ghidra
```

This command launches the Ghidra remote UI server by calling `start_ghidra_remote_ui()` from the Ghidra interface implementation.

### Server Architecture

```mermaid
graph TB
    subgraph "CLI Server Interface"
        SERVER_CMD["--server ghidra"]
        GHIDRA_CHECK["Validate Ghidra Target"]
    end
    
    subgraph "Ghidra Integration"
        REMOTE_UI["start_ghidra_remote_ui()"]
        GHIDRA_INTERFACE["GhidraInterface"]
        HEADLESS_OPS["Headless Operations"]
    end
    
    subgraph "BinSync Core Services"
        BSCONTROLLER["BSController"]
        CLIENT["Client (Git Operations)"]
        STATE["State Management"]
    end
    
    SERVER_CMD --> GHIDRA_CHECK
    GHIDRA_CHECK --> REMOTE_UI
    REMOTE_UI --> GHIDRA_INTERFACE
    GHIDRA_INTERFACE --> HEADLESS_OPS
    HEADLESS_OPS --> BSCONTROLLER
    BSCONTROLLER --> CLIENT
    BSCONTROLLER --> STATE
```

*Sources: [binsync/__main__.py:141-146](), [binsync/__main__.py:60-63]()*

## Version and Dependency Information

The CLI provides comprehensive version information for both BinSync and its core dependency libbs:

```bash
binsync --version
```

This command outputs version strings for both BinSync and LibBS libraries, essential for troubleshooting and compatibility verification.

### Dependency Management

The CLI integrates with the extras system to conditionally enable AI features based on installed dependencies:

| Feature | Dependency Requirement | CLI Availability |
|---------|----------------------|------------------|
| Core Installation | Base BinSync package | Always available |
| AI Integration | `binsync[extras]` | Conditional via `EXTRAS_AVAILABLE` |
| Ghidra Support | `binsync[ghidra]` | Always available |
| Server Mode | Ghidra installation | Always available |

*Sources: [binsync/__main__.py:64-66](), [binsync/__main__.py:9](), [binsync/__main__.py:67]()*

## Command Line Argument Processing

The CLI uses Python's `argparse` module to handle command-line argument parsing and validation, with conditional argument registration based on available features.

### Argument Categories

```mermaid
graph TD
    subgraph "Core Arguments"
        INSTALL_ARG["--install / -i"]
        CLI_INSTALL_ARG["--cli-install"]
        INSTALL_PATH_ARG["--install-path"]
        SERVER_ARG["--server / -s"]
        VERSION_ARG["--version / -v"]
    end
    
    subgraph "Conditional Arguments (Extras)"
        AI_ARG["--ai / -ai"]
        OPENAI_ARG["--openai-api-key"]
        PROJ_PATH_ARG["--proj-path"]
        BINARY_PATH_ARG["--binary-path"]
        USERNAME_ARG["--username"]
        DECOMPILER_ARG["--decompiler"]
    end
    
    subgraph "Validation Logic"
        PATH_VALIDATION["Path Existence Checks"]
        CHOICE_VALIDATION["Supported Decompiler Choices"]
        REQUIRED_COMBO["Required Parameter Combinations"]
    end
    
    INSTALL_ARG --> PATH_VALIDATION
    CLI_INSTALL_ARG --> CHOICE_VALIDATION
    CLI_INSTALL_ARG --> REQUIRED_COMBO
    AI_ARG --> REQUIRED_COMBO
    SERVER_ARG --> CHOICE_VALIDATION
```

*Sources: [binsync/__main__.py:30-110]()*

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binsync/extras/__init__.py](binsync/extras/__init__.py)

</details>



This document covers optional functionality and extended capabilities in BinSync that go beyond the core synchronization features. Advanced features are implemented through an optional extras system that requires additional dependencies and provides enhanced capabilities such as AI-powered analysis.

For information about core synchronization functionality, see [Core Architecture](#3). For command line tool usage, see [Command Line Tools](#6). For AI-specific implementation details, see [AI Integration](#7.1).

## Extras System Architecture

BinSync implements advanced features through a modular extras system that allows optional functionality to be conditionally loaded based on available dependencies. This design ensures that core BinSync functionality remains available even when advanced features cannot be installed.

```mermaid
graph TB
    subgraph "Core BinSync"
        BSC["BSController"]
        CLIENT["Client"]
        UI["User Interface"]
    end
    
    subgraph "Extras Module"
        EXTRAS_INIT["binsync/extras/__init__.py"]
        EXTRAS_CHECK["EXTRAS_AVAILABLE flag"]
        DAILALIB_IMPORT["dailalib import check"]
    end
    
    subgraph "AI Features"
        AI_USER["AI User functionality"]
        OPENAI_FEATURES["OpenAI-powered analysis"]
        AUTO_ANALYSIS["Automatic analysis"]
    end
    
    subgraph "External Dependencies"
        DAILALIB["dailalib package"]
        OPENAI_API["OpenAI API"]
    end
    
    BSC --> EXTRAS_INIT
    EXTRAS_INIT --> EXTRAS_CHECK
    EXTRAS_INIT --> DAILALIB_IMPORT
    
    DAILALIB_IMPORT --> DAILALIB
    EXTRAS_CHECK --> AI_USER
    EXTRAS_CHECK --> OPENAI_FEATURES
    EXTRAS_CHECK --> AUTO_ANALYSIS
    
    AI_USER --> OPENAI_API
    OPENAI_FEATURES --> OPENAI_API
    AUTO_ANALYSIS --> OPENAI_API
```

Sources: [binsync/extras/__init__.py:1-14]()

## Dependency Detection and Loading

The extras system uses a runtime dependency checking mechanism to determine feature availability. This approach prevents import errors when optional dependencies are not installed while still providing full functionality when they are available.

### Module Import Strategy

The system checks for required dependencies at module initialization time using dynamic imports:

| Component | Purpose | Failure Mode |
|-----------|---------|--------------|
| `importlib.import_module("dailalib")` | Load AI functionality | Set `EXTRAS_AVAILABLE = False` |
| `EXTRAS_AVAILABLE` flag | Feature gate for advanced capabilities | Graceful degradation |
| Logging configuration | Suppress verbose angr output | Continue with default logging |

```mermaid
flowchart TD
    START["Module Import"] --> IMPORT_CHECK["Try import dailalib"]
    IMPORT_CHECK -->|Success| SET_TRUE["EXTRAS_AVAILABLE = True"]
    IMPORT_CHECK -->|ImportError| SET_FALSE["EXTRAS_AVAILABLE = False"]
    IMPORT_CHECK -->|ImportError| LOG_INFO["Log: Extras not available"]
    
    SET_TRUE --> ENABLE_FEATURES["Enable AI Features"]
    SET_FALSE --> GRACEFUL_DEGRADE["Graceful Degradation"]
    LOG_INFO --> GRACEFUL_DEGRADE
    
    START --> LOGGING_CONFIG["Configure angr logging"]
    LOGGING_CONFIG --> ERROR_LEVEL["Set to ERROR level"]
```

Sources: [binsync/extras/__init__.py:8-14]()

## Integration with Core Architecture

Advanced features integrate with the core BinSync architecture through conditional feature checks. The `EXTRAS_AVAILABLE` flag serves as a global feature gate that other components can query to determine whether to offer enhanced functionality.

```mermaid
graph LR
    subgraph "Feature Detection"
        EXTRAS_MOD["extras module"]
        AVAIL_FLAG["EXTRAS_AVAILABLE"]
    end
    
    subgraph "Core Components"
        CLI["CLI Tools"]
        CONTROLLER["BSController"]
        UI_COMPONENTS["UI Components"]
    end
    
    subgraph "Conditional Features"
        AI_CMD["AI Commands"]
        AUTO_SYNC["Auto Analysis"]
        ENHANCED_UI["Enhanced UI"]
    end
    
    EXTRAS_MOD --> AVAIL_FLAG
    
    CLI --> AVAIL_FLAG
    CONTROLLER --> AVAIL_FLAG
    UI_COMPONENTS --> AVAIL_FLAG
    
    AVAIL_FLAG -->|True| AI_CMD
    AVAIL_FLAG -->|True| AUTO_SYNC
    AVAIL_FLAG -->|True| ENHANCED_UI
    
    AVAIL_FLAG -->|False| DISABLED["Features Disabled"]
```

Sources: [binsync/extras/__init__.py:8]()

## Runtime Behavior Patterns

### Logging Configuration

The extras module configures logging behavior to suppress verbose output from the angr framework, which is commonly used in reverse engineering workflows but can produce excessive debug information.

### Error Handling Strategy

The system implements a fail-safe approach where missing dependencies result in informational logging rather than application failure. This ensures that users without extras can still use core BinSync functionality.

| Scenario | Behavior | User Impact |
|----------|----------|-------------|
| Extras installed | Full functionality available | Access to all features |
| Extras missing | Core functionality only | Limited to basic synchronization |
| Partial installation | Graceful detection per dependency | Feature-specific availability |

## Installation and Configuration

Advanced features require installation of additional Python packages beyond the core BinSync dependencies. The extras system detects these dependencies at runtime and adjusts available functionality accordingly.

### Dependency Requirements

The primary external dependency for advanced features is the `dailalib` package, which provides AI integration capabilities. This package must be installed separately from the core BinSync installation.

Sources: [binsync/extras/__init__.py:11]()

---

# Page: AI Integration

# AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binsync/extras/__init__.py](binsync/extras/__init__.py)

</details>



## Purpose and Scope

This document covers BinSync's AI integration capabilities, which provide OpenAI-powered analysis features and automated reverse engineering assistance through an AI user system. The AI integration is part of BinSync's "extras" functionality and requires additional dependencies beyond the core installation.

This functionality enables automated analysis, intelligent artifact suggestions, and AI-assisted reverse engineering workflows within the collaborative BinSync environment. For general command line operations, see [Command Line Tools](#6). For core synchronization features, see [Core Architecture](#3).

## AI Integration Architecture

The AI integration in BinSync is implemented as an optional extras module that extends the core functionality with machine learning capabilities. The system is designed to work alongside human analysts, providing automated insights and suggestions within the collaborative reverse engineering workflow.

```mermaid
graph TB
    subgraph "BinSync Core"
        BSC["BSController"]
        CLIENT["Client"]
        STATE["State Management"]
    end
    
    subgraph "AI Extras Module"
        EXTRAS_INIT["extras/__init__.py"]
        DAILALIB["dailalib Integration"]
        AI_USER["AI User System"]
        OPENAI_API["OpenAI API Interface"]
    end
    
    subgraph "External Dependencies"
        OPENAI["OpenAI Services"]
        MODELS["LLM Models"]
    end
    
    subgraph "Analysis Workflow"
        AUTO_ANALYSIS["Automated Analysis"]
        ARTIFACT_GEN["Artifact Generation"]
        SUGGESTIONS["Smart Suggestions"]
    end
    
    BSC --> EXTRAS_INIT
    EXTRAS_INIT --> DAILALIB
    DAILALIB --> AI_USER
    DAILALIB --> OPENAI_API
    
    OPENAI_API --> OPENAI
    OPENAI --> MODELS
    
    AI_USER --> AUTO_ANALYSIS
    AI_USER --> ARTIFACT_GEN
    AI_USER --> SUGGESTIONS
    
    AUTO_ANALYSIS --> STATE
    ARTIFACT_GEN --> CLIENT
    SUGGESTIONS --> BSC
```

*Sources: [binsync/extras/__init__.py:1-14]()*

## Extras Dependency System

The AI integration relies on BinSync's extras dependency system, which provides optional functionality that may not be available in all installations. This system allows BinSync to gracefully degrade when AI features are not available.

### Dependency Detection

The extras module uses a dynamic import system to detect whether AI dependencies are available:

```mermaid
flowchart TD
    START["extras/__init__.py Import"]
    IMPORT_CHECK["Try import dailalib"]
    SUCCESS["Set EXTRAS_AVAILABLE = True"]
    FAILURE["Set EXTRAS_AVAILABLE = False"]
    LOG_INFO["Log: Extras not installed"]
    CONTINUE["Continue with core features"]
    
    START --> IMPORT_CHECK
    IMPORT_CHECK -->|Success| SUCCESS
    IMPORT_CHECK -->|ImportError| FAILURE
    FAILURE --> LOG_INFO
    LOG_INFO --> CONTINUE
    SUCCESS --> CONTINUE
```

*Sources: [binsync/extras/__init__.py:8-14]()*

The system sets a global `EXTRAS_AVAILABLE` flag that other components can check before attempting to use AI functionality. When extras are not available, the system logs an informational message and continues operating with core synchronization features only.

### Installation Requirements

| Component | Purpose | Required For |
|-----------|---------|--------------|
| `dailalib` | Core AI library for reverse engineering analysis | All AI features |
| OpenAI API access | Language model integration | Automated analysis |
| Additional ML dependencies | Supporting libraries for AI workflows | Advanced AI features |

## AI User Functionality

The AI integration introduces the concept of an "AI user" that participates in the collaborative reverse engineering process alongside human analysts. This AI user can automatically analyze binaries, generate artifacts, and contribute to the shared knowledge base.

### AI User Workflow

```mermaid
sequenceDiagram
    participant HUMAN as "Human Analyst"
    participant BSC as "BSController"
    participant AI_USER as "AI User System"
    participant OPENAI as "OpenAI API"
    participant GIT as "Git Repository"
    
    HUMAN->>BSC: "Load binary for analysis"
    BSC->>AI_USER: "Trigger AI analysis"
    AI_USER->>OPENAI: "Submit binary context for analysis"
    OPENAI-->>AI_USER: "Return analysis results"
    AI_USER->>BSC: "Generate function artifacts"
    BSC->>GIT: "Commit AI-generated artifacts"
    
    Note over BSC,GIT: "AI contributions appear as commits from AI user"
    
    HUMAN->>BSC: "Review AI suggestions"
    BSC->>HUMAN: "Present AI artifacts in UI"
    HUMAN->>BSC: "Accept/modify AI suggestions"
    BSC->>GIT: "Commit human-reviewed changes"
```

*Sources: [binsync/extras/__init__.py:10-11]()*

### Integration with Core Systems

The AI user system integrates with BinSync's core architecture through several key interfaces:

| Integration Point | Purpose | Implementation |
|------------------|---------|----------------|
| State Management | Store AI-generated artifacts | AI artifacts treated as standard REAs |
| Client Operations | Commit AI contributions | AI user appears as standard collaborator |
| Artifact System | Generate function headers, comments | Standard artifact creation pipeline |
| Synchronization | Share AI insights across team | Standard git-based sync workflow |

## Configuration and Setup

### Prerequisites

Before enabling AI integration, users must:

1. Install BinSync with extras dependencies
2. Configure OpenAI API access
3. Enable AI user functionality in project settings

### Availability Checking

Components throughout BinSync can check AI availability using the `EXTRAS_AVAILABLE` flag:

```mermaid
graph LR
    COMPONENT["BinSync Component"]
    CHECK["Check EXTRAS_AVAILABLE"]
    AI_PATH["Enable AI features"]
    CORE_PATH["Core functionality only"]
    
    COMPONENT --> CHECK
    CHECK -->|True| AI_PATH
    CHECK -->|False| CORE_PATH
```

*Sources: [binsync/extras/__init__.py:8-14]()*

This pattern ensures that BinSync remains functional even when AI dependencies are not installed, while providing enhanced capabilities when they are available.

## Integration with Command Line Interface

The AI integration extends BinSync's command line tools to support automated analysis workflows and AI user management. This allows for headless operation of AI-powered analysis pipelines.

### CLI AI Operations

The command line interface provides access to AI functionality for batch processing and automation scenarios, enabling integration with continuous analysis pipelines and automated reverse engineering workflows.

*Sources: [binsync/extras/__init__.py:1-14]()*

## Error Handling and Graceful Degradation

The AI integration is designed to fail gracefully when dependencies are not available or when external services are unavailable. The system uses logging to inform users about the availability of AI features and continues operating with core functionality when extras are not present.

### Logging and Diagnostics

The extras module uses the standard Python logging system to provide visibility into AI feature availability. When AI dependencies cannot be imported, the system logs an informational message indicating that some features will not be available, allowing users to understand the current system capabilities.

*Sources: [binsync/extras/__init__.py:3-6, 13]()*

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [tests/test_angr_gui.py](tests/test_angr_gui.py)

</details>



This document provides resources and guides for contributors to BinSync, covering testing infrastructure, release processes, and development workflows. For detailed testing framework documentation, see [Testing Framework](#8.1). For comprehensive release process information, see [Release Process](#8.2).

## Development Environment Setup

BinSync development requires a multi-decompiler environment for comprehensive testing and validation. The codebase supports development across multiple reverse engineering platforms through its plugin architecture.

### Core Development Components

```mermaid
graph TB
    subgraph "Development Environment"
        DEV_ENV["Developer Workstation"]
        PYTHON["Python 3.8+"]
        GIT["Git Repository"]
        VENV["Virtual Environment"]
    end
    
    subgraph "Testing Infrastructure"
        PYTEST["pytest Framework"]
        QTBOT["pytestqt.QtBot"]
        TEMP_DIRS["tempfile.TemporaryDirectory"]
        TEST_BINS["tests/binaries/"]
    end
    
    subgraph "Decompiler Instances"
        IDA_TEST["IDA Pro Testing"]
        BN_TEST["Binary Ninja Testing"]
        ANGR_TEST["angr-management Testing"]
        GHIDRA_TEST["Ghidra Testing"]
    end
    
    subgraph "CI/CD Pipeline"
        GH_ACTIONS["GitHub Actions"]
        RELEASE_WF["release.yml"]
        PYPI_PUB["PyPI Publishing"]
        GH_RELEASE["GitHub Releases"]
    end
    
    DEV_ENV --> PYTHON
    DEV_ENV --> GIT
    DEV_ENV --> VENV
    
    PYTHON --> PYTEST
    PYTEST --> QTBOT
    PYTEST --> TEMP_DIRS
    PYTEST --> TEST_BINS
    
    QTBOT --> IDA_TEST
    QTBOT --> BN_TEST
    QTBOT --> ANGR_TEST
    QTBOT --> GHIDRA_TEST
    
    GIT --> GH_ACTIONS
    GH_ACTIONS --> RELEASE_WF
    RELEASE_WF --> PYPI_PUB
    RELEASE_WF --> GH_RELEASE
```

Sources: [tests/test_angr_gui.py:1-28](), [.github/workflows/release.yml:1-41]()

## Testing Infrastructure Overview

BinSync employs a comprehensive testing strategy centered around GUI integration testing using QtBot for validating cross-decompiler synchronization scenarios.

### GUI Testing Architecture

```mermaid
graph TD
    subgraph "Test Classes"
        TEST_CLASS["TestBinsyncGUI"]
        QT_FIXTURE["run_around_tests fixture"]
        QAPP["QApplication instance"]
    end
    
    subgraph "Test Scenarios"
        FUNC_RENAME["test_function_rename"]
        STACK_VAR["test_stack_variable_rename"]
        MULTI_USER["Multi-user Sync Tests"]
    end
    
    subgraph "Test Utilities"
        START_AM["start_am_gui()"]
        GET_PLUGIN["get_binsync_am_plugin()"]
        CONFIG_CONNECT["configure_and_connect()"]
        CLICK_SYNC["click_sync_menu()"]
        RENAME_FUNC["rename_function()"]
        RENAME_VAR["rename_stack_variable()"]
    end
    
    subgraph "Test Infrastructure"
        QTBOT_PARAM["qtbot: QtBot parameter"]
        TEMP_DIR["tempfile.TemporaryDirectory"]
        MAIN_WIN["angrmanagement.MainWindow"]
        BS_PLUGIN["BinsyncPlugin instance"]
    end
    
    subgraph "Assertion Patterns"
        SYNC_STATUS["SyncControlStatus.CONNECTED_NO_REMOTE"]
        TABLE_UPDATES["control_panel table validation"]
        ARTIFACT_SYNC["Cross-user artifact verification"]
    end
    
    TEST_CLASS --> QT_FIXTURE
    QT_FIXTURE --> QAPP
    
    TEST_CLASS --> FUNC_RENAME
    TEST_CLASS --> STACK_VAR
    FUNC_RENAME --> MULTI_USER
    STACK_VAR --> MULTI_USER
    
    FUNC_RENAME --> START_AM
    FUNC_RENAME --> GET_PLUGIN
    FUNC_RENAME --> CONFIG_CONNECT
    FUNC_RENAME --> CLICK_SYNC
    FUNC_RENAME --> RENAME_FUNC
    
    STACK_VAR --> START_AM
    STACK_VAR --> GET_PLUGIN
    STACK_VAR --> CONFIG_CONNECT
    STACK_VAR --> CLICK_SYNC
    STACK_VAR --> RENAME_VAR
    
    START_AM --> QTBOT_PARAM
    START_AM --> TEMP_DIR
    START_AM --> MAIN_WIN
    GET_PLUGIN --> BS_PLUGIN
    
    CONFIG_CONNECT --> SYNC_STATUS
    CLICK_SYNC --> TABLE_UPDATES
    RENAME_FUNC --> ARTIFACT_SYNC
    RENAME_VAR --> ARTIFACT_SYNC
```

Sources: [tests/test_angr_gui.py:157-172](), [tests/test_angr_gui.py:173-280](), [tests/test_angr_gui.py:281-401]()

### Test Execution Patterns

The testing framework implements specific patterns for multi-user synchronization validation:

| Test Component | Implementation | Purpose |
|----------------|----------------|---------|
| `qWait()` | [tests/test_angr_gui.py:37-40]() | Custom Qt event processing with timeout |
| `BINSYNC_RELOAD_TIME` | [tests/test_angr_gui.py:30]() | Synchronization polling interval (10000ms) |
| `get_timestamp()` | [tests/test_angr_gui.py:33-34]() | UTC timestamp generation for test logging |
| `closeShim()` | [tests/test_angr_gui.py:42-43]() | Event handler to prevent window closure during tests |

Sources: [tests/test_angr_gui.py:30-50]()

### Multi-User Test Workflow

```mermaid
sequenceDiagram
    participant TF as "Test Framework"
    participant U1 as "User1 (angr-management)"
    participant REPO as "Git Repository"
    participant U2 as "User2 (angr-management)"
    
    TF->>U1: "start_am_gui(binpath, app)"
    TF->>U1: "get_binsync_am_plugin(main)"
    TF->>U1: "configure_and_connect(qtbot, plugin, sync_dir, user_1, init=True)"
    
    U1->>U1: "rename_function(qtbot, main, func, new_name)"
    U1->>REPO: "Commit artifact changes"
    
    TF->>TF: "Validate table updates with polling loop"
    TF->>U1: "Stop worker routines and close"
    TF->>TF: "Remove .git/binsync.lock"
    
    TF->>U2: "start_am_gui(binpath, app)"
    TF->>U2: "get_binsync_am_plugin(main)"
    TF->>U2: "configure_and_connect(qtbot, plugin, sync_dir, user_2, init=False)"
    
    REPO->>U2: "Pull changes from user1 branch"
    TF->>U2: "click_sync_menu(qtbot, control_panel._func_table)"
    U2->>U2: "Apply synchronized artifacts"
    
    TF->>TF: "Assert func.name == new_function_name"
    TF->>U2: "Stop worker routines and close"
```

Sources: [tests/test_angr_gui.py:173-280](), [tests/test_angr_gui.py:281-401]()

## Release Process Overview

BinSync uses GitHub Actions for automated releases triggered by version tags, with dual publishing to PyPI and GitHub Releases.

### Release Workflow Components

```mermaid
graph LR
    subgraph "Trigger Events"
        TAG_PUSH["git push tag v**"]
        VERSION_TAG["Version Tag Pattern"]
    end
    
    subgraph "GitHub Actions Jobs"
        GH_RELEASE_JOB["release-github job"]
        PYPI_RELEASE_JOB["release-pypi job"]
    end
    
    subgraph "GitHub Release Steps"
        CHECKOUT_GH["actions/checkout@v2"]
        CREATE_RELEASE["ncipollo/release-action@v1"]
        RELEASE_NOTES["generateReleaseNotes: true"]
    end
    
    subgraph "PyPI Release Steps"
        CHECKOUT_PYPI["actions/checkout@v2"]
        SETUP_PYTHON["actions/setup-python@v2"]
        INSTALL_BUILD["pip install build"]
        BUILD_DISTS["python -m build"]
        PYPI_PUBLISH["pypa/gh-action-pypi-publish"]
    end
    
    subgraph "Secrets and Configuration"
        PYPI_TOKEN["secrets.PYPI_API_TOKEN"]
        PYTHON_VERSION["Python 3.10"]
        UBUNTU_RUNNER["ubuntu-latest"]
    end
    
    TAG_PUSH --> VERSION_TAG
    VERSION_TAG --> GH_RELEASE_JOB
    VERSION_TAG --> PYPI_RELEASE_JOB
    
    GH_RELEASE_JOB --> CHECKOUT_GH
    CHECKOUT_GH --> CREATE_RELEASE
    CREATE_RELEASE --> RELEASE_NOTES
    
    PYPI_RELEASE_JOB --> CHECKOUT_PYPI
    CHECKOUT_PYPI --> SETUP_PYTHON
    SETUP_PYTHON --> INSTALL_BUILD
    INSTALL_BUILD --> BUILD_DISTS
    BUILD_DISTS --> PYPI_PUBLISH
    
    SETUP_PYTHON --> PYTHON_VERSION
    PYPI_PUBLISH --> PYPI_TOKEN
    GH_RELEASE_JOB --> UBUNTU_RUNNER
    PYPI_RELEASE_JOB --> UBUNTU_RUNNER
```

Sources: [.github/workflows/release.yml:1-41]()

### Release Configuration Details

| Component | Configuration | File Reference |
|-----------|---------------|----------------|
| Trigger Pattern | `tags: - "v**"` | [.github/workflows/release.yml:4-6]() |
| Python Version | `python-version: '3.10'` | [.github/workflows/release.yml:31]() |
| Build Tool | `pip install build` | [.github/workflows/release.yml:33]() |
| Build Command | `python -m build` | [.github/workflows/release.yml:35]() |
| PyPI Authentication | `user: __token__` | [.github/workflows/release.yml:39]() |
| Release Notes | `generateReleaseNotes: true` | [.github/workflows/release.yml:20]() |

Sources: [.github/workflows/release.yml:22-41]()

## Testing Patterns and Utilities

### Context Menu Testing

The testing framework provides utilities for simulating user interactions with Qt context menus:

```mermaid
graph TB
    subgraph "Context Menu Testing Flow"
        CONTEXT_EVENT["QContextMenuEvent creation"]
        MENU_FILTER["QApplication.topLevelWidgets() filter"]
        MENU_VALIDATION["Menu objectName validation"]
        ACTION_TRIGGER["sync_action.trigger()"]
        MENU_CLOSE["context_menu.close()"]
    end
    
    subgraph "Function Parameters"
        QTBOT_PARAM["qtbot: QtBot"]
        TABLE_PARAM["table widget"]
        OBJ_NAME["obj_name string"]
    end
    
    subgraph "Target Elements"
        FUNC_TABLE["control_panel._func_table.table"]
        CONTEXT_MENU["binsync_function_table_context_menu"]
        SYNC_ACTION["Sync menu action"]
    end
    
    QTBOT_PARAM --> CONTEXT_EVENT
    TABLE_PARAM --> CONTEXT_EVENT
    OBJ_NAME --> MENU_FILTER
    
    CONTEXT_EVENT --> MENU_FILTER
    MENU_FILTER --> MENU_VALIDATION
    MENU_VALIDATION --> ACTION_TRIGGER
    ACTION_TRIGGER --> MENU_CLOSE
    
    FUNC_TABLE --> TABLE_PARAM
    CONTEXT_MENU --> OBJ_NAME
    SYNC_ACTION --> ACTION_TRIGGER
```

Sources: [tests/test_angr_gui.py:84-98]()

### Artifact Validation Patterns

Testing includes comprehensive validation of synchronized artifacts across decompiler instances:

| Validation Type | Implementation | Test Location |
|-----------------|----------------|---------------|
| Function Name Sync | `assert func.name == new_function_name` | [tests/test_angr_gui.py:267]() |
| Table Data Validation | `control_panel._func_table.table.model.row_data` | [tests/test_angr_gui.py:208]() |
| Activity Tracking | `control_panel._activity_table.table.model.row_data` | [tests/test_angr_gui.py:210]() |
| Stack Variable Sync | `get_stack_variable(main, func, var_offset)` | [tests/test_angr_gui.py:387]() |
| Connection Status | `SyncControlStatus.CONNECTED_NO_REMOTE` | [tests/test_angr_gui.py:81]() |

Sources: [tests/test_angr_gui.py:200-280](), [tests/test_angr_gui.py:380-395]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_angr_gui.py](tests/test_angr_gui.py)

</details>



The Testing Framework provides GUI testing infrastructure and integration test patterns for BinSync's multi-decompiler synchronization capabilities. This framework primarily focuses on testing the user interface components and end-to-end synchronization workflows using QtBot for automated GUI interactions.

For information about the release automation and CI/CD workflows, see [Release Process](#8.2). For details about the core architecture being tested, see [Core Architecture](#3) and [Decompiler Integration](#4).

## Purpose and Scope

The testing framework validates BinSync's GUI functionality across different decompiler integrations, with particular emphasis on:

- Multi-user collaboration scenarios
- Artifact synchronization workflows (functions, variables, etc.)
- Decompiler plugin integration correctness
- User interface component behavior

## Testing Infrastructure

The framework is built on `pytest` with specialized GUI testing capabilities provided by `pytestqt`. The primary testing infrastructure includes:

### Core Testing Dependencies

| Component | Purpose |
|-----------|---------|
| `pytest` | Main testing framework |
| `pytestqt.QtBot` | GUI interaction automation |
| `PySide6` | Qt application framework for UI testing |
| `tempfile` | Temporary directory creation for test isolation |

### Test Application Management

The framework provides utilities for managing Qt applications during testing:

```mermaid
graph TD
    subgraph "Test Setup"
        APP["QApplication.instance()"]
        FIXTURE["run_around_tests()"]
        SETUP["Test Environment Setup"]
    end
    
    subgraph "GUI Testing Components"
        QTBOT["QtBot"]
        MAIN["MainWindow"]
        PLUGIN["BinSync Plugin"]
    end
    
    subgraph "Test Execution"
        INTERACTION["User Interactions"]
        VALIDATION["Assertion Validation"]
        CLEANUP["Resource Cleanup"]
    end
    
    APP --> FIXTURE
    FIXTURE --> SETUP
    SETUP --> QTBOT
    QTBOT --> MAIN
    MAIN --> PLUGIN
    PLUGIN --> INTERACTION
    INTERACTION --> VALIDATION
    VALIDATION --> CLEANUP
```

Sources: [tests/test_angr_gui.py:157-172]()

## GUI Testing Patterns

### Decompiler Integration Testing

The framework provides standardized patterns for testing decompiler integrations, focusing on the angr-management plugin:

#### Application Startup Pattern

```mermaid
sequenceDiagram
    participant Test as "Test Function"
    participant Helper as "start_am_gui()"
    participant Main as "MainWindow" 
    participant Project as "angr.Project"
    participant Plugin as "BinSync Plugin"
    
    Test->>Helper: start_am_gui(binpath, app)
    Helper->>Main: MainWindow(show=False)
    Helper->>Project: angr.Project(binpath)
    Main->>Main: workspace.job_manager.join_all_jobs()
    Helper->>Main: closeEvent = closeShim
    Helper-->>Test: Return main window
    
    Test->>Plugin: get_binsync_am_plugin(main)
    Plugin->>Plugin: activate_plugin_by_name("binsync")
    Plugin-->>Test: Return active plugin
```

Sources: [tests/test_angr_gui.py:45-64]()

#### Configuration and Connection Pattern

The testing framework includes utilities for programmatically configuring BinSync connections:

```mermaid
graph LR
    subgraph "Configuration Process"
        CONFIG["ConfigureBSDialog"]
        CONNECT["connect_client_to_project()"]
        STATUS["SyncControlStatus.CONNECTED_NO_REMOTE"]
    end
    
    subgraph "Parameters"
        USER["username"]
        REPO["sync_dir_path"] 
        INIT["initialize flag"]
    end
    
    USER --> CONFIG
    REPO --> CONFIG
    INIT --> CONFIG
    CONFIG --> CONNECT
    CONNECT --> STATUS
```

Sources: [tests/test_angr_gui.py:67-83]()

### User Interaction Simulation

#### Context Menu Testing

The framework provides utilities for testing context menu interactions in data tables:

```mermaid
graph TD
    subgraph "Context Menu Testing"
        TABLE["Table Widget"]
        CONTEXT["contextMenuEvent()"]
        MENU["QMenu Instance"]
        ACTION["Sync Action"]
    end
    
    subgraph "Test Flow"
        TRIGGER["Trigger Context Menu"]
        FIND["Find Menu by objectName"]
        SELECT["Select Sync Action"]
        EXECUTE["Execute Action"]
    end
    
    TABLE --> CONTEXT
    CONTEXT --> MENU
    MENU --> ACTION
    TRIGGER --> FIND
    FIND --> SELECT
    SELECT --> EXECUTE
```

Sources: [tests/test_angr_gui.py:84-98]()

#### Widget Interaction Patterns

The framework supports various GUI interaction patterns:

| Interaction Type | Implementation | Usage |
|------------------|----------------|-------- |
| Text Input | `qtbot.keyClicks()` | Function/variable renaming |
| Button Clicks | `qtbot.mouseClick()` | Dialog confirmations |
| Menu Actions | `action.trigger()` | Context menu operations |
| Widget Addition | `qtbot.addWidget()` | Dialog testing |

## Integration Test Scenarios

### Multi-User Synchronization Testing

The framework includes comprehensive multi-user testing scenarios that validate the core synchronization workflow:

```mermaid
sequenceDiagram
    participant User1 as "User 1 Test"
    participant AM1 as "angr-management 1"
    participant Repo as "Git Repository"
    participant AM2 as "angr-management 2" 
    participant User2 as "User 2 Test"
    
    Note over User1,User2: Test Setup Phase
    User1->>AM1: Start GUI & Load Binary
    User1->>AM1: Configure BinSync (init=True)
    
    Note over User1,User2: User 1 Makes Changes
    User1->>AM1: Rename Function/Variable
    AM1->>Repo: Commit Changes
    
    Note over User1,User2: Environment Handoff
    User1->>AM1: Stop Worker Routines
    User1->>AM1: Close Application
    
    Note over User1,User2: User 2 Synchronizes
    User2->>AM2: Start GUI & Load Binary
    User2->>AM2: Configure BinSync (init=False)
    AM2->>Repo: Pull Changes
    User2->>AM2: Trigger Sync Action
    AM2->>AM2: Apply Changes to Decompiler
```

Sources: [tests/test_angr_gui.py:173-280](), [tests/test_angr_gui.py:281-401]()

### Function Renaming Tests

The `test_function_rename` test validates end-to-end function synchronization:

1. **User 1 Operations**: Renames a function using the decompiler interface
2. **Change Validation**: Verifies table updates and artifact commits
3. **User 2 Operations**: Connects to the same repository and syncs changes
4. **Synchronization Validation**: Confirms function name propagation

### Stack Variable Renaming Tests

The `test_stack_variable_rename` test validates stack variable synchronization:

1. **Variable Modification**: Renames stack variables through the pseudocode interface
2. **Artifact Tracking**: Validates function-level change tracking in UI tables
3. **Cross-User Synchronization**: Tests variable name propagation between users

## Test Utilities and Helpers

### Environment Management

| Function | Purpose |
|----------|---------|
| `get_timestamp()` | Generate UTC timestamps for logging |
| `qWait()` | Process Qt events with timeout |
| `closeShim()` | Prevent window closure during tests |

### Decompiler Interaction Utilities

| Function | Purpose | Parameters |
|----------|---------|------------|
| `rename_function()` | Automate function renaming | `qtbot`, `main`, `func`, `new_name` |
| `rename_stack_variable()` | Automate variable renaming | `qtbot`, `main`, `func`, `new_name`, `offset` |
| `get_stack_variable()` | Retrieve stack variable by offset | `main`, `func`, `var_offset` |

### Synchronization Testing

| Function | Purpose |
|----------|---------|
| `click_sync_menu()` | Trigger sync from context menu |
| `configure_and_connect()` | Setup BinSync connection programmatically |
| `get_binsync_am_plugin()` | Retrieve active BinSync plugin instance |

Sources: [tests/test_angr_gui.py:33-156]()

## Test Configuration and Constants

The testing framework defines several configuration constants:

| Constant | Value | Purpose |
|----------|-------|---------|
| `BINSYNC_RELOAD_TIME` | 10000ms | Table update timeout |
| `test_location` | `tests/binaries/` | Test binary directory |

The framework uses temporary directories for test isolation and removes lock files to prevent state pollution between test runs.

Sources: [tests/test_angr_gui.py:27-31]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



The BinSync release process automates the creation of GitHub releases and publication of Python packages to PyPI through GitHub Actions workflows. This document covers the CI/CD infrastructure that handles version tagging, package building, and distribution across multiple platforms.

For information about development testing workflows, see [Testing Framework](#8.1). For details about CLI installation and package distribution, see [Command Line Tools](#6).

## Release Workflow Overview

The BinSync release process is triggered automatically when version tags are pushed to the repository and consists of two parallel automated jobs that handle different aspects of the release.

**Release Workflow Architecture**

```mermaid
graph TD
    TAG_PUSH["git push origin v*.*.*"] --> WORKFLOW_TRIGGER["release.yml workflow"]
    
    WORKFLOW_TRIGGER --> GITHUB_JOB["release-github job"]
    WORKFLOW_TRIGGER --> PYPI_JOB["release-pypi job"]
    
    GITHUB_JOB --> CHECKOUT_GH["actions/checkout@v2"]
    GITHUB_JOB --> CREATE_RELEASE["ncipollo/release-action@v1"]
    CREATE_RELEASE --> GITHUB_RELEASE["GitHub Release with auto-generated notes"]
    
    PYPI_JOB --> CHECKOUT_PYPI["actions/checkout@v2"]
    PYPI_JOB --> SETUP_PYTHON["actions/setup-python@v2"]
    PYPI_JOB --> INSTALL_BUILD["pip install build"]
    PYPI_JOB --> BUILD_DISTS["python -m build"]
    PYPI_JOB --> PUBLISH_PYPI["pypa/gh-action-pypi-publish"]
    PUBLISH_PYPI --> PYPI_PACKAGE["PyPI Package Distribution"]
    
    GITHUB_RELEASE -.-> PLUGIN_UPLOAD["binsync-ghidra-plugin.zip upload"]
    
    style WORKFLOW_TRIGGER fill:#f9f,stroke:#333,stroke-width:2px
    style GITHUB_RELEASE fill:#bbf,stroke:#333,stroke-width:2px
    style PYPI_PACKAGE fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [.github/workflows/release.yml:1-41]()

## GitHub Release Creation

The `release-github` job creates official GitHub releases with automatically generated release notes. This job runs on Ubuntu and uses the `ncipollo/release-action` to handle release creation.

**GitHub Release Job Flow**

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant GIT as "Git Repository"
    participant GHA as "GitHub Actions"
    participant NCIPOLLO as "ncipollo/release-action@v1"
    participant GITHUB as "GitHub Releases"
    
    DEV->>GIT: "git tag v1.2.3"
    DEV->>GIT: "git push origin v1.2.3"
    GIT->>GHA: "Tag push triggers workflow"
    GHA->>GHA: "Start release-github job"
    GHA->>GHA: "actions/checkout@v2"
    GHA->>NCIPOLLO: "Execute release action"
    NCIPOLLO->>NCIPOLLO: "generateReleaseNotes: true"
    NCIPOLLO->>GITHUB: "Create release with auto-generated notes"
    
    Note over GITHUB: "binsync-ghidra-plugin.zip uploaded from separate workflow"
```

The GitHub release job configuration includes automatic release note generation and provisions for uploading the Ghidra plugin archive, which is handled by a separate workflow not included in the main release process.

Sources: [.github/workflows/release.yml:10-21]()

## PyPI Package Publishing

The `release-pypi` job builds Python distribution packages and publishes them to the Python Package Index using the official PyPA publishing action. This enables users to install BinSync via `pip install binsync`.

**PyPI Publishing Pipeline**

```mermaid
graph LR
    subgraph "Build Environment"
        UBUNTU["ubuntu-latest runner"]
        PYTHON310["Python 3.10"]
        BUILD_TOOL["pip install build"]
    end
    
    subgraph "Build Process"
        SOURCE_CHECKOUT["actions/checkout@v2"]
        BUILD_DISTS["python -m build"]
        WHEEL["*.whl file"]
        TARBALL["*.tar.gz file"]
    end
    
    subgraph "Publishing"
        PYPI_ACTION["pypa/gh-action-pypi-publish@27b31702a0e7fc50959f5ad993c78deac1bdfc29"]
        TOKEN_AUTH["PYPI_API_TOKEN secret"]
        PYPI_UPLOAD["PyPI package upload"]
    end
    
    UBUNTU --> SOURCE_CHECKOUT
    PYTHON310 --> BUILD_TOOL
    SOURCE_CHECKOUT --> BUILD_DISTS
    BUILD_TOOL --> BUILD_DISTS
    BUILD_DISTS --> WHEEL
    BUILD_DISTS --> TARBALL
    WHEEL --> PYPI_ACTION
    TARBALL --> PYPI_ACTION
    TOKEN_AUTH --> PYPI_ACTION
    PYPI_ACTION --> PYPI_UPLOAD
```

The publishing process uses the `__token__` user authentication method with a repository secret containing the PyPI API token for secure package uploads.

Sources: [.github/workflows/release.yml:22-41]()

## Release Triggering and Version Management

The release workflow is automatically triggered by pushing Git tags that match the pattern `v**`, allowing for flexible version numbering schemes while maintaining consistency.

### Tag Pattern Matching

| Tag Pattern | Trigger Status | Example Tags |
|-------------|---------------|--------------|
| `v*.*.*` | ✅ Triggers | `v1.0.0`, `v2.1.3`, `v1.0.0-beta` |
| `v*` | ✅ Triggers | `v1`, `v2-alpha` |
| `release-*` | ❌ No trigger | `release-1.0.0` |
| `*.*.*` | ❌ No trigger | `1.0.0` |

**Release Trigger Workflow**

```mermaid
graph TD
    subgraph "Version Control"
        DEV_TAG["Developer creates tag: git tag v1.2.3"]
        PUSH_TAG["git push origin v1.2.3"]
        TAG_PATTERN["Tag matches 'v**' pattern"]
    end
    
    subgraph "GitHub Actions Trigger"
        WORKFLOW_START["release.yml workflow triggered"]
        JOB_PARALLEL["Parallel job execution"]
        GITHUB_PROCESS["release-github job starts"]
        PYPI_PROCESS["release-pypi job starts"]
    end
    
    subgraph "Release Outputs"
        GITHUB_REL["GitHub Release created"]
        PYPI_PKG["PyPI package published"]
        AUTO_NOTES["Auto-generated release notes"]
    end
    
    DEV_TAG --> PUSH_TAG
    PUSH_TAG --> TAG_PATTERN
    TAG_PATTERN --> WORKFLOW_START
    WORKFLOW_START --> JOB_PARALLEL
    JOB_PARALLEL --> GITHUB_PROCESS
    JOB_PARALLEL --> PYPI_PROCESS
    GITHUB_PROCESS --> GITHUB_REL
    PYPI_PROCESS --> PYPI_PKG
    GITHUB_REL --> AUTO_NOTES
```

Sources: [.github/workflows/release.yml:3-6]()

## Build Process and Dependencies

The PyPI publishing job uses Python's standard `build` module to create both wheel and source distribution packages. The build environment is configured with Python 3.10 on Ubuntu runners for consistency and compatibility.

### Build Configuration

The build process follows Python packaging standards and generates multiple distribution formats:

- **Wheel distributions (`.whl`)**: Binary packages for faster installation
- **Source distributions (`.tar.gz`)**: Source code packages for compatibility

The build process runs `python -m build` which automatically detects the project configuration from `setup.py`, `setup.cfg`, or `pyproject.toml` files in the repository root.

### Authentication and Security

The PyPI publishing uses token-based authentication with the repository secret `PYPI_API_TOKEN`. This token is securely stored in GitHub repository secrets and provides scoped access to publish packages under the BinSync project namespace.

Sources: [.github/workflows/release.yml:32-40]()