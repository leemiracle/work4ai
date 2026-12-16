# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [_config.yml](_config.yml)
- [fa/fainterp.py](fa/fainterp.py)

</details>



## Purpose and Scope

Firmware Analysis (**FA**) is a framework designed **For Humans** to perform code exploration, symbol searching, and binary analysis without getting bogged down by complicated, low-level disassembler APIs [README.md:5-16]. FA replaces repetitive manual tasks—such as finding a specific string, jumping to xrefs, and tracking call chains—with declarative, maintainable Hjson-based scripts or Python modules [README.md:14-16, README.md:75-102]. 

This page provides a high-level summary of the FA architecture, repository layout, and core subsystems. For detailed procedures and granular configurations, consult the child pages:
- [Getting Started & Installation](#1.1)
- [Projects and Signature (.sig) Format](#1.2)

Sources: `README.md:5-16`, `README.md:75-102`

---

## High-Level Architecture

The FA architecture bridges human analysis intent with binary disassembler databases through four core pillars: **Projects**, **Signatures**, the **Interpreter Core**, and **Loaders**.

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["UserAnalysisIntent"] --> B["SignatureFiles"]
    end
    subgraph "Code Entity Space"
    B --> C["FaInterp"]
    C --> D["InterpreterState"]
    C --> E["IdaLoader"]
    E --> F["IDBDatabase"]
    end
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Architectural mapping from user analysis intent to concrete disassembler interactions via `FaInterp`.*

- **Projects & Configuration**: Projects act as namespaces for collections of signatures, separating architectures and binary platforms (e.g., `linux_x86`, `linux_arm`) to improve performance and avoid false positives [README.md:48-58]. Root paths are configurable via `config.ini` [README.md:61-68].
- **Signatures (`.sig`)**: Hjson or Python files containing instruction pipelines that mimic human inspection steps [README.md:75-102].
- **Interpreter Core (`FaInterp`)**: The execution engine (`fa/fainterp.py`) that manages stack frames, program counters (`pc`), variables, and command dispatch [fa/fainterp.py:32-97].
- **Loaders**: Integrations that bind FA to disassemblers or raw binaries (primarily IDA Pro via `IdaLoader` or standalone ELF execution).

Sources: `README.md:48-68`, `README.md:75-102`, `fa/fainterp.py:32-97`

---

## Interpreter and Project Lifecycle

When FA initializes, `FaInterp` inspects the environment, reads global settings from `config.ini`, and establishes the active project workspace [fa/fainterp.py:38-62].

```mermaid
graph TD
    Init["FaInterp.__init__"] --> CheckConfig["config_path exists?"]
    CheckConfig -- Yes --> LoadConfig["config_get(signatures_root, project)"]
    CheckConfig -- No --> DefaultRoot["Default signatures/root"]
    LoadConfig --> SetProj["set_project(project)"]
    DefaultRoot --> SetProj
    SetProj --> SymScan["symbols() executes sig files"]
    style Init fill:none,stroke:#000,stroke-width:1px
    style CheckConfig fill:none,stroke:#000,stroke-width:1px
    style LoadConfig fill:none,stroke:#000,stroke-width:1px
    style DefaultRoot fill:none,stroke:#000,stroke-width:1px
    style SetProj fill:none,stroke:#000,stroke-width:1px
    style SymScan fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Initialization and project loading sequence handled by `FaInterp`.*

The interpreter manages execution state through nested stack frames via `InterpreterState`, tracking variables, instruction pointers, and label resolutions [fa/fainterp.py:25-97]:

```python
class InterpreterState:
    def __init__(self):
        self.pc = 0
        self.variables = {}
        self.labels = {}
```
*(See `fa/fainterp.py:25-30`)*

Sources: `fa/fainterp.py:25-97`

---

## Repository Layout

The FA repository is organized into core packages, command modules, test suites, and auxiliary scripts:
- `fa/`: Core package containing the interpreter engine (`fainterp.py`), context wrappers (`context.py`), utilities (`utils.py`), type definitions (`fa_types.py`), and command implementations (`commands/`).
- `signatures/`: Default root directory for project namespaces and signature files.
- `tests/`: Test suites covering core interpreter logic, ELF loaders, and command verification.
- `scripts/`: Helper scripts for documentation generation and pre-commit hooks.

Sources: `README.md:60-60`, `fa/fainterp.py:17-23`

---

## Child Pages

For detailed information on specific subsystems, refer to the following pages:
- [Getting Started & Installation](#1.1) — Installation instructions, environment dependencies (`requirements.txt`), pyproject configuration, IDA plugin setup, and `config.ini` tuning.
- [Projects and Signature (.sig) Format](#1.2) — Hjson signature structure, project namespace organization, dependency files (`.dep`), alias files, and example test projects under `fa/signatures`.

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [README.md](README.md)
- [fa/ida_launcher.py](fa/ida_launcher.py)
- [fa/ida_plugin.py](fa/ida_plugin.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [requirements_testing.txt](requirements_testing.txt)

</details>



## Purpose and Scope

This document provides technical instructions for setting up the Firmware Analysis (FA) framework. It covers dependency management via `requirements.txt` and `requirements_testing.txt` [README.md:25-38](), Python packaging configuration using `pyproject.toml` [pyproject.toml:1-56](), IDA Pro plugin integration via `fa/ida_plugin.py` [fa/ida_plugin.py:31-75](), and global configuration handling through `config.ini` and `signatures_root` [README.md:60-68]().

Sources: `[README.md:5-68]`, `[pyproject.toml:1-57]`, `[fa/ida_plugin.py:31-75]()`

---

## Package Installation & Dependencies

FA is packaged as a standard Python project utilizing `pyproject.toml` with `setuptools` as the build backend [pyproject.toml:34-56](). Project metadata, dependencies, and optional test dependencies are declared directly in the package configuration [pyproject.toml:1-33]().

### Runtime and Testing Requirements

Dependencies are specified externally in `requirements.txt` and dynamically loaded in `pyproject.toml` [pyproject.toml:48-48]() to ensure compatibility with standard pip installations and editable developer modes.

| Dependency File | Target Environment | Key Packages |
| :--- | :--- | :--- |
| `requirements.txt` | Runtime & IDA Integration | `keystone-engine`, `capstone`, `click`, `hjson`, `rpyc`, `ipython`, `termcolor` [requirements.txt:1-11]() |
| `requirements_testing.txt` | Testing & CI | `pytest`, `simpleelf`, `pyelftools`, `flake8` [requirements_testing.txt:1-14]() |

To install runtime requirements within an IDA Pro Python environment or a standard interpreter:
```sh
python -m pip install -r requirements.txt
```[README.md:29-33]()

To install testing dependencies:
```sh
python -m pip install -r requirements_testing.txt
```[README.md:35-38]()

Sources: `[pyproject.toml:1-57]`, `[requirements.txt:1-11]`, `[requirements_testing.txt:1-15]`, `[README.md:25-38]()`

---

## Configuration & Signatures Root Setup

FA organizes signature definitions under "projects" which act as namespaces for platform-specific signatures (e.g., `linux`, `linux_x86`, `linux_arm`) [README.md:48-59](). By default, signatures reside in the `signatures` directory relative to the repository root [README.md:60-62]().

### Customizing `config.ini`

To override the default signature search path or configure behavior, create a `config.ini` file at the root of the FA installation [README.md:60-68]() with the `[global]` section:

```ini
[global]
signatures_root = /absolute/path/to/signatures
create_symbol_template = False
```[README.md:64-67](), `[fa/ida_plugin.py:68-75]()`

The `IdaLoader` class parses these configuration parameters at initialization using `fainterp.FaInterp.config_get()` [fa/ida_plugin.py:68-75]().

```mermaid
graph TD
    sub5["Configuration Space"]
    sub5 -->|Reads| nodeA["config.ini"]
    nodeA -->|Sets| nodeB["signatures_root"]
    nodeA -->|Sets| nodeC["create_symbol_template"]
    nodeC -->|Configures| nodeD["IdaLoader.__init__()"]
    nodeD -->|Instantiates| nodeE["fa.fainterp.FaInterp"]

    style nodeA fill:none,stroke:#000,stroke-width:2px
    style nodeD fill:none,stroke:#000,stroke-width:2px
    style nodeE fill:none,stroke:#000,stroke-width:2px
```
*Diagram 1: Configuration initialization flow mapping configuration properties to `IdaLoader` and `FaInterp`.*

Sources: `[README.md:48-68]`, `[fa/ida_plugin.py:68-75]()`

---

## IDA Pro Plugin Integration

The primary interface for FA is designed around IDA Pro via `fa/ida_plugin.py` [README.md:18-20](), [fa/ida_plugin.py:31-66](). The plugin core is implemented through the `IdaLoader` class, which subclasses `fainterp.FaInterp` to provide graphical user interface hooks and disassembler integration [fa/ida_plugin.py:61-66]().

### Key IDA Integration Components

* **`IdaLoader`**: Inherits from `fainterp.FaInterp`, adding GUI dialogs, wait boxes, and IDA database querying capabilities [fa/ida_plugin.py:61-66](), [fa/ida_plugin.py:189-209]().
* **Temporary Signatures (`TEMP_SIG_FILENAME`)**: Created dynamically during interactive sessions in the system temporary directory (`fa_tmp_sig.sig`) [fa/ida_plugin.py:31-32](), [fa/ida_plugin.py:86-136]().
* **Template Generation**: When `create_symbol_template` is enabled, `IdaLoader.create_symbol()` inspects the current screen function (`idc.get_screen_ea()`), processes architecture-specific relative instructions (ARM/PPC), and constructs a Hjson-serialized signature template [fa/ida_plugin.py:86-136]().

```mermaid
graph TD
    sub6["IDA Pro Disassembler Space"]
    sub6 -->|Triggers| nodeF["IdaLoader.create_symbol()"]
    nodeF -->|Reads Screen EA| nodeG["idc.get_screen_ea()"]
    nodeF -->|Dumps Hjson| nodeH["fa_tmp_sig.sig"]
    nodeH -->|Loaded via| nodeI["IdaLoader.find_symbol()"]
    nodeI -->|Executes Interp| nodeJ["fainterp.FaInterp.find_from_sig_json()"]
    nodeJ -->|Jumps to EA| nodeK["ida_kernwin.jumpto()"]

    style nodeF fill:none,stroke:#000,stroke-width:2px
    style nodeH fill:none,stroke:#000,stroke-width:2px
    style nodeJ fill:none,stroke:#000,stroke-width:2px
```
*Diagram 2: Data flow between IDA Pro user actions, temporary signature generation, and `IdaLoader` execution.*

Sources: `[fa/ida_plugin.py:31-198]()`

---

# Page: Projects and Signature (.sig) Format

# Projects and Signature (.sig) Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [fa/commands/alias](fa/commands/alias)
- [fa/commands/find.py](fa/commands/find.py)
- [fa/signatures/test-project-elf/alias](fa/signatures/test-project-elf/alias)
- [fa/signatures/test-project-elf/test-basic.sig](fa/signatures/test-project-elf/test-basic.sig)
- [fa/signatures/test-project-elf/test_dep.dep](fa/signatures/test-project-elf/test_dep.dep)
- [fa/signatures/test-project-elf/test_find.sig](fa/signatures/test-project-elf/test_find.sig)
- [fa/signatures/test-project-ida/alias](fa/signatures/test-project-ida/alias)
- [fa/signatures/test-project-ida/test-basic.sig](fa/signatures/test-project-ida/test-basic.sig)
- [fa/signatures/test-project-ida/test_dep.dep](fa/signatures/test-project-ida/test_dep.dep)
- [fa/signatures/test-project-ida/test_find.sig](fa/signatures/test-project-ida/test_find.sig)

</details>



## Purpose and Scope
This page documents the structure and execution semantics of Firmware Analysis (FA) signature files (`.sig`), dependency files (`.dep`), project namespaces, and alias configurations. It details how signature scripts define pipeline commands, structure instructions using Hjson, and leverage test projects under `fa/signatures`.

Sources: `fa/signatures/test-project-elf/test-basic.sig:1-195` [fa/signatures/test-project-elf/test-basic.sig:1-195]()

---

## Signature (`.sig`) File Structure
FA signature files are written in **Hjson** (Human JSON) to allow unquoted keys, multi-line blocks, and comments while maintaining strict JSON compatibility. Every `.sig` file defines a signature dictionary containing a project/signature `name` string and an array of `instructions` that form the execution pipeline.

```hjson
{
	"name": "test",
	"instructions": [
	    add 80
	    set-name test_add
	    store 80
        ...
	]
}
```

Each instruction represents a command executed sequentially by the interpreter engine, operating on the active result-set (addresses) or mutating the underlying binary database (IDB/ELF).

Sources: `fa/signatures/test-project-elf/test-basic.sig:1-195` [fa/signatures/test-project-elf/test-basic.sig:1-195]()

---

## Projects as Namespaces
Directories located under `fa/signatures/` act as self-contained **projects**. A project directory groups a primary signature, auxiliary signature dependencies (`.dep`), search targets, and local alias definitions.

```
fa/signatures/
├── test-project-elf/
│   ├── test-basic.sig
│   ├── test_dep.dep
│   ├── test_find.sig
│   └── alias
└── test-project-ida/
    ├── test-basic.sig
    ├── test_dep.dep
    └── alias
```

The interpreter resolves symbols across project files using the `find` command, which queries other `.sig` files within the namespace context.

```python
def run(segments, args, addresses, interpreter=None, **kwargs):
    interpreter.find(args.name, use_cache=interpreter.implicit_use_sig_cache)
    return []
```

### Project Resolution Architecture

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["FindSymbolCommand"] --> B["SignatureSearchRequest"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B --> C["fa/commands/find.py:run"]
        C --> D["FaInterp.find"]
        D --> E["SignatureCache"]
    end

    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
```

Sources: `fa/commands/find.py:1-16` [fa/commands/find.py:1-16](), `fa/signatures/test-project-elf/test_find.sig:1-7` [fa/signatures/test-project-elf/test_find.sig:1-7]()

---

## Dependency (`.dep`) Files
Dependency files use the exact same Hjson structure as `.sig` files (`name` and `instructions` array) but are conventionally designated with the `.dep` extension. They encapsulate reusable blocks of logic or micro-signatures that can be invoked mid-execution via the `run` command.

```hjson
{
	"name": "test_dep",
	"instructions": [
		add 67
		set-name test_run
	]
}
```

Inside a primary signature file, a dependency is invoked cleanly via:
```hjson
run test_dep.dep
```

### Dependency Execution Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        F["ExecuteDependencyScript"] --> G["RunCommandInstruction"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        G --> H["FaInterp.run_script"]
        H --> I["fa/signatures/test-project-elf/test_dep.dep:1-8"]
    end

    style F fill:none,stroke:none
    style G fill:none,stroke:none
    style H fill:none,stroke:none
    style I fill:none,stroke:none
```

Sources: `fa/signatures/test-project-elf/test-dep.dep:1-8` [fa/signatures/test-project-elf/test-dep.dep:1-8](), `fa/signatures/test-project-elf/test-basic.sig:60-60` [fa/signatures/test-project-elf/test-basic.sig:60-60]()

---

## Alias Files
FA supports two tiers of command aliasing to simplify long or repetitive instruction sequences:

1. **Project-Local Aliases**: Defined in an `alias` file located directly inside a project folder (e.g., `fa/signatures/test-project-elf/alias`).
   ```ini
   name = set-name
   ```
2. **Global Command Aliases**: Defined in the global command registry (`fa/commands/alias`).
   ```ini
   ppc32-big-find-all = keystone-find-opcodes KS_ARCH_PPC KS_MODE_BIG_ENDIAN|KS_MODE_PPC32
   arm-find-all = keystone-find-opcodes --bele KS_ARCH_ARM KS_MODE_ARM
   find-imm = find-immediate
   save = store
   ```

Aliases allow complex architectural instructions (such as assembling snippets via Keystone) to be invoked transparently inside `.sig` and `.dep` files.

Sources: `fa/signatures/test-project-elf/alias:1-2` [fa/signatures/test-project-elf/alias:1](), `fa/commands/alias:1-10` [fa/commands/alias:1-9]()

---

## Example Test Projects under `fa/signatures`
The codebase includes comprehensive test projects validating all execution primitives, data pipelines, and control-flow branches.

| Test Project Path | Primary Signature | Purpose |
| :--- | :--- | :--- |
| `fa/signatures/test-project-elf/` | `test-basic.sig` | Tests ELF-based context execution, offsets, set-name, set operations (`intersect`, `symdiff`), and conditional logic (`python-if`, `if`) under non-IDA loaders. |
| `fa/signatures/test-project-ida/` | `test-basic.sig` | Tests IDA-dependent plugin features and database mutations mirroring the ELF test suite. |

Sources: `fa/signatures/test-project-elf/test-basic.sig:1-195` [fa/signatures/test-project-elf/test-basic.sig:1-195](), `fa/signatures/test-project-ida/test-basic.sig:1-168` [fa/signatures/test-project-ida/test-basic.sig:1-167]()

---

# Page: Interpreter Core

# Interpreter Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fa/fainterp.py](fa/fainterp.py)

</details>



## Purpose and Scope

The Interpreter Core page provides a high-level overview of the `FaInterp` execution engine and its supporting runtime modules within the `doronz88/fa` firmware analysis codebase. `FaInterp` serves as the core base interpreter class responsible for managing signature evaluation, project contexts, execution state stacks, configuration files, and command routing. 

For granular technical details, refer to the child pages:
- [FaInterp Execution Model](#2.1)
- [Context, Utils and Argument Parsing](#2.2)
- [Type System: fa_types](#2.3)

Sources: `fa/fainterp.py:32-35`

---

## Interpreter Core Architecture

The interpreter architecture revolves around the `FaInterp` engine defined in `fa/fainterp.py`, which coordinates configuration loading, signature root management, and stack-based execution contexts via `InterpreterState`.

```mermaid
graph TD
    sub5["FaInterpBase"]
    sub6["StateManagement"]
    sub7["ConfigurationAndProject"]

    sub5 -->|inherits| FaInterp["fa/fainterp.py:32 (FaInterp)"]
    sub6 -->|manages| InterpreterState["fa/fainterp.py:25 (InterpreterState)"]
    sub7 -->|reads/writes| ConfigParser["fa/fainterp.py:10 (ConfigParser)"]
    
    FaInterp -->|maintains| InterpreterState
    FaInterp -->|uses| ConfigParser

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: High-level architectural mapping of the interpreter core components.*

Sources: `fa/fainterp.py:10-35`, `fa/fainterp.py:54-62`

---

## 2.1. FaInterp Execution Model

The execution model handles signature evaluation pipelines, stack frames, program counters (`pc`), labels, command dispatching, and symbol caching. The interpreter maintains a stack of `InterpreterState` instances to support nested control flow, function calls, and scoped variable evaluation.

For details on stack frames, the result-set pipeline, command dispatch mechanisms, and symbol caching, see [FaInterp Execution Model](#2.1).

```mermaid
graph TD
    sub1["ExecutionModel"]
    sub2["StackFrame"]

    sub1 -->|controls| FaInterpExec["fa/fainterp.py:63 (FaInterp._push_stack_frame)"]
    sub2 -->|tracks| StateStruct["fa/fainterp.py:25 (InterpreterState)"]
    
    FaInterpExec -->|allocates| StateStruct
    StateStruct -->|holds| PC["fa/fainterp.py:27 (pc)"]
    StateStruct -->|holds| Vars["fa/fainterp.py:28 (variables)"]
    StateStruct -->|holds| Labels["fa/fainterp.py:29 (labels)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Execution state and stack frame management within the interpreter.*

Sources: `fa/fainterp.py:25-30`, `fa/fainterp.py:63-96`

---

## 2.2. Context, Utils and Argument Parsing

Supporting runtime modules provide decorator utilities and robust argument parsing capabilities. Specifically, context decorators manage disassembler integration states, while helper utilities offer custom command-line argument parsers that prevent process termination on parsing errors, along with unique element generators and byte-search utilities.

For details on context management and utility helpers, see [Context, Utils and Argument Parsing](#2.2).

Sources: `fa/fainterp.py:15`

---

## 2.3. Type System: `fa_types`

The type system defines abstractions for type definitions, enumerations, structures, and constants (`FaType`, `FaEnum`, `FaStruct`, `add_const`). These constructs enable the interpreter to map binary data formats and layout representations directly back into target disassembler databases (IDB).

For details on structure and enumeration definitions as well as IDB commitment routines, see [Type System: fa_types](#2.3).

Sources: `fa/fainterp.py:49-50`

---

# Page: FaInterp Execution Model

# FaInterp Execution Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fa/commands/b.py](fa/commands/b.py)
- [fa/commands/if.py](fa/commands/if.py)
- [fa/commands/python_if.py](fa/commands/python_if.py)
- [fa/commands/stop_if_empty.py](fa/commands/stop_if_empty.py)
- [fa/fainterp.py](fa/fainterp.py)

</details>



## Purpose and Scope
This document details the internal execution model of the Firmware Analysis (`FA`) framework centered around the `FaInterp` engine (`[fa/fainterp.py:32-35]()`). It covers runtime state isolation via stack frames, program counter manipulation, command dispatch mechanics, result-set pipeline processing, and symbol resolution with caching.

---

## Interpreter State and Stack Frames
The core runtime state of the interpreter is encapsulated by the `InterpreterState` class (`[fa/fainterp.py:25-30]()`), which maintains the program counter (`pc`), local variables (`variables`), and jump targets (`labels`). 

The `FaInterp` base class manages a execution stack of `InterpreterState` instances (`[fa/fainterp.py:54](), [fa/fainterp.py:63-68]()`). This stack design allows recursive or nested evaluation contexts (such as subroutine calls within signature scripts) to isolate their local variables, program counters, and label definitions without polluting parent scopes.

### State & Stack Architecture
```mermaid
graph TD
    FaInterp["FaInterp"] --> Stack["self.stack (list)"]
    Stack --> Frame1["InterpreterState (Top Frame)"]
    Stack --> FrameN["InterpreterState (Base Frame)"]
    Frame1 --> PC["pc (int/str)"]
    Frame1 --> Vars["variables (dict)"]
    Frame1 --> Labels["labels (dict)"]
```
*Sources: `[fa/fainterp.py:25-96]()`*

---

## Program Counter and Control Flow
The program counter (`pc`) tracks the execution index within signature script scripts. The interpreter supports numeric offsets and symbolic label lookups via `set_pc` (`[fa/fainterp.py:75-81]()`). 

Control flow commands manipulate the program counter directly. Because the main execution loop automatically increments `pc` after each instruction, conditional and unconditional branching commands decrement `pc` after modifying it to counteract the automatic post-increment.

### Control Flow Commands
- **Unconditional Branch (`b`)**: Sets the program counter to the target label and decrements `pc` (`[fa/commands/b.py:28-32]()`).
- **Conditional FA Command (`if`)**: Evaluates a command against the current address result-set; if non-empty, updates `pc` to the target label (`[fa/commands/if.py:32-39]()`).
- **Python Expression Branch (`python-if`)**: Evaluates a Python expression against interpreter variables using `eval()`, jumping to the label if truthy (`[fa/commands/python_if.py:35-40]()`).
- **Stop if Empty (`stop-if-empty`)**: Checks if the current address result-set is empty; if so, advances `pc` past the end of the script (`[fa/commands/stop_if_empty.py:24-29]()`).

### Control Flow Execution Flow
```mermaid
graph TD
    Exec["FaInterp Script Execution"] --> Inc["Auto-increment pc"]
    Inc --> CmdEval["Evaluate Command"]
    CmdEval --> Check{"Branch Triggered?"}
    Check -- Yes --> SetPC["interpreter.set_pc(label)"]
    SetPC --> DecPC["interpreter.dec_pc() to offset auto-increment"]
    Check -- No --> Continue["Proceed to next instruction"]
```
*Sources: `[fa/fainterp.py:72-88]()`, `[fa/commands/b.py:28-32]()`, `[fa/commands/if.py:32-39]()`, `[fa/commands/python_if.py:35-40]()`, `[fa/commands/stop_if_empty.py:24-29]()`*

---

## Command Dispatch and Alias Expansion
Commands are loaded from the `commands` directory (`[fa/fainterp.py:21-22]()`) and leverage `ArgumentParserNoExit` (`[fa/utils.py]()`) to parse arguments dynamically without terminating the interpreter process on syntax errors. Commands implement a standard interface consisting of a `get_parser()` definition and a `run()` execution entry point. Aliases and composite commands are expanded during parsing before being dispatched to their respective command modules.

---

## Result-Set Pipeline
Execution in `FaInterp` passes a collection of memory addresses (referred to as a result-set or `addresses`) sequentially through pipeline commands. Each command transforms, filters, or acts upon the active result-set and passes the resulting address list downstream to the next instruction in the script.

---

## Symbol Resolution and Caching
`FaInterp` provides symbol resolution via the `symbols()` method (`[fa/fainterp.py:196-213]()`). This routine executes all JSON signature definitions within the active project namespace (`[fa/fainterp.py:206-207]()`), utilizing an internal signature cache (`_sig_cache`) to optimize repeated lookups when `use_cache=True` is enabled.

### Symbol Resolution Pipeline
```mermaid
graph TD
    Start["FaInterp.symbols()"] --> ClearCache["Reset self._sig_cache"]
    ClearCache --> SetFlag["Set implicit_use_sig_cache = True"]
    SetFlag --> PySyms["Get Python Symbols via get_python_symbols()"]
    PySyms --> LoopSigs["Iterate get_json_signatures()"]
    LoopSigs --> FindSig["Execute self.find(sig_name, use_cache=True)"]
    FindSig --> Populate["Populate self._symbols dictionary"]
    Populate --> Cleanup["Reset cache flags and return self._symbols"]
```
*Sources: `[fa/fainterp.py:196-213]()`*

---

# Page: Context, Utils and Argument Parsing

# Context, Units and Argument Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fa/commands/verify_opcode.py](fa/commands/verify_opcode.py)
- [fa/context.py](fa/context.py)
- [fa/utils.py](fa/utils.py)

</details>



## Purpose and Scope
This page documents the core runtime support modules in the `fa` codebase: `fa/context.py` and `fa/utils.py`. These modules provide execution context validation (`ida_context`), argument parsing error containment (`ArgumentParserNoExit`), generator wrappers (`yield_unique`), memory and byte search routines (`find_raw`, `read_memory`), and architectural operand resolution helpers used extensively throughout command implementations.

---

## Context Management (`fa/context.py`)

The `fa/context.py` module manages execution boundaries between standalone/headless analysis environments and live IDA Pro plugin sessions. Because many firmware analysis commands rely directly on IDA Pro's internal APIs (via `idc`, `ida_bytes`, etc.), `fa/context.py` enforces context rules to prevent runtime crashes when running outside IDA Pro.

### Core Components

- **`IDA_MODULE` Detection**: Determines whether IDA Python modules can be successfully imported (`[fa/context.py:1-8]()`).
- **`InvalidContextException`**: Raised when an IDA-dependent function is invoked outside of an active IDA Pro environment (`[fa/context.py:11-12]()`).
- **`ida_context` Decorator**: Acts as a conditional guard. If `IDA_MODULE` is true, the decorated function executes normally; otherwise, calling it invokes `invalid_context` which throws an `InvalidContextException` (`[fa/context.py:43-51]()`).
- **`get_correct_implementation`**: Dynamically dispatches execution to either an IDA-specific implementation or an unknown/standalone fallback implementation depending on `IDA_MODULE` (`[fa/context.py:15-34]()`).
- **`verify_ida`**: Explicitly checks for the presence of the IDA module and raises `InvalidContextException` if absent (`[fa/context.py:36-41]()`).

### Diagram: Context Resolution Architecture

```mermaid
graph TD
    A["UserCommandInvocation"] --> B["fa/context.py:ida_context"]
    B --> C{"fa/context.py:IDA_MODULE"}
    C -- "True (Inside IDA)" --> D["ExecuteIDACommandImpl"]
    C -- "False (Standalone/ELF Loader)" --> E["fa/context.py:InvalidContextException"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```

*Title: Context Resolution and Validation Flow*

Sources: `[fa/context.py:1-51]()`, `[fa/commands/verify_opcode.py:42]()`

---

## Argument Parsing (`fa/utils.py`)

Firmware Analysis commands parse user input strings into argument structures. To prevent command line argument errors from terminating the entire interpreter session (which defaults to calling `sys.exit()`), `fa/utils.py` implements a custom argument parser.

### `ArgumentParserNoExit`

`ArgumentParserNoExit` inherits from `argparse.ArgumentParser` and overrides the `error` method to raise a `ValueError` instead of exiting the process (`[fa/utils.py:92-94]()`).

```python
class ArgumentParserNoExit(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError(message)
```
*(Cited from `[fa/utils.py:92-94]()`)*

This allows the `FaInterp` engine to catch syntax or argument errors during command evaluation, report them gracefully, and continue processing subsequent interpreter instructions.

### Diagram: Command Line Space to Argument Parser Entities

```mermaid
graph TD
    CLI["UserCommandInputSpace"] --> PE["fa/utils.py:ArgumentParserNoExit"]
    PE --> |"Error Encountered"| VE["Python:ValueError"]
    PE --> |"Success"| NS["Namespace:ParsedArguments"]
    NS --> OA["fa/utils.py:add_operand_args"]
    NS --> RD["fa/utils.py:create_regs_description_from_args"]

    style CLI fill:#fff,stroke:#000,stroke-width:1px
    style PE fill:#fff,stroke:#000,stroke-width:1px
    style VE fill:#fff,stroke:#000,stroke-width:1px
    style NS fill:#fff,stroke:#000,stroke-width:1px
    style OA fill:#fff,stroke:#000,stroke-width:1px
    style RD fill:#fff,stroke:#000,stroke-width:1px
```

*Title: Mapping User Input to Argument Parsing Entities*

Sources: `[fa/utils.py:92-146]()`, `[fa/commands/verify_opcode.py:33-39]()`

---

## Byte Search and Memory Helpers (`fa/utils.py`)

When running outside of IDA Pro (such as in standalone ELF loading or unit tests), `fa/utils.py` provides pure-Python fallbacks for scanning memory segments and reading byte arrays.

### Key Functions

- **`index_of`**: Safe wrapper around list/bytearray index lookup returning `-1` on `ValueError` (`[fa/utils.py:25-29]()`).
- **`find_raw`**: Searches for byte patterns (`needle`) across provided memory segments or delegates to IDA-optimized regex/byte search functions when `IDA_MODULE` is active (`[fa/utils.py:32-56]()`).
- **`ida_find_all`**: Handles compatibility differences between IDA Pro versions (< 9 vs >= 9) using `idc.find_binary` or `ida_bytes.find_bytes` (`[fa/utils.py:58-69]()`).
- **`read_memory`**: Reads memory of a given size from an effective address (`ea`), querying `idc.get_bytes` in IDA or slicing segment dictionaries in standalone mode (`[fa/utils.py:71-79]()`).

Sources: `[fa/utils.py:25-79]()`

---

## Result Set and Operand Helpers (`fa/utils.py`)

Commands often output lists of addresses representing matched locations. To ensure uniqueness and facilitate instruction operand analysis, `fa/utils.py` defines several decorators and operand utilities.

### Generators and Decorators
- **`yield_unique`**: A generator wrapper decorator that maintains a `seen` set (`results`) to suppress duplicate address yields (`[fa/utils.py:81-89]()`). Used widely across search and verification commands (e.g., `verify_opcode` at `[fa/commands/verify_opcode.py:43]()`).

### Operand and Register Utilities
- **`add_operand_args`**: Dynamically adds arguments `--op0` through `--op5` to an `argparse.ArgumentParser` instance (`[fa/utils.py:133-136]()`).
- **`create_regs_description_from_args`**: Parses operand arguments into structured register descriptions for instruction verification (`[fa/utils.py:138-145]()`).
- **`size_of_operand` / `get_operand_width`**: Maps IDA operand data types (`op.dtype`) to byte sizes (`[fa/utils.py:148-166]()`).
- **`resolve_expr`**: Evaluates string expressions as integers or resolves symbol names to effective addresses via `idc.get_name_ea_simple` (`[fa/utils.py:169-179]()`).
- **`parse_displacement_syntax`**: Parses register displacement strings (e.g., `r0+4` or `sp-8`) into component register numbers and offset values (`[fa/utils.py:195-227]()`).

Sources: `[fa/utils.py:81-227]()`, `[fa/commands/verify_opcode.py:33-43]()`

---

# Page: Type System: fa_types

# Type System: fa_types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fa/commands/set_struct_member.py](fa/commands/set_struct_member.py)
- [fa/commands/union.py](fa/commands/union.py)
- [fa/commands/verify_str.py](fa/commands/verify_str.py)
- [fa/fa_types.py](fa/fa_types.py)
- [fa/signatures/test-project-ida/add_structs.py](fa/signatures/test-project-ida/add_structs.py)
- [fa/signatures/test-project-ida/explore.py](fa/signatures/test-project-ida/explore.py)

</details>



## Purpose and Scope
The `fa_types` module (`fa/fa_types.py`) provides an object-oriented abstraction layer over IDA Pro's low-level type information database (IDB) APIs (`idc`, `ida_typeinf`, `ida_bytes`, and `ida_auto`). It defines high-level wrappers for creating, modifying, and committing custom enumerations, structures, struct members, and global constants to a binary analysis database.

Sources: `[fa/fa_types.py:1-96]()`

---

## Class Hierarchy and Core Abstractions
The type system centers around an abstract base class `FaType` which establishes a uniform interface for checking existence within an IDB and committing definitions (`update_idb`) `[fa/fa_types.py:30-42]()`.

```mermaid
classDiagram
    direction TB
    class FaType {
        #_name : str
        +__init__(name)
        +get_name() str
        +exists() bool
        +update_idb()* void
    }
    class FaEnum {
        -_values : dict
        +__init__(name)
        +add_value(name, value) void
        +update_idb() void
    }
    class FaStruct {
        +Field : namedtuple
        -_fields : list
        +__init__(name)
        +add_field(name, type_, offset) void
        +update_idb(delete_existing_members) void
    }
    FaType <|-- FaEnum : inherits
    FaType <|-- FaStruct : inherits
```
*Diagram 1: Inheritance hierarchy mapping natural type concepts to `FaType`, `FaEnum`, and `FaStruct` code entities.*

Sources: `[fa/fa_types.py:30-90]()`

### `FaType` Base Class
* **`__init__(self, name)`**: Initializes the type wrapper with a given symbol name `[fa/fa_types.py:30-32]()`.
* **`get_name(self)`**: Returns the string identifier of the type `[fa/fa_types.py:34-35]()`.
* **`exists(self)`**: Queries `idc.get_struc_id` to determine whether the structure exists in the current IDB session `[fa/fa_types.py:37-38]()`.
* **`update_idb(self)`**: Pure virtual method implemented by subclasses to push changes into IDA `[fa/fa_types.py:40-42]()`.

Sources: `[fa/fa_types.py:30-43]()`

### `FaEnum` Implementation
`FaEnum` inherits from `FaType` and manages enumeration definitions and their respective members `[fa/fa_types.py:45-63]()`.
* **`add_value(self, name, value)`**: Registers a key-value mapping in an internal `_values` dictionary `[fa/fa_types.py:50-51]()`.
* **`update_idb(self)`**: Retrieves or creates the enumeration via `idc.get_enum` and `idc.add_enum`, sorts the registered keys, and populates the enum members using `idc.add_enum_member` `[fa/fa_types.py:53-63]()`.

Sources: `[fa/fa_types.py:45-64]()`

### `FaStruct` Implementation
`FaStruct` inherits from `FaType` and manages structured data layouts `[fa/fa_types.py:65-91]`.
* **`Field`**: A `namedtuple` containing `name`, `type`, and `offset` attributes `[fa/fa_types.py:66]()`.
* **`add_field(self, name, type_, offset)`**: Appends a field specification to the internal `_fields` list with a default offset of `0xffffffff` (auto-placement) `[fa/fa_types.py:72-74]()`.
* **`update_idb(self, delete_existing_members=True)`**: Manages structure creation or retrieval via `idc.get_struc_id` and `idc.add_struc` `[fa/fa_types.py:75-79]()`. If `delete_existing_members` is enabled, it invokes `del_struct_members` to purge old layouts `[fa/fa_types.py:80-82]()`. It then iterates through fields, adds them via `idc.add_struc_member`, sets member types via `idc.SetType`, and invokes `ida_auto.auto_wait()` to synchronize IDA's analysis queue `[fa/fa_types.py:84-90]()`.

Sources: `[fa/fa_types.py:65-91]()`

---

## IDB Commitment Flow and Member Deletion
When committing structure layouts, existing members can be selectively pruned to prevent collision. The helper function `del_struct_members` utilizes `ida_typeinf` to clear type information within specified byte offsets `[fa/fa_types.py:16-27]()`.

```mermaid
sequenceDiagram
    participant User as "User/Script"
    participant Struct as "FaStruct"
    participant Del as "del_struct_members"
    participant IDC as "idc / ida_typeinf"
    participant Auto as "ida_auto"

    User->>Struct: update_idb(delete_existing_members=True)
    Struct->>IDC: get_struc_id(_name)
    alt Struct does not exist
        IDC-->>Struct: BADADDR
        Struct->>IDC: add_struc(BADADDR, _name, 0)
    else Struct exists
        Struct->>Del: del_struct_members(sid, 0, 0xffffffff)
        Del->>IDC: find_udm / del_udms()
    end
    loop For each Field in _fields
        Struct->>IDC: add_struc_member(sid, f.name, f.offset, ...)
        Struct->>IDC: SetType(member_struct_id, f.type)
    end
    Struct->>Auto: auto_wait()
    Auto-->>User: IDB updated and analyzed
```
*Diagram 2: Control flow for committing structure definitions and pruning existing members.*

Sources: `[fa/fa_types.py:16-27]`, `[fa/fa_types.py:75-91]()`

---

## Global Constants
Global constants are handled through a convenience wrapper `add_const` that groups constants into a shared enumeration named `FA_CONSTS` `[fa/fa_types.py:93-96]()`.

* **`add_const(name, value)`**: Instantiates an `FaEnum` for `'FA_CONSTS'`, registers the constant name and value, and immediately commits it to the IDB `[fa/fa_types.py:93-96]()`.

Sources: `[fa/fa_types.py:93-96]()`

---

## Integration with Commands and Test Projects
The `fa_types` primitives are utilized across signature definition scripts and interactive command execution modules.

### Database Mutation Commands
The `set-struct-member` command (`fa/commands/set_struct_member.py`) directly invokes `FaStruct` to dynamically inject fields into structures during analysis pipelines without clearing existing schema elements `[fa/commands/set_struct_member.py:13-18]()`.

```python
def set_struct_member(addresses, struct_name, member_name, member_type):
    for ea in addresses:
        enum = fa_types.FaStruct(struct_name)
        enum.add_field(member_name, member_type, offset=ea)
        enum.update_idb(delete_existing_members=False)
    return addresses
```
Sources: `[fa/commands/set_struct_member.py:13-18]()`

### Test Project Definitions
Test suites such as `test-project-ida` utilize `fa_types` to seed custom enumerations, structures, and constants before executing signature matching passes `[fa/signatures/test-project-ida/add_structs.py:4-19]()`.

```python
def run(interpreter):
    fa_types.add_const('CONST7', 7)
    fa_types.add_const('CONST8', 8)

    foo_e = fa_types.FaEnum('foo_e')
    foo_e.add_value('val2', 2)
    foo_e.add_value('val1', 1)
    foo_e.update_idb()

    special_struct_t = fa_types.FaStruct('special_struct_t')
    special_struct_t.add_field('member1', 'const char *')
    ...
    special_struct_t.update_idb()
```
Sources: `[fa/signatures/test-project-ida/add_structs.py:4-19]()`

---

# Page: Command Reference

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

# Page: Search Commands

# Search Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fa/commands/find_bytes.py](fa/commands/find_bytes.py)
- [fa/commands/find_immediate.py](fa/commands/find_immediate.py)
- [fa/commands/find_str.py](fa/commands/find_str.py)
- [fa/commands/keystone_find_opcodes.py](fa/commands/keystone_find_opcodes.py)
- [fa/commands/keystone_verify_opcodes.py](fa/commands/keystone_verify_opcodes.py)
- [fa/commands/locate.py](fa/commands/locate.py)
- [fa/commands/make_comment.py](fa/commands/make_comment.py)
- [fa/commands/set_name.py](fa/commands/set_name.py)
- [fa/commands/verify_name.py](fa/commands/verify_name.py)
- [fa/commands/verify_ref.py](fa/commands/verify_ref.py)
- [fa/commands/verify_segment.py](fa/commands/verify_segment.py)
- [fa/commands/xref.py](fa/commands/xref.py)
- [fa/commands/xrefs_to.py](fa/commands/xrefs_to.py)

</details>



## Purpose and Scope
Search commands in Firmware Analysis (`fa`) form the entry points for result-sets. They allow operators to query binaries and disassembler databases (`IDB`) for raw byte patterns, strings, immediate values, symbol names, compiled opcodes (via the Keystone engine), and cross-references. All search commands adhere to the standard `fa/commands` module convention, implementing a `get_parser()` function returning an `ArgumentParserNoExit` and a `run()` execution entry point.

Sources: `[fa/commands/find_bytes.py:1-37]`, `[fa/commands/xrefs_to.py:1-53]()`

---

## Byte, String, and Immediate Searches

### `find-bytes`
The `find-bytes` command scans loaded segments for arbitrary byte sequences provided as space-separated hex strings. 

- **Implementation**: `fa/commands/find_bytes.py` exposes `find_bytes()` which unhexlifys the input pattern and delegates to `utils.find_raw()` `[fa/commands/find_bytes.py:29-31]()`. The `run()` function appends discovered matches to the existing address result set `[fa/commands/find_bytes.py:34-36]()`.
- **Parser**: Uses an argument parser with `RawTextHelpFormatter` expecting a single `hex_str` argument `[fa/commands/find_bytes.py:21-26]()`.

Sources: `[fa/commands/find_bytes.py:1-36]()`

### `find-str`
The `find-str` command extends the string-matching capabilities by wrapping byte searches.

- **Implementation**: `fa/commands/find_str.py` defines `find_str()` and `run()`, converting text strings into hex representations using `binascii.hexlify` `[fa/commands/find_str.py:33-49]()`. If `--null-terminated` is passed, a trailing `00` byte is appended to the hex pattern before invoking `find_bytes.run()` `[fa/commands/find_str.py:46-49]()`.

Sources: `[fa/commands/find_str.py:1-49]()`

### `find-immediate`
The `find-immediate` command searches for instruction immediate values matching IDA's immediate representation syntax.

- **Implementation**: `fa/commands/find_immediate.py` utilizes IDA Pro's `ida_search.find_imm()` API within an `@context.ida_context` decorated generator `[fa/commands/find_immediate.py:32-41]()`. Expressions are evaluated dynamically if passed as strings `[fa/commands/find_immediate.py:34-35]()`.

Sources: `[fa/commands/find_immediate.py:1-45]()`

```mermaid
graph TD
    A["User Command String"] -->|fa/commands/find_bytes.py| B["find_bytes"]
    A2["User Command String"] -->|fa/commands/find_str.py| C["find_str"]
    A3["User Command String"] -->|fa/commands/find_immediate.py| D["find_immediate"]
    B --> E["fa.utils.find_raw"]
    C --> B
    D --> F["ida_search.find_imm"]
    E --> G["Result-Set Addresses"]
    F --> G
```
Sources: `[fa/commands/find_bytes.py:29-37]`, `[fa/commands/find_str.py:33-50]`, `[fa/commands/find_immediate.py:32-45]()`

---

## Symbol and Location Resolution

### `locate`
The `locate` command resolves symbol names to virtual addresses within the disassembler database.

- **Implementation**: `fa/commands/locate.py` iterates over provided names, calling `locate_single()` which wraps `idc.get_name_ea_simple()` under the `@context.ida_context` decorator `[fa/commands/locate.py:33-44]()`. Unresolved symbols returning `idc.BADADDR` are filtered out.

Sources: `[fa/commands/locate.py:1-48]()`

---

## Assembler-Assisted Search

### `keystone-find-opcodes`
The `keystone-find-opcodes` command compiles assembly instructions into raw machine code using the Keystone assembler engine and subsequently searches the binary for occurrences.

- **Implementation**: `fa/commands/keystone_find_opcodes.py` initializes a `Ks` instance with user-specified architecture and mode constants `[fa/commands/keystone_find_opcodes.py:45-52]`. If `--bele` is set, endianness is derived from the interpreter state (`interpreter.endianity`) `[fa/commands/keystone_find_opcodes.py:48-50]()`. The assembled byte buffer is hex-encoded and passed directly to `find_bytes.run()` `[fa/commands/keystone_find_opcodes.py:53-56]()`.

```mermaid
graph TD
    A["keystone-find-opcodes CLI Args"] --> B["fa/commands/keystone_find_opcodes.py:run"]
    B --> C["keystone.Ks Compilation"]
    C --> D["binascii.hexlify"]
    D --> E["fa/commands/find_bytes.py:run"]
    E --> F["Result-Set Addresses"]
```
Sources: `[fa/commands/keystone_find_opcodes.py:1-56]()`

---

## Cross-Reference Searches

### `xref`
The `xref` command retrieves all cross-references pointing to the addresses currently present in the active result-set.

- **Implementation**: `fa/commands/xref.py` defines `xref()` generator using `idautils.XrefsTo()` under the `@context.ida_context` decorator, yielding the source address (`ref.frm`) for each reference `[fa/commands/xref.py:16-21]()`.

Sources: `[fa/commands/xref.py:1-24]()`

### `xrefs-to`
The `xrefs-to` command provides advanced searching for cross-references targeting a specific named symbol or byte sequence, with options for boolean set operations (`--or`, `--and`) and function prologue normalization.

- **Implementation**: `fa/commands/xrefs_to.py` resolves target occurrences via `idc.LocByName` or `utils.ida_find_all()` `[fa/commands/xrefs_to.py:28-32]()`. For each occurrence, it collects inbound references using `idautils.XrefsTo()` `[fa/commands/xrefs_to.py:35-36]()`. If `--function-start` is enabled, addresses are normalized to function prologues using `function_start.get_function_start()` `[fa/commands/xrefs_to.py:38-40]()`.

```mermaid
graph TD
    A["fa/commands/xrefs_to.py:run"] --> B{"args.name specified?"}
    B -- Yes --> C["idc.LocByName"]
    B -- No --> D["utils.ida_find_all"]
    C --> E["idautils.XrefsTo Loop"]
    D --> E
    E --> F{"args.function_start?"}
    F -- Yes --> G["function_start.get_function_start"]
    F -- No --> H["Collect ref.frm"]
    G --> H
    H --> I{"--or / --and logic"}
    I --> J["Return Final Address List"]
```
Sources: `[fa/commands/xrefs_to.py:1-53]()`

---

## Command Reference Summary

| Command Name | Module Path | Core API / Dependency | Key Arguments |
| --- | --- | --- | --- |
| `find-bytes` | `fa/commands/find_bytes.py` | `utils.find_raw` | `hex_str` |
| `find-str` | `fa/commands/find_str.py` | `find_bytes.find_bytes` | `hex_str`, `--null-terminated` |
| `find-immediate` | `fa/commands/find_immediate.py` | `ida_search.find_imm` | `expression` |
| `locate` | `fa/commands/locate.py` | `idc.get_name_ea_simple` | `name` (nargs='+') |
| `keystone-find-opcodes`| `fa/commands/keystone_find_opcodes.py` | `keystone.Ks`, `find_bytes` | `arch`, `mode`, `code`, `--bele`, `--or` |
| `xref` | `fa/commands/xref.py` | `idautils.XrefsTo` | None |
| `xrefs-to` | `fa/commands/xrefs_to.py` | `idautils.XrefsTo`, `idc.LocByName` | `--function-start`, `--or`, `--and`, `--name`, `--bytes` |

Sources: `[fa/commands/find_bytes.py:1-37]`, `[fa/commands/find_str.py:1-50]`, `[fa/commands/find_immediate.py:1-46]`, `[fa/commands/locate.py:1-49]`, `[fa/commands/keystone_find_opcodes.py:1-57]`, `[fa/commands/xref.py:1-25]`, `[fa/commands/xrefs_to.py:1-53]()`

---

# Page: Verification & Filtering Commands

# Verification & Filtering Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fa/commands/function_lines.py](fa/commands/function_lines.py)
- [fa/commands/goto_ref.py](fa/commands/goto_ref.py)
- [fa/commands/max_xrefs.py](fa/commands/max_xrefs.py)
- [fa/commands/min_xrefs.py](fa/commands/min_xrefs.py)
- [fa/commands/most_common.py](fa/commands/most_common.py)
- [fa/commands/single.py](fa/commands/single.py)
- [fa/commands/sort.py](fa/commands/sort.py)
- [fa/commands/unique.py](fa/commands/unique.py)
- [fa/commands/verify_aligned.py](fa/commands/verify_aligned.py)
- [fa/commands/verify_bytes.py](fa/commands/verify_bytes.py)
- [fa/commands/verify_opcode.py](fa/commands/verify_opcode.py)
- [fa/commands/verify_operand.py](fa/commands/verify_operand.py)
- [fa/commands/verify_single.py](fa/commands/verify_single.py)
- [fa/utils.py](fa/utils.py)

</details>



## Purpose and Scope
This page details the implementation and execution semantics of the verification and filtering command suite within the FA (Firmware Analysis) framework. These commands operate on the current address result-set pipeline, taking an iterable of addresses (instruction pointers, offsets, or data locations) and narrowing, validating, sorting, or reducing them based on byte patterns, disassembled instruction mnemonics, operands, cross-references, or set uniqueness constraints.

Sources: `[fa/commands/verify_bytes.py:1-44]`, `[fa/commands/verify_opcode.py:1-64]`, `[fa/commands/unique.py:1-22]()`

---

## Utility Infrastructure for Verification (`fa/utils.py`)
Verification commands heavily rely on common helper routines defined in `fa/utils.py` to parse command-line options, read target binary memory, and normalize instruction register/operand descriptions.

*   `ArgumentParserNoExit`: Subclass of `argparse.ArgumentParser` that overrides `error()` to raise a `ValueError` instead of calling `sys.exit()`, allowing interactive or scripted error containment `[fa/utils.py:92-95]()`.
*   `read_memory(segments, ea, size)`: Fetches raw bytes from the specified effective address (`ea`) for a given `size`, supporting both IDA Pro (`idc.get_bytes`) and standalone segment dictionaries `[fa/utils.py:71-79]()`.
*   `create_regs_description_from_args(args)`: Extracts operand constraints (`--op0`, `--op1`, etc.) from parsed command arguments and generates register/value expectation tuples `[fa/utils.py:138-145]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
    CLI["verify-opcode mov --op1 r2"]
    end

    subgraph "Code Entity Space"
    PARSER["fa/commands/verify_opcode.py:get_parser()"] --> ARGS["fa/utils.py:create_regs_description_from_args()"]
    ARGS --> EXEC["fa/commands/verify_opcode.py:verify_opcode()"]
    EXEC --> IDA["idc.print_insn_mnem & idc.get_operand_value"]
    end

    CLI --> PARSER

    style CLI fill:#none,stroke:#333,stroke-width:2px
    style PARSER fill:#none,stroke:#333,stroke-width:2px
    style ARGS fill:#none,stroke:#333,stroke-width:2px
    style EXEC fill:#none,stroke:#333,stroke-width:2px
    style IDA fill:#none,stroke:#333,stroke-width:2px
```
*Figure 1: Bridging Natural Language Command Space to Code Entity Space for Opcode Verification.*

Sources: `[fa/utils.py:71-95]`, `[fa/utils.py:133-145]`, `[fa/commands/verify_opcode.py:33-40]()`

---

## Byte and Instruction Verification Commands

### `verify-bytes`
The `verify-bytes` command filters the result-set by reading raw bytes at each candidate address and matching them against a provided hexadecimal string sequence.

*   **Parser & Execution:** Defined in `[fa/commands/verify_bytes.py:18-43]()`. It accepts a single `hex_str` argument.
*   **Logic:** Converts hex space-separated tokens into binary via `binascii.unhexlify`, then filters addresses where `utils.read_memory(segments, ea, len(magic)) == magic` `[fa/commands/verify_bytes.py:26-30]()`.

### `verify-opcode`
Reduces the result-set to addresses whose disassembled instruction mnemonic matches one of the provided mnemonics, with optional operand constraints.

*   **Parser & Execution:** Defined in `[fa/commands/verify_opcode.py:33-63]()`. Uses `utils.add_operand_args(p)` to accept `--op0` through `--op5` `[fa/utils.py:133-136]()`.
*   **Logic:** Iterates through `addresses`, retrieves the instruction mnemonic via `idc.print_insn_mnem(ea).lower()`, validates against `mnems`, and checks operand values using `utils.compare_operand()` `[fa/commands/verify_opcode.py:46-58]()`.

### `verify-operand`
Similar to `verify-opcode`, but explicitly targets instruction mnemonic and operand value matching without dynamic multi-operand parser helpers.

*   **Parser & Execution:** Defined in `[fa/commands/verify_operand.py:32-78]()`. Accepts `name` (mnemonic) and `--op0`, `--op1`, `--op2` flags.
*   **Logic:** Evaluates operand integers or expressions using `idc.get_operand_value(address, index)` and checks membership against expected values `[fa/commands/verify_operand.py:45-68]()`.

```mermaid
graph TD
    InputAddresses["Addresses Result-Set"] --> Loop["For each ea in Addresses"]
    Loop --> CheckMnem["idc.print_insn_mnem(ea)"]
    CheckMnem --> Match{"Matches Mnemonic?"}
    Match -- "No" --> Drop["Discard Address"]
    Match -- "Yes" --> CheckOps{"Operand Constraints?"}
    CheckOps -- "None" --> Yield["Yield ea"]
    CheckOps -- "Present" --> EvalOps["utils.compare_operand()"]
    EvalOps --> YieldValid{"Valid?"}
    YieldValid -- "Yes" --> Yield
    YieldValid -- "No" --> Drop

    style InputAddresses fill:#none,stroke:#333,stroke-width:2px
    style Loop fill:#none,stroke:#333,stroke-width:2px
    style CheckMnem fill:#none,stroke:#333,stroke-width:2px
    style Match fill:#none,stroke:#333,stroke-width:2px
    style Drop fill:#none,stroke:#333,stroke-width:2px
    style CheckOps fill:#none,stroke:#333,stroke-width:2px
    style Yield fill:#none,stroke:#333,stroke-width:2px
    style EvalOps fill:#none,stroke:#333,stroke-width:2px
    style YieldValid fill:#none,stroke:#333,stroke-width:2px
```
*Figure 2: Data Flow through `verify-opcode` Execution Pipeline.*

Sources: `[fa/commands/verify_bytes.py:1-44]`, `[fa/commands/verify_opcode.py:1-64]`, `[fa/commands/verify_operand.py:1-79]`, `[fa/utils.py:133-136]()`

---

## Result-Set Filtering, Uniqueness, and Ordering Commands

### `unique`
Removes duplicate addresses from the current result-set while preserving (or flattening) set uniqueness.

*   **Parser & Execution:** Defined in `[fa/commands/unique.py:14-22]()`.
*   **Logic:** Casts the incoming address list to a `set` and back to a `list`: `list(set(addresses))` `[fa/commands/unique.py:22]`.

### `sort`
Sorts the current result-set in ascending numerical order.

*   **Parser & Execution:** Defined in `[fa/commands/sort.py:14-27]()`.
*   **Logic:** Calls Python's built-in `addresses.sort()` on the list in-place and returns it `[fa/commands/sort.py:22-23]()`.

### `single`
Extracts a single result from the result-set at a specific zero-based index.

*   **Parser & Execution:** Defined in `[fa/commands/single.py:14-30]()`. Accepts an `index` argument (default `'0'`).
*   **Logic:** Evaluates the index argument via `eval(args.index)` and returns `[addresses[index]]` if within bounds, otherwise returns an empty list `[fa/commands/single.py:22-26]()`.

### `verify-single`
Validates that the result-set contains exactly one element.

*   **Parser & Execution:** Defined in `[fa/commands/verify_single.py:19-31]()`.
*   **Logic:** Returns `addresses` if `len(addresses) == 1`, else returns `[]` `[fa/commands/verify_single.py:26-27]()`.

### `most-common`
Identifies and returns the address that appears with the highest frequency in the result-set.

*   **Parser & Execution:** Defined in `[fa/commands/most_common.py:14-29]()`.
*   **Logic:** Uses `max(set(addresses), key=addresses.count)` to find the mode of the result distribution `[fa/commands/most_common.py:25]()`.

### `max-xrefs` / `min-xrefs`
Scans the result-set to find the address with the maximum or minimum number of inbound cross-references (`XrefsTo`).

*   **Parser & Execution:** Defined in `[fa/commands/max_xrefs.py:9-32]()`.
*   **Logic:** Iterates over addresses, queries `idautils.XrefsTo(address)` to count referencing instructions (`ref.frm`), and selects the extremum using `max()` or `min()` keys `[fa/commands/max_xrefs.py:18-26]()`.

Sources: `[fa/commands/unique.py:1-22]`, `[fa/commands/sort.py:1-28]`, `[fa/commands/single.py:1-31]`, `[fa/commands/verify_single.py:1-32]`, `[fa/commands/most_common.py:1-29]`, `[fa/commands/max_xrefs.py:1-32]()`

---

## Command Summary Table

| Command Name | Module Path | Primary Operation | Key Dependencies |
| :--- | :--- | :--- | :--- |
| `verify-bytes` | `fa/commands/verify_bytes.py` | Filters addresses by matching raw byte sequences | `utils.read_memory` |
| `verify-opcode` | `fa/commands/verify_opcode.py` | Filters by mnemonic and optional register operands | `idc.print_insn_mnem`, `utils.compare_operand` |
| `verify-operand` | `fa/commands/verify_operand.py` | Filters by instruction name and operand indices | `idc.get_operand_value` |
| `unique` | `fa/commands/unique.py` | Deduplicates address lists | Python `set` |
| `sort` | `fa/commands/sort.py` | Sorts addresses ascending | Python `list.sort()` |
| `single` | `fa/commands/single.py` | Selects element at index `N` | `eval(args.index)` |
| `verify-single` | `fa/commands/verify_single.py` | Asserts result-set length equals 1 | `len(addresses)` |
| `most-common` | `fa/commands/most_common.py` | Finds mode (most frequent address) | `addresses.count` |
| `max-xrefs` | `fa/commands/max_xrefs.py` | Finds address with highest inbound xref count | `idautils.XrefsTo` |

Sources: `[fa/commands/verify_bytes.py:1-44]`, `[fa/commands/verify_opcode.py:1-64]`, `[fa/commands/verify_operand.py:1-79]`, `[fa/commands/unique.py:1-22]`, `[fa/commands/sort.py:1-28]`, `[fa/commands/single.py:1-31]`, `[fa/commands/verify_single.py:1-32]`, `[fa/commands/most_common.py:1-29]`, `[fa/commands/max_xrefs.py:1-32]()`

---

# Page: Navigation & Result-Set Manipulation

# Navigation & Result-Set Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fa/commands/add.py](fa/commands/add.py)
- [fa/commands/add_offset_range.py](fa/commands/add_offset_range.py)
- [fa/commands/align.py](fa/commands/align.py)
- [fa/commands/argument.py](fa/commands/argument.py)
- [fa/commands/clear.py](fa/commands/clear.py)
- [fa/commands/deref_data.py](fa/commands/deref_data.py)
- [fa/commands/function_end.py](fa/commands/function_end.py)
- [fa/commands/function_start.py](fa/commands/function_start.py)
- [fa/commands/intersect.py](fa/commands/intersect.py)
- [fa/commands/load.py](fa/commands/load.py)
- [fa/commands/next_instruction.py](fa/commands/next_instruction.py)
- [fa/commands/offset.py](fa/commands/offset.py)
- [fa/commands/operand.py](fa/commands/operand.py)
- [fa/commands/store.py](fa/commands/store.py)
- [fa/commands/symdiff.py](fa/commands/symdiff.py)

</details>



## Purpose & Scope
This page details the implementation and usage of the navigation and result-set manipulation commands within the Firmware Analysis (FA) framework (`fa/commands/`). These commands operate on the active result-set (an iterable of addresses or integer values) managed by the `FaInterp` execution engine [2.1](). They allow analysts to shift offsets, extract instruction operands, traverse functions, store/load variables, and perform set-theoretic operations (intersection, union, symmetric difference) across execution states.

---

## 1. Offset & Value Generation Commands
Commands in this category modify individual addresses within the current result-set by applying arithmetic offsets, appending hardcoded values, or generating address ranges.

### `offset`
* **File:** `fa/commands/offset.py`
* **Description:** Advances each address in the current result-set by a fixed offset evaluation.
* **Implementation:** `offset()` iterates over `addresses` and yields `ea + advance_by` [fa/commands/offset.py:22-24] where `advance_by = eval(args.offset)` [fa/commands/offset.py:28].

### `add`
* **File:** `fa/commands/add.py`
* **Description:** Appends a hard-coded scalar value to the result-set list.
* **Implementation:** Returns `addresses + [eval(args.value)]` [fa/commands/add.py:23].

### `add-offset-range`
* **File:** `fa/commands/add_offset_range.py`
* **Description:** Expands each address in the result-set by generating a Python range (`start`, `end`, `step`) of offsets [fa/commands/add_offset_range.py:5-11].
* **Implementation:** `add_offset_range()` nested generator loops over each address and evaluates `range(start, end, step)` [fa/commands/add_offset_range.py:24-27].

### `align`
* **File:** `fa/commands/align.py`
* **Description:** Rounds up each address in the result-set to the nearest alignment boundary.
* **Implementation:** Computes `((ea + (value - 1)) // value) * value` [fa/commands/align.py:23].

```mermaid
graph TD
    A["Input Addresses"] --> B{Command Type}
    B -->|offset| C["ea + advance_by\nfa/commands/offset.py"]
    B -->|add| D["addresses + [value]\nfa/commands/add.py"]
    B -->|add-offset-range| E["ea + range(start, end, step)\nfa/commands/add_offset_range.py"]
    B -->|align| F["Round-up Alignment\nfa/commands/align.py"]
    C --> G["Updated Result-Set"]
    D --> G
    E --> G
    F --> G

    sub: Sources
        - fa/commands/offset.py:1-29
        - fa/commands/add.py:1-23
        - fa/commands/add_offset_range.py:1-33
        - fa/commands/align.py:1-27
```
*Sources: `fa/commands/offset.py:1-29`, `fa/commands/add.py:1-23`, `fa/commands/add_offset_range.py:1-33`, `fa/commands/align.py:1-27`*

---

## 2. Instruction & Operand Navigation
These commands inspect disassembled code structures via IDA Pro APIs (`idc` / `idautils` / `ida_typeinf`), mapping execution instruction addresses to operands, arguments, or adjacent instructions.

### `argument`
* **File:** `fa/commands/argument.py`
* **Description:** Resolves function argument assignment addresses using IDA's type information API (`ida_typeinf.get_arg_addrs`) [fa/commands/argument.py:10-35].
* **Implementation:** Decorated with `@context.ida_context` [fa/commands/argument.py:32], it queries `args[arg]` for each address in the result-set [fa/commands/argument.py:34-39].

### `operand`
* **File:** `fa/commands/operand.py`
* **Description:** Extracts specific operand values from an instruction address via `idc.get_operand_value` [fa/commands/operand.py:10-34].

### `next-instruction`
* **File:** `fa/commands/next_instruction.py`
* **Description:** Linearly searches forward or backward within a function block (`idautils.FuncItems`) for a given mnemonic and optional operand filter [fa/commands/next_instruction.py:12-76].
* **Implementation:** `_find_next_instruction()` filters instructions by mnemonic, linears direction (`backwards`), and validates operand constraints using `utils.compare_operand()` [fa/commands/next_instruction.py:48-74].

### `function-start` & `function-end`
* **Files:** `fa/commands/function_start.py`, `fa/commands/function_end.py`
* **Description:** Maps addresses to the entry (`FUNCATTR_START`) or exit (`FUNCATTR_END`) boundaries of their containing functions using `idc.get_func_attr` [fa/commands/function_start.py:23-25, fa/commands/function_end.py:31-36].

```mermaid
graph TD
    A["Result-Set Addresses"] --> B["ida_context Check\nfa/context.py"]
    B --> C{Navigation Command}
    C -->|argument| D["ida_typeinf.get_arg_addrs\nfa/commands/argument.py"]
    C -->|operand| E["idc.get_operand_value\nfa/commands/operand.py"]
    C -->|next-instruction| F["idautils.FuncItems + mnem check\nfa/commands/next_instruction.py"]
    C -->|function-start| G["idc.get_func_attr(..., FUNCATTR_START)\nfa/commands/function_start.py"]
    C -->|function-end| H["idc.get_func_attr(..., FUNCATTR_END)\nfa/commands/function_end.py"]
    D --> I["New Address Set"]
    E --> I
    F --> I
    G --> I
    H --> I

    sub: Sources
        - fa/commands/argument.py:1-45
        - fa/commands/operand.py:1-38
        - fa/commands/next_instruction.py:48-93
        - fa/commands/function_start.py:23-48
        - fa/commands/function_end.py:23-40
        - fa/context.py:1-30
```
*Sources: `fa/commands/argument.py:1-45`, `fa/commands/operand.py:1-38`, `fa/commands/next_instruction.py:48-93`, `fa/commands/function_start.py:23-48`, `fa/commands/function_end.py:23-40`, `fa/context.py:1-30`*

---

## 3. State Persistence & Result Set Set-Operations
State management commands let analysts save and recall intermediate result-sets, while set operations combine multiple variables.

### `store` & `load`
* **Files:** `fa/commands/store.py`, `fa/commands/load.py`
* **Description:** `store` saves a copy of the current result-set into an interpreter variable (`interpreter.set_variable`) [fa/commands/store.py:29]. `load` recalls a previously stored variable (`interpreter.get_variable`) [fa/commands/load.py:29].

### `intersect`, `union`, `symdiff`
* **File:** `fa/commands/intersect.py` (and related files `union.py`, `symdiff.py`, `clear.py`)
* **Description:** Combines or filters addresses across multiple stored variables or piped inputs using Python set operations (`intersection_update`, etc.).
* **Implementation (Intersect):** Retrieves variables from `interpreter`, converts them to sets, and updates intersection results iteratively [fa/commands/intersect.py:30-40].

```mermaid
graph TD
    A["Current Addresses"] -->|store name| B["Interpreter State\ninterpreter.set_variable\nfa/commands/store.py"]
    C["Interpreter State"] -->|load name| D["Loaded Addresses\ninterpreter.get_variable\nfa/commands/load.py"]
    E["Variables / Piped Inputs"] --> F{Set Operation}
    F -->|intersect| G["set.intersection_update\nfa/commands/intersect.py"]
    F -->|union| H["set.union"]
    F -->|symdiff| I["set.symmetric_difference"]
    G --> J["Result-Set Output"]
    H --> J
    I --> J

    sub: Sources
        - fa/commands/store.py:1-30
        - fa/commands/load.py:1-29
        - fa/commands/intersect.py:20-41
```
*Sources: `fa/commands/store.py:1-30`, `fa/commands/load.py:1-29`, `fa/commands/intersect.py:20-41`*

---

# Page: Database Mutation Commands

# Database Mutation Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fa/commands/make_code.py](fa/commands/make_code.py)
- [fa/commands/make_function.py](fa/commands/make_function.py)
- [fa/commands/make_literal.py](fa/commands/make_literal.py)
- [fa/commands/make_offset.py](fa/commands/make_offset.py)
- [fa/commands/make_unknown.py](fa/commands/make_unknown.py)
- [fa/commands/set_const.py](fa/commands/set_const.py)
- [fa/commands/set_enum.py](fa/commands/set_enum.py)
- [fa/commands/set_struct_member.py](fa/commands/set_struct_member.py)
- [fa/commands/set_type.py](fa/commands/set_type.py)
- [fa/commands/union.py](fa/commands/union.py)
- [fa/commands/verify_str.py](fa/commands/verify_str.py)
- [fa/fa_types.py](fa/fa_types.py)

</details>



## Purpose and Scope

Database mutation commands in FA provide the mechanism for signature scripts to modify the underlying disassembler database (IDB) or the interpreter's runtime symbol table. Operating on the current result-set (a collection of memory addresses), these commands perform operations such as creating functions, defining data structures and enums, setting types, converting operands into offsets, and registering interpreter constants. 

All mutation operations integrate closely with IDA Pro APIs via context wrappers and helper classes defined in `fa/fa_types.py` and individual command modules under `fa/commands/`.

---

## 1. Architecture of Database Mutations & Type Subsystem

Database mutations bridge the gap between abstract firmware analysis signatures and concrete disassembler states. When an interpreter evaluates a mutation command, it iterates over the active result-set addresses and executes disassembler-specific modification routines (such as `idc` or `ida_*` modules).

The underlying type system (`fa/fa_types.py`) defines abstractions for structs (`FaStruct`), enums (`FaEnum`), and base types (`FaType`) which synchronize Python object representations with IDA structures (`struct_id`, `udm_t`, etc.).

### Type System Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        NC1["set-type"]
        NC2["set-enum"]
        NC3["set-struct-member"]
        NC4["set-const"]
    end

    subgraph "Code Entity Space"
        CC1["fa/commands/set_type.py:set_type"] --> FT1["fa/fa_types.py:FaType"]
        CC2["fa/commands/set_enum.py:set_enum"] --> FT2["fa/fa_types.py:FaEnum"]
        CC3["fa/commands/set_struct_member.py:set_struct_member"] --> FT3["fa/fa_types.py:FaStruct"]
        CC4["fa/commands/set_const.py:set_const"] --> IC1["FaInterp.set_const"]
        FT2 --> IDB1["idc.add_enum"]
        FT3 --> IDB2["fa/fa_types.del_struct_members"]
    end

    NC1 --> CC1
    NC2 --> CC2
    NC3 --> CC3
    NC4 --> CC4
```
*Sources: [fa/fa_types.py:30-96](), [fa/commands/set_type.py:29-37](), [fa/commands/set_enum.py:12-18](), [fa/commands/set_struct_member.py:13-18](), [fa/commands/set_const.py:11-14]()*

---

## 2. Type and Symbol Definition Commands

Type and symbol commands manage high-level metadata assignments across result-set addresses or interpreter variables.

### `set-type`
Applies a type string or `FaType` object to all addresses in the current result-set.
* **Implementation**: Iterates over addresses and invokes `idc.SetType`, followed by `ida_auto.auto_wait()` [fa/commands/set_type.py:18-33]().
* **File**: [fa/commands/set_type.py:10-37]()

### `set-const`
Defines a named constant in the interpreter context mapped to the given address value.
* **Implementation**: Calls `interpreter.set_const(name, ea)` for each address in the result-set [fa/commands/set_const.py:11-14]().
* **File**: [fa/commands/set_const.py:4-18]()

### `set-enum`
Defines or extends an enumeration in the IDB, adding a member mapping the current address to the provided enum key.
* **Implementation**: Instantiates an `FaEnum`, registers the value via `add_value`, and commits changes to the database using `update_idb()` [fa/commands/set_enum.py:12-16]().
* **File**: [fa/commands/set_enum.py:4-21]()

### `set-struct-member`
Adds or updates a structure member field at the specified offset (derived from the result-set addresses).
* **Implementation**: Uses `FaStruct` with `delete_existing_members=False` to append fields [fa/commands/set_struct_member.py:13-18]().
* **File**: [fa/commands/set_struct_member.py:4-23]()

Sources: [fa/fa_types.py:45-96](), [fa/commands/set_type.py:10-37](), [fa/commands/set_const.py:4-18](), [fa/commands/set_enum.py:4-21](), [fa/commands/set_struct_member.py:4-23]()

---

## 3. Disassembly and Representation Conversion Commands

Conversion commands mutate raw bytes at result-set addresses into typed disassembler entities like code instructions, functions, literals, offsets, or unknown byte blocks.

### Disassembly Mutation Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        M1["make-code"]
        M2["make-function"]
        M3["make-literal"]
        M4["make-offset"]
        M5["make-unknown"]
    end

    subgraph "Code Entity Space"
        C1["fa/commands/make_code.py:make_code"] --> API1["idc.create_insn"]
        C2["fa/commands/make_function.py:make_function"] --> API2["ida_funcs.add_func"]
        C3["fa/commands/make_literal.py:make_literal"] --> API3["idc.create_strlit"]
        C4["fa/commands/make_offset.py:make_offset"] --> API4["ida_offset.op_offset"]
        C5["fa/commands/make_unknown.py:make_unknown"] --> API5["ida_bytes.del_items"]
    end

    M1 --> C1
    M2 --> C2
    M3 --> C3
    M4 --> C4
    M5 --> C5
```
*Sources: [fa/commands/make_code.py:15-19](), [fa/commands/make_function.py:15-19](), [fa/commands/make_literal.py:15-19](), [fa/commands/make_offset.py:34-48](), [fa/commands/make_unknown.py:15-19]*

### Command Reference Table

| Command Name | Module File | Core API Function | Description |
| :--- | :--- | :--- | :--- |
| `make-code` | `fa/commands/make_code.py` | `idc.create_insn(ea)` | Converts bytes at target addresses into valid instruction blocks. |
| `make-function` | `fa/commands/make_function.py` | `ida_funcs.add_func(ea)` | Defines a function beginning at each address in the result-set. |
| `make-literal` | `fa/commands/make_literal.py` | `idc.create_strlit(ea, idc.BADADDR)` | Converts data at addresses into string literals or constant data items. |
| `make-offset` | `fa/commands/make_offset.py` | `ida_offset.op_offset(ea, 0, ...)` | Transforms operands into offset references based on specified length (`-l`). |
| `make-unknown` | `fa/commands/make_unknown.py` | `ida_bytes.del_items(ea)` | Clears analysis items at addresses, returning them to undefined raw bytes. |

Sources: [fa/commands/make_code.py:1-23](), [fa/commands/make_function.py:1-23](), [fa/commands/make_literal.py:1-23](), [fa/commands/make_offset.py:1-52](), [fa/commands/make_unknown.py:1-23]()

---

# Page: Control Flow & Debug Commands

# Control Flow & Debug Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fa/commands/b.py](fa/commands/b.py)
- [fa/commands/find_bytes_ida.py](fa/commands/find_bytes_ida.py)
- [fa/commands/if.py](fa/commands/if.py)
- [fa/commands/if_not.py](fa/commands/if_not.py)
- [fa/commands/print.py](fa/commands/print.py)
- [fa/commands/python_if.py](fa/commands/python_if.py)
- [fa/commands/run.py](fa/commands/run.py)
- [fa/commands/stop_if_empty.py](fa/commands/stop_if_empty.py)
- [fa/commands/trace.py](fa/commands/trace.py)

</details>



## Purpose and Scope
This section covers the control flow mechanisms, debugging primitives, and program counter (PC) manipulation semantics within the FA interpreter. These commands dictate how signature scripts sequence their operations, evaluate conditions, handle branching, debug execution state, and invoke external or nested signature files.

---

## 1. Unconditional Branching (`b`)
The `b` command performs an unconditional branch to a specified label within the script.

### Implementation
When executed, `b` updates the interpreter's program counter to point directly to the target label using `interpreter.set_pc(args.label)`. Because the interpreter core increments the PC by 1 after every instruction, the command immediately decrements the PC via `interpreter.dec_pc()` to ensure that the instruction at the target label is processed next.

* **File:** `fa/commands/b.py`
* **Key Function:** `run(segments, args, addresses, interpreter=None, **kwargs)` [fa/commands/b.py:28-32]()

### Example
```text
results = []

add 1
-> b skip
add 2
label skip
add 3

results = [1, 3]
```

Sources: `fa/commands/b.py`

---

## 2. Conditional Branching (`if` & `if-not`)
Conditional commands evaluate an inline FA command or expression against the current result-set and branch if the evaluation condition evaluates to true (`if`) or false (`if-not`).

### Implementation
* **`if` (`fa/commands/if.py`):** Runs a sub-instruction against a copy of the current `addresses` result-set using `interpreter.find_from_instructions_list()`. If the resulting address list is non-empty, the PC is redirected to the target label.
* **`if-not` (`fa/commands/if_not.py`):** Evaluates the condition similarly, but branches to the target label if the resulting address list *is* empty (`len(...) == 0`).

Both commands adjust the PC similarly to `b`, setting it to the target label and decrementing to account for the loop's automatic PC increment.

```mermaid
graph TD
    A["Instruction Execution"] --> B{"Command: if or if-not"}
    B -->|run| C["interpreter.find_from_instructions_list"]
    C --> D{"Evaluate Result Length"}
    D -->|If Condition Met| E["interpreter.set_pc(args.label)"]
    E --> F["interpreter.dec_pc()"]
    D -->|Condition Not Met| G["Proceed to Next Instruction"]
    F --> G

    sub-graph Code_Entities ["Code Entities"]
    B -->|"fa/commands/if.py:32"| C
    B -->|"fa/commands/if_not.py:32"| C
    E -->|"fa/commands/if.py:35"| E
    end
```

* **Files:** `fa/commands/if.py`, `fa/commands/if_not.py`
* **Key Functions:**
  * `run` in `fa/commands/if.py` [fa/commands/if.py:32-39]()
  * `run` in `fa/commands/if_not.py` [fa/commands/if_not.py:32-39]()

Sources: `fa/commands/if.py`, `fa/commands/if_not.py`

---

## 3. Python-based Conditionals (`python-if`)
`python-if` enables dynamic branching by evaluating arbitrary Python expressions in the context of the interpreter's current variables.

### Implementation
The command takes a Python expression string (`cond`) and evaluates it using Python's built-in `eval()` function, passing in all current interpreter variables fetched via `interpreter.get_all_variables()`. If the expression evaluates to truthy, it modifies the PC to jump to the specified label.

* **File:** `fa/commands/python_if.py`
* **Key Function:** `run(segments, args, addresses, interpreter=None, **kwargs)` [fa/commands/python_if.py:35-40]()

Sources: `fa/commands/python_if.py`

---

## 4. Termination Control (`stop-if-empty`)
`stop-if-empty` inspects the active result-set and halts script execution if no addresses remain.

### Implementation
If the current length of `addresses` is zero, it sets the program counter to a high sentinel value (`0xffffffff`), effectively forcing the interpreter to exit or terminate the current signature script evaluation early.

* **File:** `fa/commands/stop_if_empty.py`
* **Key Function:** `run(segments, args, addresses, interpreter=None, **kwargs)` [fa/commands/stop_if_empty.py:24-29]()

Sources: `fa/commands/stop_if_empty.py`

---

## 5. Sub-Signature Execution (`run`)
The `run` command invokes an external or nested signature file by name during interpreter execution.

### Implementation
It calls `interpreter.find_from_sig_path(args.name)` to execute the referenced signature file and returns an empty result set to the active pipeline.

* **File:** `fa/commands/run.py`
* **Key Function:** `run(segments, args, addresses, interpreter=None, **kwargs)` [fa/commands/run.py:11-15]()

Sources: `fa/commands/run.py`

---

## 6. Debugging & Inspection (`print` & `trace`)
These commands assist script authors in inspecting runtime state and interacting with live debuggers.

### Implementation
* **`print` (`fa/commands/print.py`):** Formats an optional phrase string alongside the hex values of all addresses currently in the `addresses` result-set and prints them to standard output.
* **`trace` (`fa/commands/trace.py`):** Invokes Python's built-in interactive debugger via `pdb.set_trace()`, allowing step-through debugging of the FA command execution flow.

```mermaid
graph TD
    A["Interpreter Execution"] --> B["Command Dispatch"]
    B -->|print| C["fa/commands/print.py: print()"]
    B -->|trace| D["fa/commands/trace.py: trace()"]
    C --> E["Format & Print Addresses to stdout"]
    D --> F["pdb.set_trace() Interactive Prompt"]

    sub-graph Code_Entities ["Code Entity Space"]
    C -->|"fa/commands/print.py:13"| E
    D -->|"fa/commands/trace.py:12"| F
    end
```

* **Files:** `fa/commands/print.py`, `fa/commands/trace.py`
* **Key Functions:**
  * `run` in `fa/commands/print.py` [fa/commands/print.py:13-18]()
  * `trace` / `run` in `fa/commands/trace.py` [fa/commands/trace.py:12-18]()

Sources: `fa/commands/print.py`, `fa/commands/trace.py`

---

# Page: Loaders & Integrations

# Loaders & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [elf_loader.py](elf_loader.py)
- [fa/ida_plugin.py](fa/ida_plugin.py)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)

</details>



The Loaders & Integrations subsystem defines how the Firmware Analysis (FA) framework attaches to target binaries and analysis environments. FA supports multiple integration vectors: an interactive IDA Pro plugin, a standalone ELF parser using `pyelftools`, and a remote RPyC service launcher for external command execution. 

This is a parent page providing a high-level overview of the loader architecture. For deep technical details, refer to the respective child pages:
- [IDA Pro Plugin](#4.1)
- [RPyC Service & IDA Launcher](#4.2)
- [ELF Loader](#4.3)

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Interactive IDA GUI"] --> B["IDA Pro Plugin"]
        C["Standalone ELF Analysis"] --> D["ELF Loader"]
        E["Remote Execution"] --> F["RPyC Service & Launcher"]
    end

    subgraph "Code Entity Space"
        B --> G["IdaLoader fa/ida_plugin.py:61-66"]
        D --> H["ElfLoader elf_loader.py:7-10"]
        F --> I["FaService fa/service.py"]
    end
```
Sources: [fa/ida_plugin.py:61-66](), [elf_loader.py:7-10]()

---

## 4.1 IDA Pro Plugin

The IDA Pro integration acts as the primary host environment for FA, bridging the interpreter engine with IDA's IDB database, UI widgets, and navigation APIs. The core integration is managed by `IdaLoader` [fa/ida_plugin.py:61-66], which extends `fainterp.FaInterp` to inject IDA-specific capabilities such as waitboxes [fa/ida_plugin.py:189-198], automatic template signature creation from current functions [fa/ida_plugin.py:86-136], and IDB modification tracking.

Key features handled by the plugin include:
- **UI Forms & Actions:** Integrates custom forms for project selection, export options, and settings management.
- **Temporary Signatures:** Generates signatures on-the-fly from active functions in the disassembly view and stores them in temporary locations like `TEMP_SIG_FILENAME` [fa/ida_plugin.py:32].
- **Headless and Interactive Modes:** Supports running FA routines both interactively via IDA menu extensions or headlessly via command-line switches.

For detailed documentation on UI forms, plugin registration (`FAIDAPlugIn`), and resource packaging, see [IDA Pro Plugin](#4.1).

Sources: [fa/ida_plugin.py:32](), [fa/ida_plugin.py:61-66](), [fa/ida_plugin.py:86-198]()

---

## 4.2 RPyC Service & IDA Launcher

To enable external control and automated analysis pipelines that interact with active IDA Pro sessions, FA implements a client-server architecture using RPyC (Remote Python Call). 

The launcher subsystem (`fa/ida_launcher.py`) handles dynamic port allocation, terminal spawning, and bootstrapping an IPython session connected to a running IDA instance. On the server side, `FaService` exposes `FaInterp` methods remotely, allowing external scripts to query and mutate IDB databases without embedding directly inside IDA's internal thread model.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Shell Command"] --> B["IDA Launcher Script"]
        B --> C["RPyC Client"]
        C --> D["Remote IDA Service"]
    end

    subgraph "Code Entity Space"
        B --> E["ida_launcher.py"]
        D --> F["FaService fa/service.py"]
        D --> G["IdaLoader fa/ida_plugin.py:61-66"]
    end
```
Sources: [fa/ida_plugin.py:61-66](), [elf_loader.py:7-10]()

For complete instructions on configuring remote mode, spawning IPython shells, and managing port allocations, see [RPyC Service & IDA Launcher](#4.2).

---

## 4.3 ELF Loader

When IDA Pro is unavailable or when lightweight signature verification is required, FA provides a standalone ELF loader implemented in `elf_loader.py` [elf_loader.py:7-10]. 

`ElfLoader` subclasses `fainterp.FaInterp` and leverages `pyelftools` to parse ELF binaries directly from disk:
- **Segment Loading:** Iterates through ELF program headers and loads `PT_LOAD` segments into memory dictionaries (`self._segments`) mapped by virtual addresses [elf_loader.py:15-24].
- **Endianness Detection:** Automatically sets interpreter endianness based on ELF header metadata [elf_loader.py:17].
- **Command-Line Interface:** Implements a Click-based CLI entry point (`main`) that runs signature matching and outputs resolved symbols directly to stdout [elf_loader.py:30-47].

Because `ElfLoader` operates without an active IDA database (`ida_context`), commands requiring database mutation (such as `set-name` or `set-type`) are restricted or bypassed during standalone runs.

Sources: [elf_loader.py:7-50]()

For detailed usage examples of standalone execution and segment loading mechanics, see [ELF Loader](#4.3).

---

# Page: IDA Pro Plugin

# IDA Pro Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [fa/ida_plugin.py](fa/ida_plugin.py)
- [fa/res/icons/create_sig.png](fa/res/icons/create_sig.png)
- [fa/res/icons/export.png](fa/res/icons/export.png)
- [fa/res/icons/find.png](fa/res/icons/find.png)
- [fa/res/icons/find_all.png](fa/res/icons/find_all.png)
- [fa/res/icons/save.png](fa/res/icons/save.png)
- [fa/res/icons/settings.png](fa/res/icons/settings.png)
- [fa/res/icons/suitcase.png](fa/res/icons/suitcase.png)
- [fa/res/screenshots/menu.png](fa/res/screenshots/menu.png)
- [pyproject.toml](pyproject.toml)

</details>



### Purpose and Scope
This document specifies the internal architecture, implementation, and workflows of the Firmware Analysis (FA) IDA Pro plugin layer. It details the `IdaLoader` class, temporary signature creation mechanics, user interface dialog integration, resource asset management, and headless execution considerations.

---

### 1. Plugin Architecture and `IdaLoader`

The IDA Pro plugin integration centers around `IdaLoader`, which inherits directly from `fainterp.FaInterp` [fa/ida_plugin.py:61-69](). This inheritance bridges FA's interpreter core with IDA Pro's underlying disassembler database (`IDB`), user interface windows (`ida_kernwin`), and kernel utilities (`idc`, `idautils`, `ida_bytes`).

During initialization, `IdaLoader` reads configuration options to determine whether template symbol generation is enabled by default [fa/ida_plugin.py:70-75](). It overrides core interpreter methods like `find()` [fa/ida_plugin.py:189-198]() and `get_python_symbols()` [fa/ida_plugin.py:200-209]() to inject IDA-specific wait boxes (`ida_kernwin.replace_wait_box`) for long-running batch operations.

```mermaid
graph TD
    UserUI["IDA UI Action"] --> FAIDAPlugIn["FAIDAPlugIn Initialization"]
    FAIDAPlugIn --> IdaLoaderInst["IdaLoader Instance fa/ida_plugin.py:61"]
    IdaLoaderInst --> FaInterp["fainterp.FaInterp Base Engine"]
    IdaLoaderInst --> IDAAPI["IDA Pro Kernel APIs ida_kernwin, idc, idautils"]
```
*Sources: [fa/ida_plugin.py:61-212]()*, `[fa/fainterp.py:1-50]()`

---

### 2. Temporary Signature Creation and Symbol Workflow

`IdaLoader` implements a dynamic temporary signature generation mechanism that converts the currently active function on the IDA screen into an Hjson-formatted signature file [fa/ida_plugin.py:86-136]().

#### Signature Generation Data Flow
1. **Screen Address Resolution:** `IdaLoader.create_symbol()` queries `idc.get_screen_ea()` to locate the active cursor or instruction address [fa/ida_plugin.py:93-93]().
2. **Instruction Inspection:** It iterates through `idautils.FuncItems(current_ea)`, extracting instruction mnemonics and opcode sizes [fa/ida_plugin.py:103-105]().
3. **Architecture Normalization:** For relative branching or addressing instructions (such as PowerPC `lis`, `lwz`, `addi` or ARM `ldr`, `str`), opcodes are generalized into wildcard patterns (`??`) [fa/ida_plugin.py:107-117](). Concrete opcodes are formatted via `binascii.hexlify` [fa/ida_plugin.py:119-122]().
4. **Serialization:** The resulting instruction list and function metadata are serialized via `hjson.dump()` into `TEMP_SIG_FILENAME` (`fa_tmp_sig.sig` in the system temporary directory) [fa/ida_plugin.py:32-32](), [fa/ida_plugin.py:131-132]().

```mermaid
graph TD
    Start["IdaLoader.create_symbol"] --> GetEA["idc.get_screen_ea fa/ida_plugin.py:93"]
    GetEA --> IterateItems["idautils.FuncItems fa/ida_plugin.py:103"]
    IterateItems --> CheckMnem["idc.print_insn_mnem fa/ida_plugin.py:104"]
    CheckMnem --> WildcardCheck{"Relative Opcode? PPC/ARM"}
    WildcardCheck -- Yes --> WildcardBytes["Append '??' Wildcards fa/ida_plugin.py:110"]
    WildcardCheck -- No --> HexBytes["binascii.hexlify bytes fa/ida_plugin.py:119"]
    WildcardBytes --> WriteSig["hjson.dump to TEMP_SIG_FILENAME fa/ida_plugin.py:131"]
    HexBytes --> WriteSig
    WriteSig --> FindSymbol["IdaLoader.find_symbol fa/ida_plugin.py:146"]
    FindSymbol --> JumpUnique["ida_kernwin.jumpto if len==1 fa/ida_plugin.py:161"]
```
*Sources: [fa/ida_plugin.py:86-163]()*, `[fa/ida_plugin.py:32-32]()`

---

### 3. UI Forms, Menus, and Resource Management

The plugin integrates graphical user interface forms and dialogs leveraging IDA Pro's `ida_kernwin.Form` framework [fa/ida_plugin.py:27-28](). These forms handle:
- **Project Selection:** Choosing active firmware analysis namespaces and dependency trees.
- **Settings Configuration:** Modifying signature root paths and template creation preferences.
- **Export Operations:** Exporting identified structures, enums, and signatures back to project files.

#### Packaged Resource Assets
All icons and auxiliary command aliases required by the UI are packaged within the Python distribution under `fa/res/` and declared as package data in `pyproject.toml` [pyproject.toml:34-43]().

| Asset Path | Role / Purpose |
| :--- | :--- |
| `fa/res/icons/create_sig.png` | Toolbar/Menu icon for temporary signature creation |
| `fa/res/icons/export.png` | Toolbar/Menu icon for exporting types/symbols |
| `fa/res/icons/find.png` | Toolbar icon for single symbol lookup |
| `fa/res/icons/find_all.png` | Toolbar icon for batch project symbol discovery |
| `fa/res/icons/save.png` | Toolbar icon for committing temporary signatures to project root |
| `fa/res/icons/settings.png` | Toolbar icon for opening configuration dialogs |
| `fa/res/icons/suitcase.png` | Main plugin suite identifier icon |

*Sources: [fa/ida_plugin.py:27-28](), [pyproject.toml:34-43]()*

---

### 4. Headless Usage and File Launching

For automation pipelines and batch processing outside interactive GUI sessions, `IdaLoader` supports headless execution modes where IDA Pro runs via command-line switches (e.g., `-S` script execution). 

To support workflows where temporary signatures or reports are inspected, `IdaLoader` utilizes `open_file(filename)` [fa/ida_plugin.py:38-59](). This helper abstracts OS-specific default editor invocation:
- **Windows:** Uses `os.startfile()` or falls back to `Rundll32.exe SHELL32.DLL, OpenAs_RunDLL` if error code `1155` is raised [fa/ida_plugin.py:44-55]().
- **macOS / Linux:** Detects platform and dispatches via subprocess calls to `open` or `xdg-open` [fa/ida_plugin.py:56-58]().

*Sources: [fa/ida_plugin.py:38-59]()*

---

# Page: RPyC Service & IDA Launcher

# RPyC Service & IDA Launcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [fa/ida_launcher.py](fa/ida_launcher.py)
- [fa/ida_plugin.py](fa/ida_plugin.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [requirements_testing.txt](requirements_testing.txt)

</details>



## Purpose and Scope
This page details the implementation of the remote automation infrastructure in `fa`, focusing on how IDA Pro can be spawned in a headless or GUI service mode using `fa/ida_launcher.py`. It covers dynamic port allocation, terminal environment detection and spawning, RPyC (Remote Python Call) client-server connection mechanics, and the embedded IPython interactive shell session used to remotely inspect and manipulate disassembler databases.

---

## 1. Port Allocation and Terminal Management

To establish communication with IDA Pro via RPyC, the launcher dynamically allocates an available TCP port on localhost and opens a new terminal window running the IDA binary with the plugin script attached in service mode.

Port allocation is handled by binding a temporary socket to port `0`, querying the assigned port via `getsockname()`, and immediately closing the socket [fa/ida_launcher.py:28-33]. 

Terminal spawning handles cross-platform differences. On Windows, it invokes `subprocess.Popen` directly [fa/ida_launcher.py:41-43]. On POSIX systems, it iterates through a prioritized list of supported terminal emulators (`kitty`, `gnome-terminal`, `xterm`) defined in `SUPPORTED_TERMINALS` [fa/ida_launcher.py:21-25], checking for their existence using `does_program_exist()` [fa/ida_launcher.py:36-37] before spawning the command sequence [fa/ida_launcher.py:45-48].

### Terminal Spawning Flow
```mermaid
graph TD
    A["shell"] --> B["launch_ida_in_service_mode"]
    B --> C["get_client"]
    C --> D["get_free_port"]
    C --> E["execute_in_new_terminal"]
    E --> F{"is_windows"}
    F -- "Yes" --> G["subprocess.Popen"]
    F -- "No" --> H["SUPPORTED_TERMINALS"]
    H --> I["does_program_exist"]
    I --> J["subprocess.Popen terminal"]
```
Sources: [fa/ida_launcher.py:17-48], [fa/ida_launcher.py:87-100]()

---

## 2. RPyC Client Connection and Service Initialization

Once the terminal process initiates IDA Pro with the plugin script (`ida_plugin.py`) configured in service mode on the allocated port (`-S... --service port`), the launcher enters a blocking polling loop to establish an RPyC connection [fa/ida_launcher.py:72-84].

The `get_client()` function constructs the argument vector for IDA, appending processor types, loaders, log paths, and automatic flags if provided [fa/ida_launcher.py:51-68]. It then continuously attempts to connect to `localhost` on the allocated port using `rpyc.connect()` until the IDA server becomes responsive [fa/ida_launcher.py:72-84]. 

| RPyC Configuration Key | Value | Purpose |
| :--- | :--- | :--- |
| `sync_request_timeout` | `None` | Disables timeouts for long-running disassembler analysis tasks [fa/ida_launcher.py:76]() |
| `allow_all_attrs` | `True` | Permits access to all attributes on remote objects [fa/ida_launcher.py:77]() |
| `allow_setattr` | `True` | Permits setting attributes on remote objects [fa/ida_launcher.py:78]() |

Sources: [fa/ida_launcher.py:51-84]()

---

## 3. Interactive IPython Session

After a successful RPyC client handshake is completed, `launch_ida_in_service_mode()` presents an interactive development environment using `IPython.embed()` [fa/ida_launcher.py:87-91]. 

The user interacts with the remote IDA instance via the `client.root` proxy object [fa/ida_launcher.py:89] inside the IPython session. When the user exits the IPython shell, the RPyC client connection is explicitly closed [fa/ida_launcher.py:91].

### IDA Launcher Component Architecture
```mermaid
graph TD
    subgraph "Local Environment"
        A["shell"] --> B["launch_ida_in_service_mode"]
        B --> C["IPython.embed"]
        C --> D["client.root"]
    end
    subgraph "Remote / Child Process"
        E["IDA Pro Binary"] --> F["ida_plugin.py --service port"]
        F --> G["IdaLoader Server"]
    end
    D -- "RPyC Protocol" --> G
```
Sources: [fa/ida_launcher.py:87-91], [fa/ida_plugin.py:61-68]()

---

## 4. Click CLI Command Integration

The launcher module exposes its functionality through a Click command-line interface command named `shell` [fa/ida_launcher.py:94-100].

The CLI command accepts the following arguments and options:
* `ida`: Path to the IDA Pro executable (`click.Path(exists=True)`) [fa/ida_launcher.py:95]()
* `payload`: Path to the target binary database or file to analyze (`click.Path(exists=True)`) [fa/ida_launcher.py:96]()
* `-l`, `--loader`: Optional loader specification (`--loader`) [fa/ida_launcher.py:97]()

When invoked as a script main entry point, `shell()` executes the launcher workflow [fa/ida_launcher.py:94-103].

Sources: [fa/ida_launcher.py:94-103]()

---

# Page: ELF Loader

# ELF Loader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elf_loader.py](elf_loader.py)
- [fa/context.py](fa/context.py)
- [fa/signatures/test-project-elf/test-basic.sig](fa/signatures/test-project-elf/test-basic.sig)
- [tests/conftest.py](tests/conftest.py)

</details>



The purpose and scope of this page is to document the standalone ELF loading mechanism provided by `elf_loader.py`. This component enables the FA interpreter (`FaInterp`) to execute signature files and resolve symbols directly against raw ELF binaries without requiring an active IDA Pro environment.

## ElfLoader Architecture and Data Flow

The `ElfLoader` class inherits from `fainterp.FaInterp` and provides a headless implementation for parsing ELF headers, extracting loadable segments, and configuring runtime endianity.

```mermaid
graph TD
    CLI["CLI Main Function"] -->|passes file handle| Loader["ElfLoader.set_input"]
    Loader -->|parses via pyelftools| ElfFile["elffile.ELFFile"]
    ElfFile -->|iterates segments| Segments["PT_LOAD Filter"]
    Segments -->|maps p_vaddr to s.data()| Store["ElfLoader.segments"]
    Store -->|supplies memory for| Interp["FaInterp Engine"]

    subpair1[("elf_loader.py:7-28")]
    subpair2[("elf_loader.py:30-47")]
```
Sources: `elf_loader.py:7-47`

## Segment Loading and Endianity Configuration

When `set_input()` is invoked with a binary file handle, `ElfLoader` initializes an `elffile.ELFFile` instance. It automatically determines the target architecture endianity and populates the `segments` dictionary by iterating over the ELF program headers.

Only segments where `p_type` equals `PT_LOAD` are extracted into memory, mapping each virtual address (`p_vaddr`) to its corresponding raw byte string (`s.data()`).

```python
class ElfLoader(fainterp.FaInterp):
    def set_input(self, input_):
        self._elf = elffile.ELFFile(input_)
        self.endianity = '<' if self._elf.little_endian else '>'

        self._segments = {}
        for s in self._elf.iter_segments():
            if s.header['p_type'] != 'PT_LOAD':
                continue
            self.segments[s.header['p_vaddr']] = s.data()
```
Sources: `elf_loader.py:7-28`

## Standalone CLI Usage and Symbol Extraction

`elf_loader.py` exposes a Click-based command-line interface that executes signature projects against the target ELF file. It initializes the `ElfLoader`, sets the signatures root and project namespace, and evaluates all available symbols, printing single-value resolutions to standard output.

```mermaid
graph TD
    Command["click.command() main()"] -->|instantiates| InterpInstance["ElfLoader()"]
    InterpInstance -->|calls set_input| InputStep["set_input(elf_file)"]
    InterpInstance -->|calls set_signatures_root| SigRoot["set_signatures_root(signatures_root)"]
    InterpInstance -->|calls set_project| ProjStep["set_project(project)"]
    InterpInstance -->|invokes symbols()| SymEval["interp.symbols()"]
    SymEval -->|formats and prints| PrintOutput["stdout symbol listing"]

    subcli[("elf_loader.py:30-47")]
```
Sources: `elf_loader.py:30-47`

## `ida_context` Restrictions and Non-IDA Execution

Because `elf_loader.py` operates entirely outside of IDA Pro, database mutation commands, segment creation hooks, and navigation utilities that rely on IDA's APIs (`idc`, `idaapi`) cannot function. 

The `fa/context.py` module defines the `@ida_context` decorator, which intercepts calls made in a non-IDA environment and raises an `InvalidContextException`. Consequently, running `ElfLoader` is restricted to analytical signatures (such as byte searching, string matching, and custom interpreter logic) that do not attempt to modify an active IDB database.

```mermaid
graph TD
    Call["Interp Command Execution"] --> Check{"IDA_MODULE Present?"}
    Check -->|Yes| Exec["Execute IDA Native Function"]
    Check -->|No| Raise["Raise InvalidContextException"]

    subctx[("fa/context.py:43-51")]
```
Sources: `fa/context.py:1-51`, `elf_loader.py:7-47`

---

# Page: Developer Workflows

# Developer Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ide-completions/sublime/sig.sublime-completions](ide-completions/sublime/sig.sublime-completions)
- [pytest.ini](pytest.ini)
- [scripts/git/pre-commit](scripts/git/pre-commit)

</details>



This page provides an overview of the contributing infrastructure for the Firmware Analysis (FA) framework, covering testing frameworks, automated documentation generation, IDE tooling, and continuous integration pipelines. As a parent page, it summarizes high-level architectural concepts; for detailed implementation guides, consult the respective child pages.

Sources: [`scripts/git/pre-commit:1-104`]()

---

## 5.1 Testing

The test suite relies on `pytest` [pytest.ini:1-3]() equipped with custom fixtures and command-line options to validate interpreter execution, signature parsing, and database mutation logic. Tests support both isolated execution via mock utilities (`tests/utils/mock_fa.py`) and live integration runs against IDA Pro using `--ida` and `--idb` flags. ELF test suites utilize helper builders (such as `sample_elf` leveraging `simpleelf` and `keystone`) to generate binary test fixtures on the fly.

For comprehensive details on conftest fixtures, mock environments, and execution suites, see [Testing](#5.1).

Sources: [`pytest.ini:1-3`]()

### Testing Infrastructure Mapping

```mermaid
graph TD
    A["TestRunnerEngine"] --> B["PytestConfiguration [pytest.ini:1-3]"]
    A --> C["MockInterpreter [tests/utils/mock_fa.py]"]
    A --> D["ELFTestSuites"]

    subnames1["Code Entities"]
    style subnames1 fill:none,stroke:none
```
Sources: [`pytest.ini:1-3`]()

---

## 5.2 Docs Generation & IDE Completions

FA maintains strict synchronization between command definitions and user-facing documentation through automated git hooks. The pre-commit utility [scripts/git/pre-commit:1-103]() inspects command modules within `fa/commands`, extracts argument parsers [scripts/git/pre-commit:45-50](), and automatically updates both `commands.md` and IDE completion definitions at `ide-completions/sublime/sig.sublime-completions` [scripts/git/pre-commit:15-21](). If modifications cause divergence between code and generated artifacts, the commit is aborted with a review prompt [scripts/git/pre-commit:97-99]().

For installation scripts (`scripts/git/install.py`) and editor integration instructions, see [Docs Generation & IDE Completions](#5.2).

Sources: [`scripts/git/pre-commit:1-104](), [`ide-completions/sublime/sig.sublime-completions:1-222`]()

### Documentation & Completion Pipeline Mapping

```mermaid
graph TD
    A["PreCommitUtility [scripts/git/pre-commit:1-104]"] --> B["ParserIntrospection [scripts/git/pre-commit:43-50]"]
    B --> C["CommandDocumentation [commands.md]"]
    B --> D["SublimeCompletions [ide-completions/sublime/sig.sublime-completions:1-222]"]

    subnames2["Code Entities"]
    style subnames2 fill:none,stroke:none
```
Sources: [`scripts/git/pre-commit:1-104](), [`ide-completions/sublime/sig.sublime-completions:1-222`]()

---

## 5.3 CI/CD and Packaging

Continuous Integration and packaging infrastructure automate code validation and distribution. GitHub Actions workflows execute a comprehensive linting and testing matrix across multiple operating systems and Python versions. Distribution metadata, dependencies, and package data inclusions are managed centrally via `pyproject.toml`.

For details on GitHub Actions matrix configurations and PyPI publishing workflows, see [CI/CD and Packaging](#5.3).

Sources: [`pytest.ini:1-3`]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elf_loader.py](elf_loader.py)
- [pytest.ini](pytest.ini)
- [tests/__init__.py](tests/__init__.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_commands/test_elf.py](tests/test_commands/test_elf.py)
- [tests/test_commands/test_find_bytes.py](tests/test_commands/test_find_bytes.py)
- [tests/utils/__init__.py](tests/utils/__init__.py)
- [tests/utils/mock_fa.py](tests/utils/mock_fa.py)

</details>



## Purpose and Scope
This page documents the testing infrastructure for the `fa` (Firmware Analysis) codebase. It details the `pytest` configuration, custom fixtures defined in `tests/conftest.py`, mock execution environments via `tests/utils/mock_fa.py`, and concrete test suites covering byte searching (`tests/test_commands/test_find_bytes.py`) and ELF binary interpretation (`tests/test_commands/test_elf.py`).

Sources: [tests/conftest.py:1-61](), [tests/utils/mock_fa.py:1-21](), [tests/test_commands/test_find_bytes.py:1-79](), [tests/test_commands/test_elf.py:1-48]()

---

## Pytest Setup & Configuration
The test runner is configured using `pytest.ini` at the repository root, which suppresses known deprecation warnings regarding collection imports [pytest.ini:1-3](). 

Custom command-line options are injected into `pytest` during initialization via `pytest_addoption` [tests/conftest.py:9-19]() to allow runtime configuration of binary paths and targets:
* `--ida`: Path to the IDA Pro binary [tests/conftest.py:10-12]()
* `--idb`: Path to an existing IDA Database (`.idb`/`.i64`) file [tests/conftest.py:13-15]()
* `--elf`: Path to a target ELF file for integration execution [tests/conftest.py:16-18]()

```mermaid
graph TD
    A["pytestInvocation"] -->|"--ida"| B["conftest.py:pytest_addoption"]
    A -->|"--idb"| B
    A -->|"--elf"| B
    B --> C["pytest.ini:filterwarnings"]
    C --> D["TestExecution"]

    subgraph CodeSpace
        B
        C
    end
```
*Sources: [pytest.ini:1-3](), [tests/conftest.py:9-19]()*

---

## Fixtures (`tests/conftest.py`)
Test fixtures handle dynamic binary generation and configuration injection.

### The `sample_elf` Fixture
The `sample_elf` fixture constructs an in-memory ARM ELF binary using `simpleelf` and `keystone` [tests/conftest.py:21-57](). It initializes an `ElfBuilder` with big-endian architecture (`>`) and `EM_ARM` machine type [tests/conftest.py:23-26](). It then assembles ARM machine code using `Ks(KS_ARCH_ARM, KS_MODE_ARM | KS_MODE_BIG_ENDIAN)` containing labels, loops, data words, and function prologues/epilogues [tests/conftest.py:31-49]().

```mermaid
graph TD
    A["sample_elf"] -->|Uses| B["ElfBuilder (simpleelf)"]
    A -->|Assembles| C["Ks (Keystone Engine)"]
    B -->|Adds Segment & .text| D["Temporary ELF File"]
    C -->|Outputs Machine Code| B
    D -->|Consumed By| E["test_elf_symbols"]

    subgraph CodeSpace
        A["tests/conftest.py:21-57"]
        B["simpleelf.elf_builder.ElfBuilder"]
        C["keystone.Ks"]
        E["tests/test_commands/test_elf.py:6"]
    end
```
*Sources: [tests/conftest.py:21-57](), [tests/test_commands/test_elf.py:6-48]()*

### The `ida` Fixture
The `ida` fixture retrieves the `--ida` command-line option value, returning the string path to the target IDA binary or `None` if omitted [tests/conftest.py:59-61]().

Sources: [tests/conftest.py:59-61]()

---

## Mock Interpreter (`tests/utils/mock_fa.py`)
Unit tests that exercise command execution without a full database context use `MockFaInterp` [tests/utils/mock_fa.py:4-21](). 

`MockFaInterp` inherits from `fainterp.FaInterp` [tests/utils/mock_fa.py:4]() and stubs out disk or process-bound methods like `reload_segments` and `set_input` [tests/utils/mock_fa.py:5-9](). It exposes a custom property and setter for `segments` that accepts an ordered mapping of start addresses to raw byte buffers [tests/utils/mock_fa.py:11-21]().

```mermaid
classDiagram
   class FaInterp {
       <<abstract>>
       +reload_segments()
       +set_input(input_)
       +segments*
   }
   class MockFaInterp {
       +reload_segments()
       +set_input(input_)
       +segments
   }
   FaInterp <|-- MockFaInterp : inherits
```
*Sources: [tests/utils/mock_fa.py:4-21](), [fa/fainterp.py]() (implied)*

Sources: [tests/utils/mock_fa.py:1-21]()

---

## Test Suites

### Find-Bytes Test Suite (`tests/test_commands/test_find_bytes.py`)
The `find-bytes` test suite verifies byte-pattern matching across segments using `MockFaInterp` [tests/test_commands/test_find_bytes.py:8-79]().

* **Sanity and Basic Matching**: `test_find_bytes_or` validates exact byte searches (`11223344`, `00000000`, `ffffffff`), empty result sets on mismatch, and multiple occurrences within single or distinct segments [tests/test_commands/test_find_bytes.py:8-37]().
* **Overlapping Matches**: Verifies behavior when byte patterns overlap within a single segment [tests/test_commands/test_find_bytes.py:31-36]().
* **Chained Instructions**: `test_multiple_find_bytes_or` tests sequences of pipeline instructions (e.g., executing multiple `find-bytes` calls followed by `unique` and `sort`) [tests/test_commands/test_find_bytes.py:45-70]().
* **Error Handling**: `test_find_bytes_with_wrong_manner` ensures a `ValueError` is raised when invalid flags (such as `--and`) are supplied inappropriately [tests/test_commands/test_find_bytes.py:73-79]().

Sources: [tests/test_commands/test_find_bytes.py:1-79]()

### ELF Integration Test Suite (`tests/test_commands/test_elf.py`)
The `test_elf_symbols` test function executes end-to-end evaluations against the binary produced by the `sample_elf` fixture [tests/test_commands/test_elf.py:6-48](). If `sample_elf` is not provided or evaluates to `None`, the test is skipped [tests/test_commands/test_elf.py:7-9]().

It instantiates `elf_loader.ElfLoader` [tests/test_commands/test_elf.py:11](), loads the sample ELF file [tests/test_commands/test_elf.py:12](), sets the project namespace to `'test-project-elf'` [tests/test_commands/test_elf.py:14](), and evaluates all project symbols [tests/test_commands/test_elf.py:15]() against expected address and result constraints [tests/test_commands/test_elf.py:17-48]().

Sources: [tests/test_commands/test_elf.py:1-48](), [elf_loader.py:7-27]()

---

# Page: Docs Generation & IDE Completions

# Docs Generation & IDE Completions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands.md](commands.md)
- [ide-completions/sublime/README.md](ide-completions/sublime/README.md)
- [ide-completions/sublime/sig.sublime-completions](ide-completions/sublime/sig.sublime-completions)
- [scripts/git/install.py](scripts/git/install.py)
- [scripts/git/pre-commit](scripts/git/pre-commit)

</details>



## Purpose and Scope
This page details the developer tooling infrastructure responsible for automatically synchronizing command documentation (`commands.md`) and IDE completion snippets (`ide-completions/sublime/sig.sublime-completions`) with the underlying `argparse` definitions defined in `fa/commands`. It covers the implementation of `scripts/git/pre-commit` and the installation utility `scripts/git/install.py`.

---

## 1. Git Pre-Commit Automation (`scripts/git/pre-commit`)

The `scripts/git/pre-commit` script functions as a Git pre-commit hook that ensures generated documentation and IDE completion files are never out of sync with the actual command implementations. 

### Implementation & Execution Flow
The script initializes by setting up pathing constants (`COMMANDS_ROOT`, `COMMANDS_MD`, `SUBLIME_COMP`) relative to the repository root [scripts/git/pre-commit:12-21](). 

When `main()` is executed [scripts/git/pre-commit:23](), it performs the following steps:
1. Enumerates all Python files inside `COMMANDS_ROOT` [scripts/git/pre-commit:30]().
2. Iterates over each command module, resolving it through `FaInterp.get_command(command)` [scripts/git/pre-commit:39-43]().
3. Retrieves the `argparse.ArgumentParser` instance via `command.get_parser()` [scripts/git/pre-commit:45]().
4. Formats the command help text and builds Sublime Text snippet completion structures [scripts/git/pre-commit:46-75]().
5. Serializes the generated buffers back into `commands.md` and `ide-completions/sublime/sig.sublime-completions` [scripts/git/pre-commit:77-95]().
6. Compares the freshly generated markdown buffer against the existing `commands.md` contents. If a discrepancy exists, it prints a warning message and terminates with `sys.exit(1)` to abort the commit [scripts/git/pre-commit:97-99]().

```mermaid
graph TD
    GitCommit["Git Commit Trigger"] --> PreCommitMain["scripts/git/pre-commit:main()"]
    PreCommitMain --> ScanDir["os.listdir(COMMANDS_ROOT)"]
    ScanDir --> GetCmd["fa/fainterp.py:FaInterp.get_command()"]
    GetCmd --> GetParser["fa/commands/*.py:get_parser()"]
    GetParser --> GenMD["Generate commands.md"]
    GetParser --> GenSublime["Generate sig.sublime-completions"]
    GenMD --> DiffCheck{"Content Changed?"}
    GenSublime --> DiffCheck
    DiffCheck -- "Yes" --> AbortCommit["sys.exit(1) / Block Commit"]
    DiffCheck -- "No" --> AllowCommit["Proceed with Commit"]
```
*Sources: [scripts/git/pre-commit:1-104]*, `[commands.md:1-65]`, `[ide-completions/sublime/sig.sublime-completions:1-222]`

---

## 2. Documentation and Sublime Completions Generation

### Markdown Documentation Generation
The script accumulates command help messages into an ordered structure (`command_help`) [scripts/git/pre-commit:27](). It then writes out a header, a table of contents containing anchors for every command [scripts/git/pre-commit:78-83](), and code blocks containing the formatted help strings for each command [scripts/git/pre-commit:85-86]() into `commands.md` [commands.md:1-65]().

### Sublime Text Snippet Generation
To support editing Hjson signature files in Sublime Text, the script parses the `argparse` usage format and translates positional and optional arguments into Sublime snippet placeholders [scripts/git/pre-commit:48-75]().

```mermaid
graph TD
    ParserInstance["argparse.ArgumentParser"] --> FormatUsage["scripts/git/pre-commit:format_usage()"]
    FormatUsage --> StripOpt["Strip optional flags and brackets"]
    StripOpt --> RegexSub["scripts/git/pre-commit:replacer()"]
    RegexSub --> BuildSnippet["Sublime Snippet Structure"]
    BuildSnippet --> DumpJSON["ide-completions/sublime/sig.sublime-completions"]
```
*Sources: [scripts/git/pre-commit:48-75]*, `[ide-completions/sublime/sig.sublime-completions:1-222]`

The `replacer` function scans usage arguments using regular expressions and assigns sequential integer tabs to argument fields [scripts/git/pre-commit:52-61](). The resulting completions dictionary is serialized to `ide-completions/sublime/sig.sublime-completions` using `json.dumps()` with an indentation level of 4 [scripts/git/pre-commit:94-95]().

*Sources: [scripts/git/pre-commit:33-75]*, `[ide-completions/sublime/sig.sublime-completions:1-222]`

---

## 3. Git Hook Installation (`scripts/git/install.py`)

To automate the execution of the pre-commit script during developer commits, the repository provides an installation helper script located at `scripts/git/install.py`.

### Installation Logic
The script utilizes Python's built-in `shutil` module to copy the `pre-commit` file from the `scripts/git/` directory directly into the local `.git/hooks/` directory under the name `pre-commit` [scripts/git/install.py:5-10]().

```mermaid
graph TD
    RunInstall["python scripts/git/install.py"] --> LocateFiles["Resolve relative paths via os.path"]
    LocateFiles --> CopyHook["shutil.copyfile(pre-commit, .git/hooks/pre-commit)"]
```
*Sources: [scripts/git/install.py:1-11]*

*Sources: [scripts/git/install.py:1-11]*

---

# Page: CI/CD and Packaging

# CI/CD and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [.gitignore](.gitignore)
- [fa/__init__.py](fa/__init__.py)
- [fa/commands/__init__.py](fa/commands/__init__.py)
- [fa/ida_plugin.py](fa/ida_plugin.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This section details the continuous integration (CI), continuous deployment (CD), and packaging infrastructure for the `fa` repository. It covers the GitHub Actions automated test matrix and linting workflow (`[.github/workflows/python-app.yml:1-41]()`), the PyPI publishing workflow (`[.github/workflows/python-publish.yml:1-31]()`), and the project build specification and package data inclusion defined in `pyproject.toml` (`[pyproject.toml:1-56]()`).

---

## 1. GitHub Actions CI and Test Matrix

The continuous integration pipeline is defined in `.github/workflows/python-app.yml` and triggers on push and pull request events across all branches `[.github/workflows/python-app.yml:6-10]`. 

The `build` job runs on an `ubuntu-latest` runner and utilizes a multi-version Python matrix to ensure backwards and forwards compatibility across Python versions `3.8`, `3.9`, `3.10`, `3.11`, and `3.12` `[.github/workflows/python-app.yml:13-20]`.

### CI Workflow Steps

1. **Checkout**: Uses `actions/checkout@v2` to fetch repository contents `[.github/workflows/python-app.yml:22]`.
2. **Setup Python**: Configures the specific matrix python interpreter via `actions/setup-python@v2` `[.github/workflows/python-app.yml:23-26]`.
3. **Dependency Installation**: Upgrades `pip`, installs `flake8`, and installs core requirements (`requirements.txt`) and testing requirements (`requirements_testing.txt`) `[.github/workflows/python-app.yml:27-32]`.
4. **Linting**: Executes `flake8` to catch syntax errors, undefined names (`--select=E9,F63,F7,F82`), and evaluates style metrics with an exit-zero warning policy (`[.github/workflows/python-app.yml:33-38]`).
5. **Testing**: Runs the test suite via `pytest` `[.github/workflows/python-app.yml:39-41]`.

```mermaid
graph TD
    A["PushOrPullRequest"] --> B["MatrixJob[python-version]"]
    B --> C["actions/checkout@v2"]
    C --> D["actions/setup-python@v2"]
    D --> E["InstallDependencies[requirements.txt]"]
    E --> F["LintWithFlake8"]
    F --> G["TestWithPytest"]

    sub5["Sources"]
    sub5 -.-> CI_File[".github/workflows/python-app.yml:1-42"]
```
*Sources: [.github/workflows/python-app.yml:1-41]()*

---

## 2. PyPI Publish Workflow

When a new GitHub release is created, the deployment pipeline defined in `.github/workflows/python-publish.yml` automatically packages and publishes the library to PyPI `[.github/workflows/python-publish.yml:1-8]`.

### Deployment Steps

1. **Environment Setup**: Checks out code and initializes Python (`3.x`) `[.github/workflows/python-publish.yml:16-20]`.
2. **Tooling Installation**: Installs packaging utilities including `setuptools`, `wheel`, `twine`, and `build` `[.github/workflows/python-publish.yml:21-24]`.
3. **Build & Upload**: Uses `python -m build` to generate source distributions and wheels, then uploads artifacts using `twine upload dist/*` authenticated via repository secrets (`PYPI_USERNAME` and `PYPI_PASSWORD`) `[.github/workflows/python-publish.yml:25-31]`.

```mermaid
graph TD
    A["ReleaseCreated"] --> B["DeployJob"]
    B --> C["actions/checkout@v2"]
    C --> D["actions/setup-python@v2"]
    D --> E["InstallPackagingTools[build,twine]"]
    E --> F["PythonModuleBuild[python -m build]"]
    F --> G["TwineUpload[twine upload dist/*]"]

    sub5["Sources"]
    sub5 -.-> Pub_File[".github/workflows/python-publish.yml:1-32"]
```
*Sources: [.github/workflows/python-publish.yml:1-31]()*

---

## 3. Packaging Configuration (`pyproject.toml`)

Project metadata, build system requirements, and package asset inclusions are managed entirely through `pyproject.toml` `[.github/workflows/python-publish.yml:1-32]`, `[pyproject.toml:1-56]()`.

### Project Metadata & Build System

The package is declared under the standard `[project]` table with metadata including Python version constraints (`>=3.8`), licensing (GPLv3), keywords, and author details `[pyproject.toml:1-13]()`. Version management is dynamic, leveraging `setuptools_scm` to derive versions automatically from Git tags and populate `fa/_version.py` `[pyproject.toml:25]`, `[pyproject.toml:49-52]()`.

```toml
[build-system]
requires = ["setuptools>=43.0.0", "setuptools_scm>=8", "wheel"]
build-backend = "setuptools.build_meta"
```
*Sources: [pyproject.toml:54-56]()*

### Package Data Inclusion

To ensure that GUI resources (such as icons used by the IDA plugin) and command alias definitions are bundled into built wheels and source distributions, `tool.setuptools.package-data` explicitly maps non-Python files under the `fa` namespace package `[pyproject.toml:34-42]()`:

```toml
[tool.setuptools]
package-data = { "fa" = [
    "res/icons/create_sig.png",
    "res/icons/export.png",
    "res/icons/find.png",
    "res/icons/find_all.png",
    "res/icons/save.png",
    "res/icons/settings.png",
    "res/icons/suitcase.png",
    "commands/alias"
]}
```
*Sources: [pyproject.toml:34-43]()*

```mermaid
graph TD
    A["pyproject.toml"] --> B["BuildSystem[setuptools.build_meta]"]
    A --> C["ToolSetuptoolsScm[setuptools_scm]"]
    A --> D["ToolSetuptoolsPackageData"]
    
    D --> E["IconAssets[res/icons/*.png]"]
    D --> F["CommandAliases[commands/alias]"]
    C --> G["VersionInjection[fa/_version.py]"]

    sub5["Sources"]
    sub5 -.-> TOML_File["pyproject.toml:1-57"]
```
*Sources: [pyproject.toml:1-56]()*

---

# Page: Glossary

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