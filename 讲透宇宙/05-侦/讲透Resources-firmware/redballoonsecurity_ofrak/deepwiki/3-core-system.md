<!-- source: DeepWiki mcp.deepwiki.com · repo redballoonsecurity/ofrak · page 3 Core System · fetched 2026-11-16 -->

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

