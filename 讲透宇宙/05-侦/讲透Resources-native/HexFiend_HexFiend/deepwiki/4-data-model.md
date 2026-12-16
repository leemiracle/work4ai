<!-- source: DeepWiki mcp.deepwiki.com · repo HexFiend/HexFiend · page 4 Data Model · fetched 2026-11-16 -->

# Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [framework/sources/HFByteArray.h](framework/sources/HFByteArray.h)
- [framework/sources/HFByteArray.m](framework/sources/HFByteArray.m)
- [framework/sources/HFByteArray_FindReplace.m](framework/sources/HFByteArray_FindReplace.m)
- [framework/sources/HFByteArray_Internal.h](framework/sources/HFByteArray_Internal.h)
- [framework/sources/HFFunctions.h](framework/sources/HFFunctions.h)
- [framework/sources/HFFunctions.m](framework/sources/HFFunctions.m)
- [framework/sources/HFRepresenterHexTextView.h](framework/sources/HFRepresenterHexTextView.h)
- [framework/sources/HFRepresenterHexTextView.m](framework/sources/HFRepresenterHexTextView.m)
- [framework/sources/HexFiend.h](framework/sources/HexFiend.h)

</details>



Hex Fiend's data model provides an efficient foundation for working with arbitrary-sized binary data. The model enables editing large files without loading them entirely into memory, supporting operations like insertions, deletions, and searches.

For information about how the data model interacts with the UI components, see [Core UI Framework](#2).

## Core Components

The data model consists of these primary components:

```mermaid
flowchart TD
    subgraph "Data Model Components"
        direction TB
        HFByteArray["HFByteArray"] --- HFByteSlice["HFByteSlice"]
        HFByteArray --- HFRangeUtils["Range Utilities (HFRange, HFRangeWrapper, HFRangeSet)"]
        HFByteArray --- HFFileReference["HFFileReference"]
        HFByteArray --- HFByteArrayEditScript["HFByteArrayEditScript"]
    end
```

Sources: [framework/sources/HexFiend.h:42-47](), [framework/sources/HFByteArray.h:34-37]()

### HFByteArray

`HFByteArray` is the principal model class that represents a mutable, resizable array of bytes with a 64-bit length. As an abstract class, it defines an interface that subclasses implement with different storage strategies.

```mermaid
classDiagram
    class HFByteArray {
        <<abstract>>
        -changeLockCounter: NSUInteger
        -changeGenerationCount: NSUInteger
        +length() unsigned long long
        +copyBytes(unsigned char* dst, HFRange range) void
        +insertByteSlice(HFByteSlice* slice, HFRange range) void
        +byteSlices() NSArray*
        +subarrayWithRange(HFRange range) HFByteArray*
        +incrementChangeLockCounter() void
        +decrementChangeLockCounter() void
        +changesAreLocked() BOOL
        +changeGenerationCount() NSUInteger
    }
    
    class HFBTreeByteArray {
        -treeImplementation
    }
    
    class HFAttributedByteArray {
        -byteRangeAttributeArray
    }
    
    HFByteArray <|-- HFBTreeByteArray
    HFByteArray <|-- HFAttributedByteArray
```

Sources: [framework/sources/HFByteArray.h:38-42](), [framework/sources/HFByteArray.h:59-94]()

Key methods in `HFByteArray` include:

#### Data Access
- `length` - Returns the total byte count
- `copyBytes:range:` - Copies bytes to a buffer
- `byteSlices` - Returns the underlying byte slices

#### Modification
- `insertByteSlice:inRange:` - Inserts or replaces bytes
- `deleteBytesInRange:` - Removes bytes
- `subarrayWithRange:` - Creates a new byte array from a range

#### Locking and Change Tracking
- `incrementChangeLockCounter` - Prevents modifications
- `decrementChangeLockCounter` - Allows modifications again
- `changeGenerationCount` - Returns the modification counter

Sources: [framework/sources/HFByteArray.h:59-121]()

### HFByteSlice

`HFByteSlice` represents an immutable array of bytes. Different subclasses source data from different storage types:

```mermaid
classDiagram
    class HFByteSlice {
        <<abstract>>
        +length() unsigned long long
        +copyBytes(unsigned char* dst, HFRange range) void
    }
    
    class HFFileByteSlice {
        -fileReference: HFFileReference*
        -range: HFRange
    }
    
    class HFFullMemoryByteSlice {
        -data: NSData*
    }
    
    class HFSharedMemoryByteSlice {
        -sharedMemory
    }
    
    HFByteSlice <|-- HFFileByteSlice
    HFByteSlice <|-- HFFullMemoryByteSlice
    HFByteSlice <|-- HFSharedMemoryByteSlice
```

Sources: [framework/sources/HexFiend.h:80-87]()

### Composition Relationship

An `HFByteArray` is composed of multiple `HFByteSlice` objects, which allows efficient representation of data from different sources.

```mermaid
flowchart TD
    subgraph "HFByteArray Structure"
        direction LR
        array["HFByteArray"] --- slice1["HFFileByteSlice"]
        array --- slice2["HFFullMemoryByteSlice"]
        array --- slice3["HFFileByteSlice"]
        array --- slice4["HFFullMemoryByteSlice"]
    end
    
    file1["File Data"] --- slice1
    memory1["Memory Data"] --- slice2
    file2["File Data"] --- slice3
    memory2["Memory Data"] --- slice4
```

Sources: [framework/sources/HFByteArray.h:71-77](), [framework/sources/HFByteArray.m:45-59]()

## Range Utilities

Hex Fiend defines several types and utilities for working with byte ranges.

### HFRange

`HFRange` is a structure similar to `NSRange` but using 64-bit integers:

```c
typedef struct _HFRange {
    unsigned long long location;
    unsigned long long length;
} HFRange;
```

Sources: [framework/sources/HFFunctions.h:15-19]()

### Range Operations

Hex Fiend provides numerous functions for manipulating ranges:

```mermaid
flowchart LR
    subgraph "Range Utility Functions"
        direction TB
        make["HFRangeMake(loc, len)"] --> equals["HFRangeEqualsRange(a, b)"]
        equals --> max["HFMaxRange(a)"]
        max --> loc["HFLocationInRange(loc, range)"]
        loc --> sub["HFRangeIsSubrangeOfRange(needle, haystack)"]
        sub --> intersects["HFIntersectsRange(a, b)"]
        intersects --> union["HFUnionRange(a, b)"]
        union --> intersection["HFIntersectionRange(a, b)"]
    end
```

Sources: [framework/sources/HFFunctions.h:17-291]()

### HFRangeWrapper and HFRangeSet

For working with ranges as objects, Hex Fiend provides:

```mermaid
classDiagram
    class HFRangeWrapper {
        +HFRange range
        +HFRange() HFRange
        +withRange(HFRange range) HFRangeWrapper*
        +withRanges(const HFRange* ranges, NSUInteger count) NSArray*
        +organizeAndMergeRanges(NSArray* inputRanges) NSArray*
    }
    
    class HFRangeSet {
        -CFMutableArrayRef array
        +addRange(HFRange range) void
        +removeRange(HFRange range) void
        +clipToRange(HFRange range) void
        +containsAllRange(HFRange range) BOOL
        +overlapsAnyRange(HFRange range) BOOL
        +spanningRange() HFRange
    }
```

Sources: [framework/sources/HFFunctions.h:474-547]()

## Search Algorithms

Hex Fiend implements multiple search algorithms for finding patterns in the data:

```mermaid
flowchart TD
    subgraph "Search Algorithm Selection"
        start["indexOfBytesEqualToBytes:inRange:searchingForwards:trackingProgress:"]
        
        caseCheck{"Case-insensitive?"}
        lengthCheck{"Pattern length?"}
        
        naive["_byteSearchNaive: Byte-by-byte comparison"]
        boyer["_byteSearchBoyerMoore: Efficient pattern matching"]
        rolling["_byteSearchRollingHash: For very large patterns"]
        single["_byteSearchSingle: Optimized for single byte"]
        
        start --> caseCheck
        caseCheck -- "Yes" --> naive
        caseCheck -- "No" --> lengthCheck
        lengthCheck -- "1 byte" --> single
        lengthCheck -- "≤ 1MB" --> boyer
        lengthCheck -- "> 1MB" --> rolling
    end
```

Sources: [framework/sources/HFByteArray.m:131-151](), [framework/sources/HFByteArray_FindReplace.m:17-535]()

The search algorithm is selected based on:
- Whether case-insensitive search is enabled
- The length of the search pattern
- Memory efficiency considerations

The Boyer-Moore algorithm (for patterns ≤ 1MB) creates jump tables to skip unnecessary comparisons, while the rolling hash algorithm (for patterns > 1MB) uses a hash function to efficiently compare pattern candidates.

Sources: [framework/sources/HFByteArray_FindReplace.m:143-309](), [framework/sources/HFByteArray_FindReplace.m:434-535]()

## Change Management

`HFByteArray` includes mechanisms for preventing modifications and tracking changes:

```mermaid
stateDiagram-v2
    subgraph "HFByteArray Change Management"
        [*] --> Unlocked
        
        state Unlocked {
            [*] --> Gen1["Generation 1"]
            Gen1 --> Gen2["Generation 2"] : Modification
            Gen2 --> Gen3["Generation 3"] : Modification
        }
        
        Unlocked --> Locked : incrementChangeLockCounter
        Locked --> Unlocked : decrementChangeLockCounter
        
        state Locked {
            [*] --> LockedState["Modification Attempts Raise Exception"]
        }
    end
```

Sources: [framework/sources/HFByteArray.m:201-232]()

### Generation Count

The generation count is incremented whenever the byte array changes:
1. It starts at 0
2. `incrementGenerationOrRaiseIfLockedForSelector:` increments it during modification
3. External objects can check `changeGenerationCount` to detect changes
4. If locked, modification attempts raise an exception

Sources: [framework/sources/HFByteArray.h:114-121](), [framework/sources/HFByteArray.m:225-232]()

## File I/O

The `HFByteArray(HFFileWriting)` category provides methods for interacting with files:

```mermaid
flowchart TB
    subgraph "File I/O Process"
        write["writeToFile:trackingProgress:error:"]
        ranges["rangesOfFileModifiedIfSavedToFile:"]
        clear["clearDependenciesOnRanges:inFile:hint:"]
        
        write --> ranges
        ranges --> fileOps["File System Operations"]
        fileOps --> result["Result (Success/Failure)"]
        
        clear --> deps["Update Internal Dependencies"]
    end
```

Sources: [framework/sources/HFByteArray.h:142-167]()

The file I/O system efficiently handles:
- Writing to files that may also be sources for byte slices
- Determining which ranges would be modified by a save operation
- Breaking dependencies on file ranges to support operations like saving

## Implementation Details

### Insertion and Modification

When bytes are inserted or modified, `HFByteArray` manages the underlying byte slices efficiently:

```mermaid
sequenceDiagram
    participant Client
    participant ByteArray as HFByteArray
    participant ByteSlice as HFByteSlice
    
    Client->>ByteArray: insertByteSlice:inRange:
    ByteArray->>ByteArray: incrementGenerationOrRaiseIfLockedForSelector:
    ByteArray->>ByteArray: Update internal structure
    ByteArray-->>Client: Done
    
    Client->>ByteArray: deleteBytesInRange:
    ByteArray->>ByteArray: Insert empty slice to replace range
    ByteArray-->>Client: Done
```

Sources: [framework/sources/HFByteArray.m:84-107]()

### Data Access

`HFByteArray` provides methods to efficiently access the underlying data:

```mermaid
sequenceDiagram
    participant Client
    participant ByteArray as HFByteArray
    participant ByteSlice as HFByteSlice
    
    Client->>ByteArray: copyBytes:range:
    loop For each slice containing part of the range
        ByteArray->>ByteSlice: copyBytes:range:
        ByteSlice-->>ByteArray: Copied bytes
    end
    ByteArray-->>Client: Complete buffer
```

Sources: [framework/sources/HFByteArray.h:62-64]()

## Integration with MVC Architecture

The data model integrates with the rest of Hex Fiend's MVC architecture:

```mermaid
flowchart TD
    subgraph "MVC Integration"
        direction TB
        
        subgraph Model["Model Layer"]
            HFByteArray["HFByteArray"]
            HFByteSlice["HFByteSlice"]
        end
        
        subgraph Controller["Controller Layer"]
            HFController["HFController"]
        end
        
        subgraph View["View Layer"]
            HFRepresenters["HFRepresenter System"]
        end
        
        HFController --> HFByteArray
        HFController --> HFRepresenters
    end
```

Sources: [System architecture diagrams in context]

## Summary

Hex Fiend's data model provides a flexible, efficient foundation for binary data manipulation:

- `HFByteArray` provides a consistent interface for byte manipulation
- `HFByteSlice` enables efficient data storage from multiple sources
- Range utilities offer powerful operations for working with byte ranges
- Multiple search algorithms efficiently find patterns in the data
- Change management features track modifications and prevent concurrent changes
- File I/O capabilities allow efficient reading and writing of large files

This design allows Hex Fiend to efficiently handle files of any size while providing a consistent interface to the application.

---

