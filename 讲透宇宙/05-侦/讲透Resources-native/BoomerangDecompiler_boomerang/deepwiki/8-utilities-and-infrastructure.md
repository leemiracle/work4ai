<!-- source: DeepWiki mcp.deepwiki.com · repo BoomerangDecompiler/boomerang · page 8 Utilities and Infrastructure · fetched 2026-11-16 -->

# Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang/util/Address.cpp](src/boomerang/util/Address.cpp)
- [src/boomerang/util/Address.h](src/boomerang/util/Address.h)
- [src/boomerang/util/ByteUtil.cpp](src/boomerang/util/ByteUtil.cpp)
- [src/boomerang/util/ByteUtil.h](src/boomerang/util/ByteUtil.h)
- [src/boomerang/util/Util.cpp](src/boomerang/util/Util.cpp)
- [src/boomerang/util/Util.h](src/boomerang/util/Util.h)

</details>



The **Utilities and Infrastructure** module provides foundational shared code, data structures, low-level abstractions, endianness conversion routines, address representations, logging facilities, and visualization graph writers used across all layers of the Boomerang decompiler. 

For detailed technical references, refer to the child pages:
- [Core Utilities: Address, Bytes, Intervals](#8.1)
- [IR Collections and Logging](#8.2)

---

## 8.1 Core Utilities: Address, Bytes, and Intervals

The core utility layer establishes fundamental types for handling source and host memory addresses, endianness normalization, bit manipulation, and interval containers. 

The `Address` class [src/boomerang/util/Address.h:25-127]() represents machine-independent source code addresses, supporting arithmetic operations, source bit-width configuration (`Address::setSourceBits`) [src/boomerang/util/Address.h:44](), and zero/invalid sentinels [src/boomerang/util/Address.h:31-32](). In parallel, `HostAddress` [src/boomerang/util/Address.h:130-200]() handles host-specific memory pointers for emulation and binary loading.

Byte-level manipulation and endianness corrections are centralized in `ByteUtil.h` [src/boomerang/util/ByteUtil.h:20-118](), providing `Endian` enums (`Little`, `Big`) [src/boomerang/util/ByteUtil.h:20-25](), endianness swapping functions (`swapEndian`, `normEndian`) [src/boomerang/util/ByteUtil.h:41-73](), and safe memory read/write routines (`readDWord`, `writeDWord`) [src/boomerang/util/ByteUtil.h:77-87](). General helper functions in `Util` namespace handle string escaping (`escapeStr`) [src/boomerang/util/Util.h:34](), container searches, and stack offset extraction (`getStackOffset`, `getStackRegisterIndex`) [src/boomerang/util/Util.h:90-97]().

For detailed implementations of interval maps, sets, and helper test suites, see [Core Utilities: Address, Bytes, Intervals](#8.1).

```mermaid
graph TD
    A["Address"] -->|Manages| B["SourceAddress32Or64"]
    C["HostAddress"] -->|Wraps| D["VoidPointer"]
    E["ByteUtil"] -->|Provides| F["EndianHandling"]
    E -->|Provides| G["BitMasksAndSignExtension"]
    H["UtilNamespace"] -->|Provides| I["StackOffsetHelpers"]
    H -->|Provides| J["StringEscaping"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 8.1: Core Utilities Component Mapping*

**Sources:**
- `src/boomerang/util/Address.h` [src/boomerang/util/Address.h:25-200]()
- `src/boomerang/util/Address.cpp` [src/boomerang/util/Address.cpp:17-92]()
- `src/boomerang/util/Util.h` [src/boomerang/util/Util.h:27-98]()
- `src/boomerang/util/Util.cpp` [src/boomerang/util/Util.cpp:24-112]()
- `src/boomerang/util/ByteUtil.h` [src/boomerang/util/ByteUtil.h:20-118]()
- `src/boomerang/util/ByteUtil.cpp` [src/boomerang/util/ByteUtil.cpp:15-103]()

---

## 8.2 IR Collections, Logging, and Visualization

Boomerang relies on specialized collections tailored for intermediate representation (IR) elements, expressions, and statements, as well as robust logging and graph export facilities. 

Specialized container classes manage sets of locations, statements, and assignments (`LocationSet`, `StatementList`, `StatementSet`, `AssignSet`), enabling efficient dataflow tracking and graph analyses like `ConnectionGraph`. 

For diagnostics and debugging, the logging subsystem (`Log`, `SeparateLogger`) routes diagnostic output across various verbosity levels and subsystems. Furthermore, visualization writers enable exporting expressions (`Exp`), control flow graphs (`CFG`), and dataflow graphs (`DFG`) into Graphviz `.dot` format for graphical inspection and debugging.

For detailed container structures, algorithms, and logging configurations, see [IR Collections and Logging](#8.2).

```mermaid
graph TD
    subgraph "LoggingAndDebug"
        L["Log"] --> SL["SeparateLogger"]
    end
    subgraph "Collections"
        LS["LocationSet"] --> SLst["StatementList"]
        SLst --> AS["AssignSet"]
    end
    subgraph "GraphWriters"
        CFGW["CFGDotWriter"] --> Dot["DotGraphFile"]
        DFGW["DFGDotWriter"] --> Dot
        ExpW["ExpDotWriter"] --> Dot
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 8.2: IR Collections and Logging Subsystem Mapping*

**Sources:**
- `src/boomerang/util/Address.h` [src/boomerang/util/Address.h:1-203]()
- `src/boomerang/util/Util.h` [src/boomerang/util/Util.h:1-98]()

---

