# Page: Overview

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

# Page: Architecture

# Architecture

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
- [ofrak_core/ofrak/__main__.py](ofrak_core/ofrak/__main__.py)
- [ofrak_core/ofrak/cli/command/gui.py](ofrak_core/ofrak/cli/command/gui.py)
- [ofrak_core/ofrak/cli/command/identify.py](ofrak_core/ofrak/cli/command/identify.py)
- [ofrak_core/ofrak/cli/command/unpack.py](ofrak_core/ofrak/cli/command/unpack.py)
- [ofrak_core/ofrak/cli/ofrak_cli.py](ofrak_core/ofrak/cli/ofrak_cli.py)
- [ofrak_core/ofrak/core/apk.py](ofrak_core/ofrak/core/apk.py)
- [ofrak_core/ofrak/core/strings.py](ofrak_core/ofrak/core/strings.py)
- [ofrak_core/ofrak/ofrak_context.py](ofrak_core/ofrak/ofrak_context.py)
- [ofrak_core/requirements.txt](ofrak_core/requirements.txt)
- [ofrak_core/test_ofrak/components/assets/elf/libc_elf_dyn_lib](ofrak_core/test_ofrak/components/assets/elf/libc_elf_dyn_lib)
- [ofrak_core/test_ofrak/components/test_string.py](ofrak_core/test_ofrak/components/test_string.py)
- [ofrak_core/test_ofrak/unit/test_ofrak_cli.py](ofrak_core/test_ofrak/unit/test_ofrak_cli.py)
- [ofrak_core/test_ofrak/unit/test_ofrak_context.py](ofrak_core/test_ofrak/unit/test_ofrak_context.py)
- [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb](ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb)
- [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb](ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb)
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb](ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb)

</details>



This document provides an overview of OFRAK's architecture, explaining its major components and how they interact to form a comprehensive binary analysis and modification framework. For specific details on how to use these components, see the [Components](#1.2) page, and for more in-depth information about the Resource system, see the [Resource System](#1.3) page.

## Core Architecture

```mermaid
graph TD
    subgraph "OFRAK Core System"
        direction TB
        OFRAK["OFRAK Class"]
        OFRAKContext["OFRAKContext"]
        Resource["Resource System"]
        Components["Component System"]
        Services["Services"]
        ResourceFactory["ResourceFactory"]
        ComponentLocator["ComponentLocator"]
        
        OFRAK -->|creates| OFRAKContext
        OFRAKContext -->|manages| Resource
        OFRAKContext -->|locates| Components
        OFRAKContext -->|uses| Services
        OFRAKContext -->|uses| ResourceFactory
        OFRAKContext -->|uses| ComponentLocator
    end
```

Sources: [ofrak_core/ofrak/ofrak_context.py:121-207](), [ofrak_core/ofrak/ofrak_context.py:38-119]()

The core of OFRAK consists of two main classes:

1. **OFRAK Class**: The entry point for setting up an OFRAK environment. It provides methods for discovering components and creating an OFRAK context.

2. **OFRAKContext**: The central coordinator that manages resources and provides access to various services. It creates root resources and manages the lifecycle of an OFRAK session.

## Resource System

```mermaid
graph TD
    subgraph "Resource System"
        Resource["Resource"]
        ResourceModel["ResourceModel"]
        ResourceViews["Resource Views"]
        ResourceAttributes["Resource Attributes"]
        ResourceTags["Resource Tags"]
        DataService["Data Service"]
        
        Resource -->|contains| ResourceModel
        Resource -->|creates| ResourceViews
        Resource -->|has| ResourceAttributes
        Resource -->|has| ResourceTags
        Resource -->|managed by| DataService
        
        ResourceViews -->|types| Elf["Elf View"]
        ResourceViews -->|types| File["File View"]
        ResourceViews -->|types| Program["Program View"]
        ResourceViews -->|types| ComplexBlock["ComplexBlock View"]
    end
```

Sources: [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb:132-154](), [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:86-148]()

The Resource system is the foundation of OFRAK:

- **Resource**: The fundamental unit in OFRAK, representing binary data with associated metadata.
- **Resource Views**: Type-specific interfaces for interacting with resources (e.g., `Elf`, `File`, `ComplexBlock`).
- **Resource Attributes**: Metadata associated with resources, providing information about the resource's content.
- **Resource Tags**: Labels assigned to resources, indicating their type (e.g., `Elf`, `File`, `Program`).
- **Data Service**: Manages the binary data associated with resources.

## Component System

```mermaid
graph TD
    subgraph "Component System"
        Component["Component"]
        Identifier["Identifier"]
        Unpacker["Unpacker"]
        Analyzer["Analyzer"]
        Modifier["Modifier"]
        Packer["Packer"]
        
        Component -->|types| Identifier
        Component -->|types| Unpacker
        Component -->|types| Analyzer
        Component -->|types| Modifier
        Component -->|types| Packer
        
        Identifier -->|examples| MagicIdentifier["MagicIdentifier"]
        Unpacker -->|examples| ElfUnpacker["ElfUnpacker"]
        Analyzer -->|examples| StringsAnalyzer["StringsAnalyzer"]
        Modifier -->|examples| BinaryPatchModifier["BinaryPatchModifier"]
        Packer -->|examples| ElfPacker["ElfPacker"]
    end
```

Sources: [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb:137-153](), [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:111-118]()

Components are the processing units in OFRAK:

- **Identifier**: Identifies the type of a binary resource (e.g., `MagicIdentifier` uses libmagic to identify file types).
- **Unpacker**: Extracts child resources from a parent resource (e.g., `ElfUnpacker` extracts sections from an ELF file).
- **Analyzer**: Adds attributes to resources (e.g., `StringsAnalyzer` finds strings in a binary).
- **Modifier**: Modifies resources (e.g., `BinaryPatchModifier` applies binary patches).
- **Packer**: Packs modified children back into their parent (e.g., `ElfPacker` rebuilds an ELF file).

## Service System

```mermaid
graph TD
    subgraph "Service System"
        IDService["ID Service"]
        DataService["Data Service"]
        ResourceService["Resource Service"]
        JobService["Job Service"]
        ComponentLocator["Component Locator"]
        
        OFRAKContext -->|uses| IDService
        OFRAKContext -->|uses| DataService
        OFRAKContext -->|uses| ResourceService
        OFRAKContext -->|uses| JobService
        OFRAKContext -->|uses| ComponentLocator
        
        IDService -->|generates| IDs["Resource and Job IDs"]
        DataService -->|manages| BinaryData["Binary Data"]
        ResourceService -->|manages| ResourceModels["Resource Models"]
        JobService -->|manages| Jobs["Jobs"]
        ComponentLocator -->|finds| Components["Components"]
    end
```

Sources: [ofrak_core/ofrak/ofrak_context.py:50-57](), [ofrak_core/ofrak/ofrak_context.py:175-189]()

Services provide functionality to the OFRAK context:

- **ID Service**: Generates unique IDs for resources and jobs.
- **Data Service**: Manages binary data associated with resources.
- **Resource Service**: Manages resource metadata.
- **Job Service**: Manages jobs and tasks.
- **Component Locator**: Locates components for specific operations.

## User Interfaces

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        GUI["GUI Server"]
        ProgramAPI["Python API"]
        
        CLI -->|uses| OFRAK
        GUI -->|uses| OFRAK
        ProgramAPI -->|uses| OFRAK
        
        CLI -->|commands| List["list"]
        CLI -->|commands| Deps["deps"]
        CLI -->|commands| Identify["identify"]
        CLI -->|commands| Unpack["unpack"]
        CLI -->|commands| GUICmd["gui"]
        
        GUI -->|features| ResourceTree["Resource Tree"]
        GUI -->|features| HexView["Hex View"]
        GUI -->|features| ComponentExecution["Component Execution"]
    end
```

Sources: [ofrak_core/ofrak/cli/ofrak_cli.py](), [ofrak_core/ofrak/cli/command/gui.py](), [ofrak_core/ofrak/cli/command/identify.py](), [ofrak_core/ofrak/cli/command/unpack.py](), [ofrak_core/ofrak/__main__.py](), [frontend/backend/ofrak_server.Dockerfile]()

OFRAK provides multiple interfaces:

- **Command Line Interface**: Access OFRAK through command-line commands like `ofrak identify`, `ofrak unpack`, etc.
- **GUI Server**: A web-based interface for interactive analysis.
- **Python API**: Use OFRAK programmatically in Python scripts.

## Disassembler Backends

```mermaid
graph LR
    subgraph "Disassembler Backends"
        Ghidra["Ghidra Backend"]
        Angr["Angr Backend"]
        BinaryNinja["Binary Ninja Backend"]
        Capstone["Capstone Backend"]
        
        OFRAKContext -.->|can use| Ghidra
        OFRAKContext -.->|can use| Angr
        OFRAKContext -.->|can use| BinaryNinja
        OFRAKContext -.->|can use| Capstone
        
        Ghidra -->|provides| GhidraAnalysis["Ghidra Analysis"]
        Ghidra -->|provides| GhidraDecompilation["Decompilation"]
        
        Angr -->|provides| AngrAnalysis["Angr Analysis"]
        Angr -->|provides| SymbolicExecution["Symbolic Execution"]
        
        BinaryNinja -->|provides| BNAnalysis["Binary Ninja Analysis"]
        Capstone -->|provides| Disassembly["Disassembly"]
    end
```

Sources: [disassemblers/ofrak_ghidra/CHANGELOG.md](), [ofrak-dev.yml](), [ofrak-angr.yml](), [ofrak_core/ofrak/cli/ofrak_cli.py:19-25]()

OFRAK integrates with various disassembler backends:

- **Ghidra**: Provides advanced code analysis and decompilation.
- **Angr**: Offers symbolic execution capabilities.
- **Binary Ninja**: Provides binary analysis features.
- **Capstone**: A lightweight disassembly engine.

## Typical Workflow

```mermaid
flowchart TD
    subgraph "OFRAK Workflow"
        Start["Start"] -->|"Create OFRAK instance"| OFRAK["OFRAK"]
        OFRAK -->|"Create OFRAK context"| Context["OFRAKContext"]
        Context -->|"Create root resource"| RootResource["Root Resource"]
        RootResource -->|"Identify"| IdentifiedResource["Identified Resource"]
        IdentifiedResource -->|"Unpack"| ChildResources["Child Resources"]
        ChildResources -->|"Analyze"| AnalyzedResources["Analyzed Resources"]
        ChildResources -->|"Modify"| ModifiedResources["Modified Resources"]
        ModifiedResources -->|"Pack"| PackedResource["Packed Resource"]
        PackedResource -->|"Save"| End["End"]
    end
```

Sources: [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb:137-153](), [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:320-352](), [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:302-339]()

A typical workflow in OFRAK involves:

1. **Creating an OFRAK instance and context**
2. **Creating a root resource** from a file or binary data
3. **Identifying** the type of the resource
4. **Unpacking** the resource into its constituent parts
5. **Analyzing** the parts to extract information
6. **Modifying** the parts
7. **Packing** the modified parts back together
8. **Saving** the result to a file

## Resource Processing Flow

```mermaid
flowchart LR
    subgraph "Resource Processing"
        BinaryData["Binary Data"] --> Identifier["Identifier"]
        Identifier -->|"tags resource"| TaggedResource["Tagged Resource"]
        TaggedResource --> Unpacker["Unpacker"]
        Unpacker -->|"creates children"| ChildResources["Child Resources"]
        ChildResources --> Analyzer["Analyzer"]
        Analyzer -->|"adds attributes"| AnalyzedResources["Analyzed Resources"]
        AnalyzedResources --> Modifier["Modifier"]
        Modifier -->|"modifies data"| ModifiedResources["Modified Resources"]
        ModifiedResources --> Packer["Packer"]
        Packer -->|"reconstructs"| FinalBinary["Final Binary"]
    end
```

Sources: [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb:137-153](), [ofrak_core/ofrak/core/strings.py:122-152](), [ofrak_core/test_ofrak/components/test_string.py:37-57]()

The resource processing flow illustrates how components transform resources:

1. **Identifier** tags a resource with its type
2. **Unpacker** creates child resources
3. **Analyzer** adds attributes to resources
4. **Modifier** modifies resource data
5. **Packer** reconstructs the final binary

## Dependency System

```mermaid
graph TD
    subgraph "Dependency System"
        OFRAK -->|discovers| Components["Components"]
        Components -->|have| Dependencies["External Dependencies"]
        OFRAK -->|checks| Dependencies
        Dependencies -->|examples| LibMagic["libmagic"]
        Dependencies -->|examples| Java["Java"]
        Dependencies -->|examples| ApkTool["ApkTool"]
        Dependencies -->|examples| Ghidra["Ghidra"]
    end
```

Sources: [ofrak_core/ofrak/core/apk.py:20-27](), [ofrak_core/ofrak/ofrak_context.py:219-244](), [ofrak_core/ofrak/cli/command/deps.py]()

OFRAK has a dependency system to manage external tools:

- Components can specify external dependencies
- OFRAK can check if dependencies are installed
- Components can be excluded if their dependencies are missing
- The CLI provides a `deps` command to check and install dependencies

## Package Structure

```mermaid
graph TD
    subgraph "Package Structure"
        OfrakType["ofrak_type"]
        OfrakIO["ofrak_io"]
        OfrakPatchMaker["ofrak_patch_maker"]
        OfrakCore["ofrak_core"]
        OfrakGhidra["ofrak_ghidra"]
        OfrakAngr["ofrak_angr"]
        OfrakCapstone["ofrak_capstone"]
        OfrakBinaryNinja["ofrak_binary_ninja"]
        Frontend["frontend"]
        
        OfrakType --> OfrakIO
        OfrakType --> OfrakPatchMaker
        OfrakIO --> OfrakCore
        OfrakPatchMaker --> OfrakCore
        OfrakCore --> OfrakGhidra
        OfrakCore --> OfrakAngr
        OfrakCore --> OfrakCapstone
        OfrakCore --> OfrakBinaryNinja
        OfrakCore --> Frontend
    end
```

Sources: [ofrak-dev.yml:4-15](), [ofrak-angr.yml:4-13](), [ofrak_core/requirements.txt](), [disassemblers/ofrak_ghidra/requirements.txt]()

OFRAK is organized into several packages:

- **ofrak_type**: Core types and interfaces
- **ofrak_io**: I/O utilities
- **ofrak_patch_maker**: Tools for creating and applying patches
- **ofrak_core**: The main OFRAK framework
- **Disassembler backends**: ofrak_ghidra, ofrak_angr, ofrak_capstone, ofrak_binary_ninja
- **Frontend**: GUI and web interface

## Deployment Options

```mermaid
graph TD
    subgraph "Deployment Options"
        PyPI["PyPI Installation"]
        SourceInstall["Source Installation"]
        DockerInstall["Docker Installation"]
        
        PyPI -->|installs| OfrakCore["ofrak_core"]
        SourceInstall -->|builds| OfrakCore
        SourceInstall -->|builds| OfrakType["ofrak_type"]
        SourceInstall -->|builds| OfrakIO["ofrak_io"]
        SourceInstall -->|builds| OfrakPatchMaker["ofrak_patch_maker"]
        DockerInstall -->|contains| OfrakCore
        DockerInstall -->|contains| OfrakGhidra["ofrak_ghidra"]
        DockerInstall -->|contains| Frontend["frontend"]
    end
```

Sources: [frontend/backend/ofrak_server.Dockerfile](), [frontend/backend/nginx.conf](), [frontend/nginx.conf](), [ofrak-dev.yml]()

OFRAK can be deployed in multiple ways:

- **PyPI Installation**: Install OFRAK packages from PyPI
- **Source Installation**: Build OFRAK from source
- **Docker Installation**: Use pre-built Docker images with various backends

## Conclusion

OFRAK's architecture is designed to be modular and extensible, with clear separation between resources, components, and services. This design allows for easy integration of new components and services, as well as integration with various disassembler backends.

The workflow and resource processing flow demonstrate how these components work together to analyze and modify binary files, while the dependency system and package structure show how OFRAK is organized and deployed.

---

# Page: Components

# Components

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



Components are the fundamental processing units in OFRAK that perform operations on resources. They form the backbone of OFRAK's functionality for analyzing, unpacking, modifying, and reconstructing binary data. This page describes the OFRAK Component system, including the different types of components, their lifecycle, and how they interact with resources.

For information on the resources that components operate on, see [Resource System](#1.3).

## Component Types

OFRAK defines five types of components, each serving a specific role in the binary analysis and modification workflow:

```mermaid
classDiagram
    class Component {
        +targets: tuple
        +id: bytes
        +run(resource, config)
    }
    
    class Identifier {
        +identify(resource, config)
    }
    
    class Analyzer {
        +outputs: tuple
        +analyze(resource, config)
    }
    
    class Unpacker {
        +children: tuple
        +unpack(resource, config)
    }
    
    class Modifier {
        +modify(resource, config)
    }
    
    class Packer {
        +pack(resource, config)
    }
    
    Component <|-- Identifier
    Component <|-- Analyzer
    Component <|-- Unpacker
    Component <|-- Modifier
    Component <|-- Packer
    
    class MagicIdentifier {
        +targets: GenericBinary
        +identify()
    }
    
    class ApkIdentifier {
        +targets: (JavaArchive, ZipArchive)
        +identify()
    }
    
    class AsciiStringAnalyzer {
        +targets: AsciiString
        +outputs: AsciiString
        +analyze()
    }
    
    class ApkUnpacker {
        +targets: Apk
        +children: (File, Folder)
        +unpack()
    }
    
    class StringPatchingModifier {
        +targets: GenericText
        +modify()
    }
    
    class ApkPacker {
        +targets: Apk
        +pack()
    }
    
    Identifier <|-- MagicIdentifier
    Identifier <|-- ApkIdentifier
    Analyzer <|-- AsciiStringAnalyzer
    Unpacker <|-- ApkUnpacker
    Modifier <|-- StringPatchingModifier
    Packer <|-- ApkPacker
```

Sources: [ofrak_core/ofrak/core/strings.py:109-119](), [ofrak_core/ofrak/core/apk.py:207-236](), [ofrak_core/ofrak/core/apk.py:80-116](), [ofrak_core/ofrak/core/strings.py:33-46]()

### Identifiers

Identifiers determine what type of data a resource represents and tag it appropriately. They're typically run automatically when a resource is created or unpacked.

Example: `MagicIdentifier` uses libmagic to identify file types based on their content and tags them accordingly. For instance, it might tag a file as an `Elf` binary.

### Analyzers

Analyzers extract information from resources without changing them. They produce views (attributes) that describe aspects of a resource.

Example: `AsciiStringAnalyzer` analyzes a string resource and outputs an `AsciiString` view containing the decoded string content.

### Unpackers

Unpackers break down a resource into its constituent parts, creating child resources. Unpackers are often run after identifiers to decompose a resource into its components.

Example: `ElfUnpacker` unpacks an ELF binary into its sections, headers, and segments as child resources.

### Modifiers

Modifiers change a resource in some way, typically by applying patches to the binary data.

Example: `StringFindReplaceModifier` finds and replaces string patterns in a binary resource.

### Packers

Packers rebuild a resource from its constituent parts, effectively performing the inverse operation of unpackers. Packers are used to reconstruct a modified binary.

Example: `ApkPacker` rebuilds and optionally signs an APK file from its unpacked components.

Sources: [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb:137-153]()

## Component Execution Flow

The typical workflow when a component runs on a resource follows this sequence:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "Resource" as Resource
    participant "OFRAKContext" as Context
    participant "ComponentLocator" as Locator
    participant "Component" as Component
    
    User->>Resource: run(component_class, config)
    Resource->>Context: run_component(component_class, resource, config)
    Context->>Locator: get_by_id(component_id)
    Locator-->>Context: return component
    Context->>Component: verify_targets(resource)
    Component-->>Context: verification result
    
    alt Identifier Component
        Context->>Component: identify(resource, config)
        Component->>Resource: add_tag(tag)
    else Analyzer Component
        Context->>Component: analyze(resource, config)
        Component->>Resource: create_view(view_class, attributes)
    else Unpacker Component
        Context->>Component: unpack(resource, config)
        Component->>Resource: create_child(data, tags)
    else Modifier Component
        Context->>Component: modify(resource, config)
        Component->>Resource: queue_patch(range, data)
    else Packer Component
        Context->>Component: pack(resource, config)
        Component->>Resource: process children recursively
    end
    
    Component-->>Context: return result
    Context-->>Resource: return ComponentRunResult
    Resource-->>User: return ComponentRunResult
```

Sources: [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb:67-104](), [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:339-351](), [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:302-340]()

## Component Attributes

Components have several key attributes that define their behavior:

- `targets`: A tuple of resource tags that this component can operate on
- `id`: A unique identifier for the component (typically auto-generated)
- `external_dependencies`: Tools that this component depends on

Additionally, specific component types have their own attributes:

- Analyzers have `outputs`: A tuple of resource view types that this analyzer can produce
- Unpackers have `children`: A tuple of resource tags that this unpacker can create

Example of component attributes from `ApkUnpacker`:

```python
targets = (Apk,)
children = (File, Folder)
external_dependencies = (APKTOOL,)
```

Sources: [ofrak_core/ofrak/core/apk.py:87-89]()

## Component Configuration

Components can define configuration classes to customize their behavior. These configuration classes inherit from `ComponentConfig` and define parameters that control how the component operates.

Example from `StringPatchingConfig`:

```python
@dataclass
class StringPatchingConfig(ComponentConfig):
    offset: int
    string: str
    null_terminate: bool = False
```

This configuration is used with the corresponding component:

```python
await resource.run(StringPatchingModifier, StringPatchingConfig(10, "Hello, World!"))
```

Sources: [ofrak_core/ofrak/core/strings.py:18-31](), [ofrak_core/test_ofrak/components/test_string.py:60-61]()

## Auto-Running Components

OFRAK can automatically run certain components based on resource tags and operations:

1. When a resource is created or modified, OFRAK can automatically run identifiers to tag the resource.
2. When `resource.unpack()` is called, OFRAK automatically selects and runs an appropriate unpacker based on the resource's tags.
3. When `resource.analyze(view_type)` is called, OFRAK selects and runs an analyzer that can produce the requested view type.

Example from tutorial notebook where `unpack_recursively()` automatically runs multiple components:

```
components run: [b'ElfDynamicSectionUnpacker', b'ElfPointerArraySectionUnpacker', 
                 b'ElfRelaUnpacker', b'ElfSymbolUnpacker', b'ElfUnpacker', 
                 b'MagicIdentifier']
```

Sources: [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb:122-130]()

## External Dependencies

Components can declare external tools they depend on using the `external_dependencies` attribute. This allows OFRAK to check if all required tools are installed before running a component.

Examples:

```python
APKTOOL = ComponentExternalTool("apktool", "https://ibotpeaches.github.io/Apktool/", "-version")
JAVA = ComponentExternalTool(
    "java",
    "https://openjdk.org/projects/jdk/17/",
    "-help",
    apt_package="openjdk-17-jdk",
    brew_package="openjdk@17",
)

class ApkUnpacker(Unpacker[None]):
    targets = (Apk,)
    children = (File, Folder)
    external_dependencies = (APKTOOL,)
```

Sources: [ofrak_core/ofrak/core/apk.py:20-27](), [ofrak_core/ofrak/core/apk.py:80-90]()

## Component Results

When a component is run, it returns a `ComponentRunResult` object that contains information about the execution:

- `resources_created`: Resources created by the component
- `resources_modified`: Resources modified by the component
- `components_run`: Components that were run during the execution

Example from tutorial notebook:

```python
print(f"{len(unpack_result.resources_created)} resources created")
print(f"{len(unpack_result.resources_modified)} resources modified")
print(f"components run: {sorted(unpack_result.components_run)}")
```

Sources: [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb:102-104](), [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:115-118]()

## Practical Component Usage Examples

The following examples demonstrate how components are used in practice:

### Running a Specific Component

```python
# Run a string patching modifier with specific configuration
await resource.run(StringPatchingModifier, StringPatchingConfig(10, "Hello, World!"))
```

### Automatic Component Selection

```python
# Unpacking automatically selects and runs appropriate components
await resource.unpack_recursively()

# Analyzing automatically selects and runs an appropriate analyzer
program_attributes = await resource.analyze(ProgramAttributes)
```

### Component Chain Example

A typical OFRAK workflow chains multiple components together:

```python
# Create a resource from a file
root_resource = await ofrak_context.create_root_resource_from_file("hello_world")

# Unpack it recursively (runs identifiers and unpackers)
await root_resource.unpack_recursively()

# Analyze it to get specific information
elf_view = await root_resource.view_as(Elf)
program_header = await elf_view.get_program_headers()

# Modify it
await program_header.resource.run(
    ElfProgramHeaderModifier,
    ElfProgramHeaderModifierConfig(p_flags=new_flags)
)

# Pack it back together
await root_resource.pack()

# Save it to disk
await root_resource.flush_data_to_disk("modified_hello_world")
```

Sources: [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:339-351](), [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:302-340]()

## Creating Custom Components

To create a custom component, you need to:

1. Choose the appropriate component base class (Identifier, Analyzer, Unpacker, Modifier, or Packer)
2. Define the required attributes (targets, outputs, children, etc.)
3. Implement the required method (identify, analyze, unpack, modify, or pack)
4. Optionally define a configuration class

Example of a custom string patching modifier:

```python
@dataclass
class StringPatchingConfig(ComponentConfig):
    offset: int
    string: str
    null_terminate: bool = False

class StringPatchingModifier(Modifier[StringPatchingConfig]):
    """
    Patch a string in a resource at a given offset, based on the provided configuration.
    """

    id = b"StringPatchingModifier"
    targets = (GenericText,)

    async def modify(self, resource: Resource, config: StringPatchingConfig):
        new_data = config.string.encode("utf-8")
        if config.null_terminate:
            new_data += b"\x00"
        patch_config = BinaryPatchConfig(config.offset, new_data)
        await resource.run(BinaryPatchModifier, patch_config)
```

Sources: [ofrak_core/ofrak/core/strings.py:18-46]()

## Best Practices for Components

When creating and using components:

1. Be specific with `targets` to avoid running components on incompatible resources
2. Use appropriate error handling, especially for external tool dependencies
3. Document component configuration parameters and expected behavior
4. Create specialized components for specific tasks rather than generic ones
5. Consider dependency chains when designing component workflows

---

# Page: Resource System

# Resource System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disassemblers/ofrak_ghidra/CHANGELOG.md](disassemblers/ofrak_ghidra/CHANGELOG.md)
- [ofrak_core/ofrak/__init__.py](ofrak_core/ofrak/__init__.py)
- [ofrak_core/ofrak/core/strings.py](ofrak_core/ofrak/core/strings.py)
- [ofrak_core/ofrak/model/resource_model.py](ofrak_core/ofrak/model/resource_model.py)
- [ofrak_core/ofrak/model/viewable_tag_model.py](ofrak_core/ofrak/model/viewable_tag_model.py)
- [ofrak_core/ofrak/resource.py](ofrak_core/ofrak/resource.py)
- [ofrak_core/ofrak/service/dependency_handler.py](ofrak_core/ofrak/service/dependency_handler.py)
- [ofrak_core/test_ofrak/components/assets/elf/libc_elf_dyn_lib](ofrak_core/test_ofrak/components/assets/elf/libc_elf_dyn_lib)
- [ofrak_core/test_ofrak/components/test_string.py](ofrak_core/test_ofrak/components/test_string.py)
- [ofrak_core/test_ofrak/service/dependency_handler/test_dependency_handler.py](ofrak_core/test_ofrak/service/dependency_handler/test_dependency_handler.py)
- [ofrak_core/test_ofrak/service/resource_service/conftest.py](ofrak_core/test_ofrak/service/resource_service/conftest.py)
- [ofrak_core/test_ofrak/unit/test_data_attributes.py](ofrak_core/test_ofrak/unit/test_data_attributes.py)
- [ofrak_core/test_ofrak/unit/test_resource_model.py](ofrak_core/test_ofrak/unit/test_resource_model.py)
- [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb](ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb)
- [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb](ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb)
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb](ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb)

</details>



The Resource System is the fundamental data structure in OFRAK. Resources represent binary data along with associated metadata, forming the foundation that all other parts of the framework build upon. This document explains the Resource abstraction, including its structure, hierarchy, operations, and dependencies.

For information about Components that operate on Resources, see the [Components](#1.2) page.

## Resource Structure

A Resource in OFRAK has several core components:

- **Data**: The binary data that the Resource represents
- **Tags**: Categories or labels that describe what type of data the Resource contains
- **Attributes**: Additional metadata that provides information about the Resource
- **Dependencies**: Relationships between Resources that track how they depend on each other

Resources are backed by a ResourceModel, which stores all the metadata associated with the Resource. The Resource class provides methods for interacting with this data.

```mermaid
classDiagram
    class Resource {
        +get_id() bytes
        +get_data() bytes
        +get_data_id() Optional[bytes]
        +get_tags() Set[ResourceTag]
        +has_tag(tag: ResourceTag) bool
        +get_attributes(attributes_type: Type[RA]) Optional[RA]
        +add_tag(*tags: ResourceTag)
        +add_attributes(attributes: ResourceAttributes)
        +add_view(view: ResourceViewInterface)
        +create_child(tags, attributes, data, data_range) Resource
        +view_as(viewable_tag: Type[RV]) RV
        +unpack() ComponentRunResult
        +analyze(resource_attributes: Type[RA]) RA
        +run(component_type: Type[ComponentInterface[CC]], config: CC) ComponentRunResult
    }
    
    class ResourceModel {
        +id: bytes
        +data_id: Optional[bytes]
        +parent_id: Optional[bytes]
        +tags: Set[ResourceTag]
        +attributes: Dict[Type[RA], RA]
        +data_dependencies: Dict[ResourceAttributeDependency, Set[Range]]
        +attribute_dependencies: Dict[Type[ResourceAttributes], Set[ResourceAttributeDependency]]
        +component_versions: Dict[bytes, int]
        +components_by_attributes: Dict[Type[ResourceAttributes], Tuple[bytes, int]]
    }
    
    class ResourceTag {
        +caption(attributes: Dict[Type[ResourceAttributes], ResourceAttributes]) str
        +tag_classes() Set[ResourceTag]
    }
    
    class ResourceAttributes {
        +DATACLASS_PARAMS: Dict
        +get_indexable_attributes() List[ResourceIndexedAttribute]
        +replace_updated(resource_attributes: RA, updated_attributes: Any) RA
    }
    
    class ResourceIndexedAttribute {
        +fget: Callable[[Any], X]
        +uses_indexes: Iterable[ResourceIndexedAttribute]
        +used_by_indexes: List[ResourceIndexedAttribute]
        +index_name: str
        +get_value(index_holder: ResourceModel) Optional[X]
    }
    
    Resource --> ResourceModel : uses
    ResourceModel --> ResourceTag : has many
    ResourceModel --> ResourceAttributes : has many
    ResourceAttributes --> ResourceIndexedAttribute : has many
```

Sources: [ofrak_core/ofrak/resource.py](ofrak_core/ofrak/resource.py), [ofrak_core/ofrak/model/resource_model.py](ofrak_core/ofrak/model/resource_model.py)

## Resource Hierarchy

Resources in OFRAK form a tree structure. When a Resource is unpacked, it creates child Resources that may represent parts of the parent Resource's data.

There are three ways a child Resource can be related to its parent:

1. **Mapped Resources**: The child maps to a specific range of its parent's data. For example, an ELF section maps to a range of bytes in the ELF file.

2. **Unmapped Resources**: The child has its own data, not directly mapped to its parent. For example, a file extracted from an archive has its own data.

3. **Dataless Resources**: The child has no data. This is rare but can be useful for organizational purposes.

```mermaid
graph TD
    Root["Resource: ELF Binary"] --> ElfHeader["Resource: ELF Header"]
    Root --> ElfProgramHeaders["Resource: ELF Program Headers"]
    Root --> ElfSections["Resource: ELF Sections"]
    ElfSections --> TextSection["Resource: .text Section"]
    ElfSections --> DataSection["Resource: .data Section"]
    TextSection --> ComplexBlocks["Resource: Complex Blocks"]
    ComplexBlocks --> BasicBlocks["Resource: Basic Blocks"]
    BasicBlocks --> Instructions["Resource: Instructions"]
    DataSection --> Strings["Resource: Strings"]
```

Sources: [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb](ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb)

## Resource Creation and Child Relationships

Creating child resources is a common operation in OFRAK, especially when unpacking a resource. The `create_child` method is the primary way to create a child resource:

```python
async def create_child(
    self,
    tags: Iterable[ResourceTag] = None,
    attributes: Iterable[ResourceAttributes] = None,
    data: Optional[bytes] = None,
    data_range: Optional[Range] = None,
) -> "Resource":
    # ... implementation ...
```

The relationship between a child and its parent's data is determined by the `data` and `data_range` parameters:

| `data_range` param not `None` | `data_range` param `None` |
|-------------------------------|---------------------------|
| `data` param not `None` | Not allowed | Child unmapped, child's data set to `data` |
| `data` param `None` | Child mapped, parent's data untouched | Child is dataless |

Sources: [ofrak_core/ofrak/resource.py:634-666](ofrak_core/ofrak/resource.py:634-666)

## Resource Views

Resources can be viewed as different types via resource views. A resource view provides a type-specific interface for interacting with a Resource. For example, an ELF view provides methods for accessing ELF-specific information.

Resource views are created using the `view_as` method, which takes a ViewableResourceTag as its argument:

```python
# Get an ELF view of a Resource
elf_view = await resource.view_as(Elf)

# Use ELF-specific methods
header = await elf_view.get_header()

# Get back to the original Resource
resource = elf_view.resource
```

```mermaid
sequenceDiagram
    participant Client
    participant Resource
    participant ElfView
    participant ResourceModel
    
    Client->>Resource: view_as(Elf)
    Resource->>Resource: _view_as(Elf)
    Resource->>Resource: has_tag(Elf)
    Resource->>Resource: Check if attributes for view exist
    Resource->>Resource: _analyze_attributes if necessary
    Resource->>ElfView: create(ResourceModel)
    ElfView->>ElfView: set resource
    Resource->>Client: Return ElfView
    
    Client->>ElfView: get_header()
    ElfView->>Resource: get_data()
    Resource->>ResourceModel: get data_id
    Resource->>Client: Return ElfHeader
```

Sources: [ofrak_core/ofrak/resource.py:768-835](ofrak_core/ofrak/resource.py:768-835), [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb](ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb)

## Resource Operations

Resources support several operations that form the basis of OFRAK's analysis and modification workflow:

### Creating Resources

Resources are typically created from files or binary data:

```python
# Create a root Resource from a file
root_resource = await context.create_root_resource_from_file("example.bin")

# Create a child Resource
child_resource = await root_resource.create_child(
    tags=(SomeTag,),
    attributes=(some_attribute,),
    data_range=Range(0, 10)  # Maps to the first 10 bytes of the parent
)
```

### Unpacking Resources

Unpacking a Resource involves identifying its type and breaking it down into its constituent parts. This is done by running Unpacker components on the resource:

```python
# Unpack a Resource
await resource.unpack()

# Recursively unpack a Resource and all its descendants
await resource.unpack_recursively()
```

The `unpack` method is a shorthand for running all Identifiers and Unpackers on the resource:

```python
async def unpack(self) -> ComponentRunResult:
    """
    Unpack the resource.

    :return: A ComponentRunResult containing information on resources affected by the component
    """
    return await self.auto_run(all_identifiers=True, all_unpackers=True)
```

Sources: [ofrak_core/ofrak/resource.py:456-462](ofrak_core/ofrak/resource.py:456-462)

### Analyzing Resources

Analyzing a Resource involves extracting information from it. This is done by running Analyzer components on the resource:

```python
# Analyze a Resource to get specific attributes
attributes = await resource.analyze(SomeAttributes)
```

The `analyze` method checks if the resource already has the requested attributes. If not, it runs the appropriate Analyzer to get them:

```python
async def analyze(self, resource_attributes: Type[RA]) -> RA:
    """
    Analyze the resource for a specific resource attribute.

    :param Type[RA] resource_attributes:

    :return:
    """
    attributes = self._check_attributes(resource_attributes)
    if attributes is None:
        await self._analyze_attributes((resource_attributes,))
        return self.get_attributes(resource_attributes)
    else:
        return attributes
```

Sources: [ofrak_core/ofrak/resource.py:464-477](ofrak_core/ofrak/resource.py:464-477)

### Modifying Resources

Modifying a Resource involves changing its data or metadata. This is done by running Modifier components on the resource:

```python
# Run a modifier on a Resource
await resource.run(SomeModifier, SomeConfig)
```

Sources: [ofrak_core/ofrak/resource.py:379-409](ofrak_core/ofrak/resource.py:379-409)

### Packing Resources

Packing a Resource involves rebuilding it after its parts have been modified. This is done by running Packer components on the resource:

```python
# Pack a Resource
await resource.pack()

# Recursively pack a Resource and all its descendants
await resource.pack_recursively()
```

The `pack` method is a shorthand for running all Packers on the resource.

Sources: [ofrak_core/ofrak/resource.py:485-491](ofrak_core/ofrak/resource.py:485-491)

```mermaid
flowchart TD
    CreateResource["Create Resource"] --> IdentifyResource["Identify Resource Type"]
    IdentifyResource --> UnpackResource["Unpack Resource"]
    UnpackResource --> AnalyzeResource["Analyze Resource"]
    AnalyzeResource --> ModifyResource["Modify Resource"]
    ModifyResource --> PackResource["Pack Resource"]
    PackResource --> SaveResource["Save Resource"]
    
    IdentifyResource -->|Uses| Identifiers["Identifiers"]
    UnpackResource -->|Uses| Unpackers["Unpackers"]
    AnalyzeResource -->|Uses| Analyzers["Analyzers"]
    ModifyResource -->|Uses| Modifiers["Modifiers"]
    PackResource -->|Uses| Packers["Packers"]
```

Sources: [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb](ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb)

## Resource Attributes and Tags

Resources have two primary types of metadata: tags and attributes.

### Tags

Tags are used to categorize resources and indicate what types of operations can be performed on them. A resource can have multiple tags.

Tags are implemented as classes that inherit from `ResourceTag`. For example:

```python
class Elf(ResourceTag):
    """Tag for Executable and Linkable Format (ELF) files."""
```

Tags can be added to a resource using the `add_tag` method:

```python
resource.add_tag(Elf)
```

### Attributes

Attributes provide additional metadata about a resource. Attributes are typically created by Analyzer components and stored in the resource's model.

Attributes are implemented as classes that inherit from `ResourceAttributes`. For example:

```python
@dataclass
class ElfHeader(ResourceAttributes):
    """Attributes representing an ELF header."""
    e_type: int
    e_machine: int
    e_version: int
    e_entry: int
    e_phoff: int
    e_shoff: int
    e_flags: int
    e_ehsize: int
    e_phentsize: int
    e_phnum: int
    e_shentsize: int
    e_shnum: int
    e_shstrndx: int
```

Attributes can be added to a resource using the `add_attributes` method and retrieved using the `get_attributes` method.

### Indexable Attributes

Attributes can be made indexable, which allows them to be used in resource filters and sorts. This is done using the `@index` decorator:

```python
@dataclass
class Data(ResourceAttributes):
    """Information about the raw binary data of a resource."""
    _offset: int
    _length: int

    @index
    def Offset(self) -> int:
        """
        :return: The offset of this resource in the root resource's data
        """
        return self._offset

    @index
    def Length(self) -> int:
        """
        :return: The length of this resource's data in bytes
        """
        return self._length
```

Sources: [ofrak_core/ofrak/model/resource_model.py:215-272](ofrak_core/ofrak/model/resource_model.py:215-272), [ofrak_core/test_ofrak/unit/test_data_attributes.py](ofrak_core/test_ofrak/unit/test_data_attributes.py)

## Resource Dependencies

OFRAK uses a dependency system to track relationships between Resources. This helps ensure that when a Resource is modified, any dependent resources are properly updated.

There are two types of dependencies:

1. **Data Dependencies**: When one Resource depends on the data of another Resource. For example, a string analysis may depend on the raw bytes of a data section.

2. **Attribute Dependencies**: When one Resource depends on the attributes of another Resource. For example, a cross-reference may depend on the virtual address of a function.

Dependencies are managed by the `DependencyHandler` class, which is responsible for:

- Creating dependencies between components and resources
- Creating dependencies between resources
- Invalidating dependencies when resources are modified

When a Resource is modified, its dependencies are invalidated. This ensures that analyses that depend on the modified data or attributes will be re-run the next time they are needed.

```mermaid
graph TD
    A["Resource A"] -->|"data_dependencies[dependency] = {Range(0x10, 0x20)}"| B["Resource B"]
    C["Resource C"] -->|"attribute_dependencies[AttributeType] = {dependency}"| A
    
    B --> D["Modify Data"]
    D --> E["DependencyHandler.handle_post_patch_dependencies()"]
    E --> F["Invalidate Resource A's component for AttributeType"]
    F --> G["Remove attribute_dependencies entry in Resource A"]
    G --> H["Mark Resource A as modified"]
    H --> I["Resource C needs to be re-analyzed"]
```

Sources: [ofrak_core/ofrak/service/dependency_handler.py](ofrak_core/ofrak/service/dependency_handler.py), [ofrak_core/test_ofrak/service/dependency_handler/test_dependency_handler.py](ofrak_core/test_ofrak/service/dependency_handler/test_dependency_handler.py)

## Example Usage

Here's an example of using resources to modify an ELF binary by making the executable section non-executable:

```python
async def make_elf_load_header_noexec(ofrak_context, input_filename, output_filename):
    # Create a root Resource from a file
    root_resource = await ofrak_context.create_root_resource_from_file(input_filename)
    
    # Unpack it recursively to create child Resources
    await root_resource.unpack_recursively()

    # Get an ELF view of the root Resource
    elf_view = await root_resource.view_as(Elf)
    
    # Find a specific program header
    exec_load_program_header = await get_exec_load_program_header(elf_view)
    
    # Modify the program header
    await make_program_header_noexec(exec_load_program_header)

    # Pack the Resource to rebuild it with the modifications
    await root_resource.pack()
    
    # Save the result to a file
    await root_resource.flush_data_to_disk(output_filename)
```

Sources: [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb](ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb)

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disassemblers/ofrak_ghidra/CHANGELOG.md](disassemblers/ofrak_ghidra/CHANGELOG.md)
- [docs/README.md](docs/README.md)
- [docs/environment-setup.md](docs/environment-setup.md)
- [docs/getting-started.md](docs/getting-started.md)
- [ofrak_core/ofrak/core/strings.py](ofrak_core/ofrak/core/strings.py)
- [ofrak_core/test_ofrak/components/assets/elf/libc_elf_dyn_lib](ofrak_core/test_ofrak/components/assets/elf/libc_elf_dyn_lib)
- [ofrak_core/test_ofrak/components/test_string.py](ofrak_core/test_ofrak/components/test_string.py)
- [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb](ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb)
- [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb](ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb)
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb](ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb)

</details>



This guide provides practical information for users who want to work with OFRAK, a powerful binary analysis and modification framework. It covers the basics of OFRAK's workflow, components, and common usage patterns. For installation instructions, see [Installation](#2.1), for CLI usage, see [Command Line Interface](#2.2), for using the GUI, see [GUI](#2.3), and for a step-by-step tutorial, see [Tutorial](#2.4).

## OFRAK Workflow

OFRAK uses a straightforward workflow for analyzing and modifying binaries:

```mermaid
flowchart LR
    subgraph "OFRAK Workflow"
        direction LR
        A["Create Resource"] --> B["Unpack"]
        B --> C["Analyze"]
        C --> D["Modify"]
        D --> E["Pack"]
        E --> F["Export"]
    end
```

Sources: [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb:144-147](), [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:321-330]()

1. **Create Resource**: Create an OFRAK resource from a source, typically a file on disk
2. **Unpack**: Decompose the resource into its constituent parts (using identifiers and unpackers)
3. **Analyze**: Extract information from resources (using analyzers)
4. **Modify**: Make changes to resources (using modifiers)
5. **Pack**: Reconstruct the resource from its modified children (using packers)
6. **Export**: Save the modified resource, typically to a file on disk

This workflow is flexible - you can skip steps or repeat them as needed for your specific use case.

## Core Concepts

### The Component System

OFRAK uses a component-based architecture to process resources. Each component has a specific role in the workflow:

```mermaid
classDiagram
    class "Component" {
        id: bytes
        targets: Tuple[Type[ResourceTag]]
        run(resource, config)
    }
    
    "Component" <|-- "Identifier"
    "Component" <|-- "Unpacker" 
    "Component" <|-- "Analyzer"
    "Component" <|-- "Modifier"
    "Component" <|-- "Packer"
    
    class "Identifier" {
        identify(resource, config) -> List[ResourceTag]
    }
    
    class "Unpacker" {
        unpack(resource, config)
    }
    
    class "Analyzer" {
        analyze(resource, config) -> ResourceAttributes
    }
    
    class "Modifier" {
        modify(resource, config)
    }
    
    class "Packer" {
        pack(resource, config)
    }
```

Sources: [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb:137-147]()

- **Identifiers**: Determine what type of data a resource contains
- **Unpackers**: Extract child resources from a parent resource
- **Analyzers**: Extract metadata and attributes from resources
- **Modifiers**: Change resource data or attributes
- **Packers**: Reconstruct a resource from its children

Components are executed automatically based on the resource's tags and the requested operation, or they can be manually run on specific resources.

### The Resource System

Resources are the fundamental data structures in OFRAK. They form a hierarchical tree representing the unpacked binary:

```mermaid
flowchart TD
    subgraph "Resource Hierarchy Example"
        Root["Root Resource (Binary File)"] --> ELF["ELF Resource"]
        ELF --> Header["ELF Header"]
        ELF --> ProgramHeaders["Program Headers"]
        ELF --> SectionHeaders["Section Headers"]
        ELF --> Sections["Sections"]
        Sections --> TextSection[".text Section (Code)"]
        Sections --> DataSection[".data Section"]
        TextSection --> Functions["Functions"]
        Functions --> Main["main() Function"]
        Main --> BasicBlocks["Basic Blocks"]
        BasicBlocks --> Instructions["Instructions"]
        DataSection --> Strings["Strings"]
    end
```

Sources: [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb:169-173](), [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:66-83]()

Resources have:
- **Binary data**: The actual bytes of the resource
- **Tags**: Mark what type of data the resource represents
- **Attributes**: Metadata about the resource
- **Children**: Nested resources that were unpacked from this resource

### Resource Views

Resource views provide type-specific functionality for resources. They act as an interface to perform operations specific to a certain type of resource:

```mermaid
flowchart LR
    subgraph "Resource View System"
        Resource["Resource"] -- "view_as(Elf)" --> ElfView["Elf View"]
        Resource -- "view_as(ComplexBlock)" --> ComplexBlockView["ComplexBlock View"]
        Resource -- "view_as(AsciiString)" --> StringView["AsciiString View"]
        
        ElfView -. "get_header()" .-> ElfHeader["ELF Header Data"]
        ElfView -. "get_program_headers()" .-> ProgramHeaders["Program Headers Data"]
        ComplexBlockView -. "Symbol" .-> FunctionName["Function Name"]
        StringView -. "Text" .-> StringText["String Text"]
        
        ElfView -- "resource" --> Resource
        ComplexBlockView -- "resource" --> Resource
        StringView -- "resource" --> Resource
    end
```

Sources: [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:135-167]()

To use a resource view:
1. Call `view_as(ViewType)` on a resource
2. Call type-specific methods on the view
3. Access the underlying resource via the `resource` attribute

## Common Tasks

### Unpacking a Binary

```python
# Create OFRAK context
ofrak = OFRAK()
context = await ofrak.create_ofrak_context()

# Create root resource from file
root_resource = await context.create_root_resource_from_file("binary_file")

# Unpack recursively
unpack_result = await root_resource.unpack_recursively()
```

Sources: [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb:42-67]()

### Navigating the Resource Tree

```python
# Get all direct children
children = await resource.get_children()

# Get all descendants
descendants = await resource.get_descendants()

# Filter resources by tag
elf_sections = await resource.get_descendants(
    r_filter=ResourceFilter.with_tags(ElfSection)
)

# Get a specific resource by attribute
main_function = await root_resource.get_only_descendant_as_view(
    v_type=ComplexBlock,
    r_filter=ResourceFilter(
        attribute_filters=(ResourceAttributeValueFilter(ComplexBlock.Symbol, "main"),)
    ),
)
```

Sources: [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:172-182]()

### Modifying Strings

OFRAK provides several ways to modify strings in binaries:

#### String Patching

```python
from ofrak.core.strings import StringPatchingModifier, StringPatchingConfig

# Patch a string at a specific offset
await resource.run(
    StringPatchingModifier,
    StringPatchingConfig(offset=0x1000, string="New string", null_terminate=True)
)
```

#### Find and Replace

```python
from ofrak.core.strings import StringFindReplaceModifier, StringFindReplaceConfig

# Find and replace all instances of a string
await resource.run(
    StringFindReplaceModifier,
    StringFindReplaceConfig(
        to_find="Original string",
        replace_with="New string",
        null_terminate=True,
        allow_overflow=False
    )
)
```

Sources: [ofrak_core/ofrak/core/strings.py:18-84](), [ofrak_core/test_ofrak/components/test_string.py:59-116]()

### Modifying Binary Data

For direct binary patching:

```python
from ofrak.core.binary import BinaryPatchModifier, BinaryPatchConfig

# Apply a binary patch at a specific offset
await resource.run(
    BinaryPatchModifier,
    BinaryPatchConfig(
        offset=0x1000,
        patch_bytes=b"\x90\x90\x90"  # NOP instructions
    )
)
```

Sources: [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:302-330]()

### Modifying Code

To modify code, you typically:
1. Identify the code resource (function, basic block, or instruction)
2. Use assembler service to generate new code bytes
3. Replace the existing code with the new code

```python
# Get a specific instruction
ret_instruction = await main_cb.resource.get_only_descendant_as_view(
    v_type=Instruction,
    r_filter=ResourceFilter(
        attribute_filters=(ResourceAttributeValueFilter(Instruction.Mnemonic, "ret"),)
    )
)

# Assemble a new instruction
program_attributes = await root_resource.analyze(ProgramAttributes)
assembler_service = KeystoneAssemblerService()
new_instruction_bytes = await assembler_service.assemble(
    assembly="jmp 0x1000",
    vm_addr=ret_instruction.virtual_address,
    program_attributes=program_attributes
)

# Replace the instruction
range_in_root = await ret_instruction.resource.get_data_range_within_root()
await root_resource.run(
    BinaryPatchModifier,
    BinaryPatchConfig(
        offset=range_in_root.start,
        patch_bytes=new_instruction_bytes
    )
)
```

Sources: [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:216-339]()

### Modifying ELF Files

To modify ELF-specific structures:

```python
# Get the ELF view
elf_view = await root_resource.view_as(Elf)

# Get program headers
program_headers = await elf_view.get_program_headers()

# Modify a program header
await program_header.resource.run(
    ElfProgramHeaderModifier,
    ElfProgramHeaderModifierConfig(p_flags=new_flags)
)
```

Sources: [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:303-313]()

### Packing and Saving

After making modifications, pack the resource and save it to disk:

```python
# Pack the resource
await root_resource.pack()

# Flush to disk
await root_resource.flush_data_to_disk("output_file")
```

Sources: [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:347-348]()

## Using OFRAK with Different Backends

OFRAK can use various disassembler backends for binary analysis:

```mermaid
flowchart LR
    subgraph "OFRAK Disassembler Backends"
        OFRAK["OFRAK Core"] --> Ghidra["Ghidra Backend"]
        OFRAK --> Angr["Angr Backend"]
        OFRAK --> BinaryNinja["Binary Ninja Backend"]
        OFRAK --> Capstone["Capstone Backend"]
        
        Ghidra --> GhidraAnalyzer["GhidraAnalysisIdentifier"]
        Ghidra --> ComplexBlockUnpacker["ComplexBlockUnpacker"]
        Ghidra --> BasicBlockUnpacker["GhidraBasicBlockUnpacker"]
        
        Angr --> AngrAnalyzer["AngrAnalysisIdentifier"]
        BinaryNinja --> BNAnalyzer["BinaryNinjaAnalysisIdentifier"]
        Capstone --> CapstoneDisassembler["CapstoneDisassembler"]
    end
```

Sources: [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:65-67](), [disassemblers/ofrak_ghidra/CHANGELOG.md:12-13]()

To use a specific backend:

```python
# For Ghidra
import ofrak_ghidra
ofrak.injector.discover(ofrak_ghidra)

# For Angr
import ofrak_angr
ofrak.injector.discover(ofrak_angr)

# For Capstone (often used alongside other backends)
import ofrak_capstone
ofrak.injector.discover(ofrak_capstone)
```

Each backend has different capabilities and performance characteristics. Ghidra provides the most comprehensive analysis but is slower, while Capstone is fast but provides less contextual information.

## Complete Example

Here's a complete example of a typical OFRAK workflow that modifies a binary to make an executable region non-executable:

```python
async def make_elf_load_header_noexec(ofrak_context, input_filename, output_filename):
    # Create resource from file
    root_resource = await ofrak_context.create_root_resource_from_file(input_filename)
    
    # Unpack the resource
    await root_resource.unpack_recursively()
    
    # Get ELF view to access ELF-specific functionality
    elf_view = await root_resource.view_as(Elf)
    
    # Find the executable LOAD program header
    exec_load_program_header = None
    for program_header in await elf_view.get_program_headers():
        if (
            program_header.p_type == ElfProgramHeaderType.LOAD.value
            and program_header.p_flags & MemoryPermissions.X.value
        ):
            exec_load_program_header = program_header
            break
    
    # Modify it to remove executable permission
    await exec_load_program_header.resource.run(
        ElfProgramHeaderModifier,
        ElfProgramHeaderModifierConfig(
            p_flags=exec_load_program_header.p_flags & ~MemoryPermissions.X.value
        ),
    )
    
    # Pack the resource
    await root_resource.pack()
    
    # Save to disk
    await root_resource.flush_data_to_disk(output_filename)
```

Sources: [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:339-351]()

## Next Steps

Now that you understand the basics of using OFRAK, you can:

1. Learn how to install OFRAK in [Installation](#2.1)
2. Explore the command-line interface in [Command Line Interface](#2.2)
3. Learn about the visual analysis tool in [GUI](#2.3)
4. Follow the step-by-step tutorial in [Tutorial](#2.4)

For more advanced usage and examples, refer to the examples directory in the OFRAK repository.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/environment-setup.md](docs/environment-setup.md)
- [docs/getting-started.md](docs/getting-started.md)
- [ofrak-ghidra.yml](ofrak-ghidra.yml)
- [ofrak_core/requirements-test.txt](ofrak_core/requirements-test.txt)
- [ofrak_core/setup.py](ofrak_core/setup.py)
- [ofrak_core/test_ofrak/components/test_patch_from_source.py](ofrak_core/test_ofrak/components/test_patch_from_source.py)
- [ofrak_core/test_ofrak/components/test_symbolic_analysis.py](ofrak_core/test_ofrak/components/test_symbolic_analysis.py)

</details>



This page guides you through installing OFRAK, a binary analysis and modification framework. The installation process may differ depending on your needs, with several approaches available: PyPI installation (recommended), source code installation, or Docker-based installation. For information about why to choose one method over another, see [User Guide](#2).

## Installation Methods Overview

```mermaid
flowchart TD
    subgraph "Installation Methods"
        direction TB
        PyPI["PyPI Installation"]
        Source["Source Installation"]
        Docker["Docker Installation"]
        
        PyPI -->|"Easiest, basic components"| EndUser["End User"]
        Source -->|"Development, customization"| Developer["Developer"]
        Docker -->|"Full environment, all dependencies"| FullSetup["Complete Setup"]
    end
    
    subgraph "Installation Components"
        OfrakCore["ofrak_core"]
        OfrakType["ofrak_type"]
        OfrakIO["ofrak_io"]
        OfrakPatchMaker["ofrak_patch_maker"]
        DisassemblerBackends["Disassembler Backends"]
        ExternalDeps["External Dependencies"]
        
        OfrakType --> OfrakIO
        OfrakIO --> OfrakCore
        OfrakPatchMaker --> OfrakCore
        OfrakCore --> DisassemblerBackends
        DisassemblerBackends --> ExternalDeps
    end
    
    PyPI -.->|"Installs"| OfrakCore
    PyPI -.->|"Auto-installs"| OfrakType
    PyPI -.->|"Auto-installs"| OfrakIO
    PyPI -.->|"Auto-installs"| OfrakPatchMaker
    
    Source -.->|"Manual install all"| OfrakCore
    Source -.->|"Manual install all"| DisassemblerBackends
    
    Docker -.->|"Includes everything"| ExternalDeps
```

Sources: [docs/environment-setup.md:5-14](), [ofrak_core/setup.py:70-83]()

## Prerequisites

Before installing OFRAK, ensure your system meets these requirements:

- **Python**: OFRAK supports Python 3.7 and above, with Python 3.8 recommended for testing and compatibility with all components (such as ofrak-angr, which requires Python ≥3.8)
- **Git LFS**: Required for source installation to correctly clone the repository
- **System dependencies**: Various tools depending on which OFRAK components you intend to use

Sources: [docs/environment-setup.md:3-4](), [docs/environment-setup.md:46-49]()

## PyPI Installation (Recommended)

The simplest way to install OFRAK is through PyPI:

```bash
pip install ofrak
```

This command installs the core `ofrak` package, along with its required dependencies:
- `ofrak_io` (≥1.0)
- `ofrak_type` (≥2.2.0rc0)
- `ofrak_patch_maker` (≥4.0.2rc0)
- Other Python dependencies specified in requirements.txt

You can verify your installation with:

```bash
ofrak list
```

This will display all installed OFRAK modules and components.

To install the optional disassembler backends, you can use:

```bash
pip install ofrak_angr ofrak_capstone
```

Sources: [docs/environment-setup.md:16-25](), [ofrak_core/setup.py:78-83]()

## OFRAK Package Structure

```mermaid
graph TD
    subgraph "Core Packages"
        OfrakType["ofrak_type"]
        OfrakIO["ofrak_io"]
        OfrakPatchMaker["ofrak_patch_maker"]
        OfrakCore["ofrak_core (ofrak)"]
    end
    
    subgraph "Disassembler Backends"
        OfrakGhidra["ofrak_ghidra"]
        OfrakAngr["ofrak_angr"]
        OfrakCapstone["ofrak_capstone"]
        OfrakBinaryNinja["ofrak_binary_ninja"]
    end
    
    subgraph "UI"
        Frontend["frontend (GUI)"]
    end
    
    OfrakType --> OfrakIO
    OfrakType --> OfrakPatchMaker
    OfrakIO --> OfrakCore
    OfrakPatchMaker --> OfrakCore
    
    OfrakCore --> OfrakGhidra
    OfrakCore --> OfrakAngr
    OfrakCore --> OfrakCapstone
    OfrakCore --> OfrakBinaryNinja
    OfrakCore --> Frontend
```

Sources: [ofrak-ghidra.yml:4-14](), [ofrak_core/setup.py:78-83]()

## Source Installation

Installing from source gives you more control and is useful for development:

1. Clone the repository:
   ```bash
   git clone https://github.com/redballoonsecurity/ofrak.git
   cd ofrak
   git lfs install && git lfs pull  # If Git LFS wasn't installed before cloning
   ```

2. Install packages in this recommended order:
   ```bash
   cd ofrak_type && make develop
   cd ../ofrak_io && make develop
   cd ../ofrak_patch_maker && make develop
   cd ../ofrak_core && make develop
   ```

3. Optionally install additional components:
   ```bash
   # Install any/all of these as needed
   cd ../frontend && make develop
   cd ../disassemblers/ofrak_angr && make develop
   cd ../disassemblers/ofrak_capstone && make develop
   cd ../disassemblers/ofrak_ghidra && make develop
   cd ../disassemblers/ofrak_binary_ninja && make develop
   ```

If you don't have `make` installed, the `make develop` command typically runs `pip install -e .` in each directory.

Sources: [docs/environment-setup.md:38-68]()

## Docker Installation

Using Docker provides a complete environment with all dependencies installed:

### Building Docker Images

The `build_image.py` utility creates Docker images with various configurations:

```bash
pip install PyYAML
python3 build_image.py --config ofrak-ghidra.yml --base --finish
```

Available configuration files:
- `ofrak-ghidra.yml`: Core OFRAK + Ghidra + Ghidra components
- `ofrak-dev.yml`: Most complete image (includes Ghidra and Binary Ninja)
- `ofrak-binary-ninja.yml`: Core OFRAK + Binary Ninja + components
- `ofrak-tutorial.yml`: Core OFRAK + Ghidra + tutorial notebooks
- `ofrak-angr.yml`: Core OFRAK + angr + angr components
- `ofrak-core-dev.yml`: Only core OFRAK and main components

To rebuild just the OFRAK part without rebuilding dependencies:

```bash
python3 build_image.py --config ofrak-ghidra.yml --finish
```

### Running OFRAK in Docker

```bash
docker run \
  --rm \
  --detach \
  --hostname ofrak \
  --name rbs-ofrak-interactive \
  --interactive \
  --tty \
  --publish 80:80 \
  redballoonsecurity/ofrak/ghidra:latest
```

To access an interactive shell:

```bash
docker exec -it rbs-ofrak-interactive /bin/bash
```

### Using Local Files with Docker

To analyze files on your local system with OFRAK running in Docker:

```bash
docker run \
  --rm \
  --detach \
  --hostname ofrak \
  --name rbs-ofrak-interactive \
  --interactive \
  --tty \
  --volume "$(pwd)/my_files":/data \
  --publish 80:80 \
  redballoonsecurity/ofrak/ghidra:latest
```

Your local directory `my_files` will be accessible at `/data` inside the container.

Sources: [docs/environment-setup.md:76-107](), [docs/environment-setup.md:108-145](), [docs/environment-setup.md:162-194]()

## Docker Build and Deployment Process

```mermaid
flowchart LR
    subgraph "Build Process"
        BuildImagePy["build_image.py"]
        ConfigYAML["ofrak-*.yml"]
        DockerBase["Base Image"]
        DockerFinish["Final Image"]
        
        BuildImagePy -->|"Reads"| ConfigYAML
        BuildImagePy -->|"--base flag"| DockerBase
        DockerBase -->|"--finish flag"| DockerFinish
    end
    
    subgraph "Docker Images"
        GhidraImage["redballoonsecurity/ofrak/ghidra"]
        AngrImage["redballoonsecurity/ofrak/angr"]
        CoreImage["redballoonsecurity/ofrak/core"]
        DevImage["redballoonsecurity/ofrak/dev"]
    end
    
    ConfigYAML -->|"ofrak-ghidra.yml"| GhidraImage
    ConfigYAML -->|"ofrak-angr.yml"| AngrImage
    ConfigYAML -->|"ofrak-core-dev.yml"| CoreImage
    ConfigYAML -->|"ofrak-dev.yml"| DevImage
    
    subgraph "Deployment"
        DevContainer["Development Container"]
        AnalysisContainer["Analysis Container"]
        GUIContainer["GUI Container"]
        
        GhidraImage -->|"docker run"| GUIContainer
        AngrImage -->|"docker run"| AnalysisContainer
        DevImage -->|"docker run"| DevContainer
    end
```

Sources: [docs/environment-setup.md:80-107](), [ofrak-ghidra.yml:1-19]()

## Handling Dependencies

OFRAK has various dependencies, not all of which can be installed via `pip`. Dependencies fall into three tiers:

1. **Python packages from PyPI**: Installed automatically with OFRAK
2. **Packages from standard package managers**: Available through `apt`, `brew`, etc.
3. **Dependencies with non-standard installation**: Requiring manual installation

### Excluding Components with Missing Dependencies

To use OFRAK without installing all dependencies, you can exclude components with missing dependencies:

- CLI: Use the `-x` or `--exclude-components-missing-dependencies` flag
- Python API:
  ```python
  ofrak = OFRAK(
      exclude_components_missing_dependencies=True,
  )
  ```

Note that excluded components won't be available. For example, without `pigz`, OFRAK won't be able to unpack or repack gzip data.

### Checking and Installing Missing Dependencies

List missing dependencies:

```bash
ofrak deps --missing-only
```

Install dependencies available through package managers:

```bash
# Ubuntu
ofrak deps --packages-for apt | xargs apt install -y

# macOS
ofrak deps --packages-for brew | xargs brew install -y
```

For dependencies with non-standard installation, refer to the dependency's website (shown in the output of `ofrak deps`) for installation instructions.

Sources: [docs/environment-setup.md:210-291]()

## Quick Verification

After installation, verify OFRAK works by unpacking a binary file and viewing it in the GUI:

```bash
# Quick test with GUI
ofrak unpack -x -r --gui path/to/binary

# With disassembly (requires ofrak_angr and ofrak_capstone)
ofrak unpack -x -r --backend angr --gui path/to/binary
```

Sources: [docs/getting-started.md:3-45]()

## Troubleshooting

If you encounter issues:

- **Missing dependencies**: Use `ofrak deps --missing-only` to identify required dependencies
- **Components failing**: Enable the `-x` flag to skip components with missing dependencies
- **Python version issues**: Ensure you're using Python 3.7+ (3.8 recommended)
- **Git LFS problems**: Run `git lfs install && git lfs pull` to fetch LFS objects
- **Disassembly issues**: Ensure you've installed appropriate disassembler backends (ofrak_angr, ofrak_capstone, ofrak_ghidra, or ofrak_binary_ninja)

For more detailed troubleshooting, see [Getting Started](#2.4).

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/environment-setup.md](docs/environment-setup.md)
- [docs/getting-started.md](docs/getting-started.md)
- [ofrak_core/ofrak/__main__.py](ofrak_core/ofrak/__main__.py)
- [ofrak_core/ofrak/cli/command/gui.py](ofrak_core/ofrak/cli/command/gui.py)
- [ofrak_core/ofrak/cli/command/identify.py](ofrak_core/ofrak/cli/command/identify.py)
- [ofrak_core/ofrak/cli/command/unpack.py](ofrak_core/ofrak/cli/command/unpack.py)
- [ofrak_core/ofrak/cli/ofrak_cli.py](ofrak_core/ofrak/cli/ofrak_cli.py)
- [ofrak_core/ofrak/ofrak_context.py](ofrak_core/ofrak/ofrak_context.py)
- [ofrak_core/test_ofrak/unit/test_ofrak_cli.py](ofrak_core/test_ofrak/unit/test_ofrak_cli.py)
- [ofrak_core/test_ofrak/unit/test_ofrak_context.py](ofrak_core/test_ofrak/unit/test_ofrak_context.py)

</details>



The OFRAK Command Line Interface (CLI) provides a set of commands for interacting with the OFRAK binary analysis and modification framework directly from the terminal. It enables users to identify, unpack, analyze, and visualize binary files without writing Python code. For programmatic interaction with OFRAK, see the [Python API](#3.2).

## CLI Architecture

The OFRAK CLI is accessible through the `ofrak` command and offers several subcommands for different operations:

```mermaid
graph TD
    ENTRY["CLI Entry<br>(ofrak command)"]
    
    LIST["list<br>List packages and components"]
    DEPS["deps<br>Manage dependencies"]
    IDENTIFY["identify<br>Identify binary structures"]
    UNPACK["unpack<br>Unpack binaries"]
    GUI["gui<br>Launch GUI server"]
    LICENSE["license<br>License information"]
    
    ENTRY --> LIST
    ENTRY --> DEPS
    ENTRY --> IDENTIFY
    ENTRY --> UNPACK
    ENTRY --> GUI
    ENTRY --> LICENSE
```

Sources: [ofrak_core/ofrak/__main__.py:12-23](), [ofrak_core/ofrak/cli/ofrak_cli.py:105-114]()

Each command maps to one or more stages in the OFRAK analysis workflow:

```mermaid
graph LR
    subgraph "CLI Commands"
        IDENTIFY["identify command"]
        UNPACK["unpack command"]
        GUI["gui command"]
    end
    
    subgraph "OFRAK Workflow"
        CREATE["Create Root Resource"]
        ID["Identify Resource"]
        UNPACK_OP["Unpack Resource"]
        VISUALIZE["Visualize Resource"]
    end
    
    IDENTIFY --> CREATE
    IDENTIFY --> ID
    
    UNPACK --> CREATE
    UNPACK --> ID
    UNPACK --> UNPACK_OP
    
    GUI --> CREATE
    GUI --> VISUALIZE
    
    UNPACK -->|"--gui flag"| VISUALIZE
    IDENTIFY -->|"--gui flag"| VISUALIZE
```

Sources: [ofrak_core/ofrak/cli/command/identify.py:51-65](), [ofrak_core/ofrak/cli/command/unpack.py:79-134](), [ofrak_core/ofrak/cli/command/gui.py:56-69]()

## Common Command Options

Most OFRAK commands share these common options:

| Option | Short | Description |
|--------|-------|-------------|
| `--logging-level` | `-l` | Minimum level of messages to print (DEBUG, INFO, WARNING, ERROR, CRITICAL) |
| `--log-file` | | Log file to use; defaults to a timestamped file in a temp directory |
| `--exclude-components-missing-dependencies` | `-x` | Skip components with missing dependencies |
| `--backend` | `-b` | Set disassembler backend (angr, binary-ninja, ghidra) |
| `--import` | `-i` | Import additional OFRAK packages |

Sources: [ofrak_core/ofrak/cli/ofrak_cli.py:115-162]()

## Available Commands

### list

Lists available OFRAK packages and components.

```
ofrak list [options]
```

Options:
- `-p`: List only packages
- `-c`: List only components

Example:
```
ofrak list
ofrak list -p
```

### deps

Shows information about OFRAK's external dependencies.

```
ofrak deps [options]
```

Options:
- `--missing-only`: Show only missing dependencies
- `--package`: Filter by package name
- `--component`: Filter by component name
- `--packages-for`: List package names for a specific package manager (apt, brew)
- `--no-check`: Don't check if dependencies are installed

Example:
```
ofrak deps --missing-only
ofrak deps --packages-for apt | xargs apt install -y
```

### identify

Identifies structures in a binary file.

```
ofrak identify [options] filename
```

Options:
- Standard OFRAK options (see Common Command Options)
- `--gui`: Open the OFRAK GUI after identification
- GUI-related options (`--gui-hostname`, `--gui-port`, `--gui-no-browser`)

Example:
```
ofrak identify firmware.bin
ofrak identify -x --backend angr firmware.bin
```

Sources: [ofrak_core/ofrak/cli/command/identify.py:10-86]()

### unpack

Unpacks a binary file into its component parts and extracts them to disk.

```
ofrak unpack [options] filename
```

Options:
- Standard OFRAK options (see Common Command Options)
- `--output_directory` (`-o`): Directory to write unpacked files to
- `--recursive` (`-r`): Unpack recursively (unpack all children recursively)
- `--gui`: Open the OFRAK GUI after unpacking
- GUI-related options (`--gui-hostname`, `--gui-port`, `--gui-no-browser`)

Example:
```
ofrak unpack firmware.bin
ofrak unpack -o extracted/ -r firmware.bin
```

Sources: [ofrak_core/ofrak/cli/command/unpack.py:16-200]()

### gui

Launches the OFRAK GUI server for visual binary analysis.

```
ofrak gui [options]
```

Options:
- Standard OFRAK options (see Common Command Options)
- `--hostname` (`-H`): Set GUI server host address (default: 127.0.0.1)
- `--port` (`-p`): Set GUI server port (default: 8080)
- `--no-browser`: Don't open the browser to the GUI
- `--file` (`-f`): Path to file(s) to load when starting the GUI
- `--enable-cors`: Enable CORS for debugging

Example:
```
ofrak gui
ofrak gui -p 9090 -f firmware.bin
```

Sources: [ofrak_core/ofrak/cli/command/gui.py:11-69]()

### license

Provides information about the OFRAK license.

```
ofrak license
```

## CLI Implementation Details

The OFRAK CLI is built using the following key classes:

1. `OFRAKCommandLineInterface`: Main entry point that parses arguments and routes to appropriate command handlers
2. `OfrakCommand`: Abstract base class for all commands
3. `OfrakCommandRunsScript`: Specialized base class for commands that need to set up an OFRAK context

Each command follows this execution flow:

1. Command line arguments are parsed
2. An `OFRAK` instance is created with appropriate configuration
3. The command's specific logic is executed within this context
4. Results are displayed to the user

Sources: [ofrak_core/ofrak/cli/ofrak_cli.py:105-227](), [ofrak_core/ofrak/ofrak_context.py:121-206]()

## Usage Examples

### Basic Binary Analysis

To identify a binary and see its structures:

```bash
ofrak identify firmware.bin
```

This will:
1. Create a root resource from the file
2. Identify the structures in the binary
3. Print the identified tags and attributes

### Unpacking a Binary

To unpack a binary and extract its components:

```bash
ofrak unpack -o extracted/ firmware.bin
```

This will:
1. Create a root resource from the file
2. Identify and unpack the binary
3. Extract the unpacked components to the specified directory
4. Generate an `__ofrak_info__` file with metadata about the components

### Using a Disassembler Backend

To use the Angr backend for disassembly:

```bash
ofrak unpack --backend angr firmware.bin
```

This automatically imports both `ofrak_angr` and `ofrak_capstone` packages, which work together to provide disassembly capability.

### Complete Analysis with GUI

For a comprehensive analysis with visualization:

```bash
ofrak unpack -x -r --gui --backend ghidra firmware.bin
```

This will:
1. Skip components with missing dependencies (`-x`)
2. Recursively unpack all structures (`-r`)
3. Use the Ghidra backend for disassembly
4. Open the OFRAK GUI to visualize the results

### Checking Dependencies

To see which dependencies are missing from your installation:

```bash
ofrak deps --missing-only
```

This will show external tools that OFRAK components need but aren't installed.

## Getting Help

To see the available commands:

```bash
ofrak --help
```

To get help for a specific command:

```bash
ofrak <command> --help
```

For example:

```bash
ofrak unpack --help
```

Sources: [ofrak_core/ofrak/cli/ofrak_cli.py:207-227]()

---

# Page: GUI

# GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disassemblers/ofrak_ghidra/requirements.txt](disassemblers/ofrak_ghidra/requirements.txt)
- [frontend/backend/nginx.conf](frontend/backend/nginx.conf)
- [frontend/backend/ofrak_server.Dockerfile](frontend/backend/ofrak_server.Dockerfile)
- [frontend/nginx.conf](frontend/nginx.conf)
- [frontend/package.json](frontend/package.json)
- [frontend/src/App.svelte](frontend/src/App.svelte)
- [frontend/src/ofrak/remote_resource.js](frontend/src/ofrak/remote_resource.js)
- [frontend/src/ofrak/resource.js](frontend/src/ofrak/resource.js)
- [ofrak-angr.yml](ofrak-angr.yml)
- [ofrak-dev.yml](ofrak-dev.yml)
- [ofrak_core/CHANGELOG.md](ofrak_core/CHANGELOG.md)
- [ofrak_core/ofrak/core/apk.py](ofrak_core/ofrak/core/apk.py)
- [ofrak_core/ofrak/gui/server.py](ofrak_core/ofrak/gui/server.py)
- [ofrak_core/requirements.txt](ofrak_core/requirements.txt)
- [ofrak_core/test_ofrak/unit/test_ofrak_server.py](ofrak_core/test_ofrak/unit/test_ofrak_server.py)

</details>



The OFRAK GUI provides a web-based graphical interface for interacting with the OFRAK binary analysis and modification framework. This page covers the architecture, components, and usage of the GUI system. For information about using OFRAK through the command line instead, see [Command Line Interface](#2.2).

## Architecture Overview

The OFRAK GUI uses a client-server architecture where the server-side component exposes an HTTP API for interacting with OFRAK resources, and the client-side component provides a user interface in the web browser.

### GUI System Architecture

```mermaid
graph TD
    subgraph "Client-Side (Browser)"
        AppSvelte["App.svelte"]
        ResourceTreeView["ResourceTreeView"]
        AttributesView["AttributesView"]
        ContentView["ContentView"]
        RemoteResource["RemoteResource.js"]
        
        AppSvelte --> ResourceTreeView
        AppSvelte --> AttributesView
        AppSvelte --> ContentView
        ResourceTreeView --> RemoteResource
        AttributesView --> RemoteResource
        ContentView --> RemoteResource
    end
    
    subgraph "Server-Side"
        AiohttpServer["AiohttpOFRAKServer"]
        OFRAKContext["OFRAKContext"]
        ResourceService["ResourceService"]
        ComponentService["ComponentService"]
        ScriptBuilder["ScriptBuilder"]
        
        AiohttpServer --> OFRAKContext
        AiohttpServer --> ScriptBuilder
        OFRAKContext --> ResourceService
        OFRAKContext --> ComponentService
    end
    
    RemoteResource -->|"HTTP API Calls"| AiohttpServer
    AiohttpServer -->|"JSON Responses"| RemoteResource
```

Sources:
- `ofrak_core/ofrak/gui/server.py`
- `frontend/src/App.svelte`
- `frontend/src/ofrak/remote_resource.js`

## Server-Side Components

### AiohttpOFRAKServer

The server-side is implemented in Python using the `aiohttp` framework. The main class is `AiohttpOFRAKServer`, which initializes the web server and defines all the API routes that the frontend will interact with.

```mermaid
classDiagram
    class AiohttpOFRAKServer {
        -_serializer: SerializationServiceInterface
        -_app: web.Application
        -_host: str
        -_port: int
        -_ofrak_context: OFRAKContext
        -resource_context: ResourceContext
        -resource_view_context: ResourceViewContext
        -component_context: ComponentContext
        -script_builder: ScriptBuilder
        -resource_builder: Dict
        -projects: Optional[Set[OfrakProject]]
        +start()
        +stop()
        +run_until_cancelled()
        +create_root_resource()
        +unpack()
        +pack()
        +analyze()
        +identify()
        +get_data()
        +queue_patch()
        +add_comment()
    }
```

The server maintains several key contexts:
- `_ofrak_context`: The main OFRAK context that provides access to resources and components
- `resource_context`: Manages resource state
- `resource_view_context`: Manages resource views
- `component_context`: Manages component state
- `script_builder`: Builds reproducible Python scripts based on user actions

Sources:
- `ofrak_core/ofrak/gui/server.py:130-292`

### HTTP API Endpoints

The server defines numerous endpoints for interacting with OFRAK resources. Here are the most important ones:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/create_root_resource` | POST | Creates a new root resource from uploaded data |
| `/init_chunked_root_resource` | POST | Initializes upload of large files in chunks |
| `/{resource_id}/` | GET | Gets information about a specific resource |
| `/{resource_id}/get_data` | GET | Gets the binary data for a resource |
| `/{resource_id}/unpack` | POST | Unpacks a resource |
| `/{resource_id}/unpack_recursively` | POST | Recursively unpacks a resource and its children |
| `/{resource_id}/pack` | POST | Packs a resource |
| `/{resource_id}/analyze` | POST | Runs all analyzers on a resource |
| `/{resource_id}/identify` | POST | Identifies a resource's type |
| `/{resource_id}/queue_patch` | POST | Queues a binary patch for a resource |
| `/{resource_id}/add_comment` | POST | Adds a comment to a resource |
| `/{resource_id}/get_script` | GET | Gets generated Python script for reproducibility |
| `/batch/get_children` | POST | Gets children for multiple resources in one request |

These endpoints use asynchronous handlers to interact with the OFRAK core while maintaining responsiveness.

Sources:
- `ofrak_core/ofrak/gui/server.py:153-231`

### Script Generation

The `ScriptBuilder` component dynamically generates Python code as users interact with the GUI. This enables:
1. Learning the OFRAK Python API through GUI interactions
2. Saving workflows for later reuse
3. Sharing reproducible analyses with others

When operations like unpacking or analyzing are performed in the GUI, the corresponding Python code is added to the script.

Sources:
- `ofrak_core/ofrak/gui/server.py:366-369`
- `ofrak_core/ofrak/gui/server.py:476-484`
- `ofrak_core/test_ofrak/unit/test_ofrak_server.py:609-666`

## Client-Side Components

### Frontend Structure

The frontend is implemented using Svelte, a JavaScript framework for building reactive user interfaces. The main component is `App.svelte`, which organizes the UI into a split-pane layout.

```mermaid
graph TD
    subgraph "Main UI Layout"
        AppSvelte["App.svelte"]
        
        subgraph "Left Panel"
            ResourceTree["ResourceTreeView<br/>(Resource Hierarchy)"]
            AttributesPanel["AttributesView<br/>(Resource Properties)"]
        end
        
        subgraph "Right Panel"
            ContentView["ContentView<br/>(Hex/Assembly/Text View)"]
            TabView["Tabbed Content Views"]
            DecompView["Decompilation View"]
        end
        
        StartView["StartView<br/>(File Upload/Project Selection)"]
        ProjectManager["ProjectManagerView<br/>(Manage OFRAK Projects)"]
        
        AppSvelte --> ResourceTree
        AppSvelte --> AttributesPanel
        AppSvelte --> ContentView
        AppSvelte --> StartView
        AppSvelte --> ProjectManager
        ContentView --> TabView
        ContentView --> DecompView
    end
```

The UI has three main views:
1. **Start View**: For uploading files or selecting projects
2. **Resource View**: For exploring and interacting with resources
3. **Project Manager**: For managing OFRAK projects

Sources:
- `frontend/src/App.svelte:26-232`

### RemoteResource Class

The `RemoteResource` class is the client-side representation of OFRAK resources. It extends the base `Resource` class and provides methods for interacting with the server API.

```mermaid
classDiagram
    class Resource {
        +resource_id: string
        +data_id: string
        +parent_id: string
        +tags: string[]
        +caption: string
        +attributes: object
        +get_id()
        +get_tags()
        +has_tag()
        +get_attributes()
        +get_comments()
    }
    
    class RemoteResource {
        -resource_list: object
        -uri: string
        -cache: object
        +flush_cache()
        +get_children()
        +get_data()
        +get_data_length()
        +unpack()
        +pack()
        +analyze()
        +identify()
        +queue_patch()
        +create_child()
        +find_and_replace()
        +add_comment()
        +update_script()
    }
    
    Resource <|-- RemoteResource
```

`RemoteResource` handles all communication with the server, translating client-side method calls into HTTP requests to the appropriate API endpoints. It also implements caching for performance optimization.

Sources:
- `frontend/src/ofrak/resource.js:6-443`
- `frontend/src/ofrak/remote_resource.js:78-731`

### Batch Request Optimization

To improve performance, the client implements batch request optimization for operations that might be called frequently, such as getting data ranges for multiple resources. This is handled by the `batchedCall` function, which collects requests into batches and sends them as a single HTTP request.

```mermaid
sequenceDiagram
    participant UI as "UI Components"
    participant RM as "RemoteResource"
    participant BQ as "Batch Queue"
    participant API as "Server API"
    
    UI->>RM: get_children() for Resource A
    RM->>BQ: Queue request for A
    UI->>RM: get_children() for Resource B
    RM->>BQ: Queue request for B
    Note over BQ: Wait for more requests<br/>or timeout
    BQ->>API: Single batch request for A,B
    API->>BQ: Batch response with A,B data
    BQ->>RM: Result for A
    BQ->>RM: Result for B
    RM->>UI: Children of A
    RM->>UI: Children of B
```

Sources:
- `frontend/src/ofrak/remote_resource.js:6-76`

## User Interface Features

### Resource Tree and Navigation

The resource tree view displays the hierarchy of OFRAK resources, allowing users to navigate through complex binary structures. Resources are organized in a parent-child relationship based on how they were unpacked.

Key features include:
- Hierarchical display of resources
- Color coding for modified resources
- Context menus for resource operations
- Automatic loading of resource children when expanding

### Content Visualization

The content view provides different visualizations depending on the resource type:

| Resource Type | Views Available |
|---------------|-----------------|
| All Resources | Hex View (with minimap) |
| Text Resources | Text View |
| Code Resources | Assembly View |
| Program Resources | Decompilation View |

OFRAK automatically selects appropriate views based on resource tags (e.g., `GenericText`, `Instruction`, `ComplexBlock`).

Sources:
- `ofrak_core/CHANGELOG.md:12-12`
- `frontend/src/App.svelte:76-84`

### Resource Operations

The GUI provides intuitive interfaces for all core OFRAK operations:

1. **Identify**: Determine the type of a resource
2. **Unpack**: Extract components from a resource
3. **Analyze**: Run analyzers to extract more information
4. **Modify**: Change resource data or attributes
5. **Pack**: Rebuild modified resources

These operations can be performed via buttons, context menus, or keyboard shortcuts.

### Comments and Annotations

Users can add comments to resources or specific ranges within resources. Comments appear in the UI and are stored as attributes on the resource, making them persistent across sessions and available in generated scripts.

Sources:
- `frontend/src/ofrak/remote_resource.js:471-489`
- `frontend/src/ofrak/remote_resource.js:511-529`

### Search Functionality

The GUI offers several search capabilities:
- Search for strings within resource data
- Search for byte patterns
- Search for virtual addresses in executable resources

Search results highlight matches and allow quick navigation to the locations.

Sources:
- `frontend/src/ofrak/remote_resource.js:690-729`
- `ofrak_core/CHANGELOG.md:86-86`

## Deployment and Running

### Starting the GUI Server

The OFRAK GUI can be started from the command line using:

```
ofrak gui [-H HOST] [-p PORT] [--no-open-browser] [-f FILE] [-i PACKAGE]
```

Options:
- `-H, --host`: Host to bind the server to (default: 127.0.0.1)
- `-p, --port`: Port to bind the server to (default: 8877)
- `--no-open-browser`: Don't automatically open a browser window
- `-f, --file`: Pre-load a file into OFRAK for immediate exploration
- `-i, --import`: Import additional OFRAK Python packages

Sources:
- `ofrak_core/CHANGELOG.md:185-186`

### Docker Deployment

The OFRAK GUI is included in the official OFRAK Docker images, making deployment simple. The Docker setup includes:

```mermaid
graph TD
    subgraph "OFRAK Docker Container"
        NGINX["NGINX<br/>Reverse Proxy"]
        GhidraServer["Ghidra Server<br/>(For Disassembly)"]
        OFRAKServer["OFRAK GUI Server<br/>(aiohttp)"]
        
        NGINX -->|"/ routes"| OFRAKServer
        NGINX -->|"/docs/ routes"| GhidraServer
    end
    
    Browser["Web Browser"] -->|"HTTP"| NGINX
```

The Docker deployment uses NGINX as a reverse proxy, allowing the GUI, API, and documentation to be served from a single endpoint.

Sources:
- `frontend/backend/ofrak_server.Dockerfile:1-9`
- `frontend/backend/nginx.conf:1-27`
- `ofrak-dev.yml:22-25`

### Configuration

The GUI has several configuration options:

1. **Server Configuration**:
   - Host and port bindings
   - Backend disassembler selection (Ghidra, Angr, etc.)
   - CORS settings for development

2. **Client Configuration**:
   - Theme colors (background, foreground, highlight)
   - Font settings
   - Display preferences

Users can customize the appearance through the settings pane added in version 3.1.0.

Sources:
- `frontend/src/App.svelte:147-156`
- `ofrak_core/CHANGELOG.md:104-104`

## Project Management

The GUI includes a project management system allowing users to organize their work:

1. **Create Projects**: Group related binaries and scripts
2. **Import/Export**: Save and share analysis work
3. **Git Integration**: Clone projects from Git repositories
4. **Script Management**: Save and run scripts within projects

Projects are stored in a configurable directory (default: `/tmp/ofrak-projects`).

Sources:
- `ofrak_core/ofrak/gui/server.py:152-152`
- `ofrak_core/CHANGELOG.md:89-89`

## Recent Enhancements

Recent versions have added significant GUI improvements:

| Version | Feature |
|---------|---------|
| 3.2.0 | Tabbed content views and decompilation view |
| 3.2.0 | Improved HexView with mouse wheel support |
| 3.2.0 | Recursive identify functionality |
| 3.2.0 | Comment linking with autocomplete |
| 3.1.0 | Settings pane with theming support |
| 3.1.0 | Component selection interface |
| 3.0.0 | Dynamic script generation based on GUI actions |
| 3.0.0 | File browser dialog |
| 3.0.0 | Jump to offset feature |

Sources:
- `ofrak_core/CHANGELOG.md:10-14`
- `ofrak_core/CHANGELOG.md:103-106`
- `ofrak_core/CHANGELOG.md:117-122`

## Conclusion

The OFRAK GUI provides an intuitive, powerful interface for binary analysis and modification. It combines ease of use with the full capabilities of the OFRAK framework, making complex binary analysis tasks more accessible while generating reproducible scripts that can be reused programmatically.

---

# Page: Tutorial

# Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disassemblers/ofrak_ghidra/CHANGELOG.md](disassemblers/ofrak_ghidra/CHANGELOG.md)
- [ofrak_core/ofrak/core/strings.py](ofrak_core/ofrak/core/strings.py)
- [ofrak_core/test_ofrak/components/assets/elf/libc_elf_dyn_lib](ofrak_core/test_ofrak/components/assets/elf/libc_elf_dyn_lib)
- [ofrak_core/test_ofrak/components/test_string.py](ofrak_core/test_ofrak/components/test_string.py)
- [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb](ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb)
- [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb](ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb)
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb](ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb)

</details>



This tutorial guides you through the fundamentals of OFRAK, a powerful binary analysis and modification framework. You'll learn how to use OFRAK to analyze binary files, navigate their structure, and make targeted modifications. We'll cover the basic workflow, key concepts, and demonstrate practical examples of binary modification.

For information about OFRAK's overall architecture, see [Architecture](#1.1). For details on the component system, see [Components](#1.2). For installation instructions, see [Installation](#2.1).

## The OFRAK Workflow

At its core, OFRAK follows a consistent workflow for binary analysis and modification:

```mermaid
flowchart LR
    A["Create Resource"] --> B["Unpack Resource"]
    B --> C["Analyze/Modify Resource"]
    C --> D["Pack Resource"]
    D --> E["Save Resource"]
```

1. **Create Resource**: Load a binary file into OFRAK
2. **Unpack Resource**: Extract and identify components of the binary
3. **Analyze/Modify**: Gather information about the binary and make changes 
4. **Pack**: Rebuild the binary with your modifications
5. **Save**: Write the modified binary to disk

Sources: [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb:134-147]()

## Basic Example: String Replacement

Let's start with a simple example of finding and replacing a string in a binary:

```mermaid
flowchart TD
    subgraph "OFRAK String Replacement"
        direction TB
        Binary["Binary File"]
        OFRAK["OFRAK Context"]
        Resource["Root Resource"]
        StringMod["StringFindReplaceModifier"]
        ModBinary["Modified Binary"]
        
        Binary --> OFRAK
        OFRAK --> Resource
        Resource --> |"unpack_recursively()"| Unpacked["Unpacked Resource"]
        Unpacked --> |"run(StringFindReplaceModifier)"| StringMod
        StringMod --> |"StringFindReplaceConfig"| Modified["Modified Resource"]
        Modified --> |"pack()"| Packed["Packed Resource"]
        Packed --> |"flush_data_to_disk()"| ModBinary
    end
```

```python
from ofrak import OFRAK
from ofrak.core.strings import StringFindReplaceModifier, StringFindReplaceConfig

# Create OFRAK context
ofrak = OFRAK()
context = await ofrak.create_ofrak_context()

# Load and unpack binary
resource = await context.create_root_resource_from_file("hello_world")
await resource.unpack_recursively()

# Replace string
await resource.run(
    StringFindReplaceModifier,
    StringFindReplaceConfig(
        to_find="Hello, World!",
        replace_with="OFRAK is cool!",
        null_terminate=True,
    ),
)

# Pack and save modified binary
await resource.pack()
await resource.flush_data_to_disk("modified_hello_world")
```

Sources: [ofrak_core/ofrak/core/strings.py:64-84](), [ofrak_core/test_ofrak/components/test_string.py:94-110]()

## Resource System and Components

When you unpack a binary with OFRAK, it creates a hierarchical tree of resources. Each node in this tree represents a component of the binary, with relationships reflecting the binary's structure.

### Resource Tree

After unpacking, OFRAK creates a resource tree that might look something like this:

```mermaid
graph TD
    subgraph "OFRAK Resource Tree"
        Root["Root Resource"] --> ELF["ELF File"]
        ELF --> ELFHeader["ELF Header"]
        ELF --> ProgramHeaders["Program Headers"]
        ELF --> SectionHeaders["Section Headers"]
        SectionHeaders --> TextSection[".text Section"]
        TextSection --> CodeRegion["Code Region"]
        CodeRegion --> Functions["Complex Blocks (Functions)"]
        Functions --> Main["main()"]
        Main --> BasicBlocks["Basic Blocks"]
        BasicBlocks --> Instructions["Instructions"]
    end
```

When you run `unpack_recursively()`, OFRAK activates various components to identify, unpack, and analyze the binary:

```mermaid
flowchart LR
    subgraph "OFRAK Component System"
        Identifiers["Identifiers
        MagicIdentifier
        GhidraAnalysisIdentifier"]
        Unpackers["Unpackers
        ElfUnpacker
        CodeRegionUnpacker
        ComplexBlockUnpacker"]
        Analyzers["Analyzers
        AsciiStringAnalyzer"]
        Modifiers["Modifiers
        StringPatchingModifier
        BinaryPatchModifier
        ElfProgramHeaderModifier"]
        Packers["Packers"]
    
        Identifiers --> Unpackers
        Unpackers --> Analyzers
        Analyzers --> Modifiers
        Modifiers --> Packers
    end
```

Sources: [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb:111-154]()

### Resource Views

OFRAK uses resource views to provide type-specific functionality. A resource can have multiple tags, and you can create different views of the same resource to access different functionality.

For example, a binary file might have tags like `Elf`, `File`, and `Program`. You can create an `Elf` view to access ELF-specific methods:

```python
from ofrak.core import Elf

# Create an ELF view
elf_view = await resource.view_as(Elf)

# Now we can use ELF-specific methods
elf_header = await elf_view.get_header()
```

To return to the generic resource, use the `resource` attribute of the view:

```python
# Access the underlying resource
children = await elf_view.resource.get_children()
```

Sources: [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:82-96](), [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:133-159]()

## Example: Modifying Binary Format

Now let's look at a more complex example: modifying an ELF program header to make a section non-executable.

```mermaid
flowchart TD
    subgraph "ELF Header Modification"
        Resource["Root Resource"] --> ElfView["resource.view_as(Elf)"]
        ElfView --> ProgramHeaders["elf_view.get_program_headers()"]
        ProgramHeaders --> LoadHeader["LOAD Program Header with X flag"]
        LoadHeader --> ModifyFlags["ElfProgramHeaderModifier
        Remove X Permission"]
    end
```

```python
from ofrak import OFRAK
from ofrak.core import Elf, ElfProgramHeaderType
from ofrak.core import ElfProgramHeaderModifier, ElfProgramHeaderModifierConfig
from ofrak_type.memory_permissions import MemoryPermissions

async def make_section_non_executable(input_file, output_file):
    # Initialize OFRAK
    ofrak = OFRAK()
    context = await ofrak.create_ofrak_context()
    
    # Load and unpack binary
    resource = await context.create_root_resource_from_file(input_file)
    await resource.unpack_recursively()
    
    # Get ELF view and find executable LOAD program header
    elf_view = await resource.view_as(Elf)
    for program_header in await elf_view.get_program_headers():
        if (program_header.p_type == ElfProgramHeaderType.LOAD.value
                and program_header.p_flags & MemoryPermissions.X.value):
            # Remove executable flag
            await program_header.resource.run(
                ElfProgramHeaderModifier,
                ElfProgramHeaderModifierConfig(
                    p_flags=program_header.p_flags & ~MemoryPermissions.X.value
                ),
            )
            break
    
    # Pack and save
    await resource.pack()
    await resource.flush_data_to_disk(output_file)
```

This example demonstrates how to:
1. Create an ELF view
2. Get program headers
3. Find the LOAD program header with executable flag
4. Modify the header to remove the executable flag
5. Pack and save the modified binary

Sources: [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:242-317](), [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:339-351]()

## Advanced Example: Code Modification with Ghidra

For more advanced analysis and modification, OFRAK can use the Ghidra backend. This example shows how to modify a `ret` instruction to create an infinite loop:

```mermaid
flowchart TD
    subgraph "Instruction Rewriting with Ghidra"
        direction TB
        Setup["OFRAK with ofrak_ghidra"]
        Resource["Root Resource"]
        MainBlock["ComplexBlock named 'main'"]
        RetInstruction["Instruction with mnemonic 'ret'"]
        AssembleJmp["KeystoneAssemblerService
        assembles 'jmp main'"]
        Patch["BinaryPatchModifier
        replaces ret with jmp"]
        
        Setup --> Resource
        Resource --> |"get_only_descendant_as_view(ComplexBlock)"| MainBlock
        MainBlock --> |"get_only_descendant_as_view(Instruction)"| RetInstruction
        RetInstruction --> AssembleJmp
        AssembleJmp --> Patch
    end
```

```python
import ofrak_ghidra
from ofrak import OFRAK, ResourceFilter, ResourceAttributeValueFilter
from ofrak.core import Instruction, ComplexBlock, ProgramAttributes
from ofrak.core.binary import BinaryPatchModifier, BinaryPatchConfig
from ofrak.service.assembler.assembler_service_keystone import KeystoneAssemblerService

async def make_infinite_loop(input_file, output_file):
    # Initialize OFRAK with Ghidra
    ofrak = OFRAK()
    ofrak.injector.discover(ofrak_ghidra)
    context = await ofrak.create_ofrak_context()
    
    # Load and unpack
    resource = await context.create_root_resource_from_file(input_file)
    await resource.unpack_recursively()
    
    # Find main function
    main_block = await resource.get_only_descendant_as_view(
        v_type=ComplexBlock,
        r_filter=ResourceFilter(
            attribute_filters=(ResourceAttributeValueFilter(ComplexBlock.Symbol, "main"),)
        ),
    )
    
    # Find ret instruction
    ret_instruction = await main_block.resource.get_only_descendant_as_view(
        v_type=Instruction,
        r_filter=ResourceFilter(
            attribute_filters=(ResourceAttributeValueFilter(Instruction.Mnemonic, "ret"),)
        ),
    )
    
    # Assemble jump to main
    program_attributes = await resource.analyze(ProgramAttributes)
    assembler_service = KeystoneAssemblerService()
    new_instruction = await assembler_service.assemble(
        assembly=f"jmp {main_block.virtual_address}",
        vm_addr=ret_instruction.virtual_address,
        program_attributes=program_attributes,
    )
    
    # Patch instruction
    range_in_root = await ret_instruction.resource.get_data_range_within_root()
    await resource.run(
        BinaryPatchModifier,
        BinaryPatchConfig(
            offset=range_in_root.start,
            patch_bytes=new_instruction,
        ),
    )
    
    # Pack and save
    await resource.pack()
    await resource.flush_data_to_disk(output_file)
```

This creates an infinite loop by replacing the `ret` instruction at the end of the `main` function with a jump back to the start of `main`.

Sources: [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:307-333](), [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:65-69]()

## Resource Filtering

OFRAK provides powerful filtering capabilities to find specific resources in the tree. You can filter by tags, attributes, and relationships.

### Finding Specific Resources

To find the `main` function:

```python
from ofrak import ResourceFilter, ResourceAttributeValueFilter
from ofrak.core import ComplexBlock

main_block = await resource.get_only_descendant_as_view(
    v_type=ComplexBlock,
    r_filter=ResourceFilter(
        attribute_filters=(ResourceAttributeValueFilter(ComplexBlock.Symbol, "main"),)
    ),
)
```

To find a specific instruction within a function:

```python
from ofrak.core import Instruction

ret_instruction = await main_block.resource.get_only_descendant_as_view(
    v_type=Instruction,
    r_filter=ResourceFilter(
        attribute_filters=(ResourceAttributeValueFilter(Instruction.Mnemonic, "ret"),)
    ),
)
```

To find all strings in a binary:

```python
from ofrak.core.strings import AsciiString

string_resources = await resource.get_descendants_as_view(
    AsciiString,
    r_filter=ResourceFilter.with_tags(AsciiString)
)
```

Sources: [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:172-182](), [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:217-225]()

## Using Disassembler Backends

OFRAK supports multiple disassembler backends, including Ghidra, for advanced binary analysis.

### Ghidra Backend

To use Ghidra with OFRAK:

```python
import ofrak_ghidra
from ofrak import OFRAK

# Initialize OFRAK with Ghidra
ofrak = OFRAK()
ofrak.injector.discover(ofrak_ghidra)
context = await ofrak.create_ofrak_context()
```

The Ghidra backend provides:
- Function identification and analysis
- Basic block discovery and unpacking
- Instruction disassembly
- Decompilation capabilities (added in version 0.1.1)

When using Ghidra, the unpacking process creates more resources, including complex blocks, basic blocks, and instructions, enabling detailed analysis and modification.

Sources: [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:61-69](), [ofrak_ghidra/CHANGELOG.md:17-19]()

## Conclusion

This tutorial has covered the basics of using OFRAK for binary analysis and modification:

1. The fundamental OFRAK workflow
2. Working with the resource tree and views
3. Filtering resources to find specific components
4. Modifying binaries in different ways:
   - String replacement
   - Binary format modification
   - Instruction rewriting

These concepts provide a foundation for more advanced OFRAK usage. As you become more familiar with the framework, you can explore creating custom components, working with different file formats, or integrating OFRAK into your own tools.

For practical examples, see the OFRAK tutorials in the repository, which demonstrate these concepts in a hands-on way.

---

# Page: Core System

# Core System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disassemblers/ofrak_ghidra/requirements.txt](disassemblers/ofrak_ghidra/requirements.txt)
- [frontend/backend/nginx.conf](frontend/backend/nginx.conf)
- [frontend/backend/ofrak_server.Dockerfile](frontend/backend/ofrak_server.Dockerfile)
- [frontend/nginx.conf](frontend/nginx.conf)
- [ofrak-angr.yml](ofrak-angr.yml)
- [ofrak-dev.yml](ofrak-dev.yml)
- [ofrak_core/CHANGELOG.md](ofrak_core/CHANGELOG.md)
- [ofrak_core/ofrak/__init__.py](ofrak_core/ofrak/__init__.py)
- [ofrak_core/ofrak/core/apk.py](ofrak_core/ofrak/core/apk.py)
- [ofrak_core/ofrak/model/resource_model.py](ofrak_core/ofrak/model/resource_model.py)
- [ofrak_core/ofrak/model/viewable_tag_model.py](ofrak_core/ofrak/model/viewable_tag_model.py)
- [ofrak_core/ofrak/resource.py](ofrak_core/ofrak/resource.py)
- [ofrak_core/ofrak/service/dependency_handler.py](ofrak_core/ofrak/service/dependency_handler.py)
- [ofrak_core/requirements.txt](ofrak_core/requirements.txt)
- [ofrak_core/test_ofrak/service/dependency_handler/test_dependency_handler.py](ofrak_core/test_ofrak/service/dependency_handler/test_dependency_handler.py)
- [ofrak_core/test_ofrak/service/resource_service/conftest.py](ofrak_core/test_ofrak/service/resource_service/conftest.py)
- [ofrak_core/test_ofrak/unit/test_data_attributes.py](ofrak_core/test_ofrak/unit/test_data_attributes.py)
- [ofrak_core/test_ofrak/unit/test_resource_model.py](ofrak_core/test_ofrak/unit/test_resource_model.py)

</details>



The Core System is the central component of OFRAK, providing the fundamental abstractions, data structures, and processing logic that power binary analysis and modification within the framework. It defines how binary data is represented, analyzed, and modified through a set of interconnected systems and services.

For information about the overall OFRAK architecture, see [Architecture](#1.1). For details on the specific component types, see [Components](#1.2). To understand the resource abstraction in more depth, see [Resource System](#1.3).

## Architecture Overview

The OFRAK Core System consists of several key interrelated systems that work together to enable binary analysis and modification. This section explains the core architecture and primary subsystems.

OFRAK Core System Architecture

```mermaid
graph TD
    subgraph "OFRAK Core System"
        direction TB
        OFRAK["OFRAK"] -->|creates| OFRAKContext["OFRAKContext"]
        OFRAKContext -->|manages| Resource["Resource System"]
        OFRAKContext -->|locates| Components["Component System"]
        OFRAKContext -->|uses| Services["Services"]
        OFRAKContext -->|uses| ResourceFactory["ResourceFactory"]
        OFRAKContext -->|uses| ComponentLocator["ComponentLocator"]
        
        subgraph "Resource System"
            Resource -->|contains| ResourceModel["ResourceModel"]
            Resource -->|creates| ResourceViews["Resource Views"]
            Resource -->|has| ResourceAttributes["Resource Attributes"]
            Resource -->|has| ResourceTags["Resource Tags"]
            Resource -->|managed by| DependencyHandler["Dependency Handler"]
        end
        
        subgraph "Component System"
            Components -->|types| Identifier["Identifiers"]
            Components -->|types| Unpacker["Unpackers"]
            Components -->|types| Analyzer["Analyzers"]
            Components -->|types| Modifier["Modifiers"]
            Components -->|types| Packer["Packers"]
        end
        
        subgraph "Service Layer"
            Services -->|includes| ResourceService["ResourceService"]
            Services -->|includes| DataService["DataService"]
            Services -->|includes| JobService["JobService"]
            Services -->|includes| IDService["IDService"]
        end
    end
```

Sources: `ofrak_core/ofrak/resource.py`, `ofrak_core/ofrak/model/resource_model.py`

The main entities in the Core System are:

1. **OFRAK**: The main entry point class that creates and configures an `OFRAKContext`.
2. **OFRAKContext**: Manages resources and components, and provides access to services.
3. **Resource System**: The fundamental data structure in OFRAK, representing binary data with associated metadata.
4. **Component System**: Processing units (Identifiers, Unpackers, Analyzers, Modifiers, Packers) that operate on resources.
5. **Service Layer**: Provides core functionality such as resource management, data handling, and job processing.

## Resources and Models

Resources are the fundamental units in OFRAK, representing binary data with associated metadata. A resource can represent anything from an entire binary file to a single instruction within that file.

Resource System Structure

```mermaid
graph TD
    Resource["Resource"] -->|contains| ResourceModel["ResourceModel"]
    Resource -->|has| ID["Resource ID"]
    Resource -->|has| DataID["Data ID"]
    Resource -->|has| Views["Resource Views"]
    Resource -->|has| Tags["Resource Tags"]
    Resource -->|has| Attributes["Resource Attributes"]
    
    ResourceModel -->|is| Immutable["Immutable"]
    MutableResourceModel["MutableResourceModel"] -->|extends| ResourceModel
    MutableResourceModel -->|is| Mutable["Mutable"]
    
    ResourceModel -->|has| ModelID["ID"]
    ResourceModel -->|has| ModelDataID["Data ID"]
    ResourceModel -->|has| ParentID["Parent ID"]
    ResourceModel -->|has| ModelTags["Tags"]
    ResourceModel -->|has| ModelAttributes["Attributes"]
    ResourceModel -->|has| Dependencies["Dependencies"]
    
    Resource -->|methods| GetData["get_data()"]
    Resource -->|methods| GetChildren["get_children()"]
    Resource -->|methods| ViewAs["view_as()"]
    Resource -->|methods| CreateChild["create_child()"]
    Resource -->|methods| Unpack["unpack()"]
    Resource -->|methods| Analyze["analyze()"]
    Resource -->|methods| Identify["identify()"]
    Resource -->|methods| Pack["pack()"]
```

Sources: `ofrak_core/ofrak/resource.py`, `ofrak_core/ofrak/model/resource_model.py`, `ofrak_core/ofrak/model/viewable_tag_model.py`

Key components of the Resource system:

1. **Resource**: The main class for interacting with resources, defined in `ofrak_core/ofrak/resource.py`. It provides methods for creating child resources, running components, and getting views of the resource.

2. **ResourceModel**: The immutable base model for resources, defined in `ofrak_core/ofrak/model/resource_model.py`. It provides the data structure for representing resources.

3. **MutableResourceModel**: A mutable version of ResourceModel used during processing.

4. **ResourceAttributes**: Stores metadata about a resource, defined as a base class in `ofrak_core/ofrak/model/resource_model.py`.

5. **ResourceTag**: Identifies the type of a resource.

6. **ResourceViews**: Provides typed access to a resource's data and attributes, defined in `ofrak_core/ofrak/model/viewable_tag_model.py`.

Resources form a hierarchical tree structure with parent-child relationships. Each resource can either contain its own data or map to a range of its parent's data.

### Resource Class

The `Resource` class (defined in `ofrak_core/ofrak/resource.py`) is the primary interface for working with binary data in OFRAK. It implements methods for:

| Method | Description |
|--------|-------------|
| `get_data()` | Retrieves the binary data associated with this resource |
| `view_as()` | Returns a typed view of the resource based on its tags |
| `create_child()` | Creates a new resource as a child of this resource |
| `unpack()` | Unpacks the resource into its constituent parts |
| `analyze()` | Analyzes the resource to extract attributes |
| `identify()` | Identifies the type of resource and adds appropriate tags |
| `pack()` | Packs modified children back into the parent |
| `run()` | Runs a specific component on the resource |
| `auto_run()` | Automatically runs appropriate components on the resource |

Sources: `ofrak_core/ofrak/resource.py`

### Resource Data Models

The Resource data model is defined by several key classes in `ofrak_core/ofrak/model/resource_model.py`.

Resource Model Structure

```mermaid
graph TD
    ResourceModel["ResourceModel"] -->|is| Immutable["Immutable"]
    MutableResourceModel["MutableResourceModel"] -->|extends| ResourceModel
    MutableResourceModel -->|is| Mutable["Mutable"]
    
    ResourceModel -->|has| ID["ID"]
    ResourceModel -->|has| DataID["Data ID"]
    ResourceModel -->|has| ParentID["Parent ID"]
    ResourceModel -->|has| Tags["Tags"]
    ResourceModel -->|has| Attributes["Attributes"]
    ResourceModel -->|has| DataDependencies["Data Dependencies"]
    ResourceModel -->|has| AttributeDependencies["Attribute Dependencies"]
    ResourceModel -->|has| ComponentVersions["Component Versions"]
    
    ResourceTag["ResourceTag"] -->|identifies| ResourceType["Resource Type"]
    ViewableResourceTag["ViewableResourceTag"] -->|extends| ResourceTag
    ViewableResourceTag -->|provides| TypedView["Typed View"]
    
    ResourceAttributes["ResourceAttributes"] -->|stores| Metadata["Metadata"]
    ResourceAttributes -->|has| IndexedAttributes["Indexed Attributes"]
    
    Data["Data"] -->|extends| ResourceAttributes
    Data -->|has| Offset["Offset"]
    Data -->|has| Length["Length"]
```

Sources: `ofrak_core/ofrak/model/resource_model.py`, `ofrak_core/ofrak/model/viewable_tag_model.py`

Key elements of the Resource Model:

1. **ResourceModel**: The immutable base model for resources. It contains the resource's ID, data ID, parent ID, tags, attributes, and dependencies.

2. **MutableResourceModel**: A mutable version of ResourceModel used during processing. It tracks modifications to the resource.

3. **ResourceTag**: Identifies the type of a resource. Resource tags form a hierarchical structure, with base tags and derived tags.

4. **ViewableResourceTag**: Extends ResourceTag to provide typed views of a resource. It associates attribute types with resource tags.

5. **ResourceAttributes**: Stores metadata about a resource. It is the base class for all attribute types.

6. **ResourceIndexedAttribute**: A descriptor for indexable attributes, which can be used for filtering and sorting resources.

7. **Data**: A special type of ResourceAttributes that stores information about a resource's data, including its offset and length.

## Component System

Components are the processing units in OFRAK that operate on resources. There are five main types of components, each serving a different role in the binary analysis and modification process.

Component System

```mermaid
graph TD
    Component["ComponentInterface"] -->|types| Identifier["Identifier"]
    Component -->|types| Unpacker["Unpacker"]
    Component -->|types| Analyzer["Analyzer"]
    Component -->|types| Modifier["Modifier"]
    Component -->|types| Packer["Packer"]
    
    Component -->|has| ComponentID["Component ID"]
    Component -->|has| Targets["Targets"]
    Component -->|has| Config["Component Config"]
    
    Identifier -->|identifies| ResourceType["Resource Type"]
    Identifier -->|adds| ResourceTags["Resource Tags"]
    
    Unpacker -->|creates| ChildResources["Child Resources"]
    
    Analyzer -->|adds| ResourceAttributes["Resource Attributes"]
    
    Modifier -->|modifies| ResourceData["Resource Data"]
    
    Packer -->|combines| ChildResources
    Packer -->|updates| ParentResource["Parent Resource"]
```

Sources: `ofrak_core/ofrak/core/apk.py` (example of components)

Key components of the Component system:

1. **Identifier**: Determines the type of a resource and tags it accordingly. Example in `ofrak_core/ofrak/core/apk.py:207-236`.

2. **Unpacker**: Breaks down a resource into its constituent parts. Example in `ofrak_core/ofrak/core/apk.py:80-116`.

3. **Analyzer**: Extracts information from a resource and stores it as attributes.

4. **Modifier**: Makes changes to a resource's data or structure.

5. **Packer**: Recombines constituent parts back into a whole. Example in `ofrak_core/ofrak/core/apk.py:123-202`.

Components declare what types of resources they can operate on via the `targets` class attribute, which is a tuple of resource tags. When a component is run on a resource, the resource's tags are checked against the component's targets to determine if the component can operate on the resource.

## Component Lifecycle

When a component runs on a resource, it goes through several phases, from targeting to result processing.

Component Lifecycle

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Resource as "Resource"
    participant JobService as "JobService"
    participant Component as "Component"
    participant ResourceService as "ResourceService"
    participant DataService as "DataService"
    participant DependencyHandler as "DependencyHandler"
    
    Client->>Resource: run(component_type, config)
    Resource->>JobService: run_component(job_request)
    JobService->>Component: Check if can run on resource
    Component->>Resource: Process resource
    Component->>ResourceService: Create/update resources
    Component->>DataService: Create/update data
    JobService->>DependencyHandler: Register dependencies
    DependencyHandler->>ResourceService: Update resource models
    JobService->>Resource: Return results
    Resource->>Client: Return component_result
```

Sources: `ofrak_core/ofrak/resource.py`, `ofrak_core/ofrak/service/dependency_handler.py`

Key phases of the Component Lifecycle:

1. **Targeting**: The component checks if it can run on the given resource based on its tags. This is done by comparing the resource's tags to the component's `targets` attribute.

2. **Execution**: The component processes the resource, potentially creating new resources or modifying existing ones. This is the main part of the component's logic.

3. **Dependency Management**: Dependencies between resources and components are recorded by the DependencyHandler. This includes tracking which resources' data and attributes were accessed during execution.

4. **Result Processing**: Results are processed, including updating views and handling modified resources. This ensures that any changes made by the component are properly reflected in the system.

Key methods involved in the Component Lifecycle:

- **Resource.run()**: Runs a component on a resource. Defined in `ofrak_core/ofrak/resource.py:379-409`.
- **JobService.run_component()**: Orchestrates the execution of a component.
- **DependencyHandler.create_resource_dependencies()**: Registers dependencies between resources. Defined in `ofrak_core/ofrak/service/dependency_handler.py:147-208`.

## Service Layer

The Service layer provides core functionality to the rest of the system, including resource management, data handling, and job processing.

Service Layer

```mermaid
graph TD
    subgraph "Service Layer"
        ResourceService["ResourceService"] -->|manages| ResourceModels["Resource Models"]
        ResourceService -->|provides| CRUD["CRUD Operations"]
        
        DataService["DataService"] -->|manages| BinaryData["Binary Data"]
        DataService -->|handles| DataPatches["Data Patches"]
        
        JobService["JobService"] -->|orchestrates| ComponentExecution["Component Execution"]
        JobService -->|tracks| JobContext["Job Context"]
        
        IDService["IDService"] -->|generates| ResourceIDs["Resource IDs"]
        IDService -->|generates| DataIDs["Data IDs"]
        
        DependencyHandler["DependencyHandler"] -->|tracks| ResourceDependencies["Resource Dependencies"]
        DependencyHandler -->|tracks| AttributeDependencies["Attribute Dependencies"]
        DependencyHandler -->|tracks| DataDependencies["Data Dependencies"]
    end
```

Sources: `ofrak_core/ofrak/service/dependency_handler.py`

Key components of the Service layer:

1. **ResourceService**: Manages resource models, providing CRUD operations.
2. **DataService**: Handles binary data, allowing for efficient storage and retrieval.
3. **JobService**: Orchestrates the execution of components.
4. **IDService**: Generates unique IDs for resources and data.
5. **DependencyHandler**: Manages dependencies between resources and components.

## Dependency Management

OFRAK uses a sophisticated dependency tracking system to ensure that when a resource is modified, any derived data is correctly invalidated and recomputed as needed.

Dependency Management

```mermaid
graph TD
    DependencyHandler["DependencyHandler"] -->|tracks| ResourceDependencies["Resource Dependencies"]
    DependencyHandler -->|tracks| AttributeDependencies["Attribute Dependencies"]
    DependencyHandler -->|tracks| DataDependencies["Data Dependencies"]
    
    ResourceDependencies -->|when modified| InvalidateDependent["Invalidate Dependent Resources"]
    AttributeDependencies -->|when modified| InvalidateDependent
    DataDependencies -->|when modified| InvalidateDependent
    
    InvalidateDependent -->|affects| DependentComponents["Dependent Components"]
    DependentComponents -->|rerun| UpdateResources["Update Resources"]
    
    ResourcePatch["Resource Patch"] -->|triggers| HandlePostPatchDependencies["Handle Post-Patch Dependencies"]
    HandlePostPatchDependencies -->|calls| InvalidateDependent
```

Sources: `ofrak_core/ofrak/service/dependency_handler.py`, `ofrak_core/test_ofrak/service/dependency_handler/test_dependency_handler.py`

Key aspects of Dependency Management:

1. **Resource Dependencies**: When a component creates or modifies a resource, a dependency is created between the resource and the component.

2. **Attribute Dependencies**: When a component accesses attributes from a resource, a dependency is created between the component and those attributes.

3. **Data Dependencies**: When a component accesses data from a resource, a dependency is created between the component and that data range.

The DependencyHandler, defined in `ofrak_core/ofrak/service/dependency_handler.py`, is responsible for managing these dependencies. It provides methods for:

- **Creating dependencies**: `create_resource_dependencies()` and `create_component_dependencies()` register dependencies between resources and components.
- **Handling post-patch dependencies**: `handle_post_patch_dependencies()` invalidates dependencies when a resource is modified.
- **Invalidating dependencies**: `_invalidate_dependencies()` recursively invalidates dependent resources and components.

When a resource is modified, the DependencyHandler is called to invalidate any dependencies that are affected by the modification. This ensures that any components that depend on the modified resource are rerun when needed.

## Resource Processing Flow

The following diagram shows how resources are processed in OFRAK, from identification to modification and packing:

Resource Processing Flow

```mermaid
flowchart TD
    subgraph "User Workflow"
        direction LR
        Bin["Binary File"] --> CreateResource["Create Root Resource"]
        CreateResource --> Identify["Identify"]
        Identify --> Unpack["Unpack"]
        Unpack --> Analyze["Analyze"]
        Analyze --> Modify["Modify"]
        Modify --> Pack["Pack"]
        Pack --> SaveBin["Save Modified Binary"]
    end
    
    subgraph "Resource Tree Example"
        Root["Root Resource"] --> P1["Program"]
        P1 --> ELF["ELF"]
        ELF --> ELFHeader["ELF Header"]
        ELF --> Sections["Sections"]
        Sections --> TextSection[".text Section"]
        Sections --> DataSection[".data Section"]
        TextSection --> ComplexBlocks["Complex Blocks"]
        ComplexBlocks --> BasicBlocks["Basic Blocks"]
        BasicBlocks --> Instructions["Instructions"]
        DataSection --> Strings["Strings"]
    end
    
    subgraph "Component Processing"
        BinaryData["Binary Data"] --> MagicIdentifier["Magic Identifier"]
        MagicIdentifier -->|tags resource| ELFResource["ELF Resource"]
        ELFResource --> ELFUnpacker["ELF Unpacker"]
        ELFUnpacker -->|creates children| ELFParts["ELF Parts"]
        ELFParts --> CodeAnalyzer["Code Analyzer"]
        CodeAnalyzer -->|adds attributes| AnalyzedCode["Analyzed Code"]
        AnalyzedCode --> PatchModifier["Patch Modifier"]
        PatchModifier -->|modifies data| ModifiedCode["Modified Code"]
        ModifiedCode --> ELFPacker["ELF Packer"]
        ELFPacker -->|reconstructs| ModifiedBinary["Modified Binary"]
    end
```

Sources: `ofrak_core/ofrak/resource.py`, `ofrak_core/ofrak/model/resource_model.py`, `ofrak_core/ofrak/core/apk.py`

## Integration with External Systems

OFRAK can integrate with various disassembler backends to provide advanced binary analysis capabilities.

Disassembler Backends Integration

```mermaid
graph TD
    OFRAKContext["OFRAKContext"] -->|can use| Ghidra["Ghidra"]
    OFRAKContext -->|can use| Angr["Angr"]
    OFRAKContext -->|can use| BinaryNinja["Binary Ninja"]
    OFRAKContext -->|can use| Capstone["Capstone"]
    
    Ghidra -->|provides| Disassembly["Disassembly"]
    Ghidra -->|provides| Decompilation["Decompilation"]
    Ghidra -->|provides| TypeInfo["Type Information"]
    
    Angr -->|provides| SymbolicExecution["Symbolic Execution"]
    Angr -->|provides| CFGAnalysis["CFG Analysis"]
    
    BinaryNinja -->|provides| Disassembly
    BinaryNinja -->|provides| Decompilation
    
    Capstone -->|provides| Disassembly
```

Sources: `ofrak-dev.yml`, `ofrak-angr.yml`, `disassemblers/ofrak_ghidra/requirements.txt`

OFRAK integrates with several disassembler backends:

1. **Ghidra**: A software reverse engineering suite developed by the NSA. OFRAK uses Ghidra for disassembly, decompilation, and type analysis.
2. **Angr**: A binary analysis framework. OFRAK uses Angr for symbolic execution and control flow graph analysis.
3. **Binary Ninja**: A binary analysis platform. OFRAK uses Binary Ninja for disassembly and decompilation.
4. **Capstone**: A lightweight disassembly framework. OFRAK uses Capstone for disassembly.

These backends are used by various components in OFRAK to provide advanced binary analysis capabilities. The integration is handled through dedicated packages like `ofrak_ghidra`, `ofrak_angr`, `ofrak_binary_ninja`, and `ofrak_capstone`.

## User Interfaces

OFRAK provides several user interfaces for interacting with the system.

User Interfaces

```mermaid
graph TD
    User["User"] -->|uses| CLI["Command Line Interface"]
    User -->|uses| GUI["GUI"]
    User -->|uses| API["Python API"]
    
    CLI -->|interfaces with| OFRAKContext["OFRAKContext"]
    GUI -->|interfaces with| OFRAKContext
    API -->|interfaces with| OFRAKContext
    
    CLI -->|commands| Identify["identify"]
    CLI -->|commands| Unpack["unpack"]
    CLI -->|commands| Analyze["analyze"]
    CLI -->|commands| Modify["modify"]
    CLI -->|commands| Pack["pack"]
    
    GUI -->|features| ResourceTree["Resource Tree"]
    GUI -->|features| HexView["Hex View"]
    GUI -->|features| AttributesView["Attributes View"]
    GUI -->|features| ScriptGeneration["Script Generation"]
```

Sources: `ofrak_core/CHANGELOG.md`, `frontend/backend/ofrak_server.Dockerfile`, `frontend/backend/nginx.conf`, `frontend/nginx.conf`

OFRAK provides three main user interfaces:

1. **Command Line Interface (CLI)**: A command-line tool for interacting with OFRAK. It provides commands for identifying, unpacking, analyzing, modifying, and packing resources.

2. **Graphical User Interface (GUI)**: A web-based interface for exploring and modifying resources. It provides features like a resource tree, hex view, attributes view, and script generation.

3. **Python API**: A programmatic interface for using OFRAK in Python scripts and applications. This is defined throughout the OFRAK codebase, with the main entry point being the `OFRAK` class.

---

# Page: Resource Model

# Resource Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ofrak_core/ofrak/__init__.py](ofrak_core/ofrak/__init__.py)
- [ofrak_core/ofrak/model/resource_model.py](ofrak_core/ofrak/model/resource_model.py)
- [ofrak_core/ofrak/model/viewable_tag_model.py](ofrak_core/ofrak/model/viewable_tag_model.py)
- [ofrak_core/ofrak/resource.py](ofrak_core/ofrak/resource.py)
- [ofrak_core/ofrak/service/dependency_handler.py](ofrak_core/ofrak/service/dependency_handler.py)
- [ofrak_core/test_ofrak/service/dependency_handler/test_dependency_handler.py](ofrak_core/test_ofrak/service/dependency_handler/test_dependency_handler.py)
- [ofrak_core/test_ofrak/service/resource_service/conftest.py](ofrak_core/test_ofrak/service/resource_service/conftest.py)
- [ofrak_core/test_ofrak/unit/test_data_attributes.py](ofrak_core/test_ofrak/unit/test_data_attributes.py)
- [ofrak_core/test_ofrak/unit/test_resource_model.py](ofrak_core/test_ofrak/unit/test_resource_model.py)

</details>



The Resource Model is the fundamental data structure in OFRAK, representing binary data and its associated metadata. This page explains the core components of the Resource Model, including resources, attributes, tags, views, and the dependency system.

For information about the overall OFRAK architecture and how the Resource Model fits into the larger system, see [Architecture](#1.1).

## Core Components

The OFRAK Resource Model consists of several interrelated components:

```mermaid
classDiagram
    direction TB
    
    class "Resource" {
        +bytes id
        +get_data()
        +get_attributes()
        +add_tag()
        +view_as()
    }
    
    class "ResourceModel" {
        +bytes id
        +bytes data_id
        +bytes parent_id
        +Set~ResourceTag~ tags
        +Dict~Type,ResourceAttributes~ attributes
        +get_attributes()
        +has_tag()
    }
    
    class "MutableResourceModel" {
        +bool is_modified
        +bool is_deleted
        +add_tag()
        +add_attributes()
        +remove_attributes()
    }
    
    class "ResourceAttributes" {
        +get_indexable_attributes()
    }
    
    class "ResourceTag" {
        +tag_classes()
        +base_tags()
        +caption()
    }
    
    class "ResourceIndexedAttribute" {
        +get_value()
    }
    
    class "DependencyHandler" {
        +create_resource_dependencies()
        +handle_post_patch_dependencies()
    }
    
    Resource --* ResourceModel : contains
    MutableResourceModel --|> ResourceModel : extends
    ResourceModel --o "ResourceAttributes" : has many
    ResourceModel --o "ResourceTag" : has many
    ResourceAttributes --o "ResourceIndexedAttribute" : can have
    Resource --> DependencyHandler : uses
```

Sources: [ofrak_core/ofrak/model/resource_model.py:325-547](), [ofrak_core/ofrak/model/resource_model.py:664-844](), [ofrak_core/ofrak/model/resource_model.py:215-272](), [ofrak_core/ofrak/model/resource_model.py:38-151](), [ofrak_core/ofrak/resource.py:71-1155](), [ofrak_core/ofrak/service/dependency_handler.py:20-321]()

## Resources

A Resource is the main user-facing interface for interacting with binary data in OFRAK. Each Resource has:

1. A unique identifier
2. Optional binary data (either its own or mapped from a parent)
3. Tags indicating the resource's type
4. Attributes containing metadata about the resource
5. Dependency information with other resources

Resources exist in a hierarchical structure, where each resource (except the root) has a parent. Resource data can be defined in three ways:

1. **Dataless Resource**: The resource contains no data (rarely used)
2. **Mapped Resource**: The resource's data maps to a range of its parent's data (e.g., an instruction mapping to part of a basic block)
3. **Unmapped Resource**: The resource has its own independent data (e.g., a file extracted from a zip archive)

```mermaid
graph TD
    subgraph "Resource Hierarchy Example"
        Root["Root Resource (Binary File)"] --> ELF["ELF File"]
        ELF --> Header["ELF Header (Mapped)"]
        ELF --> Sections["Sections"]
        Sections --> TextSection[".text Section (Mapped)"]
        Sections --> DataSection[".data Section (Mapped)"]
        TextSection --> Function["Function (Mapped)"]
        Function --> BasicBlock["Basic Block (Mapped)"]
        BasicBlock --> Instructions["Instructions (Mapped)"]
        DataSection --> Strings["Strings (Mapped)"]
        ELF --> Extracted["Extracted Component (Unmapped)"]
    end
```

Sources: [ofrak_core/ofrak/resource.py:71-155](), [ofrak_core/ofrak/resource.py:627-718]()

## ResourceModel

The `ResourceModel` class is the underlying data structure for Resources, containing all the metadata associated with a binary artifact. The `MutableResourceModel` extension provides methods for modifying this metadata.

Key components of a ResourceModel include:

- **Resource ID**: A unique identifier for the resource
- **Data ID**: Identifier for the resource's binary data (if any)
- **Parent ID**: Identifier for the resource's parent (if any)
- **Tags**: Set of type identifiers for the resource
- **Attributes**: Dictionary of metadata objects
- **Dependencies**: Information about relationships with other resources

```mermaid
classDiagram
    direction LR
    
    class "ResourceModel" {
        +bytes id
        +bytes data_id
        +bytes parent_id
        +Set~ResourceTag~ tags
        +Dict~Type,ResourceAttributes~ attributes
        +Dict~ResourceAttributeDependency,Set~Range~~ data_dependencies
        +Dict~Type,Set~ResourceAttributeDependency~~ attribute_dependencies
        +get_attributes()
        +has_tag()
        +clone()
    }
    
    class "MutableResourceModel" {
        +bool is_modified
        +bool is_deleted
        +ResourceModelDiff diff
        +add_tag()
        +remove_tag()
        +add_attributes()
        +remove_attributes()
        +add_data_dependency()
        +add_attribute_dependency()
    }
    
    class "ResourceModelDiff" {
        +Set~ResourceTag~ tags_added
        +Set~ResourceTag~ tags_removed
        +Dict~Type,ResourceAttributes~ attributes_added
        +Set~Type~ attributes_removed
        +apply()
    }
    
    MutableResourceModel --|> ResourceModel : extends
    MutableResourceModel --* ResourceModelDiff : contains
```

Sources: [ofrak_core/ofrak/model/resource_model.py:325-547](), [ofrak_core/ofrak/model/resource_model.py:664-844](), [ofrak_core/ofrak/model/resource_model.py:550-661]()

## Resource Attributes

Resource Attributes are immutable dataclasses that store metadata about resources. They provide structured information and can be indexed for efficient querying.

```mermaid
graph TD
    subgraph "Resource Attributes"
        ResourceAttributes[("ResourceAttributes")]
        Data[("Data\n(offset, length)")]
        Magic[("Magic\n(mime_type, description)")]
        MemoryRegion[("MemoryRegion\n(vaddr, size, permissions)")]
        StringAttributes[("StringAttributes\n(encoding, language, etc)")]
        
        ResourceAttributes --> Data
        ResourceAttributes --> Magic
        ResourceAttributes --> MemoryRegion
        ResourceAttributes --> StringAttributes
    end
    
    subgraph "Analyzer Process"
        Binary[("Binary Data")] --> Analyzer
        Analyzer --> AttributesResult[("Resource Attributes")]
        AttributesResult --> Resource[("OFRAK Resource")]
    end
```

Example of how attributes are defined and used:

```python
@dataclass
class Data(ResourceAttributes):
    _offset: int
    _length: int
    
    @index
    def Offset(self) -> int:
        return self._offset
    
    @index
    def Length(self) -> int:
        return self._length
```

Indexed attributes enable efficient querying and sorting of resources, allowing operations like sorting children by offset or finding resources with specific attribute values.

Sources: [ofrak_core/ofrak/model/resource_model.py:215-272](), [ofrak_core/ofrak/model/resource_model.py:38-151](), [ofrak_core/test_ofrak/unit/test_data_attributes.py:1-97]()

## Resource Tags

Resource Tags are used to categorize resources by type, using a class-based hierarchy. They serve as:

1. Type identifiers for resources
2. The basis for the view system
3. A mechanism for component targeting

Tags have an inheritance hierarchy, and when a resource is tagged with a specific tag, it automatically inherits all the parent tags.

```mermaid
graph TD
    subgraph "Tag Hierarchy Example"
        BinaryData["BinaryData Tag"]
        Program["Program Tag"] --> BinaryData
        Executable["Executable Tag"] --> Program
        ELF["ELF Tag"] --> Executable
        ELFSection["ELF Section Tag"] --> BinaryData
        TextSection[".text Section Tag"] --> ELFSection
        DataSection[".data Section Tag"] --> ELFSection
    end
    
    subgraph "Component Targeting"
        ELFTag["ELF Tag"] -.-> ELFComponents["Components targeting ELF"]
        ELFComponents --> ELFUnpacker["ELF Unpacker"]
        ELFComponents --> ELFAnalyzer["ELF Analyzer"]
    end
```

Sources: [ofrak_core/ofrak/model/resource_model.py:416-446](), [ofrak_core/ofrak/resource.py:839-914]()

## Resource Views

Resource Views provide a simplified interface to access and manipulate a resource's data. Each view is associated with a specific `ViewableResourceTag` and provides a clean, type-specific interface to the resource.

```mermaid
classDiagram
    direction TB
    
    class "Resource" {
        +view_as()
    }
    
    class "ResourceViewInterface" {
        +get_attributes_instances()
        +set_deleted()
        +create()
    }
    
    class "ViewableResourceTag" {
        +attributes_type
        +composed_attributes_types
    }
    
    class "ResourceTag" {
        +tag_classes()
        +base_tags()
    }
    
    class "ELFView" {
        +header
        +program_headers
        +section_headers
        +get_section_by_name()
    }
    
    Resource --> ResourceViewInterface : creates
    ViewableResourceTag --|> ResourceTag : extends
    ResourceViewInterface --o ViewableResourceTag : uses
    ELFView --|> ResourceViewInterface : implements
```

The `ViewableResourceTag` metaclass automatically creates corresponding `ResourceAttributes` types for each view. When you define a view class with fields, these fields are captured in a corresponding attributes class.

Example of how views are used:

```python
# Get the resource as an ELF view
elf_view = await resource.view_as(ELF)

# Use the view's specific methods and properties
section = elf_view.get_section_by_name(".text")
header = elf_view.header
```

Sources: [ofrak_core/ofrak/model/viewable_tag_model.py:67-209](), [ofrak_core/ofrak/model/viewable_tag_model.py:293-344](), [ofrak_core/ofrak/resource.py:768-835]()

## Dependency System

The dependency system tracks relationships between resources and ensures data consistency. There are two main types of dependencies:

1. **Data Dependencies**: When a resource's attributes depend on another resource's data
2. **Attribute Dependencies**: When a resource's attributes depend on another resource's attributes

These dependencies are used to invalidate derived information when source data changes, ensuring that analyses are rerun when needed.

```mermaid
graph TD
    subgraph "Dependency Examples"
        ELF["ELF Resource"] --> ELFHeader["ELF Header Resource"]
        ELF --> TextSection[".text Section Resource"]
        
        subgraph "Data Dependencies"
            TextSection -. "data depends on" .-> ELF
            FunctionA["Function A Resource"] -. "data depends on" .-> TextSection
            StringLiteral["String Literal Resource"] -. "data depends on" .-> TextSection
        end
        
        subgraph "Attribute Dependencies"
            FunctionAnalysis["Function Analysis Attributes"] -. "attributes depend on" .-> FunctionA
            CallGraph["Call Graph Attributes"] -. "attributes depend on" .-> FunctionAnalysis
        end
    end
```

The `DependencyHandler` manages these relationships and handles invalidation when resources are modified. For example, if a patch is applied to a resource's data, the dependency handler:

1. Identifies which data dependencies are affected
2. Invalidates the associated resource attributes
3. Recursively invalidates other attributes that depend on those attributes

This ensures that analyses aren't used when their underlying data has changed, preventing inconsistencies.

Sources: [ofrak_core/ofrak/service/dependency_handler.py:20-321](), [ofrak_core/ofrak/model/resource_model.py:273-311](), [ofrak_core/test_ofrak/service/dependency_handler/test_dependency_handler.py:20-273]()

## Resource Creation and Modification

Resources can be created in several ways:

1. **Root Resources**: Created from a file or raw data
2. **Child Resources**: Created from a parent via:
   - Mapping a range of the parent's data
   - Using new, independent data
   - Creating a dataless resource

```mermaid
sequenceDiagram
    participant User
    participant Resource as Resource API
    participant ResourceModel as Resource Model
    participant DataService as Data Service
    
    User->>Resource: create_child(data_range=Range(0,10))
    Resource->>Resource: generate_id()
    Resource->>DataService: create_mapped(parent_data_id, range)
    DataService-->>Resource: data_model_id
    Resource->>ResourceModel: create(resource_id, data_model_id, parent_id, ...)
    Resource->>ResourceModel: add_attributes(Data(...))
    Resource-->>User: child_resource
    
    User->>Resource: run(Modifier)
    Resource->>Resource: queue_patch(range, new_data)
    User->>Resource: save()
    Resource->>DataService: apply_patches()
    Resource->>DependencyHandler: handle_post_patch_dependencies()
```

When modifying resources, changes are tracked and only persisted when `save()` is called. This allows batching changes and ensures dependencies are handled correctly.

Sources: [ofrak_core/ofrak/resource.py:627-718](), [ofrak_core/ofrak/resource.py:287-323]()

## Practical Usage Example

Here's a typical flow for working with the Resource Model:

1. Create a root resource from a binary file
2. Identify its type with Identifiers (adding tags)
3. Unpack it into constituent resources
4. Analyze the resources (adding attributes)
5. Modify resource data or attributes
6. Pack the changes back

```python
# Create root resource from file
resource = await ofrak_context.create_root_resource_from_file("firmware.bin")

# Identify what kind of binary it is (adds tags)
await resource.identify()

# Unpack the resource (creates child resources)
await resource.unpack()

# View the resource as a specific type
elf_view = await resource.view_as(ELF)

# Modify some data
section = await elf_view.get_section_by_name(".text")
section.queue_patch(Range(0x100, 0x104), b"\x90\x90\x90\x90")  # Add NOPs
await section.save()

# Pack the changes back
await resource.pack_recursively()

# Write the modified binary to a file
with open("modified_firmware.bin", "wb") as f:
    await resource.write_to(f)
```

Sources: [ofrak_core/ofrak/resource.py:379-493](), [ofrak_core/ofrak/resource.py:574-586]()

## Resource Filtering and Sorting

The Resource Model supports filtering and sorting resources based on their attributes. This is particularly useful when working with complex binary structures with many child resources.

```python
# Get all children that are ELF sections
sections = await elf_resource.get_children(
    r_filter=ResourceFilter(
        tags=[ELFSection],
    )
)

# Get all text sections sorted by offset
text_sections = await elf_resource.get_children(
    r_filter=ResourceFilter(
        tags=[TextSection],
    ),
    r_sort=ResourceSort(Data.Offset)
)
```

The filtering and sorting capabilities use the indexed attributes system, allowing efficient querying based on attribute values.

Sources: [ofrak_core/test_ofrak/unit/test_data_attributes.py:7-54](), [ofrak_core/test_ofrak/service/resource_service/conftest.py:21-103]()

---

# Page: OFRAK Context

# OFRAK Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ofrak_core/ofrak/__main__.py](ofrak_core/ofrak/__main__.py)
- [ofrak_core/ofrak/cli/command/gui.py](ofrak_core/ofrak/cli/command/gui.py)
- [ofrak_core/ofrak/cli/command/identify.py](ofrak_core/ofrak/cli/command/identify.py)
- [ofrak_core/ofrak/cli/command/unpack.py](ofrak_core/ofrak/cli/command/unpack.py)
- [ofrak_core/ofrak/cli/ofrak_cli.py](ofrak_core/ofrak/cli/ofrak_cli.py)
- [ofrak_core/ofrak/ofrak_context.py](ofrak_core/ofrak/ofrak_context.py)
- [ofrak_core/test_ofrak/unit/test_ofrak_cli.py](ofrak_core/test_ofrak/unit/test_ofrak_cli.py)
- [ofrak_core/test_ofrak/unit/test_ofrak_context.py](ofrak_core/test_ofrak/unit/test_ofrak_context.py)

</details>



The OFRAK Context is the central orchestration system within OFRAK that manages resources, components, and services during binary analysis and modification operations. It serves as the bridge between user interface layers (CLI, GUI, Python API) and the core functionality of OFRAK.

For information about the Resource system itself, see [Resource Model](#3.1). For details on Components, see [Components](#1.2).

## Overview

OFRAK Context serves as the runtime environment for OFRAK operations. It manages:

1. Resource lifecycle (creation, modification, deletion)
2. Component discovery and execution
3. Service coordination (ID, data, resource, and job services)
4. Dependency injection and management

The `OFRAKContext` class is created by the `OFRAK` class, which handles configuration, initialization, and component discovery. 

```mermaid
graph TD
    subgraph "OFRAK Context System"
        direction LR
        OFRAK["OFRAK"] -->|"creates"| OFRAKContext["OFRAKContext"]
        OFRAKContext -->|"creates and manages"| Resources["Resources"]
        OFRAKContext -->|"discovers and uses"| Components["Components"]
        OFRAKContext -->|"coordinates"| Services["OFRAK Services"]

        Services --> IDService["IDServiceInterface"]
        Services --> DataService["DataServiceInterface"]
        Services --> ResourceService["ResourceServiceInterface"]
        Services --> JobService["JobServiceInterface"]
        
        Resources --> ResourceFactory["ResourceFactory"]
        Components --> ComponentLocator["ComponentLocatorInterface"]
    end
```

Sources: [ofrak_core/ofrak/ofrak_context.py:38-118](), [ofrak_core/ofrak/ofrak_context.py:121-244]()

## Initialization and Lifecycle

### Creating an OFRAK Context

The normal flow for creating and using an OFRAK Context is:

1. Create an `OFRAK` instance with configuration options
2. Use discovery to find components
3. Create `OFRAKContext` instance
4. Run analysis/modification operations
5. Shutdown the context

```mermaid
sequenceDiagram
    participant User
    participant OFRAK
    participant DiscoverySystem
    participant OFRAKContext
    
    User->>OFRAK: create(logging_level, etc.)
    User->>OFRAK: discover(module)
    Note over OFRAK,DiscoverySystem: Discovers components in module
    User->>OFRAK: create_ofrak_context()
    OFRAK->>OFRAKContext: initialize(services, factories, components)
    OFRAK->>OFRAKContext: start_context()
    OFRAKContext-->>OFRAK: context ready
    OFRAK-->>User: context ready
    User->>OFRAKContext: create_root_resource(name, data)
    OFRAKContext-->>User: resource
    Note over User,OFRAKContext: Perform analysis/modification
    User->>OFRAKContext: shutdown_context()
```

Sources: [ofrak_core/ofrak/ofrak_context.py:164-192](), [ofrak_core/test_ofrak/unit/test_ofrak_context.py:17-32]()

### OFRAK Context Internals

The `OFRAKContext` class is instantiated with:

1. A dependency injector
2. A resource factory
3. A component locator
4. Various services (ID, data, resource, job)

It maintains a global reference so that code anywhere can access the current context through `get_current_ofrak_context()`.

```python
# Example creating and using an OFRAK context
ofrak = OFRAK()
ofrak.discover(some_module)

async def analyze_binary(ofrak_context, binary_path):
    resource = await ofrak_context.create_root_resource_from_file(binary_path)
    await resource.identify()
    # Perform analysis
    
ofrak.run(analyze_binary, "path/to/binary")
```

Sources: [ofrak_core/ofrak/ofrak_context.py:38-58](), [ofrak_core/ofrak/ofrak_context.py:247-254]()

## Core Functionality

### Resource Creation

OFRAK Context provides three primary methods for creating root resources:

1. `create_root_resource(name, data, tags)` - Create from raw bytes
2. `create_root_resource_from_file(file_path)` - Create from a file
3. `create_root_resource_from_directory(dir_path)` - Create from a directory structure

These methods create a root resource with appropriate tags and metadata, which then becomes the starting point for analysis and modification.

```mermaid
graph TD
    subgraph "Resource Creation"
        direction LR
        OFRAKContext["OFRAKContext"]
        CreateRoot["create_root_resource()"]
        CreateFile["create_root_resource_from_file()"]
        CreateDir["create_root_resource_from_directory()"]
        
        OFRAKContext --> CreateRoot
        OFRAKContext --> CreateFile
        OFRAKContext --> CreateDir
        
        CreateRoot -->|"creates"| RootResource["Root Resource"]
        CreateFile -->|"reads file and creates"| RootResource
        CreateDir -->|"reads directory and creates"| RootResource
        
        RootResource -->|"parent of"| ChildResources["Child Resources"]
    end
```

Sources: [ofrak_core/ofrak/ofrak_context.py:60-104](), [ofrak_core/test_ofrak/unit/test_ofrak_context.py:94-119]()

### Component System Integration

The OFRAK Context connects users to components through the ComponentLocator. Components discovered during initialization are registered with the component locator, which can later find appropriate components for specific operations based on resource tags and component targets.

```mermaid
flowchart LR
    subgraph "Component System Integration"
        direction TB
        OFRAK["OFRAK"] -->|"discovers"| Components["Components"]
        OFRAK -->|"creates"| OFRAKContext["OFRAKContext"]
        Components -->|"registered with"| ComponentLocator["ComponentLocator"]
        OFRAKContext -->|"uses"| ComponentLocator
        Resource["Resource"] -->|"request component"| OFRAKContext
        OFRAKContext -->|"finds appropriate"| Component["Component"]
        Component -->|"operates on"| Resource
    end
```

Sources: [ofrak_core/ofrak/ofrak_context.py:173-174](), [ofrak_core/ofrak/ofrak_context.py:218-244]()

### Service Management

The OFRAK Context manages several services that provide core functionality:

1. **ID Service** - Generates unique IDs for resources and jobs
2. **Data Service** - Manages binary data for resources
3. **Resource Service** - Maintains resource metadata and relationships
4. **Job Service** - Handles job scheduling and tracking

These services work together to provide the complete functionality of OFRAK.

```mermaid
graph TD
    subgraph "Service Architecture"
        direction TB
        OFRAKContext["OFRAKContext"]
        
        OFRAKContext -->|"uses"| IDService["IDServiceInterface"]
        OFRAKContext -->|"uses"| DataService["DataServiceInterface"]
        OFRAKContext -->|"uses"| ResourceService["ResourceServiceInterface"]
        OFRAKContext -->|"uses"| JobService["JobServiceInterface"]
        
        IDService -->|"generates IDs for"| Resources["Resources"]
        IDService -->|"generates IDs for"| Jobs["Jobs"]
        DataService -->|"stores data for"| Resources
        ResourceService -->|"manages metadata for"| Resources
        JobService -->|"schedules and tracks"| Jobs
        Jobs -->|"perform operations on"| Resources
    end
```

Sources: [ofrak_core/ofrak/ofrak_context.py:44-57](), [ofrak_core/ofrak/ofrak_context.py:106-117]()

## Using OFRAK Context

### Direct Access in Code

The most common way to use OFRAK Context is through the `OFRAK.run()` method, which creates a context, runs a function within it, and then shuts it down:

```python
from ofrak import OFRAK

# Initialize OFRAK
ofrak = OFRAK()

# Define an async function that uses the context
async def analyze_binary(ofrak_context, binary_path):
    resource = await ofrak_context.create_root_resource_from_file(binary_path)
    await resource.identify()
    # Perform analysis
    
# Run the function with OFRAK context
ofrak.run(analyze_binary, "path/to/binary")
```

Sources: [ofrak_core/ofrak/ofrak_context.py:194-206](), [ofrak_core/test_ofrak/unit/test_ofrak_context.py:17-32]()

### Accessing Current Context

In some cases, code needs to access the current OFRAK context without having it passed as a parameter. This can be done using the `get_current_ofrak_context()` function:

```python
from ofrak.ofrak_context import get_current_ofrak_context

# Somewhere in your code
def some_function():
    # Get the current context
    context = get_current_ofrak_context()
    # Use the context
```

This is particularly useful in components and other code that may be called indirectly.

Sources: [ofrak_core/ofrak/ofrak_context.py:247-254](), [ofrak_core/test_ofrak/unit/test_ofrak_context.py:65-91]()

### CLI Integration

The OFRAK CLI creates and uses contexts for its commands. Each command typically:

1. Creates an OFRAK instance
2. Configures logging and components
3. Creates a context
4. Performs operations
5. Shuts down the context

For example, the `identify` command loads a file into a resource and identifies its structures:

```mermaid
flowchart TD
    subgraph "CLI Command Flow"
        direction TB
        CliCommand["CLI Command (e.g., identify)"]
        OFRAK["OFRAK Instance"]
        OFRAKContext["OFRAKContext"]
        Resource["Resource"]
        Operation["Operation (e.g., identify())"]
        
        CliCommand -->|"creates"| OFRAK
        OFRAK -->|"creates"| OFRAKContext
        OFRAKContext -->|"creates"| Resource
        Resource -->|"performs"| Operation
        Operation -->|"updates"| Resource
        Resource -->|"results shown in"| CliCommand
    end
```

Sources: [ofrak_core/ofrak/cli/ofrak_cli.py:105-204](), [ofrak_core/ofrak/cli/command/identify.py:51-66](), [ofrak_core/ofrak/cli/command/unpack.py:79-135]()

## Advanced Topics

### Global Context Management

OFRAK uses a global variable in the `ofrak_context` module to store the current context. This allows components to access the context without having it explicitly passed. The context is set in `start_context()` and removed in `shutdown_context()`.

This pattern helps simplify component implementations but requires careful management of context lifecycles, especially in multi-threaded environments.

Sources: [ofrak_core/ofrak/ofrak_context.py:106-118](), [ofrak_core/test_ofrak/unit/test_ofrak_context.py:65-91]()

### Component Dependency Management

When creating a context, OFRAK can check component dependencies and exclude components that are missing dependencies:

```python
# Create OFRAK with dependency checking
ofrak = OFRAK(exclude_components_missing_dependencies=True)
```

This is useful to ensure that all components registered in the context will function correctly.

Sources: [ofrak_core/ofrak/ofrak_context.py:218-244](), [ofrak_core/test_ofrak/unit/test_ofrak_context.py:34-62]()

### Multi-Context Support

While OFRAK currently uses a global variable for context tracking, which limits use to one context per process, the architecture is designed to potentially support multiple contexts in the future by removing this limitation.

Sources: [ofrak_core/ofrak/ofrak_context.py:107-111](), [ofrak_core/ofrak/ofrak_context.py:247-254]()

---

# Page: File Formats

# File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disassemblers/ofrak_ghidra/requirements.txt](disassemblers/ofrak_ghidra/requirements.txt)
- [frontend/backend/nginx.conf](frontend/backend/nginx.conf)
- [frontend/backend/ofrak_server.Dockerfile](frontend/backend/ofrak_server.Dockerfile)
- [frontend/nginx.conf](frontend/nginx.conf)
- [ofrak-angr.yml](ofrak-angr.yml)
- [ofrak-dev.yml](ofrak-dev.yml)
- [ofrak_core/CHANGELOG.md](ofrak_core/CHANGELOG.md)
- [ofrak_core/ofrak/core/apk.py](ofrak_core/ofrak/core/apk.py)
- [ofrak_core/ofrak/core/binwalk.py](ofrak_core/ofrak/core/binwalk.py)
- [ofrak_core/ofrak/core/cpio.py](ofrak_core/ofrak/core/cpio.py)
- [ofrak_core/ofrak/core/dtb.py](ofrak_core/ofrak/core/dtb.py)
- [ofrak_core/ofrak/core/filesystem.py](ofrak_core/ofrak/core/filesystem.py)
- [ofrak_core/ofrak/core/gzip.py](ofrak_core/ofrak/core/gzip.py)
- [ofrak_core/ofrak/core/iso9660.py](ofrak_core/ofrak/core/iso9660.py)
- [ofrak_core/ofrak/core/lzo.py](ofrak_core/ofrak/core/lzo.py)
- [ofrak_core/ofrak/core/rar.py](ofrak_core/ofrak/core/rar.py)
- [ofrak_core/ofrak/core/seven_zip.py](ofrak_core/ofrak/core/seven_zip.py)
- [ofrak_core/ofrak/core/squashfs.py](ofrak_core/ofrak/core/squashfs.py)
- [ofrak_core/ofrak/core/tar.py](ofrak_core/ofrak/core/tar.py)
- [ofrak_core/ofrak/core/ubi.py](ofrak_core/ofrak/core/ubi.py)
- [ofrak_core/ofrak/core/ubifs.py](ofrak_core/ofrak/core/ubifs.py)
- [ofrak_core/ofrak/core/zstd.py](ofrak_core/ofrak/core/zstd.py)
- [ofrak_core/pytest_ofrak/patterns/pack_unpack_filesystem.py](ofrak_core/pytest_ofrak/patterns/pack_unpack_filesystem.py)
- [ofrak_core/pytest_ofrak/patterns/unpack_modify_pack.py](ofrak_core/pytest_ofrak/patterns/unpack_modify_pack.py)
- [ofrak_core/requirements.txt](ofrak_core/requirements.txt)
- [ofrak_core/test_ofrak/components/test_filesystem_component.py](ofrak_core/test_ofrak/components/test_filesystem_component.py)
- [ofrak_core/test_ofrak/components/test_iso_component.py](ofrak_core/test_ofrak/components/test_iso_component.py)

</details>



This page documents the various file formats that OFRAK supports for binary analysis and modification. It provides an overview of how file formats are handled within OFRAK's architecture, the identification mechanisms used, and details about each supported format category.

For information about the filesystem abstractions used to represent contents of these file formats, see [Filesystem Abstractions](#3.4).

## File Format Architecture

In OFRAK, file formats are handled through a component system where each format has a similar implementation pattern:

```mermaid
graph TD
    BinaryData["Binary Data"] --> Identifier["Identifier Component"]
    Identifier --> |"Identifies format"| ResourceTag["Resource Tag\n(e.g., GzipData, TarArchive)"]
    ResourceTag --> Unpacker["Unpacker Component\n(e.g., GzipUnpacker)"]
    Unpacker --> |"Extract contents"| Children["Child Resources"]
    Children --> Modifier["Optional Modifier\nComponents"]
    Modifier --> |"Make changes"| ModifiedChildren["Modified Children"]
    ModifiedChildren --> Packer["Packer Component\n(e.g., GzipPacker)"]
    Packer --> |"Rebuild/compress"| ModifiedResource["Modified Resource"]
```

Each file format in OFRAK typically includes:

1. A **Resource Tag** class that identifies the format (e.g., `GzipData`, `TarArchive`)
2. An **Identifier** component that recognizes the format
3. An **Unpacker** component that extracts content (e.g., `GzipUnpacker`)
4. A **Packer** component that rebuilds/compresses (e.g., `GzipPacker`)

Sources: [ofrak_core/ofrak/core/gzip.py](), [ofrak_core/ofrak/core/tar.py](), [ofrak_core/ofrak/core/cpio.py]()

## File Format Identification

OFRAK uses a unified identification system to automatically detect and tag binary data with the appropriate file format:

```mermaid
flowchart TD
    BinaryData["Binary Data"] --> MagicIdentifier["MagicIdentifier"]
    MagicIdentifier --> MagicMimePattern["MagicMimePattern\n(MIME type matching)"]
    MagicIdentifier --> MagicDescriptionPattern["MagicDescriptionPattern\n(description matching)"]
    MagicIdentifier --> RawMagicPattern["RawMagicPattern\n(custom logic)"]
    MagicMimePattern --> |"Match found"| TagResource["Tag resource with\nappropriate ResourceTag"]
    MagicDescriptionPattern --> |"Match found"| TagResource
    RawMagicPattern --> |"Match found"| TagResource
    TagResource --> |"e.g., Tag as GzipData"| ReadyForUnpacking["Ready for unpacking"]
```

The identification process uses several mechanisms:
- **MIME type matching**: Maps MIME types to resource tags
- **Description matching**: Uses libmagic descriptions
- **Raw magic patterns**: Custom matching functions for specialized formats

Sources: [ofrak_core/CHANGELOG.md:62-68](), [ofrak_core/ofrak/core/magic.py]()

## Supported File Format Categories

OFRAK handles a wide range of file formats organized into several categories:

```mermaid
graph TD
    FileFormats["OFRAK File Format Support"]
    
    Archives["Archive Formats"]
    Compression["Compression Formats"]
    Filesystems["Filesystem Formats"]
    Firmware["Firmware/Device Formats"]
    
    FileFormats --> Archives
    FileFormats --> Compression
    FileFormats --> Filesystems
    FileFormats --> Firmware
    
    Archives --> Zip["ZIP (ZipArchive)"]
    Archives --> Tar["TAR (TarArchive)"]
    Archives --> Rar["RAR (RarArchive)"]
    Archives --> SevenZ["7-Zip (SevenZFilesystem)"]
    Archives --> Cpio["CPIO (CpioFilesystem)"]
    Archives --> Apk["APK (Apk)"]
    
    Compression --> Gzip["GZIP (GzipData)"]
    Compression --> Lzo["LZO (LzoData)"]
    Compression --> Zstd["ZSTD (ZstdData)"]
    Compression --> Bzip2["BZIP2 (Bzip2Data)"]
    Compression --> Xz["XZ (XzData)"]
    
    Filesystems --> Iso9660["ISO9660 (ISO9660Image)"]
    Filesystems --> Squashfs["SquashFS (SquashfsFilesystem)"]
    Filesystems --> Ubifs["UBIFS (Ubifs)"]
    Filesystems --> Jffs2["JFFS2 (Jffs2Filesystem)"]
    Filesystems --> ExtFs["EXT2/3/4 Filesystems"]
    Filesystems --> Ubi["UBI (Ubi)"]
    
    Firmware --> Dtb["Device Tree Blob (DeviceTreeBlob)"]
    Firmware --> Uf2["UF2 File (Uf2File)"]
```

Sources: [ofrak_core/CHANGELOG.md:14-24](), [ofrak_core/requirements.txt]()

### Archive Formats

Archives contain multiple files and directories organized in a container format:

| Format | Resource Tag | Description | External Dependencies |
|--------|--------------|-------------|------------------------|
| ZIP | `ZipArchive` | Standard ZIP compressed archives | `unzip` tool |
| TAR | `TarArchive` | Tape Archive format | `tar` |
| RAR | `RarArchive` | RAR compressed archives | `unar` |
| 7-Zip | `SevenZFilesystem` | 7-Zip compressed archives | `7zz` |
| CPIO | `CpioFilesystem` | CPIO archive format | `cpio` |
| APK | `Apk` | Android application package | `apktool`, `java`, `uber-apk-signer` |

Sources: [ofrak_core/ofrak/core/apk.py](), [ofrak_core/ofrak/core/tar.py](), [ofrak_core/ofrak/core/cpio.py](), [ofrak_core/ofrak/core/seven_zip.py](), [ofrak_core/ofrak/core/rar.py]()

### Compression Formats

Formats that compress single files:

| Format | Resource Tag | Description | External Dependencies |
|--------|--------------|-------------|------------------------|
| GZIP | `GzipData` | GZIP compressed data | `zlib` (Python), `pigz` (optional) |
| LZO | `LzoData` | LZO compressed data | `lzop` |
| ZSTD | `ZstdData` | Zstandard compression | `zstd` |
| BZIP2 | `Bzip2Data` | BZIP2 compression | Various |
| XZ | `XzData` | XZ compression | Various |

Sources: [ofrak_core/ofrak/core/gzip.py](), [ofrak_core/ofrak/core/lzo.py](), [ofrak_core/ofrak/core/zstd.py]()

### Filesystem Formats

Formats that represent complete filesystems:

| Format | Resource Tag | Description | External Dependencies |
|--------|--------------|-------------|------------------------|
| ISO9660 | `ISO9660Image` | CD/DVD filesystem | `mkisofs` |
| SquashFS | `SquashfsFilesystem` | Compressed read-only filesystem | `mksquashfs`, `unsquashfs` |
| UBIFS | `Ubifs` | UBIFS filesystem | `mkfs.ubifs`, Python `lzo` |
| JFFS2 | `Jffs2Filesystem` | Flash filesystem | Various |
| EXT2/3/4 | Various | Linux filesystems | Various |
| UBI | `Ubi` | UBI flash image format | `ubinize`, Python `lzo` |

Sources: [ofrak_core/ofrak/core/iso9660.py](), [ofrak_core/ofrak/core/squashfs.py](), [ofrak_core/ofrak/core/ubifs.py](), [ofrak_core/ofrak/core/ubi.py]()

### Firmware and Device Formats

Formats commonly used in embedded systems and device firmware:

| Format | Resource Tag | Description | External Dependencies |
|--------|--------------|-------------|------------------------|
| DTB | `DeviceTreeBlob` | Device Tree Blob | `fdt` Python library |
| UF2 | `Uf2File` | USB Flashing Format | None |

Sources: [ofrak_core/ofrak/core/dtb.py](), [ofrak_core/CHANGELOG.md:15]()

## Example Implementation: GZIP

The GZIP implementation illustrates how file formats are typically structured in OFRAK:

```mermaid
classDiagram
    class GenericBinary {
        <<ResourceTag>>
    }
    class GzipData {
        <<ResourceTag>>
        +get_file() Resource
    }
    class GzipUnpacker {
        <<Unpacker>>
        +unpack(resource, config) void
        +unpack_with_zlib_module(data) bytes
    }
    class GzipPacker {
        <<Packer>>
        +pack(resource, config) void
        +pack_with_zlib_module(data) bytes
        +pack_with_pigz(data) bytes
    }
    
    GenericBinary <|-- GzipData
    GzipData <-- GzipUnpacker : targets
    GzipData <-- GzipPacker : targets
```

- `GzipData` is a resource tag inheriting from `GenericBinary`
- `GzipUnpacker` extracts compressed content, creating a child resource
- `GzipPacker` recompresses data when modifications are made
- Magic patterns register the format for automatic identification

Sources: [ofrak_core/ofrak/core/gzip.py:35-131]()

## External Dependencies

Many file format handlers rely on external tools, which are declared using the `ComponentExternalTool` class:

```python
PIGZ = ComponentExternalTool(
    "pigz", "https://zlib.net/pigz/", "--help", apt_package="pigz", brew_package="pigz"
)
```

These dependencies can be:
- Python libraries (like `fdt` for Device Tree Blobs)
- Command-line tools (like `tar`, `unzip`, `7zz`)
- System packages (through apt, brew, etc.)

OFRAK's CLI can check for missing dependencies:
```
python -m ofrak deps
```

Sources: [ofrak_core/ofrak/core/gzip.py:20-22](), [ofrak_core/CHANGELOG.md:211-214]()

## Filesystem Integration

Many archive and filesystem formats use OFRAK's filesystem abstractions internally:

```mermaid
classDiagram
    class FilesystemRoot {
        <<ResourceView>>
        +initialize_from_disk(path) void
        +flush_to_disk(path) string
        +get_entry(path) FilesystemEntry
        +list_dir() dict
        +add_folder(...) Folder
        +add_file(...) Resource
    }
    class FilesystemEntry {
        <<ResourceView>>
        +name string
        +stat os.stat_result
        +xattrs Dict[str, bytes]
        +get_name() string
        +get_path() string
        +flush_to_disk(root_path) void
    }
    class File {
        <<FilesystemEntry>>
    }
    class Folder {
        <<FilesystemEntry>>
        +get_entry(path) FilesystemEntry
        +list_dir() dict
    }
    class SpecialFileType {
        <<FilesystemEntry>>
    }
    
    FilesystemEntry <|-- File
    FilesystemEntry <|-- Folder
    FilesystemEntry <|-- SpecialFileType
    FilesystemRoot --> FilesystemEntry : contains
```

These components provide a consistent way to handle:
- File/directory organization
- Metadata (permissions, ownership, timestamps)
- Extended attributes
- Special file types (symlinks, devices, etc.)

Sources: [ofrak_core/ofrak/core/filesystem.py:39-723](), [ofrak_core/test_ofrak/components/test_filesystem_component.py]()

## Working with File Formats in OFRAK

A typical workflow involves:

1. **Identification**: Automatic via magic pattern system
2. **Unpacking**: Extracting content from the format
3. **Analysis/Modification**: Working with the extracted content
4. **Packing**: Rebuilding the format after modifications

Example code pattern:
```python
# Working with a GZIP file
resource = await ofrak_context.create_root_resource_from_file("example.gz")
await resource.identify()  # Tags as GzipData
await resource.unpack()    # Extracts compressed content
# Get the extracted content
child = await resource.get_only_child()
# Modify the child...
await resource.pack()      # Recompress with changes
```

Sources: [ofrak_core/pytest_ofrak/patterns/unpack_modify_pack.py](), [ofrak_core/pytest_ofrak/patterns/pack_unpack_filesystem.py]()

## Testing File Format Support

OFRAK includes test patterns for validating format unpackers and packers:

1. `UnpackModifyPackPattern` - Tests the ability to unpack a format, modify its contents, and pack it back
2. `FilesystemPackUnpackVerifyPattern` - Specifically tests filesystem formats by comparing directory structures

These ensure that file format implementations can correctly round-trip data and preserve all necessary metadata.

Sources: [ofrak_core/pytest_ofrak/patterns/unpack_modify_pack.py](), [ofrak_core/pytest_ofrak/patterns/pack_unpack_filesystem.py](), [ofrak_core/test_ofrak/components/test_iso_component.py]()

## Advanced File Format Features

Many file formats support additional features:

- **Configuration Options**: Some packers accept configuration (e.g., `ZstdPackerConfig` for compression level)
- **Format Variants**: Support for format variants (e.g., `CpioArchiveType` for different CPIO types)
- **External Process Management**: Many components use asynchronous subprocess execution for external tools
- **File Type Extensions**: Specialized formats like APK extend ZipArchive, inheriting its functionality

Sources: [ofrak_core/ofrak/core/zstd.py:28-55](), [ofrak_core/ofrak/core/cpio.py:29-43](), [ofrak_core/ofrak/core/apk.py:76-77]()

---

# Page: Filesystem Abstractions

# Filesystem Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ofrak_core/ofrak/core/dtb.py](ofrak_core/ofrak/core/dtb.py)
- [ofrak_core/ofrak/core/filesystem.py](ofrak_core/ofrak/core/filesystem.py)
- [ofrak_core/ofrak/core/iso9660.py](ofrak_core/ofrak/core/iso9660.py)
- [ofrak_core/ofrak/core/tar.py](ofrak_core/ofrak/core/tar.py)
- [ofrak_core/pytest_ofrak/patterns/pack_unpack_filesystem.py](ofrak_core/pytest_ofrak/patterns/pack_unpack_filesystem.py)
- [ofrak_core/pytest_ofrak/patterns/unpack_modify_pack.py](ofrak_core/pytest_ofrak/patterns/unpack_modify_pack.py)
- [ofrak_core/test_ofrak/components/test_filesystem_component.py](ofrak_core/test_ofrak/components/test_filesystem_component.py)
- [ofrak_core/test_ofrak/components/test_iso_component.py](ofrak_core/test_ofrak/components/test_iso_component.py)

</details>



This page documents OFRAK's filesystem abstraction classes, which provide a unified interface for working with files, directories, and other filesystem entities regardless of their source. These abstractions allow OFRAK to treat a variety of file-containing resources (such as archive files, disk images, etc.) as if they were regular filesystems, making it possible to navigate, extract, modify, and repack their contents.

For information about specific file formats that leverage these abstractions, see [File Formats](#3.3).

## Core Filesystem Classes

OFRAK represents filesystem elements through a hierarchy of classes, with `FilesystemEntry` as the base class and more specific types deriving from it.

```mermaid
classDiagram
    class ResourceView {
        <<abstract>>
    }
    class FilesystemEntry {
        name: str
        stat: Optional[os.stat_result]
        xattrs: Optional[Dict[str, bytes]]
        get_name()
        set_stat()
        modify_stat_attribute()
        modify_xattr_attribute()
        get_path()
        apply_stat_attrs()
        is_file()
        is_folder()
        is_link()
        is_device()
        flush_to_disk()
    }
    class File {
    }
    class Folder {
        get_entry()
        list_dir()
    }
    class SpecialFileType {
        <<abstract>>
    }
    class SymbolicLink {
        source_path: str
    }
    class BlockDevice {
    }
    class CharacterDevice {
    }
    class FIFOPipe {
    }
    class FilesystemRoot {
        initialize_from_disk()
        flush_to_disk()
        get_entry()
        list_dir()
        add_folder()
        add_file()
        remove_file()
        add_special_file_entry()
    }
    
    ResourceView <|-- FilesystemEntry
    ResourceView <|-- FilesystemRoot
    FilesystemEntry <|-- File
    FilesystemEntry <|-- Folder
    FilesystemEntry <|-- SpecialFileType
    SpecialFileType <|-- SymbolicLink
    SpecialFileType <|-- BlockDevice
    SpecialFileType <|-- CharacterDevice
    SpecialFileType <|-- FIFOPipe
```

Sources: [ofrak_core/ofrak/core/filesystem.py:39-726]()

## FilesystemEntry

`FilesystemEntry` is the base class for all filesystem elements in OFRAK. It provides common attributes and methods for working with any type of filesystem entry.

### Attributes

- `name`: The name of the filesystem entry
- `stat`: Optional OS stat result (permissions, ownership, timestamps)
- `xattrs`: Optional extended attributes (as key-value pairs)

### Key Methods

- `get_name()`: Get the base name of the entry
- `get_path()`: Get the full path of the entry (relative to the filesystem root)
- `set_stat()`, `modify_stat_attribute()`: Set or modify filesystem attributes
- `modify_xattr_attribute()`: Modify extended attributes
- `flush_to_disk()`: Write the entry to disk
- Type checking: `is_file()`, `is_folder()`, `is_link()`, `is_device()`, etc.

```python
# Example usage of FilesystemEntry
entry = await resource.view_as(FilesystemEntry)
print(f"Name: {entry.get_name()}")
print(f"Path: {await entry.get_path()}")
if entry.is_file():
    print("This is a file")
elif entry.is_folder():
    print("This is a folder")
```

Sources: [ofrak_core/ofrak/core/filesystem.py:39-266]()

## File and Folder Classes

### File

The `File` class represents a regular file in a filesystem. It inherits from both `FilesystemEntry` and `GenericBinary`, making it possible to treat files as both filesystem entries and binary data.

### Folder

The `Folder` class represents a directory in a filesystem. It extends `FilesystemEntry` with methods specific to directories:

- `get_entry(path)`: Get a child entry by its path (relative to this folder)
- `list_dir()`: List all direct children of this folder

```python
# Example usage of Folder
folder = await resource.view_as(Folder)
entries = await folder.list_dir()
for name, entry in entries.items():
    print(f"Entry: {name}, Type: {'Folder' if entry.is_folder() else 'File'}")
```

Sources: [ofrak_core/ofrak/core/filesystem.py:268-316]()

## Special File Types

OFRAK supports various special file types that exist in UNIX-like filesystems:

### SymbolicLink

Represents a symbolic link pointing to another file or directory. Contains a `source_path` attribute indicating the target.

### BlockDevice and CharacterDevice

Represent block and character device files. These are special files that provide access to device drivers.

### FIFOPipe

Represents a FIFO (named pipe), which is used for inter-process communication.

Sources: [ofrak_core/ofrak/core/filesystem.py:318-356]()

## FilesystemRoot

`FilesystemRoot` is a key class that represents the root of a filesystem. It provides methods for working with an entire filesystem:

### Initialization and Flushing

- `initialize_from_disk(path)`: Create a resource tree from a real filesystem
- `flush_to_disk(path)`: Write the entire filesystem to disk

### Navigation

- `get_entry(path)`: Get an entry by its path
- `list_dir()`: List all direct children

### Modification

- `add_folder(path)`: Create a new folder
- `add_file(path, data)`: Create a new file with the given data
- `remove_file(path)`: Remove a file
- `add_special_file_entry(path, view)`: Add a special file type

```python
# Example: Creating a new file in a filesystem
filesystem_root = await resource.view_as(FilesystemRoot)
new_file = await filesystem_root.add_file(
    "path/to/new_file.txt", 
    b"Hello, World!",
    file_stat_result=os.stat_result((0o100644, 0, 0, 0, 0, 0, 0, 0, 0, 0))
)
```

Sources: [ofrak_core/ofrak/core/filesystem.py:366-723]()

## Filesystem Operations Flow

```mermaid
flowchart TD
    subgraph "Initialize From Disk"
        A["initialize_from_disk()"] --> B["Walk directory tree"]
        B --> C["For each entry: create Resource"]
        C --> D["Set attributes (stat, xattrs)"]
        D --> E["Add to resource tree"]
    end
    
    subgraph "Get and Modify Entries"
        F["get_entry(path)"] --> G["Search in resource tree"]
        G --> H["Return FilesystemEntry view"]
        H --> I["Modify content or attributes"]
        I --> J["save()"]
    end
    
    subgraph "Flush To Disk"
        K["flush_to_disk()"] --> L["For each entry"]
        L --> M["Create folders if needed"]
        M --> N["Write file data"]
        N --> O["Set permissions/ownership"]
        O --> P["Set extended attributes"]
    end
    
    A -.-> F
    F -.-> K
```

Sources: [ofrak_core/ofrak/core/filesystem.py:366-532]()

## Resource Navigation

The filesystem abstractions in OFRAK provide a hierarchical view of files and directories, allowing for intuitive navigation of the filesystem structure:

```mermaid
flowchart TD
    subgraph "Resource Navigation"
        Root["FilesystemRoot"] --> FolderA["Folder: 'folder_a'"]
        Root --> FileA["File: 'file_a.txt'"]
        Root --> SymLink["SymbolicLink: 'link.txt'"]
        
        FolderA --> SubfolderB["Folder: 'subfolder_b'"]
        FolderA --> FileB["File: 'file_b.txt'"]
        
        SubfolderB --> FileC["File: 'file_c.txt'"]
        
        SymLink -.-> FileA
    end
    
    subgraph "Path Mapping"
        P1["'/folder_a'"] -.-> FolderA
        P2["'/folder_a/file_b.txt'"] -.-> FileB
        P3["'/folder_a/subfolder_b/file_c.txt'"] -.-> FileC
        P4["'/link.txt'"] -.-> SymLink
    end
```

Sources: [ofrak_core/ofrak/core/filesystem.py:121-141](), [ofrak_core/ofrak/core/filesystem.py:282-304](), [ofrak_core/ofrak/core/filesystem.py:534-556]()

## Handling Filesystem Attributes

OFRAK's filesystem abstractions handle various filesystem metadata:

### File Statistics (stat)

The `FilesystemEntry.stat` attribute stores an `os.stat_result` object containing:
- File mode (permissions)
- Owner and group IDs
- File size
- Access, modification, and creation times
- Device ID (for device files)

### Extended Attributes (xattrs)

Extended attributes provide additional metadata beyond the standard file stats:
- Stored as key-value pairs in `FilesystemEntry.xattrs`
- Preserved when flushing to disk or repacking archives
- Platform-specific (more limited on Windows)

```python
# Example: Modifying permissions
await file_entry.modify_stat_attribute(stat.ST_MODE, 0o755)  # Make executable

# Example: Setting extended attribute
await file_entry.modify_xattr_attribute("user.comment", b"Important file")
```

Sources: [ofrak_core/ofrak/core/filesystem.py:70-119](), [ofrak_core/ofrak/core/filesystem.py:143-159]()

## Cross-Platform Compatibility

The filesystem abstractions handle platform-specific differences:

- Paths are always stored in POSIX format with forward slashes
- When flushing to disk on Windows, special handling is provided for permissions and ownership
- Extended attributes have fallback behavior on platforms where they're not fully supported
- Special file types (devices, FIFOs) have graceful fallbacks on Windows

Sources: [ofrak_core/ofrak/core/filesystem.py:31-36](), [ofrak_core/ofrak/core/filesystem.py:143-159](), [ofrak_core/ofrak/core/filesystem.py:220-265]()

## Filesystem Abstractions in Supported File Formats

OFRAK's filesystem abstractions are used by various file format components:

| Format | Class | Description |
|--------|-------|-------------|
| TAR | `TarArchive` | TAR archive files (implements `FilesystemRoot`) |
| ISO9660 | `ISO9660Image` | ISO disk images (implements `FilesystemRoot`) |
| Device Tree Blob | `DeviceTreeBlob` | Device Tree filesystem nodes and properties |

These formats use the filesystem abstractions to represent their internal structure as a filesystem, allowing users to navigate and modify them just like regular directories and files.

Sources: [ofrak_core/ofrak/core/tar.py:22-27](), [ofrak_core/ofrak/core/iso9660.py:67-83](), [ofrak_core/ofrak/core/dtb.py:66-81]()

## Testing and Verification

OFRAK includes utilities for testing filesystem packers and unpackers to ensure filesystem integrity:

- `FilesystemPackUnpackVerifyPattern`: A test pattern that verifies no information is lost after packing and unpacking
- Verification includes:
  - File data integrity
  - Directory structure
  - File permissions and ownership
  - Extended attributes
  - Symbolic links
  - Special file types

```python
# Example of a test using FilesystemPackUnpackVerifyPattern
class TestTarUnpackPack(FilesystemPackUnpackVerifyPattern):
    async def create_root_resource(self, ofrak_context, directory):
        # Create a TAR archive
        # ...
        
    async def unpack(self, root_resource):
        await root_resource.unpack_recursively()
        
    async def repack(self, root_resource):
        await root_resource.pack_recursively()
        
    async def extract(self, root_resource, extract_dir):
        # Extract using tar command
        # ...
```

Sources: [ofrak_core/pytest_ofrak/patterns/pack_unpack_filesystem.py:16-180]()

## Example Workflows

### Creating a File System Hierarchy

```mermaid
sequenceDiagram
    participant User
    participant Root as FilesystemRoot
    participant DirA as Folder
    participant File as File
    
    User->>Root: create_root_resource(tags=[FilesystemRoot])
    User->>Root: add_folder("dir_a")
    Root->>DirA: create
    User->>Root: add_file("dir_a/file.txt", data=b"content")
    Root->>DirA: get_entry("dir_a")
    DirA->>File: create_child
    User->>Root: flush_to_disk("/output/path")
```

Sources: [ofrak_core/ofrak/core/filesystem.py:569-663]()

### Loading and Modifying a File System

```mermaid
sequenceDiagram
    participant User
    participant Root as FilesystemRoot
    participant File as File
    
    User->>Root: create_root_resource(tags=[FilesystemRoot])
    User->>Root: initialize_from_disk("/input/path")
    User->>Root: get_entry("path/to/file.txt")
    Root->>File: return file
    User->>File: modify content
    User->>Root: flush_to_disk("/output/path")
```

Sources: [ofrak_core/ofrak/core/filesystem.py:376-500](), [ofrak_core/ofrak/core/filesystem.py:502-532]()

## Integration with Other OFRAK Subsystems

The filesystem abstractions integrate with other OFRAK subsystems:

- **Resource System**: Filesystem entries are represented as resources in the resource tree
- **Component System**: Unpackers create filesystem entries; packers reconstruct filesystems
- **Attributes and Tags**: Filesystem metadata is stored in attributes; entry types are represented by tags

For example, when unpacking a TAR archive:
1. The `TarUnpacker` component recognizes a TAR archive
2. It creates a `FilesystemRoot` view and initializes it from the extracted contents
3. The resulting resource tree reflects the filesystem hierarchy from the archive
4. Modifications can be made to files and directories
5. The `TarPacker` component can then repack the modified filesystem back into a TAR archive

Sources: [ofrak_core/ofrak/core/tar.py:29-115](), [ofrak_core/ofrak/core/iso9660.py:159-253]()

---

# Page: Binary Analysis & Modification

# Binary Analysis & Modification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disassemblers/ofrak_ghidra/CHANGELOG.md](disassemblers/ofrak_ghidra/CHANGELOG.md)
- [ofrak_core/ofrak/core/strings.py](ofrak_core/ofrak/core/strings.py)
- [ofrak_core/test_ofrak/components/assets/elf/libc_elf_dyn_lib](ofrak_core/test_ofrak/components/assets/elf/libc_elf_dyn_lib)
- [ofrak_core/test_ofrak/components/test_string.py](ofrak_core/test_ofrak/components/test_string.py)
- [ofrak_patch_maker/CHANGELOG.md](ofrak_patch_maker/CHANGELOG.md)
- [ofrak_patch_maker/ofrak_patch_maker/toolchain/abstract.py](ofrak_patch_maker/ofrak_patch_maker/toolchain/abstract.py)
- [ofrak_patch_maker/ofrak_patch_maker/toolchain/gnu.py](ofrak_patch_maker/ofrak_patch_maker/toolchain/gnu.py)
- [ofrak_patch_maker/ofrak_patch_maker/toolchain/gnu_arm.py](ofrak_patch_maker/ofrak_patch_maker/toolchain/gnu_arm.py)
- [ofrak_patch_maker/ofrak_patch_maker_test/__init__.py](ofrak_patch_maker/ofrak_patch_maker_test/__init__.py)
- [ofrak_patch_maker/ofrak_patch_maker_test/test_arm_toolchain.py](ofrak_patch_maker/ofrak_patch_maker_test/test_arm_toolchain.py)
- [ofrak_patch_maker/ofrak_patch_maker_test/test_x86_toolchain.py](ofrak_patch_maker/ofrak_patch_maker_test/test_x86_toolchain.py)
- [ofrak_patch_maker/ofrak_patch_maker_test/toolchain_c.py](ofrak_patch_maker/ofrak_patch_maker_test/toolchain_c.py)
- [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb](ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb)
- [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb](ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb)
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb](ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb)
- [ofrak_type/CHANGELOG.md](ofrak_type/CHANGELOG.md)
- [ofrak_type/ofrak_type/architecture.py](ofrak_type/ofrak_type/architecture.py)

</details>



This document explains OFRAK's capabilities for analyzing and modifying binaries. It covers how OFRAK leverages different disassembler backends, provides mechanisms for binary patching, and enables comprehensive binary modification workflows. For information about specific file formats, see [File Formats](#3.3), and for filesystem-related operations, see [Filesystem Abstractions](#3.4).

## Analysis Architecture

OFRAK uses a component-based architecture for binary analysis, integrating with various disassembler backends and providing specialized analyzers for different aspects of binary files.

```mermaid
graph TD
    subgraph "Binary Analysis Architecture"
        direction TB
        BinaryResource["Binary Resource"]
        ResourceTree["Resource Tree"]
        Analyzers["OFRAK Analyzers"]
        DisassemblerService["Disassembler Service"]
        
        BinaryResource --> |"unpack"| ResourceTree
        ResourceTree --> |"analyze"| Analyzers
        Analyzers --> |"use"| DisassemblerService
        
        subgraph "Disassembler Backends"
            direction LR
            Ghidra["Ghidra Backend"]
            Angr["Angr Backend"]
            BinaryNinja["Binary Ninja Backend"]
            Capstone["Capstone Backend"]
        end
        
        DisassemblerService --> Ghidra
        DisassemblerService --> Angr
        DisassemblerService --> BinaryNinja
        DisassemblerService --> Capstone
        
        Ghidra --> AnalysisResults["Analysis Results"]
        Angr --> AnalysisResults
        BinaryNinja --> AnalysisResults
        Capstone --> AnalysisResults
        
        AnalysisResults --> ResourceViews["Resource Views"]
        
        subgraph "Analysis Outputs"
            ComplexBlocks["Complex Blocks"]
            BasicBlocks["Basic Blocks"]
            Instructions["Instructions"]
            Strings["Strings"]
            Functions["Functions"]
        end
        
        ResourceViews --> ComplexBlocks
        ResourceViews --> BasicBlocks
        ResourceViews --> Instructions
        ResourceViews --> Strings
        ResourceViews --> Functions
    end
```

Sources:
- [disassemblers/ofrak_ghidra/CHANGELOG.md:11-20]()
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:64-69]()
- [ofrak_core/test_ofrak/components/test_string.py:38-57]()

### Disassembler Backends

OFRAK integrates with multiple disassembler backends to provide comprehensive binary analysis capabilities:

| Backend | Description | Features |
|---------|-------------|----------|
| Ghidra | Java-based disassembler from NSA | Full disassembly, decompilation, complex analysis |
| Angr | Python-based binary analysis framework | Symbolic execution, control flow analysis |
| Binary Ninja | Commercial disassembler | Intermediate language, graph view, API |
| Capstone | Lightweight disassembly framework | Fast disassembly, multi-architecture support |

These backends can be loaded into an OFRAK context to enable different analysis capabilities:

```python
import ofrak_ghidra
ofrak.injector.discover(ofrak_ghidra)
ghidra_context = await ofrak.create_ofrak_context()
```

Sources:
- [disassemblers/ofrak_ghidra/CHANGELOG.md:16-19]()
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:64-69]()

### Resource Views for Analysis

Analysis results are represented as resource views, which provide specialized interfaces for working with different types of binary elements:

```mermaid
flowchart TD
    subgraph "Analysis Resource Views Hierarchy"
        Resource["Resource"]
        
        Resource --> Instruction["Instruction View"]
        Resource --> BasicBlock["Basic Block View"]
        Resource --> ComplexBlock["Complex Block View"]
        Resource --> AsciiString["ASCII String View"]
        Resource --> ELF["ELF View"]
        
        Instruction --- InstructionAttributes["virtual_address\nsize\nmnemonic\noperands\nmode"]
        
        BasicBlock --- BasicBlockAttributes["virtual_address\nsize\ninstructions"]
        
        ComplexBlock --- ComplexBlockAttributes["virtual_address\nsize\nbasic_blocks\nname\nsymbol"]
        
        AsciiString --- AsciiStringAttributes["text"]
        
        ELF --- ELFAttributes["header\nprogram_headers\nsection_headers"]
    end
```

To access these specialized views, OFRAK provides the `view_as` method:

```python
# Example of accessing an ELF view
elf_view = await root_resource.view_as(Elf)
program_header = await elf_view.get_program_headers()

# Example of filtering for a specific resource view
main_complex_block = await root_resource.get_only_descendant_as_view(
    v_type=ComplexBlock,
    r_filter=ResourceFilter(
        attribute_filters=(ResourceAttributeValueFilter(ComplexBlock.Symbol, "main"),)
    )
)
```

Sources:
- [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:153-158]()
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:172-178]()

### String Analysis

OFRAK provides capabilities for analyzing strings in binaries through the `StringsUnpacker` and `AsciiStringAnalyzer` components:

```mermaid
flowchart TD
    subgraph "String Analysis Process"
        BinaryResource["Binary Resource"]
        StringsUnpacker["StringsUnpacker"]
        StringResources["String Resources"]
        AsciiStringAnalyzer["AsciiStringAnalyzer"]
        AsciiStringView["AsciiString View"]
        
        BinaryResource --> |"run"| StringsUnpacker
        StringsUnpacker --> |"creates"| StringResources
        StringResources --> |"analyze"| AsciiStringAnalyzer
        AsciiStringAnalyzer --> |"produces"| AsciiStringView
    end
```

The `StringsUnpacker` identifies strings in binary data using regular expressions:

```python
# Pattern for strings in non-code regions (at least 2 printable characters)
SHORT_STRING_PATTERN = re.compile(b"([ -~\n\t\r]{2,})\x00")

# Pattern for strings in code regions (at least 8 printable characters)
LONG_STRING_PATTERN = re.compile(b"([ -~\n\t\r]{8,})\x00")
```

Sources:
- [ofrak_core/ofrak/core/strings.py:122-134]()
- [ofrak_core/test_ofrak/components/test_string.py:38-57]()

## Modification Architecture

OFRAK provides several mechanisms for modifying binaries, from direct in-place editing to sophisticated patch creation and application.

```mermaid
flowchart TD
    subgraph "Binary Modification Architecture"
        BinaryResource["Binary Resource"]
        ModificationTargets["Modification Targets"]
        Modifiers["OFRAK Modifiers"]
        ModifiedResource["Modified Resource"]
        
        BinaryResource --> |"identify"| ModificationTargets
        ModificationTargets --> |"apply"| Modifiers
        Modifiers --> |"produce"| ModifiedResource
        
        subgraph "Modification Types"
            InPlaceModification["In-Place Modification"]
            BinaryPatching["Binary Patching"]
            StringPatching["String Patching"]
            FunctionReplacement["Function Replacement"]
        end
        
        Modifiers --> InPlaceModification
        Modifiers --> BinaryPatching
        Modifiers --> StringPatching
        Modifiers --> FunctionReplacement
        
        subgraph "Patch Making System"
            PatchMaker["PatchMaker"]
            ToolchainSystem["Toolchain System"]
            PatchRegionConfig["PatchRegionConfig"]
        end
        
        FunctionReplacement --> PatchMaker
        PatchMaker --> ToolchainSystem
        PatchMaker --> PatchRegionConfig
    end
```

Sources:
- [ofrak_patch_maker/ofrak_patch_maker/patch_maker.py]() (inference)
- [ofrak_core/ofrak/core/strings.py:33-46]()
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:302-330]()

### In-Place Instruction Rewriting

OFRAK supports direct modification of instructions through the combination of an assembler service and binary patching:

```mermaid
flowchart TD
    subgraph "Instruction Rewriting Process"
        direction TB
        FindInstruction["Find Instruction"]
        AssembleNewInstruction["Assemble New Instruction"]
        PatchBinary["Patch Binary"]
        
        FindInstruction --> AssembleNewInstruction
        AssembleNewInstruction --> PatchBinary
        
        subgraph "Components"
            KeystoneAssembler["KeystoneAssemblerService"]
            BinaryPatchModifier["BinaryPatchModifier"]
        end
        
        AssembleNewInstruction --> |"uses"| KeystoneAssembler
        PatchBinary --> |"uses"| BinaryPatchModifier
    end
```

Example workflow from the tutorial:

1. Find the specific instruction to modify:
```python
ret_instruction = await main_cb.resource.get_only_descendant_as_view(
    v_type=Instruction,
    r_filter=ResourceFilter(
        attribute_filters=(ResourceAttributeValueFilter(Instruction.Mnemonic, "ret"),)
    )
)
```

2. Assemble the new instruction:
```python
new_instruction = await assembler_service.assemble(
    assembly=f"jmp {main_cb.virtual_address}",
    vm_addr=ret_instruction.virtual_address,
    program_attributes=program_attributes,
)
```

3. Apply the patch:
```python
await root_resource.run(
    BinaryPatchModifier,
    BinaryPatchConfig(
        offset=range_in_root.start,
        patch_bytes=new_instruction,
    ),
)
```

Sources:
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:218-229]()
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:257-272]()
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:302-330]()

### String Patching

OFRAK provides specialized modifiers for patching strings in binaries:

- `StringPatchingModifier`: Patches a string at a specific offset
- `StringFindReplaceModifier`: Finds and replaces all occurrences of a string

```python
# Example of string patching at a specific offset
config = StringPatchingConfig(10, "Oh hello there!", null_terminate=True)
await resource.run(StringPatchingModifier, config)

# Example of find-and-replace
config = StringFindReplaceConfig(
    to_find="me the way",
    replace_with="WHAT!!!",
    null_terminate=True
)
await resource.run(StringFindReplaceModifier, config)
```

Sources:
- [ofrak_core/ofrak/core/strings.py:18-46]()
- [ofrak_core/ofrak/core/strings.py:49-84]()
- [ofrak_core/test_ofrak/components/test_string.py:59-110]()

## Patch Making System

The Patch Making system is a sophisticated component for creating and applying patches to binaries. It sits at the core of OFRAK's binary modification capabilities.

```mermaid
flowchart TD
    subgraph "Patch Making System"
        SourceCode["Source Code"]
        PatchMaker["PatchMaker"]
        BOM["BOM (Bill of Materials)"]
        PatchRegionConfig["PatchRegionConfig"]
        FEM["FEM (Firmware Extension Module)"]
        ModifiedBinary["Modified Binary"]
        
        SourceCode --> |"input to"| PatchMaker
        PatchMaker --> |"creates"| BOM
        BOM --> |"configured by"| PatchRegionConfig
        BOM --> |"combined with"| FEM
        PatchRegionConfig --> |"defines regions for"| FEM
        FEM --> |"applied to"| ModifiedBinary
        
        subgraph "Toolchain System"
            Toolchain["Toolchain"]
            Compiler["Compiler"]
            Assembler["Assembler"]
            Linker["Linker"]
        end
        
        PatchMaker --> |"uses"| Toolchain
        Toolchain --> Compiler
        Toolchain --> Assembler
        Toolchain --> Linker
    end
```

Sources:
- [ofrak_patch_maker/CHANGELOG.md:64-67]()
- [ofrak_patch_maker/ofrak_patch_maker_test/toolchain_c.py:23-84]()
- [ofrak_patch_maker/ofrak_patch_maker_test/toolchain_c.py:87-171]()

### Toolchain System

The Toolchain system provides cross-compilation capabilities for different architectures:

```mermaid
flowchart TD
    subgraph "Toolchain Hierarchy"
        AbstractToolchain["Toolchain (Abstract)"]
        
        AbstractToolchain --> GNUToolchain["Abstract_GNU_Toolchain"]
        AbstractToolchain --> LLVMToolchain["LLVM_Toolchain"]
        
        GNUToolchain --> GNU10["GNU_10_Toolchain"]
        
        GNU10 --> GNUX86_64["GNU_X86_64_LINUX_EABI_10_3_0_Toolchain"]
        GNU10 --> GNUX86_32["GNU_X86_32_LINUX_EABI_10_3_0_Toolchain"]
        GNU10 --> GNUARM["GNU_ARM_NONE_EABI_10_2_1_Toolchain"]
        GNU10 --> GNUAVR["GNU_AVR_5_Toolchain"]
        GNU10 --> GNUSPARC["GNU_BCC_SPARC_Toolchain"]
        
        AbstractToolchain --- ToolchainMethods["preprocess()\ncompile()\nassemble()\nlink()\ngenerate_linker_include_file()"]
    end
```

Each Toolchain implementation provides methods for preprocessing, compiling, assembling, and linking code for a specific architecture. The toolchain is configured through a `ToolchainConfig` object:

```python
tc_config = ToolchainConfig(
    file_format=BinFileType.ELF,
    force_inlines=True,
    relocatable=False,
    no_std_lib=True,
    no_jump_tables=True,
    no_bss_section=True,
    create_map_files=True,
    compiler_optimization_level=CompilerOptimizationLevel.FULL,
    debug_info=True,
)

toolchain = GNU_ARM_NONE_EABI_10_2_1_Toolchain(processor_info, tc_config)
```

Sources:
- [ofrak_patch_maker/ofrak_patch_maker/toolchain/abstract.py:31-526]()
- [ofrak_patch_maker/ofrak_patch_maker/toolchain/gnu.py:22-379]()
- [ofrak_patch_maker/ofrak_patch_maker/toolchain/gnu_arm.py:9-60]()
- [ofrak_patch_maker/ofrak_patch_maker_test/test_arm_toolchain.py:120-132]()

### Bill of Materials (BOM)

The Bill of Materials (BOM) represents the compiled source code and associated metadata for a patch:

```python
# Example of creating a BOM
bom = patch_maker.make_bom(
    name="example_1",
    source_list=[source_path],
    object_list=[],
    header_dirs=[source_dir],
)
```

Sources:
- [ofrak_patch_maker/ofrak_patch_maker_test/toolchain_c.py:125-130]()

### Patch Region Configuration

The `PatchRegionConfig` specifies where patches should be placed in the target binary:

```python
# Example of creating segments for a patch
text_segment = Segment(
    segment_name=".text",
    vm_address=0x6FE173D0,
    offset=0,
    is_entry=False,
    length=0x100,
    access_perms=MemoryPermissions.RX,
)

# Mapping segments to object files
segment_dict = {object_path: (text_segment,)}

# Creating a PatchRegionConfig
patch_region_config = PatchRegionConfig("example_patch", segment_dict)
```

Sources:
- [ofrak_patch_maker/ofrak_patch_maker_test/toolchain_c.py:60-80]()
- [ofrak_patch_maker/ofrak_patch_maker_test/test_arm_toolchain.py:144-172]()

### Firmware Extension Module (FEM)

The FEM is the final, executable patch that can be applied to a binary:

```python
# Example of creating a FEM
fem = patch_maker.make_fem([(bom, patch_region_config)], exec_path)
```

Sources:
- [ofrak_patch_maker/ofrak_patch_maker_test/toolchain_c.py:81]()
- [ofrak_patch_maker/ofrak_patch_maker_test/toolchain_c.py:168]()

## Architecture Support

OFRAK supports a wide range of architectures through its flexible toolchain system:

| Architecture | Toolchain Support | Description |
|--------------|------------------|-------------|
| x86 (32-bit) | GNU_X86_32_LINUX_EABI_10_3_0_Toolchain | Intel x86 32-bit architecture |
| x86 (64-bit) | GNU_X86_64_LINUX_EABI_10_3_0_Toolchain | Intel/AMD x86-64 architecture |
| ARM (32-bit) | GNU_ARM_NONE_EABI_10_2_1_Toolchain | 32-bit ARM architecture (including Thumb mode) |
| ARM (64-bit) | Support via ArchInfo | AArch64 architecture |
| AVR | GNU_AVR_5_Toolchain | Atmel AVR microcontroller architecture |
| SPARC | GNU_BCC_SPARC_Toolchain | SPARC RISC architecture |
| MIPS | Support via ArchInfo | MIPS RISC architecture |
| PowerPC | Support via ArchInfo | PowerPC RISC architecture |
| M68K | Support via ArchInfo | Motorola 68000 architecture |

The `ArchInfo` class provides a unified way to specify architecture details:

```python
# Example ARM architecture specification
arm_arch = ArchInfo(
    isa=InstructionSet.ARM,
    sub_isa=SubInstructionSet.ARMv8A,
    bit_width=BitWidth.BIT_32,
    endianness=Endianness.LITTLE_ENDIAN,
    processor=ProcessorType.GENERIC_A9_V7_THUMB,
)
```

Sources:
- [ofrak_type/ofrak_type/architecture.py:10-182]()
- [ofrak_patch_maker/ofrak_patch_maker_test/test_x86_toolchain.py:5-55]()
- [ofrak_patch_maker/ofrak_patch_maker_test/test_arm_toolchain.py:36-94]()

## Binary Analysis & Modification Workflow

The typical workflow for analyzing and modifying binaries in OFRAK follows this pattern:

```mermaid
flowchart TD
    subgraph "Binary Analysis & Modification Workflow"
        CreateResource["Create Resource from Binary"]
        Unpack["Unpack Binary"]
        Analyze["Analyze Binary"]
        GetViews["Get Views of Components"]
        Modify["Modify Components"]
        Pack["Pack Binary"]
        Flush["Flush to Disk"]
        
        CreateResource --> Unpack
        Unpack --> Analyze
        Analyze --> GetViews
        GetViews --> Modify
        Modify --> Pack
        Pack --> Flush
    end
```

Example workflow from the tutorials:

```python
async def chase_tail(ofrak_context, input_filename, output_filename):
    # Create resource and unpack
    root_resource = await ofrak_context.create_root_resource_from_file(input_filename)
    await root_resource.unpack_recursively()
    
    # Find components to modify (get views)
    main_cb = await get_main_complex_block(root_resource)
    ret_instruction = await get_complex_block_ret_instruction(main_cb)
    
    # Get necessary information for modification
    program_attributes = await root_resource.analyze(ProgramAttributes)
    
    # Create the modification
    looping_instruction = await get_looping_instruction(
        main_cb, ret_instruction, program_attributes
    )
    
    # Apply the modification
    range_in_root = await ret_instruction.resource.get_data_range_within_root()
    await root_resource.run(
        BinaryPatchModifier,
        BinaryPatchConfig(
            offset=range_in_root.start,
            patch_bytes=looping_instruction,
        ),
    )
    
    # Pack and save the modified binary
    await root_resource.pack()
    await root_resource.flush_data_to_disk(output_filename)
```

Sources:
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:302-330]()
- [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:339-351]()
- [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb:136-153]()

The binary analysis and modification capabilities in OFRAK provide a comprehensive framework for working with binaries, from simple in-place instruction rewriting to sophisticated patch creation and application. These capabilities are built on top of the core resource model and component system, which allow for a highly flexible and extensible approach to binary analysis and modification.

---

# Page: Disassembler Backends

# Disassembler Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disassemblers/ofrak_angr/CHANGELOG.md](disassemblers/ofrak_angr/CHANGELOG.md)
- [disassemblers/ofrak_angr/ofrak_angr/components/angr_analyzer.py](disassemblers/ofrak_angr/ofrak_angr/components/angr_analyzer.py)
- [disassemblers/ofrak_angr/ofrak_angr/components/blocks/unpackers.py](disassemblers/ofrak_angr/ofrak_angr/components/blocks/unpackers.py)
- [disassemblers/ofrak_angr/ofrak_angr_test/test_unpackers.py](disassemblers/ofrak_angr/ofrak_angr_test/test_unpackers.py)
- [disassemblers/ofrak_angr/requirements.txt](disassemblers/ofrak_angr/requirements.txt)
- [disassemblers/ofrak_angr/setup.py](disassemblers/ofrak_angr/setup.py)
- [disassemblers/ofrak_binary_ninja/install_binary_ninja_headless_linux.sh](disassemblers/ofrak_binary_ninja/install_binary_ninja_headless_linux.sh)
- [disassemblers/ofrak_binary_ninja/setup.py](disassemblers/ofrak_binary_ninja/setup.py)
- [disassemblers/ofrak_capstone/requirements.txt](disassemblers/ofrak_capstone/requirements.txt)
- [disassemblers/ofrak_capstone/setup.py](disassemblers/ofrak_capstone/setup.py)
- [disassemblers/ofrak_ghidra/ofrak_ghidra/components/ghidra_analyzer.py](disassemblers/ofrak_ghidra/ofrak_ghidra/components/ghidra_analyzer.py)
- [disassemblers/ofrak_ghidra/ofrak_ghidra/config/ofrak_ghidra.conf.yml.default](disassemblers/ofrak_ghidra/ofrak_ghidra/config/ofrak_ghidra.conf.yml.default)
- [disassemblers/ofrak_ghidra/ofrak_ghidra/config/ofrak_ghidra_config.py](disassemblers/ofrak_ghidra/ofrak_ghidra/config/ofrak_ghidra_config.py)
- [disassemblers/ofrak_ghidra/ofrak_ghidra/constants.py](disassemblers/ofrak_ghidra/ofrak_ghidra/constants.py)
- [disassemblers/ofrak_ghidra/ofrak_ghidra/run_ghidra_server.sh](disassemblers/ofrak_ghidra/ofrak_ghidra/run_ghidra_server.sh)
- [disassemblers/ofrak_ghidra/ofrak_ghidra_test/assets/example_ghidra_package/example_ghidra_package.py](disassemblers/ofrak_ghidra/ofrak_ghidra_test/assets/example_ghidra_package/example_ghidra_package.py)
- [disassemblers/ofrak_ghidra/ofrak_ghidra_test/assets/example_ghidra_package/ghidra_scripts/GetCodeRegionsDuplicate.java](disassemblers/ofrak_ghidra/ofrak_ghidra_test/assets/example_ghidra_package/ghidra_scripts/GetCodeRegionsDuplicate.java)
- [disassemblers/ofrak_ghidra/ofrak_ghidra_test/test_additional_script_dirs.py](disassemblers/ofrak_ghidra/ofrak_ghidra_test/test_additional_script_dirs.py)
- [disassemblers/ofrak_ghidra/ofrak_ghidra_test/test_ghidra_config.py](disassemblers/ofrak_ghidra/ofrak_ghidra_test/test_ghidra_config.py)
- [disassemblers/ofrak_ghidra/ofrak_ghidra_test/test_ghidra_server.py](disassemblers/ofrak_ghidra/ofrak_ghidra_test/test_ghidra_server.py)
- [disassemblers/ofrak_ghidra/server.conf](disassemblers/ofrak_ghidra/server.conf)
- [disassemblers/ofrak_ghidra/setup.py](disassemblers/ofrak_ghidra/setup.py)
- [ofrak_core/ofrak/core/memory_region.py](ofrak_core/ofrak/core/memory_region.py)
- [ofrak_core/ofrak/service/error.py](ofrak_core/ofrak/service/error.py)
- [ofrak_core/test_ofrak/components/test_memory_region.py](ofrak_core/test_ofrak/components/test_memory_region.py)
- [ofrak_io/setup.py](ofrak_io/setup.py)
- [ofrak_patch_maker/setup.py](ofrak_patch_maker/setup.py)
- [ofrak_tutorial/setup.py](ofrak_tutorial/setup.py)
- [ofrak_type/setup.py](ofrak_type/setup.py)

</details>



## Purpose and Scope

OFRAK integrates with multiple disassembler backends to provide binary analysis capabilities for reverse engineering tasks. This page documents the available disassembler backends, their integration with OFRAK, and how they can be used. Each backend provides different capabilities and trade-offs in terms of analysis depth, performance, and platform support.

For information about using the binary analysis results to make patches, see [Patch Making](#4.2).

## Disassembler Backend Architecture

The disassembler backends in OFRAK are implemented as separate packages that integrate with the core system. Each backend provides components (Analyzers, Unpackers, Modifiers) that leverage external disassembly tools while conforming to OFRAK's component interfaces.

```mermaid
flowchart TD
    subgraph "OFRAK Core"
        OFRAKContext["OFRAKContext"]
        ComponentSystem["Component System"]
        ResourceSystem["Resource System"]
    end
    
    subgraph "Disassembler Backends"
        GhidraBackend["ofrak_ghidra"]
        AngrBackend["ofrak_angr"]
        BinaryNinjaBackend["ofrak_binary_ninja"]
        CapstoneBackend["ofrak_capstone"]
    end
    
    subgraph "External Tools"
        Ghidra["Ghidra Server"]
        Angr["Angr Library"]
        BinaryNinja["Binary Ninja"]
        Capstone["Capstone Library"]
    end
    
    OFRAKContext --> ComponentSystem
    OFRAKContext --> ResourceSystem
    
    ComponentSystem --> GhidraBackend
    ComponentSystem --> AngrBackend
    ComponentSystem --> BinaryNinjaBackend
    ComponentSystem --> CapstoneBackend
    
    GhidraBackend --> Ghidra
    AngrBackend --> Angr
    BinaryNinjaBackend --> BinaryNinja
    CapstoneBackend --> Capstone
```

Sources: 
- [disassemblers/ofrak_ghidra/setup.py:31-60]()
- [disassemblers/ofrak_angr/setup.py:32-76]()
- [disassemblers/ofrak_binary_ninja/setup.py:21-55]()
- [disassemblers/ofrak_capstone/setup.py:32-73]()

## Backend Components and Integration

Each disassembler backend implements specific OFRAK components that analyze binary data and create appropriate resource views.

```mermaid
classDiagram
    class Analyzer {
        <<interface>>
        +analyze(resource, config)
    }
    
    class Modifier {
        <<interface>>
        +modify(resource, config)
    }
    
    class Unpacker {
        <<interface>>
        +unpack(resource, config)
    }
    
    class GhidraProjectAnalyzer {
        +id = b"GhidraProjectAnalyzer"
        +analyze(resource, config)
    }
    
    class GhidraCodeRegionModifier {
        +id = b"GhidraCodeRegionModifier"
        +modify(resource, config)
    }
    
    class AngrAnalyzer {
        +id = b"AngrAnalyzer"
        +analyze(resource, config)
    }
    
    class AngrCodeRegionUnpacker {
        +unpack(resource, config)
    }
    
    class AngrComplexBlockUnpacker {
        +unpack(resource, config)
    }
    
    Analyzer <|-- GhidraProjectAnalyzer
    Analyzer <|-- AngrAnalyzer
    Modifier <|-- GhidraCodeRegionModifier
    Unpacker <|-- AngrCodeRegionUnpacker
    Unpacker <|-- AngrComplexBlockUnpacker
```

Sources:
- [disassemblers/ofrak_ghidra/ofrak_ghidra/components/ghidra_analyzer.py:78-502]()
- [disassemblers/ofrak_ghidra/ofrak_ghidra/components/ghidra_analyzer.py:428-470]()
- [disassemblers/ofrak_angr/ofrak_angr/components/angr_analyzer.py:35-56]()
- [disassemblers/ofrak_angr/ofrak_angr/components/blocks/unpackers.py:26-291]()

### Ghidra Backend

The Ghidra backend (`ofrak_ghidra`) provides integration with NSA's Ghidra reverse engineering framework. It uses a client-server architecture where OFRAK communicates with a Ghidra server to perform analysis.

#### Key Components

1. **GhidraProjectAnalyzer**: This analyzer creates and analyzes a Ghidra project for a binary. It can either create a new project or load an existing one.

2. **GhidraCodeRegionModifier**: This component modifies code regions using Ghidra's analysis results.

3. **GhidraCustomLoadAnalyzer**: A specialized analyzer for custom loading of binary data into Ghidra.

#### Configuration and Environment

The Ghidra backend is configured through a YAML configuration file that specifies paths, connection parameters, and server settings.

| Configuration Parameter | Description |
|-------------------------|-------------|
| ghidra_path | Path to the Ghidra installation |
| ghidra_version | Version of Ghidra being used |
| ghidra_log_file | Path to Ghidra's log file |
| ghidra_server_user | Username for Ghidra server |
| ghidra_server_pass | Password for Ghidra server |
| ghidra_repository_host | Hostname for Ghidra repository |
| ghidra_repository_port | Port for Ghidra repository |
| ghidra_analysis_host | Hostname for Ghidra analysis server |
| ghidra_analysis_port | Port for Ghidra analysis server |

Sources:
- [disassemblers/ofrak_ghidra/ofrak_ghidra/config/ofrak_ghidra_config.py:14-94]()
- [disassemblers/ofrak_ghidra/ofrak_ghidra/constants.py:1-28]()
- [disassemblers/ofrak_ghidra/ofrak_ghidra/config/ofrak_ghidra.conf.yml.default:1-14]()

#### Server Management

The Ghidra backend includes utilities to start, stop, and configure the Ghidra server. OFRAK communicates with this server to perform analysis operations.

Sources:
- [disassemblers/ofrak_ghidra/ofrak_ghidra/run_ghidra_server.sh:1-53]()
- [disassemblers/ofrak_ghidra/server.conf:1-247]()

### Angr Backend

The Angr backend (`ofrak_angr`) integrates with the angr binary analysis framework, a Python-based platform for analyzing binaries.

#### Key Components

1. **AngrAnalyzer**: Performs analysis using angr and maintains the results for use by other components.

2. **AngrCodeRegionUnpacker**: Unpacks code regions using angr's CFG (Control Flow Graph) analysis.

3. **AngrComplexBlockUnpacker**: Unpacks complex blocks into basic blocks and data words based on angr's analysis.

4. **AngrCodeRegionModifier**: Modifies code regions to account for PIE (Position Independent Executable) binaries.

#### Configuration

The Angr backend can be configured through the `AngrAnalyzerConfig` class, which allows customization of the angr analysis parameters:

| Configuration Parameter | Description |
|-------------------------|-------------|
| cfg_analyzer | The CFG analysis algorithm to use (default: CFGFast) |
| cfg_analyzer_args | Arguments to pass to the CFG analyzer |
| project_args | Arguments to pass to the angr Project constructor |
| post_cfg_analysis_hook | Custom code to run after CFG analysis |

Sources:
- [disassemblers/ofrak_angr/ofrak_angr/components/angr_analyzer.py:24-32]()
- [disassemblers/ofrak_angr/ofrak_angr/components/blocks/unpackers.py:26-291]()
- [disassemblers/ofrak_angr/requirements.txt:1-3]()

### Binary Ninja Backend

The Binary Ninja backend (`ofrak_binary_ninja`) provides integration with the Binary Ninja disassembler. It requires a Binary Ninja license to operate.

Sources:
- [disassemblers/ofrak_binary_ninja/setup.py:21-55]()
- [disassemblers/ofrak_binary_ninja/install_binary_ninja_headless_linux.sh:1-18]()

### Capstone Backend

The Capstone backend (`ofrak_capstone`) integrates with the Capstone disassembly framework, a lightweight multi-platform, multi-architecture disassembly framework.

Sources:
- [disassemblers/ofrak_capstone/setup.py:32-73]()
- [disassemblers/ofrak_capstone/requirements.txt:1-2]()

## Resource Workflow with Disassembler Backends

The following diagram illustrates how disassembler backends interact with OFRAK's resource system to analyze and unpack binary code:

```mermaid
sequenceDiagram
    participant User
    participant BinaryResource as "Binary Resource"
    participant Analyzer as "Disassembler Analyzer"
    participant DisasmBackend as "Disassembler Backend"
    participant Unpacker as "Code Region Unpacker"
    participant ResourceHierarchy as "Resource Hierarchy"
    
    User->>BinaryResource: Create resource from binary
    User->>BinaryResource: Identify
    User->>BinaryResource: Analyze with disassembler
    
    BinaryResource->>Analyzer: Run appropriate analyzer
    
    alt Ghidra Backend
        Analyzer->>DisasmBackend: Create Ghidra project
        DisasmBackend->>DisasmBackend: Start Ghidra server
        DisasmBackend->>DisasmBackend: Import binary
        DisasmBackend->>DisasmBackend: Analyze binary
    else Angr Backend
        Analyzer->>DisasmBackend: Create angr project
        DisasmBackend->>DisasmBackend: Build CFG
        DisasmBackend->>DisasmBackend: Run analysis
    end
    
    DisasmBackend-->>Analyzer: Return analysis results
    Analyzer-->>BinaryResource: Store analysis results
    
    User->>BinaryResource: Unpack
    BinaryResource->>Unpacker: Run code region unpacker
    Unpacker->>Analyzer: Get analysis results
    Analyzer-->>Unpacker: Provide analysis data
    
    Unpacker->>ResourceHierarchy: Create code regions
    Unpacker->>ResourceHierarchy: Create complex blocks
    Unpacker->>ResourceHierarchy: Create basic blocks
    Unpacker->>ResourceHierarchy: Create instructions
    
    ResourceHierarchy-->>BinaryResource: Update resource tree
    BinaryResource-->>User: Return updated resource
```

Sources:
- [disassemblers/ofrak_ghidra/ofrak_ghidra/components/ghidra_analyzer.py:143-168]()
- [disassemblers/ofrak_angr/ofrak_angr/components/angr_analyzer.py:40-56]()
- [disassemblers/ofrak_angr/ofrak_angr/components/blocks/unpackers.py:26-61]()

## Memory Region Handling

All disassembler backends work with OFRAK's memory region abstractions to represent code structures at different levels of granularity.

```mermaid
classDiagram
    class MemoryRegion {
        +virtual_address: int
        +size: int
        +end_vaddr()
        +vaddr_range()
        +contains(vaddr)
        +create_child_region(child_mr)
    }
    
    class CodeRegion {
        +virtual_address: int
        +size: int
    }
    
    class ComplexBlock {
        +virtual_address: int
        +size: int
        +name: str
    }
    
    class BasicBlock {
        +virtual_address: int
        +size: int
        +mode: InstructionSetMode
        +is_exit_point: bool
        +exit_vaddr: Optional[int]
    }
    
    MemoryRegion <|-- CodeRegion
    MemoryRegion <|-- ComplexBlock
    MemoryRegion <|-- BasicBlock
```

The memory region hierarchy created by disassemblers provides a structured view of the binary:

- **CodeRegion**: Represents executable regions of memory
- **ComplexBlock**: Typically represents a function or subroutine
- **BasicBlock**: Represents a straight-line code sequence with no branches except at entry and exit

Sources:
- [ofrak_core/ofrak/core/memory_region.py:16-159]()
- [disassemblers/ofrak_angr/ofrak_angr/components/blocks/unpackers.py:54-92]()
- [disassemblers/ofrak_angr/ofrak_angr/components/blocks/unpackers.py:121-177]()

## Comparison of Backends

Each disassembler backend offers different capabilities and trade-offs:

| Backend | Strengths | Considerations | Setup Complexity |
|---------|-----------|----------------|------------------|
| **Ghidra** | Comprehensive analysis, decompilation | Requires Java, server setup | High |
| **Angr** | Advanced symbolic execution, Python-based | Memory-intensive for large binaries | Medium |
| **Binary Ninja** | Good UI integration, scriptable | Commercial license required | Medium |
| **Capstone** | Lightweight, fast disassembly | Basic disassembly only, no advanced analysis | Low |

## Using Disassembler Backends

To use a specific disassembler backend, you need to:

1. Install the appropriate backend package
2. Configure the backend (if required)
3. Use the appropriate analyzer component in your code

### Example: Analyzing with Ghidra

```python
# Assuming you have a resource created from a binary
await resource.identify()
# GhidraProjectAnalyzer will be automatically selected if available
ghidra_project = await resource.analyze(GhidraProject)
```

### Example: Analyzing with Angr

```python
# Assuming you have a resource created from a binary
await resource.identify()
# Configure the analyzer with custom settings
config = AngrAnalyzerConfig(
    cfg_analyzer_args={"normalize": True, "resolve_indirect_jumps": True}
)
# Run the analyzer with config
angr_analysis = await resource.analyze(AngrAnalysis, config)
```

## Extending Disassembler Backends

OFRAK provides mechanisms to extend existing backends or add new ones by:

1. Creating new components that implement Analyzer, Unpacker, or Modifier interfaces
2. Using the OfrakGhidraMixin for Ghidra-specific extensions
3. Registering custom Ghidra scripts

Sources:
- [disassemblers/ofrak_ghidra/ofrak_ghidra_test/assets/example_ghidra_package/example_ghidra_package.py:1-15]()
- [disassemblers/ofrak_ghidra/ofrak_ghidra_test/test_additional_script_dirs.py:1-24]()

## Troubleshooting

Common issues with disassembler backends include:

1. **Ghidra server connectivity issues**: Check that the Ghidra server is running and properly configured.
2. **Version compatibility**: Ensure that the backend package version is compatible with the external tool version.
3. **Missing analysis results**: Some binaries may require specific analysis settings to produce meaningful results.

For Ghidra-specific issues, check the Ghidra log file specified in the configuration.

---

# Page: Patch Making

# Patch Making

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ofrak_core/ofrak/core/patch_maker/modifiers.py](ofrak_core/ofrak/core/patch_maker/modifiers.py)
- [ofrak_core/test_ofrak/components/test_patch_maker_component.py](ofrak_core/test_ofrak/components/test_patch_maker_component.py)
- [ofrak_core/test_ofrak/unit/component/mock_component.py](ofrak_core/test_ofrak/unit/component/mock_component.py)
- [ofrak_core/test_ofrak/unit/component/test_default_config.py](ofrak_core/test_ofrak/unit/component/test_default_config.py)
- [ofrak_core/test_ofrak/unit/test_resource.py](ofrak_core/test_ofrak/unit/test_resource.py)
- [ofrak_patch_maker/CHANGELOG.md](ofrak_patch_maker/CHANGELOG.md)
- [ofrak_patch_maker/ofrak_patch_maker/toolchain/abstract.py](ofrak_patch_maker/ofrak_patch_maker/toolchain/abstract.py)
- [ofrak_patch_maker/ofrak_patch_maker/toolchain/gnu.py](ofrak_patch_maker/ofrak_patch_maker/toolchain/gnu.py)
- [ofrak_patch_maker/ofrak_patch_maker/toolchain/gnu_arm.py](ofrak_patch_maker/ofrak_patch_maker/toolchain/gnu_arm.py)
- [ofrak_patch_maker/ofrak_patch_maker_test/__init__.py](ofrak_patch_maker/ofrak_patch_maker_test/__init__.py)
- [ofrak_patch_maker/ofrak_patch_maker_test/test_arm_toolchain.py](ofrak_patch_maker/ofrak_patch_maker_test/test_arm_toolchain.py)
- [ofrak_patch_maker/ofrak_patch_maker_test/test_x86_toolchain.py](ofrak_patch_maker/ofrak_patch_maker_test/test_x86_toolchain.py)
- [ofrak_patch_maker/ofrak_patch_maker_test/toolchain_c.py](ofrak_patch_maker/ofrak_patch_maker_test/toolchain_c.py)
- [ofrak_type/CHANGELOG.md](ofrak_type/CHANGELOG.md)
- [ofrak_type/ofrak_type/architecture.py](ofrak_type/ofrak_type/architecture.py)

</details>



## Purpose and Scope

The OFRAK Patch Making system enables binary modification through source code patches. It provides mechanisms to inject compiled code into specific memory locations, replace existing functions with new implementations, and manage the build and linking process for patches. This system builds upon OFRAK's resource model to provide high-level abstractions for common binary patching tasks.

This page focuses on the patch creation and injection components. For information about allocating space for patches, see [Free Space Allocation](#4.3).

Sources: [ofrak_core/ofrak/core/patch_maker/modifiers.py:28-37](), [ofrak_patch_maker/ofrak_patch_maker/patch_maker.py]()

## Architecture Overview

The Patch Making system consists of several components working together to create and apply patches to binary resources:

```mermaid
flowchart TD
    subgraph "Patch Making Components"
        direction TB
        SourceBundle["SourceBundle"]
        PatchFromSourceModifier["PatchFromSourceModifier"]
        SegmentInjectorModifier["SegmentInjectorModifier"]
        FunctionReplacementModifier["FunctionReplacementModifier"]
        
        FunctionReplacementModifier -->|uses| PatchFromSourceModifier
        PatchFromSourceModifier -->|uses| SegmentInjectorModifier
        SourceBundle -->|input to| PatchFromSourceModifier
    end
    
    subgraph "Toolchain System"
        direction TB
        PatchMaker["PatchMaker"]
        Toolchain["Toolchain (abstract)"]
        ToolchainConfig["ToolchainConfig"]
        GNU_Toolchain["GNU_Toolchain"]
        LLVM_Toolchain["LLVM_Toolchain"]
        
        Toolchain <-- ToolchainConfig
        GNU_Toolchain -->|implements| Toolchain
        LLVM_Toolchain -->|implements| Toolchain
        PatchMaker -->|uses| Toolchain
    end
    
    subgraph "Build Process"
        direction TB
        BOM["BOM (Bill of Materials)"]
        LinkableSymbols["LinkableSymbols"]
        SegmentAllocation["Segment Allocation"]
        FEM["FEM (Final Executable Module)"]
        
        BOM -->|has| LinkableSymbols
        BOM -->|enables| SegmentAllocation
        SegmentAllocation -->|produces| FEM
    end
    
    PatchFromSourceModifier -->|creates| PatchMaker
    PatchMaker -->|generates| BOM
    BOM -->|used by| PatchFromSourceModifier
    FEM -->|used by| SegmentInjectorModifier
```

**Patch Making System Architecture**

Sources: [ofrak_core/ofrak/core/patch_maker/modifiers.py:79-176](), [ofrak_patch_maker/ofrak_patch_maker/toolchain/abstract.py:31-87]()

## Core Components

### SourceBundle

The `SourceBundle` class represents a directory structure containing source code files for a patch. It's implemented as a recursive dictionary that maps file/directory names to their contents (either bytes for files or nested `SourceBundle` objects for directories).

```mermaid
classDiagram
    class SourceBundle {
        Dict[str, Union[bytes, SourceBundle]]
        +slurp(path: str) SourceBundle
        +dump(target_path: str) void
    }
```

**SourceBundle Class Diagram**

Key methods:
- `slurp(path)`: Recursively reads a file system path into an in-memory `SourceBundle`
- `dump(target_path)`: Writes a `SourceBundle` back to the file system

Sources: [ofrak_core/ofrak/core/patch_maker/modifiers.py:29-76]()

### PatchFromSourceModifier

The `PatchFromSourceModifier` compiles source code into a patch and applies it to a binary. It uses a toolchain to build the source code and creates a patch that can be injected at specific memory addresses.

```mermaid
classDiagram
    class PatchFromSourceModifierConfig {
        source_code: SourceBundle
        source_patches: Dict[str, Tuple[Segment, ...]]
        toolchain_config: ToolchainConfig
        toolchain: Type[Toolchain]
        header_directories: Tuple[SourceBundle, ...]
        patch_name: Optional[str]
    }
    
    class PatchFromSourceModifier {
        +modify(resource: Resource, config: PatchFromSourceModifierConfig) None
    }
    
    PatchFromSourceModifier -- PatchFromSourceModifierConfig
```

**PatchFromSourceModifier Class Diagram**

The `PatchFromSourceModifierConfig` specifies:
- Source code bundle
- Which source files to patch and where to inject them
- Toolchain configuration for compilation
- Optional header directories

Sources: [ofrak_core/ofrak/core/patch_maker/modifiers.py:78-176]()

### SegmentInjectorModifier

The `SegmentInjectorModifier` handles the low-level task of injecting compiled code segments into specific memory regions of a binary.

```mermaid
classDiagram
    class SegmentInjectorModifierConfig {
        segments_and_data: Tuple[Tuple[Segment, bytes], ...]
        +from_fem(fem: FEM) SegmentInjectorModifierConfig
    }
    
    class SegmentInjectorModifier {
        +modify(resource: Resource, config: SegmentInjectorModifierConfig) None
    }
    
    SegmentInjectorModifier -- SegmentInjectorModifierConfig
    
    class Segment {
        segment_name: str
        vm_address: int
        offset: int
        is_entry: bool
        length: int
        access_perms: MemoryPermissions
        is_bss: bool
    }
    
    SegmentInjectorModifierConfig --> Segment
```

**SegmentInjectorModifier Class Diagram**

The `SegmentInjectorModifierConfig` contains pairs of segments and their binary data to be injected into the binary.

Sources: [ofrak_core/ofrak/core/patch_maker/modifiers.py:178-291]()

### FunctionReplacementModifier

The `FunctionReplacementModifier` provides a high-level interface for replacing specific functions in a binary with new implementations.

```mermaid
classDiagram
    class FunctionReplacementModifierConfig {
        source_code: SourceBundle
        new_function_sources: Dict[str, str]
        toolchain_config: ToolchainConfig
        toolchain: Type[Toolchain]
        patch_name: Optional[str]
        header_directories: Tuple[SourceBundle, ...]
    }
    
    class FunctionReplacementModifier {
        +modify(resource: Resource, config: FunctionReplacementModifierConfig) None
        -_make_text_segment(complex_block: ComplexBlock) Segment
        -_verify_modes_are_the_same(complex_blocks: List[ComplexBlock]) None
    }
    
    FunctionReplacementModifier -- FunctionReplacementModifierConfig
    FunctionReplacementModifier --> PatchFromSourceModifier : uses
```

**FunctionReplacementModifier Class Diagram**

The `FunctionReplacementModifierConfig` specifies:
- Source code bundle
- Mapping from function names to replace to source files containing replacements
- Toolchain configuration for compilation
- Optional header directories

Sources: [ofrak_core/ofrak/core/patch_maker/modifiers.py:293-371]()

## Toolchain System

The toolchain system provides the build infrastructure for compiling and linking patches.

### Toolchain Interface

The `Toolchain` abstract class defines the interface for toolchains that compile and link patches.

```mermaid
classDiagram
    class Toolchain {
        <<abstract>>
        +preprocess(source_file: str, header_dirs: List[str], out_dir: str) str
        +compile(c_file: str, header_dirs: List[str], out_dir: str) str
        +assemble(asm_file: str, header_dirs: List[str], out_dir: str) str
        +link(o_files: List[str], exec_path: str, script: str) None
        +generate_linker_include_file(symbols: Dict[str, int], out_path: str) str
        +get_bin_file_symbols(executable_path: str) Dict[str, Tuple[int, LinkableSymbolType]]
        +get_bin_file_segments(path: str) Tuple[Segment, ...]
        +segment_alignment() int
    }
    
    class ToolchainConfig {
        file_format: BinFileType
        compiler_target: Optional[str]
        compiler_cpu: Optional[str]
        assembler_target: Optional[str]
        assembler_cpu: Optional[str]
        force_inlines: bool
        relocatable: bool
        no_std_lib: bool
        no_jump_tables: bool
        no_bss_section: bool
        debug_info: bool
        check_overlap: bool
    }
    
    Toolchain -- ToolchainConfig
```

**Toolchain Abstract Interface Diagram**

Sources: [ofrak_patch_maker/ofrak_patch_maker/toolchain/abstract.py:31-526]()

### GNU Toolchain Implementation

The `Abstract_GNU_Toolchain` and its concrete subclasses implement the `Toolchain` interface for GNU-based toolchains.

```mermaid
classDiagram
    Toolchain <|-- Abstract_GNU_Toolchain
    Abstract_GNU_Toolchain <|-- GNU_10_Toolchain
    GNU_10_Toolchain <|-- GNU_ARM_NONE_EABI_10_2_1_Toolchain
    GNU_10_Toolchain <|-- GNU_X86_64_LINUX_EABI_10_3_0_Toolchain
    
    class Abstract_GNU_Toolchain {
        +ld_generate_region(...) Tuple[str, str]
        +ld_generate_bss_region(...) Tuple[str, str]
        +ld_generate_section(...) str
        +ld_generate_bss_section(...) str
        +ld_script_create(...) str
    }
    
    class GNU_10_Toolchain {
        +segment_alignment() int
    }
    
    class GNU_ARM_NONE_EABI_10_2_1_Toolchain {
        +name() str
        +segment_alignment() int
    }
```

**GNU Toolchain Implementation Hierarchy**

Sources: [ofrak_patch_maker/ofrak_patch_maker/toolchain/gnu.py:22-368](), [ofrak_patch_maker/ofrak_patch_maker/toolchain/gnu_arm.py:9-59]()

## Patch Creation Process

The patch creation process involves several steps:

```mermaid
sequenceDiagram
    participant Resource as "Program Resource"
    participant PatchMod as "PatchFromSourceModifier"
    participant PatchMaker as "PatchMaker"
    participant Toolchain as "Toolchain"
    participant SegmentMod as "SegmentInjectorModifier"
    
    Resource->>PatchMod: run(PatchFromSourceModifier, config)
    PatchMod->>PatchMod: Create build directory
    PatchMod->>SourceBundle: dump() source code
    PatchMod->>PatchMaker: create PatchMaker with toolchain
    PatchMod->>PatchMaker: make_bom()
    PatchMaker->>Toolchain: compile/assemble sources
    Toolchain-->>PatchMaker: Return compiled objects
    PatchMaker-->>PatchMod: Return BOM
    PatchMod->>Resource: make_linkable_bom()
    Resource-->>PatchMod: Return target linkable info
    PatchMod->>PatchMaker: make_fem()
    PatchMaker->>Toolchain: generate linker script
    PatchMaker->>Toolchain: link
    Toolchain-->>PatchMaker: Return executable
    PatchMaker-->>PatchMod: Return FEM
    PatchMod->>Resource: run(SegmentInjectorModifier)
    Resource->>SegmentMod: modify()
    SegmentMod->>SegmentMod: Inject segments into memory regions
    SegmentMod-->>Resource: Return modified resource
```

**Patch Creation Process Diagram**

Sources: [ofrak_core/ofrak/core/patch_maker/modifiers.py:100-175]()

## Usage Examples

### Replacing a Function

The following example demonstrates how to replace a function in a binary:

```python
# Create the function replacement config
function_replacement_config = FunctionReplacementModifierConfig(
    SourceBundle.slurp("/path/to/source"),  # Source code directory
    {"main": "patch_basic.c"},  # Replace 'main' with code in 'patch_basic.c'
    ToolchainConfig(  # Toolchain configuration
        file_format=BinFileType.ELF,
        force_inlines=True,
        relocatable=False,
        no_std_lib=True,
        no_jump_tables=True,
        no_bss_section=True,
        compiler_optimization_level=CompilerOptimizationLevel.SPACE,
        check_overlap=False,
    ),
    GNU_X86_64_LINUX_EABI_10_3_0_Toolchain,  # Toolchain to use
)

# Run the function replacement modifier
await program_resource.run(FunctionReplacementModifier, function_replacement_config)
```

Sources: [ofrak_core/test_ofrak/components/test_patch_maker_component.py:186-254]()

### Directly Injecting Segments

For more control, you can directly inject segments into a binary:

```python
# Create a segment injection config
segment_injection_config = SegmentInjectorModifierConfig(
    (
        (
            Segment(
                ".text",                    # Segment name
                0x8068,                     # Virtual address
                0,                          # Offset
                False,                      # Is entry point?
                40,                         # Length
                MemoryPermissions.RX        # Access permissions
            ),
            b"\x00" * 40,                   # Data to inject
        ),
    )
)

# Run the segment injector modifier
await resource.run(SegmentInjectorModifier, segment_injection_config)
```

Sources: [ofrak_core/test_ofrak/components/test_patch_maker_component.py:257-311]()

## Implementation Details

### PatchMaker 

The `PatchMaker` class is the central component that orchestrates the patch creation process:

```mermaid
classDiagram
    class PatchMaker {
        -toolchain: Toolchain
        -build_dir: str
        -base_symbols: Dict[str, int]
        +make_bom(name: str, source_list: List[str], object_list: List[str], header_dirs: List[str]) BOM
        +make_fem(bom_mapping: List[Tuple[BOM, PatchRegionConfig]], output_path: str) FEM
        +create_unsafe_bss_segment(vm_address: int, length: int) Segment
    }
    
    class BOM {
        name: str
        object_map: Dict[str, AssembledObject]
        unresolved_symbols: Dict[str, LinkableSymbolType]
    }
    
    class FEM {
        executable: ExecutableDescription
    }
    
    class PatchRegionConfig {
        name: str
        object_segments: Dict[str, Tuple[Segment, ...]]
    }
    
    PatchMaker --> BOM : creates
    PatchMaker --> FEM : creates
    PatchMaker -- PatchRegionConfig : uses
```

**PatchMaker Class Diagram**

The `PatchMaker` provides two main functions:
1. `make_bom`: Create a Bill of Materials (BOM) by compiling source files
2. `make_fem`: Create a Final Executable Module (FEM) by linking BOMs according to patch region configurations

Sources: [ofrak_patch_maker/ofrak_patch_maker/patch_maker.py](), [ofrak_core/ofrak/core/patch_maker/modifiers.py:100-175]()

### Linking Process

The linking process involves:

1. Creating a linker script that maps each segment to a specific memory region
2. Ensuring symbols from the target binary are available to the patch
3. Resolving references between the patch and the target binary
4. Generating an executable that can be injected into the binary

The `Toolchain` provides methods for generating linker scripts:
- `ld_generate_region`: Generate a memory region for a segment
- `ld_generate_section`: Generate a section for a segment
- `ld_script_create`: Create the complete linker script

Sources: [ofrak_patch_maker/ofrak_patch_maker/toolchain/gnu.py:138-316](), [ofrak_patch_maker/ofrak_patch_maker/toolchain/abstract.py:368-484]()

## Supported Architecture and File Formats

The Patch Making system supports multiple architectures and file formats through different toolchain implementations:

| Architecture  | Bit Width | Toolchain Implementation |
|---------------|-----------|--------------------------|
| x86           | 32-bit    | GNU_X86_32_LINUX_EABI_10_3_0_Toolchain |
| x86           | 64-bit    | GNU_X86_64_LINUX_EABI_10_3_0_Toolchain |
| ARM           | 32-bit    | GNU_ARM_NONE_EABI_10_2_1_Toolchain |
| ARM BE8       | 32-bit    | GNU_ARM_NONE_EABI_10_2_1_Toolchain (with BE8 flag) |
| ARM           | 32-bit    | LLVM_12_0_1_Toolchain |
| AARCH64       | 64-bit    | Various implementations |
| AVR           | Various   | GNU_AVR_5_Toolchain |
| SPARC         | Various   | GNU_BCC_SPARC_Toolchain |
| M68K          | Various   | VBCC_0_9_GNU_Hybrid_Toolchain |

Currently, the Patch Making system primarily supports ELF file format, with limited support for other binary formats.

Sources: [ofrak_patch_maker/ofrak_patch_maker/toolchain/gnu_arm.py:9-59](), [ofrak_patch_maker/ofrak_patch_maker/toolchain/gnu_x64.py](), [ofrak_patch_maker/ofrak_patch_maker_test/test_x86_toolchain.py:19-44](), [ofrak_patch_maker/ofrak_patch_maker_test/test_arm_toolchain.py:36-95]()

## Conclusion

The OFRAK Patch Making system provides a powerful framework for modifying binaries through source code patches. By leveraging various toolchains and a modular architecture, it enables precise injection of compiled code into specific memory locations and replacement of functions in a binary.

The system abstracts away the complexity of the build and linking process, allowing users to focus on writing patch code rather than worrying about the details of binary manipulation.

---

# Page: Free Space Allocation

# Free Space Allocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ofrak_core/ofrak/core/free_space.py](ofrak_core/ofrak/core/free_space.py)
- [ofrak_core/test_ofrak/components/free_space_components_test/mock_tree_struct.py](ofrak_core/test_ofrak/components/free_space_components_test/mock_tree_struct.py)
- [ofrak_core/test_ofrak/components/free_space_components_test/test_allocatable_analyzer.py](ofrak_core/test_ofrak/components/free_space_components_test/test_allocatable_analyzer.py)
- [ofrak_core/test_ofrak/components/free_space_components_test/test_allocation_modifier.py](ofrak_core/test_ofrak/components/free_space_components_test/test_allocation_modifier.py)
- [ofrak_core/test_ofrak/components/test_free_space.py](ofrak_core/test_ofrak/components/test_free_space.py)

</details>



This page documents OFRAK's system for identifying, managing, and allocating free space within binary resources. Free space allocation is critical for binary modification operations such as patching, code injection, and segment addition. This system provides the underlying infrastructure needed by the Patch Making system (see [Patch Making](#4.2)).

## Overview of Free Space System

The free space allocation system in OFRAK provides mechanisms to:

1. Identify regions of binary data that can be safely reused
2. Tag these regions with appropriate memory permissions
3. Allocate space from these regions based on specific requirements
4. Manage the allocation lifecycle to prevent double-allocation

```mermaid
graph TD
    subgraph "Free Space Data Model"
        AnyFreeSpace["AnyFreeSpace (MemoryRegion)"]
        FreeSpace["FreeSpace (with data)"]
        RuntimeFreeSpace["RuntimeFreeSpace (without data)"]
        
        AnyFreeSpace --> FreeSpace
        AnyFreeSpace --> RuntimeFreeSpace
    end

    subgraph "Free Space Components"
        Analyzer["FreeSpaceAnalyzer"]
        FreeSpaceMod["FreeSpaceModifier"]
        PartialFreeSpaceMod["PartialFreeSpaceModifier"]
        RemoveFreeSpaceMod["RemoveFreeSpaceModifier"]
    end

    subgraph "Resource View"
        Allocatable["Allocatable ResourceView"]
    end

    Analyzer -->|"produces"| Allocatable
    Allocatable -->|"requests"| FreeSpaceAllocation["FreeSpaceAllocation"]
    FreeSpaceAllocation -->|"consumed by"| RemoveFreeSpaceMod
    FreeSpaceMod -->|"creates"| FreeSpace
    FreeSpaceMod -->|"creates"| RuntimeFreeSpace
    PartialFreeSpaceMod -->|"creates"| FreeSpace
```

Sources: [ofrak_core/ofrak/core/free_space.py:29-45](), [ofrak_core/ofrak/core/free_space.py:303-358](), [ofrak_core/ofrak/core/free_space.py:360-503](), [ofrak_core/ofrak/core/free_space.py:554-629](), [ofrak_core/ofrak/core/free_space.py:653-690]()

## Free Space Resources

The free space system defines three key resource types:

1. **AnyFreeSpace**: Base abstract type that extends `MemoryRegion` to additionally track memory access permissions.
2. **FreeSpace**: Represents a region with allocated data that can be repurposed.
3. **RuntimeFreeSpace**: Represents free space without backing data (e.g., for .bss-like uninitialized memory).

```mermaid
classDiagram
    class MemoryRegion {
        +int virtual_address
        +int size
        +vaddr_range()
    }
    
    class AnyFreeSpace {
        +MemoryPermissions permissions
        +Permissions()
    }
    
    class FreeSpace {
    }
    
    class RuntimeFreeSpace {
    }
    
    MemoryRegion <|-- AnyFreeSpace
    AnyFreeSpace <|-- FreeSpace
    AnyFreeSpace <|-- RuntimeFreeSpace
```

Sources: [ofrak_core/ofrak/core/free_space.py:29-50]()

The distinction between `FreeSpace` and `RuntimeFreeSpace` is important:
- `FreeSpace` has backing data and can be used for code or initialized data
- `RuntimeFreeSpace` has no backing data and is suitable for uninitialized memory (like `.bss` sections)

## The Allocatable Interface

The `Allocatable` class is a `ResourceView` that identifies resources that may contain available free space. When a resource is tagged as `Allocatable`, it can be analyzed to find free space ranges, which can then be allocated based on specific requirements.

### Free Space Tracking

`Allocatable` tracks free space using two dictionaries:

```python
free_space_ranges: Dict[MemoryPermissions, List[Range]]
dataless_free_space_ranges: Dict[MemoryPermissions, List[Range]]
```

These dictionaries map memory permissions to sorted lists of free space ranges. Ranges are stored minimally (merged when they touch or overlap) and sorted by size and virtual address.

Sources: [ofrak_core/ofrak/core/free_space.py:53-72]()

### Allocation Process

```mermaid
sequenceDiagram
    participant C as "Client Code"
    participant A as "Allocatable"
    participant FSD as "Free Space Dictionaries"
    participant RM as "RemoveFreeSpaceModifier"
    
    C->>A: allocate(permissions, size, alignment, ...)
    A->>FSD: Look for suitable ranges
    FSD-->>A: Return candidate ranges
    A->>A: Select ranges meeting requirements
    A->>RM: Remove selected ranges (prevent reallocation)
    A->>FSD: Update cached free ranges
    A-->>C: Return allocated ranges
```

The allocation process involves:

1. Requesting space via `allocate()` with specific requirements
2. Selecting suitable ranges from available free space
3. Running `RemoveFreeSpaceModifier` to mark the space as allocated
4. Updating the cached free space ranges
5. Returning the allocated ranges to the caller

Sources: [ofrak_core/ofrak/core/free_space.py:74-128](), [ofrak_core/ofrak/core/free_space.py:211-282]()

### Key Allocation Parameters

| Parameter | Description |
|-----------|-------------|
| `permissions` | Required memory permissions (RW, RX, etc.) |
| `requested_size` | Total size of space to allocate |
| `alignment` | Alignment constraint for the start address |
| `min_fragment_size` | Minimum size for each allocated range (for fragmented allocations) |
| `within_range` | Constraint to allocate within a specific virtual address range |
| `with_data` | Whether the space needs to be mapped to modifiable data |

Sources: [ofrak_core/ofrak/core/free_space.py:96-100]()

## Allocating for Binary Object Models (BOM)

The Allocatable interface provides a specialized method `allocate_bom()` to support OFRAK's patch making system. This method allocates space for each segment in a BOM (Binary Object Model) based on their requirements.

```mermaid
flowchart TD
    BOM["BOM (Bill of Materials)"] --> Objects["AssembledObjects"]
    Objects --> Segments["Segments"]
    Segments -->|"permissions\nsize\nalignment"| Allocator["allocate_bom()"]
    Allocator -->|"for each\nsegment"| Constraints["Check constraints:\n- permissions\n- size\n- alignment\n- with_data"]
    Constraints -->|"allocate()"| FreeSpace["Free Space Ranges"]
    FreeSpace --> PatchRegionConfig["PatchRegionConfig"]
```

The method:
1. Sorts segments by type and size (non-BSS and largest first)
2. Tries to allocate space for each segment with matching permissions
3. Falls back to alternative permissions if specified in the permission map
4. Creates a `PatchRegionConfig` with information about allocated segments

Sources: [ofrak_core/ofrak/core/free_space.py:130-209]()

## Free Space Analysis

The `FreeSpaceAnalyzer` component scans an `Allocatable` resource to find ranges of free space by searching for descendants tagged as `FreeSpace` or `RuntimeFreeSpace`.

```mermaid
flowchart TD
    resource["Resource"] -->|"analyze()"| FreeSpaceAnalyzer
    
    subgraph "FreeSpaceAnalyzer workflow"
        direction TB
        FreeSpaceAnalyzer -->|"1. Search for"| tagged["Resources tagged\nas AnyFreeSpace"]
        tagged -->|"2. Separate by type"| separation["FreeSpace vs\nRuntimeFreeSpace"]
        separation -->|"3. Group by\npermissions"| grouped["Ranges by\npermissions"]
        grouped -->|"4. Merge\ncontiguous ranges"| merged["Merged ranges\nby permissions"]
        merged -->|"5. Sort ranges"| sorted["Sorted ranges\nby size and vaddr"]
    end
    
    FreeSpaceAnalyzer -->|"creates"| allocatable["Allocatable view"]
    allocatable -->|"contains"| FSR["free_space_ranges"]
    allocatable -->|"contains"| DFSR["dataless_free_space_ranges"]
```

The analyzer:
1. Finds all descendants tagged as `AnyFreeSpace`
2. Separates them into those with data (`FreeSpace`) and without data (`RuntimeFreeSpace`)
3. Groups ranges by memory permissions
4. Merges contiguous ranges to minimize fragmentation
5. Sorts ranges by size and virtual address
6. Returns an `Allocatable` view with populated free space dictionaries

Sources: [ofrak_core/ofrak/core/free_space.py:305-357]()

## Creating Free Space

Two modifiers allow creating free space:

### FreeSpaceModifier

The `FreeSpaceModifier` converts an entire `MemoryRegion` resource into allocatable free space by replacing its data with fill bytes (typically zeros). It supports:

- Setting memory permissions for the free space
- Adding an optional "stub" at the beginning that isn't marked as free space
- Customizing the fill pattern

Sources: [ofrak_core/ofrak/core/free_space.py:554-629]()

### PartialFreeSpaceModifier

The `PartialFreeSpaceModifier` converts only part of a `MemoryRegion` into free space. It operates similarly to `FreeSpaceModifier` but works on a specified range within the region.

```mermaid
flowchart TD
    subgraph "Resource Before Modification"
        MemRegion["MemoryRegion\nResource"]
    end
    
    subgraph "FreeSpaceModifier"
        FSM["FreeSpaceModifier\nwith permissions,\nstub, fill"]
    end
    
    subgraph "PartialFreeSpaceModifier"
        PFSM["PartialFreeSpaceModifier\nwith permissions, range,\nstub, fill"]
    end
    
    subgraph "Resource After Modification"
        direction TB
        Parent["Parent Resource"]
        Stub["Stub\nwith original tags"]
        FS["FreeSpace\nwith permissions"]
        
        Parent --> Stub
        Parent --> FS
    end
    
    MemRegion -->|"Run modifier"| FSM
    MemRegion -->|"Run modifier"| PFSM
    FSM -->|"Creates"| Parent
    PFSM -->|"Creates"| Parent
```

Sources: [ofrak_core/ofrak/core/free_space.py:653-690]()

## Consuming Free Space

After space is allocated, `RemoveFreeSpaceModifier` updates resources to reflect that allocation. This modifier:

1. Finds free space resources that overlap with the allocation
2. Removes free space tags from resources that are fully allocated
3. For partially allocated resources, creates new child resources to represent the remaining free space
4. Updates the `Allocatable` view to reflect the reduced available space

This prevents double-allocation of the same free space.

```mermaid
flowchart TD
    subgraph "Free Space Before Allocation"
        direction TB
        FSResBeforeA["Resource tagged as FreeSpace\nRange(0x1000, 0x2000)"]
    end
    
    Allocation["FreeSpaceAllocation\nPermissions: RX\nRange(0x1200, 0x1800)"]
    
    subgraph "Free Space After Allocation"
        direction TB
        ParentAfterA["Original Resource\n(no longer tagged as FreeSpace)"]
        FreeSpace1["FreeSpace Child\nRange(0x1000, 0x1200)"]
        FreeSpace2["FreeSpace Child\nRange(0x1800, 0x2000)"]
        
        ParentAfterA --> FreeSpace1
        ParentAfterA --> FreeSpace2
    end
    
    FSResBeforeA -->|"RemoveFreeSpaceModifier"| Allocation
    Allocation -->|"Updates resources"| ParentAfterA
```

Sources: [ofrak_core/ofrak/core/free_space.py:360-503]()

## Usage Examples

Here's how to use the free space allocation system for common tasks:

### Creating Free Space

```python
# Convert an entire memory region into free space
await memory_region.run(
    FreeSpaceModifier,
    FreeSpaceModifierConfig(
        permissions=MemoryPermissions.RX,
        stub=b"\x90\x90\x90",  # Optional NOPs at beginning
        fill=b"\x00"           # Fill with zeros
    )
)

# Create free space in part of a memory region
await memory_region.run(
    PartialFreeSpaceModifier,
    PartialFreeSpaceModifierConfig(
        permissions=MemoryPermissions.RW,
        range_to_remove=Range(0x1000, 0x2000),
        stub=b"\xCC\xCC",      # Optional stub
        fill=b"\x00"           # Fill pattern
    )
)
```

### Allocating Free Space

```python
# Get the allocatable view
allocatable = await resource.view_as(Allocatable)

# Allocate space with specific requirements
free_ranges = await allocatable.allocate(
    permissions=MemoryPermissions.RX,
    requested_size=0x100,
    alignment=4,
    min_fragment_size=None,  # Allow any fragmentation
    within_range=Range(0x1000, 0x2000)
)

# Allocate for a BOM (Binary Object Model)
patch_config = await allocatable.allocate_bom(
    bom=my_bom,
    permission_map={
        MemoryPermissions.RO: [MemoryPermissions.RO, MemoryPermissions.RX]
    }
)
```

Sources: [ofrak_core/ofrak/core/free_space.py:74-128](), [ofrak_core/ofrak/core/free_space.py:130-209]()

## Special Considerations

### Alignment

The system provides a helper function `align_range_start()` to ensure allocated ranges satisfy alignment requirements:

```python
# Align a range to a specific boundary
aligned_range = align_range_start(unaligned_range, alignment=8)
```

This increases the start address to the next alignment boundary.

Sources: [ofrak_core/ofrak/core/free_space.py:693-717]()

### BSS-Like Memory

The `RuntimeFreeSpace` type supports allocating regions without backing data (like BSS sections). These are stored separately in `dataless_free_space_ranges` and allocated only when `with_data=False` is specified.

Sources: [ofrak_core/ofrak/core/free_space.py:43-50](), [ofrak_core/ofrak/core/free_space.py:221-230]()

### Fallback for Legacy BSS Allocation

When allocating for a BOM, if no suitable free space is found for a BSS segment, the system can fall back to a legacy approach using `Segment.BSS_LEGACY_VADDR`.

Sources: [ofrak_core/ofrak/core/free_space.py:180-194]()

---

# Page: Compression & Archive Formats

# Compression & Archive Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ofrak_core/ofrak/core/binwalk.py](ofrak_core/ofrak/core/binwalk.py)
- [ofrak_core/ofrak/core/cpio.py](ofrak_core/ofrak/core/cpio.py)
- [ofrak_core/ofrak/core/gzip.py](ofrak_core/ofrak/core/gzip.py)
- [ofrak_core/ofrak/core/lzo.py](ofrak_core/ofrak/core/lzo.py)
- [ofrak_core/ofrak/core/rar.py](ofrak_core/ofrak/core/rar.py)
- [ofrak_core/ofrak/core/seven_zip.py](ofrak_core/ofrak/core/seven_zip.py)
- [ofrak_core/ofrak/core/squashfs.py](ofrak_core/ofrak/core/squashfs.py)
- [ofrak_core/ofrak/core/ubi.py](ofrak_core/ofrak/core/ubi.py)
- [ofrak_core/ofrak/core/ubifs.py](ofrak_core/ofrak/core/ubifs.py)
- [ofrak_core/ofrak/core/zstd.py](ofrak_core/ofrak/core/zstd.py)

</details>



## Overview

This page documents OFRAK's support for various compression and archive formats, including how to unpack, analyze, and repack these formats in firmware analysis workflows. OFRAK provides a consistent interface for handling different types of compressed and archived data, enabling analysis and modification of embedded systems that frequently use these formats to save space or organize files.

For information about general file formats, see [File Formats](#3.3). For information about filesystem abstractions, see [Filesystem Abstractions](#3.4).

## Supported Format Types

OFRAK supports three categories of compression and archive formats:

1. **Compression Formats**: Single-file compression algorithms
   - GZip
   - LZO
   - Zstandard (zstd)

2. **Archive Formats**: Container formats that package multiple files
   - CPIO
   - 7-Zip
   - RAR (unpack only)

3. **Specialized Firmware Formats**: Formats specifically designed for embedded systems
   - SquashFS
   - UBI (Unsorted Block Images)
   - UBIFS (UBI Filesystem)

### Component Architecture

```mermaid
graph TD
    subgraph "OFRAK Component System"
        Resource["Resource"]
        GenericBinary["GenericBinary"]
        FilesystemRoot["FilesystemRoot"]
        
        Unpacker["Unpacker Component"]
        Packer["Packer Component"]
        Analyzer["Analyzer Component"]
        
        Resource -->|"is viewed as"| GenericBinary
        GenericBinary -->|"may implement"| FilesystemRoot
        
        Resource -->|"processed by"| Unpacker
        Resource -->|"processed by"| Packer
        Resource -->|"analyzed by"| Analyzer
    end
    
    subgraph "Compression Formats"
        GzipData["GzipData"]
        LzoData["LzoData"]
        ZstdData["ZstdData"]
        
        GzipUnpacker["GzipUnpacker"]
        GzipPacker["GzipPacker"]
        LzoUnpacker["LzoUnpacker"]
        LzoPacker["LzoPacker"]
        ZstdUnpacker["ZstdUnpacker"]
        ZstdPacker["ZstdPacker"]
    end
    
    subgraph "Archive Formats"
        CpioFilesystem["CpioFilesystem"]
        SevenZFilesystem["SevenZFilesystem"]
        RarArchive["RarArchive"]
        
        CpioUnpacker["CpioUnpacker"]
        CpioPacker["CpioPacker"]
        CpioAnalyzer["CpioFilesystemAnalyzer"]
        SevenZUnpacker["SevenZUnpacker"]
        SevenZPacker["SevenzPacker"]
        RarUnpacker["RarUnpacker"]
    end
    
    GenericBinary -->|"extends to"| GzipData
    GenericBinary -->|"extends to"| LzoData
    GenericBinary -->|"extends to"| ZstdData
    
    GenericBinary -->|"extends to"| CpioFilesystem
    GenericBinary -->|"extends to"| SevenZFilesystem
    GenericBinary -->|"extends to"| RarArchive
    
    FilesystemRoot -.->|"implemented by"| CpioFilesystem
    FilesystemRoot -.->|"implemented by"| SevenZFilesystem
    FilesystemRoot -.->|"implemented by"| RarArchive
    
    Unpacker -->|"implements"| GzipUnpacker
    Packer -->|"implements"| GzipPacker
    Unpacker -->|"implements"| LzoUnpacker
    Packer -->|"implements"| LzoPacker
    Unpacker -->|"implements"| ZstdUnpacker
    Packer -->|"implements"| ZstdPacker
    
    Unpacker -->|"implements"| CpioUnpacker
    Packer -->|"implements"| CpioPacker
    Analyzer -->|"implements"| CpioAnalyzer
    Unpacker -->|"implements"| SevenZUnpacker
    Packer -->|"implements"| SevenZPacker
    Unpacker -->|"implements"| RarUnpacker
```

Sources: [ofrak_core/ofrak/core/gzip.py](), [ofrak_core/ofrak/core/cpio.py](), [ofrak_core/ofrak/core/lzo.py](), [ofrak_core/ofrak/core/zstd.py](), [ofrak_core/ofrak/core/seven_zip.py](), [ofrak_core/ofrak/core/rar.py]()

## Format Processing Flow

The following diagram shows the typical flow for processing compressed or archived content in OFRAK:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Resource as "Compressed Resource"
    participant Unpacker as "Format Unpacker"
    participant Child as "Child Resource"
    participant Packer as "Format Packer"
    
    User->>Resource: identify()
    Note over Resource: Tagged with correct format
    User->>Resource: unpack()
    Resource->>Unpacker: find and run unpacker
    Unpacker->>Resource: get_data()
    Note over Unpacker: Decompress data
    Unpacker->>Child: create_child(data)
    Note over Child: Unpacked content as new resource
    User->>Child: modify content
    User->>Resource: pack()
    Resource->>Packer: find and run packer
    Packer->>Child: get_data()
    Note over Packer: Compress modified data
    Packer->>Resource: queue_patch(compressed_data)
```

Sources: [ofrak_core/ofrak/core/gzip.py:44-57](), [ofrak_core/ofrak/core/gzip.py:84-102]()

## Compression Formats

### GZip

OFRAK provides support for the GZip compression format through the following components:

- `GzipData`: Resource view representing GZip-compressed data
- `GzipUnpacker`: Unpacks GZip data using Python's zlib module
- `GzipPacker`: Compresses data into GZip format (using either zlib or optionally PIGZ)

**Features:**
- Handles multiple GZip members in a single file
- Uses PIGZ for parallel compression on large files when available (> 1MB)
- Correctly handles trailing garbage after a compressed file

**Implementation Notes:**
- The `GzipUnpacker` uses zlib's `decompressobj` instead of the gzip module to avoid issues with trailing garbage ([ofrak_core/ofrak/core/gzip.py:60-76]())
- For large files, the packer checks for PIGZ availability and uses it if possible ([ofrak_core/ofrak/core/gzip.py:96-99]())

Sources: [ofrak_core/ofrak/core/gzip.py]()

### LZO

LZO (Lempel-Ziv-Oberhumer) is a compression algorithm focused on decompression speed, commonly used in embedded systems. OFRAK supports it via:

- `LzoData`: Resource view representing LZO-compressed data
- `LzoUnpacker`: Unpacks LZO data using the `lzop` command-line tool
- `LzoPacker`: Compresses data using the `lzop` command-line tool

**Implementation Notes:**
- Both unpacking and packing rely on subprocess calls to the external `lzop` tool

Sources: [ofrak_core/ofrak/core/lzo.py]()

### Zstandard

Zstandard (zstd) is a modern compression algorithm with high compression ratios and fast speeds. OFRAK supports it via:

- `ZstdData`: Resource view representing zstd-compressed data
- `ZstdUnpacker`: Unpacks zstd data using the `zstd` command-line tool
- `ZstdPacker`: Compresses data using the `zstd` command-line tool

**Features:**
- Configurable compression levels through `ZstdPackerConfig`
- Multi-threaded compression with `-T0` option
- Ultra compression mode for levels above 19

Sources: [ofrak_core/ofrak/core/zstd.py]()

## Archive Formats

### CPIO

CPIO (Copy In, Copy Out) is an archive format used in Linux systems, particularly in initramfs images. OFRAK supports it through:

- `CpioFilesystem`: Resource view that combines `GenericBinary` and `FilesystemRoot`
- `CpioFilesystemAnalyzer`: Determines the specific CPIO archive variant
- `CpioUnpacker`: Extracts files from CPIO archives using the `cpio` tool
- `CpioPacker`: Creates CPIO archives from files using the `cpio` tool

**Features:**
- Supports multiple CPIO format variants through the `CpioArchiveType` enum:
  - BINARY
  - OLD_ASCII
  - NEW_ASCII
  - CRC_ASCII
  - TAR
  - USTAR
  - HPBIN
  - HPODC

**Implementation Notes:**
- The `CpioFilesystemAnalyzer` determines archive type by parsing the magic description ([ofrak_core/ofrak/core/cpio.py:60-75]())
- CPIO unpacking and packing uses temporary directories to work with the filesystem

Sources: [ofrak_core/ofrak/core/cpio.py]()

### 7-Zip

7-Zip is a high-compression archive format. OFRAK provides support through:

- `SevenZFilesystem`: Resource view that combines `GenericBinary` and `FilesystemRoot`
- `SevenZUnpacker`: Extracts files from 7-Zip archives using the `7zz` command-line tool
- `SevenzPacker`: Creates 7-Zip archives using the `7zz` command-line tool

**Implementation Notes:**
- Uses the `7zz` command from the `sevenzip` package
- For unpacking, uses the `x` command to extract all files
- For packing, uses the `a` command to create an archive

Sources: [ofrak_core/ofrak/core/seven_zip.py]()

### RAR

RAR is a proprietary archive format. OFRAK provides support through:

- `RarArchive`: Resource view that combines `GenericBinary` and `FilesystemRoot`
- `RarUnpacker`: Extracts files from RAR archives using the free `unar` tool

**Limitations:**
- Only supports unpacking, not packing (there's no `RarPacker` component)
- Uses the free `unar` tool rather than the proprietary RAR tools

Sources: [ofrak_core/ofrak/core/rar.py]()

## Specialized Firmware Formats

### SquashFS

SquashFS is a compressed read-only filesystem commonly used in embedded devices and Linux systems.

- `SquashfsFilesystem`: Resource view that combines `GenericBinary` and `FilesystemRoot`
- `SquashfsUnpacker`: Extracts files from SquashFS filesystems using `unsquashfs`
- `SquashfsPacker`: Creates SquashFS filesystems using `mksquashfs`

**Implementation Notes:**
- Requires unsquashfs version 4.5+ for the `-no-exit` option
- Uses the `-noappend` option when creating filesystems to ensure the output is consistent

Sources: [ofrak_core/ofrak/core/squashfs.py]()

### UBI/UBIFS

UBI (Unsorted Block Images) is a volume management system for flash devices, and UBIFS is a filesystem designed to work with UBI volumes.

#### UBI Components:

- `Ubi`: Resource view representing a UBI image
- `UbiVolume`: Resource view representing a volume within a UBI image
- `UbiAnalyzer`: Analyzes UBI images to extract metadata
- `UbiUnpacker`: Extracts volumes from UBI images
- `UbiPacker`: Creates UBI images from volumes

**Key UBI properties:**
- `min_io_size`: Minimum I/O transaction size
- `leb_size`: Logical Erase Block size
- `peb_size`: Physical Erase Block size
- `total_peb_count`: Total number of PEBs

Sources: [ofrak_core/ofrak/core/ubi.py]()

#### UBIFS Components:

- `Ubifs`: Resource view that combines `GenericBinary` and `FilesystemRoot`
- `SuperblockNode`: Dataclass storing UBIFS superblock parameters
- `UbifsAnalyzer`: Analyzes UBIFS filesystems to extract metadata
- `UbifsUnpacker`: Extracts files from UBIFS filesystems
- `UbifsPacker`: Creates UBIFS filesystems from files

**Key UBIFS properties:**
- `min_io_size`: Minimum I/O transaction size
- `leb_size`: Logical Erase Block size
- `superblock`: Contains parameters like max LEB count, compression type, etc.

Sources: [ofrak_core/ofrak/core/ubifs.py]()

## External Dependencies

OFRAK uses external tools for many compression and archive operations. These dependencies are managed through the `ComponentExternalTool` class, which handles checking for tool availability and installation.

| Format | External Tool | Class Reference | Installation (apt) | Installation (brew) |
|--------|---------------|-----------------|-------------------|-------------------|
| GZip | `pigz` | `PIGZ` | `apt install pigz` | `brew install pigz` |
| LZO | `lzop` | `LZOP` | `apt install lzop` | `brew install lzop` |
| ZStandard | `zstd` | `ZSTD` | `apt install zstd` | `brew install zstd` |
| CPIO | `cpio` | `CPIO_TOOL` | `apt install cpio` | `brew install cpio` |
| 7-Zip | `7zz` | `SEVEN_ZIP` | `apt install p7zip-full` | `brew install sevenzip` |
| RAR | `unar` | `UNAR` | `apt install unar` | `brew install unar` |
| SquashFS | `unsquashfs`/`mksquashfs` | `UNSQUASHFS`/`MKSQUASHFS` | `apt install squashfs-tools` | `brew install squashfs` |
| UBI/UBIFS | `mtd-utils`, `python-lzo` | `UBINIZE_TOOL`/`PY_LZO_TOOL` | `apt install mtd-utils` | Not Mac compatible |

**Implementation Notes:**
- Most tools are checked for with the `--help` option ([ofrak_core/ofrak/core/gzip.py:19-22]())
- Some tools require special checks, like version-specific features ([ofrak_core/ofrak/core/squashfs.py:25-51]())
- OFRAK requires specific tool versions in some cases (like `unsquashfs` 4.5+ for the `-no-exit` option)

Sources: [ofrak_core/ofrak/core/gzip.py](), [ofrak_core/ofrak/core/lzo.py](), [ofrak_core/ofrak/core/zstd.py](), [ofrak_core/ofrak/core/cpio.py](), [ofrak_core/ofrak/core/seven_zip.py](), [ofrak_core/ofrak/core/rar.py](), [ofrak_core/ofrak/core/squashfs.py](), [ofrak_core/ofrak/core/ubi.py](), [ofrak_core/ofrak/core/ubifs.py]()

## Format Identification

OFRAK automatically identifies compression and archive formats using magic bytes and MIME types:

```mermaid
flowchart TD
    Resource["Binary Resource"] --> MagicAnalyzer["Magic Analyzer"]
    MagicAnalyzer --> MagicMimePattern["MagicMimePattern"]
    MagicAnalyzer --> MagicDescPattern["MagicDescriptionPattern"]
    MagicAnalyzer --> RawMagicPattern["RawMagicPattern"]
    
    MagicMimePattern -->|"application/gzip"| GzipData["GzipData"]
    MagicMimePattern -->|"application/x-lzop"| LzoData["LzoData"]
    MagicMimePattern -->|"application/x-zstd"| ZstdData["ZstdData"]
    MagicMimePattern -->|"application/x-cpio"| CpioFilesystem["CpioFilesystem"]
    MagicMimePattern -->|"application/x-7z-compressed"| SevenZFilesystem["SevenZFilesystem"]
    MagicMimePattern -->|"application/x-rar-compressed"| RarArchive["RarArchive"]
    MagicMimePattern -->|"application/filesystem+sqsh"| SquashfsFilesystem["SquashfsFilesystem"]
    
    MagicDescPattern -->|"gzip compressed data"| GzipData
    MagicDescPattern -->|"lzop compressed data"| LzoData
    MagicDescPattern -->|"zstandard compressed data"| ZstdData
    MagicDescPattern -->|"cpio archive"| CpioFilesystem
    MagicDescPattern -->|"7-zip archive"| SevenZFilesystem
    MagicDescPattern -->|"rar archive"| RarArchive
    MagicDescPattern -->|"Squashfs filesystem"| SquashfsFilesystem
    
    RawMagicPattern -->|"UBI_EC_HDR_MAGIC"| Ubi["Ubi"]
    RawMagicPattern -->|"UBIFS_NODE_MAGIC"| Ubifs["Ubifs"]
```

**Implementation Notes:**
- Most formats use `MagicMimePattern` and `MagicDescriptionPattern` for identification
- UBI and UBIFS use `RawMagicPattern` with direct magic byte checking
- Pattern registration is typically done at the end of each module file

Sources: [ofrak_core/ofrak/core/gzip.py:134-135](), [ofrak_core/ofrak/core/cpio.py:153-154](), [ofrak_core/ofrak/core/lzo.py:82-83](), [ofrak_core/ofrak/core/zstd.py:85-88](), [ofrak_core/ofrak/core/seven_zip.py:91-92](), [ofrak_core/ofrak/core/rar.py:61-63](), [ofrak_core/ofrak/core/squashfs.py:121-122](), [ofrak_core/ofrak/core/ubi.py:299-305](), [ofrak_core/ofrak/core/ubifs.py:209-215]()

## Usage Example

When working with compressed or archived files in OFRAK, the typical workflow follows these steps:

1. Create a resource from the compressed/archived file
2. Identify the resource (automatically detects the format)
3. Unpack the resource to extract its contents
4. Analyze and modify the extracted contents
5. Pack the resource to recompress/rearchive the modified contents

For filesystem archives (like CPIO, 7-Zip, SquashFS), the workflow uses the `FilesystemRoot` interface to work with files and directories. For simple compression formats (like GZip, LZO, ZStandard), the workflow typically involves modifying the single decompressed file.

The consistency of this approach across different formats makes it simple to build tools that can handle a variety of compression and archive types typically found in firmware images.

Sources: All format implementation files

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_image.py](build_image.py)
- [disassemblers/ofrak_angr/Makefile](disassemblers/ofrak_angr/Makefile)
- [disassemblers/ofrak_binary_ninja/Makefile](disassemblers/ofrak_binary_ninja/Makefile)
- [disassemblers/ofrak_binary_ninja/ofrak_binary_ninja/components/blocks/unpackers.py](disassemblers/ofrak_binary_ninja/ofrak_binary_ninja/components/blocks/unpackers.py)
- [disassemblers/ofrak_capstone/Makefile](disassemblers/ofrak_capstone/Makefile)
- [disassemblers/ofrak_ghidra/Dockerstub](disassemblers/ofrak_ghidra/Dockerstub)
- [disassemblers/ofrak_ghidra/Makefile](disassemblers/ofrak_ghidra/Makefile)
- [docs/contributor-guide/getting-started.md](docs/contributor-guide/getting-started.md)
- [ofrak-core-dev.yml](ofrak-core-dev.yml)
- [ofrak_core/Dockerstub](ofrak_core/Dockerstub)
- [ofrak_core/Makefile](ofrak_core/Makefile)
- [ofrak_core/test_ofrak/components/test_uefi_component.py](ofrak_core/test_ofrak/components/test_uefi_component.py)
- [ofrak_io/Makefile](ofrak_io/Makefile)
- [ofrak_patch_maker/Dockerstub](ofrak_patch_maker/Dockerstub)
- [ofrak_patch_maker/Makefile](ofrak_patch_maker/Makefile)
- [ofrak_patch_maker/ofrak_patch_maker/toolchain.conf](ofrak_patch_maker/ofrak_patch_maker/toolchain.conf)
- [ofrak_tutorial/Makefile](ofrak_tutorial/Makefile)
- [ofrak_type/Makefile](ofrak_type/Makefile)

</details>



This guide provides detailed information for developers who want to contribute to or extend OFRAK. It covers building from source, Docker integration, CI/CD processes, and how to create new components for the framework.

For information about using OFRAK as an end-user, see the [User Guide](#2). For details about the core architecture, see [Architecture](#1.1).

## Building from Source

OFRAK uses a Makefile-based build system with standard targets across all packages. Each package in the OFRAK ecosystem follows the same build pattern, making development consistent.

### Package Structure and Dependencies

```mermaid
graph TD
    ofrak_type["ofrak_type"] --> ofrak_io["ofrak_io"]
    ofrak_type --> ofrak_patch_maker["ofrak_patch_maker"]
    ofrak_io --> ofrak_core["ofrak_core"]
    ofrak_patch_maker --> ofrak_core
    ofrak_core --> ofrak_ghidra["ofrak_ghidra"]
    ofrak_core --> ofrak_angr["ofrak_angr"]
    ofrak_core --> ofrak_capstone["ofrak_capstone"]
    ofrak_core --> ofrak_binary_ninja["ofrak_binary_ninja"]
    ofrak_core --> frontend["frontend/GUI"]
```

When building from source, it's important to respect these dependencies and build packages in the correct order.

Sources: [ofrak-core-dev.yml:4-12]()

### Standard Makefile Targets

Each package's Makefile includes the following targets:

| Target | Description |
|--------|-------------|
| `install` | Installs the package |
| `develop` | Installs the package in development mode (editable) |
| `inspect` | Runs static code analysis (mypy) |
| `test` | Runs tests with coverage reporting |

Example from `ofrak_core`:

```bash
# Clone the repository
git clone https://github.com/redballoonsecurity/ofrak.git
cd ofrak

# Build and install in development mode
cd ofrak_type
make develop
cd ../ofrak_io
make develop
cd ../ofrak_patch_maker
make develop
cd ../ofrak_core
make develop
```

Sources: [ofrak_core/Makefile:4-22](), [ofrak_type/Makefile:4-20](), [ofrak_io/Makefile:4-20](), [ofrak_patch_maker/Makefile:4-21]()

## Docker Integration

OFRAK provides a comprehensive Docker-based development environment to simplify setup and ensure consistent behavior.

### Docker Build System

```mermaid
flowchart TD
    config["YAML Config File"] --> build_image["build_image.py"]
    dockerstubs["Package Dockerstubs"] --> build_image
    makefiles["Package Makefiles"] --> build_image
    
    build_image --> base_dockerfile["Create base.Dockerfile"]
    build_image --> finish_dockerfile["Create finish.Dockerfile"]
    
    base_dockerfile --> base_image["Build Base Image"]
    finish_dockerfile --> finish_image["Build Final Image"]
    base_image --> finish_image
    
    subgraph "Base Image Steps"
        direction TB
        install_deps["Install Dependencies"]
        install_toolchains["Install Toolchains"]
        setup_env["Setup Environment"]
    end
    
    subgraph "Final Image Steps"
        direction TB
        add_packages["Add Package Source Code"]
        run_make["Run make install/develop"]
        setup_tests["Setup Test Environment"]
    end
```

The Docker build system uses a Python script (`build_image.py`) to create Docker images from configuration files.

Sources: [build_image.py:1-298]()

### Configuration Files

Docker build configuration is specified in YAML files like `ofrak-core-dev.yml`:

```yaml
registry: "redballoonsecurity/ofrak"
base_image_name: "core-dev-base"
image_name: "core-dev"
packages_paths:
  [
    "ofrak_type",
    "ofrak_io",
    "ofrak_patch_maker",
    "ofrak_core",
    "frontend",
  ]
python_image: "python:3.11.11-bookworm@sha256:b337e1fd27dbacda505219f713789bf82766694095876769ea10c2d34b4f470b"
```

Sources: [ofrak-core-dev.yml:1-13]()

### Building Docker Images

To build a Docker image for development:

```bash
python3 build_image.py --config ofrak-core-dev.yml --base --finish
```

The build process will:
1. Read the configuration file
2. Create base and finish Dockerfiles
3. Build the base image with system dependencies
4. Build the final image with OFRAK packages installed

Sources: [build_image.py:60-139]()

## CI/CD Integration

OFRAK uses several tools to ensure code quality and consistency.

### Pre-commit Hooks

OFRAK uses pre-commit for code quality checks:

```bash
pip3 install --user pre-commit
pre-commit install
```

Pre-commit enforces:
- Code formatting with `black`
- PEP 8 compliance
- Import sorting
- Various other code quality checks

Sources: [docs/contributor-guide/getting-started.md:8-27]()

### Testing

Each package includes a `test` Makefile target that runs tests with coverage reporting:

```mermaid
flowchart LR
    code_change["Code Change"] --> pre_commit["Pre-commit Hooks"]
    pre_commit --> static_analysis["Static Analysis"]
    static_analysis --> unit_tests["Unit Tests"]
    unit_tests --> coverage["Coverage Check"]
    coverage --> pr_merge["PR Merged"]
    
    subgraph "Test Process"
        direction TB
        mypy["Run mypy"]
        pytest["Run pytest"]
        fun_coverage["Check 100% coverage"]
    end
```

OFRAK enforces 100% function coverage for all packages.

Sources: [ofrak_core/Makefile:16-22](), [ofrak_type/Makefile:16-20](), [ofrak_patch_maker/Makefile:17-21]()

## Creating Components

### Component Development Workflow

```mermaid
flowchart TD
    resource["OFRAK Resource"] --> identify["Identify"]
    identify --> unpack["Unpack"]
    unpack --> analyze["Analyze"]
    analyze --> modify["Modify"]
    modify --> pack["Pack"]
    
    subgraph "Component Classes"
        direction LR
        Identifier["Identifier Component"]
        Unpacker["Unpacker Component"]
        Analyzer["Analyzer Component"]
        Modifier["Modifier Component"]
        Packer["Packer Component"]
    end
    
    identify -.-> Identifier
    unpack -.-> Unpacker
    analyze -.-> Analyzer
    modify -.-> Modifier
    pack -.-> Packer
```

OFRAK is built around a component system with five core component types. Developers can create new components to extend OFRAK's capabilities.

Sources: [disassemblers/ofrak_binary_ninja/ofrak_binary_ninja/components/blocks/unpackers.py:29-273]()

### Component Types

| Component Type | Purpose | Base Class |
|----------------|---------|------------|
| **Identifier** | Identifies resource types | `Identifier` |
| **Unpacker** | Extracts child resources from a parent | `Unpacker` |
| **Analyzer** | Adds attributes to resources | `Analyzer` |
| **Modifier** | Modifies resources | `Modifier` |
| **Packer** | Packs child resources back into a parent | `Packer` |

### Example Component Implementation

Each component must:
1. Inherit from the appropriate base class
2. Define its target resource types
3. Implement the required method(s)

For example, a Binary Ninja-based unpacker might look like:

```python
class BinaryNinjaCodeRegionUnpacker(CodeRegionUnpacker):
    async def unpack(self, resource: Resource, config=None):
        # Implementation details
        # Extract child resources from the parent resource
        pass
```

Sources: [disassemblers/ofrak_binary_ninja/ofrak_binary_ninja/components/blocks/unpackers.py:29-147]()

## Adding New Packages

To add a new package to OFRAK:

1. Create a directory structure for your package:
   ```
   ofrak_my_package/
   ├── Dockerstub
   ├── Makefile
   ├── setup.py
   ├── requirements.txt
   ├── ofrak_my_package/
   │   └── ... (source code)
   └── ofrak_my_package_test/
       └── ... (test code)
   ```

2. Create a `Makefile` with standard targets (install, develop, inspect, test)

3. Create a `Dockerstub` file containing any system dependencies needed

4. Update a configuration YAML file to include your package

Sources: [docs/contributor-guide/getting-started.md:128-142]()

## Toolchain Configuration

OFRAK's patch making capabilities rely on various compiler toolchains. These are configured in `ofrak_patch_maker/ofrak_patch_maker/toolchain.conf`.

```mermaid
flowchart LR
    subgraph "Toolchain Configuration"
        direction TB
        toolchain_conf["toolchain.conf"]
        toolchain_conf --> llvm["LLVM_12_0_1"]
        toolchain_conf --> arm["GNU_ARM_NONE_EABI_10_2_1"]
        toolchain_conf --> m68k["GNU_M68K_LINUX_10"]
        toolchain_conf --> x86_64["GNU_X86_64_LINUX_EABI_10_3_0"]
        toolchain_conf --> other_toolchains["...Other Toolchains"]
    end
    
    subgraph "Docker Integration"
        direction TB
        dockerstub["ofrak_patch_maker/Dockerstub"]
        dockerstub --> install_llvm["Install LLVM"]
        dockerstub --> install_arm["Install ARM Toolchain"]
        dockerstub --> install_m68k["Install M68K Toolchain"]
        dockerstub --> install_other["Install Other Toolchains"]
    end
    
    Docker["Docker Build Process"] --> dockerstub
    PatchMaker["OFRAK Patch Maker"] --> toolchain_conf
```

When adding support for a new architecture, you'll need to:
1. Install the appropriate toolchain in the Docker image
2. Add the toolchain configuration to `toolchain.conf`

Sources: [ofrak_patch_maker/ofrak_patch_maker/toolchain.conf:1-80](), [ofrak_patch_maker/Dockerstub:1-138]()

## Python Coding Standards

OFRAK follows specific coding standards:

1. **PEP 8** compliance with:
   - 100 character line limit
   - Enforced by `black`

2. **Type Annotations** and static analysis with `mypy`

3. **Docstrings** for all public-facing classes, methods, and functions:
   - Use Sphinx syntax for annotations
   - Follow specific formatting conventions

4. **Exception handling** standards:
   - Always instantiate exceptions when raising
   - Document all errors that can be raised

Sources: [docs/contributor-guide/getting-started.md:28-127]()

---

This guide covers the main aspects of developing for and contributing to OFRAK. For more specific information about individual components or subsystems, refer to the other wiki pages or the source code.

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disassemblers/ofrak_angr/Makefile](disassemblers/ofrak_angr/Makefile)
- [disassemblers/ofrak_binary_ninja/Makefile](disassemblers/ofrak_binary_ninja/Makefile)
- [disassemblers/ofrak_capstone/Makefile](disassemblers/ofrak_capstone/Makefile)
- [disassemblers/ofrak_ghidra/Makefile](disassemblers/ofrak_ghidra/Makefile)
- [docs/contributor-guide/getting-started.md](docs/contributor-guide/getting-started.md)
- [ofrak-core-dev.yml](ofrak-core-dev.yml)
- [ofrak-ghidra.yml](ofrak-ghidra.yml)
- [ofrak_core/Makefile](ofrak_core/Makefile)
- [ofrak_core/requirements-test.txt](ofrak_core/requirements-test.txt)
- [ofrak_core/setup.py](ofrak_core/setup.py)
- [ofrak_core/test_ofrak/components/test_patch_from_source.py](ofrak_core/test_ofrak/components/test_patch_from_source.py)
- [ofrak_core/test_ofrak/components/test_symbolic_analysis.py](ofrak_core/test_ofrak/components/test_symbolic_analysis.py)
- [ofrak_io/Makefile](ofrak_io/Makefile)
- [ofrak_patch_maker/Makefile](ofrak_patch_maker/Makefile)
- [ofrak_tutorial/Makefile](ofrak_tutorial/Makefile)
- [ofrak_type/Makefile](ofrak_type/Makefile)

</details>



This guide provides detailed instructions for building OFRAK from source code. It covers the structure of the codebase, package dependencies, build process for core packages and optional components, and Docker-based build systems. For information about installing OFRAK via PyPI or using pre-built Docker images instead, see [Installation](#2.1).

## Repository Structure

The OFRAK codebase is organized into several interconnected packages with specific dependencies between them:

```mermaid
graph TD
    subgraph "Package Hierarchy"
        direction TB
        ofrak_type["ofrak_type"]
        ofrak_io["ofrak_io"]
        ofrak_patch_maker["ofrak_patch_maker"]
        ofrak_core["ofrak_core (ofrak)"]
        
        frontend["frontend (GUI)"]
        
        subgraph "Disassembler Backends"
            ofrak_capstone["ofrak_capstone"]
            ofrak_angr["ofrak_angr"]
            ofrak_ghidra["ofrak_ghidra"]
            ofrak_binary_ninja["ofrak_binary_ninja"]
        end
        
        ofrak_type --> ofrak_io
        ofrak_type --> ofrak_patch_maker
        ofrak_io --> ofrak_core
        ofrak_patch_maker --> ofrak_core
        
        ofrak_core --> frontend
        ofrak_core --> ofrak_capstone
        ofrak_core --> ofrak_angr
        ofrak_core --> ofrak_ghidra
        ofrak_core --> ofrak_binary_ninja
    end
```

Sources: [ofrak_core/setup.py:77-82](), [ofrak-core-dev.yml:4-11](), [ofrak-ghidra.yml:4-14]()

## Prerequisites

To build OFRAK from source, you need:

- Python 3.7 or higher (Python 3.11.11 recommended)
- pip for Python package installation
- Make for running the Makefiles
- C compiler (for certain components)
- Git for cloning the repository
- Node.js and npm (for building the frontend)
- Docker (optional, for containerized builds)

## Build Process Overview

OFRAK uses a consistent build system across all packages with standardized Makefile targets:

```mermaid
flowchart LR
    subgraph "Standard Package Build Process"
        direction TB
        clone["Clone Repository"] --> deps["Install Dependencies"]
        deps --> build["Build Package"]
        build --> test["Run Tests"]
        
        build --> |"make install"| standard["Standard Installation"]
        build --> |"make develop"| dev["Development Installation"]
        
        test --> |"make test"| coverage["Verify 100% Test Coverage"]
        test --> |"make inspect"| typecheck["Static Type Checking"]
    end
```

Sources: [ofrak_core/Makefile:1-22](), [ofrak_type/Makefile:1-20](), [ofrak_io/Makefile:1-20](), [ofrak_patch_maker/Makefile:1-21](), [disassemblers/ofrak_capstone/Makefile:1-20](), [disassemblers/ofrak_angr/Makefile:1-20](), [disassemblers/ofrak_ghidra/Makefile:1-12](), [disassemblers/ofrak_binary_ninja/Makefile:1-20]()

## Building Core Packages

Due to dependencies between packages, you should build them in the following order:

1. `ofrak_type`
2. `ofrak_io` and `ofrak_patch_maker` (can be built in parallel)
3. `ofrak_core` (the main OFRAK package)

### Step-by-Step Instructions

For each package, navigate to its directory and run the appropriate make target:

```bash
# Clone the repository
git clone https://github.com/redballoonsecurity/ofrak.git
cd ofrak

# Build ofrak_type
cd ofrak_type
make develop  # For development installation
# OR
make install  # For standard installation
cd ..

# Build ofrak_io
cd ofrak_io
make develop  # or make install
cd ..

# Build ofrak_patch_maker
cd ofrak_patch_maker
make develop  # or make install
cd ..

# Build ofrak_core (main package)
cd ofrak_core
make develop  # or make install
cd ..
```

Sources: [ofrak_core/Makefile:4-10](), [ofrak_type/Makefile:4-10](), [ofrak_io/Makefile:4-10](), [ofrak_patch_maker/Makefile:4-10]()

## Building Disassembler Backends

OFRAK supports multiple disassembler backends, which are optional but provide important analysis capabilities:

### Capstone Disassembler

```bash
cd disassemblers/ofrak_capstone
make develop  # or make install
```

Sources: [disassemblers/ofrak_capstone/Makefile:4-10]()

### Angr Symbolic Execution Engine

```bash
cd disassemblers/ofrak_angr
make develop  # or make install
```

Sources: [disassemblers/ofrak_angr/Makefile:4-10]()

### Ghidra Integration

```bash
cd disassemblers/ofrak_ghidra
make develop  # or make install
```

Sources: [disassemblers/ofrak_ghidra/Makefile:4-8]()

### Binary Ninja Integration

```bash
cd disassemblers/ofrak_binary_ninja
make develop  # or make install
```

Sources: [disassemblers/ofrak_binary_ninja/Makefile:4-10]()

## Building the Frontend GUI

The OFRAK GUI is built using Node.js. The `ofrak_core` package depends on a built version of the frontend to serve the web interface:

```bash
cd frontend
npm install
npm run build
```

The built files should be placed in `ofrak_core/ofrak/gui/public`. The `ofrak_core` Makefile attempts to automatically handle this:

```bash
cd ofrak_core
make ofrak/gui/public
```

Sources: [ofrak_core/Makefile:23-32]()

## Testing the Installation

Each package includes comprehensive tests to verify functionality:

```bash
cd package_directory
make test
```

The test command performs:
1. Static type checking with mypy
2. Unit tests with pytest
3. Coverage verification (ensuring 100% function coverage)

Sources: [ofrak_core/Makefile:12-22](), [ofrak_type/Makefile:12-20](), [ofrak_core/requirements-test.txt:1-18]()

## Docker-Based Build System

OFRAK provides a Docker-based build system for creating containerized environments with all dependencies pre-installed:

```mermaid
flowchart TD
    subgraph "Docker Build System"
        build_image["build_image.py"] --> |"Reads"| yml_config["YAML Configuration<br>(ofrak-*.yml)"]
        yml_config --> |"Defines"| packages["Package Paths"]
        yml_config --> |"Defines"| base_image["Base Image"]
        
        packages --> |"For each package"| dockerstub["Dockerstub Files"]
        dockerstub --> |"Combined into"| dockerfile["Generated Dockerfile"]
        
        dockerfile --> |"Builds"| docker_image["Docker Image"]
        
        subgraph "Package Build Process"
            direction LR
            makefile["Makefile"] -->|"install/develop"| setup_py["setup.py"]
            setup_py -->|"Reads"| requirements["requirements.txt"]
        end
    end
```

The Docker build system uses:
- YAML configuration files (e.g., `ofrak-core-dev.yml`, `ofrak-ghidra.yml`)
- Each package's `Dockerstub` file for package-specific Docker instructions
- Makefiles for the build process

Sources: [ofrak-core-dev.yml:1-13](), [ofrak-ghidra.yml:1-19](), [docs/contributor-guide/getting-started.md:127-186]()

### Building with Docker

To build OFRAK using Docker:

```bash
python3 build_image.py ofrak-core-dev.yml
# OR for a full build with Ghidra
python3 build_image.py ofrak-ghidra.yml
```

This creates a Docker image with all OFRAK components installed and ready to use.

Sources: [docs/contributor-guide/getting-started.md:127-186]()

## Package Dependencies

The following table shows the dependency relationships between OFRAK packages:

| Package | Depends On | Required For |
|---------|------------|--------------|
| `ofrak_type` | None | `ofrak_io`, `ofrak_patch_maker` |
| `ofrak_io` | `ofrak_type` | `ofrak_core` |
| `ofrak_patch_maker` | `ofrak_type` | `ofrak_core` |
| `ofrak_core` | `ofrak_io`, `ofrak_patch_maker`, `ofrak_type` | Disassembler backends, GUI |
| Disassembler backends | `ofrak_core` | Advanced binary analysis |
| Frontend (GUI) | `ofrak_core` | Web interface |

Sources: [ofrak_core/setup.py:70-130]()

## Development Environment Setup

For developers contributing to OFRAK, use the development installation mode:

```bash
# For each package
cd package_directory
make develop
```

This installs the package in "editable" mode with additional development and testing dependencies.

You may also want to set up pre-commit hooks to ensure code quality:

```bash
pip install pre-commit
pre-commit install
```

Sources: [docs/contributor-guide/getting-started.md:7-26]()

---

# Page: Docker Integration

# Docker Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_image.py](build_image.py)
- [disassemblers/ofrak_binary_ninja/ofrak_binary_ninja/components/blocks/unpackers.py](disassemblers/ofrak_binary_ninja/ofrak_binary_ninja/components/blocks/unpackers.py)
- [disassemblers/ofrak_ghidra/Dockerstub](disassemblers/ofrak_ghidra/Dockerstub)
- [docs/README.md](docs/README.md)
- [docs/environment-setup.md](docs/environment-setup.md)
- [docs/getting-started.md](docs/getting-started.md)
- [ofrak_core/Dockerstub](ofrak_core/Dockerstub)
- [ofrak_core/test_ofrak/components/test_uefi_component.py](ofrak_core/test_ofrak/components/test_uefi_component.py)
- [ofrak_patch_maker/Dockerstub](ofrak_patch_maker/Dockerstub)
- [ofrak_patch_maker/ofrak_patch_maker/toolchain.conf](ofrak_patch_maker/ofrak_patch_maker/toolchain.conf)

</details>



## Purpose and Scope

This document details OFRAK's Docker integration system, which provides a standardized and reproducible environment for developing, extending, and using OFRAK. Docker allows users to bypass complex dependency management by providing pre-configured environments with all required tools and libraries already installed. For information about building OFRAK from source without Docker, see [Building from Source](#5.1).

## Docker Build System Architecture

OFRAK uses a custom build system for creating Docker images, centered around the `build_image.py` script. This system assembles images from multiple package-specific Dockerstub files, creating a modular approach to building Docker images with different capabilities.

```mermaid
flowchart TD
    subgraph "Docker Build System"
        BuildImageScript["build_image.py"]
        ConfigYAML["Configuration YAMLs\n(ofrak-ghidra.yml, etc.)"]
        Dockerstub["Package Dockerstubs"]
        BaseDockerfile["base.Dockerfile"]
        FinishDockerfile["finish.Dockerfile"]
        
        BuildImageScript -->|reads| ConfigYAML
        BuildImageScript -->|collects| Dockerstub
        BuildImageScript -->|generates| BaseDockerfile
        BuildImageScript -->|generates| FinishDockerfile
        BaseDockerfile -->|builds| BaseImage["Base Image\n(dependencies only)"]
        FinishDockerfile -->|builds| FinishImage["Finish Image\n(with OFRAK installed)"]
    end
    
    subgraph "Package Dockerstub Files"
        CoreStub["ofrak_core/Dockerstub"]
        PatchMakerStub["ofrak_patch_maker/Dockerstub"]
        GhidraStub["ofrak_ghidra/Dockerstub"]
        OtherStubs["Other Dockerstubs"]
        
        Dockerstub --> CoreStub
        Dockerstub --> PatchMakerStub
        Dockerstub --> GhidraStub
        Dockerstub --> OtherStubs
    end
```

Sources: [build_image.py](), [ofrak_core/Dockerstub](), [ofrak_patch_maker/Dockerstub](), [disassemblers/ofrak_ghidra/Dockerstub]()

### The Build Image Script

The central component in OFRAK's Docker integration is the `build_image.py` script. This script:

1. Parses command-line arguments and a YAML configuration file
2. Collects Dockerstub files from each specified package
3. Generates a base Dockerfile for installing dependencies
4. Generates a finish Dockerfile for installing OFRAK packages
5. Builds the Docker images using these Dockerfiles

The script provides a flexible way to create Docker images with different combinations of OFRAK packages and dependencies.

```mermaid
classDiagram
    class OfrakImageConfig {
        registry: str
        base_image_name: str
        image_name: str
        image_revision: str
        packages_paths: List[str]
        build_base: bool
        build_finish: bool
        no_cache: bool
        extra_build_args: Optional[List[str]]
        install_target: InstallTarget
        cache_from: List[str]
        entrypoint: Optional[str]
        python_image: str
        validate_serial_txt_existence()
    }
    
    class InstallTarget {
        <<enumeration>>
        INSTALL
        DEVELOP
    }
    
    OfrakImageConfig --> InstallTarget
```

Sources: [build_image.py:24-39]()

## Docker Image Types

OFRAK provides several pre-configured Docker image configurations to support different use cases:

| Image Config | Description | Use Case |
|--------------|-------------|----------|
| `ofrak-dev.yml` | Complete image with all components | Full development environment |
| `ofrak-ghidra.yml` | Core OFRAK + Ghidra | Binary analysis using Ghidra backend |
| `ofrak-binary-ninja.yml` | Core OFRAK + Binary Ninja | Binary analysis using Binary Ninja backend |
| `ofrak-tutorial.yml` | Includes tutorial notebooks | Learning OFRAK through tutorials |
| `ofrak-angr.yml` | Core OFRAK + angr | Binary analysis using angr backend |
| `ofrak-core-dev.yml` | Core OFRAK only | Basic OFRAK usage, minimal dependencies |

Each Docker image is built in two stages:

1. **Base Image**: Contains all external dependencies and tools
2. **Finish Image**: Installs the OFRAK packages on top of the base image

This two-stage approach allows for faster rebuilds when only the OFRAK code changes, as the dependencies don't need to be reinstalled.

Sources: [docs/environment-setup.md:89-99]()

## Building Docker Images

To build an OFRAK Docker image, use the `build_image.py` script with the appropriate configuration file:

```bash
pip install PyYAML
python3 build_image.py --config ofrak-ghidra.yml --base --finish
```

The `--base` flag builds the base image with dependencies, and the `--finish` flag builds the finish image with OFRAK packages installed. If you've already built a base image and only want to update the OFRAK packages, you can run:

```bash
python3 build_image.py --config ofrak-ghidra.yml --finish
```

This is particularly useful during development when you've made changes to OFRAK code and want to test them in Docker without rebuilding all dependencies.

Sources: [build_image.py:60-139](), [docs/environment-setup.md:81-104]()

## Docker Image Build Process

The Docker image build process includes several steps to create a complete OFRAK environment:

```mermaid
flowchart TB
    Start["Start Build"] --> ParseArgs["Parse Arguments\nand Config YAML"]
    ParseArgs --> ValidatePackages["Validate Package Contents"]
    ValidatePackages --> CreateBaseDockerfile["Create base.Dockerfile"]
    CreateBaseDockerfile --> CreateFinishDockerfile["Create finish.Dockerfile"]
    
    subgraph "Build Base Image (if --base flag)"
        CreateBaseDockerfile --> BuildBase["Build Base Image\nwith Dependencies"]
        BuildBase --> TagBase["Tag Base Image"]
    end
    
    subgraph "Build Finish Image (if --finish flag)"
        CreateFinishDockerfile --> BuildFinish["Build Finish Image\nwith OFRAK Packages"]
        BuildFinish --> TagFinish["Tag Finish Image"]
    end
    
    TagBase --> End["End Build"]
    TagFinish --> End
```

During the build process:

1. The `build_image.py` script collects Dockerstub files from each package specified in the configuration.
2. It processes these files to create a `base.Dockerfile` that installs all dependencies.
3. It then creates a `finish.Dockerfile` that installs the OFRAK packages on top of the base image.
4. Docker builds the images using these Dockerfiles.

The base image typically contains:
- System dependencies installed via apt-get
- Programming language toolchains (LLVM, ARM GCC, etc.)
- Analysis tools (Ghidra, Binary Ninja, etc.)

The finish image adds:
- OFRAK Python packages
- Configuration files
- Any necessary environment setup

Sources: [build_image.py:60-139](), [build_image.py:198-254](), [build_image.py:254-294]()

## Using OFRAK in Docker

Once you have built an OFRAK Docker image, you can use it in several ways:

### Interactive Usage

To start an interactive OFRAK container:

```bash
docker run \
  --rm \
  --detach \
  --hostname ofrak \
  --name rbs-ofrak-interactive \
  --interactive \
  --tty \
  --publish 80:80 \
  redballoonsecurity/ofrak/ghidra:latest
```

This starts a container with the OFRAK GUI available at http://localhost:80.

To get an interactive shell in the running container:

```bash
docker exec \
  --interactive \
  --tty \
  rbs-ofrak-interactive \
  /bin/bash
```

Sources: [docs/environment-setup.md:108-152]()

### Running Scripts

You can run OFRAK scripts inside the Docker container while working on them outside:

1. Create a folder with your OFRAK script and binary assets
2. Map this folder into the container with the `--volume` option
3. Execute the script inside the container

Example:

```bash
docker run \
  --rm \
  --detach \
  --hostname ofrak \
  --name rbs-ofrak-interactive \
  --interactive \
  --tty \
  --volume "$(pwd)/my_scripts":/scripts \
  --publish 80:80 \
  redballoonsecurity/ofrak/ghidra:latest

docker exec \
  --interactive \
  --tty \
  rbs-ofrak-interactive \
  python3 /scripts/my_script.py
```

This approach allows you to edit files on your host system while running them in the Docker container with all OFRAK dependencies available.

Sources: [docs/environment-setup.md:154-195]()

## Docker Dependency Management

One of the key benefits of using Docker with OFRAK is simplified dependency management. OFRAK requires various toolchains and binary tools that can be complex to install manually.

```mermaid
flowchart TD
    subgraph "OFRAK Docker Images"
        direction TB
        BaseSystem["Python Base Image"] --> CoreDeps["ofrak_core Dependencies"]
        CoreDeps --> PatchDeps["ofrak_patch_maker Dependencies"]
        PatchDeps --> BackendDeps["Disassembler Backend\n(Ghidra/Binary Ninja/Angr)"]
        BackendDeps --> OFRAKInstall["OFRAK Packages Installation"]
    end
    
    subgraph "Toolchains in Docker"
        PatchDeps --> Compilers["Compilers\n- LLVM\n- GNU toolchains\n- ARM\n- VBCC\n- many others"]
        CoreDeps --> ArchiveTools["Archive Tools\n- Squashfs\n- 7-Zip\n- UEFIExtract\n- ApkTool"]
    end
```

The Docker images include:

1. **System dependencies** installed via apt-get
2. **Specialized toolchains** for different architectures:
   - LLVM 12.0.1
   - ARM GNU toolchain
   - M68K, AARCH64, AVR, PPC, SPARC toolchains
   - And many others
3. **Binary analysis tools** like Ghidra or Binary Ninja
4. **Archive and firmware tools** like squashfs-tools, UEFIExtract, etc.

Each OFRAK package has its own Dockerstub file that defines its dependencies, making the system modular and maintainable.

Sources: [ofrak_core/Dockerstub](), [ofrak_patch_maker/Dockerstub](), [ofrak_patch_maker/ofrak_patch_maker/toolchain.conf]()

## Customizing Docker Images

You can customize OFRAK Docker images to include additional tools or modify existing configurations:

1. Create a new YAML configuration file based on existing ones
2. Modify or create Dockerstub files for your packages
3. Build a custom image using `build_image.py`

For example, to create a custom image that includes your own OFRAK extension:

1. Create a directory for your extension with a Dockerstub file
2. Create a YAML configuration that includes your extension
3. Build the image with `build_image.py`

The `build_image.py` script will generate appropriate Dockerfiles and build the Docker images according to your configuration.

Sources: [build_image.py](), [docs/environment-setup.md:77-104]()

## Building Documentation in Docker

The OFRAK documentation can be built and viewed within a Docker container:

1. Copy the documentation files into the container:
   ```bash
   docker cp docs/ rbs-ofrak-interactive:/
   docker cp mkdocs.yml rbs-ofrak-interactive:/
   ```

2. Build the documentation:
   ```bash
   docker exec -it rbs-ofrak-interactive mkdocs build
   ```

3. Or serve the documentation with auto-reload:
   ```bash
   docker exec -it rbs-ofrak-interactive mkdocs serve --dev-addr 0.0.0.0:8000
   ```

Sources: [docs/README.md:11-33]()

## Troubleshooting

When working with OFRAK Docker images, you might encounter these common issues:

1. **Missing Binary Ninja license**: The Binary Ninja image requires a valid license. You need to extract the serial number from your license file into a file named `serial.txt` in the build directory.

2. **Git LFS not installed**: OFRAK uses Git LFS for large files. Make sure to install Git LFS before cloning the repository.

3. **ARM64 vs x86_64 architecture**: Different toolchains are installed depending on the target architecture. The Dockerstub files have specific sections for different architectures.

Sources: [build_image.py:41-57](), [ofrak_patch_maker/Dockerstub:23-47](), [docs/environment-setup.md:92-94]()

---

# Page: CI/CD

# CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [Makefile](Makefile)
- [disassemblers/ofrak_angr/ofrak_angr/serializer.py](disassemblers/ofrak_angr/ofrak_angr/serializer.py)
- [disassemblers/ofrak_angr/ofrak_angr_test/test_serializer.py](disassemblers/ofrak_angr/ofrak_angr_test/test_serializer.py)
- [docs/user-guide/disassembler-backends/binary_ninja.md](docs/user-guide/disassembler-backends/binary_ninja.md)
- [frontend/Makefile](frontend/Makefile)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for OFRAK. It explains how automated testing, linting, and build processes are configured and executed to ensure code quality and reliability.

For information about building OFRAK from source, see [Building from Source](#5.1). For Docker-related setup, see [Docker Integration](#5.2).

## Overview of the CI/CD Pipeline

OFRAK uses GitHub Actions for its CI/CD pipeline. The pipeline is designed to automatically test, lint, and verify the codebase whenever changes are made to ensure everything works as expected across different components and configurations.

```mermaid
flowchart TB
    subgraph "CI/CD Triggers"
        PR["Pull Request\nto master"]
        Push["Push to\nmaster branch"]
        Schedule["Daily Schedule\n(midnight UTC)"]
        Manual["Manual Trigger\n(workflow_dispatch)"]
    end

    subgraph "GitHub Actions Workflow"
        direction TB
        Lint["Lint Job"]
        GhidraTest["OFRAK Ghidra\nComponents Test"]
        AngrTest["OFRAK Angr/Capstone\nComponents Test"]
        TutorialTest["Examples & Tutorial\nNotebooks Test"]
        
        Lint --> GhidraTest
        Lint --> AngrTest
        Lint --> TutorialTest
    end

    PR --> Lint
    Push --> Lint
    Schedule --> Lint
    Manual --> Lint
```

Sources: [.github/workflows/test-all.yml:3-12]()

## GitHub Actions Workflow Structure

The CI/CD pipeline is defined in a GitHub Actions workflow file. This workflow includes multiple jobs that run in parallel to test different aspects of OFRAK.

```mermaid
flowchart TB
    subgraph "test-all.yml"
        direction TB
        subgraph "lint"
            PreCommit["Run pre-commit hooks"]
            FrontendLint["Lint frontend code"]
        end
        
        subgraph "ofrak-ghidra"
            BuildGhidra["Build Ghidra image"]
            TestDocs["Test documentation"]
            TestGhidraComponents["Test OFRAK components"]
        end
        
        subgraph "ofrak-angr"
            BuildAngr["Build angr image"]
            TestAngrComponents["Test angr/capstone components"]
        end
        
        subgraph "ofrak-tutorial"
            BuildTutorial["Build tutorial image"]
            TestTutorials["Test examples and tutorials"]
        end
        
        PreCommit --> FrontendLint
        
        BuildGhidra --> TestDocs
        TestDocs --> TestGhidraComponents
        
        BuildAngr --> TestAngrComponents
        
        BuildTutorial --> TestTutorials
    end
```

Sources: [.github/workflows/test-all.yml:22-156]()

## Lint Job

The lint job is responsible for ensuring code quality and consistency by running various linting tools against the codebase.

### Pre-commit Hooks

The workflow installs and runs pre-commit hooks to verify code formatting and catch common issues.

### Frontend Linting

For frontend code, the workflow runs additional linting checks using npm and other tools.

Sources: [.github/workflows/test-all.yml:23-51](), [frontend/Makefile:27-37]()

## Component Test Jobs

The workflow includes several jobs that test different components of OFRAK using different backend configurations.

### OFRAK Ghidra Test

This job builds a Docker image with the Ghidra backend and runs tests to ensure functionality.

```mermaid
flowchart LR
    subgraph "ofrak-ghidra Testing"
        BuildImage["Build Ghidra Docker image\nusing build_image.py"]
        TestDocs["Test documentation\nwith mkdocs"]
        RunTests["Run component tests\ninside Docker container"]
        
        BuildImage --> TestDocs --> RunTests
    end
```

Sources: [.github/workflows/test-all.yml:53-92]()

### OFRAK Angr/Capstone Test

This job builds a Docker image with the angr backend and tests the angr and capstone components.

```mermaid
flowchart LR
    subgraph "ofrak-angr Testing"
        BuildImage["Build angr Docker image\nusing build_image.py"]
        RunTests["Run angr and capstone tests\ninside Docker container"]
        
        BuildImage --> RunTests
    end
```

Sources: [.github/workflows/test-all.yml:94-124](), [disassemblers/ofrak_angr/ofrak_angr_test/test_serializer.py:1-28](), [disassemblers/ofrak_angr/ofrak_angr/serializer.py:1-22]()

### OFRAK Tutorial Test

This job builds a Docker image for tutorials and tests the example code and tutorial notebooks.

```mermaid
flowchart LR
    subgraph "ofrak-tutorial Testing"
        BuildImage["Build tutorial Docker image\nusing build_image.py"]
        RunTests["Run example and tutorial tests\ninside Docker container"]
        
        BuildImage --> RunTests
    end
```

Sources: [.github/workflows/test-all.yml:126-156]()

## Docker Image Building Process

The CI/CD pipeline builds Docker images for testing using the `build_image.py` script with different configuration files.

```mermaid
flowchart TD
    subgraph "Docker Image Building"
        direction TB
        BuildScript["build_image.py"]
        
        subgraph "Configuration Files"
            GhidraConfig["ofrak-ghidra.yml"]
            AngrConfig["ofrak-angr.yml"]
            TutorialConfig["ofrak-tutorial.yml"]
        end
        
        subgraph "Docker Images"
            GhidraImage["redballoonsecurity/ofrak/ghidra:latest"]
            AngrImage["redballoonsecurity/ofrak/angr:latest"]
            TutorialImage["redballoonsecurity/ofrak/tutorial:latest"]
        end
        
        BuildScript --> |"--config ofrak-ghidra.yml"| GhidraImage
        BuildScript --> |"--config ofrak-angr.yml"| AngrImage
        BuildScript --> |"--config ofrak-tutorial.yml"| TutorialImage
        
        GhidraConfig --> BuildScript
        AngrConfig --> BuildScript
        TutorialConfig --> BuildScript
    end
```

Sources: [.github/workflows/test-all.yml:65-72](), [.github/workflows/test-all.yml:107-114](), [.github/workflows/test-all.yml:138-145](), [Makefile:12-17]()

## CI/CD Pipeline Execution Flow

The following diagram illustrates the overall execution flow of the OFRAK CI/CD pipeline, from triggering events to test execution and results.

```mermaid
sequenceDiagram
    participant Developer
    participant GitHub
    participant Actions as "GitHub Actions"
    participant Docker
    participant Tests
    
    Developer->>GitHub: Push code / Create PR
    GitHub->>Actions: Trigger workflow
    
    par Lint Job
        Actions->>Actions: Install dependencies
        Actions->>Actions: Run pre-commit
        Actions->>Actions: Lint frontend
    and Ghidra Job
        Actions->>Docker: Build Ghidra image
        Docker->>Actions: Image ready
        Actions->>Tests: Run documentation tests
        Actions->>Tests: Run component tests
        Tests->>Actions: Test results
    and Angr Job
        Actions->>Docker: Build angr image
        Docker->>Actions: Image ready
        Actions->>Tests: Run angr/capstone tests
        Tests->>Actions: Test results
    and Tutorial Job
        Actions->>Docker: Build tutorial image
        Docker->>Actions: Image ready
        Actions->>Tests: Run examples/tutorials
        Tests->>Actions: Test results
    end
    
    Actions->>GitHub: Report all test results
    GitHub->>Developer: Notify success/failure
```

Sources: [.github/workflows/test-all.yml]()

## Build Cache Optimization

The CI/CD pipeline is optimized to use Docker layer caching to speed up builds. The `--cache-from` flag is used to specify base images that can be used for caching.

Sources: [.github/workflows/test-all.yml:72](), [.github/workflows/test-all.yml:113](), [.github/workflows/test-all.yml:144]()

## Special Backend Configurations

Some backend configurations require special handling in the CI/CD pipeline, particularly the Binary Ninja backend which requires a valid license.

While not directly part of the standard CI/CD workflow, the Binary Ninja backend configuration demonstrates the pattern for integrating licensed components.

Sources: [docs/user-guide/disassembler-backends/binary_ninja.md:27-58]()

## Running Tests Locally

Developers can simulate the CI/CD pipeline locally by using the same commands that are used in the GitHub Actions workflow. The `Makefile` at the root of the repository provides commands for building images and running tests.

```mermaid
flowchart LR
    subgraph "Local Testing Commands"
        MakeImage["make image"]
        MakeTutorialImage["make tutorial-image"]
        MakeTutorialRun["make tutorial-run"]
        MakeInspect["make inspect"]
    end
    
    MakeImage -->|"Builds core dev image"| Developer["Developer"]
    MakeTutorialImage -->|"Builds tutorial image"| Developer
    MakeTutorialRun -->|"Runs tutorial tests"| Developer
    MakeInspect -->|"Runs code quality checks"| Developer
```

Sources: [Makefile:9-20]()

## Frontend CI/CD Integration

The frontend component has its own testing and CI/CD integration. The `Makefile` in the frontend directory provides commands for linting, checking, and building Docker images for the frontend.

Sources: [frontend/Makefile:27-37](), [frontend/Makefile:53-73]()

---

# Page: Creating Components

# Creating Components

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



This page provides a guide for developing new OFRAK components. Components are the core building blocks of OFRAK's functionality, allowing you to extend the framework with custom logic for identifying, unpacking, analyzing, modifying, and packing binary resources. If you're looking for information about the existing component system architecture, see [Components](#1.2).

## Component System Overview

Components in OFRAK are Python classes that implement specific operations on resources. Each component inherits from one of five base component types, determining its role in the OFRAK workflow.

```mermaid
graph TD
    subgraph "Component Types"
        Component[("Component")] --> Identifier["Identifier"]
        Component --> Unpacker["Unpacker"]
        Component --> Analyzer["Analyzer"]
        Component --> Modifier["Modifier"]
        Component --> Packer["Packer"]
    end

    subgraph "Workflow"
        direction LR
        BinaryFile["Binary File"] --> |"Identifiers"| ResourceWithTags["Resource with Tags"]
        ResourceWithTags --> |"Unpackers"| UnpackedResources["Child Resources"]
        UnpackedResources --> |"Analyzers"| ResourcesWithAttributes["Resources with Attributes"]
        ResourcesWithAttributes --> |"Modifiers"| ModifiedResources["Modified Resources"]
        ModifiedResources --> |"Packers"| ReassembledBinary["Reassembled Binary"]
    end
    
    Identifier -.-> |"used in"| BinaryFile
    Unpacker -.-> |"used in"| ResourceWithTags
    Analyzer -.-> |"used in"| UnpackedResources
    Modifier -.-> |"used in"| ResourcesWithAttributes
    Packer -.-> |"used in"| ModifiedResources
```

Sources: `ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb`, `ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb`

## Component Types

### 1. Identifier

Identifiers examine resources to determine their type and assign appropriate tags. They are usually the first components to run on a resource.

### 2. Unpacker

Unpackers break down a resource into its constituent parts, creating child resources. They transform a monolithic resource into a hierarchical tree structure.

### 3. Analyzer

Analyzers extract information from resources and add attributes to them without changing their structure.

### 4. Modifier

Modifiers change resource data or attributes. They implement transformation operations on resources.

### 5. Packer

Packers reassemble modified resources back into a coherent whole, typically preparing them for export.

## Common Component Structure

All OFRAK components share a common structure with these key elements:

```mermaid
classDiagram
    class BaseComponent {
        id: bytes
        targets: Tuple[Type[ResourceView], ...]
        external_dependencies: Tuple[ComponentExternalTool, ...]
    }
    
    class Identifier {
        async identify(resource: Resource, config=None)
    }
    
    class Unpacker {
        children: Tuple[Type[Tag], ...]
        async unpack(resource: Resource, config=None)
    }
    
    class Analyzer {
        outputs: Tuple[Type[ResourceView], ...]
        async analyze(resource: Resource, config=None) -> ResourceView
    }
    
    class Modifier {
        async modify(resource: Resource, config: ComponentConfig)
    }
    
    class Packer {
        async pack(resource: Resource, config=None)
    }
    
    BaseComponent <|-- Identifier
    BaseComponent <|-- Unpacker
    BaseComponent <|-- Analyzer
    BaseComponent <|-- Modifier
    BaseComponent <|-- Packer
```

Sources: `ofrak_core/ofrak/core/apk.py`, `ofrak_core/ofrak/core/strings.py`

## Creating Components

### Creating an Identifier

Identifiers determine what type of data a resource contains and tag it appropriately.

Example structure:

```python
from ofrak.component.identifier import Identifier
from ofrak.resource import Resource

class MyIdentifier(Identifier):
    targets = (SomeResourceView,)  # Resource types this identifier targets
    
    async def identify(self, resource: Resource, config=None) -> None:
        # Examine the resource data
        data = await resource.get_data()
        
        # Add appropriate tags based on analysis
        if some_condition(data):
            resource.add_tag(SomeTag)
```

Real-world example from the codebase - ApkIdentifier:

This identifier examines JavaArchive or ZipArchive resources and tags those containing an AndroidManifest.xml file as Apk resources.

Sources: `ofrak_core/ofrak/core/apk.py:207-236`

### Creating an Unpacker

Unpackers break down a resource into component parts by creating child resources.

Example structure:

```python
from ofrak.component.unpacker import Unpacker
from ofrak.resource import Resource

class MyUnpacker(Unpacker[MyConfig]):
    targets = (SomeResourceType,)  # Resource types this unpacker targets
    children = (ChildResourceType1, ChildResourceType2)  # Possible child resource types
    
    async def unpack(self, resource: Resource, config: Optional[MyConfig] = None):
        # Get a view of the resource
        resource_view = await resource.view_as(SomeResourceType)
        
        # Create child resources
        for part in resource_parts:
            await resource.create_child(
                tags=(ChildResourceType,),
                data=part_data,
                data_range=part_range
            )
```

Real-world example - ApkUnpacker:

The ApkUnpacker extracts files from an Android APK using the apktool external utility and creates appropriate File and Folder child resources.

Sources: `ofrak_core/ofrak/core/apk.py:80-115`

### Creating an Analyzer

Analyzers extract information from resources and add it as resource attributes.

Example structure:

```python
from ofrak.component.analyzer import Analyzer
from ofrak.resource import Resource
from ofrak.resource_view import ResourceView

class MyAnalyzer(Analyzer[None, MyResourceView]):
    targets = (SomeResourceType,)  # Resource types this analyzer targets
    outputs = (MyResourceView,)  # ResourceView types this analyzer produces
    
    async def analyze(self, resource: Resource, config=None) -> MyResourceView:
        # Extract data from the resource
        data = await resource.get_data()
        
        # Analyze and create the output view
        return MyResourceView(analyzed_value=analyze_data(data))
```

Real-world example - AsciiStringAnalyzer:

This analyzer extracts and decodes ASCII strings from resources tagged as AsciiString.

Sources: `ofrak_core/ofrak/core/strings.py:109-119`

### Creating a Modifier

Modifiers change resources by modifying their data or attributes.

Example structure:

```python
from dataclasses import dataclass
from ofrak.component.modifier import Modifier
from ofrak.model.component_model import ComponentConfig
from ofrak.resource import Resource

@dataclass
class MyModifierConfig(ComponentConfig):
    param1: int
    param2: str

class MyModifier(Modifier[MyModifierConfig]):
    targets = (SomeResourceType,)  # Resource types this modifier targets
    
    async def modify(self, resource: Resource, config: MyModifierConfig):
        # Modify the resource based on the config
        data = await resource.get_data()
        modified_data = transform_data(data, config.param1, config.param2)
        
        # Apply the modification
        resource.queue_patch(range, modified_data)
```

Real-world example - StringPatchingModifier:

This modifier patches a string in a resource at a specified offset.

Sources: `ofrak_core/ofrak/core/strings.py:33-46`

### Creating a Packer

Packers reassemble modified resources, typically in preparation for export.

Example structure:

```python
from ofrak.component.packer import Packer
from ofrak.resource import Resource

class MyPacker(Packer[Optional[MyConfig]]):
    targets = (SomeResourceType,)  # Resource types this packer targets
    
    async def pack(self, resource: Resource, config=None):
        # Get a view of the resource
        resource_view = await resource.view_as(SomeResourceType)
        
        # Pack children back into the parent
        children = await resource.get_children()
        assembled_data = assemble_children(children)
        
        # Apply the packed data to the resource
        resource.queue_patch(range, assembled_data)
```

Real-world example - ApkPacker:

The ApkPacker reassembles an unpacked APK using apktool and optionally signs it with uber-apk-signer.

Sources: `ofrak_core/ofrak/core/apk.py:123-201`

## Component Configuration

Components often need configuration parameters to customize their behavior. OFRAK uses dataclasses to define configuration objects:

```mermaid
classDiagram
    class ComponentConfig {
        <<dataclass>>
    }
    
    class StringPatchingConfig {
        <<dataclass>>
        offset: int
        string: str
        null_terminate: bool
    }
    
    class ApkPackerConfig {
        <<dataclass>>
        sign_apk: bool
    }
    
    ComponentConfig <|-- StringPatchingConfig
    ComponentConfig <|-- ApkPackerConfig
```

Example:

```python
from dataclasses import dataclass
from ofrak.model.component_model import ComponentConfig

@dataclass
class MyComponentConfig(ComponentConfig):
    parameter1: int
    parameter2: str
    optional_param: bool = False
```

When running a component with a configuration, pass it as the second argument:

```python
await resource.run(MyComponent, MyComponentConfig(parameter1=42, parameter2="value"))
```

Sources: `ofrak_core/ofrak/core/apk.py:118-121`, `ofrak_core/ofrak/core/strings.py:18-31`

## External Dependencies

Components can depend on external tools that must be installed in the system. Use `ComponentExternalTool` to define these dependencies:

```python
from ofrak.model.component_model import ComponentExternalTool

MY_TOOL = ComponentExternalTool(
    "tool_name",
    "https://tool-website.com",
    "--version",  # Argument to check if tool is installed
    apt_package="tool-apt-package",  # Optional apt package name
    brew_package="tool-brew-package"  # Optional brew package name
)

class MyComponent(Identifier):
    external_dependencies = (MY_TOOL,)
    # ...
```

OFRAK can check if these tools are installed and exclude components with missing dependencies.

Real-world example - ApkUnpacker:

```python
APKTOOL = ComponentExternalTool(
    "apktool", 
    "https://ibotpeaches.github.io/Apktool/", 
    "-version"
)

class ApkUnpacker(Unpacker[None]):
    targets = (Apk,)
    children = (File, Folder)
    external_dependencies = (APKTOOL,)
    # ...
```

Sources: `ofrak_core/ofrak/core/apk.py:20-27`, `ofrak_core/ofrak/core/apk.py:80-90`

## Component Discovery and Registration

OFRAK automatically discovers components using Python's import system. To make your components available:

1. Place them in a Python package
2. Ensure the component classes are imported when the package is imported
3. Register the package with OFRAK:

```python
from ofrak import OFRAK
import my_ofrak_package

ofrak = OFRAK()
ofrak.injector.discover(my_ofrak_package)
```

For example, in the tutorial notebooks, the Ghidra components are registered:

```python
import ofrak_ghidra

ofrak.injector.discover(ofrak_ghidra)
```

Sources: `ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:59-69`

## Component Execution Flow

When a component runs, it follows this general flow:

```mermaid
sequenceDiagram
    participant User
    participant Resource
    participant ComponentLocator
    participant Component
    participant Result

    User->>Resource: run(ComponentType, config)
    Resource->>ComponentLocator: locate_component(ComponentType)
    ComponentLocator-->>Resource: component
    Resource->>Component: run(resource, config)
    Component-->>Resource: result
    Resource->>Result: create ComponentRunResult
    Resource-->>User: ComponentRunResult
```

Components can also run automatically through resource methods like `unpack()`, `unpack_recursively()`, and `identify()`, which select appropriate components based on the resource's tags.

Sources: `ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb:67-103`, `ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb`

## Best Practices

1. **Specific Targets**: Define `targets` as narrowly as possible to ensure components are only run on appropriate resources.

2. **Clear Documentation**: Document what your component does, its requirements, and expected outcomes.

3. **Error Handling**: Use proper error handling and provide meaningful error messages.

4. **Idempotency**: When possible, make components idempotent so they can be run multiple times without side effects.

5. **Resource Hierarchy**: For unpackers, create a logical hierarchy that matches the structure of the data.

6. **Testing**: Create tests to verify that your components work correctly under various conditions.

7. **Configuration Defaults**: Provide sensible defaults for configuration parameters when possible.

8. **External Dependencies**: Clearly document any external dependencies and how to install them.

## Example Component Workflow

Here's an example of how components interact in a typical OFRAK workflow:

```mermaid
graph TB
    subgraph "Binary Analysis & Modification Workflow"
        direction TB
        BinFile[("Binary File")]
        RootRes["Root Resource"]
        TaggedRes["Tagged Resource"]
        TreeRes["Resource Tree"]
        ModifiedTree["Modified Resource Tree"]
        ModifiedBin[("Modified Binary")]

        BinFile --> |"Create Resource"| RootRes
        RootRes --> |"MagicIdentifier.identify()"| TaggedRes
        TaggedRes --> |"ElfUnpacker.unpack()"| TreeRes
        TreeRes --> |"StringPatchingModifier.modify()"| ModifiedTree
        ModifiedTree --> |"Pack Resources"| ModifiedBin
    end
```

This example shows how a binary file is processed through identification, unpacking, modification, and packing stages, with different components responsible for each stage.

Sources: `ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:321-330`, `ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:302-330`