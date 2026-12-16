<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page Unicorn Engine Integration · fetched 2026-11-16 -->

# Unicorn Engine Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/congruency_check.py](angr/analyses/congruency_check.py)
- [angr/engines/unicorn.py](angr/engines/unicorn.py)
- [angr/exploration_techniques/tracer.py](angr/exploration_techniques/tracer.py)
- [angr/state_plugins/preconstrainer.py](angr/state_plugins/preconstrainer.py)
- [angr/state_plugins/unicorn_engine.py](angr/state_plugins/unicorn_engine.py)
- [angr/storage/memory_mixins/paged_memory/pages/symbolic_bitmap.py](angr/storage/memory_mixins/paged_memory/pages/symbolic_bitmap.py)
- [native/unicornlib/sim_unicorn.cpp](native/unicornlib/sim_unicorn.cpp)
- [native/unicornlib/sim_unicorn.hpp](native/unicornlib/sim_unicorn.hpp)
- [tests/analyses/test_identifier.py](tests/analyses/test_identifier.py)
- [tests/engines/test_unicorn.py](tests/engines/test_unicorn.py)
- [tests/exploration_techniques/test_driller_core.py](tests/exploration_techniques/test_driller_core.py)
- [tests/exploration_techniques/test_oppologist.py](tests/exploration_techniques/test_oppologist.py)
- [tests/exploration_techniques/test_tracer.py](tests/exploration_techniques/test_tracer.py)
- [tests/sim/options/test_0div.py](tests/sim/options/test_0div.py)
- [tests/state_plugins/posix/test_files.py](tests/state_plugins/posix/test_files.py)

</details>



## Purpose and Scope

This page documents angr's integration with the Unicorn Engine, a CPU emulator based on QEMU, used for accelerating concrete execution during symbolic analysis. The Unicorn integration enables angr to execute concrete (non-symbolic) code paths significantly faster than pure symbolic execution through the VEX engine.

For information about the Tracer exploration technique that heavily utilizes Unicorn, see [Tracer: Concrete Execution Following (5.4.1)](). For general symbolic execution concepts, see [Symbolic Execution (5)]().

## Architecture Overview

The Unicorn integration consists of three main components: the `Unicorn` state plugin that manages configuration and state, the `SimEngineUnicorn` execution engine that orchestrates concrete execution, and a native library (`libsimunicorn`) that provides the interface to Unicorn and handles symbolic tracking during concrete execution.

```mermaid
graph TB
    subgraph "angr Core"
        SimMgr["SimulationManager"]
        UberEngine["UberEngine<br/>Engine Dispatcher"]
        State["SimState"]
    end
    
    subgraph "Unicorn Components"
        SimEngineUnicorn["SimEngineUnicorn<br/>angr/engines/unicorn.py<br/>Execution Engine"]
        UnicornPlugin["Unicorn Plugin<br/>angr/state_plugins/unicorn_engine.py<br/>State Management"]
        Uniwrapper["Uniwrapper<br/>Wraps unicorn.Uc"]
    end
    
    subgraph "Native Layer"
        UCNative["_UC_NATIVE<br/>libsimunicorn.so/dylib/dll<br/>Native Interface"]
        UnicornLib["Unicorn Library<br/>unicorn.Uc<br/>CPU Emulator"]
    end
    
    subgraph "VEX Fallback"
        VEXEngine["VEX Engine<br/>Symbolic Execution"]
    end
    
    SimMgr --> UberEngine
    UberEngine --> SimEngineUnicorn
    UberEngine --> VEXEngine
    SimEngineUnicorn --> UnicornPlugin
    SimEngineUnicorn --> VEXEngine
    State --> UnicornPlugin
    UnicornPlugin --> Uniwrapper
    Uniwrapper --> UnicornLib
    SimEngineUnicorn --> UCNative
    UCNative --> UnicornLib
```

**Sources:** [angr/engines/unicorn.py:24-32](), [angr/state_plugins/unicorn_engine.py:597-602]()

## Unicorn State Plugin

The `Unicorn` class is a `SimStatePlugin` that manages all Unicorn-related state and configuration for a given `SimState`. It tracks cooldowns, concretization settings, symbolic variable counts, and provides the interface to the native Unicorn library.

### Core Responsibilities

| Responsibility | Description | Key Attributes |
|----------------|-------------|----------------|
| **State Management** | Maintains Unicorn engine state and native handle | `_uc_state`, `uc`, `cache_key` |
| **Cooldown Tracking** | Prevents thrashing between engines | `countdown_symbolic_stop`, `countdown_unsupported_stop` |
| **Concretization Control** | Manages aggressive concretization thresholds | `symbolic_var_counts`, `concretization_threshold_*` |
| **Native Interface** | Provides methods to interact with native library | `setup()`, `start()`, `finish()`, `destroy()` |
| **Memory Mapping** | Tracks mapped memory pages and caching | `_mapped`, `_uncache_regions` |

### Plugin Initialization

The plugin is initialized with various configuration parameters that control its behavior, including cooldowns and thresholds for concretization.

```mermaid
graph LR
    Init["Unicorn.__init__()"]
    Cooldowns["Cooldown Settings<br/>symbolic_stop: 2<br/>unsupported_stop: 2<br/>nonunicorn_blocks: 100<br/>stop_point: 1"]
    Thresholds["Concretization Thresholds<br/>memory, registers,<br/>instruction"]
    Sets["Variable Sets<br/>always_concretize<br/>never_concretize<br/>concretize_at"]
    Syscalls["Syscall Addresses<br/>cgc_transmit_addr<br/>cgc_receive_addr<br/>cgc_random_addr"]
    
    Init --> Cooldowns
    Init --> Thresholds
    Init --> Sets
    Init --> Syscalls
```

**Sources:** [angr/state_plugins/unicorn_engine.py:604-716]()

### Uniwrapper: Unicorn Object Management

The `Uniwrapper` class wraps the `unicorn.Uc` object and tracks mapped memory regions and hooks. Because Unicorn can be sensitive to state management, angr uses thread-local storage (`_unicorn_tls`) to reuse `Uniwrapper` instances across states when possible.

```mermaid
graph TB
    TLS["_unicorn_tls<br/>Thread-Local Storage"]
    Wrapper["Uniwrapper Instance<br/>wrapped_mapped: set<br/>wrapped_hooks: set"]
    UC["unicorn.Uc<br/>CPU Emulator"]
    
    TLS -->|"get/create"| Wrapper
    Wrapper -->|"delegates to"| UC
    Wrapper -->|"tracks"| Mapped["Memory Mappings"]
    Wrapper -->|"tracks"| Hooks["Hook Handles"]
    
    Wrapper -->|"mem_map()"| UC
    Wrapper -->|"hook_add()"| UC
    Wrapper -->|"reset()"| Cleanup["Unmap all memory<br/>Remove all hooks"]
```

**Sources:** [angr/state_plugins/unicorn_engine.py:300-363](), [angr/state_plugins/unicorn_engine.py:830-862]()

## SimEngineUnicorn Execution Engine

`SimEngineUnicorn` is the execution engine that processes states using Unicorn. It inherits from `SuccessorsEngine` and implements logic to orchestrate native execution and fallback to VEX when symbolic data is encountered.

### Execution Flow

```mermaid
graph TB
    Entry["process_successors()"]
    Check["__check()<br/>Verify Unicorn can execute"]
    Setup["Setup:<br/>- Initialize plugin<br/>- Set stop points<br/>- Configure tracking"]
    Execute["Native Execution:<br/>state.unicorn.start()"]
    Symbolic["Re-execute Symbolic<br/>Instructions in VEX:<br/>_execute_symbolic_instrs()"]
    Finish["Finish:<br/>- Update history<br/>- Create successor<br/>- Set jumpkind"]
    Fallback["Fallback to<br/>VEX Engine"]
    
    Entry --> Check
    Check -->|"Pass"| Setup
    Check -->|"Fail"| Fallback
    Setup --> Execute
    Execute --> Symbolic
    Symbolic --> Finish
```

**Sources:** [angr/engines/unicorn.py:393-486]()

### Execution Preconditions

The `__check()` method validates whether Unicorn can execute the current state. Multiple conditions must be satisfied:

| Check | Description | Related Code |
|-------|-------------|--------------|
| **Option Enabled** | `UNICORN` in `state.options` | [angr/engines/unicorn.py:68-70]() |
| **Library Available** | `uc_module` and `_UC_NATIVE` not None | [angr/engines/unicorn.py:72-78]() |
| **Concrete IP** | Instruction pointer must be concrete | [angr/engines/unicorn.py:94-95]() |
| **Cooldown Expired** | All countdown timers must reach zero | [angr/engines/unicorn.py:96-111]() |
| **Register Check** | Registers must pass symbolism check | [angr/engines/unicorn.py:111-113]() |
| **Not Cached Stop** | Block not in `_stop_block_addrs_cache` | [angr/engines/unicorn.py:115-117]()

**Sources:** [angr/engines/unicorn.py:66-119]()

### Block Caching and Stop Tracking

`SimEngineUnicorn` maintains caches to optimize performance and prevent repeated attempts at blocks that are known to fail in Unicorn.

```mermaid
graph LR
    Cache1["_block_details_cache<br/>dict[addr → VEX IRSB]<br/>Cached block details"]
    Cache2["_stop_block_addrs_cache<br/>set[addr]<br/>Blocks that stop immediately"]
    
    Exec["Block Execution"]
    
    Exec -->|"VEX re-execution needed"| Cache1
    Exec -->|"Stop reason tracked"| Cache2
    
    Cache2 -->|"prevents"| Retry["Future Unicorn attempts"]
```

**Sources:** [angr/engines/unicorn.py:36-54](), [angr/engines/unicorn.py:453-457]()

## Native Library Integration

The native library `libsimunicorn` provides a C/C++ interface to Unicorn that supports symbolic tracking and advanced features. The Python code interacts with it through ctypes, defining structures for memory patches, register values, and block details.

### Native Data Structures

The integration uses several ctypes structures to pass data between Python and the native library:
- `MEM_PATCH`: Represents memory updates [angr/state_plugins/unicorn_engine.py:39-45]().
- `RegisterValue`: Captures register state at block exits [angr/state_plugins/unicorn_engine.py:82-93]().
- `VEXStmtDetails`: Tracks symbolic VEX statements within a block [angr/state_plugins/unicorn_engine.py:96-107]().
- `BlockDetails`: Summarizes execution results for a basic block [angr/state_plugins/unicorn_engine.py:109-123]().

**Sources:** [angr/state_plugins/unicorn_engine.py:39-123]()

## Symbolic Tracking and Re-execution

When the native engine encounters symbolic data, it records which VEX statements need to be re-executed in angr's symbolic engine.

### Symbolic Stop Reasons

When Unicorn encounters symbolic data that prevents concrete execution, it stops with one of several symbolic stop reasons defined in the `STOP` class:

| Stop Reason | Description | Value |
|-------------|-------------|-------|
| `STOP_SYMBOLIC_PC` | Instruction pointer became symbolic | 12 |
| `STOP_SYMBOLIC_READ_ADDR` | Attempted to read from symbolic address | 13 |
| `STOP_SYMBOLIC_READ_SYMBOLIC_TRACKING_DISABLED` | Attempted to read symbolic data from memory but symbolic tracking is disabled | 14 |
| `STOP_SYMBOLIC_WRITE_ADDR` | Attempted to write to symbolic address | 15 |
| `STOP_SYMBOLIC_BLOCK_EXIT_CONDITION` | Branch condition is symbolic | 16 |
| `STOP_SYMBOLIC_BLOCK_EXIT_TARGET` | Jump target is symbolic | 17 |

**Sources:** [angr/state_plugins/unicorn_engine.py:126-218]()

### Re-execution of Symbolic Instructions

After Unicorn stops, `SimEngineUnicorn` retrieves blocks that contain symbolic VEX statements and re-executes them using the VEX engine to maintain symbolic accuracy.

```mermaid
graph TB
    Native["Native Execution<br/>Completes"]
    GetBlocks["get_details_of_blocks_with_symbolic_vex_stmts()<br/>Retrieve blocks needing VEX"]
    
    subgraph "Per Block"
        RestoreRegs["Restore register state<br/>from native execution"]
        RestoreTyEnv["Set VEX tyenv<br/>from cached IRSB"]
        PerStmt["For each symbolic statement:"]
        SetMemAddr["Set correct memory<br/>read addresses"]
        ExecStmt["_handle_vex_stmt()<br/>Execute VEX statement"]
    end
    
    Native --> GetBlocks
    GetBlocks --> RestoreRegs
    RestoreRegs --> RestoreTyEnv
    RestoreTyEnv --> PerStmt
    PerStmt --> SetMemAddr
    SetMemAddr --> ExecStmt
```

**Sources:** [angr/engines/unicorn.py:134-180](), [angr/engines/unicorn.py:182-279]()

## Cooldown Mechanisms

To prevent thrashing between Unicorn and VEX engines, the Unicorn plugin implements a cooldown system. When Unicorn stops for reasons like encountering symbolic data or hitting a stop point, cooldown counters are set.

| Cooldown Variable | Default Setting | Purpose |
|-------------------|-----------------|---------|
| `countdown_symbolic_stop` | 2 blocks | Wait after symbolic IP or memory access |
| `countdown_unsupported_stop` | 2 blocks | Wait after unsupported VEX statement |
| `countdown_nonunicorn_blocks` | 100 blocks | Global cooldown for engine switching |
| `countdown_stop_point` | 1 block | Wait after hitting a breakpoint |

**Sources:** [angr/state_plugins/unicorn_engine.py:639-651](), [angr/engines/unicorn.py:127-132]()

## Integration with Tracer

The `Tracer` exploration technique uses Unicorn for fast concrete execution when following a concrete trace. Tracer configures Unicorn to match the traced execution path and handles synchronization when desynchronization occurs.

```mermaid
graph TB
    Tracer["Tracer Technique<br/>angr/exploration_techniques/tracer.py"]
    UnicornExec["SimEngineUnicorn<br/>Execution"]
    Desync["TracerDesyncError<br/>Detection"]
    
    Tracer -->|"steps state"| UnicornExec
    UnicornExec -->|"returns successors"| Tracer
    Tracer -->|"checks trace"| Desync
    Desync -->|"Permissive mode"| ForceBack["Force path back to trace"]
```

**Sources:** [angr/exploration_techniques/tracer.py:130-159](), [angr/exploration_techniques/tracer.py:37-46]()

## Icicle Engine: A Modern Alternative

While Unicorn is the primary concrete accelerator, angr also integrates the **Icicle Engine**. Icicle is a high-performance concrete execution engine written in Rust that leverages P-code.

- **Implementation**: `IcicleEngine` and `UberIcicleEngine` [angr/engines/icicle.py:45-64]().
- **Rust Bindings**: Uses `angr-rustylib` for core VM operations [native/angr/Cargo.toml:12-13]().
- **Fuzzing Support**: Icicle is the backend for angr's Rust-based fuzzer integration with LibAFL [native/angr/src/fuzzer.rs:42-58]().

**Sources:** [angr/engines/icicle.py:45-64](), [native/angr/src/fuzzer.rs:42-58](), [native/angr/Cargo.toml:1-13]()

---

