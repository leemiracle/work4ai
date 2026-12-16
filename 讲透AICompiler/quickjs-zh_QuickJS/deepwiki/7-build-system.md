<!-- source: DeepWiki mcp.deepwiki.com · repo quickjs-zh/QuickJS · page 7 Build System · fetched 2026-11-17 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [bench.md](bench.md)
- [readme.txt](readme.txt)

</details>



The QuickJS build system is responsible for compiling, packaging, and installing the QuickJS JavaScript engine and its associated tools. This document covers the configuration options, build process, cross-compilation capabilities, and installation procedures for QuickJS. For information about embedding QuickJS in your applications, see [Embedding QuickJS](#7.3).

## Overview

QuickJS uses a GNU Make-based build system that supports multiple platforms, configurations, and optimization levels. The build system generates the core interpreter (`qjs`), compiler (`qjsc`), calculator (`qjscalc`), and library files (`libquickjs.a`).

```mermaid
graph TD
    Start["Build Process"] --> Config["Configure Build Options"]
    Config --> Compile["Compile Source Files"]
    Compile --> Link["Link Executables/Libraries"]
    Link --> Install["Install (Optional)"]
    
    subgraph "Configuration Options"
        Platform["Platform Options"]
        Optimization["Optimization Options"]
        Features["Feature Options"]
        Debug["Debug Options"]
    end
    
    Config --> Platform
    Config --> Optimization
    Config --> Features
    Config --> Debug
    
    subgraph "Build Artifacts"
        QJS["qjs interpreter"]
        QJSC["qjsc compiler"]
        QJSCALC["qjscalc calculator"]
        LIB["libquickjs.a"]
    end
    
    Link --> QJS
    Link --> QJSC
    Link --> QJSCALC
    Link --> LIB
```

Sources: [Makefile:1-50](), [README.md:103-111]()

## Configuration Options

The build system provides numerous configuration options that can be enabled by editing the Makefile directly or by setting environment variables. The following table lists the main configuration options:

| Option | Default | Description |
|--------|---------|-------------|
| CONFIG_DARWIN | Auto-detected | Enabled for macOS builds |
| CONFIG_WIN32 | Disabled | Windows cross-compilation support |
| CONFIG_LTO | Enabled | Link Time Optimization for smaller/faster executables |
| CONFIG_WERROR | Disabled | Treat warnings as errors |
| CONFIG_M32 | Disabled | Force 32-bit build for some utilities |
| CONFIG_COSMO | Disabled | Cosmopolitan build support |
| CONFIG_PROFILE | Disabled | Enable gprof profiler |
| CONFIG_ASAN | Disabled | Enable Address Sanitizer |
| CONFIG_BIGNUM | Enabled | Include BigFloat/BigDecimal, math mode, faster large integers |
| PREFIX | /usr/local | Installation directory prefix |

### Compiler Selection

The build system automatically selects the appropriate compiler based on the platform and configuration:

```mermaid
flowchart TD
    start["Compiler Selection"]
    clang{"CONFIG_CLANG?"}
    cosmo{"CONFIG_COSMO?"}
    gcc["Use GCC"]
    
    start --> clang
    clang -- Yes --> useClang["Use Clang"]
    clang -- No --> cosmo
    cosmo -- Yes --> useCosmo["Use Cosmocc"]
    cosmo -- No --> gcc
    
    subgraph "Compiler Flags"
        common["Common Flags:
        -g -Wall -fwrapv"]
        opt["Optimization Flags:
        -O0 (Debug)
        -Os (Small)
        -O2 (Default)"]
        lto{"CONFIG_LTO?"}
        ltoFlags["LTO Flags:
        -flto"]
    end
    
    useClang --> common
    useCosmo --> common
    gcc --> common
    common --> opt
    opt --> lto
    lto -- Yes --> ltoFlags
```

Sources: [Makefile:69-108]()

## Build Targets

The QuickJS build system provides several main targets:

### Core Targets

- `all`: Builds all main executables and libraries
- `qjs`: Command-line interpreter (REPL)
- `qjsc`: JavaScript compiler
- `qjscalc`: Calculator application
- `libquickjs.a`: Static library
- `clean`: Removes all build artifacts

### Special Targets

- `test`: Runs the built-in test suite
- `bench-v8`: Runs the V8 benchmark suite
- `build_doc`: Builds the documentation
- `install`: Installs QuickJS to the system

Sources: [Makefile:157-169](), [Makefile:397-435]()

## Building QuickJS

### Basic Build

To build QuickJS with the default configuration:

1. Clone or download the QuickJS repository
2. Run `make` in the repository root directory

This will build the main executables (`qjs`, `qjsc`) and libraries.

### Customizing the Build

To customize the build, edit the Makefile and uncomment or modify the desired configuration options at the top of the file, then run `make`.

For example, to enable Windows cross-compilation:

1. Uncomment `#CONFIG_WIN32=y` in the Makefile
2. Run `make`

### Library Variants

The build system creates different library variants depending on the configuration:

1. `libquickjs.a`: Standard library (or non-LTO version when LTO is enabled)
2. `libquickjs.lto.a`: LTO-optimized library (when CONFIG_LTO is enabled)

These libraries can be linked into your applications that embed QuickJS.

Sources: [Makefile:249-255]()

## Cross-Compilation

QuickJS supports cross-compilation for different platforms, particularly Windows.

### Windows Cross-Compilation

To cross-compile QuickJS for Windows from a Linux host:

1. Ensure you have the MinGW cross-compiler installed
2. Uncomment `#CONFIG_WIN32=y` in the Makefile
3. Run `make`

The build system will use the appropriate cross-compiler prefix (`i686-w64-mingw32-` for 32-bit or `x86_64-w64-mingw32-` for 64-bit) and generate Windows executables with `.exe` extensions.

```mermaid
flowchart TD
    start["Cross-Compilation"]
    win32{"CONFIG_WIN32?"}
    m32{"CONFIG_M32?"}
    
    start --> win32
    win32 -- No --> native["Native Build"]
    win32 -- Yes --> m32
    
    m32 -- Yes --> win32_32["Use i686-w64-mingw32- prefix"]
    m32 -- No --> win32_64["Use x86_64-w64-mingw32- prefix"]
    
    win32_32 --> windows["Windows Build"]
    win32_64 --> windows
    
    windows --> qjsExe["qjs.exe"]
    windows --> qjscExe["qjsc.exe"]
    windows --> libWin["libquickjs.a for Windows"]
```

Sources: [Makefile:56-67]()

### Cross-Compilation Special Handling

When cross-compiling, the build system needs to generate a `qjsc` compiler that runs on the host system to compile JavaScript code during the build process. The build system handles this by building a host-specific version (`host-qjsc`) alongside the target version.

Sources: [Makefile:158-165](), [Makefile:217-222]()

## Feature Configuration

QuickJS allows disabling specific JavaScript features to reduce the executable size. These options are especially useful when compiling JavaScript to standalone executables with `qjsc`.

### Available Feature Flags

- `-fno-eval`: Remove support for the `eval()` function
- `-fno-string-normalize`: Remove string normalization
- `-fno-regexp`: Remove regular expression support
- `-fno-json`: Remove JSON support
- `-fno-proxy`: Remove Proxy object support
- `-fno-map`: Remove Map/Set support
- `-fno-typedarray`: Remove TypedArray support
- `-fno-promise`: Remove Promise support

Example of feature configuration for minimal size (used in the hello example):

```
HELLO_OPTS=-fno-string-normalize -fno-map -fno-promise -fno-typedarray \
           -fno-typedarray -fno-regexp -fno-json -fno-eval -fno-proxy \
           -fno-date -fno-module-loader -fno-bigint
```

Sources: [Makefile:338-340](), [Makefile:230-232]()

## Installation

To install QuickJS on your system:

1. Build QuickJS with `make`
2. Run `sudo make install` to install to the default location (`/usr/local`)

To change the installation directory, set the `PREFIX` environment variable:

```
PREFIX=/opt/quickjs make install
```

### Installation Structure

The installation creates the following directory structure:

```
$PREFIX/
├── bin/
│   ├── qjs           # Interpreter
│   ├── qjsc          # Compiler
│   └── qjscalc       # Calculator (symlink to qjs)
├── include/quickjs/
│   ├── quickjs.h     # Main QuickJS header
│   └── quickjs-libc.h # Libc integration header
└── lib/quickjs/
    ├── libquickjs.a       # Standard library
    └── libquickjs.lto.a   # LTO library (if CONFIG_LTO enabled)
```

Sources: [Makefile:320-331]()

## Examples and Testing

The build system includes several examples that demonstrate how to use QuickJS, including:

1. Static compilation of JavaScript to C code and then to executables
2. Using modules
3. Creating and using native C modules

### Building and Running Examples

To build the examples:

```
make examples/hello
make examples/hello_module
make examples/test_fib
```

The build system also provides comprehensive testing capabilities:

- `make test`: Run basic tests
- `make test2`: Run Test262 conformance tests
- `make microbench`: Run microbenchmarks

Sources: [Makefile:336-371](), [Makefile:397-435]()

## Relationship to Other Components

The build system interacts with various components of the QuickJS engine:

```mermaid
flowchart TD
    build["Build System"]
    
    subgraph "Core Components"
        core["JS Core"]
        libc["QuickJS LibC"]
        unicode["Unicode Library"]
        regexp["RegExp Engine"]
        bf["BigNum Library"]
    end
    
    subgraph "Tools & Executables"
        qjs["qjs Interpreter"]
        qjsc["qjsc Compiler"]
        qjscalc["qjscalc Calculator"]
    end
    
    subgraph "Libraries & Modules"
        libquickjs["libquickjs.a"]
        modules["Native Modules"]
    end
    
    build --> core
    build --> libc
    build --> unicode
    build --> regexp
    build --> bf
    
    build --> qjs
    build --> qjsc
    build --> qjscalc
    
    build --> libquickjs
    build --> modules
    
    core --> libquickjs
    libc --> libquickjs
    unicode --> libquickjs
    regexp --> libquickjs
    bf --> libquickjs
    
    libquickjs --> qjs
    libquickjs --> qjsc
    libquickjs --> qjscalc
```

Sources: [Makefile:190-196]()

## Conclusion

The QuickJS build system provides a flexible and powerful way to build, configure, and install the QuickJS JavaScript engine. By understanding the various configuration options and build targets, users can customize QuickJS to meet their specific needs, from minimal embedded systems to full-featured development environments.

For more detailed information about specific aspects of QuickJS, refer to the following related pages:

- [Compilation Options](#7.1) for more details on specific compiler flags and optimizations
- [Cross-compilation](#7.2) for advanced cross-compilation scenarios
- [Embedding QuickJS](#7.3) for information on integrating QuickJS into your own applications

---

