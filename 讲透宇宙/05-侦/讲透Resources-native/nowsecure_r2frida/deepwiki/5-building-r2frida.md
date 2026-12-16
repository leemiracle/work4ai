<!-- source: DeepWiki mcp.deepwiki.com · repo nowsecure/r2frida · page 5 Building r2frida · fetched 2026-11-16 -->

# Building r2frida

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [config.h.w64](config.h.w64)
- [configure](configure)
- [configure.acr](configure.acr)
- [make.bat](make.bat)
- [test/db/extras/version](test/db/extras/version)

</details>



This page explains how to build r2frida from source code. It covers the build process across different platforms, dependencies, configuration options, and installation steps. For detailed information about using r2frida after installation, see the [Overview](#1) page.

## Build System Overview

r2frida uses different build systems depending on the target platform:

1. **Unix-like systems** (Linux, macOS): Uses a Makefile with a configuration script
2. **Windows**: Uses a batch script (`make.bat`)
3. **Mobile platforms** (Android, iOS): Requires special build procedures in the Makefile

The build system needs to compile both the C-based plugin (`io_frida.so`/`.dll`/`.dylib`) and the TypeScript agent, which gets bundled into the plugin.

```mermaid
graph TD
    subgraph "Build System Components"
        config["./configure"]
        makefile["Makefile"]
        makebat["make.bat"]
        r2compile["r2frida-compile"]
    end
    
    subgraph "Dependencies"
        r2["radare2"]
        frida["Frida SDK"]
        nodejs["Node.js / npm"]
        compiler["C Compiler"]
    end
    
    subgraph "Build Outputs"
        plugin["io_frida.so/dll/dylib"]
        agent["_agent.js"]
        tool["r2frida-compile"]
    end
    
    config --> makefile
    makefile --> frida
    makefile --> tool
    makefile --> agent
    makefile --> plugin
    makebat --> frida
    makebat --> agent
    makebat --> plugin
    
    r2 --> makefile
    r2 --> makebat
    nodejs --> agent
    compiler --> plugin
    compiler --> tool
    frida --> plugin
    
    tool --> agent
```

Sources: [Makefile:175-181](), [make.bat:57-108]()

## Build Dependencies

Before building r2frida, you need to install the following dependencies:

| Dependency | Purpose | Required By |
|------------|---------|-------------|
| radare2    | Base framework | All components |
| C compiler (gcc/clang) | Compiling C code | io_frida plugin |
| pkg-config | Finding library paths | Build system |
| git        | Source code management | Build system |
| curl or wget | Downloading Frida SDK | Build system |
| xz         | Extracting Frida SDK | Build system |
| Node.js & npm | Compiling agent TypeScript | Agent (unless using precompiled) |

The build system automatically downloads the Frida SDK, which is a core dependency.

Sources: [configure:232-501](), [Makefile:390-407]()

## Build Process Flow

The build process follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Configure as "./configure"
    participant Make as "make"
    participant SDK as "Frida SDK"
    participant Agent as "TypeScript Agent"
    participant R2Compile as "r2frida-compile"
    participant Plugin as "io_frida plugin"
    
    User->>Configure: ./configure
    Configure->>User: config.mk & config.h
    User->>Make: make
    Make->>SDK: Download if missing
    Make->>R2Compile: Build r2frida-compile
    Make->>Agent: Compile TypeScript to JavaScript
    Agent->>Agent: Generate _agent.h
    Make->>Plugin: Compile C code
    Plugin->>Plugin: Link with Frida SDK
    Make->>User: io_frida.so/dll/dylib
    User->>Make: make install
    Make->>User: Install files
```

Sources: [Makefile:175-245](), [make.bat:57-112]()

## Building on Unix-like Systems

### Prerequisites

Ensure you have the following installed:
- radare2
- pkg-config
- build-essential (gcc, make)
- curl or wget
- git
- xz-utils
- Node.js and npm (unless using precompiled agent)

### Build Steps

1. Clone the repository:
   ```
   git clone https://github.com/nowsecure/r2frida
   cd r2frida
   ```

2. Run the configuration script:
   ```
   ./configure
   ```

3. Build r2frida:
   ```
   make
   ```

4. Install (system-wide or user):
   ```
   sudo make install     # System-wide
   make user-install     # User-only
   ```

### Configuration Options

You can customize the build with various options passed to `./configure`:

| Option | Description |
|--------|-------------|
| `--prefix=DIR` | Set installation prefix (default: /usr/local) |
| `--with-precompiled-agent` | Use precompiled agent instead of building it |

Sources: [configure:119-168](), [Makefile:331-372]()

## Building on Windows

### Prerequisites

- Visual Studio with C/C++ compiler
- radare2 for Windows
- git
- PowerShell

### Build Steps

1. Clone the repository:
   ```
   git clone https://github.com/nowsecure/r2frida
   cd r2frida
   ```

2. Open a Visual Studio Developer Command Prompt

3. Run the build script:
   ```
   make.bat
   ```

4. The script will:
   - Download the Frida SDK for Windows
   - Build r2frida-compile.exe
   - Compile the agent
   - Build io_frida.dll
   - Create a distribution ZIP file
   - Install to the radare2 plugins directory

Sources: [make.bat:1-137]()

## Building for Mobile Platforms

### Android

r2frida supports building for Android ARM and ARM64 architectures:

```
make android
```

This will:
1. Download radare2 Android libraries
2. Build for ARM64 using the NDK
3. Build for ARM using the NDK
4. Create output files in /tmp/

Sources: [Makefile:266-315]()

### iOS

Building for iOS requires macOS with Xcode:

```
make ios
```

This will:
1. Download the r2 iOS SDK
2. Cross-compile r2frida for iOS
3. Create a plugin compatible with jailbroken iOS devices

Sources: [Makefile:194-219]()

## The r2frida-compile Tool

The `r2frida-compile` tool is a key component that compiles the TypeScript agent into JavaScript. It's built during the r2frida build process.

```mermaid
graph LR
    subgraph "r2frida-compile"
        input["Agent TypeScript"]
        compile["TypeScript Compiler"]
        output["_agent.js"]
        header["_agent.h"]
    end
    
    input --> compile
    compile --> output
    output --> header
    
    subgraph "Plugin Build"
        source["io_frida.c"]
        header --> compilation["Compilation"]
        compilation --> plugin["io_frida.so"]
    end
```

The tool handles:
1. Compiling TypeScript to JavaScript
2. Optionally generating a C header file for embedding
3. Optimizing the resulting JavaScript

Sources: [Makefile:385-388](), [make.bat:57-88]()

## Advanced Build Options

### Cross-Compilation

The Makefile supports cross-compilation by setting appropriate environment variables:

```
CC=aarch64-linux-gnu-gcc make
```

### Build with Address Sanitizer

For development and debugging, you can build with Address Sanitizer:

```
make asan
```

Sources: [Makefile:109-115](), [Makefile:222-224]()

## Troubleshooting Common Build Issues

| Issue | Solution |
|-------|----------|
| Missing radare2 | Install radare2 or set correct R2_BASE path |
| Failed to download Frida SDK | Check network connection or download manually |
| Node.js errors | Ensure Node.js and npm are installed |
| Compilation errors | Check compiler and required headers are installed |

## Installation

After building, use one of these commands to install:

1. System-wide installation:
   ```
   sudo make install
   ```

2. User-only installation:
   ```
   make user-install
   ```

3. Symbolic link installation (for development):
   ```
   make symstall      # System-wide symlinks
   make user-symstall # User-only symlinks
   ```

This will install:
- The plugin (`io_frida.so`) to the radare2 plugin directory
- The `r2frida-compile` tool to the radare2 bin directory
- Man pages

Sources: [Makefile:331-372]()

## Packaging and Distribution

r2frida can be packaged in various formats:

- Debian: `make deb`
- Android binaries: `make android STRIP_SYMBOLS=yes`
- Windows ZIP: Created automatically by make.bat

For a complete release build:
```
make release
```

Sources: [Makefile:182-183](), [Makefile:374-376](), [make.bat:115-133]()

---

