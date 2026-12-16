<!-- source: DeepWiki mcp.deepwiki.com · repo AFLplusplus/AFLplusplus · page 9 Configuration and Reference · fetched 2026-11-16 -->

# Configuration and Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [TODO.md](TODO.md)
- [docs/Changelog.md](docs/Changelog.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/INSTALL.md](docs/INSTALL.md)
- [docs/afl-fuzz_approach.md](docs/afl-fuzz_approach.md)
- [docs/best_practices.md](docs/best_practices.md)
- [docs/env_variables.md](docs/env_variables.md)
- [docs/features.md](docs/features.md)
- [docs/fuzzing_binary-only_targets.md](docs/fuzzing_binary-only_targets.md)
- [docs/fuzzing_in_depth.md](docs/fuzzing_in_depth.md)
- [docs/important_changes.md](docs/important_changes.md)
- [docs/third_party_tools.md](docs/third_party_tools.md)
- [docs/tutorials.md](docs/tutorials.md)
- [frida_mode/DEBUGGING.md](frida_mode/DEBUGGING.md)
- [frida_mode/MapDensity.md](frida_mode/MapDensity.md)
- [frida_mode/Scripting.md](frida_mode/Scripting.md)
- [include/config.h](include/config.h)
- [include/envs.h](include/envs.h)
- [include/types.h](include/types.h)
- [instrumentation/README.llvm.md](instrumentation/README.llvm.md)
- [instrumentation/afl-compiler-rt.o.c](instrumentation/afl-compiler-rt.o.c)
- [src/afl-cc.c](src/afl-cc.c)
- [src/afl-fuzz-mopt-adaptive.c](src/afl-fuzz-mopt-adaptive.c)
- [src/afl-fuzz-redqueen.c](src/afl-fuzz-redqueen.c)

</details>



This page provides a high-level technical reference for AFL++'s configuration mechanisms, including environment variables, command-line flags, and compiled-in defaults. It serves as the entry point for detailed configuration sub-pages.

## Configuration Architecture Overview

AFL++ configuration is managed through three primary channels, with a specific order of precedence: command-line arguments override environment variables, which in turn override compiled-in defaults defined in `config.h` [include/config.h:37-220]().

The compiler wrapper `afl-cc` and the fuzzer `afl-fuzz` use internal state structures to track these configurations. `afl-cc` uses `aflcc_state_t` [src/afl-cc.c:162-194]() to manage instrumentation modes (e.g., `INSTRUMENT_PCGUARD`, `INSTRUMENT_LTO`) [src/afl-cc.c:76-91]() and compiler dispatch logic. The core fuzzer relies on the `afl_state_t` structure to maintain the global fuzzer state, including memory maps and execution parameters.

### Configuration Data Flow

The diagram below illustrates how configuration flows from these sources into the core data structures and the runtime environment.

**Title: Configuration Source to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Input_Sources"
        CLI["Command-Line Arguments<br/>(argv)"]
        ENV["Environment Variables<br/>(getenv)"]
        DEFAULTS["config.h Defaults"]
    end
    
    subgraph "Compiler_Logic [src/afl-cc.c]"
        AFLCC_STATE["aflcc_state_t"]
        CC_PARSE["compiler_mode_by_cmdline()"]
        CC_ENV["compiler_mode_by_environ()"]
    end
    
    subgraph "Fuzzer_Logic [src/afl-fuzz.c]"
        AFL_STATE["afl_state_t"]
        INIT_ENV["read_afl_environment()"]
    end
    
    subgraph "Runtime_Logic [instrumentation/afl-compiler-rt.o.c]"
        RT_GLOBALS["__afl_area_ptr<br/>__afl_map_size<br/>__afl_ijon_bits"]
    end

    CLI --> CC_PARSE
    CLI --> AFL_STATE
    ENV --> CC_ENV
    ENV --> INIT_ENV
    DEFAULTS --> AFL_STATE
    DEFAULTS --> RT_GLOBALS
    
    CC_PARSE --> AFLCC_STATE
    CC_ENV --> AFLCC_STATE
    INIT_ENV --> AFL_STATE
```

**Sources:** [src/afl-cc.c:162-194](), [src/afl-cc.c:290-292](), [include/config.h:46-52](), [instrumentation/afl-compiler-rt.o.c:205-243](), [include/envs.h:31-132]()

---

## Environment Variables Reference

AFL++ exposes extensive functionality through `AFL_*` environment variables. These are centrally defined and tracked in `include/envs.h` [include/envs.h:31-132](). 

### Subsystem Categories
*   **Compiler Settings**: Control instrumentation modes via `AFL_CC_COMPILER` (values: `LLVM`, `LTO`, `GCC_PLUGIN`) [docs/env_variables.md:24-30](), enable sanitizers such as `AFL_USE_ASAN`, `AFL_USE_UBSAN`, or the new `AFL_USE_RTSAN` (Realtime Sanitizer) [docs/env_variables.md:104-120]().
*   **Instrumentation Features**: Enable C11 mode via `AFL_LLVM_C11` to record function local variable counts for queue scheduling [docs/Changelog.md:30-33](), or use `AFL_LLVM_BUG_*` flags (e.g., `AFL_LLVM_BUG_SCALAR`) to enable runtime oracles for bugs missed by ASan [docs/Changelog.md:113-132]().
*   **Fuzzer Core**: Manage execution timeouts (`AFL_HANG_TMOUT`), custom map sizes (`AFL_MAP_SIZE`), and input placeholders (`AFL_INPUT_PLACEHOLDER`) [include/envs.h:73-90]().
*   **Binary-Only Modes**: Specific flags for QEMU (e.g., `AFL_QEMU_MODE`), FRIDA (e.g., `AFL_FRIDA_PERSISTENT_ADDR`), and the new `qemu_bridge` mode [docs/Changelog.md:76-79]().
*   **Instrumentation Control**: Use `AFL_LLVM_ALLOWLIST` or `AFL_LLVM_DENYLIST` to filter which functions or files are instrumented [docs/Changelog.md:34-45]().

For a comprehensive list of all variables and their effects, see **[Environment Variables Reference](#9.1)**.

**Sources:** [include/envs.h:31-132](), [docs/env_variables.md:1-150](), [src/afl-cc.c:93-102](), [docs/Changelog.md:30-45](), [docs/Changelog.md:113-132]()

---

## Command-Line Options Reference

The `afl-fuzz` utility and associated tools use command-line flags to define the fuzzing campaign's parameters and behavior. These options are parsed during initialization.

### Primary Flag Categories
| Category | Flags | Description |
| :--- | :--- | :--- |
| **I/O** | `-i`, `-o` | Input seed directory and Output results directory [README.md:108-114](). |
| **Execution** | `-t`, `-m` | Timeout in ms and Memory limit in MB. Defaults are `EXEC_TIMEOUT` (1000ms) and `MEM_LIMIT` (0/disabled) [include/config.h:172-187](). |
| **Modes** | `-Q`, `-O`, `-U` | Enable QEMU, FRIDA, or Unicorn binary-only modes respectively [docs/INSTALL.md:175-176](). |
| **CmpLog** | `-c` | Specify a binary with CmpLog instrumentation for RedQueen-style solving [docs/fuzzing_in_depth.md:134-142](). |
| **Parallel** | `-M`, `-S` | Designate Main or Secondary instances for parallel fuzzing synchronization. |
| **Mutators** | `-x` | Path to a dictionary for syntax-aware mutation [README.md:115-115](). |
| **Misc** | `-I` | Call a tool when a new crash is found, receiving the crash as a parameter [docs/Changelog.md:94-95](). |

For detailed usage of each flag and auxiliary tools like `afl-cc`, `afl-cmin`, and `afl-tmin`, see **[Command-Line Options Reference](#9.2)**.

**Sources:** [README.md:108-115](), [include/config.h:172-187](), [docs/fuzzing_in_depth.md:134-142](), [docs/Changelog.md:94-95]()

---

## Usage Patterns and Best Practices

Successful fuzzing requires proper system preparation and campaign management. AFL++ provides tools to automate this, such as `afl-system-config` for tuning kernel parameters like `core_pattern` and shared memory settings [docs/INSTALL.md:115-120]().

### Campaign Workflow
1.  **Instrumentation**: Compile the target using `afl-cc`, selecting the appropriate mode (e.g., LTO, LLVM) [docs/fuzzing_in_depth.md:55-90]().
2.  **Corpus Preparation**: Minimize seeds to reduce redundant execution using tools like `afl-cmin` [docs/Changelog.md:12-13]().
3.  **Fuzzing**: Launch the campaign. Use `AFL_LLVM_CMPLOG=1` and `-c` to enable comparison logging for RedQueen-style solving [src/afl-fuzz-redqueen.c:297-301]().
4.  **Health Monitoring**: Use the new `afl-health` tool for advanced campaign checking and tips [docs/Changelog.md:22-24]().
5.  **Triage**: Replay crashes found in `output_dir/crashes/` by feeding them to the target [README.md:123-131]().

For practical examples and recommended workflows, see **[Usage Examples and Best Practices](#9.3)**.

**Sources:** [docs/INSTALL.md:115-120](), [docs/fuzzing_in_depth.md:7-15](), [src/afl-fuzz-redqueen.c:297-301](), [README.md:123-131](), [docs/Changelog.md:22-24]()

---

## Technical Reference Summary

The following diagram bridges the high-level configuration concepts to the specific code entities that implement them.

**Title: Configuration Structure Relationships**
```mermaid
classDiagram
    class afl_state_t {
        +u8* virgin_bits
        +u32 map_size
        +afl_forkserver_t fsrv
        +u64 start_time
    }
    class aflcc_state_t {
        +u8 compiler_mode
        +u8 instrument_mode
        +u8 cmplog_mode
        +u8** cc_params
    }
    class afl_forkserver_t {
        +u32 exec_tmout
        +u32 mem_limit
        +int control_fd
        +u8* trace_bits
    }

    afl_state_t *-- afl_forkserver_t : Manages Target Execution
    aflcc_state_t ..> afl_state_t : Configures Target Binary
    note for aflcc_state_t "Compiler state in src/afl-cc.c"
    note for afl_forkserver_t "Forkserver logic in instrumentation/afl-compiler-rt.o.c"
```

**Sources:** [src/afl-cc.c:162-194](), [instrumentation/afl-compiler-rt.o.c:205-230](), [include/config.h:46-47]()

---

