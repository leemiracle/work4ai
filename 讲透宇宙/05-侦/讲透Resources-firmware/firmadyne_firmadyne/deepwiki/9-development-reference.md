<!-- source: DeepWiki mcp.deepwiki.com · repo firmadyne/firmadyne · page 9 Development Reference · fetched 2026-11-16 -->

# Development Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [LICENSE.txt](LICENSE.txt)
- [binaries/README.md](binaries/README.md)

</details>



## Purpose and Scope

This document provides technical reference information for developers contributing to the FIRMADYNE project. It covers project structure, build artifacts, dependency management, and development workflows. For information about using FIRMADYNE's analysis capabilities, see [Analysis and Testing Tools](#6). For setup and installation procedures, see [Installation and Setup](#2).

## Project Structure Overview

FIRMADYNE follows a modular architecture with clear separation between source code, build artifacts, runtime data, and external dependencies. The project uses Git submodules to manage external components and maintains a structured directory layout for different types of files.

### Directory Structure

```mermaid
graph TB
    subgraph "FIRMADYNE Root Directory"
        ROOT["/"]
        
        subgraph "Source Management"
            SOURCES["sources/"]
            GITMODULES[".gitmodules"]
            GITIGNORE[".gitignore"]
        end
        
        subgraph "Build Artifacts"
            BINARIES["binaries/"]
            COMPILED["*.o, *.armel, *.mipseb, *.mipsel"]
        end
        
        subgraph "Runtime Directories"
            IMAGES["images/"]
            SCRATCH["scratch/"]
        end
        
        subgraph "Configuration"
            CONFIG["firmadyne.config"]
        end
        
        subgraph "Documentation"
            LICENSE["LICENSE.txt"]
            README["README.md"]
        end
    end
    
    ROOT --> SOURCES
    ROOT --> BINARIES
    ROOT --> IMAGES
    ROOT --> SCRATCH
    ROOT --> CONFIG
    ROOT --> LICENSE
    ROOT --> README
    ROOT --> GITMODULES
    ROOT --> GITIGNORE
    
    GITMODULES --> SOURCES
    GITIGNORE --> BINARIES
    GITIGNORE --> IMAGES
    GITIGNORE --> SCRATCH
    GITIGNORE --> CONFIG
    GITIGNORE --> COMPILED
```

Sources: [.gitignore:1-10](), [.gitmodules:1-13](), [binaries/README.md:1-17]()

## Git Submodules and External Dependencies

FIRMADYNE uses Git submodules to manage four critical external components that provide specialized functionality for firmware analysis and emulation.

### Submodule Architecture

```mermaid
graph TB
    subgraph "FIRMADYNE Main Repository"
        MAIN["firmadyne/firmadyne"]
        SOURCES["sources/"]
    end
    
    subgraph "External Repositories"
        EXTRACTOR_REPO["firmadyne/extractor"]
        CONSOLE_REPO["firmadyne/console"]  
        SCRAPER_REPO["firmadyne/scraper"]
        LIBNVRAM_REPO["firmadyne/libnvram"]
    end
    
    subgraph "Local Submodule Paths"
        EXTRACTOR_LOCAL["sources/extractor"]
        CONSOLE_LOCAL["sources/console"]
        SCRAPER_LOCAL["sources/scraper"] 
        LIBNVRAM_LOCAL["sources/libnvram"]
    end
    
    MAIN --> SOURCES
    SOURCES --> EXTRACTOR_LOCAL
    SOURCES --> CONSOLE_LOCAL
    SOURCES --> SCRAPER_LOCAL
    SOURCES --> LIBNVRAM_LOCAL
    
    EXTRACTOR_REPO --> EXTRACTOR_LOCAL
    CONSOLE_REPO --> CONSOLE_LOCAL
    SCRAPER_REPO --> SCRAPER_LOCAL
    LIBNVRAM_REPO --> LIBNVRAM_LOCAL
```

### Submodule Configuration

| Submodule | Path | Repository URL | Purpose |
|-----------|------|----------------|---------|
| extractor | `sources/extractor` | `https://github.com/firmadyne/extractor.git` | Firmware extraction utilities |
| console | `sources/console` | `https://github.com/firmadyne/console.git` | Console interface for emulated systems |
| scraper | `sources/scraper` | `https://github.com/firmadyne/scraper.git` | Firmware collection and scraping tools |
| libnvram | `sources/libnvram` | `https://github.com/firmadyne/libnvram.git` | NVRAM emulation library |

Sources: [.gitmodules:1-13]()

## Build Artifacts and Binary Organization

The build system generates architecture-specific binaries that are essential for firmware emulation across different processor architectures. These artifacts are organized by component type and target architecture.

### Binary Directory Structure

```mermaid
graph TB
    subgraph "binaries/ Directory"
        BINDIR["binaries/"]
        
        subgraph "Console Binaries"
            CONSOLE_ARM["console.armel"]
            CONSOLE_MIPSEB["console.mipseb"] 
            CONSOLE_MIPSEL["console.mipsel"]
        end
        
        subgraph "NVRAM Libraries"
            LIBNVRAM_ARM["libnvram.so.armel"]
            LIBNVRAM_MIPSEB["libnvram.so.mipseb"]
            LIBNVRAM_MIPSEL["libnvram.so.mipsel"]
        end
        
        subgraph "Kernel Images"
            KERNEL_ARM["zImage.armel"]
            KERNEL_MIPSEB["vmlinux.mipseb"]
            KERNEL_MIPSEL["vmlinux.mipsel"]
        end
    end
    
    BINDIR --> CONSOLE_ARM
    BINDIR --> CONSOLE_MIPSEB  
    BINDIR --> CONSOLE_MIPSEL
    BINDIR --> LIBNVRAM_ARM
    BINDIR --> LIBNVRAM_MIPSEB
    BINDIR --> LIBNVRAM_MIPSEL
    BINDIR --> KERNEL_ARM
    BINDIR --> KERNEL_MIPSEB
    BINDIR --> KERNEL_MIPSEL
```

### Architecture Support Matrix

| Component | ARM (armel) | MIPS Big Endian | MIPS Little Endian |
|-----------|-------------|-----------------|-------------------|
| Console | `console.armel` | `console.mipseb` | `console.mipsel` |
| NVRAM Library | `libnvram.so.armel` | `libnvram.so.mipseb` | `libnvram.so.mipsel` |
| Kernel | `zImage.armel` | `vmlinux.mipseb` | `vmlinux.mipsel` |

Sources: [binaries/README.md:1-17]()

## Development Workflow and File Management

The development workflow involves managing multiple types of generated files and ensuring proper isolation between build artifacts, runtime data, and configuration files.

### File Type Classification

```mermaid
graph TB
    subgraph "Tracked Files"
        SOURCE["Source Code"]
        DOCS["Documentation"]
        CONFIG_TEMPLATE["Configuration Templates"]
    end
    
    subgraph "Ignored Files (.gitignore)"
        USER_CONFIG["firmadyne.config"]
        OBJECT_FILES["*.o"]
        ARCH_BINARIES["*.armel, *.mipseb, *.mipsel"]
        BINARY_DIR["binaries/"]
        IMAGE_DIR["images/"]
        SCRATCH_DIR["scratch/"]
    end
    
    subgraph "Generated During"
        BUILD["Build Process"]
        RUNTIME["Runtime Execution"]
        USER_SETUP["User Configuration"]
    end
    
    BUILD --> OBJECT_FILES
    BUILD --> ARCH_BINARIES
    BUILD --> BINARY_DIR
    
    RUNTIME --> IMAGE_DIR
    RUNTIME --> SCRATCH_DIR
    
    USER_SETUP --> USER_CONFIG
```

### Git Ignore Patterns

The `.gitignore` file excludes several categories of files from version control:

| Pattern | Type | Purpose |
|---------|------|---------|
| `firmadyne.config` | Configuration | User-specific settings |
| `*.o` | Build artifacts | Compiled object files |
| `*.armel` | Architecture binaries | ARM little-endian executables |
| `*.mipseb` | Architecture binaries | MIPS big-endian executables |
| `*.mipsel` | Architecture binaries | MIPS little-endian executables |
| `binaries/` | Binary directory | Compiled binary artifacts |
| `images/` | Runtime data | QEMU disk images |
| `scratch/` | Temporary data | Temporary processing files |

Sources: [.gitignore:1-10]()

## Development Environment Setup

### Submodule Initialization

To set up a complete development environment, initialize and update all Git submodules:

```bash
git submodule init
git submodule update
```

### Build Dependencies

The project requires compilation of architecture-specific binaries from the submodule sources. Each submodule should be built according to its respective build instructions to generate the required artifacts in the `binaries/` directory.

### Directory Creation

The runtime directories are created automatically during system operation but can be pre-created for development:

- `binaries/` - For compiled binary artifacts
- `images/` - For QEMU disk images  
- `scratch/` - For temporary processing files

## License and Copyright

FIRMADYNE is released under the MIT License, providing broad permissions for use, modification, and distribution. The copyright is held by Daming Dominic Chen from 2015-2016.

### License Terms

The MIT License grants the following permissions:
- Commercial use
- Distribution  
- Modification
- Private use

With the requirements of:
- Include copyright notice
- Include license text

Sources: [LICENSE.txt:1-22]()