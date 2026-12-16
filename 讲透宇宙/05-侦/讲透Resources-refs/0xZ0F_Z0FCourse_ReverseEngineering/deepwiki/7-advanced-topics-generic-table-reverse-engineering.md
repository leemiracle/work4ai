<!-- source: DeepWiki mcp.deepwiki.com · repo 0xZ0F/Z0FCourse_ReverseEngineering · page 7 Advanced Topics: Generic Table Reverse Engineering · fetched 2026-11-16 -->

# Advanced Topics: Generic Table Reverse Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter 8 - Generic Table/8.00 GenericTable.md](Chapter 8 - Generic Table/8.00 GenericTable.md)
- [Chapter 8 - Generic Table/8.01 InitializeTable.md](Chapter 8 - Generic Table/8.01 InitializeTable.md)
- [Chapter 8 - Generic Table/8.02 NumberGenericTableElements.md](Chapter 8 - Generic Table/8.02 NumberGenericTableElements.md)
- [Chapter 8 - Generic Table/8.03 IsGenericTableEmpty.md](Chapter 8 - Generic Table/8.03 IsGenericTableEmpty.md)
- [Chapter 8 - Generic Table/8.04 GetElement.md](Chapter 8 - Generic Table/8.04 GetElement.md)
- [TableOfContents.md](TableOfContents.md)

</details>



## Purpose and Scope

This document provides a technical deep dive into the reverse engineering of Generic Table functions from ntdll.dll in Windows. Generic Tables are optimized data structures used internally by Windows that implement efficient lookup capabilities. This page covers the structure of Generic Tables and the analysis of key functions that manipulate them, demonstrating advanced reverse engineering techniques on real Windows system components.

For information about basic DLL reverse engineering concepts, see [DLL Reverse Engineering](#5). For Windows internals fundamentals, see [Windows Internals](#6).

## Generic Table Structure

Through reverse engineering several Generic Table functions, we've uncovered the structure of a Generic Table. The table is optimized for efficient element lookup and utilizes a linked list implementation internally.

```mermaid
classDiagram
    class "RTL_GENERIC_TABLE" {
        QWORD IsTableEmpty
        LIST_ENTRY* TableRoot
        LIST_ENTRY* InsertOrderList
        LIST_ENTRY* LastElementFound
        ULONG LastIndexFound
        ULONG NumberOfElements
        COMPARE_ROUTINE* CompareRoutine
        ALLOCATE_ROUTINE* AllocateRoutine
        FREE_ROUTINE* FreeRoutine
    }

    class "LIST_ENTRY" {
        LIST_ENTRY* Flink
        LIST_ENTRY* Blink
        BYTE[] ElementData
    }

    "RTL_GENERIC_TABLE" --> "LIST_ENTRY" : Contains
```

Sources: [Chapter 8 - Generic Table/8.01 InitializeTable.md:26-82](), [Chapter 8 - Generic Table/8.02 NumberGenericTableElements.md:4-30](), [Chapter 8 - Generic Table/8.03 IsGenericTableEmpty.md:6-35]()

The structure members have been identified through reverse engineering:

| Offset | Size | Name | Description |
|--------|------|------|-------------|
| 0x00 | 8 | IsTableEmpty | Non-zero when table has elements |
| 0x08 | 8 | TableRoot | Root of the linked list structure |
| 0x10 | 8 | InsertOrderList | Linked list entry pointer |
| 0x18 | 8 | LastElementFound | Pointer to last retrieved element |
| 0x20 | 4 | LastIndexFound | Index of last retrieved element |
| 0x24 | 4 | NumberOfElements | Total element count in the table |
| 0x28 | 8 | CompareRoutine | Function pointer for comparing elements |
| 0x30 | 8 | AllocateRoutine | Function pointer for allocating memory |
| 0x38 | 8 | FreeRoutine | Function pointer for freeing memory |

Sources: [Chapter 8 - Generic Table/8.01 InitializeTable.md:80-93](), [Chapter 8 - Generic Table/8.02 NumberGenericTableElements.md:16-29](), [Chapter 8 - Generic Table/8.03 IsGenericTableEmpty.md:23-35](), [Chapter 8 - Generic Table/8.04 GetElement.md:366-380]()

## Core Generic Table Functions

We've reverse engineered several key functions that operate on Generic Tables. These functions form a complete API for working with the data structure.

```mermaid
flowchart TD
    subgraph "Generic Table Function Relationships"
        Init["RtlInitializeGenericTable"] --> IsEmpty["RtlIsGenericTableEmpty"]
        Init --> Count["RtlNumberGenericTableElements"]
        Init --> GetElement["RtlGetElementGenericTable"]
        
        Count --> GetElement
        IsEmpty --> GetElement
        
        GetElement --> Element["Element Access"]
    end
```

Sources: [Chapter 8 - Generic Table/8.00 GenericTable.md:2-14]()

### Initialization Function

`RtlInitializeGenericTable` initializes a Generic Table structure, setting up the linked list and storing function pointers for table operations.

Key operations performed:
- Zeroes out the IsTableEmpty flag
- Initializes linked list pointers to form an empty circular list
- Stores callback function pointers for memory allocation and comparison
- Sets element count to zero

Sources: [Chapter 8 - Generic Table/8.01 InitializeTable.md:1-95]()

### Element Count and Empty Check Functions

`RtlNumberGenericTableElements` and `RtlIsGenericTableEmpty` provide basic information about the table state:

- `RtlNumberGenericTableElements` directly returns the NumberOfElements member
- `RtlIsGenericTableEmpty` checks if the IsTableEmpty flag is zero

These simple functions reveal important structural information about the Generic Table.

Sources: [Chapter 8 - Generic Table/8.02 NumberGenericTableElements.md:1-30](), [Chapter 8 - Generic Table/8.03 IsGenericTableEmpty.md:1-36]()

### Element Retrieval Function

`RtlGetElementGenericTable` is the most complex function, implementing an optimized algorithm to retrieve elements by index.

```mermaid
flowchart TD
    Start["Start"] --> Validate["Validate Index"]
    Validate --> Check{"Is Index Valid?"}
    Check -->|"No"| Return0["Return NULL"]
    Check -->|"Yes"| CheckLastFound{"Index = Last Found?"}
    
    CheckLastFound -->|"Yes"| ReturnLast["Return Last Element"]
    CheckLastFound -->|"No"| CompareIndices{"Index < Last Found?"}
    
    CompareIndices -->|"Yes"| CheckHalfway{"Index <= LastFound/2?"}
    CompareIndices -->|"No"| CheckDistance{"Element Closer to\nLast Found or End?"}
    
    CheckHalfway -->|"Yes"| StartFromBeginning["Start from Beginning"]
    CheckHalfway -->|"No"| StartFromLast["Start from Last Found"]
    
    CheckDistance -->|"Closer to Last"| TraverseForward["Traverse Forward"]
    CheckDistance -->|"Closer to End"| TraverseBackward["Traverse Backward"]
    
    StartFromBeginning --> TraverseToIndex["Traverse to Requested Index"]
    StartFromLast --> TraverseToIndex
    TraverseForward --> TraverseToIndex
    TraverseBackward --> TraverseToIndex
    
    TraverseToIndex --> UpdateLast["Update Last Found"]
    UpdateLast --> ReturnElement["Return Element"]
    
    Return0 --> End["End"]
    ReturnLast --> End
    ReturnElement --> End
```

The function uses an intelligent algorithm to minimize traversal time:
1. Validates the requested index
2. Checks if the requested element is the last one found (for optimization)
3. Decides the most efficient traversal path:
   - From the beginning of the list
   - From the last found element
   - From the end of the list
4. Updates tracking variables for future lookups

Sources: [Chapter 8 - Generic Table/8.04 GetElement.md:1-367]()

## Generic Table Implementation Insights

The reverse engineering of these functions reveals several important design patterns in Windows internal data structures:

### Optimization Techniques

The Generic Table implementation uses several optimization techniques:

1. **Last Element Caching**: Maintains a pointer to the last accessed element to speed up sequential access
2. **Smart Traversal**: Calculates the most efficient path to reach an element (from beginning, end, or last found position)
3. **Circular Linked List**: Uses a circular linked list structure for efficient traversal in both directions

Sources: [Chapter 8 - Generic Table/8.04 GetElement.md:52-196]()

### Memory Layout

The element data begins at offset 0x10 from the element pointer, suggesting a header structure for list management:

```mermaid
classDiagram
    class "LIST_ENTRY Node" {
        LIST_ENTRY* Flink
        LIST_ENTRY* Blink
        ----------
        User Data...
    }
    
    note for "LIST_ENTRY Node" "Elements are returned with +0x10 offset\nto skip the linked list header"
```

This pattern is common in Windows internal structures where the system maintains linked list metadata that's hidden from the caller.

Sources: [Chapter 8 - Generic Table/8.04 GetElement.md:177-185](), [Chapter 8 - Generic Table/8.04 GetElement.md:368-380]()

## Practical Applications

Understanding the Generic Table implementation provides several benefits to reverse engineers:

1. **Signature Recognition**: The ability to identify Generic Table usage in other parts of the Windows kernel
2. **Vulnerability Research**: Understanding memory management patterns that might lead to potential issues
3. **Malware Analysis**: Ability to recognize when malware is hooking or manipulating these data structures
4. **Custom Tool Development**: Creating tools that can parse and manipulate Generic Tables for forensic analysis

Sources: [Chapter 8 - Generic Table/8.00 GenericTable.md:2-5]()

## Learning Through Reverse Engineering

The process of reverse engineering these functions demonstrates several important techniques:

1. Starting with simpler functions (`RtlIsGenericTableEmpty`, `RtlNumberGenericTableElements`) to gather initial understanding
2. Using function naming conventions to guide analysis
3. Building a mental model of the data structure that's refined as more functions are analyzed
4. Using optimization patterns to infer the intended usage of the data structure

Sources: [Chapter 8 - Generic Table/8.00 GenericTable.md:2-13](), [Chapter 8 - Generic Table/8.04 GetElement.md:1-4]()

## Summary

The Generic Table is a sophisticated data structure in Windows that provides efficient element storage and retrieval. By reverse engineering its key functions, we've uncovered:

1. The precise memory layout of the RTL_GENERIC_TABLE structure
2. The linked list implementation underlying the table
3. The optimization techniques used for efficient element access
4. The callback mechanism for custom memory management and element comparison

This knowledge enhances our understanding of Windows internals and provides valuable insights for system-level reverse engineering tasks.

---

