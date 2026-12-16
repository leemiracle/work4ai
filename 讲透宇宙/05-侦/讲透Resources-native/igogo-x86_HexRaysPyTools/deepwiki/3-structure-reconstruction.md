<!-- source: DeepWiki mcp.deepwiki.com · repo igogo-x86/HexRaysPyTools · page 3 Structure Reconstruction · fetched 2026-11-16 -->

# Structure Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/callbacks/new_field_creation.py](HexRaysPyTools/callbacks/new_field_creation.py)
- [HexRaysPyTools/core/temporary_structure.py](HexRaysPyTools/core/temporary_structure.py)
- [readme.md](readme.md)

</details>



Structure Reconstruction is a core feature of HexRaysPyTools that facilitates the analysis of binary code by reconstructing C/C++ structures from decompiled code. This system enables reverse engineers to progressively build structures from observed memory accesses, infer field types, and generate proper type definitions that can be applied throughout the codebase.

For information about class reconstruction specifically, see [Class Reconstruction](#4), and for the user interface components used for structure manipulation, see [Structure Builder](#5.1).

## System Overview

The Structure Reconstruction system provides a comprehensive workflow for identifying structure fields, tracking their usage across functions, and assembling them into coherent structures that can be inserted into IDA's type system.

```mermaid
flowchart TD
    A["Decompiled Code"] --> B["Variable Scanning"]
    B --> C["Temporary Structure Creation"]
    C --> D["Structure Modification"]
    D --> E["Structure Finalization"]
    E --> F["Type Application"]
    F --> G["Structure Added to IDA Types"]
    
    B --> H["Cross-Reference Collection"]
    H --> D
    
    I["Deep Variable Scanning"] --> B
```

Sources: [readme.md:42-61](), [HexRaysPyTools/core/temporary_structure.py:441-784]()

## Core Components

The Structure Reconstruction system is built around several key components that work together to enable structure analysis and creation.

```mermaid
classDiagram
    class "TemporaryStructureModel" {
        +items: list
        +main_offset: int
        +collisions: list
        +add_row()
        +pack()
        +finalize()
        +refresh_collisions()
        +calculate_array_size()
    }
    
    class "AbstractMember" {
        +offset: int
        +enabled: bool
        +is_array: bool
        +scanned_variables: set
        +switch_array_flag()
        +set_enabled()
        +has_collision()
    }
    
    class "Member" {
        +tinfo: tinfo_t
        +name: string
        +get_udt_member()
        +activate()
    }
    
    class "VoidMember" {
        +font: QFont
    }
    
    class "VirtualTable" {
        +address: int
        +virtual_functions: list
        +vtable_name: string
        +populate()
        +show_virtual_functions()
    }
    
    class "VirtualFunction" {
        +address: int
        +offset: int
        +visited: bool
        +show_location()
    }
    
    AbstractMember <|-- Member
    AbstractMember <|-- VirtualTable
    Member <|-- VoidMember
    TemporaryStructureModel "1" o-- "*" AbstractMember : contains
    VirtualTable "1" o-- "*" VirtualFunction : contains
```

Sources: [HexRaysPyTools/core/temporary_structure.py:39-118](), [HexRaysPyTools/core/temporary_structure.py:119-182](), [HexRaysPyTools/core/temporary_structure.py:183-386](), [HexRaysPyTools/core/temporary_structure.py:388-432](), [HexRaysPyTools/core/temporary_structure.py:441-784]()

### Temporary Structure Model

The `TemporaryStructureModel` is the central component that manages the structure reconstruction process. It stores the list of potential structure members (`items`), handles collisions between fields, and provides methods for manipulating the temporary structure.

Key features of the model include:
- Tracking field offsets and types
- Detecting and visualizing collisions between fields
- Calculating array sizes based on field spacing
- Packing and finalizing structures into IDA's type system
- Recognizing structure "shapes" to match existing types

Sources: [HexRaysPyTools/core/temporary_structure.py:441-784]()

### Members and Fields

The Structure Reconstruction system uses several classes to represent different types of structure members:

1. **AbstractMember** - Base class for all structure members with common properties:
   - Offset from structure base
   - Type information
   - Enabled/disabled state
   - Array flag
   - List of scanned variables where this member was observed

2. **Member** - Represents a regular structure field with a specific type and name

3. **VoidMember** - Special member type used for padding or unidentified memory

4. **VirtualTable** - Represents a virtual table pointer in a C++ class structure
   - Automatically populates virtual functions
   - Provides functionality to scan and analyze virtual functions
   - Manages import of virtual tables to IDA structures

Sources: [HexRaysPyTools/core/temporary_structure.py:39-118](), [HexRaysPyTools/core/temporary_structure.py:183-386](), [HexRaysPyTools/core/temporary_structure.py:388-432]()

## Reconstruction Workflow

The structure reconstruction process involves several steps to identify, collect, and organize structure members into coherent types.

```mermaid
sequenceDiagram
    participant User
    participant Scanner as "Variable Scanner"
    participant Builder as "Structure Builder"
    participant Model as "Temporary Structure Model"
    participant IDA as "IDA Type System"
    
    User->>Scanner: Scan Variable
    Scanner->>Model: Add Member
    Model->>Builder: Update View
    User->>Builder: Modify Structure
    User->>Builder: Resolve Conflicts
    User->>Builder: Finalize
    Model->>IDA: Create Structure Type
    IDA->>Scanner: Apply Type to Variables
```

Sources: [readme.md:46-51](), [HexRaysPyTools/core/temporary_structure.py:535-589]()

### 1. Variable Scanning

The process begins with scanning variables in decompiled code to identify potential structure fields:

- **Regular Scan**: Analyzes a variable within a single function, identifying field accesses like `var->field` or `var.field`
- **Deep Scan**: Recursively scans the variable across function boundaries, following variables that are passed as arguments

When a variable is scanned, the system extracts information about field offsets, observed types, and usage patterns.

Sources: [readme.md:58-61](), [HexRaysPyTools/core/temporary_structure.py:621-629]()

### 2. Structure Building

The collected field information is added to the temporary structure model, which organizes fields by offset and handles:

- **Collision Detection**: Identifying and visualizing overlapping fields
- **Type Resolution**: Determining the most appropriate type for each field
- **Array Detection**: Recognizing and marking consecutive fields with the same type as arrays
- **Substructure Packing**: Creating nested structures for groups of related fields

Users can interact with the structure through the Structure Builder interface to modify fields, resolve conflicts, and organize the structure.

Sources: [HexRaysPyTools/core/temporary_structure.py:519-629](), [HexRaysPyTools/core/temporary_structure.py:643-687]()

### 3. Structure Finalization

Once the structure is properly organized, it can be finalized:

1. The system generates a C-like type declaration
2. The user can edit the declaration if needed
3. The structure is added to IDA's Local Types
4. All variables that were scanned are updated with the new type

This process creates a properly defined structure that can be used throughout the codebase.

Sources: [HexRaysPyTools/core/temporary_structure.py:535-589](), [HexRaysPyTools/core/temporary_structure.py:691-694]()

## Field Cross-References

An important feature of the Structure Reconstruction system is its ability to track cross-references to structure fields. During decompilation, the system collects information about where each field is accessed in the code.

```mermaid
flowchart TD
    A["F5 Pressed (Decompile)"] --> B["Code Decompiled"]
    B --> C["Field References Collected"]
    C --> D["References Stored in Cache"]
    E["User Views Field Xrefs"] --> F["Display References"]
    F --> G["Navigate to Reference"]
```

Sources: [readme.md:100-101]()

Key aspects of the field cross-references system:

1. **Collection**: As code is decompiled, field references are automatically collected
2. **Storage**: References are stored in a cache for quick access
3. **Navigation**: Users can view references to fields and navigate to their usage in code
4. **Iterative Improvement**: As more code is decompiled, more references are collected, improving structure reconstruction

This feature helps users understand how structures are used throughout the codebase and assists in identifying additional fields or refining existing ones.

Sources: [readme.md:100-101](), [HexRaysPyTools/core/temporary_structure.py:804-823]()

## Advanced Features

The Structure Reconstruction system includes several advanced features to handle complex scenarios.

### Structure Recognition by Shape

The system can recognize existing structures that match the observed field pattern:

1. Fields collected through scanning are compared against existing structures
2. Structures with matching field offsets and compatible types are identified
3. Users can select the appropriate structure to apply it to the variable

This feature helps identify standard structures like Windows API structures or library types that might be used in the binary.

Sources: [readme.md:117-133](), [HexRaysPyTools/core/temporary_structure.py:643-687]()

### Gap Field Manipulation

When structures have gaps or padding between fields, the system provides tools to handle them appropriately:

1. **Gap Detection**: Identifying space between recognized fields
2. **Custom Field Creation**: Adding new fields in gap regions
3. **Padding Generation**: Automatically generating padding when needed

```mermaid
sequenceDiagram
    participant User
    participant HexRays as "Hex-Rays View"
    participant CreateField as "CreateNewField Action"
    participant Structure as "Structure Type"
    
    User->>HexRays: Right-click on gap field
    User->>CreateField: Select "Create New Field"
    CreateField->>User: Prompt for field declaration
    User->>CreateField: Enter field type and name
    CreateField->>Structure: Parse declaration
    CreateField->>Structure: Insert new field
    CreateField->>Structure: Adjust padding
    Structure->>HexRays: Refresh view
```

Sources: [HexRaysPyTools/callbacks/new_field_creation.py:22-136]()

### Containing Structure Detection

For negative offsets or CONTAINING_RECORD patterns (accessing a structure through a field pointer), the system can identify the containing structure:

1. When access to memory outside the structure boundaries is detected
2. Users can select a containing structure that would include both the original structure and the accessed field
3. The code is transformed to use CONTAINING_RECORD macro, making it more readable

Sources: [readme.md:138-157]()

## Integration with Other Components

The Structure Reconstruction system integrates with other components of HexRaysPyTools to provide a comprehensive reverse engineering solution.

```mermaid
flowchart TD
    A["Structure Reconstruction"] --> B["Class Reconstruction"]
    A --> C["Structure Graph"]
    A --> D["Field Cross-References"]
    
    B --> E["Virtual Table Analysis"]
    C --> F["Structure Relationships"]
    
    A --> G["Variable Renaming/Propagation"]
    A --> H["Type Library Integration"]
```

Sources: [readme.md:9-12]()

Key integrations include:

1. **Class Reconstruction**: Structures with virtual tables can be promoted to classes and managed through the Class Viewer

2. **Structure Graph**: Visualizes relationships between structures, showing how they reference each other

3. **Variable Renaming and Propagation**: As structures are identified, variable names can be propagated to related variables

4. **Type Library Integration**: Reconstructed structures can be compared against or imported from type libraries

This integration ensures that structure reconstruction is not an isolated feature but part of a holistic approach to understanding and manipulating decompiled code.

Sources: [readme.md:220-246](), [readme.md:239-255]()

## Summary

The Structure Reconstruction system in HexRaysPyTools provides a powerful set of tools for identifying, building, and managing structures in decompiled code. Through an iterative process of scanning, building, and refinement, users can create accurate structure definitions that significantly improve code readability and analysis.

The system's integration with other components like Class Reconstruction, Field Cross-References, and Structure Graph visualization creates a comprehensive environment for reverse engineering complex code bases with structured data types.

---

