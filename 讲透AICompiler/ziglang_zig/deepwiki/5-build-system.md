<!-- source: DeepWiki mcp.deepwiki.com · repo ziglang/zig · page 5 Build System · fetched 2026-11-17 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [build.zig](build.zig)
- [cmake/Findclang.cmake](cmake/Findclang.cmake)
- [cmake/Findlld.cmake](cmake/Findlld.cmake)
- [cmake/Findllvm.cmake](cmake/Findllvm.cmake)
- [test/src/Cases.zig](test/src/Cases.zig)
- [test/tests.zig](test/tests.zig)

</details>



The Zig build system uses a three-stage bootstrap process managed by two cooperating systems: CMake for stages 1-2, and the Zig build system for stage 3.

**Bootstrap Pipeline:**

1. **CMake** ([CMakeLists.txt:1-983]()) builds `zig1` and `zig2` executables from C/C++ sources
2. **build.zig** ([build.zig:16-621]()) uses `zig2` to compile the final self-hosted compiler

**Key Build Targets:**

| Target | Source | Built By | Purpose |
|--------|--------|----------|---------|
| `zig-wasm2c` | [stage1/wasm2c.c]() | CMake | Converts WebAssembly to C |
| `zig1` | [zig1.c]() (generated) | CMake + `zig-wasm2c` | Minimal bootstrap compiler |
| `zigcpp` | [ZIG_CPP_SOURCES]() | CMake | LLVM/Clang/LLD C++ bindings |
| `zig2` | [zig2.c]() (generated) | CMake + `zig1` | Full compiler with LLVM |
| `stage3/bin/zig` | [src/main.zig]() | `zig2` + [build.zig]() | Production self-hosted compiler |

The bootstrap begins with [stage1/zig1.wasm]() (pre-compiled) and ends with a native self-hosted compiler. LLVM/Clang/LLD dependencies are discovered via `find_package()` ([CMakeLists.txt:136-138]()) using custom finders ([cmake/Findllvm.cmake](), [cmake/Findclang.cmake](), [cmake/Findlld.cmake]()).

**Sources:** [CMakeLists.txt:1-983](), [build.zig:1-2300]()

## Multi-Stage Bootstrap Process

**CMake Target Dependency Graph**

```mermaid
flowchart TB
    subgraph Stage0["Stage 0: Pre-Compiled Assets"]
        Zig1Wasm["stage1/zig1.wasm"]
        Wasm2CSrc["stage1/wasm2c.c"]
        ZigCppSrc["src/zig_llvm.cpp<br/>src/zig_clang_driver.cpp<br/>src/zig_clang_cc1_main.cpp<br/>src/zig_clang_cc1as_main.cpp"]
    end
    
    subgraph Stage1["Stage 1: CMake Builds C/C++ Tools"]
        WasmToC["add_executable<br/>zig-wasm2c"]
        ZigCpp["add_library<br/>zigcpp STATIC"]
        Zig1C["zig1.c"]
        Zig1Exe["add_executable<br/>zig1"]
    end
    
    subgraph Stage2["Stage 2: zig1 Generates C Code"]
        BuildZig2["BUILD_ZIG2_ARGS"]
        Zig2C["zig2.c"]
        CompilerRTC["compiler_rt.c"]
        Zig2Exe["add_executable<br/>zig2"]
    end
    
    subgraph Stage3["Stage 3: zig2 Builds Self-Hosted Compiler"]
        ZigBuildArgs["ZIG_BUILD_ARGS"]
        BuildZig["build.zig::build()"]
        Stage3Bin["stage3/bin/zig"]
    end
    
    Wasm2CSrc --> WasmToC
    Zig1Wasm --> WasmToC
    WasmToC -->|"zig-wasm2c zig1.wasm zig1.c"| Zig1C
    
    ZigCppSrc --> ZigCpp
    Zig1C --> Zig1Exe
    
    Zig1Exe --> BuildZig2
    BuildZig2 -->|"zig1 build-exe -ofmt=c"| Zig2C
    BuildZig2 -->|"zig1 build-obj -ofmt=c"| CompilerRTC
    
    Zig2C --> Zig2Exe
    CompilerRTC --> Zig2Exe
    ZigCpp -->|"link"| Zig2Exe
    
    Zig2Exe --> ZigBuildArgs
    ZigBuildArgs -->|"zig2 build"| BuildZig
    BuildZig --> Stage3Bin
```

**Sources:** [CMakeLists.txt:192-203](), [CMakeLists.txt:667-728](), [CMakeLists.txt:812-876](), [CMakeLists.txt:964-975](), [build.zig:16-621]()

**Bootstrap Stage Characteristics**

| Stage | Toolchain | Input Languages | Output Artifacts | Build Commands |
|-------|-----------|-----------------|------------------|----------------|
| **0** | N/A | N/A | [stage1/zig1.wasm](), [stage1/wasm2c.c](), [src/zig_llvm.cpp](), etc. | Pre-compiled assets in repository |
| **1** | Host C/C++ | C, C++ | `zig-wasm2c`, `zig1`, `zigcpp.a` | `cmake --build build` |
| **2** | `zig1` | Zig | `zig2.c`, `compiler_rt.c`, `zig2` | `zig1 build-exe -ofmt=c` |
| **3** | `zig2` | Zig | `stage3/bin/zig` | `zig2 build --prefix stage3` |

**CMake Custom Command Pipeline:**

```mermaid
flowchart LR
    WasmModule["stage1/zig1.wasm"] -->|"add_custom_command"| WasmToC["zig-wasm2c"]
    WasmToC -->|"OUTPUT"| Zig1C["zig1.c"]
    Zig1C -->|"add_executable"| Zig1["zig1"]
    
    Zig1 -->|"add_custom_command"| GenZig2["zig1 build-exe"]
    GenZig2 -->|"OUTPUT"| Zig2C["zig2.c"]
    Zig1 -->|"add_custom_command"| GenRT["zig1 build-obj"]
    GenRT -->|"OUTPUT"| RTC["compiler_rt.c"]
    
    Zig2C -->|"add_executable"| Zig2["zig2"]
    RTC -->|"add_executable"| Zig2
    ZigCpp["zigcpp.a"] -->|"target_link_libraries"| Zig2
    
    Zig2 -->|"add_custom_command"| BuildStage3["zig2 build"]
    BuildStage3 -->|"OUTPUT"| Stage3["stage3/bin/zig"]
```

**Sources:** [CMakeLists.txt:812-876](), [CMakeLists.txt:964-975]()

**zig1 Command-Line Invocation:**

The [CMakeLists.txt:835-846]() section invokes `zig1` to generate C code:

```cmake
set(BUILD_ZIG2_ARGS
  "${PROJECT_SOURCE_DIR}/lib"
  build-exe -ofmt=c -lc -OReleaseSmall
  --name zig2
  -femit-bin="${ZIG2_C_SOURCE}"
  -target "${ZIG_HOST_TARGET_TRIPLE}"
  --dep "build_options" --dep "aro"
  "-Mroot=src/main.zig"
  "-Mbuild_options=${ZIG_CONFIG_ZIG_OUT}"
  "-Maro=lib/compiler/aro/aro.zig"
)
```

Key arguments:
- `-ofmt=c`: Output C code instead of native binary
- `-OReleaseSmall`: Optimize for size
- `--dep "build_options"`: Add dependency module (contains version, LLVM flags)
- `--dep "aro"`: Add C parser dependency
- `-Mroot=src/main.zig`: Root source file for compiler
- `-Mbuild_options=${ZIG_CONFIG_ZIG_OUT}`: Path to generated [config.zig]()

**Sources:** [CMakeLists.txt:835-871]()

## CMake Build Configuration

**CMake Configuration and Target Generation**

```mermaid
flowchart TB
    CmakeStart["cmake -B build"] --> ProjectInit["project(zig)"]
    ProjectInit --> Version["Resolve ZIG_VERSION<br/>via git describe"]
    
    Version --> FindLLVM["find_package(llvm 21)"]
    FindLLVM --> FindClang["find_package(clang 21)"]
    FindClang --> FindLLD["find_package(lld 21)"]
    
    FindLLD --> ConfigH["configure_file<br/>stage1/config.h.in"]
    ConfigH --> ConfigZig["configure_file<br/>stage1/config.zig.in"]
    
    ConfigZig --> AddZigCpp["add_library<br/>zigcpp STATIC"]
    AddZigCpp --> AddWasm2C["add_executable<br/>zig-wasm2c"]
    
    AddWasm2C --> CmdZig1C["add_custom_command<br/>zig-wasm2c → zig1.c"]
    CmdZig1C --> AddZig1["add_executable<br/>zig1"]
    
    AddZig1 --> CmdZig2C["add_custom_command<br/>zig1 → zig2.c"]
    AddZig1 --> CmdCompRT["add_custom_command<br/>zig1 → compiler_rt.c"]
    
    CmdZig2C --> AddZig2["add_executable<br/>zig2"]
    CmdCompRT --> AddZig2
    AddZigCpp --> AddZig2
    
    AddZig2 --> CmdStage3["add_custom_command<br/>zig2 build → stage3/bin/zig"]
    CmdStage3 --> AddStage3["add_custom_target<br/>stage3 ALL"]
    
    AddStage3 --> BuildCmd["cmake --build build"]
```

**Sources:** [CMakeLists.txt:1-38](), [CMakeLists.txt:136-188](), [CMakeLists.txt:654-665](), [CMakeLists.txt:667-728](), [CMakeLists.txt:812-876](), [CMakeLists.txt:964-975]()

**CMake Cache Variables and Defaults**

| Variable | Type | Default Expression | Line | Controls |
|----------|------|-------------------|------|----------|
| `ZIG_VERSION` | STRING | Git `describe` or `"${ZIG_VERSION_MAJOR}.${ZIG_VERSION_MINOR}.${ZIG_VERSION_PATCH}"` | [43]() | Version embedded in `config.h`/`config.zig` |
| `CMAKE_BUILD_TYPE` | STRING | `"Debug"` | [4-6]() | Optimization level for C/C++ files |
| `CMAKE_INSTALL_PREFIX` | PATH | `"${CMAKE_CURRENT_BINARY_DIR}/stage3"` | [9-10]() | Install destination for `cmake --install` |
| `ZIG_TARGET_TRIPLE` | STRING | `"native"` | [99]() | Cross-compilation target (e.g., `x86_64-linux-musl`) |
| `ZIG_TARGET_MCPU` | STRING | `"native"` | [100]() | CPU features (e.g., `baseline+avx2`) |
| `ZIG_USE_LLVM_CONFIG` | BOOL | ON if `ZIG_TARGET_TRIPLE == "native"` | [106-110]() | Whether to invoke `llvm-config` |
| `ZIG_STATIC_LLVM` | BOOL | `${ZIG_STATIC}` | [89]() | Prefer `libLLVM*.a` over `libLLVM*.so` |
| `ZIG_SHARED_LLVM` | BOOL | OFF | [88]() | Prefer `libLLVM*.so` over `libLLVM*.a` |
| `ZIG_STATIC_ZLIB` | BOOL | `${ZIG_STATIC}` | [90]() | Link `libz.a` instead of `-lz` |
| `ZIG_STATIC_ZSTD` | BOOL | `${ZIG_STATIC}` | [91]() | Link `libzstd.a` instead of `-lzstd` |
| `ZIG_STATIC` | BOOL | OFF | [87]() | Master switch for static linking |
| `ZIG_PIE` | BOOL | `${CMAKE_POSITION_INDEPENDENT_CODE}` | [118]() | Build position-independent executable |
| `ZIG_SINGLE_THREADED` | BOOL | OFF | [103]() | Limit compiler to single thread |
| `ZIG_NO_LIB` | BOOL | OFF | [84-85]() | Skip copying `lib/` to install prefix |
| `ZIG_SYSTEM_LIBCXX` | STRING | `"c++"` or `"stdc++"` | [130-134]() | System C++ standard library name |
| `ZIG_HOST_TARGET_TRIPLE` | STRING | Computed from `CMAKE_HOST_SYSTEM_*` | [734-776]() | Build machine's target triple |

**Version Detection via Git** ([CMakeLists.txt:45-82]()):

```cmake
set(ZIG_VERSION_MAJOR 0)
set(ZIG_VERSION_MINOR 16)
set(ZIG_VERSION_PATCH 0)
set(RESOLVED_ZIG_VERSION "${ZIG_VERSION_MAJOR}.${ZIG_VERSION_MINOR}.${ZIG_VERSION_PATCH}")

find_program(GIT_EXE NAMES git)
if(GIT_EXE AND EXISTS "${PROJECT_SOURCE_DIR}/.git")
    execute_process(
        COMMAND ${GIT_EXE} describe --match *.*.* --tags --abbrev=9
        OUTPUT_VARIABLE GIT_DESCRIBE
        ...
    )
    if(GIT_DESCRIBE MATCHES "^v?([0-9]+\\.[0-9]+\\.[0-9]+)$")
        # Tagged release: "0.16.0"
        set(GIT_TAG ${CMAKE_MATCH_1})
    elseif(GIT_DESCRIBE MATCHES "^v?([0-9]+\\.[0-9]+\\.[0-9]+)-([0-9]+)-g(.+)$")
        # Development build: "0.16.0-dev.123+abc123def"
        set(RESOLVED_ZIG_VERSION "${RESOLVED_ZIG_VERSION}-dev.${CMAKE_MATCH_2}+${CMAKE_MATCH_3}")
    endif()
endif()
```

The computed `RESOLVED_ZIG_VERSION` is substituted into `config.h.in` at [CMakeLists.txt:655-661]() and `config.zig.in` at [CMakeLists.txt:659-665]().

**Sources:** [CMakeLists.txt:40-82]() (version variables and git logic), [CMakeLists.txt:130-134]() (ZIG_SYSTEM_LIBCXX), [CMakeLists.txt:734-776]() (ZIG_HOST_TARGET_TRIPLE)

**Version Detection via Git**

The [CMakeLists.txt:45-81]() section determines the version string:

```mermaid
flowchart TB
    Start["ZIG_VERSION cache variable"] --> Check{ZIG_VERSION set?}
    Check -->|no| FindGit["find_program(GIT_EXE git)"]
    Check -->|yes| UseCache["Use ZIG_VERSION"]
    
    FindGit --> GitExists{".git exists?"}
    GitExists -->|no| Default["0.16.0"]
    GitExists -->|yes| GitDesc["git describe --match *.*.* --tags"]
    
    GitDesc --> Parse{Parse output}
    Parse -->|"v0.16.0"| Tagged["Tagged release:<br/>0.16.0"]
    Parse -->|"v0.16.0-123-gabc1234"| Dev["Development:<br/>0.16.0-dev.123+abc1234"]
    Parse -->|error| Default
    
    Tagged --> Set["RESOLVED_ZIG_VERSION"]
    Dev --> Set
    Default --> Set
    UseCache --> Set
    
    Set --> ConfigH["Substitute into<br/>config.h and config.zig"]
```

**Sources:** [CMakeLists.txt:40-82]()

## Generated Configuration Files

**config.h Template Variables**

The C header at `${PROJECT_BINARY_DIR}/config.h` is generated from [stage1/config.h.in]() via `configure_file()` at [CMakeLists.txt:658-661](). Template variables include:

| CMake Variable | config.h Macro | Usage |
|----------------|----------------|-------|
| `RESOLVED_ZIG_VERSION` | `ZIG_VERSION_STRING` | Full version (e.g., "0.16.0-dev.123+abc") |
| `ZIG_VERSION_MAJOR` | `ZIG_VERSION_MAJOR` | Major version (0) |
| `ZIG_VERSION_MINOR` | `ZIG_VERSION_MINOR` | Minor version (16) |
| `ZIG_VERSION_PATCH` | `ZIG_VERSION_PATCH` | Patch version (0) |
| `PROJECT_BINARY_DIR` | `ZIG_CMAKE_BINARY_DIR` | Build directory path |
| `CMAKE_CXX_COMPILER` | `ZIG_CXX_COMPILER` | C++ compiler executable |
| `LLVM_CONFIG_EXE` | `ZIG_LLVM_CONFIG_EXE` | llvm-config path |
| `ZIG_DIA_GUIDS_LIB` | `ZIG_DIA_GUIDS_LIB` | MSVC DIA SDK library (Windows only) |
| `ZIG_HOST_TARGET_TRIPLE` | `ZIG_TARGET_TRIPLE` | Host triple (e.g., "x86_64-linux-gnu") |
| `ZIG_TARGET_MCPU` | `ZIG_TARGET_MCPU` | CPU features string |
| `ZIG_TARGET_DYNAMIC_LINKER` | `ZIG_DYNAMIC_LINKER` | Dynamic linker override |

**config.zig Template Variables**

The Zig config at `${PROJECT_BINARY_DIR}/config.zig` is generated from [stage1/config.zig.in]() via `configure_file()` at [CMakeLists.txt:662-665](). This file exports:

```zig
pub const version: []const u8 = "@RESOLVED_ZIG_VERSION@";
pub const have_llvm = @HAVE_LLVM@;
pub const llvm_has_m68k = @LLVM_HAS_M68K@;
pub const llvm_has_csky = @LLVM_HAS_CSKY@;
pub const llvm_has_arc = @LLVM_HAS_ARC@;
pub const llvm_has_xtensa = @LLVM_HAS_XTENSA@;
```

This module is imported as `build_options` in the compiler via `exe.root_module.addOptions("build_options", exe_options)` at [build.zig:222]().

**Sources:** [CMakeLists.txt:189-191]() (output paths), [CMakeLists.txt:658-665]() (configure_file calls), [CMakeLists.txt:737-784]() (ZIG_HOST_TARGET_TRIPLE computation), [build.zig:221-233]() (build_options usage)

## Zig-Native Build System (build.zig)

**build.zig Execution Flow**

```mermaid
flowchart TB
    Entry["build(b: *std.Build)"] --> ParseOpts["Parse CLI options"]
    
    ParseOpts --> AddCompiler["addCompilerStep(b, ...)"]
    AddCompiler --> CreateExe["b.addExecutable(...)"]
    CreateExe --> AddModule["addCompilerMod(...)"]
    AddModule --> SetRoot["root_source_file = src/main.zig"]
    
    SetRoot --> InstallCheck{no_bin?}
    InstallCheck -->|false| InstallExe["b.addInstallArtifact(exe)"]
    InstallCheck -->|true| BuildOpts
    InstallExe --> BuildOpts["exe_options = b.addOptions()"]
    
    BuildOpts --> PopulateOpts["exe_options.addOption<br/>mem_leak_frames, have_llvm, version, etc."]
    
    PopulateOpts --> CheckLLVM{enable_llvm?}
    CheckLLVM -->|true| FindConfigH["findConfigH(b, ...)"]
    CheckLLVM -->|false| TestSteps
    
    FindConfigH --> ParseConfigH["parseConfigH(b, config.h)"]
    ParseConfigH --> AddCmake["addCmakeCfgOptionsToExe(b, cfg, exe)"]
    AddCmake --> LinkLLVM["exe.root_module.linkSystemLibrary<br/>LLVM_LIBRARIES"]
    LinkLLVM --> AddCpp["exe.addCSourceFiles<br/>zig_llvm.cpp, zig_clang_*.cpp"]
    
    AddCpp --> TestSteps["Setup test infrastructure"]
    TestSteps --> AddFmt["b.addFmt()"]
    AddFmt --> AddCases["tests.addCases()"]
    AddCases --> AddModTests["tests.addModuleTests()"]
    AddModTests --> AddUnitTests["b.addTest()"]
```

**Key build.zig Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `build()` | [build.zig:16-621]() | Main entry point called by `zig2 build` |
| `addCompilerStep()` | [build.zig:1043-1082]() | Creates `std.Build.Step.Compile` for compiler executable |
| `addCompilerMod()` | [build.zig:1084-1130]() | Creates `std.Build.Module` with [src/main.zig]() as root |
| `findConfigH()` | [build.zig:1260-1298]() | Searches for CMake-generated [config.h]() |
| `parseConfigH()` | [build.zig:1300-1464]() | Parses `#define` macros from [config.h]() |
| `addCmakeCfgOptionsToExe()` | [build.zig:1466-1573]() | Links LLVM libraries and adds C++ source files |

**Sources:** [build.zig:16-621](), [build.zig:1043-1130](), [build.zig:1260-1573]()

**addCompilerStep() and Module Configuration**

`addCompilerStep()` ([build.zig:1043-1082]()) creates the `zig` executable with these settings:

```zig
const exe = b.addExecutable(.{
    .name = "zig",
    .root_module = addCompilerMod(b, options),
    .version = zig_version, // std.SemanticVersion{ .major = 0, .minor = 16, .patch = 0 }
    .zig_lib_dir = b.path("lib"),
    .max_rss = 7_500_000_000, // 7.5 GB RSS limit
});
exe.stack_size = stack_size; // 46 MB (defined at L14)
```

`addCompilerMod()` ([build.zig:1084-1130]()) configures the root module:

```zig
const mod = b.createModule(.{
    .root_source_file = b.path("src/main.zig"),
    .target = options.target,
    .optimize = options.optimize,
    .strip = options.strip,
    .valgrind = options.valgrind,
    .sanitize_thread = options.sanitize_thread,
    .single_threaded = options.single_threaded,
});

// Add "aro" dependency (C compiler frontend)
mod.addImport("aro", b.createModule(.{
    .root_source_file = b.path("lib/compiler/aro/aro.zig"),
    .target = options.target,
    .optimize = options.optimize,
}));

return mod;
```

The `build_options` module (created at [build.zig:221]()) is attached to `exe.root_module` at [build.zig:222](), making it available as `@import("build_options")` throughout the compiler.

**Sources:** [build.zig:14]() (stack_size constant), [build.zig:1043-1082]() (addCompilerStep), [build.zig:1084-1130]() (addCompilerMod), [build.zig:221-222]() (build_options attachment)

**build_options Module Contents**

The `build_options` module ([build.zig:221-357]()) is imported by the compiler via `@import("build_options")`:

| Option | Type | Source | Purpose |
|--------|------|--------|---------|
| `mem_leak_frames` | `u32` | Computed from `optimize`/`strip` | Stack trace depth for leak detection |
| `skip_non_native` | `bool` | `-Dskip-non-native` | Test matrix filtering |
| `have_llvm` | `bool` | `-Denable-llvm` | Enable LLVM backend |
| `llvm_has_m68k` | `bool` | `-Dllvm-has-m68k` | LLVM M68k target availability |
| `llvm_has_csky` | `bool` | `-Dllvm-has-csky` | LLVM C-SKY target availability |
| `llvm_has_arc` | `bool` | `-Dllvm-has-arc` | LLVM ARC target availability |
| `llvm_has_xtensa` | `bool` | `-Dllvm-has-xtensa` | LLVM Xtensa target availability |
| `debug_gpa` | `bool` | `-Ddebug-allocator` | Force `std.heap.GeneralPurposeAllocator` with debug checks |
| `dev` | `DevEnv` | `-Ddev` | Development mode (`.full`, `.bootstrap`, `.core`) |
| `value_interpret_mode` | `ValueInterpretMode` | `-Dvalue-interpret-mode` | How compiler represents values internally |
| `version` | `[:0]const u8` | Git or `-Dversion-string` | Compiler version string |
| `semver` | `std.SemanticVersion` | Parsed from `version` | Structured version info |
| `enable_debug_extensions` | `bool` | `-Ddebug-extensions` | Enable `--debug-*` CLI flags |
| `enable_logging` | `bool` | `-Dlog` | Enable `--debug-log` flag |
| `enable_link_snapshots` | `bool` | `-Dlink-snapshot` | Enable linker state snapshots |
| `enable_tracy` | `bool` | `-Dtracy` path | Tracy profiler integration |
| `value_tracing` | `bool` | `-Dvalue-tracing` | Enable `std.debug.Trace` API |

**Sources:** [build.zig:221-357]()

**Build Configuration Options**

Key build.zig command-line options:

**Compiler Configuration:**

| Option | Type | Default | Purpose |
|--------|------|---------|---------|
| `-Dtarget=<triple>` | `std.Target.Query` | native | Cross-compilation target (e.g., `x86_64-linux-musl`) |
| `-Doptimize=<mode>` | `OptimizeMode` | `Debug` | Optimization: `Debug`, `ReleaseSafe`, `ReleaseFast`, `ReleaseSmall` |
| `-Denable-llvm` | `bool` | `false` | Enable LLVM backend (requires system LLVM 21) |
| `-Dstatic-llvm` | `bool` | `false` | Static link LLVM/Clang/LLD |
| `-Dconfig_h=<path>` | `string` | auto | Path to CMake-generated `config.h` |
| `-Duse-zig-libcxx` | `bool` | `false` | Use bundled libc++ instead of system |
| `-Dsingle-threaded` | `bool` | `false` | Build single-threaded compiler |
| `-Dstrip` | `bool` | `false` | Strip debug information |
| `-Dpie` | `bool` | `false` | Build position-independent executable |

**Development Options:**

| Option | Type | Default | Purpose |
|--------|------|---------|---------|
| `-Ddebug-allocator` | `bool` | `false` | Force `std.heap.GeneralPurposeAllocator` with safety checks |
| `-Dtracy=<path>` | `string` | none | Enable Tracy profiler (path to Tracy source) |
| `-Dvalgrind` | `bool` | `false` | Build with Valgrind integration |
| `-Dvalue-tracing` | `bool` | `false` | Enable `std.debug.Trace` for debugging compiler internals |
| `-Dlog` | `bool` | `false` | Enable `--debug-log` CLI flag |

**Installation Options:**

| Option | Type | Default | Purpose |
|--------|------|---------|---------|
| `-Dno-lib` | `bool` | `false` | Skip installing `lib/` directory |
| `-Dno-langref` | `bool` | `false` | Skip building/installing language reference |
| `-Dstd-docs` | `bool` | `false` | Generate standard library documentation |
| `-Dno-bin` | `bool` | `false` | Skip installing compiler binary |
| `-Dflat` | `bool` | `false` | Use flat install layout (prefix/zig, prefix/lib/) |

**Test Options:**

| Option | Type | Purpose |
|--------|------|---------|
| `-Dtest-filter=<name>` | `string` | Run only tests matching name |
| `-Dtest-target-filter=<triple>` | `string` | Run only tests for matching targets |
| `-Dskip-non-native` | `bool` | Skip cross-compilation tests |
| `-Dskip-release` | `bool` | Skip release mode tests |
| `-Dskip-libc` | `bool` | Skip tests requiring libc |
| `-Dno-matrix` | `bool` | Test only one target configuration |

**Sources:** [build.zig:17-186](), [build.zig:377-437]()

## LLVM/Clang/LLD Dependency Discovery

**LLVM Discovery Logic in cmake/Findllvm.cmake**

```mermaid
flowchart TB
    Start["find_package(llvm 21)"] --> Line12{ZIG_USE_LLVM_CONFIG?}
    
    Line12 -->|TRUE| Line19["find_program(LLVM_CONFIG_EXE<br/>llvm-config-21)"]
    Line12 -->|FALSE| Line184["FIND_AND_ADD_LLVM_LIB macro"]
    
    Line19 --> Line27{Found llvm-config?}
    Line27 -->|NOTFOUND| Line32["FATAL_ERROR"]
    Line27 -->|found| Line37["execute_process(--version)"]
    
    Line37 --> Line43{Version == 21.x?}
    Line43 -->|no| Line48["CMAKE_IGNORE_PATH += dir"]
    Line48 --> Line19
    Line43 -->|yes| Line53{ZIG_SHARED/STATIC_LLVM?}
    
    Line53 -->|set| Line60["execute_process(--libs --link-MODE)"]
    Line53 -->|neither| Line80["execute_process(--targets-built)"]
    
    Line60 --> Line66{Link mode error?}
    Line66 -->|yes| Line48
    Line66 -->|no| Line80
    
    Line80 --> Line86["ZIG_LLVM_REQUIRED_TARGETS =<br/>AArch64;AMDGPU;ARM;AVR;BPF;..."]
    Line86 --> Line89["for each TARGET_NAME"]
    Line89 --> Line90{TARGET in LLVM_TARGETS_BUILT?}
    
    Line90 -->|missing| Line93["Append error message"]
    Line93 --> Line96["CMAKE_IGNORE_PATH += dir"]
    Line96 --> Line19
    Line90 -->|all present| Line110["execute_process(--libfiles)"]
    
    Line110 --> Line116["execute_process(--libdir)"]
    Line116 --> Line122["execute_process(--system-libs)"]
    Line122 --> Line128["execute_process(--shared-mode)"]
    Line128 --> Line157{LLVM_LINK_MODE == shared?}
    
    Line157 -->|yes| Line161["execute_process(--system-libs --link-static)"]
    Line161 --> Line168["LLVM_LIBRARIES += shared + system + static_system"]
    Line157 -->|no| Line170["LLVM_LIBRARIES += all + system"]
    
    Line168 --> Line173["execute_process(--includedir)"]
    Line170 --> Line173
    Line173 --> Line179["link_directories(LLVM_LIBDIRS)"]
    Line179 --> Success["LLVM_FOUND=TRUE"]
    
    Line184 --> Line186["find_library(LLVM_<NAME>_LIB)"]
    Line186 --> Line188["Append to LLVM_LIBRARIES"]
    Line188 --> Line186
    Line186 -->|all 184 libs| Line390["get_filename_component(LLVM_LIBDIRS)"]
    Line390 --> Line391["find_path(LLVM_INCLUDE_DIRS)"]
    Line391 --> Success
```

**Required LLVM Backend Targets:**
Line [86-87]() defines: `AArch64`, `AMDGPU`, `ARM`, `AVR`, `BPF`, `Hexagon`, `Lanai`, `Mips`, `MSP430`, `NVPTX`, `PowerPC`, `RISCV`, `Sparc`, `SystemZ`, `VE`, `WebAssembly`, `X86`, `XCore`

**Static Library Search (ZIG_USE_LLVM_CONFIG=OFF):**
Lines [184-388]() define `FIND_AND_ADD_LLVM_LIB` macro and search for 184 libraries including:
- Core: `LLVMCore`, `LLVMSupport`, `LLVMDemangle`, `LLVMBitReader`, `LLVMBitWriter`
- Backends: `LLVMX86CodeGen`, `LLVMAArch64CodeGen`, `LLVMARMCodeGen`, etc.
- Linker: `LLVMLinker`, `LLVMLTO`
- Analysis: `LLVMAnalysis`, `LLVMTransformUtils`, `LLVMInstCombine`, `LLVMipo`
- Codegen: `LLVMCodeGen`, `LLVMSelectionDAG`, `LLVMAsmPrinter`

**Sources:** [cmake/Findllvm.cmake:12-179]() (llvm-config path), [cmake/Findllvm.cmake:180-392]() (static search), [cmake/Findllvm.cmake:86-87]() (required targets)

**Clang Discovery Logic in cmake/Findclang.cmake**

```mermaid
flowchart TB
    Start["find_package(clang 21)"] --> Line10["find_path(CLANG_INCLUDE_DIRS<br/>clang/Frontend/ASTUnit.h)"]
    Line10 --> Line17{LLVM_LINK_MODE == shared?}
    
    Line17 -->|TRUE| Line18["find_library(CLANG_LIBRARIES<br/>libclang-cpp.so.21)"]
    Line17 -->|FALSE| Line32["FIND_AND_ADD_CLANG_LIB macro"]
    
    Line18 --> Line74{MSVC?}
    
    Line32 --> Line45["find_library(clangFrontendTool)"]
    Line45 --> Line46["find_library(clangCodeGen)"]
    Line46 --> Line47["find_library(clangFrontend)"]
    Line47 --> Line48["find_library(clangDriver)"]
    Line48 --> Line49["find_library(clangSerialization)"]
    Line49 --> Line50["find_library(clangSema)"]
    Line50 --> Line51["find_library(clangStaticAnalyzerFrontend)"]
    Line51 --> Line52["find_library(clangStaticAnalyzerCheckers)"]
    Line52 --> Line53["find_library(clangStaticAnalyzerCore)"]
    Line53 --> Line54["find_library(clangAnalysis)"]
    Line54 --> Line55["find_library(clangASTMatchers)"]
    Line55 --> Line56["find_library(clangAST)"]
    Line56 --> Line57["find_library(clangParse)"]
    Line57 --> Line58["find_library(clangSema)"]
    Line58 --> Line59["find_library(clangAPINotes)"]
    Line59 --> Line60["find_library(clangBasic)"]
    Line60 --> Line61["find_library(clangEdit)"]
    Line61 --> Line62["find_library(clangLex)"]
    Line62 --> Line63["find_library(clangRewriteFrontend)"]
    Line63 --> Line64["find_library(clangRewrite)"]
    Line64 --> Line65["find_library(clangCrossTU)"]
    Line65 --> Line66["find_library(clangIndex)"]
    Line66 --> Line67["find_library(clangToolingCore)"]
    Line67 --> Line68["find_library(clangExtractAPI)"]
    Line68 --> Line69["find_library(clangSupport)"]
    Line69 --> Line70["find_library(clangInstallAPI)"]
    Line70 --> Line71["find_library(clangAST) again"]
    Line71 --> Line74
    
    Line74 -->|yes| Line75["CLANG_LIBRARIES += version.lib"]
    Line74 -->|no| Success
    Line75 --> Success["CLANG_FOUND=TRUE"]
```

**LLD Discovery Logic in cmake/Findlld.cmake**

```mermaid
flowchart TB
    Start["find_package(lld 21)"] --> Line9["find_path(LLD_INCLUDE_DIRS<br/>lld/Common/Driver.h)"]
    Line9 --> Line20["find_library(LLD_LIBRARY<br/>lld-21.0 or lld210 or lld)"]
    Line20 --> Line30{LLD_LIBRARY exists?}
    
    Line30 -->|yes| Line31["LLD_LIBRARIES = LLD_LIBRARY"]
    Line30 -->|no| Line33["FIND_AND_ADD_LLD_LIB macro"]
    
    Line33 --> Line53["find_library(lldMinGW)"]
    Line53 --> Line54["find_library(lldELF)"]
    Line54 --> Line55["find_library(lldCOFF)"]
    Line55 --> Line56["find_library(lldWasm)"]
    Line56 --> Line57["find_library(lldMachO)"]
    Line57 --> Line58["find_library(lldCommon)"]
    
    Line31 --> Success["LLD_FOUND=TRUE"]
    Line58 --> Success
```

**Library Search Paths:**
All three finder scripts search in:
- `${LLVM_LIBDIRS}` and `${LLVM_INCLUDE_DIRS}` (from LLVM discovery)
- System paths: `/usr/lib/llvm-21/`, `/usr/local/llvm21*/`, `/opt/homebrew/opt/lld@21/`
- Windows: `/mingw64/`, `C:/msys64/mingw64/`

**Sources:** [cmake/Findclang.cmake:10-82]() (Clang discovery), [cmake/Findlld.cmake:9-65]() (LLD discovery)

**zig2 Linking Dependencies**

The `zig2` executable at [CMakeLists.txt:873-897]() links dependencies in order:

```mermaid
flowchart LR
    Zig2C["zig2.c"] --> Zig2Exe["add_executable(zig2)"]
    CompilerRTC["compiler_rt.c"] --> Zig2Exe
    
    Zig2Exe --> Line879["target_link_libraries(zig2 LINK_PUBLIC zigcpp)"]
    
    Line879 --> Line718["zigcpp links CLANG_LIBRARIES"]
    Line718 --> Line719["zigcpp links LLD_LIBRARIES"]
    Line719 --> Line720["zigcpp links LLVM_LIBRARIES"]
    Line720 --> Line721["zigcpp links CMAKE_THREAD_LIBS_INIT"]
    
    Line721 --> Line882{MSVC?}
    Line882 -->|yes| Line882b["ntdll.lib ws2_32.lib"]
    Line882 -->|no| Line884{MINGW?}
    
    Line884 -->|yes| Line884b["ntdll ws2_32"]
    Line884 -->|no| Line888["LIBXML2"]
    
    Line882b --> Line888
    Line884b --> Line888
    
    Line888 --> Line891{ZIG_DIA_GUIDS_LIB?}
    Line891 -->|set| Line892["ZIG_DIA_GUIDS_LIB"]
    Line891 -->|unset| Line895
    
    Line892 --> Line895{MSVC or MINGW?}
    Line895 -->|yes| Line896["version"]
    Line895 -->|no| Done["Link complete"]
    Line896 --> Done
```

**zigcpp Library Dependencies** (Lines [717-723]()):
1. `CLANG_LIBRARIES` - Clang frontend/driver/sema/etc. (static or shared)
2. `LLD_LIBRARIES` - LLD linker components
3. `LLVM_LIBRARIES` - All LLVM libraries + system libs (zlib, zstd, curses, xml2, etc.)
4. `CMAKE_THREAD_LIBS_INIT` - pthread or equivalent

**Platform-Specific Libraries:**
- **Windows (MSVC/MinGW):** `ntdll`, `ws2_32`, `version`
- **Windows (MSVC with DIA SDK):** `${ZIG_DIA_GUIDS_LIB}` (Debug interface access)
- **Non-Windows:** `libxml2` (if static linking enabled)

**Static Library Overrides:**
Lines [140-185]() handle static library preferences:
- `ZIG_STATIC_ZLIB`: Replace `-lz` with `libz.a`
- `ZIG_STATIC_ZSTD`: Replace `-lzstd` with `libzstd.a`
- `ZIG_STATIC_CURSES`: Replace `-lcurses` with `libcurses.a` or `libncurses.a`
- `ZIG_STATIC_LIBXML2`: Replace `-lxml2` with `libxml2.a`

**Sources:** [CMakeLists.txt:873-897]() (zig2 target), [CMakeLists.txt:713-723]() (zigcpp dependencies), [CMakeLists.txt:140-185]() (static library handling)

## Test Infrastructure

**Test Step Hierarchy in build.zig**

```mermaid
flowchart TB
    Line29["test_step = b.step('test')"] --> Line409["check_fmt = b.step('test-fmt')"]
    Line29 --> Line417["test_cases_step = b.step('test-cases')"]
    Line29 --> Line439["test_modules_step = b.step('test-modules')"]
    Line29 --> Line532["unit_tests_step = b.step('test-unit')"]
    Line29 --> Line552["tests.addStandaloneTests()"]
    Line29 --> Line559["tests.addCAbiTests()"]
    Line29 --> Line570["tests.addLinkTests()"]
    Line29 --> Line571["tests.addStackTraceTests()"]
    Line29 --> Line572["tests.addErrorTraceTests()"]
    Line29 --> Line573["tests.addCliTests()"]
    Line29 --> Line574["tests.addDebuggerTests()"]
    Line29 --> Line583["tests.addLlvmIrTests()"]
    Line29 --> Line610["test_incremental_step"]
    Line29 --> Line614["tests.addLibcTests()"]
    
    Line417 --> Line418["tests.addCases()"]
    
    Line439 --> Line442["tests.addModuleTests(<br/>root_src='test/behavior.zig')"]
    Line439 --> Line465["tests.addModuleTests(<br/>root_src='lib/compiler_rt.zig')"]
    Line439 --> Line487["tests.addModuleTests(<br/>root_src='lib/c.zig')"]
    Line439 --> Line509["tests.addModuleTests(<br/>root_src='lib/std/std.zig')"]
    
    Line532 --> Line535["unit_tests = b.addTest()"]
    Line535 --> Line550["b.addRunArtifact(unit_tests)"]
```

**Test Infrastructure Entry Points**

The test system ([test/tests.zig]()) provides these functions called from [build.zig]():

| Function | Purpose | Test Files |
|----------|---------|------------|
| `addCases()` | Compiler behavior, errors, and execution tests | [test/cases/]() |
| `addModuleTests()` | Per-target module tests across optimization modes | [test/behavior.zig](), [lib/compiler_rt.zig](), [lib/std/std.zig]() |
| `addStandaloneTests()` | Independent test programs | [test/standalone/]() |
| `addCAbiTests()` | C ABI calling conventions | Various targets |
| `addLinkTests()` | Linker behavior | Test programs + linker scripts |
| `addStackTraceTests()` | Stack unwinding | Error trace validation |
| `addErrorTraceTests()` | Error return traces | Error propagation |
| `addCliTests()` | CLI interface | Command-line argument parsing |
| `addDebuggerTests()` | GDB/LLDB integration | Debug info validation |
| `addLlvmIrTests()` | LLVM IR output | IR generation tests |
| `addIncrementalTests()` | Incremental compilation | Multi-update test cases |
| `addLibcTests()` | libc linking | Cross-platform libc tests |

**Test Harness Contexts:**

| Context | Location | Responsibility |
|---------|----------|----------------|
| `ErrorTracesContext` | [test/src/ErrorTrace.zig]() | Error trace validation |
| `StackTracesContext` | [test/src/StackTrace.zig]() | Stack trace validation |
| `DebuggerContext` | [test/src/Debugger.zig]() | GDB/LLDB integration |
| `LlvmIrContext` | [test/src/LlvmIr.zig]() | LLVM IR validation |
| `LibcContext` | [test/src/Libc.zig]() | libc test orchestration |

**Sources:** [test/tests.zig:1-20](), [build.zig:417-621]()

**Test Target Matrix Structure**

`test_targets` ([test/tests.zig:39-1264]()) is a comptime array of `TestTarget` structs defining the cross-compilation matrix:

```zig
const TestTarget = struct {
    linkage: ?std.builtin.LinkMode = null,         // static vs dynamic
    target: std.Target.Query = .{},                // cpu_arch, os_tag, abi
    optimize_mode: std.builtin.OptimizeMode = .Debug,
    link_libc: ?bool = null,
    single_threaded: ?bool = null,
    use_llvm: ?bool = null,                        // Force LLVM backend
    use_lld: ?bool = null,                         // Force LLD linker
    pic: ?bool = null,                             // Position-independent code
    strip: ?bool = null,
    skip_modules: []const []const u8 = &.{},       // Module names to skip
    extra_target: bool = false,                    // Excluded unless -Dtest-extra-targets
};

const test_targets = blk: {
    @setEvalBranchQuota(60000); // Required for CPU feature resolution
    break :blk [_]TestTarget{
        .{}, // Index 0: native default
        .{ .link_libc = true },
        .{ .single_threaded = true },
        .{ .optimize_mode = .ReleaseFast },
        // ... 200+ more entries
    };
};
```

**Target Matrix Dimensions:**

| Dimension | Values | Count |
|-----------|--------|-------|
| **Architecture** | x86, x86_64, aarch64, aarch64_be, arm, armeb, thumb, thumbeb, riscv32, riscv64, powerpc, powerpc64, powerpc64le, mips, mipsel, mips64, mips64el, loongarch64, hexagon, s390x | 20+ |
| **OS** | linux, windows, macos, freebsd, netbsd, wasi, freestanding | 7 |
| **ABI** | none, gnu, musl, msvc, mingw, eabi, eabihf, gnueabi, gnueabihf, musleabi, musleabihf, muslabi64, gnuabi64 | 13+ |
| **Optimize** | Debug, ReleaseFast, ReleaseSafe, ReleaseSmall | 4 |
| **Link libc** | true, false | 2 |
| **Linkage** | static, dynamic | 2 |
| **Backend** | llvm, self-hosted | 2 |

**Example Targets:**

```zig
// Native default (index 0)
.{},

// Native with libc
.{ .link_libc = true },

// Cross-compilation examples
.{ .target = .{ .cpu_arch = .aarch64, .os_tag = .linux, .abi = .musl }, .link_libc = true },
.{ .target = .{ .cpu_arch = .x86_64, .os_tag = .windows, .abi = .gnu }, .link_libc = true },
.{ .target = .{ .cpu_arch = .wasm32, .os_tag = .wasi }, .link_libc = false },
```

**Test Filtering Options:**
- `-Dtest-filter` ([build.zig:377]()) - Filter by test name (e.g., `"async"` runs only async tests)
- `-Dtest-target-filter` ([build.zig:378]()) - Filter by target string (e.g., `"linux-musl"`)
- `-Dtest-extra-targets` ([build.zig:379]()) - Include targets marked `extra_target = true`
- `-Dskip-*` ([build.zig:84-100]()) - Skip categories: `non-native`, `libc`, `compile-errors`, `freebsd`, `windows`, `linux`, `macos`, `llvm`, etc.

**Sources:** [test/tests.zig:21-37]() (TestTarget struct), [test/tests.zig:39-1264]() (test_targets array), [build.zig:377-379]() (filter options)

**Test Execution Pipeline**

```mermaid
flowchart TB
    Start["tests.addCases()"] --> CreateContext["Cases.init(gpa, arena)"]
    CreateContext --> AddCases["Cases.addExe/addObj/addTest"]
    
    AddCases --> LowerToSteps["Cases.lowerToBuildSteps()"]
    LowerToSteps --> FilterLoop["For each case"]
    
    FilterLoop --> ApplyFilters["Apply filters:<br/>test_filter, target_filter,<br/>skip_non_native, etc."]
    ApplyFilters -->|skip| FilterLoop
    ApplyFilters -->|include| CreateFiles["b.addWriteFiles()"]
    
    CreateFiles --> CreateMod["b.createModule()"]
    CreateMod --> CreateArtifact["b.addExecutable() or<br/>b.addObject() or<br/>b.addTest()"]
    
    CreateArtifact --> SetBackend["Set use_llvm/use_lld<br/>based on case.backend"]
    SetBackend --> CheckType{case.case?}
    
    CheckType -->|".Compile"| EmitOutputs["Emit asm/bin if requested"]
    EmitOutputs --> AddDep["parent_step.dependOn(&artifact.step)"]
    
    CheckType -->|".Error"| SetExpect["artifact.expect_errors = expected_msgs"]
    SetExpect --> AddDep
    
    CheckType -->|".Execution"| CreateRun["b.addRunArtifact(artifact)"]
    CreateRun --> CheckStdout["run.expectStdOutEqual(expected)"]
    CheckStdout --> AddDep
    
    AddDep --> FilterLoop
    FilterLoop -->|done| Return["Return"]
```

**Sources:** [test/src/Cases.zig:434-626]()

## Build Artifacts and Installation

The build system produces and installs the following artifacts:

### Installation Layout

**Flat Layout** (`-Dflat=true`):
```
prefix/
├── zig                    # Compiler executable
├── lib/                   # Standard library
├── LICENSE
└── README.md
```

**Standard Layout** (`-Dflat=false`, default):
```
prefix/
├── bin/
│   └── zig               # Compiler executable
└── lib/
    └── zig/              # Standard library
```

**Stage3 Directory Structure** (build output):
```
stage3/
├── bin/
│   └── zig
└── lib/
    └── zig/
        ├── std/
        ├── compiler_rt.zig
        └── ...
```

**Sources:** [CMakeLists.txt:8-11](), [build.zig:69-72](), [build.zig:129-168]()

### Generated Files During Build

| File | Generator | Purpose |
|------|-----------|---------|
| `config.h` | CMake | C header with build configuration |
| `config.zig` | CMake | Zig module with build configuration |
| `zig1.c` | `zig-wasm2c` | Converted WebAssembly to C |
| `zig2.c` | `zig1` | Full compiler translated to C |
| `compiler_rt.c` | `zig1` | Runtime library in C |
| `langref.html` | `stage3` | Language reference documentation |
| `doc/std/` | `stage3` | Standard library documentation |

**Sources:** [CMakeLists.txt:189-191](), [CMakeLists.txt:807-870](), [build.zig:36-82]()

## Build Performance Considerations

### Parallel Compilation

The build system supports parallel compilation at multiple levels:
- CMake/Make/Ninja parallelizes target builds
- `zig2 build` uses multiple threads for compilation
- Individual Zig compilation jobs are multi-threaded (unless `-Dsingle-threaded`)

### Incremental Compilation

- **ZIR Caching:** Per-file ZIR is cached between builds
- **Object Caching:** Compiled objects are cached
- **Package Caching:** Downloaded dependencies are cached in `~/.cache/zig/p/`
- **Incremental Linking:** Self-hosted linker supports incremental linking

**Sources:** [build.zig:26](), [CMakeLists.txt:103]()

### Build Cache Locations

- **CMake Build Cache:** `build/` (or custom `-B` directory)
- **ZIR Cache:** Within build directory
- **Package Cache:** `~/.cache/zig/p/` or `$XDG_CACHE_HOME/zig/p/`
- **Global Cache:** `~/.cache/zig/` or `$ZIG_GLOBAL_CACHE_DIR`

## Summary

The Zig build system uses a sophisticated multi-stage bootstrap process:

1. **Stage 1** builds minimal tooling (`zig-wasm2c`, `zig1`) from pre-compiled assets using standard C toolchain
2. **Stage 2** uses `zig1` to translate the full compiler to C (`zig2.c`) and compiles it with C++ dependencies (`zigcpp`)
3. **Stage 3** uses `zig2` to build the final self-hosted compiler from Zig sources via `build.zig`

The system provides extensive configuration through CMake variables and build.zig options, supports both static and dynamic linking of LLVM/Clang/LLD, and includes comprehensive testing infrastructure across a large matrix of targets and configurations.

**Sources:** [CMakeLists.txt:1-983](), [build.zig:1-2300](), [test/tests.zig:1-1500]()

---

