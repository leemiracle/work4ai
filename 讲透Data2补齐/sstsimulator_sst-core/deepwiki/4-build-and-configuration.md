<!-- source: DeepWiki mcp.deepwiki.com · repo sstsimulator/sst-core · page 4 Build and Configuration · fetched 2026-11-22 -->

# Build and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [autogen.sh](autogen.sh)
- [configure.ac](configure.ac)
- [doc/Doxyfile.in](doc/Doxyfile.in)
- [doc/Makefile.am](doc/Makefile.am)
- [scripts/sst-snippets.py](scripts/sst-snippets.py)
- [src/sst/core/config.cc](src/sst/core/config.cc)
- [src/sst/core/config.h](src/sst/core/config.h)
- [src/sst/core/configBase.cc](src/sst/core/configBase.cc)
- [src/sst/core/configBase.h](src/sst/core/configBase.h)
- [src/sst/core/configShared.cc](src/sst/core/configShared.cc)
- [src/sst/core/configShared.h](src/sst/core/configShared.h)
- [src/sst/core/main.cc](src/sst/core/main.cc)
- [src/sst/core/simulation.cc](src/sst/core/simulation.cc)
- [src/sst/core/simulation_impl.h](src/sst/core/simulation_impl.h)

</details>



## Purpose and Scope

This page provides an overview of SST-Core's build and configuration infrastructure, covering both build-time setup (compilation, dependency detection) and runtime configuration (command-line options, configuration files). This material bridges the gap between obtaining SST-Core source code and running simulations with the desired parameters.

For detailed information about specific subsystems:
- Build system mechanics and GNU Autotools details: see [Build System (Autotools)](#4.1)
- Runtime configuration options and command-line arguments: see [Runtime Configuration](#4.2)
- Configuration files used during simulation: see [Configuration System](#3.1)

---

## Architecture Overview

SST-Core employs a two-phase configuration approach: build-time configuration determines what capabilities are compiled into the binary, while runtime configuration controls simulation behavior. The following diagram illustrates how these phases interact:

```mermaid
graph TB
    subgraph "Build-Time Configuration"
        configure["configure.ac<br/>AC_INIT, AC_PROG_CXX"]
        autogen["autogen.sh<br/>Bootstrap Script"]
        makefiles["Makefile.am<br/>Build Rules"]
        
        deps["Dependency Detection<br/>SST_CHECK_MPI, SST_CHECK_PYTHON"]
        flags["Compiler Flags<br/>CXXFLAGS, CPPFLAGS"]
        
        autogen --> configure
        configure --> deps
        configure --> flags
        configure --> makefiles
    end
    
    subgraph "Build Artifacts"
        sstconfig["sst_config.h<br/>Compile-Time Defines"]
        buildinfo["build_info.h<br/>Version, Compiler Info"]
        sstconf["sstsimulator.conf<br/>Library Paths"]
        libsstcore["libsst-core.so<br/>Core Library"]
        sstsim["sstsim.x<br/>Main Executable"]
    end
    
    subgraph "Runtime Configuration"
        config["Config class<br/>config.h, config.cc"]
        configbase["ConfigBase<br/>Option Parsing"]
        configshared["ConfigShared<br/>Shared Options"]
        
        cmdline["Command-Line Args<br/>argc, argv"]
        envvars["Environment Variables<br/>SST_LIB_PATH"]
        
        config --> configbase
        config --> configshared
        cmdline --> config
        envvars --> config
    end
    
    configure --> sstconfig
    configure --> buildinfo
    configure --> sstconf
    makefiles --> libsstcore
    makefiles --> sstsim
    
    sstconfig --> libsstcore
    sstconf --> config
    sstsim --> config
    
    style configure fill:#f9f9f9
    style config fill:#f9f9f9
```

**Sources:** [configure.ac:1-274](), [autogen.sh:1-27](), [src/sst/core/config.h:1-621](), [src/sst/core/configBase.h:1-600]()

---

## Build-Time Configuration Flow

The build process follows the standard GNU Autotools chain, detecting system capabilities and dependencies before generating build files. The sequence proceeds as follows:

```mermaid
sequenceDiagram
    participant User
    participant autogen as autogen.sh
    participant configure as configure.ac
    participant checks as Dependency Checks
    participant output as Output Generation
    participant make as make
    
    User->>autogen: ./autogen.sh
    autogen->>autogen: Run libtoolize
    autogen->>autogen: Run aclocal
    autogen->>autogen: Run autoconf
    autogen->>autogen: Run automake
    autogen-->>User: Generate configure script
    
    User->>configure: ./configure [options]
    configure->>checks: Check for C/C++ compilers
    configure->>checks: SST_CHECK_MPI()
    configure->>checks: SST_CHECK_PYTHON()
    configure->>checks: SST_CHECK_HDF5()
    configure->>checks: SST_CHECK_LIBZ()
    
    checks-->>configure: Dependency results
    
    configure->>output: Generate sst_config.h
    configure->>output: Generate build_info.h
    configure->>output: Generate sstsimulator.conf
    configure->>output: Generate Makefile
    
    configure-->>User: Configuration complete
    
    User->>make: make
    make->>make: Compile sources
    make->>make: Link libsst-core.so
    make->>make: Link sstsim.x
    make-->>User: Build complete
```

**Sources:** [autogen.sh:1-27](), [configure.ac:1-274](), [Makefile.am:1-37]()

### Key Build-Time Components

| Component | Purpose | Output Files |
|-----------|---------|--------------|
| **configure.ac** | Main autoconf script defining build configuration | configure script |
| **autogen.sh** | Bootstrap script initializing autotools | Generated autotools files |
| **Makefile.am** | Automake template for build rules | Makefile |
| **config/** | M4 macros for SST-specific checks | Included in configure |
| **sst_config.h** | Compile-time feature defines | `#define SST_CONFIG_HAVE_MPI` |
| **build_info.h** | Version and compiler information | Git SHA, compiler version |
| **sstsimulator.conf** | Runtime library search paths | Element library locations |

**Sources:** [configure.ac:2-190](), [autogen.sh:1-27](), [Makefile.am:1-37]()

---

## Configuration Class Hierarchy

The runtime configuration system uses an inheritance hierarchy to separate concerns between the bootstrap wrapper (`sst`), info tools (`sst-info`), and the main simulation executable (`sstsim.x`):

```mermaid
classDiagram
    class ConfigBase {
        +parseCmdLine(argc, argv)
        +printUsage()
        +addOption()
        #options: vector~LongOption~
        #short_options_string: string
    }
    
    class ConfigShared {
        +getLibPath()
        #libpath_: string
        #addLibPath_: string
        #verbose_: int32_t
        #print_env_: bool
    }
    
    class Config {
        +checkConfigFile()
        +initialize(num_ranks)
        +serialize_order(ser)
        -num_threads_: uint32_t
        -configFile_: string
        -stop_at_: string
        -timeBase_: string
        -partitioner_: string
        -runMode_: SimulationRunMode
    }
    
    class OptionDefinition {
        <<interface>>
        +parse(arg): int
        +serialize(ser)
        +transfer(def)
    }
    
    class OptionDefinitionImpl~T~ {
        +value: T
        +parser: function
    }
    
    class OptionDefinitionPair~T,U~ {
        +value1: T
        +value2: U
    }
    
    ConfigBase <|-- ConfigShared
    ConfigShared <|-- Config
    ConfigBase o-- OptionDefinition
    OptionDefinition <|-- OptionDefinitionImpl
    OptionDefinition <|-- OptionDefinitionPair
```

**Sources:** [src/sst/core/configBase.h:36-600](), [src/sst/core/configShared.h:26-104](), [src/sst/core/config.h:42-621]()

### Option Definition Architecture

Configuration options are declared using macros that generate both the storage variable and accessor methods. The system supports multiple types of options:

| Option Type | Use Case | Example |
|-------------|----------|---------|
| **OptionDefinitionNoVar** | Information-only (--help, --version) | Version printing |
| **OptionDefinitionImpl\<T\>** | Single value storage | `num_threads_`, `stop_at_` |
| **OptionDefinitionPair\<T,U\>** | Dual value storage | `parallel_load_` and mode |

**Sources:** [src/sst/core/configBase.h:67-277](), [src/sst/core/config.h:106-621]()

---

## Configuration Sources and Precedence

SST-Core accepts configuration from multiple sources with a defined precedence order:

```mermaid
graph TB
    subgraph "Configuration Source Precedence"
        cmdline["1. Command-Line Arguments<br/>Highest Priority"]
        envvars["2. Environment Variables<br/>SST_LIB_PATH, etc."]
        sdlfile["3. SDL File Options<br/>Python/JSON config"]
        conffile["4. sstsimulator.conf<br/>System Configuration"]
        defaults["5. Default Values<br/>Lowest Priority"]
    end
    
    subgraph "Config Class Processing"
        parse["parseCmdLine()<br/>Parse argc/argv"]
        merge["Merge Sources<br/>Apply Precedence"]
        validate["Validate Options<br/>checkArgsAfterParsing()"]
        initialize["Initialize Simulation<br/>Simulation_impl::config"]
    end
    
    cmdline --> parse
    envvars --> merge
    sdlfile --> merge
    conffile --> merge
    defaults --> merge
    
    parse --> merge
    merge --> validate
    validate --> initialize
    
    style cmdline fill:#f9f9f9
    style merge fill:#f9f9f9
```

**Sources:** [src/sst/core/config.cc:286-309](), [src/sst/core/configShared.cc:73-152](), [src/sst/core/main.cc:798-1150]()

### Configuration Processing in main()

The main executable initializes configuration early in the startup sequence:

**Configuration Steps:**
1. **Command-line parsing** - [src/sst/core/main.cc:800-850]() calls `Config::parseCmdLine()`
2. **Environment processing** - [src/sst/core/configShared.cc:73-152]() resolves library paths
3. **Config validation** - [src/sst/core/config.cc:372-398]() checks file existence
4. **Serialization/broadcast** - [src/sst/core/main.cc:370-380]() for MPI parallel jobs
5. **Simulation initialization** - [src/sst/core/simulation.cc:242-261]() creates `Simulation_impl`

**Sources:** [src/sst/core/main.cc:798-1150](), [src/sst/core/config.cc:286-398]()

---

## Key Configuration Options

The `Config` class manages numerous configuration options organized by category. Here are the most frequently used:

### Basic Simulation Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--num-threads` | uint32_t | 1 | Threads per MPI rank |
| `--stop-at` | string | "0ns" | Simulation end time |
| `--timebase` | string | "1ps" | Core time unit |
| `--partitioner` | string | "sst.linear" | Graph partitioner |

**Sources:** [src/sst/core/config.h:166-232]()

### Advanced Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--parallel-load` | bool | false | Parallel graph construction |
| `--interthread-links` | bool | false | Direct thread-to-thread links |
| `--run-mode` | enum | BOTH | init/run/both phases |
| `--enable-profiling` | string | "" | Profile tools to enable |

**Sources:** [src/sst/core/config.h:319-455]()

### Checkpointing Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--checkpoint-enable` | bool | false | Enable checkpointing |
| `--checkpoint-prefix` | string | "checkpoint" | Checkpoint file prefix |
| `--checkpoint-sim-period` | string | "" | Checkpoint interval (sim time) |
| `--load-from-checkpoint` | bool | false | Restart from checkpoint |

**Sources:** [src/sst/core/config.h:582-621]()

---

## Build Configuration Detection

The configure script performs extensive system capability detection. The following diagram shows the major dependency checks:

```mermaid
graph TB
    subgraph "Compiler Detection"
        cxx["AC_PROG_CXX<br/>Find C++ compiler"]
        cxx17["AX_CXX_COMPILE_STDCXX_17<br/>Check C++17 support"]
        vendor["AX_COMPILER_VENDOR<br/>Detect compiler type"]
        
        cxx --> cxx17
        cxx17 --> vendor
    end
    
    subgraph "Required Dependencies"
        mpi["SST_CHECK_MPI<br/>MPI implementation"]
        python["SST_CHECK_PYTHON<br/>Python interpreter"]
        
        mpi --> mpiresult["AC_DEFINE SST_CONFIG_HAVE_MPI"]
        python --> pyresult["Set PYTHON_CPPFLAGS<br/>PYTHON_LDFLAGS"]
    end
    
    subgraph "Optional Dependencies"
        hdf5["SST_CHECK_HDF5<br/>HDF5 library"]
        libz["SST_CHECK_LIBZ<br/>zlib compression"]
        curses["SST_CHECK_CURSES<br/>Terminal library"]
        
        hdf5 --> hdf5result["sst_check_hdf5_happy"]
        libz --> libzresult["sst_check_libz_happy"]
        curses --> cursesresult["CURSES_LIBS"]
    end
    
    subgraph "Feature Options"
        mempool["SST_CHECK_MEM_POOL<br/>Memory pool support"]
        debug["SST_ENABLE_DEBUG_OUTPUT<br/>Debug logging"]
        profile["SST_ENABLE_CORE_PROFILE<br/>Profiling support"]
    end
    
    vendor --> flags["Set CXXFLAGS<br/>Compiler-specific"]
    
    style mpi fill:#f9f9f9
    style python fill:#f9f9f9
```

**Sources:** [configure.ac:25-162]()

### Generated Configuration Headers

The build process generates two key header files with configuration information:

**sst_config.h** (generated from configure):
- `SST_CONFIG_HAVE_MPI` - MPI support enabled
- `SST_CONFIG_HAVE_PYTHON` - Python bindings available
- `SST_CXXFLAGS` - Compiler flags used
- Feature macros for optional dependencies

**build_info.h** (generated from template):
- `SSTCORE_GIT_BRANCH` - Git branch name
- `SSTCORE_GIT_HEADSHA` - Git commit hash
- `PACKAGE_VERSION` - SST version string
- Compiler version information

**Sources:** [configure.ac:23-189](), [src/sst/core/config.h:12-24]()

---

## Runtime Configuration Usage

The configuration object is used throughout the simulation lifecycle. The following shows how `main()` initializes and uses the configuration:

```mermaid
sequenceDiagram
    participant main as main()
    participant Config as Config class
    participant Simulation as Simulation_impl
    participant Factory as Factory
    
    main->>Config: parseCmdLine(argc, argv)
    Config->>Config: Parse options
    Config->>Config: Validate arguments
    Config-->>main: Return status
    
    main->>Config: checkConfigFile()
    Config->>Config: Verify SDL file exists
    
    main->>Config: initialize(num_ranks)
    Config->>Config: Set up for MPI
    
    main->>Factory: Load element libraries
    Note over Factory: Uses libpath from Config
    
    main->>Simulation: createSimulation(config)
    Simulation->>Simulation: Store static config reference
    Simulation->>Config: Access runMode()
    Simulation->>Config: Access num_threads()
    Simulation->>Config: Access timeBase()
    
    Note over Simulation: Throughout lifecycle,<br/>accesses Config for parameters
```

**Sources:** [src/sst/core/main.cc:798-850](), [src/sst/core/simulation.cc:148-351]()

### Static Configuration Access

The `Config` object is stored as a static member in `Simulation_impl` and accessed throughout the simulation:

```cpp
// Static member in Simulation_impl
static Config config;

// Accessed in various subsystems
std::string output_dir = Simulation_impl::config.output_directory();
int num_threads = Simulation_impl::config.num_threads();
SimulationRunMode mode = Simulation_impl::config.runMode();
```

**Sources:** [src/sst/core/simulation_impl.h:126-175](), [src/sst/core/simulation.cc:148-150]()

---

## Configuration Serialization

For checkpoint/restart functionality, the `Config` object is serialized and transmitted across MPI ranks. The serialization process uses the `OptionDefinition` infrastructure:

```mermaid
graph LR
    subgraph "Serialization Process"
        ser_order["serialize_order()<br/>Loop over options"]
        opt_ser["OptionDefinition::serialize()<br/>For each option"]
        impl_ser["option_serialize_data~T~<br/>Type-specific"]
    end
    
    subgraph "Operations"
        checkpoint["Checkpoint Write<br/>PACK mode"]
        restart["Restart Read<br/>UNPACK mode"]
        broadcast["MPI Broadcast<br/>Comms::broadcast()"]
    end
    
    ser_order --> opt_ser
    opt_ser --> impl_ser
    
    impl_ser --> checkpoint
    impl_ser --> restart
    impl_ser --> broadcast
    
    style ser_order fill:#f9f9f9
```

**Sources:** [src/sst/core/config.cc:300-308](), [src/sst/core/config.cc:311-333](), [src/sst/core/main.cc:370-380]()

### Checkpoint-Aware Options

Options are annotated to control their behavior during checkpoint/restart:

- **'R' annotation** - Option carries through checkpoint to restart
- **'X' annotation** - Option cannot be overridden on restart command line
- **Merge logic** - [src/sst/core/config.cc:311-333]() handles option precedence

**Sources:** [src/sst/core/config.h:351-358](), [src/sst/core/config.cc:311-333]()

---

## Library Path Resolution

The library path determines where SST searches for element libraries. Resolution follows a specific precedence:

```mermaid
graph TB
    cmdline["--lib-path<br/>(overwrites all)"]
    addpath["--add-lib-path<br/>(prepends to path)"]
    envvar["SST_LIB_PATH<br/>environment variable"]
    conffile["sstsimulator.conf<br/>*_LIBDIR entries"]
    ldpath["LD_LIBRARY_PATH<br/>(for initial load only)"]
    
    decision{"--lib-path set?"}
    
    cmdline --> decision
    decision -->|Yes| use_cmdline["Use --lib-path<br/>as base"]
    decision -->|No| collect["Collect paths:<br/>1. SST_LIB_PATH<br/>2. conf LIBDIRs"]
    
    collect --> prepend{"--add-lib-path?"}
    use_cmdline --> prepend
    
    prepend -->|Yes| addpath
    addpath --> finalpath["Final library path"]
    prepend -->|No| finalpath
    
    style decision fill:#f9f9f9
    style finalpath fill:#f9f9f9
```

**Sources:** [src/sst/core/configShared.cc:73-152]()

### sstsimulator.conf Format

The system configuration file contains library paths and other settings:

```ini
[SSTCore]
LIBDIR=/usr/local/lib/sstcore
VERBOSE=0

[Elements]
ELEMENT_LIBDIR=/usr/local/lib/sst-elements
```

**Sources:** [src/sst/core/configShared.cc:98-130]()

---

## Summary

SST-Core's build and configuration system provides flexibility through:

1. **Build-time configuration** via GNU Autotools detects system capabilities and dependencies
2. **Compile-time defines** in `sst_config.h` control feature availability
3. **Runtime configuration** via the `Config` class hierarchy manages simulation parameters
4. **Multiple configuration sources** with defined precedence (command-line > environment > config file > defaults)
5. **Serialization support** enables checkpoint/restart and MPI broadcast of configuration
6. **Extensible option system** using `OptionDefinition` templates for type-safe parsing

The system balances ease-of-use for common cases with flexibility for advanced scenarios, while maintaining clear separation between build-time capabilities and runtime behavior.

**Sources:** [configure.ac:1-274](), [src/sst/core/config.h:1-621](), [src/sst/core/configBase.h:1-600](), [src/sst/core/simulation.cc:1-1650](), [src/sst/core/main.cc:1-1500]()

---

