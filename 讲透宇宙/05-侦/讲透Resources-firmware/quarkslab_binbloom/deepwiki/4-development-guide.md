<!-- source: DeepWiki mcp.deepwiki.com · repo quarkslab/binbloom · page 4 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [src/Makefile.am](src/Makefile.am)

</details>



This document provides essential information for developers working on the binbloom firmware analysis tool. It covers the build system, source code organization, and development workflows necessary to contribute to or extend the project.

For detailed build system configuration and compilation processes, see [Build System](#4.1). For comprehensive source code structure and module relationships, see [Source Code Organization](#4.2).

## Development Environment Overview

Binbloom is implemented in C and uses the GNU Autotools build system for cross-platform compatibility. The project follows a traditional Unix/Linux development model with separate source and build directories, man page documentation, and standard Makefile targets.

The codebase is structured as a single executable with modular components for different analysis functions. Development requires familiarity with C programming, firmware analysis concepts, and basic autotools configuration.

## Project Structure

The binbloom project follows a standard autotools directory layout with clear separation between build configuration, source code, and documentation:

```mermaid
graph TD
    subgraph "Root Directory"
        A["Makefile.am"]
        B["configure.ac"] 
        C["README.md"]
        D["LICENSE"]
    end
    
    subgraph "Source Directory"
        E["src/Makefile.am"]
        F["src/binbloom.c"]
        G["src/helpers.c"]
        H["src/addrtree.c"]
        I["src/arch.c"]
        J["src/functions.c"]
        K["src/log.c"]
        L["src/memregion.c"]
        M["src/poi.c"]
    end
    
    subgraph "Documentation"
        N["man/binbloom.1"]
    end
    
    A -->|"SUBDIRS = src"| E
    A -->|"man_MANS"| N
    E -->|"binbloom_SOURCES"| F
    E -->|"binbloom_SOURCES"| G
    E -->|"binbloom_SOURCES"| H
    E -->|"binbloom_SOURCES"| I
    E -->|"binbloom_SOURCES"| J
    E -->|"binbloom_SOURCES"| K
    E -->|"binbloom_SOURCES"| L
    E -->|"binbloom_SOURCES"| M
```

Sources: [Makefile.am:1-2](), [src/Makefile.am:1-2]()

## Build System Architecture

The build system uses GNU Autotools with a two-level Makefile structure. The root level coordinates subdirectories and documentation installation, while the source level handles compilation of the main executable.

Build System Component Dependencies:

```mermaid
graph LR
    subgraph "Build Configuration"
        A["configure.ac"]
        B["Makefile.am"] 
        C["src/Makefile.am"]
    end
    
    subgraph "Build Targets"
        D["binbloom executable"]
        E["man/binbloom.1 installation"]
    end
    
    subgraph "Source Compilation Units"
        F["addrtree.c"]
        G["arch.c"] 
        H["binbloom.c"]
        I["functions.c"]
        J["helpers.c"]
        K["log.c"]
        L["memregion.c"]
        M["poi.c"]
    end
    
    A --> B
    B --> C
    B --> E
    C --> D
    F --> D
    G --> D
    H --> D
    I --> D
    J --> D
    K --> D
    L --> D
    M --> D
```

Sources: [Makefile.am:1-2](), [src/Makefile.am:1-2]()

The root `Makefile.am` defines two primary build targets: the `src` subdirectory for compilation and the `man/binbloom.1` manual page for installation. The source-level makefile consolidates all C source files into a single `binbloom` executable using the `binbloom_SOURCES` variable.

## Development Workflow

### Building from Source

The standard autotools workflow applies:

1. **Configuration**: Run `./configure` to generate Makefiles and detect system dependencies
2. **Compilation**: Execute `make` to build the `binbloom` executable 
3. **Installation**: Use `make install` to install the binary and man page system-wide

### Source File Organization

The modular design separates concerns across different compilation units:

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `binbloom.c` | Main program entry point and analysis orchestration | Command-line parsing, analysis mode selection |
| `helpers.c` | Utility functions and cross-platform compatibility | Data processing, entropy calculation |
| `addrtree.c` | Address tree data structure for candidate management | Tree operations, address storage |
| `arch.c` | Architecture-specific detection and handling | 32-bit/64-bit support, endianness |
| `functions.c` | Function address parsing and symbol management | Symbol table processing |
| `log.c` | Logging and output management | Progress reporting, verbosity control |
| `memregion.c` | Memory region analysis and classification | Code/data region detection |
| `poi.c` | Point-of-interest identification and analysis | String detection, pointer analysis |

### Adding New Features

When extending binbloom functionality:

1. **Identify the appropriate module** based on the feature's purpose
2. **Add new functions** to the relevant `.c` file following existing naming conventions
3. **Update the corresponding header file** if external interfaces are required
4. **Maintain the single-executable architecture** - avoid introducing additional build targets unless absolutely necessary

### Code Integration Patterns

The codebase follows several key patterns that new development should maintain:

- **Centralized main loop**: All analysis coordination occurs in `binbloom.c`
- **Utility-first design**: Common operations are abstracted into `helpers.c` functions
- **Data structure encapsulation**: Complex data management (like address trees) is isolated in dedicated modules
- **Platform abstraction**: Architecture-specific code is contained within `arch.c`

Sources: [src/Makefile.am:2]()

---

