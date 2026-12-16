<!-- source: DeepWiki mcp.deepwiki.com · repo igogo-x86/HexRaysPyTools · page 4 Class Reconstruction · fetched 2026-11-16 -->

# Class Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/core/classes.py](HexRaysPyTools/core/classes.py)
- [readme.md](readme.md)

</details>



## Purpose and Scope

HexRaysPyTools' Class Reconstruction system is designed to identify, manage, and manipulate C++ classes in a decompiled binary. It primarily focuses on virtual table detection and class hierarchy reconstruction, making it easier to understand complex object-oriented code structure in reverse engineering tasks. 

For information on related systems, see [Structure Reconstruction](#3) for general structure-related capabilities, [Virtual Tables](#4.1) for detailed information on virtual table processing, and [Class Viewer](#4.2) for information about the user interface specifically for working with classes.

## Core Model

The class reconstruction system in HexRaysPyTools revolves around three primary entities: Classes, Virtual Tables, and Virtual Methods. The system identifies these components by scanning IDA's local types database for structures that contain pointers to other structures with function pointers.

```mermaid
classDiagram
    direction TB
    Class "1" -- "*" VirtualTable : contains
    VirtualTable "1" -- "*" VirtualMethod : contains
    VirtualMethod "*" -- "*" VirtualMethod : parent/child
    
    class Class {
        +name: string
        +ordinal: int
        +vtables: dict
        +create_class()
        +update_from_local_types()
        +update_local_type()
    }
    
    class VirtualTable {
        +ordinal: int
        +tinfo: tinfo_t
        +class_: list
        +virtual_functions: list
        +update()
        +update_local_type()
    }
    
    class VirtualMethod {
        +tinfo: tinfo_t
        +name: string
        +parents: list
        +ra_addresses: list
        +commit()
        +open_function()
    }
```

Sources: [HexRaysPyTools/core/classes.py:13-398]()

## Class Discovery and Identification Process

The class reconstruction system works by analyzing IDA's local types to identify potential C++ classes, then processing the relationship between structures and their pointers to virtual tables.

```mermaid
flowchart TB
    Start["Initialize Class Scanner"] --> ScanLocalTypes["Scan IDA Local Types"]
    ScanLocalTypes --> LoopTypes["For each ordinal in Local Types"]
    LoopTypes --> GetType["Get tinfo for ordinal"]
    GetType --> CheckStruct{"Is Structure?"}
    CheckStruct -- "Yes" --> LookFields["Examine structure fields"]
    CheckStruct -- "No" --> NextType["Next Type"]
    LookFields --> FindPointers["Look for pointers to other structures"]
    FindPointers --> CheckVTable{"Has vtable pointers?"}
    CheckVTable -- "Yes" --> CreateClass["Create Class instance"]
    CheckVTable -- "No" --> NextType
    CreateClass --> CreateVTables["Create VirtualTable instances"]
    CreateVTables --> CreateVMethods["Create VirtualMethod instances"]
    CreateVMethods --> NextType
    NextType --> LoopTypes
    LoopTypes -- "All processed" --> End["Display Class hierarchy"]
```

Sources: [HexRaysPyTools/core/classes.py:282-316](), [HexRaysPyTools/core/classes.py:435-467]()

## Key Components

### Class

The `Class` class represents a C++ class discovered in the binary and operates as the top-level container in the class hierarchy. It manages a collection of virtual tables and provides functions for creating, updating, and synchronizing with IDA's local types database.

Key attributes and methods:
- `name`: The class name (structure name in IDA)
- `ordinal`: The type ordinal in IDA's local types
- `vtables`: Dictionary of virtual tables, with offsets as keys
- `create_class()`: Static method that analyzes a type ordinal to create a Class instance
- `update_from_local_types()`: Refreshes the class from IDA's local types database
- `update_local_type()`: Applies changes back to IDA's local types database

Sources: [HexRaysPyTools/core/classes.py:282-398]()

### VirtualTable

The `VirtualTable` class represents a virtual function table found within a class structure. Each virtual table contains a set of virtual functions and is linked to the parent class.

Key attributes and methods:
- `ordinal`: The ordinal in IDA's local types
- `tinfo`: Type information for the virtual table
- `class_`: Reference to the parent Class object(s)
- `virtual_functions`: List of VirtualMethod objects
- `update()`: Updates the virtual table from IDA's local types
- `update_local_type()`: Applies changes back to IDA's local types
- `set_first_argument_type()`: Sets the this-pointer type for all virtual functions

Sources: [HexRaysPyTools/core/classes.py:164-279]()

### VirtualMethod

The `VirtualMethod` class represents a single virtual function within a virtual table. It tracks the function's name, type, and addresses where it's implemented.

Key attributes and methods:
- `tinfo`: Type information for the function
- `name`: Function name
- `parents`: List of parent VirtualTable objects
- `ra_addresses`: List of relative addresses where the function is implemented
- `commit()`: Applies name and type changes to the IDA database
- `open_function()`: Opens the function in IDA's decompiler view
- `set_first_argument_type()`: Sets the this-pointer type for the function

Sources: [HexRaysPyTools/core/classes.py:13-162]()

## Class Reconstruction Workflow

```mermaid
sequenceDiagram
    participant User
    participant ClassViewer as "Class Viewer"
    participant Scanner as "Class Scanner"
    participant IDA as "IDA Database"
    
    User->>ClassViewer: Open Classes View
    ClassViewer->>Scanner: Initialize class scanner
    Scanner->>IDA: Query all local types
    loop For each structure type
        Scanner->>IDA: Get type information
        Scanner->>Scanner: Check for vtable pointers
        alt Has vtable pointers
            Scanner->>Scanner: Create Class instance
            Scanner->>Scanner: Create VirtualTable instances
            Scanner->>Scanner: Create VirtualMethod instances
        end
    end
    Scanner->>ClassViewer: Return class hierarchy
    ClassViewer->>User: Display class tree
    
    User->>ClassViewer: Edit class/method name or type
    ClassViewer->>Scanner: Mark item as modified
    
    User->>ClassViewer: Commit changes
    ClassViewer->>Scanner: Update local types
    Scanner->>IDA: Apply changes to database
    
    User->>ClassViewer: Double-click on virtual function
    ClassViewer->>Scanner: Open function
    Scanner->>IDA: Navigate to function implementation
```

Sources: [HexRaysPyTools/core/classes.py:435-587]()

## Integration with IDA Pro

The class reconstruction system integrates with IDA Pro through several key interfaces:

1. **Local Types Database**: The system reads and writes to IDA's local types database to discover class structures and update them when modifications are made.

2. **Function Navigation**: When a user selects a virtual function, the system uses IDA's API to navigate to the function's implementation in the disassembly or decompiler view.

3. **Type Information**: The system leverages IDA's type information system (`tinfo_t`) to manage and manipulate type definitions.

4. **Name Management**: The system can rename functions in the database when virtual function names are modified.

Sources: [HexRaysPyTools/core/classes.py:146-156](), [HexRaysPyTools/core/classes.py:335-341]()

## User Interface

The Class Viewer interface presents a hierarchical tree view of discovered classes:

1. **Top Level**: Class names
2. **Second Level**: Virtual tables within each class
3. **Third Level**: Virtual functions within each virtual table

The interface provides several features:

- **Visual Indicators**: Modified items appear in italic font to indicate pending changes
- **Inline Editing**: Class names, virtual table names, and function declarations can be edited directly
- **Context Menu**: Right-clicking provides options to set the first argument type, refresh the view, commit changes, or roll back changes
- **Filtering**: Classes can be filtered by name or by the existence of functions matching a regular expression pattern
- **Navigation**: Double-clicking on a virtual function navigates to its implementation

Sources: [HexRaysPyTools/core/classes.py:434-614](), [readme.md:220-236]()

## Class Reconstruction Example

Here's a simplified example of how class reconstruction works in practice:

1. The user opens the Class Viewer (View → Open Subview → Classes)
2. HexRaysPyTools scans all types in IDA's local types database
3. For each structure that contains pointers to virtual tables, a Class object is created
4. The Class Viewer displays a hierarchical view of all discovered classes
5. The user can edit class names, function names, and function declarations
6. Changes can be committed to update the IDA database or rolled back to discard changes
7. The user can navigate to virtual function implementations by double-clicking on them

## Best Practices

1. **Rename Functions First**: It's recommended to rename virtual functions before debugging, as IDA can sometimes change default names, making it harder to track virtual tables.

2. **Commit Changes Frequently**: After making a set of related changes, commit them to keep the IDA database synchronized with your understanding of the code.

3. **Use Set First Argument Type**: This feature automatically sets the "this" pointer type for all virtual functions, improving type propagation in the decompiler.

4. **Use Filtering**: When working with large codebases, use filtering to focus on specific classes or functions.

Sources: [readme.md:227-236]()

## Related Systems

The Class Reconstruction system works closely with other HexRaysPyTools subsystems:

- **Structure Reconstruction**: Classes are specialized structures, and the class reconstruction system builds on the structure reconstruction capabilities.
- **Virtual Table Analysis**: The detection and processing of virtual tables is a core part of class reconstruction.
- **Type Library Integration**: The system can import types from IDA's type libraries to improve class reconstruction.

For more information on these related systems, see [Structure Reconstruction](#3), [Virtual Tables](#4.1), and [Type Library Integration](#7.1).

---

