# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lock.yml](.github/workflows/lock.yml)
- [.github/workflows/releases.yml](.github/workflows/releases.yml)
- [DEVELOPING.md](DEVELOPING.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.arch](Dockerfile.arch)
- [Dockerfile.lldb](Dockerfile.lldb)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [docs/install.sh](docs/install.sh)
- [docs/setup.md](docs/setup.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [nix/bundle/nfpm.yaml](nix/bundle/nfpm.yaml)
- [nix/devshell.nix](nix/devshell.nix)
- [nix/overlay/gdb.nix](nix/overlay/gdb.nix)
- [nix/portable.nix](nix/portable.nix)
- [nix/pwndbg.nix](nix/pwndbg.nix)
- [nix/pyenv.nix](nix/pyenv.nix)
- [pwndbg/aglib/heap/jemalloc.py](pwndbg/aglib/heap/jemalloc.py)
- [pwndbg/lib/version.py](pwndbg/lib/version.py)
- [pyproject.toml](pyproject.toml)
- [scripts/release.sh](scripts/release.sh)
- [uv.lock](uv.lock)

</details>



This document provides a high-level introduction to pwndbg, a powerful debugger enhancement tool designed for reverse engineers, exploit developers, and low-level software developers. It explains pwndbg's core architecture, key features, and how the different components interact.

## What is pwndbg?

Pwndbg (/paʊnˈdiˌbʌɡ/) is a Python-based plug-in for GDB and LLDB that enhances the debugging experience with features specifically tailored for reverse engineering, exploit development, and low-level software analysis. It addresses the limitations of vanilla GDB and LLDB by providing intuitive commands, enhanced displays, and specialized analysis tools.

As described in the repository:

> Pwndbg is a Python module which is loaded directly into GDB or LLDB. It provides a suite of utilities and enhancements that fill the gaps left by these debuggers, smoothing out rough edges and making them more user-friendly.

Sources: [README.md:9-30]()

## Core Architecture

Pwndbg is organized into several interdependent subsystems that work together to enhance the debugging experience. Below is a high-level view of the architecture:

```mermaid
graph TD
    subgraph "Core Architecture"
        User["User"] --> Debugger["GDB/LLDB"]
        Debugger --> Pwndbg["pwndbg"]
        
        Pwndbg --> CommandSystem["Command System"]
        Pwndbg --> ContextDisplay["Context Display"]
        Pwndbg --> MemoryAnalysis["Memory Analysis"]
        Pwndbg --> DebuggerAbstraction["Debugger Abstraction API"]
    end
    
    subgraph "Debugging Interface"
        DebuggerAbstraction --> GDBImpl["GDB Implementation"]
        DebuggerAbstraction --> LLDBImpl["LLDB Implementation"]
    end
    
    subgraph "Configuration System"
        Config["Configuration Parameters"] --> Pwndbg
        Theme["Theming System"] --> Pwndbg
        Events["Event System"] --> Pwndbg
    end
    
    Target["Target Process"] --- Debugger
```

Sources: [README.md:9-30](), [DEVELOPING.md:215-226](), [pyproject.toml:1-32]()

### Key Components

#### 1. Debugger Abstraction Layer

The debugger abstraction layer provides a unified interface to both GDB and LLDB, allowing pwndbg to work seamlessly with either debugger. This layer handles the differences between the two debuggers, providing a consistent API for the rest of pwndbg.

```mermaid
graph TD
    subgraph "Debugger Abstraction Layer"
        DBG["pwndbg.dbg"] --> GDBMod["pwndbg.dbg.gdb"]
        DBG --> LLDBMod["pwndbg.dbg.lldb"]
        DBG --> ProcessAPI["Process API"]
        DBG --> MemoryAPI["Memory Access API"]
        DBG --> RegisterAPI["Register API"]
        DBG --> SymbolAPI["Symbol Resolution"]
        DBG --> EventAPI["Event Handling"]
    end
    
    subgraph "Application Logic"
        AGLIB["pwndbg.aglib"] --> DBG
    end
    
    subgraph "User Interface"
        Commands["pwndbg.commands"] --> AGLIB
    end
```

Sources: [DEVELOPING.md:215-226](), [DEVELOPING.md:239-309]()

#### 2. Command System

The command system allows pwndbg to register custom commands with GDB and LLDB. It handles command registration, parsing, and execution. Commands are implemented as Python functions and are registered with the debugger through decorators.

```mermaid
graph TD
    subgraph "Command Registration"
        Decorator["@ArgparsedCommand"] --> Function["Command Functions"]
        Function --> Register["Command Registry"]
    end
    
    subgraph "Command Execution"
        UserInput["User Input"] --> Parser["Argument Parser"]
        Parser --> Execution["Command Execution"]
        Execution --> Output["Output Formatting"]
    end
    
    Register --> Parser
```

Sources: [DEVELOPING.md:154-173]()

#### 3. Context Display

The context display is one of the most visible features of pwndbg. It shows the current execution state, including register values, disassembly, stack, and memory information. The context display is automatically updated when the program stops.

```mermaid
graph TD
    subgraph "Context Display Components"
        Context["Context Command"] --> Regs["Registers"]
        Context --> Disasm["Disassembly"]
        Context --> Stack["Stack"]
        Context --> Backtrace["Backtrace"]
        Context --> Heap["Heap Information"]
        Context --> Custom["Custom Sections"]
    end
    
    subgraph "Display Triggers"
        Stop["Program Stop"] --> UpdateContext["Update Context"]
        Manual["Manual Invocation"] --> UpdateContext
        UpdateContext --> Context
    end
```

Sources: [DEVELOPING.md:221-221]()

#### 4. Memory Analysis

The memory analysis subsystem provides tools for analyzing memory, including memory mapping, heap analysis, and memory searching. It includes commands like `vmmap`, `heap`, and `search`.

```mermaid
graph TD
    subgraph "Memory Analysis Tools"
        Memory["Memory Module"] --> VMMap["vmmap - Memory Regions"]
        Memory --> Heap["heap - Heap Analysis"]
        Memory --> Search["search - Pattern Matching"]
        Memory --> Telescope["telescope - Pointer Chains"]
        Memory --> Hexdump["hexdump - Memory Content"]
    end
    
    subgraph "Memory Access Layer"
        VMMap --> MemoryAccess["Memory Access API"]
        Heap --> MemoryAccess
        Search --> MemoryAccess
        Telescope --> MemoryAccess
        Hexdump --> MemoryAccess
    end
    
    MemoryAccess --> DebuggerAPI["Debugger API"]
```

Sources: [README.md:13-13]()

## Feature Highlights

Pwndbg offers a wide range of features for debugging and reverse engineering:

### Enhanced Commands

Pwndbg provides a large number of commands that extend GDB and LLDB functionality, including:

| Category | Commands | Description |
|----------|----------|-------------|
| Memory Analysis | `vmmap`, `telescope`, `hexdump` | Visualize memory layout, follow pointer chains, and display memory content |
| Heap Analysis | `heap`, `bins`, `arenas` | Analyze heap structures for exploit development |
| Disassembly | `nearpc`, `pdisas` | Enhanced disassembly with annotations |
| Compatibility | `dd`, `dq`, `dps` | WinDbg-style commands for familiar workflow |
| Code Emulation | `nextret`, `nextcall` | Step through code using emulation |
| Search | `search`, `grep` | Search memory for patterns |

Sources: [README.md:12-14](), [pyproject.toml:8-27]()

### Multi-Debugger Support

Pwndbg is unique in its ability to work seamlessly with both GDB and LLDB, providing a consistent debugging experience regardless of the underlying debugger:

| Use Case | Supported Debugger |
|----------|-------------------|
| Linux binaries/ELF files | GDB, LLDB |
| Mach-O binaries (macOS) | LLDB |
| Linux kernel debugging | GDB, LLDB |
| Linux user-space emulation | GDB |
| Embedded debugging | GDB, LLDB |

Sources: [README.md:51-68]()

### Compatibility Table

| Feature | Supported Version | Notes |
|---------|-------------------|-------|
| pwndbg-gdb | Python 3.10+, GDB 12.1+ | Tested on Ubuntu 22.04/24.04 |
| pwndbg-lldb | Python 3.12+, LLDB 19+ | Experimental/early-stage support |
| qemu-user | QEMU 8.1+ | vFile API needed for vmmap |
| qemu-system | QEMU 6.2+ | Supported version on Ubuntu 22.04+ |

Sources: [README.md:73-78]()

## Internal Architecture

The following diagram shows the internal organization of pwndbg and how the components interact:

```mermaid
graph TD
    subgraph "Dependency Graph"
        Commands["pwndbg.commands"] --> AgLib["pwndbg.aglib"]
        AgLib --> DbgAPI["pwndbg.dbg"]
        Commands --> Config["pwndbg.config"]
        Commands --> UI["pwndbg.ui"]
    end
    
    subgraph "Core Modules"
        DbgAPI --> GDB["GDB Python API"]
        DbgAPI --> LLDB["LLDB Python API"]
        
        AgLib --> Memory["Memory Analysis"]
        AgLib --> Proc["Process Info"]
        AgLib --> Disasm["Disassembly"]
        AgLib --> Heap["Heap Analysis"]
        AgLib --> ELF["ELF Analysis"]
        
        Config --> Theme["Theme System"]
        Config --> Events["Event System"]
        
        UI --> Color["Color Management"]
        UI --> Banner["Banner Display"]
    end
```

Sources: [pyproject.toml:8-27](), [DEVELOPING.md:209-226]()

## Installation Methods

Pwndbg can be installed in several ways:

1. **Source Installation**:
   ```
   git clone https://github.com/pwndbg/pwndbg
   cd pwndbg
   ./setup.sh
   ```

2. **Nix Package Manager**:
   ```
   nix shell github:pwndbg/pwndbg
   pwndbg ./your-binary
   ```

3. **Portable Installation**:
   Download pre-built packages from the [releases page](https://github.com/pwndbg/pwndbg/releases)
   
4. **Package Installation**:
   Available for various Linux distributions including Debian, RPM-based systems, Alpine, and Arch Linux

Sources: [README.md:82-205](), [docs/setup.md:8-86]()

## Usage Examples

To start debugging with pwndbg, simply launch GDB or LLDB with the pwndbg wrapper:

- GDB: `pwndbg ./your-binary`
- LLDB: `pwndbg-lldb ./your-binary`

Once inside the debugger, you can use all standard debugger commands along with pwndbg's enhanced commands.

For example, the `context` command provides a comprehensive view of the current execution state:

```
pwndbg> context
```

This will display registers, disassembly, stack, and other relevant information based on your configuration.

Sources: [README.md:90-100](), [README.md:206-208]()

## Configuration

Pwndbg is highly configurable through its configuration system. You can view and modify configuration parameters using the `config` command:

```
pwndbg> config
```

Theme settings can be adjusted using the `theme` command:

```
pwndbg> theme
```

Configuration changes persist across sessions and can be set in your `.gdbinit` or `.lldbinit` file.

Sources: [DEVELOPING.md:177-193]()

## Further Resources

- For detailed command documentation, see [Command System](#3)
- For information about the context display, see [Context Command](#4)
- For memory analysis capabilities, see [Memory Analysis](#5)
- For heap analysis, see [Heap Analysis](#5.2)
- For command creation and extension, see [Adding a Command](#3.1)

Sources: [README.md:13-13]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/lock.yml](.github/workflows/lock.yml)
- [.github/workflows/releases.yml](.github/workflows/releases.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [README.md](README.md)
- [docs/install.sh](docs/install.sh)
- [docs/setup.md](docs/setup.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [gdbinit.py](gdbinit.py)
- [lint.sh](lint.sh)
- [nix/bundle/nfpm.yaml](nix/bundle/nfpm.yaml)
- [nix/devshell.nix](nix/devshell.nix)
- [nix/overlay/gdb.nix](nix/overlay/gdb.nix)
- [nix/portable.nix](nix/portable.nix)
- [nix/pwndbg.nix](nix/pwndbg.nix)
- [nix/pyenv.nix](nix/pyenv.nix)
- [pwndbg/aglib/heap/jemalloc.py](pwndbg/aglib/heap/jemalloc.py)
- [pwndbg/lib/version.py](pwndbg/lib/version.py)
- [pyproject.toml](pyproject.toml)
- [scripts/release.sh](scripts/release.sh)
- [setup-dev.sh](setup-dev.sh)
- [setup.sh](setup.sh)
- [uv.lock](uv.lock)

</details>



This page details the various methods to install and set up pwndbg, a powerful debugging enhancement tool for GDB and LLDB. You'll find instructions for different platforms, installation methods, and configuration options to get pwndbg running on your system.

## Overview

Pwndbg supports multiple installation methods depending on your preferences and requirements:

1. **Source installation** - Installing directly from the GitHub repository
2. **Package-based installation** - Using platform-specific packages
3. **Portable installation** - Using pre-built portable binaries
4. **Nix package manager** - Quick installation on any distribution

```mermaid
flowchart TD
    start([Start Installation]) --> decision{"Choose Installation\nMethod"}
    
    decision -->|"Source"| sourceMethod["Clone Repository\nand Run setup.sh"]
    decision -->|"Package"| packageMethod["Install RPM/DEB/APK/etc.\nPackage"]
    decision -->|"Portable"| portableMethod["Extract Prebuilt Tarball"]
    decision -->|"Nix"| nixMethod["Use Nix Package Manager"]
    
    sourceMethod --> sourceSetup["Dependencies installation\nand virtual environment setup"]
    packageMethod --> packageSetup["Package manager handles\ndependencies"]
    portableMethod --> portableSetup["Self-contained - No\ndependencies required"]
    nixMethod --> nixSetup["Nix handles dependencies\nand environment"]
    
    sourceSetup --> complete
    packageSetup --> complete
    portableSetup --> complete
    nixSetup --> complete
    
    complete([Installation Complete])
```

Sources: [README.md:82-133](), [setup.sh:1-233]()

## System Requirements

Pwndbg is compatible with various platforms and architectures. The installation process varies slightly depending on your environment.

### Compatibility Table

| Component | Supported Version | Notes |
|-----------|-------------------|-------|
| pwndbg-gdb | Python 3.10+ & GDB 12.1+ | Battle-tested on Ubuntu 22.04/24.04 |
| pwndbg-lldb | Python 3.12+ & LLDB 19+ | Experimental/early-stage support |
| qemu-user | QEMU 8.1+ | vFile API is needed for vmmap |
| qemu-system | QEMU 6.2+ | Supported version since Ubuntu 22.04 |

### Debugger Selection Guide

Pwndbg supports both GDB and LLDB, each with specific use cases:

| Use Case | Recommended Debugger |
|----------|----------------------|
| Debugging Linux binaries/ELF files | GDB or LLDB |
| Debugging Mach-O binaries on macOS | LLDB |
| Linux kernel debugging (qemu-system) | GDB or LLDB |
| Linux user-space emulation (qemu-user) | GDB |
| Embedded debugging (ARM Cortex/RISC-V) | GDB or LLDB |

Sources: [README.md:52-78](), [pyproject.toml:1-134]()

## Installation Methods

### Method 1: Installing from Source

This is the traditional method, installing directly from the pwndbg GitHub repository:

```bash
git clone https://github.com/pwndbg/pwndbg
cd pwndbg
./setup.sh
```

The `setup.sh` script automatically:
1. Installs required system dependencies
2. Creates a Python virtual environment
3. Installs Python dependencies
4. Configures GDB to load pwndbg at startup

For developers who also want to set up the development environment:

```bash
./setup-dev.sh
```

Sources: [README.md:103-122](), [setup.sh:1-233](), [setup-dev.sh:1-352]()

### Method 2: Using Nix Package Manager

The Nix package manager provides a straightforward method to install pwndbg on any distribution:

```bash
# For GDB
nix shell github:pwndbg/pwndbg
pwndbg ./your-binary

# For LLDB
nix shell github:pwndbg/pwndbg#pwndbg-lldb
pwndbg-lldb ./your-binary
```

Sources: [README.md:96-100](), [flake.nix:1-242]()

### Method 3: Portable Installation

This method uses pre-built binaries with all dependencies included, requiring no additional system packages.

```mermaid
flowchart LR
    download["Download Portable\nPackage"] --> extract["Extract Package"]
    extract --> run["Run Binary"]
    
    subgraph "Binary Options"
    runGDB["pwndbg\n(For GDB)"]
    runLLDB["pwndbg-lldb\n(For LLDB)"]
    end
    
    run --> runGDB
    run --> runLLDB
```

#### Option 1: Using tarball (works on any distribution)

```bash
tar -v -xf ./pwndbg_2025.04.18_amd64.tar.xz
# Run with ./pwndbg/bin/pwndbg
```

#### Option 2: Using platform-specific packages

For RPM-based systems (CentOS/Alma/Rocky/RHEL):
```bash
dnf install ./pwndbg-2025.04.18.x86_64.rpm
# Run with pwndbg
```

For DEB-based systems (Debian/Ubuntu/Kali):
```bash
apt install ./pwndbg_2025.04.18_amd64.deb
# Run with pwndbg
```

For Alpine:
```bash
apk add --allow-untrusted ./pwndbg_2025.04.18_x86_64.apk
# Run with pwndbg
```

For Arch Linux:
```bash
pacman -U ./pwndbg-2025.04.18-1-x86_64.pkg.tar.zst
# Run with pwndbg
```

Sources: [README.md:144-205](), [nix/portable.nix:1-202](), [docs/install.sh:1-217]()

### Method 4: Quick Installation Script

For a streamlined experience, you can use the provided installation script:

```bash
curl -sL https://raw.githubusercontent.com/pwndbg/pwndbg/dev/docs/install.sh | bash -s -- -t pwndbg-gdb
# OR
curl -sL https://raw.githubusercontent.com/pwndbg/pwndbg/dev/docs/install.sh | bash -s -- -t pwndbg-lldb
```

Sources: [docs/install.sh:1-217]()

## Installation Process Details

The installation process involves several key components regardless of the method chosen:

```mermaid
flowchart TD
    subgraph "Installation Components"
        dep[/"System Dependencies"/]
        python[/"Python Environment"/]
        cfg[/"GDB/LLDB Configuration"/]
        src[/"Pwndbg Source Code"/]
    end
    
    subgraph "Setup Script Flow"
        detect["Detect OS"] --> distro["Identify Distribution"]
        distro --> install["Install Dependencies"]
        install --> venv["Create Python Virtual Environment"]
        venv --> pyDeps["Install Python Dependencies"]
        pyDeps --> gdbInit["Configure GDB/LLDB initialization"]
    end
    
    dep --- install
    python --- venv
    python --- pyDeps
    cfg --- gdbInit
    src --- gdbInit
```

### System Dependencies

The `setup.sh` script automatically detects your Linux distribution and installs the required dependencies using the appropriate package manager:

- Ubuntu/Debian: `apt-get install -y git gdb gdbserver python3-dev python3-venv python3-setuptools libglib2.0-dev libc6-dbg curl`
- Fedora/RHEL: `dnf -y install gdb gdb-gdbserver python-devel python3-devel glib2-devel make curl`
- Arch Linux: `pacman -S --noconfirm --needed git gdb python which debuginfod curl`
- And others...

For x86_64 systems, it also installs 32-bit debugging symbols to help debug 32-bit applications.

Sources: [setup.sh:21-72]()

### Python Environment Setup

Pwndbg creates a Python virtual environment to manage its dependencies:

1. It determines the Python version used by GDB using:
   ```bash
   PYVER=$(gdb -batch -q --nx -ex 'pi import sysconfig; print(sysconfig.get_config_var("VERSION"))')
   ```

2. Creates a virtual environment at `./.venv` (or at `$PWNDBG_VENV_PATH` if set)

3. Installs dependencies using the `uv` package manager:
   ```bash
   uv sync --extra gdb
   ```

The installation process verifies Python version compatibility (3.10+).

Sources: [setup.sh:180-220](), [gdbinit.py:1-227](), [pyproject.toml:1-134]()

### GDB/LLDB Configuration

After installation, pwndbg configures your debugger to load automatically:

- For GDB: Adds `source /path/to/pwndbg/gdbinit.py` to your `~/.gdbinit` file
- For LLDB: Installation varies depending on whether you're using source or portable installation

The initialization files handle:
1. Python environment setup
2. Path configuration
3. Loading pwndbg components
4. Setting up UTF-8 encoding

Sources: [gdbinit.py:1-227](), [setup.sh:224-233]()

## Post-Installation Configuration

After installation, you can customize pwndbg's behavior through configuration commands.

### Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `PWNDBG_VENV_PATH` | Path to virtual environment | `./.venv` |
| `PWNDBG_NO_AUTOUPDATE` | Disable automatic dependency updates | Not set |
| `PWNDBG_LOGLEVEL` | Log level for debugging | `WARNING` |
| `PWNDBG_PROFILE` | Enable performance profiling | Not set |
| `DEBUGINFOD_URLS` | URLs for debuginfod servers | Varies by distribution |

Sources: [gdbinit.py:135-139](), [gdbinit.py:150-151](), [gdbinit.py:168-169](), [setup.sh:83-85]()

### Automatic Updates

By default, pwndbg automatically updates its dependencies when loaded in GDB. You can disable this by setting:

```bash
export PWNDBG_NO_AUTOUPDATE=1
```

This prevents pwndbg from checking and updating its dependencies each time it's loaded.

Sources: [gdbinit.py:69-108](), [gdbinit.py:181-184]()

### Virtual Environment Management

Pwndbg uses a Python virtual environment to manage its dependencies. By default, this is located at `./.venv` in the pwndbg directory, but you can specify a different location using:

```bash
export PWNDBG_VENV_PATH=/custom/path/to/venv
```

Alternatively, to skip using the virtual environment:

```bash
export PWNDBG_VENV_PATH=PWNDBG_PLEASE_SKIP_VENV
```

This is useful in environments where you manage Python dependencies differently.

Sources: [gdbinit.py:135-139](), [gdbinit.py:142-146]()

## Troubleshooting

### Common Installation Issues

1. **GDB Python version mismatch**:
   - Message: `Error: '/path/to/python' does not exist or is not executable.`
   - Solution: Install the specific Python version needed by your GDB build:
     ```bash
     sudo apt install python3.X  # X matches the version needed
     ```

2. **Python version not supported**:
   - Message: `Your system has unsupported python version`
   - Solution: Use an appropriate pwndbg release:
     - For Python 3.8-3.9: `git checkout 2024.08.29`
     - For Python 3.6-3.7: `git checkout 2023.07.17`

3. **Debuginfod services not working**:
   - For Arch Linux, set: `export DEBUGINFOD_URLS=https://debuginfod.archlinux.org`
   - Or restart your system after installation

4. **Permission issues**:
   - If you encounter permission errors, try running:
     ```bash
     sudo apt install python3-venv  # For Ubuntu/Debian
     ```

Sources: [setup.sh:186-206](), [setup.sh:200-206]()

### Platform-Specific Notes

#### macOS

For macOS users, the recommended installation method is using the portable package or Nix:

```bash
# Using portable package
tar -v -xf ./pwndbg_2025.04.18_macos_amd64.tar.xz  # For Intel Macs
tar -v -xf ./pwndbg_2025.04.18_macos_arm64.tar.xz  # For Apple Silicon

# Using Nix
nix shell github:pwndbg/pwndbg
```

Direct source installation using `setup.sh` is not supported on macOS.

Sources: [setup.sh:121-125](), [README.md:144-170]()

#### Cross-Architecture Debugging

For cross-architecture debugging, portable packages are available for:
- ARM (aarch64, armv7)
- RISC-V (riscv64)
- PowerPC (powerpc64, powerpc64le)
- s390x
- LoongArch (loongarch64)

Sources: [README.md:155-160](), [.github/workflows/releases.yml:10-28]()

## Verifying Installation

After installation, you can verify that pwndbg is working correctly by running:

```bash
# For GDB
pwndbg
# Within GDB
pwndbg> help
pwndbg> version

# For LLDB
pwndbg-lldb
# Within LLDB
(lldb) pwndbg
pwndbg> help
pwndbg> version
```

The `version` command should display the installed pwndbg version, confirming successful installation.

Sources: [pwndbg/lib/version.py:1-36]()

---

# Page: Command System

# Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwndbg/__init__.py](pwndbg/__init__.py)
- [pwndbg/commands/__init__.py](pwndbg/commands/__init__.py)
- [pwndbg/commands/ida.py](pwndbg/commands/ida.py)
- [pwndbg/commands/misc.py](pwndbg/commands/misc.py)
- [pwndbg/commands/start.py](pwndbg/commands/start.py)

</details>



The pwndbg Command System is the core framework that enables pwndbg to register and execute custom commands in the debugger. It provides a structured way to extend GDB/LLDB with new functionality, organize commands into categories, and manage command execution flow. This document explains how the command system works internally and how it interfaces with the debugger.

For information about creating new commands, see [Creating New Commands](#3.1).

## Command Registration

Commands in pwndbg are registered using either the `Command` class or the `ArgparsedCommand` decorator, with the latter being preferred for commands with complex argument parsing needs.

```mermaid
graph TD
    UserFunction["User-defined Function"] --> ArgparsedDecorator["@ArgparsedCommand Decorator"]
    UserFunction --> CommandClass["Command Class"]
    ArgparsedDecorator --> ArgparsedCommandClass["_ArgparsedCommand Class"]
    ArgparsedCommandClass --> CommandClass
    CommandClass --> CommandRegistry["Command Registry"]
    CommandRegistry --> CommandsList["commands List"]
    CommandRegistry --> CommandNamesSet["command_names Set"]
```

The Command Registration Architecture diagram shows how a user-defined function becomes a command in pwndbg. The system works as follows:

1. A user-defined function is decorated with `@ArgparsedCommand` or wrapped with the `Command` class.
2. The `@ArgparsedCommand` decorator internally creates an instance of `_ArgparsedCommand` which extends `Command`.
3. The command is registered in the global `commands` list and its name is added to the `command_names` set.

Sources: [pwndbg/commands/__init__.py:36-37](), [pwndbg/commands/__init__.py:74-201](), [pwndbg/commands/__init__.py:597-654]()

## Command Execution Flow

When a user enters a command in the debugger, the command system processes it through a well-defined execution flow.

```mermaid
graph TD
    UserInput["User Input"] --> DbgCmd["Debugger Command Handler"]
    DbgCmd --> Invoke["Command.invoke(argument, from_tty)"]
    Invoke --> SplitArgs["Command.split_args(argument)"]
    SplitArgs --> CheckRepeat["Command.check_repeated(argument, from_tty)"]
    SplitArgs --> Call["Command.__call__(*args, **kwargs)"]
    Call --> Function["User Function Execution"]
    Call --> ErrorHandling["Error Handling via pwndbg.exception.handle()"]
```

The Command Execution Flow diagram illustrates how a command is processed from user input to function execution:

1. The user enters a command, which is passed to the debugger's command handler.
2. The debugger calls the command's `invoke` method with the raw argument string and a flag indicating whether the command was entered from a terminal.
3. The `invoke` method uses `split_args` to parse the argument string into Python args and kwargs.
4. The command checks if it's being repeated (user pressed Enter to repeat the last command).
5. The command calls its `__call__` method, which executes the user function.
6. Any errors are handled by `pwndbg.exception.handle()`.

Sources: [pwndbg/commands/__init__.py:143-164](), [pwndbg/commands/__init__.py:131-141](), [pwndbg/commands/__init__.py:193-201]()

## Command Categories

Commands in pwndbg are organized into categories defined in the `CommandCategory` enum, which helps users find and understand related commands.

```mermaid
graph TD
    CommandsList["commands List"] --> Categories["CommandCategory Enum"]
    Categories --> StartCat["START"]
    Categories --> NextCat["NEXT/STEP/CONTINUE"]
    Categories --> ContextCat["CONTEXT"]
    Categories --> MemoryCat["MEMORY"]
    Categories --> StackCat["STACK"]
    Categories --> HeapCat["PTMALLOC2/JEMALLOC"]
    Categories --> RegisterCat["REGISTER"]
    Categories --> ProcessCat["PROCESS"]
    Categories --> DisassCat["DISASS"]
    Categories --> MiscCat["MISC"]
    Categories --> WinDbgCat["WINDBG"]
    Categories --> DevCat["DEV"]
```

The Command Categories diagram shows how commands are organized into logical groups. The categories include:

1. **START**: Commands for starting program execution (`start`, `entry`)
2. **CONTEXT**: Commands for displaying execution context
3. **MEMORY**: Commands for examining memory
4. **STACK**: Commands for examining the stack
5. **REGISTER**: Commands for examining registers
6. **DISASS**: Commands for disassembling code
7. **MISC**: Miscellaneous commands
8. And more

Users can view commands by category using the `pwndbg -c CATEGORY` command.

Sources: [pwndbg/commands/__init__.py:40-59](), [pwndbg/commands/misc.py:76-143]()

## Conditional Command Execution

Pwndbg provides a set of decorators that control when commands can be executed, ensuring they're only run in appropriate contexts.

```mermaid
graph TD
    CommandFunction["Command Function"] --> Conditionals["Conditional Decorators"]
    Conditionals --> OnlyWhenRunning["@OnlyWhenRunning"]
    Conditionals --> OnlyWithFile["@OnlyWithFile"]
    Conditionals --> OnlyWhenLocal["@OnlyWhenLocal"]
    Conditionals --> OnlyWithHeap["@OnlyWithResolvedHeapSyms / @OnlyWhenHeapIsInitialized"]
    Conditionals --> OnlyForKernel["@OnlyWhenQemuKernel / @OnlyWhenUserspace"]
    Conditionals --> OtherConditions["Other Conditional Decorators"]
    Conditionals --> ArgparsedCmd["@ArgparsedCommand"]
    ArgparsedCmd --> RegisterCommand["Register Command"]
```

The Conditional Command Execution diagram illustrates how decorators control command execution:

1. **@OnlyWhenRunning**: Command can only be executed when the program is running
2. **@OnlyWithFile**: Command can only be executed when a file is loaded
3. **@OnlyWhenLocal**: Command can only be executed in local debugging sessions
4. **@OnlyWithResolvedHeapSyms**: Command requires resolved heap symbols
5. **@OnlyWhenQemuKernel**: Command is specific to QEMU kernel debugging

Conditional decorators are applied before the `@ArgparsedCommand` decorator, which registers the command.

Sources: [pwndbg/commands/__init__.py:314-556](), [pwndbg/commands/start.py:133-135](), [pwndbg/commands/ida.py:23-25]()

## Command Argument Handling

The command system provides robust argument handling capabilities, particularly through the `ArgparsedCommand` decorator which integrates with Python's `argparse` module.

```mermaid
graph TD
    ArgparseParser["argparse.ArgumentParser"] --> ArgparsedCommand["@ArgparsedCommand"]
    ArgparsedCommand --> _ArgparsedCommand["_ArgparsedCommand Class"]
    _ArgparsedCommand --> SplitArgs["split_args() Method"]
    SplitArgs --> ParseArgs["parser.parse_args()"]
    ParseArgs --> CommandFunction["Command Function"]
    
    FixTypes["Argument Type Fixers"] --> FixFuncs["fix(), fix_int(), fix_reraise()"]
    FixTypes --> ParseArgs
    FixFuncs --> CommandFunction
```

The Command Argument Handling diagram shows how arguments are processed:

1. An `argparse.ArgumentParser` is created to define the command's arguments.
2. The parser is passed to the `@ArgparsedCommand` decorator.
3. The decorator creates an `_ArgparsedCommand` instance which overrides `split_args()`.
4. When the command is invoked, `split_args()` uses the parser to convert the raw argument string to Python args/kwargs.
5. Special "fixer" functions like `fix()`, `fix_int()`, and `fix_reraise()` help convert GDB expressions to Python values.

This powerful argument handling system makes it easy to create commands with complex arguments, options, and help documentation.

Sources: [pwndbg/commands/__init__.py:559-595](), [pwndbg/commands/__init__.py:204-308](), [pwndbg/commands/misc.py:19-29](), [pwndbg/commands/start.py:50-71]()

## Command Listing and Discovery

Pwndbg provides a built-in `pwndbg` command that lists available commands, helping users discover and understand the available functionality.

```mermaid
graph TD
    PwndbgCommand["pwndbg Command"] --> ListFilter["list_and_filter_commands()"]
    ListFilter --> CategoryFilter["Filter by Category"]
    ListFilter --> PatternFilter["Filter by Pattern"]
    ListFilter --> Commands["commands List"]
    ListFilter --> ResultTable["Tabulated Results"]
    CategoryFilter --> DisplayCommands["Display Commands by Category"]
```

The Command Listing and Discovery diagram shows how users can find and explore commands:

1. The `pwndbg` command lists all registered commands.
2. Users can filter commands by category with `pwndbg -c CATEGORY`.
3. Users can filter commands by pattern with `pwndbg PATTERN`.
4. Command aliases are displayed alongside the primary command name.
5. Commands are displayed in a tabulated format with their descriptions.

Examples:
- `pwndbg`: List all pwndbg commands
- `pwndbg -c MEMORY`: List all Memory-related commands
- `pwndbg heap`: List all commands containing "heap"

Sources: [pwndbg/commands/misc.py:99-143](), [pwndbg/commands/misc.py:145-178]()

## Internal Command Registry

Internally, the command system maintains a registry of all commands and prevents duplicate registrations.

| Variable | Type | Purpose |
|----------|------|---------|
| `commands` | List[Command] | Stores all registered command objects |
| `command_names` | Set[str] | Stores all registered command names |
| `builtin_override_whitelist` | Set[str] | GDB built-in commands that pwndbg can override |

When a command is registered:
1. It's checked against `command_names` to prevent duplicates.
2. If it would override a GDB built-in command, it's checked against `builtin_override_whitelist`.
3. The command is added to `commands` and its name to `command_names`.

During a pwndbg reload operation, special handling allows re-registering existing commands.

Sources: [pwndbg/commands/__init__.py:36-37](), [pwndbg/commands/__init__.py:77-87](), [pwndbg/commands/__init__.py:114-124]()

## Command Aliasing

The command system supports command aliases, allowing multiple command names to execute the same function.

```mermaid
graph TD
    CommandFunction["Command Function"] --> MainCommand["Primary Command"]
    CommandFunction --> AliasCommand1["Alias Command 1"]
    CommandFunction --> AliasCommand2["Alias Command 2"]
    MainCommand --> CommandRegistry["Command Registry"]
    AliasCommand1 --> CommandRegistry
    AliasCommand2 --> CommandRegistry
    AliasCommand1 --> IsAlias["is_alias = True"]
    AliasCommand2 --> IsAlias
```

Aliases can be specified when registering a command:

```python
@pwndbg.commands.ArgparsedCommand(
    parser, 
    aliases=["main", "init"],
    category=CommandCategory.START
)
def start(args=None):
    # Command implementation
    pass
```

The `start` command above can also be invoked as `main` or `init`. Aliases are stored in the command object and displayed when listing commands.

Sources: [pwndbg/commands/__init__.py:88-98](), [pwndbg/commands/start.py:77-83]()

## Conclusion

The pwndbg Command System provides a robust framework for extending debugger functionality through custom commands. It handles command registration, argument parsing, conditional execution, and more. Understanding this system is essential for both users who want to make the most of pwndbg's capabilities and developers who want to extend pwndbg with new commands.

---

# Page: Creating New Commands

# Creating New Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPING.md](DEVELOPING.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.arch](Dockerfile.arch)
- [Dockerfile.lldb](Dockerfile.lldb)
- [docker-compose.yml](docker-compose.yml)
- [pwndbg/__init__.py](pwndbg/__init__.py)
- [pwndbg/commands/__init__.py](pwndbg/commands/__init__.py)
- [pwndbg/commands/ida.py](pwndbg/commands/ida.py)
- [pwndbg/commands/misc.py](pwndbg/commands/misc.py)
- [pwndbg/commands/reload.py](pwndbg/commands/reload.py)
- [pwndbg/commands/shell.py](pwndbg/commands/shell.py)
- [pwndbg/commands/start.py](pwndbg/commands/start.py)

</details>



This page explains how to create and register new commands in pwndbg. The command system in pwndbg provides a structured and user-friendly way to extend the debugger with custom functionality. You'll learn how to create commands that integrate seamlessly with GDB and LLDB, how to parse arguments, and how to control when your commands can be executed.

## Command System Architecture

The pwndbg command system builds on top of the underlying debugger's API but provides a more consistent and feature-rich interface for creating commands. Two primary approaches exist for defining commands: directly using the `Command` class or using the higher-level `ArgparsedCommand` decorator, which is the recommended approach for most cases.

### Command Registration and Execution Flow

```mermaid
graph TD
    subgraph "Command Definition"
        Function["Python Function"] --> ArgparsedDecorator["@ArgparsedCommand"]
        ArgparsedDecorator --> ConditionalDecorator["@ConditionalDecorators\n(e.g., @OnlyWhenRunning)"]
        ConditionalDecorator --> CommandObj["Command Object"]
        CommandObj --> Register["Register with pwndbg\ncommand_names set\ncommands list"]
    end
    
    subgraph "Command Execution"
        UserInput["User Types Command"] --> Debugger["GDB/LLDB"]
        Debugger --> Handler["pwndbg Command Handler"]
        Handler --> SplitArgs["Split Arguments\n(Command.split_args)"]
        SplitArgs --> CheckConditions["Check Conditions\n(e.g., is program running?)"]
        CheckConditions --> ExecuteFunction["Execute Command Function"]
        ExecuteFunction --> DisplayResult["Display Result"]
    end
```

Sources: [pwndbg/commands/__init__.py:74-201](pwndbg/commands/__init__.py:74-201), [pwndbg/commands/__init__.py:597-654](pwndbg/commands/__init__.py:597-654)

## Creating a Basic Command

To create a new command in pwndbg, follow these steps:

1. Create a new Python file in the `pwndbg/commands/` directory (e.g., `my_command.py`)
2. Define a parser using `argparse` for command arguments
3. Define a function that will be executed when the command is invoked
4. Decorate the function with `@pwndbg.commands.ArgparsedCommand`
5. Import your module in the `load_commands` function in `pwndbg/commands/__init__.py`

Here's an example of a basic command:

```
import argparse

import pwndbg.commands
from pwndbg.commands import CommandCategory

parser = argparse.ArgumentParser(description="Command description.")
parser.add_argument("arg", type=str, help="An example argument.")

@pwndbg.commands.ArgparsedCommand(parser, category=CommandCategory.MISC)
def my_command(arg):
    """Print the argument"""
    print(f"Argument is {arg}")
```

Sources: [DEVELOPING.md:154-173](DEVELOPING.md:154-173), [pwndbg/commands/misc.py:16-33](pwndbg/commands/misc.py:16-33)

## Command Categories

Commands in pwndbg are organized into categories to make them easier to find. When creating a command, you should specify an appropriate category using the `category` parameter of the `ArgparsedCommand` decorator.

```mermaid
graph TD
    subgraph "CommandCategory Enum"
        CC["CommandCategory"] --> Start["START: Start Commands"]
        CC --> Next["NEXT: Step/Next/Continue"]
        CC --> Context["CONTEXT: Context Display"]
        CC --> Heap["PTMALLOC2: GLibc Heap"]
        CC --> Memory["MEMORY: Memory Commands"]
        CC --> Stack["STACK: Stack Commands"]
        CC --> Disass["DISASS: Disassembly"]
        CC --> Misc["MISC: Miscellaneous"]
        CC --> Other["...Other Categories..."]
    end
    
    subgraph "Command Mapping"
        Start --> StartCommand["start, entry commands"]
        Next --> NextCommand["next, step commands"]
        Context --> ContextCommand["context command"]
        Memory --> MemoryCommand["hexdump, vmmap commands"]
        Misc --> MiscCommand["misc. utility commands"]
    end
```

Sources: [pwndbg/commands/__init__.py:40-59](pwndbg/commands/__init__.py:40-59), [pwndbg/commands/misc.py:99-100](pwndbg/commands/misc.py:99-100)

## Argument Parsing

The recommended way to handle command arguments is with the `ArgparsedCommand` decorator, which leverages Python's `argparse` module. This provides many benefits:

1. Automatic generation of help messages
2. Type conversion and validation
3. Support for optional arguments and flags
4. Consistent error handling

Special type converters are available for debugging-specific arguments:

- `pwndbg.commands.AddressExpr`: Evaluates expressions as addresses
- `pwndbg.commands.HexOrAddressExpr`: Accepts both hex strings and address expressions
- `pwndbg.commands.fix_int_reraise_arg`: Evaluates expressions as integers

Example of advanced argument parsing:

```
parser = argparse.ArgumentParser(description="Examine memory")
parser.add_argument("address", type=pwndbg.commands.AddressExpr, help="Address to examine")
parser.add_argument("-n", "--count", type=int, default=16, help="Number of units")
parser.add_argument("-f", "--format", choices=["x", "d", "s"], default="x", help="Display format")
```

Sources: [pwndbg/commands/__init__.py:687-703](pwndbg/commands/__init__.py:687-703), [pwndbg/commands/start.py:51-74](pwndbg/commands/start.py:51-74)

## Conditional Decorators

Pwndbg provides several decorators that control when commands can be executed. These help prevent commands from being run in contexts where they don't make sense and provide clear error messages to users.

Common conditional decorators include:

| Decorator | Purpose |
|-----------|---------|
| `@OnlyWhenRunning` | Command can only run when the program is being debugged |
| `@OnlyWithFile` | Command can only run when a binary file is loaded |
| `@OnlyWhenLocal` | Command can only run for local (not remote) debugging sessions |
| `@OnlyWhenHeapIsInitialized` | Command can only run after the heap is initialized |

Example usage:

```
@pwndbg.commands.ArgparsedCommand(parser, category=CommandCategory.MEMORY)
@pwndbg.commands.OnlyWhenRunning
def hexdump(address, count=16, width=16, fmt='x'):
    """Display a hexdump of memory."""
    # Command implementation
```

Conditional decorators should be applied after the `ArgparsedCommand` decorator.

Sources: [pwndbg/commands/__init__.py:314-554](pwndbg/commands/__init__.py:314-554), [pwndbg/commands/start.py:132-135](pwndbg/commands/start.py:132-135)

## Command Aliases

You can define aliases for your command to provide alternative ways to invoke it:

```
@pwndbg.commands.ArgparsedCommand(
    parser,
    aliases=["hex", "x"],
    category=CommandCategory.MEMORY
)
def hexdump(address, count=16, width=16, fmt='x'):
    """Display a hexdump of memory."""
    # Command implementation
```

Sources: [pwndbg/commands/__init__.py:597-654](pwndbg/commands/__init__.py:597-654), [pwndbg/commands/start.py:77-82](pwndbg/commands/start.py:77-82)

## Debugger-Specific Commands

If your command should only be available in a specific debugger (GDB or LLDB), you can use the `only_debuggers` or `exclude_debuggers` parameters:

```
@pwndbg.commands.ArgparsedCommand(
    parser,
    only_debuggers={pwndbg.dbg_mod.DebuggerType.GDB},
    category=CommandCategory.START
)
def gdb_only_command():
    """This command only works in GDB."""
    # Command implementation
```

Sources: [pwndbg/commands/__init__.py:597-654](pwndbg/commands/__init__.py:597-654), [pwndbg/commands/start.py:77-82](pwndbg/commands/start.py:77-82)

## Registering Commands

After defining your command, you need to make sure it gets loaded when pwndbg starts. Add an import for your module in the `load_commands` function in `pwndbg/commands/__init__.py`:

```python
def load_commands():
    # Other imports...
    import pwndbg.commands.my_command
```

Sources: [pwndbg/commands/__init__.py:706-800](pwndbg/commands/__init__.py:706-800)

## Advanced Command Example: Shell Commands

For commands that execute shell commands, you can use the `shell=True` parameter of the `Command` class. pwndbg has a utility function `register_shell_function` for this purpose:

```python
def register_shell_function(cmd, deprecated=False):
    def handler(*a):
        if os.fork() == 0:
            os.execvp(cmd, (cmd,) + a)
        os.wait()
        # Display deprecation message if needed

    handler.__name__ = str(cmd)
    handler.__doc__ = f"Invokes `{cmd}` shell command"

    pwndbg.commands.Command(handler, shell=True, category=CommandCategory.SHELL)
```

Sources: [pwndbg/commands/shell.py:71-87](pwndbg/commands/shell.py:71-87)

## Event Handlers

Commands can also be registered as event handlers to be executed automatically when certain events occur:

```python
@pwndbg.commands.ArgparsedCommand("Synchronize IDA's cursor with GDB.", category=CommandCategory.INTEGRATIONS)
@pwndbg.commands.OnlyWhenRunning
@pwndbg.dbg.event_handler(EventType.STOP)
@pwndbg.integration.ida.withIDA
def j(*args):
    """Synchronize IDA's cursor with GDB"""
    # Command implementation
```

This command will automatically run whenever the program stops execution.

Sources: [pwndbg/commands/ida.py:21-35](pwndbg/commands/ida.py:21-35)

## Best Practices

1. **Use the `ArgparsedCommand` decorator** whenever possible for better argument handling and help messages
2. **Choose an appropriate category** for your command to help users find it
3. **Apply conditional decorators** to prevent commands from being executed in inappropriate contexts
4. **Provide clear and concise docstrings** that explain what the command does
5. **Write helpful error messages** when the command can't be executed or encounters errors
6. **Follow existing command patterns** for consistency

By following these guidelines, you can create commands that integrate seamlessly with pwndbg and provide a great user experience.

Sources: [DEVELOPING.md:154-173](DEVELOPING.md:154-173)

---

# Page: Context Command

# Context Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwndbg/commands/context.py](pwndbg/commands/context.py)
- [pwndbg/ui.py](pwndbg/ui.py)
- [tests/gdb-tests/tests/test_context_commands.py](tests/gdb-tests/tests/test_context_commands.py)

</details>



The Context Command is a core feature of pwndbg that displays the current state of execution in a comprehensive and visually structured format. It provides critical information such as register values, disassembly, stack contents, source code, and more in a single view, making it easier to understand the program's state during debugging.

## Overview

The Context Command (often abbreviated as `ctx`) is designed to give debuggers a comprehensive view of program state at a glance. When invoked, it shows multiple sections of information simultaneously, providing a holistic view of the execution environment.

```mermaid
graph TD
    user["User Input"] --> context["context Command"]
    
    context --> collect["Collect Current State"]
    collect --> render["Render Sections"]
    render --> display["Display Output"]
    
    subgraph "Configuration"
        config_params["Configuration Parameters"]
        output_settings["Output Settings"]
        theme["Theme Settings"]
    end
    
    config_params --> context
    output_settings --> render
    theme --> render
    
    subgraph "Context Sections"
        regs["Registers"]
        disasm["Disassembly"]
        stack["Stack"]
        code["Source Code"]
        backtrace["Backtrace"]
        ghidra["Ghidra Decompilation"]
        expressions["Watched Expressions"]
        threads["Threads"]
        heap_tracker["Heap Tracker"]
    end
    
    render --> regs
    render --> disasm
    render --> stack
    render --> code
    render --> backtrace
    render --> ghidra
    render --> expressions
    render --> threads
    render --> heap_tracker
```

Sources: [pwndbg/commands/context.py:689-772]()

## Usage

The basic command syntax is:

```
context [section1 section2 ...] [--on|--off]
```

Where sections can be any of: `regs`, `disasm`, `code`, `ghidra`, `stack`, `backtrace`, `expressions`, `threads`, `heap_tracker`, or `last_signal`.

For example:
- `context` - Shows all enabled sections
- `context regs disasm` - Shows only registers and disassembly
- `context regs --off` - Disables the registers section in subsequent context commands
- `context --on` - Re-enables all sections

Sources: [pwndbg/commands/context.py:665-686]()

## Architecture

The Context Command is implemented as a modular system where each section is rendered by a dedicated function. The main `context` function orchestrates the display by calling the appropriate section renderers based on configuration.

```mermaid
flowchart TD
    context["context()"]
    
    subgraph "Section Renderers"
        context_regs["context_regs()"]
        context_disasm["context_disasm()"]
        context_code["context_code()"]
        context_stack["context_stack()"]
        context_backtrace["context_backtrace()"]
        context_ghidra["context_ghidra()"]
        context_expressions["context_expressions()"]
        context_threads["context_threads()"]
        context_heap_tracker["context_heap_tracker()"]
        context_last_signal["context_last_signal()"]
    end
    
    context --> sections["Parse Requested Sections"]
    sections --> call["Call Section Renderers"]
    call --> context_regs
    call --> context_disasm
    call --> context_code
    call --> context_stack
    call --> context_backtrace
    call --> context_ghidra
    call --> context_expressions
    call --> context_threads
    call --> context_heap_tracker
    call --> context_last_signal
    
    subgraph "Output Handling"
        output["Output Redirection"]
        formatting["Banner & Formatting"]
        screen_control["Screen Control"]
    end
    
    context_regs --> output
    context_disasm --> output
    context_code --> output
    context_stack --> output
    context_backtrace --> output
    context_ghidra --> output
    context_expressions --> output
    context_threads --> output
    context_heap_tracker --> output
    context_last_signal --> output
    
    output --> formatting
    formatting --> screen_control
    screen_control --> display["Display Result"]
```

Sources: [pwndbg/commands/context.py:689-772](), [pwndbg/commands/context.py:1371-1390]()

## Context Sections

### Registers Section

The registers section displays the current values of CPU registers. It can be displayed in either standard or compact format, with color highlighting for registers that have changed since the last context view.

```
[ REGISTERS / show-flags off / show-compact-regs off ]
RAX  0x00000000
RBX  0x00000000
RCX  0x00000000
RDX  0x00000000
...
```

Configuration options:
- `show-flags` - Whether to show flags registers
- `show-compact-regs` - Whether to show registers in a compact, columnar format
- `show-compact-regs-columns` - Number of columns for compact display
- `show-retaddr-reg` - Whether to show return address register

Sources: [pwndbg/commands/context.py:854-865](), [pwndbg/commands/context.py:901-953]()

### Disassembly Section

The disassembly section shows machine code instructions near the current program counter, with annotations for memory references, function calls, and emulated register values.

```
[ DISASM / x86-64 / set emulate on ]
   0x400080 <_start>       mov    eax, 0                 EAX => 0
   0x400085 <_start+5>     mov    edi, 0x1337            EDI => 0x1337
   0x40008a <_start+10>    mov    esi, 0xdeadbeef        ESI => 0xdeadbeef
 ► 0x40008f <_start+15>    syscall  <SYS_read>
        fd:       0x1337
        buf:      0xdeadbeef
        nbytes:   0x10
```

Configuration options:
- `context-disasm-lines` - Number of lines to display
- `emulate` - Whether to show emulated register values

Sources: [pwndbg/commands/context.py:976-1013]()

### Source Code Section

The source code section displays the actual source code of the program if available, highlighting the current line.

```
[ SOURCE (CODE) ]
In file: example.c:42
 41  int main() {
 ►  42      printf("Hello, World!\n");
 43      return 0;
 44  }
```

Configuration options:
- `context-code-lines` - Number of source code lines to display
- `context-code-tabstop` - Number of spaces for tab characters
- `highlight-source` - Whether to highlight the current line
- `code-prefix` - Prefix marker for the current line

Sources: [pwndbg/commands/context.py:1104-1125]()

### Stack Section

The stack section shows memory contents near the stack pointer, with annotations for recognized pointers.

```
[ STACK ]
00:0000│ rsp  0x7fffffffe000 —▸ 0x7ffff7de1000 ◂— 0x10102464c457f
01:0008│      0x7fffffffe008 —▸ 0x7ffff7ffc620 ◂— 0x0
02:0010│      0x7fffffffe010 ◂— 0x0
```

Configuration options:
- `context-stack-lines` - Number of stack entries to display

Sources: [pwndbg/commands/context.py:1133-1141]()

### Backtrace Section

The backtrace section shows the call stack, with frame numbers and function names.

```
[ BACKTRACE ]
 ► 0 0x400080 main
   1 0x7ffff7a3a080 __libc_start_main+240
```

Configuration options:
- `context-backtrace-lines` - Number of backtrace lines to display
- `backtrace-prefix` - Prefix for current frame
- `backtrace-frame-label` - Label for frame numbers

Sources: [pwndbg/commands/context.py:1152-1197]()

### Ghidra Decompilation Section

The Ghidra decompilation section shows the current function decompiled by Ghidra.

```
[ GHIDRA DECOMPILE ]
int main(int argc, char **argv) {
    printf("Hello, World!\n");
    return 0;
}
```

Configuration options:
- `context-ghidra` - When to show Ghidra decompilation (always, never, if-no-source)

Sources: [pwndbg/commands/context.py:637-660]()

### Expressions Section

The expressions section displays the values of user-defined watches.

```
[ EXPRESSIONS ]
1: $rax = 0x0
2: p/x $rbx
$1 = 0x0
```

Sources: [pwndbg/commands/context.py:592-624]()

### Threads Section

The threads section shows information about all program threads, highlighting the current thread.

```
[ THREADS (3 total) ]
 ► 1  "main" running: 0x400080 <main>
   2  "worker" stopped: 0x400100 <worker_function>
   3  "timer" running: 0x400200 <timer_callback>
```

Configuration options:
- `context-max-threads` - Maximum number of threads to display

Sources: [pwndbg/commands/context.py:1234-1319]()

### Heap Tracker Section

The heap tracker section displays information about potential heap issues detected by pwndbg.

```
[ HEAP TRACKER ]
Detected the following potential issue: Double free detected at 0x55555555a000
```

Sources: [pwndbg/commands/context.py:868-883]()

## Configuring Context

The context display can be configured through various parameters:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `context-sections` | Which sections to display and in what order | `set context-sections "regs disasm stack"` |
| `context-clear-screen` | Whether to clear the screen before printing | `set context-clear-screen on` |
| `context-output` | Where to send output (stdout or file) | `set context-output stdout` |
| `context-reserve-lines` | When to reserve lines to reduce screen shake | `set context-reserve-lines if-ctx-fits` |

For each section, there are specific configuration parameters as outlined in the sections above.

Sources: [pwndbg/commands/context.py:93-107](), [pwndbg/commands/context.py:155-165]()

## Context Output Redirection

You can redirect specific context sections to different outputs using the `contextoutput` command:

```
contextoutput <section> <output> <clearing> [<banner>] [<width>]
```

For example:
- `contextoutput regs /tmp/registers.txt True both` - Send register output to a file
- `contextoutput disasm stdout True none` - Send disassembly to stdout with no banner

Sources: [pwndbg/commands/context.py:295-334]()

## Context History

The context command maintains a history of previous context views, which can be navigated using the following commands:

- `contextprev [count]` - Show previous context
- `contextnext [count]` - Show next context
- `contextsearch <string> [section]` - Search for string in context history

The history feature is particularly useful when analyzing program execution over time, as it allows you to go back and see how the program state has changed.

```mermaid
graph LR
    subgraph "Context History Navigation"
        prev["contextprev"] --> history["Context History"]
        next["contextnext"] --> history
        search["contextsearch"] --> history
        
        history --> display["Display Selected Context"]
    end
    
    subgraph "History Storage"
        section1["Registers History"]
        section2["Disassembly History"]
        section3["Stack History"]
        section4["Other Sections"]
    end
    
    history --> section1
    history --> section2
    history --> section3
    history --> section4
```

Sources: [pwndbg/commands/context.py:348-363](), [pwndbg/commands/context.py:431-538]()

## Watches

You can add expressions to be evaluated and displayed in each context view:

- `contextwatch <expression> [cmd]` - Add watch expression (eval or execute)
- `contextunwatch <num>` - Remove watch expression

For example:
- `contextwatch $rax` - Watch the value of RAX register
- `contextwatch execute "info proc"` - Execute GDB command in each context

Sources: [pwndbg/commands/context.py:544-588]()

## Implementation Details

The context command system in pwndbg is implemented with several key components:

1. **Section Renderers**: Functions like `context_regs()`, `context_disasm()`, etc. that generate the content for each section.

2. **Output Handling**: Classes like `StdOutput`, `FileOutput`, and `CallOutput` that handle redirecting output to different destinations.

3. **History Management**: Functions to store and retrieve historical context views.

4. **UI Formatting**: Banner generation, coloring, and formatting functions.

```mermaid
classDiagram
    class context {
        +command()
        +subcontext: list
        +enabled: bool
    }
    
    class OutputHandler {
        +StdOutput
        +FileOutput
        +CallOutput
    }
    
    class SectionRenderers {
        +context_regs()
        +context_disasm()
        +context_stack()
        +context_code()
        +context_backtrace()
        +context_ghidra()
        +context_expressions()
        +context_threads()
        +context_heap_tracker()
        +context_last_signal()
    }
    
    class HistoryManager {
        +context_history: dict
        +selected_history_index: int
        +serve_context_history()
    }
    
    class WatchManager {
        +expressions: list
        +contextwatch()
        +contextunwatch()
    }
    
    context --> OutputHandler
    context --> SectionRenderers
    context --> HistoryManager
    context --> WatchManager
```

Sources: [pwndbg/commands/context.py:210-282](), [pwndbg/commands/context.py:366-412](), [pwndbg/ui.py:32-52]()

## Conclusion

The Context Command is a powerful tool that provides a comprehensive view of program state during debugging. By understanding its components and configuration options, you can customize it to show exactly the information you need and enhance your debugging experience with pwndbg.

---

# Page: Memory Analysis

# Memory Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwndbg/aglib/elf.py](pwndbg/aglib/elf.py)
- [pwndbg/aglib/file.py](pwndbg/aglib/file.py)
- [pwndbg/aglib/kernel/__init__.py](pwndbg/aglib/kernel/__init__.py)
- [pwndbg/aglib/kernel/vmmap.py](pwndbg/aglib/kernel/vmmap.py)
- [pwndbg/aglib/symbol.py](pwndbg/aglib/symbol.py)
- [pwndbg/aglib/vmmap.py](pwndbg/aglib/vmmap.py)
- [pwndbg/auxv.py](pwndbg/auxv.py)
- [pwndbg/commands/aslr.py](pwndbg/commands/aslr.py)
- [pwndbg/commands/vmmap.py](pwndbg/commands/vmmap.py)
- [pwndbg/gdblib/__init__.py](pwndbg/gdblib/__init__.py)
- [pwndbg/gdblib/symbol.py](pwndbg/gdblib/symbol.py)
- [pwndbg/gdblib/vmmap.py](pwndbg/gdblib/vmmap.py)
- [pwndbg/lib/memory.py](pwndbg/lib/memory.py)
- [tests/gdb-tests/tests/binaries/symbol_1600_and_752.cpp](tests/gdb-tests/tests/binaries/symbol_1600_and_752.cpp)
- [tests/gdb-tests/tests/test_command_vmmap.py](tests/gdb-tests/tests/test_command_vmmap.py)
- [tests/gdb-tests/tests/test_symbol.py](tests/gdb-tests/tests/test_symbol.py)

</details>



This page documents the memory analysis capabilities of pwndbg, which are central to understanding, exploring, and manipulating the memory space of a debugged program. Memory analysis in pwndbg allows users to examine memory maps, explore heap structures, search for patterns in memory, and visualize memory contents.

For specific details on heap analysis, see [Heap Analysis](#5.2). For memory search functionality, see [Search and Pattern Matching](#5.3). For memory display commands like hexdump and telescope, see [Memory Display: Hexdump and Telescope](#5.4).

## Overview of Memory Analysis Framework

Pwndbg's memory analysis functionality provides a robust framework for examining memory layouts, permissions, and contents. It supports various debugging scenarios including regular process debugging, core dump analysis, kernel debugging, and QEMU-based environments.

![Memory Analysis Architecture](memory-analysis-architecture)

```mermaid
graph TD
    User["User"] --> Commands["Memory Commands"]
    
    subgraph "Memory Commands"
        vmmap["vmmap command"] --> MemRegions["Memory regions display"]
        vmmap_add["vmmap-add command"] --> CustomMem["Custom memory regions"]
        vmmap_explore["vmmap-explore command"] --> MemExplore["Memory exploration"]
    end
    
    subgraph "Memory Representation"
        Page["Page class"] --> MemRegions
        Page --> CustomMem
    end
    
    subgraph "Memory Information Sources"
        ProcMaps["/proc/pid/maps"] --> MemSource["Memory Source"]
        CoreDump["Core dump files"] --> MemSource
        ELFHeaders["ELF headers"] --> MemSource
        QEMUInfo["QEMU memory info"] --> MemSource
        KernelTables["Kernel page tables"] --> MemSource
        MemSource --> Page
    end
    
    subgraph "Memory Utilities"
        AUXV["Auxiliary Vector"] --> SymbolResolution["Symbol Resolution"]
        SymbolResolution --> MemRegions
    end
```

Sources: [pwndbg/commands/vmmap.py:1-422](), [pwndbg/gdblib/vmmap.py:1-484](), [pwndbg/lib/memory.py:1-167]()

## Memory Representation

At the core of pwndbg's memory analysis is the `Page` class, which represents a single contiguous memory region with specific permissions and attributes.

### The Page Class

The `Page` class represents a memory region with the following key attributes:

| Attribute | Description |
|-----------|-------------|
| `vaddr`   | Starting virtual address |
| `memsz`   | Size of the memory region in bytes |
| `flags`   | Permission flags (read, write, execute) |
| `offset`  | Offset into the original file (if memory-mapped) |
| `objfile` | Path to the associated file or special region name (e.g., "[stack]", "[heap]") |

The `Page` class provides several convenient properties to check memory attributes:

- `start` and `end` - First and beyond-last address of the region
- `read`, `write`, `execute` - Boolean permission checks
- `rw`, `wx`, `rwx` - Combination permission checks
- `is_stack`, `is_memory_mapped_file` - Identify special regions

Sources: [pwndbg/lib/memory.py:52-166]()

## Memory Mapping System

![Memory Mapping System](memory-mapping-system)

```mermaid
graph TD
    subgraph "User Interface"
        VMMap["vmmap command"] --> VMMapResolver["VMMap Resolver"]
    end
    
    subgraph "Memory Map Resolution"
        VMMapResolver --> LinuxProcFS["Linux /proc/maps"]
        VMMapResolver --> CoreDumpMap["Core Dump Analysis"]
        VMMapResolver --> ELFParsing["ELF File Parsing"]
        VMMapResolver --> QEMUMemInfo["QEMU Memory Info"]
        VMMapResolver --> KernelPageTables["Kernel Page Tables"]
        VMMapResolver --> CustomPages["User-Defined Pages"]
        
        LinuxProcFS --> PageList["List of Page objects"]
        CoreDumpMap --> PageList
        ELFParsing --> PageList
        QEMUMemInfo --> PageList
        KernelPageTables --> PageList
        CustomPages --> PageList
    end
    
    subgraph "Memory Map Display"
        PageList --> FormatAndDisplay["Format and Display"]
        FormatAndDisplay --> HighlightPerms["Highlight by Permissions"]
        FormatAndDisplay --> ShowGaps["Show Memory Gaps"]
        FormatAndDisplay --> FilterByAddr["Filter by Address"]
        FormatAndDisplay --> FilterByModule["Filter by Module"]
    end
```

Sources: [pwndbg/commands/vmmap.py:1-422](), [pwndbg/gdblib/vmmap.py:1-484]()

### Memory Map Sources

Pwndbg gathers memory mapping information from various sources depending on the debugging context:

1. **Process Maps**: For normal process debugging, pwndbg reads `/proc/<pid>/maps` to obtain memory mappings.
   
2. **Core Dump Analysis**: When debugging a core dump, pwndbg combines information from GDB's `info proc mappings` and `maintenance info sections` commands.

3. **ELF Header Parsing**: For libraries and executables, pwndbg can parse ELF headers to determine memory layouts.

4. **QEMU and Kernel Debugging**: Special handling for QEMU user and kernel debugging scenarios, including page table parsing.

5. **Custom Memory Mappings**: User-defined memory mappings for cases where automatic detection fails.

Sources: [pwndbg/gdblib/vmmap.py:46-440](), [pwndbg/aglib/kernel/vmmap.py:1-316]()

### Memory Map Resolution Process

When resolving memory mappings, pwndbg follows this process:

1. Check for custom user-defined memory mappings
2. Attempt to get mappings from the appropriate source based on debugging context
3. Fall back to memory exploration if other methods fail
4. Format and display the mappings with appropriate highlighting

Sources: [pwndbg/commands/vmmap.py:196-287](), [pwndbg/gdblib/vmmap.py:19-37]()

## AUXV Information

The Auxiliary Vector (AUXV) is a key data structure that provides important memory-related information passed by the operating system to a process during startup.

### Key AUXV Values

| AUXV Entry     | Description                         | Memory Analysis Use                              |
|----------------|-------------------------------------|--------------------------------------------------|
| `AT_ENTRY`     | Program entry point                 | Locate the executable in memory                  |
| `AT_PHDR`      | Program headers location            | Parse ELF program headers for memory layout      |
| `AT_BASE`      | Base address of interpreter         | Locate dynamic linker in memory                  |
| `AT_SYSINFO`   | VDSO location                       | Identify special system pages                    |
| `AT_EXECFN`    | Executable filename                 | Identify the main executable                     |

### AUXV Resolution Process

Pwndbg employs several strategies to retrieve AUXV information:

1. Use GDB's `info auxv` command when available
2. Read from `/proc/<pid>/auxv` on Linux systems
3. In difficult cases, explore the stack to locate AUXV data

Sources: [pwndbg/auxv.py:60-144]()

## Symbol Resolution

Symbol resolution is an essential part of memory analysis, providing context by mapping addresses to meaningful names and vice versa.

### Symbol Lookup Process

Pwndbg's symbol resolution system:

1. Attempts to resolve symbols using GDB's built-in symbol table
2. Falls back to external tools (IDA Pro, Ghidra, Rizin) if configured
3. Provides caching to improve performance

Sources: [pwndbg/gdblib/symbol.py:1-39](), [pwndbg/aglib/symbol.py:1-116]()

## Memory Analysis Commands

Pwndbg provides several commands for memory analysis, with `vmmap` being the primary command for displaying memory regions.

### vmmap Command

The `vmmap` command displays the virtual memory map of the current process, showing regions, permissions, sizes, and mapped files.

```
vmmap [ADDRESS|MODULE] [-w/--writable] [-x/--executable] [--gaps]
```

Options:
- Address or module filter: Show only mappings containing the address or module
- `-w/--writable`: Show only writable memory regions
- `-x/--executable`: Show only executable memory regions
- `--gaps`: Display information about unmapped memory gaps
- Lines-before/after options: Control context display

Example output:
```
LEGEND: STACK | HEAP | CODE | DATA | WX | RODATA
0x400000           0x401000 r--p     1000 0      /path/to/binary
0x401000           0x402000 r-xp     1000 1000   /path/to/binary
0x402000           0x403000 rw-p     1000 2000   /path/to/binary
0x7ffff7ff9000     0x7ffff7ffd000 r--p     4000 0      [vvar]
0x7ffff7ffd000     0x7ffff7fff000 r-xp     2000 0      [vdso]
0x7ffffffde000     0x7ffffffff000 rw-p    21000 0      [stack]
```

Sources: [pwndbg/commands/vmmap.py:153-288]()

### Other Memory Mapping Commands

- **vmmap-add**: Add a custom memory region
- **vmmap-explore**: Explore memory around an address and guess its permissions
- **vmmap-clear**: Clear custom memory regions
- **vmmap-load**: Load memory regions from an ELF file

Sources: [pwndbg/commands/vmmap.py:289-421]()

## Special Debugging Scenarios

### Core Dump Analysis

When analyzing a core dump, pwndbg combines information from:
- GDB's `info proc mappings` command
- GDB's `maintenance info sections` command
- AUXV data stored in the core dump

This allows reconstruction of the memory map even when full procfs information isn't available in the core dump.

Sources: [pwndbg/gdblib/vmmap.py:63-149]()

### QEMU Debugging

For QEMU targets, pwndbg provides special handling:

- **QEMU User Mode**: Falls back to exploration techniques when VMMap information isn't available via the GDB stub
- **QEMU Kernel Mode**: Offers methods to extract memory maps via page table parsing or the `monitor info mem` command

Sources: [pwndbg/aglib/kernel/vmmap.py:31-315](), [pwndbg/commands/vmmap.py:155-169]()

### Bare Metal Debugging

For bare metal environments without an OS, pwndbg provides:
- Manual memory map creation (`vmmap-add`)
- ELF section-based mapping (`vmmap-load`)

Sources: [pwndbg/commands/vmmap.py:289-421]()

## Memory Analysis Data Flow

![Memory Analysis Data Flow](memory-analysis-data-flow)

```mermaid
flowchart TD
    Start["User issues memory command"] --> DetectContext["Detect Debugging Context"]
    
    DetectContext --> IsProcess{"Is normal\nprocess?"}
    DetectContext --> IsCoreDump{"Is core\ndump?"}
    DetectContext --> IsQEMU{"Is QEMU\ntarget?"}
    DetectContext --> IsBare{"Is bare\nmetal?"}
    
    IsProcess -->|Yes| ReadProcMaps["Read /proc/pid/maps"]
    IsCoreDump -->|Yes| ParseCoreDump["Parse core dump sections"]
    
    IsQEMU -->|Yes| IsQEMUUser{"User or\nKernel?"}
    IsQEMUUser -->|User| TryQEMUProc["Try limited procfs info"]
    IsQEMUUser -->|Kernel| UsePageTables["Parse page tables or use monitor"]
    
    IsBare -->|Yes| UseCustomMaps["Use custom maps"]
    
    ReadProcMaps --> CreatePages["Create Page objects"]
    ParseCoreDump --> CreatePages
    TryQEMUProc --> CreatePages
    UsePageTables --> CreatePages
    UseCustomMaps --> CreatePages
    
    CreatePages --> FormatOutput["Format and display memory map"]
    FormatOutput --> End["Display to user"]
```

Sources: [pwndbg/commands/vmmap.py:196-287](), [pwndbg/gdblib/vmmap.py:46-440](), [pwndbg/aglib/kernel/vmmap.py:113-316]()

## Integration with Other Pwndbg Features

The memory analysis subsystem integrates with other pwndbg features:

- **Context Display**: Memory maps provide context for the current execution state
- **Heap Analysis**: Built on top of memory mapping to understand heap structures
- **Memory Search**: Uses memory maps to define search boundaries
- **Disassembly**: Provides context about code regions and their permissions

Sources: [pwndbg/commands/vmmap.py:1-422]()

## Implementation Notes

- Memory pages are represented by the `Page` class in [pwndbg/lib/memory.py:52-166]()
- Memory map retrieval logic is primarily in [pwndbg/gdblib/vmmap.py:1-484]()
- Command implementation is in [pwndbg/commands/vmmap.py:1-422]()
- AUXV parsing is handled in [pwndbg/auxv.py:1-225]()
- Special handling for kernel debugging is in [pwndbg/aglib/kernel/vmmap.py:1-316]()
- Symbol resolution is provided by [pwndbg/gdblib/symbol.py:1-39]() and [pwndbg/aglib/symbol.py:1-116]()

Memory analysis is designed to be robust across different debugging scenarios, with fallback mechanisms when primary information sources are unavailable.

---

# Page: Memory Mapping

# Memory Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwndbg/aglib/elf.py](pwndbg/aglib/elf.py)
- [pwndbg/aglib/file.py](pwndbg/aglib/file.py)
- [pwndbg/aglib/kernel/__init__.py](pwndbg/aglib/kernel/__init__.py)
- [pwndbg/aglib/kernel/vmmap.py](pwndbg/aglib/kernel/vmmap.py)
- [pwndbg/aglib/symbol.py](pwndbg/aglib/symbol.py)
- [pwndbg/aglib/vmmap.py](pwndbg/aglib/vmmap.py)
- [pwndbg/auxv.py](pwndbg/auxv.py)
- [pwndbg/commands/aslr.py](pwndbg/commands/aslr.py)
- [pwndbg/commands/vmmap.py](pwndbg/commands/vmmap.py)
- [pwndbg/gdblib/__init__.py](pwndbg/gdblib/__init__.py)
- [pwndbg/gdblib/symbol.py](pwndbg/gdblib/symbol.py)
- [pwndbg/gdblib/vmmap.py](pwndbg/gdblib/vmmap.py)
- [pwndbg/lib/memory.py](pwndbg/lib/memory.py)
- [tests/gdb-tests/tests/binaries/symbol_1600_and_752.cpp](tests/gdb-tests/tests/binaries/symbol_1600_and_752.cpp)
- [tests/gdb-tests/tests/test_command_vmmap.py](tests/gdb-tests/tests/test_command_vmmap.py)
- [tests/gdb-tests/tests/test_symbol.py](tests/gdb-tests/tests/test_symbol.py)

</details>



This page documents how pwndbg retrieves, represents, and displays memory mappings of the target process. Memory mapping is a crucial feature that shows virtual address spaces, permissions, and mapped files - similar to viewing `/proc/self/maps` on Linux.

For information about searching and analyzing specific memory regions, see [Search and Pattern Matching](#5.3). For heap-specific memory analysis, see [Heap Analysis](#5.2).

## Overview of Memory Mapping in pwndbg

The memory mapping system in pwndbg provides information about all mapped memory regions in the debugged process. It handles various debugging scenarios including:

- Live process debugging
- Core dump analysis
- Remote debugging
- QEMU user and kernel mode debugging
- Bare metal debugging

The system attempts to automatically detect memory mappings from various sources and presents them in a uniform, color-coded representation.

Sources: [pwndbg/commands/vmmap.py:1-422](), [pwndbg/gdblib/vmmap.py:1-484]()

## Memory Mapping Architecture

The memory mapping system in pwndbg consists of several interconnected components that work together to provide a comprehensive view of the target's memory layout.

### Component Architecture Diagram

```mermaid
graph TB
    subgraph "User Interface"
        vmmap_cmd["vmmap command"]
        vmmap_add_cmd["vmmap-add command"]
        vmmap_clear_cmd["vmmap-clear command"]
        vmmap_load_cmd["vmmap-load command"]
        vmmap_explore_cmd["vmmap-explore command"]
    end

    subgraph "Core Components"
        vmmap_cache["vmmap caching layer"]
        page_class["Page class"]
        known_maps["Known Maps Detection"]
    end

    subgraph "Map Sources"
        proc_maps["/proc/PID/maps Parser"]
        info_proc["info proc mappings Parser"]
        coredump["Coredump Map Parser"]
        kernel_maps["Kernel Map Retrieval"]
        custom_maps["Custom Map Storage"]
        shared_lib["Shared Library Maps"]
        auxv_maps["AUXV-based Maps"]
    end

    vmmap_cmd --> vmmap_cache
    vmmap_add_cmd --> custom_maps
    vmmap_clear_cmd --> custom_maps
    vmmap_load_cmd --> custom_maps
    vmmap_explore_cmd --> memory_exploration["Memory Exploration"]

    vmmap_cache --> known_maps
    known_maps --> proc_maps
    known_maps --> info_proc
    known_maps --> coredump
    known_maps --> kernel_maps
    known_maps --> custom_maps
    known_maps --> shared_lib
    known_maps --> auxv_maps

    proc_maps --> page_class
    info_proc --> page_class
    coredump --> page_class
    kernel_maps --> page_class
    custom_maps --> page_class
    shared_lib --> page_class
    auxv_maps --> page_class
    memory_exploration --> page_class

    vmmap_cache --> filter[/"Filtering & Formatting"/]
    page_class --> filter
    filter --> display["Colored Display"]
```

Sources: [pwndbg/commands/vmmap.py:152-282](), [pwndbg/gdblib/vmmap.py:30-482](), [pwndbg/aglib/vmmap.py:1-37]()

## The Page Class: Fundamental Data Structure

At the core of the memory mapping system is the `Page` class, which represents a single memory region with attributes like address, size, permissions, offset, and associated file.

### Page Class Structure

```mermaid
classDiagram
    class Page {
        +int vaddr
        +int memsz
        +int flags
        +int offset
        +str objfile
        +start()
        +end()
        +is_stack()
        +is_memory_mapped_file()
        +read()
        +write()
        +execute()
        +rw()
        +wx()
        +rwx()
        +is_guard()
        +permstr()
        +__str__()
        +__repr__()
        +__contains__(addr)
        +__eq__(other)
        +__lt__(other)
        +__hash__()
    }
```

### Key Properties of the Page Class:

- **vaddr**: Starting virtual address of the memory region
- **memsz**: Size of the memory region in bytes
- **flags**: Permission flags (read, write, execute) stored as bits
- **offset**: Offset in the original mapped file
- **objfile**: Path to the mapped file or special identifier like "[stack]", "[heap]", etc.

### Methods for Memory Region Analysis:

- **start/end**: Get the start/end address of the region
- **is_stack/is_memory_mapped_file**: Check if the region is a stack or maps to a file
- **read/write/execute**: Check permission flags
- **permstr**: Get a string representation of permissions (e.g. "r-xp")
- **__contains__**: Check if an address is within this memory region

Sources: [pwndbg/lib/memory.py:52-166]()

## Memory Map Retrieval Methods

Pwndbg employs multiple methods to retrieve memory maps depending on the debugging context. The system uses a fallback approach, trying different methods until it succeeds.

### Map Retrieval Flow

```mermaid
flowchart TD
    start["Retrieve Memory Map"] --> is_alive{"Is Process\nAlive?"}
    
    is_alive -->|Yes| is_core{"Is CoreDump?"}
    is_alive -->|No| return_empty["Return Empty Map"]
    
    is_core -->|Yes| use_coredump["Use coredump_maps()"]
    is_core -->|No| use_proc["Use proc_tid_maps()"]
    
    use_proc --> proc_success{"Maps\nAvailable?"}
    proc_success -->|Yes| return_proc["Return Proc Maps"]
    proc_success -->|No| is_qemu{"Is QEMU?"}
    
    is_qemu -->|Yes| is_kernel{"Is Kernel\nDebugging?"}
    is_qemu -->|No| try_info_shared["Try info_sharedlibrary()"]
    
    is_kernel -->|Yes| kernel_map_method{"Kernel Map\nMethod?"}
    is_kernel -->|No| try_info_shared
    
    kernel_map_method -->|page-tables| use_page_tables["Use kernel_vmmap_via_page_tables()"]
    kernel_map_method -->|monitor| use_monitor["Use kernel_vmmap_via_monitor_info_mem()"]
    kernel_map_method -->|none| return_empty
    
    use_page_tables --> return_kernel["Return Kernel Maps"]
    use_monitor --> return_kernel
    
    try_info_shared --> shared_success{"Maps\nAvailable?"}
    shared_success -->|Yes| return_shared["Return Shared Library Maps"]
    shared_success -->|No| try_info_files["Try info_files()"]
    
    try_info_files --> files_success{"Maps\nAvailable?"}
    files_success -->|Yes| return_files["Return File Maps"]
    files_success -->|No| try_auxv["Try info_auxv()"]
    
    try_auxv --> auxv_success{"Maps\nAvailable?"}
    auxv_success -->|Yes| return_auxv["Return AUXV Maps"]
    auxv_success -->|No| try_custom["Try custom_maps()"]
    
    try_custom --> custom_success{"Maps\nAvailable?"}
    custom_success -->|Yes| return_custom["Return Custom Maps"]
    custom_success -->|No| try_explore["Try Memory Exploration"]
    
    try_explore --> return_explored["Return Explored Maps"]
```

The system tries multiple methods in sequence:

1. **proc_tid_maps()**: Reads `/proc/[tid]/maps` for live processes
2. **coredump_maps()**: Parses GDB's output for core dumps
3. **kernel_vmmap_via_page_tables()**: Reads kernel page tables for QEMU kernel debugging
4. **kernel_vmmap_via_monitor_info_mem()**: Uses QEMU monitor for kernel debugging
5. **info_sharedlibrary()**: Parses shared libraries information
6. **info_files()**: Gets sections from the binary directly
7. **info_auxv()**: Uses auxiliary vector information
8. **Custom maps**: User-defined memory regions
9. **Memory exploration**: Last resort, examines registers to infer memory regions

Sources: [pwndbg/gdblib/vmmap.py:46-483](), [pwndbg/aglib/kernel/vmmap.py:114-315](), [pwndbg/auxv.py:61-224]()

## Special Case: Core Dump Analysis

Pwndbg has specialized handling for core dumps, which lack the `/proc/[pid]/maps` information available in live processes.

For core dumps, the system:
1. Parses the output of `info proc mappings`
2. Supplements it with `maintenance info sections` to get permissions
3. Detects special regions like [stack] based on AUXV data
4. Combines this information to create a comprehensive memory map

Core dump memory maps may be less complete than live process maps, particularly for [vvar] pages which are often missing from core dumps.

Sources: [pwndbg/gdblib/vmmap.py:63-149](), [tests/gdb-tests/tests/test_command_vmmap.py:49-168]()

## Special Case: QEMU Kernel Debugging

For QEMU kernel debugging, pwndbg offers two methods to obtain memory mappings:

1. **Page Table Parsing (Recommended)**: Uses `gdb-pt-dump` to parse the kernel's page tables by reading the QEMU process memory
2. **Monitor Command**: Uses QEMU's `monitor info mem` command

The page table parsing method provides more accurate and detailed permission information but requires the QEMU process to be on the same machine and accessible.

Configuration is controlled via the `kernel-vmmap` parameter:
- `page-tables`: Parse kernel page tables (default, more accurate)
- `monitor`: Use QEMU monitor command (faster but less detailed)
- `none`: Disable vmmap for kernel debugging (useful if very slow)

Sources: [pwndbg/aglib/kernel/vmmap.py:114-315]()

## The vmmap Command Interface

The `vmmap` command is the primary interface for users to view memory mappings in pwndbg.

### Basic Usage

```
vmmap [ADDRESS|MODULENAME] [DISPLAY OPTIONS]
```

### Display Options

| Option | Description |
|--------|-------------|
| `-w`, `--writable` | Display only writable pages |
| `-x`, `--executable` | Display only executable pages |
| `-A N`, `--lines-after N` | Show N pages after a match |
| `-B N`, `--lines-before N` | Show N pages before a match |
| `-C N`, `--context N` | Show N pages around a match |
| `--gaps` | Display information about unmapped gaps between regions |

### Example Output

```
LEGEND: STACK | HEAP | CODE | DATA | RWX | RODATA
          0x400000           0x401000 r-xp     1000 0      /path/to/binary
      0x7ffff7ff9000     0x7ffff7ffd000 r--p     4000 0      [vvar]
      0x7ffff7ffd000     0x7ffff7fff000 r-xp     2000 0      [vdso]
      0x7ffffffde000     0x7ffffffff000 rwxp    21000 0      [stack]
  0xffffffffff600000 0xffffffffff601000 r-xp     1000 0      [vsyscall]
```

The output includes:
- Color-coded regions based on their type (stack, heap, code, etc.)
- Starting and ending addresses
- Permissions (r: read, w: write, x: execute, p: private)
- Size in hexadecimal
- File offset
- Mapped file or region name

Sources: [pwndbg/commands/vmmap.py:153-288]()

## Additional vmmap Commands

Pwndbg provides several related commands for managing memory mappings:

### vmmap-add

```
vmmap-add START SIZE [FLAGS] [OFFSET]
```

Manually adds a memory region to the map. Useful for bare metal debugging or when automatic detection fails.

### vmmap-clear

```
vmmap-clear
```

Clears all custom-added memory regions.

### vmmap-load

```
vmmap-load [FILENAME]
```

Loads memory regions from an ELF file. If no filename is provided, uses the current executable.

### vmmap-explore

```
vmmap-explore ADDRESS
```

Attempts to explore and detect the memory region containing the specified address.

Sources: [pwndbg/commands/vmmap.py:290-421]()

## Memory Mapping Display

The memory mapping display uses a color-coded legend to help distinguish different types of memory regions:

- **STACK**: Stack regions, typically named [stack]
- **HEAP**: Heap regions, typically named [heap]
- **CODE**: Executable code regions with execute permissions
- **DATA**: Data regions with read/write permissions
- **RWX**: Regions with all three permissions (read, write, execute)
- **RODATA**: Read-only data regions

When using the `--gaps` option, the display also shows:
- **MAPPED**: Normal mapped regions (green)
- **GUARD**: Unmapped guard pages (cyan)
- **GAP**: Larger gaps between memory regions (red)

Sources: [pwndbg/commands/vmmap.py:113-151](), [pwndbg/commands/vmmap.py:264-286]()

## Limitations and Edge Cases

The memory mapping system has a few known limitations:

1. **QEMU User < 8.1**: QEMU's gdbstub doesn't provide memory maps information, so pwndbg creates a basic [0, 0xffff...] vmmap which may lack proper colors or prevent memory searching.

2. **QEMU Kernel**: Requires either:
   - gdb-pt-dump (which reads page tables by accessing QEMU's process memory)
   - `monitor info mem` command (slower and lacks full permission information)

3. **Core dumps**: GDB lacks complete vmmap information, but pwndbg reconstructs it using `info proc mappings` and `maintenance info sections`.

4. **Memory Exploration**: As a last resort, pwndbg may explore addresses in CPU registers to determine memory bounds, but this method is slow.

5. **Remote Debugging**: When debugging remotely, pwndbg may have limited access to memory map information.

For cases where automatic detection fails, manual mapping using `vmmap-add`, `vmmap-clear`, and `vmmap-load` commands is available.

Sources: [pwndbg/commands/vmmap.py:154-169]()

## Integration with Other Pwndbg Features

The memory mapping system integrates with other pwndbg features:

1. **Search commands**: Memory maps determine which regions are searched
2. **Heap analysis**: Used to identify heap regions
3. **ASLR detection**: Helps identify when ASLR is enabled
4. **Symbol resolution**: Assists in locating symbols in memory

Memory maps are also used extensively in the memory color coding system, making it easier to identify different types of memory regions across pwndbg's output.

Sources: [pwndbg/commands/aslr.py:19-101](), [pwndbg/aglib/elf.py:379-481]()

---

# Page: Heap Analysis

# Heap Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwndbg/glibc.py](pwndbg/glibc.py)
- [tests/gdb-tests/tests/heap/test_heap.py](tests/gdb-tests/tests/heap/test_heap.py)
- [tests/gdb-tests/tests/test_glibc.py](tests/gdb-tests/tests/test_glibc.py)

</details>



## Purpose and Scope

The Heap Analysis subsystem in pwndbg provides tools for analyzing and debugging heap-related structures in target programs. This system focuses on inspecting malloc chunks, visualizing heap bin structures (tcache, fastbins, etc.), and understanding the state of the heap allocator. The subsystem primarily supports glibc's ptmalloc implementation, with additional support for alternative allocators like jemalloc.

For memory mapping analysis, see [Memory Mapping](#5.1). For searching patterns in heap memory, see [Search and Pattern Matching](#5.3).

Sources: [pwndbg/glibc.py:1-206]()

## Heap Commands Overview

Pwndbg provides several commands for heap analysis:

| Command | Description |
|---------|-------------|
| `heap` | Displays a summary of the heap state |
| `malloc-chunk` | Inspects a specific malloc chunk |
| `bins` | Displays the contents of various bin structures |
| `arena` | Displays information about malloc arenas |
| `mp` | Displays the malloc parameters structure |
| `jemalloc-*` | Commands for analyzing jemalloc structures |

### Malloc Chunk Inspection

The `malloc-chunk` command inspects the metadata of a malloc chunk at a given address. This is useful for understanding the structure of the heap and identifying issues like heap overflows or use-after-free vulnerabilities.

Syntax:
```
malloc-chunk [address] [-d]
```

The `-d` flag dumps the content of the chunk.

Example output for different types of chunks:

```
pwndbg> malloc-chunk allocated_chunk
Allocated chunk | PREV_INUSE
Addr: 0x55555555a000
Size: 0x410 (with flag bits: 0x411)

pwndbg> malloc-chunk tcache_chunk
Free chunk (tcachebins) | PREV_INUSE
Addr: 0x55555555a290
Size: 0x30 (with flag bits: 0x31)
fd: 0x55555555a2c0

pwndbg> malloc-chunk fast_chunk
Free chunk (fastbins) | PREV_INUSE
Addr: 0x55555555a2f0
Size: 0x40 (with flag bits: 0x41)
fd: 0x0
```

Sources: [tests/gdb-tests/tests/heap/test_heap.py:138-189](), [tests/gdb-tests/tests/heap/test_heap.py:243-276]()

## Heap Structure

### Malloc Chunk Structure

In glibc's malloc implementation, each allocated memory block is preceded by a chunk header that contains metadata about the chunk:

| Offset | Field | Description |
|--------|-------|-------------|
| 0 | prev_size | Size of the previous chunk (if the previous chunk is free) |
| 8 | size | Size of the chunk and flags in the lower bits |
| 16 | fd | Forward pointer (free chunks only) |
| 24 | bk | Backward pointer (free chunks only) |
| 32+ | user data | The actual memory block returned to the user |

The flags in the size field include:
- PREV_INUSE (0x1): The previous chunk is in use
- IS_MMAPPED (0x2): The chunk was allocated with mmap
- NON_MAIN_ARENA (0x4): The chunk was allocated in a non-main arena

### Malloc Chunk Structure Diagram

```mermaid
graph TD
    subgraph "malloc_chunk"
        PrevSize["prev_size (8 bytes)"]
        Size["size (8 bytes)"]
        FD["fd (8 bytes, free only)"]
        BK["bk (8 bytes, free only)"]
        UserData["user data (size - 16 bytes)"]
        
        PrevSize --> Size
        Size --> FD
        FD --> BK
        BK --> UserData
    end
    
    subgraph "Size Field Flags"
        Flag1["PREV_INUSE (0x1)"]
        Flag2["IS_MMAPPED (0x2)"]
        Flag3["NON_MAIN_ARENA (0x4)"]
    end
```

Sources: [tests/gdb-tests/tests/heap/test_heap.py:20-135]()

### Bin Structures

Glibc's malloc uses several bin structures to manage free chunks:

- **tcache**: Thread-local cache of small chunks, introduced in glibc 2.26
- **fastbins**: Small chunks of the same size, managed as a single-linked list (fd only)
- **unsorted bin**: A holding place for recently freed chunks, managed as a double-linked list (fd and bk)
- **small bins**: Free chunks smaller than 512 bytes, organized by size, managed as a double-linked list
- **large bins**: Free chunks larger than 512 bytes, organized by size ranges, managed as a double-linked list with additional size links (fd_nextsize and bk_nextsize)

### Bin Structures Diagram

```mermaid
graph TD
    subgraph "Bin Organization"
        TCache["tcache_perthread_struct"]
        FastBins["fastbinsY[10]"]
        UnsortedBin["bins[0], bins[1]"]
        SmallBins["bins[2] to bins[125]"]
        LargeBins["bins[126] to bins[251]"]
        
        TCache --> TCacheEntries["tcache_entry (single-linked list)"]
        FastBins --> FastChunks["malloc_chunk (single-linked list, fd only)"]
        UnsortedBin --> UnsortedChunks["malloc_chunk (double-linked list, fd, bk)"]
        SmallBins --> SmallChunks["malloc_chunk (double-linked list, fd, bk)"]
        LargeBins --> LargeChunks["malloc_chunk (double-linked list with size links)"]
    end
    
    subgraph "malloc_state (arena)"
        ArenaFastBins["fastbinsY[10]"]
        ArenaBins["bins[254]"]
        
        ArenaFastBins --> FastBins
        ArenaBins --> UnsortedBin
        ArenaBins --> SmallBins
        ArenaBins --> LargeBins
    end
```

Sources: [tests/gdb-tests/tests/heap/test_heap.py:20-135]()

## Heap Analysis Subsystem Architecture

The heap analysis subsystem in pwndbg interacts with various heap structures to provide debugging capabilities:

```mermaid
graph TD
    subgraph "Heap Analysis Commands"
        HeapCmd["heap"]
        MallocChunkCmd["malloc-chunk"]
        BinsCmd["bins"]
        ArenaCmd["arena"]
        MPCmd["mp"]
        JemallocCmd["jemalloc-*"]
    end
    
    subgraph "Heap Structures"
        MainArena["main_arena (malloc_state)"]
        ThreadCache["thread_cache (tcache_perthread_struct)"]
        MP["mp_ (malloc_par)"]
        MallocChunk["malloc_chunk"]
        Bins["bin structures"]
        NonMainArenas["non-main arenas"]
        JemallocStructs["jemalloc structures"]
    end
    
    HeapCmd --> MainArena
    HeapCmd --> ThreadCache
    HeapCmd --> MP
    HeapCmd --> Bins
    
    MallocChunkCmd --> MallocChunk
    
    BinsCmd --> Bins
    
    ArenaCmd --> MainArena
    ArenaCmd --> NonMainArenas
    
    MPCmd --> MP
    
    JemallocCmd --> JemallocStructs
    
    subgraph "Memory Access"
        MainArena --> Memory["Memory Access Layer"]
        ThreadCache --> Memory
        MP --> Memory
        MallocChunk --> Memory
        Bins --> Memory
        NonMainArenas --> Memory
        JemallocStructs --> Memory
    end
    
    Memory --> Debugger["GDB/LLDB"]
```

Sources: [tests/gdb-tests/tests/heap/test_heap.py:315-507]()

## Heuristics for Finding Heap Structures

When debug symbols are not available, pwndbg uses heuristics to find heap-related structures:

```mermaid
graph TD
    subgraph "Heap Structure Resolution"
        DebugSymbols["Debug Symbols"]
        NoDebugSymbols["No Debug Symbols"]
        
        DebugSymbols --> DirectLookup["pwndbg.aglib.symbol.lookup_symbol_addr()"]
        NoDebugSymbols --> Heuristics["Heuristics"]
        
        DirectLookup --> MainArena["main_arena"]
        DirectLookup --> ThreadCache["thread_cache"]
        DirectLookup --> MP["mp_"]
        DirectLookup --> GlobalMaxFast["global_max_fast"]
        DirectLookup --> ThreadArena["thread_arena"]
        
        Heuristics --> DataSection["pwndbg.glibc.dump_elf_data_section()"]
        Heuristics --> FirstChunk["First Chunk Analysis"]
        Heuristics --> BruteForce["Brute Force Search"]
        
        DataSection --> MainArena
        DataSection --> MP
        FirstChunk --> ThreadCache
        BruteForce --> ThreadCache
        BruteForce --> ThreadArena
    end
```

The heuristics include:
- Analyzing the `.data` section of the libc ELF file
- Using the first chunk to find the thread cache
- Brute-force searching memory for known patterns

The `set resolve-heap-via-heuristic force` command forces pwndbg to use heuristics even when debug symbols are available.

Sources: [tests/gdb-tests/tests/heap/test_heap.py:315-507]()

## Glibc Version Handling

Different versions of glibc have different heap structures and behaviors. Pwndbg provides the `set glibc` command to specify the glibc version used by the target program:

```
pwndbg> set glibc 2.31
```

Pwndbg will attempt to automatically detect the glibc version, but this can be overridden with the `set glibc` command. The version affects how pwndbg interprets heap structures.

One notable change in glibc 2.32 is the introduction of "safe-linking", which obfuscates pointers in free chunk lists. Pwndbg handles this feature correctly when the appropriate glibc version is set.

Sources: [pwndbg/glibc.py:35-205](), [tests/gdb-tests/tests/test_glibc.py:60-74]()

## Alternative Allocators Support

In addition to glibc's malloc, pwndbg provides support for jemalloc, an alternative memory allocator:

- `jemalloc-find-extent` - Finds the extent (memory region) containing a given pointer
- `jemalloc-extent-info` - Displays information about a jemalloc extent
- `jemalloc-heap` - Displays a summary of the jemalloc heap state

Note that jemalloc support is primarily tested with jemalloc 5.3.0 and might not work correctly with other versions.

Example output:
```
pwndbg> jemalloc-find-extent ptr
Jemalloc find extent
This command was tested only for jemalloc 5.3.0 and does not support lower versions

Pointer Address: 0x7ffff7dc8000
Extent Address: 0x7ffff7dc8000

Allocated Address: 0x7ffff7dc8000
Extent Address: 0x7ffff7dc8000
Size: 0x1000
Small class: True
```

Sources: [tests/gdb-tests/tests/heap/test_heap.py:510-596]()

---

# Page: Search and Pattern Matching

# Search and Pattern Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwndbg/chain.py](pwndbg/chain.py)
- [pwndbg/commands/search.py](pwndbg/commands/search.py)
- [pwndbg/enhance.py](pwndbg/enhance.py)
- [pwndbg/search.py](pwndbg/search.py)

</details>



This page documents pwndbg's memory search capabilities, which allow you to scan the target's memory space for specific byte patterns, strings, integers, pointers, and even assembly instructions. The search functionality is a powerful tool for exploring memory contents, finding specific values, or locating code sequences during debugging sessions.

For information about viewing memory contents after finding them, see [Memory Display: Hexdump and Telescope](#5.4).

## Command Overview

The primary interface for searching memory is the `search` command, which provides extensive options for specifying what to search for and where to look:

```
search [-t TYPE] [--arch ARCH] [--hex] [-e] [-w] [-s STEP] [-l LIMIT] [-a ALIGNED] [--save/--no-save] [--next] [--trunc-out] VALUE [MAPPING_NAME]
```

This command lets you search for various data types in memory with flexible filtering options, highlighting matches with readable enhancements.

Sources: [pwndbg/commands/search.py:180-357]()

## Search Types

The `search` command supports multiple data types through the `-t` or `--type` option:

| Type | Description | Shortcut Flag | Size |
|------|-------------|--------------|------|
| `byte` | 1-byte integer | `-1` | 1 byte |
| `short`/`word` | 2-byte integer | `-2` | 2 bytes |
| `dword` | 4-byte integer | `-4` | 4 bytes |
| `qword` | 8-byte integer | `-8` | 8 bytes |
| `pointer` | Platform pointer size | `-p` | 4/8 bytes |
| `string` | Null-terminated string | - | Variable |
| `bytes` | Raw byte sequence | - | Variable |
| `asm` | Assembly instruction | `--asm` | Variable |

The system detects the appropriate type and automatically adapts the value format for searching:
- For integer types, values are packed according to the current architecture's endianness
- Strings are converted to UTF-8 and null-terminated
- Assembly instructions are assembled using pwnlib's assembler

Sources: [pwndbg/commands/search.py:63-132](), [pwndbg/commands/search.py:234-259]()

## Search Flow

The following diagram illustrates how the search command processes options and executes a search:

```mermaid
flowchart TD
    subgraph "Command Interface"
        UserInput["User Input"] --> Parser["Argument Parser"]
        Parser --> SearchCmd["search Command"]
    end

    subgraph "Search Processing"
        SearchCmd --> TypeDetection["Type Detection"]
        TypeDetection --> ValuePrep["Value Preparation"]
        ValuePrep --> MappingsFilter["Memory Mappings Filter"]
        MappingsFilter --> SearchExec["Search Execution"]
    end

    subgraph "Result Handling"
        SearchExec --> ResultCollection["Result Collection"]
        ResultCollection --> ResultEnhance["Result Enhancement"]
        ResultEnhance --> Display["Display Results"]
        ResultCollection --> OptionalSave["Optional Result Saving"]
    end

    %% Next search handling
    OptionalSave --> SavedResults["Saved Results Set"]
    SavedResults --> NextSearch["--next Search"]
    NextSearch --> ResultEnhance
```

Sources: [pwndbg/commands/search.py:182-197](), [pwndbg/commands/search.py:334-356]()

## Search Options and Filters

The search command provides various options to refine your search:

### Memory Region Filtering

- `--executable` / `-e`: Search only executable memory regions
- `--writable` / `-w`: Search only writable memory regions
- `mapping_name`: Optional argument to search only in regions matching the specified name (e.g., "libc")

### Results Control

- `--limit` / `-l`: Maximum number of results to return (stops search early)
- `--trunc-out`: Save all results but display only the first 20
- `--step` / `-s`: Step search forward by specified amount after each match
- `--aligned` / `-a`: Only return results aligned to the specified boundary

### Format Options

- `--hex` / `-x`: Interpret the input value as hex-encoded bytes
- `--arch`: Specify architecture for assembly instruction search (used with `--asm`)
- `--asmbp`: Set breakpoints at locations of found assembly instructions

Sources: [pwndbg/commands/search.py:132-177](), [pwndbg/commands/search.py:345-352]()

## Search Implementation

The core search functionality is implemented in the `search.py` module, which uses the debugger's native memory search capabilities:

```mermaid
flowchart TD
    subgraph "Search Implementation"
        SearchFunction["search() Function"] --> MappingResolution["Resolve Memory Mappings"]
        MappingResolution --> FilterMappings["Filter Mappings by Criteria"]
        FilterMappings --> SearchLoop["Search Each Mapping"]
        SearchLoop --> FindInMemory["inferior.find_in_memory()"]
        FindInMemory --> YieldResults["Yield Results"]
    end

    subgraph "Criteria Filters"
        MappingCriteria["Mapping Name"] --> FilterMappings
        ExeWriteFilters["Executable/Writable"] --> FilterMappings
        AddressRange["Address Range"] --> FilterMappings
    end

    subgraph "Result Controls"
        Alignment["Alignment"] --> FindInMemory
        StepSize["Step Size"] --> FindInMemory
        ResultLimit["Result Limit"] --> FindInMemory
    end
```

The search function:
1. Resolves target memory mappings
2. Filters mappings according to criteria (executable, writable, address ranges)
3. Uses the debugger's inferior object to search each mapping for the pattern
4. Yields matching addresses directly to the caller

Sources: [pwndbg/search.py:13-84]()

## Result Enhancement

Search results are enhanced to display meaningful information about what was found at each address:

### Enhancement Process

```mermaid
flowchart TD
    subgraph "Result Enhancement"
        Address["Memory Address"] --> PrintHit["print_search_hit()"]
        PrintHit --> FindVMMap["Find Memory Region"]
        FindVMMap --> FormatRegion["Format Region Name"]
        FormatRegion --> EnhanceValue["enhance() Value"]
        EnhanceValue --> PrintResult["Print Enhanced Result"]
    end

    subgraph "Enhancement Logic"
        EnhanceValue --> CodeDetection["Code Detection"]
        EnhanceValue --> StringDetection["String Detection"]
        EnhanceValue --> PointerDetection["Pointer Detection"]
        EnhanceValue --> IntegerFormat["Integer Formatting"]
    end
```

The enhancement system tries to intelligently determine what kind of data is at each matching address:
- Executable regions might display disassembly
- Printable byte sequences are shown as strings
- Possible pointers are formatted with their target address
- Other values are displayed as integers with appropriate formatting

Sources: [pwndbg/commands/search.py:29-49](), [pwndbg/enhance.py:59-187]()

## Saving and Reusing Search Results

The search command includes a powerful capability to save results and continue searching within those results:

### Result Saving Flow

```mermaid
flowchart TD
    subgraph "Initial Search"
        Search1["search --save PATTERN"] --> Save["Save Addresses to Set"]
    end

    subgraph "Continuing Search"
        Search2["search --next NEW_PATTERN"] --> LoadSaved["Load Saved Addresses"]
        LoadSaved --> FilterSaved["Check Each Address"]
        FilterSaved --> NewResults["New Filtered Results"]
        NewResults --> Save
    end
```

Key options:
- `--save`: Save search results for further searches (can be default with `auto-save-search` config)
- `--no-save`: Explicitly don't save results
- `--next`: Search only within previously saved results

This functionality is useful for narrowing down complex searches by applying multiple filters in sequence.

Sources: [pwndbg/commands/search.py:52-54](), [pwndbg/commands/search.py:198-204](), [pwndbg/commands/search.py:308-326]()

## Search Examples

Here are some common usage examples of the search command:

| Example | Description |
|---------|-------------|
| `search -t string "/bin/sh"` | Find the string "/bin/sh" in memory |
| `search -4 0x41414141` | Find the 4-byte integer 0x41414141 |
| `search -p 0x7fff` | Find pointers starting with 0x7fff |
| `search --asm "syscall"` | Find syscall instructions |
| `search -e -w 0x41` | Find byte 0x41 in executable and writable memory |
| `search -x "41424344"` | Find the hex-encoded bytes ABCD |
| `search -t string --next "pass"` | Find "pass" in previous search results |
| `search -s 0x1000 -8 0` | Find qword 0, stepping by 0x1000 after each hit |

These examples demonstrate the versatility of the search command for different debugging scenarios.

## Performance Considerations

When searching large memory regions, consider these performance tips:

1. **Use specific memory region names** when possible to limit search scope
2. **Apply executable/writable filters** to reduce the search space
3. **Use `--limit`** when you only need a few results (faster than `--trunc-out`)
4. **Set appropriate alignment** to skip checking every byte offset
5. **Use `--step`** to advance by larger increments after each match

These techniques can significantly speed up searches in large processes.

## Integration with Other pwndbg Features

The search functionality integrates with several other pwndbg systems:

1. **Context display**: Search results use the same enhancement system as the context display
2. **Pointer chain following**: Results can show what memory locations point to
3. **Disassembly**: Assembly search results can be directly viewed or set as breakpoints
4. **Memory mapping**: Search leverages the memory mapping system to efficiently scan relevant regions

These integrations make the search command a powerful tool for exploratory debugging.

Sources: [pwndbg/commands/search.py:346-352]()

---

# Page: Memory Display: Hexdump and Telescope

# Memory Display: Hexdump and Telescope

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwndbg/color/hexdump.py](pwndbg/color/hexdump.py)
- [pwndbg/commands/hexdump.py](pwndbg/commands/hexdump.py)
- [pwndbg/commands/telescope.py](pwndbg/commands/telescope.py)
- [pwndbg/hexdump.py](pwndbg/hexdump.py)
- [tests/gdb-tests/tests/test_command_telescope.py](tests/gdb-tests/tests/test_command_telescope.py)
- [tests/gdb-tests/tests/test_hexdump.py](tests/gdb-tests/tests/test_hexdump.py)

</details>



## Purpose and Scope

This page documents two essential memory display commands in pwndbg - `hexdump` and `telescope`. These commands provide different but complementary ways to visualize memory contents during debugging sessions. While `hexdump` offers a traditional byte-level view of memory regions, `telescope` specializes in following and displaying pointer chains. For memory searching capabilities, see [Search and Pattern Matching](#5.3), and for heap-specific analysis, see [Heap Analysis](#5.2).

## Command Overview

```mermaid
graph TD
    subgraph "Memory Display Commands"
        direction LR
        hexdump["hexdump"] --> HexView["Byte-level\nMemory View"]
        telescope["telescope"] --> PointerChains["Pointer Chain\nVisualization"]
        stack["stack"] --> StackView["Stack Frame\nVisualization"]
    end

    subgraph "Memory Access Layer"
        HexView --> MemRead["Memory Read Operations"]
        PointerChains --> MemRead
        StackView --> MemRead
    end

    subgraph "Display Processing"
        MemRead --> Formatting["Value Formatting\nand Coloring"]
        Formatting --> Output["Terminal Output"]
    end
```

Sources: [pwndbg/commands/hexdump.py:72-145](), [pwndbg/commands/telescope.py:106-279]()

## Hexdump Command

The `hexdump` command displays memory contents in a traditional hex editor format, showing both hexadecimal values and their ASCII representation side by side.

### Basic Usage

```
hexdump [address] [count]
```

- `address`: Memory address to start the dump (defaults to `$sp` if omitted)
- `count`: Number of bytes to display (defaults to configured value in `hexdump_bytes`)

### Features

- Configurable line width and byte grouping
- Colorized output for different byte types (printable, zero, special)
- Skips repeated lines to avoid overwhelming output
- Can handle large memory regions with safety limits
- Supports big/little endian representation within byte groups

```mermaid
graph TD
    subgraph "Hexdump Command Flow"
        Input["Input: Address & Count"] --> Validation["Parameter Validation"]
        Validation --> MemRead["Read Memory Chunk"]
        MemRead --> FormatLines["Format Memory Lines"]
        FormatLines --> ColorizeBytes["Colorize Different Byte Types"]
        ColorizeBytes --> HandleRepeats["Handle Repeating Lines"]
        HandleRepeats --> DisplayOutput["Display Formatted Output"]
    end

    subgraph "Byte Categorization"
        ByteType["Memory Byte"] --> IsZero{"Is 0x00?"}
        IsZero -->|"Yes"| ZeroColor["Zero Coloring"]
        IsZero -->|"No"| IsPrintable{"Is Printable?"}
        IsPrintable -->|"Yes"| PrintableColor["Printable Coloring"]
        IsPrintable -->|"No"| IsSpecial{"Is Special? (0xFF, 0x7F, 0x80)"}
        IsSpecial -->|"Yes"| SpecialColor["Special Coloring"]
        IsSpecial -->|"No"| NormalColor["Normal Coloring"]
    end
```

Sources: [pwndbg/commands/hexdump.py:72-145](), [pwndbg/hexdump.py:72-156]()

### Example Output

The hexdump command presents memory in lines with:
1. An offset indicator showing the relative position from the start
2. The absolute memory address
3. Hexadecimal byte values (grouped according to settings)
4. ASCII representation of those bytes

```
+0000 0x7fffffffdc00  65 66 67 68 69 6a 6b 6c  6d 6e 6f 70 71 72 73 74  │efghijkl│mnopqrst│
+0010 0x7fffffffdc10  75 76 77 78 79 7a 30 31  32 33 34 35 36 37 38 39  │uvwxyz01│23456789│
... ↓            skipped 2 identical lines (32 bytes)
+0040 0x7fffffffdc40  65 66 67 68 69 6a 6b 6c  6d 6e 6f 70 71 72 73 74  │efghijkl│mnopqrst│
```

Sources: [pwndbg/hexdump.py:95-154]()

## Telescope Command

The `telescope` command recursively dereferences pointers starting at a specified address, providing a chain view of memory references.

### Basic Usage

```
telescope [address] [count]
```

- `address`: Starting address (defaults to `$sp` if omitted)
- `count`: Number of pointer-sized values to display (defaults to configured `telescope_lines`)

### Command Options

| Option | Description |
|--------|-------------|
| `-r`, `--reverse` | Show previous addresses instead of next ones |
| `-f`, `--frame` | Show the stack frame (from `$rsp` to `$rbp`) |
| `-i`, `--inverse` | Show reverse stack growth direction |

Sources: [pwndbg/commands/telescope.py:64-101]()

### Features

- Displays pointer chains with formatted values based on destination type
- Shows register values when they point to displayed addresses
- Can display the current stack frame with proper stack unwinding
- Compacts repeating values to avoid cluttered output
- Shows offsets from frame pointer for stack frame elements
- Custom formatting for various data types in memory

```mermaid
graph TD
    subgraph "Telescope Command Processing"
        Input["Input: Address & Count"] --> Validate["Validate Parameters"]
        Validate --> ModeSelect["Select Display Mode"]
        ModeSelect --> ReadPointers["Read Pointer Values"]
        ReadPointers --> BuildChains["Build Pointer Chains"]
        BuildChains --> FormatDisplay["Format for Display"]
        FormatDisplay --> Output["Display Output"]
    end
    
    subgraph "Display Modes"
        ModeSelect -->|"Normal"| Forward["Forward Pointer Chain"]
        ModeSelect -->|"Reverse"| Backward["Backward Pointer Chain"]
        ModeSelect -->|"Frame"| StackFrame["Stack Frame View"]
    end
    
    subgraph "Register Annotation"
        ReadPointers --> FindRegMatches["Find Matching Register Values"]
        FindRegMatches --> AnnotateLines["Annotate Output Lines"]
    end
```

Sources: [pwndbg/commands/telescope.py:106-279]()

### Related Commands

In addition to the main `telescope` command, pwndbg provides convenience variations:

- `stack [count] [offset]`: Shows contents on the stack starting at `$sp + offset`
- `stackf [count] [offset]`: Shows the stack frame similar to `telescope --frame`

These commands are wrappers around the main telescope functionality, providing quick access to common use cases.

Sources: [pwndbg/commands/telescope.py:291-350]()

### Example Output

```
00:0000│ rsp 0x7fffffffdc00 ◂— 0x400620 ◂— push rbp
01:0008│     0x7fffffffdc08 —▸ 0x7ffff7a32425 (__libc_start_main+245) ◂— mov edi, eax
02:0010│     0x7fffffffdc10 —▸ 0x7fffffffdd08 —▸ 0x7fffffffe1cd ◂— '/path/to/binary'
03:0018│     0x7fffffffdc18 ◂— 0x100000000
... ↓            skipped 3 identical lines
07:0038│     0x7fffffffdc38 ◂— 0x0
```

The output shows:
- Indices and offsets from the starting address
- Register names if a register points to that address
- Memory addresses with dereferenced values
- Formatted values based on the data they contain
- Special handling for strings, code addresses, and other recognizable patterns

Sources: [pwndbg/commands/telescope.py:197-273]()

## Configuration Options

Both commands have extensive configuration options to customize their behavior.

### Hexdump Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `hexdump-width` | Number of bytes per line | 16 |
| `hexdump-bytes` | Default number of bytes to display | 64 |
| `hexdump-group-width` | Number of bytes grouped together | -1 (pointer size) |
| `hexdump-group-use-big-endian` | Use big-endian within each group | False |
| `hexdump-limit-mb` | Maximum memory size in MB to read | 10 |
| `hexdump-colorize-ascii` | Colorize ASCII section | True |
| `hexdump-ascii-block-separator` | Block separator character | │ |
| `hexdump-byte-separator` | Separator between bytes | space |

Sources: [pwndbg/commands/hexdump.py:15-40](), [pwndbg/hexdump.py:28-38]()

### Telescope Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `telescope-lines` | Default number of lines to display | 8 |
| `telescope-skip-repeating-val` | Skip repeating values | True |
| `telescope-skip-repeating-val-min` | Minimum repeated values before skipping | 3 |
| `telescope-framepointer-offset` | Print offset to frame pointer | True |
| `telescope-frame-print-retaddr` | Print return address in frame | True |
| `telescope-dont-skip-registers` | Don't skip if registers point to line | True |
| `telescope-offset-separator` | Offset separator character | │ |
| `telescope-offset-delimiter` | Offset delimiter character | : |
| `telescope-repeating-marker` | Marker for repeating values | ... ↓ |

Sources: [pwndbg/commands/telescope.py:28-61]()

## Integration with Other pwndbg Components

The memory display commands integrate with other pwndbg components to provide enhanced functionality:

```mermaid
graph TD
    subgraph "Memory Display Commands"
        Hexdump["hexdump"]
        Telescope["telescope"]
        Stack["stack"]
    end

    subgraph "Core Components"
        Memory["Memory Access API"]
        Chain["Chain Formatting"]
        Color["Color Themes"]
        Config["Configuration System"]
    end

    subgraph "Architecture Support"
        Arch["Architecture Information"]
        TypeInfo["Type Information"]
    end

    Hexdump --> Memory
    Telescope --> Memory
    Stack --> Telescope
    
    Hexdump --> Color
    Telescope --> Chain
    Chain --> Color
    
    Memory --> Arch
    Chain --> TypeInfo
    Hexdump --> Config
    Telescope --> Config
```

Sources: [pwndbg/commands/hexdump.py:5-13](), [pwndbg/commands/telescope.py:16-26]()

## Usage Guidelines

### When to Use Hexdump
- When you need to see the raw byte contents of a memory region
- When examining data structures as raw bytes
- When looking for patterns or specific byte sequences
- When you want to see non-pointer data (strings, integers, etc.)

### When to Use Telescope
- When examining the stack and pointer chains
- When following linked data structures
- When you want to see what registers point to in memory
- When inspecting the current stack frame

By using these commands effectively, you can quickly navigate and understand memory layouts during debugging sessions with pwndbg.

---

# Page: Disassembly and Code Analysis

# Disassembly and Code Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwndbg/aglib/disasm/__init__.py](pwndbg/aglib/disasm/__init__.py)
- [pwndbg/aglib/disasm/disassembly.py](pwndbg/aglib/disasm/disassembly.py)
- [pwndbg/aglib/disasm/instruction.py](pwndbg/aglib/disasm/instruction.py)
- [pwndbg/aglib/disasm/loongarch64.py](pwndbg/aglib/disasm/loongarch64.py)
- [pwndbg/arguments.py](pwndbg/arguments.py)
- [pwndbg/commands/dumpargs.py](pwndbg/commands/dumpargs.py)
- [pwndbg/commands/nearpc.py](pwndbg/commands/nearpc.py)
- [pwndbg/commands/windbg.py](pwndbg/commands/windbg.py)
- [pwndbg/emu/emulator.py](pwndbg/emu/emulator.py)
- [pwndbg/lib/arch.py](pwndbg/lib/arch.py)
- [pwndbg/lib/regs.py](pwndbg/lib/regs.py)

</details>



This page documents the disassembly and code analysis features in pwndbg, which provide powerful capabilities for understanding program execution during debugging. These features allow users to examine instructions, predict execution flow, analyze conditional branches, and understand operand values in real-time.

For information about memory analysis features like hexdump and vmmap, see [Memory Analysis](#5). For specific details about memory display commands, see [Memory Display: Hexdump and Telescope](#5.4). For emulation implementation details, see [Emulation](#6.2).

## Key Components and Architecture

The disassembly and code analysis system in pwndbg consists of several interconnected components:

```mermaid
graph TD
    subgraph "User Interface"
        cmd["Commands (nearpc, emulate)"]
        wincmd["WinDbg Commands (u, dds)"]
    end
    
    subgraph "Disassembly Engine"
        disasm["Disassembly Core"]
        capstone["Capstone Engine"]
        enhance["Instruction Enhancement"]
        arch_dis["Architecture-Specific Assistants"]
    end
    
    subgraph "Emulation Engine"
        emu["Emulator"]
        unicorn["Unicorn Engine"]
        state["CPU State Management"]
        mem["Memory Management"]
    end
    
    subgraph "Integration"
        args["Argument Resolution"]
        sym["Symbol Resolution"]
        mem_analysis["Memory Analysis"]
    end
    
    cmd --> disasm
    wincmd --> disasm
    disasm --> capstone
    capstone --> enhance
    enhance --> arch_dis
    disasm --> emu
    emu --> unicorn
    emu --> state
    emu --> mem
    enhance --> args
    enhance --> sym
    enhance --> mem_analysis
```

Sources: [pwndbg/aglib/disasm/disassembly.py:1-603](), [pwndbg/emu/emulator.py:1-921](), [pwndbg/commands/nearpc.py:1-67](), [pwndbg/commands/windbg.py:1-482]()

## Disassembly Commands

### nearpc / pdisass / u

The primary disassembly command is `nearpc` (with aliases `pdisass` and `u`), which shows instructions around a specified address:

```
Usage: nearpc [-h] [-e] [pc] [lines]

Disassemble near a specified address.

positional arguments:
  pc           Address to disassemble near. If this is the only argument and the 
               value provided is small enough, it is interpreted as lines instead.
  lines        Number of lines to show on either side of the address.

optional arguments:
  -h, --help   Show this help message and exit
  -e, --emulate  Whether to emulate instructions to find the next ones or just
                 linearly disassemble.
```

### emulate

The `emulate` command provides similar functionality but always uses emulation to predict branch targets:

```
Usage: emulate [-h] [pc] [lines]

Like nearpc, but will emulate instructions from the current $PC forward.

positional arguments:
  pc        Address to emulate near.
  lines     Number of lines to show on either side of the address.

optional arguments:
  -h, --help  Show this help message and exit
```

Sources: [pwndbg/commands/nearpc.py:1-67]()

### WinDbg-Compatible Commands

pwndbg also provides WinDbg-compatible disassembly commands:

| Command | Description |
|---------|-------------|
| `u` | Alias for `nearpc` (disassemble) |
| `dds`/`kd`/`dps`/`dqs` | Dump pointers and symbols at an address |
| `bp` | Set a breakpoint |
| `bl` | List breakpoints |
| `bc` | Clear breakpoints |
| `bd` | Disable breakpoints |
| `be` | Enable breakpoints |

Sources: [pwndbg/commands/windbg.py:1-482]()

## Disassembly Process

The disassembly process follows this sequence:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "Command" as Command
    participant "Disassembly" as Disasm
    participant "Capstone" as Capstone
    participant "Enhancer" as Enhancer
    participant "Emulator" as Emulator
    
    User->>Command: nearpc [address]
    Command->>Disasm: near(address)
    Disasm->>Capstone: disasm(address, size)
    Capstone-->>Disasm: raw instructions
    
    loop For each instruction
        Disasm->>Enhancer: enhance(instruction)
        
        alt Emulation enabled
            Disasm->>Emulator: single_step(instruction)
            Emulator-->>Enhancer: register/memory values
        end
        
        Enhancer-->>Disasm: enhanced instruction
    end
    
    Disasm-->>Command: formatted instructions
    Command-->>User: display disassembly
```

Sources: [pwndbg/aglib/disasm/disassembly.py:317-571](), [pwndbg/emu/emulator.py:827-895]()

## Instruction Representation and Enhancement

### PwndbgInstruction Class

The core of the disassembly system is the `PwndbgInstruction` class, which extends Capstone's basic instruction with additional contextual information:

| Field | Description |
|-------|-------------|
| `address` | Memory address of the instruction |
| `size` | Size of the instruction in bytes |
| `mnemonic` | Instruction mnemonic (e.g., "MOV") |
| `op_str` | Operand string (e.g., "RAX, RDX") |
| `next` | Address of the next instruction to execute |
| `target` | Target address for branch/call instructions |
| `target_string` | Symbol name at target if available |
| `condition` | Whether conditional instructions are taken |
| `annotation` | Additional context about operands |
| `operands` | Enhanced operand information |

Sources: [pwndbg/aglib/disasm/instruction.py:151-202](), [pwndbg/aglib/disasm/instruction.py:207-391]()

### Instruction Enhancement Process

```mermaid
graph TD
    instruction["Raw Instruction"] --> pwn_instruction["PwndbgInstruction"]
    pwn_instruction --> assistant["DisassemblyAssistant"]
    
    subgraph "Enhancement Steps"
        resolve_regs["Resolve Register Values"]
        resolve_mem["Resolve Memory References"]
        resolve_target["Resolve Jump Targets"]
        resolve_cond["Determine Branch Conditions"]
        annotate["Add Annotations"]
    end
    
    assistant --> resolve_regs
    resolve_regs --> resolve_mem
    resolve_mem --> resolve_target
    resolve_target --> resolve_cond
    resolve_cond --> annotate
    
    annotate --> enhanced["Enhanced Instruction"]
```

Sources: [pwndbg/aglib/disasm/disassembly.py:234-266](), [pwndbg/aglib/disasm/instruction.py:207-391]()

## Emulation Capabilities

pwndbg uses Unicorn Engine to emulate instructions and predict execution flow.

### Emulator Class

The `Emulator` class initializes with the current processor state and provides methods to:

| Method | Purpose |
|--------|---------|
| `single_step()` | Execute a single instruction |
| `until_jump()` | Emulate until a jump instruction |
| `until_call()` | Emulate until a call instruction |
| `telescope()` | Follow pointer chains in memory |
| `read_memory()` | Read memory within the emulated context |
| `format_telescope()` | Format pointer chains for display |

Sources: [pwndbg/emu/emulator.py:218-921]()

### Architecture Support in Emulation

The emulator supports various architectures through mapping tables:

```mermaid
graph TD
    subgraph "Architecture Mapping"
        map_arch["arch_to_UC\ni386, x86-64, arm,\naarch64, mips, etc."]
    end
    
    subgraph "Register Mapping"
        map_reg["arch_to_reg_const_map\nRegisters to Unicorn constants"]
    end
    
    subgraph "Emulated Instruction"
        inst["Instruction"]
        target["Determine Branch Target"]
        cond["Evaluate Condition"]
        next["Compute Next PC"]
    end
    
    map_arch --> inst
    map_reg --> inst
    inst --> target
    inst --> cond
    target --> next
    cond --> next
```

Sources: [pwndbg/emu/emulator.py:82-127](), [pwndbg/emu/emulator.py:166-185]()

## Architecture-Specific Features

pwndbg customizes disassembly for different architectures through architecture-specific assistants:

| Architecture | Special Features |
|--------------|------------------|
| x86/x86-64 | FLAGS register interpretation, REP prefixes |
| ARM/AArch64 | Conditional execution, Thumb mode switching |
| MIPS | Branch delay slots, branch likely instructions |
| RISC-V | Compressed instructions, branch instructions |
| SPARC | Register windows, branch delay slots |
| LoongArch64 | Branch instructions with different condition codes |

Each architecture has a dedicated `RegisterSet` defining its register structure:

```mermaid
graph TD
    reg_set["RegisterSet"] --> pc["PC Register\n(rip, pc, eip)"]
    reg_set --> sp["Stack Pointer\n(rsp, sp, esp)"]
    reg_set --> frame["Frame Pointer\n(rbp, fp, ebp)"]
    reg_set --> flags["Flags Register\n(eflags, cpsr)"]
    reg_set --> gpr["General Purpose\nRegisters"]
    reg_set --> ret_addr["Return Address\nRegisters"]
    reg_set --> args["Argument\nRegisters"]
```

Sources: [pwndbg/lib/regs.py:32-109](), [pwndbg/lib/regs.py:206-737](), [pwndbg/aglib/disasm/loongarch64.py:1-100]()

## Integration with Other Features

### Function Argument Analysis

pwndbg can analyze function calls in the disassembly and show arguments:

```
dumpargs/args command output example:
        rdi:      0x7ffff7ffd040 → 0x68732f6e69622f /* '/bin/sh' */
        rsi:      0x7fffffffdda0 → 0x0
        rdx:      0x7fffffffde68 → 0x0
```

The system identifies:
- The called function (by resolving the target symbol)
- The ABI used for argument passing
- The actual argument values (by reading registers or stack)

Sources: [pwndbg/arguments.py:1-176](), [pwndbg/commands/dumpargs.py:1-63]()

### Emulated Memory Access

The emulator provides memory access capabilities to support instruction emulation:

| Method | Purpose |
|--------|---------|
| `read_memory()` | Read emulated memory |
| `memory_read_string()` | Read null-terminated strings |
| `map_page()` | Map memory pages into emulator |
| `hook_mem_invalid()` | Handle unmapped memory access |

This allows the disassembly to show memory values and resolved strings even for pointer dereferences that aren't directly accessible in the target process.

Sources: [pwndbg/emu/emulator.py:309-355](), [pwndbg/emu/emulator.py:525-550](), [pwndbg/emu/emulator.py:619-672]()

## Conclusion

The disassembly and code analysis system in pwndbg provides a powerful set of tools for understanding program execution. By combining Capstone's disassembly capabilities with Unicorn's emulation power and pwndbg's enhancements, it creates a rich interactive debugging experience that assists in program analysis, vulnerability research, and exploit development.

---

# Page: Disassembly Commands

# Disassembly Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwndbg/aglib/disasm/disassembly.py](pwndbg/aglib/disasm/disassembly.py)
- [pwndbg/aglib/disasm/loongarch64.py](pwndbg/aglib/disasm/loongarch64.py)
- [pwndbg/arguments.py](pwndbg/arguments.py)
- [pwndbg/commands/dumpargs.py](pwndbg/commands/dumpargs.py)
- [pwndbg/commands/nearpc.py](pwndbg/commands/nearpc.py)
- [pwndbg/commands/windbg.py](pwndbg/commands/windbg.py)

</details>



This page documents the disassembly commands available in pwndbg, which extend GDB's native code analysis capabilities. These commands provide enhanced disassembly with features like instruction emulation for branch prediction, better formatting, and WinDbg compatibility.

For information about code analysis integration with external tools like IDA Pro or Ghidra, see [External Tool Integration](#8).

## Command Overview

Pwndbg offers several key disassembly commands:

| Command | Description |
|---------|-------------|
| `nearpc` | Disassemble instructions near the current PC or a specified address |
| `emulate` | Like `nearpc` but uses emulation to predict branches and execution flow |
| `u`, `pdisass` | WinDbg-compatible aliases for `nearpc` |
| `dumpargs`/`args` | Display function arguments at call sites |

### Disassembly Command Architecture

```mermaid
graph TD
    User[User] -->|"Uses"| Commands[Disassembly Commands]
    
    subgraph "Commands"
        nearpc["nearpc
        (commands/nearpc.py)"]
        
        emulate["emulate
        (commands/nearpc.py)"]
        
        u["u/pdisass
        (commands/windbg.py)"]
        
        dumpargs["dumpargs/args
        (commands/dumpargs.py)"]
    end
    
    emulate -->|"Uses nearpc with emulate=True"| nearpc
    u -->|"Alias for"| nearpc
    
    nearpc -->|"Core Implementation"| NearPCFunc["aglib.nearpc.nearpc()"]
    dumpargs -->|"Uses"| ArgumentsFunc["arguments.get()"]
    
    NearPCFunc -->|"Uses"| DisassemblyCore["aglib.disasm.disassembly
    (Core disassembly engine)"]
    
    DisassemblyCore -->|"Uses"| Capstone["Capstone Library"]
    DisassemblyCore -->|"Optional"| Emulator["Unicorn Emulator
    (for branch prediction)"]
    DisassemblyCore -->|"Arch-specific"| Assistants["Architecture Assistants
    (e.g., aglib.disasm.loongarch64)"]
    
    ArgumentsFunc -->|"Analyzes"| CallInstructions["Call Instructions"]
    ArgumentsFunc -->|"Uses"| ABI["ABI Information"]
```

Sources: [pwndbg/commands/nearpc.py:1-67](), [pwndbg/commands/windbg.py:1-482](), [pwndbg/commands/dumpargs.py:1-63](), [pwndbg/aglib/disasm/disassembly.py:1-603]()

## Core Disassembly Commands

### nearpc

The `nearpc` command disassembles code at or near a specified address (or the current program counter if no address is provided).

```
nearpc [address] [lines] [-e/--emulate]
```

**Parameters:**
- `address`: Address to disassemble near (optional, defaults to current PC)
- `lines`: Number of lines to show on either side of the address (optional)
- `-e/--emulate`: Whether to emulate instructions to predict branches (optional)

The command displays disassembled instructions with enhanced annotations like resolved jump targets, register values, and memory references.

Sources: [pwndbg/commands/nearpc.py:31-43]()

### emulate

The `emulate` command works like `nearpc` but always enables emulation to predict which branches will be taken during execution.

```
emulate [address] [lines]
```

This command is particularly useful for:
- Seeing likely execution paths in conditional code
- Understanding complex control flow
- Analyzing indirect jumps and calls

Under the hood, it uses Unicorn Engine to emulate instruction execution and determine which branch paths will be taken.

Sources: [pwndbg/commands/nearpc.py:59-66]()

## Disassembly Process

```mermaid
graph TD
    subgraph "Disassembly Flow"
        Cmd["Command (nearpc/emulate)"] -->|"Calls"| NearPC["aglib.nearpc.nearpc()"]
        NearPC -->|"Gets"| Instructions["Fetch Instructions"]
        Instructions -->|"Uses"| Capstone["Capstone Disassembler"]
        Instructions -->|"Reads"| Memory["Memory Access"]
        
        Config{"Emulation Enabled?"}
        NearPC --> Config
        
        Config -->|"Yes"| Emulator["Unicorn Emulator"] 
        Config -->|"No"| LinearDisasm["Linear Disassembly"]
        
        Emulator -->|"Enhances"| DisasmOutput["Enhanced Output"]
        LinearDisasm --> DisasmOutput
        
        Instructions -->|"Enhanced by"| ArchAssistant["Architecture Assistant"]
        ArchAssistant --> DisasmOutput
    end
    
    DisasmOutput -->|"Formatted"| Display["User Display"]
```

Sources: [pwndbg/aglib/disasm/disassembly.py:231-347](), [pwndbg/aglib/disasm/disassembly.py:416-571]()

The disassembly process involves several stages:
1. **Memory Reading**: Reading the binary code from the target process
2. **Basic Disassembly**: Using Capstone library to convert binary to assembly
3. **Enhancement**: Adding contextual information based on architecture and program state
4. **Emulation** (if enabled): Predicting branches and execution paths
5. **Formatting**: Presenting the enhanced disassembly to the user

## Architecture-Specific Disassembly Support

Pwndbg includes specialized disassembly assistants for different architectures:

```mermaid
graph TD
    DisCore["Disassembly Core"] -->|"Uses"| ArchDetect["Architecture Detection"]
    
    ArchDetect --> Assistants["DisassemblyAssistant Factory"]
    
    Assistants --> X86["X86DisassemblyAssistant"]
    Assistants --> ARM["ArmDisassemblyAssistant"]
    Assistants --> AArch64["AArch64DisassemblyAssistant"]
    Assistants --> MIPS["MipsDisassemblyAssistant"]
    Assistants --> RISCV["RISCVDisassemblyAssistant"]
    Assistants --> Loong["Loong64DisassemblyAssistant"]
    
    subgraph "Common Enhancement Tasks"
        Targets["Branch Target Resolution"]
        Conditions["Condition Evaluation"]
        Registers["Register Value Display"]
        Memory["Memory Reference Resolution"]
    end
    
    X86 -->|"Performs"| Targets
    X86 -->|"Performs"| Conditions
    X86 -->|"Performs"| Registers
    X86 -->|"Performs"| Memory
    
    ARM -->|"Performs"| Targets
    ARM -->|"Performs"| Conditions
    ARM -->|"Performs"| Registers
    ARM -->|"Performs"| Memory
    
    AArch64 -->|"Performs"| Targets
    AArch64 -->|"Performs"| Conditions
    AArch64 -->|"Performs"| Registers
    AArch64 -->|"Performs"| Memory
```

Sources: [pwndbg/aglib/disasm/disassembly.py:574-602](), [pwndbg/aglib/disasm/loongarch64.py:1-99]()

Each architecture-specific assistant enhances the basic disassembly with:
1. Branch target resolution
2. Condition evaluation for conditional branches
3. Register value display
4. Memory reference resolution

The example of LoongArch64 support in [pwndbg/aglib/disasm/loongarch64.py]() shows the implementation of these enhancements for a specific architecture, including custom condition resolvers and target resolution.

## WinDbg Compatibility Commands

Pwndbg provides several WinDbg-compatible disassembly commands for users familiar with the WinDbg debugger:

| WinDbg Command | Description |
|----------------|-------------|
| `u` | Disassemble at the specified address (alias for `nearpc`) |
| `pdisass` | Another alias for `nearpc` |

The implementation of these commands is in [pwndbg/commands/windbg.py]() and [pwndbg/commands/nearpc.py:31]().

## Argument Analysis Commands

The `dumpargs` (or `args`) command displays function arguments at call sites:

```
dumpargs [-f/--force]
```

- In normal mode, it resolves arguments based on the current instruction (if it's a call)
- With `-f/--force`, it shows all potential arguments regardless of instruction type

### Argument Resolution Process

```mermaid
graph TD
    dumpargs["dumpargs/args Command"] -->|"Calls"| GetFunc["pwndbg.arguments.get()"]
    
    GetFunc -->|"Analyzes"| CurrInstr["Current Instruction"]
    
    CurrInstr -->|"If call instruction"| CallType["Call Type"]
    CallType -->|"Normal call"| FuncSymbol["Function Symbol"]
    CallType -->|"Syscall"| SyscallNum["Syscall Number"]
    
    FuncSymbol -->|"Resolves"| Signature["Function Signature"]
    SyscallNum -->|"Resolves"| SyscallInfo["Syscall Information"]
    
    Signature -->|"Uses"| ABI["ABI Information"]
    SyscallInfo -->|"Uses"| SyscallABI["Syscall ABI"]
    
    ABI -->|"Identifies"| RegArgs["Register Arguments"]
    ABI -->|"Identifies"| StackArgs["Stack Arguments"]
    
    RegArgs -->|"Resolves"| ArgValues["Argument Values"]
    StackArgs -->|"Resolves"| ArgValues
    
    ArgValues -->|"Formats"| Display["User Display"]
```

Sources: [pwndbg/commands/dumpargs.py:19-30](), [pwndbg/arguments.py:31-175]()

The argument resolution process:
1. Determines if the current instruction is a call or syscall
2. Identifies the target function or syscall
3. Resolves function/syscall signature (from debug symbols, IDA, or defaults)
4. Uses appropriate ABI to determine where arguments are stored
5. Extracts argument values from registers and stack
6. Formats and displays the arguments

The actual implementation of argument resolution is in [pwndbg/arguments.py](), which handles:
- Function call detection and analysis
- ABI-specific argument extraction
- Integration with symbol information
- Special handling for certain argument types

## Disassembly Enhancements

The disassembly displayed by pwndbg's commands includes several enhancements over standard GDB:

| Enhancement | Description |
|-------------|-------------|
| Syntax highlighting | Assembly code is colored for better readability |
| Register values | Current register values are shown inline |
| Memory references | Pointed-to values are displayed when a register contains an address |
| Branch prediction | With emulation enabled, likely branches are highlighted |
| Symbol resolution | Addresses are shown with corresponding symbols when available |
| Target annotation | Jump/call targets are annotated with the target symbol |

These enhancements make the disassembly output more informative and easier to understand, especially for complex code with conditional branches and function calls.

---

# Page: Emulation

# Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwndbg/aglib/disasm/__init__.py](pwndbg/aglib/disasm/__init__.py)
- [pwndbg/aglib/disasm/instruction.py](pwndbg/aglib/disasm/instruction.py)
- [pwndbg/emu/emulator.py](pwndbg/emu/emulator.py)
- [pwndbg/lib/arch.py](pwndbg/lib/arch.py)
- [pwndbg/lib/regs.py](pwndbg/lib/regs.py)

</details>



This document describes pwndbg's instruction emulation system, built on the Unicorn Engine. This subsystem enables powerful debugging capabilities by analyzing and predicting the effects of instructions without actually executing them in the debugged process.

For information about disassembly commands that use this emulation capability, see [Disassembly Commands](#6.1).

## Overview

Pwndbg uses the Unicorn Engine to emulate instructions from the target program within the debugger. This capability allows developers to:

1. Predict execution paths and branch outcomes
2. Inspect potential memory and register state changes
3. Safely examine the results of potentially dangerous operations
4. Enhance disassembly views with likely target values and branch predictions

```mermaid
flowchart TB
    subgraph "pwndbg"
        Emulator["Emulator Class"]
        DisasmView["Disassembly View"]
        CommSystem["Command System"]
    end
    
    subgraph "External Engines"
        UnicornEng["Unicorn Engine"]
        CapstoneEng["Capstone Engine"]
    end
    
    subgraph "User Interactions"
        Commands["Emulation Commands"]
        DisasmEnhance["Enhanced Disassembly"]
        ControlFlow["Control Flow Analysis"]
    end
    
    Emulator --> UnicornEng
    DisasmView --> Emulator
    CommSystem --> Emulator
    Emulator --> CapstoneEng
    
    Commands --> CommSystem
    DisasmEnhance --> DisasmView
    ControlFlow --> Emulator
    
    class Emulator,UnicornEng,DisasmView highlight
```

Sources: [pwndbg/emu/emulator.py:1-921]()

## Emulator Architecture

The core of pwndbg's emulation system is the `Emulator` class, which provides a high-level wrapper around Unicorn Engine.

```mermaid
classDiagram
    class Emulator {
        +uc: UnicornEmulator
        +regs: RegisterSet
        +valid: bool
        +single_step()
        +until_jump()
        +until_call()
        +until_syscall()
        +read_memory()
        +read_register()
        +telescope()
        +map_page()
    }
    
    class RegisterSet {
        +pc: str
        +stack: str
        +frame: str
        +flags: dict
        +emulated_regs_order: List[EmulatedRegister]
        +all: Set[str]
    }
    
    class EmulatedRegister {
        +name: str
        +force_write: bool
    }
    
    Emulator --> RegisterSet : uses
    RegisterSet --> EmulatedRegister : contains
```

Sources: [pwndbg/emu/emulator.py:218-920](), [pwndbg/lib/regs.py:22-31](), [pwndbg/lib/regs.py:32-116]()

### Initialization Process

When an `Emulator` instance is created:

1. It determines the architecture of the target program
2. Maps architecture-specific details to Unicorn Engine constants
3. Initializes a Unicorn emulator with the appropriate settings
4. Copies the current register state from the debugged process
5. Sets up hooks for memory access and interrupts
6. Maps the current memory page that the program counter points to

This creates a sandboxed environment that mirrors the current state of the debugged process.

Sources: [pwndbg/emu/emulator.py:218-290]()

## Core Capabilities

### Memory Management

The emulator handles memory access transparently:

1. When accessing unmapped memory, it triggers a hook that attempts to map the page
2. Pages are copied from the actual process memory into the emulator
3. The system handles memory reading and writing with appropriate error handling

```mermaid
flowchart TD
    start["Memory Access Request"] --> mapped{"Is Address\nMapped?"}
    mapped -->|"Yes"| read["Read/Write Memory"]
    mapped -->|"No"| hook["Trigger Unmapped\nMemory Hook"]
    hook --> trymap["Attempt to Map Page"]
    trymap --> success{"Mapping\nSuccessful?"}
    success -->|"Yes"| read
    success -->|"No"| fail["Return Error/None"]
    
    read --> done["Return Data/Result"]
    fail --> done
```

Sources: [pwndbg/emu/emulator.py:309-345](), [pwndbg/emu/emulator.py:619-657]()

### Register State Management

The emulator carefully synchronizes register state between the debugged process and the emulation environment:

1. Registers are imported from the target process when the emulator is initialized
2. Special handling for flags and architecture-specific registers
3. Blacklisted registers are skipped to prevent issues with certain platforms
4. The system provides functions to read and write registers

Sources: [pwndbg/emu/emulator.py:254-280](), [pwndbg/emu/emulator.py:299-306](), [pwndbg/emu/emulator.py:672-697]()

### Execution Control

The emulator offers several ways to control execution:

1. **Single Stepping**: Execute one instruction at a time
2. **Until Jump**: Execute until a branch instruction is encountered
3. **Until Call**: Execute until a call instruction is encountered
4. **Until Syscall**: Execute until a syscall instruction is encountered

Each approach has specific use cases in debugging and analysis workflows.

```mermaid
flowchart LR
    subgraph "Execution Control Methods"
        direction TB
        single["single_step()"]
        jump["until_jump()"]
        call["until_call()"]
        syscall["until_syscall()"]
    end
    
    subgraph "Internal Components"
        direction TB
        uc["Unicorn Engine"]
        hooks["Hook Handlers"]
        mem["Memory Manager"]
    end
    
    single --> uc
    jump --> uc
    call --> jump
    syscall --> uc
    
    uc <--> hooks
    uc <--> mem
```

Sources: [pwndbg/emu/emulator.py:830-886](), [pwndbg/emu/emulator.py:750-823]()

## Advanced Capabilities

### Memory Telescope

The emulator includes powerful memory analysis capabilities, such as `telescope()` which follows pointer chains:

1. Recursively dereferences memory to follow pointer chains
2. Enhances the output with symbol resolution
3. Detects loops in pointer chains
4. Formats output similar to `pwndbg.chain.format`

Sources: [pwndbg/emu/emulator.py:350-408]()

### Value Enhancement

The emulator can enhance instruction analysis by:

1. Resolving memory values
2. Detecting and displaying strings
3. Detecting and annotating code
4. Providing detailed memory insights

This is similar to the enhancement in disassembly views but operates within the emulated environment.

Sources: [pwndbg/emu/emulator.py:421-522](), [pwndbg/emu/emulator.py:525-550]()

## Architecture Support

Pwndbg's emulator supports numerous architectures through careful mapping to Unicorn Engine capabilities:

| Architecture | Unicorn Support | Notes |
|--------------|----------------|-------|
| i386         | UC_ARCH_X86    | |
| x86-64       | UC_ARCH_X86    | Special handling for FSBASE/GSBASE |
| mips         | UC_ARCH_MIPS   | |
| sparc        | UC_ARCH_SPARC  | |
| arm          | UC_ARCH_ARM    | Special handling for Thumb mode |
| aarch64      | UC_ARCH_ARM64  | Special handling for CPSR register |
| rv32/rv64    | UC_ARCH_RISCV  | |
| s390x        | UC_ARCH_S390X  | Uses virtual TLB mode |

The emulator includes special handling for architecture-specific features like ARM's Thumb mode.

Sources: [pwndbg/emu/emulator.py:82-132](), [pwndbg/emu/emulator.py:575-617]()

## Limitations and Edge Cases

### Banned Instructions

The emulator cannot reliably handle certain instructions that depend on co-processors or system state:

1. ARM: `MRC`, `MRRC`, `MRC2`, `MRRC2`
2. AArch64: `MRS`
3. MIPS: `RDHWR`

These instructions are explicitly blocked to prevent incorrect emulation results.

```mermaid
flowchart TD
    start["Instruction to Emulate"] --> check{"Is Instruction\nBanned?"}
    check -->|"Yes"| stop["Abort Emulation"]
    check -->|"No"| continue["Continue Emulation"]
    continue --> syscall{"Is it a\nSyscall/Interrupt?"}
    syscall -->|"Yes"| stop
    syscall -->|"No"| emulate["Emulate Instruction"]
    emulate --> result["Return Result"]
```

Sources: [pwndbg/emu/emulator.py:186-199](), [pwndbg/emu/emulator.py:830-856]()

### Memory Limitations

The emulator has some limitations related to memory access:

1. It can only access memory that is accessible in the target process
2. It maps memory on-demand as needed
3. It may fail to emulate certain instructions that access memory in complex ways

Sources: [pwndbg/emu/emulator.py:309-345](), [pwndbg/emu/emulator.py:645-662]()

## Integration with Disassembly

The emulation system integrates tightly with pwndbg's disassembly capabilities:

1. Enhances disassembly with predicted register values
2. Shows which branches are likely to be taken
3. Resolves indirect jump targets
4. Provides memory value annotations

The `PwndbgInstructionImpl` class from the disassembly system uses the emulator to set the `emulated` flag when successfully emulating an instruction.

Sources: [pwndbg/aglib/disasm/instruction.py:393-395]()

## Usage Examples

Here are common ways to use the emulator within pwndbg:

1. Exploring a function without executing it:
   ```
   e = pwndbg.emu.emulator.Emulator()
   e.until_jump()  # See where the first branch goes
   ```

2. Single-stepping to observe register changes:
   ```
   e = pwndbg.emu.emulator.Emulator()
   e.single_step()  # Execute one instruction
   e.pc  # Check new program counter
   ```

3. Following a pointer chain:
   ```
   e = pwndbg.emu.emulator.Emulator()
   e.telescope(address, limit=5)  # Follow up to 5 pointers
   ```

4. Analyzing a syscall:
   ```
   e = pwndbg.emu.emulator.Emulator()
   e.until_syscall()  # Find the next syscall
   ```

Sources: [pwndbg/emu/emulator.py:205-208](), [pwndbg/emu/emulator.py:750-822]()

## Summary

Pwndbg's emulation system provides a powerful way to analyze code without executing it in the target process. By leveraging Unicorn Engine, it can predict instruction effects, explore execution paths, and enhance the debugging experience with valuable insights about register values, memory contents, and control flow.

The emulation capabilities integrate seamlessly with other pwndbg subsystems, particularly the disassembly view, to provide a comprehensive debugging experience.

---

# Page: Debugger Abstraction

# Debugger Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwndbg/aglib/proc.py](pwndbg/aglib/proc.py)
- [pwndbg/commands/version.py](pwndbg/commands/version.py)
- [pwndbg/dbg/__init__.py](pwndbg/dbg/__init__.py)
- [pwndbg/dbg/gdb/__init__.py](pwndbg/dbg/gdb/__init__.py)
- [pwndbg/dbg/lldb/__init__.py](pwndbg/dbg/lldb/__init__.py)
- [tests/unit-tests/test_arch.py](tests/unit-tests/test_arch.py)

</details>



## Purpose and Scope

This document explains pwndbg's Debugger Abstraction system, which provides a uniform interface for interacting with different debugging backends. This layer shields the rest of pwndbg from differences between GDB and LLDB implementations, allowing components to function consistently regardless of the underlying debugger.

For information about other core systems in pwndbg, see [Command System](#3) and [Context Display](#4).

## Architecture Overview

The Debugger Abstraction layer sits between pwndbg's high-level components and the underlying debugger APIs, providing a standardized interface that hides implementation details.

```mermaid
graph TD
    User["User"] --> pwndbg["Pwndbg Components"]
    pwndbg --> DbgAbstraction["Debugger Abstraction Layer"]
    
    subgraph "Debugger Backends"
        DbgAbstraction --> GDBImpl["GDB Implementation"]
        DbgAbstraction --> LLDBImpl["LLDB Implementation"]
        GDBImpl --> GDB["GDB Python API"]
        LLDBImpl --> LLDB["LLDB Python API"]
    end
    
    Target["Target Process"] --- GDB
    Target --- LLDB
```

Sources: [pwndbg/dbg/__init__.py:1-42](), [pwndbg/dbg/gdb/__init__.py:1-20](), [pwndbg/dbg/lldb/__init__.py:1-25]()

## Core Interfaces

The abstraction layer defines a set of interfaces that must be implemented by each debugger backend. These interfaces provide a contract that the rest of pwndbg can rely on.

```mermaid
graph TD
    subgraph "Debugger Abstraction Core Interfaces"
        Debugger["Debugger"] --> Process["Process"]
        Process --> Thread["Thread"]
        Thread --> Frame["Frame"]
        Frame --> Registers["Registers"]
        
        Process --> MemoryAccess["Memory Access"]
        Process --> TypeSystem["Type System"]
        Process --> StopPoints["StopPoints (Breakpoints/Watchpoints)"]
        
        TypeSystem --> Type["Type"]
        TypeSystem --> Value["Value"]
        
        Process --> Architecture["Arch"]
        Process --> ExecutionControl["ExecutionController"]
    end
```

Sources: [pwndbg/dbg/__init__.py:62-985]()

### Key Interface Classes

The abstraction layer defines several key classes that each debugger backend must implement:

| Interface | Purpose | Key Methods |
|-----------|---------|-------------|
| `Arch` | Represents architecture information | `endian`, `name`, `ptrsize` |
| `Process` | Represents the debugged process | `threads()`, `vmmap()`, `read_memory()`, `write_memory()`, etc. |
| `Thread` | Represents a thread in the process | `bottom_frame()`, `ptid()`, `index()` |
| `Frame` | Represents a stack frame | `regs()`, `pc()`, `sp()`, `evaluate_expression()` |
| `Value` | Represents a value in the debugged process | `address`, `type`, `dereference()`, `cast()` |
| `Type` | Represents a type in the debugged program | `sizeof`, `alignof`, `fields()`, `pointer()` |
| `StopPoint` | Represents a breakpoint or watchpoint | `remove()`, `set_enabled()` |
| `MemoryMap` | Represents the memory map of the process | `ranges()`, `is_qemu()` |
| `ExecutionController` | Controls execution of the debugged process | `single_step()`, `cont()` |

Sources: [pwndbg/dbg/__init__.py:77-984]()

## Debugger Implementations

For each interface defined in the abstraction layer, pwndbg provides concrete implementations for GDB and LLDB.

### Implementation Mapping

```mermaid
graph TD
    subgraph "Abstract Interfaces"
        Arch["Arch"]
        Process["Process"]
        Thread["Thread"]
        Frame["Frame"]
        Registers["Registers"]
        Value["Value"]
        Type["Type"]
        MemoryMap["MemoryMap"]
        StopPoint["StopPoint"]
    end
    
    subgraph "GDB Implementation"
        GDBArch["GDBArch"]
        GDBProcess["GDBProcess"]
        GDBThread["GDBThread"]
        GDBFrame["GDBFrame"]
        GDBRegisters["GDBRegisters"]
        GDBValue["GDBValue"]
        GDBType["GDBType"]
        GDBMemoryMap["GDBMemoryMap"]
        GDBStopPoint["GDBStopPoint"]
    end
    
    subgraph "LLDB Implementation"
        LLDBArch["LLDBArch"]
        LLDBProcess["LLDBProcess"]
        LLDBThread["LLDBThread"]
        LLDBFrame["LLDBFrame"]
        LLDBRegisters["LLDBRegisters"]
        LLDBValue["LLDBValue"]
        LLDBType["LLDBType"]
        LLDBMemoryMap["LLDBMemoryMap"]
        LLDBStopPoint["LLDBStopPoint"]
    end
    
    Arch --- GDBArch
    Arch --- LLDBArch
    Process --- GDBProcess
    Process --- LLDBProcess
    Thread --- GDBThread
    Thread --- LLDBThread
    Frame --- GDBFrame
    Frame --- LLDBFrame
    Registers --- GDBRegisters
    Registers --- LLDBRegisters
    Value --- GDBValue
    Value --- LLDBValue
    Type --- GDBType
    Type --- LLDBType
    MemoryMap --- GDBMemoryMap
    MemoryMap --- LLDBMemoryMap
    StopPoint --- GDBStopPoint
    StopPoint --- LLDBStopPoint
```

Sources: [pwndbg/dbg/gdb/__init__.py:62-865](), [pwndbg/dbg/lldb/__init__.py:57-759]()

### GDB Implementation

The GDB implementation uses the GDB Python API to provide the functionality required by the abstraction interfaces. The implementation is defined in the `pwndbg/dbg/gdb/__init__.py` file.

Key implementation classes include:
- `GDBArch`: Provides architecture information
- `GDBProcess`: Represents the debugged process
- `GDBFrame`: Represents a stack frame
- `GDBValue`: Represents a value in the debugged process

Sources: [pwndbg/dbg/gdb/__init__.py:62-374]()

### LLDB Implementation

The LLDB implementation uses the LLDB Python API to provide the functionality required by the abstraction interfaces. The implementation is defined in the `pwndbg/dbg/lldb/__init__.py` file.

Key implementation classes include:
- `LLDBArch`: Provides architecture information
- `LLDBProcess`: Represents the debugged process
- `LLDBFrame`: Represents a stack frame
- `LLDBValue`: Represents a value in the debugged process

Sources: [pwndbg/dbg/lldb/__init__.py:57-682]()

## Using the Debugger Abstraction

The debugger abstraction layer provides a uniform interface for the rest of pwndbg to interact with the underlying debugger. This allows components to work with either GDB or LLDB without modification.

### Example: Accessing Process Information

```mermaid
graph TD
    AGLIBProc["pwndbg.aglib.proc module"] --> DbgAPI["pwndbg.dbg API"]
    DbgAPI --> Process["Process interface"]
    Process --> CurrentImpl["Current debugger implementation"]
    CurrentImpl --> Debugger["Underlying debugger API"]
```

The `pwndbg.aglib.proc` module uses the debugger abstraction layer to access information about the debugged process:

```python
@property
def pid(self) -> int:
    return pwndbg.dbg.selected_inferior().pid()

@property
def alive(self) -> bool:
    return pwndbg.dbg.selected_inferior().alive()

@property
def stopped_with_signal(self) -> bool:
    return pwndbg.dbg.selected_inferior().stopped_with_signal()
```

Sources: [pwndbg/aglib/proc.py:50-78]()

### Example: Detecting the Debugger

The `pwndbg/commands/version.py` file demonstrates how to detect which debugger is being used:

```python
def debugger_version():
    if pwndbg.dbg.is_gdblib_available():
        import gdb
        return f"GDB:      {gdb.VERSION}"
    else:
        return f"LLDB:     {'.'.join(map(str, pwndbg.dbg_mod.lldb.LLDB_VERSION))}"
```

Sources: [pwndbg/commands/version.py:45-51]()

## Memory Interface

One of the most important aspects of the debugger abstraction is providing a uniform interface for memory access:

```mermaid
graph TD
    Command["pwndbg command"] --> MemoryOperation["Memory operation"]
    MemoryOperation --> DbgAbstraction["Debugger Abstraction"]
    DbgAbstraction --> ProcessInterface["Process interface"]
    ProcessInterface --> ReadMemory["read_memory()"]
    ProcessInterface --> WriteMemory["write_memory()"]
    ProcessInterface --> FindInMemory["find_in_memory()"]
```

The `Process` interface provides methods for accessing and manipulating memory:
- `read_memory(address, size, partial=False)`: Reads memory from the debugged process
- `write_memory(address, data, partial=False)`: Writes memory to the debugged process
- `find_in_memory(pattern, start, size, align, max_matches, step)`: Searches for a pattern in memory

Both GDB and LLDB implementations handle the complexities of their respective debugger APIs, providing a consistent interface to the rest of pwndbg.

Sources: [pwndbg/dbg/__init__.py:390-425](), [pwndbg/dbg/gdb/__init__.py:458-591](), [pwndbg/dbg/lldb/__init__.py:933-1050]()

## Architecture-Specific Handling

The debugger abstraction layer also handles differences in architecture naming and register access between GDB and LLDB:

```mermaid
graph TD
    Process["Process.arch()"] --> ArchInfo["Architecture information"]
    ArchInfo --> ArchName["Architecture name"]
    ArchInfo --> Endianness["Endianness"]
    ArchInfo --> PointerSize["Pointer size"]
    
    Frame["Frame"] --> Registers["Registers"]
    Registers --> RegisterByName["by_name()"]
    RegisterByName --> GDBRegisterName["GDB register name"]
    RegisterByName --> LLDBRegisterName["LLDB register name"]
```

For example, GDB might refer to a register as "eflags" while LLDB calls it "rflags". The abstraction layer handles these differences:

```python
def rename_register(name: str, proc: LLDBProcess) -> str:
    """
    Some register names differ between Pwndbg/GDB and LLDB. This function takes
    in a register name in the Pwndbg/GDB convention and returns the equivalent
    LLDB name for the register.
    """
    if name == "eflags" and proc.arch().name == "x86-64":
        return "rflags"
    # Nothing to change.
    return name
```

Sources: [pwndbg/dbg/lldb/__init__.py:43-54]()

## Conclusion

The Debugger Abstraction layer is a critical component of pwndbg that enables it to work with multiple debugger backends. By providing a uniform interface, it allows the rest of pwndbg to focus on providing debugging features without worrying about the specific debugger being used.

The abstraction accommodates the differences between GDB and LLDB, handling the complexities of their respective APIs and providing a consistent interface to the rest of pwndbg.

Sources: [pwndbg/dbg/__init__.py:1-42](), [pwndbg/dbg/gdb/__init__.py:1-20](), [pwndbg/dbg/lldb/__init__.py:1-25]()

---

# Page: External Tool Integration

# External Tool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binja_script.py](binja_script.py)
- [ida_script.py](ida_script.py)
- [pwndbg/commands/ghidra.py](pwndbg/commands/ghidra.py)
- [pwndbg/commands/rizin.py](pwndbg/commands/rizin.py)
- [pwndbg/ghidra.py](pwndbg/ghidra.py)
- [pwndbg/radare2.py](pwndbg/radare2.py)
- [pwndbg/rizin.py](pwndbg/rizin.py)

</details>



This document describes how pwndbg integrates with external reverse engineering and analysis tools. pwndbg provides integration capabilities with several major reverse engineering platforms, enabling users to leverage their features during debugging sessions.

## Overview

pwndbg supports integration with the following external tools:

- IDA Pro: Bidirectional integration via XML-RPC
- Ghidra: Decompilation capabilities via Radare2/Rizin bridge
- Binary Ninja: Integration via XML-RPC
- Radare2/Rizin: Direct integration for analysis tasks

These integrations enable enhanced debugging workflows by combining GDB's debugging capabilities with the analysis features of specialized reverse engineering tools.

### External Tool Integration Architecture

```mermaid
graph TD
    subgraph "pwndbg"
        User["User"] -- "commands" --> Pwndbg["pwndbg Core"]
        Pwndbg --> IDA["IDA Pro Integration"]
        Pwndbg --> Ghidra["Ghidra Integration"]
        Pwndbg --> BN["Binary Ninja Integration"]
        Pwndbg --> R2["Radare2/Rizin Integration"]
    end
    
    IDA -- "XML-RPC" --> IDAXMLRPC["ida_script.py XML-RPC Server"]
    Ghidra --> GhidraR2["r2ghidra/rzghidra plugin"]
    BN -- "XML-RPC" --> BNXMLRPC["binja_script.py XML-RPC Server"]
    R2 --> R2Pipe["r2pipe/rzpipe"]
    
    GhidraR2 --> R2Pipe
```

Sources: [ida_script.py](), [pwndbg/ghidra.py](), [binja_script.py](), [pwndbg/radare2.py](), [pwndbg/rizin.py]()

## IDA Pro Integration

pwndbg communicates with IDA Pro through an XML-RPC server running inside IDA. This enables bidirectional communication where pwndbg can query IDA for analysis information and synchronize state.

### IDA Pro Integration Architecture

```mermaid
graph TD
    subgraph "pwndbg"
        PwndbgIDA["pwndbg IDA Client"]
    end
    
    PwndbgIDA -- "XML-RPC over HTTP" --> IDAXMLRPC["XML-RPC Server"]
    
    subgraph "IDA Pro (ida_script.py)"
        IDAXMLRPC --> IDAPythonAPI["IDA Python API"]
        IDAPythonAPI --> Decompile["decompile()"]
        IDAPythonAPI --> DecompileContext["decompile_context()"]
        IDAPythonAPI --> IDAPI["idaapi/idc functions"]
        IDAPythonAPI --> Versions["versions()"]
    end
```

Sources: [ida_script.py:1-186]()

### Key Components

1. **XML-RPC Server**
   - Runs inside IDA Pro and listens on a configurable port (default: 31337)
   - Exposes IDA API functions through XML-RPC
   - Handles marshalling of complex data types

2. **Functions Exposed**
   - `decompile()` - Decompiles functions using Hex-Rays decompiler
   - `decompile_context()` - Gets decompiled code with context around specified address
   - Standard IDA API functions from `idaapi` and `idc` modules
   - `versions()` - Reports IDA and Python versions

3. **Server Configuration**
   - Host: Controlled by `PWNDBG_IDA_SERVER_HOST` environment variable (default: 127.0.0.1)
   - Port: Controlled by `PWNDBG_IDA_SERVER_PORT` environment variable (default: 31337)

### Setup Process

1. Run the `ida_script.py` script inside IDA Pro
2. The script starts an XML-RPC server and keeps it running in the background
3. pwndbg can then connect to the server to access IDA's functionality

Sources: [ida_script.py:159-176]()

## Ghidra Integration

pwndbg integrates with Ghidra's decompiler through a bridge using either Radare2 or Rizin. This allows decompiling functions during debugging sessions without requiring direct Ghidra interaction.

### Ghidra Integration Architecture

```mermaid
graph TD
    subgraph "pwndbg"
        GhidraCmd["ghidra command"] --> GhidraDecompile["pwndbg.ghidra.decompile()"]
    end
    
    subgraph "Ghidra Integration Flow"
        GhidraDecompile --> R2Config["r2decompiler config"]
        R2Config -->|"radare2"| R2Pipe["pwndbg.radare2.r2pipe()"]
        R2Config -->|"rizin"| RzPipe["pwndbg.rizin.rzpipe()"]
        R2Pipe --> R2Ghidra["r2ghidra plugin (pdg command)"]
        RzPipe --> RzGhidra["rzghidra plugin (pdg command)"]
        R2Ghidra --> DecompiledCode["Decompiled Code"]
        RzGhidra --> DecompiledCode
    end
```

Sources: [pwndbg/ghidra.py:1-113](), [pwndbg/commands/ghidra.py:1-27]()

### Key Components

1. **Configuration**
   - `r2decompiler` parameter selects between Radare2 and Rizin as the bridge
   - Default is "radare2"

2. **Decompilation Process**
   - `pwndbg.ghidra.decompile()` function handles the decompilation workflow
   - Uses either `pwndbg.radare2.r2pipe()` or `pwndbg.rizin.rzpipe()` based on configuration
   - Executes the `pdg` command to invoke the Ghidra decompiler
   - Returns formatted and syntax-highlighted source code

3. **Requirements**
   - Radare2 with r2ghidra plugin or Rizin with rzghidra plugin
   - r2pipe or rzpipe Python library

### Usage

The `ghidra` command provides an interface to the decompilation functionality:

```
ghidra [function]
```

If no function is specified, it uses the current function at the program counter.

Sources: [pwndbg/commands/ghidra.py:10-26]()

## Binary Ninja Integration

pwndbg integrates with Binary Ninja through an XML-RPC server similar to the IDA Pro integration. This enables leveraging Binary Ninja's analysis capabilities during debugging.

### Binary Ninja Integration Architecture

```mermaid
graph TD
    subgraph "pwndbg"
        PwndbgBN["pwndbg Binary Ninja Client"]
    end
    
    PwndbgBN -- "XML-RPC over HTTP" --> BNXMLRPC["XML-RPC Server"]
    
    subgraph "Binary Ninja (binja_script.py)"
        BNXMLRPC --> ServerHandler["ServerHandler class"]
        ServerHandler --> Operations["Operations"]
        Operations --> NavigateTo["navigate_to()"]
        Operations --> DecompileFunc["decompile_func()"]
        Operations --> GetSymbol["get_symbol()"]
        Operations --> PCTag["update_pc_tag()"]
        Operations --> BPTags["get_bp_tags()/toggle_breakpoint()"]
    end
```

Sources: [binja_script.py:1-426]()

### Key Components

1. **XML-RPC Server**
   - Implemented in the `binja_script.py` plugin for Binary Ninja
   - Listens on a configurable port (default: 31337)
   - Server handler class provides Binary Ninja functionality

2. **Functions Exposed**
   - Navigation: `navigate_to()` to jump to addresses in Binary Ninja
   - Decompilation: `decompile_func()` at various IL levels (LLIL, MLIL, HLIL)
   - Symbol information: `get_symbol()`, `get_func_info()`, `get_data_info()`
   - Tagging: `update_pc_tag()`, `get_bp_tags()` for synchronizing state
   - Type information: `get_func_type()`, `get_var_offset_from_sp()`

3. **Server Configuration**
   - Host: Controlled by `PWNDBG_BINJA_SERVER_HOST` environment variable (default: 127.0.0.1)
   - Port: Controlled by `PWNDBG_BINJA_SERVER_PORT` environment variable (default: 31337)

### Setup Process

1. Load the `binja_script.py` script as a plugin in Binary Ninja
2. Use the "pwndbg\Start integration on current view" command to start the server
3. pwndbg can then connect to access Binary Ninja functionality

Sources: [binja_script.py:370-390](), [binja_script.py:413-425]()

## Radare2/Rizin Integration

pwndbg provides direct integration with Radare2 and Rizin for advanced analysis tasks. This integration also serves as the foundation for the Ghidra decompilation bridge.

### Radare2/Rizin Integration Architecture

```mermaid
graph TD
    subgraph "pwndbg Commands"
        RzCmd["rz command"] --> LaunchRizin["Launch Rizin"]
        RzpipeCmd["rzpipe command"] --> ExecuteCommand["Execute rzpipe command"]
    end
    
    subgraph "pwndbg Libraries"
        LaunchRizin --> Subprocess["subprocess.call()"]
        ExecuteCommand --> RzPipeLib["pwndbg.rizin.rzpipe()"]
        RzPipeLib --> RzPipeOpen["rzpipe.open()"]
    end
    
    subgraph "External Tools"
        Subprocess --> RizinProcess["Rizin Process"]
        RzPipeOpen --> RzPipeAPI["Rizin via rzpipe"]
    end
```

Sources: [pwndbg/rizin.py:1-32](), [pwndbg/radare2.py:1-34](), [pwndbg/commands/rizin.py:1-69]()

### Key Components

1. **R2pipe/Rzpipe Wrappers**
   - `pwndbg.radare2.r2pipe()` - Creates and caches a connection to Radare2
   - `pwndbg.rizin.rzpipe()` - Creates and caches a connection to Rizin
   - Handles proper binary loading with correct base addresses for PIE binaries

2. **Command Interface**
   - `rz` command - Launches Rizin with the current binary
   - `rzpipe` command - Executes Rizin commands via rzpipe and returns results

3. **Features**
   - Automatic base address rebasing for PIE binaries
   - Optional seeking to current PC
   - Caching of pipe connections for performance
   - Command execution through pipes for programmatic access

### Usage

To launch Rizin with the current binary:
```
rz [--no-seek] [--no-rebase] [arguments]
```

To execute Rizin commands through rzpipe:
```
rzpipe [command]
```

Sources: [pwndbg/commands/rizin.py:15-68]()

## Integration Data Flow

The following diagram illustrates how data flows between pwndbg and the various external tools:

```mermaid
sequenceDiagram
    participant User
    participant Pwndbg
    participant IDA
    participant Ghidra
    participant BN as "Binary Ninja"
    participant R2 as "Radare2/Rizin"
    
    User->>Pwndbg: Execute command
    
    alt IDA Integration
        Pwndbg->>IDA: XML-RPC request
        IDA-->>Pwndbg: Analysis results
    else Ghidra Integration
        Pwndbg->>R2: r2pipe/rzpipe request
        R2->>Ghidra: pdg command (via plugin)
        Ghidra-->>R2: Decompiled code
        R2-->>Pwndbg: Formatted results
    else Binary Ninja Integration
        Pwndbg->>BN: XML-RPC request
        BN-->>Pwndbg: Analysis results
    else Direct Radare2/Rizin
        Pwndbg->>R2: r2pipe/rzpipe request
        R2-->>Pwndbg: Analysis results
    end
    
    Pwndbg-->>User: Display results
```

Sources: [ida_script.py](), [pwndbg/ghidra.py](), [binja_script.py](), [pwndbg/radare2.py](), [pwndbg/rizin.py]()

## Requirements Summary

| Integration | Requirements |
|-------------|--------------|
| IDA Pro     | - IDA Pro with Python support<br>- `ida_script.py` loaded in IDA |
| Ghidra      | - Radare2 with r2ghidra plugin or Rizin with rzghidra plugin<br>- r2pipe or rzpipe Python library |
| Binary Ninja | - Binary Ninja<br>- `binja_script.py` loaded as a plugin |
| Radare2/Rizin | - Radare2 or Rizin installed<br>- r2pipe or rzpipe Python library |

Sources: [pwndbg/ghidra.py:39-62](), [ida_script.py:51-54](), [binja_script.py:24-25]()

These integrations significantly enhance pwndbg's capabilities by leveraging specialized analysis features from established reverse engineering tools, allowing for more efficient debugging workflows.

---

# Page: Configuration and Events

# Configuration and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwndbg/color/syntax_highlight.py](pwndbg/color/syntax_highlight.py)
- [pwndbg/color/theme.py](pwndbg/color/theme.py)
- [pwndbg/commands/config.py](pwndbg/commands/config.py)
- [pwndbg/exception.py](pwndbg/exception.py)
- [pwndbg/gdblib/config.py](pwndbg/gdblib/config.py)
- [pwndbg/gdblib/events.py](pwndbg/gdblib/events.py)
- [pwndbg/lib/config.py](pwndbg/lib/config.py)
- [tests/gdb-tests/tests/test_command_config.py](tests/gdb-tests/tests/test_command_config.py)
- [tests/gdb-tests/tests/test_gdblib_parameter.py](tests/gdb-tests/tests/test_gdblib_parameter.py)

</details>



This document explains pwndbg's configuration system and event handling mechanism. The configuration system allows users to customize pwndbg's behavior, while the events system enables callback registration for various GDB events, allowing pwndbg components to respond to debugger state changes.

## Configuration System Overview

Pwndbg implements a layered configuration system that extends GDB's built-in parameter mechanism. This system allows both users to customize their experience and developers to create configurable components.

```mermaid
graph TD
    User["User"] -->|"set param value"| GDBParam["GDB Parameter System"]
    GDBParam -->|"forwards change"| PwndbgParam["Pwndbg Parameter"]
    PwndbgParam -->|"stores"| InternalValue["Parameter Value"]
    PwndbgParam -->|"notifies"| Triggers["Change Triggers"]
    
    subgraph "Parameter Scopes"
        ConfigScope["Config Scope"]
        ThemeScope["Theme Scope"]
        HeapScope["Heap Scope"]
    end
    
    ConfigScope --> PwndbgParam
    ThemeScope --> PwndbgParam
    HeapScope --> PwndbgParam
    
    subgraph "Parameter Types"
        BoolParam["Boolean Parameters"]
        IntParam["Integer Parameters"]
        StringParam["String Parameters"]
        EnumParam["Enum Parameters"]
        AutoBoolParam["Auto Boolean Parameters"]
    end
    
    BoolParam --> PwndbgParam
    IntParam --> PwndbgParam
    StringParam --> PwndbgParam
    EnumParam --> PwndbgParam
    AutoBoolParam --> PwndbgParam
    
    GDBParam -->|"help display"| HelpText["Parameter Documentation"]
    PwndbgParam -->|"provides"| HelpText
    
    ConfigCmd["config command"] -->|"displays"| PwndbgParam
    ThemeCmd["theme command"] -->|"displays"| PwndbgParam
    HeapConfigCmd["heap-config command"] -->|"displays"| PwndbgParam
    ConfigFileCmd["configfile command"] -->|"generates"| ConfigFile["Configuration File"]
```

Sources: [pwndbg/lib/config.py:42-257](), [pwndbg/gdblib/config.py:42-141](), [pwndbg/commands/config.py:13-112]()

### Parameter Creation and Management

Parameters in pwndbg are managed through the `add_param` function, which creates a configuration point that can be accessed via properties on the config module. Each parameter has a name, default value, documentation, and optionally a parameter class and scope.

```python
# Example of parameter creation
debug = config.add_param("exception-verbose", False, 
                         "print a full stacktrace for exceptions raised in pwndbg commands")
```

Parameters are divided into three scopes:
- **Config** - General configuration parameters
- **Theme** - Visual appearance settings
- **Heap** - Heap analysis specific settings

Sources: [pwndbg/lib/config.py:54-60](), [pwndbg/lib/config.py:219-307]()

### Parameter Types

Pwndbg supports various parameter types mapping to GDB's parameter types:

| Pwndbg Parameter Type | Description | GDB Equivalent |
|---------------------|-------------|----------------|
| PARAM_BOOLEAN | True/False values | gdb.PARAM_BOOLEAN |
| PARAM_ZINTEGER | Signed integers | gdb.PARAM_ZINTEGER |
| PARAM_STRING | String values | gdb.PARAM_STRING |
| PARAM_ENUM | One of predefined values | gdb.PARAM_ENUM |
| PARAM_AUTO_BOOLEAN | True/False/Auto values | gdb.PARAM_AUTO_BOOLEAN |
| PARAM_INTEGER | Non-zero signed integers | gdb.PARAM_INTEGER |
| PARAM_UINTEGER | Non-zero unsigned integers | gdb.PARAM_UINTEGER |

Sources: [pwndbg/lib/config.py:16-37](), [pwndbg/gdblib/config.py:28-39]()

### GDB Integration

Pwndbg integrates its parameter system with GDB's built-in parameter system through the `Parameter` class in `gdblib/config.py`. This class:

1. Registers pwndbg parameters with GDB
2. Translates between pwndbg's internal representation and GDB's representation
3. Handles parameter changes from both pwndbg and GDB sides

```mermaid
graph TD
    subgraph "GDB Parameter System" 
        GDBParam["gdb.Parameter"]
        GDBGetSet["get_set_string()"]
        GDBGetShow["get_show_string()"]
    end
    
    subgraph "Pwndbg Parameter System"
        PwndbgParam["pwndbg.lib.config.Parameter"]
        PwndbgValue["value property"]
        PwndbgTriggers["update_listeners"]
    end
    
    GDBParam -->|"inherits from"| PwndbgAdapter["pwndbg.gdblib.config.Parameter"]
    PwndbgAdapter -->|"wraps"| PwndbgParam
    
    User["User"] -->|"set param value"| GDBParam
    GDBParam -->|"calls"| GDBGetSet
    GDBGetSet -->|"updates"| PwndbgValue
    PwndbgValue -->|"notifies"| PwndbgTriggers
    
    User -->|"show param"| GDBParam
    GDBParam -->|"calls"| GDBGetShow
    GDBGetShow -->|"reads"| PwndbgValue
    
    ChangeListener["Change Listener Functions"] -->|"registered with"| PwndbgTriggers
```

Sources: [pwndbg/gdblib/config.py:42-141](), [pwndbg/lib/config.py:60-217]()

### Configuration Commands

Pwndbg provides several commands to view and manage configuration:

- **`config`** - Displays or filters general configuration parameters
- **`theme`** - Displays or filters theme-related parameters
- **`heap-config`** - Displays or filters heap-specific parameters
- **`configfile`** - Generates a configuration file with current settings
- **`themefile`** - Generates a theme configuration file

Example usage:
```
pwndbg> config
Name                  Documentation                      Value 
-----------------------------------------------------------------
context-code-lines    number of lines to print at the    10 
                      code context 
... [other parameters]

pwndbg> set exception-verbose on
pwndbg> config exception-verbose
Name               Documentation                                Value 
-----------------------------------------------------------------------
exception-verbose  print a full stacktrace for exceptions       on (off) 
                   raised in pwndbg commands
```

Sources: [pwndbg/commands/config.py:63-206]()

## Event System

Pwndbg's event system provides a way to register callbacks for various GDB events. These callbacks are executed when specific events occur in the debugging session.

```mermaid
flowchart TD
    subgraph "GDB Events"
        Stop["gdb.events.stop"]
        Exit["gdb.events.exited"]
        NewObj["gdb.events.new_objfile"]
        Continue["gdb.events.cont"]
        MemChange["gdb.events.memory_changed"]
        RegChange["gdb.events.register_changed"]
        Prompt["gdb.events.before_prompt"]
        Thread["gdb.events.new_thread"]
    end
    
    subgraph "Custom Events"
        StartEvent["gdb.events.start (Custom)"]
    end
    
    subgraph "Event Decorators"
        StopDec["@stop"]
        ExitDec["@exit"]
        NewObjDec["@new_objfile"]
        ContDec["@cont"]
        StartDec["@start"]
        ThreadDec["@thread"]
        PromptDec["@before_prompt"]
        MemChangeDec["@mem_changed"]
        RegChangeDec["@reg_changed"]
    end
    
    subgraph "Handler Priority"
        CacheClear["HandlerPriority.CACHE_CLEAR"]
        LowPriority["HandlerPriority.LOW"]
    end
    
    Function["User Function"] -->|"decorated with"| StopDec
    StopDec -->|"registers with"| Stop
    
    Function -->|"decorated with"| StartDec
    StartDec -->|"registers with"| StartEvent
    
    Stop -->|"can trigger"| StartEvent
    NewObj -->|"can trigger"| StartEvent
    
    Handler["Event Handler"] -->|"prioritized by"| CacheClear
    Handler -->|"or"| LowPriority
    
    EventRegistry["Event Registry"] -->|"contains"| Handler
    
    PauseFunc["pause()"] -->|"pauses"| EventRegistry
    UnpauseFunc["unpause()"] -->|"unpauses"| EventRegistry
```

Sources: [pwndbg/gdblib/events.py:1-384]()

### Event Types

Pwndbg supports the following event types:

| Event Decorator | Description | GDB Event |
|----------------|-------------|-----------|
| `@stop` | When execution stops | gdb.events.stop |
| `@exit` | When the program exits | gdb.events.exited |
| `@cont` | When execution continues | gdb.events.cont |
| `@new_objfile` | When a new object file is loaded | gdb.events.new_objfile |
| `@start` | Custom event when program starts | (custom implementation) |
| `@thread` | When a new thread is created | gdb.events.new_thread |
| `@before_prompt` | Before the GDB prompt is displayed | gdb.events.before_prompt |
| `@mem_changed` | When memory contents change | gdb.events.memory_changed |
| `@reg_changed` | When register values change | gdb.events.register_changed |

Sources: [pwndbg/gdblib/events.py:314-346]()

### Event Registration and Handlers

Registering an event handler is done by decorating a function:

```python
@pwndbg.gdblib.events.stop
def update_on_stop():
    # This function will be called when execution stops
    pass
```

Event handlers can be assigned priorities:
- `HandlerPriority.CACHE_CLEAR` - Highest priority, typically for clearing caches
- `HandlerPriority.LOW` - Lower priority handlers run after cache clearing

Event handlers can be temporarily disabled using the `pause()` and `unpause()` functions:

```python
# Pause all stop event handlers
pwndbg.gdblib.events.pause(gdb.events.stop)

# Unpause them later
pwndbg.gdblib.events.unpause(gdb.events.stop)
```

Sources: [pwndbg/gdblib/events.py:237-308](), [pwndbg/gdblib/events.py:361-369]()

### Custom Start Event

Pwndbg implements a custom `start` event because GDB doesn't provide a built-in event for when a binary is first loaded:

```python
class StartEvent:
    def __init__(self) -> None:
        self.registered: List[Callable[..., Any]] = []
        self.running = False
        
    # Other methods...
```

This event is triggered in response to other events (like `new_objfile` or the first `stop` event after attaching).

Sources: [pwndbg/gdblib/events.py:69-98]()

### GDB Workarounds

The event system includes several workarounds for GDB bugs, including:

- Handling cases where events are fired when threads are still running
- Working around issues with "Remote 'g' packet reply is too long" errors
- Detecting and preventing deadlocks in event handlers
- Safe queuing and execution of event handlers

These workarounds can be configured with the `gdb-workaround-stop-event` parameter, which has three possible values:
- `disabled` - Disables the workaround (default)
- `disabled-deadlock` - Disables only deadlock detection
- `enabled` - Enables asynchronous stop events

Sources: [pwndbg/gdblib/events.py:34-50](), [pwndbg/gdblib/events.py:119-206]()

## Integration with Configuration

The configuration and event systems are integrated in several ways:

```mermaid
graph TD
    subgraph "Configuration System"
        Param["Parameter"]
        Trigger["Trigger Functions"]
        Value["Parameter Value"]
    end
    
    subgraph "Event System"
        EventReg["Event Registration"]
        EventHandler["Event Handler"]
    end
    
    User["User"] -->|"changes"| Param
    Param -->|"updates"| Value
    Value -->|"activates"| Trigger
    
    EventHandler -->|"can change"| Value
    Trigger -->|"can register as"| EventHandler
    
    Config["@config.trigger"] -->|"registers"| Trigger
    EventDeco["@events.stop"] -->|"registers"| EventHandler
```

### Configuration Triggers

The `trigger` decorator allows functions to be automatically called when specific configuration parameters change:

```python
@pwndbg.config.trigger(param1, param2)
def update_on_change():
    # This function will be called when param1 or param2 changes
    pass
```

This mechanism enables components to react to configuration changes without needing to poll for them.

Sources: [pwndbg/lib/config.py:284-292]()

### Exception Handling Configuration

The exception handling system uses configuration parameters to control behavior:

- `exception-verbose` - Whether to print full stack traces for exceptions
- `exception-debugger` - Whether to start a debugger when exceptions occur

```python
verbose = config.add_param(
    "exception-verbose",
    False,
    "print a full stacktrace for exceptions raised in pwndbg commands",
)
debug = config.add_param(
    "exception-debugger", 
    False, 
    "whether to debug exceptions raised in Pwndbg commands"
)
```

Sources: [pwndbg/exception.py:37-44]()

### Syntax Highlighting Configuration

Pwndbg's syntax highlighting is also configurable:

```python
pwndbg.config.add_param("syntax-highlight", True, "source code / assembly syntax highlight")
style = theme.add_param(
    "syntax-highlight-style",
    "monokai",
    "source code / assembly syntax highlight stylename of pygments module",
)
```

The `@pwndbg.config.trigger(style)` decorator is used to update the syntax highlighting formatter when the style changes.

Sources: [pwndbg/color/syntax_highlight.py:20-46]()

## Practical Usage

### Viewing Configuration

To view current configuration:
```
# Show all configuration parameters
pwndbg> config

# Show only parameters matching a pattern
pwndbg> config context

# Show theme settings
pwndbg> theme
```

### Changing Configuration

To change a parameter:
```
# Set a boolean parameter
pwndbg> set exception-verbose on

# Set an integer parameter
pwndbg> set context-code-lines 15

# Set a string parameter
pwndbg> set banner-title "My Debug Session"
```

### Creating Configuration Files

To create configuration files that can be loaded in `.gdbinit`:
```
# Generate configuration file with changed settings
pwndbg> configfile

# Generate theme file with changed settings
pwndbg> themefile

# Show all settings, not just changed ones
pwndbg> configfile --show-all
```

The generated files can be added to your `.gdbinit` after pwndbg is initialized.

Sources: [pwndbg/commands/config.py:183-206]()

### Default Location for Configuration Files

Pwndbg configuration files are not automatically loaded. After generating configuration files with `configfile` or `themefile`, you need to:

1. Save the output to a file
2. Source that file in your `.gdbinit` after pwndbg initialization

This approach allows for selective application of configuration settings.

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPING.md](DEVELOPING.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.arch](Dockerfile.arch)
- [Dockerfile.lldb](Dockerfile.lldb)
- [docker-compose.yml](docker-compose.yml)
- [pwndbg/commands/reload.py](pwndbg/commands/reload.py)
- [pwndbg/commands/shell.py](pwndbg/commands/shell.py)
- [tests.sh](tests.sh)

</details>



This page serves as a comprehensive guide for developers who want to contribute to the pwndbg project. It covers setting up a development environment, running and writing tests, and following the project's development practices. For information about using pwndbg as an end-user, refer to the [Overview](#1) page.

## Development Environment Setup

Setting up a proper development environment is the first step to contributing to pwndbg. The project offers several methods for development setup.

### Basic Setup

After installing pwndbg by running `setup.sh`, you need to install additional development dependencies:

```bash
./setup-dev.sh
```

This script installs the necessary tools for development, testing, and linting.

### Docker Development Environment

Docker provides an isolated environment with all dependencies pre-installed, which is ideal for development and testing.

```mermaid
flowchart TD
    subgraph "Docker Development Environment"
        Build["Build Docker Image"] --> Run["Run Container"]
        Run --> MountVolume["Mount pwndbg directory"]
        MountVolume --> UseContainer["Develop in container"]
    end
    
    subgraph "Alternative Methods"
        DockerCompose["Docker Compose"]
        Nix["Nix Development Shell"]
    end
    
    DockerCompose --> UseContainer
    Nix --> NixBuild["Build with nix build .#pwndbg-dev"]
```

The project provides Dockerfiles for different environments:
- Main Dockerfile for Ubuntu/Debian-based development
- Dockerfile.arch for Arch Linux development
- Dockerfile.lldb for LLDB-based development

To build and run a Docker container:

```bash
# Build the image
docker build -t pwndbg .

# Run container with proper permissions and volume mount
docker run -it --cap-add=SYS_PTRACE --security-opt seccomp=unconfined -v `pwd`:/pwndbg pwndbg bash
```

Alternatively, you can use Docker Compose:

```bash
docker compose run -i main
```

### Development using Nix

For Nix users, the project provides a development shell:

```bash
# Enter the development environment
nix develop

# Build the development version
nix build .#pwndbg-dev
```

Sources: [DEVELOPING.md:27-53](), [Dockerfile:1-61](), [docker-compose.yml:1-58]()

## Testing Framework

The testing framework in pwndbg is designed to verify functionality across different architectures and environments. Tests run inside isolated GDB sessions and use Python's `pytest` framework.

### Test Types

```mermaid
flowchart TD
    subgraph "pwndbg Test Framework"
        MainTests["./tests.sh\nMain GDB Tests"]
        QEMUTests["./qemu-tests.sh\nCross-architecture Tests"]
        UnitTests["./unit-tests.sh\nUnit Tests"]
        KernelTests["Kernel Tests"]
        
        MainTests --> RegularTests["x86 GDB Tests"]
        QEMUTests --> EmulationTests["QEMU Emulation Tests"]
        KernelTests --> SystemTests["System-level Tests"]
    end
    
    DockerTesting["Docker-based Testing"] --> TestRunner["Test Runner"]
    TestRunner --> MainTests
    TestRunner --> QEMUTests
    TestRunner --> UnitTests
```

Pwndbg has four main types of tests:

1. **GDB Tests** - Regular x86 tests located in `tests/gdb-tests/`
2. **QEMU Tests** - Cross-architecture tests in `tests/qemu-tests/tests/user/`
3. **Unit Tests** - Standard Python unit tests
4. **Kernel Tests** - Linux kernel tests in `tests/qemu-tests/tests/system/`

### Running Tests

To run tests, use the appropriate script:

```bash
# Run regular tests (with optional filter)
./tests.sh [filter]

# Run with debugger on failure
./tests.sh --pdb

# Run cross-architecture tests
./qemu-tests.sh

# Run unit tests
./unit-tests.sh
```

For Docker-based testing:

```bash
# Run tests in Docker environment
docker compose run --rm --build ubuntu24.04-mount ./tests.sh

# Cross-architecture tests in Docker
docker compose run --rm --build ubuntu24.04-mount ./qemu-tests.sh
```

The `-mount` suffix indicates that the local pwndbg directory is mounted into the container, preventing the need to rebuild for each code change.

Sources: [DEVELOPING.md:54-78](), [tests.sh:1-11]()

## Writing Tests

Tests in pwndbg are written as Python functions that run inside isolated GDB sessions. Here's how to create effective tests:

```mermaid
flowchart LR
    subgraph "Test Writing Process"
        CreateTest["Write Test Function"] --> UsePytest["Use pytest Fixtures"]
        UsePytest --> RunGDBCommands["Execute GDB Commands"]
        RunGDBCommands --> VerifyResults["Verify with Assertions"]
    end
    
    subgraph "Available Fixtures"
        GDBFixture["start_binary\n(GDB tests)"]
        QEMUFixture["qemu_assembly_run\n(QEMU tests)"]
    end
    
    GDBFixture --> UsePytest
    QEMUFixture --> UsePytest
```

Each test function should:
1. Use a pytest fixture to set up the environment
2. Run GDB commands through `gdb.execute()`
3. Verify results using Python assertions

Example test structure:

```python
import gdb
import pwndbg
import tests

BINARY = tests.binaries.get("example_binary.out")

def test_example(start_binary):
    start_binary(BINARY)
    
    # Execute commands
    gdb.execute("break main")
    gdb.execute("continue")
    
    # Verify results
    value = pwndbg.aglib.regs.rax
    assert value == expected_value
```

For QEMU tests, use the `qemu_assembly_run` fixture to test across different architectures without creating external files.

Sources: [DEVELOPING.md:79-115]()

## Linting and Code Quality

Maintaining code quality is essential for the project. The `lint.sh` script helps enforce code style standards.

### Available Linters

| Tool | Purpose | Auto-fix Flag |
|------|---------|---------------|
| isort | Sort Python imports | Yes (`-f`) |
| ruff | Python linting | Yes (`-f`) |
| shfmt | Shell script formatting | No |
| vermin | Check minimum Python version compatibility | No |

Run linting with:

```bash
# Check code without fixing
./lint.sh

# Automatically fix issues where possible
./lint.sh -f
```

You can set up a pre-push Git hook to automatically run linting before pushing changes:

```bash
#!/usr/bin/env bash

./lint.sh || exit 1
```

Sources: [DEVELOPING.md:130-148]()

## Minimum Supported Versions

Pwndbg aims to support all Ubuntu LTS releases that have not reached end-of-life, with other platforms supported on a best-effort basis.

Currently, code should work on:
- Ubuntu 22.04 and 24.04
- GDB 12.1 and later
- Python 3.10 and later

The `vermin` tool (run by `lint.sh`) ensures code doesn't use features unavailable in Python 3.10.

Sources: [DEVELOPING.md:146-153]()

## Adding New Features

### Adding a Command

To add a new command to pwndbg, create a new Python file in `pwndbg/commands/` and use the ArgparsedCommand decorator:

```python
import argparse
import pwndbg.commands

parser = argparse.ArgumentParser(description="Command description.")
parser.add_argument("arg", type=str, help="An example argument.")

@pwndbg.commands.ArgparsedCommand(parser)
def my_command(arg: str) -> None:
    """Print the argument"""
    print(f"Argument is {arg}")
```

Don't forget to import your new command file in `pwndbg/commands/__init__.py`.

### Adding a Configuration Option

To add a new configuration option:

```python
import pwndbg

pwndbg.config.add_param("config-name", False, "example configuration option")
```

The configuration will be available as `pwndbg.config.config_name` with the specified default value.

#### Configuration Documentation

When adding configuration parameters:
- Use noun phrases for the `set_show_doc` parameter
- Follow GDB documentation formatting conventions
- Use appropriate parameter classes and enum sequences when needed

Sources: [DEVELOPING.md:154-195](), [pwndbg/commands/shell.py:1-95]()

## Reloading during Development

During development, you can reload pwndbg without restarting GDB using the `reload` command:

```mermaid
flowchart TD
    subgraph "Reload Process"
        ReloadCmd["reload command"] --> ClearCache["Clear module cache"]
        ClearCache --> ReimportModules["Reimport pwndbg modules"]
        ReimportModules --> ReloadEvents["Run reload events"]
    end
    
    subgraph "Alternative Commands"
        ReinitCmd["reinit_pwndbg command"]
        ReinitCmd --> ClearCaches["Clear function caches"]
        ClearCaches --> ReloadEvents
    end
```

The reload command:
1. Unloads all pwndbg modules from `sys.modules`
2. Reimports the modules
3. Handles event callbacks for reloading

For cases where you only need to clear caches without full reloading, use the `reinit_pwndbg` command.

Sources: [pwndbg/commands/reload.py:1-44]()

## Docker Testing Environments

The project provides multiple Docker environments for testing across different distributions and configurations:

| Environment | Description | Base Image |
|-------------|-------------|------------|
| ubuntu22.04 | Ubuntu 22.04 (LTS) | ubuntu:22.04 |
| ubuntu24.04 | Ubuntu 24.04 (LTS) | ubuntu:24.04 |
| ubuntu24.04-mount | Ubuntu with volume mounting | ubuntu:24.04 |
| debian12 | Debian 12 | debian:12 |
| lldb | LLDB-enabled environment | debian:12 |
| archlinux | Arch Linux | archlinux:latest |

These environments ensure pwndbg works correctly across different Linux distributions and GDB/LLDB versions.

To run a specific environment:

```bash
docker compose run --rm --build <environment-name>
```

Sources: [docker-compose.yml:1-66](), [Dockerfile:1-61](), [Dockerfile.arch:1-55](), [Dockerfile.lldb:1-68]()

## Development Best Practices

When contributing to pwndbg, keep these best practices in mind:

1. **Test your changes**: Write tests for new functionality
2. **Run linting**: Ensure code passes style checks with `./lint.sh`
3. **Follow minimum version requirements**: Code must work on Python 3.10
4. **Use the debugger API correctly**: Access debugger-specific functionality through `pwndbg.dbg`
5. **Prefer `aglib` over `gdblib`**: Use `pwndbg.aglib` for consistent interfaces
6. **Document configuration options**: Provide clear documentation for new settings
7. **Credit original authors**: When porting public tools, provide proper attribution

When porting public tools to pwndbg, credit the original author in `CREDITS.md` and ensure the license is compatible with pwndbg (such as MIT).

Sources: [DEVELOPING.md:196-241]()

## Troubleshooting

When developing and testing pwndbg, you may encounter issues. Here are some useful approaches:

- Use GDB's `pi` or `py` commands to interact with pwndbg functions directly
- For LLDB, use `lldb` followed by `script` to enter an interactive Python REPL
- Use `pwndbg.lib.cache.clear_caches()` to clear cached results
- Enable debug output for specific modules when troubleshooting
- Check pwndbg's event system for debugging functionality timings

If you're experiencing specific problems with annotations or instruction handling, see the detailed guidance in the [Bug root cause](DEVELOPING.md#bug-root-cause) section of the development documentation.

Sources: [DEVELOPING.md:207-506]()