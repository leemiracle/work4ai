<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/rizin · page 1 Introduction to Rizin · fetched 2026-11-16 -->

# Introduction to Rizin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [BUILDING.md](BUILDING.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPERS.md](DEVELOPERS.md)
- [README.md](README.md)
- [binrz/meson.build](binrz/meson.build)
- [doc/avr.md](doc/avr.md)
- [doc/img/rizin.svg](doc/img/rizin.svg)
- [snapcraft.yaml](snapcraft.yaml)

</details>



Rizin is an open-source reverse engineering framework and suite of tools designed for binary analysis, disassembly, debugging, and forensics. Born as a fork of the radare2 project, Rizin focuses on usability, code cleanliness, and feature richness while maintaining powerful analysis capabilities for security researchers, reverse engineers, and binary analysts.

This page introduces the fundamental concepts of Rizin, its architecture, and core capabilities. For detailed information about specific components, please refer to the respective pages in this wiki.

## Core Capabilities

Rizin provides a comprehensive set of features for analyzing binary files:

- **Binary Analysis**: Extracts information from executable formats like ELF, PE, Mach-O, etc.
- **Code Disassembly**: Supports disassembly for numerous architectures
- **Debugging**: Integrated debugging capabilities with support for multiple platforms
- **Forensics**: Disk and memory forensic analysis tools
- **Scripting**: Extensible through Python, Rust, and other languages via rzpipe
- **Graphical Visualization**: Control flow graph visualization
- **Type Analysis**: C-like type system for enhanced analysis

## System Architecture

The architecture of Rizin is modular, composed of various libraries and tools that work together to provide a complete reverse engineering framework.

### High-Level Architecture Overview

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["Command Line Interface (rizin)"]
        Tools["Standalone Tools (rz-*)"]
        Scripts["Scripting Interfaces (rzpipe)"]
    end

    subgraph "Core System"
        Core["RzCore - Main Framework Controller"]
        Cmd["RzCmd - Command Processing System"]
        Cons["RzCons - Console Interface"]
        Config["RzConfig - Configuration Management"]
    end

    subgraph "Analysis Subsystems"
        Analysis["RzAnalysis - Code Analysis Engine"]
        Bin["RzBin - Binary Format Parsing"]
        Debug["RzDebug - Debugging Interface"]
        IO["RzIO - Input/Output Abstraction"]
        Flag["RzFlag - Flag/Bookmark System"]
        TypeDB["RzTypeDB - Type System"]
    end

    CLI --> Core
    Tools --> Core
    Scripts --> Core
    
    Core --> Analysis
    Core --> Bin
    Core --> Debug
    Core --> IO
    Core --> Cmd
    Core --> Config
    Core --> Flag
    Core --> Cons
    Core --> TypeDB
```

Sources: [README.md:5-10](), [DEVELOPERS.md:307-310]()

### Command System

The command system forms the backbone of Rizin's user interface, providing a consistent way to interact with all of Rizin's functionality through text commands.

```mermaid
graph TD
    subgraph "Command Execution Flow"
        UserInput["User Input (Text Command)"]
        Parser["Command Parser"]
        Dispatcher["Command Dispatcher"]
        Handler["Command Handler Functions"]
        Output["Result Output"]
    end

    subgraph "Command Organization"
        RootCmd["Root Command Tree"]
        Categories["Command Categories (a*, p*, etc.)"]
        Subcommands["Subcommands"]
    end

    UserInput --> Parser
    Parser --> Dispatcher
    Dispatcher --> RootCmd
    RootCmd --> Categories
    Categories --> Subcommands
    Subcommands --> Handler
    Handler --> Output
```

Sources: [README.md:92-104]()

## Tool Suite

Rizin consists of multiple tools, each designed for specific tasks within the reverse engineering process:

| Tool | Description |
|------|-------------|
| `rizin` | Main interactive console for binary analysis and debugging |
| `rz-bin` | Binary format analysis utility |
| `rz-asm` | Assembler and disassembler |
| `rz-diff` | Binary diffing utility |
| `rz-hash` | Cryptographic hash calculation tool |
| `rz-find` | Binary pattern matching utility |
| `rz-gg` | Shellcode and opcodes generator |
| `rz-run` | Program launcher with custom environment |
| `rz-ax` | Base conversion, calculators, and encoding utilities |
| `rz-sign` | Signature management for function recognition |

Sources: [README.md:92-104](), [binrz/meson.build:4-13]()

## Supported Platforms and Formats

Rizin is designed to be highly portable and support a wide range of targets:

### Operating Systems
- Windows (7 and higher)
- macOS, iOS, iPadOS
- GNU/Linux
- Various BSD flavors (FreeBSD, OpenBSD, NetBSD, DragonflyBSD)
- Android
- QNX
- Solaris/Illumos
- Haiku
- And more...

### Architectures
Rizin supports a vast array of architectures, including but not limited to:

- x86 and x86-64
- ARM and ARM64
- MIPS
- PowerPC
- RISC-V
- AVR
- SPARC
- m68k
- And many more specialized processors

### File Formats
- ELF (Linux, BSD, etc.)
- PE/PE+ (Windows)
- Mach-O/Fat Mach-O (macOS, iOS)
- Java Class
- Dalvik/DEX (Android)
- WebAssembly
- Various game console formats
- And many more binary formats

Sources: [README.md:63-88]()

## Data Flow Architecture

The following diagram shows how data flows through the Rizin system during analysis:

```mermaid
graph LR
    subgraph "Input Sources"
        Binary["Binary File"]
        Process["Live Process"]
        CoreDump["Core Dump"]
        Remote["Remote Target"]
    end

    subgraph "Core Processing"
        IO["RzIO - I/O Subsystem"]
        Binary --> IO
        Process --> IO
        CoreDump --> IO
        Remote --> IO
        
        IO --> BinParsing["Binary Parsing (RzBin)"]
        BinParsing --> Analysis["Code Analysis (RzAnalysis)"]
        
        Analysis --> Disasm["Disassembly"]
        Analysis --> FuncAnalysis["Function Analysis"]
        Analysis --> VarAnalysis["Variable Analysis"]
        Analysis --> TypeAnalysis["Type Analysis"]
    end

    subgraph "Output/Interaction"
        Disasm --> CLI["Command Line Interface"]
        FuncAnalysis --> CLI
        VarAnalysis --> CLI
        TypeAnalysis --> CLI
        
        CLI --> User["User"]
        CLI --> Scripts["Scripting Interfaces"]
    end
```

Sources: [README.md:5-10]()

## Getting Started

To install Rizin, you can use package managers on most platforms or build from source:

### Basic Installation
```bash
# On Debian/Ubuntu-based systems
sudo apt install rizin

# On macOS with Homebrew
brew install rizin

# From source
git clone https://github.com/rizinorg/rizin
cd rizin
meson setup build
meson compile -C build
sudo meson install -C build
```

### Basic Usage Example
```bash
# Open a binary file for analysis
rizin /path/to/binary

# Analyze all functions
[0x00000000]> aa

# List functions
[0x00000000]> afl

# Disassemble main function
[0x00000000]> pdf @main

# Exit rizin
[0x00000000]> q
```

Sources: [BUILDING.md:1-42](), [README.md:15-43]()

## Scripting and Automation

Rizin can be automated and extended through scripting in various languages using the rzpipe API:

```mermaid
graph TD
    subgraph "Scripting Interfaces"
        Python["Python API"]
        Rust["Rust API"]
        NodeJS["Node.js API"]
        Go["Go API"]
        Ruby["Ruby API"]
        OCaml["OCaml API"]
    end

    subgraph "Rizin Core"
        RzPipe["rzpipe - Scripting Interface"]
        Core["Rizin Core"]
    end

    Python --> RzPipe
    Rust --> RzPipe
    NodeJS --> RzPipe
    Go --> RzPipe
    Ruby --> RzPipe
    OCaml --> RzPipe
    
    RzPipe --> Core
```

Sources: [README.md:105-109]()

## Community Resources

Rizin has an active community with several resources for users and developers:

- **Website**: [https://rizin.re/](https://rizin.re/)
- **Book**: [https://book.rizin.re/](https://book.rizin.re/)
- **GitHub**: [https://github.com/rizinorg/rizin](https://github.com/rizinorg/rizin)
- **Mattermost**: [https://im.rizin.re](https://im.rizin.re)
- **Telegram**: [https://t.me/rizinorg](https://t.me/rizinorg)
- **IRC**: [irc.libera.chat:6697](ircs://irc.libera.chat:6697) (#rizin, #rizindev)

Sources: [README.md:111-122]()

## Development and Contribution

Rizin is an open-source project that welcomes contributions. For developers interested in contributing to Rizin, there are specific guidelines and practices to follow:

- Code style guidelines are detailed in the DEVELOPERS.md file
- Contributions can be submitted via pull requests on GitHub
- The project uses meson as its build system
- Automated tests ensure code quality and functionality

For more information on development processes, see [Architecture Overview](#2), [Development](#8), and [Build System](#8.1).

Sources: [CONTRIBUTING.md:1-91](), [DEVELOPERS.md:1-459]()

---

