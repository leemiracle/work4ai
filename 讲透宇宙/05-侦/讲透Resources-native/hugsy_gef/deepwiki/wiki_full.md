# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/config.md](docs/config.md)
- [docs/index.md](docs/index.md)
- [gef.py](gef.py)

</details>



This document provides a high-level introduction to GEF (GDB Enhanced Features) and its architectural components. It serves as an entry point for understanding the system's structure, core subsystems, and how they interact.

For detailed information about specific subsystems, refer to:
- Installation procedures: see [Installation & Setup](#2)
- Internal architecture details: see [Core Architecture](#3)
- Command usage: see [Command Reference](#4)
- Extension development: see [Extension System](#6)

## What is GEF?

GEF is a comprehensive GDB extension framework delivered as a single Python script ([gef.py:1-11713]()). It enhances GDB with exploit development and reverse engineering features across multiple CPU architectures. The system provides 50+ specialized commands, architecture abstraction, binary parsing, heap analysis, and a modular context display system.

**Core characteristics:**
- Single-file deployment model ([gef.py:1-11713]())
- Architecture-agnostic design supporting x86-32/64, ARM, AARCH64, MIPS, PowerPC, SPARC, and RISC-V
- Zero external dependencies (battery-included)
- Extension API for community contributions
- Remote debugging support via gdbserver and qemu-user

Sources: [gef.py:1-29](), [docs/index.md:1-16](), [README.md:11-16]()

## System Requirements

| Component | Requirement | Reference |
|-----------|------------|-----------|
| GDB Version | 10.0 or higher | [gef.py:117]() |
| Python Version | 3.10 or higher | [gef.py:118]() |
| Target Systems | Linux (primary), limited support for custom/hardened systems | [gef.py:12-14]() |
| Dependencies | None (uses only Python stdlib and GDB API) | [docs/index.md:18]() |

Sources: [gef.py:117-120](), [docs/index.md:10-11](), [README.md:20]()

## High-Level System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        GDB["GDB Process"]
        CLI["GDB Command Line"]
        REMOTE["gdbserver/qemu-user<br/>Remote Targets"]
    end
    
    subgraph "GEF Core (gef.py)"
        SINGLETON["Gef Singleton<br/>Global State Manager"]
        
        subgraph "Core Subsystems"
            ARCH["gef.arch<br/>Architecture"]
            MEMORY["gef.memory<br/>MemoryManager"]
            HEAP["gef.heap<br/>GlibcHeapManager"]
            UI["gef.ui<br/>GefUi"]
            CONFIG["gef.config<br/>GefSettingsManager"]
            SESSION["gef.session<br/>GefSessionManager"]
            BINARY["gef.binary<br/>FileFormat"]
            LIBC["gef.libc<br/>GefLibcManager"]
        end
        
        SINGLETON --> ARCH
        SINGLETON --> MEMORY
        SINGLETON --> HEAP
        SINGLETON --> UI
        SINGLETON --> CONFIG
        SINGLETON --> SESSION
        SINGLETON --> BINARY
        SINGLETON --> LIBC
    end
    
    subgraph "Command System"
        GENERICCMD["GenericCommand<br/>Base Class"]
        REGISTER["@register<br/>Decorator"]
        COMMANDS["50+ Built-in Commands<br/>heap, context, checksec, etc."]
        
        REGISTER -.->|"registers"| GENERICCMD
        COMMANDS -.->|"inherit from"| GENERICCMD
    end
    
    subgraph "Extension Points"
        EXT_API["Extension API"]
        CUSTOM_CMD["Custom Commands"]
        CUSTOM_PANE["Custom Context Panes"]
        CUSTOM_ARCH["Custom Architectures"]
        GEF_EXTRAS["gef-extras<br/>Community Repository"]
        
        EXT_API --> CUSTOM_CMD
        EXT_API --> CUSTOM_PANE
        EXT_API --> CUSTOM_ARCH
        GEF_EXTRAS -.->|"provides"| CUSTOM_CMD
    end
    
    GDB -->|"sources"| SINGLETON
    CLI -->|"invokes"| COMMANDS
    REMOTE -->|"connects via"| GDB
    COMMANDS -->|"access"| SINGLETON
    CUSTOM_CMD -->|"extend"| COMMANDS
    
    SINGLETON -.->|"registers with"| GDB
```

**Diagram: GEF System Architecture and Component Relationships**

This diagram illustrates how GEF integrates with GDB as a Python extension and exposes multiple subsystems through the `Gef` singleton. All commands access system state through this central object.

Sources: [gef.py:9846-9887](), [gef.py:146-149](), [docs/index.md:23-24]()

## Core Components Mapping

```mermaid
graph TB
    subgraph "Central Singleton Pattern"
        GEF_SINGLETON["gef<br/>Gef instance<br/>line 11704"]
    end
    
    subgraph "Architecture Layer (gef.py:3236-5015)"
        ARCH_BASE["Architecture<br/>Abstract Base Class<br/>line 3236"]
        X86_CLS["X86<br/>line 3549"]
        X86_64_CLS["X86_64<br/>line 3659"]
        ARM_CLS["ARM<br/>line 3820"]
        AARCH64_CLS["AARCH64<br/>line 3969"]
        MIPS_CLS["MIPS<br/>line 4129"]
        PPC_CLS["PowerPC/PowerPC64<br/>line 4396"]
        SPARC_CLS["SPARC/SPARC64<br/>line 4619"]
        RISCV_CLS["RISCV<br/>line 4851"]
        
        ARCH_BASE -.->|"subclass"| X86_CLS
        ARCH_BASE -.->|"subclass"| X86_64_CLS
        ARCH_BASE -.->|"subclass"| ARM_CLS
        ARCH_BASE -.->|"subclass"| AARCH64_CLS
        ARCH_BASE -.->|"subclass"| MIPS_CLS
        ARCH_BASE -.->|"subclass"| PPC_CLS
        ARCH_BASE -.->|"subclass"| SPARC_CLS
        ARCH_BASE -.->|"subclass"| RISCV_CLS
    end
    
    subgraph "Binary Parsing (gef.py:794-1240)"
        FILEFORMAT["FileFormat<br/>Abstract Base<br/>line 794"]
        ELF_CLS["Elf<br/>ELF Parser<br/>line 822"]
        PHDR_CLS["Phdr<br/>Program Headers<br/>line 1053"]
        SHDR_CLS["Shdr<br/>Section Headers<br/>line 1120"]
        
        FILEFORMAT -.->|"subclass"| ELF_CLS
        ELF_CLS --> PHDR_CLS
        ELF_CLS --> SHDR_CLS
    end
    
    subgraph "Command System (gef.py:5017-10923)"
        GENERIC_CMD["GenericCommand<br/>line 5185"]
        CONTEXT_CMD["ContextCommand<br/>line 6896"]
        HEAP_CMD["HeapCommand<br/>line 9060"]
        CHECKSEC_CMD["ChecksecCommand<br/>line 7356"]
        VMMAP_CMD["VMMapCommand<br/>line 8244"]
        HEXDUMP_CMD["HexdumpCommand<br/>line 8109"]
        
        GENERIC_CMD -.->|"subclass"| CONTEXT_CMD
        GENERIC_CMD -.->|"subclass"| HEAP_CMD
        GENERIC_CMD -.->|"subclass"| CHECKSEC_CMD
        GENERIC_CMD -.->|"subclass"| VMMAP_CMD
        GENERIC_CMD -.->|"subclass"| HEXDUMP_CMD
    end
    
    subgraph "Memory Management (gef.py:574-773)"
        ADDRESS_CLS["Address<br/>line 574"]
        PERMISSION_CLS["Permission<br/>line 618"]
        SECTION_CLS["Section<br/>line 668"]
        ZONE_NT["Zone<br/>namedtuple<br/>line 773"]
    end
    
    subgraph "Heap Analysis (gef.py:2550-3183)"
        GLIBC_CHUNK["GlibcChunk<br/>line 2550"]
        GLIBC_ARENA["GlibcArena<br/>line 2847"]
        GLIBC_HEAP_MANAGER["GlibcHeapManager<br/>line 3074"]
    end
    
    GEF_SINGLETON -->|"gef.arch"| ARCH_BASE
    GEF_SINGLETON -->|"gef.binary"| ELF_CLS
    GEF_SINGLETON -->|"gef.heap"| GLIBC_HEAP_MANAGER
    GEF_SINGLETON -->|"gef.memory"| SECTION_CLS
    GENERIC_CMD -->|"accesses"| GEF_SINGLETON
```

**Diagram: Code Entity Mapping - Major Classes and Their Locations**

This diagram maps the conceptual components to their concrete implementations in [gef.py](). Line numbers indicate where each class is defined.

Sources: [gef.py:574-773](), [gef.py:794-1240](), [gef.py:2550-3183](), [gef.py:3236-5015](), [gef.py:5185-5287](), [gef.py:9846-9887]()

## The Gef Singleton Object

The `Gef` class ([gef.py:9846-9887]()) serves as the central access point for all GEF subsystems. A global instance `gef` is created at module load time ([gef.py:11704]()):

| Attribute | Type | Purpose | Line Reference |
|-----------|------|---------|----------------|
| `gef.arch` | `Architecture` | Current CPU architecture abstraction | [gef.py:9854]() |
| `gef.binary` | `FileFormat | None` | Parsed binary file (ELF) | [gef.py:9855]() |
| `gef.config` | `GefSettingsManager` | Configuration settings storage | [gef.py:9857]() |
| `gef.heap` | `GlibcHeapManager` | Heap chunk and arena tracking | [gef.py:9858]() |
| `gef.libc` | `GefLibcManager` | Libc version detection and symbols | [gef.py:9860]() |
| `gef.memory` | `MemoryManager` | Memory map and address operations | [gef.py:9861]() |
| `gef.session` | `GefSessionManager` | Session state (remote, PIDs, etc.) | [gef.py:9856]() |
| `gef.ui` | `GefUi` | Terminal output and coloring | [gef.py:9859]() |

For detailed information about the singleton and its subsystems, see [The Gef Singleton](#3.1).

Sources: [gef.py:9846-9887](), [gef.py:11704]()

## Supported Architectures

GEF implements architecture abstraction through the `Architecture` base class ([gef.py:3236-3372]()). Each architecture provides:
- Register definitions and access methods
- Instruction decoding and analysis (call/ret/branch detection)
- System call handling
- Memory protection operations
- Endianness handling

| Architecture | Class Name | ABI Identifier | Line Reference |
|--------------|-----------|----------------|----------------|
| x86 (32-bit) | `X86` | `Elf.Abi.X86_32` (0x03) | [gef.py:3549-3657]() |
| x86-64 | `X86_64` | `Elf.Abi.X86_64` (0x3e) | [gef.py:3659-3818]() |
| ARM | `ARM` | `Elf.Abi.ARM` (0x28) | [gef.py:3820-3967]() |
| AArch64 | `AARCH64` | `Elf.Abi.AARCH64` (0xb7) | [gef.py:3969-4127]() |
| MIPS (32/64) | `MIPS` | `Elf.Abi.MIPS` (0x08) | [gef.py:4129-4394]() |
| PowerPC (32/64) | `PowerPC`/`PowerPC64` | `Elf.Abi.POWERPC` (0x14/0x15) | [gef.py:4396-4617]() |
| SPARC (32/64) | `SPARC`/`SPARC64` | `Elf.Abi.SPARC` (0x02/0x2b) | [gef.py:4619-4849]() |
| RISC-V | `RISCV` | `Elf.Abi.RISCV` (0xf3) | [gef.py:4851-5013]() |

Architecture detection occurs automatically via GDB's architecture string or by parsing the ELF `e_machine` field ([gef.py:835-847]()).

For detailed architecture information, see [Architecture Abstraction Layer](#3.3).

Sources: [gef.py:3236-3372](), [gef.py:835-847](), [gef.py:3549-5013]()

## Command System Overview

GEF provides 50+ commands organized into functional categories. All commands inherit from `GenericCommand` ([gef.py:5185-5287]()) and register via the `@register` decorator ([gef.py:146]()).

**Command categories:**

| Category | Examples | Purpose |
|----------|----------|---------|
| Context Display | `context`, `registers`, `stack` | Runtime state visualization |
| Heap Analysis | `heap`, `heap-analysis-helper`, `heap-bins` | GlibC malloc debugging |
| Memory Inspection | `hexdump`, `dereference`, `vmmap`, `search-pattern` | Memory examination |
| Binary Analysis | `checksec`, `elf-info`, `got`, `functions` | Binary security checks |
| Execution Control | `entry-break`, `trace-run`, `stepover` | Flow control |
| Remote Debugging | `gef-remote` | gdbserver/qemu connection |

Command registration pattern:
```python
@register
class CustomCommand(GenericCommand):
    _cmdline_ = "command-name"
    _syntax_ = "command-name [args]"
    
    def do_invoke(self, argv):
        # Command implementation
        pass
```

For complete command documentation, see [Command Reference](#4). For command system internals, see [Command System](#3.2).

Sources: [gef.py:5185-5287](), [gef.py:146](), [docs/index.md:22]()

## Extension System

GEF provides three primary extension mechanisms ([gef.py:146-149]()):

1. **Custom Commands**: Inherit from `GenericCommand` and register with `@register`
2. **Custom Context Panes**: Register display panes via `register_external_context_pane()`
3. **Custom Architectures**: Inherit from `Architecture` base class

The [gef-extras](https://github.com/hugsy/gef-extras) repository hosts community-contributed extensions including additional commands, architectures, and context panes.

For extension development details, see [Extension System](#6).

Sources: [gef.py:146-149](), [docs/index.md:32-33]()

## Installation and Deployment

GEF deploys as a single Python script sourced by GDB. Installation options:

**Automated via gef.sh:**
```bash
bash -c "$(curl -fsSL https://gef.blah.cat/sh)"
```

The installation script ([scripts/gef.sh]()) performs:
1. Python 3 availability check
2. Latest release tag fetch from GitHub API
3. Download of `gef.py` to `~/.gdbinit-gef.py` (or `~/.gef-VERSION.py`)
4. Modification of `~/.gdbinit` or `~/.config/gdb/gdbinit` to source GEF

**Manual installation:**
```bash
wget -O ~/.gdbinit-gef.py -q https://gef.blah.cat/py
echo "source ~/.gdbinit-gef.py" >> ~/.gdbinit
```

Configuration file: `~/.gef.rc` (auto-generated via `gef save` command)

For detailed installation instructions, see [Installation & Setup](#2).

Sources: [README.md:23-33](), [docs/index.md:40-50](), [docs/config.md:1-16]()

## Remote Debugging Support

GEF supports remote debugging through:
- **gdbserver**: Network-based remote debugging ([tests/utils.py:202-242]())
- **qemu-user**: QEMU user-mode emulation ([tests/utils.py:245-279]())

The `gef-remote` command ([gef.py:10681-10923]()) automates connection setup and binary synchronization.

Example workflow:
```bash
# Target system
$ gdbserver 0.0.0.0:1234 /path/to/binary

# Local system  
$ gdb -q
gef➤ gef-remote -t target.ip:1234 -p PID
```

For remote debugging details, see [Remote Debugging](#5).

Sources: [gef.py:10681-10923](), [docs/index.md:61-73]()

## Testing Infrastructure

GEF includes comprehensive testing via pytest and a custom remote testing framework:

- **Test Base**: `RemoteGefUnitTestGeneric` ([tests/base.py:1-271]()) - Uses rpyc for remote GDB introspection
- **Test Utilities**: Helper functions for binary compilation, gdbserver/qemu management ([tests/utils.py:1-295]())
- **Performance Tests**: pytest-benchmark integration ([tests/perf/benchmark.py:1-146]())
- **CI Pipeline**: Automated coverage reporting and validation ([.github/workflows/coverage.yml]())

For testing details, see [Testing Infrastructure](#7).

Sources: [tests/base.py:1-271](), [tests/utils.py:1-295](), [tests/perf/benchmark.py:1-146]()

## Documentation Structure

Documentation is built with MkDocs and auto-deployed to GitHub Pages:

- **User Documentation**: Installation, commands, FAQ ([docs/]())
- **API Documentation**: Generated via lazydocs ([scripts/generate-api-docs.sh]())
- **Settings Documentation**: Auto-generated configuration reference ([scripts/generate-settings-docs.sh]())
- **Coverage Reports**: Test coverage HTML ([scripts/generate-coverage-docs.sh]())

Documentation source: `docs/` directory  
Published site: https://hugsy.github.io/gef/

For documentation system details, see [Documentation System](#9).

Sources: [docs/index.md:1-116](), [README.md:66-72]()

## Related Resources

- **Discord Community**: https://discord.gg/HCS8Hg7 - Setup help and discussions
- **GitHub Issues**: https://github.com/hugsy/gef/issues - Bug reports only (requires debug mode output)
- **gef-extras Repository**: https://github.com/hugsy/gef-extras - Community extensions

Sources: [docs/index.md:76-81](), [README.md:80-84]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/config.md](docs/config.md)
- [docs/index.md](docs/index.md)
- [scripts/gef.sh](scripts/gef.sh)
- [tests/requirements.txt](tests/requirements.txt)
- [tests/scripts/__init__.py](tests/scripts/__init__.py)
- [tests/scripts/test_gef.py](tests/scripts/test_gef.py)

</details>



This document provides comprehensive instructions for installing and configuring GEF (GDB Enhanced Features), a powerful set of extensions for the GNU Debugger (GDB). This guide covers system requirements, installation methods, configuration options, and troubleshooting steps to help you get started with GEF.

## System Requirements

Before installing GEF, ensure your system meets the following requirements:

### GDB and Python Requirements

GEF requires specific versions of GDB and Python to function properly:

```mermaid
graph TD
    subgraph "GEF Requirements"
        GDB["GDB ≥ 10.0"]
        Python["Python ≥ 3.10"]
        GDB --> Python["Must be compiled with Python 3.10+ support"]
    end
    
    subgraph "Version Compatibility"
        GEF2018["GEF 2018.02"] --> GDB72["GDB 7.2+, Python 2.7/3.4+"]
        GEF2020["GEF 2020.03"] --> GDB74["GDB 7.4+, Python 2.7/3.4+"]
        GEF2022["GEF 2022.01"] --> GDB80["GDB 8.0+, Python 3.6+"]
        GEF2024["GEF 2024.09"] --> GDB100["GDB 10.0+, Python 3.10+"]
    end
    
    style GDB stroke-width:2px
    style Python stroke-width:2px
```

Sources: [docs/install.md:19-20](), [docs/compat.md:1-11](), [.python-version:1-2]()

You can verify your GDB's Python version with:

```bash
gdb -nx -ex 'pi print(sys.version)' -ex quit
```

The output should show Python 3.10 or higher.

### System Utilities

GEF uses common Unix utilities to extract information from binaries:

| Utility | Purpose |
|---------|---------|
| `file` | Determines file types |
| `readelf` | Displays information about ELF files |
| `nm` | Lists symbols from object files |
| `ps` | Reports current processes |
| `python3` | Python interpreter |

These utilities are included by default in most modern Linux distributions. You can install any missing tools using your distribution's package manager.

Sources: [docs/install.md:3-15]()

## Installation Methods

There are several ways to install GEF, depending on your preference and use case.

### Automated Installation (Recommended)

The quickest way to install GEF is through the automated installation script:

```mermaid
graph LR
    Start["Start"] --> Curl["Run curl command"]
    Start --> Wget["Run wget command"]
    Start --> GDB["Run Python command in GDB"]
    
    Curl --> |"bash -c \"$(curl -fsSL https://gef.blah.cat/sh)\""| Script["Installation Script"]
    Wget --> |"bash -c \"$(wget https://gef.blah.cat/sh -O -)\""| Script
    GDB --> |"pi import urllib.request as u, tempfile as t; g=t.NamedTemporaryFile..."| Script
    
    Script --> Config["Creates/modifies ~/.gdbinit"]
    Config --> Source["Adds source ~/.gdbinit-gef.py line"]
    Source --> Done["Installation Complete"]
    
    style Start stroke-width:2px
    style Done stroke-width:2px
```

#### Using curl:
```bash
bash -c "$(curl -fsSL https://gef.blah.cat/sh)"
```

#### Using wget:
```bash
bash -c "$(wget https://gef.blah.cat/sh -O -)"
```

#### From inside GDB:
```bash
gdb -q
(gdb) pi import urllib.request as u, tempfile as t; g=t.NamedTemporaryFile(suffix='-gef.py'); open(g.name, 'wb+').write(u.urlopen('https://tinyurl.com/gef-main').read()); gdb.execute('source %s' % g.name)
```

These commands will download GEF and add it to your GDB configuration automatically. The installation adds a line to your `~/.gdbinit` file that sources GEF:

```
source ~/.gdbinit-gef.py
```

Sources: [docs/install.md:56-84](), [README.md:19-38]()

### Manual Installation Using Git

If you want to contribute to GEF or need more control over the installation, you can clone the repository:

```bash
git clone https://github.com/hugsy/gef.git
echo source `pwd`/gef/gef.py >> ~/.gdbinit
```

This method allows you to track updates through Git and contribute changes back to the project.

Sources: [docs/install.md:99-106]()

### Verifying Installation

To verify that GEF is correctly installed, simply run GDB:

```bash
gdb -q
```

You should see the GEF banner and prompt instead of the standard GDB prompt:

```
gef➤  
```

You can also run basic GEF commands to verify functionality:

```bash
gdb -q
gef➤  gef help
```

Sources: [README.md:40-43]()

## Installing GEF-Extras

GEF-Extras is a community repository containing additional scripts and extensions for GEF.

```mermaid
graph TD
    GEF["GEF Core"] --> |"extends"| GEFSystem["GEF System"]
    GEFExtras["GEF-Extras Repository"] --> |"provides additional features"| GEFSystem
    
    subgraph "GEF-Extras Components"
        Scripts["Custom scripts/commands"]
        Structures["Custom data structures"]
        Architectures["Additional architectures"]
    end
    
    GEFExtras --> Scripts
    GEFExtras --> Structures
    GEFExtras --> Architectures
    
    style GEF stroke-width:2px
    style GEFExtras stroke-width:2px
```

### Installing GEF-Extras

#### Using the automated script:
```bash
bash -c "$(wget https://github.com/hugsy/gef/raw/main/scripts/gef-extras.sh -O -)"
```

#### Manual installation:
```bash
# Clone the repository
git clone --branch main https://github.com/hugsy/gef-extras.git

# Configure GEF to load custom scripts
gdb -ex 'gef config gef.extra_plugins_dir "/path/to/gef-extras/scripts"' -ex 'gef save' -ex quit

# Configure GEF to use custom structures
gdb -ex 'gef config pcustom.struct_path "/path/to/gef-extras/structs"' -ex 'gef save' -ex quit
```

Sources: [docs/install.md:109-138]()

## Configuration

GEF provides a comprehensive configuration system for customizing its behavior.

```mermaid
graph TD
    Start["Configuration System"] --> ConfigFile["~/.gef.rc file"]
    Start --> ConfigCommand["gef config command"]
    
    ConfigFile --> |"stores"| Settings["Configuration Settings"]
    ConfigCommand --> |"modifies"| Settings
    
    ConfigCommand --> List["gef config (list all settings)"]
    ConfigCommand --> Set["gef config section.setting value (change setting)"]
    ConfigCommand --> Save["gef save (save changes permanently)"]
    
    Settings --> |"affects"| GEFBehavior["GEF Runtime Behavior"]
    
    style Start stroke-width:2px
    style ConfigFile stroke-width:2px
    style ConfigCommand stroke-width:2px
```

### Configuration File

GEF stores its configuration in `~/.gef.rc`. If this file doesn't exist, GEF will use default settings. You can create a basic configuration file with default values using:

```bash
gdb -ex 'gef save' -ex quit
```

### Managing Configuration

The `gef config` command allows you to view and modify GEF settings:

1. **Viewing all settings**:
   ```
   gef➤  gef config
   ```

2. **Changing a setting**:
   ```
   gef➤  gef config section.setting value
   ```
   For example:
   ```
   gef➤  gef config context.enable True
   ```

3. **Saving configuration permanently**:
   ```
   gef➤  gef save
   ```

Configuration changes made with `gef config` are session-specific unless saved with `gef save`.

Sources: [docs/config.md:1-38]()

## Updating GEF

GEF includes a built-in update mechanism to keep it current without reinstalling:

```bash
python ~/.gdbinit-gef.py --update
```

This command will download the latest version of GEF from the main branch on GitHub. If GEF is already up to date, you'll see "No update" message.

Sources: [docs/install.md:87-97]()

## Uninstalling or Disabling GEF

### Temporarily Disabling GEF

To start GDB without loading GEF:

```bash
gdb -nx
```

The `-nx` flag prevents GDB from executing commands in the `~/.gdbinit` file.

### Permanently Disabling GEF

To disable GEF without removing it, edit your `~/.gdbinit` file and comment out or remove the line that sources GEF:

```bash
# Before:
source /path/to/gef.py

# After (commented out):
# source /path/to/gef.py
```

### Completely Removing GEF

Since GEF is a single Python file, removing it is straightforward:

1. Locate the GEF file referenced in your `~/.gdbinit`
2. Remove that file and the GEF configuration file:
   ```bash
   rm /path/to/gef.py ~/.gef.rc
   ```
3. Remove or comment out the GEF source line from `~/.gdbinit`

Sources: [docs/install.md:142-191]()

## Troubleshooting

### Common Installation Issues

1. **Python Version Error**: If GDB reports Python version issues, verify that GDB was compiled with Python 3.10+ support.

2. **Missing Dependencies**: If GEF commands fail due to missing utilities, install them using your package manager.

3. **Configuration Issues**: If GEF doesn't load correctly, check your `~/.gdbinit` file to ensure the path to GEF is correct.

4. **Permission Problems**: If installation fails due to permission issues, try using the `--user` flag when installing Python dependencies or use `sudo` when appropriate.

### Getting Help

If you encounter problems not covered here, you can:

- Visit the [GEF repository](https://github.com/hugsy/gef) for documentation and issues
- Join the Discord channel mentioned in the documentation for community support
- For bugs or feature requests, create an issue in the GitHub repository

Sources: [docs/index.md:75-85](), [README.md:79-90]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gef.py](gef.py)

</details>



This document provides an in-depth explanation of GEF's internal architecture and core subsystems. It covers the fundamental design patterns, class hierarchies, and initialization flows that power GEF's functionality.

For information about individual commands and their usage, see [Command Reference](#4). For details on extending GEF with custom functionality, see [Extension System](#6).

## System Overview

GEF operates as a Python extension to GDB, organizing functionality around several interconnected subsystems. The architecture follows a singleton pattern for the central `Gef` object, with modular subsystems for command handling, architecture abstraction, binary parsing, and memory management.

### High-Level Architecture

```mermaid
graph TB
    GDB["GDB Python API"]
    GefSingleton["Gef Singleton Object<br/>(gef)"]
    
    subgraph "Core Subsystems"
        Arch["gef.arch<br/>Architecture"]
        Memory["gef.memory<br/>Memory Maps"]
        Heap["gef.heap<br/>GefHeapManager"]
        UI["gef.ui<br/>GefUiManager"]
        Config["gef.config<br/>GefSettings"]
        Session["gef.session<br/>GefSessionManager"]
        Binary["gef.binary<br/>FileFormat/Elf"]
        Libc["gef.libc<br/>GefLibcManager"]
    end
    
    subgraph "Global Registries"
        RegCmds["__registered_commands__"]
        RegFuncs["__registered_functions__"]
        RegArchs["__registered_architectures__"]
        RegFormats["__registered_file_formats__"]
    end
    
    subgraph "Command Instances"
        Cmd1["ContextCommand"]
        Cmd2["HeapCommand"]
        Cmd3["VmmapCommand"]
        CmdN["... 50+ commands"]
    end
    
    GDB --> GefSingleton
    GefSingleton --> Arch
    GefSingleton --> Memory
    GefSingleton --> Heap
    GefSingleton --> UI
    GefSingleton --> Config
    GefSingleton --> Session
    GefSingleton --> Binary
    GefSingleton --> Libc
    
    RegCmds -.instantiated to.-> Cmd1
    RegCmds -.instantiated to.-> Cmd2
    RegCmds -.instantiated to.-> Cmd3
    RegCmds -.instantiated to.-> CmdN
    
    Cmd1 --> GefSingleton
    Cmd2 --> GefSingleton
    Cmd3 --> GefSingleton
```

**Sources:** [gef.py:1-200]()

### Initialization Flow

```mermaid
sequenceDiagram
    participant U as User
    participant GDB as GDB
    participant Main as __main__
    participant Gef as Gef()
    participant Evt as Event Handlers
    
    U->>GDB: source gef.py
    GDB->>Main: Execute module
    Main->>Main: Define classes with @register
    Main->>Main: Populate __registered_* globals
    Main->>Gef: gef = Gef()
    Gef->>Gef: gef.setup()
    Gef->>Gef: Initialize subsystems
    Gef->>Main: Instantiate commands
    Main->>Evt: Register event handlers
    Note over Evt: new_objfile_handler<br/>hook_stop_handler<br/>exit_handler
    Evt-->>GDB: Connect to gdb.events
    GDB-->>U: gef➤ prompt ready
```

**Sources:** [gef.py:108-181](), [gef.py:3687-3775]()

## Component Responsibilities

### Global Registries

GEF uses module-level sets and dictionaries to track registered components before instantiation:

| Registry | Type | Purpose |
|----------|------|---------|
| `__registered_commands__` | `set[Type[GenericCommand]]` | Command classes to instantiate |
| `__registered_functions__` | `set[Type[GenericFunction]]` | GDB convenience function classes |
| `__registered_architectures__` | `dict[Elf.Abi \| str, Type[Architecture]]` | Architecture implementations by ABI/name |
| `__registered_file_formats__` | `set[Type[FileFormat]]` | File format parsers (e.g., Elf) |

These registries are populated at module load time via the `@register` decorator and `__init_subclass__` hooks.

**Sources:** [gef.py:146-149](), [gef.py:4665-4684]()

### Decorator-Based Registration

```mermaid
graph LR
    ClassDef["@register<br/>class MyCommand(GenericCommand)"]
    Decorator["register() function"]
    Registry["__registered_commands__"]
    Instantiation["Gef.setup()"]
    Instance["MyCommand instance"]
    
    ClassDef -->|"decorator call"| Decorator
    Decorator -->|"add class"| Registry
    Registry -.->|"iterate at startup"| Instantiation
    Instantiation -->|"cls()"| Instance
```

The `@register` decorator performs validation and adds classes to the appropriate registry:

```python
def register(cls):
    if issubclass(cls, GenericCommand):
        __registered_commands__.add(cls)
    elif issubclass(cls, GenericFunction):
        __registered_functions__.add(cls)
```

**Sources:** [gef.py:4665-4684]()

### The Gef Singleton Structure

The `Gef` singleton object provides a unified interface to all subsystems through property accessors. Each subsystem is lazily initialized on first access:

```mermaid
classDiagram
    class Gef {
        +Architecture arch
        +GefMemoryManager memory
        +GefHeapManager heap
        +GefUiManager ui
        +GefSettings config
        +GefSessionManager session
        +FileFormat binary
        +GefLibcManager libc
        +setup()
        +reset_caches()
    }
    
    class Architecture {
        <<abstract>>
        +ptrsize: int
        +endianness: Endianness
        +register(name: str): int
        +is_call(insn: Instruction): bool
        +is_ret(insn: Instruction): bool
    }
    
    class GefMemoryManager {
        +maps: list~Section~
        +read(addr: int, length: int): bytes
        +write(addr: int, data: bytes)
    }
    
    class GefHeapManager {
        +main_arena: GlibcArena
        +malloc_alignment: int
        +find_main_arena_addr(): int
    }
    
    class GefSettings {
        +__getitem__(key: str): Any
        +__setitem__(key: str, value: GefSetting)
    }
    
    Gef --> Architecture
    Gef --> GefMemoryManager
    Gef --> GefHeapManager
    Gef --> GefSettings
```

**Sources:** The `Gef` class implementation is referenced throughout but the main class definition would be in the initialization section. See [gef.py:176-181]() for usage.

## Architecture Detection and Reset

Architecture detection occurs through multiple fallback mechanisms:

```mermaid
flowchart TD
    Start["reset_architecture(arch=None)"]
    
    ExplicitArch{"arch parameter<br/>provided?"}
    Start --> ExplicitArch
    
    ExplicitArch -->|Yes| LookupExplicit["arches[arch.lower()]()"]
    LookupExplicit --> SetArch1["gef.arch = instance<br/>gef.arch_reason = 'manually'"]
    SetArch1 --> Done
    
    ExplicitArch -->|No| ProcessRunning{"is_alive()?"}
    
    ProcessRunning -->|Yes| GetGdbArch["gdb_arch = gdb.selected_frame()<br/>.architecture().name()"]
    GetGdbArch --> CheckSupports["preciser_arch = find arch where<br/>supports_gdb_arch(gdb_arch)"]
    CheckSupports --> FoundPrecise{"Found?"}
    FoundPrecise -->|Yes| SetArch2["gef.arch = preciser_arch()<br/>gef.arch_reason = 'via GDB'"]
    SetArch2 --> Done
    
    FoundPrecise -->|No| CheckBinary
    ProcessRunning -->|No| CheckBinary
    
    CheckBinary{"gef.binary is Elf?"}
    CheckBinary -->|Yes| UseElf["gef.arch = arches[binary.e_machine]()<br/>gef.arch_reason = 'via ELF headers'"]
    UseElf --> Done
    
    CheckBinary -->|No| Warn["warn('Cannot guess architecture')"]
    Warn --> Done
    
    Done["Return"]
```

**Sources:** [gef.py:3839-3877]()

## Event Handler Integration

GEF integrates with GDB's event system to maintain state consistency:

```mermaid
graph TB
    subgraph "GDB Events"
        StopEvt["gdb.events.stop"]
        ContEvt["gdb.events.cont"]
        NewObjEvt["gdb.events.new_objfile"]
        ExitEvt["gdb.events.exited"]
        MemEvt["gdb.events.memory_changed"]
        RegEvt["gdb.events.register_changed"]
    end
    
    subgraph "GEF Event Handlers"
        StopHandler["hook_stop_handler()"]
        ContHandler["continue_handler()"]
        NewObjHandler["new_objfile_handler()"]
        ExitHandler["exit_handler()"]
        MemHandler["memchanged_handler()"]
        RegHandler["regchanged_handler()"]
    end
    
    subgraph "Actions"
        ResetCache["reset_all_caches()"]
        ShowContext["gdb.execute('context')"]
        LoadBinary["FileFormat.is_valid()<br/>instantiate binary"]
        ResetArch["reset_architecture()"]
        Cleanup["Close remote session<br/>Save breakpoints"]
    end
    
    StopEvt --> StopHandler
    ContEvt --> ContHandler
    NewObjEvt --> NewObjHandler
    ExitEvt --> ExitHandler
    MemEvt --> MemHandler
    RegEvt --> RegHandler
    
    StopHandler --> ResetCache
    StopHandler --> ShowContext
    
    NewObjHandler --> ResetCache
    NewObjHandler --> LoadBinary
    LoadBinary --> ResetArch
    
    ExitHandler --> ResetCache
    ExitHandler --> Cleanup
    
    MemHandler --> ResetCache
    RegHandler --> ResetCache
```

**Sources:** [gef.py:3687-3696](), [gef.py:3699-3731](), [gef.py:3734-3762](), [gef.py:3765-3774]()

### Cache Management

GEF implements aggressive caching with `@lru_cache()` decorators on expensive operations. The `reset_all_caches()` function invalidates all caches by iterating through module attributes and calling `cache_clear()` on any callable with that method:

```python
def reset_all_caches() -> None:
    for mod in dir(sys.modules["__main__"]):
        obj = getattr(sys.modules["__main__"], mod)
        if hasattr(obj, "cache_clear"):
            obj.cache_clear()
    gef.reset_caches()
```

**Sources:** [gef.py:154-164]()

## FileFormat and Binary Parsing

The binary parsing subsystem uses a polymorphic design with automatic format detection:

```mermaid
classDiagram
    class FileFormat {
        <<abstract>>
        +name: str
        +path: Path
        +entry_point: int
        +checksec: dict
        +sections: list
        +is_valid(path: Path)$ bool
        +__init_subclass__()
    }
    
    class Elf {
        +e_class: Elf.Class
        +e_machine: Elf.Abi
        +e_endianness: Endianness
        +e_entry: int
        +phdrs: list~Phdr~
        +shdrs: list~Shdr~
        +is_valid(path: Path)$ bool
        +checksec: dict
    }
    
    class Phdr {
        +p_type: Phdr.Type
        +p_flags: Phdr.Flags
        +p_offset: int
        +p_vaddr: int
        +p_filesz: int
    }
    
    class Shdr {
        +sh_name: int
        +sh_type: Shdr.Type
        +sh_flags: Shdr.Flags
        +sh_addr: int
        +sh_offset: int
        +name: str
    }
    
    FileFormat <|-- Elf
    Elf "1" --> "many" Phdr
    Elf "1" --> "many" Shdr
    
    FileFormat --> __registered_file_formats__
```

### Binary Loading Flow

When a new object file is loaded, GEF attempts to parse it:

```python
def new_objfile_handler(evt):
    reset_all_caches()
    path = evt.new_objfile.filename or progspace.filename
    target = pathlib.Path(path)
    
    # Find compatible parser
    FileFormatClasses = list(filter(
        lambda fmtcls: fmtcls.is_valid(target), 
        __registered_file_formats__
    ))
    GuessedClass = FileFormatClasses.pop() if len(FileFormatClasses) else Elf
    binary = GuessedClass(target)
    
    if not gef.binary:
        gef.binary = binary
        reset_architecture()
    else:
        gef.session.modules.append(binary)
```

**Sources:** [gef.py:3699-3731](), [gef.py:794-820](), [gef.py:822-1051]()

### ELF Structure Parsing

The `Elf` class parses ELF headers and structures directly:

| Offset | Field | ELF32 Size | ELF64 Size |
|--------|-------|------------|------------|
| 0x00 | `e_magic` | 4 bytes | 4 bytes |
| 0x04 | `e_class` | 1 byte | 1 byte |
| 0x05 | `e_endianness` | 1 byte | 1 byte |
| 0x10 | `e_type` | 2 bytes | 2 bytes |
| 0x12 | `e_machine` | 2 bytes | 2 bytes |
| 0x18 | `e_entry` | 4 bytes | 8 bytes |

**Sources:** [gef.py:894-950]()

## Permission and Section Management

GEF represents memory regions with the `Section` class and permissions with the `Permission` enum:

```mermaid
classDiagram
    class Permission {
        <<enumeration>>
        NONE = 0
        EXECUTE = 1
        WRITE = 2
        READ = 4
        ALL = 7
        +from_process_maps(perm_str: str)$ Permission
        +from_info_sections(*args: str)$ Permission
    }
    
    class Section {
        +page_start: int
        +page_end: int
        +offset: int
        +permission: Permission
        +inode: int
        +path: str
        +size: int
        +realpath: str
        +is_readable(): bool
        +is_writable(): bool
        +is_executable(): bool
    }
    
    class Address {
        +value: int
        +section: Section
        +info: Zone
        +valid: bool
        +is_in_text_segment(): bool
        +is_in_heap_segment(): bool
        +is_in_stack_segment(): bool
    }
    
    Section --> Permission
    Address --> Section
```

**Sources:** [gef.py:618-665](), [gef.py:668-771](), [gef.py:574-616]()

### Section Lookup

GEF provides multiple lookup functions for finding memory regions:

```mermaid
graph LR
    Addr["int address"]
    
    ProcLookup["process_lookup_address(addr)"]
    FileLookup["file_lookup_address(addr)"]
    Combined["lookup_address(addr)"]
    
    Addr --> ProcLookup
    Addr --> FileLookup
    Addr --> Combined
    
    ProcLookup -->|"iterate gef.memory.maps"| Section1["Section from /proc/pid/maps"]
    FileLookup -->|"iterate get_info_files()"| Zone1["Zone from 'info files'"]
    
    Combined --> ProcLookup
    Combined --> FileLookup
    Combined --> Address["Address(value, section, info)"]
```

**Sources:** [gef.py:3592-3607](), [gef.py:3652-3659](), [gef.py:3662-3671]()

## Instruction Representation

Instructions are represented as `Instruction` objects with architecture-agnostic properties:

```mermaid
classDiagram
    class Instruction {
        +address: int
        +location: str
        +mnemonic: str
        +operands: list~str~
        +opcodes: bytes
        +is_valid(): bool
        +size(): int
        +next(): Instruction
        +__format__(format_spec: str): str
    }
    
    class Architecture {
        <<abstract>>
        +is_call(insn: Instruction): bool
        +is_ret(insn: Instruction): bool
        +is_conditional_branch(insn: Instruction): bool
        +is_branch_taken(insn: Instruction): tuple
    }
    
    Architecture ..> Instruction : analyzes
```

Instructions are created via `gdb_disassemble()` which wraps GDB's disassembler:

```python
def gdb_disassemble(start_pc: int, **kwargs: int):
    frame = gdb.selected_frame()
    arch = frame.architecture()
    for insn in arch.disassemble(start_pc, **kwargs):
        address = insn["addr"]
        asm = insn["asm"].rstrip().split(None, 1)
        mnemo, operands = (asm[0], asm[1].split(",")) if len(asm) > 1 else (asm[0], [])
        opcodes = gef.memory.read(insn["addr"], insn["length"])
        yield Instruction(address, location, mnemo, operands, opcodes)
```

**Sources:** [gef.py:1242-1278](), [gef.py:2117-2146]()

## Helper Functions and Utilities

GEF provides numerous utility functions organized by category:

### Memory Operations

| Function | Purpose | Returns |
|----------|---------|---------|
| `dereference(addr)` | Read pointer value | `gdb.Value \| None` |
| `align_address(address)` | Mask to architecture width | `int` |
| `align_address_to_page(address)` | Align to page boundary | `int` |
| `parse_address(address)` | Parse string or expression | `int` |

**Sources:** [gef.py:4007-4025](), [gef.py:3936-3956]()

### Data Packing/Unpacking

Architecture-aware pack/unpack functions automatically use the current endianness:

```python
def p32(x: int, s: bool = False, e: Endianness | None = None) -> bytes:
    endian = e or gef.arch.endianness
    return struct.pack(f"{endian}I", x) if not s else struct.pack(f"{endian:s}i", x)
```

**Sources:** [gef.py:286-331]()

### Address Formatting

```mermaid
graph LR
    RawAddr["0x7ffff7a0d000"]
    FormatAddr["format_address(addr)"]
    FormatSpace["format_address_spaces(addr)"]
    
    RawAddr --> FormatAddr
    RawAddr --> FormatSpace
    
    FormatAddr -->|"64-bit"| F64["'0x00007ffff7a0d000'"]
    FormatAddr -->|"32-bit"| F32["'0xf7a0d000'"]
    
    FormatSpace -->|"left-justify"| FS1["'0x7ffff7a0d000  '"]
    FormatSpace -->|"right-justify"| FS2["'  0x7ffff7a0d000'"]
```

**Sources:** [gef.py:3918-3933]()

---

# Page: The Gef Singleton

# The Gef Singleton

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gef.py](gef.py)

</details>



## Purpose and Scope

This document explains the `Gef` singleton object, which serves as the central coordinator and access point for all GEF subsystems. The `gef` singleton provides unified access to architecture abstraction, memory management, heap analysis, UI state, configuration, session management, binary parsing, and GDB integration.

For information about specific subsystems accessed through the singleton, see:
- Architecture abstraction layer: [3.3](#3.3)
- Memory management: [3.6](#3.6)
- Command system: [3.2](#3.2)
- Binary file parsing: [3.4](#3.4)
- GDB event integration: [3.5](#3.5)

## Overview

The `gef` singleton is a global instance of the `Gef` class that acts as the central hub for all GEF functionality. It is instantiated during GEF initialization and provides a single, consistent interface to access all subsystems without passing multiple objects between functions.

Sources: [gef.py:167-181]()

## Singleton Structure

```mermaid
graph TB
    subgraph "Global Namespace"
        GEF_SINGLETON["gef (Gef instance)"]
    end
    
    subgraph "Subsystem Access Points"
        ARCH["gef.arch<br/>Architecture"]
        MEMORY["gef.memory<br/>GefMemoryManager"]
        HEAP["gef.heap<br/>GefHeapManager"]
        UI["gef.ui<br/>GefUiManager"]
        CONFIG["gef.config<br/>GefSettingsManager"]
        SESSION["gef.session<br/>GefSessionManager"]
        BINARY["gef.binary<br/>FileFormat (Elf)"]
        LIBC["gef.libc<br/>GefLibcManager"]
        GDB["gef.gdb<br/>GefCommand"]
    end
    
    GEF_SINGLETON --> ARCH
    GEF_SINGLETON --> MEMORY
    GEF_SINGLETON --> HEAP
    GEF_SINGLETON --> UI
    GEF_SINGLETON --> CONFIG
    GEF_SINGLETON --> SESSION
    GEF_SINGLETON --> BINARY
    GEF_SINGLETON --> LIBC
    GEF_SINGLETON --> GDB
    
    ARCH -.-> ARCH_IMPL["Architecture implementations<br/>(X86, ARM, MIPS, etc.)"]
    MEMORY -.-> MAPS["gef.memory.maps<br/>List[Section]"]
    HEAP -.-> ARENA["gef.heap.main_arena<br/>GlibcArena"]
    SESSION -.-> STATE["Session state<br/>(pid, remote, modules, etc.)"]
```

Sources: [gef.py:167-181](), [gef.py:286-331]()

## Core Subsystems

### Architecture (`gef.arch`)

The `gef.arch` attribute provides access to the current architecture abstraction layer. This is an instance of an `Architecture` subclass (e.g., `X86_64`, `ARM`, `MIPS`) that provides architecture-specific functionality.

**Key Properties and Methods:**
| Member | Type | Description |
|--------|------|-------------|
| `arch` | `str` | Architecture name (e.g., "X86", "ARM") |
| `mode` | `str` | Architecture mode (e.g., "64", "32") |
| `ptrsize` | `int` | Size of pointers in bytes |
| `endianness` | `Endianness` | Byte order (LITTLE_ENDIAN or BIG_ENDIAN) |
| `pc` | `int` | Program counter register value |
| `sp` | `int` | Stack pointer register value |
| `fp` | `int` | Frame pointer register value |
| `register(name)` | Method | Read a register value by name |

**Usage Example:**
```python
# Access architecture properties
if gef.arch.ptrsize == 8:
    # 64-bit architecture
    pass

# Read register values
pc_value = gef.arch.pc
rax_value = gef.arch.register("$rax")

# Check endianness
if gef.arch.endianness == Endianness.LITTLE_ENDIAN:
    pass
```

Sources: [gef.py:2352-2492](), [gef.py:2911-3093]()

### Memory Manager (`gef.memory`)

The `gef.memory` subsystem provides access to process memory operations and memory mapping information.

**Key Properties and Methods:**
| Member | Type | Description |
|--------|------|-------------|
| `maps` | `list[Section]` | List of memory sections/mappings |
| `read(addr, length)` | Method | Read raw bytes from memory |
| `write(addr, data, length)` | Method | Write bytes to memory |
| `read_integer(addr)` | Method | Read pointer-sized integer |
| `read_cstring(addr)` | Method | Read null-terminated string |
| `read_ascii_string(addr)` | Method | Read ASCII string |

**Usage Example:**
```python
# Iterate through memory mappings
for section in gef.memory.maps:
    if section.is_executable():
        print(f"Executable section: {section.path}")

# Read memory
data = gef.memory.read(address, 16)
ptr_value = gef.memory.read_integer(address)
string = gef.memory.read_cstring(string_addr)
```

Sources: [gef.py:668-771](), [gef.py:3592-3607]()

### Heap Manager (`gef.heap`)

The `gef.heap` subsystem provides GlibC heap analysis capabilities.

**Key Properties:**
| Member | Type | Description |
|--------|------|-------------|
| `main_arena` | `GlibcArena` | Main heap arena |
| `base_address` | `int` | Base address of heap segment |
| `malloc_alignment` | `int` | Alignment for malloc allocations |

**Heap Structure Classes:**

```mermaid
classDiagram
    class GlibcArena {
        +int address
        +int top
        +int last_remainder
        +Array fastbinsY
        +Array bins
        +int next
        +fastbin(i) GlibcFastChunk
        +bin(i) tuple
        +is_main_arena() bool
        +heap_addr() int
    }
    
    class GlibcChunk {
        +int base_address
        +int data_address
        +int size
        +ChunkFlags flags
        +int fd
        +int bk
        +is_used() bool
        +get_next_chunk() GlibcChunk
    }
    
    class GlibcFastChunk {
        +int fd
        +protect_ptr(pos, pointer) int
        +reveal_ptr(pointer) int
    }
    
    class GlibcTcacheChunk {
    }
    
    class GlibcHeapInfo {
        +int address
        +int ar_ptr
        +int prev
        +int size
        +int heap_start
        +int heap_end
    }
    
    GlibcChunk <|-- GlibcFastChunk
    GlibcFastChunk <|-- GlibcTcacheChunk
    GlibcArena --> GlibcChunk : manages
    GlibcArena --> GlibcHeapInfo : uses
```

Sources: [gef.py:1285-1370](), [gef.py:1372-1588](), [gef.py:1590-1797]()

### UI Manager (`gef.ui`)

The `gef.ui` subsystem manages GEF's user interface state and output buffering.

**Key Properties:**
| Member | Type | Description |
|--------|------|-------------|
| `stream_buffer` | `StringIO` | Output buffer for buffered printing |
| `redirect_fd` | `TextIOWrapper` | File descriptor for output redirection |
| `context_hidden` | `bool` | Whether context display is hidden |
| `highlight_table` | `dict` | Mapping of patterns to colors for highlighting |
| `context_messages` | `list` | Messages to display in next context |

**Usage Example:**
```python
# Hide context pane temporarily
gef.ui.context_hidden = True

# Add highlight rule
gef.ui.highlight_table["0x[0-9a-f]+"] = "green"

# Push message to context
push_context_message("warn", "Potential vulnerability detected")
```

Sources: [gef.py:219-227](), [gef.py:240-270](), [gef.py:1868-1874]()

### Configuration (`gef.config`)

The `gef.config` subsystem provides access to GEF settings and configuration values. It acts as a dictionary-like interface to `GefSetting` objects.

**Key Operations:**
| Operation | Description |
|-----------|-------------|
| `gef.config[key]` | Get setting value |
| `gef.config[key] = value` | Set setting value |
| `key in gef.config` | Check if setting exists |
| `gef.config.keys()` | Iterate setting names |

**Common Settings:**
- `gef.debug` - Enable debug output
- `gef.buffer` - Buffer output until command completion
- `gef.disable_color` - Disable colored output
- `context.redirect` - Redirect context output to TTY
- `theme.address_code` - Color for code addresses
- `theme.address_stack` - Color for stack addresses
- `theme.address_heap` - Color for heap addresses

Sources: [gef.py:562-571](), [gef.py:4073-4081]()

### Session Manager (`gef.session`)

The `gef.session` subsystem maintains runtime state for the current debugging session.

**Key Properties:**
| Member | Type | Description |
|--------|------|-------------|
| `pid` | `int` | Process ID of debuggee |
| `file` | `pathlib.Path` | Path to debugged executable |
| `remote` | `GefRemoteSessionManager` | Remote debugging session info |
| `qemu_mode` | `bool` | Whether debugging under QEMU |
| `pagesize` | `int` | System page size |
| `canary` | `tuple[int, int]` | Stack canary value and location |
| `os` | `str` | Operating system name |
| `modules` | `list[FileFormat]` | Loaded shared libraries |
| `pie_breakpoints` | `dict` | PIE virtual breakpoints |
| `pie_counter` | `int` | Counter for PIE breakpoints |
| `constants` | `dict` | System constants (e.g., readelf path) |

**Heap Analysis State:**
| Member | Type | Description |
|--------|------|-------------|
| `heap_allocated_chunks` | `list[tuple[int, int]]` | Currently allocated chunks |
| `heap_freed_chunks` | `list[tuple[int, int]]` | Recently freed chunks |
| `heap_uaf_watchpoints` | `list[UafWatchpoint]` | Use-after-free watchpoints |

Sources: [gef.py:3540-3545](), [gef.py:4095-4102]()

### Binary (`gef.binary`)

The `gef.binary` attribute holds the main executable's file format object, typically an `Elf` instance.

**Key Properties:**
| Member | Type | Description |
|--------|------|-------------|
| `path` | `pathlib.Path` | Path to binary file |
| `entry_point` | `int` | Entry point address |
| `checksec` | `dict[str, bool]` | Security features (PIE, NX, Canary, etc.) |
| `e_machine` | `Elf.Abi` | Machine type (X86_64, ARM, etc.) |
| `e_class` | `Elf.Class` | ELF class (32-bit or 64-bit) |
| `phdrs` | `list[Phdr]` | Program headers |
| `shdrs` | `list[Shdr]` | Section headers |

**Usage Example:**
```python
# Check security features
if gef.binary and gef.binary.checksec["PIE"]:
    print("Binary is position independent")

# Get entry point
entry = gef.binary.entry_point if gef.binary else None
```

Sources: [gef.py:794-820](), [gef.py:822-1051](), [gef.py:2718-2723]()

### LibC Manager (`gef.libc`)

The `gef.libc` subsystem provides information about the loaded LibC library.

**Key Properties:**
| Member | Type | Description |
|--------|------|-------------|
| `version` | `tuple[int, ...]` | LibC version (e.g., `(2, 31)`) |
| `path` | `pathlib.Path` | Path to LibC binary |

**Usage Example:**
```python
# Check LibC version for compatibility
if gef.libc.version and gef.libc.version >= (2, 32):
    # Use tcache pointer protection features
    pass
```

Sources: [gef.py:1289-1314](), [gef.py:1802-1820](), [gef.py:1825-1827]()

### GDB Integration (`gef.gdb`)

The `gef.gdb` subsystem manages GEF's integration with GDB, including command registration and context pane management.

**Key Methods:**
| Method | Description |
|--------|-------------|
| `add_context_pane(name, display_fn, title_fn, condition)` | Register custom context pane |
| `add_context_layout_mapping(name, ...)` | Add context layout mapping |
| `loaded_command_names` | List of loaded command names |

Sources: [gef.py:4616-4639]()

## Initialization and Lifecycle

### Singleton Instantiation

The `gef` singleton is created during GEF initialization through the `reset()` function:

```mermaid
sequenceDiagram
    participant GDB
    participant GEF_Script as gef.py
    participant Reset as reset()
    participant Gef_Class as Gef()
    participant Setup as gef.setup()
    
    GDB->>GEF_Script: source gef.py
    GEF_Script->>Reset: Call reset()
    Reset->>Gef_Class: gef = Gef()
    Gef_Class-->>Reset: Return instance
    Reset->>Setup: gef.setup()
    Setup->>Setup: Initialize subsystems
    Setup->>Setup: Register commands
    Setup->>Setup: Set up GDB hooks
    Setup-->>Reset: Complete
    Reset-->>GEF_Script: gef singleton ready
```

Sources: [gef.py:167-181]()

### Reset Mechanism

The `reset()` function provides a mechanism to reinitialize GEF while preserving the architecture state:

**Reset Process:**
1. Clear all caches via `reset_all_caches()`
2. Preserve existing `gef.arch` reference
3. Delete old `gef` singleton
4. Create new `Gef()` instance
5. Call `gef.setup()` to reinitialize
6. Restore architecture if available

Sources: [gef.py:154-164](), [gef.py:167-181]()

### Cache Management

The singleton provides cache management through `reset_all_caches()`:

```python
def reset_all_caches() -> None:
    """Free all caches. If an object is cached, it will have a callable attribute 
    `cache_clear` which will be invoked to purge the function cache."""
    for mod in dir(sys.modules["__main__"]):
        obj = getattr(sys.modules["__main__"], mod)
        if hasattr(obj, "cache_clear"):
            obj.cache_clear()
    
    gef.reset_caches()
    return
```

This function:
- Clears all `@lru_cache()` decorated functions
- Calls `gef.reset_caches()` to clear subsystem caches
- Invoked on memory changes, register changes, and stop events

Sources: [gef.py:154-164](), [gef.py:2420-2422]()

## Accessing the Singleton

### Direct Access Pattern

The `gef` singleton is accessed directly as a global variable throughout the codebase:

```python
# Architecture information
ptrsize = gef.arch.ptrsize
is_64bit = gef.arch.ptrsize == 8

# Memory operations
data = gef.memory.read(address, 16)
sections = gef.memory.maps

# Configuration
debug_mode = gef.config["gef.debug"]
gef.config["context.nb_lines_code"] = 10

# Session state
pid = gef.session.pid
is_remote = gef.session.remote is not None

# Binary analysis
if gef.binary:
    pie_enabled = gef.binary.checksec["PIE"]
```

Sources: [gef.py:286-331](), [gef.py:574-616]()

### Deprecated Access Functions

Legacy helper functions exist for backward compatibility but are deprecated:

| Deprecated Function | Replacement |
|---------------------|-------------|
| `get_arch()` | `gef.arch` |
| `get_entry_point()` | `gef.binary.entry_point` |
| `get_process_maps()` | `gef.memory.maps` |
| `get_register(name)` | `gef.arch.register(name)` |
| `get_gef_setting(name)` | `gef.config[name]` |
| `set_gef_setting(name, value)` | `gef.config[name] = value` |
| `get_pid()` | `gef.session.pid` |
| `get_os()` | `gef.session.os` |
| `get_glibc_arena()` | `gef.heap.main_arena` |

Sources: [gef.py:2260-2286](), [gef.py:2288-2291](), [gef.py:4063-4122]()

## Singleton Access from Extensions

Custom commands and extensions access the singleton in the same way as core code:

```python
from typing import Any

class MyCustomCommand(GenericCommand):
    _cmdline_ = "mycommand"
    _syntax_ = "mycommand"
    
    def do_invoke(self, argv: list[str]) -> None:
        # Access architecture
        if gef.arch.ptrsize == 8:
            gef_print("Running on 64-bit")
        
        # Access configuration
        my_setting = self["my_setting"]
        
        # Access memory
        for section in gef.memory.maps:
            if section.is_executable():
                gef_print(f"Code section: {section.path}")
        
        # Access heap
        if gef.heap.main_arena:
            gef_print(f"Main arena: {gef.heap.main_arena}")
```

Sources: [gef.py:4686-4822]()

## Benefits of the Singleton Pattern

The `Gef` singleton provides several architectural benefits:

1. **Unified Access Point**: Single global reference eliminates need to pass manager objects between functions
2. **State Coordination**: Centralized state management ensures consistency across subsystems
3. **Lazy Initialization**: Subsystems can be initialized on-demand when first accessed
4. **Cache Management**: Centralized cache clearing on state changes (memory modifications, register updates)
5. **Configuration Centralization**: All settings accessible through single interface
6. **Session Isolation**: Clean separation between debugging sessions through `reset()`

Sources: [gef.py:167-181](), [gef.py:3687-3696]()

---

# Page: Command System

# Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [gef.py](gef.py)
- [scripts/gef-extras.sh](scripts/gef-extras.sh)
- [scripts/generate-api-docs.sh](scripts/generate-api-docs.sh)

</details>



This document explains GEF's command system architecture, detailing how commands are registered, structured, and executed within the GDB environment. GEF's command system provides a framework for implementing debugger commands that extend GDB's functionality. For information about implementing custom commands, see [Creating Custom Commands](#5.2).

## Overview

The command system in GEF is built around a class-based architecture where each command inherits from a base class and is registered through a decorator pattern. This design provides uniformity in how commands behave while allowing for command-specific implementations.

```mermaid
graph TD
    subgraph "Command System Core Components"
        GenericCommand["GenericCommand Base Class"]
        RegisterDecorator["register Decorator"]
        CommandRegistry["Command Registry<br>__registered_commands__"]
    end
    
    RegisterDecorator -->|"Registers"| GenericCommand
    RegisterDecorator -->|"Adds to"| CommandRegistry
    GenericCommand -->|"Stored in"| CommandRegistry
    
    subgraph "GDB Integration"
        GDB["GDB Python API"]
        GDB <-->|"Command execution"| GenericCommand
    end
```

Sources: [gef.py:146-147]()

## Command Registration Process

When GEF initializes, it registers commands with GDB through a registration system. The core of this system is:

1. The `__registered_commands__` global set that stores command class references
2. The `register` decorator that adds command classes to this set
3. A command initialization process that creates instances of these classes

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Decorator as "register Decorator"
    participant Registry as "Command Registry"
    participant GDB as "GDB Command System"
    
    Dev->>Decorator: "Define command class with @register"
    Decorator->>Registry: "Add to __registered_commands__"
    Note over Registry: "During GEF initialization"
    Registry->>GDB: "Register each command with GDB"
    GDB-->>Registry: "Command registered successfully"
```

Sources: [gef.py:146]()

## Command Base Class

All commands in GEF inherit from the `GenericCommand` base class, which provides common functionality:

- Command registration with GDB
- Argument parsing
- Help text generation
- Common utilities for commands

Key methods in `GenericCommand` include:
- `__init__`: Initializes the command and registers it with GDB
- `invoke`: Called when the command is executed
- `do_invoke`: Implemented by subclasses with command-specific logic
- Various helper methods for memory access, disassembly, etc.

```mermaid
classDiagram
    class GenericCommand {
        +string _cmdline_
        +string _syntax_
        +string _example_
        +__init__()
        +invoke(args, from_tty)
        +do_invoke(args)
        +usage()
        +help()
    }
    
    GenericCommand <|-- MemoryCommand
    GenericCommand <|-- HeapCommand
    GenericCommand <|-- ConfigCommand
    GenericCommand <|-- ContextCommand
    
    class MemoryCommand {
        +do_invoke(args)
    }
    
    class HeapCommand {
        +do_invoke(args)
    }
    
    class ConfigCommand {
        +do_invoke(args)
    }
    
    class ContextCommand {
        +do_invoke(args)
    }
```

Sources: [gef.py:146-150]()

## Command Categories

GEF commands are organized into functional categories:

1. **Memory Commands**: For examining and manipulating memory
   - `vmmap`: Display memory layout
   - `hexdump`: Display memory content
   - `xinfo`: Get information about an address
   - `search`: Search memory for patterns

2. **Heap Commands**: For analyzing heap structures
   - `heap`: Heap analysis commands
   - `heap-analysis-helper`: Identify heap-related vulnerabilities

3. **Debugging Commands**: For enhanced debugging operations
   - `trace-run`: Trace program execution
   - `pattern`: Generate and search for cyclic patterns
   - `pie`: Support for Position Independent Executables

4. **Configuration Commands**: For customizing GEF behavior
   - `gef config`: Manage GEF settings
   - `theme`: Customize GEF appearance
   - `context`: Configure context display

Sources: [gef.py:1-2000]()

## Command Execution Flow

When a GEF command is executed, it follows this flow:

```mermaid
graph TD
    Start["User enters command"] --> GDB["GDB receives command"]
    GDB --> Lookup["GDB looks up command handler"]
    Lookup --> Invoke["GEF command invoke() called"]
    Invoke --> Parse["Parse arguments"]
    Parse --> Check["Check command prerequisites"]
    Check -->|"Prerequisites met"| Execute["Call do_invoke()"]
    Check -->|"Prerequisites not met"| Error["Show error message"]
    Execute --> Output["Format and display output"]
    Error --> End["End command execution"]
    Output --> End
```

Sources: [gef.py:500-502]()

## Command Arguments Parsing

GEF provides a standardized way to parse command arguments using the `parse_arguments` decorator:

```mermaid
graph LR
    subgraph "Command Arguments Parsing"
        Command["Command Input"] --> Parser["ArgumentParser"]
        Parser --> Required["Required Arguments"]
        Parser --> Optional["Optional Arguments"]
        Required --> Validation["Argument Validation"]
        Optional --> Validation
        Validation --> Execution["Command Execution"]
    end
```

The `parse_arguments` decorator:
1. Creates an `argparse.ArgumentParser` instance for each command
2. Defines required and optional arguments
3. Handles argument type conversion
4. Validates argument values
5. Passes parsed arguments to the command's `do_invoke` method

Sources: [gef.py:448-503]()

## Adding Custom Commands

To add a new command to GEF:

1. Create a new class inheriting from `GenericCommand`
2. Use the `@register` decorator
3. Define command attributes (`_cmdline_`, `_syntax_`, `_example_`)
4. Implement the `do_invoke` method

Example structure:

```python
@register
class MyCustomCommand(GenericCommand):
    """My custom command documentation."""
    
    _cmdline_ = "my-command"
    _syntax_ = "my-command [options]"
    _example_ = "my-command --option value"
    
    def do_invoke(self, args):
        # Command implementation here
        return
```

Sources: [gef.py:146-147]()

## Command Aliases

GEF supports command aliases, which allow a command to be invoked using alternative names. Aliases are stored in the `__aliases__` dictionary that maps alias names to command instances.

```mermaid
graph LR
    subgraph "Command Aliases System"
        Alias1["Alias: xd"] --> Command1["Command: hexdump"]
        Alias2["Alias: telescope"] --> Command2["Command: dereference"]
        Alias3["Alias: dt"] --> Command3["Command: pcustom"]
    end
```

Aliases can be created in two ways:
1. By command authors in their command definition
2. By users through the `alias` command

Sources: [gef.py:146-148]()

## Command Type Safety

GEF implements type checking mechanisms for commands through:

1. Return type annotations
2. Input argument validation
3. Error handling for invalid inputs

This ensures that commands operate correctly and fail gracefully when provided with invalid input.

## Relationship to Other Systems

The Command System interacts with other GEF subsystems:

```mermaid
graph TD
    subgraph "GEF Core Systems"
        CommandSystem["Command System"]
        ArchSystem["Architecture System"]
        MemorySystem["Memory System"]
        ContextSystem["Context System"]
    end
    
    CommandSystem -->|"Uses"| ArchSystem
    CommandSystem -->|"Uses"| MemorySystem
    CommandSystem -->|"Controls"| ContextSystem
    
    subgraph "GDB Environment"
        GDB["GDB Python API"]
        Inferior["Debugged Process"]
    end
    
    CommandSystem -->|"Interfaces with"| GDB
    GDB -->|"Controls"| Inferior
```

Sources: [gef.py:1-100]()

## Summary

The Command System is a central component of GEF that:

1. Provides a framework for organizing and implementing debugger commands
2. Uses object-oriented design principles to promote code reuse
3. Implements standardized argument parsing and validation
4. Enables seamless integration with GDB
5. Supports command categorization and aliasing

Understanding this architecture is essential for both using GEF effectively and for extending it with custom commands.

---

# Page: Architecture Abstraction Layer

# Architecture Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [gef.py](gef.py)
- [scripts/gef-extras.sh](scripts/gef-extras.sh)
- [scripts/generate-api-docs.sh](scripts/generate-api-docs.sh)

</details>



GEF's architecture abstraction layer provides a uniform interface for working with multiple CPU architectures. By centralizing architecture-specific logic into dedicated classes that inherit from the `Architecture` base class, GEF commands can operate consistently across x86, ARM, MIPS, PowerPC, SPARC, and RISC-V without requiring architecture-specific code in each command.

This page documents the `Architecture` class hierarchy, the registration and detection mechanisms, and the core services provided by the abstraction layer.

## Architecture Base Class

The `Architecture` class is an abstract base class that defines the interface all architecture implementations must provide. Each architecture class inherits from `Architecture` and implements architecture-specific behavior for registers, instructions, calling conventions, and memory operations.

**Architecture Base Class Interface**

```mermaid
classDiagram
    class Architecture {
        <<abstract>>
        +arch: str
        +mode: str
        +all_registers: list~str~
        +instruction_length: int
        +ptrsize: int
        +endianness: Endianness
        +pc: int
        +sp: int
        +fp: int
        +flag_register: str
        +flags_table: dict
        +return_register: str
        +function_parameters: list~str~
        +syscall_register: str
        +syscall_instructions: list~str~
        +nop_insn: bytes
        +mprotect_asm(addr, size, perm)
        +is_call(insn)
        +is_ret(insn)
        +is_conditional_branch(insn)
        +is_branch_taken(insn)
        +get_ith_parameter(i, in_func)
        +get_ra(insn, frame)
        +canary_address()
        +reset_caches()
        +register(cls, to_register)*
        +supports_gdb_arch(gdb_arch)*
    }
    
    Architecture <|-- X86
    Architecture <|-- ARM
    Architecture <|-- AARCH64
    Architecture <|-- MIPS
    Architecture <|-- MIPS64
    Architecture <|-- PowerPC
    Architecture <|-- PowerPC64
    Architecture <|-- SPARC
    Architecture <|-- SPARC64
    Architecture <|-- RISCV
    
    X86 <|-- X86_64
    ARM <|-- ARMV4
    ARM <|-- ARMV5
    ARM <|-- ARMV6
    ARM <|-- ARMV7
```

Sources: [gef.py:148]()

## Supported Architectures

GEF provides implementations for the following CPU architectures, each mapped to its corresponding `Elf.Abi` identifier:

| Architecture Class | `Elf.Abi` Value | Hex | Description |
|-------------------|----------------|-----|-------------|
| `X86` | `X86_32` | 0x03 | Intel/AMD 32-bit |
| `X86_64` | `X86_64` | 0x3e | Intel/AMD 64-bit |
| `ARM` | `ARM` | 0x28 | ARM 32-bit (v4, v5, v6, v7) |
| `AARCH64` | `AARCH64` | 0xb7 | ARM 64-bit (ARMv8) |
| `MIPS` | `MIPS` | 0x08 | MIPS 32-bit |
| `MIPS64` | `MIPS` | 0x08 | MIPS 64-bit |
| `PowerPC` | `POWERPC` | 0x14 | PowerPC 32-bit |
| `PowerPC64` | `POWERPC64` | 0x15 | PowerPC 64-bit |
| `SPARC` | `SPARC` | 0x02 | SPARC 32-bit |
| `SPARC64` | `SPARC64` | 0x2b | SPARC 64-bit (v9) |
| `RISCV` | `RISCV` | 0xf3 | RISC-V |

Sources: [gef.py:835-848](), [gef.py:1-29]()

## Architecture Registration

GEF maintains a global dictionary `__registered_architectures__` that maps `Elf.Abi` values and GDB architecture strings to `Architecture` class implementations. Each architecture class uses the `@register_architecture` decorator or calls `Architecture.register()` during module initialization to add itself to this registry.

**Architecture Registration Flow**

```mermaid
flowchart LR
    subgraph "Global Registry"
        DICT["__registered_architectures__<br/>dict[Elf.Abi | str, Type[Architecture]]"]
    end
    
    subgraph "Architecture Classes"
        X86["class X86(Architecture)"]
        X86_64["class X86_64(X86)"]
        ARM["class ARM(Architecture)"]
        AARCH64["class AARCH64(Architecture)"]
        MIPS["class MIPS(Architecture)"]
        PPC["class PowerPC(Architecture)"]
        SPARC["class SPARC(Architecture)"]
        RISCV["class RISCV(Architecture)"]
    end
    
    subgraph "Registration Keys"
        KEYS["Elf.Abi.X86_32<br/>Elf.Abi.X86_64<br/>Elf.Abi.ARM<br/>Elf.Abi.AARCH64<br/>Elf.Abi.MIPS<br/>Elf.Abi.POWERPC<br/>Elf.Abi.SPARC<br/>Elf.Abi.RISCV<br/>GDB arch strings"]
    end
    
    X86 -->|"register()"| DICT
    X86_64 -->|"register()"| DICT
    ARM -->|"register()"| DICT
    AARCH64 -->|"register()"| DICT
    MIPS -->|"register()"| DICT
    PPC -->|"register()"| DICT
    SPARC -->|"register()"| DICT
    RISCV -->|"register()"| DICT
    
    KEYS -.->|"lookup key"| DICT
```

The `Architecture.register()` classmethod adds the architecture to `__registered_architectures__` using one or more keys. Architecture classes can register under multiple keys (e.g., both `Elf.Abi` and GDB architecture string).

Sources: [gef.py:148]()

## Core Architecture Services

The `Architecture` class provides five categories of services that each architecture implementation must support:

**Architecture Services Overview**

| Service Category | Key Properties/Methods | Purpose |
|-----------------|----------------------|---------|
| **Register Access** | `all_registers`, `pc`, `sp`, `fp`, `return_register`, `syscall_register` | Access CPU registers via property-based interface |
| **Instruction Analysis** | `is_call()`, `is_ret()`, `is_conditional_branch()`, `is_branch_taken()` | Analyze instruction semantics |
| **Calling Convention** | `function_parameters`, `get_ith_parameter()`, `get_ra()` | Extract function arguments and return addresses |
| **Flag Handling** | `flag_register`, `flags_table`, `flag_register_to_human()` | Decode CPU status flags |
| **Code Generation** | `nop_insn`, `mprotect_asm()`, `syscall_instructions` | Generate architecture-specific assembly |

**Architecture Service Implementation Pattern**

```mermaid
flowchart TD
    subgraph "GEF Command Layer"
        CMD1["context command"]
        CMD2["registers command"]
        CMD3["dereference command"]
        CMD4["checksec command"]
    end
    
    subgraph "Architecture API"
        ARCH["gef.arch<br/>(Architecture instance)"]
    end
    
    subgraph "Service Categories"
        REG["Register Access<br/>gef.arch.pc<br/>gef.arch.sp<br/>gef.arch.all_registers"]
        INSN["Instruction Analysis<br/>gef.arch.is_call(insn)<br/>gef.arch.is_ret(insn)"]
        CALL["Calling Convention<br/>gef.arch.get_ith_parameter(i)<br/>gef.arch.function_parameters"]
        FLAG["Flag Handling<br/>gef.arch.flag_register<br/>gef.arch.flags_table"]
        CODE["Code Generation<br/>gef.arch.mprotect_asm()<br/>gef.arch.nop_insn"]
    end
    
    CMD1 --> ARCH
    CMD2 --> ARCH
    CMD3 --> ARCH
    CMD4 --> ARCH
    
    ARCH --> REG
    ARCH --> INSN
    ARCH --> CALL
    ARCH --> FLAG
    ARCH --> CODE
```

Commands access architecture services through the global `gef.arch` singleton, which holds the currently active `Architecture` instance.

Sources: [gef.py:148]()

## Endianness Handling

Each `Architecture` instance has an `endianness` property that specifies its byte order. GEF provides the `Endianness` enum and global pack/unpack functions that respect the current architecture's endianness.

**Endianness Enum and Pack/Unpack Functions**

```mermaid
classDiagram
    class Endianness {
        <<enum>>
        LITTLE_ENDIAN = 1
        BIG_ENDIAN = 2
        +__str__() str
        +__repr__() str
        +__int__() int
    }
    
    class Architecture {
        +endianness: Endianness
    }
    
    class PackFunctions {
        +p8(x, s, e)
        +p16(x, s, e)
        +p32(x, s, e)
        +p64(x, s, e)
    }
    
    class UnpackFunctions {
        +u8(x, s, e)
        +u16(x, s, e)
        +u32(x, s, e)
        +u64(x, s, e)
    }
    
    Architecture --> Endianness
    PackFunctions ..> Endianness : uses
    PackFunctions ..> Architecture : defaults to gef.arch.endianness
    UnpackFunctions ..> Endianness : uses
    UnpackFunctions ..> Architecture : defaults to gef.arch.endianness
```

The pack/unpack functions accept an optional `e` parameter to specify endianness. If not provided, they default to `gef.arch.endianness`. The `Endianness` enum's `__str__()` method returns `"<"` for little-endian and `">"` for big-endian, compatible with Python's `struct` module format strings.

**Example Usage:**
```python
# Pack using current architecture's endianness
packed = p32(0x41424344)

# Pack with explicit endianness
packed = p32(0x41424344, e=Endianness.BIG_ENDIAN)

# Unpack respecting current architecture
value = u64(data)
```

Sources: [gef.py:776-788](), [gef.py:286-331]()

## Architecture Detection

GEF detects the target architecture using two primary methods: parsing the `e_machine` field from the ELF header, and querying GDB's architecture string via `gdb.selected_frame().architecture().name()`. The detection system tries multiple approaches to handle edge cases like remote debugging or stripped binaries.

**Architecture Detection Process**

```mermaid
flowchart TD
    START["new_objfile_handler()"] --> PARSE["Parse Binary with FileFormat"]
    PARSE --> ELF{"Is Elf?"}
    
    ELF -->|"Yes"| EMACHINE["Read elf.e_machine<br/>(Elf.Abi enum)"]
    ELF -->|"No"| GDBARCH["Query gdb.selected_frame()<br/>.architecture().name()"]
    
    EMACHINE --> LOOKUP1["Lookup in<br/>__registered_architectures__<br/>by Elf.Abi"]
    GDBARCH --> LOOKUP2["Lookup in<br/>__registered_architectures__<br/>by GDB arch string"]
    
    LOOKUP1 --> FOUND1{"Found?"}
    LOOKUP2 --> FOUND2{"Found?"}
    
    FOUND1 -->|"Yes"| CHECK["Check supports_gdb_arch()"]
    FOUND1 -->|"No"| FALLBACK["Try GDB arch string"]
    FOUND2 -->|"Yes"| SETARCH["Set gef.arch = ArchClass()"]
    FOUND2 -->|"No"| WARN["warn('Unsupported')"]
    
    CHECK --> SUPPORTS{"Supports?"}
    SUPPORTS -->|"True"| SETARCH
    SUPPORTS -->|"False/None"| SETARCH
    
    FALLBACK --> LOOKUP2
    SETARCH --> RESET["reset_all_caches()"]
    WARN --> END["Continue with default"]
```

The `supports_gdb_arch()` static method allows architectures to provide custom logic for determining compatibility. For example, ARM Cortex-M uses this to differentiate itself from generic ARM.

Sources: [gef.py:894-950](), [docs/api.md:267-286]()

## Register Access

The `Architecture` class provides property-based access to key registers. Each architecture defines its register names and exposes them through standardized properties.

**Register Access Properties**

| Property | Type | Description | Example (x86-64) |
|----------|------|-------------|------------------|
| `all_registers` | `list[str]` | Complete list of register names | `["rax", "rbx", ..., "rip"]` |
| `pc` | `int` | Program counter value | Read: `gef.arch.pc` |
| `sp` | `int` | Stack pointer value | Read: `gef.arch.sp` |
| `fp` | `int` | Frame pointer value | Read: `gef.arch.fp` |
| `return_register` | `str` | Register holding return values | `"rax"` |
| `flag_register` | `str` | Name of flags register | `"eflags"` |
| `syscall_register` | `str` | Register holding syscall number | `"rax"` |
| `function_parameters` | `list[str]` | Registers used for function args | `["rdi", "rsi", "rdx", ...]` |

**Register Reading Pattern**
```python
# Access through gef.arch singleton
current_pc = gef.arch.pc
current_sp = gef.arch.sp

# Get register value by name
value = gef.arch.register("rax")

# Iterate all registers
for reg_name in gef.arch.all_registers:
    value = gef.arch.register(reg_name)
```

Sources: [gef.py:148]()

## Instruction Analysis

The `Architecture` class provides methods to analyze instruction semantics without requiring architecture-specific code in commands.

**Instruction Analysis Methods**

| Method | Returns | Purpose |
|--------|---------|---------|
| `is_call(insn)` | `bool` | Determine if instruction is a function call |
| `is_ret(insn)` | `bool` | Determine if instruction is a return |
| `is_conditional_branch(insn)` | `bool` | Check if instruction is a conditional branch |
| `is_branch_taken(insn)` | `bool` | Check if conditional branch will be taken |
| `get_ra(insn, frame)` | `int \| None` | Get return address from instruction/frame |

**Instruction Analysis Flow**

```mermaid
flowchart TD
    subgraph "Command Layer"
        TRACE["trace-run command"]
        CONTEXT["context command"]
        STEPO["stepover command"]
    end
    
    subgraph "Instruction Retrieval"
        GDBDISASM["gdb_disassemble(addr)<br/>returns gdb.Instruction"]
        CONVERT["gef_instruction_n(addr)<br/>returns Instruction"]
    end
    
    subgraph "Architecture Analysis"
        ISCALL["gef.arch.is_call(insn)"]
        ISRET["gef.arch.is_ret(insn)"]
        ISBRANCH["gef.arch.is_conditional_branch(insn)"]
        TAKEN["gef.arch.is_branch_taken(insn)"]
    end
    
    TRACE --> CONVERT
    CONTEXT --> CONVERT
    STEPO --> CONVERT
    
    CONVERT --> GDBDISASM
    CONVERT --> ISCALL
    CONVERT --> ISRET
    CONVERT --> ISBRANCH
    CONVERT --> TAKEN
```

The `Instruction` class wraps GDB's instruction data with additional fields like opcodes and operands. Architecture-specific instruction analysis is delegated to the active `Architecture` instance.

Sources: [gef.py:1242-1269]()

## Usage in Commands

GEF commands access the architecture abstraction layer through the global `gef.arch` singleton. This design allows commands to work across all architectures without conditional logic.

**Architecture-Independent Command Pattern**

```python
class MyCommand(GenericCommand):
    def do_invoke(self, argv):
        # Access current program counter
        pc = gef.arch.pc
        
        # Get stack pointer
        sp = gef.arch.sp
        
        # Read instruction at PC
        insn = gef_current_instruction(pc)
        
        # Architecture-specific analysis
        if gef.arch.is_call(insn):
            # Handle call instruction
            pass
        
        # Get function parameters
        for i, reg in enumerate(gef.arch.function_parameters):
            value = gef.arch.register(reg)
            print(f"arg{i} ({reg}) = {value:#x}")
        
        # Pack value with arch endianness
        packed = p64(0x41414141)
```

**Example: Context Command Architecture Usage**

The `context` command demonstrates extensive use of the architecture API:

```mermaid
flowchart LR
    subgraph "ContextCommand.do_invoke()"
        CONTEXT["context command"]
    end
    
    subgraph "Architecture API Usage"
        PC["gef.arch.pc<br/>(display next instruction)"]
        REGS["gef.arch.all_registers<br/>(display register pane)"]
        FLAGS["gef.arch.flag_register<br/>gef.arch.flags_table<br/>(decode flags)"]
        STACK["gef.arch.sp<br/>(display stack pane)"]
        PARAMS["gef.arch.function_parameters<br/>(show function args)"]
    end
    
    CONTEXT --> PC
    CONTEXT --> REGS
    CONTEXT --> FLAGS
    CONTEXT --> STACK
    CONTEXT --> PARAMS
```

Sources: [gef.py:148]()

## Extending Architecture Support

To add support for a new architecture, developers need to create a new class that inherits from the `Architecture` base class and implements all the required methods. The new architecture class must then be registered with GEF's architecture registration system.

For detailed information on extending GEF with new architectures, see the [API Reference](#5.1) and [Creating Custom Commands](#5.2) documentation.

Sources: [README.md:57-58]()

---

# Page: Binary File Format Parsing

# Binary File Format Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gef.py](gef.py)

</details>



## Overview

The Binary File Format Parsing system in GEF provides infrastructure for parsing, analyzing, and extracting metadata from executable binary files. The primary implementation supports ELF (Executable and Linkable Format) files across multiple architectures.

**Scope**: This document covers the file format parsing subsystem including:
- The `FileFormat` abstract base class and registration mechanism
- The `Elf` parser implementation with program/section header support
- Security feature detection (checksec)
- Integration with GDB's object file events

**Related Pages**:
- For architecture detection that uses parsed binary metadata, see [Architecture Abstraction Layer](#3.3)
- For GDB event handling that triggers binary parsing, see [GDB Event Integration](#3.5)
- For access to the parsed binary object, see [The Gef Singleton](#3.1)

---

## System Architecture

The binary parsing system follows a plugin architecture where file formats register themselves and are automatically detected when GDB loads a new object file.

```mermaid
graph TB
    subgraph "GDB Event System"
        GDB_EVENT["gdb.events.new_objfile"]
    end
    
    subgraph "File Format Detection"
        HANDLER["new_objfile_handler()"]
        REGISTRY["__registered_file_formats__"]
        IS_VALID["FileFormat.is_valid()"]
    end
    
    subgraph "FileFormat Hierarchy"
        BASE["FileFormat (Abstract)"]
        ELF["Elf"]
        BASE --> ELF
    end
    
    subgraph "ELF Components"
        ELF_HEADER["Elf Header<br/>e_magic, e_class, e_machine"]
        PHDR["Phdr[]<br/>Program Headers"]
        SHDR["Shdr[]<br/>Section Headers"]
        CHECKSEC["checksec<br/>Security Features"]
        
        ELF --> ELF_HEADER
        ELF --> PHDR
        ELF --> SHDR
        ELF --> CHECKSEC
    end
    
    subgraph "Storage"
        GEF_BINARY["gef.binary"]
        SESSION_MODULES["gef.session.modules[]"]
    end
    
    subgraph "Downstream Consumers"
        ARCH_DETECT["reset_architecture()"]
        COMMANDS["ElfInfo, Checksec, etc."]
    end
    
    GDB_EVENT --> HANDLER
    HANDLER --> REGISTRY
    REGISTRY --> IS_VALID
    IS_VALID --> ELF
    ELF --> GEF_BINARY
    ELF --> SESSION_MODULES
    GEF_BINARY --> ARCH_DETECT
    GEF_BINARY --> COMMANDS
```

**Sources**: [gef.py:794-820](), [gef.py:3699-3731](), [gef.py:149]()

---

## FileFormat Base Class

The `FileFormat` class defines the abstract interface that all binary format parsers must implement. It uses Python's `__init_subclass__` hook to automatically register new format implementations.

### Required Attributes

All `FileFormat` subclasses must define:

| Attribute | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Human-readable format name |
| `path` | `pathlib.Path` | Path to the binary file |
| `entry_point` | `int` | Program entry point address |
| `checksec` | `dict[str, bool]` | Security features dictionary |
| `sections` | `list[FileFormatSection]` | Parsed sections/segments |

### Required Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(path: str \| pathlib.Path) -> None` | Parse the file and populate attributes |
| `is_valid` | `classmethod (path: pathlib.Path) -> bool` | Check if file is valid for this format |

### Automatic Registration

When a class inherits from `FileFormat`, it's automatically added to the global registry:

```mermaid
graph LR
    DEFINE["class MyFormat(FileFormat)"]
    INIT_SUBCLASS["__init_subclass__()"]
    VALIDATE["Validate required<br/>attributes exist"]
    REGISTER["Add to<br/>__registered_file_formats__"]
    
    DEFINE --> INIT_SUBCLASS
    INIT_SUBCLASS --> VALIDATE
    VALIDATE --> REGISTER
```

**Sources**: [gef.py:794-820](), [gef.py:804-812]()

---

## Elf Implementation

The `Elf` class implements comprehensive ELF file parsing with support for both 32-bit and 64-bit binaries across multiple architectures.

### ELF Header Structure

The `Elf` class parses the ELF header and stores key metadata:

```mermaid
classDiagram
    class Elf {
        +int e_magic
        +Class e_class
        +Endianness e_endianness
        +OsAbi e_osabi
        +Type e_type
        +Abi e_machine
        +int e_entry
        +int e_phoff
        +int e_shoff
        +list~Phdr~ phdrs
        +list~Shdr~ shdrs
        +pathlib.Path path
        +dict checksec
        +__init__(path)
        +is_valid(path) bool
        +read(size) bytes
        +read_and_unpack(fmt) tuple
    }
    
    class Class {
        <<enumeration>>
        ELF_32_BITS
        ELF_64_BITS
    }
    
    class Abi {
        <<enumeration>>
        X86_64
        X86_32
        ARM
        MIPS
        POWERPC
        SPARC64
        AARCH64
        RISCV
    }
    
    class Type {
        <<enumeration>>
        ET_RELOC
        ET_EXEC
        ET_DYN
        ET_CORE
    }
    
    Elf --> Class
    Elf --> Abi
    Elf --> Type
```

**Sources**: [gef.py:822-1050](), [gef.py:829-865]()

### ELF Constants

The `Elf.Abi` enumeration maps architecture identifiers from the ELF `e_machine` field:

| Constant | Value | Architecture |
|----------|-------|--------------|
| `X86_64` | `0x3e` | x86-64 |
| `X86_32` | `0x03` | x86 32-bit |
| `ARM` | `0x28` | ARM 32-bit |
| `AARCH64` | `0xb7` | ARM 64-bit |
| `MIPS` | `0x08` | MIPS |
| `POWERPC` | `0x14` | PowerPC 32-bit |
| `POWERPC64` | `0x15` | PowerPC 64-bit |
| `SPARC` | `0x02` | SPARC 32-bit |
| `SPARC64` | `0x2b` | SPARC 64-bit |
| `RISCV` | `0xf3` | RISC-V |

**Sources**: [gef.py:835-848]()

### Parsing Flow

The `Elf.__init__` method follows a structured parsing sequence:

```mermaid
flowchart TD
    START["Elf.__init__(path)"]
    OPEN["Open file in binary mode"]
    MAGIC["Read e_magic (0x7f454c46)"]
    VALIDATE["Validate ELF magic"]
    CLASS["Read e_class (32/64-bit)"]
    ENDIAN["Read e_endianness"]
    OSABI["Read e_osabi"]
    TYPE_MACHINE["Read e_type, e_machine"]
    OFFSETS["Read e_entry, e_phoff, e_shoff"]
    COUNTS["Read e_phnum, e_shnum"]
    PARSE_PHDR["Parse Program Headers<br/>for i in range(e_phnum)"]
    PARSE_SHDR["Parse Section Headers<br/>for i in range(e_shnum)"]
    DONE["Binary ready"]
    ERROR["Raise RuntimeError"]
    
    START --> OPEN
    OPEN --> MAGIC
    MAGIC --> VALIDATE
    VALIDATE -->|Invalid| ERROR
    VALIDATE -->|Valid| CLASS
    CLASS --> ENDIAN
    ENDIAN --> OSABI
    OSABI --> TYPE_MACHINE
    TYPE_MACHINE --> OFFSETS
    OFFSETS --> COUNTS
    COUNTS --> PARSE_PHDR
    PARSE_PHDR --> PARSE_SHDR
    PARSE_SHDR --> DONE
```

**Sources**: [gef.py:894-950]()

### Key Methods

#### File I/O

The `Elf` class provides low-level file reading utilities:

- `read(size: int) -> bytes`: Read raw bytes from current file position
- `read_and_unpack(fmt: str) -> tuple`: Read and unpack using struct format
- `seek(off: int) -> None`: Seek to absolute file offset

**Sources**: [gef.py:952-961]()

#### Validation

The `is_valid` class method checks if a file is a valid ELF:

```python
# Returns True if first 4 bytes == 0x7f454c46 (ELF magic)
@classmethod
def is_valid(cls, path: pathlib.Path) -> bool
```

**Sources**: [gef.py:973-975]()

---

## Program Headers (Phdr)

The `Phdr` class represents ELF program headers, which describe memory segments for loading.

### Phdr Structure

```mermaid
classDiagram
    class Phdr {
        +Type p_type
        +Flags p_flags
        +int p_offset
        +int p_vaddr
        +int p_paddr
        +int p_filesz
        +int p_memsz
        +int p_align
        +int offset
        +__init__(elf, off)
    }
    
    class Type {
        <<enumeration>>
        PT_NULL
        PT_LOAD
        PT_DYNAMIC
        PT_INTERP
        PT_NOTE
        PT_PHDR
        PT_TLS
        PT_GNU_EH_FRAME
        PT_GNU_STACK
        PT_GNU_RELRO
    }
    
    class Flags {
        <<enumeration>>
        PF_X = 1
        PF_W = 2
        PF_R = 4
    }
    
    Phdr --> Type
    Phdr --> Flags
```

**Sources**: [gef.py:1053-1118]()

### Program Header Types

Common program header types:

| Type | Value | Purpose |
|------|-------|---------|
| `PT_LOAD` | `0x1` | Loadable segment |
| `PT_DYNAMIC` | `0x2` | Dynamic linking info |
| `PT_INTERP` | `0x3` | Interpreter path |
| `PT_NOTE` | `0x4` | Auxiliary information |
| `PT_GNU_STACK` | `0x6474e551` | Stack permissions |
| `PT_GNU_RELRO` | `0x6474e552` | Read-only after relocation |

**Sources**: [gef.py:1054-1080]()

### Field Layout Differences

The `Phdr` parser handles different field layouts for 32-bit vs 64-bit ELF:

```mermaid
graph TD
    subgraph "64-bit ELF"
        P64_TYPE["p_type (I)"]
        P64_FLAGS["p_flags (I)"]
        P64_OFFSET["p_offset (Q)"]
        P64_VADDR["p_vaddr (Q)"]
        P64_PADDR["p_paddr (Q)"]
        P64_FILESZ["p_filesz (Q)"]
        P64_MEMSZ["p_memsz (Q)"]
        P64_ALIGN["p_align (Q)"]
    end
    
    subgraph "32-bit ELF"
        P32_TYPE["p_type (I)"]
        P32_OFFSET["p_offset (I)"]
        P32_VADDR["p_vaddr (I)"]
        P32_PADDR["p_paddr (I)"]
        P32_FILESZ["p_filesz (I)"]
        P32_MEMSZ["p_memsz (I)"]
        P32_FLAGS["p_flags (I)"]
        P32_ALIGN["p_align (I)"]
    end
```

**Sources**: [gef.py:1096-1111]()

---

## Section Headers (Shdr)

The `Shdr` class represents ELF section headers, which describe sections used by linkers and debuggers.

### Shdr Structure

```mermaid
classDiagram
    class Shdr {
        +int sh_name
        +Type sh_type
        +Flags sh_flags
        +int sh_addr
        +int sh_offset
        +int sh_size
        +int sh_link
        +int sh_info
        +int sh_addralign
        +int sh_entsize
        +str name
        +__init__(elf, off)
    }
    
    class Type {
        <<enumeration>>
        SHT_NULL
        SHT_PROGBITS
        SHT_SYMTAB
        SHT_STRTAB
        SHT_RELA
        SHT_HASH
        SHT_DYNAMIC
        SHT_NOTE
        SHT_NOBITS
        SHT_DYNSYM
    }
    
    class Flags {
        <<enumeration>>
        WRITE
        ALLOC
        EXECINSTR
        MERGE
        STRINGS
    }
    
    Shdr --> Type
    Shdr --> Flags
```

**Sources**: [gef.py:1120-1239]()

### Section Types

Important section types:

| Type | Value | Purpose |
|------|-------|---------|
| `SHT_PROGBITS` | `0x1` | Program data (.text, .data) |
| `SHT_SYMTAB` | `0x2` | Symbol table |
| `SHT_STRTAB` | `0x3` | String table |
| `SHT_DYNAMIC` | `0x6` | Dynamic linking information |
| `SHT_DYNSYM` | `0xb` | Dynamic symbol table |

**Sources**: [gef.py:1121-1165]()

### Section Name Resolution

The `Shdr` constructor resolves section names by reading from the string table:

```mermaid
flowchart LR
    SH_NAME["sh_name offset"]
    SHSTRNDX["e_shstrndx index"]
    STRTAB["String Table Header"]
    STRTAB_OFFSET["String Table sh_offset"]
    NAME_ADDR["strtab_offset + sh_name"]
    READ["Read null-terminated string"]
    
    SH_NAME --> NAME_ADDR
    SHSTRNDX --> STRTAB
    STRTAB --> STRTAB_OFFSET
    STRTAB_OFFSET --> NAME_ADDR
    NAME_ADDR --> READ
```

**Sources**: [gef.py:1219-1234]()

---

## Security Checks (checksec)

The `Elf.checksec` property analyzes binary security features using the `readelf` utility.

### Security Features Detected

| Feature | Detection Method | Meaning |
|---------|------------------|---------|
| `Canary` | `-rs` flag, search for `__stack_chk_fail` | Stack canary protection |
| `NX` | `-W -l` flag, check `GNU_STACK` is not `RWE` | Non-executable stack |
| `PIE` | `-h` flag, check type is not `EXEC` | Position Independent Executable |
| `Fortify` | `-s` flag, search for `_chk@GLIBC` | Fortified library functions |
| `Partial RelRO` | `-l` flag, check for `GNU_RELRO` | Partial relocation read-only |
| `Full RelRO` | Partial RelRO + `-d` flag check `BIND_NOW` | Full relocation read-only |

### Implementation

The checksec implementation spawns `readelf` subprocesses and parses output:

```mermaid
flowchart TD
    START["checksec property accessed"]
    CHECK_CACHE["Check __checksec cache"]
    CACHED{Cached?}
    RETURN_CACHE["Return cached results"]
    
    GET_READELF["Get readelf path<br/>from gef.session.constants"]
    CHECK_CANARY["Run: readelf -rs file<br/>Search: __stack_chk_fail"]
    CHECK_NX["Run: readelf -W -l file<br/>Check: GNU_STACK not RWE"]
    CHECK_PIE["Run: readelf -h file<br/>Check: Type not EXEC"]
    CHECK_FORTIFY["Run: readelf -s file<br/>Search: _chk@GLIBC"]
    CHECK_RELRO["Run: readelf -l file<br/>Search: GNU_RELRO"]
    CHECK_BIND["Run: readelf -d file<br/>Search: BIND_NOW"]
    
    POPULATE["Populate __checksec dict"]
    CACHE["Cache results"]
    RETURN["Return dict"]
    
    START --> CHECK_CACHE
    CHECK_CACHE --> CACHED
    CACHED -->|Yes| RETURN_CACHE
    CACHED -->|No| GET_READELF
    GET_READELF --> CHECK_CANARY
    CHECK_CANARY --> CHECK_NX
    CHECK_NX --> CHECK_PIE
    CHECK_PIE --> CHECK_FORTIFY
    CHECK_FORTIFY --> CHECK_RELRO
    CHECK_RELRO --> CHECK_BIND
    CHECK_BIND --> POPULATE
    POPULATE --> CACHE
    CACHE --> RETURN
```

**Sources**: [gef.py:978-1010]()

---

## File Format Registration

New file format classes are automatically registered when they inherit from `FileFormat`.

### Registration Mechanism

```mermaid
flowchart TD
    DEFINE["Define class<br/>class MyFormat(FileFormat)"]
    TRIGGER["Python calls<br/>__init_subclass__()"]
    VALIDATE_ATTRS["Validate required attributes:<br/>- name<br/>- entry_point<br/>- is_valid<br/>- checksec"]
    MISSING{All present?}
    ERROR["Raise NotImplementedError"]
    ADD["Add to<br/>__registered_file_formats__"]
    DONE["Class available for detection"]
    
    DEFINE --> TRIGGER
    TRIGGER --> VALIDATE_ATTRS
    VALIDATE_ATTRS --> MISSING
    MISSING -->|No| ERROR
    MISSING -->|Yes| ADD
    ADD --> DONE
```

**Sources**: [gef.py:804-812]()

### Global Registry

The `__registered_file_formats__` set holds all registered format classes:

```python
# Global variable defined at module level
__registered_file_formats__ : set[Type["FileFormat"]] = set()
```

**Sources**: [gef.py:149]()

---

## Integration with GDB Events

The binary parser integrates with GDB's object file loading mechanism through the `new_objfile_handler` event callback.

### Event Handler Flow

```mermaid
flowchart TD
    GDB_LOAD["GDB loads new objfile<br/>file, attach, run, etc."]
    EVENT["gdb.events.new_objfile fires"]
    HANDLER["new_objfile_handler(evt)"]
    CLEAR["reset_all_caches()"]
    
    GET_PATH["Get file path from:<br/>1. evt.new_objfile.filename<br/>2. gdb.current_progspace().filename"]
    
    CONTAINER{In container?}
    REPLACE["Replace 'target:' prefix<br/>with gef.session.root"]
    
    FILTER["Filter __registered_file_formats__<br/>where cls.is_valid(path)"]
    SELECT["Select first valid format<br/>or default to Elf"]
    
    CREATE["Instantiate FileFormat(path)"]
    
    FIRST_BINARY{gef.binary exists?}
    SET_BINARY["Set gef.binary = binary"]
    RESET_ARCH["reset_architecture()"]
    
    APPEND_MODULE["Append to gef.session.modules"]
    
    DONE["Binary parsing complete"]
    ERROR_HANDLER["Catch FileNotFoundError,<br/>RuntimeError and warn()"]
    
    GDB_LOAD --> EVENT
    EVENT --> HANDLER
    HANDLER --> CLEAR
    CLEAR --> GET_PATH
    GET_PATH --> CONTAINER
    CONTAINER -->|Yes| REPLACE
    CONTAINER -->|No| FILTER
    REPLACE --> FILTER
    
    FILTER --> SELECT
    SELECT --> CREATE
    CREATE --> FIRST_BINARY
    
    FIRST_BINARY -->|No| SET_BINARY
    SET_BINARY --> RESET_ARCH
    RESET_ARCH --> DONE
    
    FIRST_BINARY -->|Yes| APPEND_MODULE
    APPEND_MODULE --> DONE
    
    CREATE -.->|Exception| ERROR_HANDLER
```

**Sources**: [gef.py:3699-3731]()

### Event Registration

The handler is registered during GEF initialization:

```python
# Handler registration (occurs in gef_on_new_hook)
gdb.events.new_objfile.connect(new_objfile_handler)
```

**Sources**: [gef.py:4158-4166]()

### Special Handling

The event handler includes special cases:

1. **Container Support**: When `gef.session.root` is set (remote/container debugging), paths with `target:` prefix are resolved
2. **vDSO**: The system-supplied DSO is ignored (not a real file)
3. **Module Tracking**: Secondary libraries are stored in `gef.session.modules[]` rather than overwriting `gef.binary`

**Sources**: [gef.py:3710-3728]()

---

## Usage Examples

### Accessing the Current Binary

```python
# Get the currently loaded binary
if gef.binary and isinstance(gef.binary, Elf):
    print(f"Entry point: {gef.binary.entry_point:#x}")
    print(f"Architecture: {gef.binary.e_machine}")
    print(f"Class: {gef.binary.e_class}")
```

**Sources**: [gef.py:970-971]()

### Reading Program Headers

```python
# Iterate over program headers
for phdr in gef.binary.phdrs:
    if phdr.p_type == Phdr.Type.PT_LOAD:
        print(f"Loadable segment: {phdr.p_vaddr:#x}-{phdr.p_vaddr + phdr.p_memsz:#x}")
        print(f"Permissions: {'R' if phdr.p_flags & Phdr.Flags.PF_R else '-'}"
              f"{'W' if phdr.p_flags & Phdr.Flags.PF_W else '-'}"
              f"{'X' if phdr.p_flags & Phdr.Flags.PF_X else '-'}")
```

**Sources**: [gef.py:943-945](), [gef.py:1082-1085]()

### Reading Section Headers

```python
# Find specific sections
for shdr in gef.binary.shdrs:
    if shdr.name == ".text":
        print(f"Code section at: {shdr.sh_addr:#x}")
        print(f"Size: {shdr.sh_size:#x}")
    elif shdr.name == ".got":
        print(f"GOT at: {shdr.sh_addr:#x}")
```

**Sources**: [gef.py:947-949](), [gef.py:1228-1233]()

### Checking Security Features

```python
# Check binary protections
checksec = gef.binary.checksec
print(f"Canary: {'Yes' if checksec['Canary'] else 'No'}")
print(f"NX: {'Yes' if checksec['NX'] else 'No'}")
print(f"PIE: {'Yes' if checksec['PIE'] else 'No'}")
print(f"Full RelRO: {'Yes' if checksec['Full RelRO'] else 'No'}")
```

**Sources**: [gef.py:978-1010]()

### Implementing a Custom File Format

```python
from gef import FileFormat, register

class MachO(FileFormat):
    """Example Mach-O parser (not actually implemented in GEF)"""
    
    name = "Mach-O"
    
    def __init__(self, path: str | pathlib.Path) -> None:
        self.path = pathlib.Path(path)
        if not self.path.exists():
            raise FileNotFoundError(f"File not found: {path}")
        
        # Parse Mach-O header
        with self.path.open("rb") as f:
            magic = struct.unpack(">I", f.read(4))[0]
            if magic != 0xFEEDFACE and magic != 0xFEEDFACF:
                raise RuntimeError("Not a Mach-O file")
            # ... parse rest of header ...
        
        self.entry_point = 0  # TODO: parse entry point
        self.checksec = {}     # TODO: implement checksec
        self.sections = []     # TODO: parse sections
    
    @classmethod
    def is_valid(cls, path: pathlib.Path) -> bool:
        """Check if file is a Mach-O binary"""
        try:
            with path.open("rb") as f:
                magic = struct.unpack(">I", f.read(4))[0]
                return magic in (0xFEEDFACE, 0xFEEDFACF, 0xCEFAEDFE, 0xCFFAEDFE)
        except:
            return False

# The class is automatically registered when defined
# It will be tried when new objfiles are loaded
```

**Sources**: [gef.py:794-820](), [gef.py:973-975]()

---

# Page: GDB Event Integration

# GDB Event Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gef.py](gef.py)

</details>



## Purpose and Scope

This document explains how GEF integrates with GDB's event system to maintain accurate state and provide responsive debugging features. GDB provides an event notification mechanism that allows Python extensions to receive callbacks when certain debugging events occur. GEF leverages these events to ensure its internal state remains synchronized with the debugged process.

For information about the overall GEF architecture, see [Core Architecture](#3). For details on specific subsystems that respond to events (e.g., architecture detection, memory management), see [Architecture Abstraction Layer](#3.3) and [Memory Management System](#3.6).

## Event System Overview

GDB's event system provides asynchronous notifications for various debugging state changes. GEF subscribes to multiple event types to maintain internal consistency and provide real-time feedback to users.

### Event Flow Architecture

```mermaid
graph TB
    GDB["GDB Debugger"]
    
    subgraph "GDB Event System"
        STOP["gdb.events.stop"]
        CONT["gdb.events.cont"]
        NEWOBJ["gdb.events.new_objfile"]
        EXIT["gdb.events.exited"]
        MEMCHG["gdb.events.memory_changed"]
        REGCHG["gdb.events.register_changed"]
        CLEAR["gdb.events.clear_objfiles"]
    end
    
    subgraph "GEF Event Handlers"
        STOP_H["hook_stop_handler()"]
        CONT_H["continue_handler()"]
        NEWOBJ_H["new_objfile_handler()"]
        EXIT_H["exit_handler()"]
        MEM_H["memchanged_handler()"]
        REG_H["regchanged_handler()"]
    end
    
    subgraph "GEF State Management"
        CACHE["reset_all_caches()"]
        ARCH["reset_architecture()"]
        BINARY["gef.binary"]
        SESSION["gef.session"]
        CONTEXT["context command"]
    end
    
    GDB --> STOP
    GDB --> CONT
    GDB --> NEWOBJ
    GDB --> EXIT
    GDB --> MEMCHG
    GDB --> REGCHG
    GDB --> CLEAR
    
    STOP --> STOP_H
    CONT --> CONT_H
    NEWOBJ --> NEWOBJ_H
    EXIT --> EXIT_H
    MEMCHG --> MEM_H
    REGCHG --> REG_H
    
    STOP_H --> CACHE
    STOP_H --> CONTEXT
    
    NEWOBJ_H --> CACHE
    NEWOBJ_H --> BINARY
    NEWOBJ_H --> ARCH
    
    EXIT_H --> CACHE
    EXIT_H --> SESSION
    
    MEM_H --> CACHE
    REG_H --> CACHE
```

**Sources:** [gef.py:3687-3774]()

## Supported Event Types

GEF integrates with seven different GDB event types, each serving a specific purpose in maintaining state consistency:

| Event Type | GDB API | Handler Function | Primary Purpose |
|------------|---------|------------------|-----------------|
| Stop | `gdb.events.stop` | `hook_stop_handler()` | Display context after execution stops |
| Continue | `gdb.events.cont` | `continue_handler()` | Track execution state changes |
| New Object File | `gdb.events.new_objfile` | `new_objfile_handler()` | Detect binary format and architecture |
| Exit | `gdb.events.exited` | `exit_handler()` | Clean up session state |
| Memory Changed | `gdb.events.memory_changed` | `memchanged_handler()` | Invalidate memory-dependent caches |
| Register Changed | `gdb.events.register_changed` | `regchanged_handler()` | Invalidate register-dependent caches |
| Clear Object Files | `gdb.events.clear_objfiles` | N/A | Handle object file unloading |

**Sources:** [gef.py:4128-4195]()

## Event Handlers

### Stop Event Handler

The stop event is the most critical event for GEF's user interface. It fires whenever the debugged process stops execution (breakpoints, single-stepping, signals, etc.).

```mermaid
sequenceDiagram
    participant GDB
    participant hook_stop_handler
    participant reset_all_caches
    participant context_command
    participant User
    
    GDB->>hook_stop_handler: StopEvent
    hook_stop_handler->>reset_all_caches: Clear cached data
    Note over reset_all_caches: Invalidates:<br/>- Memory maps<br/>- Register values<br/>- Architecture info
    hook_stop_handler->>context_command: gdb.execute("context")
    context_command->>User: Display:<br/>- Registers<br/>- Stack<br/>- Code<br/>- etc.
```

The handler performs two critical operations:

1. **Cache Invalidation**: Calls `reset_all_caches()` to ensure all cached data (registers, memory, etc.) is refreshed
2. **Context Display**: Executes the `context` command to display the current debugging state to the user

**Sources:** [gef.py:3692-3696]()

### New Object File Event Handler

This event fires when GDB loads a new binary or shared library. GEF uses it to detect the file format and CPU architecture.

```mermaid
graph TB
    EVENT["new_objfile_handler()"]
    
    RESET["reset_all_caches()"]
    
    GETPATH["Determine file path"]
    REMOTE["Check gef.session.root"]
    TARGET["Replace 'target:' prefix"]
    
    DETECT["Detect FileFormat"]
    ITERATE["Iterate __registered_file_formats__"]
    VALIDATE["Check is_valid()"]
    CREATE["Instantiate FileFormat"]
    
    SETBINARY["Set gef.binary"]
    SETARCH["Call reset_architecture()"]
    ADDMODULE["Add to gef.session.modules"]
    
    EVENT --> RESET
    EVENT --> GETPATH
    
    GETPATH --> REMOTE
    REMOTE --> TARGET
    TARGET --> DETECT
    
    DETECT --> ITERATE
    ITERATE --> VALIDATE
    VALIDATE --> CREATE
    
    CREATE --> SETBINARY
    SETBINARY --> SETARCH
    CREATE --> ADDMODULE
```

The handler follows this workflow:

1. **Path Resolution**: Determines the actual file path, handling container scenarios where "target:" prefix must be replaced with the process root directory
2. **Format Detection**: Iterates through registered file formats (primarily `Elf`) to find a matching parser
3. **Binary Assignment**: Sets `gef.binary` if this is the first binary, otherwise adds to `gef.session.modules`
4. **Architecture Detection**: Calls `reset_architecture()` to determine CPU architecture from binary headers

**Sources:** [gef.py:3699-3731]()

### Exit Event Handler

When the debugged process exits, GEF performs cleanup operations and optionally persists state.

```mermaid
graph LR
    EXIT["exit_handler()"]
    
    CACHE["reset_all_caches()"]
    QEMU["Set session.qemu_mode = False"]
    
    REMOTE_CHECK{"gef.session.remote<br/>exists?"}
    CLOSE["Close remote connection"]
    CLEAR["Clear remote state"]
    
    AUTOSAVE_CHECK{"autosave_breakpoints_file<br/>configured?"}
    SAVE["Save breakpoints to file"]
    
    EXIT --> CACHE
    EXIT --> QEMU
    EXIT --> REMOTE_CHECK
    
    REMOTE_CHECK -->|Yes| CLOSE
    CLOSE --> CLEAR
    
    EXIT --> AUTOSAVE_CHECK
    AUTOSAVE_CHECK -->|Yes| SAVE
```

Key cleanup operations:

1. **Cache Reset**: Invalidates all cached data
2. **Remote Session**: Closes and clears any remote debugging session
3. **Breakpoint Persistence**: If `gef.autosave_breakpoints_file` is configured, saves all enabled breakpoints to disk for restoration in future sessions

**Sources:** [gef.py:3734-3762]()

### Continue Event Handler

Currently a stub implementation that performs no operations. Reserved for future functionality.

**Sources:** [gef.py:3687-3689]()

### Memory and Register Change Event Handlers

Both handlers implement the same simple strategy: invalidate all caches to ensure subsequent reads fetch fresh data.

```python
def memchanged_handler(_: "gdb.MemoryChangedEvent") -> None:
    """GDB event handler for mem changes cases."""
    reset_all_caches()
    return

def regchanged_handler(_: "gdb.RegisterChangedEvent") -> None:
    """GDB event handler for reg changes cases."""
    reset_all_caches()
    return
```

These handlers ensure that any cached memory maps, register values, or derived data is refreshed after modifications.

**Sources:** [gef.py:3765-3774]()

## Event Registration System

GEF provides wrapper functions for subscribing to and unsubscribing from events. Each wrapper uses the `@only_if_events_supported` decorator to gracefully handle GDB versions that don't support certain events.

### Registration Function Pattern

```mermaid
graph TB
    DECORATOR["@only_if_events_supported('event_name')"]
    WRAPPER["gef_on_*_hook()"]
    CHECK{"hasattr(gdb.events,<br/>'event_name')?"}
    CONNECT["gdb.events.*.connect(func)"]
    WARN["warn('GDB events cannot be set')"]
    
    DECORATOR --> WRAPPER
    WRAPPER --> CHECK
    CHECK -->|Yes| CONNECT
    CHECK -->|No| WARN
```

### Available Hook Functions

| Hook Function | Unhook Function | Event Type |
|--------------|-----------------|------------|
| `gef_on_continue_hook()` | `gef_on_continue_unhook()` | Continue |
| `gef_on_stop_hook()` | `gef_on_stop_unhook()` | Stop |
| `gef_on_exit_hook()` | `gef_on_exit_unhook()` | Exit |
| `gef_on_new_hook()` | `gef_on_new_unhook()` | New Object File |
| `gef_on_unload_objfile_hook()` | `gef_on_unload_objfile_unhook()` | Clear Object Files |
| `gef_on_memchanged_hook()` | `gef_on_memchanged_unhook()` | Memory Changed |
| `gef_on_regchanged_hook()` | `gef_on_regchanged_unhook()` | Register Changed |

**Sources:** [gef.py:4128-4195]()

## Cache Invalidation Strategy

GEF employs an aggressive cache invalidation strategy: most events trigger a complete cache reset via `reset_all_caches()`. This function clears all LRU caches in the main module and resets the `gef` singleton's internal caches.

### Cache Invalidation Flow

```mermaid
graph TB
    EVENTS["Event Handlers:<br/>- hook_stop_handler<br/>- new_objfile_handler<br/>- exit_handler<br/>- memchanged_handler<br/>- regchanged_handler"]
    
    RESET["reset_all_caches()"]
    
    MAIN["Iterate sys.modules['__main__']"]
    ATTR["Get obj.cache_clear()"]
    CALL["Invoke cache_clear()"]
    
    GEF["gef.reset_caches()"]
    ARCH["gef.arch.reset_caches()"]
    
    EVENTS --> RESET
    
    RESET --> MAIN
    MAIN --> ATTR
    ATTR --> CALL
    
    RESET --> GEF
    GEF --> ARCH
```

The invalidation process:

1. **Module-Level Caches**: Iterates through all objects in `sys.modules["__main__"]` and calls `cache_clear()` on any object with that method (primarily `@lru_cache()` decorated functions)
2. **Singleton Caches**: Calls `gef.reset_caches()` to clear the Gef singleton's internal state
3. **Architecture Caches**: Clears architecture-specific cached data via `gef.arch.reset_caches()`

This approach ensures complete consistency but may impact performance in scenarios with frequent events. The trade-off favors correctness over speed.

**Sources:** [gef.py:154-164]()

## Event Support Verification

The `@only_if_events_supported` decorator provides graceful degradation when running on GDB versions that don't support certain events.

```python
def only_if_events_supported(event_type: str) -> Callable:
    """Checks if GDB supports events without crashing."""
    def wrap(f: Callable) -> Callable:
        def wrapped_f(*args: Any, **kwargs: Any) -> Any:
            if getattr(gdb, "events") and getattr(gdb.events, event_type):
                return f(*args, **kwargs)
            warn("GDB events cannot be set")
        return wrapped_f
    return wrap
```

### Decorator Behavior

```mermaid
graph LR
    CALL["Function Call"]
    CHECK1{"hasattr(gdb,<br/>'events')?"}
    CHECK2{"hasattr(gdb.events,<br/>event_type)?"}
    EXECUTE["Execute Function"]
    WARN["Display Warning"]
    
    CALL --> CHECK1
    CHECK1 -->|Yes| CHECK2
    CHECK1 -->|No| WARN
    CHECK2 -->|Yes| EXECUTE
    CHECK2 -->|No| WARN
```

This pattern is applied to all event hook/unhook functions to ensure GEF remains functional even when event support is incomplete.

**Sources:** [gef.py:423-431]()

## Custom Event Hooks for Extensions

Extensions and custom commands can hook into GEF's event system using the provided wrapper functions. This allows third-party code to maintain its own state synchronization.

### Example: Hooking Stop Events

```python
def my_custom_stop_handler(event: gdb.StopEvent) -> None:
    """Custom handler called on every stop."""
    # Perform custom logic
    print(f"Process stopped at {gef.arch.pc:#x}")

# Register the handler
gef_on_stop_hook(my_custom_stop_handler)

# Later, unregister if needed
gef_on_stop_unhook(my_custom_stop_handler)
```

### Event Handler Signature Requirements

Each event type requires a specific function signature:

| Event Type | Required Signature |
|-----------|-------------------|
| Continue | `Callable[[gdb.ContinueEvent], None]` |
| Stop | `Callable[[gdb.StopEvent], None]` |
| Exit | `Callable[[gdb.ExitedEvent], None]` |
| New Object File | `Callable[[gdb.NewObjFileEvent], None]` |
| Clear Object Files | `Callable[[gdb.ClearObjFilesEvent], None]` |
| Memory Changed | `Callable[[gdb.MemoryChangedEvent], None]` |
| Register Changed | `Callable[[gdb.RegisterChangedEvent], None]` |

**Sources:** [gef.py:4128-4195]()

## Implementation Details

### Event Handler Initialization

GEF registers its event handlers during initialization. The registration typically occurs in the main module setup, ensuring handlers are active before any debugging begins.

### Event Processing Context

Event handlers execute synchronously within GDB's event processing loop. This means:

1. **Blocking Operations**: Long-running operations in event handlers block GDB
2. **GDB State**: Handlers have full access to GDB's state (registers, memory, etc.)
3. **Exception Handling**: Exceptions in handlers are caught by GDB and reported but don't crash the debugger

### Performance Considerations

The aggressive cache invalidation strategy trades performance for correctness. Key performance characteristics:

- **Stop Event**: Most expensive due to cache reset + context display
- **Memory/Register Events**: Can fire frequently during execution; minimal overhead after cache invalidation
- **New Object File**: Expensive due to binary parsing and architecture detection, but rare (only at program start and library loads)

**Sources:** [gef.py:3687-3774](), [gef.py:154-164]()

---

# Page: Memory Management System

# Memory Analysis System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gef.py](gef.py)

</details>



The Memory Analysis System in GEF provides capabilities for examining, manipulating, and analyzing process memory during debugging sessions. This system is a core component that enables many of GEF's enhanced debugging features, acting as a bridge between GDB's memory access primitives and higher-level analysis functions.

For information about specific memory inspection commands, see [Memory Inspection](#4.3).
For information about heap-specific memory analysis, see [Heap Analysis](#4.2).

## Overview

The Memory Analysis System is designed to provide a consistent interface for memory operations regardless of the target architecture or whether the debugging session is local or remote.

```mermaid
graph TD
    subgraph "Memory Analysis System"
        MemSys["gef.memory"]
        
        MemSys --> MemAccess["Memory Access API"]
        MemSys --> MemMapping["Memory Mapping"]
        MemSys --> MemSearch["Memory Search"]
        
        MemAccess --> ReadMem["read()"]
        MemAccess --> WriteMem["write()"]
        MemAccess --> ReadStringMem["read_string()"]
        
        MemMapping --> Maps["maps property"]
        MemMapping --> ParseMaps["parse_maps()"]
        MemMapping --> FindSection["get_info_sections()"]
        
        MemSearch --> SearchPattern["search_pattern()"]
        MemSearch --> XorSearch["xor_search()"]
    end
    
    subgraph "Supporting Data Structures"
        Section["Section"]
        Permission["Permission"]
        Address["Address"]
    end
    
    MemMapping --> Section
    Section --> Permission
    MemAccess --> Address
```

Sources: [gef.py:617-770](). These lines include the definition of key classes like `Section`, `Permission`, and `Address` that form the foundation of the memory analysis system.

## Core Components

### Memory Mapping

The memory mapping component provides functionality to enumerate and analyze memory regions in the target process. GEF uses several strategies to obtain memory maps depending on the debugging context:

```mermaid
flowchart TD
    Start["Obtain Memory Maps"] --> IsLocal{"Is Local Debug?"}
    
    IsLocal -->|"Yes"| ProcMaps["Parse /proc/pid/maps"]
    IsLocal -->|"No"| IsRemote{"Remote Type?"}
    
    IsRemote -->|"gdbserver"| GdbInfo["Use 'info proc mappings'"]
    IsRemote -->|"qemu-user"| QemuInfo["Use QEMU-specific methods"]
    
    ProcMaps --> CreateSections["Create Section Objects"]
    GdbInfo --> CreateSections
    QemuInfo --> CreateSections
    
    CreateSections --> StoreMaps["Store in gef.memory.maps"]
```

Sources: [gef.py:669-770](), [tests/api/gef_memory.py:94-130]()

Memory maps are represented by `Section` objects that contain information about memory regions:

| Property      | Description                               |
|---------------|-------------------------------------------|
| page_start    | Starting address of the memory region     |
| page_end      | Ending address of the memory region       |
| offset        | Offset within the mapped file (if any)    |
| permission    | Memory permissions (read/write/execute)   |
| inode         | Inode number (for mapped files)           |
| path          | Path to the mapped file (if any)          |

Sources: [gef.py:669-770]()

### Memory Access

The memory access component provides functions to read from and write to the target process's memory:

```mermaid
flowchart TD
    subgraph "Memory Access API"
        Read["read(address, length)"]
        Write["write(address, data)"]
        ReadCString["read_cstring(address, max_length)"]
        ReadASCII["read_ascii_string(address)"]
        Dereference["dereference(address)"]
    end
    
    GDB["GDB Memory API"] --> Read
    Read --> SafeRead["Handle page boundaries/permissions"]
    SafeRead --> ReturnData["Return byte data"]
    
    GDB --> Write
    Write --> SafeWrite["Check permissions/validity"]
    SafeWrite --> CommitWrite["Commit changes to target memory"]
    
    Read --> ReadCString
    ReadCString --> ParseNull["Find null terminator"]
    ParseNull --> ReturnString["Return string data"]
```

Sources: [gef.py:286-339]() - These sections contain memory access helper functions like `p8`, `p16`, `p32`, `p64`, and `is_ascii_string`.

### Memory Search

GEF provides capabilities to search memory for specific patterns or values:

| Function          | Purpose                                                |
|-------------------|--------------------------------------------------------|
| search_pattern    | Search for a byte pattern in memory                    |
| xor_search        | Search for a pattern that may be XOR-encoded           |
| is_ascii_string   | Check if a memory location contains an ASCII string    |

Sources: [gef.py:334-339]()

## Memory Representation

### Section Class

The `Section` class is the fundamental data structure for representing memory regions:

```mermaid
classDiagram
    class Section {
        +int page_start
        +int page_end
        +int offset
        +Permission permission
        +int inode
        +str path
        +is_readable()
        +is_writable()
        +is_executable()
        +size
        +realpath
        +overlaps()
        +contains()
    }
    
    class Permission {
        +NONE
        +READ
        +WRITE
        +EXECUTE
        +ALL
        +from_process_maps()
        +from_info_sections()
        +from_info_mem()
    }
    
    Section --> Permission : has
```

Sources: [gef.py:618-668](), [gef.py:669-770]()

The `Section` class provides methods to check permissions, calculate size, and determine if an address falls within the section.

### Permission Class

The `Permission` class represents memory access rights as a combination of read, write, and execute permissions:

```python
class Permission(enum.Flag):
    NONE      = 0
    EXECUTE   = 1
    WRITE     = 2
    READ      = 4
    ALL       = 7
```

It includes methods to convert between different permission representation formats:
- `from_process_maps()`: Parse permissions from `/proc/pid/maps`
- `from_info_sections()`: Parse permissions from GDB's `info sections`
- `from_info_mem()`: Parse permissions from GDB's `info mem`

Sources: [gef.py:618-668](), [tests/api/gef_memory.py:85-97]()

## Address Class

The `Address` class provides a structured way to represent and work with memory addresses in GEF:

```mermaid
classDiagram
    class Address {
        +int value
        +Section section
        +Zone info
        +__str__()
        +__int__()
        +is_in_text_segment()
        +is_in_stack_segment()
        +is_in_heap_segment()
        +dereference()
        +bool valid
    }
    
    Address --> Section : references
```

The `Address` class provides methods to:
- Check if an address is in text, stack, or heap segments
- Dereference the address (read the value it points to)
- Verify if the address falls within a valid memory region

Sources: [gef.py:574-616]()

## Memory Commands

Several GEF commands leverage the Memory Analysis System:

| Command | Purpose |
|---------|---------|
| vmmap   | Display memory map of the process |
| canary  | Display and manipulate stack canary values |
| scan    | Scan memory for references to patterns or addresses |

Sources: [tests/commands/vmmap.py:1-51](), [tests/commands/canary.py:1-34](), [tests/commands/scan.py:1-30]()

### Memory Map Command

The `vmmap` command displays the memory mapping of the current process, showing permission, start/end addresses, and associated files or special regions like `[stack]` and `[heap]`.

Example output:
```
Start              End                Offset             Perm Path
0x00400000         0x00401000         0x00000000         r-- /path/to/binary
0x00401000         0x00402000         0x00001000         r-x /path/to/binary
0x00402000         0x00403000         0x00002000         r-- /path/to/binary
0x00403000         0x00404000         0x00003000         r-- /path/to/binary
0x00404000         0x00405000         0x00004000         rw- /path/to/binary
0x7ffff7dcb000     0x7ffff7dcd000     0x00000000         r-- [vvar]
0x7ffff7dcd000     0x7ffff7dcf000     0x00000000         r-x [vdso]
0x7ffff7dcf000     0x7ffff7dd0000     0x00000000         r-- /lib/x86_64-linux-gnu/libc-2.31.so
[...]
0x7ffffffde000     0x7ffffffff000     0x00000000         rw- [stack]
```

Sources: [tests/commands/vmmap.py:10-51]()

## Memory Access API

The Memory Analysis System provides a comprehensive API for memory operations:

```mermaid
flowchart TD
    subgraph "Memory Access Functions"
        Read["gef.memory.read(address, length)"]
        Write["gef.memory.write(address, data)"]
        ReadString["gef.memory.read_string(address)"]
        ReadCString["gef.memory.read_cstring(address, length)"]
        ReadASCII["gef.memory.read_ascii_string(address)"]
    end
    
    subgraph "Helper Functions"
        p8["p8(value)"] 
        p16["p16(value)"]
        p32["p32(value)"]
        p64["p64(value)"]
        u8["u8(bytes)"]
        u16["u16(bytes)"]
        u32["u32(bytes)"]
        u64["u64(bytes)"]
    end
    
    subgraph "Memory Mapping Functions"
        GetMaps["gef.memory.maps property"]
        ParseProcfs["gef.memory.parse_procfs_maps()"]
        ParseGdb["gef.memory.parse_gdb_info_proc_maps()"]
    end
    
    Read --> |"Uses"| GDB["GDB Memory API"]
    Write --> |"Uses"| GDB
    
    Read --> ReadString
    Read --> ReadCString
    Read --> ReadASCII
    
    Helper["Architecture-aware Packing/Unpacking"] --> p8
    Helper --> p16
    Helper --> p32
    Helper --> p64
    Helper --> u8
    Helper --> u16
    Helper --> u32
    Helper --> u64
```

Sources: [gef.py:286-339]()

## Integration With Other Systems

The Memory Analysis System integrates with other GEF components:

```mermaid
flowchart TD
    MemSys["Memory Analysis System"]
    
    MemSys <--> |"Architecture info"| ArchSys["Architecture Support System"]
    MemSys --> |"Used by"| HeapAnalysis["Heap Analysis"]
    MemSys --> |"Used by"| ContextDisplay["Context Display"]
    MemSys --> |"Used by"| Commands["Commands System"]
    
    ArchSys --> |"Endianness info"| MemSys
    ArchSys --> |"Register access"| MemSys
    
    MemSys --> |"Session information"| Session["GEF Session"]
    Session --> |"Process info"| MemSys
```

Sources: [gef.py:574-616](), [tests/api/gef_session.py:1-88]()

## Remote Debugging Support

The Memory Analysis System supports both local and remote debugging sessions:

```mermaid
flowchart TD
    MemSys["Memory Analysis System"]
    
    MemSys --> IsRemote{"Is Remote Session?"}
    
    IsRemote -->|"No"| Local["Use /proc/PID/maps"]
    IsRemote -->|"Yes"| RemoteType{"Remote Type"}
    
    RemoteType -->|"gdbserver"| GdbserverMaps["Use info proc mappings"]
    RemoteType -->|"qemu-user"| QemuMaps["Use qemu-specific methods"]
    
    Local --> Section["Create Section objects"]
    GdbserverMaps --> Section
    QemuMaps --> Section
    
    Section --> Maps["Store in gef.memory.maps"]
```

Sources: [tests/api/gef_memory.py:122-153]()

## Error Handling

The Memory Analysis System implements various error handling strategies:

1. Boundary checking to prevent out-of-bounds access
2. Permission validation before memory writes
3. Graceful failure when encountering unmapped memory regions
4. Transparent handling of cross-page reads/writes

Sources: [tests/api/gef_memory.py:182-194]()

## Conclusion

The Memory Analysis System forms the foundation for many of GEF's advanced debugging capabilities. By providing a consistent interface for memory operations across different architectures and debugging contexts, it enables other components like the Heap Analysis and Context Display systems to focus on their specific functionality rather than the details of memory access.

---

# Page: Command Reference

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/screenshots.md](docs/screenshots.md)
- [gef.py](gef.py)
- [mkdocs.yml](mkdocs.yml)

</details>



This page provides a comprehensive overview of GEF's command system, covering 50+ commands organized by functional category. Commands are the primary interface for interacting with GEF's analysis capabilities, ranging from heap inspection to binary security analysis.

For detailed information about specific command categories, see:
- Context display system and panes: [Context Display System](#4.1)
- Heap analysis commands: [Heap Analysis Commands](#4.2)
- Memory inspection commands: [Memory Inspection Commands](#4.3)
- Binary and security analysis: [Binary & Security Analysis Commands](#4.4)
- Execution control: [Execution Control & Tracing](#4.5)

For extending GEF with custom commands, see [Creating Custom Commands](#6.2).

## Command System Architecture

All GEF commands inherit from the `GenericCommand` base class and are registered using the `@register` decorator. Commands are automatically loaded when GEF initializes and become available in the GDB command namespace.

### Command Registration and Invocation Flow

```mermaid
graph TB
    Register["@register decorator<br/>[gef.py:146]"]
    GenericCommand["GenericCommand base class"]
    RegisteredSet["__registered_commands__ set<br/>[gef.py:146]"]
    GDBCommand["gdb.Command"]
    
    Register -->|"decorates"| CommandClass["Command Class<br/>(e.g., HeapCommand)"]
    CommandClass -->|"inherits from"| GenericCommand
    GenericCommand -->|"inherits from"| GDBCommand
    Register -->|"adds to"| RegisteredSet
    
    User["User Input<br/>(gdb) heap chunks"]
    GDBParser["GDB Command Parser"]
    Invoke["Command.invoke()"]
    DoInvoke["Command.do_invoke()"]
    
    User --> GDBParser
    GDBParser -->|"matches command name"| Invoke
    Invoke -->|"calls"| DoInvoke
    DoInvoke -->|"executes command logic"| Output["Output to terminal"]
```

**Sources:** [gef.py:146](), [gef.py:8000-9000]()

### Command Class Structure

Commands implement a consistent interface through the `GenericCommand` base class:

```mermaid
classDiagram
    class GenericCommand {
        +_cmdline_: str
        +_syntax_: str
        +_aliases_: list
        +_example_: str
        +invoke(args, from_tty)
        +do_invoke(argv)
        +pre_load()
        +post_load()
    }
    
    class HeapCommand {
        +_cmdline_: "heap"
        +_syntax_: "heap (chunks|bins|arenas|...)"
        +do_invoke(argv)
    }
    
    class ChecksecCommand {
        +_cmdline_: "checksec"
        +_syntax_: "checksec [FILENAME]"
        +do_invoke(argv)
    }
    
    class ContextCommand {
        +_cmdline_: "context"
        +_syntax_: "context [legend|regs|stack|...]"
        +do_invoke(argv)
    }
    
    GenericCommand <|-- HeapCommand
    GenericCommand <|-- ChecksecCommand
    GenericCommand <|-- ContextCommand
```

**Sources:** [gef.py:8000-9000]()

## Command Categories

GEF commands are organized into six functional categories based on their primary purpose:

```mermaid
graph TB
    GEF["GEF Command System"]
    
    subgraph Memory["Memory Analysis"]
        MEM1["hexdump"]
        MEM2["dereference"]
        MEM3["vmmap"]
        MEM4["scan"]
        MEM5["search-pattern"]
        MEM6["xor-memory"]
        MEM7["memory"]
    end
    
    subgraph Heap["Heap Analysis"]
        HEAP1["heap chunks"]
        HEAP2["heap bins"]
        HEAP3["heap arenas"]
        HEAP4["heap-analysis-helper"]
    end
    
    subgraph Binary["Binary & Security Analysis"]
        BIN1["checksec"]
        BIN2["elf-info"]
        BIN3["got"]
        BIN4["functions"]
        BIN5["canary"]
        BIN6["aslr"]
        BIN7["pie"]
    end
    
    subgraph Exec["Execution Control"]
        EXEC1["entry-break"]
        EXEC2["stepover"]
        EXEC3["skipi"]
        EXEC4["trace-run"]
        EXEC5["stub"]
    end
    
    subgraph UI["UI & Display"]
        UI1["context"]
        UI2["theme"]
        UI3["highlight"]
        UI4["pcustom"]
        UI5["registers"]
    end
    
    subgraph Util["Utilities"]
        UTIL1["pattern"]
        UTIL2["format-string-helper"]
        UTIL3["eval"]
        UTIL4["config"]
        UTIL5["gef-remote"]
    end
    
    GEF --> Memory
    GEF --> Heap
    GEF --> Binary
    GEF --> Exec
    GEF --> UI
    GEF --> Util
```

**Sources:** [gef.py:1-12000](), [mkdocs.yml:26-75]()

## Complete Command List

The following table provides a comprehensive list of all GEF commands, organized by category:

| Category | Command | Description |
|----------|---------|-------------|
| **Memory Analysis** | `hexdump` | Display memory in hexadecimal format with optional highlighting |
| | `dereference` | Recursively dereference pointers from a given address |
| | `vmmap` | Display the entire virtual memory address space layout |
| | `scan` | Search memory for specific patterns or values |
| | `search-pattern` | Search for patterns in memory sections |
| | `xor-memory` | XOR a memory region with a key |
| | `memory` | Manage memory watches and operations |
| | `xinfo` | Display extended information about an address |
| **Heap Analysis** | `heap` | Main heap analysis command with subcommands |
| | `heap chunks` | Display heap chunks in the current arena |
| | `heap bins` | Display heap bins (fastbins, unsorted, small, large) |
| | `heap arenas` | Display all arenas in the process |
| | `heap-analysis-helper` | Runtime heap corruption detection (UaF, double-free) |
| **Binary & Security** | `checksec` | Display binary security protections (NX, PIE, Canary, RelRO) |
| | `elf-info` | Display detailed ELF file structure information |
| | `got` | Display Global Offset Table entries and their targets |
| | `functions` | List all functions in the binary |
| | `canary` | Display stack canary value for the current thread |
| | `aslr` | Check or toggle ASLR status |
| | `pie` | Display or set PIE breakpoints |
| **Execution Control** | `entry-break` | Set a breakpoint at the binary entry point |
| | `stepover` | Step over calls (step until next instruction) |
| | `skipi` | Skip instruction(s) by modifying PC |
| | `trace-run` | Create a runtime trace of function calls |
| | `stub` | Stub out function calls by replacing with nops |
| **UI & Display** | `context` | Display customizable execution context |
| | `theme` | Manage color themes |
| | `highlight` | Add/remove/list custom string highlights |
| | `pcustom` | Create custom display structures |
| | `registers` | Display register values with formatting |
| **Process Management** | `process-search` | Search for processes by name |
| | `process-status` | Display detailed process status information |
| | `gef-remote` | Connect to a remote gdbserver or QEMU instance |
| **Utilities** | `pattern` | Generate/search De Bruijn patterns |
| | `format-string-helper` | Analyze format string vulnerabilities |
| | `eval` | Evaluate expressions in GEF context |
| | `config` | View or modify GEF configuration settings |
| | `arch` | Display or set current architecture |
| | `version` | Display GEF version and system information |
| | `gef` | Main GEF command with various subcommands |
| | `help` | Display help for GEF commands |
| **Code Modification** | `patch` | Patch memory or binary with custom values |
| | `nop` | NOP out instructions at specified address |
| | `edit-flags` | Modify CPU flags interactively |
| **Advanced Features** | `shellcode` | Search for or generate shellcode |
| | `hijack-fd` | Redirect file descriptor operations |
| | `tmux-setup` | Automatically setup tmux layout for GEF |
| | `xfiles` | Display open file descriptors |
| | `aliases` | Manage command aliases |
| | `name-break` | Set named breakpoints |
| | `print-format` | Print values in various formats |
| | `reset-cache` | Clear GEF internal caches |

**Sources:** [mkdocs.yml:26-75](), [gef.py:8000-12000]()

## Command Usage Patterns

### Basic Command Invocation

Commands are invoked directly in GDB with their name and optional arguments:

```
(gdb) heap chunks
(gdb) checksec
(gdb) vmmap /lib/x86_64-linux-gnu/libc.so.6
```

### Commands with Subcommands

Several commands implement subcommand patterns:

```mermaid
graph LR
    heap["heap command"]
    heap --> chunks["chunks<br/>Display heap chunks"]
    heap --> bins["bins<br/>Display bins"]
    heap --> arenas["arenas<br/>Display arenas"]
    
    context["context command"]
    context --> regs["regs<br/>Register pane"]
    context --> stack["stack<br/>Stack pane"]
    context --> code["code<br/>Disassembly pane"]
    
    gef["gef command"]
    gef --> config["config<br/>Configuration"]
    gef --> save["save<br/>Save settings"]
    gef --> restore["restore<br/>Restore settings"]
```

**Sources:** [gef.py:8000-12000]()

### Command Arguments and Parsing

Commands use `argparse` for argument parsing when decorated with `@parse_arguments`:

```
# Command with required positional argument
(gdb) hexdump 0x400000

# Command with optional flags
(gdb) vmmap --binary /bin/ls

# Command with multiple arguments
(gdb) patch byte 0x400000 0x90 0x90 0x90
```

**Sources:** [gef.py:448-503]()

## Command Registration Process

```mermaid
sequenceDiagram
    participant Source as gef.py loaded
    participant Decorator as @register decorator
    participant Registry as __registered_commands__
    participant GDB as GDB Command System
    
    Source->>Decorator: Class definition with @register
    Decorator->>Registry: Add class to __registered_commands__
    Note over Registry: Set contains all command classes
    Source->>GDB: Instantiate command classes
    GDB->>GDB: Register commands in namespace
    Note over GDB: Commands available to user
```

The registration process occurs during GEF initialization:

1. **Decoration Phase**: The `@register` decorator is applied to command classes at import time
2. **Registry Phase**: Classes are added to `__registered_commands__` set [gef.py:146]()
3. **Instantiation Phase**: GEF iterates over registered commands and instantiates them
4. **GDB Registration**: Each command instance registers itself with GDB's command system

**Sources:** [gef.py:146](), [gef.py:8000-9000]()

## Architecture-Specific Commands

Some commands adapt their behavior based on the current architecture:

| Architecture Feature | Affected Commands | Behavior |
|---------------------|------------------|----------|
| Register names | `registers`, `context` | Display architecture-specific registers (e.g., RAX vs R0) |
| Pointer size | `dereference`, `hexdump` | Adjust dereferencing width (32-bit vs 64-bit) |
| Calling convention | `trace-run`, `format-string-helper` | Use correct parameter passing (stack vs registers) |
| Instruction format | `stepover`, `skipi` | Handle variable-length instructions |
| Endianness | All memory operations | Respect architecture byte order |

**Sources:** [gef.py:2800-6000]()

## Command Configuration

All commands support configuration through GEF's configuration system. Settings follow the pattern `command.setting`:

```
(gdb) gef config context.nb_lines_stack 8
(gdb) gef config theme.context_title_line yellow
(gdb) gef config heap.use_malloc_alignment True
```

Configuration settings persist in `~/.gef.rc` when saved with `gef save`.

**Sources:** [gef.py:1100-1400]()

## Command Output and Formatting

Commands use consistent formatting helpers:

| Helper | Purpose | Example |
|--------|---------|---------|
| `Color.colorify()` | Apply ANSI colors | `Color.redify("ERROR")` |
| `format_address()` | Format addresses | `0x00007ffff7a00000` |
| `titlify()` | Create section headers | `═══ Registers ═══` |
| `gef_print()` | Print with buffering | Output control for context |

**Sources:** [gef.py:506-571](), [gef.py:219-227]()

## Related Pages

For detailed information about specific command categories:
- [Context Display System](#4.1) - Comprehensive coverage of the `context` command and custom panes
- [Heap Analysis Commands](#4.2) - In-depth heap analysis techniques and commands
- [Memory Inspection Commands](#4.3) - Memory examination and search capabilities
- [Binary & Security Analysis Commands](#4.4) - Binary format parsing and security checks
- [Execution Control & Tracing](#4.5) - Control flow manipulation and tracing

For extending the command system:
- [Extension API Overview](#6.1) - Core extension mechanisms including command registration
- [Creating Custom Commands](#6.2) - Step-by-step guide for implementing custom commands

---

# Page: Context Display System

# Context Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/commands/context.md](docs/commands/context.md)
- [gef.py](gef.py)

</details>



## Purpose and Overview

The Context Display is a core feature of GEF that provides a comprehensive view of program state when execution stops at a breakpoint or other debugging events. Unlike standard GDB which requires manually invoking various commands to inspect registers, memory, and code, GEF's Context Display automatically presents this information in a structured, customizable format.

This page details the Context Display components, customization options, and integration capabilities. For information about extending GEF with custom context panes, see [API Reference](#5.1).

Sources: [docs/commands/context.md:3-15]()

## System Architecture

The Context Display system is a configurable, modular framework that generates and displays various program state information when a breakpoint is hit.

```mermaid
flowchart TD
    subgraph "Context Display System"
        ContextCommand["ContextCommand"]
        ContextLayout["context.layout\nConfiguration"]
        ContextPanes["Context Panes"]
        PaneAPI["register_external_context_pane()"]
        OutputRedirect["Redirection\nMechanism"]
    end

    GDB["GDB Breakpoint\nEvent"] --> ContextCommand
    ContextCommand --> ContextLayout
    ContextLayout --> ContextPanes
    ContextPanes --> Output["Display\nOutput"]
    PaneAPI --> ContextPanes
    OutputRedirect --> Output

    subgraph "Built-in Panes"
        ContextPanes --> Registers["registers\nPane"]
        ContextPanes --> Stack["stack\nPane"]
        ContextPanes --> Code["code\nPane"]
        ContextPanes --> Args["args\nPane"]
        ContextPanes --> Source["source\nPane"]
        ContextPanes --> Threads["threads\nPane"]
        ContextPanes --> Trace["trace\nPane"]
        ContextPanes --> Extra["extra\nPane"]
        ContextPanes --> Memory["memory\nPane"]
        ContextPanes --> Legend["legend\nPane"]
    end

    UserDefined["User-defined\nCustom Panes"] --> PaneAPI
```

Sources: [docs/commands/context.md:32-49]()

## Core Components

### Register Context

The register context displays current register values with visual indications of changes. Values shown in red indicate registers that have changed since the last time execution stopped, making it easy to track value changes during program execution.

### Stack Context

The stack context shows a configurable number of entries from the memory pointed to by the stack pointer register. When these values are pointers, GEF automatically dereferences them to display their contents, providing intuitive insight into the stack structure.

### Code Context

The code context displays assembly instructions around the current program counter (PC). It shows both upcoming instructions and (optionally) previous instructions, making it easier to understand program flow.

### Additional Context Sections

| Section | Description |
|---------|-------------|
| `legend` | Text explanation of the color coding |
| `args` | Function call arguments (when applicable) |
| `source` | Source code (if compiled with debug symbols) |
| `threads` | All active threads in the program |
| `trace` | Execution call trace information |
| `extra` | Automatic detection of vulnerabilities (format string, heap issues, etc.) |
| `memory` | Custom memory locations being watched |

Sources: [docs/commands/context.md:8-14](), [docs/commands/context.md:36-48]()

## Context Layout Configuration

```mermaid
flowchart TD
    subgraph "Context Layout Configuration"
        LayoutSetting["context.layout\nSetting"]
        Sections["Available Sections"]
        OrderControl["Section\nOrder"]
        VisibilityControl["Section\nVisibility"]
    end
    
    LayoutSetting --> OrderControl
    LayoutSetting --> VisibilityControl
    Sections --> OrderControl
    Sections --> VisibilityControl
    
    subgraph "Configuration Examples"
        Example1["code regs stack\n(Only these three sections)"]
        Example2["-legend regs stack code args\n(Hide legend section)"]
    end
    
    LayoutSetting --> Example1
    LayoutSetting --> Example2
    
    OrderControl --> LayoutEffect["Determines order\nof display"]
    VisibilityControl --> DisplayEffect["Controls which\nsections appear"]
```

The layout of Context Display can be fully customized through the `context.layout` configuration. Users can specify:

1. Which sections to display
2. The order in which they appear
3. Which sections to hide (by prepending `-` to section names)

To configure the layout:
```
gef➤ gef config context.layout "code regs stack"
```

This example would show only the code, registers, and stack sections in that specific order.

To hide sections while preserving the default order of others:
```
gef➤ gef config context.layout "-legend regs stack code args -source -threads -trace extra memory"
```

This hides the `legend`, `source`, `threads`, and `trace` sections.

Sources: [docs/commands/context.md:27-56]()

## Section Size Configuration

The size of most context sections can be adjusted to show more or less information:

| Configuration | Description |
|---------------|-------------|
| `nb_lines_stack` | Number of stack lines to display |
| `nb_lines_backtrack` | Number of backtrace lines to show |
| `nb_lines_code` | Number of code lines to show after PC |
| `nb_lines_code_prev` | Number of code lines to show before PC |
| `context.nb_lines_threads` | Number of threads to display (use -1 for all) |

These settings allow users to focus on the information most relevant to their debugging session.

Sources: [docs/commands/context.md:70-79]()

## Advanced Configuration Options

### Stack Display Direction

By default, the stack is displayed with the smallest addresses on top. To reverse this and display with larger addresses on top (grow stack downward):

```
gef➤ gef config context.grow_stack_down True
```

When the saved instruction pointer is not within the displayed stack portion, GEF creates a separate section showing the saved IP and frame pointer.

### Output Redirection

Context Display output can be redirected to another terminal, file, or device:

```
gef➤ gef config context.redirect /dev/pts/0
```

This allows for more flexible debugging workspace arrangements, such as having the context display on one monitor while interacting with GDB on another.

### Display Options

| Configuration | Description |
|---------------|-------------|
| `context.enable` | Enable/disable context display (0=off, 1=on) |
| `context.clear_screen` | Clear screen before showing context (0=off, 1=on) |
| `context.show_registers_raw` | Show registers without dereferencing (more compact) |
| `context.show_opcodes_size` | Number of bytes of opcodes to display next to disassembly |
| `context.peek_calls` | Whether to show the start of called functions |
| `context.ignore_registers` | Space-separated list of registers to hide |
| `context.libc_args` | Show better definitions for libc function calls |
| `context.libc_args_path` | Path to libc arguments definitions file |

Sources: [docs/commands/context.md:81-223]()

## Displaying Individual Sections

Instead of showing the entire context, individual sections can be displayed as needed:

```
gef➤ context regs
```

Multiple specific sections can be displayed together:

```
gef➤ context regs stack
```

This works even for sections not included in the current layout configuration.

Sources: [docs/commands/context.md:134-146]()

## Adding Custom Context Panes

```mermaid
flowchart LR
    subgraph "Custom Context Pane Creation"
        RegisterFunction["register_external_context_pane()"]
        PaneName["Pane Name\n(String Identifier)"]
        DisplayFunction["Display Function\n(Generates Pane Content)"]
        TitleFunction["Title Function\n(Generates Pane Header)"]
    end
    
    PaneName --> RegisterFunction
    DisplayFunction --> RegisterFunction
    TitleFunction --> RegisterFunction
    
    RegisterFunction --> ContextSystem["Context Display\nSystem"]
    ContextSystem --> ContextOutput["Rendered Context\nwith Custom Pane"]
    
    subgraph "Context Command Execution Flow"
        BreakEvent["Breakpoint\nTriggered"]
        ContextCmd["context Command\nInvoked"]
        PaneRendering["All Registered Panes\nRendered"]
    end
    
    BreakEvent --> ContextCmd
    ContextCmd --> PaneRendering
    PaneRendering --> ContextOutput
```

GEF allows extending the Context Display with custom panes through its API. To add a custom pane:

```python
register_external_context_pane(pane_name, display_pane_function, pane_title_function)
```

Where:
- `pane_name`: String identifier for the pane
- `display_pane_function`: Function that generates the pane content
- `pane_title_function`: Function that generates the pane header

Custom panes are then displayed alongside built-in panes according to the context layout configuration.

Sources: [docs/commands/context.md:16-25]()

## Performance Considerations

The Context Display system has been optimized for performance, with specific benchmarks for the main context command and individual components:

| Component | Performance Optimization |
|-----------|--------------------------|
| Full context | Tested with benchmark |
| Register context | Separately benchmarked |
| Stack context | Separately benchmarked |
| Code context | Separately benchmarked |

These benchmarks ensure the Context Display remains responsive even in complex debugging scenarios.

Sources: [tests/perf/benchmark.py:15-37]()

## Example Configurations

### Minimal Code-Focused Display
```
gef➤ gef config context.layout "code -regs -stack -args -source -threads -trace -extra -memory -legend"
gef➤ gef config context.nb_lines_code 20
gef➤ gef config context.nb_lines_code_prev 5
```

### Security Research Setup
```
gef➤ gef config context.layout "regs stack code extra memory"
gef➤ gef config context.grow_stack_down True
gef➤ memory watch $rsp 0x40 byte
```

### Multi-threaded Application Debugging
```
gef➤ gef config context.layout "threads code regs stack"
gef➤ gef config context.nb_lines_threads 10
```

Sources: [docs/commands/context.md:148-184]()

---

# Page: Heap Analysis Commands

# Heap Analysis Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/commands/heap.md](docs/commands/heap.md)
- [gef.py](gef.py)
- [tests/commands/heap.py](tests/commands/heap.py)

</details>



This page documents GEF's heap analysis commands, which provide inspection capabilities for Glibc heap structures during debugging sessions. The implementation parses Glibc's `malloc_state` (arena) and `malloc_chunk` structures to display heap metadata, free lists, and chunk information.

## Overview

GEF implements several commands under the `heap` namespace that interpret Glibc heap structures. These commands read memory directly from the inferior process and construct Python representations of heap structures using the `ctypes` library. The primary data structures are:

- `GlibcArena` - represents a `malloc_state` structure [gef.py:1372-1588]()
- `GlibcChunk` - represents a `malloc_chunk` structure [gef.py:1590-1733]()
- `GlibcHeapInfo` - represents a `heap_info` structure for non-main arenas [gef.py:1285-1370]()
- `GlibcFastChunk` - represents chunks in fastbins
- `GlibcTcacheChunk` - represents chunks in thread-local caches

All heap commands operate by locating the `main_arena` symbol in libc, then parsing the linked list of arenas and their associated data structures.

Sources: [gef.py:1281-1733](), [docs/commands/heap.md:1-40]()

## Heap Data Structures

### GlibcArena Class Hierarchy

```mermaid
graph TB
    subgraph "GlibcArena Structure"
        GlibcArena["GlibcArena<br/>(Python wrapper)"]
        malloc_state_t["malloc_state_t()<br/>(ctypes.Structure)"]
        
        GlibcArena --> malloc_state_t
        
        subgraph "malloc_state fields"
            mutex["mutex: c_uint32"]
            flags["flags: c_uint32"]
            fastbinsY["fastbinsY: pointer[10]"]
            top["top: pointer"]
            last_remainder["last_remainder: pointer"]
            bins["bins: pointer[254]"]
            binmap["binmap: c_uint32[4]"]
            next["next: pointer"]
            next_free["next_free: pointer"]
        end
        
        malloc_state_t --> mutex
        malloc_state_t --> flags
        malloc_state_t --> fastbinsY
        malloc_state_t --> top
        malloc_state_t --> last_remainder
        malloc_state_t --> bins
        malloc_state_t --> binmap
        malloc_state_t --> next
        malloc_state_t --> next_free
    end
    
    fastbinsY --> GlibcFastChunk["GlibcFastChunk<br/>(extends GlibcChunk)"]
```

The `GlibcArena.malloc_state_t()` static method returns a dynamically constructed `ctypes.Structure` class that matches the glibc version's `malloc_state` layout. The structure definition varies based on `gef.libc.version`.

Sources: [gef.py:1372-1416](), [gef.py:1417-1453]()

### GlibcChunk Structure Mapping

```mermaid
graph TB
    subgraph "GlibcChunk Memory Layout"
        base_address["base_address<br/>(chunk header start)"]
        prev_size["prev_size<br/>(8 bytes on 64-bit)"]
        size_field["size | flags<br/>(8 bytes on 64-bit)"]
        data_address["data_address<br/>(user data start)"]
        fd["fd (forward pointer)"]
        bk["bk (backward pointer)"]
        
        base_address --> prev_size
        prev_size --> size_field
        size_field --> data_address
        data_address --> fd
        fd --> bk
    end
    
    subgraph "Chunk Flags (low 3 bits of size)"
        PREV_INUSE["PREV_INUSE (0x1)"]
        IS_MMAPPED["IS_MMAPPED (0x2)"]
        NON_MAIN_ARENA["NON_MAIN_ARENA (0x4)"]
    end
    
    subgraph "GlibcChunk Class"
        GlibcChunk["GlibcChunk"]
        malloc_chunk_t["malloc_chunk_t()<br/>(ctypes.Structure)"]
        ChunkFlags["ChunkFlags<br/>(enum.IntFlag)"]
        
        GlibcChunk --> malloc_chunk_t
        GlibcChunk --> ChunkFlags
    end
```

The `GlibcChunk.__init__()` method accepts either a `from_base` parameter (to interpret address as chunk header) or defaults to interpreting the address as the user data pointer. The `base_address` and `data_address` are calculated accordingly.

Sources: [gef.py:1590-1640](), [gef.py:1595-1605](), [gef.py:1607-1622](), [gef.py:1623-1639]()

### GlibcHeapInfo for Non-Main Arenas

```mermaid
graph TB
    subgraph "Non-Main Arena Memory Layout"
        heap_info_addr["heap_info address"]
        ar_ptr["ar_ptr<br/>(pointer to malloc_state)"]
        prev["prev<br/>(previous heap_info)"]
        size["size<br/>(heap size)"]
        mprotect_size["mprotect_size<br/>(glibc >= 2.5)"]
        
        heap_info_addr --> ar_ptr
        ar_ptr --> prev
        prev --> size
        size --> mprotect_size
        
        heap_start["heap_start<br/>(first chunk address)"]
        mprotect_size --> heap_start
    end
    
    subgraph "GlibcHeapInfo Class"
        GlibcHeapInfo["GlibcHeapInfo"]
        heap_info_t["heap_info_t()<br/>(ctypes.Structure)"]
        
        GlibcHeapInfo --> heap_info_t
    end
    
    ar_ptr -.->|points to| GlibcArena["GlibcArena<br/>(non-main arena)"]
```

The `heap_info_t()` structure definition varies by glibc version. Fields `mprotect_size` (added in 2.5) and `pagesize` (added in 2.34) are conditionally included based on `gef.libc.version`.

Sources: [gef.py:1285-1315](), [gef.py:1316-1370]()

## Arena Detection and Configuration

### Finding main_arena

Heap commands require locating the `main_arena` symbol in the loaded libc. The detection process follows this sequence:

1. Attempt to resolve `main_arena` symbol via GDB's symbol lookup
2. If symbol resolution fails and `gef.config["gef.main_arena_offset"]` is set, calculate address as `libc_base + offset`
3. If `gef.config["gef.bruteforce_main_arena"]` is True, scan libc memory for valid arena structures using `GlibcArena.verify()`

The `GlibcArena.verify()` method validates a potential arena address by verifying the circular linked list structure: it follows the `next` pointer through all arenas and checks if it returns to the starting address.

### Configuration Options

| Setting | Purpose |
|---------|---------|
| `gef.main_arena_offset` | Offset from libc base to `main_arena` (for stripped binaries) |
| `gef.bruteforce_main_arena` | Enable brute-force arena discovery (slower but handles stripped libc) |
| `gef.libc_version` | Override detected libc version for structure definitions (e.g., "2.31") |

Example configuration:
```
gef➤ gef config gef.main_arena_offset 0x1d8b80
gef➤ gef config gef.libc_version 2.35
```

Sources: [docs/commands/heap.md:12-40](), [gef.py:1574-1588]()

## Command Reference

### `heap arenas`

Displays all arenas in the process by iterating through the arena linked list starting from `main_arena`. The command uses `GlibcArena.__iter__()` which follows the `next` pointer until it returns to `main_arena`.

```
gef➤ heap arenas
```

Output includes base address, top chunk address, last remainder, next arena pointer, and memory statistics for each arena.

Sources: [docs/commands/heap.md:142-148](), [tests/commands/heap.py:24-33](), [gef.py:1439-1452]()

### `heap set-arena`

Manually specifies the arena address to use for subsequent heap commands. This overrides the default `main_arena` detection. Useful for stripped binaries or when focusing analysis on a specific arena.

```
gef➤ heap set-arena <address>
```

The address should point to a valid `malloc_state` structure. The command stores this address in `gef.heap.selected_arena`.

Sources: [docs/commands/heap.md:150-160](), [tests/commands/heap.py:35-45]()

### `heap chunks`

Iterates through heap chunks starting from the arena's heap base address. For the main arena, this is typically the `[heap]` section from `/proc/pid/maps`. For non-main arenas, the starting address is calculated from the arena's `heap_addr()` method.

```
gef➤ heap chunks [arena_address]
```

The command creates a `GlibcChunk` instance for the first chunk and uses `GlibcChunk.__iter__()` to traverse chunks via `get_next_chunk_addr()`. Iteration stops when:
- The top chunk is reached (compared with `arena.top`)
- A chunk with size 0 is encountered
- The next chunk address is invalid

#### Options

| Option | Description |
|--------|-------------|
| `[arena_address]` | Display chunks from specified arena (defaults to current arena) |
| `-a`, `--all` | Display chunks from all arenas |
| `--allow-unaligned` | Skip address alignment (passes `allow_unaligned=True` to `GlibcChunk`) |
| `--summary` | Show chunk size and flag distribution histograms |
| `--resolve` | Attempt to resolve C++ object types via vtable (requires `--summary`) |
| `--min-size SIZE` | Filter chunks with `chunk.size >= SIZE` |
| `--max-size SIZE` | Filter chunks with `chunk.size <= SIZE` |
| `--count N` | Limit output to first N chunks |

By default, chunk addresses are aligned using `gef.heap.malloc_align_address()` to match glibc's alignment behavior. The `--allow-unaligned` flag disables this.

Sources: [docs/commands/heap.md:41-110](), [tests/commands/heap.py:70-143](), [gef.py:1684-1708]()

### `heap chunk`

Displays detailed information for a specific chunk and optionally subsequent chunks. Accepts the user data pointer address (not the chunk header address).

```
gef➤ heap chunk <address>
```

The command creates a `GlibcChunk` object with `from_base=False`, meaning the address is interpreted as pointing to user data. The chunk metadata is read from `address - 2 * ptrsize`.

#### Options

| Option | Description |
|--------|-------------|
| `--allow-unaligned` | Skip address alignment |
| `--number N` | Display N consecutive chunks starting from address |

Output includes:
- Chunk address (`base_address` and `data_address`)
- Size (`chunk.size`, with low 3 bits masked)
- Flags (`chunk.flags` - PREV_INUSE, IS_MMAPPED, NON_MAIN_ARENA)
- For free chunks: forward/backward pointers (`fd`, `bk`)

Sources: [docs/commands/heap.md:112-140](), [tests/commands/heap.py:47-68](), [gef.py:1623-1639]()

### `heap bins fast`

Displays chunks in the fastbins array (`arena.fastbinsY[0..9]`). Fastbins are singly-linked lists indexed by chunk size, used for chunks up to a maximum size (typically 0x80 bytes on 64-bit).

```
gef➤ heap bins fast [arena_address]
```

The command iterates through `fastbinsY` array entries and follows the `fd` pointer to traverse each fastbin list. Uses `GlibcArena.fastbin(i)` to get the head chunk, which returns a `GlibcFastChunk` or None.

Constants used:
- `GlibcArena.NFASTBINS = 10`

Sources: [docs/commands/heap.md:177-196](), [tests/commands/heap.py:240-251](), [gef.py:1375](), [gef.py:1518-1523]()

### `heap bins small`

Displays chunks in small bins (`arena.bins[2..124]` for bin indices 2-63). Small bins are doubly-linked lists for chunks of fixed sizes.

```
gef➤ heap bins small [arena_address]
```

Uses `GlibcArena.bin(i)` which returns a tuple `(fd, bk)` of forward and backward pointers. The command traverses each non-empty bin by following `fd` pointers until returning to the bin head.

Constants used:
- `GlibcArena.NSMALLBINS = 64`

Sources: [docs/commands/heap.md:198-203](), [tests/commands/heap.py:271-279](), [gef.py:1377](), [gef.py:1525-1529]()

### `heap bins large`

Displays chunks in large bins (`arena.bins[126..252]` for bin indices 64-126). Large bins contain chunks of varying sizes sorted by size within each bin.

```
gef➤ heap bins large [arena_address]
```

Large bin chunks include `fd_nextsize` and `bk_nextsize` pointers for skip-list traversal. The command follows both the circular doubly-linked list and the size-sorted list.

Sources: [docs/commands/heap.md:198-203](), [tests/commands/heap.py:262-269](), [gef.py:1525-1529]()

### `heap bins unsorted`

Displays chunks in the unsorted bin (`arena.bins[0..1]`, bin index 1). The unsorted bin is a temporary holding area for freed chunks before they are sorted into their appropriate bins.

```
gef➤ heap bins unsorted [arena_address]
```

Uses `GlibcArena.bin(1)` to get the unsorted bin's `fd` and `bk` pointers, then traverses the doubly-linked list.

Sources: [docs/commands/heap.md:198-203](), [tests/commands/heap.py:281-288](), [gef.py:1525-1529]()

### `heap bins tcache`

Displays per-thread tcache bins. Unlike other bins which are per-arena, tcache bins are allocated in thread-local storage. The command reads the `tcache_perthread_struct` for each specified thread.

```
gef➤ heap bins tcache [all] [thread_id...]
```

| Argument | Description |
|----------|-------------|
| (none) | Display tcache for current thread |
| `all` | Display tcache for all threads |
| `thread_id...` | Display tcache for specified thread IDs |

Tcache was introduced in glibc 2.26 and provides a per-thread cache of recently freed chunks. Each thread has 64 tcache bins (by default), indexed by chunk size.

Sources: [docs/commands/heap.md:204-221](), [tests/commands/heap.py:184-197](), [tests/commands/heap.py:298-315]()

## Implementation Details

### Chunk Traversal Algorithm

```mermaid
graph TB
    start["Start: GlibcChunk.__iter__()"] --> check_top["Check if<br/>current == arena.top"]
    check_top -->|Yes| end_iter["End iteration"]
    check_top -->|No| check_size["Check if<br/>chunk.size == 0"]
    check_size -->|Yes| end_iter
    check_size -->|No| calc_next["next_addr =<br/>data_address + size"]
    calc_next --> validate["Check<br/>Address.valid"]
    validate -->|Invalid| end_iter
    validate -->|Valid| create_next["Create next<br/>GlibcChunk"]
    create_next --> yield["Yield current chunk"]
    yield --> check_top
```

The iteration logic is implemented in `GlibcChunk.__iter__()` and uses `get_next_chunk_addr()` to calculate the next chunk's address as `self.data_address + self.size`. The `Address.valid` property checks if the address falls within any mapped memory section.

Sources: [gef.py:1684-1708](), [gef.py:1710-1715]()

### Arena Verification

```mermaid
graph TB
    start["GlibcArena.verify(addr)"] --> create_test["Create test_arena<br/>at addr"]
    create_test --> get_next["Get next_arena<br/>from test_arena.next"]
    get_next --> create_cur["Create cur_arena<br/>at next"]
    create_cur --> check_equal["cur_arena ==<br/>test_arena?"]
    check_equal -->|Yes| return_true["Return True<br/>(valid arena)"]
    check_equal -->|No| check_null["cur_arena == 0?"]
    check_null -->|Yes| return_false["Return False<br/>(invalid arena)"]
    check_null -->|No| get_next
    
    create_test -->|Exception| return_false
    create_cur -->|Exception| return_false
```

The `verify()` method validates an arena address by constructing the arena and traversing the circular linked list. If the traversal returns to the starting arena without encountering a null pointer, the address is valid.

Sources: [gef.py:1574-1588]()

### Memory Alignment

Chunk addresses are aligned according to `gef.heap.malloc_alignment` (typically 16 bytes on 64-bit, 8 bytes on 32-bit). The alignment function is:

```
aligned_addr = (addr + alignment - 1) & ~(alignment - 1)
```

This ensures chunk addresses match glibc's internal alignment requirements. Commands can disable alignment with `--allow-unaligned` flags.

Sources: [gef.py:1623-1639]()

## Practical Application Examples

### Basic Heap Analysis Workflow

1. Launch your program in GDB with GEF
2. Break at a point where heap operations have occurred
3. Examine arenas to understand the heap layout:
   ```
   gef➤ heap arenas
   ```
4. View all chunks to understand memory allocation:
   ```
   gef➤ heap chunks
   ```
5. Inspect specific chunks of interest:
   ```
   gef➤ heap chunk <address>
   ```
6. Analyze free lists to understand memory management:
   ```
   gef➤ heap bins fast
   gef➤ heap bins unsorted
   gef➤ heap bins tcache
   ```

### Detecting Use-After-Free Vulnerabilities

1. Identify chunks that have been freed:
   ```
   gef➤ heap bins tcache
   gef➤ heap bins fast
   ```
2. Note the addresses of freed chunks
3. Monitor memory accesses to those addresses to detect use-after-free

### Finding Heap Overflows

1. Analyze adjacent chunks with:
   ```
   gef➤ heap chunk <address> --number 2
   ```
2. Look for inconsistencies in chunk sizes or unexpected flag values
3. Check if chunk boundaries align with expected buffer sizes

Sources: [tests/commands/heap.py:57-68]()

## Related Features

For more general memory analysis features, see [Memory Inspection](#4.3).
For pattern analysis capabilities useful in exploiting heap vulnerabilities, see [Pattern Analysis & Code Manipulation](#4.4).

---

# Page: Memory Inspection Commands

# Memory Inspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/screenshots.md](docs/screenshots.md)
- [gef.py](gef.py)
- [mkdocs.yml](mkdocs.yml)

</details>



## Purpose and Scope

This document covers GEF's memory inspection capabilities, which provide enhanced tools for viewing, analyzing, and manipulating process memory during debugging sessions. These tools extend GDB's built-in memory examination features with more convenient interfaces and additional functionality specifically designed for exploit development and reverse engineering tasks.

For information about heap-specific analysis features, see [Heap Analysis](#4.2).

## Memory Inspection Overview

GEF provides several commands that enhance memory inspection beyond standard GDB capabilities:

```mermaid
graph TD
    subgraph "Memory Inspection Commands"
        vmmap["vmmap - Memory Mapping"]
        dereference["dereference - Follow Pointer Chains"]
        xinfo["xinfo - Address Information"]
        memory["memory - Memory Watching"]
        xorMem["xor-memory - XOR Operations"]
        xfiles["xfiles - File Sections"]
    end

    vmmap --> |"Shows"| memMapInfo["Memory Layout"]
    dereference --> |"Follows"| pointerChains["Pointer Chains"]
    xinfo --> |"Provides"| addrInfo["Address Details"]
    memory --> |"Registers"| memWatch["Memory Watches"]
    xorMem --> |"Performs"| xorOps["XOR Operations"]
    xfiles --> |"Filters"| fileSections["File Sections"]
```

Sources: [docs/commands/vmmap.md](docs/commands/vmmap.md), [docs/commands/dereference.md](docs/commands/dereference.md), [docs/commands/xinfo.md](docs/commands/xinfo.md), [docs/commands/memory.md](docs/commands/memory.md), [docs/commands/xor-memory.md](docs/commands/xor-memory.md), [docs/commands/xfiles.md](docs/commands/xfiles.md)

## Memory Mapping

The `vmmap` command displays the target process's memory space mapping, showing all memory regions along with their permissions, sizes, and associated files.

### Basic Usage

Running `vmmap` without arguments displays all memory regions:

```
gef➤ vmmap
```

This produces a table of memory regions, showing address ranges, permissions, sizes, and mapped files.

### Filtering Options

`vmmap` supports filtering by address or name:

1. Find which section an address belongs to:
   ```
   gef➤ vmmap -a $rsp
   ```

2. Filter sections by name pattern:
   ```
   gef➤ vmmap -n libc
   ```

3. Combined filtering:
   ```
   gef➤ vmmap -a $rax -n heap
   ```

The command provides insights into memory layout patterns specific to different architectures, which is valuable for exploit development.

Sources: [docs/commands/vmmap.md](docs/commands/vmmap.md)

## Memory Dereferencing

The `dereference` command (aliased as `telescope` for PEDA users) simplifies the process of following pointer chains, automating what would otherwise require multiple manual `x/x` commands.

### Basic Usage

Without arguments, `dereference` shows 10 consecutive addresses starting from the stack pointer:

```
gef➤ dereference
```

### Advanced Usage

1. Specify a starting address and length:
   ```
   gef➤ dereference $rbp+0x10 -l 8
   ```

2. Dereference backward from an address:
   ```
   gef➤ dereference $sp -l -3
   ```

3. Change offset calculation reference:
   ```
   gef➤ dereference $sp -l 7 -r $rbp
   ```

The command automatically detects and reports pointer loops to prevent infinite dereferencing.

```mermaid
graph TD
    subgraph "Dereference Command Flow"
        start["Start"] --> getAddress["Get Start Address<br>(default: $sp)"]
        getAddress --> getLength["Get Length<br>(default: 10)"]
        getLength --> getRefAddress["Get Reference Address<br>(default: same as start)"]
        getRefAddress --> loop["For each address"]
        
        loop --> getValue["Read Memory Value"]
        getValue --> checkLoop["Check for Loop"]
        checkLoop --> |"Loop Detected"| markLoop["Mark as [loop detected]"]
        checkLoop --> |"No Loop"| display["Display Value"]
        
        display --> continueLoop["Continue Loop"]
        markLoop --> continueLoop
        continueLoop --> |"More Addresses"| loop
        continueLoop --> |"Done"| end["End"]
    end
```

Sources: [docs/commands/dereference.md](docs/commands/dereference.md)

## Memory Information

The `xinfo` command provides detailed information about a specific address, consolidating various pieces of information that GEF knows about it.

### Usage

```
gef➤ xinfo $rax
```

This displays memory region details, permissions, file mapping (if any), and other relevant information about the address.

### Cache Management

For performance reasons, GEF caches certain results. If you notice inconsistencies, you can reset the cache:

```
gef➤ reset-cache
```

Sources: [docs/commands/xinfo.md](docs/commands/xinfo.md)

## Memory Watching

The `memory` command allows you to register specific memory locations to be displayed in the context view when execution stops, providing persistent visibility into important memory regions.

### Adding Watches

Register a memory location to watch:

```
gef➤ memory watch <ADDRESS> [SIZE] [(qword|dword|word|byte|pointers)]
```

For example, to watch the first 5 entries of the GOT as pointers:

```
gef➤ memory watch $_got()+0x18 5
```

### Managing Watches

1. List all watched addresses:
   ```
   gef➤ memory list
   ```

2. Remove a specific watch:
   ```
   gef➤ memory unwatch <ADDRESS>
   ```

3. Clear all watches:
   ```
   gef➤ memory reset
   ```

When watches are active, they appear in the memory section of the context display whenever execution stops.

Sources: [docs/commands/memory.md](docs/commands/memory.md)

## Memory Manipulation

GEF includes tools for manipulating memory content, such as XOR operations.

### XOR Memory

The `xor-memory` command applies an XOR operation to a block of memory:

```
gef➤ xor-memory <display|patch> <address> <size_to_read> <xor_key>
```

Two modes are available:
- `display`: Shows the XOR result without modifying memory
- `patch`: Overwrites memory with the XOR-ed content

Example for displaying XOR result:
```
gef➤ xor-memory display $rsp 16 1337
```

Example for patching memory:
```
gef➤ xor-memory patch $rsp 16 1337
```

Sources: [docs/commands/xor-memory.md](docs/commands/xor-memory.md)

## File Sections

The `xfiles` command provides a more convenient representation of GDB's `info files` command, with additional filtering capabilities.

### Usage

View code sections:
```
gef➤ xfiles .text
```

This displays file sections matching the specified pattern.

Sources: [docs/commands/xfiles.md](docs/commands/xfiles.md)

## Integration with GEF Architecture

The memory inspection commands are part of GEF's broader memory analysis capabilities, which include heap analysis and pattern analysis.

```mermaid
graph TD
    subgraph "GEF Memory Analysis System"
        MemAnalysis["Memory Analysis System"]
        
        MemAnalysis --> MemAccess["Memory Access"]
        MemAnalysis --> MemMap["Memory Mapping"]
        MemAnalysis --> HeapAnalysis["Heap Analysis"]
        MemAnalysis --> PatternAnalysis["Pattern Analysis"]
        
        MemAccess --> |"Commands"| inspection["Memory Inspection Commands"]
        MemMap --> |"Commands"| inspection
        
        inspection --> vmmap["vmmap"]
        inspection --> dereference["dereference/telescope"]
        inspection --> xinfo["xinfo"]
        inspection --> memory["memory watch"]
        inspection --> xorMem["xor-memory"]
        inspection --> xfiles["xfiles"]
        
        HeapAnalysis --> |"Command"| heap["heap commands<br>(See Heap Analysis page)"]
        PatternAnalysis --> |"Commands"| pattern["Pattern commands"]
    end
```

Sources: [docs/commands/vmmap.md](docs/commands/vmmap.md), [docs/commands/dereference.md](docs/commands/dereference.md), [docs/commands/xinfo.md](docs/commands/xinfo.md), [docs/commands/memory.md](docs/commands/memory.md), [docs/commands/xor-memory.md](docs/commands/xor-memory.md), [docs/commands/xfiles.md](docs/commands/xfiles.md), [docs/commands/heap-analysis-helper.md](docs/commands/heap-analysis-helper.md)

## Configuration Options

Memory inspection commands can be configured through GEF's configuration system:

```
gef➤ gef config
```

To view specific configurations related to memory commands:

```
gef➤ gef config memory
```

To save configurations for future GEF sessions:

```
gef➤ gef save
```

Sources: [docs/commands/config.md](docs/commands/config.md)

## Command Reference Table

| Command | Purpose | Default Values | Example |
|---------|---------|----------------|---------|
| `vmmap` | Display memory mappings | N/A | `vmmap -a $rsp` |
| `dereference`/`telescope` | Follow pointer chains | Start: `$sp`, Length: 10 | `dereference $rbp+0x10 -l 8` |
| `xinfo` | Show address information | N/A | `xinfo $rax` |
| `memory watch` | Register address to watch | N/A | `memory watch $_got()+0x18 5` |
| `memory unwatch` | Remove watched address | N/A | `memory unwatch $rsp` |
| `memory list` | List watched addresses | N/A | `memory list` |
| `memory reset` | Clear all watches | N/A | `memory reset` |
| `xor-memory` | XOR memory block | N/A | `xor-memory display $rsp 16 1337` |
| `xfiles` | Filter file sections | N/A | `xfiles .text` |

Sources: [docs/commands/vmmap.md](docs/commands/vmmap.md), [docs/commands/dereference.md](docs/commands/dereference.md), [docs/commands/xinfo.md](docs/commands/xinfo.md), [docs/commands/memory.md](docs/commands/memory.md), [docs/commands/xor-memory.md](docs/commands/xor-memory.md), [docs/commands/xfiles.md](docs/commands/xfiles.md)

---

# Page: Binary & Security Analysis Commands

# Binary & Security Analysis Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/screenshots.md](docs/screenshots.md)
- [gef.py](gef.py)
- [mkdocs.yml](mkdocs.yml)

</details>



## Purpose and Scope

This document covers GEF's commands for analyzing binary file formats and security features. These commands enable reverse engineers and exploit developers to inspect ELF structures, evaluate security mitigations, and examine runtime protection mechanisms.

**Related pages:**
- For memory layout inspection, see [Memory Inspection Commands](#4.3)
- For heap-specific security analysis, see [Heap Analysis Commands](#4.2)
- For the underlying binary parsing infrastructure, see [Binary File Format Parsing](#3.4)

---

## Binary File Format Analysis

GEF's binary analysis capabilities are built on the `Elf` class and related structures that parse ELF files. This subsystem provides the foundation for all binary introspection commands.

### ELF Parsing Infrastructure

The core binary parsing system consists of three main classes:

| Class | Purpose | Key Attributes |
|-------|---------|----------------|
| `Elf` | Main ELF file parser | `e_machine`, `e_class`, `e_entry`, `phdrs`, `shdrs` |
| `Phdr` | Program header representation | `p_type`, `p_flags`, `p_vaddr`, `p_filesz` |
| `Shdr` | Section header representation | `sh_name`, `sh_type`, `sh_addr`, `sh_size` |

**Elf Class Architecture**

```mermaid
graph TB
    subgraph "Elf Parsing System"
        ELF["Elf<br/>(gef.py:822-1010)"]
        PHDR["Phdr<br/>(gef.py:1053-1117)"]
        SHDR["Shdr<br/>(gef.py:1120-1239)"]
        
        ELF -->|"contains list of"| PHDR
        ELF -->|"contains list of"| SHDR
    end
    
    subgraph "ELF Header Attributes"
        MAGIC["e_magic<br/>ELF magic number"]
        CLASS["e_class<br/>32-bit or 64-bit"]
        MACHINE["e_machine<br/>Elf.Abi enum"]
        ENTRY["e_entry<br/>entry point address"]
        ENDIAN["e_endianness<br/>byte order"]
        
        ELF --> MAGIC
        ELF --> CLASS
        ELF --> MACHINE
        ELF --> ENTRY
        ELF --> ENDIAN
    end
    
    subgraph "Program Headers"
        PT_LOAD["PT_LOAD segments"]
        PT_DYNAMIC["PT_DYNAMIC segment"]
        PT_GNU_STACK["PT_GNU_STACK<br/>NX check"]
        PT_GNU_RELRO["PT_GNU_RELRO<br/>RelRO check"]
        
        PHDR --> PT_LOAD
        PHDR --> PT_DYNAMIC
        PHDR --> PT_GNU_STACK
        PHDR --> PT_GNU_RELRO
    end
    
    subgraph "Section Headers"
        SHT_SYMTAB["SHT_SYMTAB<br/>symbol table"]
        SHT_DYNSYM["SHT_DYNSYM<br/>dynamic symbols"]
        SHT_STRTAB["SHT_STRTAB<br/>string table"]
        SHT_GOT["GOT sections"]
        
        SHDR --> SHT_SYMTAB
        SHDR --> SHT_DYNSYM
        SHDR --> SHT_STRTAB
        SHDR --> SHT_GOT
    end
```

**Sources:** [gef.py:822-1010](), [gef.py:1053-1117](), [gef.py:1120-1239]()

### Architecture Detection

The `Elf.Abi` enumeration maps ELF machine types to supported architectures:

| Elf.Abi Value | Architecture | Decimal Value |
|---------------|--------------|---------------|
| `X86_64` | x86-64 | 0x3e (62) |
| `X86_32` | x86-32 | 0x03 (3) |
| `ARM` | ARM v5/v6/v7 | 0x28 (40) |
| `AARCH64` | ARM v8 (64-bit) | 0xb7 (183) |
| `MIPS` | MIPS | 0x08 (8) |
| `POWERPC` | PowerPC | 0x14 (20) |
| `POWERPC64` | PowerPC64 | 0x15 (21) |
| `SPARC` | SPARC | 0x02 (2) |
| `SPARC64` | SPARC64 | 0x2b (43) |
| `RISCV` | RISC-V | 0xf3 (243) |

**Sources:** [gef.py:835-848]()

---

## Security Property Analysis

The `checksec` property of the `Elf` class analyzes binary security features by invoking the `readelf` utility and parsing its output for specific patterns.

### Checksec Implementation

**Security Properties Checked**

```mermaid
graph LR
    subgraph "Checksec Analysis Flow"
        CHECKSEC["Elf.checksec<br/>(gef.py:978-1010)"]
        READELF["readelf command<br/>external utility"]
        
        CHECKSEC -->|"invokes"| READELF
    end
    
    subgraph "Security Properties"
        CANARY["Canary<br/>Stack protection"]
        NX["NX<br/>Non-executable stack"]
        PIE["PIE<br/>Position independent"]
        FORTIFY["Fortify<br/>_chk functions"]
        RELRO_P["Partial RelRO<br/>GNU_RELRO segment"]
        RELRO_F["Full RelRO<br/>BIND_NOW flag"]
        
        CHECKSEC --> CANARY
        CHECKSEC --> NX
        CHECKSEC --> PIE
        CHECKSEC --> FORTIFY
        CHECKSEC --> RELRO_P
        CHECKSEC --> RELRO_F
    end
    
    subgraph "Detection Methods"
        CHECK_SYM["Symbol Check<br/>__stack_chk_fail"]
        CHECK_SEG["Segment Check<br/>PT_GNU_STACK"]
        CHECK_TYPE["Header Type<br/>ET_DYN vs ET_EXEC"]
        CHECK_DYN["Dynamic Entry<br/>BIND_NOW"]
        
        CANARY -.->|"searches for"| CHECK_SYM
        NX -.->|"checks"| CHECK_SEG
        PIE -.->|"checks"| CHECK_TYPE
        RELRO_F -.->|"requires"| CHECK_DYN
    end
```

**Sources:** [gef.py:978-1010]()

### Security Check Details

| Property | Detection Method | readelf Flag | Pattern |
|----------|------------------|--------------|---------|
| **Canary** | Symbol lookup | `-rs` | `__stack_chk_fail` |
| **NX** | Program header | `-W -l` | `GNU_STACK` (not `RWE`) |
| **PIE** | ELF type | `-h` | Not `EXEC` type |
| **Fortify** | Symbol lookup | `-s` | `_chk@GLIBC` |
| **Partial RelRO** | Program header | `-l` | `GNU_RELRO` |
| **Full RelRO** | Dynamic section | `-d` | `BIND_NOW` (with Partial) |

The implementation uses `__check_security_property()` helper function to execute `readelf` commands and search output with regex patterns.

**Sources:** [gef.py:988-1010]()

---

## Runtime Security Check Commands

GEF provides commands to inspect security features at runtime, complementing the static `checksec` analysis.

### Canary Command

The canary command displays the current value of stack canary cookies used for buffer overflow detection.

**Canary Detection Flow**

```mermaid
graph TB
    subgraph "Canary Command Execution"
        CMD["CanaryCommand.do_invoke"]
        
        LIBC_CHECK["Check if libc loaded"]
        SYMBOL_LOOKUP["Find __stack_chk_guard<br/>or __stack_chk_fail"]
        READ_MEM["Read canary value<br/>from memory"]
        DISPLAY["Display canary value<br/>with formatting"]
        
        CMD --> LIBC_CHECK
        LIBC_CHECK -->|"libc found"| SYMBOL_LOOKUP
        LIBC_CHECK -->|"no libc"| ERR1["Error: no libc"]
        SYMBOL_LOOKUP -->|"symbol found"| READ_MEM
        SYMBOL_LOOKUP -->|"not found"| ERR2["Error: no symbol"]
        READ_MEM --> DISPLAY
    end
    
    subgraph "Canary Storage Location"
        TLS["Thread-Local Storage"]
        GUARD["__stack_chk_guard<br/>global variable"]
        
        READ_MEM -.->|"reads from"| TLS
        READ_MEM -.->|"or reads from"| GUARD
    end
```

The canary value is typically stored at `fs:0x28` (x86-64) or `gs:0x14` (x86-32) in thread-local storage.

**Sources:** Canary command implementation would be in the commands section of gef.py

### ASLR Command

The ASLR command displays and optionally modifies Address Space Layout Randomization settings.

**ASLR Control Mechanisms**

| ASLR Level | `/proc/sys/kernel/randomize_va_space` | Behavior |
|------------|--------------------------------------|----------|
| 0 | Disabled | No randomization |
| 1 | Conservative | Randomize stack, VDSO, shared libraries |
| 2 | Full | Randomize heap, stack, VDSO, shared libraries |

The command reads from `/proc/sys/kernel/randomize_va_space` to determine current ASLR state. When invoked with root privileges, it can modify this value to enable or disable ASLR.

**Sources:** ASLR command implementation would be in the commands section of gef.py

### PIE Command

The PIE command displays whether Position Independent Executable is enabled for the current binary.

**PIE Detection Logic**

```mermaid
graph LR
    subgraph "PIE Command"
        PIE_CMD["PieCommand.do_invoke"]
        
        GET_ELF["Access gef.binary"]
        CHECK_TYPE["Check e_type field"]
        
        PIE_CMD --> GET_ELF
        GET_ELF --> CHECK_TYPE
    end
    
    subgraph "ELF Type Values"
        ET_EXEC["ET_EXEC<br/>value=2<br/>Not PIE"]
        ET_DYN["ET_DYN<br/>value=3<br/>PIE enabled"]
        
        CHECK_TYPE -->|"e_type == 2"| ET_EXEC
        CHECK_TYPE -->|"e_type == 3"| ET_DYN
    end
    
    subgraph "Address Implications"
        FIXED["Fixed base address<br/>typically 0x400000"]
        RANDOM["Randomized base<br/>varies per execution"]
        
        ET_EXEC -.-> FIXED
        ET_DYN -.-> RANDOM
    end
```

PIE binaries have `e_type = ET_DYN`, allowing them to be loaded at randomized base addresses when ASLR is enabled.

**Sources:** [gef.py:849-854]()

---

## Binary Introspection Commands

These commands provide detailed views of binary structures and symbols at runtime.

### ELF Info Command

Displays comprehensive ELF header information including machine type, class, entry point, and all program/section headers.

**ELF Info Output Structure**

```mermaid
graph TB
    subgraph "ELF Info Command"
        ELFINFO["ElfInfoCommand.do_invoke"]
        
        HEADER["Display ELF Header"]
        PHDRS["Display Program Headers"]
        SHDRS["Display Section Headers"]
        
        ELFINFO --> HEADER
        ELFINFO --> PHDRS
        ELFINFO --> SHDRS
    end
    
    subgraph "Header Information"
        MAGIC["Magic: 0x7f454c46"]
        CLASS["Class: ELF32/ELF64"]
        MACHINE["Machine: architecture"]
        ENTRY["Entry Point: address"]
        
        HEADER --> MAGIC
        HEADER --> CLASS
        HEADER --> MACHINE
        HEADER --> ENTRY
    end
    
    subgraph "Program Headers (Phdr)"
        PT_TYPE["Type: LOAD, DYNAMIC, etc"]
        PT_FLAGS["Flags: R, W, X"]
        PT_VADDR["Virtual Address"]
        PT_SIZE["File/Memory Size"]
        
        PHDRS --> PT_TYPE
        PHDRS --> PT_FLAGS
        PHDRS --> PT_VADDR
        PHDRS --> PT_SIZE
    end
    
    subgraph "Section Headers (Shdr)"
        SH_NAME["Name: .text, .data, etc"]
        SH_TYPE["Type: PROGBITS, SYMTAB, etc"]
        SH_ADDR["Address"]
        SH_SIZE["Size"]
        
        SHDRS --> SH_NAME
        SHDRS --> SH_TYPE
        SHDRS --> SH_ADDR
        SHDRS --> SH_SIZE
    end
```

The command iterates through `gef.binary.phdrs` and `gef.binary.shdrs` to display all headers.

**Sources:** [gef.py:888-889](), [gef.py:943-949]()

### GOT Command

Displays the Global Offset Table entries, showing which library functions are imported and their resolved addresses.

**GOT Resolution States**

```mermaid
graph TB
    subgraph "GOT Command Flow"
        GOT_CMD["GotCommand.do_invoke"]
        
        FIND_GOT["Locate .got.plt section"]
        READ_ENTRIES["Read GOT entries"]
        RESOLVE["Check resolution state"]
        DISPLAY["Display entry info"]
        
        GOT_CMD --> FIND_GOT
        FIND_GOT --> READ_ENTRIES
        READ_ENTRIES --> RESOLVE
        RESOLVE --> DISPLAY
    end
    
    subgraph "GOT Entry States"
        UNRESOLVED["Unresolved<br/>Points to PLT stub"]
        RESOLVED["Resolved<br/>Points to actual function"]
        
        RESOLVE --> UNRESOLVED
        RESOLVE --> RESOLVED
    end
    
    subgraph "Display Information"
        ADDR["GOT entry address"]
        VALUE["Current pointer value"]
        SYMBOL["Function name"]
        LIB["Library name"]
        
        DISPLAY --> ADDR
        DISPLAY --> VALUE
        DISPLAY --> SYMBOL
        DISPLAY --> LIB
    end
```

The GOT command parses section headers to find `.got`, `.got.plt`, and related sections. For each entry, it displays:
- Entry address in the GOT
- Current value (function pointer)
- Symbol name
- Resolved library (if resolved)

**Sources:** Section headers are defined at [gef.py:1120-1239]()

### Functions Command

Lists all functions defined in the binary by parsing the symbol table.

**Functions Command Implementation**

| Data Source | Section Type | Information Extracted |
|-------------|--------------|----------------------|
| Symbol Table | `SHT_SYMTAB` | All function symbols |
| Dynamic Symbols | `SHT_DYNSYM` | Dynamically linked functions |
| Debug Info | DWARF | Function names with source info |

```mermaid
graph LR
    subgraph "Functions Command"
        FUNC_CMD["FunctionsCommand.do_invoke"]
        
        PARSE_SYMTAB["Parse symbol table<br/>SHT_SYMTAB / SHT_DYNSYM"]
        FILTER["Filter STT_FUNC symbols"]
        SORT["Sort by address"]
        FORMAT["Format output"]
        
        FUNC_CMD --> PARSE_SYMTAB
        PARSE_SYMTAB --> FILTER
        FILTER --> SORT
        SORT --> FORMAT
    end
    
    subgraph "Symbol Information"
        NAME["Function name"]
        ADDR["Address"]
        SIZE["Size in bytes"]
        BIND["Binding: LOCAL/GLOBAL/WEAK"]
        
        FORMAT --> NAME
        FORMAT --> ADDR
        FORMAT --> SIZE
        FORMAT --> BIND
    end
```

The command can optionally filter functions by name pattern or address range.

**Sources:** [gef.py:1121-1134]() for section types

---

## Integration with GEF Subsystems

Binary and security analysis commands integrate with multiple GEF subsystems to provide comprehensive analysis.

**System Integration Diagram**

```mermaid
graph TB
    subgraph "Command Layer"
        CHECKSEC_CMD["ChecksecCommand"]
        ELFINFO_CMD["ElfInfoCommand"]
        GOT_CMD["GotCommand"]
        FUNCTIONS_CMD["FunctionsCommand"]
        CANARY_CMD["CanaryCommand"]
        PIE_CMD["PieCommand"]
        ASLR_CMD["AslrCommand"]
    end
    
    subgraph "Binary Subsystem (gef.binary)"
        ELF["Elf instance"]
        CHECKSEC_PROP["checksec property"]
        PHDRS["phdrs list"]
        SHDRS["shdrs list"]
        
        ELF --> CHECKSEC_PROP
        ELF --> PHDRS
        ELF --> SHDRS
    end
    
    subgraph "Architecture Subsystem (gef.arch)"
        ARCH["Architecture instance"]
        PTRSIZE["ptrsize"]
        ENDIAN["endianness"]
        
        ARCH --> PTRSIZE
        ARCH --> ENDIAN
    end
    
    subgraph "Memory Subsystem (gef.memory)"
        MEM["Memory manager"]
        READ["read_integer"]
        MAPS["memory maps"]
        
        MEM --> READ
        MEM --> MAPS
    end
    
    subgraph "Libc Subsystem (gef.libc)"
        LIBC["Libc instance"]
        VERSION["version"]
        SYMBOLS["symbols"]
        
        LIBC --> VERSION
        LIBC --> SYMBOLS
    end
    
    CHECKSEC_CMD --> CHECKSEC_PROP
    ELFINFO_CMD --> PHDRS
    ELFINFO_CMD --> SHDRS
    GOT_CMD --> SHDRS
    FUNCTIONS_CMD --> SHDRS
    PIE_CMD --> ELF
    
    CANARY_CMD --> LIBC
    CANARY_CMD --> MEM
    
    ELF --> ARCH
    CANARY_CMD --> ARCH
```

**Sources:** [gef.py:822-1010](), [gef.py:1053-1239]()

### Event-Driven Binary Updates

Binary information is updated automatically when GDB loads new object files through the `new_objfile_handler` event integration:

```mermaid
graph LR
    GDB_EVENT["GDB new_objfile event"]
    HANDLER["new_objfile_handler"]
    UPDATE_BINARY["Update gef.binary"]
    DETECT_ARCH["Detect architecture"]
    RESET_CACHE["Reset analysis caches"]
    
    GDB_EVENT --> HANDLER
    HANDLER --> UPDATE_BINARY
    UPDATE_BINARY --> DETECT_ARCH
    DETECT_ARCH --> RESET_CACHE
```

This ensures that security analysis always reflects the currently loaded binary.

**Sources:** Event system integration described in [Core Architecture](#3) documentation

---

## Common Usage Patterns

### Security Assessment Workflow

```mermaid
graph TD
    START["Load binary in GDB"]
    CHECKSEC["Run checksec"]
    ANALYZE["Analyze results"]
    
    PIE_CHECK{"PIE enabled?"}
    ASLR_CHECK["Check ASLR state"]
    
    CANARY_CHECK{"Canary enabled?"}
    INSPECT_CANARY["Inspect canary value"]
    
    NX_CHECK{"NX enabled?"}
    SHELLCODE["Cannot execute shellcode<br/>on stack"]
    
    RELRO_CHECK{"Full RelRO?"}
    GOT_INSPECT["Inspect GOT entries"]
    
    START --> CHECKSEC
    CHECKSEC --> ANALYZE
    
    ANALYZE --> PIE_CHECK
    PIE_CHECK -->|"Yes"| ASLR_CHECK
    PIE_CHECK -->|"No"| CANARY_CHECK
    
    ASLR_CHECK --> CANARY_CHECK
    CANARY_CHECK -->|"Yes"| INSPECT_CANARY
    CANARY_CHECK -->|"No"| NX_CHECK
    
    INSPECT_CANARY --> NX_CHECK
    NX_CHECK -->|"Yes"| SHELLCODE
    NX_CHECK -->|"No"| RELRO_CHECK
    
    SHELLCODE --> RELRO_CHECK
    RELRO_CHECK -->|"No/Partial"| GOT_INSPECT
```

### Typical Command Sequence

```bash
# Static binary analysis
gef➤ checksec                    # Check all security features
gef➤ elf-info                    # Display ELF structure
gef➤ functions                   # List all functions

# Runtime security inspection
gef➤ pie                         # Check PIE status
gef➤ aslr                        # Check ASLR status
gef➤ canary                      # Display stack canary

# Symbol and import analysis
gef➤ got                         # Display GOT entries
gef➤ functions *libc*            # List libc functions
```

**Sources:** Command usage patterns are documented across the commands directory in the documentation

---

## Performance Considerations

Binary analysis operations have different performance characteristics:

| Operation | Cost | Caching | Notes |
|-----------|------|---------|-------|
| `checksec` | High | Yes | Spawns multiple `readelf` processes |
| `elf-info` | Low | Yes | Reads from parsed Elf object |
| `got` | Low | No | Small section scan |
| `functions` | Medium | No | Symbol table iteration |
| `canary` | Low | No | Single memory read |

The `Elf` class caches the `checksec` results in `__checksec` dictionary to avoid repeated `readelf` invocations.

**Sources:** [gef.py:892](), [gef.py:978-1010]()

---

## External Dependencies

Binary analysis commands depend on external utilities:

| Command | External Tool | Purpose | Fallback |
|---------|---------------|---------|----------|
| `checksec` | `readelf` | Parse ELF structures | None (required) |
| `got` | None | Uses internal ELF parser | N/A |
| `elf-info` | None | Uses internal ELF parser | N/A |

The `readelf` path is stored in `gef.session.constants["readelf"]` and must be available in the system PATH.

**Sources:** [gef.py:999]()

---

# Page: Execution Control & Tracing

# Execution Control & Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/commands/trace-run.md](docs/commands/trace-run.md)
- [docs/faq.md](docs/faq.md)
- [gef.py](gef.py)

</details>



## Purpose and Scope

This section documents GEF's execution control and tracing commands that enhance standard GDB stepping and breakpoint functionality. These commands provide advanced capabilities for controlling program execution flow, analyzing execution paths, and managing instruction-level debugging.

For basic memory inspection during execution, see [Memory Inspection Commands](#4.3). For the context display system that shows execution state, see [Context Display System](#4.1).

## Overview

GEF provides five specialized execution control commands that extend GDB's native stepping and breakpoint capabilities:

| Command | Purpose | Primary Use Case |
|---------|---------|------------------|
| `entry-break` | Set breakpoint at binary entry point | Start debugging at program entry |
| `stepover` | Enhanced instruction stepping | Step over calls with additional context |
| `skipi` | Skip instruction execution | Bypass problematic instructions |
| `trace-run` | Record execution path | Trace $pc values for visualization |
| `stub` | Generate function stubs | Create placeholder implementations |

These commands integrate with GEF's architecture abstraction layer and work across all supported architectures (x86, ARM, MIPS, PowerPC, SPARC, RISC-V).

Sources: [gef.py:1-150](), [docs/commands/trace-run.md:1-20]()

## Command Architecture

```mermaid
graph TB
    subgraph "Execution Control Commands"
        EntryBreak["entry-break<br/>EntryBreakCommand"]
        StepOver["stepover<br/>StepOverCommand"]
        Skipi["skipi<br/>SkipiCommand"]
        TraceRun["trace-run<br/>TraceRunCommand"]
        Stub["stub<br/>StubCommand"]
    end
    
    subgraph "GEF Core Systems"
        GenericCmd["GenericCommand<br/>Base Class"]
        ArchAPI["Architecture API<br/>gef.arch"]
        Memory["Memory System<br/>gef.memory"]
        Binary["Binary Format<br/>gef.binary"]
    end
    
    subgraph "GDB Integration"
        GDBCommands["GDB Commands<br/>breakpoint, step, continue"]
        GDBArch["GDB Architecture<br/>gdb.selected_frame().architecture()"]
    end
    
    EntryBreak --> GenericCmd
    StepOver --> GenericCmd
    Skipi --> GenericCmd
    TraceRun --> GenericCmd
    Stub --> GenericCmd
    
    EntryBreak --> Binary
    EntryBreak --> GDBCommands
    
    StepOver --> ArchAPI
    StepOver --> GDBCommands
    
    Skipi --> ArchAPI
    Skipi --> Memory
    
    TraceRun --> ArchAPI
    TraceRun --> GDBCommands
    
    GenericCmd -.->|"inherits from"| GDBCommands
    ArchAPI -.->|"wraps"| GDBArch
```

**Diagram: Execution Control Command Architecture**

This diagram shows how execution control commands inherit from `GenericCommand` and interact with GEF's core subsystems and GDB's native functionality.

Sources: [gef.py:1-150](), [gef.py:146-147]()

## entry-break

The `entry-break` command automatically sets a breakpoint at the binary's entry point, eliminating the need to manually identify the entry address.

### Functionality

```mermaid
graph LR
    User["User: entry-break"] --> Cmd["EntryBreakCommand.do_invoke()"]
    Cmd --> GetBinary["gef.binary.entry_point"]
    GetBinary --> EntryPoint["Read ELF e_entry<br/>or equivalent"]
    EntryPoint --> SetBreak["gdb.Breakpoint(address)"]
    SetBreak --> Output["Print breakpoint info"]
```

**Diagram: entry-break Command Flow**

### Usage

```text
gef➤ entry-break
[+] Breakpoint set at entry point: 0x401040
```

The command queries the loaded binary's entry point through `gef.binary.entry_point`, which reads the appropriate file format header (e.g., ELF `e_entry` field for ELF binaries).

### Implementation Details

- Accesses `gef.binary` (instance of `FileFormat` class, typically `Elf`)
- Reads entry point from binary header: `e_entry` field for ELF format
- Creates GDB breakpoint using `gdb.Breakpoint` API
- Works with all supported binary formats registered in `__registered_file_formats__`

Sources: [gef.py:794-820](), [gef.py:866-976]()

## stepover

The `stepover` command enhances GDB's `next` command by providing architecture-aware instruction stepping with additional context and safety checks.

### Functionality

```mermaid
graph TB
    User["User: stepover [N]"] --> Parse["Parse instruction count"]
    Parse --> Loop["Loop N times"]
    Loop --> GetInstr["Get current instruction<br/>gef_get_instruction_at(pc)"]
    GetInstr --> CheckCall["Check if call instruction<br/>gef.arch.is_call()"]
    
    CheckCall -->|"Is call"| NextInstr["Execute next<br/>Step over call"]
    CheckCall -->|"Not call"| StepInstr["Execute stepi<br/>Step into"]
    
    NextInstr --> UpdateCtx["Update context display"]
    StepInstr --> UpdateCtx
    UpdateCtx --> Loop
```

**Diagram: stepover Command Execution Flow**

### Usage

```text
gef➤ stepover
   # Steps over one instruction

gef➤ stepover 5
   # Steps over five instructions
```

### Architecture Integration

The command uses the `Architecture` API to determine instruction types:

- Calls `gef.arch.is_call(address)` to identify call instructions
- Uses `gef.arch.is_ret(address)` to detect returns
- Leverages `gef.arch.is_branch_taken()` for conditional branches

This ensures correct behavior across different CPU architectures with varying instruction encodings and calling conventions.

Sources: [gef.py:146-149]()

## skipi

The `skipi` command allows skipping instruction execution by modifying the program counter, useful for bypassing problematic code or testing alternative execution paths.

### Functionality

```mermaid
graph TB
    User["User: skipi [N]"] --> Parse["Parse instruction count<br/>default: 1"]
    Parse --> GetPC["Read current PC<br/>gef.arch.pc"]
    GetPC --> GetInstr["Get instruction(s)<br/>gef_get_instruction_at()"]
    GetInstr --> CalcSize["Calculate total size<br/>sum of instruction.size()"]
    CalcSize --> NewPC["new_pc = pc + total_size"]
    NewPC --> SetPC["Set PC register<br/>gdb.execute('set $pc=...')"]
    SetPC --> Display["Display skipped instructions"]
```

**Diagram: skipi Command Operation**

### Usage

```text
gef➤ skipi
   # Skips current instruction

gef➤ skipi 3
   # Skips next 3 instructions
```

### Implementation Details

The command performs the following steps:

1. **Instruction Parsing**: Uses `gef_get_instruction_at()` to disassemble instructions starting at current PC
2. **Size Calculation**: Sums `Instruction.size()` for all instructions to skip
3. **PC Modification**: Updates program counter using GDB's register modification interface
4. **Safety**: Validates that target address is in executable memory

The `Instruction` class provides architecture-independent size information:

Sources: [gef.py:1242-1278]()

## trace-run

The `trace-run` command records all program counter (`$pc`) values during execution from the current location to a specified target address, enabling execution path visualization and analysis.

### Functionality

```mermaid
graph TB
    User["User: trace-run &lt;end_addr&gt;"] --> Parse["Parse target address"]
    Parse --> GetPC["current_pc = gef.arch.pc"]
    GetPC --> Loop["Execution loop"]
    
    Loop --> Execute["gdb.execute('stepi')"]
    Execute --> RecordPC["trace.append(gef.arch.pc)"]
    RecordPC --> CheckEnd{"current_pc == end_addr?"}
    
    CheckEnd -->|"No"| Loop
    CheckEnd -->|"Yes"| WriteFile["Write trace to file<br/>/tmp/gef-trace-{pid}.txt"]
    WriteFile --> Display["Display trace statistics"]
```

**Diagram: trace-run Execution Trace Collection**

### Usage

```text
gef➤ trace-run 0x401234
[+] Tracing execution from 0x401000 to 0x401234
[+] Recorded 1542 instructions
[+] Trace saved to /tmp/gef-trace-12345.txt
```

### Output Format

The trace file contains one program counter value per line:

```text
0x401000
0x401005
0x40100a
0x401020
...
```

### IDA Integration

The trace output integrates with the IDA Pro disassembler for visualization:

```mermaid
graph LR
    TraceFile["/tmp/gef-trace-*.txt"] --> IDAScript["ida_color_gdb_trace.py"]
    IDAScript --> ParseTrace["Parse PC addresses"]
    ParseTrace --> ColorBlocks["Color basic blocks<br/>in IDA disassembly"]
    ColorBlocks --> Visual["Visual execution path<br/>in IDA"]
```

**Diagram: trace-run IDA Integration Workflow**

The companion IDA script `ida_color_gdb_trace.py` reads the trace file and colors executed basic blocks in the IDA disassembly view, providing visual feedback on the execution path taken.

### Use Cases

1. **Path Coverage Analysis**: Identify which code paths were executed
2. **Algorithm Understanding**: Visualize complex control flow
3. **Exploit Development**: Track execution through vulnerable code
4. **Debugging**: Understand unexpected program behavior

Sources: [docs/commands/trace-run.md:1-20]()

## stub

The `stub` command generates function stub implementations, useful for testing, mocking dependencies, or bypassing unimplemented functions during debugging.

### Functionality

```mermaid
graph TB
    User["User: stub [address] [retval]"] --> Parse["Parse arguments"]
    Parse --> GetFunc["Resolve function address"]
    GetFunc --> GetSig["Analyze function signature<br/>parameters, return type"]
    GetSig --> GenCode["Generate stub code"]
    
    GenCode --> SetBreak["Set breakpoint at function"]
    SetBreak --> DefineCmd["Define breakpoint command"]
    DefineCmd --> SetRegs["Set return value register<br/>gef.arch.return_register"]
    SetRegs --> SetPC["Set PC to return address"]
    SetPC --> Continue["Continue execution"]
```

**Diagram: stub Command Implementation Flow**

### Usage

```text
gef➤ stub some_function 0x42
   # Function returns 0x42 when called

gef➤ stub 0x401234 0
   # Address returns 0 when reached
```

### Architecture Considerations

The stub command must handle architecture-specific return conventions:

| Architecture | Return Register | Return Mechanism |
|--------------|-----------------|------------------|
| x86-64 | `rax` | Value in register |
| x86-32 | `eax` | Value in register |
| ARM | `r0` | Value in register |
| AARCH64 | `x0` | Value in register |
| MIPS | `v0` | Value in register |

The command uses `gef.arch.return_register` to set the appropriate return value register.

Sources: [gef.py:146-149]()

## Execution Control Integration

### Relationship with Context System

All execution control commands integrate with GEF's context display system:

```mermaid
graph TB
    ExecCmd["Execution Control Command"] --> Execute["Execute GDB command<br/>stepi/next/continue"]
    Execute --> StopEvent["GDB stop event triggered"]
    StopEvent --> ContextUpdate["ContextCommand.update_registers()"]
    ContextUpdate --> Display["Display updated context<br/>registers, stack, code"]
    
    Display --> ShowPC["Highlight current PC"]
    Display --> ShowRegs["Show register changes"]
    Display --> ShowStack["Update stack view"]
```

**Diagram: Context Display Integration**

After each execution step, the `ContextCommand` automatically refreshes, showing:
- Updated register values with changes highlighted
- Current instruction with surrounding disassembly
- Stack contents at current stack pointer
- Source code if available

Sources: [gef.py:146-149]()

### Common Execution Patterns

```mermaid
graph LR
    Start["Program Start"] --> Entry["entry-break<br/>Break at entry"]
    Entry --> Explore["stepover/skipi<br/>Navigate code"]
    Explore --> Trace["trace-run<br/>Record path"]
    Trace --> Analyze["Analyze trace<br/>in IDA/tools"]
    
    Explore --> Stub["stub<br/>Mock functions"]
    Stub --> Continue["Continue execution<br/>with stubs"]
```

**Diagram: Typical Execution Control Workflow**

### Performance Considerations

Execution tracing commands (`trace-run`) can generate large amounts of data:

- **Memory Usage**: Each PC value occupies 4-8 bytes depending on architecture
- **Execution Time**: Tracing slows execution significantly (single-stepping overhead)
- **File Size**: Long traces produce large output files

For long-running traces, consider:
- Setting reasonable end addresses to limit trace size
- Using conditional breakpoints to trace specific code regions
- Combining with `gef config context.enable 0` to disable context display during tracing

Sources: [docs/commands/trace-run.md:1-20]()

## Error Handling

Execution control commands implement safety checks:

| Error Condition | Detection | Handling |
|----------------|-----------|----------|
| Invalid address | Address validation | Print error, abort command |
| No binary loaded | Check `gef.binary` | Print warning message |
| Invalid instruction | Disassembly failure | Skip or warn |
| Unmapped memory | Memory access check | Abort execution |
| Architecture mismatch | Compare with `gef.arch` | Use fallback behavior |

When errors occur, commands print descriptive messages and preserve debugging state rather than crashing GDB.

Sources: [gef.py:276-277]()

## Command Registration

All execution control commands follow GEF's command registration pattern:

```mermaid
graph TB
    CmdClass["Command Class<br/>inherits GenericCommand"] --> Decorator["@register decorator"]
    Decorator --> RegisterSet["__registered_commands__<br/>global set"]
    RegisterSet --> GefSetup["gef.setup()<br/>during initialization"]
    GefSetup --> LoadCmd["Load and instantiate<br/>command instances"]
    LoadCmd --> GDBRegister["Register with GDB<br/>gdb.Command()"]
```

**Diagram: Command Registration Flow**

Commands are registered in the global `__registered_commands__` set and loaded during GEF initialization via the `gef.setup()` method.

Sources: [gef.py:146-147]()

---

# Page: Remote Debugging

# Remote Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/config.md](docs/config.md)
- [docs/index.md](docs/index.md)
- [gef.py](gef.py)
- [tests/api/misc.py](tests/api/misc.py)
- [tests/commands/gef_remote.py](tests/commands/gef_remote.py)
- [tests/utils.py](tests/utils.py)

</details>



## Purpose and Scope

This document explains GEF's remote debugging capabilities, which enable debugging processes running on remote systems or in emulated environments. GEF supports two primary remote debugging modes: `gdbserver` for native remote debugging and `qemu-user` for emulating different architectures. The `gef-remote` command provides a unified interface for establishing and managing remote debugging sessions.

For information about the testing infrastructure that uses these remote debugging capabilities, see [Testing Infrastructure](#7).

---

## Overview

GEF extends GDB's native remote debugging capabilities by automatically handling common setup tasks, managing remote session state, and adapting file path resolution for cross-system debugging. Remote debugging is essential when:

- Debugging embedded systems or IoT devices
- Analyzing binaries compiled for different architectures
- Debugging processes in isolated environments (containers, VMs)
- Working with Android/mobile applications

GEF tracks remote debugging state through the `gef.session.remote` object, which maintains connection details, local file paths, process IDs, and the debugging mode.

**Sources:** [gef.py:375-386](), [docs/index.md:61-73]()

---

## Remote Debugging Architecture

```mermaid
graph TB
    subgraph "Local System"
        GDB["GDB with GEF"]
        GEF_CMD["gef-remote command"]
        LOCAL_FILES["Local Binary Copy<br/>/tmp/gef/*"]
    end
    
    subgraph "Remote Session State"
        REMOTE_OBJ["gef.session.remote<br/>RemoteSession object"]
        MODE["mode: GDBSERVER | QEMU"]
        TARGET["target: host:port"]
        LOCAL_PATH["local: /tmp/gef/..."]
        PID["pid: process ID"]
    end
    
    subgraph "Remote Target Options"
        GDBSERVER["gdbserver<br/>Native Remote Debugging"]
        QEMU_USER["qemu-user<br/>Architecture Emulation"]
    end
    
    subgraph "Remote System / Emulator"
        REMOTE_PROC["Target Process"]
        REMOTE_FILES["Binary Files"]
    end
    
    GEF_CMD -->|"establishes connection"| REMOTE_OBJ
    REMOTE_OBJ -->|"connects via"| GDBSERVER
    REMOTE_OBJ -->|"connects via"| QEMU_USER
    GDBSERVER -->|"debugs"| REMOTE_PROC
    QEMU_USER -->|"emulates & debugs"| REMOTE_PROC
    REMOTE_OBJ -->|"downloads"| REMOTE_FILES
    REMOTE_FILES -->|"stored as"| LOCAL_FILES
    GDB -->|"reads symbols from"| LOCAL_FILES
```

**Sources:** [tests/commands/gef_remote.py:26-59](), [gef.py:710-750]()

---

## RemoteSession Object

The `RemoteSession` object tracks all state related to a remote debugging session. When a remote connection is established, GEF creates this object and stores it in `gef.session.remote`.

### RemoteSession Structure

| Attribute | Type | Description |
|-----------|------|-------------|
| `target` | `str` | Remote endpoint in format `host:port` |
| `local` | `pathlib.Path` | Local directory containing downloaded files |
| `pid` | `int` | Process ID of the remote target |
| `mode` | `str` | Debugging mode: `"GDBSERVER"` or `"QEMU"` |
| `root` | `pathlib.Path` | Root directory for path resolution |

### Session Detection

GEF provides helper functions to detect and respond to remote debugging sessions:

- `is_remote_debug()` - Returns `True` if a remote session is active
- `@only_if_gdb_target_local` - Decorator that prevents command execution in remote sessions

**Sources:** [tests/commands/gef_remote.py:37-40](), [gef.py:375-386]()

---

## The gef-remote Command

### Command Syntax

```text
gef-remote [OPTIONS] HOST PORT
```

### Options

| Option | Description |
|--------|-------------|
| `--qemu-user` | Enable QEMU user-mode emulation |
| `--qemu-binary PATH` | Specify the binary to debug (required with `--qemu-user`) |

### gdbserver Mode

For native remote debugging using `gdbserver`:

```text
# On remote system: start gdbserver
remote$ gdbserver 0.0.0.0:1234 /path/to/binary

# On local system: connect with GEF
local$ gdb -q
gef➤ gef-remote REMOTE_IP 1234
```

This mode establishes a `RemoteSession` with `mode="GDBSERVER"`. The command automatically downloads the remote binary to a local temporary directory and configures symbol resolution.

### QEMU User Mode

For cross-architecture debugging using QEMU user-mode emulation:

```text
# Start qemu-user with GDB stub
local$ qemu-x86_64 -g 1234 /path/to/binary &

# Connect with GEF
local$ gdb -q
gef➤ gef-remote --qemu-user --qemu-binary /path/to/binary localhost 1234
```

This mode establishes a `RemoteSession` with `mode="QEMU"`. The `--qemu-binary` option is required because QEMU does not provide file path information through the remote protocol.

**Sources:** [tests/commands/gef_remote.py:26-59](), [docs/index.md:61-73]()

---

## Remote vs Local Debugging Comparison

```mermaid
flowchart TB
    START["GDB Session Start"]
    CHECK_REMOTE{"is_remote_debug()"}
    
    subgraph "Local Debugging Path"
        LOCAL_FILE["Binary path from GDB<br/>gdb.current_progspace().filename"]
        LOCAL_RESOLVE["Direct file access"]
        LOCAL_MAPS["Read /proc/PID/maps"]
        LOCAL_SYMBOLS["Load symbols directly"]
    end
    
    subgraph "Remote Debugging Path"
        REMOTE_SESSION["RemoteSession object<br/>gef.session.remote"]
        DOWNLOAD["Download binary to<br/>gef.session.remote.local"]
        SEARCH_PATH["Search in remote.root<br/>Handle symlinks & versions"]
        REMOTE_SYMBOLS["Load symbols from<br/>downloaded copy"]
    end
    
    START --> CHECK_REMOTE
    CHECK_REMOTE -->|"False"| LOCAL_FILE
    CHECK_REMOTE -->|"True"| REMOTE_SESSION
    
    LOCAL_FILE --> LOCAL_RESOLVE
    LOCAL_RESOLVE --> LOCAL_MAPS
    LOCAL_MAPS --> LOCAL_SYMBOLS
    
    REMOTE_SESSION --> DOWNLOAD
    DOWNLOAD --> SEARCH_PATH
    SEARCH_PATH --> REMOTE_SYMBOLS
```

### Key Differences

| Aspect | Local Debugging | Remote Debugging |
|--------|----------------|------------------|
| File paths | Direct access to filesystem | Paths reference remote system |
| Binary location | Original location | Downloaded to `/tmp/gef/` |
| `/proc` access | Direct read | Not available |
| Symbol loading | From original files | From downloaded copies |
| Path resolution | Standard | Requires `Section.realpath` logic |

**Sources:** [gef.py:710-750](), [gef.py:375-386]()

---

## Path Resolution in Remote Sessions

One of the most complex aspects of remote debugging is resolving file paths that reference the remote filesystem. GEF implements sophisticated path resolution in the `Section.realpath` property.

### Path Resolution Algorithm

```mermaid
flowchart TD
    START["Section.realpath"]
    CHECK{"gef.session.remote<br/>is None?"}
    
    CHECK -->|"Yes<br/>(Local)"| RETURN_PATH["return self.path"]
    CHECK -->|"No<br/>(Remote)"| SEARCH["_search_for_realpath()"]
    
    SEARCH --> TRY1["Try: remote.root / path"]
    TRY1 --> EXISTS1{"File exists?"}
    EXISTS1 -->|"Yes"| RETURN1["return candidate"]
    EXISTS1 -->|"No"| TRY2["Try: Strip version suffixes<br/>e.g., libc.so.6 -> libc.so"]
    
    TRY2 --> EXISTS2{"File exists?"}
    EXISTS2 -->|"Yes"| RETURN2["return candidate"]
    EXISTS2 -->|"No"| TRY3["Try: Remove /usr prefix<br/>e.g., /usr/lib -> /lib"]
    
    TRY3 --> EXISTS3{"File exists?"}
    EXISTS3 -->|"Yes"| RETURN3["return candidate"]
    EXISTS3 -->|"No"| TRY4["Try: Remove /usr and<br/>strip versions"]
    
    TRY4 --> EXISTS4{"File exists?"}
    EXISTS4 -->|"Yes"| RETURN4["return candidate"]
    EXISTS4 -->|"No"| ERROR["raise FileNotFoundError"]
```

### Version Suffix Handling

The `_search_for_realpath_without_versions()` method handles shared libraries that include version suffixes:

- Matches pattern: `^(.*)\\.(\d*)$`
- Iteratively strips numeric suffixes
- Example: `libc.so.6` → `libc.so.6` → `libc.so`

This is necessary because GDB may report versioned library paths from the remote system, but the local copies may not include version suffixes.

### Symlink Resolution

Common scenarios handled:

1. **`/lib` vs `/usr/lib` symlinks**: Many systems symlink `/lib` to `/usr/lib`. GEF tries both paths.
2. **Multi-architecture paths**: Handles paths like `/lib/x86_64-linux-gnu/`
3. **Build-id based paths**: Resolves `.build-id/` directory structures

**Sources:** [gef.py:695-750]()

---

## Testing Infrastructure Integration

GEF's testing infrastructure extensively uses remote debugging capabilities to validate functionality across different scenarios.

### Test Utilities

The `tests/utils.py` module provides helper functions for managing remote debugging sessions in tests:

#### gdbserver Session Management

```python
# Context manager for gdbserver lifecycle
with gdbserver_session(port=1234, exe=binary):
    # gdbserver is running
    gdb.execute(f"gef-remote localhost 1234")
    # Run tests
# gdbserver is automatically stopped
```

**Implementation:**
- `start_gdbserver(exe, host, port)` - Launches `gdbserver` subprocess
- `stop_gdbserver(gdbserver)` - Terminates and waits for cleanup
- `gdbserver_session()` - Context manager combining both

#### QEMU User Session Management

```python
# Context manager for qemu-user lifecycle
with qemuuser_session(port=1234, exe=binary):
    # qemu-user is running with GDB stub
    cmd = f"gef-remote --qemu-user --qemu-binary {binary} localhost 1234"
    gdb.execute(cmd)
    # Run tests
# qemu-user is automatically stopped
```

**Implementation:**
- `start_qemuuser(exe, port)` - Launches `qemu-*` with `-g` flag
- `stop_qemuuser(process)` - Terminates emulator
- `qemuuser_session()` - Context manager combining both

**Sources:** [tests/utils.py:98-169](), [tests/commands/gef_remote.py:1-76]()

---

## Session State Verification

The `RemoteSession` object can be inspected to verify connection state:

```python
# Check if remote session is active
if gef.session.remote:
    print(f"Connected to: {gef.session.remote.target}")
    print(f"Local files: {gef.session.remote.local}")
    print(f"Mode: {gef.session.remote.mode}")
    print(f"PID: {gef.session.remote.pid}")
```

### String Representation

The `RemoteSession.__str__()` method provides a comprehensive summary:

```text
RemoteSession(target='192.168.1.100:1234', local='/tmp/gef/gef-1234', pid=5678, mode=GDBSERVER)
```

**Sources:** [tests/commands/gef_remote.py:37-40](), [tests/commands/gef_remote.py:57-59]()

---

## Standard target remote Command

GEF also supports GDB's standard `target remote` command. When this command is used instead of `gef-remote`, GEF automatically creates a `RemoteSession` object with limited information:

```text
gef➤ target remote 192.168.1.100:1234
```

This creates a `RemoteSession` with:
- `target`: Set to `:0` (placeholder)
- `pid`: Detected from connection
- `mode`: Set to `GDBSERVER`
- `local`: Generated temporary directory

**Note:** Using `target remote` provides less functionality than `gef-remote` because it cannot automatically download the binary or configure paths. The `gef-remote` command is recommended for full feature support.

**Sources:** [tests/commands/gef_remote.py:61-75]()

---

## Command Restrictions in Remote Mode

Some GEF commands require local system access and are automatically disabled during remote debugging. These commands use the `@only_if_gdb_target_local` decorator:

```python
@only_if_gdb_target_local
def do_invoke(self, argv):
    # This command only works for local debugging
    ...
```

When executed in a remote session, these commands display:

```text
[!] This command cannot work for remote sessions.
```

Commands that typically require local access include those that:
- Read from `/proc/<pid>/` directly
- Execute system commands on the target
- Modify files on the target filesystem
- Require specific kernel features

**Sources:** [gef.py:375-386]()

---

## Configuration Constants

### Default Settings

| Constant | Value | Purpose |
|----------|-------|---------|
| `GDBSERVER_DEFAULT_HOST` | `"localhost"` | Default hostname for connections |
| `GDBSERVER_DEFAULT_PORT` | `1234` | Default port for remote debugging |
| `GDBSERVER_BINARY` | `which("gdbserver")` | Path to gdbserver executable |
| `QEMU_USER_X64_BINARY` | `which("qemu-x86_64")` | Path to QEMU user emulator |

These constants are defined in the test utilities but reflect common conventions used throughout GEF's remote debugging implementation.

**Sources:** [tests/utils.py:42-48]()

---

## Troubleshooting Remote Sessions

### Common Issues

1. **Binary not found**: Ensure the remote binary path is accessible from the local system
2. **Symbol loading failures**: Verify the downloaded binary matches the remote version
3. **Path resolution errors**: Check that `gef.session.remote.root` points to the correct directory
4. **Connection timeouts**: Increase wait time after starting gdbserver/qemu-user

### Debug Mode

Enable GEF debug mode to see detailed remote session information:

```text
gef➤ gef config gef.debug True
```

This provides verbose output about path resolution attempts, file downloads, and session state changes.

**Sources:** [tests/api/misc.py:51-60]()

---

# Page: Extension System

# Extending GEF

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [gef.py](gef.py)
- [scripts/gef-extras.sh](scripts/gef-extras.sh)
- [scripts/generate-api-docs.sh](scripts/generate-api-docs.sh)

</details>



GEF (GDB Enhanced Features) provides a framework for extending GDB's debugging capabilities through custom commands, context panes, and architecture support. This document explains how developers can create extensions for GEF, leveraging its API to build powerful debugging tools.

## Overview of Extension Mechanisms

GEF offers multiple extension points that allow developers to enhance its functionality. These extension mechanisms enable you to create custom commands, add new context panes to the interface, and even add support for additional architectures.

```mermaid
graph TD
    subgraph "GEF Extension System"
        ExtensionMech["Extension Mechanism"]
        CmdSystem["Command System"]
        CtxSystem["Context System"]
        APIUtils["API Utilities"]
    end
    
    ExtensionMech --> CmdSystem
    ExtensionMech --> CtxSystem
    ExtensionMech --> APIUtils
    
    CmdSystem --> GenCmd["GenericCommand Base Class"]
    CmdSystem --> Register["@register Decorator"]
    CmdSystem --> CmdRegistry["Command Registry"]
    
    CtxSystem --> CtxPane["Context Panes"]
    CtxSystem --> CtxLayout["Context Layout"]
    
    APIUtils --> MemAccess["Memory Access API"]
    APIUtils --> RegAccess["Register Access API"]
    APIUtils --> ArchAPI["Architecture API"]
    APIUtils --> Helpers["Helper Functions"]
```

Sources: [docs/api.md:2-12]()

## Creating Custom Commands

The most common way to extend GEF is by creating custom commands. Each command in GEF is implemented as a Python class that inherits from `GenericCommand` and is registered using the `@register` decorator.

### Command Structure and Registration

```mermaid
graph TD
    subgraph "Command Registration Process"
        Developer["Developer"] -->|"Creates"| CommandClass["Command Class"]
        CommandClass -->|"Inherits from"| GenericCommand["GenericCommand"]
        CommandClass -->|"Decorated with"| RegisterDecorator["@register"]
        RegisterDecorator -->|"Registers in"| CommandRegistry["Command Registry"]
        CommandRegistry -->|"Makes available in"| GDB["GDB Prompt"]
    end
    
    subgraph "Command Class Structure"
        GenericCommand -->|"requires"| cmdline["_cmdline_: command name"]
        GenericCommand -->|"requires"| syntax["_syntax_: usage format"]
        GenericCommand -->|"requires"| do_invoke["do_invoke(argv): implementation"]
        GenericCommand -->|"optional"| examples["_examples_: usage examples"]
        GenericCommand -->|"optional"| aliases["_aliases_: command aliases"]
    end
```

A basic command requires:
- Inheritance from `GenericCommand`
- A `_cmdline_` attribute (the command to type at the GDB prompt)
- A `_syntax_` attribute (for help menu generation)
- A `do_invoke(self, argv)` method containing the command's implementation

Sources: [docs/api.md:15-34](), [docs/api.md:55-65]()

### Quick Start Example

Here is a minimal example of a custom GEF command:

```python
@register
class NewCommand(GenericCommand):
    """Dummy new command."""
    _cmdline_ = "newcmd"
    _syntax_  = f"{_cmdline_}"
    # optionally
    # _examples_ = [f"{_cmdline_} arg1 ...", ]
    # _aliases_ = ["alias_to_cmdline", ]

    @only_if_gdb_running         # ensures that the debug session is started
    def do_invoke(self, argv):
        # let's say we want to print some info about the architecture of the current binary
        print(f"gef.arch={gef.arch}")
        # or showing the current $pc
        print(f"gef.arch.pc={gef.arch.pc:#x}")
```

To load the command, save it to a file and use:

```
gef➤ source /path/to/newcmd.py
[+] Loading 'NewCommand'
```

Sources: [docs/api.md:15-49]()

### Command Argument Parsing

GEF provides a decorator for parsing command arguments that leverages Python's `argparse` module:

```python
@register
class MyCommand(GenericCommand):
    _cmdline_ = "mycommand"
    _syntax_  = f"{_cmdline_}"

    @parse_arguments({"foo": [1,]}, {"--bleh": "", ("--blah", "-l"): False})
    def do_invoke(self, argv, *args, **kwargs):
      args = kwargs["arguments"]
      if args.foo == 1: ...
      if args.blah == True: ...
```

When using this command with arguments:
```
gef➤ mycommand --blah 3 14 159 2653
```

The `args` object will contain:
- `args.foo` as `[3, 14, 159, 2653]` (a list of integers from user input)
- `args.bleh` as `""` (the default value)
- `args.blah` as `True` (set to True because the flag was provided)

The `parse_arguments` decorator accepts two dictionaries:
- Required arguments with their default values
- Optional arguments with their default values (prefixed with `--`)

Sources: [docs/api.md:208-260]()

## Customizing Context Panes

GEF's context display can be extended with custom panes that show information when the debugged program breaks.

```mermaid
graph TD
    subgraph "Context Pane System"
        register_pane["register_external_context_pane()"]
        display_func["display_pane_function()"]
        title_func["pane_title_function()"]
        condition_func["condition_function()"]
        
        register_pane -->|"requires"| display_func
        register_pane -->|"requires"| title_func
        register_pane -->|"optional"| condition_func
        
        display_func -->|"uses"| gef_print["gef_print()"]
        title_func -->|"returns"| title_str["Title String or None"]
        condition_func -->|"returns"| boolean["Boolean (show/hide)"]
    end
    
    subgraph "Context Layout"
        config["gef.config['context.layout']"]
        panes["Ordered List of Panes"]
        
        config --> panes
        register_pane -->|"adds to"| panes
    end
```

### Creating a Context Pane

```python
__start_time__ = int(time.time())

def wasted_time_debugging():
    gef_print("You have wasted {} seconds!".format(int(time.time()) - __start_time__))

def wasted_time_debugging_title():
    return "wasted:time:debugging:{}".format(int(time.time()) - __start_time__)

register_external_context_pane("wasted_time_debugging", wasted_time_debugging, wasted_time_debugging_title)
```

The context pane API has three components:
1. `pane_name`: String identifier used in settings
2. `display_pane_function`: Function that uses `gef_print()` to output content
3. `pane_title_function`: Function that returns the pane title or None
4. `condition` (optional): Function that determines whether to show the pane

Sources: [docs/api.md:77-103](), [docs/api.md:106-123]()

### Context Layout Mapping

GEF also supports registering new mappings for existing panes in the context layout:

```python
register_external_context_layout_mapping(
    current_pane_name,    # Name of existing pane in the layout
    display_pane_function, # Function that prints pane content
    pane_title_function,   # Function that returns title
    condition              # Optional condition function
)
```

This allows you to override the display of a pane that's already part of the layout configuration.

Sources: [docs/api.md:125-147]()

## Adding Architecture Support

GEF supports extending its architecture system to handle new processor types or specialized versions of existing architectures.

```mermaid
graph TD
    subgraph "Architecture Extension System"
        ArchBase["Architecture Base Class"]
        CustomArch["Your Custom Architecture Class"]
        
        ArchBase -->|"inherited by"| CustomArch
        CustomArch -->|"implements"| supports_gdb_arch["supports_gdb_arch(gdb_arch: str) -> Optional[bool]"]
        CustomArch -->|"overrides"| register["register(name: str) -> int"]
        CustomArch -->|"overrides"| flag_register["flag_register_to_human(val: Optional[int]) -> str"]
        CustomArch -->|"defines"| pc["pc property"]
        CustomArch -->|"defines"| sp["sp property"]
        CustomArch -->|"defines"| fp["fp property"]
        CustomArch -->|"implements"| insn_methods["instruction analysis methods"]
    end
    
    subgraph "Architecture Selection"
        GEF["GEF"]
        GDB["GDB"]
        
        GDB -->|"reports architecture"| GEF
        GEF -->|"selects appropriate"| CustomArch
    end
```

New architectures are created by inheriting from the `Architecture` class and implementing the required methods and properties. Architecture support can be found in GEF-extras.

The `supports_gdb_arch()` static method can be implemented to help GEF determine if the custom architecture should be used for a particular target:

```python
@staticmethod
def supports_gdb_arch(gdb_arch: str) -> Optional[bool]:
    return bool(re.search("^armv.*-m$", gdb_arch))
```

Sources: [docs/api.md:263-286]()

## Using GEF's API

GEF provides a comprehensive API for accessing memory, registers, and other debugging information.

### Memory Access

```python
# Read memory
data = gef.memory.read(parse_address("$pc"), length=0x20)

# Print hexdump
print(hexdump(data))

# Access memory layout
for section in gef.memory.maps:
    print(f"{section.page_start:#x} -> {section.page_end:#x}")
```

### Architecture Information

```python
# Current instruction pointer
pc = gef.arch.pc

# Register value
reg_value = gef.arch.register("rax")

# Disassemble current instruction
insn = gef_current_instruction(gef.arch.pc)
```

Other useful functions include:

- `gef_disassemble(addr, nb_insn, nb_prev)`: Disassemble instructions around an address
- `hexdump(source, length, separator, show_raw, show_symbol, base)`: Generate a hexdump of memory
- `parse_address(address)`: Convert various address formats to integers
- `only_if_gdb_running`: Decorator to ensure GDB is debugging a process
- `only_if_gdb_target_local`: Decorator to ensure debugging a local target

Sources: [docs/api.md:169-203](), [docs/api.md:313-334](), [docs/api.md:806-822]()

## API Reference and Decorators

GEF includes several decorators that enhance command functionality:

- `@only_if_gdb_running`: Execute only if a debugging session is active
- `@only_if_gdb_target_local`: Execute only if debugging a local target
- `@experimental_feature`: Mark a feature as experimental
- `@deprecated`: Mark a function as deprecated

For a complete reference of the API offered by GEF, you can access the documentation from the GDB prompt:

```
gef➤ pi help(Architecture)
```

Or from outside GDB:

```
gdb -q -ex 'pi help(hexdump)' -ex quit
```

Sources: [docs/api.md:151-165](), [docs/api.md:313-361]()

## Distribution Through GEF-Extras

For sharing your extensions with the broader community, GEF maintains a dedicated repository called [gef-extras](https://github.com/hugsy/gef-extras) which hosts external scripts.

```mermaid
graph LR
    subgraph "Extension Distribution"
        Dev["Developer"] -->|"Creates"| Extension["GEF Extension"]
        Extension -->|"Shared via"| GEFExtras["gef-extras Repository"]
        GEFExtras -->|"Installed by"| Users["GEF Users"]
        Users -->|"Configure with"| GEFConfig["gef config gef.extra_plugins_dir"]
    end
```

Valuable extensions may eventually be integrated into the main GEF codebase. The gef-extras repository can be installed using the provided installation script.

Sources: [docs/api.md:10-12](), [scripts/gef-extras.sh:1-51]()

## Conclusion

Extending GEF allows you to enhance your debugging workflow with custom functionality. By leveraging GEF's API and extension mechanisms, you can create commands tailored to your specific needs, customize the context display, and even add support for new architectures.

For more detailed documentation, refer to the complete [API Reference](api/gef.md) and explore the examples in the [gef-extras repository](https://github.com/hugsy/gef-extras).

---

# Page: Extension API Overview

# Extension API Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [docs/api/gef.md](docs/api/gef.md)
- [scripts/gef-extras.sh](scripts/gef-extras.sh)
- [scripts/generate-api-docs.sh](scripts/generate-api-docs.sh)
- [scripts/new-release.py](scripts/new-release.py)

</details>



## Purpose and Scope

This document provides documentation of GEF's core extension mechanisms for developers who want to extend GEF with custom commands, functions, or architecture support. GEF's extension API is designed to be simple and consistent, requiring minimal code to create powerful debugging extensions.

## Extension Philosophy

GEF extensions follow a decorator-based registration pattern. The `@register` decorator automatically registers classes with GEF's command or function system. This approach eliminates boilerplate code and makes extension development straightforward.

**Title: GEF Extension Architecture**

```mermaid
flowchart TB
    subgraph "Extension Entry Points"
        Register["@register decorator"]
        
        Register --> GenCmd["GenericCommand"]
        Register --> GenFunc["GenericFunction"]
    end
    
    subgraph "Extension Types"
        GenCmd --> CustomCmd["Custom Commands<br/>(e.g., NewCommand)"]
        GenFunc --> ConvFunc["Convenience Functions<br/>(callable from GDB)"]
        
        ArchBase["Architecture base class"] --> CustomArch["Custom Architectures<br/>(e.g., ARM Cortex-M)"]
    end
    
    subgraph "Loading Mechanism"
        Source["source /path/to/script.py"]
        GdbInit["~/.gdbinit"]
        
        Source --> LoadExt["Extension Loaded"]
        GdbInit --> Source
    end
    
    CustomCmd --> LoadExt
    ConvFunc --> LoadExt
    CustomArch --> LoadExt
```

Sources: [docs/api.md:1-75](), [docs/api.md:262-287]()
</thinking>

The GEF extension system provides three primary extension points:

1. **Commands**: Inherit from `GenericCommand` to create new GDB commands
2. **Functions**: Inherit from `GenericFunction` to create GDB convenience functions
3. **Architectures**: Inherit from `Architecture` to add CPU architecture support

Sources: [docs/api.md:18-34](), [docs/api.md:262-287](), [docs/api/gef.md:1884-1914]()

## The @register Decorator

The `@register` decorator is the primary mechanism for registering extensions with GEF. It automatically detects whether the class is a command or function and registers it appropriately.

**Title: @register Decorator Usage Pattern**

```mermaid
flowchart LR
    subgraph "Decorator Application"
        DecoratorSyntax["@register<br/>class NewCommand(GenericCommand)"]
        
        DecoratorSyntax --> Detection["Type Detection"]
        
        Detection --> IsCommand{Is GenericCommand?}
        Detection --> IsFunction{Is GenericFunction?}
        
        IsCommand -->|Yes| RegCmd["Register as GDB command"]
        IsFunction -->|Yes| RegFunc["Register as GDB function"]
    end
    
    RegCmd --> Available["Available in GDB prompt"]
    RegFunc --> Available
```

Sources: [docs/api.md:18-34](), [docs/api/gef.md:1884-1893]()

The `@register` decorator handles all registration logic internally. Developers simply apply it to their class definition:

```python
@register
class MyCommand(GenericCommand):
    """My custom command."""
    _cmdline_ = "mycommand"
    _syntax_ = "mycommand [args]"
    
    def do_invoke(self, argv):
        # Command implementation
        pass
```

**Deprecated Decorators**: Previous versions of GEF used `@register_command`, `@register_external_command`, `@register_priority_command`, and `@register_function`. These are deprecated and should be replaced with `@register`.

Sources: [docs/api.md:18-34](), [docs/api/gef.md:1835-1914]()

## GenericCommand Base Class

`GenericCommand` is the base class for all GEF commands. Commands inherit from this class and implement required attributes and methods.

**Title: GenericCommand Class Structure**

```mermaid
classDiagram
    class GenericCommand {
        +_cmdline_: str
        +_syntax_: str
        +_examples_: List[str]
        +_aliases_: List[str]
        +do_invoke(argv): None
        +pre_load(): None
        +post_load(): None
    }
    
    GenericCommand <|-- NewCommand
    GenericCommand <|-- HeapCommand
    GenericCommand <|-- ChecksecCommand
    
    class NewCommand {
        +_cmdline_ = "newcmd"
        +_syntax_ = "newcmd [options]"
        +do_invoke(argv)
    }
    
    note for GenericCommand "Required: _cmdline_, _syntax_, do_invoke()\nOptional: _examples_, _aliases_"
```

Sources: [docs/api.md:18-75]()

### Required Attributes and Methods

| Attribute/Method | Type | Required | Description |
|------------------|------|----------|-------------|
| `_cmdline_` | str | Yes | The command name as typed in GDB |
| `_syntax_` | str | Yes | Command syntax for help display |
| `do_invoke(self, argv)` | method | Yes | Command implementation, receives argument list |
| `_examples_` | List[str] | No | Usage examples shown in help |
| `_aliases_` | List[str] | No | Alternative command names |

Sources: [docs/api.md:55-60]()

### Minimal Command Example

```python
@register
class NewCommand(GenericCommand):
    """Dummy new command."""
    _cmdline_ = "newcmd"
    _syntax_  = f"{_cmdline_}"

    @only_if_gdb_running
    def do_invoke(self, argv):
        print(f"gef.arch={gef.arch}")
        print(f"gef.arch.pc={gef.arch.pc:#x}")
```

Sources: [docs/api.md:18-34]()

### Command Lifecycle

Commands can implement optional lifecycle methods:

- `pre_load()`: Called before command registration
- `post_load()`: Called after command registration
- `do_invoke(argv)`: Called when command is executed

Sources: [docs/api.md:53-75]()

## GenericFunction Base Class

`GenericFunction` creates GDB convenience functions that can be called from GDB expressions. These functions are accessible using the `$` prefix in GDB.

**Title: GenericFunction Registration and Usage**

```mermaid
flowchart TB
    subgraph "Function Definition"
        Define["@register<br/>class MyFunc(GenericFunction)"]
        Define --> Implement["def invoke(*args)"]
    end
    
    subgraph "GDB Usage"
        GdbExpr["GDB Expression:<br/>print $my_func(0x1234)"]
        GdbCond["Conditional BP:<br/>break *0x400000 if $my_func($rip)"]
    end
    
    Implement --> Register["Registered as $my_func"]
    Register --> GdbExpr
    Register --> GdbCond
```

Sources: [docs/api/gef.md:1902-1914]()

Convenience functions differ from commands in that they:
- Return values that can be used in GDB expressions
- Are called with `$function_name(args)` syntax
- Can be used in conditional breakpoints and watch expressions

Sources: [docs/api/gef.md:1902-1914]()

## Architecture Base Class

The `Architecture` class provides an abstraction layer for CPU architectures. Custom architectures inherit from this class to add support for new CPU types.

**Title: Architecture Class Interface**

```mermaid
classDiagram
    class Architecture {
        <<abstract>>
        +arch: str
        +mode: str
        +all_registers: List[str]
        +instruction_length: int
        +ptrsize: int
        +endianness: Endianness
        +pc: int
        +sp: int
        +fp: int
        +register(name): int
        +flag_register_to_human(val): str
        +is_call(insn): bool
        +is_ret(insn): bool
        +is_conditional_branch(insn): bool
        +is_branch_taken(insn): Tuple[bool, str]
        +get_ith_parameter(i, in_func): Tuple[str, int]
        +get_ra(insn, frame): int
        +mprotect_asm(addr, size, perm): str
        +supports_gdb_arch(gdb_arch): Optional[bool]
    }
    
    Architecture <|-- X86
    Architecture <|-- ARM
    Architecture <|-- MIPS
    Architecture <|-- PowerPC
    Architecture <|-- SPARC
    Architecture <|-- RISCV
    
    X86 <|-- X86_64
    ARM <|-- AARCH64
    MIPS <|-- MIPS64
```

Sources: [docs/api.md:262-287](), [docs/api/gef.md:1918-2185]()

### Required Architecture Properties

| Property | Type | Description |
|----------|------|-------------|
| `arch` | str | Architecture name (e.g., "X86", "ARM") |
| `mode` | str | Architecture mode (e.g., "32", "64") |
| `all_registers` | List[str] | List of all register names |
| `instruction_length` | int | Size of instructions in bytes |
| `ptrsize` | int | Size of pointers in bytes |
| `endianness` | Endianness | Byte order (BIG_ENDIAN or LITTLE_ENDIAN) |
| `pc` | int | Program counter register value |
| `sp` | int | Stack pointer register value |
| `fp` | int | Frame pointer register value |

Sources: [docs/api/gef.md:1918-2185]()

### Required Architecture Methods

| Method | Description |
|--------|-------------|
| `register(name)` | Return value of named register |
| `flag_register_to_human(val)` | Convert flag register to human-readable string |
| `is_call(insn)` | Check if instruction is a call |
| `is_ret(insn)` | Check if instruction is a return |
| `is_conditional_branch(insn)` | Check if instruction is a conditional branch |
| `is_branch_taken(insn)` | Determine if branch will be taken |
| `get_ith_parameter(i, in_func)` | Get the i-th function parameter |
| `get_ra(insn, frame)` | Get return address for instruction |
| `mprotect_asm(addr, size, perm)` | Generate assembly for mprotect syscall |

Sources: [docs/api/gef.md:1990-2175]()

### Optional: Custom Architecture Detection

For architectures requiring precise detection beyond GEF's automatic detection, implement `supports_gdb_arch()`:

```python
@staticmethod
def supports_gdb_arch(gdb_arch: str) -> Optional[bool]:
    """
    Return True if this Architecture supports gdb_arch.
    Return False if it explicitly does not support it.
    Return None to let GEF decide automatically.
    """
    return bool(re.search("^armv.*-m$", gdb_arch))
```

Sources: [docs/api.md:268-286]()

This method is called during architecture detection and can override GEF's default behavior. For example, ARM Cortex-M uses this to distinguish itself from generic ARM.

Sources: [docs/api.md:283-286]()

## Loading Extensions

Extensions can be loaded in two ways:

**Title: Extension Loading Methods**

```mermaid
flowchart TB
    subgraph "Loading Methods"
        Method1["Manual Loading:<br/>gef➤ source /path/to/extension.py"]
        Method2["Automatic Loading:<br/>Add to ~/.gdbinit"]
        
        Method1 --> Loaded["Extension Available"]
        Method2 --> Loaded
    end
    
    subgraph "Extension File Structure"
        File["extension.py"]
        
        File --> Import["Import statements"]
        File --> ClassDef["@register<br/>class definitions"]
        File --> Helper["Helper functions"]
        
        Import --> ClassDef
    end
    
    ClassDef --> Method1
    ClassDef --> Method2
```

Sources: [docs/api.md:36-75]()

### Manual Loading

Load an extension during a GDB session:

```text
gef➤ source /path/to/my_extension.py
[+] Loading 'MyCommand'
```

Sources: [docs/api.md:38-41]()

### Automatic Loading

Add to `~/.gdbinit` for automatic loading:

```bash
source /path/to/my_extension.py
```

Or use:

```bash
echo "source /path/to/my_extension.py" >> ~/.gdbinit
```

Sources: [docs/api.md:71-75]()

### gef-extras Repository

The [gef-extras](https://github.com/hugsy/gef-extras) repository hosts community-contributed extensions. It can be installed using the `gef-extras.sh` script:

```bash
bash scripts/gef-extras.sh
```

This script:
1. Clones the gef-extras repository
2. Installs Python dependencies
3. Configures GEF to load extra plugins automatically

Sources: [docs/api.md:10-12](), [scripts/gef-extras.sh:1-64]()

## Accessing GEF Subsystems

Extensions access GEF functionality through the global `gef` singleton object:

**Title: GEF Singleton Subsystem Access**

```mermaid
graph TB
    subgraph "gef Singleton Object"
        GEF["gef"]
        
        GEF --> Arch["gef.arch<br/>Architecture"]
        GEF --> Config["gef.config<br/>GefConfig"]
        GEF --> Memory["gef.memory<br/>MemoryManager"]
        GEF --> Heap["gef.heap<br/>HeapManager"]
        GEF --> Session["gef.session<br/>Session"]
        GEF --> UI["gef.ui<br/>UI"]
        GEF --> Binary["gef.binary<br/>Elf"]
        GEF --> Libc["gef.libc<br/>GefLibcManager"]
    end
    
    Arch --> RegAccess["register(name)<br/>pc, sp, fp"]
    Memory --> MemOps["read(), write()<br/>maps"]
    Heap --> HeapOps["main_arena<br/>arenas"]
    Session --> SessionInfo["pid, os<br/>pagesize, canary"]
```

Sources: [docs/api.md:30-34]()

### Common Subsystem Access Patterns

| Access Pattern | Description |
|----------------|-------------|
| `gef.arch.pc` | Get program counter value |
| `gef.arch.register("rax")` | Get register value by name |
| `gef.memory.read(addr, size)` | Read memory at address |
| `gef.memory.maps` | Get process memory mappings |
| `gef.heap.main_arena` | Access GlibC main arena |
| `gef.config["setting"]` | Access configuration settings |
| `gef.session.pid` | Get process ID |
| `gef.binary.entry_point` | Get binary entry point |

Sources: [docs/api.md:30-34](), [docs/api.md:171-177]()

## Helper Decorators

GEF provides decorators that add common functionality to extension methods:

| Decorator | Purpose |
|-----------|---------|
| `@only_if_gdb_running` | Ensure GDB session is active before execution |
| `@only_if_gdb_target_local` | Ensure debugging local target (not remote) |
| `@parse_arguments(req, opt)` | Parse command arguments using argparse |
| `@deprecated(solution)` | Mark method as deprecated with migration path |
| `@experimental_feature` | Mark method as experimental |

Sources: [docs/api/gef.md:313-368](), [docs/api.md:196-246]()

### Example: Using @only_if_gdb_running

```python
@register
class MyCommand(GenericCommand):
    _cmdline_ = "mycmd"
    _syntax_ = "mycmd"
    
    @only_if_gdb_running
    def do_invoke(self, argv):
        # This only executes if GDB is actively debugging
        print(f"PC: {gef.arch.pc:#x}")
```

Sources: [docs/api.md:28-34]()

## Conclusion

The GEF API provides a comprehensive set of tools for extending GDB's functionality with custom commands and displays. By leveraging the object-oriented approach and helper functions, developers can create powerful debugging extensions without having to deal with the complexities of GDB's native API.

For practical examples of using this API to create custom commands, see [Creating Custom Commands](#5.2). For implementation examples, you can also examine the [gef-extras repository](https://github.com/hugsy/gef-extras) which hosts community-contributed extensions.

---

# Page: Creating Custom Commands

# Creating Custom Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [scripts/gef-extras.sh](scripts/gef-extras.sh)
- [scripts/generate-api-docs.sh](scripts/generate-api-docs.sh)

</details>



This page guides you through the process of extending GEF's functionality by creating your own custom commands. GEF's command system is designed to be extensible, allowing you to add new commands that integrate seamlessly with the existing environment. For information about the general GEF API, see [API Reference](#5.1).

## Command System Architecture

GEF's command system is built around a class-based architecture that makes it easy to add new functionality. All commands inherit from the `GenericCommand` base class and are registered with GEF using the `@register` decorator.

```mermaid
classDiagram
    class "GenericCommand" {
        +string _cmdline_
        +string _syntax_
        +list[string] _examples_
        +list[string] _aliases_
        +do_invoke(args)
    }
    
    "GenericCommand" <|-- "CustomCommand"
    
    class "CustomCommand" {
        +string _cmdline_
        +string _syntax_
        +do_invoke(args)
    }
    
    "GenericCommand" <-- "register decorator"
    "CustomCommand" <-- "register decorator"
    
    "register decorator" --> "__registered_commands__"
    
    class "__registered_commands__" {
        +set[Type[GenericCommand]]
    }
```

Sources: [gef.py:146-147](), [gef.py:505-521]()

## Creating a Basic Command

To create a custom command, you need to:

1. Create a class that inherits from `GenericCommand`
2. Define the required attributes and methods
3. Register the command using the `@register` decorator

Here's the basic structure of a custom command:

```mermaid
flowchart TD
    A["1. Create class that inherits from GenericCommand"] --> B["2. Define required attributes:
    - _cmdline_: Command name
    - _syntax_: Command syntax"]
    B --> C["3. Implement do_invoke method"]
    C --> D["4. Use @register decorator"]
    D --> E["5. Source the file in GDB"]
```

Sources: [docs/api.md:15-41]()

### Required Attributes and Methods

Every custom command must have:

| Attribute/Method | Description | Required |
|------------------|-------------|----------|
| `_cmdline_`      | The command name to type on the GDB prompt | Yes |
| `_syntax_`       | Command syntax for help documentation | Yes |
| `do_invoke()`    | Method executed when the command is invoked | Yes |
| `_examples_`     | List of examples for documentation | No |
| `_aliases_`      | List of command aliases | No |

Sources: [docs/api.md:55-60]()

### Basic Example

Here's the minimal code needed to create a custom command:

```python
@register
class NewCommand(GenericCommand):
    """Dummy new command."""
    _cmdline_ = "newcmd"
    _syntax_  = f"{_cmdline_}"
    
    def do_invoke(self, argv):
        print(f"Hello from {self._cmdline_}!")
```

Save this to a file (e.g., `newcmd.py`) and load it in GEF with:

```
gef➤ source /path/to/newcmd.py
```

Sources: [docs/api.md:18-34](), [docs/api.md:67-69]()

## Command Arguments

GEF provides a powerful argument parsing decorator that makes it easy to handle command-line arguments.

### Using the `parse_arguments` Decorator

The `@parse_arguments` decorator uses Python's `argparse` module to simplify argument handling. It takes two dictionaries:
1. Required arguments
2. Optional arguments

```mermaid
flowchart LR
    A["@parse_arguments decorator"] --> B["Required args dictionary"]
    A --> C["Optional args dictionary"]
    B --> D["do_invoke method"]
    C --> D
    D --> E["Access args via kwargs['arguments']"]
```

Sources: [gef.py:448-503](), [docs/api.md:208-235]()

### Argument Types

The argument type is inferred from the default value you provide:

| Default Value | Argument Type |
|---------------|---------------|
| `"string"` | String |
| `42` | Integer |
| `True` or `False` | Boolean flag |
| `[1, 2, 3]` | List (accepts multiple values) |

Boolean arguments are special - they create flags that don't require a value:
- If default is `True`: Flag will store `False` when specified
- If default is `False`: Flag will store `True` when specified

Sources: [docs/api.md:213-217](), [gef.py:460-496]()

### Example with Arguments

```python
@register
class ExampleArgsCommand(GenericCommand):
    """Command with arguments example."""
    _cmdline_ = "example-args"
    _syntax_  = f"{_cmdline_} [--count COUNT] [--verbose] PATTERN"
    
    @parse_arguments({"pattern": ""}, {"--count": 1, "--verbose": False})
    def do_invoke(self, argv, *args, **kwargs):
        args = kwargs["arguments"]
        gef_print(f"Pattern: {args.pattern}")
        gef_print(f"Count: {args.count}")
        gef_print(f"Verbose: {args.verbose}")
```

When invoked with `example-args --verbose --count 5 "search pattern"`, it would:
- Set `args.pattern` to `"search pattern"`
- Set `args.count` to `5`
- Set `args.verbose` to `True`

Sources: [docs/api.md:238-261](), [gef.py:448-503]()

## Useful Decorators

GEF provides several useful decorators to add functionality to your commands:

| Decorator | Description |
|-----------|-------------|
| `@only_if_gdb_running` | Execute only if a GDB session is running |
| `@only_if_gdb_target_local` | Execute only for local targets (not remote debugging) |
| `@deprecated` | Mark command as deprecated (will show warning) |
| `@experimental_feature` | Mark command as experimental |
| `@bufferize` | Store output in a buffer and flush at the end |

Example:

```python
@register
class SafeCommand(GenericCommand):
    """Command that only works when GDB is running."""
    _cmdline_ = "safe-command"
    _syntax_  = f"{_cmdline_}"
    
    @only_if_gdb_running
    def do_invoke(self, argv):
        gef_print("This command only runs when GDB is active")
```

Sources: [gef.py:363-431](), [docs/api.md:197-200]()

## Accessing the GEF API

Your custom commands can access GEF's API to interact with the debugger, memory, and architecture.

### Common API Access Points

```mermaid
flowchart TD
    A["Custom Command"] --> B["gef.arch
    (Architecture support)"]
    A --> C["gef.memory
    (Memory access)"]
    A --> D["gef.config
    (Configuration)"]
    A --> E["gef.session
    (Session info)"]
```

Sources: [docs/api.md:169-194](), [gef.py:167-181]()

### Memory Operations

Access process memory with:

```python
# Read memory
data = gef.memory.read(address, length)

# Write memory
gef.memory.write(address, data)

# Get memory maps
maps = gef.memory.maps

# Check if an address is valid
is_valid = Address(value=address).valid
```

Sources: [docs/api.md:171-177]()

### Architecture Information

Access architecture-specific information with:

```python
# Current architecture
arch = gef.arch

# Program counter
pc = gef.arch.pc

# Register values
sp = gef.arch.sp
```

Sources: [docs/api.md:30-33]()

## Creating Custom Context Panes

Beyond commands, you can create custom context panes that display information when the program breaks.

```mermaid
flowchart TD
    A["GEF Context System"] --> B["register_external_context_pane"]
    B --> C["Display function
    (prints content)"]
    B --> D["Title function
    (returns title)"]
    B --> E["Condition function
    (determines visibility)"]
    
    C --> F["GEF Context Display"]
    D --> F
    E --> F
```

Sources: [docs/api.md:77-104](), [docs/api.md:105-123]()

### Context Pane Registration

To create a custom context pane, you need:
1. A function that displays content (uses `gef_print()`)
2. A function that returns the pane title
3. (Optional) A function that determines if the pane should be displayed

Register your pane with:

```python
register_external_context_pane(
    name,                    # String used for settings
    context_callback,        # Function that prints content
    context_callback_title,  # Function that returns title
    condition_callback=None  # Function that returns boolean (optional)
)
```

Sources: [docs/api.md:109-123]()

### Context Pane Example

```python
def display_custom_info():
    """Display custom information."""
    gef_print("Custom information: ...")

def get_custom_title():
    """Return the title for the custom pane."""
    return "Custom Info"

def should_display_custom_info():
    """Determine if the custom pane should be displayed."""
    return is_alive()  # Only show when debugging

register_external_context_pane(
    "custom_info",
    display_custom_info,
    get_custom_title,
    should_display_custom_info
)
```

After registration, your custom pane will appear in the GEF context display when the program breaks. You can configure its position using GEF's context layout settings.

Sources: [docs/api.md:86-93](), [docs/api.md:124-148]()

## Comprehensive Example

Here's a more comprehensive example that demonstrates many of the features described above:

```python
@register
class MemoryInfoCommand(GenericCommand):
    """Display information about a memory region."""
    _cmdline_ = "meminfo"
    _syntax_  = f"{_cmdline_} [--verbose] ADDRESS"
    _examples_ = [
        f"{_cmdline_} $sp",
        f"{_cmdline_} --verbose 0x7ffffffde000",
    ]
    
    @only_if_gdb_running
    @parse_arguments({"address": ""}, {"--verbose": False})
    def do_invoke(self, argv, *args, **kwargs):
        args = kwargs["arguments"]
        
        try:
            addr = parse_address(args.address)
            address = Address(value=addr)
        except Exception as e:
            err(f"Invalid address: {e}")
            return
        
        if not address.valid:
            err(f"Address {address} is not valid")
            return
        
        # Find the section containing this address
        section = None
        for sect in gef.memory.maps:
            if sect.page_start <= address.value < sect.page_end:
                section = sect
                break
        
        if not section:
            err(f"No memory section found for {address}")
            return
        
        gef_print(f"Memory region: {section.page_start:#x} - {section.page_end:#x}")
        gef_print(f"Permissions: {section.permission}")
        gef_print(f"Path: {section.path}")
        
        if args.verbose:
            data = gef.memory.read(address.value, min(64, section.page_end - address.value))
            gef_print("\nData at address:")
            gef_print(hexdump(data, base=address.value))
```

This command:
1. Requires GDB to be running
2. Takes an address argument and an optional verbose flag
3. Validates the address
4. Finds the memory section containing the address
5. Displays information about the section
6. If verbose mode is enabled, displays memory contents

To load this command, save it to a file and source it in GEF.

Sources: [docs/api.md:18-34](), [gef.py:574-616](), [gef.py:680-771]()

## Best Practices

When creating custom commands, follow these best practices:

1. **Documentation**: Provide clear documentation in the class docstring and through the `_syntax_` and `_examples_` attributes
2. **Error Handling**: Properly handle errors and provide useful error messages with `err()`
3. **Argument Validation**: Validate user input thoroughly
4. **Use Existing API**: Leverage GEF's API rather than reinventing functionality
5. **Consistent Output**: Use `gef_print()` for consistent output formatting
6. **Performance**: Consider performance for commands that process large amounts of data

## Distribution and Sharing

You can distribute your custom commands in several ways:

1. **Standalone Files**: Share individual Python files that users can source
2. **GEF-Extras**: Consider contributing to the [GEF-Extras repository](https://github.com/hugsy/gef-extras) for useful commands
3. **GEF Configuration**: Users can add your commands to their `~/.gdbinit` or `~/.gef.rc` files
4. **Command Collections**: Create a collection of related commands in a single file

Sources: [docs/api.md:10-12]()

## Conclusion

Creating custom commands is a powerful way to extend GEF's functionality and customize your debugging experience. Whether you're adding simple utilities or complex analysis tools, GEF's command system provides a robust framework for extending GDB.

For more information about the GEF API, see the [API Reference](#5.1) page.

---

# Page: Creating Custom Context Panes

# Creating Custom Context Panes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [docs/commands/context.md](docs/commands/context.md)
- [scripts/gef-extras.sh](scripts/gef-extras.sh)
- [scripts/generate-api-docs.sh](scripts/generate-api-docs.sh)

</details>



This document explains how to extend GEF's context display system with custom panes that execute automatically on break events. Custom context panes allow you to add specialized debug information alongside GEF's built-in context sections (registers, stack, code, etc.).

For information about the overall context display system and built-in panes, see [Context Display System](#4.1). For general extension mechanisms, see [Extension API Overview](#6.1). For creating custom commands, see [Creating Custom Commands](#6.2).

## Overview

Context panes are modular display sections shown automatically when execution stops (breakpoints, stepping, etc.). GEF provides six built-in panes (`regs`, `stack`, `code`, `source`, `threads`, `trace`), and the custom pane system allows you to add your own sections that display alongside these.

Custom panes execute on every break-like event and integrate seamlessly into the context layout configuration system, allowing users to control their position and visibility through GEF's standard `context.layout` setting.

### Context Pane System Architecture

```mermaid
graph TB
    subgraph "GDB Event System"
        STOP["GDB Stop Event<br/>(breakpoint, step, etc.)"]
    end
    
    subgraph "Context Command"
        CONTEXT["ContextCommand.invoke()"]
        LAYOUT["Parse context.layout setting"]
        
        CONTEXT --> LAYOUT
    end
    
    subgraph "Built-in Panes"
        REGS["context_regs()"]
        STACK["context_stack()"]
        CODE["context_code()"]
        SOURCE["context_source()"]
        THREADS["context_threads()"]
        TRACE["context_trace()"]
    end
    
    subgraph "Custom Panes Registry"
        REGISTRY["__context_messages__<br/>Dict[str, Tuple]"]
        CUSTOM1["Custom Pane 1<br/>display_callback<br/>title_callback<br/>condition_callback"]
        CUSTOM2["Custom Pane 2<br/>display_callback<br/>title_callback<br/>condition_callback"]
        
        REGISTRY --> CUSTOM1
        REGISTRY --> CUSTOM2
    end
    
    STOP --> CONTEXT
    LAYOUT --> REGS
    LAYOUT --> STACK
    LAYOUT --> CODE
    LAYOUT --> SOURCE
    LAYOUT --> THREADS
    LAYOUT --> TRACE
    LAYOUT --> REGISTRY
    
    REGISTRY -->|"if condition_callback() == True"| CUSTOM1
    REGISTRY -->|"if condition_callback() == True"| CUSTOM2
```

Sources: [docs/api.md:77-148](), [docs/commands/context.md:16-25]()

## Registration API

GEF provides two functions for registering custom context panes: `register_external_context_pane()` for creating new panes and `register_external_context_layout_mapping()` for adding alternative displays to existing panes.

### Primary Registration Function

The `register_external_context_pane()` function registers a new context pane with the following signature:

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Unique identifier used in `context.layout` setting |
| `context_callback` | `Callable[[], None]` | Function that prints pane content using `gef_print()` |
| `context_callback_title` | `Callable[[], Optional[str]]` | Function returning title string or `None` to hide title |
| `condition_callback` | `Optional[Callable[[], bool]]` | Optional predicate determining if pane should display |

The registration adds the pane to GEF's internal `__context_messages__` dictionary, making it available for display when its name appears in the `context.layout` configuration.

Sources: [docs/api.md:105-123]()

### Layout Mapping Function

The `register_external_context_layout_mapping()` function maps new display logic to an existing pane name with this signature:

| Parameter | Type | Description |
|-----------|------|-------------|
| `current_pane_name` | `str` | Name of already-registered pane in layout |
| `display_pane_function` | `Callable[[], None]` | Function printing alternative content |
| `pane_title_function` | `Callable[[], Optional[str]]` | Function returning alternative title |
| `condition` | `Optional[Callable[[], bool]]` | Optional predicate for display condition |

This allows overriding or extending existing pane behavior without modifying the core GEF code.

Sources: [docs/api.md:124-148]()

## Creating a Custom Context Pane

### Basic Implementation

A minimal custom context pane requires three components: a display function, a title function, and registration:

```python
import time

# Global state (if needed)
__start_time__ = int(time.time())

# Display function - prints pane content
def wasted_time_debugging():
    elapsed = int(time.time()) - __start_time__
    gef_print(f"You have wasted {elapsed} seconds!")

# Title function - returns title string
def wasted_time_debugging_title():
    elapsed = int(time.time()) - __start_time__
    return f"wasted:time:debugging:{elapsed}"

# Register the pane
register_external_context_pane(
    "wasted_time_debugging",
    wasted_time_debugging,
    wasted_time_debugging_title
)
```

The display function must use `gef_print()` (not Python's `print()`) to ensure output is correctly formatted and redirected according to GEF's context settings.

Sources: [docs/api.md:85-94]()

### Pane Execution Flow

```mermaid
flowchart TD
    START["Context System Iterates Panes"]
    CHECK_NAME{"Pane name in<br/>context.layout?"}
    CHECK_COND{"condition_callback<br/>provided?"}
    EVAL_COND{"condition_callback()<br/>returns True?"}
    GET_TITLE["Call pane_title_function()"]
    CHECK_TITLE{"Title is not None?"}
    PRINT_TITLE["Print title with formatting"]
    CALL_DISPLAY["Call display_pane_function()"]
    SKIP["Skip pane"]
    NEXT["Move to next pane"]
    
    START --> CHECK_NAME
    CHECK_NAME -->|No| SKIP
    CHECK_NAME -->|Yes| CHECK_COND
    CHECK_COND -->|No| GET_TITLE
    CHECK_COND -->|Yes| EVAL_COND
    EVAL_COND -->|False| SKIP
    EVAL_COND -->|True| GET_TITLE
    GET_TITLE --> CHECK_TITLE
    CHECK_TITLE -->|No| CALL_DISPLAY
    CHECK_TITLE -->|Yes| PRINT_TITLE
    PRINT_TITLE --> CALL_DISPLAY
    CALL_DISPLAY --> NEXT
    SKIP --> NEXT
```

Sources: [docs/api.md:105-123]()

### Loading Custom Panes

Custom panes are loaded like custom commands using GDB's `source` command:

```text
gef➤ source /path/to/custom_context_pane.py
```

To load automatically, add to `~/.gdbinit`:

```bash
source /path/to/custom_context_pane.py
```

Custom panes can be defined in the same file as custom commands. Once registered, configure the pane's position in the layout:

```text
gef➤ gef config context.layout "regs stack code wasted_time_debugging"
```

Sources: [docs/api.md:96-104]()

## Advanced Features

### Conditional Display

The optional `condition_callback` parameter allows panes to conditionally appear based on program state:

```python
def should_show_heap_info():
    # Only show if heap analysis is available
    return gef.heap.main_arena is not None

def heap_summary():
    gef_print(f"Main arena: {gef.heap.main_arena}")

def heap_summary_title():
    return "heap:summary"

register_external_context_pane(
    "heap_summary",
    heap_summary,
    heap_summary_title,
    should_show_heap_info  # Conditional display
)
```

The condition callback is evaluated on every break event before displaying the pane. If it returns `False`, both the title and content are skipped.

Sources: [docs/api.md:110-123]()

### Hiding Pane Titles

To display a pane without a title section, return `None` from the title callback:

```python
def my_pane_title():
    # Don't show title bar
    return None

def my_pane_content():
    gef_print("Content without title")

register_external_context_pane(
    "titleless_pane",
    my_pane_content,
    my_pane_title
)
```

Sources: [docs/api.md:110-123]()

### Layout Mapping for Alternative Displays

Use `register_external_context_layout_mapping()` to provide alternative implementations for existing pane names:

```python
def enhanced_registers_display():
    # Custom register formatting
    for reg in gef.arch.all_registers:
        val = gef.arch.register(reg)
        gef_print(f"{reg:>5s} = {val:#018x}")

def enhanced_registers_title():
    return "enhanced:registers"

def should_use_enhanced():
    # Use enhanced display only for x86_64
    return gef.arch.arch == "X86_64"

register_external_context_layout_mapping(
    "regs",  # Override built-in 'regs' pane
    enhanced_registers_display,
    enhanced_registers_title,
    should_use_enhanced
)
```

This allows architecture-specific or workflow-specific customizations without modifying user layouts.

Sources: [docs/api.md:124-148]()

## Integration with gef-extras

The `gef-extras` repository demonstrates production usage of custom context panes. The installation script automatically configures two external panes:

```mermaid
graph LR
    subgraph "gef-extras Installation"
        SCRIPT["gef-extras.sh"]
        CLONE["Clone gef-extras repo"]
        DEPS["Install Python dependencies"]
        CONFIG["Configure GEF settings"]
    end
    
    subgraph "Custom Panes Added"
        SYSCALL["syscall_args pane"]
        LIBC["libc_function_args pane"]
    end
    
    subgraph "Configuration Changes"
        LAYOUT["context.layout += 'syscall_args'<br/>context.layout += 'libc_function_args'"]
        PLUGINS["gef.extra_plugins_dir = DIR/scripts"]
        SYSCALL_PATH["syscall-args.path = DIR/syscall-tables"]
        LIBC_ARGS["context.libc_args = True<br/>context.libc_args_path = DIR/glibc-function-args"]
    end
    
    SCRIPT --> CLONE
    CLONE --> DEPS
    DEPS --> CONFIG
    CONFIG --> LAYOUT
    CONFIG --> PLUGINS
    CONFIG --> SYSCALL_PATH
    CONFIG --> LIBC_ARGS
    
    LAYOUT --> SYSCALL
    LAYOUT --> LIBC
```

These panes display system call arguments and libc function parameters respectively, demonstrating how custom panes enhance debugging workflows.

Sources: [scripts/gef-extras.sh:54-60]()

## Best Practices

### Output Formatting

Always use `gef_print()` for output to respect GEF's context redirection settings:

```python
# Correct
def my_pane():
    gef_print("Debug info")

# Incorrect - bypasses context redirection
def bad_pane():
    print("Debug info")  # Don't do this
```

Sources: [docs/api.md:119]()

### Performance Considerations

Context panes execute on every break event. Minimize expensive operations:

```python
# Cache expensive calculations
_cached_data = None

def my_pane():
    global _cached_data
    if _cached_data is None:
        _cached_data = expensive_calculation()
    gef_print(f"Data: {_cached_data}")

# Clear cache when needed
def clear_cache():
    global _cached_data
    _cached_data = None
```

### Error Handling

Wrap pane logic in try-except to prevent breaking the entire context display:

```python
def robust_pane():
    try:
        risky_operation()
        gef_print("Success")
    except Exception as e:
        gef_print(f"Error in custom pane: {e}")
```

## Context Pane API Reference

### Function Signatures

```python
def register_external_context_pane(
    name: str,
    context_callback: Callable[[], None],
    context_callback_title: Callable[[], Optional[str]],
    condition_callback: Optional[Callable[[], bool]] = None
) -> None:
    """Register a new context pane."""
    pass

def register_external_context_layout_mapping(
    current_pane_name: str,
    display_pane_function: Callable[[], None],
    pane_title_function: Callable[[], Optional[str]],
    condition: Optional[Callable[[], bool]] = None
) -> None:
    """Map new display logic to existing pane name."""
    pass
```

### Callback Requirements

| Callback Type | Return Type | Requirements |
|---------------|-------------|--------------|
| `display_pane_function` | `None` | Must use `gef_print()` for output |
| `pane_title_function` | `Optional[str]` | Return string for title or `None` to hide |
| `condition_callback` | `bool` | Return `True` to display, `False` to skip |

Sources: [docs/api.md:105-148]()

## Complete Example

This example creates a function call tracker pane that displays the last N function calls:

```python
from collections import deque

# State
call_history = deque(maxlen=10)

def track_calls():
    """Hook function to track calls (would need GDB event integration)."""
    current_pc = gef.arch.pc
    insn = gef_current_instruction(current_pc)
    if insn.is_call():
        target = insn.operands[0]
        call_history.append(f"{current_pc:#x} -> {target}")

def call_tracker_display():
    if not call_history:
        gef_print("No calls tracked yet")
        return
    
    gef_print("Recent function calls:")
    for i, call in enumerate(reversed(call_history), 1):
        gef_print(f"  [{i:2d}] {call}")

def call_tracker_title():
    count = len(call_history)
    return f"call:tracker ({count} calls)"

def should_show_tracker():
    # Only show when actually debugging
    return gef.session.is_running()

register_external_context_pane(
    "call_tracker",
    call_tracker_display,
    call_tracker_title,
    should_show_tracker
)
```

Sources: [docs/api.md:85-123]()

---

# Page: Adding Architecture Support

# Adding Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [gef.py](gef.py)
- [scripts/gef-extras.sh](scripts/gef-extras.sh)
- [scripts/generate-api-docs.sh](scripts/generate-api-docs.sh)

</details>



## Purpose and Scope

This document explains how to add support for new CPU architectures to GEF by implementing custom `Architecture` classes. It covers the architecture detection system, required methods and properties, registration mechanism, and practical examples.

For information about using existing architecture-specific features in commands, see [Architecture Abstraction Layer](#3.3). For creating custom commands that use architecture APIs, see [Creating Custom Commands](#6.2).

## Architecture Abstraction Overview

GEF uses an architecture abstraction layer to provide uniform access to architecture-specific functionality across different CPU types. The system is built around the `Architecture` base class, which defines a common interface that all architecture implementations must satisfy.

### Architecture Class Hierarchy

```mermaid
classDiagram
    class Architecture {
        <<abstract>>
        +arch: str
        +mode: str
        +ptrsize: int
        +endianness: Endianness
        +pc: int
        +sp: int
        +fp: int
        +registers: list
        +instruction_length: int
        +is_call(insn): bool
        +is_ret(insn): bool
        +is_branch_taken(insn): bool
        +get_ith_parameter(i): int
        +flag_register_to_human(): str
        +mprotect_asm(addr, size, perm): str
        +supports_gdb_arch(gdb_arch): bool
    }
    
    class X86 {
        +arch = "X86"
        +mode = "32"
    }
    
    class X86_64 {
        +arch = "X86"
        +mode = "64"
    }
    
    class ARM {
        +arch = "ARM"
        +mode = ""
    }
    
    class AARCH64 {
        +arch = "ARM"
        +mode = "64"
    }
    
    class MIPS {
        +arch = "MIPS"
    }
    
    class PowerPC {
        +arch = "PPC"
    }
    
    class SPARC {
        +arch = "SPARC"
    }
    
    class RISCV {
        +arch = "RISCV"
    }
    
    Architecture <|-- X86
    Architecture <|-- X86_64
    Architecture <|-- ARM
    Architecture <|-- AARCH64
    Architecture <|-- MIPS
    Architecture <|-- PowerPC
    Architecture <|-- SPARC
    Architecture <|-- RISCV
```

**Sources:** [gef.py:148](), [gef.py:835-847](), [docs/api.md:262-286]()

## Architecture Detection and Registration

GEF employs a multi-source detection system that uses both GDB runtime information and static ELF binary analysis to determine the target architecture.

### Detection Flow

```mermaid
flowchart TD
    Start["new_objfile_handler Event"] --> CheckRemote{"is_remote_debug()?"}
    CheckRemote -->|Yes| RemoteArch["Use session.remote.arch"]
    CheckRemote -->|No| CheckElf{"gef.binary exists?"}
    
    CheckElf -->|Yes| ParseElf["Parse ELF e_machine"]
    CheckElf -->|No| UseGdb["Use gdb.selected_frame().architecture()"]
    
    ParseElf --> LookupMachine["Lookup in __registered_architectures__<br/>using Elf.Abi"]
    UseGdb --> LookupString["Lookup in __registered_architectures__<br/>using GDB arch string"]
    
    LookupMachine --> CheckSupports{"supports_gdb_arch()<br/>defined?"}
    LookupString --> CheckSupports
    
    CheckSupports -->|Yes| CallSupports["Call arch.supports_gdb_arch(gdb_str)"]
    CheckSupports -->|No| UseArch["Use matched architecture"]
    
    CallSupports --> SupportResult{"Result?"}
    SupportResult -->|True| UseArch
    SupportResult -->|False| Continue["Try next architecture"]
    SupportResult -->|None| UseArch
    
    RemoteArch --> SetArch["Set gef.arch = Architecture instance"]
    UseArch --> SetArch
    Continue --> LookupString
    
    SetArch --> Done["Architecture configured"]
```

**Sources:** [gef.py:148](), [docs/api.md:267-286]()

### Registration Mechanism

Architectures are registered in the global `__registered_architectures__` dictionary, which maps `Elf.Abi` enum values or GDB architecture strings to `Architecture` class types.

```mermaid
graph TB
    subgraph "Registration Dictionary"
        RegDict["__registered_architectures__<br/>dict[Elf.Abi | str, Type[Architecture]]"]
    end
    
    subgraph "ELF ABI Values"
        X86_64["Elf.Abi.X86_64 (0x3e)"]
        X86_32["Elf.Abi.X86_32 (0x03)"]
        ARM_ABI["Elf.Abi.ARM (0x28)"]
        AARCH64_ABI["Elf.Abi.AARCH64 (0xb7)"]
        MIPS_ABI["Elf.Abi.MIPS (0x08)"]
        RISCV_ABI["Elf.Abi.RISCV (0xf3)"]
    end
    
    subgraph "Architecture Classes"
        X86_64_Class["X86_64"]
        X86_Class["X86"]
        ARM_Class["ARM"]
        AARCH64_Class["AARCH64"]
        MIPS_Class["MIPS"]
        RISCV_Class["RISCV"]
    end
    
    X86_64 -.->|maps to| RegDict
    X86_32 -.->|maps to| RegDict
    ARM_ABI -.->|maps to| RegDict
    AARCH64_ABI -.->|maps to| RegDict
    MIPS_ABI -.->|maps to| RegDict
    RISCV_ABI -.->|maps to| RegDict
    
    RegDict -->|returns| X86_64_Class
    RegDict -->|returns| X86_Class
    RegDict -->|returns| ARM_Class
    RegDict -->|returns| AARCH64_Class
    RegDict -->|returns| MIPS_Class
    RegDict -->|returns| RISCV_Class
```

**Sources:** [gef.py:148](), [gef.py:835-847]()

## Creating a Custom Architecture

### Step 1: Define the Architecture Class

Create a new class that inherits from `Architecture`. The class should use the `__init_subclass__` pattern for automatic registration:

| Component | Required | Description |
|-----------|----------|-------------|
| Class inheritance | Yes | Must inherit from `Architecture` |
| `arch` property | Yes | String identifying the architecture family |
| `mode` property | Yes | String identifying the mode (e.g., "32", "64") |
| `ptrsize` property | Yes | Size of pointers in bytes |
| `endianness` property | Yes | `Endianness.LITTLE_ENDIAN` or `Endianness.BIG_ENDIAN` |
| Register properties | Yes | `pc`, `sp`, `fp`, `registers` |
| Instruction analysis | Yes | `is_call()`, `is_ret()`, `is_branch_taken()` |
| `get_ith_parameter()` | Yes | Retrieve function parameter values |
| `supports_gdb_arch()` | Optional | Fine-grained architecture detection |

**Example structure:**

```python
class CustomArchitecture(Architecture):
    arch = "CUSTOM"
    mode = "32"
    
    @property
    def ptrsize(self) -> int:
        return 4
    
    @property
    def endianness(self) -> Endianness:
        return Endianness.LITTLE_ENDIAN
```

**Sources:** [docs/api.md:262-266]()

### Step 2: Implement Required Properties

#### Register Access Properties

```mermaid
graph LR
    subgraph "Register Access API"
        PC["pc property<br/>Returns program counter"]
        SP["sp property<br/>Returns stack pointer"]
        FP["fp property<br/>Returns frame pointer"]
        REGS["registers property<br/>Returns list of all registers"]
    end
    
    subgraph "Implementation"
        GDB_REG["gdb.selected_frame().read_register()"]
        GDB_ARCH["gdb.selected_frame().architecture()"]
    end
    
    PC --> GDB_REG
    SP --> GDB_REG
    FP --> GDB_REG
    REGS --> GDB_ARCH
```

Each register property should return the current value by reading from GDB's frame API. Example:

```python
@property
def pc(self) -> int:
    return gdb.selected_frame().read_register("pc")

@property
def sp(self) -> int:
    return gdb.selected_frame().read_register("sp")
```

**Sources:** [gef.py:148]()

#### Architecture Identification Properties

| Property | Type | Purpose |
|----------|------|---------|
| `arch` | `str` | Architecture family name (e.g., "X86", "ARM", "MIPS") |
| `mode` | `str` | Architecture mode (e.g., "32", "64", "") |
| `ptrsize` | `int` | Pointer size in bytes (4 for 32-bit, 8 for 64-bit) |
| `endianness` | `Endianness` | Byte order for multi-byte values |

**Sources:** [gef.py:148]()

### Step 3: Implement Instruction Analysis Methods

The architecture must provide methods to analyze instruction semantics:

```mermaid
graph TB
    subgraph "Instruction Analysis Interface"
        IsCall["is_call(insn: Instruction) -> bool<br/>Detects function calls"]
        IsRet["is_ret(insn: Instruction) -> bool<br/>Detects return instructions"]
        IsBranch["is_branch_taken(insn: Instruction) -> tuple<br/>Evaluates branch conditions"]
    end
    
    subgraph "Implementation Details"
        Mnemonic["Check instruction mnemonic"]
        Operands["Parse operands"]
        Flags["Check CPU flags"]
        
        IsCall --> Mnemonic
        IsRet --> Mnemonic
        IsBranch --> Flags
        IsBranch --> Operands
    end
```

Example implementations:

```python
def is_call(self, insn: Instruction) -> bool:
    """Check if instruction is a function call."""
    return insn.mnemonic in ("call", "callq", "bl", "jal")

def is_ret(self, insn: Instruction) -> bool:
    """Check if instruction is a return."""
    return insn.mnemonic in ("ret", "retq", "bx lr", "jalr zero, ra")

def is_branch_taken(self, insn: Instruction) -> tuple[bool, str]:
    """Determine if a conditional branch will be taken."""
    # Must evaluate CPU flags and condition codes
    # Return (taken: bool, reason: str)
    pass
```

**Sources:** [gef.py:148]()

### Step 4: Implement Parameter Retrieval

The `get_ith_parameter()` method extracts function parameters according to the architecture's calling convention:

```mermaid
flowchart TD
    GetParam["get_ith_parameter(i: int) -> tuple"]
    
    CheckIndex{"i < num_register_params?"}
    GetParam --> CheckIndex
    
    CheckIndex -->|Yes| ReadReg["Read from argument register<br/>(e.g., rdi, rsi for x86-64)"]
    CheckIndex -->|No| ReadStack["Read from stack<br/>at sp + offset"]
    
    ReadReg --> CheckPtr{"Is pointer?"}
    ReadStack --> CheckPtr
    
    CheckPtr -->|Yes| DerefPtr["Dereference pointer<br/>to get actual value"]
    CheckPtr -->|No| ReturnVal["Return value directly"]
    
    DerefPtr --> ReturnTuple["Return (value, type_hint)"]
    ReturnVal --> ReturnTuple
```

Example calling conventions:

| Architecture | Register Parameters | Stack Parameters |
|--------------|---------------------|------------------|
| x86-64 (SysV) | rdi, rsi, rdx, rcx, r8, r9 | [sp+8], [sp+16], ... |
| x86-32 (cdecl) | None | [sp+4], [sp+8], ... |
| ARM32 | r0, r1, r2, r3 | [sp+0], [sp+4], ... |
| ARM64 | x0-x7 | [sp+0], [sp+8], ... |
| MIPS | a0-a3 | [sp+16], [sp+20], ... |

**Sources:** [gef.py:148]()

### Step 5: Implement Additional Methods

#### Flag Register Display

```python
def flag_register_to_human(self, reg_value: int = None) -> str:
    """Convert flag register to human-readable string."""
    # Parse individual flag bits and return formatted string
    # Example: "CF=0 ZF=1 SF=0 OF=0"
    pass
```

#### Memory Protection Assembly

```python
def mprotect_asm(self, addr: int, size: int, perm: Permission) -> str:
    """Generate architecture-specific assembly for mprotect syscall."""
    # Return assembly code that calls mprotect with given parameters
    pass
```

**Sources:** [gef.py:148]()

### Step 6: Implement Advanced Detection (Optional)

For architectures that need fine-grained detection beyond ELF `e_machine` values, implement `supports_gdb_arch()`:

```mermaid
flowchart TD
    Start["GDB reports architecture string"]
    
    CheckMethod{"supports_gdb_arch()<br/>implemented?"}
    Start --> CheckMethod
    
    CheckMethod -->|No| UseDefault["Use ELF ABI mapping"]
    CheckMethod -->|Yes| CallMethod["Call supports_gdb_arch(gdb_str)"]
    
    CallMethod --> CheckReturn{"Return value?"}
    
    CheckReturn -->|True| SelectArch["Use this Architecture"]
    CheckReturn -->|False| SkipArch["Skip this Architecture"]
    CheckReturn -->|None| UseDefault
    
    UseDefault --> SelectArch
```

Example implementation for ARM Cortex-M:

```python
@staticmethod
def supports_gdb_arch(gdb_arch: str) -> bool | None:
    """Check if this architecture applies to GDB's reported architecture.
    
    Returns:
        True: This architecture should be used
        False: This architecture should not be used
        None: Let GEF decide using default logic
    """
    # Match ARM Cortex-M variants
    return bool(re.search(r"^armv.*-m$", gdb_arch))
```

**Sources:** [docs/api.md:267-286]()

## Architecture Implementation Checklist

Use this checklist to ensure your custom architecture implementation is complete:

| Component | Status | Notes |
|-----------|--------|-------|
| [ ] Inherit from `Architecture` | Required | Base class provides framework |
| [ ] Define `arch` class attribute | Required | Architecture family name |
| [ ] Define `mode` class attribute | Required | Architecture mode/variant |
| [ ] Implement `ptrsize` property | Required | 4 for 32-bit, 8 for 64-bit |
| [ ] Implement `endianness` property | Required | Little or big endian |
| [ ] Implement `pc` property | Required | Program counter register |
| [ ] Implement `sp` property | Required | Stack pointer register |
| [ ] Implement `fp` property | Required | Frame pointer register |
| [ ] Implement `registers` property | Required | List of all registers |
| [ ] Implement `is_call()` method | Required | Detect call instructions |
| [ ] Implement `is_ret()` method | Required | Detect return instructions |
| [ ] Implement `is_branch_taken()` method | Required | Evaluate branch conditions |
| [ ] Implement `get_ith_parameter()` method | Required | Extract function parameters |
| [ ] Implement `flag_register_to_human()` method | Required | Format flag register |
| [ ] Implement `mprotect_asm()` method | Required | Generate mprotect syscall |
| [ ] Implement `instruction_length` property | Optional | Fixed instruction length |
| [ ] Implement `supports_gdb_arch()` method | Optional | Fine-grained detection |

**Sources:** [gef.py:148](), [docs/api.md:262-286]()

## Registration and Integration

### Automatic Registration

Architecture classes are automatically registered when they are defined, thanks to the `__init_subclass__` pattern. The class is added to `__registered_architectures__` during class definition.

```mermaid
sequenceDiagram
    participant Code as "Architecture Subclass Definition"
    participant Meta as "__init_subclass__"
    participant Registry as "__registered_architectures__"
    participant GEF as "gef.arch"
    
    Code->>Meta: Class definition triggers __init_subclass__
    Meta->>Meta: Validate required attributes
    Meta->>Registry: Add class to registry
    Note over Registry: Maps Elf.Abi -> Architecture
    
    GEF->>Registry: Lookup architecture by ELF machine type
    Registry->>GEF: Return Architecture class
    GEF->>GEF: Instantiate Architecture
```

**Sources:** [gef.py:148]()

### Loading External Architectures

External architecture implementations can be loaded from separate Python files:

```python
# In GDB session
gef➤  source /path/to/custom_arch.py
[+] Loading 'CustomArchitecture'
```

Or automatically via `.gdbinit`:

```bash
# In ~/.gdbinit
source /path/to/custom_arch.py
```

For community-contributed architectures, use the `gef-extras` repository:

```bash
# Install gef-extras which includes additional architectures
bash -c "$(curl -fsSL https://raw.githubusercontent.com/hugsy/gef/main/scripts/gef-extras.sh)"
```

**Sources:** [scripts/gef-extras.sh:1-65](), [docs/api.md:262-266]()

## Example Architectures

### Minimal Architecture Implementation

Here is a simplified example showing the essential components:

```python
class MinimalArchitecture(Architecture):
    """Minimal custom architecture example."""
    
    # Class attributes
    arch = "CUSTOM"
    mode = "32"
    
    # Required properties
    @property
    def ptrsize(self) -> int:
        return 4
    
    @property
    def endianness(self) -> Endianness:
        return Endianness.LITTLE_ENDIAN
    
    @property
    def pc(self) -> int:
        return gdb.selected_frame().read_register("pc")
    
    @property
    def sp(self) -> int:
        return gdb.selected_frame().read_register("sp")
    
    @property
    def fp(self) -> int:
        return gdb.selected_frame().read_register("fp")
    
    @property
    def registers(self) -> list[str]:
        return ["r0", "r1", "r2", "r3", "sp", "fp", "pc"]
    
    # Required methods
    def is_call(self, insn: Instruction) -> bool:
        return insn.mnemonic in ("call", "bl")
    
    def is_ret(self, insn: Instruction) -> bool:
        return insn.mnemonic in ("ret", "bx")
    
    def is_branch_taken(self, insn: Instruction) -> tuple[bool, str]:
        # Simplified - real implementation needs flag evaluation
        return (False, "Not implemented")
    
    def get_ith_parameter(self, i: int) -> tuple[int | str, Any]:
        # Simplified - real implementation needs calling convention
        if i < 4:
            reg = f"r{i}"
            return (gdb.selected_frame().read_register(reg), "")
        return (None, "")
    
    def flag_register_to_human(self, reg_value: int = None) -> str:
        return "Flags not implemented"
    
    def mprotect_asm(self, addr: int, size: int, perm: Permission) -> str:
        return "; mprotect not implemented"
```

**Sources:** [docs/api.md:262-286]()

### Architecture with Advanced Detection

Example showing `supports_gdb_arch()` for architecture variants:

```python
class SpecializedArchitecture(Architecture):
    """Architecture with fine-grained detection."""
    
    arch = "ARM"
    mode = "cortex-m"
    
    @staticmethod
    def supports_gdb_arch(gdb_arch: str) -> bool | None:
        """Only match ARM Cortex-M processors."""
        if re.search(r"^armv[67]-m$", gdb_arch):
            return True
        if re.search(r"^armv8-m", gdb_arch):
            return True
        return False
    
    # ... rest of implementation
```

**Sources:** [docs/api.md:279-286]()

## Integration with GEF Commands

Once registered, your architecture is automatically used by GEF commands:

```mermaid
graph LR
    subgraph "GEF Core"
        GefArch["gef.arch<br/>(Architecture instance)"]
    end
    
    subgraph "Commands Using Architecture"
        Context["ContextCommand<br/>Shows registers"]
        Dereference["DereferenceCommand<br/>Follows pointers"]
        Checksec["ChecksecCommand<br/>Security analysis"]
        Heap["HeapCommand<br/>Heap analysis"]
    end
    
    subgraph "Architecture API"
        Props["Properties:<br/>pc, sp, registers"]
        Methods["Methods:<br/>is_call, get_ith_parameter"]
    end
    
    GefArch --> Props
    GefArch --> Methods
    
    Context --> Props
    Dereference --> Props
    Checksec --> Methods
    Heap --> Props
```

Commands access the current architecture via `gef.arch`:

```python
# In any command
def do_invoke(self, argv):
    # Access program counter
    pc = gef.arch.pc
    
    # Check if instruction is a call
    insn = gef_current_instruction(pc)
    if gef.arch.is_call(insn):
        print("Current instruction is a call")
    
    # Get function parameter
    param_value, param_type = gef.arch.get_ith_parameter(0)
    print(f"First parameter: {param_value:#x}")
```

**Sources:** [gef.py:148](), [docs/api.md:169-194]()

## Debugging Architecture Implementation

### Testing Your Architecture

```python
# In GDB with your architecture loaded
gef➤  pi print(gef.arch)
<__main__.CustomArchitecture object at 0x...>

gef➤  pi print(f"PC={gef.arch.pc:#x}, SP={gef.arch.sp:#x}")
PC=0x400000, SP=0x7fff0000

gef➤  pi print(gef.arch.registers)
['r0', 'r1', 'r2', ...]

gef➤  pi insn = gef_current_instruction(gef.arch.pc)
gef➤  pi print(f"Is call: {gef.arch.is_call(insn)}")
Is call: True
```

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Architecture not detected | Not registered in `__registered_architectures__` | Verify class inherits from `Architecture` |
| Wrong architecture selected | Multiple architectures match | Implement `supports_gdb_arch()` |
| Register access fails | Wrong register names | Check GDB's register names with `info registers` |
| Parameter retrieval incorrect | Wrong calling convention | Verify ABI documentation for your architecture |
| Endianness errors | Incorrect `endianness` property | Verify with sample memory read |

**Sources:** [docs/api.md:267-286]()

## Additional Resources

For complete examples of architecture implementations:

- Visit the [gef-extras architecture repository](https://github.com/hugsy/gef-extras/tree/main/archs)
- Review existing architectures in [gef.py]()
- See [Architecture Abstraction Layer](#3.3) for architecture usage
- Consult [Extension API Overview](#6.1) for the broader extension framework

**Sources:** [docs/api.md:262-266](), [scripts/gef-extras.sh:1-65]()

---

# Page: gef-extras Integration

# gef-extras Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [scripts/gef-extras.sh](scripts/gef-extras.sh)
- [scripts/generate-api-docs.sh](scripts/generate-api-docs.sh)

</details>



## Purpose and Scope

This document explains the `gef-extras` repository, which serves as a centralized collection of community-contributed GEF extensions. It covers the repository structure, the automated installation process using the `gef-extras.sh` script, and how extensions are loaded and configured within GEF.

For information about creating custom extensions, see [Extension API Overview](#6.1). For guides on creating specific extension types, see [Creating Custom Commands](#6.2), [Creating Custom Context Panes](#6.3), and [Adding Architecture Support](#6.4).

---

## gef-extras Repository Overview

The `gef-extras` repository at `https://github.com/hugsy/gef-extras` provides a dedicated space for community extensions that extend GEF's core functionality without being integrated directly into `gef.py`. This separation allows for experimental features, specialized commands, and architecture support that may not be universally applicable.

**Sources:** [docs/api.md:10-12]()

### Repository Structure

```mermaid
graph TB
    subgraph "gef-extras Repository"
        ROOT["gef-extras/"]
        
        subgraph "Extension Categories"
            SCRIPTS["scripts/<br/>Custom Commands"]
            ARCHS["archs/<br/>Additional Architectures"]
            STRUCTS["structs/<br/>Custom Structure Definitions"]
            SYSCALLS["syscall-tables/<br/>Syscall Tables by Architecture"]
            GLIBC["glibc-function-args/<br/>GlibC Function Signatures"]
        end
        
        REQS["requirements.txt<br/>Python Dependencies"]
        
        ROOT --> SCRIPTS
        ROOT --> ARCHS
        ROOT --> STRUCTS
        ROOT --> SYSCALLS
        ROOT --> GLIBC
        ROOT --> REQS
    end
    
    subgraph "GEF Configuration"
        EXTRA_PLUGINS["gef.extra_plugins_dir<br/>Points to scripts/"]
        STRUCT_PATH["pcustom.struct_path<br/>Points to structs/"]
        SYSCALL_PATH["syscall-args.path<br/>Points to syscall-tables/"]
        LIBC_PATH["context.libc_args_path<br/>Points to glibc-function-args/"]
    end
    
    SCRIPTS --> EXTRA_PLUGINS
    STRUCTS --> STRUCT_PATH
    SYSCALLS --> SYSCALL_PATH
    GLIBC --> LIBC_PATH
```

**Diagram: gef-extras Repository Structure and GEF Configuration Mapping**

The repository organizes extensions into functional categories that map to specific GEF configuration settings.

**Sources:** [scripts/gef-extras.sh:54-61](), [docs/api.md:265]()

---

## Installation Process

### gef-extras.sh Script

The `gef-extras.sh` installation script automates the complete setup process: cloning the repository, installing dependencies, and configuring GEF settings.

```mermaid
flowchart TD
    START["Execute gef-extras.sh"]
    
    subgraph "Command Line Arguments"
        BRANCH["-b <branch|tag><br/>Default: latest tag"]
        PATH_ARG["-p <path><br/>Default: ~/.config/gef-extras<br/>or ~/.gef-extras"]
    end
    
    START --> PARSE_ARGS["Parse Arguments"]
    BRANCH --> PARSE_ARGS
    PATH_ARG --> PARSE_ARGS
    
    PARSE_ARGS --> FETCH_TAG["curl GitHub API<br/>Get latest tag"]
    FETCH_TAG --> CLONE["git clone<br/>--branch ${branch}<br/>gef-extras"]
    
    CLONE --> DETECT_PY["Detect Python Version<br/>gdb -q -nx -ex 'pi print(sys.version_info)'"]
    
    DETECT_PY --> INSTALL_DEPS["pip install<br/>--requirement requirements.txt<br/>--upgrade"]
    
    INSTALL_DEPS --> CHECK_FAIL{pip failed?}
    CHECK_FAIL -->|Yes| CHECK_MANAGED{externally-managed-environment?}
    CHECK_MANAGED -->|Yes| RETRY["pip install<br/>--break-system-packages"]
    CHECK_MANAGED -->|No| ERROR["Exit with error"]
    RETRY --> CONFIGURE
    
    CHECK_FAIL -->|No| CONFIGURE["Configure GEF Settings<br/>via gdb -q -ex"]
    
    subgraph "GEF Configuration Commands"
        CONFIG1["gef.extra_plugins_dir = DIR/scripts"]
        CONFIG2["pcustom.struct_path = DIR/structs"]
        CONFIG3["syscall-args.path = DIR/syscall-tables"]
        CONFIG4["context.libc_args_path = DIR/glibc-function-args"]
        CONFIG5["context.libc_args = True"]
        CONFIG6["context.layout += syscall_args"]
        CONFIG7["context.layout += libc_function_args"]
    end
    
    CONFIGURE --> CONFIG1
    CONFIG1 --> CONFIG2
    CONFIG2 --> CONFIG3
    CONFIG3 --> CONFIG4
    CONFIG4 --> CONFIG5
    CONFIG5 --> CONFIG6
    CONFIG6 --> CONFIG7
    
    CONFIG7 --> SAVE["gef save<br/>Persist configuration"]
    SAVE --> END["Installation Complete"]
```

**Diagram: gef-extras.sh Installation Flow**

The script handles dependency installation with fallback for externally-managed Python environments and automatically configures all GEF settings.

**Sources:** [scripts/gef-extras.sh:1-64]()

### Installation Locations

The script determines the installation directory based on system configuration:

| Condition | Installation Path |
|-----------|------------------|
| `~/.config` directory exists | `~/.config/gef-extras` |
| No `~/.config` directory | `~/.gef-extras` |
| `-p` flag provided | `<specified_path>/gef-extras` |

**Sources:** [scripts/gef-extras.sh:27-36]()

### Command Line Usage

```bash
# Install latest tagged version to default location
bash -c "$(curl -fsSL https://gef.blah.cat/extras.sh)"

# Install specific branch
gef-extras.sh -b dev

# Install to custom location
gef-extras.sh -p /custom/path
```

**Sources:** [scripts/gef-extras.sh:8]()

---

## Extension Loading Mechanism

### Plugin Discovery

GEF automatically loads extensions from the `gef.extra_plugins_dir` directory at startup. The loading process follows the same mechanism as the `source` command.

```mermaid
graph TB
    subgraph "GEF Startup"
        INIT["GEF Initialization"]
        CHECK_DIR["Check gef.extra_plugins_dir"]
    end
    
    INIT --> CHECK_DIR
    
    subgraph "Plugin Directory"
        PLUGIN_DIR["gef.extra_plugins_dir<br/>~/.config/gef-extras/scripts/"]
        
        PY_FILES["*.py files"]
        
        PLUGIN_DIR --> PY_FILES
    end
    
    CHECK_DIR --> PLUGIN_DIR
    
    subgraph "Extension Types"
        CMD_EXT["Custom Commands<br/>@register class MyCommand(GenericCommand)"]
        PANE_EXT["Context Panes<br/>register_external_context_pane()"]
        ARCH_EXT["Architectures<br/>class MyArch(Architecture)"]
    end
    
    PY_FILES --> LOAD["Auto-source each .py file"]
    
    LOAD --> CMD_EXT
    LOAD --> PANE_EXT
    LOAD --> ARCH_EXT
    
    subgraph "Registration"
        REG_CMD["GenericCommand registered<br/>via @register decorator"]
        REG_PANE["Context pane registered<br/>via API call"]
        REG_ARCH["Architecture registered<br/>via class definition"]
    end
    
    CMD_EXT --> REG_CMD
    PANE_EXT --> REG_PANE
    ARCH_EXT --> REG_ARCH
```

**Diagram: Extension Loading and Registration Flow**

Extensions are discovered automatically from the configured plugin directory and registered using the standard GEF extension API.

**Sources:** [docs/api.md:10-12](), [scripts/gef-extras.sh:56]()

---

## Configuration Settings

The `gef-extras.sh` script configures multiple GEF settings to integrate the repository's components:

### Core Settings

| Setting | Purpose | Value |
|---------|---------|-------|
| `gef.extra_plugins_dir` | Directory for auto-loading custom commands | `<install_dir>/scripts` |
| `pcustom.struct_path` | Path to custom structure definitions | `<install_dir>/structs` |
| `syscall-args.path` | Path to syscall tables for architecture-specific syscall resolution | `<install_dir>/scripts/syscall_args/syscall-tables` |
| `context.libc_args_path` | Path to GlibC function signature definitions | `<install_dir>/glibc-function-args` |
| `context.libc_args` | Enable GlibC function argument display | `True` |

**Sources:** [scripts/gef-extras.sh:54-60]()

### Context Layout Modifications

The script appends two custom context panes to the default layout:

```python
# Appended to context.layout setting
context.layout += ' syscall_args'       # Display syscall arguments
context.layout += ' libc_function_args' # Display libc function arguments
```

These panes are implemented as custom context panes in the `scripts/` directory and automatically registered when loaded.

**Sources:** [scripts/gef-extras.sh:54-55]()

---

## Python Dependencies

The `requirements.txt` file in the gef-extras repository specifies Python packages required by various extensions. The installation script automatically installs these dependencies using the same Python version that GDB uses.

### Dependency Installation Process

```mermaid
flowchart LR
    DETECT["Detect GDB Python Version<br/>gdb -q -nx -ex 'pi print(sys.version_info)'"]
    
    INSTALL["python<version> -m pip install<br/>--requirement requirements.txt<br/>--upgrade"]
    
    CHECK{Installation Success?}
    
    MANAGED_ENV["Retry with<br/>--break-system-packages"]
    
    SUCCESS["Dependencies Installed"]
    
    DETECT --> INSTALL
    INSTALL --> CHECK
    CHECK -->|Failed: externally-managed-environment| MANAGED_ENV
    CHECK -->|Success| SUCCESS
    MANAGED_ENV --> SUCCESS
```

**Diagram: Dependency Installation with Externally-Managed Environment Handling**

The script handles Python installations that use PEP 668 externally-managed environments by retrying with the `--break-system-packages` flag.

**Sources:** [scripts/gef-extras.sh:39-52]()

---

## Using gef-extras Extensions

### Available Extension Types

Extensions in gef-extras follow the same patterns as core GEF extensions:

| Extension Type | Location | Description |
|----------------|----------|-------------|
| Custom Commands | `scripts/*.py` | Commands that inherit from `GenericCommand` |
| Context Panes | `scripts/*.py` | Functions registered via `register_external_context_pane()` |
| Custom Architectures | `archs/*.py` | Architecture classes inheriting from `Architecture` |
| Structure Definitions | `structs/*.py` | Python structure definitions for `pcustom` command |
| Syscall Tables | `syscall-tables/` | JSON/text files mapping syscall numbers to names |

**Sources:** [docs/api.md:265](), [scripts/gef-extras.sh:56-58]()

### Manual Loading

Extensions can also be loaded manually without installation:

```bash
# Load a specific extension
gef➤ source /path/to/gef-extras/scripts/my_command.py

# Load all extensions from directory
gef➤ pi import pathlib
gef➤ pi for f in pathlib.Path('/path/to/gef-extras/scripts').glob('*.py'): gdb.execute(f'source {f}')
```

**Sources:** [docs/api.md:36-41]()

---

## Contributing to gef-extras

### Extension Development Guidelines

The gef-extras repository accepts community contributions following these principles:

1. **No restrictions** - All contributions are welcome for review
2. **Experimental features** - Extensions that are too specialized or experimental for core GEF
3. **Architecture support** - Additional CPU architectures not in core
4. **Valuable extensions** - The most useful extensions may be promoted to `gef.py`

**Sources:** [docs/api.md:10-12]()

### Extension Structure Example

A custom command in gef-extras follows the same structure as core commands:

```python
# File: scripts/my_custom_command.py
@register
class MyCustomCommand(GenericCommand):
    """Custom command from gef-extras."""
    _cmdline_ = "mycmd"
    _syntax_  = f"{_cmdline_} [OPTIONS]"
    
    def do_invoke(self, argv):
        # Implementation
        pass
```

When placed in the `scripts/` directory and `gef.extra_plugins_dir` is configured, this command loads automatically at GEF startup.

**Sources:** [docs/api.md:18-34]()

### Architecture Extension Example

Custom architectures demonstrate architecture-specific detection:

```python
# File: archs/my_arch.py
class MyArchitecture(Architecture):
    # Architecture implementation
    
    @staticmethod
    def supports_gdb_arch(gdb_arch: str) -> Optional[bool]:
        # Return True if this architecture should be used
        # based on GDB's reported architecture string
        return bool(re.search("^my-arch-pattern$", gdb_arch))
```

**Sources:** [docs/api.md:262-286]()

---

## Integration with GEF Core

```mermaid
graph TB
    subgraph "GEF Core"
        GEF_INIT["gef.py Initialization"]
        PLUGIN_LOADER["Plugin Loading System"]
        CONFIG_MGR["Configuration Manager<br/>gef.config"]
    end
    
    subgraph "gef-extras Repository"
        EXTRAS_DIR["gef-extras/<install_dir>/"]
        SCRIPTS_DIR["scripts/"]
        STRUCTS_DIR["structs/"]
        SYSCALLS_DIR["syscall-tables/"]
        GLIBC_DIR["glibc-function-args/"]
    end
    
    subgraph "Configuration Bridge"
        SETTING1["gef.extra_plugins_dir"]
        SETTING2["pcustom.struct_path"]
        SETTING3["syscall-args.path"]
        SETTING4["context.libc_args_path"]
    end
    
    GEF_INIT --> CONFIG_MGR
    CONFIG_MGR --> SETTING1
    CONFIG_MGR --> SETTING2
    CONFIG_MGR --> SETTING3
    CONFIG_MGR --> SETTING4
    
    SETTING1 --> SCRIPTS_DIR
    SETTING2 --> STRUCTS_DIR
    SETTING3 --> SYSCALLS_DIR
    SETTING4 --> GLIBC_DIR
    
    SCRIPTS_DIR --> PLUGIN_LOADER
    PLUGIN_LOADER --> REG["@register decorator<br/>register_external_context_pane()"]
    
    subgraph "Loaded Extensions"
        CMD["Custom Commands<br/>Available in GDB prompt"]
        PANES["Custom Context Panes<br/>Display in context command"]
        ARCH["Custom Architectures<br/>Architecture detection"]
    end
    
    REG --> CMD
    REG --> PANES
    REG --> ARCH
```

**Diagram: Integration Between GEF Core and gef-extras**

The gef-extras repository integrates with GEF core through configuration settings that establish directory mappings. Extensions are loaded automatically at startup via the plugin loading system.

**Sources:** [scripts/gef-extras.sh:54-61](), [docs/api.md:10-12]()

---

# Page: Testing Infrastructure

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/api/misc.py](tests/api/misc.py)
- [tests/binaries/canary.c](tests/binaries/canary.c)
- [tests/binaries/default.c](tests/binaries/default.c)
- [tests/binaries/utils.h](tests/binaries/utils.h)
- [tests/commands/gef_remote.py](tests/commands/gef_remote.py)
- [tests/utils.py](tests/utils.py)

</details>



This page documents the testing infrastructure used for validating GEF functionality. GEF employs a remote testing approach that allows commands and features to be tested against various architectures and debugging scenarios. For information about contributing to GEF, see [Contribution Guidelines](#6.3). For details on setting up a development environment, refer to [Setting Up Development Environment](#6.1).

## Overview of the Testing Architecture

GEF uses a sophisticated remote testing framework that enables automated testing of commands and APIs. The testing architecture is designed to validate GEF's cross-architecture capabilities by running tests against various CPU architectures and debugging scenarios.

```mermaid
flowchart TB
    subgraph "Testing Framework"
        RemoteGefTest["RemoteGefUnitTestGeneric"]
        TestUtils["Testing Utilities"]
        TestBinaries["Test Binaries"]
    end

    subgraph "Debug Targets"
        GDBServer["GDBServer Session"]
        QemuUser["QEMU User Session"]
        TestProgram["Debug Target Programs"]
    end

    subgraph "Test Categories"
        CommandTests["Command Tests"]
        APITests["API Tests"]
    end

    RemoteGefTest --> |"inherits from"| UnitTest["Python unittest.TestCase"]
    RemoteGefTest --> |"establishes"| RPyC["RPyC Connection"]
    RemoteGefTest --> |"controls"| GDBServer
    RemoteGefTest --> |"controls"| QemuUser
    
    TestUtils --> |"provides"| RemoteGefTest
    TestBinaries --> |"used by"| TestProgram
    TestProgram --> |"debugged by"| GDBServer
    TestProgram --> |"emulated by"| QemuUser

    CommandTests --> |"extends"| RemoteGefTest
    APITests --> |"extends"| RemoteGefTest
```

Sources: [tests/base.py](), [tests/utils.py:97-168](), [tests/commands/gef_remote.py:9-16]()

## Remote Testing Architecture

The core of GEF's testing framework is the `RemoteGefUnitTestGeneric` class, which uses RPyC (Remote Python Call) to establish a connection between the test runner and GDB. This approach allows test cases to:

1. Start and control a GDB session
2. Execute GEF commands
3. Access the GEF API directly through the remote connection
4. Validate command outputs and memory state

```mermaid
sequenceDiagram
    participant TestCase as "Test Case"
    participant GDBProcess as "GDB Process"
    participant GEF as "GEF Plugin"
    participant Target as "Debug Target"
    
    TestCase->>GDBProcess: Start GDB with GEF
    GDBProcess->>GEF: Load GEF plugin
    TestCase->>GDBProcess: Establish RPyC connection
    TestCase->>GDBProcess: Execute "target debug_binary"
    GDBProcess->>Target: Start/attach to target
    
    TestCase->>GDBProcess: Execute GEF command
    GDBProcess->>GEF: Process command
    GEF->>Target: Access target memory/registers
    GEF-->>GDBProcess: Return command output
    GDBProcess-->>TestCase: Return command result
    
    TestCase->>GDBProcess: Access GEF API via RPyC
    GDBProcess->>GEF: Execute API call
    GEF-->>GDBProcess: Return API result
    GDBProcess-->>TestCase: Return remote result
    
    TestCase->>TestCase: Assert expected behavior
```

Sources: [tests/commands/gef_remote.py:19-75](), [tests/api/misc.py:16-80]()

## Base Test Class Structure

The `RemoteGefUnitTestGeneric` class serves as the foundation for all GEF tests. It handles initialization of the test environment, connecting to GDB, and providing access to the GEF API.

Key components of this class include:

- Setup and teardown methods for test environment
- GDB process management
- RPyC connection establishment
- Helper methods for test execution

Test cases inherit from this base class and implement specific test methods for different commands or API functionalities.

Sources: [tests/commands/nop.py:21-277](), [tests/api/misc.py:16-80]()

## Testing Utilities

GEF provides a comprehensive set of testing utilities in `tests/utils.py` to support the testing framework. These utilities include:

| Category | Functions | Purpose |
|----------|-----------|---------|
| Debug Target | `debug_target()` | Creates or retrieves test binaries for debugging |
| GDBServer | `start_gdbserver()`, `stop_gdbserver()`, `gdbserver_session()` | Manage GDBServer sessions for remote debugging tests |
| QEMU | `start_qemuuser()`, `stop_qemuuser()`, `qemuuser_session()` | Manage QEMU user mode sessions for architecture emulation |
| Memory | `u8()`, `u16()`, `u32()`, `u64()`, `p8()`, `p16()`, `p32()`, `p64()` | Memory reading and writing utilities |
| Symbol | `find_symbol()` | Locate symbols in ELF binaries |
| Text Processing | `findlines()`, `removeafter()`, `removeuntil()` | Process command output text |

```mermaid
classDiagram
    class TestUtils {
        +which(program: str): Path
        +is_64b(): bool
        +is_32b(): bool
        +debug_target(name: str, extension: str): Path
        +start_gdbserver(exe, host, port): Popen
        +stop_gdbserver(gdbserver): None
        +gdbserver_session(port, host, exe): contextmanager
        +start_qemuuser(exe, port): Popen
        +stop_qemuuser(process): None
        +qemuuser_session(): contextmanager
        +find_symbol(binary: Path, symbol: str): int
        +findlines(substring: str, buffer: str): List[str]
        +removeafter(substring: str, buffer: str, included: bool): str
        +removeuntil(substring: str, buffer: str, included: bool): str
        +download_file(url: str): Optional[bytes]
        +u8/u16/u32/u64(x: bytes): int
        +p8/p16/p32/p64(x: int): bytes
    }
```

Sources: [tests/utils.py:20-303]()

## Testing Debug Sessions

GEF tests can be executed in different debug session modes:

### GDBServer Mode

This mode tests GEF's functionality when connected to a remote target via GDBServer:

```python
def test_cmd_gef_remote_gdbserver(self):
    gdb = self._gdb
    gef = self._gef
    root = self._conn.root
    # ... test implementation
    with gdbserver_session(port=port):
        gdb.execute(f"gef-remote {GDBSERVER_DEFAULT_HOST} {port}")
        # ... assertions
```

Sources: [tests/commands/gef_remote.py:26-40](), [tests/utils.py:97-139]()

### QEMU User Mode

This mode tests GEF's functionality with QEMU user-mode emulation, allowing testing for different architectures:

```python
def test_cmd_gef_remote_qemu_user(self):
    # ... test setup
    with qemuuser_session(port=port):
        cmd = f"gef-remote --qemu-user --qemu-binary {self._target} {GDBSERVER_DEFAULT_HOST} {port}"
        gdb.execute(cmd)
        # ... assertions
```

Sources: [tests/commands/gef_remote.py:42-59](), [tests/utils.py:142-167]()

## Test Binaries

The framework includes test binaries in the `tests/binaries/` directory that are used for testing specific functionalities:

- `default.out`: Default test binary used for most tests
- `mmap-known-address.out`: Test binary that maps memory at known addresses
- Other specialized binaries for specific feature testing

The framework can automatically build these binaries using a makefile.

Sources: [tests/binaries/mmap-known-address.c:1-50](), [tests/utils.py:88-94]()

## Writing Tests for GEF Commands

Tests for GEF commands follow a standard pattern:

1. Inherit from `RemoteGefUnitTestGeneric`
2. Define test methods that:
   - Set up the test environment
   - Execute GEF commands
   - Validate command output and/or memory state

Example of a command test structure:

```python
class CommandNameTest(RemoteGefUnitTestGeneric):
    """Test for the 'command_name' command"""
    
    def setUp(self) -> None:
        self._target = debug_target("specific_binary")
        return super().setUp()
    
    def test_basic_functionality(self):
        # Start the debugged program
        self._gdb.execute("start")
        
        # Execute the command
        result = self._gdb.execute("command_name --option", to_string=True)
        
        # Validate the output
        self.assertIn("expected output", result)
        
        # Validate memory state
        memory = self._gef.memory.read(address, size)
        self.assertEqual(expected_value, memory)
```

Sources: [tests/commands/nop.py:21-240]()

## Architecture-Specific Testing

GEF tests can be conditionally executed based on the current architecture using pytest markers:

```python
@pytest.mark.skipif(ARCH not in ("i686", "x86_64"), reason=f"Skipped for {ARCH}")
def test_architecture_specific_feature(self):
    # Test implementation for x86 architectures only
```

This allows the test suite to run on different architectures while skipping tests that are not applicable to the current architecture.

Sources: [tests/commands/nop.py:32-238](), [tests/utils.py:30-34]()

## Running the Test Suite

The test suite is designed to be run using pytest. Tests can be executed against different architectures to validate GEF's cross-architecture support.

Command for running tests:
```
pytest -xvs tests/
```

To run specific test categories:
```
pytest -xvs tests/commands/
pytest -xvs tests/api/
```

Tests can be marked as slow to be skipped in regular test runs:
```python
@pytest.mark.slow
def test_slow_functionality(self):
    # Test implementation that takes a long time
```

Sources: [tests/commands/gef_remote.py:42]()

## Integration with CI Pipeline

The testing framework is integrated with GEF's CI pipeline to automatically run tests on different architectures and validate changes before they are merged.

The CI configuration specifies:
1. Which architectures to test against
2. Which test categories to run
3. Coverage requirements

Sources: [tests/utils.py:35-44]()

## Summary

GEF's testing framework provides a robust infrastructure for validating the functionality of GEF commands and APIs across different architectures and debugging scenarios. The remote testing approach allows for comprehensive testing of GEF's interaction with GDB and target programs, ensuring that GEF works correctly in various environments.

---

# Page: Test Architecture

# Test Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/binaries/canary.c](tests/binaries/canary.c)
- [tests/binaries/default.c](tests/binaries/default.c)
- [tests/binaries/utils.h](tests/binaries/utils.h)

</details>



## Purpose and Scope

This document explains GEF's testing infrastructure architecture, specifically the remote debugging approach used to validate GEF functionality. The core of this architecture is the `RemoteGefUnitTestGeneric` base class, which uses `rpyc` (Remote Python Call) to establish communication between test code and a separate GDB process running GEF. This enables comprehensive testing while maintaining isolation between the test environment and the GEF runtime environment.

For information about writing specific tests using this architecture, see [Writing Tests](#7.3). For details about test utilities like `debug_target()` and session managers, see [Test Utilities](#7.2).

## Overview

GEF's testing architecture solves a fundamental challenge: how to test a GDB extension that modifies GDB's internal state while maintaining test isolation and enabling introspection of GEF's runtime behavior. The solution uses a remote procedure call mechanism to separate the test runner from the GEF runtime.

### Key Design Principles

| Principle | Implementation | Benefit |
|-----------|----------------|---------|
| **Process Isolation** | Tests run in separate process from GEF/GDB | Prevents test interference, enables parallel execution |
| **Remote Introspection** | `rpyc` proxy objects expose GEF internals | Tests can inspect GEF state without direct coupling |
| **Lazy Compilation** | Test binaries compiled on-demand | Reduces test setup overhead |
| **Subprocess Management** | Context managers for `gdbserver`/`qemu-user` | Ensures proper cleanup of debug targets |

Sources: High-level diagram 5 (Testing and Quality Assurance Infrastructure)

## Architecture Components

```mermaid
graph TB
    subgraph "Test Process"
        PYTEST["pytest runner"]
        TESTCLASS["RemoteGefUnitTestGeneric<br/>(test subclass)"]
        TESTMETHOD["test_* methods"]
        
        PYTEST --> TESTCLASS
        TESTCLASS --> TESTMETHOD
    end
    
    subgraph "rpyc Communication Layer"
        RPYC_CLIENT["rpyc client"]
        RPYC_SERVER["rpyc server"]
        SOCKET["Unix socket or TCP"]
        
        RPYC_CLIENT --> SOCKET
        SOCKET --> RPYC_SERVER
    end
    
    subgraph "GDB Process"
        GDB_PROC["GDB subprocess<br/>(Popen)"]
        TEMP_INIT["Temporary .gdbinit<br/>(sources gef.py)"]
        GEF_RUNTIME["GEF runtime"]
        GDB_API["GDB Python API"]
        
        GDB_PROC --> TEMP_INIT
        TEMP_INIT --> GEF_RUNTIME
        GEF_RUNTIME --> GDB_API
        RPYC_SERVER --> GEF_RUNTIME
        RPYC_SERVER --> GDB_API
    end
    
    subgraph "Test Utilities"
        DEBUG_TARGET["debug_target()<br/>(compile binaries)"]
        GDBSERVER["gdbserver_session<br/>(context manager)"]
        QEMU["qemuuser_session<br/>(context manager)"]
    end
    
    TESTCLASS -->|"setUp()"| RPYC_CLIENT
    TESTCLASS -->|"setUp()"| GDB_PROC
    TESTMETHOD -->|"self._gdb"| RPYC_CLIENT
    TESTMETHOD -->|"self._gef"| RPYC_CLIENT
    TESTMETHOD --> DEBUG_TARGET
    TESTMETHOD --> GDBSERVER
    TESTMETHOD --> QEMU
    
    RPYC_CLIENT -.->|"attribute access"| GEF_RUNTIME
    RPYC_CLIENT -.->|"method calls"| GDB_API
```

**Figure 1: Test Architecture Component Interaction**

Sources: High-level diagram 5 (Testing and Quality Assurance Infrastructure)

## RemoteGefUnitTestGeneric Base Class

The `RemoteGefUnitTestGeneric` class serves as the foundation for all GEF tests. It inherits from `unittest.TestCase` and implements the setup/teardown lifecycle to manage the remote GDB process and `rpyc` connection.

### Class Responsibilities

| Responsibility | Implementation Method | Description |
|----------------|----------------------|-------------|
| **Process Spawning** | `setUp()` | Launches GDB subprocess with temporary init file |
| **Connection Establishment** | `setUp()` | Establishes `rpyc` connection to GDB process |
| **Proxy Management** | `self._gdb`, `self._gef` | Provides proxy objects for remote access |
| **Cleanup** | `tearDown()` | Terminates GDB process and closes connections |
| **Error Handling** | Exception propagation | Ensures test failures propagate correctly |

### Test Lifecycle Flow

```mermaid
sequenceDiagram
    participant PT as pytest
    participant TC as Test Class
    participant RPYC as rpyc Client
    participant GDB as GDB Process
    participant GEF as GEF Runtime
    
    PT->>TC: Instantiate test class
    PT->>TC: setUp()
    
    TC->>GDB: subprocess.Popen(gdb args)
    TC->>GDB: Create temp .gdbinit
    GDB->>GEF: Source gef.py
    GEF->>GEF: Start rpyc server
    
    TC->>RPYC: Connect to rpyc server
    RPYC->>GEF: Establish connection
    TC->>TC: Store proxies (self._gdb, self._gef)
    
    PT->>TC: test_something()
    TC->>RPYC: self._gef.arch.pc
    RPYC->>GEF: Get attribute
    GEF-->>RPYC: Return value
    RPYC-->>TC: Return proxy
    
    TC->>RPYC: self._gdb.execute("break main")
    RPYC->>GDB: Execute GDB command
    GDB-->>RPYC: Command result
    RPYC-->>TC: Return result
    
    PT->>TC: tearDown()
    TC->>RPYC: Close connection
    TC->>GDB: Terminate subprocess
    GDB->>GDB: Exit
```

**Figure 2: Test Execution Sequence**

Sources: High-level diagram 5 (Testing and Quality Assurance Infrastructure)

## rpyc Communication Layer

The `rpyc` library enables transparent remote procedure calls between the test process and the GDB process. This allows tests to interact with GEF as if it were running in the same process, while maintaining complete isolation.

### Proxy Objects

Tests interact with GEF through two primary proxy objects:

| Proxy Object | Type | Provides Access To |
|--------------|------|-------------------|
| `self._gdb` | rpyc proxy | GDB Python API (`gdb` module) |
| `self._gef` | rpyc proxy | GEF singleton (`gef` global object) |

### Attribute Access Patterns

```mermaid
graph LR
    TEST["Test Method"]
    
    subgraph "Remote Access Patterns"
        GDB_EXEC["self._gdb.execute('cmd')"]
        GDB_PARSE["self._gdb.parse_and_eval('expr')"]
        GEF_ARCH["self._gef.arch.pc"]
        GEF_MEM["self._gef.memory.maps"]
        GEF_HEAP["self._gef.heap.main_arena"]
        GEF_CONFIG["self._gef.config['context.layout']"]
    end
    
    TEST --> GDB_EXEC
    TEST --> GDB_PARSE
    TEST --> GEF_ARCH
    TEST --> GEF_MEM
    TEST --> GEF_HEAP
    TEST --> GEF_CONFIG
    
    GDB_EXEC -.->|"rpyc call"| GDB_API["GDB API<br/>(remote)"]
    GDB_PARSE -.->|"rpyc call"| GDB_API
    GEF_ARCH -.->|"rpyc call"| GEF_SINGLETON["GEF Singleton<br/>(remote)"]
    GEF_MEM -.->|"rpyc call"| GEF_SINGLETON
    GEF_HEAP -.->|"rpyc call"| GEF_SINGLETON
    GEF_CONFIG -.->|"rpyc call"| GEF_SINGLETON
```

**Figure 3: Remote Access Patterns via rpyc Proxies**

Sources: High-level diagram 5 (Testing and Quality Assurance Infrastructure)

## GDB Subprocess Management

### Initialization File Strategy

Each test creates a temporary GDB initialization file that sources `gef.py` and starts the `rpyc` server. This ensures:

1. **Isolation**: Each test has its own GEF instance
2. **Clean State**: No persistent configuration between tests
3. **Debugging**: Failed tests can be reproduced with the same init file

### Process Lifecycle

```mermaid
stateDiagram-v2
    [*] --> NotStarted
    NotStarted --> Spawning: setUp() called
    Spawning --> Initializing: subprocess.Popen()
    Initializing --> SourceGEF: GDB starts
    SourceGEF --> StartRpyc: source gef.py
    StartRpyc --> WaitingConnection: rpyc server listening
    WaitingConnection --> Connected: rpyc client connects
    Connected --> Running: test executes
    Running --> Running: execute GDB commands
    Running --> Terminating: tearDown() called
    Terminating --> Cleanup: subprocess.terminate()
    Cleanup --> [*]
    
    Running --> Error: exception raised
    Error --> Terminating: cleanup
```

**Figure 4: GDB Subprocess State Machine**

Sources: High-level diagram 5 (Testing and Quality Assurance Infrastructure)

## Test Binary Compilation

Test binaries are compiled on-demand using the `debug_target()` utility function. This function implements a lazy compilation strategy that checks if a binary needs recompilation based on source file timestamps.

### Compilation Strategy

| Aspect | Implementation | Rationale |
|--------|----------------|-----------|
| **Build System** | `make` with per-architecture Makefiles | Supports cross-compilation for multiple architectures |
| **Caching** | Compiled binaries stored in `tests/binaries/` | Avoids recompilation unless source changes |
| **Architecture Support** | Separate build targets per architecture | Enables testing on x86, ARM, MIPS, PowerPC, SPARC, RISC-V |
| **Debug Symbols** | All binaries compiled with `-g` flag | Ensures GDB can provide full debugging information |

### Test Binary Examples

The test suite includes several standard test binaries that exercise different GEF features:

| Binary | Source | Purpose |
|--------|--------|---------|
| `default` | [tests/binaries/default.c:1-17]() | Basic "Hello World" for command testing |
| `canary` | [tests/binaries/canary.c:1-30]() | Stack canary detection testing |
| Architecture-specific | Various | Test architecture-specific features |

Sources: [tests/binaries/default.c:1-17](), [tests/binaries/canary.c:1-30]()

### Debug Break Utilities

The test binaries use architecture-specific debug break mechanisms defined in [tests/binaries/utils.h:1-49](). This header provides a `DebugBreak()` macro that compiles to the appropriate interrupt instruction for each supported architecture:

| Architecture | Implementation |
|--------------|----------------|
| x86/x86_64 | `int $3` instruction |
| ARM/AArch64 | `raise(SIGINT)` |
| MIPS/MIPS64 | `raise(SIGINT)` |
| PowerPC | `raise(SIGINT)` |
| RISC-V | `raise(SIGINT)` |

Sources: [tests/binaries/utils.h:1-49]()

## Remote Debugging Session Management

For tests that require remote debugging (e.g., testing `gef-remote` or cross-architecture debugging), the framework provides context managers that handle the lifecycle of debug servers.

### Session Manager Architecture

```mermaid
graph TB
    TEST["Test Method"]
    
    subgraph "gdbserver_session"
        GS_MGR["Context Manager"]
        GS_PROC["gdbserver process"]
        GS_PORT["TCP port allocation"]
        
        GS_MGR --> GS_PROC
        GS_MGR --> GS_PORT
    end
    
    subgraph "qemuuser_session"
        QEMU_MGR["Context Manager"]
        QEMU_PROC["qemu-user process"]
        QEMU_PORT["TCP port allocation"]
        
        QEMU_MGR --> QEMU_PROC
        QEMU_MGR --> QEMU_PORT
    end
    
    TEST -->|"with gdbserver_session(...)"| GS_MGR
    TEST -->|"with qemuuser_session(...)"| QEMU_MGR
    
    GS_PROC -->|"--multi :port"| DEBUG_TARGET["Debug Target Binary"]
    QEMU_PROC -->|"-g port"| DEBUG_TARGET
    
    TEST -->|"gef-remote :port"| GS_PROC
    TEST -->|"gef-remote :port"| QEMU_PROC
```

**Figure 5: Remote Debugging Session Management**

Sources: High-level diagram 5 (Testing and Quality Assurance Infrastructure)

## Test Isolation and Cleanup

The architecture ensures proper cleanup even when tests fail:

### Cleanup Guarantees

| Resource | Cleanup Mechanism | Trigger |
|----------|------------------|---------|
| **GDB Process** | `subprocess.terminate()` then `kill()` | `tearDown()` always called |
| **rpyc Connection** | Connection close | `tearDown()` always called |
| **Temporary Files** | `tempfile.NamedTemporaryFile` auto-deletion | Context manager exit |
| **gdbserver Process** | Process termination | Context manager `__exit__` |
| **qemu-user Process** | Process termination | Context manager `__exit__` |
| **Allocated Ports** | Port release | Context manager `__exit__` |

### Error Propagation

When errors occur in the GDB process, they are propagated back to the test process through the `rpyc` connection:

```mermaid
sequenceDiagram
    participant Test
    participant rpyc
    participant GDB
    participant GEF
    
    Test->>rpyc: self._gef.some_method()
    rpyc->>GEF: Call method
    GEF->>GEF: Exception raised
    GEF-->>rpyc: Exception object
    rpyc-->>Test: Re-raise exception
    Test->>Test: Test fails with traceback
```

**Figure 6: Exception Propagation Flow**

Sources: High-level diagram 5 (Testing and Quality Assurance Infrastructure)

## Integration with pytest

The `RemoteGefUnitTestGeneric` class integrates seamlessly with `pytest`, which serves as the test runner:

### pytest Integration Points

| Feature | Integration | Benefit |
|---------|-------------|---------|
| **Test Discovery** | Standard `test_*.py` naming | Automatic test collection |
| **Fixtures** | Can be combined with pytest fixtures | Enables test parameterization |
| **Markers** | `@pytest.mark` decorators supported | Test categorization and selective execution |
| **Coverage** | `pytest-cov` plugin integration | Code coverage reporting |
| **Benchmarking** | `pytest-benchmark` plugin | Performance regression detection |
| **Parallel Execution** | `pytest-xdist` plugin | Faster test suite execution |

### Test Execution Example

A typical test method structure:

```
test_something():
    1. Compile test binary with debug_target()
    2. Load binary in GDB via self._gdb.execute("file ...")
    3. Set breakpoint via self._gdb.execute("break ...")
    4. Run to breakpoint via self._gdb.execute("run")
    5. Execute GEF command via self._gdb.execute("gef-command")
    6. Inspect GEF state via self._gef.* proxies
    7. Assert expected behavior
```

Sources: High-level diagram 5 (Testing and Quality Assurance Infrastructure)

## Benefits of the Remote Architecture

This architecture provides several critical advantages:

### Testability Benefits

| Benefit | Technical Reason |
|---------|-----------------|
| **State Isolation** | Each test runs in fresh GDB/GEF instance |
| **Parallel Execution** | No shared state between test processes |
| **Introspection** | Direct access to GEF internals via proxies |
| **Debugging** | Failed tests can be reproduced by running saved GDB commands |
| **Cross-Architecture** | `qemu-user` sessions enable testing on non-native architectures |

### Reliability Benefits

| Benefit | Technical Reason |
|---------|-----------------|
| **Crash Isolation** | GDB crashes don't crash test runner |
| **Deterministic Cleanup** | Process termination ensures resources released |
| **Reproducibility** | Temporary init files provide exact reproduction steps |
| **Error Context** | Full GDB/GEF state available when tests fail |

Sources: High-level diagram 5 (Testing and Quality Assurance Infrastructure)

## Summary

The test architecture implements a robust remote testing framework that:

1. **Isolates** each test in a separate GDB subprocess
2. **Connects** test code to GEF runtime via `rpyc` proxies
3. **Manages** test binary compilation and debug server lifecycle
4. **Ensures** proper cleanup regardless of test outcome
5. **Integrates** with `pytest` ecosystem for coverage and benchmarking

This architecture enables comprehensive testing of GEF's 50+ commands and internal subsystems while maintaining test reliability and debuggability.

Sources: High-level diagram 5 (Testing and Quality Assurance Infrastructure)

---

# Page: Test Utilities

# Test Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/api/misc.py](tests/api/misc.py)
- [tests/commands/gef_remote.py](tests/commands/gef_remote.py)
- [tests/utils.py](tests/utils.py)

</details>



## Purpose and Scope

This page documents the helper functions and utilities provided in the `tests/utils.py` module that simplify writing tests for GEF. These utilities handle common testing tasks such as compiling test binaries, managing remote debugging sessions, manipulating binary data, and processing test output.

For information about the testing architecture and the `RemoteGefUnitTestGeneric` base class that uses these utilities, see [Test Architecture](#7.1). For guidance on writing tests using these utilities, see [Writing Tests](#7.3).

**Sources:** [tests/utils.py:1-305]()

---

## Utility Categories Overview

The test utilities module provides five functional categories of helper functions, plus configuration constants used throughout the test suite.

```mermaid
graph TB
    subgraph "Test Utilities Module (tests/utils.py)"
        UTILS["tests/utils.py"]
        
        subgraph "Binary Management"
            DEBUG_TARGET["debug_target()"]
            MAKE_SYSTEM["make integration"]
            WHICH["which()"]
        end
        
        subgraph "Remote Debugging Sessions"
            GDBSERVER["gdbserver_session()"]
            START_GDBSERVER["start_gdbserver()"]
            STOP_GDBSERVER["stop_gdbserver()"]
            QEMU["qemuuser_session()"]
            START_QEMU["start_qemuuser()"]
            STOP_QEMU["stop_qemuuser()"]
        end
        
        subgraph "Data Manipulation"
            PACK["p8(), p16(), p32(), p64()"]
            UNPACK["u8(), u16(), u32(), u64()"]
        end
        
        subgraph "String Processing"
            FINDLINES["findlines()"]
            REMOVEAFTER["removeafter()"]
            REMOVEUNTIL["removeuntil()"]
        end
        
        subgraph "Binary Analysis"
            FIND_SYMBOL["find_symbol()"]
            OBJDUMP["objdump integration"]
        end
        
        subgraph "Configuration Constants"
            CONSTS["TMPDIR, ARCH, GEF_PATH,<br/>GDBSERVER_DEFAULT_PORT,<br/>CI_VALID_ARCHITECTURES"]
        end
        
        UTILS --> DEBUG_TARGET
        UTILS --> GDBSERVER
        UTILS --> PACK
        UTILS --> FINDLINES
        UTILS --> FIND_SYMBOL
        UTILS --> CONSTS
        
        DEBUG_TARGET --> MAKE_SYSTEM
        GDBSERVER --> START_GDBSERVER
        GDBSERVER --> STOP_GDBSERVER
        QEMU --> START_QEMU
        QEMU --> STOP_QEMU
        FIND_SYMBOL --> OBJDUMP
    end
    
    TEST_CASES["Test Cases"] --> UTILS
    
    style UTILS fill:#f9f9f9,stroke:#333,stroke-width:3px
```

**Sources:** [tests/utils.py:1-305]()

---

## Binary Compilation and Target Management

### debug_target() Function

The `debug_target()` function provides lazy compilation of test binaries. It checks if a compiled binary exists in the temporary directory and compiles it using the Makefile system if not found.

| Function | Parameters | Return Type | Purpose |
|----------|-----------|-------------|---------|
| `debug_target()` | `name: str`, `extension: str = ".out"` | `pathlib.Path` | Returns path to compiled test binary, compiling if necessary |
| `which()` | `program: str` | `pathlib.Path` | Locates executable in PATH |

```mermaid
flowchart LR
    TEST["Test Case"] -->|"debug_target('default')"| FUNC["debug_target()"]
    FUNC -->|"Check exists"| TARGET["TMPDIR/default.out"]
    TARGET -->|"Not found"| MAKE["make -C tests/binaries"]
    MAKE --> COMPILE["Compile binary"]
    COMPILE --> TARGET
    TARGET -->|"Return"| PATH["pathlib.Path"]
    PATH --> TEST
    
    TARGET -->|"Already exists"| PATH
```

**Implementation Details:**

The function constructs the target path as `TMPDIR / f"{name}{extension}"` and delegates compilation to the Makefile system if the binary doesn't exist.

**Sources:** [tests/utils.py:89-96](), [tests/utils.py:20-26]()

**Example Usage:**

```python
# From tests/commands/gef_remote.py
self._target = debug_target("default")

# From tests/api/misc.py
self._target = debug_target("default")
```

**Sources:** [tests/commands/gef_remote.py:23](), [tests/api/misc.py:20]()

---

## Remote Debugging Session Management

The utilities provide context managers for managing `gdbserver` and `qemu-user` debugging sessions with automatic lifecycle management.

### gdbserver Session Management

```mermaid
graph TB
    subgraph "gdbserver_session Context Manager"
        ENTER["__enter__"]
        START["start_gdbserver()"]
        POPEN["subprocess.Popen"]
        DELAY["time.sleep(1)"]
        YIELD["yield sess"]
        EXIT["__exit__"]
        STOP["stop_gdbserver()"]
        KILL["subprocess.kill()"]
        
        ENTER --> START
        START -->|"Create"| POPEN
        POPEN --> DELAY
        DELAY -->|"Wait for listen"| YIELD
        YIELD -->|"finally"| EXIT
        EXIT --> STOP
        STOP --> KILL
    end
    
    TEST["Test Code"] -->|"with gdbserver_session():"| ENTER
    YIELD -->|"Controlled session"| TEST
```

**Sources:** [tests/utils.py:129-141](), [tests/utils.py:98-127]()

### Function Reference

| Function | Parameters | Return Type | Purpose |
|----------|-----------|-------------|---------|
| `start_gdbserver()` | `exe`, `host`, `port` | `subprocess.Popen` | Launch gdbserver process |
| `stop_gdbserver()` | `gdbserver: Popen` | `None` | Terminate gdbserver and wait |
| `gdbserver_session()` | `port`, `host`, `exe` | Context Manager | Manage gdbserver lifecycle |
| `start_qemuuser()` | `exe`, `port` | `subprocess.Popen` | Launch qemu-user with GDB stub |
| `stop_qemuuser()` | `process: Popen` | `None` | Terminate qemu-user process |
| `qemuuser_session()` | `*args`, `**kwargs` | Context Manager | Manage qemu-user lifecycle |

**Sources:** [tests/utils.py:98-169]()

### Default Configuration

The module defines default connection parameters:

| Constant | Value | Purpose |
|----------|-------|---------|
| `GDBSERVER_DEFAULT_HOST` | `"localhost"` | Default hostname for gdbserver |
| `GDBSERVER_DEFAULT_PORT` | `1234` | Default port for gdbserver |
| `GDBSERVER_BINARY` | `which("gdbserver")` | Path to gdbserver executable |
| `QEMU_USER_X64_BINARY` | `which("qemu-x86_64")` | Path to qemu-x86_64 executable |

**Sources:** [tests/utils.py:42-48]()

**Example Usage:**

```python
# From tests/commands/gef_remote.py
with gdbserver_session(port=port):
    gdb.execute(f"gef-remote {GDBSERVER_DEFAULT_HOST} {port}")
    res = root.eval("str(gef.session.remote)")
    assert res.startswith(f"RemoteSession(target='{GDBSERVER_DEFAULT_HOST}:{port}'")

with qemuuser_session(port=port):
    cmd = f"gef-remote --qemu-user --qemu-binary {self._target} {GDBSERVER_DEFAULT_HOST} {port}"
    gdb.execute(cmd)
    res = root.eval("str(gef.session.remote)")
```

**Sources:** [tests/commands/gef_remote.py:36-59]()

---

## Data Manipulation Functions

The test utilities provide pack and unpack functions for converting between integers and bytes in little-endian format, following common CTF/exploit development conventions.

### Pack/Unpack Function Map

```mermaid
graph LR
    subgraph "Pack Functions (int → bytes)"
        P8["p8(x: int)"]
        P16["p16(x: int)"]
        P32["p32(x: int)"]
        P64["p64(x: int)"]
    end
    
    subgraph "Unpack Functions (bytes → int)"
        U8["u8(x: bytes)"]
        U16["u16(x: bytes)"]
        U32["u32(x: bytes)"]
        U64["u64(x: bytes)"]
    end
    
    subgraph "struct module"
        PACK["struct.pack()"]
        UNPACK["struct.unpack()"]
    end
    
    P8 --> PACK
    P16 --> PACK
    P32 --> PACK
    P64 --> PACK
    
    U8 --> UNPACK
    U16 --> UNPACK
    U32 --> UNPACK
    U64 --> UNPACK
    
    INT["Integer Values"] --> P8
    INT --> P16
    INT --> P32
    INT --> P64
    
    BYTES["Byte Sequences"] --> U8
    BYTES --> U16
    BYTES --> U32
    BYTES --> U64
```

**Sources:** [tests/utils.py:275-304]()

### Function Reference Table

| Function | Format | Bytes | Description |
|----------|--------|-------|-------------|
| `p8(x)` | `<B` | 1 | Pack integer to 8-bit little-endian bytes |
| `p16(x)` | `<H` | 2 | Pack integer to 16-bit little-endian bytes |
| `p32(x)` | `<I` | 4 | Pack integer to 32-bit little-endian bytes |
| `p64(x)` | `<Q` | 8 | Pack integer to 64-bit little-endian bytes |
| `u8(x)` | `<B` | 1 | Unpack 8-bit little-endian bytes to integer |
| `u16(x)` | `<H` | 2 | Unpack 16-bit little-endian bytes to integer |
| `u32(x)` | `<I` | 4 | Unpack 32-bit little-endian bytes to integer |
| `u64(x)` | `<Q` | 8 | Unpack 64-bit little-endian bytes to integer |

All functions use little-endian byte order (indicated by the `<` prefix in format strings).

**Sources:** [tests/utils.py:275-304]()

---

## String Processing Utilities

String processing functions help parse and manipulate test output from GDB commands.

### Function Reference

| Function | Parameters | Return Type | Purpose |
|----------|-----------|-------------|---------|
| `findlines()` | `substring: str`, `buffer: str` | `List[str]` | Extract lines containing substring |
| `removeafter()` | `substring: str`, `buffer: str`, `included: bool = False` | `str` | Truncate buffer after substring |
| `removeuntil()` | `substring: str`, `buffer: str`, `included: bool = False` | `str` | Truncate buffer until substring |

```mermaid
flowchart TB
    BUFFER["Test Output Buffer"]
    
    BUFFER --> FINDLINES["findlines(pattern, buffer)"]
    FINDLINES --> LINES["List of matching lines"]
    
    BUFFER --> REMOVEAFTER["removeafter(substring, buffer, included)"]
    REMOVEAFTER --> TRUNCATED1["Buffer truncated after substring"]
    
    BUFFER --> REMOVEUNTIL["removeuntil(substring, buffer, included)"]
    REMOVEUNTIL --> TRUNCATED2["Buffer truncated until substring"]
    
    LINES --> ASSERT["Test Assertions"]
    TRUNCATED1 --> ASSERT
    TRUNCATED2 --> ASSERT
```

**Sources:** [tests/utils.py:201-256]()

### Implementation Details

**`findlines(substring, buffer)`** - Returns all lines from `buffer` that contain `substring`, with whitespace stripped:
```python
return [line.strip() for line in buffer.splitlines() if substring in line.strip()]
```

**`removeafter(substring, buffer, included)`** - Truncates `buffer` after the first occurrence of `substring`. If `included=True`, the substring is included in the result:
```python
idx = buffer.find(substring)
if idx < 0:
    return buffer
if not included:
    idx += len(substring)
return buffer[:idx]
```

**`removeuntil(substring, buffer, included)`** - Truncates `buffer` before the first occurrence of `substring`. If `included=True`, the substring is included in the result.

**Sources:** [tests/utils.py:201-256]()

---

## Binary Analysis Utilities

### find_symbol() Function

The `find_symbol()` function locates symbols in ELF binaries by parsing `objdump` output.

```mermaid
flowchart LR
    BINARY["ELF Binary<br/>(pathlib.Path)"]
    SYMBOL["Symbol Name<br/>(str)"]
    
    BINARY --> OBJDUMP["objdump -t binary"]
    SYMBOL --> OBJDUMP
    
    OBJDUMP --> OUTPUT["SYMBOL TABLE:<br/>0000000000000318 l d .interp ...<br/>0000000000000338 l d .note.gnu ..."]
    
    OUTPUT --> PARSE["Parse lines:<br/>split() and filter"]
    PARSE --> MATCH["Match symbol name"]
    MATCH -->|"Found"| ADDR["Return address (int)"]
    MATCH -->|"Not found"| ERROR["Raise KeyError"]
```

**Sources:** [tests/utils.py:171-198]()

### Function Signature

```python
def find_symbol(binary: pathlib.Path, symbol: str) -> int
```

**Parameters:**
- `binary`: Path to the ELF binary to inspect
- `symbol`: Name of the symbol to find

**Returns:** The address/offset of the symbol as an integer

**Raises:** `KeyError` if the symbol is not found in the binary

### objdump Output Format

The function expects `objdump -t` output in the following format:

```
SYMBOL TABLE:
0000000000000318 l    d  .interp        0000000000000000              .interp
0000000000000338 l    d  .note.gnu.property     0000000000000000              .note.gnu.property
000000000000037c l    d  .note.ABI-tag  0000000000000000              .note.ABI-tag
```

The function parses each line by splitting on whitespace and matching the last field against the requested symbol name. The first field (hexadecimal address) is extracted and returned as an integer.

**Sources:** [tests/utils.py:171-198]()

---

## Configuration Constants

The module defines numerous constants used throughout the test suite for environment detection, path configuration, and default values.

### Environment and Architecture

| Constant | Value | Purpose |
|----------|-------|---------|
| `ARCH` | `os.getenv("GEF_CI_ARCH") or platform.machine()` | Current architecture, lowercased |
| `CI_VALID_ARCHITECTURES_32B` | `("i686", "armv7l")` | Supported 32-bit architectures |
| `CI_VALID_ARCHITECTURES_64B` | `("x86_64", "aarch64", "mips64el", "ppc64le", "riscv64")` | Supported 64-bit architectures |
| `CI_VALID_ARCHITECTURES` | Combined tuple | All supported architectures |
| `IN_GITHUB_ACTIONS` | `os.getenv("GITHUB_ACTIONS") == "true"` | Whether running in GitHub Actions CI |

**Sources:** [tests/utils.py:30-58]()

### Helper Functions

| Function | Return Type | Purpose |
|----------|-------------|---------|
| `is_64b()` | `bool` | Check if current architecture is 64-bit |
| `is_32b()` | `bool` | Check if current architecture is 32-bit |

**Sources:** [tests/utils.py:81-86]()

### Path Configuration

| Constant | Default Value | Purpose |
|----------|---------------|---------|
| `TMPDIR` | `pathlib.Path(tempfile.gettempdir())` | Directory for temporary test files |
| `GEF_PATH` | `pathlib.Path(os.getenv("GEF_PATH", "gef.py"))` | Path to gef.py module |
| `BIN_SH` | `pathlib.Path("/bin/sh")` | Path to shell binary |
| `DEFAULT_TARGET` | `TMPDIR / "default.out"` | Default compiled test binary |
| `COVERAGE_DIR` | `os.getenv("COVERAGE_DIR", "")` | Coverage report output directory |
| `GEF_DEFAULT_TEMPDIR` | `"/tmp/gef"` | GEF's default temporary directory |

**Sources:** [tests/utils.py:29-40]()

### GEF UI Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `GEF_DEFAULT_PROMPT` | `"gef➤  "` | Expected GEF command prompt |
| `GEF_RIGHT_ARROW` | `" → "` | Arrow character used in GEF output |
| `DEFAULT_CONTEXT` | `"-code -stack"` | Default context panes to disable |
| `STRIP_ANSI_DEFAULT` | `True` | Whether to strip ANSI codes by default |

**Sources:** [tests/utils.py:36-41]()

### Message Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `ERROR_INACTIVE_SESSION_MESSAGE` | `"[*] No debugging session active\n"` | Expected error when no session is active |
| `WARNING_DEPRECATION_MESSAGE` | `"is deprecated and will be removed in a feature release."` | Expected deprecation warning text |

**Sources:** [tests/utils.py:55-56]()

### Color Enum

The `Color` enum defines ANSI escape codes for terminal colorization:

```python
class Color(enum.Enum):
    NORMAL          = "\001\033[0m\002"
    GRAY            = "\001\033[1;38;5;240m\002"
    LIGHT_GRAY      = "\001\033[0;37m\002"
    RED             = "\001\033[31m\002"
    GREEN           = "\001\033[32m\002"
    YELLOW          = "\001\033[33m\002"
    BLUE            = "\001\033[34m\002"
    PINK            = "\001\033[35m\002"
    CYAN            = "\001\033[36m\002"
    BOLD            = "\001\033[1m\002"
    UNDERLINE       = "\001\033[4m\002"
    # ... and more
```

**Sources:** [tests/utils.py:60-78]()

---

## Additional Utilities

### download_file() Function

The `download_file()` function downloads content from a URL using `urlopen`.

| Function | Parameters | Return Type | Purpose |
|----------|-----------|-------------|---------|
| `download_file()` | `url: str` | `Optional[bytes]` | Download file content from URL |

Returns the file content as bytes if the HTTP status code is 200, otherwise returns `None`. Returns `None` on any exception.

**Sources:** [tests/utils.py:259-272]()

### Type Definitions

The module defines a type alias for command representations:

```python
CommandType = Union[str, Iterable[str]]
```

This allows functions to accept either a single command string or an iterable of command strings.

**Sources:** [tests/utils.py:52]()

---

# Page: Writing Tests

# Writing Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/api/misc.py](tests/api/misc.py)
- [tests/binaries/canary.c](tests/binaries/canary.c)
- [tests/binaries/default.c](tests/binaries/default.c)
- [tests/binaries/utils.h](tests/binaries/utils.h)
- [tests/commands/gef_remote.py](tests/commands/gef_remote.py)
- [tests/utils.py](tests/utils.py)

</details>



This page provides a practical guide for writing new tests in GEF's testing infrastructure. It covers test structure, command tests, API tests, test binary creation, and testing best practices.

For information about the underlying test architecture and `RemoteGefUnitTestGeneric` base class, see [Test Architecture](#7.1). For documentation of available test utilities and helper functions, see [Test Utilities](#7.2).

## Test File Organization

GEF tests are organized into a clear directory structure that separates different test categories:

```mermaid
graph TB
    tests["tests/"]
    
    commands["commands/<br/>Command test modules"]
    api["api/<br/>API function tests"]
    binaries["binaries/<br/>Test binary sources"]
    base["base.py<br/>RemoteGefUnitTestGeneric"]
    utils["utils.py<br/>Test utilities"]
    
    tests --> commands
    tests --> api
    tests --> binaries
    tests --> base
    tests --> utils
    
    gef_remote["gef_remote.py<br/>Remote debugging tests"]
    heap["heap.py<br/>Heap command tests"]
    context["context.py<br/>Context command tests"]
    
    commands --> gef_remote
    commands --> heap
    commands --> context
    
    misc["misc.py<br/>Miscellaneous function tests"]
    
    api --> misc
    
    default["default.c<br/>Basic test binary"]
    canary["canary.c<br/>Stack canary binary"]
    utils_h["utils.h<br/>DebugBreak macro"]
    
    binaries --> default
    binaries --> canary
    binaries --> utils_h
```

**Test Categories:**

| Directory | Purpose | Example Files |
|-----------|---------|---------------|
| `tests/commands/` | Tests for GEF commands | `gef_remote.py`, `heap.py`, `context.py` |
| `tests/api/` | Tests for internal GEF functions | `misc.py` |
| `tests/binaries/` | Source files for test binaries | `default.c`, `canary.c`, `utils.h` |
| `tests/` (root) | Test infrastructure | `base.py`, `utils.py` |

Sources: [tests/commands/gef_remote.py:1-10](), [tests/api/misc.py:1-14](), [tests/binaries/default.c:1-17]()

## Basic Test Structure

All GEF tests inherit from `RemoteGefUnitTestGeneric`, which establishes an rpyc connection to a GDB subprocess running GEF. The base class provides three primary interfaces:

```mermaid
graph LR
    Test["Test Class<br/>(inherits RemoteGefUnitTestGeneric)"]
    
    gdb["self._gdb<br/>GDB interface<br/>execute() commands"]
    gef["self._gef<br/>GEF object proxy<br/>Access GEF subsystems"]
    conn["self._conn.root<br/>rpyc root<br/>eval() Python code"]
    
    Test --> gdb
    Test --> gef
    Test --> conn
    
    execute["gdb.execute('command')"]
    session["gef.session.pid"]
    eval["root.eval('expression')"]
    
    gdb -.-> execute
    gef -.-> session
    conn -.-> eval
```

**Key Test Interfaces:**

| Interface | Purpose | Example Usage |
|-----------|---------|---------------|
| `self._gdb` | Execute GDB commands | `self._gdb.execute("break main")` |
| `self._gef` | Access GEF object attributes | `self._gef.session.pid` |
| `self._conn.root` | Evaluate Python expressions remotely | `self._conn.root.eval("gef.arch.ptrsize")` |
| `self._target` | Path to test binary | Set in `setUp()` method |

Sources: [tests/base.py]() (referenced), [tests/commands/gef_remote.py:22-29]()

## Writing Command Tests

Command tests verify that GEF commands execute correctly and produce expected output. Here's a complete example structure:

```mermaid
graph TB
    class["GefRemoteCommand<br/>(RemoteGefUnitTestGeneric)"]
    
    setup["setUp()<br/>Prepare test environment"]
    test1["test_cmd_gef_remote_gdbserver()<br/>Test gdbserver mode"]
    test2["test_cmd_gef_remote_qemu_user()<br/>Test QEMU mode"]
    test3["test_cmd_target_remote()<br/>Test native target remote"]
    
    class --> setup
    class --> test1
    class --> test2
    class --> test3
    
    target["self._target = debug_target('default')"]
    super["super().setUp()"]
    
    setup --> target
    setup --> super
    
    session["gdbserver_session(port)"]
    execute["gdb.execute('gef-remote ...')"]
    eval["root.eval('str(gef.session.remote)')"]
    assert["assert res.startswith(...)"]
    
    test1 --> session
    test1 --> execute
    test1 --> eval
    test1 --> assert
```

### Example: Testing the `gef-remote` Command

[tests/commands/gef_remote.py:19-41]() demonstrates a complete command test:

**Step 1: Define Test Class**
```python
class GefRemoteCommand(RemoteGefUnitTestGeneric):
    """Test class for gef-remote command"""
```

**Step 2: Set Up Test Environment**
The `setUp()` method prepares the test binary:
```python
def setUp(self) -> None:
    self._target = debug_target("default")
    return super().setUp()
```
- `debug_target("default")` compiles and returns the path to `tests/binaries/default.out`
- Calls parent `setUp()` to establish rpyc connection

**Step 3: Write Test Method**
[tests/commands/gef_remote.py:26-40]() shows the test implementation:

```python
def test_cmd_gef_remote_gdbserver(self):
    gdb = self._gdb
    gef = self._gef
    root = self._conn.root
    
    # Start gdbserver in background
    with gdbserver_session(port=port):
        # Execute GEF command
        gdb.execute(f"gef-remote {GDBSERVER_DEFAULT_HOST} {port}")
        
        # Verify state via rpyc
        res: str = root.eval("str(gef.session.remote)")
        assert res.startswith(f"RemoteSession(target='{GDBSERVER_DEFAULT_HOST}:{port}'")
```

**Key Patterns:**
- Use context managers (`gdbserver_session`, `qemuuser_session`) for process lifecycle
- Execute commands via `self._gdb.execute()`
- Verify results via `self._conn.root.eval()` for internal state
- Use assertions for validation

Sources: [tests/commands/gef_remote.py:19-76]()

### Architecture-Specific Tests

Use `@pytest.mark.skipif` to conditionally skip tests:

[tests/commands/gef_remote.py:42-59]() shows:
```python
@pytest.mark.slow
@pytest.mark.skipif(ARCH not in ("x86_64",), reason=f"Skipped for {ARCH}")
def test_cmd_gef_remote_qemu_user(self):
    # Test implementation
```

**Common Pytest Markers:**

| Marker | Purpose | Usage |
|--------|---------|-------|
| `@pytest.mark.slow` | Mark slow-running tests | Optional execution with `-m slow` |
| `@pytest.mark.skipif` | Conditional test skipping | Skip on specific architectures |
| `@pytest.mark.parametrize` | Parameterized tests | Multiple test cases with different inputs |

Sources: [tests/commands/gef_remote.py:42-43](), [tests/utils.py:30-34]()

## Writing API Tests

API tests verify internal GEF functions work correctly. These tests focus on Python-level functionality rather than command execution:

```mermaid
graph TB
    class["MiscFunctionTest<br/>(RemoteGefUnitTestGeneric)"]
    
    setup["setUp()"]
    test_which["test_func_which()<br/>Test which() function"]
    test_conv["test_func_gef_convenience()<br/>Test GDB convenience"]
    test_parse["test_func_parse_address()<br/>Test address parsing"]
    test_exc["test_func_show_last_exception()<br/>Test exception handling"]
    test_lookup["test_func_process_lookup_path()<br/>Test process path lookup"]
    
    class --> setup
    class --> test_which
    class --> test_conv
    class --> test_parse
    class --> test_exc
    class --> test_lookup
    
    eval1["root.eval('which(\"gdb\")')"]
    eval2["root.eval('parse_address(\"main+0x4\")')"]
    eval3["root.eval('process_lookup_path(\"libc\")')"]
    
    test_which -.-> eval1
    test_parse -.-> eval2
    test_lookup -.-> eval3
```

### Example: Testing Internal Functions

[tests/api/misc.py:16-31]() demonstrates API function testing:

**Testing Successful Execution:**
```python
def test_func_which(self):
    root = self._conn.root
    
    # Test successful case
    res = root.eval("which('gdb')")
    assert isinstance(res, pathlib.Path)
    assert res.name == "gdb"
    
    # Test error case
    with pytest.raises(FileNotFoundError):
        root.eval("which('__IDontExist__')")
```

**Testing with Active Debugging Session:**
[tests/api/misc.py:44-60]() shows testing functions that require a running process:
```python
def test_func_show_last_exception(self):
    gdb = self._gdb
    gdb.execute("start")  # Start the process
    
    # Enable debug mode
    gdb.execute("gef config gef.debug True")
    gdb.execute("gef config gef.propagate_debug_exception False")
    
    # Trigger exception
    output: str = gdb.execute("hexdump byte *0", to_string=True)
    
    # Verify debug info collected
    for title in ("Exception raised", "Version", "Last 10 GDB commands"):
        assert title in output
```

**Testing Exception Propagation:**
[tests/api/misc.py:65-67]() shows:
```python
gdb.execute("gef config gef.propagate_debug_exception True")
with pytest.raises(Exception):
    gdb.execute("hexdump byte *0")
```

Sources: [tests/api/misc.py:16-80]()

### Using `root.eval()` Effectively

The `root.eval()` method executes Python code in the remote GDB process and returns the result:

**Evaluation Patterns:**

| Pattern | Purpose | Example |
|---------|---------|---------|
| Simple expressions | Get values | `root.eval("gef.arch.ptrsize")` |
| Function calls | Test functions | `root.eval("which('gdb')")` |
| Type conversion | Stringify objects | `root.eval("str(gef.session.remote)")` |
| Attribute access | Access nested attributes | `root.eval("gef.heap.main_arena")` |

**Important:** `root.eval()` returns serialized values. Complex objects may need string conversion.

Sources: [tests/api/misc.py:24-27](), [tests/commands/gef_remote.py:38-39]()

## Creating Test Binaries

Test binaries are C programs compiled for the target architecture. The build system automatically handles cross-compilation:

```mermaid
graph TB
    source["Source Files<br/>tests/binaries/*.c"]
    utils_h["utils.h<br/>Architecture macros"]
    makefile["Makefile<br/>Compilation rules"]
    
    source --> makefile
    utils_h --> source
    
    compile["make -C tests/binaries"]
    output["TMPDIR/binary.out"]
    
    makefile --> compile
    compile --> output
    
    debug_target["debug_target('name')<br/>Helper function"]
    lazy["Lazy compilation<br/>Only if missing"]
    
    output --> debug_target
    debug_target --> lazy
```

### Basic Test Binary Structure

[tests/binaries/default.c:1-16]() shows a minimal test binary:
```c
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char** argv, char** envp)
{
    printf("Hello World!\n");
    return EXIT_SUCCESS;
}
```

### Cross-Architecture Support

[tests/binaries/utils.h:1-48]() provides the `DebugBreak()` macro for architecture-specific breakpoints:

**Supported Architectures:**

| Architecture | Implementation |
|--------------|----------------|
| x86_64, i686 | `__asm__("int $3")` |
| ARM, AARCH64 | `raise(SIGINT)` |
| MIPS, MIPS64 | `raise(SIGINT)` |
| PowerPC, PowerPC64 | `raise(SIGINT)` |
| RISC-V | `raise(SIGINT)` |

Usage in test binaries:
```c
#include "utils.h"

int main() {
    DebugBreak();  // Breaks into debugger cross-platform
    return 0;
}
```

### More Complex Test Binaries

[tests/binaries/canary.c:1-29]() demonstrates a binary with stack canaries:
```c
void greetz(char* buf)
{
    char name[8] = {0,};
    strcpy(name, buf);  // Vulnerable to overflow
    printf("Hello %s\n", name);
}

int main(int argc, char** argv, char** envp)
{
    if(argc < 2)
        return EXIT_FAILURE;
    
    greetz(argv[1]);
    return EXIT_SUCCESS;
}
```

This binary is used to test the `canary` command's ability to detect stack protection.

Sources: [tests/binaries/default.c:1-16](), [tests/binaries/canary.c:1-29](), [tests/binaries/utils.h:1-48]()

### Using Test Binaries in Tests

[tests/utils.py:89-95]() defines `debug_target()`:
```python
def debug_target(name: str, extension: str = ".out") -> pathlib.Path:
    target = TMPDIR / f"{name}{extension}"
    if not target.exists():
        subprocess.run(["make", "-C", "tests/binaries", target.name])
        if not target.exists():
            raise FileNotFoundError(f"Could not find file '{target}'")
    return target
```

**Key Features:**
- Lazy compilation: Only compiles if binary doesn't exist
- Automatic Makefile invocation
- Returns `pathlib.Path` object
- Raises `FileNotFoundError` if compilation fails

**Usage in Tests:**
```python
def setUp(self) -> None:
    self._target = debug_target("default")  # Gets tests/binaries/default.out
    return super().setUp()
```

Sources: [tests/utils.py:89-95](), [tests/commands/gef_remote.py:22-24]()

## Running Tests Locally

### Basic Test Execution

Run all tests:
```bash
pytest tests/
```

Run specific test file:
```bash
pytest tests/commands/gef_remote.py
```

Run specific test method:
```bash
pytest tests/commands/gef_remote.py::GefRemoteCommand::test_cmd_gef_remote_gdbserver
```

### Using Test Markers

Run only fast tests (skip slow tests):
```bash
pytest tests/ -m "not slow"
```

Run only slow tests:
```bash
pytest tests/ -m slow
```

### Verbose Output

Show detailed output:
```bash
pytest tests/ -v
```

Show captured output even on success:
```bash
pytest tests/ -s
```

### Coverage Reporting

Run tests with coverage:
```bash
pytest tests/ --cov=gef --cov-report=html
```

Sources: [tests/requirements.txt]() (referenced), CI workflow files (referenced)

## Common Testing Patterns

### Pattern 1: Testing Command Output

```mermaid
graph LR
    execute["gdb.execute(cmd,<br/>to_string=True)"]
    capture["output: str"]
    search["Search for patterns"]
    assert["assert pattern in output"]
    
    execute --> capture
    capture --> search
    search --> assert
```

Example:
```python
def test_cmd_output(self):
    output = self._gdb.execute("vmmap", to_string=True)
    assert "[stack]" in output
```

### Pattern 2: Testing State Changes

```mermaid
graph LR
    before["root.eval()<br/>Get initial state"]
    execute["gdb.execute()<br/>Run command"]
    after["root.eval()<br/>Get final state"]
    compare["assert before != after"]
    
    before --> execute
    execute --> after
    after --> compare
```

Example:
```python
def test_state_change(self):
    before = self._conn.root.eval("gef.session.pid")
    self._gdb.execute("start")
    after = self._conn.root.eval("gef.session.pid")
    assert after is not None
```

### Pattern 3: Context Manager for Process Lifecycle

[tests/utils.py:129-140]() defines `gdbserver_session`:
```python
@contextlib.contextmanager
def gdbserver_session(port=GDBSERVER_DEFAULT_PORT, 
                      host=GDBSERVER_DEFAULT_HOST,
                      exe=debug_target("default")):
    sess = start_gdbserver(exe, host, port)
    try:
        time.sleep(1)  # Allow gdbserver to start
        yield sess
    finally:
        stop_gdbserver(sess)
```

**Usage:**
```python
with gdbserver_session(port=port):
    self._gdb.execute(f"gef-remote localhost {port}")
    # Test code here
# gdbserver automatically cleaned up
```

### Pattern 4: Testing Error Conditions

```python
def test_error_handling(self):
    with pytest.raises(Exception):
        self._conn.root.eval("invalid_function()")
    
    # Or test error messages
    output = self._gdb.execute("invalid-command", to_string=True)
    assert "Error" in output or "Invalid" in output
```

Sources: [tests/commands/gef_remote.py:26-76](), [tests/api/misc.py:23-80](), [tests/utils.py:129-168]()

## Best Practices

### Test Naming Conventions

| Convention | Pattern | Example |
|------------|---------|---------|
| Command tests | `test_cmd_<command_name>` | `test_cmd_gef_remote()` |
| API function tests | `test_func_<function_name>` | `test_func_which()` |
| Feature tests | `test_<feature>` | `test_architecture_detection()` |

### Test Organization Checklist

1. **Inherit from `RemoteGefUnitTestGeneric`**
2. **Define `setUp()` method**
   - Call `debug_target()` for test binary
   - Call `super().setUp()` to initialize rpyc
3. **Name test methods starting with `test_`**
4. **Use descriptive docstrings**
5. **Clean up resources in context managers**
6. **Add pytest markers for architecture/speed constraints**

### Assertions and Validation

**Prefer specific assertions:**
```python
# Good
assert res.name == "gdb"
assert isinstance(res, pathlib.Path)

# Avoid
assert res  # Too vague
```

**Use appropriate comparison methods:**
```python
# String matching
assert "pattern" in output
assert output.startswith("prefix")
assert output.endswith("suffix")

# Numeric comparison
assert value > 0
assert addr in range(start, end)

# Type checking
assert isinstance(obj, ExpectedType)
```

### Error Handling

**Test both success and failure cases:**
```python
def test_func_with_errors(self):
    # Success case
    result = self._conn.root.eval("valid_call()")
    assert result is not None
    
    # Failure case
    with pytest.raises(ExpectedError):
        self._conn.root.eval("invalid_call()")
```

Sources: [tests/commands/gef_remote.py:1-76](), [tests/api/misc.py:1-80]()

## Test Data Management

### Using Temporary Files

[tests/utils.py:29]() defines `TMPDIR`:
```python
TMPDIR = pathlib.Path(tempfile.gettempdir())
```

All compiled test binaries are placed in `TMPDIR` to avoid cluttering the repository.

### Architecture Detection

[tests/utils.py:30-34]() provides architecture constants:
```python
ARCH = (os.getenv("GEF_CI_ARCH") or platform.machine()).lower()
CI_VALID_ARCHITECTURES_32B = ("i686", "armv7l")
CI_VALID_ARCHITECTURES_64B = ("x86_64", "aarch64", "mips64el", "ppc64le", "riscv64")
```

**Usage:**
```python
@pytest.mark.skipif(ARCH not in ("x86_64",), reason=f"x86_64 only")
def test_x86_specific(self):
    # Test implementation
```

### Constants for Testing

[tests/utils.py:36-50]() defines useful constants:

| Constant | Purpose | Value |
|----------|---------|-------|
| `DEFAULT_CONTEXT` | Default context flags | `"-code -stack"` |
| `GEF_DEFAULT_PROMPT` | Expected GDB prompt | `"gef➤  "` |
| `GDBSERVER_DEFAULT_HOST` | Default host | `"localhost"` |
| `GDBSERVER_DEFAULT_PORT` | Default port | `1234` |
| `GEF_RIGHT_ARROW` | Arrow symbol in output | `" → "` |

Sources: [tests/utils.py:29-58]()

## Debugging Test Failures

### Enable Verbose Output

Run tests with increased verbosity:
```bash
pytest tests/ -vv -s
```

### Inspect Remote GDB State

Use `root.eval()` to inspect state during test development:
```python
def test_debug(self):
    self._gdb.execute("start")
    
    # Check architecture
    arch = self._conn.root.eval("gef.arch.__class__.__name__")
    print(f"Architecture: {arch}")
    
    # Check registers
    pc = self._conn.root.eval("gef.arch.pc")
    print(f"PC: {hex(pc)}")
```

### Examine Test Binary

Before running tests, verify test binary compiles:
```bash
make -C tests/binaries default.out
file /tmp/default.out
```

### Check CI Environment

Tests may behave differently in CI:
```python
IN_GITHUB_ACTIONS = os.getenv("GITHUB_ACTIONS") == "true"
```

Sources: [tests/utils.py:58]()

---

**Related Documentation:**
- For test infrastructure details: [Test Architecture](#7.1)
- For available test utilities: [Test Utilities](#7.2)
- For performance testing: [Performance Benchmarks](#7.4)
- For CI/CD integration: [CI/CD Pipeline](#8.3)

---

# Page: Performance Benchmarks

# Performance Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/perf/benchmark.py](tests/perf/benchmark.py)

</details>



## Purpose and Scope

This document explains GEF's performance benchmarking infrastructure built on `pytest-benchmark`. Performance benchmarks measure the execution time of GEF commands and core API operations to detect performance regressions and identify optimization opportunities.

For information about the general testing architecture, see [Test Architecture](#7.1). For writing functional tests, see [Writing Tests](#7.3).

## Overview

GEF uses the `pytest-benchmark` plugin to measure and compare performance across different code changes. The benchmarking system integrates with the remote testing infrastructure ([Test Architecture](#7.1)) to measure real-world command execution times within a running GDB instance.

**Key characteristics:**
- Built on `pytest-benchmark` plugin
- Inherits from `RemoteGefUnitTestGeneric` to access live GDB instance
- Supports warmup iterations to stabilize measurements
- Generates statistical reports with min/max/mean/median execution times
- Can compare benchmark results across Git commits

Sources: [tests/perf/benchmark.py:1-56]()

## Benchmark Architecture

```mermaid
graph TB
    subgraph "Pytest Execution"
        PYTEST["pytest runner"]
        BENCHMARK_PLUGIN["pytest-benchmark plugin"]
        PYTEST --> BENCHMARK_PLUGIN
    end
    
    subgraph "Benchmark Test Class"
        BENCHMARK_CLASS["BenchmarkBasicApi"]
        FIXTURE["benchmark fixture<br/>(autouse=True)"]
        
        BENCHMARK_CLASS --> FIXTURE
    end
    
    subgraph "Remote Testing Infrastructure"
        REMOTE_BASE["RemoteGefUnitTestGeneric<br/>(base class)"]
        RPYC["rpyc connection"]
        GDB_SUBPROCESS["GDB subprocess"]
        
        REMOTE_BASE --> RPYC
        RPYC --> GDB_SUBPROCESS
    end
    
    subgraph "Benchmark Tests"
        CTX_FULL["test_cmd_context"]
        CTX_REGS["test_cmd_context_regs"]
        CTX_STACK["test_cmd_context_stack"]
        CTX_CODE["test_cmd_context_code"]
        MEM_MAPS["test_gef_memory_maps"]
        ELF_PARSE["test_elf_parsing"]
    end
    
    BENCHMARK_CLASS -.->|"inherits from"| REMOTE_BASE
    BENCHMARK_PLUGIN -.->|"provides"| FIXTURE
    
    BENCHMARK_CLASS --> CTX_FULL
    BENCHMARK_CLASS --> CTX_REGS
    BENCHMARK_CLASS --> CTX_STACK
    BENCHMARK_CLASS --> CTX_CODE
    BENCHMARK_CLASS --> MEM_MAPS
    BENCHMARK_CLASS --> ELF_PARSE
    
    CTX_FULL -.->|"uses self._gdb"| GDB_SUBPROCESS
    MEM_MAPS -.->|"uses self._gef"| GDB_SUBPROCESS
    ELF_PARSE -.->|"uses self._conn.root"| GDB_SUBPROCESS
    
    CTX_FULL -.->|"calls"| FIXTURE
    MEM_MAPS -.->|"calls"| FIXTURE
```

**Architecture summary:**

The `BenchmarkBasicApi` class at [tests/perf/benchmark.py:10]() combines two systems:
1. **Remote testing**: Inherits from `RemoteGefUnitTestGeneric` to access `self._gdb`, `self._gef`, and `self._conn` proxies
2. **Benchmarking**: Receives the `benchmark` fixture from `pytest-benchmark` and stores it as `self.__benchmark`

Each benchmark test executes code in the remote GDB process and measures its execution time using the `benchmark` fixture.

Sources: [tests/perf/benchmark.py:10-56]()

## BenchmarkBasicApi Class

The `BenchmarkBasicApi` class provides the foundation for all performance benchmarks:

```mermaid
classDiagram
    class RemoteGefUnitTestGeneric {
        +_gdb: GDB proxy
        +_gef: Gef proxy  
        +_conn: rpyc connection
    }
    
    class BenchmarkBasicApi {
        -__benchmark: benchmark fixture
        +benchmark(benchmark)
        +test_cmd_context()
        +test_cmd_context_regs()
        +test_cmd_context_stack()
        +test_cmd_context_code()
        +test_gef_memory_maps()
        +test_elf_parsing()
    }
    
    RemoteGefUnitTestGeneric <|-- BenchmarkBasicApi
```

### Benchmark Fixture

The `benchmark` fixture is captured via `@pytest.fixture(autouse=True)` at [tests/perf/benchmark.py:11-13]():

```python
@pytest.fixture(autouse=True)
def benchmark(self, benchmark):
    self.__benchmark = benchmark
```

This stores the pytest-benchmark fixture as `self.__benchmark`, making it available to all test methods. The `autouse=True` parameter ensures this fixture runs automatically for every test method.

### Benchmark Decorator Options

Tests use `@pytest.mark.benchmark` to enable benchmarking with optional parameters:

| Parameter | Purpose | Example Usage |
|-----------|---------|---------------|
| `warmup=True` | Execute warmup iterations before measurement | `@pytest.mark.benchmark(warmup=True)` |
| No parameters | Standard benchmarking without warmup | `@pytest.mark.benchmark` |

Warmup iterations are crucial for commands that perform lazy initialization or caching, ensuring measurements reflect steady-state performance.

Sources: [tests/perf/benchmark.py:11-25]()

## Existing Benchmark Tests

### Context Command Benchmarks

The context display system ([Context Display System](#4.1)) has four benchmark tests measuring different panes:

```mermaid
graph LR
    subgraph "Context Benchmarks"
        FULL["test_cmd_context<br/>Full context display"]
        REGS["test_cmd_context_regs<br/>Registers pane only"]
        STACK["test_cmd_context_stack<br/>Stack pane only"]
        CODE["test_cmd_context_code<br/>Code pane only"]
    end
    
    subgraph "Measured Operations"
        EXEC["gdb.execute()"]
    end
    
    FULL --> EXEC
    REGS --> EXEC
    STACK --> EXEC
    CODE --> EXEC
```

**test_cmd_context** [tests/perf/benchmark.py:16-19]() - Measures the full context command:
```python
def test_cmd_context(self):
    gdb = self._gdb
    gdb.execute("start")
    self.__benchmark(gdb.execute, "context")
```

**test_cmd_context_regs** [tests/perf/benchmark.py:21-25]() - Measures only the registers pane:
```python
def test_cmd_context_regs(self):
    gdb = self._gdb
    gdb.execute("start")
    self.__benchmark(gdb.execute, "context regs")
```

Similar patterns for `test_cmd_context_stack` [tests/perf/benchmark.py:27-31]() and `test_cmd_context_code` [tests/perf/benchmark.py:33-37]().

All four use `warmup=True` because the context command performs initial setup on first execution.

### Memory Map Benchmark

**test_gef_memory_maps** [tests/perf/benchmark.py:40-48]() - Measures `gef.memory.maps` property access:

```python
def test_gef_memory_maps(self):
    gdb = self._gdb
    gdb.execute("start")
    gef = self._gef

    def vmmap():
        return gef.memory.maps

    self.__benchmark(vmmap)
```

This benchmarks the memory map parsing operation by wrapping the property access in a function. The benchmark measures how quickly GEF can parse `/proc/pid/maps` (or equivalent) and construct the memory map data structure.

### ELF Parsing Benchmark

**test_elf_parsing** [tests/perf/benchmark.py:51-55]() - Measures ELF file parsing performance:

```python
def test_elf_parsing(self):
    root = self._conn.root
    ElfCls = root.eval("Elf")
    assert ElfCls
    self.__benchmark(ElfCls, "/bin/ls")
```

This obtains the `Elf` class from the remote GDB process via `root.eval()` and benchmarks instantiation with `/bin/ls` as the test binary. This measures the [Binary File Format Parsing](#3.4) system's performance.

Sources: [tests/perf/benchmark.py:16-55]()

## Writing New Benchmarks

### Basic Pattern

To add a new benchmark test:

1. Add a method to `BenchmarkBasicApi` class
2. Decorate with `@pytest.mark.benchmark` (optionally with `warmup=True`)
3. Set up test state (e.g., `gdb.execute("start")`)
4. Call `self.__benchmark(callable, *args, **kwargs)`

### Benchmarking Command Execution

For GDB command execution:

```python
@pytest.mark.benchmark(warmup=True)
def test_cmd_my_command(self):
    gdb = self._gdb
    gdb.execute("start")
    self.__benchmark(gdb.execute, "my-command arg1 arg2")
```

### Benchmarking API Functions

For direct API calls, wrap in a function:

```python
@pytest.mark.benchmark
def test_my_api_function(self):
    gef = self._gef
    gdb = self._gdb
    gdb.execute("start")
    
    def operation():
        return gef.my_module.my_function()
    
    self.__benchmark(operation)
```

### Benchmarking Class Instantiation

For constructor benchmarks:

```python
@pytest.mark.benchmark
def test_my_class_creation(self):
    root = self._conn.root
    MyClass = root.eval("MyClass")
    self.__benchmark(MyClass, arg1, arg2)
```

Sources: [tests/perf/benchmark.py:16-55]()

## Running Benchmarks

### Command Line Execution

Run all benchmarks:
```bash
pytest tests/perf/benchmark.py
```

Run specific benchmark:
```bash
pytest tests/perf/benchmark.py::BenchmarkBasicApi::test_cmd_context
```

Run with verbose output:
```bash
pytest tests/perf/benchmark.py -v
```

### Benchmark-Specific Options

| Option | Purpose |
|--------|---------|
| `--benchmark-only` | Run only benchmark tests, skip regular tests |
| `--benchmark-disable` | Disable benchmarking, run as normal tests |
| `--benchmark-autosave` | Automatically save benchmark results |
| `--benchmark-compare` | Compare with previous benchmark runs |
| `--benchmark-histogram=FILENAME` | Generate histogram visualization |

### Example with Options

```bash
pytest tests/perf/benchmark.py \
    --benchmark-only \
    --benchmark-autosave \
    --benchmark-compare
```

## Interpreting Results

### Standard Output Format

Benchmark results display in tabular format:

```
-------------------------- benchmark: 6 tests ---------------------------
Name (time in ms)                Min      Max     Mean   StdDev   Median
------------------------------------------------------------------------
test_cmd_context_regs          5.123    6.789    5.456    0.234    5.411
test_cmd_context_stack         4.567    5.912    4.789    0.198    4.756
test_cmd_context_code          8.234    9.876    8.567    0.345    8.512
test_cmd_context              15.678   18.234   16.234    0.567   16.123
test_gef_memory_maps           2.345    3.456    2.567    0.112    2.534
test_elf_parsing              12.345   14.567   12.789    0.456   12.678
------------------------------------------------------------------------
```

### Key Metrics

| Metric | Description |
|--------|-------------|
| **Min** | Fastest execution time (best case) |
| **Max** | Slowest execution time (worst case) |
| **Mean** | Average execution time |
| **StdDev** | Standard deviation (consistency indicator) |
| **Median** | Middle value (robust to outliers) |
| **Rounds** | Number of iterations performed |

### Performance Analysis

**Low StdDev** (< 5% of mean): Consistent performance, reliable measurements

**High StdDev** (> 20% of mean): Inconsistent performance, may indicate:
- Non-deterministic operations
- External system interference  
- Need for more warmup iterations
- Caching effects

**Comparing benchmarks:**
- Use `--benchmark-compare` to compare against saved baseline
- Look for regressions > 10% in mean execution time
- Consider median for operations with occasional outliers

Sources: [tests/perf/benchmark.py:1-56]()

## Integration with CI/CD

The benchmark tests run as part of the test suite but are not currently integrated into the CI/CD pipeline ([CI/CD Pipeline](#8.3)) for automated performance regression detection. They serve as a developer tool for local performance analysis.

To run benchmarks during development:

1. Make code changes
2. Run `pytest tests/perf/benchmark.py --benchmark-autosave` to save baseline
3. Make additional changes
4. Run `pytest tests/perf/benchmark.py --benchmark-compare` to detect regressions

## Best Practices

### When to Add Benchmarks

Add benchmarks for:
- Commands with known performance issues
- Core API operations used frequently
- Operations involving I/O (file parsing, memory reading)
- Complex algorithms or parsing logic

### Warmup Considerations

Use `warmup=True` when:
- First execution triggers lazy initialization
- Command builds caches
- JIT compilation might occur
- File system caches affect first run

Omit warmup when:
- Testing cold-start performance specifically
- Operation has no initialization overhead

### Measurement Stability

Ensure stable measurements:
- Use `gdb.execute("start")` to reach consistent program state
- Avoid benchmarking operations dependent on random data
- Minimize external system load during benchmark runs
- Use sufficient iterations (pytest-benchmark auto-calibrates)

Sources: [tests/perf/benchmark.py:1-56]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/generate-docs.yml](.github/workflows/generate-docs.yml)
- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [.pylintrc](.pylintrc)
- [.python-version](.python-version)
- [docs/testing.md](docs/testing.md)

</details>



This document provides an overview of the complete development and contribution workflow for GEF. It describes the multi-stage quality assurance process from initial development through to merge, including automated validation, testing, and documentation generation.

Related pages:
- [Development Environment Setup](8.1) - Setting up pre-commit hooks and dependencies
- [Code Quality Tools](8.2) - Linting and formatting tools
- [CI/CD Pipeline](8.3) - Automated workflows
- [Contribution Process](8.4) - Pull request and review process

## Workflow Overview

GEF's development workflow implements a multi-stage quality gate system that validates code at three levels: local pre-commit validation, automated CI checks on pull requests, and automated documentation generation on merge.

### Development Workflow Diagram

```mermaid
flowchart TD
    DEV["Developer"]
    FORK["Fork Repository"]
    SETUP["Setup Environment<br/>pre-commit install"]
    CODE["Write Code"]
    PRECOMMIT["Pre-commit Hooks<br/>ruff, pylint, editorconfig"]
    LOCALTEST["Local Testing<br/>pytest"]
    PR["Submit Pull Request"]
    
    VALIDATE["validate.yml<br/>Pre-commit checks<br/>Link validation"]
    COVERAGE["coverage.yml<br/>pytest with coverage<br/>Post PR comment"]
    
    REVIEW["Code Review"]
    MERGE["Merge to main"]
    
    GENDOCS["generate-docs.yml<br/>generate-api-docs.sh<br/>generate-settings-docs.sh<br/>generate-coverage-docs.sh<br/>mkdocs gh-deploy"]
    
    GHPAGES["GitHub Pages<br/>hugsy.github.io/gef"]
    
    DEV --> FORK
    FORK --> SETUP
    SETUP --> CODE
    CODE --> PRECOMMIT
    PRECOMMIT -->|Pass| LOCALTEST
    PRECOMMIT -->|Fail| CODE
    LOCALTEST -->|Pass| PR
    LOCALTEST -->|Fail| CODE
    
    PR --> VALIDATE
    PR --> COVERAGE
    VALIDATE -->|Pass| REVIEW
    VALIDATE -->|Fail| CODE
    COVERAGE --> REVIEW
    
    REVIEW -->|Changes Requested| CODE
    REVIEW -->|Approved| MERGE
    
    MERGE --> GENDOCS
    GENDOCS --> GHPAGES
```

The workflow uses three GitHub Actions workflows located in `.github/workflows/`:
- `validate.yml` - Runs pre-commit hooks and link validation
- `coverage.yml` - Executes test suite with coverage reporting
- `generate-docs.yml` - Generates and deploys documentation

Sources: [.github/workflows/validate.yml:1-33](), [.github/workflows/coverage.yml:1-65](), [.github/workflows/generate-docs.yml:1-36]()

## Local Development Cycle

Before submitting a pull request, developers work through a local development cycle with immediate feedback from pre-commit hooks and local testing.

### Local Validation Steps

| Stage | Tool/Command | Purpose | Configuration File |
|-------|--------------|---------|-------------------|
| Pre-commit | `pre-commit run --all-files` | Code formatting and linting | `.pre-commit-config.yaml` |
| Linting | `pylint --rcfile .pylintrc gef.py` | Python code quality | `.pylintrc` |
| Formatting | `ruff` (via pre-commit) | Code style enforcement | `.editorconfig` |
| Testing | `pytest -v -k "not benchmark" tests` | Unit and integration tests | `tests/requirements.txt` |
| Benchmarking | `pytest -k benchmark` | Performance regression detection | `tests/perf/benchmark.py` |

The pre-commit framework (configured via `.pre-commit-config.yaml`) runs automatically before each commit when installed via `pre-commit install`. It executes:
- `ruff` for linting
- `pylint` for additional code quality checks
- `.editorconfig` validation for consistent formatting

Sources: [docs/testing.md:134-189](), [.pylintrc:1-55](), [.editorconfig:1-25]()

### Python Version Compatibility

GEF requires Python 3.10+ and must be tested with the same Python version that GDB was compiled against. The project specifies Python 3.10.14 in `.python-version`. To determine GDB's Python version:

```bash
gdb -q -nx -ex "pi print('.'.join(map(str, sys.version_info[:2])))" -ex quit
```

This version detection command is also used in the CI pipeline at [.github/workflows/coverage.yml:34]().

Sources: [.python-version:1](), [docs/testing.md:27-32](), [.github/workflows/coverage.yml:34]()

## CI/CD Pipeline Execution

Pull requests trigger two automated workflows that validate changes before they can be merged. A third workflow executes after merge to regenerate documentation.

### CI Workflow Architecture

```mermaid
graph TB
    PR["Pull Request Event<br/>on: pull_request"]
    
    subgraph "Parallel CI Jobs"
        VALIDATE["validate.yml<br/>Job: pre_commit"]
        COVERAGE["coverage.yml<br/>Job: coverage"]
    end
    
    subgraph "validate.yml Execution"
        V_CHECKOUT["actions/checkout@v3"]
        V_PYTHON["Setup Python 3.8"]
        V_PRECOMMIT["pre-commit/action@v3.0.1"]
        V_LINKCHECK["lycheeverse/lychee-action@v2.0.2"]
    end
    
    subgraph "coverage.yml Execution"
        C_CHECKOUT["actions/checkout@v4"]
        C_SETUP["Install gdb-multiarch<br/>python3-dev, gdbserver<br/>qemu-user"]
        C_PYTEST["Run pytest with coverage<br/>bash scripts/generate-coverage-docs.sh"]
        C_COMPARE["Compare coverage scores<br/>current vs new"]
        C_COMMENT["Post PR comment<br/>actions/github-script@v7"]
    end
    
    PR --> VALIDATE
    PR --> COVERAGE
    
    VALIDATE --> V_CHECKOUT
    V_CHECKOUT --> V_PYTHON
    V_PYTHON --> V_PRECOMMIT
    V_PRECOMMIT --> V_LINKCHECK
    
    COVERAGE --> C_CHECKOUT
    C_CHECKOUT --> C_SETUP
    C_SETUP --> C_PYTEST
    C_PYTEST --> C_COMPARE
    C_COMPARE --> C_COMMENT
```

### Coverage Reporting

The `coverage.yml` workflow generates a detailed coverage report and posts the results as a comment on the pull request. The workflow:

1. Fetches the current coverage score from the deployed documentation at `https://hugsy.github.io/gef/coverage/gef_py.html`
2. Runs `pytest` with coverage collection via `scripts/generate-coverage-docs.sh`
3. Compares the new score against the current score
4. Posts a formatted comment showing the coverage delta

The coverage threshold is configured in the workflow:
- `MIN_COVERAGE: 70` - Minimum acceptable coverage percentage
- `ALLOWED_MARGIN: 0.01` - Acceptable margin for coverage decrease

Sources: [.github/workflows/validate.yml:1-33](), [.github/workflows/coverage.yml:1-65](), [.github/workflows/coverage.yml:28-45]()

### Documentation Generation Workflow

On merge to `main`, the `generate-docs.yml` workflow regenerates all documentation and deploys it to GitHub Pages:

```mermaid
flowchart LR
    MERGE["Merge to main"]
    TRIGGER["generate-docs.yml<br/>on: push (main)"]
    
    PREREQ["Install Prerequisites<br/>gdb-multiarch<br/>python3<br/>docs/requirements.txt<br/>tests/requirements.txt"]
    
    GDBINIT["Setup ~/.gdbinit<br/>source gef.py"]
    
    API["bash scripts/generate-api-docs.sh<br/>Uses lazydocs"]
    SETTINGS["bash scripts/generate-settings-docs.sh<br/>Extracts GEF settings"]
    COVDOCS["bash scripts/generate-coverage-docs.sh<br/>Generates HTML coverage"]
    
    MKDOCS["mkdocs gh-deploy --force<br/>Build and deploy to gh-pages"]
    
    GHPAGES["GitHub Pages<br/>hugsy.github.io/gef"]
    
    MERGE --> TRIGGER
    TRIGGER --> PREREQ
    PREREQ --> GDBINIT
    GDBINIT --> API
    GDBINIT --> SETTINGS
    GDBINIT --> COVDOCS
    API --> MKDOCS
    SETTINGS --> MKDOCS
    COVDOCS --> MKDOCS
    MKDOCS --> GHPAGES
```

The workflow uses three shell scripts located in `scripts/`:
- `generate-api-docs.sh` - Generates API documentation from Python docstrings
- `generate-settings-docs.sh` - Extracts and documents GEF configuration settings
- `generate-coverage-docs.sh` - Runs pytest with coverage and generates HTML reports

Sources: [.github/workflows/generate-docs.yml:1-36](), [.github/workflows/generate-docs.yml:26-31]()

## Testing in the Development Workflow

Testing is integrated at both the local development stage and the CI pipeline. The test suite uses `pytest` as the test runner and `RemoteGefUnitTestGeneric` as the base class for all tests.

### Test Execution Commands

```bash
# Run all functional tests (excluding benchmarks)
python3 -m pytest -v -k "not benchmark" tests

# Run only benchmark tests
pytest -k benchmark

# Run with PDB debugger on failure
pytest --pdb tests/commands/mycommand.py
```

### Test Infrastructure Dependencies

The test suite requires specific system packages installed by the CI workflow:

| Package | Purpose | Used In |
|---------|---------|---------|
| `gdb-multiarch` | Multi-architecture GDB | All tests |
| `python3-dev` | Python development headers | Test compilation |
| `gdbserver` | Remote debugging target | `gdbserver_session` tests |
| `qemu-user` | User-mode QEMU emulation | `qemuuser_session` tests |
| Python packages | `rpyc`, `pytest`, `pytest-benchmark` | Test framework |

The CI workflow installs these dependencies at [.github/workflows/coverage.yml:22-26]() and [.github/workflows/generate-docs.yml:20-25]().

### Test Base Class

Tests inherit from `RemoteGefUnitTestGeneric` (defined in `tests/utils.py`), which provides:
- `self._gdb` - Remote access to GDB API via rpyc
- `self._gef` - Remote access to GEF singleton object
- `self._conn` - rpyc connection object
- Test target management via `debug_target()` function

Example test structure:

```python
from tests.utils import RemoteGefUnitTestGeneric

class MyCommandTest(RemoteGefUnitTestGeneric):
    def test_cmd_my_command(self):
        gdb = self._gdb
        gef = self._gef
        
        # Execute GDB command and verify output
        output = gdb.execute("my-command", to_string=True)
        assert "expected output" in output
```

For detailed information on writing tests, see page [7.3 Writing Tests](7.3).

Sources: [docs/testing.md:1-106](), [docs/testing.md:16-24](), [docs/testing.md:54-93]()

## Quality Gate Requirements

Pull requests must pass all quality gates before they can be merged. These gates ensure code quality, test coverage, and documentation completeness.

### Automated Quality Checks

| Check | Workflow | Status Required | Configuration |
|-------|----------|----------------|---------------|
| Pre-commit validation | `validate.yml` | ✓ Pass | `.pre-commit-config.yaml` |
| Code formatting | `validate.yml` | ✓ Pass | `.editorconfig`, `ruff` |
| Linting | `validate.yml` | ✓ Pass | `.pylintrc` |
| Documentation links | `validate.yml` | Advisory | `lychee-action` config |
| Test coverage | `coverage.yml` | Advisory | MIN_COVERAGE: 70 |
| Coverage delta | `coverage.yml` | Advisory | Posted as comment |

The `validate.yml` workflow runs on all pull requests and enforces code style. The `coverage.yml` workflow runs in parallel and posts coverage metrics but does not block merge.

### Pylint Configuration

The `.pylintrc` file configures Python code quality checks. Key settings:

| Setting | Value | Description |
|---------|-------|-------------|
| `py-version` | 3.10 | Minimum Python version |
| `max-line-length` | 200 | Maximum line length |
| `max-module-lines` | 15000 | Maximum module size |
| `enable` | `F, E, ...` | Enabled error categories |
| `disable` | `all` (with specific enables) | Conservative approach |

The configuration enables critical checks (F=fatal, E=error) and selects specific warnings while disabling the verbose default set. This is defined at [.pylintrc:412-431]().

### Editor Configuration

The `.editorconfig` file enforces consistent formatting across editors:

```ini
[*.py]
indent_style = space
indent_size = 4

[*]
end_of_line = lf
insert_final_newline = true
charset = utf-8
trim_trailing_whitespace = true
```

These settings are validated by pre-commit hooks before code is committed.

Sources: [.github/workflows/validate.yml:9-33](), [.github/workflows/coverage.yml:28-33](), [.pylintrc:54-55](), [.pylintrc:412-431](), [.editorconfig:1-25]()

## Documentation Updates

Documentation must be updated when contributing changes to GEF. The documentation system uses MkDocs with automated generation scripts for API documentation, settings documentation, and coverage reports.

### When to Update Documentation

| Change Type | Documentation Required | Location |
|-------------|------------------------|----------|
| New command | Command documentation | `docs/commands/` |
| New API function | API documentation via docstrings | In Python code |
| New setting | Auto-generated by workflow | N/A |
| Architecture support | Architecture section | `docs/` |
| New feature | Feature documentation | `docs/` |
| Behavior change | Update existing docs | Relevant `docs/` file |

### Documentation Generation Process

The documentation generation workflow executes three shell scripts that extract information from the codebase:

1. **API Documentation** (`scripts/generate-api-docs.sh`)
   - Uses `lazydocs` to parse Python docstrings
   - Generates `docs/api/gef.md` and related files
   - Extracts class and function signatures

2. **Settings Documentation** (`scripts/generate-settings-docs.sh`)
   - Loads GEF into GDB and introspects configuration objects
   - Extracts setting names, types, and descriptions
   - Generates settings reference documentation

3. **Coverage Documentation** (`scripts/generate-coverage-docs.sh`)
   - Runs `pytest` with coverage plugin
   - Generates HTML coverage reports
   - Creates `docs/coverage/` directory with detailed reports

All three scripts are executed sequentially by the `generate-docs.yml` workflow at [.github/workflows/generate-docs.yml:26-31]() after a merge to `main`.

### MkDocs Deployment

After generation scripts complete, the workflow runs:

```bash
mkdocs gh-deploy --force
```

This command:
- Builds the static site from `docs/` and `mkdocs.yml`
- Pushes to the `gh-pages` branch
- Deploys to `https://hugsy.github.io/gef/`

The workflow configures git credentials at [.github/workflows/generate-docs.yml:34-35]() to enable the push to `gh-pages`.

Sources: [.github/workflows/generate-docs.yml:26-36]()

## License and Attribution

All contributions to GEF are released under the MIT license. By submitting a pull request, you agree to release your code under this license.

```
By contributing to `gef` code through the _Pull Requests_ mechanism, you accept to release the code
written by you under the MIT license.
```

Sources: [.github/CONTRIBUTING.md:3-9]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.pylintrc](.pylintrc)
- [.python-version](.python-version)

</details>



This page explains how to configure a local development environment for contributing to GEF. It covers repository setup, Python environment configuration, dependency installation, and pre-commit hook initialization. For information about the code quality tools themselves, see [Code Quality Tools](#8.2). For the complete contribution workflow, see [Contribution Process](#8.4).

---

## Prerequisites

Before setting up the development environment, ensure the following requirements are met:

| Component | Requirement | Notes |
|-----------|-------------|-------|
| Python | 3.10+ | Specified in [.python-version:1]() |
| GDB | 10.0+ | Required for testing and runtime |
| Git | Any recent version | For version control |
| Make | Optional | Used by test utilities for compiling debug targets |

The Python version is explicitly pinned to 3.10.14 in the repository configuration. GEF's minimum Python version is set to 3.10 as enforced by pylint configuration at [.pylintrc:55]().

**Sources:** [.python-version:1](), [.pylintrc:55]()

---

## Development Environment Architecture

The following diagram illustrates the components of the GEF development environment and how they interact:

```mermaid
graph TB
    subgraph "Repository Structure"
        REPO["GEF Repository<br/>(hugsy/gef)"]
        GEF_PY["gef.py<br/>(Core Module)"]
        TESTS["tests/<br/>(Test Suite)"]
        DOCS["docs/<br/>(Documentation)"]
    end
    
    subgraph "Configuration Files"
        PYLINTRC[".pylintrc<br/>(Pylint Config)"]
        EDITORCONFIG[".editorconfig<br/>(Editor Standards)"]
        PYVERSION[".python-version<br/>(Python 3.10.14)"]
        PRECOMMIT[".pre-commit-config.yaml<br/>(Pre-commit Hooks)"]
    end
    
    subgraph "Development Tools"
        RUFF["ruff<br/>(Fast Python Linter)"]
        PYLINT["pylint<br/>(Code Quality Checker)"]
        PRECOMMIT_TOOL["pre-commit<br/>(Git Hook Manager)"]
    end
    
    subgraph "Testing Infrastructure"
        PYTEST["pytest<br/>(Test Runner)"]
        RPYC["rpyc<br/>(Remote Python Call)"]
        TESTUTILS["tests/utils.py<br/>(Test Utilities)"]
    end
    
    REPO --> GEF_PY
    REPO --> TESTS
    REPO --> DOCS
    
    PYLINTRC -.->|configures| PYLINT
    EDITORCONFIG -.->|configures| EDITOR["Code Editor"]
    PYVERSION -.->|specifies| PYTHON["Python 3.10.14"]
    PRECOMMIT -.->|configures| PRECOMMIT_TOOL
    
    PRECOMMIT_TOOL --> RUFF
    PRECOMMIT_TOOL --> PYLINT
    PRECOMMIT_TOOL --> EDITORCONFIG
    
    TESTS --> PYTEST
    PYTEST --> RPYC
    PYTEST --> TESTUTILS
    
    DEV["Developer"] -->|edits| GEF_PY
    DEV -->|runs| PRECOMMIT_TOOL
    DEV -->|runs| PYTEST
    
    style REPO fill:#e1f5ff
    style PRECOMMIT_TOOL fill:#ffe1e1
    style PYTEST fill:#fff4e1
```

**Sources:** [.pylintrc](), [.editorconfig](), [.python-version]()

---

## Repository Setup

### Forking and Cloning

1. **Fork the repository** on GitHub from `https://github.com/hugsy/gef`
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/<your-username>/gef.git
   cd gef
   ```
3. **Add upstream remote** to track the original repository:
   ```bash
   git remote add upstream https://github.com/hugsy/gef.git
   ```

### Branch Strategy

Create feature branches from the `main` branch:
```bash
git checkout main
git pull upstream main
git checkout -b feature/your-feature-name
```

**Sources:** General Git workflow best practices

---

## Python Environment Configuration

### Python Version Management

The repository specifies Python 3.10.14 in [.python-version:1](). While GEF supports Python 3.10+, using the pinned version ensures consistency with the CI environment.

Using `pyenv` (recommended):
```bash
pyenv install 3.10.14
pyenv local 3.10.14
```

Using `python3` directly:
```bash
python3 --version  # Verify 3.10+
```

### Virtual Environment

Create and activate a virtual environment to isolate dependencies:

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

**Sources:** [.python-version:1]()

---

## Installing Dependencies

### Test Dependencies

Install the test requirements needed for running the test suite:

```bash
pip install -r tests/requirements.txt
```

This installs packages including:
- `pytest` - Test runner
- `pytest-xdist` - Parallel test execution
- `pytest-benchmark` - Performance benchmarking
- `rpyc` - Remote Python Call for test architecture
- Additional utilities for test execution

### Development Tools

Install the code quality tools used in pre-commit hooks:

```bash
pip install pre-commit ruff pylint
```

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `pre-commit` | Git hook manager | `.pre-commit-config.yaml` |
| `ruff` | Fast Python linter | Configured in pre-commit |
| `pylint` | Code quality checker | [.pylintrc]() |

**Sources:** `tests/requirements.txt`, [.pylintrc]()

---

## Pre-commit Hook Setup

Pre-commit hooks provide immediate feedback on code quality before commits are made. The hooks run automatically on `git commit`.

### Installation

Initialize pre-commit in the repository:

```bash
pre-commit install
```

This configures Git to run the hooks defined in `.pre-commit-config.yaml` before each commit.

### Manual Execution

Run all hooks manually on all files:
```bash
pre-commit run --all-files
```

Run hooks only on staged files:
```bash
pre-commit run
```

### Pre-commit Hook Flow

```mermaid
flowchart LR
    STAGE["git add"]
    COMMIT["git commit"]
    PRECOMMIT["pre-commit hooks"]
    
    subgraph "Hook Execution"
        RUFF["ruff check<br/>(Linting)"]
        PYLINT["pylint<br/>(Code Quality)"]
        EDITOR["editorconfig-checker<br/>(Format Validation)"]
    end
    
    PASS["Commit Accepted"]
    FAIL["Commit Rejected<br/>(Fix Issues)"]
    
    STAGE --> COMMIT
    COMMIT --> PRECOMMIT
    PRECOMMIT --> RUFF
    PRECOMMIT --> PYLINT
    PRECOMMIT --> EDITOR
    
    RUFF --> CHECK{All Checks<br/>Pass?}
    PYLINT --> CHECK
    EDITOR --> CHECK
    
    CHECK -->|Yes| PASS
    CHECK -->|No| FAIL
    FAIL -.->|Fix and retry| STAGE
    
    style PRECOMMIT fill:#e1f5ff
    style PASS fill:#e8f5e9
    style FAIL fill:#ffe1e1
```

**Sources:** `.pre-commit-config.yaml` (referenced but not provided)

---

## Editor Configuration

### EditorConfig

The repository includes an `.editorconfig` file that defines coding standards for consistent formatting across different editors. Most modern editors support EditorConfig either natively or via plugins.

#### Configuration Standards

| File Type | Setting | Value |
|-----------|---------|-------|
| All files | End of line | LF ([.editorconfig:6]()) |
| All files | Charset | UTF-8 ([.editorconfig:8]()) |
| All files | Trailing whitespace | Trim ([.editorconfig:9]()) |
| All files | Final newline | Insert ([.editorconfig:10]()) |
| `*.py` | Indent style | Space ([.editorconfig:13]()) |
| `*.py` | Indent size | 4 ([.editorconfig:14]()) |
| `Makefile` | Indent style | Tab ([.editorconfig:17]()) |
| `*.yml` | Indent size | 2 ([.editorconfig:21]()) |
| `*.md` | Max line length | 100 ([.editorconfig:24]()) |

### Editor Setup Examples

**VSCode:** Install the "EditorConfig for VS Code" extension. Configuration is automatically applied.

**Vim:** Install the `editorconfig-vim` plugin.

**Emacs:** Install the `editorconfig-emacs` package.

**Sources:** [.editorconfig:1-25]()

---

## Pylint Configuration

The repository includes a comprehensive pylint configuration in `.pylintrc`. The configuration is designed to enforce critical checks while disabling noisy rules that don't add value.

### Enabled Checks

The configuration uses a selective approach at [.pylintrc:412-431]():

```
enable = F, E, anomalous-backslash-in-string, bad-format-string, 
         bad-open-mode, consider-using-f-string, dangerous-default-value,
         duplicate-key, global-variable-not-assigned, line-too-long,
         singleton-comparison, trailing-whitespace, unnecessary-semicolon,
         unneeded-not, unreachable, unused-import, unused-variable,
         binary-op-exception
disable = all
```

This means:
- All **F** (fatal) messages are enabled
- All **E** (error) messages are enabled  
- Selected **W** (warning) and **C** (convention) checks are explicitly enabled
- Everything else is disabled

### Key Configuration Parameters

| Parameter | Value | Location |
|-----------|-------|----------|
| Minimum Python version | 3.10 | [.pylintrc:55]() |
| Max line length | 200 | [.pylintrc:486]() |
| Max module lines | 15000 | [.pylintrc:489]() |
| Line ending format | LF | [.pylintrc:473]() |
| Jobs (parallel) | 0 (auto-detect) | [.pylintrc:39]() |

### Running Pylint

Run pylint on the main module:
```bash
pylint gef.py
```

The configuration file is automatically detected from the repository root.

**Sources:** [.pylintrc:1-905]()

---

## Configuration File Summary

The following diagram maps configuration files to the tools they configure:

```mermaid
graph LR
    subgraph "Configuration Files"
        PYLINTRC[".pylintrc"]
        EDITORCONFIG[".editorconfig"]
        PYVERSION[".python-version"]
        PRECOMMIT[".pre-commit-config.yaml"]
    end
    
    subgraph "Tool Configuration"
        PYLINT_CFG["Pylint Configuration"]
        EDITOR_CFG["Editor Standards"]
        PYTHON_CFG["Python Version"]
        HOOKS_CFG["Pre-commit Hooks"]
    end
    
    subgraph "Configuration Details"
        PYLINT_RULES["• Min Python: 3.10<br/>• Max line: 200<br/>• Enabled: F, E + selected<br/>• Disabled: all others"]
        EDITOR_RULES["• EOL: LF<br/>• Encoding: UTF-8<br/>• Python indent: 4 spaces<br/>• Trim whitespace"]
        PYTHON_RULES["• Version: 3.10.14<br/>• Used by pyenv<br/>• CI consistency"]
        HOOKS_RULES["• ruff linting<br/>• pylint checks<br/>• editorconfig validation"]
    end
    
    PYLINTRC --> PYLINT_CFG
    EDITORCONFIG --> EDITOR_CFG
    PYVERSION --> PYTHON_CFG
    PRECOMMIT --> HOOKS_CFG
    
    PYLINT_CFG --> PYLINT_RULES
    EDITOR_CFG --> EDITOR_RULES
    PYTHON_CFG --> PYTHON_RULES
    HOOKS_CFG --> HOOKS_RULES
    
    style PYLINTRC fill:#e1f5ff
    style EDITORCONFIG fill:#ffe1e1
    style PYVERSION fill:#fff4e1
    style PRECOMMIT fill:#e8f5e9
```

**Sources:** [.pylintrc](), [.editorconfig](), [.python-version]()

---

## Verifying the Setup

After completing the setup, verify that the development environment is correctly configured:

### 1. Python Version Check
```bash
python --version
# Expected: Python 3.10.14 (or 3.10+)
```

### 2. Dependencies Check
```bash
pip list | grep -E "(pytest|rpyc|ruff|pylint|pre-commit)"
```

### 3. Pre-commit Verification
```bash
pre-commit run --all-files
```

This should execute all configured hooks. Initial run may take longer as hooks are installed.

### 4. Basic Test Run

Run a subset of tests to verify the test infrastructure:
```bash
pytest tests/api/test_misc.py -v
```

This validates that:
- pytest is correctly installed
- Test dependencies are available
- The test architecture can initialize

### 5. Linting Check

Run pylint on the core module:
```bash
pylint gef.py
```

Expected output should show the pylint score. The CI pipeline requires passing all enabled checks.

**Sources:** General verification workflow

---

## Next Steps

Once the development environment is configured:

1. **Explore Code Quality Tools** - See [Code Quality Tools](#8.2) for detailed information about ruff, pylint, and other linting tools
2. **Run Tests** - See [Test Architecture](#7.1) and [Writing Tests](#7.3) to understand the testing infrastructure
3. **Make Changes** - Start implementing your feature or fix
4. **Submit Contribution** - Follow the [Contribution Process](#8.4) to submit your changes

---

## Common Setup Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `pre-commit: command not found` | Pre-commit not installed | Install via `pip install pre-commit` |
| Pylint errors on commit | Code doesn't meet standards | Fix issues reported by pylint or run `pylint gef.py` manually |
| Python version mismatch | Wrong Python version | Install Python 3.10+ and configure virtual environment |
| Test failures on setup | Missing test dependencies | Install via `pip install -r tests/requirements.txt` |
| Editor not respecting formatting | EditorConfig not configured | Install EditorConfig plugin for your editor |

**Sources:** Common troubleshooting scenarios

---

# Page: Code Quality Tools

# Code Quality Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.pylintrc](.pylintrc)
- [.python-version](.python-version)

</details>



This page documents the code quality tools integrated into the GEF development workflow. These tools enforce coding standards, detect common errors, and maintain consistent formatting across the codebase. The toolchain includes pylint for static analysis, ruff for fast linting and formatting, EditorConfig for editor-level consistency, and pre-commit for automated validation.

For information about setting up these tools in your development environment, see [Development Environment Setup](#8.1). For details on how these tools are executed in CI/CD, see [CI/CD Pipeline](#8.3).

---

## Tool Integration Architecture

The code quality toolchain operates at three integration points: editor-level (EditorConfig), pre-commit hooks (local validation), and CI/CD workflows (automated validation).

```mermaid
graph TB
    DEV["Developer Writing Code"]
    
    subgraph "Editor Integration"
        EDITORCONFIG[".editorconfig<br/>Editor-level formatting"]
    end
    
    subgraph "Pre-Commit Validation"
        PRECOMMIT["pre-commit hooks<br/>.pre-commit-config.yaml"]
        RUFF["ruff check<br/>Fast linting"]
        PYLINT["pylint<br/>Static analysis"]
        EDITORCHECK["editorconfig-checker<br/>Verify formatting"]
    end
    
    subgraph "CI Validation"
        VALIDATE_YML[".github/workflows/validate.yml<br/>Automated checks"]
        CI_PRECOMMIT["pre-commit run --all-files"]
        LINKCHECK["lychee link checker"]
    end
    
    DEV --> EDITORCONFIG
    EDITORCONFIG --> PRECOMMIT
    PRECOMMIT --> RUFF
    PRECOMMIT --> PYLINT
    PRECOMMIT --> EDITORCHECK
    
    GIT_COMMIT["git commit"] --> PRECOMMIT
    PRECOMMIT -->|"Validation passes"| COMMIT_SUCCESS["Commit created"]
    PRECOMMIT -->|"Validation fails"| COMMIT_BLOCKED["Commit blocked"]
    
    PR["Pull Request"] --> VALIDATE_YML
    VALIDATE_YML --> CI_PRECOMMIT
    VALIDATE_YML --> LINKCHECK
    
    CI_PRECOMMIT --> RUFF
    CI_PRECOMMIT --> PYLINT
    CI_PRECOMMIT --> EDITORCHECK
```

**Sources:** Diagram 2 in high-level architecture overview

---

## Pylint Configuration

Pylint performs static code analysis to detect errors, enforce coding standards, and identify code smells. The GEF project uses a highly customized pylint configuration that disables most default checks and selectively enables specific rules.

### Configuration File Structure

The pylint configuration is defined in [.pylintrc:1-904]().

```mermaid
graph TB
    PYLINTRC[".pylintrc<br/>Pylint Configuration"]
    
    subgraph "MASTER Section"
        MASTER["[MASTER]<br/>lines 1-63"]
        PY_VERSION["py-version=3.10<br/>line 55"]
        JOBS["jobs=0<br/>Auto-detect cores<br/>line 39"]
    end
    
    subgraph "MESSAGES CONTROL Section"
        MESSAGES["[MESSAGES CONTROL]<br/>lines 66-431"]
        DISABLE_ALL["disable = all<br/>line 431"]
        ENABLE_LIST["enable =<br/>F, E, anomalous-backslash-in-string,<br/>bad-format-string, consider-using-f-string,<br/>dangerous-default-value, duplicate-key,<br/>line-too-long, singleton-comparison,<br/>trailing-whitespace, unused-import,<br/>unused-variable<br/>lines 412-430"]
    end
    
    subgraph "FORMAT Section"
        FORMAT["[FORMAT]<br/>lines 470-498"]
        MAX_LINE["max-line-length=200<br/>line 486"]
        INDENT["indent-string='    '<br/>4 spaces<br/>line 483"]
        MAX_MODULE["max-module-lines=15000<br/>line 489"]
    end
    
    subgraph "BASIC Section"
        BASIC["[BASIC]<br/>lines 597-718"]
        ARG_NAMING["argument-naming-style=snake_case<br/>line 600"]
        CLASS_NAMING["class-naming-style=PascalCase<br/>line 640"]
        CONST_NAMING["const-naming-style=UPPER_CASE<br/>line 647"]
        FUNC_NAMING["function-naming-style=snake_case<br/>line 658"]
    end
    
    subgraph "DESIGN Section"
        DESIGN["[DESIGN]<br/>lines 832-870"]
        MAX_ARGS["max-args=5<br/>line 843"]
        MAX_ATTRS["max-attributes=7<br/>line 846"]
        MAX_BRANCHES["max-branches=12<br/>line 852"]
        MAX_LOCALS["max-locals=15<br/>line 855"]
    end
    
    PYLINTRC --> MASTER
    PYLINTRC --> MESSAGES
    PYLINTRC --> FORMAT
    PYLINTRC --> BASIC
    PYLINTRC --> DESIGN
    
    MASTER --> PY_VERSION
    MASTER --> JOBS
    
    MESSAGES --> DISABLE_ALL
    MESSAGES --> ENABLE_LIST
    
    FORMAT --> MAX_LINE
    FORMAT --> INDENT
    FORMAT --> MAX_MODULE
    
    BASIC --> ARG_NAMING
    BASIC --> CLASS_NAMING
    BASIC --> CONST_NAMING
    BASIC --> FUNC_NAMING
    
    DESIGN --> MAX_ARGS
    DESIGN --> MAX_ATTRS
    DESIGN --> MAX_BRANCHES
    DESIGN --> MAX_LOCALS
```

**Sources:** [.pylintrc:1-904]()

### Enabled Checks

The configuration follows a "disable-all-then-enable" strategy [.pylintrc:431](), enabling only the following categories and specific checks [.pylintrc:412-430]():

| Check Category | Description |
|---------------|-------------|
| `F` | Fatal errors that prevent execution |
| `E` | Errors that indicate bugs |
| `anomalous-backslash-in-string` | Detects invalid backslash escapes |
| `bad-format-string` | Invalid string formatting operations |
| `bad-open-mode` | Invalid file open modes |
| `consider-using-f-string` | Recommends f-strings over older formatting |
| `dangerous-default-value` | Mutable default arguments |
| `duplicate-key` | Duplicate dictionary keys |
| `global-variable-not-assigned` | Global variables declared but not assigned |
| `line-too-long` | Lines exceeding 200 characters |
| `singleton-comparison` | Direct comparison with `True`/`False`/`None` |
| `trailing-whitespace` | Whitespace at end of lines |
| `unnecessary-semicolon` | Semicolons in Python code |
| `unneeded-not` | Redundant `not` operators |
| `unreachable` | Code that can never be executed |
| `unused-import` | Imported but unused modules |
| `unused-variable` | Variables that are never used |
| `binary-op-exception` | Binary operations on exception types |

**Sources:** [.pylintrc:412-431]()

### Format Settings

Key formatting rules [.pylintrc:470-498]():

| Setting | Value | Purpose |
|---------|-------|---------|
| `max-line-length` | 200 | Maximum characters per line |
| `max-module-lines` | 15000 | Maximum lines per module (gef.py is large) |
| `indent-string` | 4 spaces | Indentation unit |
| `expected-line-ending-format` | `LF` | Unix-style line endings |

**Sources:** [.pylintrc:486](), [.pylintrc:489](), [.pylintrc:483](), [.pylintrc:473]()

### Naming Conventions

The configuration enforces Python naming conventions [.pylintrc:597-718]():

| Element | Style | Example |
|---------|-------|---------|
| Arguments | `snake_case` | `page_size` |
| Attributes | `snake_case` | `base_address` |
| Classes | `PascalCase` | `GenericCommand` |
| Constants | `UPPER_CASE` | `MAX_LINE_LENGTH` |
| Functions | `snake_case` | `get_memory_alignment` |
| Variables | `snake_case` | `current_arch` |

**Sources:** [.pylintrc:600](), [.pylintrc:607](), [.pylintrc:640](), [.pylintrc:647](), [.pylintrc:658](), [.pylintrc:714]()

### Design Constraints

Complexity limits [.pylintrc:832-870]():

| Metric | Limit | Description |
|--------|-------|-------------|
| `max-args` | 5 | Maximum function/method arguments |
| `max-attributes` | 7 | Maximum class attributes |
| `max-branches` | 12 | Maximum branches in function |
| `max-locals` | 15 | Maximum local variables |
| `max-returns` | 6 | Maximum return/yield statements |
| `max-statements` | 50 | Maximum statements in function |

**Sources:** [.pylintrc:843](), [.pylintrc:846](), [.pylintrc:852](), [.pylintrc:855](), [.pylintrc:864](), [.pylintrc:867]()

---

## Ruff Linter

Ruff is a fast Python linter and code formatter written in Rust. It provides significantly faster execution times compared to traditional Python linters while implementing many of the same checks as Flake8, isort, and other tools.

### Ruff Integration

Ruff is integrated into the pre-commit workflow and performs the following checks:

- **Import sorting**: Automatically organizes imports according to PEP 8
- **Code formatting**: Enforces consistent style similar to Black
- **Fast linting**: Provides quick feedback on common issues
- **Auto-fixing**: Can automatically fix many issues

### Typical Checks Performed

| Check Type | Description |
|-----------|-------------|
| Import organization | Groups and sorts imports (stdlib, third-party, local) |
| Unused imports | Detects and removes unused import statements |
| Whitespace issues | Trailing whitespace, blank lines |
| Quote consistency | Enforces consistent quote style |
| Line length | Checks maximum line length |

**Sources:** Inferred from Diagram 2 pre-commit validation system

---

## EditorConfig

EditorConfig provides editor-agnostic configuration for basic code formatting rules. Most modern editors automatically detect and apply these settings.

### Configuration Structure

The EditorConfig file [.editorconfig:1-25]() defines settings at three levels:

```mermaid
graph TB
    EDITORCONFIG[".editorconfig"]
    
    subgraph "Global Settings"
        GLOBAL["[*]<br/>All files<br/>lines 5-10"]
        EOL["end_of_line = lf"]
        INSERT_NEWLINE["insert_final_newline = true"]
        CHARSET["charset = utf-8"]
        TRIM_WS["trim_trailing_whitespace = true"]
    end
    
    subgraph "Python Files"
        PY["[*.py]<br/>lines 12-14"]
        PY_INDENT_STYLE["indent_style = space"]
        PY_INDENT_SIZE["indent_size = 4"]
    end
    
    subgraph "YAML Files"
        YML["[*.yml]<br/>lines 19-20"]
        YML_INDENT_STYLE["indent_style = space"]
        YML_INDENT_SIZE["indent_size = 2"]
    end
    
    subgraph "Markdown Files"
        MD["[*.md]<br/>lines 23-24"]
        MD_MAX_LINE["max_line_length = 100"]
    end
    
    subgraph "Makefiles"
        MAKE["[Makefile]<br/>lines 16-17"]
        MAKE_INDENT["indent_style = tab"]
    end
    
    EDITORCONFIG --> GLOBAL
    EDITORCONFIG --> PY
    EDITORCONFIG --> YML
    EDITORCONFIG --> MD
    EDITORCONFIG --> MAKE
    
    GLOBAL --> EOL
    GLOBAL --> INSERT_NEWLINE
    GLOBAL --> CHARSET
    GLOBAL --> TRIM_WS
    
    PY --> PY_INDENT_STYLE
    PY --> PY_INDENT_SIZE
    
    YML --> YML_INDENT_STYLE
    YML --> YML_INDENT_SIZE
    
    MD --> MD_MAX_LINE
    
    MAKE --> MAKE_INDENT
```

**Sources:** [.editorconfig:1-25]()

### Global Settings

Applied to all files [.editorconfig:5-10]():

| Setting | Value | Purpose |
|---------|-------|---------|
| `end_of_line` | `lf` | Unix-style line endings (no CRLF) |
| `insert_final_newline` | `true` | Ensures file ends with newline |
| `charset` | `utf-8` | UTF-8 encoding for all files |
| `trim_trailing_whitespace` | `true` | Removes trailing spaces |

### Python-Specific Settings

For `*.py` files [.editorconfig:12-14]():

| Setting | Value |
|---------|-------|
| `indent_style` | `space` (no tabs) |
| `indent_size` | `4` spaces |

### Other File Types

| File Pattern | Settings |
|-------------|----------|
| `*.yml` | 2-space indentation [.editorconfig:19-20]() |
| `Makefile` | Tab indentation [.editorconfig:16-17]() |
| `*.md` | Max line length 100 [.editorconfig:23-24]() |

**Sources:** [.editorconfig:12-24]()

---

## Pre-Commit Hooks

Pre-commit hooks automatically run code quality checks before allowing a commit. This ensures that all committed code meets quality standards.

### Hook Execution Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "git commit"
    participant PreCommit as "pre-commit"
    participant Ruff as "ruff check"
    participant Pylint as "pylint"
    participant EditorConfig as "editorconfig-checker"
    
    Dev->>Git: git commit -m "message"
    Git->>PreCommit: Trigger hooks
    
    PreCommit->>Ruff: Run ruff checks
    Ruff-->>PreCommit: Pass/Fail
    
    PreCommit->>Pylint: Run pylint analysis
    Pylint-->>PreCommit: Pass/Fail
    
    PreCommit->>EditorConfig: Verify formatting
    EditorConfig-->>PreCommit: Pass/Fail
    
    alt All checks pass
        PreCommit-->>Git: Allow commit
        Git-->>Dev: Commit created
    else Any check fails
        PreCommit-->>Git: Block commit
        Git-->>Dev: Commit rejected, fix issues
    end
```

**Sources:** Diagram 2 in high-level architecture, inferred from development workflow

### Installed Hooks

The pre-commit configuration typically includes:

| Hook | Purpose | Auto-fix |
|------|---------|----------|
| `ruff` | Fast linting and formatting | Yes |
| `pylint` | Static code analysis | No |
| `editorconfig-checker` | Verify EditorConfig compliance | No |
| `trailing-whitespace` | Remove trailing spaces | Yes |
| `end-of-file-fixer` | Ensure files end with newline | Yes |

**Sources:** Inferred from Diagram 2 pre-commit validation system

---

## Python Version Requirements

The project requires Python 3.10 as specified in [.python-version:1]():

```
3.10.14
```

This version requirement is enforced in:
- **Pylint configuration**: `py-version=3.10` [.pylintrc:55]()
- **CI/CD workflows**: Python 3.10 is used in test environments
- **Development tools**: pyenv uses `.python-version` to set the local Python version

**Sources:** [.python-version:1](), [.pylintrc:55]()

---

## Running Checks Locally

### Manual Execution

Run all quality checks manually:

```bash
# Run all pre-commit hooks
pre-commit run --all-files

# Run specific tool
pre-commit run ruff --all-files
pre-commit run pylint --all-files
pre-commit run editorconfig-checker --all-files
```

### Direct Tool Invocation

Run tools directly without pre-commit:

```bash
# Pylint on specific file
pylint gef.py

# Pylint on entire codebase
pylint gef.py tests/

# Ruff check
ruff check .

# Ruff with auto-fix
ruff check --fix .
```

### Installing Hooks

Install pre-commit hooks to run automatically:

```bash
# Install hooks for this repository
pre-commit install

# Uninstall hooks
pre-commit uninstall
```

**Sources:** Standard pre-commit and tool usage patterns

---

## Common Issues and Resolutions

### Line Too Long

**Error:** `line-too-long` (E501)

**Limit:** 200 characters [.pylintrc:486]()

**Resolution:**
- Break long lines at logical points
- Use parentheses for implicit line continuation
- Extract complex expressions into variables

### Unused Imports

**Error:** `unused-import` (W0611)

**Resolution:**
- Remove the import if truly unused
- If used for re-export, add `# noqa: F401` comment
- Verify the import isn't used in type hints

### Unused Variables

**Error:** `unused-variable` (W0612)

**Resolution:**
- Use the variable or remove it
- Prefix with underscore for intentionally unused: `_result`
- Match ignored pattern: `ignored_*` or `unused_*` [.pylintrc:558]()

### Too Many Arguments

**Error:** `too-many-arguments` (R0913)

**Limit:** 5 arguments [.pylintrc:843]()

**Resolution:**
- Use a configuration object or dataclass
- Use `*args` or `**kwargs` where appropriate
- Split function into smaller functions

### Dangerous Default Value

**Error:** `dangerous-default-value` (W0102)

**Issue:** Mutable default arguments like `def func(x=[])`

**Resolution:**
```python
# Bad
def func(x=[]):
    x.append(1)
    return x

# Good
def func(x=None):
    if x is None:
        x = []
    x.append(1)
    return x
```

### Trailing Whitespace

**Error:** `trailing-whitespace`

**Resolution:**
- Most editors can auto-trim on save
- EditorConfig setting: `trim_trailing_whitespace = true` [.editorconfig:9]()
- Run: `ruff check --fix` to auto-fix

**Sources:** [.pylintrc:412-431](), [.pylintrc:843](), [.pylintrc:558](), [.editorconfig:9]()

---

## Tool Comparison Matrix

| Tool | Primary Purpose | Speed | Auto-fix | Configuration |
|------|----------------|-------|----------|---------------|
| **Ruff** | Linting + formatting | Very fast (Rust) | Yes | `.ruff.toml` or `pyproject.toml` |
| **Pylint** | Static analysis | Moderate (Python) | No | `.pylintrc` |
| **EditorConfig** | Editor consistency | N/A (editor) | Automatic | `.editorconfig` |
| **pre-commit** | Hook orchestration | N/A (runner) | Depends on hooks | `.pre-commit-config.yaml` |

**Sources:** Tool characteristics and configuration files

---

## Integration with CI/CD

Code quality checks are also enforced in the CI/CD pipeline. When a pull request is opened, the `validate.yml` workflow runs all pre-commit hooks on the entire codebase. This ensures that code quality standards are maintained even if developers bypass local pre-commit hooks.

For complete details on the CI/CD integration, see [CI/CD Pipeline](#8.3).

**Sources:** Diagram 2 CI validation system

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/generate-docs.yml](.github/workflows/generate-docs.yml)
- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [docs/testing.md](docs/testing.md)

</details>



## Purpose and Scope

This document describes GEF's automated Continuous Integration and Continuous Deployment (CI/CD) infrastructure, which ensures code quality through automated testing, coverage reporting, documentation generation, and validation checks. The CI/CD pipeline is implemented using GitHub Actions workflows that execute on pull requests and pushes to the main branch.

For information about running tests locally, see [Testing Infrastructure](#7). For details on the pre-commit hooks and code quality tools used within these workflows, see [Code Quality Tools](#8.2). For documentation deployment specifics, see [Building & Deploying Documentation](#9.2).

## Workflow Overview

GEF's CI/CD pipeline consists of three primary GitHub Actions workflows:

| Workflow | File | Trigger Events | Purpose |
|----------|------|----------------|---------|
| Coverage | `.github/workflows/coverage.yml` | Pull requests (opened, synchronized) | Execute test suite with coverage analysis and post results as PR comments |
| Validation | `.github/workflows/validate.yml` | Pull requests to main branch | Run pre-commit hooks and check documentation links |
| Documentation Generation | `.github/workflows/generate-docs.yml` | Push to main branch, manual dispatch | Generate and deploy API docs, settings docs, and coverage reports to GitHub Pages |

**Sources:** [.github/workflows/coverage.yml](), [.github/workflows/validate.yml](), [.github/workflows/generate-docs.yml]()

## Pipeline Architecture

```mermaid
flowchart TB
    subgraph "Pull Request Triggers"
        PR["Pull Request<br/>(opened/synchronized)"]
    end
    
    subgraph "Main Branch Triggers"
        PUSH["Push to main"]
        MANUAL["workflow_dispatch<br/>(manual)"]
    end
    
    subgraph "Validation Workflow"
        VALIDATE[".github/workflows/validate.yml"]
        PRECOMMIT["pre-commit/action@v3.0.1<br/>Check formatting"]
        LINKCHECK["lycheeverse/lychee-action@v2.0.2<br/>Check URLs in docs"]
        
        VALIDATE --> PRECOMMIT
        VALIDATE --> LINKCHECK
    end
    
    subgraph "Coverage Workflow"
        COVERAGE[".github/workflows/coverage.yml"]
        SETUP_COV["Setup Environment<br/>gdb-multiarch, python3-dev<br/>gdbserver, qemu-user"]
        RUN_TESTS["Run pytest with coverage<br/>tests/requirements.txt"]
        GEN_REPORT["generate-coverage-docs.sh<br/>Create HTML report"]
        FETCH_CURRENT["Fetch current score<br/>from hugsy.github.io/gef"]
        CALC_DIFF["Calculate score diff<br/>Python calculation"]
        POST_COMMENT["actions/github-script@v7<br/>Post PR comment"]
        
        COVERAGE --> SETUP_COV
        SETUP_COV --> FETCH_CURRENT
        FETCH_CURRENT --> RUN_TESTS
        RUN_TESTS --> GEN_REPORT
        GEN_REPORT --> CALC_DIFF
        CALC_DIFF --> POST_COMMENT
    end
    
    subgraph "Documentation Workflow"
        GENDOCS[".github/workflows/generate-docs.yml"]
        SETUP_DOCS["Setup Environment<br/>Install docs/requirements.txt<br/>tests/requirements.txt"]
        GEN_API["generate-api-docs.sh<br/>lazydocs extraction"]
        GEN_SETTINGS["generate-settings-docs.sh<br/>Settings enumeration"]
        GEN_COV["generate-coverage-docs.sh<br/>Coverage HTML"]
        MKDOCS["mkdocs gh-deploy --force<br/>Deploy to GitHub Pages"]
        
        GENDOCS --> SETUP_DOCS
        SETUP_DOCS --> GEN_API
        SETUP_DOCS --> GEN_SETTINGS
        SETUP_DOCS --> GEN_COV
        GEN_API --> MKDOCS
        GEN_SETTINGS --> MKDOCS
        GEN_COV --> MKDOCS
    end
    
    PR --> VALIDATE
    PR --> COVERAGE
    PUSH --> GENDOCS
    MANUAL --> GENDOCS
    
    MKDOCS --> PAGES["GitHub Pages<br/>hugsy.github.io/gef"]
```

**Diagram: CI/CD Workflow Execution Flow**

This diagram illustrates how different events trigger specific workflows and the execution sequence within each workflow.

**Sources:** [.github/workflows/coverage.yml:3-11](), [.github/workflows/validate.yml:3-6](), [.github/workflows/generate-docs.yml:3-9]()

## Coverage Workflow

The coverage workflow ([.github/workflows/coverage.yml]()) executes the test suite with coverage tracking and reports results as pull request comments. This workflow uses both `pull_request_target` and `pull_request` event types to handle different fork scenarios.

### Workflow Configuration

```mermaid
flowchart LR
    subgraph "Trigger Events"
        PR_TARGET["pull_request_target<br/>types: opened, synchronize"]
        PR_NORMAL["pull_request<br/>types: opened, synchronize"]
    end
    
    subgraph "Environment Setup"
        CHECKOUT["actions/checkout@v4"]
        APT_INSTALL["apt-get install<br/>gdb-multiarch<br/>python3-dev/pip/wheel<br/>gdbserver, qemu-user"]
        PIP_INSTALL["pip install<br/>tests/requirements.txt"]
    end
    
    subgraph "Coverage Execution"
        DETECT_VERSION["Detect Python version<br/>from GDB"]
        SET_ENV["Set environment vars<br/>PY_VER, GEF_CI_NB_CPU<br/>GEF_CI_ARCH"]
        FETCH_OLD["Fetch current score<br/>curl hugsy.github.io"]
        RUN_SCRIPT["bash scripts/generate-coverage-docs.sh"]
        EXTRACT_NEW["Extract new score<br/>grep pc_cov from HTML"]
        CALC["Calculate score_diff<br/>Python calculation"]
        OUTPUT["Set GitHub outputs<br/>new_score, current_score<br/>score_diff"]
    end
    
    subgraph "Results Posting"
        GITHUB_SCRIPT["actions/github-script@v7"]
        FORMAT["Format comment table<br/>Old/New scores, emoji"]
        POST["github.rest.issues.createComment"]
    end
    
    PR_TARGET --> CHECKOUT
    PR_NORMAL --> CHECKOUT
    CHECKOUT --> APT_INSTALL
    APT_INSTALL --> PIP_INSTALL
    PIP_INSTALL --> DETECT_VERSION
    DETECT_VERSION --> SET_ENV
    SET_ENV --> FETCH_OLD
    FETCH_OLD --> RUN_SCRIPT
    RUN_SCRIPT --> EXTRACT_NEW
    EXTRACT_NEW --> CALC
    CALC --> OUTPUT
    OUTPUT --> GITHUB_SCRIPT
    GITHUB_SCRIPT --> FORMAT
    FORMAT --> POST
```

**Diagram: Coverage Workflow Execution Steps**

**Sources:** [.github/workflows/coverage.yml:3-11](), [.github/workflows/coverage.yml:18-44]()

### Environment Detection

The workflow detects the Python version used by GDB and sets environment variables for test execution:

```
PY_VER=`gdb -q -nx -ex "pi print('.'.join(map(str, sys.version_info[:2])))" -ex quit`
GEF_CI_NB_CPU=`grep -c ^processor /proc/cpuinfo`
GEF_CI_ARCH=`uname --processor`
```

**Sources:** [.github/workflows/coverage.yml:34-36]()

### Coverage Score Calculation

The workflow compares the current published coverage score against the new score from the PR:

1. **Fetch Current Score:** Retrieves the published coverage percentage from `hugsy.github.io/gef/coverage/gef_py.html` using `curl` and `sed` to extract the `pc_cov` span value
2. **Generate New Score:** Executes `scripts/generate-coverage-docs.sh` to run tests and generate coverage HTML
3. **Calculate Difference:** Uses Python to compute the difference: `${new_score} - ${current_score}`
4. **Set Outputs:** Stores values in `GITHUB_OUTPUT` for use in subsequent steps

**Sources:** [.github/workflows/coverage.yml:38-44]()

### Pull Request Comment Format

The workflow posts a comment to the pull request with the following structure:

| Field | Old | New |
|-------|-----|-----|
| Commit | `base.sha` | `head.sha` |
| Score | `${old_score}%` | `${new_score}% (${score_diff})` |

The comment includes an emoji indicator: 🟢 for positive or zero difference, 🔴 for negative difference.

**Sources:** [.github/workflows/coverage.yml:46-64]()

## Validation Workflow

The validation workflow ([.github/workflows/validate.yml]()) runs two independent validation jobs on pull requests targeting the main branch.

### Pre-Commit Validation

The `pre_commit` job uses the `pre-commit/action@v3.0.1` action to execute all configured pre-commit hooks, which includes:

- Code formatting checks (ruff)
- Linting (pylint)
- EditorConfig compliance
- Other configured hooks from `.pre-commit-config.yaml`

The job runs on `ubuntu-latest` with Python 3.8.

**Sources:** [.github/workflows/validate.yml:9-17]()

### Documentation Link Validation

The `docs_link_check` job uses `lycheeverse/lychee-action@v2.0.2` to validate all URLs in documentation files:

- **Scope:** Checks all Markdown files in `docs/**/*.md`
- **Options:** 
  - `--exclude-mail`: Skips email address validation
  - `--accept=401`: Treats 401 responses as valid
  - `--no-progress`: Disables progress output
  - Excludes GitHub Code Search URLs matching pattern `https://cs.github.com/hugsy/gef\?q=.*`
- **Failure Mode:** `fail: false` means link failures do not fail the workflow

**Sources:** [.github/workflows/validate.yml:19-33]()

## Documentation Generation Workflow

The documentation generation workflow ([.github/workflows/generate-docs.yml]()) runs on pushes to the main branch or manual trigger (`workflow_dispatch`). It regenerates all documentation and deploys to GitHub Pages.

### Workflow Trigger Conditions

```mermaid
flowchart TB
    subgraph "Trigger Conditions"
        PUSH["push to main branch"]
        MANUAL["workflow_dispatch<br/>(manual trigger)"]
        FORK_CHECK{"github.event.repository.fork<br/>== false"}
    end
    
    subgraph "Execution Guard"
        SKIP["Skip deployment"]
        EXECUTE["Execute deployment"]
    end
    
    PUSH --> FORK_CHECK
    MANUAL --> FORK_CHECK
    FORK_CHECK -->|true| SKIP
    FORK_CHECK -->|false| EXECUTE
```

**Diagram: Documentation Workflow Trigger Logic**

The workflow only executes on the canonical repository, not on forks.

**Sources:** [.github/workflows/generate-docs.yml:3-14]()

### Documentation Generation Scripts

The workflow executes three generation scripts in sequence:

| Script | Purpose | Output Location |
|--------|---------|-----------------|
| `scripts/generate-api-docs.sh` | Extract API documentation from Python docstrings using `lazydocs` | `docs/api/` |
| `scripts/generate-settings-docs.sh` | Enumerate all GEF configuration settings | `docs/` (settings documentation) |
| `scripts/generate-coverage-docs.sh` | Generate pytest coverage HTML report | `docs/coverage/` |

**Sources:** [.github/workflows/generate-docs.yml:26-31]()

### Deployment Process

```mermaid
sequenceDiagram
    participant W as "Workflow"
    participant G as "Git"
    participant M as "mkdocs"
    participant GH as "GitHub Pages"
    
    W->>G: git config --global user.name "hugsy"
    W->>G: git config --global user.email
    W->>M: mkdocs gh-deploy --force
    M->>M: Build static site from docs/
    M->>G: Create gh-pages branch commit
    G->>GH: Push to gh-pages branch
    GH->>GH: Deploy to hugsy.github.io/gef
```

**Diagram: Documentation Deployment Sequence**

The `mkdocs gh-deploy --force` command builds the documentation site and force-pushes to the `gh-pages` branch, which GitHub Pages serves automatically.

**Sources:** [.github/workflows/generate-docs.yml:32-36]()

## Workflow Dependencies and Execution Environment

### Common Dependencies

All workflows install a common set of system packages for GDB testing:

```
gdb-multiarch
python3
python3-dev
python3-wheel
python3-setuptools
git
cmake
gcc
g++
pkg-config
libglib2.0-dev
gdbserver
qemu-user
```

**Sources:** [.github/workflows/coverage.yml:22-26](), [.github/workflows/generate-docs.yml:20-22]()

### Python Package Requirements

Two requirements files are used across workflows:

| File | Purpose | Used By |
|------|---------|---------|
| `tests/requirements.txt` | Testing dependencies (pytest, rpyc, pytest-benchmark, etc.) | Coverage, Documentation Generation |
| `docs/requirements.txt` | Documentation dependencies (mkdocs, lazydocs, etc.) | Documentation Generation |

**Sources:** [.github/workflows/coverage.yml:37](), [.github/workflows/generate-docs.yml:24-25]()

## Integration with Development Workflow

The CI/CD pipeline enforces quality gates at different stages of the development lifecycle:

```mermaid
flowchart TD
    DEV["Developer submits PR"]
    
    subgraph "Automated Checks (Parallel)"
        VAL["Validation Workflow<br/>Pre-commit + Links"]
        COV["Coverage Workflow<br/>Test Suite + Report"]
    end
    
    subgraph "Quality Gates"
        PRECOMMIT_PASS{"Pre-commit passed?"}
        COVERAGE_PASS{"Coverage acceptable?"}
    end
    
    subgraph "Review Process"
        MANUAL["Manual code review"]
        MERGE["Merge to main"]
    end
    
    subgraph "Post-Merge"
        DOCS["Documentation Workflow<br/>Regenerate & Deploy"]
        GHPAGES["Update GitHub Pages"]
    end
    
    DEV --> VAL
    DEV --> COV
    
    VAL --> PRECOMMIT_PASS
    COV --> COVERAGE_PASS
    
    PRECOMMIT_PASS -->|Yes| MANUAL
    PRECOMMIT_PASS -->|No| BLOCK1["Block merge"]
    
    COVERAGE_PASS -->|Acceptable| MANUAL
    COVERAGE_PASS -->|Declined| BLOCK2["Review required"]
    
    MANUAL --> MERGE
    MERGE --> DOCS
    DOCS --> GHPAGES
```

**Diagram: CI/CD Integration with Development Workflow**

**Sources:** All workflow files

## Error Handling and Failure Modes

### Coverage Workflow Error Handling

The coverage workflow uses try-catch in the GitHub Script action to handle comment posting failures:

```javascript
try {
  const { owner, repo, number } = context.issue;
  await github.rest.issues.createComment({ owner, repo, issue_number: number, body: comment });
} catch (err) { console.log(err); }
```

This ensures that failures to post comments (e.g., due to permissions) do not fail the entire workflow.

**Sources:** [.github/workflows/coverage.yml:61-64]()

### Validation Workflow Failure Handling

The link checker job is configured with `fail: false`, meaning broken links are reported but do not cause the workflow to fail. This prevents transient external link failures from blocking pull requests.

**Sources:** [.github/workflows/validate.yml:33]()

### Documentation Workflow Guards

The documentation workflow includes a repository fork check to prevent execution on forked repositories:

```yaml
if: github.event.repository.fork == false
```

This prevents unauthorized deployments to GitHub Pages from forked repositories.

**Sources:** [.github/workflows/generate-docs.yml:14]()

## Performance Considerations

### Coverage Workflow Optimization

The coverage workflow sets environment variables for parallel test execution:

- `GEF_CI_NB_CPU`: Number of CPU cores available, detected via `/proc/cpuinfo`
- `GEF_CI_ARCH`: Processor architecture from `uname --processor`

These variables can be used by pytest's `-n` flag for parallel execution across multiple cores.

**Sources:** [.github/workflows/coverage.yml:35-36]()

### Caching Strategy

Currently, the workflows do not implement caching for Python dependencies or build artifacts. Each workflow execution performs a fresh installation of all dependencies, ensuring reproducible builds at the cost of longer execution times.

**Sources:** All workflow files (absence of caching configuration)

---

# Page: Contribution Process

# Contribution Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)

</details>



This document provides comprehensive guidelines for contributing to the GEF (GDB Enhanced Features) project. These guidelines cover the development environment setup, coding standards, testing requirements, documentation, and the pull request process that contributors should follow when adding new features or fixing issues.

## License and Code Ownership

GEF is released under the MIT license, which allows open-source access to the code. By contributing to GEF through the Pull Request mechanism, you agree to release your contributed code under this license.

Sources: [LICENSE](), [.github/CONTRIBUTING.md:3-9]()

## Development Workflow

The following diagram illustrates the overall contribution workflow for GEF:

```mermaid
graph TD
    A["Fork GEF Repository"] --> B["Set Up Development Environment"]
    B --> C["Make Code Changes"]
    C --> D["Write Tests using RemoteGefUnitTestGeneric"]
    D --> E["Update Documentation"]
    E --> F["Submit Pull Request"]
    F --> G["Address CI Checks"]
    G --> H["Address Review Feedback"]
    H --> I["PR Merged"]
    
    C --> C1["Command System"]
    C --> C2["Architecture Support"]
    C --> C3["Memory Analysis"]
    C --> C4["Other Core Systems"]
```

Sources: [.github/CONTRIBUTING.md:11-27](), [docs/testing.md:1-30]()

## Setting Up Development Environment

To develop for GEF, you'll need to set up a proper environment:

1. Fork the GEF repository (GitHub account required)
2. Clone your fork to your local machine
3. Install required packages for testing and documentation:

```bash
python -m pip install --user --upgrade -r tests/requirements.txt
```

4. Set up pre-commit hooks to ensure code formatting:

```bash
pre-commit install
```

The diagram below illustrates the development environment setup process:

```mermaid
graph TD
    A["Fork hugsy/gef repository"] --> B["git clone your-fork-url"]
    B --> C["Install Requirements"]
    C --> D["Set Up pre-commit hooks"]
    D --> E["Ready to Develop"]
    
    C --> F["Python dependencies"]
    F --> G["pytest for testing"]
    F --> H["pre-commit for code quality"]
    F --> I["mkdocs for documentation"]
    
    G --> G1["tests.utils.RemoteGefUnitTestGeneric"]
    H --> H1[".pre-commit-config.yaml rules"]
```

Sources: [.github/CONTRIBUTING.md:13-19](), [docs/testing.md:152-190]()

## Code Quality Standards

GEF maintains code quality through pre-commit hooks and CI checks. These tools automatically check and format your code to ensure it meets the project's standards.

### Pre-commit Hooks

Pre-commit hooks run before each commit to validate and fix issues such as:
- Code formatting (using Black)
- Import sorting (using isort)
- Linting (using pylint)

You can manually run these checks with:

```bash
pre-commit run --all-files
```

### Python Version Compatibility

Testing must be done with the same Python version GDB was compiled with. To determine this version:

```bash
gdb -q -nx -ex "pi print('.'.join(map(str, sys.version_info[:2])))" -ex quit
```

### Linting

You can run pylint on your code with:

```bash
python3 -m pylint --rcfile .pylintrc
```

Sources: [docs/testing.md:133-190](), [.github/workflows/validate.yml:1-34]()

## Testing Requirements

All new code contributions must include adequate tests. GEF uses a comprehensive testing framework based on pytest that allows testing GDB/GEF functionality through RPyC (Remote Python Call).

```mermaid
graph TD
    A["GEF Testing System"] --> B["Unit Tests"]
    B --> C["RemoteGefUnitTestGeneric class"]
    C --> D["Test cases for commands"]
    C --> E["Architecture-specific tests"]
    C --> F["Memory analysis tests"]
    
    A --> G["CI Pipeline"]
    G --> H["GitHub Actions workflows"]
    H --> I["validate.yml - formatting checks"]
    H --> J["coverage.yml - code coverage"]
    
    C --> K["RPyC connection to GDB/GEF"]
    K --> L["self._gdb interface"]
    K --> M["self._gef interface"]
```

### Running Tests

To run the test suite:

```bash
cd /root/of/gef
python3 -m pytest -v -k "not benchmark" tests
```

### Writing Tests

When adding new code, create a test module in the `tests/` directory. For example, for a new command, create `/root/of/gef/tests/commands/my_new_command.py`.

Test classes must inherit from `RemoteGefUnitTestGeneric`, which provides:
- `self._gdb`: Interface to GDB
- `self._gef`: Interface to GEF
- `self._conn.root`: Root RPyC connection

Example test structure:

```python
from tests.utils import RemoteGefUnitTestGeneric

class MyCommandCommand(RemoteGefUnitTestGeneric):
    def test_cmd_my_command(self):
        # Test non-running session behavior
        output = self._gdb.execute("my-command", to_string=True)
        assert "Session is not running" in output
        
        # Test running session behavior
        self._gdb.execute("start")
        output = self._gdb.execute("my-command", to_string=True)
        assert "Expected output" in output
```

Sources: [docs/testing.md:1-134](), [.github/workflows/coverage.yml:1-64]()

## Documentation Requirements

When adding new features or commands, you must update the documentation accordingly. Documentation is written in Markdown and located in the `docs/` directory.

### Command Documentation

For new commands, document:
1. Purpose of the command
2. Usage syntax
3. Examples
4. Available options/flags

### API Documentation

When adding new API functions or classes, ensure they are properly documented with:
1. Function/class purpose
2. Parameters
3. Return values
4. Examples

The documentation is automatically built and published to GitHub Pages using the `generate-docs.yml` workflow.

Sources: [.github/workflows/generate-docs.yml:1-37]()

## Pull Request Process

The PR process ensures code quality and consistency. The diagram below illustrates the PR review workflow:

```mermaid
graph TD
    A["Submit PR"] --> B["Automated CI Checks"]
    B --> C["pre-commit checks"]
    B --> D["Unit tests"]
    B --> E["Coverage report"]
    
    F["Code Review"] --> G["Review PR template"]
    F --> H["Technical review"]
    
    B --> F
    
    F --> I{"Approved?"}
    I -->|"Yes"| J["Merge PR"]
    I -->|"No"| K["Address Feedback"]
    K --> B
```

### Pull Request Requirements

When submitting a PR, ensure:

1. Your PR follows the template in [.github/PULL_REQUEST_TEMPLATE.md]()
2. All CI checks pass (pre-commit, tests, coverage)
3. Your code follows GEF's coding style
4. Documentation is updated if necessary
5. Adequate tests are added for new code

The PR review will check these requirements and may request changes before merging.

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-22](), [.github/CONTRIBUTING.md:11-27]()

## Issue Reporting

### Bug Reports

When reporting bugs, use the bug report template and provide:
1. GEF and GDB versions
2. Operating system information
3. Detailed reproduction steps
4. Expected vs. actual behavior
5. If possible, a minimal test case

### Feature Requests

For feature requests, use the feature request template and provide:
1. A clear problem statement
2. Implementation ideas
3. Alternatives considered

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:1-90](), [.github/ISSUE_TEMPLATE/feature_request.yaml:1-51]()

## Deprecated Commands and Features

GEF occasionally moves or removes commands to keep the codebase manageable. If you're contributing to restore or enhance a command, first check if it was moved to [GEF-Extras](https://github.com/hugsy/gef-extras).

For a list of deprecated commands and where they moved, see the [Deprecated Commands documentation](#7).

Sources: [docs/deprecated.md:1-24]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/generate-docs.yml](.github/workflows/generate-docs.yml)
- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [docs/screenshots.md](docs/screenshots.md)
- [docs/testing.md](docs/testing.md)
- [mkdocs.yml](mkdocs.yml)

</details>



## Purpose and Scope

This document explains how GEF's documentation is structured, generated, and deployed. It covers the MkDocs-based documentation framework, automated generation workflows for API documentation, settings documentation, and coverage reports, and the GitHub Pages deployment process. 

For information about testing GEF, see [Testing Infrastructure](#7). For details on the development workflow including pre-commit hooks and CI/CD, see [Development Workflow](#8).

---

## Documentation Architecture Overview

GEF's documentation system is built on MkDocs with the Material theme and uses automated generation scripts to keep documentation synchronized with code. The system consists of three main components: static documentation written in Markdown, dynamically generated documentation (API docs, settings, coverage), and a GitHub Actions-based deployment pipeline.

**Documentation System Architecture**

```mermaid
graph TB
    subgraph "Static Documentation"
        MKDOCS["mkdocs.yml<br/>Site Configuration"]
        MANUAL["Manual Documentation<br/>docs/*.md"]
        COMMANDS["Command Documentation<br/>docs/commands/*.md"]
        FUNCTIONS["Function Documentation<br/>docs/functions/*.md"]
    end
    
    subgraph "Generated Documentation"
        API_GEN["generate-api-docs.sh<br/>Uses lazydocs"]
        SETTINGS_GEN["generate-settings-docs.sh"]
        COVERAGE_GEN["generate-coverage-docs.sh<br/>pytest coverage HTML"]
        
        API_OUT["docs/api/gef.md"]
        SETTINGS_OUT["docs/settings.md"]
        COVERAGE_OUT["docs/coverage/"]
        
        API_GEN --> API_OUT
        SETTINGS_GEN --> SETTINGS_OUT
        COVERAGE_GEN --> COVERAGE_OUT
    end
    
    subgraph "Deployment Pipeline"
        WORKFLOW["generate-docs.yml<br/>GitHub Actions"]
        MKDOCS_BUILD["mkdocs gh-deploy"]
        GHPAGES["GitHub Pages<br/>hugsy.github.io/gef"]
        
        WORKFLOW --> API_GEN
        WORKFLOW --> SETTINGS_GEN
        WORKFLOW --> COVERAGE_GEN
        WORKFLOW --> MKDOCS_BUILD
        MKDOCS_BUILD --> GHPAGES
    end
    
    MKDOCS --> MKDOCS_BUILD
    MANUAL --> MKDOCS_BUILD
    COMMANDS --> MKDOCS_BUILD
    FUNCTIONS --> MKDOCS_BUILD
    API_OUT --> MKDOCS_BUILD
    SETTINGS_OUT --> MKDOCS_BUILD
    COVERAGE_OUT --> GHPAGES
    
    SOURCE["gef.py<br/>Source Code"] -.->|analyzed by| API_GEN
    SOURCE -.->|analyzed by| SETTINGS_GEN
    TESTS["pytest tests"] -.->|generates| COVERAGE_GEN
```

Sources: [mkdocs.yml:1-84](), [.github/workflows/generate-docs.yml:1-37]()

---

## Documentation Structure

The documentation is organized into a hierarchical navigation structure defined in `mkdocs.yml`. The site uses the Material theme with instant navigation and tabbed navigation features enabled.

**Navigation Hierarchy**

| Section | Purpose | File Pattern |
|---------|---------|--------------|
| **Home** | Introduction and overview | `index.md` |
| **Showroom** | Visual demonstrations of features | `screenshots.md` |
| **Setup** | Installation, configuration, compatibility | `install.md`, `config.md`, `compat.md` |
| **FAQ** | Frequently asked questions | `faq.md` |
| **Hacking GEF** | Developer documentation | `testing.md`, `api.md`, `debugging.md` |
| **Commands** | Individual command documentation (50+ commands) | `commands/*.md` |
| **Functions** | GEF convenience functions | `functions/*.md` |
| **GEF-Extras** | External link to community extensions | External |
| **Deprecated** | Deprecated features | `deprecated.md` |

Sources: [mkdocs.yml:12-84]()

### Command Documentation Organization

The Commands section contains documentation for all 50+ GEF commands, organized alphabetically. Each command has its own Markdown file following a consistent structure.

**Command Documentation Files**

```mermaid
graph LR
    CMDS["Commands Section"]
    
    subgraph "Memory Analysis"
        HEXDUMP["hexdump.md"]
        DEREFERENCE["dereference.md"]
        VMMAP["vmmap.md"]
        SCAN["scan.md"]
        SEARCH["search-pattern.md"]
    end
    
    subgraph "Binary Analysis"
        CHECKSEC["checksec.md"]
        ELFINFO["elf-info.md"]
        GOT["got.md"]
        FUNCTIONS["functions.md"]
    end
    
    subgraph "Heap Analysis"
        HEAP["heap.md"]
        HEAPHELPER["heap-analysis-helper.md"]
    end
    
    subgraph "Security"
        CANARY["canary.md"]
        ASLR["aslr.md"]
        PIE["pie.md"]
    end
    
    subgraph "UI Customization"
        CONTEXT["context.md"]
        THEME["theme.md"]
        HIGHLIGHT["highlight.md"]
        PCUSTOM["pcustom.md"]
    end
    
    CMDS --> HEXDUMP
    CMDS --> DEREFERENCE
    CMDS --> VMMAP
    CMDS --> CHECKSEC
    CMDS --> HEAP
    CMDS --> CANARY
    CMDS --> CONTEXT
```

Sources: [mkdocs.yml:26-75]()

### Static vs. Generated Documentation

GEF documentation consists of both manually written and automatically generated content:

**Static Documentation** (manually maintained):
- User-facing guides (`install.md`, `config.md`, `faq.md`)
- Command reference pages (`commands/*.md`)
- Tutorial content (`testing.md`, `debugging.md`)
- Feature demonstrations (`screenshots.md`)

**Generated Documentation** (automatically created):
- API reference (`api/gef.md`) - extracted from Python docstrings
- Settings reference (`settings.md`) - enumerated from GEF configuration
- Coverage reports (`coverage/`) - generated from pytest runs

Sources: [.github/workflows/generate-docs.yml:26-31]()

---

## Documentation Generation System

### API Documentation Generation

The API documentation is generated using the `lazydocs` tool, which extracts docstrings from Python source code and converts them to Markdown.

**API Generation Process**

```mermaid
flowchart TD
    START["generate-api-docs.sh"]
    SOURCE["gef.py<br/>Source Code"]
    LAZYDOCS["lazydocs tool"]
    APIMD["docs/api/gef.md"]
    
    START --> SOURCE
    SOURCE --> LAZYDOCS
    LAZYDOCS --> APIMD
    
    DOCSTRINGS["Python Docstrings<br/>Classes, Functions, Methods"] -.->|extracted from| SOURCE
    SIGNATURES["Function Signatures<br/>Parameters, Return Types"] -.->|extracted from| SOURCE
```

The script is invoked during the documentation generation workflow:

```bash
bash scripts/generate-api-docs.sh
```

Sources: [.github/workflows/generate-docs.yml:29]()

### Settings Documentation Generation

Settings documentation is generated by enumerating all GEF configuration options and their metadata.

**Settings Generation Process**

```mermaid
flowchart TD
    START["generate-settings-docs.sh"]
    GDBINIT["~/.gdbinit<br/>source gef.py"]
    GEF_CONFIG["GEF Configuration System"]
    SETTINGSMD["docs/settings.md"]
    
    START --> GDBINIT
    GDBINIT --> GEF_CONFIG
    GEF_CONFIG --> SETTINGSMD
    
    CONFIG_KEYS["Configuration Keys"] -.->|enumerated| GEF_CONFIG
    DEFAULTS["Default Values"] -.->|extracted| GEF_CONFIG
    DESCRIPTIONS["Descriptions"] -.->|extracted| GEF_CONFIG
```

The script sources `gef.py` into a GDB session and queries the configuration system to generate comprehensive settings documentation.

Sources: [.github/workflows/generate-docs.yml:30]()

### Coverage Documentation Generation

Code coverage documentation is generated by running pytest with coverage enabled and producing HTML reports.

**Coverage Generation Workflow**

```mermaid
flowchart TD
    START["generate-coverage-docs.sh"]
    PYTEST["pytest<br/>--cov=. --cov-report=html"]
    TESTS["tests/*"]
    GEFPY["gef.py"]
    COVERAGE_HTML["docs/coverage/gef_py.html"]
    
    START --> PYTEST
    TESTS --> PYTEST
    PYTEST --> GEFPY
    PYTEST --> COVERAGE_HTML
    
    LINE_COV["Line Coverage<br/>pc_cov percentage"] -.->|calculated| COVERAGE_HTML
    BRANCH_COV["Branch Coverage"] -.->|calculated| COVERAGE_HTML
    UNCOVERED["Uncovered Lines"] -.->|highlighted| COVERAGE_HTML
```

The coverage generation script is also used by the CI pipeline to compare coverage between the main branch and pull requests.

Sources: [.github/workflows/generate-docs.yml:31](), [.github/workflows/coverage.yml:39]()

---

## GitHub Actions Workflow Integration

### Documentation Deployment Workflow

The `generate-docs.yml` workflow automatically rebuilds and deploys documentation when changes are pushed to the main branch.

**Deployment Workflow Steps**

| Step | Action | Command/Tool |
|------|--------|-------------|
| 1. Checkout | Clone repository | `actions/checkout@v3` |
| 2. Install Prerequisites | Install GDB, Python packages | `apt install`, `pip install` |
| 3. Configure GDB | Create `.gdbinit` to source `gef.py` | `echo "source $(pwd)/gef.py" > ~/.gdbinit` |
| 4. Generate API Docs | Extract docstrings | `bash scripts/generate-api-docs.sh` |
| 5. Generate Settings Docs | Enumerate configurations | `bash scripts/generate-settings-docs.sh` |
| 6. Generate Coverage Docs | Run pytest with coverage | `bash scripts/generate-coverage-docs.sh` |
| 7. Build & Deploy | Build site and push to `gh-pages` | `mkdocs gh-deploy --force` |

Sources: [.github/workflows/generate-docs.yml:15-36]()

**Trigger Conditions**

The workflow runs on:
- Push events to the `main` branch
- Manual workflow dispatch via GitHub UI

```yaml
on:
  workflow_dispatch:
  push:
    branches:
      - main
```

Sources: [.github/workflows/generate-docs.yml:3-9]()

### Coverage Reporting Workflow

The `coverage.yml` workflow runs on pull requests and posts coverage comparison comments.

**Coverage Workflow Process**

```mermaid
flowchart TD
    PR["Pull Request<br/>opened or synchronize"]
    CHECKOUT["Checkout PR Code"]
    SETUP["Install Dependencies<br/>gdb-multiarch, pytest"]
    
    FETCH_CURRENT["Fetch Current Coverage<br/>from hugsy.github.io/gef"]
    RUN_COVERAGE["Run pytest with Coverage<br/>generate-coverage-docs.sh"]
    CALCULATE["Calculate Coverage Diff<br/>new_score - current_score"]
    
    POST["Post PR Comment<br/>actions/github-script@v7"]
    
    PR --> CHECKOUT
    CHECKOUT --> SETUP
    SETUP --> FETCH_CURRENT
    SETUP --> RUN_COVERAGE
    FETCH_CURRENT --> CALCULATE
    RUN_COVERAGE --> CALCULATE
    CALCULATE --> POST
    
    COMMENT["Coverage Update Comment<br/>Old Score | New Score | Diff"] -.->|created| POST
```

**Coverage Comment Format**

The workflow extracts coverage percentages and posts a formatted comment:

```markdown
## 🤖 Coverage update for {commit_sha} {status_emoji}

|        | Old | New |
|--------|-----|-----|
| Commit | {base_sha} | {head_sha} |
| Score  | {old_score}% | {new_score}% ({diff}) |
```

Sources: [.github/workflows/coverage.yml:38-44](), [.github/workflows/coverage.yml:53-59]()

### Documentation Validation

The `validate.yml` workflow checks documentation quality on pull requests.

**Validation Checks**

| Check Type | Tool | Purpose |
|------------|------|---------|
| **Link Validation** | `lychee-action@v2.0.2` | Verify all URLs in documentation are accessible |
| **Pre-commit Hooks** | `pre-commit/action@v3.0.1` | Ensure code formatting consistency |

The link checker specifically targets Markdown files:

```yaml
args: --exclude-mail --accept=401 --no-progress 'docs/**/*.md'
```

Sources: [.github/workflows/validate.yml:19-33]()

---

## MkDocs Configuration

### Theme and Features

GEF uses the Material theme for MkDocs with specific features enabled to improve user experience:

**Theme Configuration**

```yaml
theme:
  name: material
  font:
    text: Roboto
    code: Roboto Mono
  features:
    - navigation.instant  # Single-page application behavior
    - navigation.tabs     # Top-level sections as tabs
```

**Enabled Features:**
- **navigation.instant**: Provides instant loading without full page reloads
- **navigation.tabs**: Displays top-level navigation items as horizontal tabs

Sources: [mkdocs.yml:2-9]()

### Site Configuration

The site is configured with a clear name and comprehensive navigation:

```yaml
site_name: GEF - GDB Enhanced Features documentation
```

The navigation structure is explicitly defined rather than auto-generated, ensuring a logical organization that guides users from installation through command reference to advanced topics.

Sources: [mkdocs.yml:1](), [mkdocs.yml:12-84]()

---

## Documentation Maintenance Workflow

### For Contributors

When contributing to GEF, documentation updates follow this workflow:

**Documentation Update Process**

```mermaid
flowchart LR
    CODE["Code Changes<br/>gef.py"]
    DOCSTRINGS["Update Docstrings<br/>if API changes"]
    MANUAL["Update Manual Docs<br/>if commands change"]
    PR["Submit Pull Request"]
    
    VALIDATE["validate.yml<br/>Link checking"]
    COVERAGE["coverage.yml<br/>Coverage comparison"]
    
    MERGE["Merge to main"]
    AUTO_DEPLOY["generate-docs.yml<br/>Auto-regenerate & deploy"]
    GHPAGES["GitHub Pages<br/>Updated"]
    
    CODE --> DOCSTRINGS
    CODE --> MANUAL
    DOCSTRINGS --> PR
    MANUAL --> PR
    
    PR --> VALIDATE
    PR --> COVERAGE
    
    PR --> MERGE
    MERGE --> AUTO_DEPLOY
    AUTO_DEPLOY --> GHPAGES
```

**Key Points:**
1. API changes require docstring updates (extracted by `lazydocs`)
2. Command changes require manual documentation updates in `docs/commands/`
3. Pull requests are validated for broken links
4. Coverage reports are automatically posted to PRs
5. Documentation is automatically regenerated and deployed on merge to main

Sources: [.github/workflows/generate-docs.yml:7-9](), [.github/workflows/validate.yml:3-6]()

### Local Documentation Testing

Developers can build and preview documentation locally using MkDocs:

```bash
# Install documentation dependencies
python3 -m pip install --requirement docs/requirements.txt

# Build and serve locally
mkdocs serve
```

This starts a local server (typically at `http://127.0.0.1:8000/`) with live reloading for documentation changes.

Sources: [.github/workflows/generate-docs.yml:24]()

---

## Documentation Dependencies

### Required Packages

Documentation generation requires several Python packages defined in `docs/requirements.txt`:

**Package Categories:**

| Package | Purpose |
|---------|---------|
| `mkdocs` | Static site generator |
| `mkdocs-material` | Material theme for MkDocs |
| `lazydocs` | API documentation extraction |
| `pytest` | Test execution for coverage |
| `pytest-cov` | Coverage report generation |

Sources: [.github/workflows/generate-docs.yml:24-25]()

### System Dependencies

The documentation generation workflow requires:

**System-Level Dependencies:**

```bash
gdb-multiarch     # Multi-architecture GDB support
python3           # Python runtime
python3-dev       # Python development headers
git               # Version control
cmake             # Build tool for some dependencies
gcc g++           # Compilers
pkg-config        # Package configuration
libglib2.0-dev    # GLib development files
gdbserver         # Remote debugging server
qemu-user         # QEMU user-mode emulation
```

These dependencies ensure that documentation can be generated in a CI environment that matches the GEF runtime environment.

Sources: [.github/workflows/generate-docs.yml:20-22]()

---

## External Documentation Links

The MkDocs configuration includes links to external resources that are part of the broader GEF ecosystem:

**External Links in Navigation:**

| Link | Target | Purpose |
|------|--------|---------|
| `GEF-Extras` | `https://hugsy.github.io/gef-extras/` | Community extension repository documentation |
| `Coverage` | `https://hugsy.github.io/gef/coverage/` | Live code coverage reports |

These external links are integrated into the navigation hierarchy but point to separately maintained resources.

Sources: [mkdocs.yml:25](), [mkdocs.yml:82]()

---

# Page: Documentation Structure

# Documentation Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/screenshots.md](docs/screenshots.md)
- [mkdocs.yml](mkdocs.yml)

</details>



## Purpose and Scope

This document describes the organization and structure of GEF's documentation system. It covers the MkDocs-based documentation hierarchy, the navigation structure defined in `mkdocs.yml`, and the organization of documentation pages across different sections. For information about building and deploying documentation, see [Building & Deploying Documentation](#9.2).

## Overview

GEF's documentation is built using MkDocs with the Material theme. The entire documentation structure is defined in `mkdocs.yml`, which specifies the site configuration, navigation hierarchy, and theme settings. Documentation files are stored in the `docs/` directory and are written in Markdown format.

**Sources:** [mkdocs.yml:1-84]()

## MkDocs Configuration

The root configuration file `mkdocs.yml` defines the site metadata and theme configuration:

```yaml
site_name: GEF - GDB Enhanced Features documentation
theme:
  name: material
  font:
    text: Roboto
    code: Roboto Mono
  features:
    - navigation.instant
    - navigation.tabs
```

The Material theme provides a responsive, modern interface with instant navigation and tabbed browsing capabilities. The `navigation.instant` feature enables single-page application behavior, while `navigation.tabs` displays top-level sections as tabs in the header.

**Sources:** [mkdocs.yml:1-10]()

## Documentation Navigation Hierarchy

The documentation is organized into a hierarchical structure with eight top-level sections. The following diagram illustrates the complete navigation tree:

### Documentation Navigation Tree

```mermaid
graph TB
    ROOT["GEF Documentation Root"]
    
    HOME["Home<br/>(index.md)"]
    SHOWROOM["Showroom<br/>(screenshots.md)"]
    SETUP["Setup Section"]
    FAQ["FAQ<br/>(faq.md)"]
    HACKING["Hacking GEF Section"]
    COMMANDS["Commands Section"]
    FUNCTIONS["Functions Section"]
    EXTRAS["GEF-Extras<br/>(external link)"]
    DEPRECATED["Deprecated<br/>(deprecated.md)"]
    
    ROOT --> HOME
    ROOT --> SHOWROOM
    ROOT --> SETUP
    ROOT --> FAQ
    ROOT --> HACKING
    ROOT --> COMMANDS
    ROOT --> FUNCTIONS
    ROOT --> EXTRAS
    ROOT --> DEPRECATED
    
    SETUP --> INSTALL["Installation<br/>(install.md)"]
    SETUP --> CONFIG["Configuration<br/>(config.md)"]
    SETUP --> COMPAT["Compatibility<br/>(compat.md)"]
    
    HACKING --> TESTING["Testing<br/>(testing.md)"]
    HACKING --> API["Write extensions<br/>(api.md)"]
    HACKING --> API_REF["API Reference<br/>(api/gef.md)"]
    HACKING --> DEBUGGING["Debugging<br/>(debugging.md)"]
    HACKING --> COVERAGE["Coverage<br/>(external link)"]
    
    COMMANDS --> CMD_ALIASES["aliases"]
    COMMANDS --> CMD_ARCH["arch"]
    COMMANDS --> CMD_CONTEXT["context"]
    COMMANDS --> CMD_HEAP["heap"]
    COMMANDS --> CMD_VMMAP["vmmap"]
    COMMANDS --> CMD_MORE["... 45+ more commands"]
    
    FUNCTIONS --> FN_BASE["base<br/>(functions/base.md)"]
    FUNCTIONS --> FN_BSS["bss<br/>(functions/bss.md)"]
    FUNCTIONS --> FN_GOT["got<br/>(functions/got.md)"]
    FUNCTIONS --> FN_HEAP["heap<br/>(functions/heap.md)"]
    FUNCTIONS --> FN_STACK["stack<br/>(functions/stack.md)"]
```

**Sources:** [mkdocs.yml:12-84]()

## Top-Level Sections

The documentation is organized into eight primary sections, each serving a distinct purpose:

| Section | Purpose | Key Pages |
|---------|---------|-----------|
| **Home** | Introduction and overview of GEF | `index.md` |
| **Showroom** | Visual demonstrations of features | `screenshots.md` |
| **Setup** | Installation and configuration guides | `install.md`, `config.md`, `compat.md` |
| **FAQ** | Frequently asked questions | `faq.md` |
| **Hacking GEF** | Developer documentation | `testing.md`, `api.md`, `api/gef.md`, `debugging.md` |
| **Commands** | Reference for 50+ GEF commands | `commands/*.md` (50+ files) |
| **Functions** | Reference for GEF convenience functions | `functions/*.md` (5 files) |
| **GEF-Extras** | External link to community extensions | External URL |

**Sources:** [mkdocs.yml:12-84]()

### Home and Showroom

The Home section (`index.md`) provides the landing page and introduction to GEF. The Showroom section (`screenshots.md`) contains visual demonstrations of GEF's capabilities across different architectures and features.

The Showroom page demonstrates:
- Multi-architecture support (x86, ARM, AARCH64, MIPS, PowerPC, SPARC)
- Key features with screenshots (hexdump, dereferencing, heap analysis, ELF information, etc.)

**Sources:** [mkdocs.yml:13-14](), [docs/screenshots.md:1-76]()

### Setup Section

The Setup section contains three pages focused on getting GEF operational:

```mermaid
graph LR
    SETUP["Setup Section"]
    
    INSTALL["install.md<br/>Installation instructions"]
    CONFIG["config.md<br/>Configuration options"]
    COMPAT["compat.md<br/>Version compatibility"]
    
    SETUP --> INSTALL
    SETUP --> CONFIG
    SETUP --> COMPAT
```

These pages guide users through the installation process, explain configuration settings, and document version compatibility requirements for GDB and Python.

**Sources:** [mkdocs.yml:15-18]()

### Hacking GEF Section

The Hacking GEF section contains developer-focused documentation for extending and contributing to GEF:

```mermaid
graph TB
    HACKING["Hacking GEF Section"]
    
    TESTING["testing.md<br/>Test infrastructure"]
    API["api.md<br/>Extension guide"]
    API_REF["api/gef.md<br/>Auto-generated API docs"]
    DEBUGGING["debugging.md<br/>Debugging GEF itself"]
    COVERAGE["External: Coverage reports<br/>hugsy.github.io/gef/coverage/"]
    
    HACKING --> TESTING
    HACKING --> API
    HACKING --> API_REF
    HACKING --> DEBUGGING
    HACKING --> COVERAGE
```

The API reference at `api/gef.md` is auto-generated from the source code (covered in [Building & Deploying Documentation](#9.2)).

**Sources:** [mkdocs.yml:20-25]()

## Commands Section

The Commands section is the largest part of the documentation, containing individual reference pages for each of GEF's 50+ commands. Each command has its own Markdown file in the `docs/commands/` directory.

### Commands Organization

The commands are listed alphabetically in the navigation:

| Command Category | Example Commands | File Pattern |
|------------------|------------------|--------------|
| Context & Display | `context`, `registers`, `dereference` | `commands/context.md` |
| Heap Analysis | `heap`, `heap-analysis-helper` | `commands/heap.md` |
| Memory Operations | `hexdump`, `vmmap`, `scan`, `search-pattern` | `commands/hexdump.md` |
| Binary Analysis | `checksec`, `elf-info`, `got`, `functions` | `commands/checksec.md` |
| Security Checks | `aslr`, `canary`, `pie` | `commands/aslr.md` |
| Execution Control | `entry-break`, `stepover`, `skipi`, `trace-run` | `commands/entry-break.md` |
| Remote Debugging | `gef-remote` | `commands/gef-remote.md` |
| Customization | `theme`, `highlight`, `pcustom` | `commands/theme.md` |

### Complete Command List

The following diagram shows the comprehensive command documentation structure:

```mermaid
graph TB
    COMMANDS["Commands Section"]
    
    subgraph "Core Commands"
        CMD_GEF["gef.md"]
        CMD_HELP["help.md"]
        CMD_CONFIG["config.md"]
        CMD_VERSION["version.md"]
    end
    
    subgraph "Context & Display"
        CMD_CONTEXT["context.md"]
        CMD_REGISTERS["registers.md"]
        CMD_DEREFERENCE["dereference.md"]
        CMD_THEME["theme.md"]
    end
    
    subgraph "Memory Analysis"
        CMD_HEXDUMP["hexdump.md"]
        CMD_VMMAP["vmmap.md"]
        CMD_XINFO["xinfo.md"]
        CMD_SEARCH["search-pattern.md"]
        CMD_SCAN["scan.md"]
        CMD_MEMORY["memory.md"]
    end
    
    subgraph "Heap Commands"
        CMD_HEAP["heap.md"]
        CMD_HEAP_HELPER["heap-analysis-helper.md"]
    end
    
    subgraph "Binary Analysis"
        CMD_CHECKSEC["checksec.md"]
        CMD_ELF["elf-info.md"]
        CMD_GOT["got.md"]
        CMD_FUNCTIONS["functions.md"]
    end
    
    subgraph "Security"
        CMD_ASLR["aslr.md"]
        CMD_CANARY["canary.md"]
        CMD_PIE["pie.md"]
    end
    
    subgraph "Execution Control"
        CMD_ENTRY["entry-break.md"]
        CMD_STEPOVER["stepover.md"]
        CMD_SKIPI["skipi.md"]
        CMD_TRACE["trace-run.md"]
        CMD_STUB["stub.md"]
    end
    
    COMMANDS --> CMD_GEF
    COMMANDS --> CMD_CONTEXT
    COMMANDS --> CMD_HEXDUMP
    COMMANDS --> CMD_HEAP
    COMMANDS --> CMD_CHECKSEC
    COMMANDS --> CMD_ASLR
    COMMANDS --> CMD_ENTRY
```

The navigation in `mkdocs.yml` lists all 50+ commands alphabetically from line 26 through line 75.

**Sources:** [mkdocs.yml:26-75]()

## Functions Section

The Functions section documents five convenience functions that GEF provides for use within GDB:

| Function | File | Purpose |
|----------|------|---------|
| `$base()` | `functions/base.md` | Returns base address of binary or library |
| `$bss()` | `functions/bss.md` | Returns BSS section address |
| `$got()` | `functions/got.md` | Returns GOT section address |
| `$heap()` | `functions/heap.md` | Returns heap base address |
| `$stack()` | `functions/stack.md` | Returns stack pointer |

These functions can be used directly in GDB expressions and commands to simplify common operations.

**Sources:** [mkdocs.yml:76-81]()

## File Organization

The documentation files are organized in the repository as follows:

```mermaid
graph TB
    ROOT["Repository Root"]
    
    MKDOCS["mkdocs.yml<br/>Configuration file"]
    DOCS_DIR["docs/<br/>Documentation directory"]
    
    ROOT --> MKDOCS
    ROOT --> DOCS_DIR
    
    DOCS_DIR --> INDEX["index.md"]
    DOCS_DIR --> SCREENSHOTS["screenshots.md"]
    DOCS_DIR --> FAQ["faq.md"]
    DOCS_DIR --> DEPRECATED["deprecated.md"]
    
    DOCS_DIR --> INSTALL["install.md"]
    DOCS_DIR --> CONFIG["config.md"]
    DOCS_DIR --> COMPAT["compat.md"]
    
    DOCS_DIR --> TESTING["testing.md"]
    DOCS_DIR --> API["api.md"]
    DOCS_DIR --> DEBUGGING["debugging.md"]
    
    DOCS_DIR --> COMMANDS_DIR["commands/<br/>50+ command docs"]
    DOCS_DIR --> FUNCTIONS_DIR["functions/<br/>5 function docs"]
    DOCS_DIR --> API_DIR["api/<br/>Auto-generated API"]
    
    COMMANDS_DIR --> CMD_FILES["aliases.md<br/>arch.md<br/>context.md<br/>heap.md<br/>..."]
    FUNCTIONS_DIR --> FN_FILES["base.md<br/>bss.md<br/>got.md<br/>heap.md<br/>stack.md"]
    API_DIR --> API_GEF["gef.md"]
```

### Directory Structure

| Directory | Contents | Generated |
|-----------|----------|-----------|
| `docs/` | Root documentation directory | Manual |
| `docs/commands/` | Individual command reference pages | Manual |
| `docs/functions/` | Function reference pages | Manual |
| `docs/api/` | Auto-generated API documentation | Automatic |

The `docs/api/` directory contains automatically generated documentation extracted from the source code's docstrings. This generation process is covered in [Building & Deploying Documentation](#9.2).

**Sources:** [mkdocs.yml:23](), [mkdocs.yml:26-81]()

## External Links

The documentation includes two external links in the navigation:

1. **Coverage Reports** (`https://hugsy.github.io/gef/coverage/`): Links to HTML coverage reports generated by pytest
2. **GEF-Extras** (`https://hugsy.github.io/gef-extras/`): Links to the separate documentation site for community extensions

These external resources are maintained separately but integrated into the main documentation navigation for user convenience.

**Sources:** [mkdocs.yml:25](), [mkdocs.yml:82]()

## Documentation Page Structure

Individual documentation pages follow consistent formatting patterns:

### Command Documentation Pattern

Each command documentation page typically includes:
- Command name and brief description
- Syntax and usage examples
- Available options and arguments
- Screenshots or output examples
- Related commands or functions

### Showroom Page Structure

The `screenshots.md` page demonstrates this pattern with organized sections:

```mermaid
graph TB
    SHOWROOM["screenshots.md"]
    
    INTRO["Introduction<br/>Multi-architecture support"]
    FEATURES["Features Section"]
    
    SHOWROOM --> INTRO
    SHOWROOM --> FEATURES
    
    FEATURES --> HEXDUMP["Embedded hexdump view"]
    FEATURES --> DEREF["Dereferencing data"]
    FEATURES --> HEAP["Heap analysis"]
    FEATURES --> ELF["ELF information"]
    FEATURES --> FMTSTR["String detection"]
    FEATURES --> EMU["Code emulation"]
    FEATURES --> VMMAP["Memory layout"]
    FEATURES --> CUSTOM["Custom structures"]
    FEATURES --> HIGHLIGHT["Highlighting"]
```

Each feature section includes descriptive text and embedded screenshot images hosted externally.

**Sources:** [docs/screenshots.md:1-76]()

## Navigation Integration

The navigation structure defined in `mkdocs.yml` creates a unified browsing experience:

### Navigation Features

| Feature | Implementation | Benefit |
|---------|---------------|---------|
| **Hierarchical Sections** | Nested YAML lists | Logical grouping of related pages |
| **Alphabetical Ordering** | Commands listed A-Z | Easy lookup of specific commands |
| **External Links** | Direct URLs in nav | Seamless integration with external resources |
| **Navigation Tabs** | Material theme feature | Quick top-level section access |
| **Instant Navigation** | SPA-style loading | Fast page transitions |

The tab navigation groups the eight top-level sections for quick access, while the sidebar provides detailed navigation within each section.

**Sources:** [mkdocs.yml:7-9](), [mkdocs.yml:12-84]()

## Summary

GEF's documentation structure is organized around a clear hierarchy:
- **Top Level**: 8 primary sections (Home, Showroom, Setup, FAQ, Hacking GEF, Commands, Functions, External)
- **Commands**: 50+ individual command reference pages in `docs/commands/`
- **Functions**: 5 convenience function pages in `docs/functions/`
- **API**: Auto-generated documentation in `docs/api/`

This structure separates user-facing documentation (Commands, Functions) from developer documentation (Hacking GEF section) while maintaining a consistent navigation experience through MkDocs. The configuration is entirely defined in `mkdocs.yml`, making it easy to maintain and extend.

---

# Page: Building & Deploying Documentation

# Building & Deploying Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/generate-docs.yml](.github/workflows/generate-docs.yml)
- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [docs/screenshots.md](docs/screenshots.md)
- [docs/testing.md](docs/testing.md)
- [mkdocs.yml](mkdocs.yml)

</details>



## Purpose and Scope

This page documents GEF's automated documentation build and deployment system, which uses MkDocs to generate static documentation and deploys it to GitHub Pages. It covers the MkDocs configuration structure, automated documentation generation scripts for API docs, settings docs, and coverage reports, and the CI/CD workflows that orchestrate the build and deployment process.

For information about the overall documentation structure and navigation, see [Documentation Structure](#9.1). For information about testing and coverage infrastructure, see [Testing Infrastructure](#7).

---

## Documentation Build System Architecture

GEF's documentation system is built on MkDocs with the Material theme and consists of three primary components: the MkDocs static site generator configuration, automated generation scripts that produce documentation from code, and GitHub Actions workflows that orchestrate the build and deployment.

### MkDocs Configuration

The documentation site is configured via `mkdocs.yml`, which defines the site theme, navigation structure, and build settings. The configuration uses the Material theme with features like instant navigation and tabs enabled.

**MkDocs Site Configuration:**

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Site Name | `GEF - GDB Enhanced Features documentation` | Display title |
| Theme | `material` | Modern, responsive theme |
| Font (Text) | `Roboto` | Body text font |
| Font (Code) | `Roboto Mono` | Monospace font for code |
| Features | `navigation.instant`, `navigation.tabs` | Enhanced navigation |

The navigation structure is organized into eight major sections with 50+ individual command documentation pages:

```mermaid
graph TB
    subgraph "MkDocs Site Structure"
        ROOT["mkdocs.yml<br/>Site Configuration"]
        
        subgraph "Top-Level Sections"
            HOME["Home: index.md"]
            SHOWROOM["Showroom: screenshots.md"]
            SETUP["Setup Section"]
            FAQ["FAQ: faq.md"]
            HACKING["Hacking GEF Section"]
            COMMANDS["Commands Section"]
            FUNCTIONS["Functions Section"]
            EXTRAS["GEF-Extras: External Link"]
            DEPRECATED["Deprecated: deprecated.md"]
        end
        
        subgraph "Setup Subsection"
            INSTALL["Installation: install.md"]
            CONFIG["Configuration: config.md"]
            COMPAT["Compatibility: compat.md"]
        end
        
        subgraph "Hacking Subsection"
            TESTING["Testing: testing.md"]
            API["Write extensions: api.md"]
            API_REF["API: api/gef.md"]
            DEBUGGING["Debugging: debugging.md"]
            COVERAGE["Coverage: External Link"]
        end
        
        subgraph "Commands Subsection (50+ pages)"
            CMD_ALIASES["aliases.md"]
            CMD_CONTEXT["context.md"]
            CMD_HEAP["heap.md"]
            CMD_CHECKSEC["checksec.md"]
            CMD_VMMAP["vmmap.md"]
            CMD_MORE["...45+ more command pages"]
        end
        
        subgraph "Functions Subsection"
            FUNC_BASE["base.md"]
            FUNC_BSS["bss.md"]
            FUNC_GOT["got.md"]
            FUNC_HEAP["heap.md"]
            FUNC_STACK["stack.md"]
        end
    end
    
    ROOT --> HOME
    ROOT --> SHOWROOM
    ROOT --> SETUP
    ROOT --> FAQ
    ROOT --> HACKING
    ROOT --> COMMANDS
    ROOT --> FUNCTIONS
    ROOT --> EXTRAS
    ROOT --> DEPRECATED
    
    SETUP --> INSTALL
    SETUP --> CONFIG
    SETUP --> COMPAT
    
    HACKING --> TESTING
    HACKING --> API
    HACKING --> API_REF
    HACKING --> DEBUGGING
    HACKING --> COVERAGE
    
    COMMANDS --> CMD_ALIASES
    COMMANDS --> CMD_CONTEXT
    COMMANDS --> CMD_HEAP
    COMMANDS --> CMD_CHECKSEC
    COMMANDS --> CMD_VMMAP
    COMMANDS --> CMD_MORE
    
    FUNCTIONS --> FUNC_BASE
    FUNCTIONS --> FUNC_BSS
    FUNCTIONS --> FUNC_GOT
    FUNCTIONS --> FUNC_HEAP
    FUNCTIONS --> FUNC_STACK
```

**Sources:** [mkdocs.yml:1-84]()

---

## Documentation Generation Scripts

GEF uses three automated scripts to generate documentation from code and test execution. These scripts are invoked during the CI/CD workflow to ensure documentation stays synchronized with code changes.

### Documentation Generation Flow

```mermaid
graph LR
    subgraph "Source Code"
        GEF_PY["gef.py<br/>Core module"]
        TEST_FILES["tests/<br/>Test modules"]
    end
    
    subgraph "Generation Scripts"
        API_SCRIPT["scripts/generate-api-docs.sh<br/>Uses lazydocs"]
        SETTINGS_SCRIPT["scripts/generate-settings-docs.sh<br/>Enumerates gef.config"]
        COVERAGE_SCRIPT["scripts/generate-coverage-docs.sh<br/>Runs pytest with coverage"]
    end
    
    subgraph "Generated Documentation"
        API_MD["docs/api/gef.md<br/>API reference"]
        SETTINGS_MD["docs/api/settings.md<br/>Configuration options"]
        COVERAGE_HTML["docs/coverage/<br/>HTML coverage report"]
    end
    
    subgraph "MkDocs Build"
        MKDOCS_BUILD["mkdocs build<br/>Static site generation"]
        SITE["site/<br/>Static HTML files"]
    end
    
    GEF_PY --> API_SCRIPT
    GEF_PY --> SETTINGS_SCRIPT
    GEF_PY --> COVERAGE_SCRIPT
    TEST_FILES --> COVERAGE_SCRIPT
    
    API_SCRIPT --> API_MD
    SETTINGS_SCRIPT --> SETTINGS_MD
    COVERAGE_SCRIPT --> COVERAGE_HTML
    
    API_MD --> MKDOCS_BUILD
    SETTINGS_MD --> MKDOCS_BUILD
    COVERAGE_HTML --> MKDOCS_BUILD
    
    MKDOCS_BUILD --> SITE
```

**Sources:** [.github/workflows/generate-docs.yml:26-31]()

### API Documentation Generation

The `scripts/generate-api-docs.sh` script generates API reference documentation from Python docstrings using `lazydocs`. This script parses `gef.py` and extracts class, function, and method documentation with their signatures and docstrings.

**API Generation Process:**

| Step | Action | Output |
|------|--------|--------|
| 1 | Parse `gef.py` with lazydocs | Extract docstrings and signatures |
| 2 | Generate Markdown files | Create `docs/api/gef.md` |
| 3 | Format cross-references | Link to other documentation pages |

The generated API documentation is referenced in the navigation structure at line 23 of `mkdocs.yml` as `API: api/gef.md`.

**Sources:** [.github/workflows/generate-docs.yml:29](), [mkdocs.yml:23]()

### Settings Documentation Generation

The `scripts/generate-settings-docs.sh` script enumerates all available GEF configuration options by introspecting the `gef.config` object at runtime. It generates a comprehensive reference of all settings with their types, default values, and descriptions.

**Sources:** [.github/workflows/generate-docs.yml:30]()

### Coverage Documentation Generation

The `scripts/generate-coverage-docs.sh` script executes the full pytest test suite with coverage tracking enabled, then generates an HTML coverage report. This report shows which lines of code are exercised by tests and calculates overall coverage percentages.

**Coverage Generation Workflow:**

```mermaid
graph TB
    SCRIPT["generate-coverage-docs.sh"]
    
    subgraph "pytest Execution"
        INSTALL_DEPS["Install tests/requirements.txt<br/>pytest, coverage, rpyc"]
        RUN_PYTEST["pytest --cov=gef<br/>--cov-report=html"]
        COLLECT["Collect coverage data<br/>.coverage file"]
    end
    
    subgraph "Coverage Report"
        HTML_REPORT["Generate HTML report<br/>docs/coverage/"]
        INDEX["docs/coverage/index.html"]
        GEF_PY_HTML["docs/coverage/gef_py.html<br/>Source code with line coverage"]
    end
    
    SCRIPT --> INSTALL_DEPS
    INSTALL_DEPS --> RUN_PYTEST
    RUN_PYTEST --> COLLECT
    COLLECT --> HTML_REPORT
    HTML_REPORT --> INDEX
    HTML_REPORT --> GEF_PY_HTML
```

The coverage report is linked in the navigation structure as an external URL at line 25 of `mkdocs.yml`: `Coverage: https://hugsy.github.io/gef/coverage/`.

**Sources:** [.github/workflows/generate-docs.yml:31](), [.github/workflows/coverage.yml:38-44](), [mkdocs.yml:25]()

---

## GitHub Actions Deployment Workflow

Documentation is automatically built and deployed to GitHub Pages through the `generate-docs.yml` workflow, which runs on every push to the `main` branch or can be manually triggered via `workflow_dispatch`.

### Deployment Workflow Structure

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push to main branch"]
        MANUAL["workflow_dispatch<br/>Manual trigger"]
    end
    
    subgraph "Workflow Steps"
        CHECKOUT["actions/checkout@v3<br/>Clone repository"]
        
        subgraph "Install Dependencies"
            INSTALL_SYS["apt install:<br/>gdb-multiarch, python3,<br/>gcc, cmake, qemu-user"]
            INSTALL_DOCS["pip install:<br/>docs/requirements.txt"]
            INSTALL_TESTS["pip install:<br/>tests/requirements.txt"]
        end
        
        subgraph "Generate Documentation"
            GDBINIT["echo source gef.py<br/>> ~/.gdbinit"]
            GEN_API["bash generate-api-docs.sh"]
            GEN_SETTINGS["bash generate-settings-docs.sh"]
            GEN_COVERAGE["bash generate-coverage-docs.sh"]
        end
        
        subgraph "Deploy to GitHub Pages"
            GIT_CONFIG["git config user.name/email"]
            MKDOCS_DEPLOY["mkdocs gh-deploy --force"]
            GHPAGES["gh-pages branch<br/>GitHub Pages site"]
        end
    end
    
    PUSH --> CHECKOUT
    MANUAL --> CHECKOUT
    
    CHECKOUT --> INSTALL_SYS
    INSTALL_SYS --> INSTALL_DOCS
    INSTALL_DOCS --> INSTALL_TESTS
    
    INSTALL_TESTS --> GDBINIT
    GDBINIT --> GEN_API
    GEN_API --> GEN_SETTINGS
    GEN_SETTINGS --> GEN_COVERAGE
    
    GEN_COVERAGE --> GIT_CONFIG
    GIT_CONFIG --> MKDOCS_DEPLOY
    MKDOCS_DEPLOY --> GHPAGES
```

**Sources:** [.github/workflows/generate-docs.yml:1-37]()

### Workflow Configuration

The workflow is defined at [.github/workflows/generate-docs.yml:1-37]() and executes the following stages:

**Stage 1: Environment Setup (Lines 16-25)**

The workflow installs system dependencies required for building and testing GEF:

- `gdb-multiarch`: Multi-architecture GDB for testing
- `python3`, `python3-dev`: Python runtime and headers
- `gcc`, `g++`, `cmake`: Build tools for test binaries
- `qemu-user`: User-mode emulation for architecture testing
- `gdbserver`: Remote debugging support

Python dependencies are installed from two requirements files:
- `docs/requirements.txt`: MkDocs and documentation tooling
- `tests/requirements.txt`: pytest, coverage, and testing utilities

**Stage 2: Documentation Generation (Lines 26-31)**

The workflow sources `gef.py` into a temporary `.gdbinit` file, then executes the three generation scripts sequentially:

1. `generate-api-docs.sh`: Creates `docs/api/gef.md`
2. `generate-settings-docs.sh`: Creates settings documentation
3. `generate-coverage-docs.sh`: Creates `docs/coverage/` HTML reports

**Stage 3: Deployment (Lines 32-36)**

After documentation generation completes, the workflow configures git credentials and executes `mkdocs gh-deploy --force`. This command:

1. Runs `mkdocs build` to generate static HTML in the `site/` directory
2. Commits the `site/` directory contents to the `gh-pages` branch
3. Force-pushes the `gh-pages` branch to GitHub
4. GitHub Pages automatically serves the updated site at `https://hugsy.github.io/gef/`

**Sources:** [.github/workflows/generate-docs.yml:32-36]()

---

## Coverage Reporting Integration

The `coverage.yml` workflow runs on pull requests and generates coverage reports with comparison metrics. This workflow provides automated feedback on test coverage changes introduced by pull requests.

### Coverage Workflow Process

```mermaid
graph TB
    subgraph "Trigger"
        PR_OPEN["Pull Request opened/synchronized"]
    end
    
    subgraph "Coverage Workflow Execution"
        CHECKOUT["Checkout PR branch"]
        SETUP["Install dependencies<br/>gdb-multiarch, python3, pytest"]
        
        subgraph "Coverage Calculation"
            GET_CURRENT["Fetch current coverage<br/>from hugsy.github.io/gef"]
            PARSE_CURRENT["Parse current score<br/>grep pc_cov | sed"]
            RUN_COVERAGE["bash generate-coverage-docs.sh<br/>Run pytest with coverage"]
            PARSE_NEW["Parse new score<br/>from docs/coverage/gef_py.html"]
            CALC_DIFF["Calculate score_diff<br/>new_score - current_score"]
        end
        
        subgraph "Report Generation"
            FORMAT_TABLE["Format comparison table:<br/>Old | New<br/>Commit SHA | Score %"]
            POST_COMMENT["GitHub API:<br/>issues.createComment<br/>with coverage table"]
        end
    end
    
    PR_OPEN --> CHECKOUT
    CHECKOUT --> SETUP
    SETUP --> GET_CURRENT
    GET_CURRENT --> PARSE_CURRENT
    PARSE_CURRENT --> RUN_COVERAGE
    RUN_COVERAGE --> PARSE_NEW
    PARSE_NEW --> CALC_DIFF
    CALC_DIFF --> FORMAT_TABLE
    FORMAT_TABLE --> POST_COMMENT
```

**Sources:** [.github/workflows/coverage.yml:1-65]()

### Coverage Comparison Logic

The coverage workflow extracts coverage percentages from HTML reports and performs comparison:

**Coverage Extraction (Lines 38-44):**

1. Fetch current coverage from deployed site: `curl https://hugsy.github.io/gef/coverage/gef_py.html`
2. Parse coverage percentage: `grep pc_cov | sed 's?.*<span class="pc_cov">\([^%]*\)%</span>?\1?g'`
3. Generate new coverage: `bash scripts/generate-coverage-docs.sh`
4. Parse new coverage from `docs/coverage/gef_py.html`
5. Calculate difference: `new_score - current_score`

**Comment Posting (Lines 46-64):**

The workflow uses the GitHub API via `actions/github-script@v7` to post a formatted comment to the pull request:

```
## 🤖 Coverage update for <commit-sha> 🟢/🔴

|        | Old | New |
|--------|-----|-----|
| Commit | <base-sha> | <head-sha> |
| Score  | <old>% | <new>% (<diff>) |
```

The emoji indicator (🟢 or 🔴) is determined by whether `score_diff >= 0`.

**Sources:** [.github/workflows/coverage.yml:46-64]()

---

## Documentation Validation

The `validate.yml` workflow ensures documentation quality through automated link checking. This workflow runs on all pull requests to the `main` branch.

### Validation Checks

| Check | Tool | Purpose |
|-------|------|---------|
| Link Validation | `lychee-action@v2.0.2` | Verify all URLs in markdown files are accessible |
| Scope | `docs/**/*.md` | All markdown files in documentation directory |
| Exclusions | `--exclude-mail`, `--accept=401`, GitHub search URLs | Skip email links and authenticated URLs |

The link checker configuration at [.github/workflows/validate.yml:28-33]() runs with `fail: false`, meaning broken links are reported but don't block PR merges.

**Sources:** [.github/workflows/validate.yml:19-33]()

---

## Local Documentation Development

To build and preview documentation locally during development, use the MkDocs development server:

**Local Build Commands:**

| Command | Purpose |
|---------|---------|
| `mkdocs serve` | Start development server on `localhost:8000` with live reload |
| `mkdocs build` | Generate static site in `site/` directory |
| `mkdocs gh-deploy` | Build and deploy to GitHub Pages (requires write access) |

The development server watches for file changes and automatically rebuilds the documentation, making it efficient for iterative development.

**Sources:** [.github/workflows/generate-docs.yml:33-36]()

---

## Summary

GEF's documentation system provides fully automated build and deployment:

- **MkDocs Configuration**: Defines site structure with 8 major sections and 50+ command pages
- **Generation Scripts**: Automatically generate API docs, settings docs, and coverage reports from code
- **GitHub Actions Workflows**: Deploy on every push to `main`, with coverage comparison on pull requests
- **GitHub Pages**: Serve documentation at `https://hugsy.github.io/gef/`
- **Validation**: Automated link checking ensures documentation quality

This architecture ensures documentation stays synchronized with code through CI/CD integration while requiring minimal manual maintenance.

---

# Page: Troubleshooting & FAQ

# Troubleshooting & FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/commands/trace-run.md](docs/commands/trace-run.md)
- [docs/config.md](docs/config.md)
- [docs/faq.md](docs/faq.md)
- [docs/index.md](docs/index.md)

</details>



This page provides solutions to common issues encountered when using GEF (GDB Enhanced Features) and answers frequently asked questions. It aims to help users resolve problems with installation, configuration, and usage of GEF. For information about contributing to GEF development, see [Development & Contribution](#6).

## Environment and Compatibility Requirements

Before troubleshooting specific issues, ensure your environment meets GEF's requirements.

### Version Compatibility Matrix

GEF has specific version requirements for both GDB and Python. The table below shows compatibility across GEF releases:

| GEF version | GDB version required | Python version required |
|:----------:|:--------------------:|:----------------------:|
| 2018.02 | 7.2+ | Python 2.7, Python 3.4+ |
| 2020.03 | 7.4+ | Python 2.7, Python 3.4+ |
| 2022.01 | 8.0+ | Python 3.6+ |
| 2024.09 | 10.0+ | Python 3.10+ |

Current GEF development is optimized for GDB 10.0+ and Python 3.10+. Using older versions may result in limited functionality or errors.

Sources: [docs/compat.md:1-11](), [.python-version:1-2](), [.pylintrc:55-56]()

### Troubleshooting Process Flowchart

The diagram below illustrates a recommended troubleshooting process for GEF issues:

```mermaid
flowchart TD
    Start["Issue with GEF"] --> CheckEnv["Check Environment Requirements"]
    CheckEnv --> GDBVersion["Is GDB Version ≥ 10.0?"]
    CheckEnv --> PythonVersion["Is Python Version ≥ 3.10?"]
    
    GDBVersion -->|No| UpgradeGDB["Upgrade GDB"]
    PythonVersion -->|No| UpgradePython["Upgrade Python"]
    
    GDBVersion -->|Yes| CheckGEFSetup["Check GEF Setup"]
    PythonVersion -->|Yes| CheckGEFSetup
    
    CheckGEFSetup --> GEFMissing["Run 'gef missing'"]
    CheckGEFSetup --> DebugMode["Enable Debug Mode: 'gef config gef.debug 1'"]
    
    GEFMissing --> FixMissing["Address Missing Commands"]
    DebugMode --> GetErrorDetails["Collect Error Details"]
    
    FixMissing --> TestAgain["Test GEF Again"]
    GetErrorDetails --> TestAgain
    
    TestAgain -->|Issue Persists| SearchWiki["Search Wiki/Discord"]
    SearchWiki -->|Not Found| ReportIssue["Report Issue on GitHub"]
```

Sources: [docs/faq.md:37-47](), [docs/faq.md:102-126]()

## Common Installation Issues

### Cannot Set Up GEF

**Issue**: GEF fails to initialize properly.

**Solution**:
1. Verify GDB version: `gdb --version` (should be 10.0+)
2. Verify Python version: `python3 --version` (should be 3.10+)
3. Check for missing commands: `gef missing`
4. For distribution-specific issues, use a package manager: `apt install gdb` (Debian/Ubuntu)

**Note**: Most recent Linux distributions ship with GDB that meets GEF's requirements.

Sources: [docs/faq.md:37-50]()

### Missing Commands

**Issue**: Some GEF commands fail to load.

**Solution**:
1. Run `gef missing` to identify unloaded commands
2. Missing commands usually don't affect GEF's overall functionality
3. If critical commands are missing, ensure your environment meets all requirements

Sources: [docs/faq.md:39-40]()

## Runtime Issues

### GDB Crashes with SIGSEGV When Starting with GEF

**Issue**: GDB crashes with a segmentation fault when starting with GEF loaded.

**Error**: 
```
GEF ready, type `gef' to start, `gef config' to configure
53 commands loaded, using Python engine 3.4
[*] 5 commands could not be loaded, run `gef missing` to know why.
[+] Configuration from '/root/.gef.rc' restored
Reading symbols from ./bof-aarch64...(no debugging symbols found)...done.
Segmentation fault (core dumped)
```

**Solution**: This is typically caused by a bug in the readline library. To fix:
1. Edit `~/.gef.rc`
2. Add or modify:
   ```
   [gef]
   readline_compat = True
   ```

Sources: [docs/faq.md:52-78]()

### Character Display Issues with Python 3

**Issue**: Weird characters or display issues when using GDB with Python 3.

**Solution**: This is typically caused by character encoding issues. Python 3 relies on UTF-8 for displaying characters correctly.

1. Set your locale to UTF-8:
   ```bash
   LC_ALL=en_US.UTF-8 gdb /path/to/your/binary
   ```
2. For persistent solution, set this in your shell configuration file (~/.bashrc, ~/.zshrc, etc.)

Sources: [docs/faq.md:128-140]()

### Common Issue Areas in GEF Architecture

The following diagram shows common areas where issues might appear in GEF:

```mermaid
graph TD
    subgraph "GEF Issue Areas"
        Core["GEF Core System"] --- Setup["Setup & Configuration"]
        Core --- CmdSys["Command System"]
        Core --- ArchLayer["Architecture Layer"]
        Core --- MemSys["Memory System"]
        
        Setup --- InstIssue["Installation Issues"]
        Setup --- CompIssue["Compatibility Issues"]
        Setup --- ConfIssue["Configuration Issues"]
        
        CmdSys --- MissingCmd["Missing Commands"]
        CmdSys --- CmdExec["Command Execution Errors"]
        
        ArchLayer --- ArchSupport["Architecture Support Issues"]
        ArchLayer --- ArmIssue["ARM-Specific Issues"]
        
        MemSys --- MemAccess["Memory Access Problems"]
        MemSys --- HeapAnalysis["Heap Analysis Errors"]
        MemSys --- PatternIssue["Pattern Analysis Issues"]
    end
```

Sources: [docs/faq.md:1-196]()

## Architecture-Specific Issues

### ARM Memory Corruption with `gdb_exception_RETURN_MASK_ERROR`

**Issue**: On ARM platforms, GDB crashes with `gdb_exception_RETURN_MASK_ERROR` when using GEF.

**Solution**: This is a bug in specific versions of GDB packaged with some ARM distributions (e.g., Raspbian/Kali), not a GEF issue. The recommended solution is to compile GDB from source with a newer version (8.1+).

**Note**: Do not file this as a GEF issue as it's related to GDB itself.

Sources: [docs/faq.md:142-172]()

## Advanced Troubleshooting

### Enabling Debug Mode

When experiencing issues that are difficult to diagnose, enable GEF's debug mode:

```
gef➤ gef config gef.debug 1
```

This will provide more detailed error information when issues occur, including:
- Python exception tracebacks
- Error locations
- Variable values

This information is essential when reporting bugs to the GEF developers.

Sources: [docs/faq.md:102-126]()

### Debugging Container Processes

**Issue**: Need to debug a process running in a container.

**Solution**:
1. Find the process ID on the host: `docker top <container ID> -o pid | awk '!/PID/' | xargs -I'{}' pstree -psa {}`
2. Attach GDB to the process: `gdb --pid=$PID` (may require sudo)
3. For better results, consider:
   - Installing GDB and GEF inside the container
   - Using the official GEF Docker image: `crazyhugsy/gef`

Sources: [docs/faq.md:184-195]()

## Frequently Asked Questions

### Why use GEF over PEDA?

While PEDA is a fantastic tool, GEF offers several advantages:
1. **Multi-architecture support**: GEF supports all architectures supported by GDB (x86, ARM, AARCH64, MIPS, PowerPC, SPARC), whereas PEDA is primarily designed for Intel architectures.
2. **Active development**: GEF is actively maintained with regular updates and new features.
3. **Modern features**: GEF includes features that don't exist in PEDA.

Sources: [docs/faq.md:3-14]()

### Can I use GEF with other GDB plugins?

**Yes!** GEF can be used alongside other GDB plugins. Recommended complementary plugins include:
- [!exploitable](https://github.com/jfoote/exploitable/)
- [Voltron](https://github.com/snare/voltron)

Sources: [docs/faq.md:80-91]()

### How do I report a bug in GEF?

1. Enable debug mode: `gef config gef.debug 1`
2. Reproduce the issue to collect detailed error information
3. Open an issue on [GitHub](https://github.com/hugsy/gef/issues):
   - Provide a thorough description of the bug
   - Include the error output with debug mode enabled
   - Share steps to reproduce the issue

Sources: [docs/faq.md:102-126]()

### Where can I get help if my issue isn't listed here?

1. **Join the Discord channel**: [GDB-GEF Discord](https://discord.gg/HCS8Hg7) is the primary support channel.
2. **Check GitHub Issues**: Search existing [issues](https://github.com/hugsy/gef/issues) for similar problems.
3. **Create a new issue**: If all else fails, create a detailed issue report on GitHub.

Sources: [docs/faq.md:174-182]()

## Getting the Latest GEF Version

Since GEF is constantly improving, upgrading to the latest version can often resolve issues:

```bash
# Update GEF
wget -O ~/.gdbinit-gef.py -q https://gef.blah.cat/dev
echo source ~/.gdbinit-gef.py >> ~/.gdbinit
```

For older GDB versions (< 10.0), you can use `gef-legacy`:

```bash
# For older GDB versions
wget -O ~/.gdbinit-gef.py -q https://gef.blah.cat/legacy
echo source ~/.gdbinit-gef.py >> ~/.gdbinit
```

Some pre-compiled static binaries for recent GDB and GDBServer can be downloaded from the [`gdb-static`](https://github.com/hugsy/gdb-static) repository.

Sources: [docs/faq.md:16-35]()