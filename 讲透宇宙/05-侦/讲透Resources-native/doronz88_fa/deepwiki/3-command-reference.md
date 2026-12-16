<!-- source: DeepWiki mcp.deepwiki.com · repo doronz88/fa · page 3 Command Reference · fetched 2026-11-16 -->

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [commands.md](commands.md)
- [fa/__init__.py](fa/__init__.py)
- [fa/commands/__init__.py](fa/commands/__init__.py)

</details>



## Purpose and Scope
This section provides an overview of the command module architecture and categorization within the `fa` framework. Individual commands are implemented as modular units adhering to a standard interface (`get_parser` and `run`), allowing the interpreter to dynamically parse arguments and execute operations against the firmware analysis result-set [fa/commands/__init__.py:1-1](), [commands.md:1-65](). 

For detailed usage, options, and examples of individual commands, refer to the respective child pages below.

---

## Command Module Convention (`get_parser` / `run`)
The `fa/commands` subsystem structures each command as an independent module. Every command exposes two primary hooks for the interpreter core:
1. **`get_parser(parser)`**: Configures and returns an `argparse` argument parser defining the command's CLI options and positional arguments [commands.md:70-105]().
2. **`run(state, args)`**: Executes the command logic using the current interpreter state and parsed arguments.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["CommandInvocation"] --> B["CommandParser"]
    end
    subgraph "Code_Entity_Space"
        B --> C["fa/commands/__init__.py"]
        C --> D["get_parser"]
        C --> E["run"]
        E --> F["InterpreterState"]
    end
```
*Diagram 1: Bridging command invocation concepts to code entities.*

Sources: [fa/commands/__init__.py:1-1](), [commands.md:1-65]()

---

## Command Categories

### 3.1. Search Commands
Search commands expand the current result-set by scanning binary blobs, memory segments, or metadata for specific byte patterns, strings, immediates, or cross-references [commands.md:11-26](). 

For details, see [Search Commands](#3.1).

Sources: [commands.md:11-26]()

---

### 3.2. Verification & Filtering Commands
Verification and filtering commands validate result-set items against constraints (such as expected opcodes, segments, or string values) or filter/aggregate results using sorting, uniqueness checks, and frequency analysis [commands.md:33-63]().

For details, see [Verification & Filtering Commands](#3.2).

Sources: [commands.md:33-63]()

---

### 3.3. Navigation & Result-Set Manipulation
Navigation commands transform existing result addresses by calculating offsets, dereferencing pointers, locating instruction boundaries, or performing set operations (intersection, union, symmetric difference) [commands.md:4-10]().

For details, see [Navigation & Result-Set Manipulation](#3.3).

Sources: [commands.md:4-10]()

---

### 3.4. Database Mutation Commands
Database mutation commands apply changes directly to the underlying disassembler database (IDB), including defining names, types, constants, enumerations, structures, and converting ranges into code, functions, or literals [commands.md:27-46]().

For details, see [Database Mutation Commands](#3.4).

Sources: [commands.md:27-46]()

---

### 3.5. Control Flow & Debug Commands
Control flow and debug commands govern interpreter execution flow—such as conditional branching, Python code evaluation, tracing, and program counter (PC) manipulation [commands.md:8-52]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["BranchAndDebugLogic"] --> B["ControlFlowCommands"]
    end
    subgraph "Code_Entity_Space"
        B --> C["commands.md"]
        C --> D["b"]
        C --> E["if"]
        C --> F["python-if"]
        C --> G["trace"]
    end
```
*Diagram 2: Control flow abstraction mapping.*

For details, see [Control Flow & Debug Commands](#3.5).

Sources: [commands.md:8-52]()

---

