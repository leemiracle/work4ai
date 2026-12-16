<!-- source: DeepWiki mcp.deepwiki.com · repo GJDuck/e9patch · page 6 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [Makefile.zydis](Makefile.zydis)
- [build.sh](build.sh)
- [contrib/libdw/elf_version.c](contrib/libdw/elf_version.c)
- [contrib/libdw/libdw_alloc.c](contrib/libdw/libdw_alloc.c)
- [examples/bounds.c](examples/bounds.c)
- [examples/bounds.sh](examples/bounds.sh)
- [test/regtest/Makefile](test/regtest/Makefile)
- [test/regtest/stat.exp](test/regtest/stat.exp)
- [test/regtest/stat.in](test/regtest/stat.in)

</details>



This page provides information for developers working on E9Patch itself, including the build system, development workflow, testing infrastructure, and guidelines for extending the codebase. For information about using E9Patch to instrument binaries, see [User Guide](#7). For information about writing instrumentation code, see [Instrumentation](#5).

## Build System Overview

E9Patch uses a GNU Make-based build system with multiple build configurations. The primary build artifacts are the `e9tool` and `e9patch` binaries, along with embedded loader components and external dependencies.

### Build Configurations

The [Makefile:1-167]() defines five primary build targets:

| Target | Purpose | Optimization | Dependencies |
|--------|---------|--------------|--------------|
| `all` | Conventional build | Default `CXXFLAGS` | System libdw, libZydis |
| `dev` | Development build | Default | Local contrib/libdw, contrib/zydis |
| `release` | Release build | `-O2 -DNDEBUG`, stripped | Local contrib/* |
| `debug` | Debug build | `-O0 -g` | Local contrib/* |
| `sanitize` | Sanitizer build | `-O0 -g -fsanitize=address` | Local contrib/* |

**Build Target Relationships:**

```mermaid
graph TB
    all["all target"]
    dev["dev target"]
    release["release target"]
    debug["debug target"]
    sanitize["sanitize target"]
    
    sysLibdw["System libdw<br/>-ldw"]
    sysZydis["System libZydis<br/>-lZydis"]
    localLibdw["contrib/libdw/libdw.a"]
    localZydis["contrib/zydis/libZydis.a"]
    
    e9tool["e9tool binary"]
    e9patch["e9patch binary"]
    
    all -->|links with| sysLibdw
    all -->|links with| sysZydis
    all --> e9tool
    all --> e9patch
    
    dev -->|builds| localLibdw
    dev -->|builds| localZydis
    dev --> e9tool
    dev --> e9patch
    
    release -->|inherits from| dev
    release -->|adds strip| e9tool
    release -->|adds strip| e9patch
    
    debug -->|inherits from| dev
    sanitize -->|inherits from| dev
    
    style all fill:#f9f9f9
    style dev fill:#f9f9f9
    style release fill:#f9f9f9
```

Sources: [Makefile:48-166]()

### Component Build Process

The build produces two main binaries, each composed of multiple object files:

**E9Tool Object Files** ([Makefile:28-40]()):
- `e9action.o` - Action and patch specification handling
- `e9cfg.o` - Control flow graph construction
- `e9codegen.o` - Code generation for trampolines
- `e9csv.o` - CSV import/export functionality
- `e9dwarf.o` - DWARF debug information parsing
- `e9frontend.o` - Main frontend logic
- `e9metadata.o` - Metadata generation for instrumentation
- `e9parser.o` - Match/patch DSL parsing
- `e9tool.o` - Entry point and CLI handling
- `e9types.o` - Type system implementation
- `e9x86_64.o` - x86-64 specific analysis

**E9Patch Object Files** ([Makefile:12-26]()):
- `e9CFR.o` - Control flow recovery utilities
- `e9alloc.o` - Memory allocation and interval tree
- `e9api.o` - JSON-RPC protocol implementation
- `e9elf.o` - ELF format handling
- `e9emit.o` - Binary emission logic
- `e9json.o` - JSON parsing utilities
- `e9mapping.o` - Memory mapping management
- `e9optimize.o` - Optimization passes
- `e9patch.o` - Main patching entry point
- `e9pe.o` - PE format handling
- `e9tactics.o` - Patching tactics implementation
- `e9trampoline.o` - Trampoline generation
- `e9x86_64.o` - x86-64 instruction relocation

```mermaid
graph LR
    subgraph "E9Tool Build"
        e9toolSrc["E9Tool Sources<br/>*.cpp files"]
        zydis["Zydis Library<br/>disassembly"]
        libdw["libdw Library<br/>DWARF info"]
        e9toolBin["e9tool binary"]
        
        e9toolSrc --> e9toolBin
        zydis --> e9toolBin
        libdw --> e9toolBin
    end
    
    subgraph "E9Patch Build"
        e9patchSrc["E9Patch Sources<br/>*.cpp files"]
        loaderElf["e9loader_elf.cpp"]
        loaderPe["e9loader_pe.cpp"]
        loaderElfC["e9loader_elf.c<br/>embedded bytes"]
        loaderPeC["e9loader_pe.c<br/>embedded bytes"]
        e9patchBin["e9patch binary"]
        
        loaderElf -->|"compile + xxd"| loaderElfC
        loaderPe -->|"compile + xxd"| loaderPeC
        
        e9patchSrc --> e9patchBin
        loaderElfC --> e9patchBin
        loaderPeC --> e9patchBin
    end
    
    subgraph "External Dependencies"
        contribZydis["contrib/zydis/"]
        contribLibdw["contrib/libdw/"]
        
        contribZydis -->|"make"| zydis
        contribLibdw -->|"make"| libdw
    end
```

Sources: [Makefile:12-62](), [Makefile:147-156]()

### Embedded Loader Build

The runtime loaders are compiled separately, converted to C byte arrays, and embedded into the `e9patch` binary. This process is critical for the self-contained nature of E9Patch:

**Loader Compilation Process** ([Makefile:70-83]()):

1. **Compile loader source**: `e9loader_elf.cpp` or `e9loader_pe.cpp` compiled with specific flags
   - `-fno-stack-protector` - Disable stack protection
   - `-fPIC` - Position independent code
   - `-Os` - Size optimization
   - `-nostdlib` - No standard library

2. **Link as standalone binary**: Linked with custom linker script `e9loader.ld`
   - `-pie` - Position independent executable
   - `-T e9loader.ld` - Custom memory layout

3. **Convert to C array**: Use `xxd -i` to create C byte array representation

4. **Embed in e9patch**: Included as `src/e9patch/e9loader_elf.c` or `src/e9patch/e9loader_pe.c`

```mermaid
graph TD
    loaderCpp["e9loader_elf.cpp<br/>e9loader_pe.cpp"]
    compileStep["g++ compile<br/>-nostdlib -Os -fPIC"]
    loaderO["e9loader_*.o"]
    linkStep["g++ link<br/>-pie -T e9loader.ld"]
    loaderBin["e9loader_*.bin"]
    xxdStep["xxd -i"]
    loaderC["e9loader_*.c<br/>unsigned char array"]
    e9elfO["e9elf.o / e9pe.o"]
    
    loaderCpp --> compileStep
    compileStep --> loaderO
    loaderO --> linkStep
    linkStep --> loaderBin
    loaderBin --> xxdStep
    xxdStep --> loaderC
    loaderC --> e9elfO
    
    style loaderC fill:#f9f9f9
```

Sources: [Makefile:70-83]()

## Development Workflow

### Quick Start

The [build.sh:1-38]() script provides a simple development build:

```bash
./build.sh
```

This script:
1. Runs `make clean` to remove old build artifacts
2. Runs `make -j$(nproc) release` to build optimized binaries in parallel
3. Produces stripped `e9tool` and `e9patch` binaries

For development work, use the Makefile targets directly:

```bash
# Development build with local dependencies
make clean
make -j$(nproc) dev

# Debug build with symbols
make clean
make -j$(nproc) debug

# Sanitizer build for memory error detection
make clean
make -j$(nproc) sanitize
```

Sources: [build.sh:33-35]()

### Build Artifacts

The `.gitignore` configuration shows which files are generated during builds:

```
*.bin          # Loader binaries (e9loader_elf.bin, e9loader_pe.bin)
*.o            # Object files
*.a            # Static libraries
src/e9patch/e9loader_*.c  # Generated C byte arrays
e9patch        # Final e9patch binary
e9tool         # Final e9tool binary
```

Sources: [.gitignore:1-7]()

### Compiler Flags

The build system uses consistent C++11 flags across all targets ([Makefile:8-10]()):

- `-std=c++11` - C++11 standard
- `-Wall` - Enable all warnings
- `-Wno-reorder` - Disable reorder warnings
- `-fPIC` - Position independent code
- `-pie` - Position independent executable
- `-march=native` - CPU-specific optimizations (default, can be overridden)
- `-DVERSION=$(shell cat VERSION)` - Embed version information
- `-Wl,-rpath=$(PREFIX)/share/e9tool/lib/` - Runtime library path

**E9Tool Specific Flags** ([Makefile:43-45]()):

- `-Isrc/e9tool` - Include path for e9tool headers
- `-Wno-unused-function` - Allow unused helper functions
- `-Wl,--dynamic-list=src/e9tool/e9tool.syms` - Export plugin API symbols
- `-ldl -lz` - Dynamic loading and compression libraries

Sources: [Makefile:8-10](), [Makefile:43-45]()

## Testing Infrastructure

### Regression Test System

The regression test suite is located in `test/regtest/` and uses a Makefile-based build system to compile test binaries and instrumentation modules.

**Test Binary Compilation** ([test/regtest/Makefile:6-22]()):

```mermaid
graph TB
    subgraph "Test Binaries"
        testS["test.s<br/>assembly source"]
        testBin["test<br/>no-pie executable"]
        testPie["test.pie<br/>pie executable"]
        bugsS["bugs.s<br/>bug test cases"]
        bugsBin["bugs<br/>bug tests"]
        testLibcS["test_libc.s<br/>libc integration"]
        testLibc["test.libc<br/>with libc"]
        libTestS["libtest.s<br/>shared library"]
        libTest["libtest.so"]
    end
    
    subgraph "C Test Programs"
        testC["test_c.c"]
        testCBin["test_c<br/>stripped, optimized"]
        testCDebug["test_c.debug<br/>with debug info"]
    end
    
    subgraph "Instrumentation Modules"
        instC["inst.c"]
        patchCpp["patch.cpp"]
        dlC["dl.c"]
        initC["init.c"]
        finiC["fini.c"]
        
        instBin["inst<br/>instrumentation binary"]
        patchBin["patch<br/>C++ instrumentation"]
        dlBin["dl<br/>dynamic loading test"]
        initBin["init<br/>init function test"]
        finiBin["fini<br/>fini function test"]
    end
    
    subgraph "Plugin Test"
        exampleCpp["example.cpp"]
        exampleSo["example.so<br/>plugin"]
    end
    
    testS --> testBin
    testS --> testPie
    bugsS --> bugsBin
    testLibcS --> testLibc
    libTestS --> libTest
    
    testC -->|"-O2 strip"| testCBin
    testC -->|"-O0 -g"| testCDebug
    
    instC -->|"e9compile.sh"| instBin
    patchCpp -->|"e9compile.sh"| patchBin
    dlC -->|"e9compile.sh"| dlBin
    initC -->|"e9compile.sh"| initBin
    finiC -->|"e9compile.sh"| finiBin
    
    exampleCpp -->|"g++ -shared"| exampleSo
```

Sources: [test/regtest/Makefile:6-32]()

### Test Organization

The regression tests follow a simple input/expected-output pattern:

- `*.in` files contain e9tool command invocations
- `*.exp` files contain expected output
- The test harness compares actual output against expected output

**Example Test Case** ([test/regtest/stat.in:1-2](), [test/regtest/stat.exp:1-4]()):

```
# Input (stat.in):
./test -M 'addr == 0xa0001d9' -P 'test_stat("FILE.txt")@patch'

# Expected output (stat.exp):
mode = 100640
size = 4
PASSED
```

This test verifies that the instrumentation can correctly call system calls (stat) and retrieve file metadata.

Sources: [test/regtest/stat.in:1-2](), [test/regtest/stat.exp:1-4]()

### Special Build Flags

The test Makefile uses several special flags for compatibility:

**Control Flow Protection Detection** ([test/regtest/Makefile:1-4]()):

```makefile
FCF_NONE := $(shell \
    if gcc -fcf-protection=none --version 2>&1 | grep -q 'unrecognized'; \
        then true; \
        else echo -fcf-protection=none; fi)
```

This detects whether the compiler supports `-fcf-protection=none` and conditionally applies it to avoid Intel CET complications in testing.

**Test Binary Compilation Flags**:
- `-no-pie` / `-pie` - Test both position-dependent and position-independent executables
- `-nostdlib` - Build minimal test binaries without standard library
- `-Wl,--section-start=.text=0xa000000` - Fixed address for predictable testing
- `-Wl,-z -Wl,max-page-size=4096` - Consistent page size
- `-Wl,--export-dynamic` - Export symbols for dynamic loading tests

Sources: [test/regtest/Makefile:1-22]()

## Installation Process

The `install` target in the Makefile handles installation of binaries, documentation, headers, and examples to a system location (default `/usr`):

**Installation Layout** ([Makefile:85-141]()):

```
$(PREFIX)/
├── bin/
│   ├── e9patch              # Main backend binary
│   ├── e9tool               # Main frontend binary
│   └── e9compile            # Compilation wrapper script
├── share/
│   ├── doc/
│   │   ├── e9patch/
│   │   │   ├── e9patch-programming-guide.html
│   │   │   └── LICENSE
│   │   └── e9tool/
│   │       ├── e9tool-user-guide.html
│   │       └── LICENSE
│   ├── e9tool/examples/    # Example instrumentation code
│   └── e9compile/include/  # Instrumentation headers
│       ├── stdlib.c
│       └── e9loader.h
├── include/
│   └── e9tool/
│       ├── e9tool.h         # Public API header
│       └── e9plugin.h       # Plugin API header
└── share/man/man1/
    ├── e9patch.1.gz
    ├── e9tool.1.gz
    └── e9compile.1.gz
```

**Documentation Processing**:

The installation process transforms Markdown documentation to HTML using `markdown` and performs path substitution with `sed` to update internal links for the installed location.

Sources: [Makefile:85-141]()

## External Dependencies

E9Patch depends on two external libraries that are vendored in the `contrib/` directory:

### Zydis Disassembler

**Purpose**: x86-64 instruction decoding and disassembly  
**Usage**: Only linked with `e9tool` (frontend), not `e9patch` (backend)  
**Build**: [contrib/zydis/]() compiled via [Makefile:147-148]()  

The [Makefile.zydis:1-31]() shows the Zydis build configuration:

- **Core modules**: `Decoder`, `DecoderData`, `Formatter*`, `MetaInfo`, `Mnemonic`, `Register`
- **Dependencies**: Zycore library (allocator, data structures, string utilities)
- **Output**: `libZydis.a` static library

### libdw (DWARF Library)

**Purpose**: Parsing DWARF debug information for source-level analysis  
**Usage**: Only linked with `e9tool` (frontend)  
**Build**: [contrib/libdw/]() compiled via [Makefile:150-151]()

The library is customized for E9Patch's needs, as seen in the modified memory allocator implementation in [contrib/libdw/libdw_alloc.c:158-183]() which stubs out pthread functions for static linking.

**Why Local Builds?**

The `dev`, `release`, `debug`, and `sanitize` targets use local builds of dependencies ([Makefile:153-156]()):
- Ensures consistent versions across platforms
- Allows for E9Patch-specific modifications
- Enables static linking for easier deployment
- Avoids system library version conflicts

Sources: [Makefile:147-156](), [Makefile.zydis:1-31](), [contrib/libdw/libdw_alloc.c:158-183]()

## Code Organization for Developers

Understanding the source code organization helps when extending E9Patch:

**Frontend (e9tool) Source Structure**:
```
src/e9tool/
├── e9tool.cpp          # Main entry point, CLI parsing
├── e9frontend.cpp      # High-level workflow coordination
├── e9parser.cpp        # Match/patch DSL parsing
├── e9action.cpp        # Action specification handling
├── e9cfg.cpp           # Control flow graph construction
├── e9metadata.cpp      # Metadata generation for trampolines
├── e9codegen.cpp       # Trampoline code generation
├── e9csv.cpp           # CSV import/export
├── e9dwarf.cpp         # DWARF debug info parsing
├── e9types.cpp         # Type system implementation
├── e9x86_64.cpp        # x86-64 specific analysis
├── e9tool.h            # Public API header
└── e9plugin.h          # Plugin interface definition
```

**Backend (e9patch) Source Structure**:
```
src/e9patch/
├── e9patch.cpp         # Main entry point
├── e9api.cpp           # JSON-RPC protocol implementation
├── e9json.cpp          # JSON parsing utilities
├── e9tactics.cpp       # Patching tactics (T0-T3, B0-B2)
├── e9trampoline.cpp    # Trampoline instantiation
├── e9alloc.cpp         # Memory allocation (interval tree)
├── e9mapping.cpp       # Physical memory mapping
├── e9elf.cpp           # ELF format handling
├── e9pe.cpp            # PE format handling
├── e9emit.cpp          # Binary emission
├── e9optimize.cpp      # Optimization passes
├── e9CFR.cpp           # Control flow recovery utilities
├── e9x86_64.cpp        # Instruction relocation
├── e9loader_elf.cpp    # ELF runtime loader
├── e9loader_pe.cpp     # PE runtime loader
└── e9loader.h          # Loader interface
```

Sources: [Makefile:12-40]()

## Development Best Practices

### Building for Development

For active development, use the `debug` target to enable symbols and disable optimization:

```bash
make clean && make -j$(nproc) debug
```

This enables:
- Full debugging symbols (`-g`)
- No optimization (`-O0`)
- GDB support
- Easier single-stepping through code

### Memory Error Detection

Use the `sanitize` target to detect memory errors during development:

```bash
make clean && make -j$(nproc) sanitize
```

This enables AddressSanitizer (`-fsanitize=address`) which detects:
- Buffer overflows/underflows
- Use-after-free
- Memory leaks
- Stack corruption

### Testing Changes

After modifying code, rebuild and run regression tests:

```bash
# Rebuild e9tool and e9patch
make clean && make -j$(nproc) dev

# Rebuild test binaries and run regression tests
cd test/regtest
make clean && make
./regtest
```

The `regtest` binary ([test/regtest/Makefile:30]()) executes all test cases and reports failures.

Sources: [Makefile:162-166](), [test/regtest/Makefile:30]()

## Advanced Build Topics

### Cross-Compilation Considerations

While E9Patch is primarily designed for native x86-64 Linux builds, the build system provides hooks for customization:

- `PREFIX` - Installation prefix (default `/usr`)
- `CXXFLAGS` - Compiler flags (can add cross-compilation flags)
- `DESTDIR` - Installation root for packaging

### Dependency Override

For the `all` target, the build expects system-installed libraries:

```bash
# Requires: apt-get install libdw-dev zydis-dev
make clean && make -j$(nproc) all
```

This is faster for repeated builds during development but may have version compatibility issues.

### Loader Customization

The loaders ([src/e9patch/e9loader_elf.cpp](), [src/e9patch/e9loader_pe.cpp]()) can be modified for custom initialization behavior. After modifying a loader:

1. Clean loader artifacts: `rm -f src/e9patch/e9loader_*.c e9loader_*.o e9loader_*.bin`
2. Rebuild: `make -j$(nproc) dev`
3. The modified loader will be automatically recompiled and embedded

The loader compilation uses a custom linker script `e9loader.ld` to control memory layout.

Sources: [Makefile:70-83]()

## Documentation Generation

E9Patch includes comprehensive man pages and user guides. During development, you can regenerate HTML documentation:

```bash
# Convert markdown to HTML (requires markdown utility)
markdown doc/e9tool-user-guide.md > e9tool-user-guide.html
markdown doc/e9patch-programming-guide.md > e9patch-programming-guide.html
```

The `install` target automatically performs this conversion and applies path transformations to update internal links ([Makefile:95-105]()).

Sources: [Makefile:95-105]()

---

