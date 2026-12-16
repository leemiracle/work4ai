<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/dncil · extra page Exception Handlers · fetched 2026-11-16 -->

# Exception Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dncil/cil/body/__init__.py](dncil/cil/body/__init__.py)
- [dncil/cil/exception.py](dncil/cil/exception.py)

</details>



The purpose and scope of this page is to detail how `dncil` parses and represents exception handler clauses associated with managed method bodies. This includes handling extra data sections, aligning to 4-byte boundaries, parsing tiny and fat exception handler formats, and representing individual clauses via the `ExceptionHandler` class.

## Overview of Exception Handler Parsing

Exception handlers are stored in extra data sections appended to a method body, indicated by the `MoreSects` flag in the method body flags (`CilMethodBodyFlags`) [dncil/cil/body/__init__.py:128-131](). When present, extra data sections start at the first 4-byte aligned boundary following the instruction stream [dncil/cil/body/__init__.py:133-134]().

The section header begins with a header byte that determines whether the section uses a tiny or fat format [dncil/cil/body/__init__.py:137-149](). 

```mermaid
graph TD
    A["CilMethodBody.parse_exception_handlers"] --> B{{"self.flags.MoreSects"}}
    B -->|False| C["Return (No Exception Handlers)"]
    B -->|True| D["Align to 4-byte boundary"]
    D --> E["Read section header byte"]
    E --> F{{"KindMask == 1 and FatFormat"}}
    F -->|Fat Format| G["parse_fat_exception_handlers"]
    F -->|Tiny Format| H["parse_tiny_exception_handlers"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [dncil/cil/body/__init__.py:126-152]()*

## Tiny vs Fat Exception Handler Sections

Exception handler sections come in two layouts:
1. **Tiny Sections**: Used when the exception clauses fit within small size constraints. A tiny section header consists of a single header byte followed by 3 padding bytes (or directly preceding clauses if properly aligned), where the section size specifies total bytes. Tiny exception clauses are 12 bytes each (`ExceptionHandler.TINY_SIZE`) [dncil/cil/exception.py:22]().
2. **Fat Sections**: Used when larger offsets or more clauses are required. Indicated by `CorILMethodSect.FatFormat` [dncil/cil/body/__init__.py:144](). The fat header uses 4 bytes (8 bits of flags and 24 bits of total size) [dncil/cil/body/__init__.py:155-157](). Fat exception clauses are 24 bytes each (`ExceptionHandler.FAT_SIZE`) [dncil/cil/exception.py:23]().

### Parsing Implementation Details

Method body parsing logic delegates to `parse_tiny_exception_handlers` or `parse_fat_exception_handlers` depending on the `CorILMethodSect.FatFormat` flag.

```mermaid
classDiagram
    class CilMethodBody {
        +parse_exception_handlers(reader)
        +parse_fat_exception_handlers(reader)
        +parse_tiny_exception_handlers(reader)
        +exception_handlers: List[ExceptionHandler]
    }
    class ExceptionHandler {
        +int TINY_SIZE
        +int FAT_SIZE
        +int exception_type
        +int try_start
        +int try_end
        +int filter_start
        +int handler_start
        +int handler_end
        +Token catch_type
        +is_catch() bool
        +is_filter() bool
        +is_finally() bool
        +is_fault() bool
    }
    CilMethodBody --> ExceptionHandler : contains list

    style CilMethodBody fill:#fff,stroke:#333,stroke-width:2px
    style ExceptionHandler fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [dncil/cil/body/__init__.py:126-161](), [dncil/cil/exception.py:19-49]()*

## The `ExceptionHandler` Structure

Each exception clause defines ranges for the `try` block, the exception filter or handler block, and metadata tokens for catch types. The `ExceptionHandler` class exposes predicate methods to inspect the clause type (`is_catch`, `is_filter`, `is_finally`, and `is_fault`) based on bitmasks applied to `exception_type` [dncil/cil/exception.py:35-49]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `exception_type` | `int` | Flags indicating clause type (Catch, Filter, Finally, Fault) |
| `try_start` | `int` | Byte offset where the try block starts |
| `try_end` | `int` | Byte offset where the try block ends |
| `filter_start` | `int` | Byte offset for the filter block (if filter clause) |
| `handler_start` | `int` | Byte offset where the handler block starts |
| `handler_end` | `int` | Byte offset where the handler block ends |
| `catch_type` | `Optional[Token]` | Metadata token for the caught exception type (if catch clause) |

*Sources: [dncil/cil/exception.py:19-49]()*

Sources: [dncil/cil/body/__init__.py:1-203](), [dncil/cil/exception.py:1-49]()

---

