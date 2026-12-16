<!-- source: DeepWiki mcp.deepwiki.com · repo redballoonsecurity/ofrak · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disassemblers/ofrak_ghidra/CHANGELOG.md](disassemblers/ofrak_ghidra/CHANGELOG.md)
- [disassemblers/ofrak_ghidra/requirements.txt](disassemblers/ofrak_ghidra/requirements.txt)
- [frontend/backend/nginx.conf](frontend/backend/nginx.conf)
- [frontend/backend/ofrak_server.Dockerfile](frontend/backend/ofrak_server.Dockerfile)
- [frontend/nginx.conf](frontend/nginx.conf)
- [ofrak-angr.yml](ofrak-angr.yml)
- [ofrak-dev.yml](ofrak-dev.yml)
- [ofrak_core/CHANGELOG.md](ofrak_core/CHANGELOG.md)
- [ofrak_core/ofrak/core/apk.py](ofrak_core/ofrak/core/apk.py)
- [ofrak_core/ofrak/core/strings.py](ofrak_core/ofrak/core/strings.py)
- [ofrak_core/requirements.txt](ofrak_core/requirements.txt)
- [ofrak_core/test_ofrak/components/assets/elf/libc_elf_dyn_lib](ofrak_core/test_ofrak/components/assets/elf/libc_elf_dyn_lib)
- [ofrak_core/test_ofrak/components/test_string.py](ofrak_core/test_ofrak/components/test_string.py)
- [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb](ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb)
- [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb](ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb)
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb](ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb)

</details>



OFRAK is an advanced binary analysis and modification framework that provides a unified approach to reverse engineering, analyzing, and modifying binary files. It offers a comprehensive set of tools for unpacking, analyzing, modifying, and repacking various types of binary formats through a systematic resource-component architecture.

For detailed information about OFRAK's architecture, see [Architecture](#1.1). For information about the components system, see [Components](#1.2). For the resource system, see [Resource System](#1.3).

## What is OFRAK?

OFRAK (Open Firmware Reverse Analysis Konsole) enables security researchers, reverse engineers, and developers to:

- Analyze binaries by automatically identifying file types
- Unpack binaries into hierarchical structures of components
- Analyze binary components to extract metadata
- Modify binary components with high-level abstractions
- Repack modified components back into functional binaries

OFRAK supports multiple file formats, including ELF executables, APKs, filesystems, compression formats, and various firmware types.

Sources: [ofrak_core/CHANGELOG.md:1-247]()

## Core Architecture

```mermaid
graph TD
    subgraph "OFRAK Core System"
        direction TB
        OFRAK["OFRAK class"]
        OFRAKContext["OFRAKContext class"]
        Resource["Resource System"]
        Components["Component System"]
        ResourceFactory["ResourceFactory"]
        ComponentLocator["ComponentLocator"]
        
        OFRAK -->|"creates"| OFRAKContext
        OFRAKContext -->|"manages"| Resource
        OFRAKContext -->|"locates"| Components
        OFRAKContext -->|"uses"| ResourceFactory
        OFRAKContext -->|"uses"| ComponentLocator
    end
    
    subgraph "Resource System"
        ResourceModel["ResourceModel"]
        ResourceViews["Resource Views"]
        ResourceAttributes["Resource Attributes"]
        ResourceTags["Resource Tags"]
        
        Resource -->|"contains"| ResourceModel
        Resource -->|"creates"| ResourceViews
        Resource -->|"has"| ResourceAttributes
        Resource -->|"has"| ResourceTags
    end
    
    subgraph "Component System"
        Identifier["Identifiers"]
        Unpacker["Unpackers"]
        Analyzer["Analyzers"]
        Modifier["Modifiers"]
        Packer["Packers"]
        
        Components -->|"types"| Identifier
        Components -->|"types"| Unpacker
        Components -->|"types"| Analyzer
        Components -->|"types"| Modifier
        Components -->|"types"| Packer
    end
```

Sources: [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb:125-153](), [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:80-92]()

## Typical Workflow

A standard OFRAK workflow follows these steps:

1. Create an OFRAK context and root resource from a binary file
2. Identify and unpack the resource into its constituent parts
3. Analyze the unpacked resources to extract metadata
4. Modify the resources as needed
5. Pack the modified resources back together
6. Write the result to disk

```mermaid
flowchart LR
    subgraph "OFRAK Workflow Code"
        direction TB
        CreateContext["ofrak = OFRAK()
context = await ofrak.create_ofrak_context()"]
        CreateRoot["resource = await context.create_root_resource_from_file()"]
        Unpack["await resource.unpack_recursively()"]
        ViewAs["view = await resource.view_as(SpecificType)"]
        Modify["await resource.run(ModifierComponent, config)"]
        Pack["await resource.pack()"]
        Flush["await resource.flush_data_to_disk(filename)"]
        
        CreateContext --> CreateRoot
        CreateRoot --> Unpack
        Unpack --> ViewAs
        ViewAs --> Modify
        Modify --> Pack
        Pack --> Flush
    end
```

Sources: [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:321-348](), [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:314-330]()

## Component Types

OFRAK's functionality is built around five component types that perform different operations on resources:

| Component Type | Purpose | Example Class | File |
|----------------|---------|---------------|------|
| **Identifier** | Determine resource type and add appropriate tags | `MagicIdentifier` | [ofrak_core/CHANGELOG.md:63-68]() |
| **Unpacker** | Extract child resources from a parent | `ElfUnpacker`, `ApkUnpacker` | [ofrak_core/ofrak/core/apk.py:80-115]() |
| **Analyzer** | Extract metadata from resources | `AsciiStringAnalyzer` | [ofrak_core/ofrak/core/strings.py:109-119]() |
| **Modifier** | Change resource contents | `StringPatchingModifier` | [ofrak_core/ofrak/core/strings.py:33-46]() |
| **Packer** | Combine resources back together | `ApkPacker` | [ofrak_core/ofrak/core/apk.py:123-201]() |

Components are automatically discovered and registered with OFRAK, allowing for extensibility through custom components.

Sources: [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb:137-149]()

## Resource System

Resources are the fundamental data structures in OFRAK. Each resource represents a piece of binary data with associated metadata, attributes, and tags. Resources are organized hierarchically, forming a tree structure.

```mermaid
flowchart TD
    subgraph "Resource Processing Example"
        direction TB
        Binary["Binary File Resource"]
        ElfResource["ELF Resource"]
        Header["ELF Header"]
        Section["ELF Section"]
        ProgramHeader["ELF Program Header"]
        StringSection["String Section"]
        CodeSection["Code Section"]
        Instruction["Instruction"]
        
        Binary -->|"identified by MagicIdentifier"| ElfResource
        ElfResource -->|"unpacked by ElfUnpacker"| Header
        ElfResource -->|"unpacked by ElfUnpacker"| Section
        ElfResource -->|"unpacked by ElfUnpacker"| ProgramHeader
        Section -->|"can be"| StringSection
        Section -->|"can be"| CodeSection
        CodeSection -->|"unpacked by BasicBlockUnpacker"| Instruction
    end
```

Key resource operations include:

- `resource.view_as(Type)`: Create a typed view of a resource
- `resource.unpack_recursively()`: Recursively unpack a resource and all its children
- `resource.get_data()`: Get the binary data of a resource
- `resource.run(Component, config)`: Run a specific component on a resource
- `resource.search_data(pattern)`: Search for patterns within a resource's data

Sources: [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:90-92](), [ofrak_core/ofrak/core/strings.py:83-84]()

## User Interfaces

OFRAK provides multiple ways to interact with the framework:

1. **Python API**: The core interface for programmatic access
2. **Command Line Interface**: For quick analysis and modification tasks
   - `ofrak unpack <file>` - Unpack a binary
   - `ofrak identify <file>` - Identify a binary's type
   - `ofrak gui` - Launch the GUI server
3. **Graphical User Interface**: Web-based interface for visual analysis

Sources: [ofrak_core/CHANGELOG.md:183-189](), [frontend/backend/ofrak_server.Dockerfile:7-9]()

## Backend Integrations

OFRAK integrates with multiple disassembler and analysis backends:

| Backend | Purpose | Package |
|---------|---------|---------|
| **Ghidra** | Advanced static analysis and decompilation | `ofrak_ghidra` |
| **Angr** | Symbolic execution and program analysis | `ofrak_angr` |
| **Capstone** | Lightweight disassembly | `ofrak_capstone` |
| **Binary Ninja** | Interactive static analysis | `ofrak_binary_ninja` |

These backends provide different capabilities and performance characteristics. The Ghidra backend, for example, enables advanced instruction analysis and decompilation.

Sources: [disassemblers/ofrak_ghidra/CHANGELOG.md:1-24](), [ofrak-dev.yml:4-15](), [ofrak-angr.yml:4-13]()

## Installation Options

OFRAK can be installed in three ways:

1. **PyPI**: `pip install ofrak`
2. **Source**: Clone the repository and build from source
3. **Docker**: Use pre-built Docker images with all dependencies included

For systems with complex dependencies like Ghidra, Docker installation provides the simplest experience.

Sources: [ofrak_core/requirements.txt:1-26](), [disassemblers/ofrak_ghidra/requirements.txt:1-3]()

## Practical Example

Here's a simplified example of how to use OFRAK to analyze and modify a binary:

1. Create an OFRAK context and load a binary
2. Unpack the binary recursively
3. Find a specific program header (e.g., for an ELF file)
4. Modify the program header
5. Pack and save the modified binary

This process is demonstrated in the ELF modification example where executable permissions are removed from a program segment.

Sources: [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:339-348]()

## Extensibility

OFRAK is designed to be extensible, allowing users to:

- Create custom components for specific file formats
- Integrate new analysis backends
- Define new resource types and views
- Develop specialized modifiers for specific use cases

The component system and resource views make it straightforward to extend OFRAK's capabilities for new binary formats or analysis techniques.

Sources: [ofrak_core/CHANGELOG.md:207-215]()

---

