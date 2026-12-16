<!-- source: DeepWiki mcp.deepwiki.com · repo doronz88/fa · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [commands.md](commands.md)
- [fa/commands/set_struct_member.py](fa/commands/set_struct_member.py)
- [fa/commands/union.py](fa/commands/union.py)
- [fa/commands/verify_str.py](fa/commands/verify_str.py)
- [fa/fa_types.py](fa/fa_types.py)
- [fa/fainterp.py](fa/fainterp.py)

</details>



## Purpose and Scope
This page provides comprehensive technical definitions for FA (Firmware Analysis)-specific terms, data structures, execution concepts, and architectural components. It links conceptual terminology directly to the underlying code implementations, classes, and functions within the codebase.

---

## Term Definitions and Code Pointers

### 1. result-set
* **Definition**: The active list of memory addresses (effective addresses or `ea` integers) being operated on, filtered, or transformed by pipeline commands during signature execution.
* **Implementation**: Maintained as an evolving list or set of integer addresses passed sequentially between pipeline commands.
* **Code Pointers**: 
  * Handled across command modules in `fa/commands/` (e.g., `fa/commands/union.py:29-40` for list/set operations).

### 2. sig (`.sig`)
* **Definition**: An Hjson-formatted signature file that declares a symbol name and an ordered list of pipeline instructions used to discover and annotate that symbol.
* **Implementation**: Parsed and loaded dynamically by the interpreter to execute discovery routines.
* **Code Pointers**:
  * Root format description and examples: [README.md:69-156]()
  * JSON signature loading: `fa/fainterp.py:206-207`

### 3. project
* **Definition**: A logical namespace and directory container for project-specific `.sig` files and Python modules, preventing cross-platform symbol pollution (e.g., separating `linux_x86` from `linux_arm`).
* **Implementation**: Subdirectories under the signatures root. Stored and retrieved via the configuration system.
* **Code Pointers**:
  * Overview: [README.md:48-68]()
  * Project management methods: `fa/fainterp.py:182-195`, `fa/fainterp.py:168-181`

### 4. alias
* **Definition**: A mechanism to map shorthand names or groups of instructions/commands for reuse within signature pipelines.
* **Implementation**: Configuration or command translation mapping.

### 5. dep (`.dep`)
* **Definition**: Dependency files specifying prerequisite projects or signature sets required by the current project.
* **Implementation**: Resolved during project loading and dependency checking.

### 6. loader
* **Definition**: An integration interface that connects FA to a target binary container or disassembler environment (such as IDA Pro or standalone ELF files).
* **Implementation**: Abstract and concrete base loaders supplying segment boundaries and memory access.
* **Code Pointers**:
  * Base interpreter setup: `fa/fainterp.py:32-62`

### 7. ida_context
* **Definition**: A decorator or context manager that ensures code execution occurs safely within IDA Pro's main thread and thread-safety constraints.
* **Implementation**: Wraps functions interacting with IDA APIs.
* **Code Pointers**:
  * Context decorator: `fa/context.py`

### 8. FaInterp
* **Definition**: The core signature execution interpreter engine managing state, stack frames, variables, labels, instruction pointer (`pc`), and command dispatch.
* **Implementation**: Base interpreter class providing script execution, configuration parsing, and project handling.
* **Code Pointers**:
  * Class definition and state management: `fa/fainterp.py:32-97`

### 9. FaStruct
* **Definition**: A type representation class that maps structure definitions, fields, offsets, and types into the underlying disassembler database (IDB).
* **Implementation**: Inherits from `FaType`, handles field addition and IDB structure updates.
* **Code Pointers**:
  * Class and methods: `fa/fa_types.py:65-91`
  * Member setting command: `fa/commands/set_struct_member.py:13-18`

### 10. FaEnum
* **Definition**: A type representation class for enumerations and constants, managing value-to-name mappings committed to the IDB.
* **Implementation**: Inherits from `FaType`, creates and populates enum members.
* **Code Pointers**:
  * Class definition: `fa/fa_types.py:45-64`
  * Constant helper: `fa/fa_types.py:93-97`

### 11. xref
* **Definition**: Cross-references pointing to or from a given memory address (code references or data references).
* **Implementation**: Disassembler query wrappers used to navigate code/data relationships.
* **Code Pointers**:
  * Command reference: [commands.md:64]()

### 12. keystone
* **Definition**: An assembler framework integration used for assembling assembly instructions into raw opcodes for bytecode matching and opcode verification.
* **Implementation**: External dependency supporting opcode lookup and verification commands.
* **Code Pointers**:
  * Commands: [commands.md:23-24]()

### 13. IDB
* **Definition**: The disassembler database file (e.g., IDA Pro database) storing analysis data, types, names, comments, and segments.
* **Implementation**: Accessed via IDA API modules (`idc`, `ida_bytes`, `ida_typeinf`, etc.).
* **Code Pointers**:
  * IDB interaction wrappers: `fa/fa_types.py:4-13`

### 14. segments
* **Definition**: Mapped memory regions of the binary (e.g., `.text`, `.data`, `.bss`) with start and end addresses.
* **Implementation**: Stored as an ordered dictionary within the interpreter instance.
* **Code Pointers**:
  * Segment container initialization: `fa/fainterp.py:47`

### 15. PC (Program Counter)
* **Definition**: The instruction pointer tracking the current line or instruction index being executed within a signature's instruction block.
* **Implementation**: Managed inside `InterpreterState` and controlled via branching and flow commands.
* **Code Pointers**:
  * State and PC manipulation: `fa/fainterp.py:25-30`, `fa/fainterp.py:72-88`

### 16. label
* **Definition**: A named destination marker within a signature's instruction list used as a target for unconditional or conditional branches (`b`, `if`, etc.).
* **Implementation**: Stored in the active stack frame's `labels` dictionary.
* **Code Pointers**:
  * Label setting: `fa/fainterp.py:69-70`
  * Command reference: [commands.md:3]()

### 17. pipeline commands
* **Definition**: Individual executable instructions in a `.sig` file that accept the incoming result-set, perform a transformation or search, and output a modified result-set.
* **Implementation**: Individual modules under `fa/commands/` exposing `get_parser()` and `run()`.
* **Code Pointers**:
  * Full command list: [commands.md:1-65]()
  * Union command example: `fa/commands/union.py:20-40`

---

## Architecture to Code Mapping

```mermaid
graph TD
    A["User Signature (.sig)"|HjsonFormat] -->|Parsed By| B["FaInterp"|fa/fainterp.py:32]
    B -->|Manages State| C["InterpreterState"|fa/fainterp.py:25]
    C -->|Tracks PC & Labels| D["Result-Set"|fa/fainterp.py:46]
    D -->|Processed By| E["Pipeline Commands"|fa/commands/]
    E -->|Applies Types| F["FaType / FaStruct / FaEnum"|fa/fa_types.py:30]
    F -->|Commutes to| G["IDB / Disassembler"|fa/fa_types.py:53]
```
*Sources: [README.md:69-156](), [fa/fainterp.py:25-97](), [fa/fa_types.py:30-91](), [commands.md:1-65]()*

---

## Runtime State Flow

```mermaid
sequenceDiagram
    participant User as "Signature (.sig)"
    participant Interp as "FaInterp"
    participant State as "InterpreterState"
    participant Cmd as "Pipeline Command"

    User->>Interp: Load signature instructions
    Interp->>State: Push stack frame (_push_stack_frame)
    loop For each instruction
        Interp->>Cmd: run(segments, args, addresses, interpreter)
        Cmd-->>Interp: Return modified result-set (addresses)
        Interp->>State: Update PC / variables
    end
    Interp->>State: Pop stack frame (_pop_stack_frame)
```
*Sources: [fa/fainterp.py:32-97](), [fa/commands/union.py:29-40]*