<!-- source: DeepWiki mcp.deepwiki.com · repo macmade/dyld_cache_extract · extra page Load Command Catalog · fetched 2026-11-16 -->

# Load Command Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DCE/include/DCE/MachO/Commands/DyLibCommand.hpp](DCE/include/DCE/MachO/Commands/DyLibCommand.hpp)
- [DCE/include/DCE/MachO/Commands/DyldInfoCommand.hpp](DCE/include/DCE/MachO/Commands/DyldInfoCommand.hpp)
- [DCE/include/DCE/MachO/Commands/SegmentCommand.hpp](DCE/include/DCE/MachO/Commands/SegmentCommand.hpp)
- [DCE/include/DCE/MachO/Commands/SegmentCommand64.hpp](DCE/include/DCE/MachO/Commands/SegmentCommand64.hpp)
- [DCE/include/DCE/MachO/Commands/SymTabCommand.hpp](DCE/include/DCE/MachO/Commands/SymTabCommand.hpp)
- [DCE/include/DCE/MachO/Commands/UUIDCommand.hpp](DCE/include/DCE/MachO/Commands/UUIDCommand.hpp)
- [DCE/include/DCE/MachO/Commands/VersionMinCommand.hpp](DCE/include/DCE/MachO/Commands/VersionMinCommand.hpp)
- [DCE/source/MachO/Commands/SymTabCommand.cpp](DCE/source/MachO/Commands/SymTabCommand.cpp)
- [DCE/source/MachO/Commands/ThreadCommand.cpp](DCE/source/MachO/Commands/ThreadCommand.cpp)

</details>



## Purpose and Scope

The `MachO::Commands` subsystem is responsible for parsing, storing, and exposing the data structures associated with individual Mach-O load commands (`LC_*`) encountered within Mach-O headers. Located within `DCE Core Library`, each load command is modeled as a dedicated C++ class inheriting from the abstract base class `LoadCommand` and employing the `XS::PIMPL::Object` pattern for ABI stability and encapsulation.

Sources: `[DCE/include/DCE/MachO/Commands/SegmentCommand.hpp:38-44]`, `[DCE/include/DCE/MachO/Commands/SymTabCommand.hpp:38-44]()`

---

## Load Command Architecture and Class Hierarchy

Every command class extends `LoadCommand` and implements the virtual method `Read( const Header & header, BinaryStream & stream )` to parse its specific payload from a binary stream. Private members are sequestered inside a nested `IMPL` structure managed via `XS::PIMPL::Object`.

```mermaid
classDiagram
    direction TB
    class LoadCommand {
        <<abstract>>
        +Read(const Header & header, BinaryStream & stream)*
        +GetCommand() uint32_t*
        +GetCommandSize() uint32_t*
    }
    class SegmentCommand {
        +GetName() string
        +GetVMAddress() uint32_t
        +GetVMSize() uint32_t
        +GetFileOffset() uint32_t
        +GetFileSize() uint32_t
    }
    class SegmentCommand64 {
        +GetName() string
        +GetVMAddress() uint64_t
        +GetVMSize() uint64_t
        +GetFileOffset() uint64_t
        +GetFileSize() uint64_t
    }
    class SymTabCommand {
        +GetSymbolsOffset() uint32_t
        +GetSymbolsCount() uint32_t
        +GetStringsOffset() uint32_t
        +GetStringsSize() uint32_t
    }
    class DyLibCommand {
        <<class>>
    }
    class DyldInfoCommand {
        <<class>>
    }
    class UUIDCommand {
        <<class>>
    }
    class VersionMinCommand {
        <<class>>
    }
    class ThreadCommand {
        <<class>>
    }

    LoadCommand <|-- SegmentCommand : "inherits"
    LoadCommand <|-- SegmentCommand64 : "inherits"
    LoadCommand <|-- SymTabCommand : "inherits"
    LoadCommand <|-- DyLibCommand : "inherits"
    LoadCommand <|-- DyldInfoCommand : "inherits"
    LoadCommand <|-- UUIDCommand : "inherits"
    LoadCommand <|-- VersionMinCommand : "inherits"
    LoadCommand <|-- ThreadCommand : "inherits"
```

Sources: `[DCE/include/DCE/MachO/Commands/SegmentCommand.hpp:44-64]`, `[DCE/include/DCE/MachO/Commands/SegmentCommand64.hpp:44-64]`, `[DCE/include/DCE/MachO/Commands/SymTabCommand.hpp:44-58]`, `[DCE/include/DCE/MachO/Commands/DyLibCommand.hpp:44-49]`, `[DCE/include/DCE/MachO/Commands/DyldInfoCommand.hpp:44-50]`, `[DCE/include/DCE/MachO/Commands/UUIDCommand.hpp:44-50]`, `[DCE/include/DCE/MachO/Commands/VersionMinCommand.hpp:44-50]`, `[DCE/source/MachO/Commands/ThreadCommand.cpp:40-47]()`

---

## Segment Commands (`SegmentCommand` & `SegmentCommand64`)

Segment commands represent regions of virtual memory mapped from the Mach-O file. 

*   `SegmentCommand`: Handles 32-bit segment commands (`LC_SEGMENT`), exposing 32-bit virtual memory addresses (`uint32_t`) and file offsets `[DCE/include/DCE/MachO/Commands/SegmentCommand.hpp:44-64]()`.
*   `SegmentCommand64`: Handles 64-bit segment commands (`LC_SEGMENT_64`), exposing 64-bit virtual memory addresses (`uint64_t`) and file sizes `[DCE/include/DCE/MachO/Commands/SegmentCommand64.hpp:44-64]()`.

Both classes expose the segment name (`GetName`), virtual address bounds (`GetVMAddress`, `GetVMSize`), file mapping locations (`GetFileOffset`, `GetFileSize`), memory protection flags (`GetMaxProt`, `GetInitProt`), section counts (`GetSectionsCount`), and segment flags (`GetFlags`).

Sources: `[DCE/include/DCE/MachO/Commands/SegmentCommand.hpp:44-64]`, `[DCE/include/DCE/MachO/Commands/SegmentCommand64.hpp:44-64]()`

---

## Symbol Table Command (`SymTabCommand`)

The `SymTabCommand` class encapsulates the `LC_SYMTAB` load command, pointing to the image's symbol table and string table.

### Parsing Logic and Data Flow

```mermaid
sequenceDiagram
    participant BinaryStream as BinaryStream
    participant SymTabCommand as SymTabCommand
    participant IMPL as XS::PIMPL::Object::IMPL

    BinaryStream->>SymTabCommand: Read(header, stream)
    SymTabCommand->>BinaryStream: ReadUnsignedInteger() [_command]
    SymTabCommand->>BinaryStream: ReadUnsignedInteger() [_commandSize]
    SymTabCommand->>BinaryStream: ReadUnsignedInteger() [_symbolsOffset]
    SymTabCommand->>BinaryStream: ReadUnsignedInteger() [_symbolsCount]
    SymTabCommand->>BinaryStream: ReadUnsignedInteger() [_stringsOffset]
    SymTabCommand->>BinaryStream: ReadUnsignedInteger() [_stringsSize]
    SymTabCommand->>BinaryStream: SeekG(_commandSize - 24, cur)
    SymTabCommand->>IMPL: Store values
```

Sources: `[DCE/include/DCE/MachO/Commands/SymTabCommand.hpp:44-58]`, `[DCE/source/MachO/Commands/SymTabCommand.cpp:69-93]()`

---

## Additional Load Command Subclasses

The catalog also provides lightweight or placeholder implementations for other essential command types:

| Class Name | Header Path | Role / Associated Mach-O Command |
| :--- | :--- | :--- |
| `DyLibCommand` | `[DCE/include/DCE/MachO/Commands/DyLibCommand.hpp:31-54]()` | Represents dynamic library dependency commands (`LC_LOAD_DYLIB`, `LC_ID_DYLIB`, etc.). |
| `DyldInfoCommand` | `[DCE/include/DCE/MachO/Commands/DyldInfoCommand.hpp:31-54]()` | Represents dynamic linker information (`LC_DYLD_INFO`, `LC_DYLD_INFO_ONLY`). |
| `UUIDCommand` | `[DCE/include/DCE/MachO/Commands/UUIDCommand.hpp:31-54]()` | Represents the 128-bit unique identifier command (`LC_UUID`). |
| `VersionMinCommand` | `[DCE/include/DCE/MachO/Commands/VersionMinCommand.hpp:31-54]()` | Represents minimum OS version requirements (`LC_VERSION_MIN_MACOSX`, etc.). |
| `ThreadCommand` | `[DCE/source/MachO/Commands/ThreadCommand.cpp:30-71]()` | Represents thread and execution state commands (`LC_THREAD`, `LC_UNIXTHREAD`). |

Sources: `[DCE/include/DCE/MachO/Commands/DyLibCommand.hpp:31-54]`, `[DCE/include/DCE/MachO/Commands/DyldInfoCommand.hpp:31-54]`, `[DCE/include/DCE/MachO/Commands/UUIDCommand.hpp:31-54]`, `[DCE/include/DCE/MachO/Commands/VersionMinCommand.hpp:31-54]`, `[DCE/source/MachO/Commands/ThreadCommand.cpp:30-71]()`

---

