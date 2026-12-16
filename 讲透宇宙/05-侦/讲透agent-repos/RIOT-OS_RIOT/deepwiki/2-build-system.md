<!-- source: DeepWiki mcp.deepwiki.com · repo RIOT-OS/RIOT · page 2 Build System · fetched 2026-11-19 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.base](Makefile.base)
- [Makefile.features](Makefile.features)
- [Makefile.include](Makefile.include)
- [dist/Makefile](dist/Makefile)
- [dist/testbed-support/Makefile.iotlab](dist/testbed-support/Makefile.iotlab)
- [dist/testbed-support/README.iotlab.md](dist/testbed-support/README.iotlab.md)
- [dist/tools/buildsystem_sanity_check/check.sh](dist/tools/buildsystem_sanity_check/check.sh)
- [dist/tools/buildsystem_sanity_check/get_dockerhub_digests.py](dist/tools/buildsystem_sanity_check/get_dockerhub_digests.py)
- [examples/basic/hello-world/README.md](examples/basic/hello-world/README.md)
- [makefiles/application.inc.mk](makefiles/application.inc.mk)
- [makefiles/arch/avr8.inc.mk](makefiles/arch/avr8.inc.mk)
- [makefiles/boards.inc.mk](makefiles/boards.inc.mk)
- [makefiles/cargo-settings.inc.mk](makefiles/cargo-settings.inc.mk)
- [makefiles/cargo-targets.inc.mk](makefiles/cargo-targets.inc.mk)
- [makefiles/cflags.inc.mk](makefiles/cflags.inc.mk)
- [makefiles/color.inc.mk](makefiles/color.inc.mk)
- [makefiles/docker.inc.mk](makefiles/docker.inc.mk)
- [makefiles/info-global.inc.mk](makefiles/info-global.inc.mk)
- [makefiles/info.inc.mk](makefiles/info.inc.mk)
- [makefiles/scan-build.inc.mk](makefiles/scan-build.inc.mk)
- [makefiles/toolchain/afl.inc.mk](makefiles/toolchain/afl.inc.mk)
- [makefiles/toolchain/gnu.inc.mk](makefiles/toolchain/gnu.inc.mk)
- [makefiles/toolchain/llvm.inc.mk](makefiles/toolchain/llvm.inc.mk)
- [makefiles/tools/gdb.inc.mk](makefiles/tools/gdb.inc.mk)
- [makefiles/tools/riotgen.inc.mk](makefiles/tools/riotgen.inc.mk)
- [makefiles/utils/ansi.mk](makefiles/utils/ansi.mk)
- [makefiles/utils/ansi_special.mk](makefiles/utils/ansi_special.mk)
- [makefiles/vars.inc.mk](makefiles/vars.inc.mk)
- [sys/rust_riotmodules/Cargo.toml](sys/rust_riotmodules/Cargo.toml)
- [sys/rust_riotmodules/src/lib.rs](sys/rust_riotmodules/src/lib.rs)

</details>



## Purpose and Scope

RIOT's build system is a sophisticated GNU Make-based infrastructure that handles cross-compilation for embedded targets, dependency resolution, module management, and toolchain abstraction. This document provides a high-level overview of the build system architecture, configuration, and build flow.

For detailed information about specific subsystems:
- For Makefile structure and orchestration, see [Makefile Infrastructure](#2.1)
- For module definitions and dependency resolution, see [Module and Dependency System](#2.2)
- For board and CPU configuration mechanisms, see [Board and CPU Support](#2.3)
- For documentation generation and CI integration, see [Documentation and CI](#2.4)

For core OS components that are built by this system, see [Core OS Architecture](#3). For hardware platform support, see [Hardware Support](#5).

---

## Build System Architecture

The build system follows a multi-stage pipeline that transforms application code and configuration into executable binaries for embedded targets.

**Build System Flow**

```mermaid
graph TD
    subgraph "Input"
        AppMakefile["Application Makefile<br/>(APPLICATION, BOARD, USEMODULE)"]
        BoardConfig["Board Configuration<br/>(BOARDDIR/Makefile.features)"]
        CPUConfig["CPU Configuration<br/>(RIOTCPU/*/Makefile.features)"]
        CmdLine["Command Line<br/>(make BOARD=x)"]
    end
    
    subgraph "Configuration Resolution"
        BoardSelect["Board Selection<br/>board_alias.inc.mk"]
        FeatureCheck["Feature Validation<br/>features_check.inc.mk"]
        DepResolution["Dependency Resolution<br/>dependency_resolution.inc.mk"]
        ToolchainSelect["Toolchain Selection<br/>toolchain/*.inc.mk"]
    end
    
    subgraph "Build Configuration Files"
        MakefileInc["Makefile.include"]
        MakefileDep["Makefile.dep"]
        MakefileFeatures["Makefile.features"]
        Pseudomodules["pseudomodules.inc.mk"]
        DefaultModules["defaultmodules_regular.inc.mk"]
    end
    
    subgraph "Compilation"
        AutoInit["Auto-Init Discovery<br/>MODULE_LIST_DIR"]
        ModuleBuild["Module Compilation<br/>Makefile.base"]
        ApplicationBuild["Application Build<br/>application.inc.mk"]
        PackageBuild["Package Build<br/>pkg-build target"]
    end
    
    subgraph "Linking"
        CollectObjects["Collect Objects<br/>BASELIBS"]
        Link["Link Binary<br/>_LINK command"]
        GenerateOutputs["Generate Outputs<br/>HEXFILE, BINFILE"]
    end
    
    subgraph "Outputs"
        ELFFILE["ELFFILE<br/>(debug binary)"]
        HEXFILE["HEXFILE<br/>(flash image)"]
        BINFILE["BINFILE<br/>(raw binary)"]
        CompileCommands["compile_commands.json"]
    end
    
    AppMakefile --> BoardSelect
    BoardConfig --> FeatureCheck
    CPUConfig --> FeatureCheck
    CmdLine --> BoardSelect
    
    BoardSelect --> FeatureCheck
    FeatureCheck --> DepResolution
    DepResolution --> ToolchainSelect
    
    ToolchainSelect --> MakefileInc
    MakefileInc --> MakefileDep
    MakefileDep --> MakefileFeatures
    MakefileFeatures --> Pseudomodules
    Pseudomodules --> DefaultModules
    
    DefaultModules --> AutoInit
    AutoInit --> ModuleBuild
    ModuleBuild --> ApplicationBuild
    ApplicationBuild --> PackageBuild
    
    PackageBuild --> CollectObjects
    CollectObjects --> Link
    Link --> GenerateOutputs
    
    GenerateOutputs --> ELFFILE
    GenerateOutputs --> HEXFILE
    GenerateOutputs --> BINFILE
    ModuleBuild --> CompileCommands
```

Sources: [Makefile.include:1-1063](), [Makefile.base:1-198](), [makefiles/application.inc.mk:1-24]()

---

## Entry Point: Makefile.include

The build system's main entry point is `$(RIOTBASE)/Makefile.include`, which must be included at the end of every application Makefile. This file orchestrates the entire build process.

**Key Responsibilities of Makefile.include:**

| Stage | File/Section | Responsibility |
|-------|--------------|----------------|
| Initialization | [Makefile.include:1-162]() | Set up directory variables, validate paths |
| Board Resolution | [Makefile.include:245-260]() | Find `BOARDDIR` from `BOARD` name |
| Feature Processing | [Makefile.include:386-409]() | Load and validate features |
| Module Resolution | [Makefile.include:395-418]() | Resolve module dependencies |
| Toolchain Setup | [Makefile.include:465-467]() | Include toolchain-specific configuration |
| Build Orchestration | [Makefile.include:702-767]() | Define build rules and targets |

**Critical Variables Defined:**

```mermaid
graph LR
    subgraph "Directory Variables"
        RIOTBASE["RIOTBASE<br/>(RIOT root)"]
        RIOTCPU["RIOTCPU<br/>(CPU directory)"]
        RIOTBOARD["RIOTBOARD<br/>(boards directory)"]
        BOARDDIR["BOARDDIR<br/>(specific board)"]
        BINDIR["BINDIR<br/>(build output)"]
    end
    
    subgraph "Configuration Variables"
        BOARD["BOARD"]
        CPU["CPU"]
        CPU_MODEL["CPU_MODEL"]
        TOOLCHAIN["TOOLCHAIN"]
        APPLICATION["APPLICATION"]
    end
    
    subgraph "Module Variables"
        USEMODULE["USEMODULE"]
        DISABLE_MODULE["DISABLE_MODULE"]
        DEFAULT_MODULE["DEFAULT_MODULE"]
        FEATURES_REQUIRED["FEATURES_REQUIRED"]
        FEATURES_PROVIDED["FEATURES_PROVIDED"]
    end
    
    RIOTBASE --> RIOTCPU
    RIOTBASE --> RIOTBOARD
    RIOTBOARD --> BOARDDIR
    RIOTBASE --> BINDIR
    
    BOARD --> BOARDDIR
    BOARDDIR --> CPU
    CPU --> CPU_MODEL
    
    USEMODULE --> FEATURES_REQUIRED
    FEATURES_PROVIDED --> FEATURES_REQUIRED
```

Sources: [Makefile.include:44-161](), [makefiles/vars.inc.mk:1-160]()

---

## Application Makefile Structure

Every RIOT application must define a minimal Makefile that sets required variables and includes `Makefile.include`.

**Minimal Application Makefile:**

```makefile
APPLICATION = my_app
BOARD ?= native
RIOTBASE ?= $(CURDIR)/../..

USEMODULE += shell
USEMODULE += ztimer_msec

include $(RIOTBASE)/Makefile.include
```

**Required Variables:**

| Variable | Purpose | Example |
|----------|---------|---------|
| `APPLICATION` | Application name (must not be empty) | `my_app` |
| `BOARD` | Target board (typically `?=` for override) | `native`, `samr21-xpro` |
| `RIOTBASE` | Absolute path to RIOT root | `$(CURDIR)/../..` |

**Common Optional Variables:**

| Variable | Purpose | Default |
|----------|---------|---------|
| `USEMODULE` | Modules to include | Empty |
| `USEPKG` | External packages to include | Empty |
| `FEATURES_REQUIRED` | Required hardware/software features | Empty |
| `DISABLE_MODULE` | Default modules to exclude | Empty |
| `CFLAGS` | Additional compiler flags | See [makefiles/cflags.inc.mk]() |
| `DEVELHELP` | Enable development helpers | `0` |
| `QUIET` | Suppress build output | `1` |

Sources: [dist/Makefile:1-55](), [Makefile.include:355-357](), [examples/basic/hello-world/README.md:1-21]()

---

## Build Configuration Variables

The build system uses a hierarchical variable system to configure compilation, linking, and flashing.

**Variable Categories and Export Status**

```mermaid
graph TB
    subgraph "Application-Level Variables"
        APP_VAR["APPLICATION<br/>BOARD<br/>USEMODULE<br/>USEPKG"]
    end
    
    subgraph "Board/CPU Variables (exported)"
        BOARD_VAR["CPU (exported)<br/>CPU_MODEL (exported)<br/>CPU_ARCH (exported)<br/>CPU_FAM (exported)"]
    end
    
    subgraph "Toolchain Variables (exported)"
        TOOL_VAR["CC (exported)<br/>CXX (exported)<br/>LINK (exported)<br/>TOOLCHAIN (exported)"]
    end
    
    subgraph "Build Flags (exported)"
        FLAG_VAR["CFLAGS (exported)<br/>INCLUDES (exported)<br/>LINKFLAGS (not exported)"]
    end
    
    subgraph "Directory Variables (exported)"
        DIR_VAR["RIOTBASE (exported)<br/>BINDIR (exported)<br/>APPDIR (exported)"]
    end
    
    subgraph "Feature Variables"
        FEAT_VAR["FEATURES_REQUIRED<br/>FEATURES_PROVIDED<br/>FEATURES_USED"]
    end
    
    APP_VAR --> BOARD_VAR
    BOARD_VAR --> TOOL_VAR
    TOOL_VAR --> FLAG_VAR
    DIR_VAR --> APP_VAR
    BOARD_VAR --> FEAT_VAR
```

**Variables That Must NOT Be Exported:**

The build system explicitly prevents certain variables from being exported to avoid unintended side effects and performance issues. These are enforced by [dist/tools/buildsystem_sanity_check/check.sh:99-173]():

| Variable | Reason Not Exported |
|----------|---------------------|
| `FLASHFILE`, `TERMPROG`, `FLASHER` | Only needed in top-level targets, not submakes |
| `LINKFLAGS`, `LINKER_SCRIPT` | Evaluated late; exporting causes performance issues |
| `USEMODULE_INCLUDES` | Built incrementally; exporting would fix value too early |
| `APPDEPS`, `BUILDDEPS`, `DEBUGDEPS` | Target-specific dependencies |

Sources: [makefiles/vars.inc.mk:1-160](), [dist/tools/buildsystem_sanity_check/check.sh:99-173]()

---

## Build Process Stages

### Configuration Resolution

Before compilation begins, the build system resolves board, CPU, features, and module dependencies.

**Configuration Resolution Order:**

```mermaid
graph TD
    Start["Application Makefile<br/>includes Makefile.include"]
    
    ResolveBoard["Board Alias Resolution<br/>board_alias.inc.mk"]
    
    LoadBoardFeatures["Load Board Features<br/>BOARDDIR/Makefile.features"]
    
    LoadCPUFeatures["Load CPU Features<br/>RIOTCPU/CPU/Makefile.features"]
    
    CheckArch["Add Architecture Features<br/>arch_*, cpu_core_*"]
    
    LoadPseudo["Load Pseudomodules<br/>pseudomodules.inc.mk"]
    
    LoadDefault["Load Default Modules<br/>defaultmodules_regular.inc.mk"]
    
    ResolveModules["Resolve Module Dependencies<br/>dependency_resolution.inc.mk"]
    
    ValidateFeatures["Validate Features<br/>features_check.inc.mk"]
    
    CheckConflicts["Check for Conflicts<br/>FEATURES_CONFLICT"]
    
    SelectToolchain["Select Toolchain<br/>TOOLCHAIN (gnu/llvm)"]
    
    SetupCompiler["Setup Compiler Flags<br/>cflags.inc.mk"]
    
    Start --> ResolveBoard
    ResolveBoard --> LoadBoardFeatures
    LoadBoardFeatures --> LoadCPUFeatures
    LoadCPUFeatures --> CheckArch
    CheckArch --> LoadPseudo
    LoadPseudo --> LoadDefault
    LoadDefault --> ResolveModules
    ResolveModules --> ValidateFeatures
    ValidateFeatures --> CheckConflicts
    CheckConflicts --> SelectToolchain
    SelectToolchain --> SetupCompiler
```

Sources: [Makefile.include:386-535](), [Makefile.features:1-46]()

### Module Compilation

Each module is compiled using `Makefile.base`, which discovers source files and compiles them into object files.

**Module Compilation Flow (Makefile.base):**

| Step | Code Reference | Description |
|------|----------------|-------------|
| 1. Auto-discovery | [Makefile.base:40-72]() | Find `*.c`, `*.cpp`, `*.s`, `*.S` files unless `NO_AUTO_SRC=1` |
| 2. Submodule handling | [Makefile.base:40-56]() | If `SUBMODULES=1`, select sources based on `USEMODULE` |
| 3. Dependency generation | [Makefile.base:162-193]() | Generate `.d` files with header dependencies |
| 4. Compilation | [Makefile.base:162-183]() | Compile to `$(BINDIR)/$(MODULE)/*.o` |
| 5. LTO handling | [Makefile.base:156]() | Add `LTOFLAGS` to objects in `OBJC_LTO` |

**Object File Organization:**

```
$(BINDIR)/
└── $(MODULE)/
    ├── file1.o
    ├── file1.d       # dependency file
    ├── file2.o
    ├── file2.d
    └── subdir/
        ├── file3.o
        └── file3.d
```

Sources: [Makefile.base:1-198](), [makefiles/application.inc.mk:1-24]()

### Linking

The linking stage collects all compiled modules and links them into the final executable.

**Link Command Construction:**

The link command is defined in [Makefile.include:706-711]():

```makefile
_LINK = $(if $(CPPMIX),$(LINKXX),$(LINK)) \
        $$(find $(BASELIBS:%.module=$(BINDIR)/%/) -name "*.o" | sort) \
        $(ARCHIVES_GROUP) \
        $(LINKFLAGS) \
        $(LINKFLAGPREFIX)-Map=$(BINDIR)/$(APPLICATION).map
```

**Link Inputs:**

| Input | Variable | Description |
|-------|----------|-------------|
| Object files | `BASELIBS` → `*.o` | All `.o` files from compiled modules |
| Archives | `ARCHIVES` | Static libraries (`.a` files) |
| Link flags | `LINKFLAGS` | Linker flags from CPU, board, toolchain |
| Linker script | `LD_SCRIPTS` | Memory layout definition |

Sources: [Makefile.include:702-734]()

---

## Toolchain Support

RIOT supports multiple toolchains through abstraction in `makefiles/toolchain/*.inc.mk`.

**Toolchain Selection and Variables:**

```mermaid
graph LR
    subgraph "Toolchain Selection"
        TOOLCHAIN_VAR["TOOLCHAIN variable<br/>(default: gnu)"]
        GCC_Alias["'gcc' → 'gnu'"]
        Clang_Alias["'clang' → 'llvm'"]
    end
    
    subgraph "GNU Toolchain"
        GNU_CC["CC = PREFIX-gcc"]
        GNU_CXX["CXX = PREFIX-g++"]
        GNU_LINK["LINK = PREFIX-gcc"]
        GNU_AR["AR = PREFIX-ar"]
    end
    
    subgraph "LLVM Toolchain"
        LLVM_CC["CC = clang"]
        LLVM_CXX["CXX = clang++"]
        LLVM_LINK["LINK = PREFIX-gcc"]
        LLVM_AR["AR = llvm-ar"]
    end
    
    TOOLCHAIN_VAR --> GCC_Alias
    TOOLCHAIN_VAR --> Clang_Alias
    GCC_Alias --> GNU_CC
    GNU_CC --> GNU_CXX
    GNU_CXX --> GNU_LINK
    GNU_LINK --> GNU_AR
    
    Clang_Alias --> LLVM_CC
    LLVM_CC --> LLVM_CXX
    LLVM_CXX --> LLVM_LINK
    LLVM_LINK --> LLVM_AR
```

**Toolchain Files:**

| File | Toolchain | Key Settings |
|------|-----------|--------------|
| [makefiles/toolchain/gnu.inc.mk:1-51]() | GNU (GCC) | `CC=PREFIX-gcc`, `AR=PREFIX-ar`, GDB debugging |
| [makefiles/toolchain/llvm.inc.mk:1-102]() | LLVM (Clang) | `CC=clang`, cross-compilation via `-target`, GCC includes |
| [makefiles/toolchain/afl.inc.mk:1-7]() | AFL (fuzzing) | Wraps GNU with `afl-gcc` |

**LLVM-Specific Considerations:**

LLVM/Clang uses GCC's standard library on Linux, requiring extraction of include paths from GCC [makefiles/toolchain/llvm.inc.mk:45-76]().

Sources: [makefiles/toolchain/gnu.inc.mk:1-51](), [makefiles/toolchain/llvm.inc.mk:1-102](), [Makefile.include:217-227]()

---

## Docker Integration

RIOT supports building inside Docker containers for reproducible builds with consistent toolchains.

**Docker Build Flow:**

```mermaid
graph TD
    HostMake["Host: make all"]
    CheckDocker["Check BUILD_IN_DOCKER"]
    InDocker{"Inside Docker?"}
    
    MountDirs["Mount Directories:<br/>RIOTBASE → DOCKER_RIOTBASE<br/>APPDIR → DOCKER_APPDIR"]
    
    SetEnv["Set Environment:<br/>DOCKER_ENV_VARS<br/>DOCKER_OVERRIDE_CMDLINE"]
    
    RunContainer["docker run with riotbuild image"]
    
    ContainerMake["Container: make all<br/>(BUILD_IN_DOCKER=0)"]
    
    ActualBuild["Execute Build<br/>(compilation, linking)"]
    
    CopyArtifacts["Artifacts in mounted<br/>BINDIR available on host"]
    
    HostMake --> CheckDocker
    CheckDocker -->|BUILD_IN_DOCKER=1| InDocker
    InDocker -->|No| MountDirs
    MountDirs --> SetEnv
    SetEnv --> RunContainer
    RunContainer --> ContainerMake
    ContainerMake --> ActualBuild
    ActualBuild --> CopyArtifacts
    
    InDocker -->|Yes| ActualBuild
```

**Docker Configuration Variables:**

| Variable | Default | Purpose |
|----------|---------|---------|
| `BUILD_IN_DOCKER` | `0` | Enable Docker build |
| `DOCKER_IMAGE` | `riot/riotbuild@sha256:...` | Docker image to use |
| `DOCKER_BUILD_ROOT` | `/data/riotbuild` | Base directory in container |
| `DOCKER_RIOTBASE` | `$(DOCKER_BUILD_ROOT)/riotbase` | RIOT location in container |

**Directory Mapping:**

The build system maps host directories to container paths [makefiles/docker.inc.mk:213-243]():
- Directories inside `RIOTBASE` are mapped relative to `DOCKER_RIOTBASE`
- External directories (e.g., `EXTERNAL_MODULE_DIRS`) are mounted to `$(DOCKER_BUILD_ROOT)/external/`

Sources: [makefiles/docker.inc.mk:1-396](), [Makefile.include:724-726]()

---

## Common Build Targets

The build system provides numerous targets for building, flashing, debugging, and testing.

**Primary Build Targets:**

| Target | Definition | Purpose |
|--------|------------|---------|
| `all` | [Makefile.include:243]() | Default target; builds binary (depends on `link`) |
| `link` | [Makefile.include:728-731]() | Links all modules into `ELFFILE` |
| `clean` | [Makefile.include:809-814]() | Remove build artifacts from `BINDIR` |
| `flash` | [Makefile.include:841-842]() | Build and flash to hardware |
| `term` | [Makefile.include:868-870]() | Open serial terminal |
| `debug` | [Makefile.include:893-895]() | Start debugger |

**Intermediate Targets:**

```mermaid
graph LR
    all["all"] --> link["link"]
    link --> BUILD_FILES["BUILD_FILES<br/>(ELFFILE, BINFILE, HEXFILE)"]
    BUILD_FILES --> ELFFILE["ELFFILE<br/>($(BINDIR)/$(APPLICATION).elf)"]
    BUILD_FILES --> BINFILE["BINFILE<br/>(*.bin)"]
    BUILD_FILES --> HEXFILE["HEXFILE<br/>(*.hex)"]
    
    link --> BASELIBS["BASELIBS<br/>(compiled modules)"]
    BASELIBS --> APP_MODULE["$(APPLICATION_MODULE).module"]
    BASELIBS --> SYS_MODULES["sys/*.module"]
    BASELIBS --> DRIVER_MODULES["drivers/*.module"]
    
    APP_MODULE --> pkg-build["pkg-build<br/>(external packages)"]
    pkg-build --> BUILDDEPS["BUILDDEPS<br/>(headers, generated files)"]
```

**Information Targets:**

| Target | Output | Reference |
|--------|--------|-----------|
| `info-build` | Complete build configuration | [makefiles/info.inc.mk:33-128]() |
| `info-boards-supported` | Boards compatible with app | [makefiles/info-global.inc.mk:151-152]() |
| `info-modules` | List of `USEMODULE` | [makefiles/info.inc.mk:231-232]() |
| `info-features-missing` | Missing required features | [makefiles/info.inc.mk:246-247]() |

Sources: [Makefile.include:601-603](), [makefiles/info.inc.mk:1-280]()

---

## Build Outputs and Artifacts

The build system generates multiple output files in `$(BINDIR)` for different purposes.

**Build Artifact Directory Structure:**

```
$(BINDIR)/                              # Usually $(APPDIR)/bin/$(BOARD)/
├── $(APPLICATION).elf                  # ELFFILE: Debug binary with symbols
├── $(APPLICATION).hex                  # HEXFILE: Intel HEX format
├── $(APPLICATION).bin                  # BINFILE: Raw binary
├── $(APPLICATION).map                  # MAPFILE: Linker map
├── $(APPLICATION).lst                  # LSTFILE: Disassembly listing
├── riotbuild/
│   └── riotbuild.h                     # RIOTBUILD_CONFIG_HEADER_C
├── $(MODULE)/
│   ├── *.o                             # Object files
│   └── *.d                             # Dependency files
├── target/                             # CARGO_TARGET_DIR (Rust)
└── compile_commands.json               # For IDE/clangd
```

**Output File Variables and Generation:**

| Variable | Default | Generated By | Purpose |
|----------|---------|--------------|---------|
| `ELFFILE` | `$(BINDIR)/$(APPLICATION).elf` | Linker | Executable with debug symbols |
| `HEXFILE` | `$(ELFFILE:.elf=.hex)` | [Makefile.include:756-757]() | Flash programming (Intel HEX) |
| `BINFILE` | `$(ELFFILE:.elf=.bin)` | [Makefile.include:759-760]() | Flash programming (raw binary) |
| `LSTFILE` | `$(ELFFILE:.elf=.lst)` | [Makefile.include:762-765]() | Disassembly for debugging |
| `FLASHFILE` | Board/programmer-specific | Various | Actual file used for flashing |

**compile_commands.json Generation:**

The `compile-commands` target [Makefile.include:715-722]() generates a compilation database for IDE integration (clangd, etc.). It collects compilation flags from all modules.

Sources: [Makefile.include:631-669](), [Makefile.include:715-722]()

---

## Build System Sanity Checks

The build system includes extensive sanity checks to prevent common configuration errors.

**Sanity Check Categories:**

```mermaid
graph TB
    subgraph "Variable Export Checks"
        NoExport["FLASHFILE, TERMPROG, LINKFLAGS<br/>must not be exported"]
        OnlyVars["CPU_ARCH, TOOLCHAIN<br/>exported only in vars.inc.mk"]
    end
    
    subgraph "Feature Checks"
        NoFeatureParsing["Modules must not check<br/>FEATURES_PROVIDED/REQUIRED"]
        FeaturesInMakefile["FEATURES_PROVIDED only in<br/>Makefile.features"]
    end
    
    subgraph "Structure Checks"
        BoardNoInclude["Boards must not include<br/>CPU Makefiles directly"]
        CPUInFeatures["CPU/CPU_MODEL defined in<br/>Makefile.features only"]
        NoPseudoInDep["No PSEUDOMODULES in<br/>Makefile.dep"]
    end
    
    subgraph "Application Checks"
        BoardQMark["Use BOARD ?= not BOARD ="]
        NoInsufficient["BOARD_INSUFFICIENT_MEMORY<br/>in Makefile.ci not Makefile"]
        NoDevelhelp["Use DEVELHELP=1 not<br/>CFLAGS+=-DDEVELHELP"]
    end
    
    NoExport --> OnlyVars
    NoFeatureParsing --> FeaturesInMakefile
    BoardNoInclude --> CPUInFeatures
    CPUInFeatures --> NoPseudoInDep
    BoardQMark --> NoInsufficient
    NoInsufficient --> NoDevelhelp
```

**Enforcement Mechanism:**

The sanity check script [dist/tools/buildsystem_sanity_check/check.sh:1-450]() runs in CI and performs git grep searches for violations:

- **Check functions** (e.g., `check_not_exporting_variables` [dist/tools/buildsystem_sanity_check/check.sh:146-173]())
- **Pattern matching** using `git grep` with line numbers
- **GitHub annotations** for CI integration [dist/tools/buildsystem_sanity_check/check.sh:28-44]()

**Example: Preventing Feature Parsing in Modules**

[dist/tools/buildsystem_sanity_check/check.sh:50-75]() prevents modules from checking `FEATURES_PROVIDED`/`REQUIRED` because:
1. Modules should check `USEMODULE` instead
2. Feature handling is centralized in the build system
3. Prevents circular dependencies

Sources: [dist/tools/buildsystem_sanity_check/check.sh:1-450]()

---

## Rust Integration

RIOT supports Rust modules through Cargo integration, with careful environment setup to use the same compilation flags as C code.

**Rust Build Integration:**

```mermaid
graph TD
    AppWithRust["Application with<br/>APPLICATION_RUST_MODULE"]
    
    AddFeature["FEATURES_REQUIRED += rust_target"]
    
    AddToBaselibs["BASELIBS += $(APPLICATION_RUST_MODULE).module"]
    
    CargoSettings["Configure Cargo:<br/>CARGO_PROFILE, CARGO_TARGET_DIR"]
    
    CompileCommands["Generate compile_commands.json<br/>for C headers"]
    
    CargoBuild["cargo build with<br/>RIOT_COMPILE_COMMANDS_JSON"]
    
    ExtractObjects["Extract .o files from .a<br/>using $(AR) x"]
    
    LinkWithC["Link with C code<br/>as part of BASELIBS"]
    
    AppWithRust --> AddFeature
    AddFeature --> AddToBaselibs
    AddToBaselibs --> CargoSettings
    CargoSettings --> CompileCommands
    CompileCommands --> CargoBuild
    CargoBuild --> ExtractObjects
    ExtractObjects --> LinkWithC
```

**Cargo Configuration:**

| Variable | Default | Purpose |
|----------|---------|---------|
| `CARGO_PROFILE` | `release` | Cargo build profile |
| `CARGO_TARGET_DIR` | `$(BINDIR)/target` | Cargo output directory |
| `CARGO_LIB` | `$(CARGO_TARGET_DIR)/$(RUST_TARGET)/.../lib*.a` | Rust library output |
| `CARGO_OPTIONS` | Set by modules | Feature flags, build-std, etc. |

**Environment Variables for Rust Build:**

The Rust build uses:
- `RIOT_COMPILE_COMMANDS_JSON` → path to `compile_commands.json`
- `CARGO_BUILD_TARGET` → `$(RUST_TARGET)` (e.g., `thumbv7em-none-eabi`)
- `RUSTFLAGS` → includes `-Cpanic=abort` [makefiles/cargo-settings.inc.mk:45]()

**Object File Extraction:**

[makefiles/cargo-targets.inc.mk:80-93]() extracts `.o` files from the Rust archive:
```makefile
cd $(BINDIR)/$(APPLICATION_RUST_MODULE)/ && $(AR) x $(CARGO_LIB)
```

This allows linking Rust code with C code using the standard linker.

Sources: [makefiles/cargo-settings.inc.mk:1-60](), [makefiles/cargo-targets.inc.mk:1-96](), [sys/rust_riotmodules/Cargo.toml:1-20]()

---

