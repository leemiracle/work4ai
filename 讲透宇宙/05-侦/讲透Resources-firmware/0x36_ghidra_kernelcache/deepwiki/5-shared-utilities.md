<!-- source: DeepWiki mcp.deepwiki.com · repo 0x36/ghidra_kernelcache · page 5 Shared Utilities · fetched 2026-11-16 -->

# Shared Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/__init__.py](utils/__init__.py)
- [utils/helpers.py](utils/helpers.py)

</details>



The `utils/` package provides foundational support modules and programmatic primitives leveraged across `ghidra_kernelcache` analysis scripts, IOKit fixers, and metadata parsers. These utilities abstract away Ghidra API boilerplate—such as decompiler configuration, data type manager queries, custom type declarations, tagged pointer resolution, and namespace management.

For deeper technical implementation details, refer to the child pages:
- [helpers.py: Types, Decompiler, Logging](#5.1)
- [methods.py: Namespaces and Symbol Fixing](#5.2)

---

## 5.1. helpers.py: Types, Decompiler, Logging

The `utils/helpers.py` module supplies utility functions for managing Ghidra data type managers, initializing and executing the Ghidra decompiler (`DecompInterface`), defining primitive OS types and structure layouts (such as `IOExternalMethodArguments`), and resolving tagged pointers into computed calls [utils/helpers.py:1-185]().

For detailed coverage of type declarations (`DeclareDataTypes`), IOExternal structure creation (`defineIOExternalMethodArguments`), decompiler instantiation (`get_decompiler`), and tagged pointer handling (`handle_tagged_pointer`), see [helpers.py: Types, Decompiler, Logging](#5.1).

```mermaid
graph TD
    UserScript["User Script / Fixer"] -->|Calls| GetDec["get_decompiler()"]
    UserScript -->|Calls| TagPtr["handle_tagged_pointer()"]
    UserScript -->|Calls| DeclTypes["DeclareDataTypes()"]
    
    GetDec -->|Configures| DecompInterface["ghidra.app.decompiler.DecompInterface"]
    TagPtr -->|Updates References| RefMgr["ghidra.program.model.symbol.ReferenceManager"]
    DeclTypes -->|Adds Typedefs| DTM["ghidra.program.model.data.DataTypeManager"]

    sub: "utils/helpers.py"
    GetDec
    TagPtr
    DeclTypes
```
Sources: [utils/helpers.py:1-85](), [utils/helpers.py:107-160]()

---

## 5.2. methods.py: Namespaces and Symbol Fixing

The namespace and symbol manipulation helpers provide routines to assign namespaces, rename functions, and manipulate symbol tables during symbolication and class reconstruction passes. These routines are shared broadly by IOKit external method fixers and class reconstruction engines.

For comprehensive details on namespace allocation, symbol table traversal, and function renaming strategies, see [methods.py: Namespaces and Symbol Fixing](#5.2).

```mermaid
graph TD
    FixerModule["Fixer Scripts"] -->|Invokes| MethodHelpers["utils/methods.py routines"]
    MethodHelpers -->|Manipulates| SymbolTable["ghidra.program.model.symbol.SymbolTable"]
    MethodHelpers -->|Assigns| NamespaceMgr["ghidra.program.model.symbol.Namespace"]
    MethodHelpers -->|Updates| Listing["ghidra.program.model.listing.Listing"]

    sub: "Symbol Fixing Flow"
    MethodHelpers
    SymbolTable
    NamespaceMgr
```
Sources: [utils/__init__.py:1-1]()

---

