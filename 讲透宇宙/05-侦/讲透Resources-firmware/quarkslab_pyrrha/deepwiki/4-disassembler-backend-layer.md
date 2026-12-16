<!-- source: DeepWiki mcp.deepwiki.com · repo quarkslab/pyrrha · page 4 Disassembler Backend Layer · fetched 2026-11-16 -->

# Disassembler Backend Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyrrha_mapper/backend/__init__.py](src/pyrrha_mapper/backend/__init__.py)
- [src/pyrrha_mapper/backend/base.py](src/pyrrha_mapper/backend/base.py)
- [src/pyrrha_mapper/backend/ghidra.py](src/pyrrha_mapper/backend/ghidra.py)
- [src/pyrrha_mapper/backend/ida.py](src/pyrrha_mapper/backend/ida.py)
- [src/pyrrha_mapper/exceptions.py](src/pyrrha_mapper/exceptions.py)

</details>



Pyrrha's disassembler backend layer provides a uniform abstraction interface that decouples high-level binary mappers from specific reverse-engineering tools like IDA Pro and Ghidra. By defining a common contract, mappers can query functions, call graphs, and decompilation transparently regardless of the underlying analysis engine.

```mermaid
graph TD
    subgraph "Backend Layer Architecture"
        MapperSubsystem["Mapper Subsystem"] -->|uses| BackendInterface["Backend (src/pyrrha_mapper/backend/base.py)"]
        BackendInterface -->|implemented by| IDABackend["IDA (src/pyrrha_mapper/backend/ida.py)"]
        BackendInterface -->|implemented by| GhidraBackend["Ghidra (src/pyrrha_mapper/backend/ghidra.py)"]
    end
```
Sources: `[src/pyrrha_mapper/backend/base.py:16-36]()`, `[src/pyrrha_mapper/backend/__init__.py:1-22]`, `[src/pyrrha_mapper/backend/ida.py:28-52]()`, `[src/pyrrha_mapper/backend/ghidra.py:85-121]()`

---

## 4.1. Backend Interface and FuncType

The abstract base class `Backend` defines the core contract that all disassembler backends must implement [src/pyrrha_mapper/backend/base.py:25-36](). It exposes methods to iterate over function addresses (`func_addrs`), retrieve mangled and demangled names, query call graph relationships (`func_children`, `func_parents`, `func_thunk_target`), check import status (`func_is_import`), classify function semantics (`func_type`), and retrieve decompiled output (`func_decompiled`) [src/pyrrha_mapper/backend/base.py:43-125]().

Function classification relies on the `FuncType` enumeration, distinguishing between normal functions, libraries, thunks, and imports. Additionally, custom exceptions such as `PyrrhaError` and `FsMapperError` handle domain-specific failures across analysis routines [src/pyrrha_mapper/exceptions.py:1-28]().

For details, see [Backend Interface and FuncType](#4.1).

Sources: `[src/pyrrha_mapper/backend/base.py:25-125]()`, `[src/pyrrha_mapper/exceptions.py:1-28]()`

---

## 4.2. IDA Backend

The `IDA` class implements the `Backend` interface using the `ida_domain` library [src/pyrrha_mapper/backend/ida.py:28-48](). It manages IDA database sessions, handles automatic analysis flags, filters out `FUNC_TAIL` chunks during function iteration, and establishes name resolution precedence between import tables and symbol names [src/pyrrha_mapper/backend/ida.py:53-171]().

```mermaid
graph TD
    subgraph "IDA Backend Execution"
        IDABackendInit["IDA.__init__"] -->|opens database| IDADb["Database.open (ida_domain)"]
        IDABackendMethods["IDA Methods"] -->|filters tails| FuncAddrs["func_addrs"]
        IDABackendMethods -->|resolves names| FuncMangled["func_mangled_name"]
        IDABackendMethods -->|retrieves decompilation| FuncDecompiled["func_decompiled"]
    end
```
Sources: `[src/pyrrha_mapper/backend/ida.py:28-171]()`

For details, see [IDA Backend](#4.2).

Sources: `[src/pyrrha_mapper/backend/ida.py:28-171]()`

---

## 4.3. Ghidra Backend

The `Ghidra` class implements the `Backend` interface via `pyghidra` [src/pyrrha_mapper/backend/ghidra.py:85-100](). It handles headless JVM initialization with configured memory bounds, opens projects in temporary directories, fine-tunes required analyzers (`_GHIDRA_REQUIRED_ANALYZERS`), and interfaces with Ghidra's decompiler and demangler subsystems [src/pyrrha_mapper/backend/ghidra.py:102-176]().

For details, see [Ghidra Backend](#4.3).

Sources: `[src/pyrrha_mapper/backend/ghidra.py:85-176]()`

---

