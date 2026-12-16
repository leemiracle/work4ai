# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [amoco/cfg.py](amoco/cfg.py)
- [amoco/main.py](amoco/main.py)
- [doc/binfmtview.png](doc/binfmtview.png)
- [doc/gui_load.png](doc/gui_load.png)
- [doc/index.rst](doc/index.rst)
- [setup.py](setup.py)

</details>



Amoco is a Python framework dedicated to the static and symbolic analysis of binary programs [README.rst:20-20](), [doc/index.rst:7-8](). It provides a comprehensive suite of tools spanning instruction decoding across numerous architectures [README.rst:24-30](), a symbolic computer algebra system [README.rst:31-33](), binary format loaders and abstract execution models [README.rst:34-36](), control flow graph discovery strategies [README.rst:37-41](), and multi-backend user interfaces [README.rst:72-76](), [doc/index.rst:35-36]().

Sources: [README.rst:20-45](), [doc/index.rst:7-37]()

---

## High-Level Architecture

Amoco's architecture is modularized into distinct packages handling specific layers of binary analysis, from raw machine bytes to high-level control flow graphs and interactive visualization.

```mermaid
graph TD
    subgraph "amoco package"
        A["amoco.arch"] -->| "Decodes instructions" | B["amoco.cas"]
        B -->| "Symbolic semantics / mappers" | C["amoco.system"]
        C -->| "Loads binary & memory zones" | D["amoco.sa"]
        D -->| "Blocks & CFG analysis" | E["amoco.ui"]
    end
```
*Figure 1: High-level package dependency and architectural flow.*

Sources: [doc/index.rst:61-68]()

---

## Data Flow: From Binary to Control Flow Graph

The analysis pipeline starts by reading a binary file from disk via `read_program()` or `load_program()` [amoco/main.py:19-19](), decoding raw bytes into instruction objects via architecture-specific specs [README.rst:24-30](), lifting them into symbolic expressions using mappers (`amoco.cas.mapper`) [amoco/cfg.py:24-24](), and assembling them into code blocks and control flow graph nodes (`amoco.cfg.node`) [amoco/cfg.py:31-37]().

```mermaid
graph LR
    Bin["Binary File"] -->| "amoco.system.core.read_program" | Loader["Binary Loader / MemoryMap"]
    Loader -->| "amoco.arch Disassembler" | Instr["Instruction Objects"]
    Instr -->| "amoco.cas.mapper" | Semantics["Symbolic Expressions / fmap"]
    Semantics -->| "amoco.sa / amoco.code" | Block["Code Blocks & Functions"]
    Block -->| "amoco.cfg.node" | CFG["Control Flow Graph (graph)"]
```
*Data flow mapping physical binary code to symbolic CFG nodes.*

Sources: [amoco/main.py:18-20](), [amoco/cfg.py:24-46]()

---

## Child Pages

For detailed documentation on specific subsystems, consult the child pages:

* **[Getting Started & Installation](#1.1)** — Covers package installation via `setup.py`, required dependencies, optional extras (`z3-solver`, `PySide6`, `textual`), quickstart guides, and documentation build configurations.
* **[Configuration and Logging](#1.2)** — Details traitlets-based configuration parameters defined in `amoco/config.py` (covering UI, Cas, DB, and Log sections), logger initialization, and signal handling.

Sources: [setup.py:57-78](), [doc/index.rst:44-53]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [README.rst](README.rst)
- [amoco/arch/ppc32/__init__.py](amoco/arch/ppc32/__init__.py)
- [amoco/arch/ppc32/asm.py](amoco/arch/ppc32/asm.py)
- [amoco/arch/ppc32/e200/__init__.py](amoco/arch/ppc32/e200/__init__.py)
- [amoco/arch/ppc32/e200/asm.py](amoco/arch/ppc32/e200/asm.py)
- [amoco/arch/ppc32/e200/env.py](amoco/arch/ppc32/e200/env.py)
- [amoco/arch/ppc32/e200/formats.py](amoco/arch/ppc32/e200/formats.py)
- [doc/amoco-flow-1.png](doc/amoco-flow-1.png)
- [doc/cas.rst](doc/cas.rst)
- [doc/conf.py](doc/conf.py)
- [doc/installation.rst](doc/installation.rst)
- [doc/quickstart.rst](doc/quickstart.rst)
- [doc/system.rst](doc/system.rst)
- [doc/ui.rst](doc/ui.rst)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope
This page details the installation procedures, core requirements, optional feature sets, quickstart binary loading workflows, and documentation/CI configurations for `amoco`. It bridges high-level user goals with the underlying python modules, entry points, and loader subsystems.

---

## 1. Core Requirements and Dependencies
`amoco` is designed as a pure Python framework with specific algebraic, graph-rendering, and parsing dependencies declared in project configuration files [setup.py:31-64, doc/installation.rst:4-11]. The core runtime requires:
- `grandalf`: Used for building, walking, and rendering control flow graphs [doc/installation.rst:6].
- `crysp`: Used by the generic instruction decoding engine (`amoco/arch/core.py`) [doc/installation.rst:7].
- `traitlets`: Manages hierarchical configuration sections (`amoco/config.py`) [doc/installation.rst:8].
- `pyparsing`: Used for parsing instruction specifications and assembly languages [doc/installation.rst:9].
- `rich`: Default terminal user interface and token rendering engine [doc/installation.rst:10].

These dependencies are specified in `setup.py` [setup.py:57-64] and `requirements.txt` [requirements.txt:1-10].

Sources: `setup.py:57-64`, `requirements.txt:1-10`, `doc/installation.rst:4-11`

---

## 2. Optional Extras and Feature Flags
To enable advanced graphical user interfaces, SMT solving, binary crawling, and interactive command-line sessions, `amoco` defines optional extras under `extras_require` in `setup.py` [setup.py:68-78]:

- `app`: Installs the complete suite including `click`, `sqlalchemy`, `z3-solver`, `ccrawl>=1.9`, `PySide6`, `IPython`, `textual`, and `prompt_toolkit>=3.0.28` [setup.py:69-78].
- `z3-solver`: Enables constraint solving, path-predicate disassembly, and symbolic expression simplification [doc/installation.rst:14].
- `PySide6`: Powers the Qt6 graphical user interface (`amoco.ui.graphics.qt_`) [setup.py:74, doc/installation.rst:22].
- `textual`: Provides the terminal-based application layout (`amoco.ui.graphics.textual_`) [setup.py:76].

### Diagram: Architecture of Dependencies to Code Modules
```mermaid
graph TD
        SetupPy["setup.py"] -->|install_requires| CoreDeps["requirements.txt"]
        SetupPy -->|extras_require app| AppExtras["Optional Packages"]
        CoreDeps -->|Grandalf| GraphEngine["grandalf (CFG)"]
        CoreDeps -->|Crysp| DecEngine["crysp (arch/core)"]
        CoreDeps -->|Traitlets| ConfigEngine["traitlets (config.py)"]
        AppExtras -->|Z3Solver| SMTModule["cas.smt"]
        AppExtras -->|PySide6| QtGUI["amoco.ui.graphics.qt_"]
        AppExtras -->|Textual| TextUI["amoco.ui.graphics.textual_"]
        AppExtras -->|Click| CLIApp["amoco.ui.app:cli"]
```
Sources: `setup.py:57-83`, `doc/installation.rst:4-42`

---

## 3. Installation Procedures
To install the package in editable or standard mode along with its core requirements, execute the standard setuptools command from the root directory [doc/installation.rst:24-27]:

```bash
pip install .
```

To install the complete application bundle including `PySide6`, `z3-solver`, and `textual` extras defined in `setup.py` [setup.py:68-78]:

```bash
pip install .[app]
```

The console script entry point `amoco` is mapped to `amoco.ui.app:cli` with the `[app]` extra enabled [setup.py:65-67]. Package data resources such as Qt QML/QSS files and Textual TCSS styles are bundled via `package_data` [setup.py:80-83].

Sources: `setup.py:31-85`, `doc/installation.rst:24-42`

---

## 4. Quickstart Walkthrough: Loading Programs and Shellcode
Binary analysis tasks are initiated using the program loading abstraction function `load_program` [doc/quickstart.rst:21-23].

### Loading Executable Formats (ELF/PE/Mach-O)
When passing a recognized binary path (e.g., an ELF executable), `amoco` detects the binary format via loader dispatch and initializes a platform task environment (`system.core`, `system.elf`) [doc/quickstart.rst:28-36]:

```python
import amoco
p = amoco.load_program('samples/x86/flow.elf')
print(p)
print(p.bin.Ehdr)
```

The task state and abstracted memory map can be inspected via `p.state` and `p.state.mmap` [doc/quickstart.rst:78-101]:

```python
print(p.state)
print(p.state.mmap)
```

### Loading Raw Shellcode and Assigning CPUs
For raw binary blobs or unformatted shellcode, `amoco` instantiates a `RawExec` task environment [doc/quickstart.rst:106-120]. The architecture-specific CPU module must be explicitly imported and bound to the program instance [doc/quickstart.rst:122-124]:

```python
shellcode = b"\xeb\x16\x5e\x31\xd2\x52\x56\x89\xe1\x89\xf3\x31\xc0\xb0\x0b\xcd\x80..."
p = amoco.load_program(shellcode)

from amoco.arch.x86 import cpu_x86
p.cpu = cpu_x86

# Relocate the raw memory zone
p.relocate(0x4000)
```

### Diagram: Quickstart Binary Loading Data Flow
```mermaid
graph TD
        Input["Binary File or ByteString"] -->|Calls| LoadProg["load_program() in system.core"]
        LoadProg -->|ELF/PE/Mach-O Header Check| FormatDetect{"Format Type"}
        FormatDetect -->|Structured Binary| ElfLoader["system.elf / system.pe"]
        FormatDetect -->|Raw Bytes| RawLoader["system.raw RawExec"]
        ElfLoader -->|Builds Task| TaskInit["Task Object with MemoryZone"]
        RawLoader -->|Assigns CPU| RawTask["Task with RawExec"]
        RawTask -->|Requires Binding| CpuBind["cpu_x86 in amoco.arch.x86"]
        CpuBind -->|Enables| Disasm["cpu_x86.disassemble()"]
```
Sources: `doc/quickstart.rst:18-152`, `doc/system.rst:12-46`

---

## 5. Documentation Build and CI Configuration
The project documentation is built using Sphinx (`doc/conf.py`) [doc/conf.yaml:15-16, doc/conf.py:1-40]. 

### Sphinx Configuration
In `doc/conf.py`, the system path is configured to point to the source directory [doc/conf.py:21]:
```python
sys.path.insert(0, os.path.abspath("../amoco"))
```
Sphinx extensions enabled for API documentation, Napoleon docstrings, cross-referencing, and graph rendering include [doc/conf.py:31-40]:
- `sphinx.ext.autodoc`
- `sphinx.ext.napoleon`
- `sphinx.ext.intersphinx`
- `sphinx.ext.viewcode`
- `sphinx.ext.graphviz`
- `sphinx.ext.inheritance_diagram`

### ReadTheDocs Integration
Continuous documentation builds are governed by `.readthedocs.yaml`, specifying Ubuntu 22.04, Python 3.12, and dependency installation from both `requirements.txt` and `doc/requirements.txt` [.readthedocs.yaml:1-27].

Sources: `.readthedocs.yaml:1-27`, `doc/conf.py:1-199`

---

# Page: Configuration and Logging

# Configuration and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/config.py](amoco/config.py)
- [amoco/logger.py](amoco/logger.py)
- [amoco/signals.py](amoco/signals.py)
- [tests/test_signals.py](tests/test_signals.py)

</details>



## Purpose and Scope
This page details the configuration, logging, and signal handling subsystems in `amoco`. These facilities provide centralized traitlets-based configuration sections across modules [amoco/config.py:6-68](), an extended logging framework with custom verbosity tiers and dynamic trait observers [amoco/logger.py:11-42](), and a robust signal/reference mechanism for function wrapping and event routing [amoco/signals.py:8-12]().

---

## 1. Configuration System (`amoco/config.py`)

The configuration framework is built upon the `traitlets` package [amoco/config.py:6-7]. Global parameters are managed by class-based `Configurable` sections accessed through the global `conf` instance [amoco/config.py:10-12].

The core configuration sections defined in `amoco/config.py` include:
- **`DB`**: Database dialect and connection parameters (`url`, `log`) [amoco/config.py:32-36, 77-88].
- **`Code`**: Formatting parameters for basic blocks and assembly outputs (`helper`, `header`, `footer`, `segment`, `bytecode`, `padding`, `hist`, `lines`) [amoco/config.py:15-24, 90-114].
- **`Cas`**: Computer Algebra System behavioral options (`complexity`, `unicode`, `noaliasing`, `memtrace`) [amoco/config.py:25-31, 116-133].
- **`Log`**: Logging verbosity and file destination toggles (`level`, `filename`, `tempfile`) [amoco/config.py:37-42, 135-152].
- **`UI`**: User interface rendering backends and theme files (`formatter`, `graphics`, `console`, `unicode`, `qstylesheet`, `richtheme`, `tcss`) [amoco/config.py:43-52].
- **`Server`**: Interactive session server parameters (`wbsz`, `timeout`) [amoco/config.py:53-57].
- **`Emu`**: Emulator buffer sizes and stack display limits (`hist`, `stacksize`) [amoco/config.py:58-62].
- **`Arch`**: Architecture formatting overrides (`format_x86`, `format_x64`) [amoco/config.py:63-68].

```mermaid
title "Configuration System Code Entities"
graph TD
    A["Configurable"] --> B[DB]
    A --> C[Code]
    A --> D[Cas]
    A --> E[Log]
    A --> F[UI]
    A --> G[Server]
    A --> H[Emu]
    A --> I[Arch]
    
    subclass A,B,C,D,E,F,G,H,I codeEntity;
```
*Sources: [amoco/config.py:70-152]()*

---

## 2. Logging Facilities (`amoco/logger.py`)

Logging in `amoco` extends Python's standard `logging` module by introducing a custom `VERBOSE` level (`15`), positioned between `INFO` (`20`) and `DEBUG` (`10`) [amoco/logger.py:11-15, 46-47].

### The `Log` Class
Modules instantiate local loggers using the custom `Log` class [amoco/logger.py:18-19, 92]:
```python
from amoco.logger import Log
logger = Log(__name__)
```
All instantiated logger instances are tracked globally in `Log.loggers` [amoco/logger.py:98-99, 111]. 

### Traitlets Observers and Dynamic Reconfiguration
The logging module hooks into `conf.Log` trait changes to allow real-time adjustment of logging behaviors [amoco/logger.py:166, 202, 209]:
- `level` changes trigger `log_level_observed()`, updating all active loggers [amoco/logger.py:161-166].
- `tempfile` and `filename` changes invoke `reset_log_file()` or `unset_log_file()` to attach or detach `logging.FileHandler` instances dynamically [amoco/logger.py:74-86, 169-209].

```mermaid
title "Logging Subsystem and Traitlets Integration"
graph TD
    CFG["conf.Log"] -->|"observe(level)"| OBS1["log_level_observed"]
    CFG -->|"observe(tempfile)"| OBS2["log_tempfile_observed"]
    CFG -->|"observe(filename)"| OBS3["log_filename_observed"]
    
    OBS1 -->|"set_log_all()"| L["Log.loggers"]
    OBS2 -->|"reset_log_file()"| FH["logging.FileHandler"]
    OBS3 -->|"reset_log_file()"| FH
    
    subclass CFG,OBS1,OBS2,OBS3,L,FH codeEntity;
```
*Sources: [amoco/logger.py:74-209]()*

---

## 3. Signal Handling and Method Referencing (`amoco/signals.py`)

`amoco/signals.py` implements an event signaling mechanism combined with robust function/method reference wrapping to support interception, patching, and tracing [amoco/signals.py:8-12].

### The `reference` Class
The `reference` class abstracts references to various Python callables (regular functions, bound methods, static methods, class methods, and callable objects) across Python versions [amoco/signals.py:46-62]:
- **`REF_FUNC_REGULAR`** (`1`) [amoco/signals.py:39]
- **`REF_FUNC_UNBOUND`** (`2`) [amoco/signals.py:40]
- **`REF_METH_UNBOUND2`** (`3`) [amoco/signals.py:41]
- **`REF_METH_BOUND`** (`4`) [amoco/signals.py:42]
- **`REF_OBJ_CALLABLE`** (`5`) [amoco/signals.py:43]

It provides `getfunc()` and `setfunc()` methods to hook or replace runtime execution targets dynamically [amoco/signals.py:129-154].

### The `Signal` Class
`Signal` instances are pooled by name using a custom `__new__` implementation [amoco/signals.py:184-190]. Signals maintain a receiver list (`recv`) and can be emitted or patched onto target functions [tests/test_signals.py:120-126, amoco/signals.py:195-197].

```mermaid
title "Signal and Reference Resolution Flow"
graph TD
    OBJ["Callable Object / Method"] --> REF["reference(obj)"]
    REF -->|"Inspect Type"| TYPE{"reference.type"}
    TYPE -->|REF_FUNC_REGULAR| T1[Module Function]
    TYPE -->|REF_METH_BOUND| T2[Bound Method / weakref]
    TYPE -->|REF_FUNC_UNBOUND| T3[Class Unbound Method]
    
    SIG["Signal(name)"] -->|"receiver(func)"| RECV["Signal.recv"]
    SIG -->|"patch(ref)"| REF
    
    subclass OBJ,REF,TYPE,T1,T2,T3,SIG,RECV codeEntity;
```
*Sources: [amoco/signals.py:46-197](), [tests/test_signals.py:84-110]()*

---

# Page: Architecture Framework (amoco.arch)

# Architecture Framework (amoco.arch)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/arch/avr/cpu.py](amoco/arch/avr/cpu.py)
- [amoco/arch/core.py](amoco/arch/core.py)
- [amoco/arch/io.py](amoco/arch/io.py)
- [tests/test_arch_x86.py](tests/test_arch_x86.py)

</details>



## Purpose and Scope

The `amoco.arch` package provides a generic, instruction set architecture (ISA)-agnostic abstraction framework for binary analysis in Amoco. It defines the core abstractions required to decode, represent, format, parse, and execute instructions across a wide variety of processor architectures. 

The framework centers around key classes such as `CPU`, `disassembler`, `instruction` (extending `icore`), `ispec`, and `Formatter` [amoco/arch/core.py:7-16](). Per-architecture subpackages implement concrete instruction specifications (`spec`), register environments (`env`), microarchitecture semantics (`asm`), pretty-printing formats (`formats`), and assembly parsers.

As a parent page, this section offers a high-level overview of the architectural framework. Detailed technical specifications are documented in the respective child pages linked below.

---

## Architectural Overview and Core Classes

The core decoding and execution pipeline relies on several foundational entities working together:
- `CPU`: Binds an architecture's register environment (`env`), microarchitecture instruction handlers (`asm`), disassembler engine, and program counter expression [amoco/arch/core.py:44-71]().
- `disassembler`: Parses raw byte streams against a tree of `ispec` instruction specifications to instantiate concrete instruction objects.
- `instruction` / `icore`: Represents a decoded instruction, storing its raw bytes, mnemonic, operands, type classification, and providing methods to invoke its semantics [amoco/arch/core.py:92-166]().
- `Formatter`: Transforms instruction objects into formatted strings or token lists for user interfaces.

### Core Architecture Component Relationship

```mermaid
classDiagram
    direction TB
    class CPU {
        +object env
        +dict uarch
        +disassembler disassemble
        +getPC(state)
        +get_data_endian()
    }
    class disassembler {
        +list specs
        +class iclass
        +__call__(istr)
    }
    class instruction {
        +bytes bytes
        +int type
        +ispec spec
        +str mnemonic
        +list operands
        +dict misc
        +address address
        +toks()
    }
    class icore {
        +typename()
        +__call__(fmap)
    }
    class ispec {
        +str format
        +dict fields
    }
    
    CPU --> disassembler : "uses"
    disassembler --> instruction : "instantiates"
    instruction --|> icore : "inherits"
    instruction --> ispec : "references"
```
*Sources: [amoco/arch/core.py:44-166]()*

---

## Instruction Decoding and Execution Flow

When raw bytes are passed to a `CPU` instance, the `disassembler` matches the bit patterns against instruction specifications (`ispec`), constructing an `instruction` object. Invoking the instruction with a functional map (`fmap`) dispatches execution to the corresponding microarchitecture handler (`i_mnemonic`) defined in the architecture's `asm` module [amoco/arch/core.py:128-142]().

### Decoding and Semantics Dispatch Flow

```mermaid
sequenceDiagram
    autonumber
    participant Binary as "BinaryStream"
    participant CPU as "cpu"
    participant Disasm as "disassembler"
    participant Inst as "instruction"
    participant Uarch as "asm (uarch)"

    Binary->>CPU: "disassemble(stream)"
    CPU->>Disasm: "disassemble(istr)"
    Disasm->>Inst: "instantiate (mnemonic, operands)"
    Disasm-->>CPU: "return instruction object"
    CPU->>Inst: "instruction(fmap)"
    Inst->>Uarch: "i_mnemonic(self, fmap)"
    Uarch-->>CPU: "updates fmap state"
```
*Sources: [amoco/arch/core.py:44-142](), [amoco/arch/avr/cpu.py:1-19]()*

---

## Child Pages & Architecture Submodules

The `amoco.arch` package is organized into several core engine components and numerous target-specific architecture backends:

- **2.1 Core Decoding Engine**: [Core Decoding Engine: ispec, instruction, disassembler](#2.1) — Detailed examination of `ispec` format strings, specs trees, prefix handling, preconditions, and microarchitecture semantics binding in `amoco/arch/core.py`.
- **2.2 Formatters and Assembly Parsers**: [Formatters and Assembly Parsers](#2.2) — Token-based pretty printers (Intel, AT&T, binutils, macOS) and `pyparsing`-based assembly parsers across architectures.
- **2.3 x86 and x86-64 Backends**: [x86 and x86-64 Backends](#2.3) — Comprehensive coverage of IA-32 and Intel 64 instruction specifications, ModRM/REX decoding, instruction semantics (`asm.py`), FPU, and SSE/MMX extensions [tests/test_arch_x86.py:1-259]().
- **2.4 ARM Backends (v7/Thumb and v8/AArch64)**: [ARM Backends (v7/Thumb and v8/AArch64)](#2.4) — ARMv7 ARM/Thumb/Thumb2 specifications, formats, and semantics, along with the ARMv8 64-bit AArch64 backend.
- **2.5 SPARC, MIPS and PowerPC Backends**: [SPARC, MIPS and PowerPC Backends](#2.5) — SPARC v8 spec/format/synthetic renaming, MIPS R3000, and PPC32 e200 architecture backends.
- **2.6 Microcontroller, VM and Misc Backends**: [Microcontroller, VM and Misc Backends](#2.6) — Embedded and alternative architecture implementations including MSP430, AVR [amoco/arch/avr/cpu.py:1-19](), PIC, Z80/GameBoy, TriCore, V850, w65c02, SuperH, RISC-V, eBPF, WASM, DWARF expression machine, and IO port abstractions [amoco/arch/io.py:9-49]().

---
*Sources: [amoco/arch/core.py:1-166](), [amoco/arch/avr/cpu.py:1-19](), [amoco/arch/io.py:9-49](), [tests/test_arch_x86.py:1-259]()*

---

# Page: Core Decoding Engine: ispec, instruction, disassembler

# Core Decoding Engine: ispec, instruction, disassembler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/arch/core.py](amoco/arch/core.py)
- [amoco/arch/gas.py](amoco/arch/gas.py)
- [tests/test_arch_x86.py](tests/test_arch_x86.py)

</details>



This page covers the architecture's core decoding module implemented in `amoco/arch/core.py`. It details how raw binary streams are transformed into structured `instruction` instances via `ispec` format strings, specs trees, prefixes, preconditions, and how microarchitecture semantics are bound to instructions for static analysis and symbolic execution.

Sources: `amoco/arch/core.py:1-17`

---

## Core Architecture Classes: CPU, icore, and instruction

The core engine provides the base abstractions required to define any CPU architecture. These classes manage instruction metadata, registers, program counters (PC), endianness, and semantics dispatch.

```mermaid
graph TD
    subcode["Code Entity Space"]
    CPUEntity["CPU (amoco/arch/core.py:44)"]
    IcoreEntity["icore (amoco/arch/core.py:92)"]
    InstEntity["instruction (amoco/arch/core.py:153)"]
    DisasmEntity["disassembler (amoco/arch/core.py)"]
    
    CPUEntity -->|"binds uarch"| IcoreEntity
    CPUEntity -->|"uses"| DisasmEntity
    IcoreEntity <|-- InstEntity
    InstEntity -->|"instantiated by"| DisasmEntity
```
*Figure 1: Core Architecture Class Hierarchy Bridge.*

Sources: `amoco/arch/core.py:44-206`

### The `CPU` Class

The `CPU` class coordinates the architecture environment, the instruction semantics (`uarch`), the disassembler, and execution properties such as data endianness and the program counter expression.

* **Environment Integration**: Inspects an `env` module to discover architectural registers, automatically identifying the register flagged with `regtype.PC` if an explicit `pc_expr` is not supplied (`[amoco/arch/core.py:47-51]()`).
* **Microarchitecture Binding**: Filters functions starting with `i_` from the assembly semantics module (`asm`) to construct the `uarch` dictionary (`[amoco/arch/core.py:53-55]()`). It injects this `uarch` map into the disassembler's instruction class (`[amoco/arch/core.py:57]()`).
* **State Access**: Provides `getPC(state)` to retrieve the current program counter expression or its concrete value under a given execution state (`[amoco/arch/core.py:66-67]()`).

Sources: `amoco/arch/core.py:44-71`

### Instruction Categories and `icore`

Instruction classification is managed via integer constants representing broad functional groups:

* `type_unpredictable` (`-1`) (`[amoco/arch/core.py:73]()`)
* `type_undefined` (`0`) (`[amoco/arch/core.py:74]()`)
* `type_data_processing` (`1`) (`[amoco/arch/core.py:75]()`)
* `type_control_flow` (`2`) (`[amoco/arch/core.py:76]()`)
* `type_cpu_state` (`3`) (`[amoco/arch/core.py:77]()`)
* `type_system` (`4`) (`[amoco/arch/core.py:78]()`)
* `type_other` (`5`) (`[amoco/arch/core.py:79]()`)

The `icore` class serves as the mandatory API foundation for all CPU instructions (`[amoco/arch/core.py:92-94]`). It encapsulates raw bytes (`self.bytes`), instruction type (`self.type`), decoding specification (`self.spec`), mnemonic (`self.mnemonic`), operands (`self.operands`), and an architecture-dependent `misc` dictionary (`[amoco/arch/core.py:96-107]()`).

Sources: `amoco/arch/core.py:73-148`

### The `instruction` Class

Extending `icore`, the `instruction` class adds memory location tracking (`self.address`) and text formatting capabilities (`[amoco/arch/core.py:153-161]()`). It interfaces with formatters to render assembly syntax (such as Intel or AT&T syntax) and provides tokenized representations via `toks()` (`[amoco/arch/core.py:188-206]()`).

Sources: `amoco/arch/core.py:153-206`

---

## Decoding Data Flow: From Bytes to Semantics

The pipeline from raw binary data to instruction execution involves sequence matching via `ispec` format strings, parsing fields into operands, and invoking microarchitectural semantic handlers (`fmap`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    RawBytes["Bytes Stream (tests/test_arch_x86.py:15)"]
    Disassembly["cpu.disassemble (amoco/arch/core.py:56)"]
    SpecTree["ispec / specs trees (amoco/arch/core.py)"]
    InstObj["instruction Instance (amoco/arch/core.py:153)"]
    UarchHandler["uarch['i_' + mnemonic] (amoco/arch/core.py:135)"]
    FMap["fmap state update (amoco/arch/core.py:141)"]

    RawBytes -->|"input"| Disassembly
    Disassembly -->|"matches"| SpecTree
    SpecTree -->|"decodes to"| InstObj
    InstObj -->|"__call__(fmap)"| UarchHandler
    UarchHandler -->|"mutates"| FMap
```
*Figure 2: Decoding and Semantics Execution Flow.*

Sources: `amoco/arch/core.py:56-141`, `tests/test_arch_x86.py:15-18`

---

## `ispec` Format Strings, Specs Trees, and Preconditions

Instruction decoding relies on declarative specification strings (`ispec`) and hierarchical decision trees:

* **Format Strings**: Define bitfield layouts, immediate values, register mappings, and modrm structures using compact DSL patterns.
* **Specs Trees**: Combine multiple `ispec` definitions into a trie structure optimized for rapid bit-pattern matching.
* **Prefixes & Preconditions**: Handle architectural instruction prefixes (e.g., segment overrides, operand-size overrides, REX/VEX/EVEX prefixes in x86) and boolean preconditions that filter ambiguous bit patterns before a final instruction spec is selected.

Sources: `amoco/arch/core.py:1-17`, `tests/test_arch_x86.py:120-143`

---

## Microarchitecture Semantics Binding (`uarch`)

Once an instruction is successfully decoded and instantiated, its execution behavior is defined by its microarchitectural semantics.

* **Lookup**: When an instruction is called with an architectural functional map (`fmap`), `icore.__call__` looks up the corresponding handler in `self._uarch` using the instruction's mnemonic prefixed by `i_` (e.g., `i_NOP`, `i_MOV`) (`[amoco/arch/core.py:128-141]()`).
* **Execution**: The handler function receives the instruction instance and the current `fmap` state, applying state transformations such as register updates, flag calculations, memory reads/writes, and control flow adjustments (`[amoco/arch/core.py:141]()`). If an instruction lacks an implementation or is marked as `type_undefined`, warnings or errors are logged (`[amoco/arch/core.py:132-139]()`).

Sources: `amoco/arch/core.py:128-142`

---

# Page: Formatters and Assembly Parsers

# Formatters and Assembly Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/arch/msp430/parsers.py](amoco/arch/msp430/parsers.py)
- [amoco/arch/sparc/parsers.py](amoco/arch/sparc/parsers.py)
- [amoco/arch/x64/parsers.py](amoco/arch/x64/parsers.py)
- [amoco/arch/x86/formats.py](amoco/arch/x86/formats.py)
- [amoco/arch/x86/parsers.py](amoco/arch/x86/parsers.py)
- [amoco/arch/z80/asm.py](amoco/arch/z80/asm.py)
- [amoco/arch/z80/formats.py](amoco/arch/z80/formats.py)

</details>



## Purpose and Scope
This page covers the token-based pretty printers and `pyparsing`-based assembly parsers implemented within `amoco`. The formatting subsystem translates decoded instruction objects into structured token streams for terminal or graphical user interfaces (supporting Intel, AT&T, binutils, and macOS syntax variants). Conversely, the assembly parser subsystem parses human-readable assembly text back into symbolic instruction representations and computer algebra system (CAS) expressions across multiple processor architectures.

---

## 1. Token-Based Pretty Printers (`Formatter` and `Token`)

Instruction formatting in `amoco` relies on the `Formatter` class and `Token` enumeration defined in core architecture modules [amoco/arch/x86/formats.py:4](). A formatter typically consists of a tuple or dictionary of sub-format functions that extract components from an instruction object `i` and yield lists of typed token tuples `(Token.Type, string)`.

The standard token types include:
* `Token.Prefix`: Instruction prefixes (e.g., `lock`, `rep`) [amoco/arch/x86/formats.py:13]()
* `Token.Mnemonic`: Instruction mnemonics (padded or normalized) [amoco/arch/x86/formats.py:20]()
* `Token.Register`: Architecture register names [amoco/arch/x86/formats.py:57]()
* `Token.Memory`: Memory dereference expressions and segment indicators [amoco/arch/x86/formats.py:48]()
* `Token.Constant`: Immediate values and numeric constants [amoco/arch/x86/formats.py:55]()
* `Token.Address`: Resolved branch/jump target addresses [amoco/arch/x86/formats.py:51]()
* `Token.Literal`: Punctuation such as commas and brackets [amoco/arch/x86/formats.py:61]()

Sources: [amoco/arch/x86/formats.py:1-65]()

---

## 2. Architecture-Specific Formatting (x86, AT&T, and Z80)

### x86 Intel and AT&T Formats
The x86 backend implements distinct formatting pipelines for Intel and AT&T syntax conventions [amoco/arch/x86/formats.py:78-189](). 

- **Intel Syntax (`IA32_Intel`)**: Uses `format_intel_default`, `format_intel_ptr`, and `format_intel_rel` tuples [amoco/arch/x86/formats.py:79-85](). The operand helper `opers(i)` iterates through operands, checks memory access sizes (e.g., `byte ptr`, `dword ptr`, `qword ptr`), formats base/displacement expressions via `deref()`, and appends literal comma separators [amoco/arch/x86/formats.py:38-64]().
- **AT&T Syntax (`IA32_ATT`)**: Uses `format_att_default` and related format tuples [amoco/arch/x86/formats.py:168-174]() with `mnemo_att` and `opers_att` [amoco/arch/x86/formats.py:105-154](). AT&T formatters reverse operand order (`reversed(i.operands)`), prepend immediate values with `$` [amoco/arch/x86/formats.py:143](), format registers with `%` [amoco/arch/x86/formats.py:147](), and structure memory dereferences as displacement `(base, index, scale)` [amoco/arch/x86/formats.py:117-131]().

### Compact Formatters (e.g., Z80 / GameBoy)
Simpler architectures like Z80 use straightforward string-returning functions rather than multi-token lists [amoco/arch/z80/formats.py:6-23](). The `Mostek_full` formatter maps instruction categories to `default_format`, which concatenates the mnemonic and comma-delimited operands into a single string output [amoco/arch/z80/formats.py:23-42]().

Sources: [amoco/arch/x86/formats.py:1-190](), [amoco/arch/z80/formats.py:1-42]()

---

## 3. Pyparsing-Based Assembly Parsers

Assembly parsers in `amoco` use the `pyparsing` library to parse assembly source lines into instruction structures and CAS expressions [amoco/arch/x86/parsers.py:4]().

### x86/x64 AT&T Syntax Parser (`att_syntax_gen`)
The function `att_syntax_gen` builds a comprehensive parser for GNU `as` and Clang AT&T syntax [amoco/arch/x86/parsers.py:71-200]().
- **Numbers and Symbols**: Regular expressions parse hex, binary, and decimal numbers, mapping them to `expressions.cst` [amoco/arch/x86/parsers.py:94-95](). Symbols and labels are parsed into `expressions.lab` [amoco/arch/x86/parsers.py:97-108]().
- **Expressions**: Operator precedence rules (`pp.operatorPrecedence`) handle arithmetic, bitwise, and comparison expressions used in memory displacements [amoco/arch/x86/parsers.py:110-177]().
- **Registers**: Special rules map register strings (such as `%eax`, `st(0)`, `%xmm0`, `%cr0`) to architectural register objects defined in `env` [amoco/arch/x86/parsers.py:182-200]().

### SPARC and MSP430 Parsers
Other architecture parsers follow a similar design pattern. For example, `sparc_syntax` in `amoco/arch/sparc/parsers.py` defines grammar rules for SPARC instructions, memory brackets `[...]`, `%hi`/`%lo` modifiers, and synthetic instruction expansion via `asmhelper(i)` [amoco/arch/sparc/parsers.py:22-199](). Similarly, `msp430_syntax` implements expression parsing and syntax normalization for MSP430 [amoco/arch/msp430/parsers.py:22-123]().

Sources: [amoco/arch/x86/parsers.py:1-200](), [amoco/arch/sparc/parsers.py:22-199](), [amoco/arch/msp430/parsers.py:22-123]()

---

## 4. Data Flow and Architecture Integration

### Formatting Pipeline
The formatting pipeline transforms a raw instruction object into formatted UI tokens.

```mermaid
graph TD
    Instruction["InstructionObject(i)"] --> FormatterSelect["Formatter(IA32_Intel / IA32_ATT)"]
    FormatterSelect --> PfxFunc["pfx(i) -> Token.Prefix"]
    FormatterSelect --> MnemoFunc["mnemo(i) -> Token.Mnemonic"]
    FormatterSelect --> OpersFunc["opers(i) -> Token.Memory / Token.Constant / Token.Register"]
    PfxFunc --> TokenStream["Token Stream List"]
    MnemoFunc --> TokenStream
    OpersFunc --> TokenStream
    TokenStream --> UIRenderer["User Interface Views / Terminal"]

    subD1["amoco.arch.core.Formatter"]
    subD2["amoco/arch/x86/formats.py"]
```
Sources: [amoco/arch/x86/formats.py:7-64](), [amoco/arch/x86/formats.py:78-99]()

### Parsing Pipeline
The assembly parsing pipeline converts raw assembly strings into valid instruction instances containing CAS expressions.

```mermaid
graph TD
    AssemblyString["Assembly Text String"] --> PyparsingEngine["att_syntax_gen / sparc_syntax"]
    PyparsingEngine --> TermParsing["Number / Symbol / Register Parsers"]
    TermParsing --> CASExpressions["amoco.cas.expressions (cst, lab, reg, mem)"]
    CASExpressions --> ActionInstr["action_instr() / asmhelper()"]
    ActionInstr --> InstructionInstance["Instruction Object (e.g. instruction_x64)"]

    subP1["amoco/arch/x86/parsers.py"]
    subP2["amoco/arch/sparc/parsers.py"]
    subP3["amoco.cas.expressions"]
```
Sources: [amoco/arch/x86/parsers.py:71-200](), [amoco/arch/sparc/parsers.py:22-118]()

---

# Page: x86 and x86-64 Backends

# x86 and x86-64 Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/__init__.py](amoco/__init__.py)
- [amoco/arch/x64/cpu_x64.py](amoco/arch/x64/cpu_x64.py)
- [amoco/arch/x64/env.py](amoco/arch/x64/env.py)
- [amoco/arch/x64/formats.py](amoco/arch/x64/formats.py)
- [amoco/arch/x64/utils.py](amoco/arch/x64/utils.py)
- [amoco/arch/x86/env.py](amoco/arch/x86/env.py)
- [amoco/arch/x86/utils.py](amoco/arch/x86/utils.py)

</details>



## Purpose and Scope

The `amoco/arch/x86` and `amoco/arch/x64` directories implement the architecture backends for Intel/AMD IA-32 (32-bit) and IA-32e / AMD64 (64-bit) processors. These backends provide register environments, instruction decoding specifications, semantic translation functions (`asm.py`), assembly formatters (Intel and AT&T), and helper utilities for hardware structures like ModR/M, SIB bytes, control registers, and descriptor tables.

As a parent page, this document provides a high-level overview of the x86/x64 backend architecture. For deep technical details, refer to the child pages:
- [x86/x64 Instruction Specifications](#2.3.1)
- [x86/x64 Instruction Semantics (asm.py)](#2.3.2)
- [FPU and SSE/MMX Extensions](#2.3.3)

---

## Architecture Component Overview

The x86 and x64 backends integrate with amoco's core ISA framework (`amoco.arch.core`) to define processor states, instruction decoders, and formatting engines.

```mermaid
graph TD
    subgraph "Natural Language Space"
        CPU32["IA-32 CPU Backend"]
        CPU64["x86-64 CPU Backend"]
        Decoder["Instruction Decoder"]
    end

    subgraph "Code Entity Space"
        Env64["amoco/arch/x64/env.py"]
        Env32["amoco/arch/x86/env.py"]
        Utils64["amoco/arch/x64/utils.py"]
        Formats64["amoco/arch/x64/formats.py"]
        Cpu64["amoco/arch/x64/cpu_x64.py"]
    end

    CPU64 --> Cpu64
    Cpu64 --> Env64
    Cpu64 --> Formats64
    Decoder --> Utils64
    CPU32 --> Env32
```
Sources: `amoco/arch/x64/cpu_x64.py:1-45`(), `amoco/arch/x64/env.py:1-249`(), `amoco/arch/x64/utils.py:1-33`()

---

## Environment and Register Definitions (`env.py`)

The environment modules define the processor register files, slicing relationships, system flags, control registers, and descriptor table structures for both 32-bit and 64-bit modes.

- **Registers**: In `amoco/arch/x64/env.py` [amoco/arch/x64/env.py:15-24](), 64-bit general-purpose registers (`rax`, `rbx`, `rcx`, `rdx`, `rbp`, `rsp`, `rsi`, `rdi`, `rip`, `rflags`) are defined alongside extended registers (`r8`-`r15`). Slices (`slc`) map sub-registers like `eax`, `ax`, `al`, and `ah`.
- **System and Control Structures**: The 32-bit environment (`amoco/arch/x86/env.py`) defines control registers (`cr0`, `cr2`, `cr3`, `cr4`, `cr8`) with flag slices (`PE`, `PG`, `PAE`, etc.), segment descriptor base/limit caches (`segbase`, `seglimit`), and system table registers (`GDTR`, `IDTR`, `LDTR`, `TR`) [amoco/arch/x86/env.py:88-187]().

```mermaid
graph TD
    subgraph "Register Hierarchy"
        RAX["rax (64-bit)"]
        EAX["eax (32-bit slice)"]
        AX["ax (16-bit slice)"]
        AL["al (8-bit slice)"]
        AH["ah (8-bit slice)"]
    end

    RAX --> EAX
    EAX --> AX
    AX --> AL
    AX --> AH
```
Sources: `amoco/arch/x64/env.py:15-67`(), `amoco/arch/x86/env.py:21-69`()

---

## Decoding Utilities and ModR/M Handling (`utils.py`)

Instruction decoding relies on specialized utility modules (`amoco/arch/x64/utils.py` and `amoco/arch/x86/utils.py`) that extend amoco's base `ispec` framework to process complex x86 addressing modes.

- **`ispec_ia32`**: Custom decorator class that parses Intel-style spec strings containing `/r` or `/0` through `/7` tokens into explicit `Mod`, `REG`, and `RM` bitfields [amoco/arch/x64/utils.py:18-32]().
- **`getModRM`**: Computes memory operands from `ModR/M` and `SIB` bytes, resolving base registers, scaled index registers, displacement values, and RIP-relative addressing [amoco/arch/x64/utils.py:84-170]().
- **REX Prefix Management**: Helper functions such as `getREX`, `getregR`, `getregB`, and `getregRW` extract REX prefix extensions (`W`, `R`, `X`, `B`) to resolve 64-bit register indices and legacy 8-bit register naming rules [amoco/arch/x64/utils.py:34-82]().

Sources: `amoco/arch/x64/utils.py:1-236`(), `amoco/arch/x86/utils.py:1-179`()

---

## Formatters and Assembly Parsers (`formats.py`)

The backend supports multi-syntax disassembly formatting via dedicated formatter configurations.

- **Intel vs. AT&T Formats**: `amoco/arch/x64/formats.py` defines tokenizers for both Intel syntax (`IA32e_Intel`) and AT&T syntax (`IA32e_ATT`). 
- **Token Rendering**: Functions like `mnemo`, `opers`, `deref`, and `oprel` map instruction properties, prefixes, and operands to syntax-highlighted tokens (`Token.Mnemonic`, `Token.Register`, `Token.Memory`, `Token.Constant`) [amoco/arch/x64/formats.py:7-75]().

Sources: `amoco/arch/x64/formats.py:1-187`()

---

## CPU Entrypoints (`cpu_x64.py`)

The CPU definition wires together the instruction set specification, disassembler limits, and execution helpers.

- **`CPU_ia32e`**: Implemented in `amoco/arch/x64/cpu_x64.py`, this class provides architectural entrypoints including program counter retrieval (`getPC`), stack push/pop helpers, and dynamic formatter configuration (`configure`) [amoco/arch/x64/cpu_x64.py:19-44]().
- **Disassembler Integration**: Combines `spec_ia32e` decoders with `instruction_x64` classes and enforces a maximum instruction length of 15 bytes [amoco/arch/x64/cpu_x64.py:13-16]().

Sources: `amoco/arch/x64/cpu_x64.py:1-45`()

---

## Child Pages

For further technical specifics, explore the following child documentation pages:
- [x86/x64 Instruction Specifications](#2.3.1)
- [x86/x64 Instruction Semantics (asm.py)](#2.3.2)
- [FPU and SSE/MMX Extensions](#2.3.3)

---

# Page: x86/x64 Instruction Specifications

# x86/x64 Instruction Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/__init__.py](amoco/__init__.py)
- [amoco/arch/x64/spec_ia32e.py](amoco/arch/x64/spec_ia32e.py)
- [amoco/arch/x64/utils.py](amoco/arch/x64/utils.py)
- [amoco/arch/x86/spec_ia32.py](amoco/arch/x86/spec_ia32.py)
- [amoco/arch/x86/utils.py](amoco/arch/x86/utils.py)

</details>



The scope of this page covers the instruction decoding specifications for the IA-32 (`amoco/arch/x86/spec_ia32.py` [amoco/arch/x86/spec_ia32.py:1-191]()) and IA-32e/x64 (`amoco/arch/x64/spec_ia32e.py` [amoco/arch/x64/spec_ia32e.py:1-206]()) backends within the `amoco` framework. It details how raw byte streams are parsed into structured instruction objects using custom `ispec` extensions, instruction prefix groups, REX prefix parsing, ModRM/SIB decoding routines, and attribute-based preconditions.

---

## 1. Custom Instruction Specification Decorator (`ispec_ia32`)

The `amoco` core architecture provides a base `ispec` class for pattern-matching bit strings. For x86 and x64 architectures, `amoco/arch/x64/utils.py` [amoco/arch/x64/utils.py:18-32]() and `amoco/arch/x86/utils.py` [amoco/arch/x86/utils.py:14-31]() redefine this decorator as `ispec_ia32`. 

This specialized decorator translates Intel-style ModRM shorthand notation (such as `/r` or `/0` through `/7`) into explicit bit fields (`RM(3)`, `REG(3)`, `Mod(2)`) before passing the format string down to the underlying `ispec` parser.

```mermaid
graph TD
    A["RawFormatString"] --> B["ispec_ia32.__init__"]
    B --> C{"Contains Slash?"}
    C -->|"/r"| D["Replace with RM(3) REG(3) Mod(2) ~data(*)"]
    C -->|"/0-/7"| E["Replace with RM(3) OpcodeBits(3) Mod(2) ~data(*)"]
    C -->|"None"| F["Keep Format As-Is"]
    D --> G["ispec.__init__"]
    E --> G
    F --> G

    sub:Sources
    %% amoco/arch/x64/utils.py:18-32
```
Sources: `amoco/arch/x64/utils.py:18-32` [amoco/arch/x64/utils.py:18-32]()

---

## 2. Prefix Groups and REX Prefix Handling

Instruction prefixes are processed before opcode decoding occurs. Prefixes are categorized into groups (Group 1 through Group 4) and tracked in the instruction's `misc` dictionary via helper functions defined in `amoco/arch/x64/spec_ia32e.py` [amoco/arch/x64/spec_ia32e.py:39-88]() and `amoco/arch/x86/spec_ia32.py` [amoco/arch/x86/spec_ia32.py:39-77]().

### Prefix Groups
* **Group 1**: Lock and Repeat prefixes (`0xf0`, `0xf2`, `0xf3`) handled by `prefix_grp1` [amoco/arch/x64/spec_ia32e.py:50-55]().
* **Group 2**: Segment override prefixes (`0x26`, `0x2e`, `0x36`, `0x3e`, `0x64`, `0x65`) handled by `prefix_grp2` [amoco/arch/x64/spec_ia32e.py:57-64]().
* **Group 3**: Operand-size override prefix (`0x66`) handled by `prefix_grp3` [amoco/arch/x64/spec_ia32e.py:67-72]().
* **Group 4**: Address-size override prefix (`0x67`) handled by `prefix_grp4` [amoco/arch/x64/spec_ia32e.py:74-81]().

### REX Prefixes (x64)
In 64-bit mode (`spec_ia32e.py`), REX prefixes (`0x40` to `0x4f`) are parsed by `prefix_REX` [amoco/arch/x64/spec_ia32e.py:83-88]():
```python
@ispec_ia32("8>[ B X R W 0010 ]+", _pfx=("REX", True))
def prefix_REX(obj, B, X, R, W, _pfx):
    if obj.misc["REX"] is not None:
        raise InstructionError(obj)
    obj.misc["REX"] = (W, R, X, B)
```
The REX tuple `(W, R, X, B)` extends register access and operand sizes (e.g., enabling 64-bit operands when `W=1`, or accessing extended registers via `R`, `X`, and `B` bits). Functions such as `getregR`, `getregRW`, `getregRB`, and `getregB` in `amoco/arch/x64/utils.py` [amoco/arch/x64/utils.py:48-81]() use these values to map register indices correctly.

Sources: `amoco/arch/x64/spec_ia32e.py:39-88` [amoco/arch/x64/spec_ia32e.py:39-88](), `amoco/arch/x64/utils.py:48-81` [amoco/arch/x64/utils.py:48-81]()

---

## 3. ModRM and SIB Decoding Engine

The `getModRM` function [amoco/arch/x64/utils.py:84-170]() bridges opcode byte streams and memory/register operands. It handles register-to-register operations, SIB (Scale-Index-Base) bytes, displacement values, and RIP-relative addressing.

```mermaid
graph TD
    A["getModRM(obj, Mod, RM, data)"] --> B{"Mod == 0b11?"}
    B -->|Yes| C["Return Register Operand"]
    B -->|No| D{"Address Size != 16 and RM == 0b100?"}
    D -->|Yes| E["Extract SIB Byte & Compute Index/Base"]
    D -->|No| F["Decode Base Register directly"]
    E --> G["Check RIP-Relative / Disp32 / Base Displacements"]
    F --> G
    G --> H["Read Displacement Bytes (Mod 01 / 10)"]
    H --> I["Return env.mem(...) and remaining data"]

    sub:Sources
    %% amoco/arch/x64/utils.py:84-170
```
Sources: `amoco/arch/x64/utils.py:84-170` [amoco/arch/x64/utils.py:84-170]()

### Key ModRM Behaviors:
1. **Register Direct (`Mod == 0b11`)**: Delegates to `getregB` [amoco/arch/x64/utils.py:92-94]().
2. **SIB Byte Parsing**: When `adrsz != 16` and `RM == 0b100`, the next byte is consumed as an SIB byte to extract base, index, and scale factor (`ss = 1 << sib[6:8].int()`) [amoco/arch/x64/utils.py:96-106]().
3. **RIP-Relative Addressing**: When `Mod == 0` and `RM == 0b101` in 64-bit mode, the base register is set to `env.rip` with a default `env.cs` segment [amoco/arch/x64/utils.py:124-129]().
4. **Displacements**: Consumes 8-bit or 32-bit displacement values based on the `Mod` bits and sign-extends them to match the address size [amoco/arch/x64/utils.py:145-163]().

Sources: `amoco/arch/x64/utils.py:84-170` [amoco/arch/x64/utils.py:84-170]()

---

## 4. Instruction Preconditions

Because many x86/x64 opcodes overlap depending on prefixes (`rep`, `repne`, operand sizes) or CPU operating modes, spec definitions rely on precondition functions (`__obj` parameter in `@ispec_ia32`).

Examples of precondition checks defined in `amoco/arch/x64/spec_ia32e.py` [amoco/arch/x64/spec_ia32e.py:90-134]() and `amoco/arch/x86/spec_ia32.py` [amoco/arch/x86/spec_ia32.py:82-118]() include:
* `precond_rep(obj)`: Ensures the `rep` (`0xf3`) prefix is active [amoco/arch/x64/spec_ia32e.py:90-91]().
* `precond_norep(obj)`: Ensures no `rep` prefix is present [amoco/arch/x64/spec_ia32e.py:94-95]().
* `precond_opdsz(obj)`: Checks operand size override flags [amoco/arch/x64/spec_ia32e.py:98-99]().
* `precond_REX(obj)` / `precond_W1(obj)`: Validates the presence of a REX prefix or `REX.W = 1` for 64-bit operations [amoco/arch/x64/spec_ia32e.py:119-128]().

```mermaid
graph LR
    A["Raw Opcode Byte"] --> B["Precondition Filter"]
    B -->|precond_rep| C["Match PAUSE Instruction"]
    B -->|precond_norep| D["Match NOP Instruction"]
    B -->|precond_W1| E["Match 64-bit width variant"]
    B -->|precond_opdsz| F["Match 16-bit operand variant"]

    sub:Sources
    %% amoco/arch/x64/spec_ia32e.py:90-134
```
Sources: `amoco/arch/x64/spec_ia32e.py:90-134` [amoco/arch/x64/spec_ia32e.py:90-134](), `amoco/arch/x86/spec_ia32.py:82-118` [amoco/arch/x86/spec_ia32.py:82-118]()

---

# Page: x86/x64 Instruction Semantics (asm.py)

# x86/x64 Instruction Semantics (asm.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/arch/x64/asm.py](amoco/arch/x64/asm.py)
- [amoco/arch/x86/asm.py](amoco/arch/x86/asm.py)
- [amoco/arch/x86/hw.py](amoco/arch/x86/hw.py)
- [amoco/arch/x86/structs.py](amoco/arch/x86/structs.py)

</details>



This leaf page details the implementation of instruction semantics for x86 and x64 architectures within `amoco/arch/x86/asm.py` and `amoco/arch/x64/asm.py`. These modules define the translation rules mapping decoded instruction objects (`i`) to state transformations over a functional map (`fmap`), capturing arithmetic, flag updates, control flow transfers, string operations, and system-level mechanisms.

---

## 1. The Functional Map (`fmap`) and Execution State Management

The core abstraction of instruction semantics in Amoco is the `fmap` (functional map), which represents the state of machine registers, memory locations, instruction pointers (`eip` / `rip`), and processor flags (`eflags` / `rflags`). Semantic handlers (`i_*` functions) receive an instruction instance `i` and mutate or update the `fmap`.

Stack manipulation relies on architectural helper functions `push` and `pop` which adjust stack pointers (`esp` / `rsp`) and read/write stack memory zones:

- `push(fmap, x)` decrements the stack pointer by the length of operand `x` and writes `x` to memory at the stack address using stack segment registers (`ss`) [amoco/arch/x86/asm.py:20-23](), [amoco/arch/x64/asm.py:24-27]().
- `pop(fmap, l, sz=0)` reads from stack memory into destination `l` and increments the stack pointer [amoco/arch/x86/asm.py:25-30](), [amoco/arch/x64/asm.py:29-32]().
- `_r32_zx64(op1, x)` handles 32-bit register zero-extension rules to 64-bit general-purpose registers in x64 mode [amoco/arch/x64/asm.py:62-67]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Instruction Decoding"]
        B["Stack Push Operation"]
        C["Register / Flag State"]
    end
    subgraph "Code Entity Space"
        D["amoco/arch/core.py"]
        E["amoco/arch/x64/asm.py::push"]
        F["amoco/arch/x64/env.py"]
        G["amoco/arch/x64/asm.py::i_RET"]
    end
    A --> D
    B --> E
    C --> F
    C --> G
```
*(Sources: `amoco/arch/x64/asm.py` [24-33](), `amoco/arch/x64/env.py` [7-12]())*

Sources: `amoco/arch/x86/asm.py` [20-30](), `amoco/arch/x64/asm.py` [24-67]()

---

## 2. Arithmetic, Flags, and Binary Coded Decimal (BCD)

Arithmetic and logical operations leverage computer algebra system (CAS) primitives like `AddWithCarry`, `SubWithBorrow`, `ROL`, and `ROR` [amoco/arch/x64/asm.py:13-14](), [amoco/arch/x86/asm.py:10](). Flags such as carry (`cf`), zero (`zf`), overflow (`of`), auxiliary carry (`af`), parity (`pf`), and sign (`sf`) are explicitly updated.

Parity and half-carry/half-borrow helpers compute bitwise evaluations:
- `parity(x)` / `parity8(x)` compute bit parity across operands [amoco/arch/x64/asm.py:35-48](), [amoco/arch/x86/asm.py:32-44]().
- `halfcarry` and `halfborrow` evaluate nibble-level carries for BCD operations [amoco/arch/x64/asm.py:51-58](), [amoco/arch/x86/asm.py:47-54]().

x86 legacy BCD instructions are fully implemented in `amoco/arch/x86/asm.py`:

| Handler | Description | Source Reference |
| :--- | :--- | :--- |
| `i_AAA` | ASCII adjust after addition | `[amoco/arch/x86/asm.py:58-66]()` |
| `i_DAA` | Decimal adjust after addition | `[amoco/arch/x86/asm.py:68-81]()` |
| `i_AAS` | ASCII adjust after subtraction | `[amoco/arch/x86/asm.py:83-92]()` |
| `i_DAS` | Decimal adjust after subtraction | `[amoco/arch/x86/asm.py:94-107]()` |
| `i_AAD` | ASCII adjust before division | `[amoco/arch/x86/asm.py:109-119]()` |
| `i_AAM` | ASCII adjust after multiplication | `[amoco/arch/x86/asm.py:121-130]()` |

```mermaid
graph TD
    subgraph "Execution Data Flow"
        H["Instruction i"] --> I["Semantic Handler i_DAA"]
        I --> J["AddWithCarry / SubWithBorrow"]
        J --> K["Update fmap: al, cf, af"]
    end
```
*(Sources: `amoco/arch/x86/asm.py` [68-81]())*

Sources: `amoco/arch/x86/asm.py` [32-136](), `amoco/arch/x64/asm.py` [35-67]()

---

## 3. Control Flow and Stack Operations

Control flow instructions modify the instruction pointer (`eip` or `rip`) and manage procedure linkage frames.

- `i_RET`: Pops the return address from the stack into `ip`/`eip`/`rip`, optionally adjusting the stack pointer by an immediate operand (e.g., `ret imm16`) [amoco/arch/x86/asm.py:187-196](), [amoco/arch/x64/asm.py:107-109]().
- `i_LEAVE`: Implements stack frame teardown (`mov esp, ebp; pop ebp`) [amoco/arch/x86/asm.py:181-185](), [amoco/arch/x64/asm.py:101-105]().
- `i_ENTER`: Allocates a stack frame with nesting level support [amoco/arch/x86/asm.py:161-178]().
- `i_HLT`: Sets the instruction pointer to a top-level symbolic value `top()` representing processor halt state [amoco/arch/x86/asm.py:198-200](), [amoco/arch/x64/asm.py:111-113]().

Sources: `amoco/arch/x86/asm.py` [161-200](), `amoco/arch/x64/asm.py` [101-113]()

---

## 4. String and I/O Operations

String primitives (`INS`, `OUTS`, `CMPS`, `SCAS`, `LODS`, `STOS`) handle repeated memory transfers using address size modifiers (`adrsz`), counters (`ecx`/`rcx`), direction flags (`df`), and segment registers.

- `_ins_(i, fmap, l)` and `_outs_(i, fmap, l)` manage port input/output streams, invoking hardware hooks defined in `amoco/arch/x86/hw.py` [amoco/arch/x86/asm.py:205-255](), [amoco/arch/x64/asm.py:116-164]().
- When the `rep` prefix is active, conditional tests (`tst`) handle loop counter decrements and conditional branch updates based on `ecx` / `rcx` exhaustion [amoco/arch/x64/asm.py:116-128]().

```mermaid
graph TD
    subgraph "String Operation Processing"
        L["Instruction with REP prefix"] --> M["Check adrsz and ecx/rcx counter"]
        M --> N["Perform Memory / Port Transfer"]
        N --> O["Update Source/Destination Register via df flag"]
        O --> P["Update rip/eip and loop counter"]
    end
```
*(Sources: `amoco/arch/x86/asm.py` [205-221](), `amoco/arch/x64/asm.py` [116-128]())*

Sources: `amoco/arch/x86/asm.py` [205-255](), `amoco/arch/x64/asm.py` [116-164]()

---

## 5. Protected Mode, System Structures, and Descriptors

Protected mode, Global/Interrupt Descriptor Tables (GDT/IDT), Task State Segments (TSS), and paging structures are formalized using declarative structure definitions in `amoco/arch/x86/structs.py`. These classes inherit from `StructFormatter` and `StructDefine`:

- **Descriptors & Tables**: `struct_gdtr`, `gdt_entry_t`, `struct_idtr`, `idt_entry_t` parse segment selector limits, base addresses, privilege levels (`dpl`), and gate types [amoco/arch/x86/structs.py:6-163]().
- **Task State Segments**: `tss16_entry_t` and `tss32_entry_t` layout task switch register contexts [amoco/arch/x86/structs.py:192-248]().
- **Paging**: `CR3`, `PDE`, and `PTE` decode page directory and table entries for virtual-to-physical address translation [amoco/arch/x86/structs.py:254-290]().

Sources: `amoco/arch/x86/structs.py` [1-290]()

---

# Page: FPU and SSE/MMX Extensions

# FPU and SSE/MMX Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/arch/x64/spec_fpu.py](amoco/arch/x64/spec_fpu.py)
- [amoco/arch/x64/spec_sse.py](amoco/arch/x64/spec_sse.py)
- [amoco/arch/x86/spec_fpu.py](amoco/arch/x86/spec_fpu.py)
- [amoco/arch/x86/spec_sse.py](amoco/arch/x86/spec_sse.py)
- [tests/test_arch_x64.py](tests/test_arch_x64.py)

</details>



This page details the implementation of x87 Floating Point Unit (FPU) and Streaming SIMD Extensions (SSE/MMX) instruction decoders within the Amoco x86 and x64 architecture backends. Specifically, it covers `amoco/arch/x86/spec_fpu.py`, `amoco/arch/x64/spec_fpu.py`, `amoco/arch/x86/spec_sse.py`, and `amoco/arch/x64/spec_sse.py`, highlighting how instruction specifications (`ISPECS`), prefix-based SIMD disambiguation, and operand parsing are structured and tested.

---

## 1. x87 FPU Specification Subsystem (`spec_fpu.py`)

The FPU decoding logic is shared conceptually between x86 and x64 architectures via `amoco/arch/x86/spec_fpu.py` and `amoco/arch/x64/spec_fpu.py`. These modules populate the `ISPECS` collection with decoders for x87 stack manipulation, arithmetic, transcendental, and control/environment instructions.

### Core FPU Handler Functions
Instruction specifications in `spec_fpu.py` map binary patterns to specific handler routines using the `@ispec_ia32` decorator:
* `ia32_nooperand`: Handles zero-operand instructions such as `EMMS` (`amoco/arch/x86/spec_fpu.py:20-22`).
* `ia32_fpu_reg`: Handles instructions operating on x87 stack registers (`st(i)`), resolving operands via `env.st(reg)` (`amoco/arch/x86/spec_fpu.py:25-38`).
* `ia32_fpu_mem`: Decodes memory-accessing FPU instructions (`FLD`, `FST`, `FADD`, etc.) across various sizes (32-bit, 64-bit, 80-bit packed/BCD, or environment states) using `getModRM` (`amoco/arch/x86/spec_fpu.py:40-110`).
* `ia32_fstsw_ax` and `ia32_fstsw`: Handle variants of `FSTSW` targeting either the `AX` register or a memory destination (`amoco/arch/x86/spec_fpu.py:113-127`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["spec_fpu.py:ISPECS"] -->|"@ispec_ia32"| B["ia32_nooperand"]
    A -->|"@ispec_ia32"| C["ia32_fpu_reg"]
    A -->|"@ispec_ia32"| D["ia32_fpu_mem"]
    A -->|"@ispec_ia32"| E["ia32_fstsw_ax"]
    C -->|calls| F["env.st(reg)"]
    D -->|calls| G["getModRM()"]
```
*Sources: [amoco/arch/x86/spec_fpu.py:17-127](), [amoco/arch/x64/spec_fpu.py:19-128]()*

---

## 2. SSE and MMX Extension Subsystem (`spec_sse.py`)

Streaming SIMD Extensions and MMX instructions are defined in `amoco/arch/x86/spec_sse.py` and `amoco/arch/x64/spec_sse.py`. These decoders manage 128-bit XMM registers, 64-bit MMX registers, packed/scalar single/double precision floating-point operations, and packed integer arithmetic.

### Prefix-Based SIMD Disambiguation
SSE specifications rely heavily on escape opcodes (`0f`, `0f38`), ModRM bytes, and mandatory or optional prefix checks (`check_nopfx`, `set_opdsz_128`, `set_opdsz_mm`). The primary handler functions include:
* `sse_ps`: Decodes packed single-precision (PS) operations, scalar single operations, and MMX/XMM conversion instructions (`amoco/arch/x86/spec_sse.py:52-146`).
* `sse_pd`: Decodes packed double-precision (PD) and integer transfer instructions (such as `MOVD` / `MOVQ`), checking REX prefix widths in x64 mode (`amoco/arch/x64/spec_sse.py:156-168`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    H["spec_sse.py:ISPECS"] -->|"*>[ {0f}{10} /r ]"| I["sse_ps"]
    H -->|"*>[ {0f}{38}{00} /r ]"| J["sse_ps (PSHUFB)"]
    H -->|"*>[ {0f}{6e} /r ]"| K["sse_pd (MOVD/MOVQ)"]
    I -->|calls| L["check_nopfx()"]
    I -->|calls| M["getModRM()"]
    K -->|inspects| N["obj.misc['REX']"]
```
*Sources: [amoco/arch/x86/spec_sse.py:26-194](), [amoco/arch/x64/spec_sse.py:26-196]()*

---

## 3. Decoder Integration and Test Suite Validation

The correctness of FPU and SSE/MMX decoding paths is verified through unit tests in `tests/test_arch_x64.py`. These tests validate complex prefix combinations, operand sizes, and memory reference resolution for SIMD instructions.

### Notable Test Cases
* `test_decoder_001`: Decodes `MOVDQA` with prefix `f\x0f` referencing an XMM register and memory base (`tests/test_arch_x64.py:19-25`).
* `test_decoder_009`: Decodes `CVTSI2SS` with the `\xf3` prefix (`tests/test_arch_x64.py:73-77`).
* `test_decoder_027`: Decodes `CVTTSD2SI` with `\xf2\x48` prefix combination (`tests/test_arch_x64.py:221-226`).
* `test_decoder_30`: Decodes `MOVQ` utilizing `\x66\x48` prefix mapping (`tests/test_arch_x64.py:249-252`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    P["cpu_x64.py:cpu.disassemble"] -->|bytes input| Q["spec_sse.py / spec_fpu.py"]
    Q -->|matches ISPECS| R["Instruction Object"]
    R -->|asserted by| S["tests/test_arch_x64.py"]
    S -->|validates mnemonic & operands| T["Test Pass"]
```
*Sources: [tests/test_arch_x64.py:13-252]()*

---

# Page: ARM Backends (v7/Thumb and v8/AArch64)

# ARM Backends (v7/Thumb and v8/AArch64)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/arch/arm/cpu_armv7.py](amoco/arch/arm/cpu_armv7.py)
- [amoco/arch/arm/cpu_armv8.py](amoco/arch/arm/cpu_armv8.py)
- [amoco/arch/arm/v7/asm.py](amoco/arch/arm/v7/asm.py)
- [amoco/arch/arm/v7/formats.py](amoco/arch/arm/v7/formats.py)
- [amoco/arch/arm/v7/spec_armv7.py](amoco/arch/arm/v7/spec_armv7.py)
- [amoco/arch/arm/v7/spec_thumb.py](amoco/arch/arm/v7/spec_thumb.py)
- [amoco/arch/arm/v7/spec_thumb2.py](amoco/arch/arm/v7/spec_thumb2.py)
- [amoco/arch/arm/v7/utils.py](amoco/arch/arm/v7/utils.py)
- [amoco/arch/arm/v8/asm64.py](amoco/arch/arm/v8/asm64.py)
- [amoco/arch/arm/v8/env64.py](amoco/arch/arm/v8/env64.py)
- [amoco/arch/arm/v8/formats.py](amoco/arch/arm/v8/formats.py)
- [amoco/arch/arm/v8/spec_armv8.py](amoco/arch/arm/v8/spec_armv8.py)
- [amoco/arch/sparc/env.py](amoco/arch/sparc/env.py)
- [tests/test_system_core.py](tests/test_system_core.py)

</details>



The purpose of this section is to detail the implementation of ARM architecture backends in `amoco`, covering ARMv7 32-bit (ARM, Thumb, and Thumb2 instruction sets), their operational semantics, decoding specifications, formatters, utilities, and the ARMv8 64-bit (AArch64) backend alongside their respective CPU entrypoints.

---

## 1. ARMv7 and Thumb/Thumb2 Architecture

The ARMv7 backend supports both 32-bit ARM instructions (`spec_armv7.py`) and mixed 16/32-bit Thumb/Thumb2 instructions (`spec_thumb.py`, `spec_thumb2.py`). Instruction decoding relies on `ispec` bit-pattern decorators, while functional behavior is defined by semantic routines (`asm.py`) that update functional maps (`fmap`).

### 1.1 Instruction Specifications (`spec_armv7`, `spec_thumb`, `spec_thumb2`)

Instruction decoders use bit-pattern specifications. For instance, Thumb-1 data-processing instructions are specified with fixed bit masks mapping to handler functions like `A_default` [amoco/arch/arm/v7/spec_thumb.py:29-47](). Similarly, Thumb-2 instructions utilize 32-bit patterns with immediate expansion logic via `ThumbExpandImm` [amoco/arch/arm/v7/spec_thumb2.py:30-48](), and ARMv7 instructions process 32-bit encodings through `ARMExpandImm` [amoco/arch/arm/v7/spec_armv7.py:30-46]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    specarm["amoco.arch.arm.v7.spec_armv7"]:::no-color
    specthumb["amoco.arch.arm.v7.spec_thumb"]:::no-color
    specthumb2["amoco.arch.arm.v7.spec_thumb2"]:::no-color
    disasm["amoco.arch.arm.cpu_armv7.disassemble"]:::no-color

    specarm --> disasm
    specthumb --> disasm
    specthumb2 --> disasm
```
*Diagram 1: ARMv7 Disassembly Spec Binding*

Sources: `amoco/arch/arm/v7/spec_thumb.py`, `amoco/arch/arm/v7/spec_thumb2.py`, `amoco/arch/arm/v7/spec_armv7.py`, `amoco/arch/arm/cpu_armv7.py`

### 1.2 Semantics and State Management (`asm.py`)

Semantic translation functions (`i_*` handlers) define instruction effects on registers, memory, and flags. State transitions between ARM and Thumb modes are managed by `__check_state`, inspecting the low bit of `pc_` [amoco/arch/arm/v7/asm.py:33-54](). 

- **State Checking**: `__check_state` updates `internals["isetstate"]` when `pc_` has bit 0 set or cleared [amoco/arch/arm/v7/asm.py:33-54]().
- **Instruction Pre-execution**: `__pre` calculates program counter offsets based on current instruction sets (ARM vs Thumb) and retrieves condition execution predicates [amoco/arch/arm/v7/asm.py:63-75]().
- **Flag Updates**: `__setflags` conditions ALU flag updates (`C`, `Z`, `N`, `V`) using conditional execution states [amoco/arch/arm/v7/asm.py:77-87]().

Arithmetic handlers such as `i_ADD` and `i_ADC` delegate computation to `AddWithCarry` and conditionally update processor flags [amoco/arch/arm/v7/asm.py:147-167]().

Sources: `amoco/arch/arm/v7/asm.py`

### 1.3 Formatters and Utilities (`formats.py`, `utils.py`)

Formatting functions convert parsed ARMv7 instruction objects into human-readable token streams. `ARM_V7_full` maps instruction types to specific token formatters like `format_default`, `format_adr`, and `format_deref` [amoco/arch/arm/v7/formats.py:114-128]().

Memory operand rendering (`deref`) manages PC-relative offsets depending on whether the core is executing in ARM or Thumb state [amoco/arch/arm/v7/formats.py:31-54](). Mnemonic formatting (`mnemo`) automatically appends condition suffixes (e.g., `.eq`) and flag-setting suffixes (`S`) [amoco/arch/arm/v7/formats.py:10-17]().

Helper utilities in `utils.py` provide bitwise operations, rotations, and IT-block state trackers:
- `ThumbExpandImm(imm12)`: Decodes Thumb-2 immediate constants [amoco/arch/arm/v7/utils.py:121-149]().
- `InITBlock(itstate)` / `ITAdvance(itstate)`: Manages execution state inside Thumb-2 IT blocks [amoco/arch/arm/v7/utils.py:151-165]().
- `Shift_C` / `DecodeShift`: Handles register shifts with carry propagation [amoco/arch/arm/v7/utils.py:84-110]().

Sources: `amoco/arch/arm/v7/formats.py`, `amoco/arch/arm/v7/utils.py`

---

## 2. ARMv8 (AArch64) Architecture Backend

The ARMv8 64-bit architecture backend implements the AArch64 profile, supporting 64-bit general-purpose registers (`X0`-`X30`), 32-bit register views (`W0`-`W30`), system registers, and SIMD/VFP extension registers (`V0`-`V31`) [amoco/arch/arm/v8/env64.py:20-242]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    env["amoco.arch.arm.v8.env64"]:::no-color
    asm64["amoco.arch.arm.v8.asm64"]:::no-color
    formats["amoco.arch.arm.v8.formats"]:::no-color
    cpu8["amoco.arch.arm.cpu_armv8"]:::no-color

    env --> cpu8
    asm64 --> cpu8
    formats --> cpu8
```
*Diagram 2: ARMv8 Component Architecture*

Sources: `amoco/arch/arm/v8/env64.py`, `amoco/arch/arm/v8/asm64.py`, `amoco/arch/arm/v8/formats.py`, `amoco/arch/arm/cpu_armv8.py`

### 2.1 Environment and Register State (`env64.py`)

`env64.py` defines the application-level register set for AArch64:
- General-purpose registers: `X0` through `X30` [amoco/arch/arm/v8/env64.py:20-50]().
- Lower 32-bit slices: `W0` through `W30` created via `slc` [amoco/arch/arm/v8/env64.py:52-82]().
- Stack pointer (`sp`, `wsp`), program counter (`pc`), and processor state (`pstate`) containing flags `N`, `Z`, `C`, `V` [amoco/arch/arm/v8/env64.py:87-109]().
- Condition code mappings (`CONDITION`) linking condition constants to symbolic boolean expressions over `N`, `Z`, `C`, and `V` [amoco/arch/arm/v8/env64.py:213-230]().

Sources: `amoco/arch/arm/v8/env64.py`

### 2.2 Instruction Semantics and Aliases (`asm64.py`, `formats.py`)

Instruction semantic handlers (`i_*` functions) in `asm64.py` update `fmap` entries for instructions like `i_ADD`, `i_SUB`, `i_ADC`, `i_SBC`, `i_BFM`, and conditional selects (`i_CSEL`) [amoco/arch/arm/v8/asm64.py:26-259]().

Formatters and instruction aliases in `formats.py` handle AArch64 syntactic sugar and mnemonic disassembly:
- `alias_ADD` / `alias_SUB`: Recognizes idioms like `mov`, `cmn`, `cmp`, `neg` [amoco/arch/arm/v8/formats.py:75-102]().
- `alias_BFM`: Decodes bitfield manipulation instructions into `bfi` or `bfxil` aliases [amoco/arch/arm/v8/formats.py:114-124]().
- `alias_EXTR`: Translates extract instructions into `ror` when source registers match [amoco/arch/arm/v8/formats.py:213-220]().

Sources: `amoco/arch/arm/v8/asm64.py`, `amoco/arch/arm/v8/formats.py`

---

## 3. CPU Entrypoints and Integration

Both backends expose high-level `CPU` instances and disassembler objects that integrate environment definitions, formatting rules, and instruction specifications.

- **ARMv7 CPU Entrypoint (`cpu_armv7.py`)**: Configures `instruction_armv7` with `ARM_V7_full` formatting, sets up mode and endianness detection callbacks, and instantiates `CPU_ARMv7` using `env`, `asm`, and `disassemble` [amoco/arch/arm/cpu_armv7.py:7-37]().
- **ARMv8 CPU Entrypoint (`cpu_armv8.py`)**: Configures `instruction_armv8` with `ARM_V8_full`, defines `endian` callback using `env.internals`, and instantiates `CPU_ARMv8` with `env`, `asm64`, and `disassemble` [amoco/arch/arm/cpu_armv8.py:7-31]().

Sources: `amoco/arch/arm/cpu_armv7.py`, `amoco/arch/arm/cpu_armv8.py`

---

# Page: SPARC, MIPS and PowerPC Backends

# SPARC, MIPS and PowerPC Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/arch/arm/v7/env.py](amoco/arch/arm/v7/env.py)
- [amoco/arch/mips/__init__.py](amoco/arch/mips/__init__.py)
- [amoco/arch/mips/cpu_r3000.py](amoco/arch/mips/cpu_r3000.py)
- [amoco/arch/mips/r3000/__init__.py](amoco/arch/mips/r3000/__init__.py)
- [amoco/arch/mips/r3000/asm.py](amoco/arch/mips/r3000/asm.py)
- [amoco/arch/mips/r3000/env.py](amoco/arch/mips/r3000/env.py)
- [amoco/arch/mips/r3000/formats.py](amoco/arch/mips/r3000/formats.py)
- [amoco/arch/ppc32/cpu.py](amoco/arch/ppc32/cpu.py)
- [amoco/arch/ppc32/cpu_e200.py](amoco/arch/ppc32/cpu_e200.py)
- [amoco/arch/ppc32/e200/spec_e200.py](amoco/arch/ppc32/e200/spec_e200.py)
- [amoco/arch/sparc/asm.py](amoco/arch/sparc/asm.py)
- [amoco/arch/sparc/cpu_v8.py](amoco/arch/sparc/cpu_v8.py)
- [amoco/arch/sparc/formats.py](amoco/arch/sparc/formats.py)
- [amoco/arch/sparc/spec_v8.py](amoco/arch/sparc/spec_v8.py)
- [amoco/arch/z80/env.py](amoco/arch/z80/env.py)
- [amoco/system/coff.py](amoco/system/coff.py)
- [amoco/system/memory.py](amoco/system/memory.py)
- [tests/test_arch_sparc.py](tests/test_arch_sparc.py)
- [tests/test_arch_x64_mapper.py](tests/test_arch_x64_mapper.py)

</details>



## Purpose and Scope
This section details the implementation of RISC architecture backends in `amoco`, specifically focusing on **SPARC v8**, **MIPS R3000**, and **PowerPC 32-bit (including the e200/VLE variants)**. These backends provide the instruction decoding specifications (`ispec`), register environments (`env`), semantic execution handlers (`asm`), and pretty-printing formatters (`formats`) necessary for static and symbolic analysis of non-x86 binaries.

---

## 1. SPARC v8 Backend
The SPARC v8 backend (`amoco/arch/sparc/`) implements support for 32-bit SPARC processors, including standard instruction decoding, synthetic instruction renaming, register window management, and big-endian memory access patterns.

### Instruction Specifications (`spec_v8.py`)
Instruction decoders are defined using the `@ispec` decorator over format strings that map bit fields to architecture operands. 
- Load and store instructions (`ld`, `st`, `ldsb`, `ldub`, etc.) are decoded via pattern matchers defined in `[amoco/arch/sparc/spec_v8.py:38-190]()`.
- Arithmetic, logic, and control flow instructions utilize format-3 encodings that extract source registers (`rs1`, `rs2`), destination registers (`rd`), and immediate values (`simm13`).

### Semantics and Environment (`asm.py` and `env.py`)
Semantics handlers (`i_*` functions) translate SPARC instructions into functional map (`fmap`) transformations:
- ALU operations like `i_and`, `i_or`, and `i_xor` update integer condition codes (`icc`) when the instruction flags are set (`[amoco/arch/sparc/asm.py:231-305]()`).
- Memory operations use big-endian addressing conventions (`endian = -1` in `[amoco/arch/sparc/cpu_v8.py:19-20]()`).
- Helper decorators like `__pcnpc` manage program counter (`pc`) and next program counter (`npc`) stepping (`[amoco/arch/sparc/asm.py:31-37]()`).

### Formatting and Synthetic Renaming (`formats.py`)
SPARC assembly formatting supports both standard instruction mnemonics and synthetic instructions (e.g., translating `add %g1, 66, %g1` to `inc 66, %g1`, or `or %g1, %g0, %i0` to `mov %g1, %i0`) via `SPARC_V8_synthetic` and `SPARC_V8_full` formatters (`[amoco/arch/sparc/formats.py:157-184]()`).

```mermaid
graph TD
    SpecFile["amoco/arch/sparc/spec_v8.py"] -->|ISPECS decoders| DisasmEngine["amoco/arch/sparc/cpu_v8.py"]
    EnvFile["amoco/arch/sparc/env.py"] -->|Register and flag bindings| AsmHandlers["amoco/arch/sparc/asm.py"]
    DisasmEngine -->|CPU instance| CpuObj["CPU Object"]
    FormatsFile["amoco/arch/sparc/formats.py"] -->|SPARC_V8_synthetic| FormatterObj["Instruction Formatter"]
```
Sources: `[amoco/arch/sparc/spec_v8.py:31-190]()`, `[amoco/arch/sparc/asm.py:31-305]()`, `[amoco/arch/sparc/formats.py:157-184]()`, `[amoco/arch/sparc/cpu_v8.py:1-25]()`

---

## 2. MIPS R3000 Backend
The MIPS R3000 backend (`amoco/arch/mips/r3000/`) implements a 32-bit RISC architecture with delayed branching semantics.

### Delayed Branching & Semantics (`asm.py`)
MIPS instructions utilize delayed control transfer, meaning the instruction immediately following a branch or jump (the branch delay slot) executes before the target takes effect.
- The `__npc` decorator advances `pc` and `npc` while managing delayed execution updates via `fmap.update_delayed()` (`[amoco/arch/mips/r3000/asm.py:14-20]()`).
- Arithmetic (`i_ADD`, `i_SUB`) and bitwise operations (`i_AND`, `i_OR`, `i_XOR`) explicitly check for the zero register (`zero`), omitting writes to `zero` (`[amoco/arch/mips/r3000/asm.py:28-93]()`).
- Conditional branches (`i_BEQ`, `i_BNE`, `i_BGEZ`) construct branch conditions using `tst` expressions [amoco/arch/mips/r3000/asm.py:135-180]().

Sources: `[amoco/arch/mips/r3000/asm.py:1-180]()`

---

## 3. PowerPC 32 and e200 (VLE) Backends
The PowerPC architecture family in `amoco` spans standard Book-E 32-bit instructions (`amoco/arch/ppc32/`) and embedded e200 / VLE (Variable-Length Encoding) extensions (`amoco/arch/ppc32/e200/`).

### CPU Entrypoints and Specifications
- The standard PPC32 backend initializes via `[amoco/arch/ppc32/cpu.py]()`, which imports `spec_booke` as its primary decoding source with big-endian data handling (`endian = -1`) (`[amoco/arch/ppc32/cpu.py:15-25]()`).
- The e200 backend (`[amoco/arch/ppc32/cpu_e200.py]()`) extends the Book-E instruction set by importing `spec_vle` (`[amoco/arch/ppc32/e200/spec_e200.py:9]()`) to parse variable-length 16-bit and 32-bit VLE instructions used in Freescale/NXP embedded microcontrollers.

```mermaid
graph TD
    MipsAsm["amoco/arch/mips/r3000/asm.py"] -->|Delayed branch handlers| MipsCpu["amoco/arch/mips/cpu_r3000.py"]
    PpcCpu["amoco/arch/ppc32/cpu.py"] -->|Book E ISA| PpcSpec["amoco/arch/ppc32/spec_booke.py"]
    E200Cpu["amoco/arch/ppc32/cpu_e200.py"] -->|VLE spec extensions| E200Spec["amoco/arch/ppc32/e200/spec_e200.py"]
```
Sources: `[amoco/arch/mips/r3000/asm.py:1-20]()`, `[amoco/arch/ppc32/cpu.py:1-25]()`, `[amoco/arch/ppc32/cpu_e200.py:1-26]`, `[amoco/arch/ppc32/e200/spec_e200.py:1-9]()`

---

# Page: Microcontroller, VM and Misc Backends

# Microcontroller, VM and Misc Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/arch/avr/asm.py](amoco/arch/avr/asm.py)
- [amoco/arch/avr/formats.py](amoco/arch/avr/formats.py)
- [amoco/arch/dwarf/__init__.py](amoco/arch/dwarf/__init__.py)
- [amoco/arch/dwarf/asm.py](amoco/arch/dwarf/asm.py)
- [amoco/arch/dwarf/cpu.py](amoco/arch/dwarf/cpu.py)
- [amoco/arch/dwarf/env.py](amoco/arch/dwarf/env.py)
- [amoco/arch/dwarf/formats.py](amoco/arch/dwarf/formats.py)
- [amoco/arch/dwarf/spec.py](amoco/arch/dwarf/spec.py)
- [amoco/arch/eBPF/cpu.py](amoco/arch/eBPF/cpu.py)
- [amoco/arch/eBPF/cpu_bpf.py](amoco/arch/eBPF/cpu_bpf.py)
- [amoco/arch/msp430/cpu.py](amoco/arch/msp430/cpu.py)
- [amoco/arch/msp430/env.py](amoco/arch/msp430/env.py)
- [amoco/arch/msp430/formats.py](amoco/arch/msp430/formats.py)
- [amoco/arch/msp430/spec_msp430.py](amoco/arch/msp430/spec_msp430.py)
- [amoco/arch/pic/F46K22/asm.py](amoco/arch/pic/F46K22/asm.py)
- [amoco/arch/pic/cpu_pic18f46k22.py](amoco/arch/pic/cpu_pic18f46k22.py)
- [amoco/arch/riscv/cpu_rv32i.py](amoco/arch/riscv/cpu_rv32i.py)
- [amoco/arch/riscv/cpu_rv64i.py](amoco/arch/riscv/cpu_rv64i.py)
- [amoco/arch/superh/cpu_sh4.py](amoco/arch/superh/cpu_sh4.py)
- [amoco/arch/tricore/asm.py](amoco/arch/tricore/asm.py)
- [amoco/arch/tricore/cpu.py](amoco/arch/tricore/cpu.py)
- [amoco/arch/tricore/env.py](amoco/arch/tricore/env.py)
- [amoco/arch/v850/asm.py](amoco/arch/v850/asm.py)
- [amoco/arch/w65c02/cpu.py](amoco/arch/w65c02/cpu.py)
- [amoco/arch/wasm/cpu.py](amoco/arch/wasm/cpu.py)
- [amoco/arch/z80/cpu_gb.py](amoco/arch/z80/cpu_gb.py)
- [amoco/arch/z80/cpu_z80.py](amoco/arch/z80/cpu_z80.py)
- [amoco/cas/utils.py](amoco/cas/utils.py)
- [amoco/system/baremetal/atmega328p.py](amoco/system/baremetal/atmega328p.py)

</details>



## Purpose and Scope

This section covers the implementation details of various microcontroller architectures, virtual machine instruction sets, and miscellaneous stack-based interpretation engines supported within the `amoco` framework (`amoco.arch`). These lightweight or non-traditional instruction set architectures (ISAs) use the same core decoding, environment modeling, and symbolic evaluation components (`amoco.arch.core`, `amoco.cas`) as full-scale desktop architectures, but present unique decoding strategies, addressing modes, and register file layouts.

Sources:
- `amoco/arch/msp430/cpu.py:1-22`
- `amoco/arch/dwarf/cpu.py:1-20`

---

## 1. MSP430 16-Bit Microcontroller Backend

The Texas Instruments MSP430 backend provides decoding, instruction formatting, synthetic macro handling, and register/memory environment setup for the 16-bit RISC architecture.

### CPU Entry Point and Disassembler Setup
The CPU configuration instantiates an `instruction_msp430` class bound to an MSP430-specific formatter and disassembler module (`amoco/arch/msp430/cpu.py`).

```python
# amoco/arch/msp430/cpu.py
instruction_msp430 = type("instruction_msp430", (instruction,), {})
instruction_msp430.set_formatter(MSP430_synthetic)
disassemble = disassembler([spec_msp430], iclass=instruction_msp430)
disassemble.maxlen = 6
cpu = CPU(env, asm, disassemble, env.pc)
```

### Addressing Modes and Operand Decoders (`spec_msp430.py`)
Instruction specifications in `amoco/arch/msp430/spec_msp430.py` utilize the `getopd` helper function to resolve complex addressing modes (register, indexed, symbolic, absolute, indirect register, and indirect autoincrement) alongside Constant Generator Registers (`CGR`) for registers `R2` and `R3`.

Sources:
- `amoco/arch/msp430/cpu.py:1-22`
- `amoco/arch/msp430/spec_msp430.py:22-63`
- `amoco/arch/msp430/formats.py:74-142`

---

## 2. Z80 and GameBoy (LR35902) Backends

The Z80 architecture family is split into standard Mostek Z80 and Nintendo GameBoy (LR35902) variants, sharing core instruction structures while employing distinct register environments and formatters.

### Architecture Routing
- **GameBoy CPU (`cpu_gb.py`)**: Uses `instruction_gb` bound to `GB_full` formatter (`amoco/arch/z80/formats.py`) and `spec_gb`.
- **Mostek Z80 CPU (`cpu_z80.py`)**: Uses `instruction_z80` bound to `Mostek_full` formatter and `spec_mostek`.

```mermaid
graph TD
    Z80Files["Z80 Backend Files"] --> GBEntry["amoco/arch/z80/cpu_gb.py"]
    Z80Files --> Z80Entry["amoco/arch/z80/cpu_z80.py"]
    GBEntry --> GBFormat["amoco/arch/z80/formats.py (GB_full)"]
    Z80Entry --> Z80Format["amoco/arch/z80/formats.py (Mostek_full)"]
    GBEntry --> GBSpec["amoco/arch/z80/spec_gb.py"]
    Z80Entry --> Z80Spec["amoco/arch/z80/spec_mostek.py"]
```
*Figure 2.6.1: Z80 and GameBoy Code Entity Mapping*

Sources:
- `amoco/arch/z80/cpu_gb.py:1-21`
- `amoco/arch/z80/cpu_z80.py:1-21`

---

## 3. PIC, AVR and W65C02 Microcontrollers

Other 8-bit and 16-bit microcontroller backends follow parallel design patterns, mapping hardware architectures to `amoco.arch.core.CPU` abstractions:

- **PIC Architecture (`amoco/arch/pic/cpu_pic18f46k22.py`)**: Targets the PIC18F46K22 microcontrollers using `instruction_f46k22` and `PIC_full` formatters.
- **AVR Architecture (`amoco/arch/avr/`)**: Provides instruction specifications and formatters for Atmel AVR microcontrollers (such as ATmega328P environments).
- **W65C02 Architecture (`amoco/arch/w65c02/cpu.py`)**: Implements the 65c02 8-bit microprocessor backend.

Sources:
- `amoco/arch/pic/cpu_pic18f46k22.py:1-21`
- `amoco/arch/w65c02/cpu.py:1-15`

---

## 4. Embedded 32-Bit RISC Backends (TriCore, V850, SuperH, RISC-V)

For modern embedded 32-bit controllers and application processors, `amoco` implements several dedicated backends:
- **TriCore (`amoco/arch/tricore/cpu.py`)**: Infineon TriCore 32-bit unified processor architecture.
- **V850 (`amoco/arch/v850/`)**: NEC/Renesas V850 family 32-bit RISC processor.
- **SuperH (`amoco/arch/superh/cpu_sh4.py`)**: Hitachi SH-4 32-bit RISC architecture.
- **RISC-V (`amoco/arch/riscv/cpu_rv32i.py`, `cpu_rv64i.py`)**: Base integer instruction sets for RV32I and RV64I.

Sources:
- `amoco/arch/tricore/env.py:1-10`
- `amoco/arch/v850/asm.py:1-10`

---

## 5. Virtual Machines and JIT Filter Architectures (eBPF and WASM)

Virtual machine filter engines and bytecode architectures are integrated to analyze eBPF programs, classic BPF capture filters, and WebAssembly modules.

### eBPF and Classic BPF
The eBPF backend defines standard registers and instruction sets (`amoco/arch/eBPF/cpu.py`), while classic BPF (`amoco/arch/eBPF/cpu_bpf.py`) configures accumulator (`env.A`), index register (`env.X`), and memory scratchpad (`env.M`) structures.

```python
# amoco/arch/eBPF/cpu_bpf.py
disassemble = disassembler([spec_bpf], iclass=instruction_BPF)
cpu = CPU(env, asm, disassemble, env.pc)
cpu.registers = [env.A, env.X] + env.M + [env.pc]
```

### WebAssembly (WASM)
The WASM backend (`amoco/arch/wasm/cpu.py`) handles stack-based WebAssembly binary bytecode decoding and representation.

Sources:
- `amoco/arch/eBPF/cpu.py:1-21`
- `amoco/arch/eBPF/cpu_bpf.py:1-22`

---

## 6. DWARF Expression Machine

The DWARF expression machine (`amoco/arch/dwarf`) is a specialized stack-based virtual machine used in DWARF debugging information entries (DIEs) to compute runtime memory addresses and register locations (e.g., frame base calculations).

### Environment and Registers (`env.py`)
The DWARF VM environment defines an operation pointer (`op_ptr`), a stack pointer (`sp`), and a 6-bit stack element descriptor (`stack_elt`) inside `amoco/arch/dwarf/env.py`.

```python
# amoco/arch/dwarf/env.py
WORD = 64
with is_reg_pc:
    op_ptr = reg("op_ptr", 64)
with is_reg_stack:
    sp = reg("sp", 64)
stack_elt = reg("stack_elt", 6)
```

### Bytecode Specification (`spec.py`)
Instruction specifications in `amoco/arch/dwarf/spec.py` map DWARF opcodes (`DW_OP_*`) to arithmetic, stack manipulation, and control flow instructions. Variable-length operands use LEB128 and SLEB128 decoders (`amoco.system.utils`).

```mermaid
graph TD
    DwarfCPU["amoco/arch/dwarf/cpu.py"] --> DwarfEnv["amoco/arch/dwarf/env.py"]
    DwarfCPU --> DwarfSpec["amoco/arch/dwarf/spec.py"]
    DwarfCPU --> DwarfFormat["amoco/arch/dwarf/formats.py"]
    DwarfSpec --> LebDecoder["amoco/system/utils.py (read_leb128 / read_sleb128)"]
    DwarfSpec --> IspecEngine["amoco/arch/core.py (@ispec)"]
```
*Figure 2.6.2: DWARF Expression Machine Architecture Mapping*

Sources:
- `amoco/arch/dwarf/cpu.py:1-20`
- `amoco/arch/dwarf/env.py:1-28`
- `amoco/arch/dwarf/spec.py:1-180`

---

# Page: Symbolic Algebra (amoco.cas)

# Symbolic Algebra (amoco.cas)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/cas/expressions.py](amoco/cas/expressions.py)
- [amoco/cas/mapper.py](amoco/cas/mapper.py)

</details>



The `amoco.cas` package serves as the core Computer Algebra System (CAS) for Amoco. It provides a rich hierarchy of symbolic expressions, functional state maps (`mapper`), execution tracing, and interfaces to SMT solvers. These symbolic abstractions allow Amoco to perform static analysis, path predicate generation, and symbolic execution across diverse instruction set architectures.

This is a parent page providing a high-level overview. For deep technical details, refer to the child pages:
- **3.1** [Expression Classes](#3.1)
- **3.2** [Mappers and State Tracking](#3.2)
- **3.3** [SMT Solver Integration](#3.3)

---

## 3.1. Expression Classes

All symbolic data representation in Amoco relies on the expression class hierarchy rooted at `exp` [amoco/cas/expressions.py:10-12](). Expressions are immutable-like objects representing constants, registers, variables, memory pointers, operations, and vectors. 

The package defines various bit-mask categories (`et_cst`, `et_reg`, `et_mem`, `et_ptr`, `et_vec`, etc.) [amoco/cas/expressions.py:83-99]() to rapidly query expression types via type flags. Expressions support overloaded operators for arithmetic, bitwise manipulation, and slicing, making it straightforward to construct and simplify complex symbolic expressions derived from instruction semantics.

```mermaid
graph TD
    sub5 ["Natural Language Space"]
    sub6 ["Code Entity Space"]
    
    sub5 -->|"Core Base Class"| sub6
    sub5 -->|"Constant Value"| sub6
    sub5 -->|"Register"| sub6
    sub5 -->|"Memory Access"| sub6

    sub6 --> A["exp (amoco/cas/expressions.py:107)"]
    A --> B["cst (Constant)"]
    A --> C["reg (Register)"]
    A --> D["mem (Memory Reference)"]
    A --> E["ptr (Pointer Expression)"]
    A --> F["op / uop (Operations)"]
    A --> G["slc (Slicing)"]
```

*Title: Expression Hierarchy Mapping*

For details on individual expression classes, type masks, and simplification heuristics, see [Expression Classes](#3.1).

**Sources:**
- `amoco/cas/expressions.py:1-2471`

---

## 3.2. Mappers and State Tracking

A `mapper` is a symbolic functional representation of the execution of a set of instructions [amoco/cas/mapper.py:33-35](). It maps storage locations (registers and memory pointers) to their respective symbolic expressions. 

Key components of the state tracking framework include:
- **Mappings (`__map`)**: Ordered lists of variable or register assignments reflecting execution order [amoco/cas/mapper.py:43-47]().
- **Memory Maps (`__Mem`)**: Symbolic memory zones managing reads, writes, and pointer aliasing resolution [amoco/cas/mapper.py:48-49, 183-202]().
- **Conditions (`conds`)**: Predicates collected along an execution path that must hold true [amoco/cas/mapper.py:50]().

```mermaid
graph TD
    sub7 ["Execution Flow"]
    sub8 ["Mapper Architecture"]

    sub7 -->|"Instruction List"| sub8
    sub7 -->|"State Updates"| sub8

    sub8 --> M["mapper (amoco/cas/mapper.py:33)"]
    M --> MAP["generation / __map"]
    M --> MEM["MemoryMap (__Mem)"]
    M --> CND["conds (Path Conditions)"]
```

*Title: Mapper State Architecture*

For details on state tracking, expression composition, memory aliasing, and functional block maps, see [Mappers and State Tracking](#3.2).

**Sources:**
- `amoco/cas/mapper.py:1-496`

---

## 3.3. SMT Solver Integration

To reason about feasibility, path constraints, and branch targets during advanced static analysis, Amoco translates expressions into representations compatible with SMT-LIB and the Z3 solver backend. 

The SMT integration module handles:
- Translating Amoco `exp` objects and `mapper` conditions into SMT assertions.
- Managing solver contexts and variable bindings.
- Performing satisfiability queries used primarily in solver-assisted path-predicate disassembly and control flow graph recovery.

For details on translation routines, Z3 interface usage, and path-predicate queries, see [SMT Solver Integration](#3.3).

---

# Page: Expression Classes

# Expression Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/cas/expressions.py](amoco/cas/expressions.py)

</details>



The expressions module (`amoco/cas/expressions.py`) implements the core hierarchy of symbolic expressions used across the entire `amoco` framework [amoco/cas/expressions.py:7-12](). All symbolic representations of data, registers, constants, memory references, and operations inherit from the foundational `exp` base class [amoco/cas/expressions.py:107-109]().

---

## Core Base Class (`exp`) and Type Masks

The `exp` class defines mandatory attributes, bit sizes, sign flags, and shared helper methods for all symbolic objects [amoco/cas/expressions.py:107-119](). 

### Attributes and Properties
* `size`: The bit-width of the expression (default is `0`) [amoco/cas/expressions.py:112]().
* `sf`: The sign flag boolean (default is `False` for unsigned) [amoco/cas/expressions.py:113]().
* `length`: Property returning the byte size (`size // 8`) [amoco/cas/expressions.py:114]().
* `mask`: Property returning the bit mask (`(1 << size) - 1`) [amoco/cas/expressions.py:115]().

### Expression Type Masks
`amoco` uses bitmasks to identify expression types quickly during symbolic manipulation and pattern matching [amoco/cas/expressions.py:83-99]():

| Mask Constant | Hex Value | Description |
| :--- | :--- | :--- |
| `et_cst` | `0x00001` | Constant value [amoco/cas/expressions.py:83]() |
| `et_reg` | `0x00002` | Hardware or virtual register [amoco/cas/expressions.py:84]() |
| `et_slc` | `0x00100` | Bit-slice expression [amoco/cas/expressions.py:90]() |
| `et_ext` | `0x00200` | External reference [amoco/cas/expressions.py:91]() |
| `et_lab` | `0x00400` | Label / code address [amoco/cas/expressions.py:92]() |
| `et_mem` | `0x00800` | Memory dereference [amoco/cas/expressions.py:93]() |
| `et_ptr` | `0x01000` | Pointer offset / calculation [amoco/cas/expressions.py:94]() |
| `et_tst` | `0x02000` | Test or boolean condition [amoco/cas/expressions.py:95]() |
| `et_eqn` | `0x04000` | Equation / equality [amoco/cas/expressions.py:96]() |
| `et_vec` | `0x08000` | Vector expression [amoco/cas/expressions.py:97]() |
| `et_cmp` | `0x10000` | Composite expression [amoco/cas/expressions.py:98]() |
| `et_msk` | `0x3FFFF` | Combined bitmask covering all types [amoco/cas/expressions.py:99]() |

```mermaid
graph TD
    NaturalConcept["Expression Architecture Concepts"] --> CoreClass["exp Base Class (amoco/cas/expressions.py:107)"]
    NaturalConcept --> TypeSystem["Expression Type Bitmasks (amoco/cas/expressions.py:83)"]
    
    CoreClass --> Attr["Attributes: size, sf, length, mask"]
    CoreClass --> Methods["Methods: eval, simplify, bit, bytes"]
    
    TypeSystem --> CST["et_cst (0x00001)"]
    TypeSystem --> REG["et_reg (0x00002)"]
    TypeSystem --> MEM["et_mem (0x00800)"]
    TypeSystem --> SLC["et_slc (0x00100)"]
    TypeSystem --> VEC["et_vec (0x08000)"]
```
*Sources: [amoco/cas/expressions.py:83-148]()*

---

## Argument Validation Decorators

To enforce type correctness, size matching, and numeric coercions across expression operations, the module defines several decorators [amoco/cas/expressions.py:28-78]():

* `@_checkarg1_exp`: Ensures the first argument passed to a function is an instance of `exp` [amoco/cas/expressions.py:28-36]().
* `@_checkarg_sizes`: Verifies that binary operation operands share identical bit sizes unless one has size `0` [amoco/cas/expressions.py:39-47]().
* `@_checkarg_numeric`: Automatically coerces standard Python integer arguments into `cst` objects and float arguments into `cfp` objects matching the target expression size [amoco/cas/expressions.py:50-58]().
* `@_checkarg_slice`: Validates Python `slice` objects against the bounds of the target expression [amoco/cas/expressions.py:61-78]().

```mermaid
graph TD
    InputArg["Method Argument Input"] --> DecoratorCheck{"Decorator Applied?"}
    DecoratorCheck -->|"@_checkarg1_exp"| CheckExp["Verify isinstance(arg0, exp)"]
    DecoratorCheck -->|"@_checkarg_sizes"| CheckSize["Verify self.size == n.size"]
    DecoratorCheck -->|"@_checkarg_numeric"| CheckNum["Coerce int->cst, float->cfp"]
    DecoratorCheck -->|"@_checkarg_slice"| CheckSlice["Verify 0 <= start < stop <= size"]
    
    CheckExp --> Pass["Execution Proceeds"]
    CheckSize --> Pass
    CheckNum --> Pass
    CheckSlice --> Pass
```
*Sources: [amoco/cas/expressions.py:28-78]()*

---

## Evaluation, Slicing, and Methods

The `exp` base class provides foundational methods for evaluating expressions against symbolic environments, performing bit extractions, and slicing [amoco/cas/expressions.py:149-234]():

* `eval(env)`: Evaluates the expression within a given mapper environment, handling top/undefined states [amoco/cas/expressions.py:149-156]().
* `simplify(**kargs)`: Simplifies expressions using heuristic rules [amoco/cas/expressions.py:158-160]().
* `bit(i)`: Extracts the `i`-th bit expression using a 1-bit slice [amoco/cas/expressions.py:207-210]().
* `bytes(sta, sto, endian)`: Extracts byte-level slices honoring endianness conventions (`1` for little-endian, `-1` for big-endian) [amoco/cas/expressions.py:212-223]().
* `__getitem__(i)`: Implements Python slicing syntax (`exp[start:stop]`), returning a `slicer` expression wrapper [amoco/cas/expressions.py:226-228]().

```mermaid
graph TD
    UserQuery["User Expression Call"] --> BaseMethod["exp Class Methods (amoco/cas/expressions.py)"]
    
    BaseMethod --> Eval["exp.eval(env) [amoco/cas/expressions.py:149]"]
    BaseMethod --> Simplify["exp.simplify() [amoco/cas/expressions.py:158]"]
    BaseMethod --> BitExtract["exp.bit(i) [amoco/cas/expressions.py:207]"]
    BaseMethod --> ByteExtract["exp.bytes(...) [amoco/cas/expressions.py:212]"]
    BaseMethod --> Slicing["exp.__getitem__(slice) [amoco/cas/expressions.py:226]"]
    
    Slicing --> Decorator["@_checkarg_slice [amoco/cas/expressions.py:61]"]
    Decorator --> SlicerObj["Returns slicer(self, start, size)"]
```
*Sources: [amoco/cas/expressions.py:61-78](), [amoco/cas/expressions.py:149-234]()*

---

# Page: Mappers and State Tracking

# Mappers and State Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/cas/blobs.py](amoco/cas/blobs.py)
- [amoco/cas/mapper.py](amoco/cas/mapper.py)
- [amoco/cas/tracker.py](amoco/cas/tracker.py)
- [amoco/code.py](amoco/code.py)
- [tests/test_cas_blob.py](tests/test_cas_blob.py)
- [tests/test_code.py](tests/test_code.py)

</details>



This page details the implementation of symbolic mappers, generation tracking, structured memory blobs, and code functional mapping within the `amoco.cas` and `amoco.code` modules. A **mapper** acts as a functional transformer mapping program locations (registers and memory addresses) to symbolic expressions during symbolic execution.

---

## 1. Overview of the `mapper` Class

The core evaluation engine for symbolic execution in Amoco is the `mapper` class defined in `amoco/cas/mapper.py`. A mapper processes a sequence of instructions, updating an internal symbolic state that records register assignments, memory writes, aliases, and path conditions.

### Key Attributes and Data Structures

- `__map`: An ordered mapping of locations to expressions, backed by a `generation` dictionary (`[amoco/cas/mapper.py:44-47]`, `[amoco/cas/tracker.py:8-23]()`).
- `__Mem`: A local `MemoryMap` instance tracking symbolic memory zones (`[amoco/cas/mapper.py:48-49, 60]()`).
- `conds`: A list of path conditions that must hold true for the mapper state (`[amoco/cas/mapper.py:50, 61]()`).
- `cur`: Optional reference to the task or execution context (`[amoco/cas/mapper.py:51, 62]()`).

When instantiated with a list of instructions, the mapper iteratively executes each instruction via `instr(self)` (`[amoco/cas/mapper.py:56-69]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Instruction List"] --> B["Symbolic Execution Engine"]
      B --> C["Register and Memory Mapping"]
      C --> D["Memory Aliasing Resolution"]
    end
    subgraph "Code Entity Space"
      E["amoco/cas/mapper.py::mapper::__init__"] --> F["amoco/cas/tracker.py::generation"]
      F --> G["amoco/system/memory.py::MemoryMap"]
      G --> H["amoco/cas/mapper.py::mapper::aliasing"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
*Sources: `[amoco/cas/mapper.py:33-70](), [amoco/cas/tracker.py:8-23](), [amoco/system/memory.py]()`*

---

## 2. Register Access, Memory Queries, and Aliasing

The `mapper` provides accessor methods to query registers (`R`) and memory locations (`M`) while accounting for pointer aliasing (`[amoco/cas/mapper.py:163-207]()`).

### Core Methods

- `R(x)`: Retrieves the symbolic expression associated with register `x`, defaulting to `x` if unmodified (`[amoco/cas/mapper.py:163-165]()`).
- `M(k)`: Retrieves the symbolic expression or memory block for a memory pointer expression `k`. It checks for pointer aliasing against prior writes in `__map` or queries the local memory map `_Mem_read` (`[amoco/cas/mapper.py:167-180]()`).
- `aliasing(k)`: Checks whether subsequent writes in the mapper's history overlap with memory location `k` (`[amoco/cas/mapper.py:182-202]()`).
- `inputs()` and `outputs()`: Determine antecedent and image locations used or modified by the mapper state (`[amoco/cas/mapper.py:78-102]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      I["Memory Read Request"] --> J["Check Pointer Aliasing"]
      J -->|Aliased| K["Construct Composite Memory Expression"]
      J -->|Not Aliased| L["Read from MemoryMap Zone"]
    end
    subgraph "Code Entity Space"
      M["amoco/cas/mapper.py::mapper::M"] --> N["amoco/cas/mapper.py::mapper::aliasing"]
      N -->|n > 0| O["expr::mem"]
      N -->|n == 0| P["amoco/cas/mapper.py::mapper::_Mem_read"]
    end
    I -.-> M
    J -.-> N
    K -.-> O
    L -.-> P
```
*Sources: `[amoco/cas/mapper.py:167-207]()`*

---

## 3. State Tracking and Generation History (`amoco.cas.tracker`)

The `amoco/cas/tracker.py` module provides dictionary classes that record modification history across generations of symbolic execution.

### Tracker Classes

- `generation`: Subclasses Python's `dict` to intercept `__setitem__` calls, recording the previous value assigned to a key into `self.hist = (k, self.get(k, k))` (`[amoco/cas/tracker.py:8-14]()`).
- `nextgeneration`: Manages multi-versioned histories for keys, allowing retrieval of values at specific generation indices via `keygen(k, g)` or `getgen(g)` (`[amoco/cas/tracker.py:25-65]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      Q["Variable Assignment"] --> R["Record Previous Value History"]
      R --> S["Multi-Version Generation Lookup"]
    end
    subgraph "Code Entity Space"
      T["amoco/cas/tracker.py::generation::__setitem__"] --> U["amoco/cas/tracker.py::generation::hist"]
      T --> V["amoco/cas/tracker.py::nextgeneration::__setitem__"]
      V --> W["amoco/cas/tracker.py::nextgeneration::getgen"]
    end
    Q -.-> T
    R -.-> U
    S -.-> W
```
*Sources: `[amoco/cas/tracker.py:8-65]()`*

---

## 4. Symbolic Blobs (`amoco.cas.blobs`)

Structured memory objects, arrays, and C-like structures are represented as **blobs** in `amoco/cas/blobs.py`. Blobs act as meta-expression producers that interface with `MemoryMap` and `mapper` instances (`[amoco/cas/blobs.py:34-45]()`).

### Blob Classes

- `blob`: Base class exposing an expression API (`etype`, `size`, `length`, `bytes`) for constant or structured data (`[amoco/cas/blobs.py:34-156]()`).
- `blob_ptr`: Represents a pointer to structured data of type `dt` at address `a`. Supports slicing, array casting (`as_array`), and evaluation against an execution environment (`[amoco/cas/blobs.py:161-229](), [tests/test_cas_blob.py:15-65]()`).
- `blob_comp`: Composite blob class for structured layouts (`[tests/test_cas_blob.py:88-116]()`).

---

## 5. Code Blocks and Functional Maps (`amoco.code`)

The `amoco/code.py` module defines assembly instruction blocks (`block`) and functions (`func`), which serve as nodes in Control Flow Graphs (`cfg.graph`) (`[amoco/code.py:11-25]()`).

### Block and Function API

- `block`: Holds a sequence of instructions (`instr`), tracking byte length and memory footprint (`support`), and supports instruction-aligned slicing and cutting (`[amoco/code.py:41-168](), [tests/test_code.py:9-31]()`).
- `func`: Represents a function Control-Flow-Graph containing connected basic blocks (`[amoco/code.py:171-224](), [tests/test_code.py:33-63]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      X["Instruction Sequence"] --> Y["Block Construction"]
      Y --> Z["CFG Graph Node Collection"]
      Z --> AA["Function Functional Map"]
    end
    subgraph "Code Entity Space"
      AB["amoco/code.py::block::__init__"] --> AC["amoco/code.py::block::support"]
      AC --> AD["amoco/code.py::func::__init__"]
      AD --> AE["amoco/code.py::func::blocks"]
    end
    X -.-> AB
    Y -.-> AC
    Z -.-> AD
    AA -.-> AE
```
*Sources: `[amoco/code.py:41-224](), [tests/test_code.py:9-63]()`*

---

# Page: SMT Solver Integration

# SMT Solver Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/arch/x86/cpu_x86.py](amoco/arch/x86/cpu_x86.py)
- [amoco/cas/smt.py](amoco/cas/smt.py)
- [amoco/db.py](amoco/db.py)
- [doc/arch.rst](doc/arch.rst)
- [doc/overview.rst](doc/overview.rst)
- [tests/test_cas_exp.py](tests/test_cas_exp.py)
- [tests/test_cas_mapper.py](tests/test_cas_mapper.py)
- [tests/test_cas_smt.py](tests/test_cas_smt.py)

</details>



### Purpose and Scope

The SMT Solver Integration module (`amoco/cas/smt.py`) provides the interface between Amoco's Computer Algebra System (`amoco.cas`) and external SMT solvers, primarily targeting **Z3** (`z3-solver`). Its core responsibilities include translating symbolic and concrete Amoco expression trees into equivalent Z3 bit-vector formulas, managing satisfiability (`SAT`) queries, verifying conditional branch predicates (`tst`), and converting satisfying Z3 models back into Amoco `mapper` instances [amoco/cas/smt.py:7-16]().

Sources: [amoco/cas/smt.py:7-16](), [doc/overview.rst:29-38]()

---

## The `solver` Wrapper Class

The primary entry point for SMT operations in Amoco is the `solver` class defined in `amoco/cas/smt.py` [amoco/cas/smt.py:39-104](). When the `z3` Python package is successfully imported, `has_solver` is set to `True`; otherwise, a stub class raising `NotImplementedError` is exposed [amoco/cas/smt.py:26-36]().

### Initialization and Configuration

The `solver` constructor accepts optional equations, Z3 tactics, and execution timeouts [amoco/cas/smt.py:45-64]():

```python
s = solver(eqns=[z == 0], tactics=["simplify", "solve-eqs"], timeout=1000)
```

- **`eqns`**: A list of boolean or 1-bit expressions added to the solver context upon initialization [amoco/cas/smt.py:46-47]().
- **`tactics`**: Optional Z3 tactics chained via `z3.Then` and wrapped in `z3.TryFor` [amoco/cas/smt.py:48-56]().
- **`timeout`**: Solver timeout in milliseconds [amoco/cas/smt.py:49]().

### Key Methods of `solver`

| Method | Role / Behavior | Source Citation |
| :--- | :--- | :--- |
| `add(eqns)` | Translates input expressions via `cast_z3_bool` and appends them to the internal Z3 solver instance, tracking referenced locations. | [amoco/cas/smt.py:66-72]() |
| `check()` | Invokes `self.solver.check()` to evaluate satisfiability (`z3.sat`, `z3.unsat`, `z3.unknown`). | [amoco/cas/smt.py:73-76]() |
| `get_model(eqns)` | Adds optional equations, checks satisfiability, and returns the raw `z3.ModelRef` if satisfiable. | [amoco/cas/smt.py:78-85]() |
| `get_mapper(eqns)` | Retrieves a Z3 model and translates it into an Amoco `mapper` instance using `model_to_mapper`. | [amoco/cas/smt.py:87-95]() |

Sources: [amoco/cas/smt.py:39-104]()

```mermaid
graph TD
    A["Amoco Expressions"] -->|add()| B["amoco.cas.smt.solver"]
    B -->|cast_z3_bool()| C["Z3 Solver Context"]
    C -->|check()| D{Satisfiable?}
    D -->|sat| E["z3.ModelRef"]
    D -->|unsat| F["None"]
    E -->|model_to_mapper()| G["amoco.cas.mapper.mapper"]

    subgraph "Code Entity Space"
    B
    C
    E
    G
    end

    Sources: amoco/cas/smt.py:39-104
```

---

## Expression Translation Architecture

Amoco expressions implement an SMT-LIB export mechanism that delegates to architecture-agnostic translation functions in `amoco/cas/smt.py`. Every expression type maps to a corresponding Z3 sort (typically bit-vectors of specified widths or Z3 arrays for memory).

### Translation Mapping Table

| Amoco Expression Type | Translation Function | Z3 Equivalent / Construction | Source Citation |
| :--- | :--- | :--- | :--- |
| `top` | `top_to_z3` | `z3.BitVec("_topN", e.size)` (using internal counter `slv.ctr`) | [amoco/cas/smt.py:113-116]() |
| `cst` | `cst_to_z3` | `z3.BitVecVal(e.v, e.size)` | [amoco/cas/smt.py:118-120]() |
| `cfp` | `cfp_to_z3` | `z3.RealVal(e.v)` | [amoco/cas/smt.py:123-125]() |
| `reg` | `reg_to_z3` | `z3.BitVec(e.ref, e.size)` | [amoco/cas/smt.py:128-130]() |
| `comp` | `comp_to_z3` | `z3.Concat(*parts)` over simplified components | [amoco/cas/smt.py:133-142]() |
| `slc` | `slc_to_z3` | `z3.Extract(high, low, x)` | [amoco/cas/smt.py:144-148]() |
| `ptr` | `ptr_to_z3` | `base + disp` | [amoco/cas/smt.py:150-153]() |
| `mem` | `mem_to_z3` | Array read or `z3.Concat` of byte-indexed Z3 array `M` | [amoco/cas/smt.py:155-168]() |
| `tst` | `tst_to_z3` | `z3.If(z3t, l, r)` | [amoco/cas/smt.py:190-197]() |

Sources: [amoco/cas/smt.py:107-197]()

```mermaid
graph TD
    A["Expression e"] --> B{"Expression Type"}
    B -->|cst| C["cst_to_z3"]
    B -->|reg| D["reg_to_z3"]
    B -->|slc| E["slc_to_z3"]
    B -->|mem| F["mem_to_z3"]
    B -->|comp| G["comp_to_z3"]
    B -->|op| H["op_to_z3"]

    C --> I["z3.BitVecVal"]
    D --> J["z3.BitVec"]
    E --> K["z3.Extract"]
    F --> L["z3.Array / Concat"]
    G --> M["z3.Concat"]
    H --> N["z3 BitVec Operators"]

    subgraph "Code Entity Space"
    C
    D
    E
    F
    G
    H
    end

    Sources: amoco/cas/smt.py:107-197, 221-228
```

---

## Boolean and Bit-Vector Casting

Because Z3 strictly distinguishes between Boolean sorts and Bit-Vectors of size 1, Amoco provides helper functions to bridge the CAS type system with Z3's type checker:

- **`cast_z3_bool(x, slv)`**: Ensures an expression evaluates to a Z3 boolean. If the Z3 translation yields a 1-bit bit-vector instead of a boolean, it asserts `b.size() == 1` and casts it via `b == z3.BitVecVal(1, 1)` [amoco/cas/smt.py:170-176]().
- **`cast_z3_bv(x, slv)`**: Ensures an expression evaluates to a Z3 bit-vector. If the translation yields a Z3 boolean, it converts it using `z3.If(b, z3.BitVecVal(1, 1), z3.BitVecVal(0, 1))` [amoco/cas/smt.py:179-187]().

Sources: [amoco/cas/smt.py:170-187]()

---

## Path-Predicate Disassembly and Verification

The SMT module is utilized during static analysis and path-predicate disassembly to resolve ambiguous conditional statements (`tst`) under specific execution environments [amoco/cas/smt.py:199-218]().

### The `tst_verify` Function

The function `tst_verify(e, env)` evaluates whether a test expression `t` within a given execution environment (`env`) is statically decidable (always true, always false, or data-dependent):

1. Simplifies and evaluates `t` against the environment [amoco/cas/smt.py:200]().
2. Instantiates a `solver` using simplification tactics (`simplify`, `elim-term-ite`, `solve-eqs`, `smt`) [amoco/cas/smt.py:201]().
3. Pushes environment path conditions (`env.conds`) into the solver [amoco/cas/smt.py:203-204]().
4. Pushes the test condition `zt` and checks satisfiability (`rtrue`) [amoco/cas/smt.py:205-207]().
5. Tests the negated condition `z3.Not(zt)` (`rfalse`) [amoco/cas/smt.py:208-210]().
6. Returns `expr.bit1` (always true), `expr.bit0` (always false), or the original test expression if both branches are satisfiable (undecidable) [amoco/cas/smt.py:211-218]().

Sources: [amoco/cas/smt.py:199-218]()

---

# Page: System Layer: Loaders, Memory and Emulation

# System Layer: Loaders, Memory and Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/system/__init__.py](amoco/system/__init__.py)
- [amoco/system/core.py](amoco/system/core.py)

</details>



This page provides an overview of the system layer in `amoco`, located under `amoco/system`. The system layer bridges low-level CPU instruction semantics (`amoco.arch`) and symbolic expression algebra (`amoco.cas`) into concrete execution contexts. It handles parsing binary file formats, maintaining virtual address spaces, setting up operating system or bare-metal task environments, and running emulation cycles.

For deep technical details, refer to the respective child pages:
- [Binary Format Loaders](#4.1)
- [Memory Model (MemoryMap, MemoryZone, datadiv)](#4.2)
- [Task Environments: OS and Bare-metal Targets](#4.3)
- [Emulator and Core Execution](#4.4)

---

## Overview of System Architecture

The central abstraction of the system package is the `CoreExec` class defined in `amoco/system/core.py` [amoco/system/core.py:28-54](). `CoreExec` (often referred to as a task) encapsulates an executable binary format object (`bin`), an architecture processor instance (`cpu`), an operating system context (`OS`), and a memory-state mapper (`state`) [amoco/system/core.py:37-54]().

```mermaid
title "System Layer Architecture and Core Entities"
graph TD
    subgraph "Binary Inputs"
        ELF["system.elf"]
        PE["system.pe"]
        MACHO["system.macho"]
        SREC["system.structs.SREC"]
    end

    subgraph "System Core"
        Core["CoreExec (amoco/system/core.py)"]
        CPU["cpu (amoco.arch)"]
        State["state (mapper)"]
        MMAP["MemoryMap"]
    end

    ELF -->|parsed by loader| Core
    PE -->|parsed by loader| Core
    MACHO -->|parsed by loader| Core
    SREC -->|parsed by loader| Core

    Core --> CPU
    Core --> State
    State --> MMAP
```

Sources: `amoco/system/core.py`

---

## 4.1. Binary Format Loaders

The binary format loaders parse various executable file layouts and raw payloads into unified internal representations. They handle section headers, segment mappings, relocation tables, symbol resolution, and entry points.

- **Supported Formats**: Executable and Linkable Format (ELF), Portable Executable (PE), Mach-O, COFF, Motorola S-Record (SREC), Intel HEX, and raw shellcode [amoco/system/core.py:38-42]().
- **Parsing Framework**: Uses declarative structure definitions (`StructDefine`, `StructFormatter`) to unpack binary headers cleanly.

For details, see [Binary Format Loaders](#4.1).

Sources: `amoco/system/core.py`

---

## 4.2. Memory Model (`MemoryMap`, `MemoryZone`, `datadiv`)

`amoco` models program memory via a hierarchical structure where virtual addresses map to memory zones. 

- **Memory Zones**: `MemoryZone` instances represent contiguous regions of memory populated by raw bytes or symbolic expressions.
- **Symbolic Reads/Writes**: Reads and writes can operate with symbolic base pointers and offsets, handling merging, overlapping, and restructuring of memory contents automatically.
- **Data Divisions**: Tracks data boundaries and typing via `datadiv` to separate instructions from data blocks.

For details, see [Memory Model (MemoryMap, MemoryZone, datadiv)](#4.2).

Sources: `amoco/system/core.py`

---

## 4.3. Task Environments: OS and Bare-metal Targets

Tasks wrap execution targets with operating system or platform-specific semantics.

- **OS Targets**: Includes task environments for Linux (`linux32`/`linux64`), Windows (`win32`/`win64`), and macOS (`osx`), providing system call translation layers and standard library stubs.
- **Bare-Metal & Microcontroller Targets**: Supports embedded and platform-specific configurations such as `imx6`, PlayStation (`psx`), `x86` real mode, and `atmega328p`.
- **Virtual Machines & Emulation Targets**: Includes specialized targets and virtual machine architectures, alongside filesystem abstraction layers.

For details, see [Task Environments: OS and Bare-metal Targets](#4.3).

Sources: `amoco/system/core.py`

---

## 4.4. Emulator and Core Execution

Execution emulation and stepping are driven by `CoreExec` methods, allowing instructions to be fetched, disassembled, and evaluated against the task state.

```mermaid
title "Instruction Fetch and State Update Flow"
graph LR
    CE["CoreExec"] -->|read_instruction| MMAP["MemoryMap"]
    MMAP -->|raw bytes or symbols| DIS["cpu.disassemble"]
    DIS -->|Instruction| CE
    CE -->|step / emulate| STATE["state (mapper)"]
    STATE -->|updates registers/memory| MMAP
```

- **Execution Engine**: `CoreExec` implements `read_instruction()` and `read_data()` to fetch program elements from the underlying `MemoryMap` [amoco/system/core.py:80-142]().
- **Persistence & ORM**: Execution states, tracepoints, and emulation data (`EmuData`) can be persisted using the database ORM layer (`db.py`).

For details, see [Emulator and Core Execution](#4.4).

Sources: `amoco/system/core.py`

---

# Page: Binary Format Loaders

# Binary Format Loaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/sa/ghidra.py](amoco/sa/ghidra.py)
- [amoco/system/elf.py](amoco/system/elf.py)
- [amoco/system/macho.py](amoco/system/macho.py)
- [amoco/system/pe.py](amoco/system/pe.py)
- [amoco/system/raw.py](amoco/system/raw.py)
- [amoco/system/structs/SREC.py](amoco/system/structs/SREC.py)
- [amoco/system/structs/__init__.py](amoco/system/structs/__init__.py)
- [amoco/system/structs/core.py](amoco/system/structs/core.py)
- [amoco/system/structs/fields.py](amoco/system/structs/fields.py)
- [amoco/system/structs/formatters.py](amoco/system/structs/formatters.py)
- [amoco/system/vm/wasm.py](amoco/system/vm/wasm.py)
- [tests/test_system_loader.py](tests/test_system_loader.py)
- [tests/test_system_raw.py](tests/test_system_raw.py)
- [tests/test_system_structs.py](tests/test_system_structs.py)

</details>



## Purpose and Scope

The system layer of `amoco` provides uniform abstractions for loading various binary executable formats (ELF, PE, Mach-O, SREC, and raw binary streams) into memory, parsing their control structures, and bridging them to the execution environment. Additionally, `amoco` implements a robust structure-parsing framework (`amoco/system/structs/`) that extends Python's built-in `struct` module to support named fields, alignment rules, variable-length fields (`VarField`, `CntField`), bitfields, and formatted pretty-printing (`StructFormatter`, `Consts`).

---

## 4.1.1 Struct Parsing Framework (`StructDefine` and `StructFormatter`)

The struct parsing framework allows declarative definitions of C-like structures, unions, and typedefs using a line-oriented intermediate language interpreted by the `StructDefine` decorator [amoco/system/structs/__init__.py:125-178]().

### Core Components
- `StructCore`: The base class responsible for instance-level field isolation, container allocation (`_v`), packing, and unpacking logic [amoco/system/structs/core.py:15-187]().
- `StructDefine`: A decorator class that parses format strings and populates structure classes with `Field` descriptors [amoco/system/structs/__init__.py:125-178]().
- `Field`: Maps field names to types, counts, endianness (`order`), and alignment rules [amoco/system/structs/fields.py:20-63](). Subclasses include `RawField`, `VarField`, `CntField`, `BitField`, and `Leb128Field` [amoco/system/structs/__init__.py:90-91]().
- `StructFormatter`: Inherits from `StructCore` and integrates with `amoco.ui` to render fields using custom formatters (addresses, constants, flags, dates) [amoco/system/structs/formatters.py:192-229]().
- `Consts`: A context manager that builds reverse dictionaries mapping constant values to symbolic names for automatic pretty-printing via `token_name_fmt` [amoco/system/structs/formatters.py:24-84]().

### Diagram: Struct Parsing Architecture

```mermaid
graph TD
    SD["StructDefine(fmt)"] --> SC["StructCore subclass"]
    SC --> FC["Field objects"]
    FC --> RF["RawField"]
    FC --> VF["VarField"]
    FC --> CF["CntField"]
    SC --> SF["StructFormatter"]
    SF --> FT["Formatters (token_name_fmt, token_address_fmt)"]
    SF --> CN["Consts context manager"]
```
Sources: `amoco/system/structs/__init__.py:125-178]`, `amoco/system/structs/core.py:15-187]`, `amoco/system/structs/fields.py:20-63]`, `amoco/system/structs/formatters.py:24-84]`, `amoco/system/structs/formatters.py:192-229]()`

---

## 4.1.2 Binary Format Dispatch & Base Abstraction (`BinFormat`, `DataIO`)

All binary parsers inherit from `BinFormat` [amoco/system/core.py]() which wraps a `DataIO` instance (representing an opened file or `BytesIO` buffer). The loader dispatch mechanism uses decorators like `@DefineLoader` to bind format handlers (such as `raw`, `elf`, `pe`, `mach`) to execution contexts (`CoreExec`) [amoco/system/raw.py:15-16]().

### Diagram: Loader Dispatch and Binary Abstraction

```mermaid
graph TD
    File["BytesIO / File Object"] -->|Wraps| DIO["DataIO"]
    DIO --> BF["BinFormat base class"]
    BF --> ELF["Elf (amoco/system/elf.py)"]
    BF --> PE["PE (amoco/system/pe.py)"]
    BF --> Mach["MachO (amoco/system/macho.py)"]
    BF --> SREC["SREC (amoco/system/structs/SREC.py)"]
    BF --> Raw["RawExec (amoco/system/raw.py)"]
    Raw -->|Uses| DL["DefineLoader('raw')"]
```
Sources: `amoco/system/elf.py:41-60]`, `amoco/system/pe.py:43-78]`, `amoco/system/macho.py:46-91]`, `amoco/system/structs/SREC.py:47-53]`, `amoco/system/raw.py:15-20]()`

---

## 4.1.3 ELF Loader (`amoco/system/elf.py`)

The `Elf` class parses both 32-bit and 64-bit Executable and Linkable Format binaries [amoco/system/elf.py:11-41]().

### Implementation Details
- **Header Parsing**: Instantiates `Ehdr` to read ELF identification (`EI_CLASS`, `EI_DATA`), entry point (`e_entry`), program header offset (`e_phoff`), and section header offset (`e_shoff`) [amoco/system/elf.py:77-81]().
- **Program Headers**: Iterates through program headers (`Phdr`), identifying loadable segments (`PT_LOAD`) to establish the base mapping address (`basemap`) and dynamic interpreter links (`PT_INTERP`) [amoco/system/elf.py:84-101]().
- **Section Headers**: Parses `Shdr` entries and resolves section string tables (`.shstrndx`) to populate section names and symbol tables (`.symtab`, `.strtab`) [amoco/system/elf.py:103-142]().
- **Address Resolution**: `getinfo(target)` resolves virtual addresses or symbol names to section offsets and base addresses [amoco/system/elf.py:148-188]().

Sources: `amoco/system/elf.py:41-190]()`

---

## 4.1.4 PE Loader (`amoco/system/pe.py`)

The `PE` class supports Portable Executable (PE) and PE32+ binaries for Windows environments [amoco/system/pe.py:12-43]().

### Implementation Details
- **DOS & NT Headers**: Parses the DOS header (`DOSHdr`), extracts the PE signature offset (`e_lfanew`), and parses the COFF header (`COFFHdr`) and `OptionalHdr` [amoco/system/pe.py:84-95]().
- **Sections**: Iterates through `SectionHdr` structures to map relative virtual addresses (RVAs) to raw file offsets [amoco/system/pe.py:98-104]().
- **Security Analysis**: `checksec()` evaluates DLL characteristics (`DllCharacteristics`) such as ASLR (`DYNAMIC_BASE`, `HIGH_ENTROPY_VA`), Control Flow Guard (`GUARD_CF`), Data Execution Prevention (`NX_COMPAT`), Safe SEH, and Control Flow Enforcement (RFG) [amoco/system/pe.py:110-134]().
- **Segmentation**: `locate(addr)` and `loadsegment(S)` map section RVAs and raw data into virtual memory bounds [amoco/system/pe.py:136-187]().

Sources: `amoco/system/pe.py:43-187]()`

---

## 4.1.5 Mach-O Loader (`amoco/system/macho.py`)

The `MachO` class parses Mach-O executable formats and universal ("fat") binaries [amoco/system/macho.py:11-46]().

### Implementation Details
- **Headers & Fat Binaries**: Decodes `struct_mach_header` or `struct_mach_header_64`. If a fat binary magic (`FAT_CIGAM`) is detected, it parses `struct_fat_header` and extracts individual architecture slices via `struct_fat_arch` [amoco/system/macho.py:93-116]().
- **Load Commands**: Iterates through variable-length load commands (`struct_load_command`), dispatching segment commands (`LC_SEGMENT`, `LC_SEGMENT_64`), thread execution states (`LC_THREAD`, `LC_UNIXTHREAD`), main entry points (`LC_MAIN`), and symbol tables (`LC_SYMTAB`) [amoco/system/macho.py:118-132]().
- **Entrypoints**: Computes execution start addresses from thread states or entry offsets (`LC_MAIN`) [amoco/system/macho.py:73-87]().

Sources: `amoco/system/macho.py:46-160]()`

---

## 4.1.6 SREC and Raw Loaders (`amoco/system/structs/SREC.py`, `amoco/system/raw.py`)

### SREC Loader
The `SREC` class parses Motorola S-record files line by line using `SRECline` objects [amoco/system/structs/SREC.py:47-59](). It validates byte counts, record types (`Header`, `Data16`, `Data24`, `Data32`, `Start32`), and checksums, writing data segments into a `MemoryMap` via `load_binary()` [amoco/system/structs/SREC.py:56-93]().

### Raw Loader
`RawExec` (decorated with `@DefineLoader("raw")`) handles raw binary blobs without container headers [amoco/system/raw.py:15-16](). 
- `auto_load()` writes raw binary data into `state.mmap` at address `0` or the specified entrypoint [amoco/system/raw.py:22-36]().
- Architecture helpers (`use_x86`, `use_x64`, `use_arm`, `use_avr`) bind the corresponding CPU backend and initialize the program counter register [amoco/system/raw.py:37-60]().
- `relocate(vaddr)` shifts mapped zones and updates base instruction pointers [amoco/system/raw.py:61-75]().

Sources: `amoco/system/structs/SREC.py:47-114]`, `amoco/system/raw.py:15-76]()`

---

# Page: Memory Model (MemoryMap, MemoryZone, datadiv)

# Memory Model (MemoryMap, MemoryZone, datadiv)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/arch/mips/r3000/asm.py](amoco/arch/mips/r3000/asm.py)
- [amoco/arch/sparc/cpu_v8.py](amoco/arch/sparc/cpu_v8.py)
- [amoco/arch/sparc/formats.py](amoco/arch/sparc/formats.py)
- [amoco/arch/sparc/spec_v8.py](amoco/arch/sparc/spec_v8.py)
- [amoco/system/core.py](amoco/system/core.py)
- [amoco/system/memory.py](amoco/system/memory.py)
- [tests/test_arch_sparc.py](tests/test_arch_sparc.py)
- [tests/test_arch_x64_mapper.py](tests/test_arch_x64_mapper.py)

</details>



## Purpose and Scope
This page details the abstract and concrete memory model implemented in `amoco/system/memory.py` [amoco/system/memory.py:1-40](). The memory subsystem provides a robust representation of virtual memory spaces for processes examined by `CoreExec` tasks [amoco/system/core.py:28-54](). It supports both concrete virtual addresses and symbolic address bases, allowing static analysis and emulation engines to read and write bytes or symbolic expressions with arbitrary granularity and endianness.

Sources: `amoco/system/memory.py`, `amoco/system/core.py`

## Core Components: MemoryMap and MemoryZone
The memory model is structured hierarchically around two primary classes defined in `amoco/system/memory.py` [amoco/system/memory.py:53-193]():
1. `MemoryMap`: Manages the overall virtual address space as a collection of memory zones (`_zones`), where keys represent symbolic base expressions (or `None` for concrete addresses) [amoco/system/memory.py:53-95]().
2. `MemoryZone`: Represents a contiguous region or segment associated with a specific symbolic base expression, maintaining an ordered sequence of memory objects (`mo`) and data divisions (`datadiv`) [amoco/system/memory.py:181-193]().

### Diagram: Memory Subsystem Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Virtual Memory Space"] --> B["Address Map Collection"]
        B --> C["Symbolic or Concrete Segment"]
        C --> D["Stored Memory Objects & Data Divisions"]
    end
    subgraph "CodeEntitySpace"
        E["amoco/system/core.py::CoreExec"] --> F["amoco/system/memory.py::MemoryMap"]
        F -->|"_zones: dict"| G["amoco/system/memory.py::MemoryZone"]
        G -->|"_map: list"| H["amoco/system/memory.py::mo / datadiv"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
Sources: `amoco/system/memory.py`, `amoco/system/core.py`

## Address Reference and Resolution
To handle symbolic addresses (such as `rip + offset`, register-based pointers, or external expression references), `MemoryMap` provides the `reference(address)` method [amoco/system/memory.py:102-117]().
- **Concrete and Constant Addresses**: Integers and constant expressions are mapped to the default zone where the base is `None` [amoco/system/memory.py:103-104,107-108]().
- **Symbolic Pointers (`ptr`, `eqn`)**: Decomposed into a relative symbolic base (`r`) and an integer offset (`o`) [amoco/system/memory.py:109-114](). If the base evaluates to a constant, it normalizes back to the default concrete zone [amoco/system/memory.py:111-112]().
- **External References (`_is_ext`)**: Handled as special external base zones [amoco/system/memory.py:105-106]().

### Diagram: Address Reference Resolution Flow
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        I["MemoryMap.reference(address)"] --> J{"AddressType"}
        J -->|int| K["Return (None, address.v)"]
        J -->|cst| K
        J -->|ptr or eqn| L["Extract base r and disp o"]
        L --> M{"base r is constant?"}
        M -->|Yes| N["Return (None, (r+o).v)"]
        M -->|No| O["Return (r, o)"]
        J -->|_is_ext| P["Return (address, 0)"]
    end
```
Sources: `amoco/system/memory.py`

## Read and Write Operations
Memory read and write operations bridge high-level task state interactions (`CoreExec.read_data`, `CoreExec.getx`) with low-level zone management [amoco/system/core.py:80-86,177-188]().
- `MemoryMap.read(address, l)`: Resolves the address via `reference`, locates the corresponding `MemoryZone`, and fetches `l` bytes or symbolic items (`datadiv` values) [amoco/system/memory.py:125-130]().
- `MemoryMap.write(address, expr, endian=1)`: Resolves the target zone (creating a new one via `newzone(r)` if it does not exist) and invokes `MemoryZone.write(o, expr, endian)` to store expressions with little (`endian=1`) or big (`endian=-1`) conventions [amoco/system/memory.py:132-142]().

Sources: `amoco/system/memory.py`, `amoco/system/core.py`

## Merging and Restructuring
As analysis proceeds, memory zones may experience overlapping writes, fragmented byte sequences, or updates from parallel execution paths.
- `MemoryMap.restruct()`: Iterates over all zones and invokes `MemoryZone.restruct()` to optimize and merge contiguous raw bytes into single memory objects (`mo`) [amoco/system/memory.py:152-154]().
- `MemoryMap.merge(other)`: Combines the current `MemoryMap` with another instance by merging overlapping zones and adding new memory items (`_map`) [amoco/system/memory.py:171-178]().

Sources: `amoco/system/memory.py`

---

# Page: Task Environments: OS and Bare-metal Targets

# Task Environments: OS and Bare-metal Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [amoco/system/baremetal/__init__.py](amoco/system/baremetal/__init__.py)
- [amoco/system/baremetal/imx6.py](amoco/system/baremetal/imx6.py)
- [amoco/system/baremetal/psx.py](amoco/system/baremetal/psx.py)
- [amoco/system/baremetal/x86.py](amoco/system/baremetal/x86.py)
- [amoco/system/fs/ufs.py](amoco/system/fs/ufs.py)
- [amoco/system/linux32/__init__.py](amoco/system/linux32/__init__.py)
- [amoco/system/linux32/arm.py](amoco/system/linux32/arm.py)
- [amoco/system/linux32/x86.py](amoco/system/linux32/x86.py)
- [amoco/system/linux64/aarch64.py](amoco/system/linux64/aarch64.py)
- [amoco/system/linux64/x64.py](amoco/system/linux64/x64.py)
- [amoco/system/osx/x64.py](amoco/system/osx/x64.py)
- [amoco/system/win32/x86.py](amoco/system/win32/x86.py)
- [amoco/system/win64/x64.py](amoco/system/win64/x64.py)
- [tests/test_system_imx6.py](tests/test_system_imx6.py)

</details>



The system layer in amoco (`amoco/system/`) provides task environments that model execution contexts for both operating systems and bare-metal hardware targets. These environments handle binary format loading, virtual address space creation (`mmap` memory zones), stack setup, dynamic library linking stubs, system call routing, and auxiliary storage structures such as filesystems.

---

## Operating System Task Environments

Operating system environments encapsulate the rules for loading executable formats (ELF, Mach-O, PE), setting up register states, initializing process stacks, and resolving dynamic imports. The central abstraction for an OS environment is the `OS` class, which acts as a provider for the task's execution environment [amoco/system/linux32/arm.py:174-181](), [amoco/system/osx/x64.py:21-28](), [amoco/system/linux64/x64.py:60-67](), [amoco/system/win64/x64.py:33-40]().

### Supported OS Platforms

*   **Linux (`linux32`, `linux64`)**: Supports ELF binaries across multiple architectures (x86, x64, ARM, AArch64). The loader parses program headers (`Phdr`), maps segments into virtual memory, sets up initial register states, and processes dynamic sections (`.dynamic`, `.plt`, `.got`) to stub unresolved library imports [amoco/system/linux32/arm.py:202-222](), [amoco/system/linux32/x86.py:86-124](), [amoco/system/linux64/x64.py:90-137](), [amoco/system/linux64/aarch64.py:176-183]().
*   **macOS (`osx`)**: Supports Mach-O binaries for x64 architecture [amoco/system/osx/x64.py:1-250](). It parses load commands (`LC_SEGMENT_64`, `LC_THREAD`, `LC_UNIXTHREAD`, `LC_MAIN`), creates stack zones or fixed stacks based on ASLR settings, and resolves dynamic lazy symbol pointers (`la_symbol_ptr`) and stubs (`__stubs`) [amoco/system/osx/x64.py:49-124]().
*   **Windows (`win32`, `win64`)**: Supports Portable Executable (PE) binaries [amoco/system/win64/x64.py:1-134](). The PE loader parses sections according to `SectionAlignment`, configures register contexts, allocates stack reservations (`SizeOfStackReserve`), and maps Import Address Tables (IAT) to library stubs [amoco/system/win64/x64.py:61-109]().

```mermaid
graph TD
    Binary[BinFormat/bprm] -->|OS.loader| Loader[OS Class Loader]
    Loader -->|Linux ELF| ELF[load_elf_binary]
    Loader -->|macOS Mach-O| MachO[load_macho_binary]
    Loader -->|Windows PE| PE[load_pe_binary]
    
    ELF --> Map[Virtual Memory mmap]
    MachO --> Map
    PE --> Map
    
    Map --> TaskInit[Initialize Task & Registers]
    TaskInit --> Stubs[Resolve PLT/GOT/IAT Stubs]
    Stubs --> FinalTask[Ready CoreExec Task]

    subCode1[amoco/system/linux32/arm.py:199-222]
    subCode2[amoco/system/osx/x64.py:45-95]
    subCode3[amoco/system/win64/x64.py:57-102]
```

Sources: [amoco/system/linux32/arm.py:174-222](), [amoco/system/osx/x64.py:21-95](), [amoco/system/linux64/x64.py:60-137](), [amoco/system/win64/x64.py:33-102]()

---

## Stubbing and Dynamic Link Resolution

When analyzing stripped binaries or simulating execution without a full kernel implementation, amoco relies on stubs to emulate dynamic library calls and system calls. 

### Mechanism of Stubs

Dynamic symbols and imported functions are mapped to external references (`cpu.ext()`) in the memory map. Each external reference holds a `.stub` attribute pointing to a handler function registered via `DefineStub` [amoco/system/linux32/arm.py:9](), [amoco/system/linux32/x86.py:8](), [amoco/system/osx/x64.py:97-101](), [amoco/system/win64/x64.py:104-108]().

```mermaid
graph TD
    Call[Instruction CALL / JMP] --> Resolve[External Reference xf = cpu.ext]
    Resolve --> CheckStub{Stub Defined?}
    CheckStub -->|Yes| ExecStub[Execute Stub Handler DefinedStub]
    CheckStub -->|No| DefaultStub[Execute default_stub / Warning]
    ExecStub --> ModifyState[Update CPU Registers & Stack State]
    DefaultStub --> ModifyState

    subCode1[amoco/system/core.py]
    subCode2[amoco/system/linux32/x86.py:196-203]
    subCode3[amoco/system/win64/x64.py:124-132]
```

Sources: [amoco/system/linux32/arm.py:9](), [amoco/system/linux32/x86.py:196-203](), [amoco/system/win64/x64.py:124-132]()

---

## Bare-metal Targets and Firmware Loaders

Bare-metal task environments bypass traditional OS abstractions, mapping hardware memory layouts, vector tables, and firmware containers directly. amoco dispatches bare-metal formats using decorators like `DefineLoader` [amoco/system/baremetal/__init__.py:1-50]().

### Supported Bare-metal Targets and Formats

*   **PlayStation 1 (`psx`)**: Parses PS-X EXE headers (`Header`), maps code segments to `0x80010000`, configures stack pointers, and hooks BIOS entry points (`0xA0`, `0xB0`, `0xC0`) to emulate kernel functions (`FileOpen`, `malloc`, `printf`, etc.) [amoco/system/baremetal/psx.py:16-126]().
*   **NXP i.MX6 (`imx6`)**: Parses High Assurance Boot (HAB) structures, Image Vector Tables (`IVT`), Boot Data (`BootData`), Command Sequence Files (`CSF`), and Public Key containers (`PublicKey`) for secure boot analysis [amoco/system/baremetal/imx6.py:87-227]().
*   **Microcontrollers (AVR, Leon2/SPARC, RISC-V, TriCore, x86 Real/Protected Mode)**: Registered via `amoco/system/baremetal/__init__.py` to handle raw binary blobs or firmware container formats (ELF-baremetal, BSC boot sectors) [amoco/system/baremetal/__init__.py:1-50]().

| Target Name | Architecture | Binary Format / Container | Key Entry / Load Mechanism |
| :--- | :--- | :--- | :--- |
| **PlayStation 1** | MIPS (R3000 LE) | PS-X EXE (`Header`) | `load_psx_exe` mapping text at `0x80010000` [amoco/system/baremetal/psx.py:35-98]() |
| **i.MX6** | ARMv7 (`cpu_armv7`) | HAB / IVT / CSF | `HAB_Header`, `IVT`, `BootData` parsing [amoco/system/baremetal/imx6.py:95-158]() |
| **AVR** | AVR | ELF Firmware (`elf-baremetal`) | `loader_avr` via `elf.EM_AVR` [amoco/system/baremetal/__init__.py:5-10]() |
| **RISC-V** | RISC-V | ELF Firmware (`elf-baremetal`) | `loader_riscv` via `elf.EM_RISCV` [amoco/system/baremetal/__init__.py:21-26]() |
| **x86 BSC** | x86 | Boot Sector Code (`baremetal-x86`) | `BSC` loader with legacy mode support [amoco/system/baremetal/__init__.py:37-50]() |

Sources: [amoco/system/baremetal/__init__.py:1-50](), [amoco/system/baremetal/imx6.py:87-227](), [amoco/system/baremetal/psx.py:16-126]()

---

## Filesystem Support

To inspect container images, disk dumps, and embedded filesystems associated with task environments, amoco includes structural metadata parsers under `amoco/system/fs/`. For example, the UFS (Unix File System) module provides superblock parsing (`superblock`), cylinder group calculations, and inode mapping utilities [amoco/system/fs/ufs.py:82-207]().

```python
@StructDefine(
"""
I    : fs_link                  ; unused
I    : fs_rolled                ; unused
I    : fs_sblkno                ; addr of superblock in fs (in number of sectors)
...
B    : fs_clean                 ; filesystem clean flag
I    : fs_magic
"""
)
class superblock(StructFormatter):
    ...
```

Sources: [amoco/system/fs/ufs.py:82-178]()

---

# Page: Emulator and Core Execution

# Emulator and Core Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/arch/x86/cpu_x86.py](amoco/arch/x86/cpu_x86.py)
- [amoco/db.py](amoco/db.py)
- [amoco/emu.py](amoco/emu.py)
- [amoco/system/core.py](amoco/system/core.py)
- [tests/test_cas_exp.py](tests/test_cas_exp.py)
- [tests/test_cas_mapper.py](tests/test_cas_mapper.py)
- [tests/test_cas_smt.py](tests/test_cas_smt.py)

</details>



This page documents the system emulation architecture and core execution facilities of `amoco`, located primarily in `amoco/system/core.py`, `amoco/emu.py`, and `amoco/db.py`. It details how binary programs are represented as memory-mapped tasks (`CoreExec`), how the symbolic and concrete stepping engine (`emul`) executes instructions, manages breakpoints, and how analysis results are persisted via the SQLAlchemy ORM (`db.py`).

---

## 1. Task Environments and Core Execution (`CoreExec`)

The base class for all execution tasks in `amoco` is `CoreExec`, defined in `amoco/system/core.py`. A `CoreExec` instance represents a memory-mapped binary program, bundling the file format representation, the target architecture CPU, and the current symbolic execution state.

### Core Attributes and Initialization
When instantiated, `CoreExec` sets up the program format reference (`bin`), the CPU architecture (`cpu`), an optional OS profile (`OS`), and initializes the core symbolic state mapper via `initstate()` [amoco/system/core.py:58-63] [amoco/system/core.py:74-78].

```mermaid
graph TD
subgraph "NaturalLanguageSpace"
TaskContainer["Memory Mapped Binary Task"]
SymbolicState["Program Registers and Memory Model"]
end
subgraph "CodeEntitySpace"
CoreExecClass["amoco/system/core.py:CoreExec"]
MapperInstance["amoco/cas/mapper.py:mapper"]
MemoryMapInstance["amoco/system/memory.py:MemoryMap"]
end
TaskContainer --> CoreExecClass
SymbolicState --> MapperInstance
CoreExecClass --> MemoryMapInstance
```
*Title: Core Execution Component Mapping*
Sources: `amoco/system/core.py:28-79`, `amoco/cas/mapper.py:1-10`

### Instruction and Data Fetching
`CoreExec` provides abstract interfaces for reading raw data and decoding instructions from the underlying memory map (`MemoryMap`):
* `read_data(vaddr, size)`: Fetches a block of data bytes or symbolic expressions from virtual address `vaddr` [amoco/system/core.py:80-85].
* `read_instruction(vaddr, **kargs)`: Resolves the instruction pointer, handles external stubs (`_is_ext`), and calls the architecture disassembler (`cpu.disassemble`) to return an `instruction` object [amoco/system/core.py:87-142].

```python
# Typical instruction fetching sequence inside CoreExec
istr = mmap.read(vaddr, maxlen)
i = self.cpu.disassemble(istr[0], **kargs)
```
Sources: `amoco/system/core.py:87-142`

---

## 2. The Emulator Engine (`emul` and Stepping)

The `emul` class in `amoco/emu.py` drives the symbolic/concrete execution of instructions over a `CoreExec` task.

```mermaid
graph TD
StepCall["amoco/emu.py:emul.stepi()"] --> FetchPC["amoco/system/core.py:cpu.getPC()"]
FetchPC --> CheckExt{Is External Stub?}
CheckExt -->|Yes| RunStub["Stub.stub(state)"]
CheckExt -->|No| ReadInstr["amoco/system/core.py:read_instruction()"]
RunStub --> ReadInstr
ReadInstr --> UpdateState["amoco/cas/mapper.py:state.update()"]
UpdateState --> HistAppend["amoco/emu.py:emul_hist.append()"]
```
*Title: Emulator Stepping Loop Workflow*
Sources: `amoco/emu.py:75-120`, `amoco/system/core.py:87-142`

### Stepping and Iteration
* `stepi(trace=False)`: Evaluates the program counter via `cpu.getPC(self.task.state)`, handles external stubs if encountered, decodes the instruction, updates the task state (`self.task.state.update(i)`), and records the instruction in the execution history queue (`self.hist`) [amoco/emu.py:75-119].
* `iterate(trace=False)`: Continuously calls `stepi` within an execution loop while checking for termination conditions or hook triggers via `checkstate()` [amoco/emu.py:121-159].

Sources: `amoco/emu.py:46-166`

---

## 3. Tracepoints and Hooks

The `emul` class maintains collections for hooks, watches, and exception handlers to manage execution flow debugging:
* **Breakpoints**: Added via `breakpoint(x)`, evaluating target expressions or memory addresses against the current state [amoco/emu.py:181-192].
* **Watchpoints**: Monitored through dictionary bindings in `self.watch` checked during state validation [amoco/emu.py:54-56].
* **Exception Handlers**: Maps runtime errors (such as `EmulError`, `DecodeError`, `MemoryMapError`) to recovery or termination callbacks [amoco/emu.py:56-74] [amoco/emu.py:160-166].

Sources: `amoco/emu.py:46-192`

---

## 4. Persistence and ORM (`db.py`)

The `amoco/db.py` module establishes an interface using SQLAlchemy to persist analysis sessions, control flow graphs, pickled `mapper` states, and function metadata.

```mermaid
graph TD
subgraph "NaturalLanguageSpace"
AnalysisCaseRecord["Binary Analysis Case Record"]
PickledFunctionMap["Pickled State Mapper and Function Object"]
DetailedFunctionInfo["Function Signatures and Metrics"]
end
subgraph "CodeEntitySpace"
CaseModel["amoco/db.py:Case"]
FuncDataModel["amoco/db.py:FuncData"]
FuncInfoModel["amoco/db.py:FuncInfo"]
end
AnalysisCaseRecord --> CaseModel
PickledFunctionMap --> FuncDataModel
DetailedFunctionInfo --> FuncInfoModel
```
*Title: Analysis Persistence ORM Mapping*
Sources: `amoco/db.py:68-185`

### Key ORM Models
* `Case`: Stores top-level metadata about a binary analysis run, including source filename, architecture, binary format, and relationships to discovered functions and execution traces [amoco/db.py:68-115].
* `FuncData`: Holds deferred, pickled binary representations of function objects and their associated symbolic execution maps (`mapper`) [amoco/db.py:117-139].
* `FuncInfo`: Gathers queryable function characteristics including block counts, arguments, stack size, byte size, instruction count, and cross-references [amoco/db.py:140-185].
* `createdb(url)`: Initializes the SQLAlchemy engine, configures the scoped session, and creates the database schema [amoco/db.py:44-63].

Sources: `amoco/db.py:1-185`

---

# Page: Static Analysis and Control Flow

# Static Analysis and Control Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/cas/tracker.py](amoco/cas/tracker.py)
- [amoco/cfg.py](amoco/cfg.py)
- [amoco/code.py](amoco/code.py)
- [amoco/main.py](amoco/main.py)
- [tests/test_code.py](tests/test_code.py)

</details>



## Overview and Scope

The `amoco/sa` package and supporting modules provide static analysis capabilities, control flow graph (CFG) representations, and disassembly strategies for binaries within the `amoco` framework. This page gives a high-level overview of code blocks, function structures, CFG graph nodes and links, and links to the detailed child pages.

For full technical details, see the child pages:
- [Code Blocks, Functions and CFG](#5.1) — Covers `amoco/code.py` blocks and functions, `amoco/cfg.py` graph nodes, links, and map composition.
- [Disassembly Strategies (lsweep, fforward, lbackward)](#5.2) — Covers linear sweep, forward/recursive descent, backward solver-assisted strategies, Ghidra integration, and `amoco/sa/utils.py`.

---

## Control Flow Graph and Code Structures

Control flow structures in `amoco` connect disassembled instructions into higher-level code blocks, functions, and graph topologies. The architecture is split between instruction sequences (`amoco/code.py`) and graph representations (`amoco/cfg.py`), relying on the `grandalf` graph library for graph management.

```mermaid
graph TD
    sub5["amoco/sa (Static Analysis)"] --> c51["amoco/code.py"]
    sub5 --> c52["amoco/cfg.py"]
    c51 -->|block| c53["amoco/ui/views.py (blockView)"]
    c51 -->|func| c54["amoco/ui/views.py (funcView)"]
    c52 -->|node| c55["grandalf Vertex"]
    c52 -->|link| c56["grandalf Edge"]
    c52 -->|graph| c57["grandalf Graph"]

    style sub5 fill:none,stroke:#000,stroke-width:2px
    style c51 fill:none,stroke:#000,stroke-width:1px
    style c52 fill:none,stroke:#000,stroke-width:1px
```

*Figure 5.1: High-level architecture of code entities and control flow graph classes in `amoco`.*

### Key Entities
- **`block`**: Represents a basic block containing a sequential list of instructions (`amoco/code.py:41`) [amoco/code.py:41-52](). It exposes memory support ranges and slicing/cutting capabilities.
- **`func`**: Represents a function's Control-Flow-Graph container, holding a graph of blocks (`amoco/code.py:171`) [amoco/code.py:171-182]().
- **`node`**: Extends `grandalf.graphs.Vertex` to wrap code objects (`block`, `func`, or external functions) and provides mapping and neighbor navigation (`amoco/cfg.py:31`) [amoco/cfg.py:31-70]().
- **`link`**: Extends `grandalf.graphs.Edge` to represent directed edges between nodes with conditional expressions and weights (`amoco/cfg.py:131`) [amoco/cfg.py:131-158]().
- **`graph`**: Represents a collection of connected components corresponding to functions (`amoco/cfg.py:195`) [amoco/cfg.py:195-203]().

Sources: [amoco/code.py:33-225](), [amoco/cfg.py:31-203]()

---

## Disassembly Strategies Overview

Static analysis algorithms populate the CFG and code block structures using various strategies implemented under `amoco/sa`:
- **Linear Sweep (`lsweep`)**: Decodes instructions sequentially across memory zones.
- **Forward Recursive Descent (`fforward`)**: Follows control flow targets iteratively from known entry points.
- **Backward Solver-Assisted Analysis (`lbackward`)**: Uses symbolic execution and SMT constraint solvers to resolve indirect branches and targets.

For details on how these strategies operate and integrate with external tools like Ghidra, see [Disassembly Strategies (lsweep, fforward, lbackward)](#5.2).

Sources: [tests/test_code.py:9-32](), [amoco/cfg.py:31-203]()

---

# Page: Code Blocks, Functions and CFG

# Code Blocks, Functions and CFG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/cas/tracker.py](amoco/cas/tracker.py)
- [amoco/cfg.py](amoco/cfg.py)
- [amoco/code.py](amoco/code.py)
- [amoco/main.py](amoco/main.py)
- [tests/test_code.py](tests/test_code.py)

</details>



## Purpose and Scope
This page covers the static analysis representation layer of `amoco`, specifically focusing on basic instruction blocks, functions, and control flow graphs (CFGs) implemented in `amoco/code.py` and `amoco/cfg.py`. It details how binary instruction sequences are encapsulated into contiguous `block` instances, aggregated into `func` objects, and embedded into graph-theoretic nodes and links (`node`, `link`, `graph`) using the `grandalf` graph library backend.

Sources: `amoco/code.py:7-20`, `amoco/cfg.py:7-16`

---

## 1. Code Representation (`amoco/code.py`)

The `amoco/code.py` module defines the core abstract and concrete code containers used throughout static analysis [amoco/code.py:11-20](). All code entities inherit from the base `acode` class [amoco/code.py:33-40](), ensuring a uniform API providing an `address`, memory `support` footprint, and a `view` object for rendering [amoco/code.py:11-20]().

### Abstract Base and Blocks (`block`)
The `block` class represents a sequence of contiguous, ordered assembly instructions (`instruction` objects) [amoco/code.py:41-52](). 

- **Attributes**:
  - `instr`: A Python list of instructions contained within the block [amoco/code.py:48]().
  - `view`: A `blockView` instance handling UI representation [amoco/code.py:49]() (see `amoco/ui/views`).
  - `length`: The total byte length of the instruction sequence [amoco/code.py:50]().
  - `support`: A tuple representing the memory address range `(start_address, end_address)` [amoco/code.py:51]().
- **Key Methods**:
  - `__getitem__(i)`: Supports address slicing or index-based slicing, ensuring indices align strictly with instruction boundaries [amoco/code.py:88-116]().
  - `cut(address)`: Truncates the block at a specified instruction boundary address, returning the number of removed instructions [amoco/code.py:117-140]().
  - `raw()`: Returns the concatenated raw byte string of all instructions in the block [amoco/code.py:152-154]().

### Functions (`func`)
The `func` class aggregates a set of connected basic blocks representing a function's Control-Flow Graph [amoco/code.py:171-182]().

- **Attributes**:
  - `cfg`: The connected graph component (`graph_core`) housing the function's nodes and edges [amoco/code.py:178-179]().
  - `blocks`: A sorted list of `block` instances extracted from the CFG vertices [amoco/code.py:180]().
  - `support`: The absolute memory footprint `(min_address, max_address)` spanning all member blocks [amoco/code.py:181]().
- **Initialization**: A `func` is initialized with a connected graph component. It asserts that the component has a single entry root node before generating a `funcView` [amoco/code.py:188-195]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Block["Basic Block"]
        NL_Func["Function / CFG"]
        NL_Instr["Instruction Sequence"]
    end

    subgraph "Code Entity Space (amoco/code.py)"
        ACode["acode"]
        Block["block"]
        Func["func"]
        
        ACode -->|subclasses| Block
        ACode -->|subclasses| Func
        Block -->|"contains (list)"| InstrList["instr"]
        Func -->|"embeds (graph_core)"| CFGRef["cfg"]
    end

    NL_Block --- Block
    NL_Func --- Func
    NL_Instr --- InstrList
```
Sources: `amoco/code.py:33-225`, `tests/test_code.py:9-64`

---

## 2. Control Flow Graphs and Graph Entities (`amoco/cfg.py`)

Control flow graphs in `amoco` are implemented in `amoco/cfg.py` [amoco/cfg.py:7-11] by subclassing graph primitives from the external `grandalf` package [amoco/cfg.py:12-23] (`Vertex`, `Edge`, `Graph`).

### Graph Nodes (`node`)
The `node` class extends `grandalf.graphs.Vertex` to embed an `acode` object (`block`, `func`, or `xfunc`) [amoco/cfg.py:31-37]().

- **Attributes and Properties**:
  - `data`: Reference to the underlying `acode` entity [amoco/cfg.py:40]().
  - `name`: Generated identifier string (e.g., `blck_0x804849d` or `func_0x804849d`) [amoco/cfg.py:74-75]().
  - `view`: Delegates to the underlying code object's view [amoco/cfg.py:80-82]().
  - `map`: Instantiates and caches a symbolic `mapper` object built from the block's instructions (`mapper(self.data.instr)`) [amoco/cfg.py:85-92]().
- **Traversal Methods**:
  - `N(dir=0)`: Returns neighbor nodes (parents if `dir<0`, children if `dir>0`, all if `dir=0`) [amoco/cfg.py:52-54]().
  - `e_dir(dir=0)`: Returns connecting links (incoming if `dir<0`, outgoing if `dir>0`) [amoco/cfg.py:55-56]().
  - `e_in()`, `e_out()`: Shortcuts for incoming and outgoing link queries [amoco/cfg.py:58-60]().

### Graph Links (`link`)
The `link` class extends `grandalf.graphs.Edge` to represent directed control flow edges between `node` instances [amoco/cfg.py:131-139]().

- **Attributes**:
  - `v`: A 2-tuple `(source_node, destination_node)` inherited from `grandalf` [amoco/cfg.py:148-149]().
  - `data`: A list of conditional expressions associated with conditional branches [amoco/cfg.py:139]().
  - `name`: Formatted string representation of the source-to-destination connection [amoco/cfg.py:170-173]().

### Graph Containers (`graph`)
The `graph` class extends `grandalf.graphs.Graph` to manage collections of functions and disconnected basic block components [amoco/cfg.py:195-203](). It structures CFG components and exposes methods for querying vertices (`sV`), edges (`sE`), and connected components (`C`).

```mermaid
graph TD
    subgraph "Graph Theory / grandalf"
        Vertex["grandalf.graphs.Vertex"]
        Edge["grandalf.graphs.Edge"]
        GraphObj["grandalf.graphs.Graph"]
    end

    subgraph "amoco CFG Space (amoco/cfg.py)"
        Node["node"]
        Link["link"]
        CFGGraph["graph"]

        Vertex -->|subclassed by| Node
        Edge -->|subclassed by| Link
        GraphObj -->|subclassed by| CFGGraph

        Node -->|"embeds data"| CodeObj["acode (block/func)"]
        Node -->|"lazy map"| Mapper["mapper(instr)"]
        Link -->|"connects v=(src, dst)"| Node
        CFGGraph -->|"contains components C"| Node
    end
```
Sources: `amoco/cfg.py:31-203`, `tests/test_code.py:33-54`

---

## 3. Map Composition and Data Flow

During static analysis, basic blocks and CFG nodes act as bridges between raw instruction decoding and symbolic expression tracking via `amoco.cas.mapper` [amoco/cfg.py:24] (`mapper`).

When a `node` accesses its `.map` property, `amoco` dynamically constructs a statement mapper across the block's instructions [amoco/cfg.py:85-92](). This mapper facilitates data-flow analysis, path predicate evaluation, and register/memory state tracking across basic block boundaries.

```mermaid
graph LR
    Binary["Binary Program"] -->|lsweep / disassembly| Instructions["Instruction List"]
    Instructions -->|wrapped in| Block["block (amoco/code.py)"]
    Block -->|embedded in| Node["node (amoco/cfg.py)"]
    Node -->|exposes .map| Mapper["mapper (amoco.cas.mapper)"]
    Node -->|connected via| Link["link (amoco/cfg.py)"]
    Link -->|forms component| Graph["graph (amoco/cfg.py)"]
    Graph -->|aggregated into| Func["func (amoco/code.py)"]
```
Sources: `amoco/code.py:41-60`, `amoco/cfg.py:31-92`, `tests/test_code.py:9-52`

---

# Page: Disassembly Strategies (lsweep, fforward, lbackward)

# Disassembly Strategies (lsweep, fforward, lbackward)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/arch/avr/env.py](amoco/arch/avr/env.py)
- [amoco/arch/mips/cpu_r3000LE.py](amoco/arch/mips/cpu_r3000LE.py)
- [amoco/sa/ghidra.py](amoco/sa/ghidra.py)
- [amoco/sa/lsweep.py](amoco/sa/lsweep.py)
- [amoco/system/structs/__init__.py](amoco/system/structs/__init__.py)
- [amoco/system/structs/core.py](amoco/system/structs/core.py)
- [amoco/system/structs/fields.py](amoco/system/structs/fields.py)
- [amoco/system/vm/wasm.py](amoco/system/vm/wasm.py)
- [amoco/ui/graphics/qt_/engine.py](amoco/ui/graphics/qt_/engine.py)
- [tests/test_main_target.py](tests/test_main_target.py)
- [tests/test_system_structs.py](tests/test_system_structs.py)

</details>



## Purpose and Scope

This page documents the static analysis and control flow recovery strategies implemented in `amoco/sa`. It covers the linear sweep disassembler (`lsweep`), recursive/forward solver-assisted analysis (`fforward`), backward analysis concepts (`lbackward`), the Ghidra integration bridge (`amoco/sa/ghidra.py`), and associated static analysis utilities.

Sources: `[amoco/sa/lsweep.py:1-35]()`, `[amoco/sa/ghidra.py:1-15]()`

---

## 1. Linear Sweep Disassembly (`lsweep`)

The linear sweep strategy (`lsweep`) provides basic Control Flow Graph (CFG) recovery by sequentially disassembling bytes from a starting address, functioning similarly to traditional linear sweep disassemblers like `objdump` [amoco/sa/lsweep.py:8-10]().

* **`lsweep` Class**: Initialized with a program object `prog`. It instantiates a `cfg.graph()` container and binds signals `SIG_NODE`, `SIG_EDGE`, and `SIG_BLCK` to graph mutation methods [amoco/sa/lsweep.py:36-60]().
* **`sequence(loc)`**: Generator method that yields instructions sequentially starting from `loc` (or the program entrypoint if `loc` is `None`), calling `prog.read_instruction()` until decoding fails [amoco/sa/lsweep.py:61-94]().
* **`iterblocks(loc)`**: Groups instructions into basic blocks. It detects block boundaries using `instruction.type == type_control_flow` or hardware delay slots (e.g., in SPARC architectures), emitting `SIG_BLCK` signals for each constructed `code.block` [amoco/sa/lsweep.py:95-136]().
* **Helper Methods**: Provides `getblock()`, `functions`, `signature()`, and `score()` for block retrieval and topological complexity measurement [amoco/sa/lsweep.py:137-174]().

```mermaid
graph TD
    LinearSweepConcept -->|ImplementedBy| lsweep[amoco/sa/lsweep.py:lsweep]
    lsweep -->|Calls| read_instruction[prog.read_instruction]
    lsweep -->|Emits| SIG_BLCK[amoco.signals.SIG_BLCK]
    lsweep -->|Yields| block[amoco.code.block]
```
Sources: `[amoco/sa/lsweep.py:36-174]()`

---

## 2. Recursive and Forward Solver-Assisted Strategies (`fforward`)

The forward strategy (`fforward`) performs recursive descent control flow reconstruction assisted by the Computer Algebra System (CAS) and SMT solver evaluations [tests/test_main_target.py:1-41]().

* **`target` Management**: The `target` class encapsulates candidate execution targets, tracking whether they are dirty, their address constant expressions, and path predicate conditions (`econd`) [tests/test_main_target.py:5-15]().
* **Spool Initialization & Updates**: `z.init_spool(c)` seeds the analysis queue with starting address constants. `z.update_spool(n0, t.parent)` evaluates outgoing edges from explored basic blocks and populates new pending targets [tests/test_main_target.py:16-41]().
* **CFG Construction**: Discovered basic blocks are wrapped in `cfg.node` instances and linked via `cfg.link` objects respecting symbolic branch predicates [tests/test_main_target.py:26-41]().

```mermaid
graph TD
    TargetDiscovery -->|ManagedBy| target[amoco/sa/forward.py:target]
    target -->|ExpandedVia| expand[target.expand]
    ForwardEngine -->|InitializedBy| init_spool[fforward.init_spool]
    init_spool -->|UpdatesVia| update_spool[fforward.update_spool]
    update_spool -->|Constructs| graph[cfg.graph]
```
Sources: `[tests/test_main_target.py:1-41]()`

---

## 3. Backward Disassembly Strategy (`lbackward`)

Backward analysis complements forward exploration by tracing data and control flow backwards from known sinks or error handlers. It assists in identifying program entry points, function parameter dependencies, and validating path constraints across complex dispatch tables or indirect branches.

Sources: `[amoco/sa/lsweep.py:1-18]()`

---

## 4. Ghidra Integration (`amoco/sa/ghidra.py`)

Amoco provides an integration bridge with Ghidra via `ghidra_bridge`, enabling interoperability between amoco's symbolic analysis framework and Ghidra's project database and decompiler [amoco/sa/ghidra.py:1-9]().

### Key Functions and Capabilities

| Function Name | Role / Description |
| --- | --- |
| `select_range(begin, end)` | Sets the current GUI selection range in Ghidra [amoco/sa/ghidra.py:11-14]() |
| `add_memory_block(...)` | Creates initialized memory blocks with specified access permissions and data types [amoco/sa/ghidra.py:16-41]() |
| `setPointer(address, size)` | Creates a pointer data type at the given address [amoco/sa/ghidra.py:44-50]() |
| `setFunctionName(address, name)` | Assigns or creates a user-defined function name at an address [amoco/sa/ghidra.py:52-61]() |
| `rename_syscalls(...)` | Scans instruction strings and renames associated syscall numbers [amoco/sa/ghidra.py:65-79]() |
| `get_decompiled(func_name)` | Invokes Ghidra's decompiler interface to retrieve high-level function representations [amoco/sa/ghidra.py:104-112]() |
| `propagateType(...)` | Recursively propagates structure definitions across memory locations and references [amoco/sa/ghidra.py:158-202]() |

```mermaid
graph TD
    GhidraBridgeInterface -->|InitializedBy| GhidraBridge[amoco/sa/ghidra.py:ghidra_bridge.GhidraBridge]
    GhidraBridge -->|Calls| memory[currentProgram.memory]
    GhidraBridge -->|Calls| DecompInterface[ghidra.app.decompiler.DecompInterface]
    DecompInterface -->|Decompiles| get_decompiled_C[get_decompiled_C]
    GhidraBridge -->|Propagates| propagateType[propagateType]
```
Sources: `[amoco/sa/ghidra.py:1-202]()`

---

## 5. Static Analysis Utilities (`sa/utils`)

Static analysis utilities provide helper routines for graph manipulation, signature hashing, and complexity scoring across recovered CFGs. These functions allow analysis modules to quantify the structural complexity of disassembled binaries [amoco/sa/lsweep.py:150-174]().

Sources: `[amoco/sa/lsweep.py:150-174]()`

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/ui/app.py](amoco/ui/app.py)
- [amoco/ui/render.py](amoco/ui/render.py)
- [amoco/ui/views.py](amoco/ui/views.py)

</details>



The User Interface subsystem (`amoco.ui`) provides an engine-agnostic presentation framework for the amoco binary analysis framework. It decouples high-level binary analysis data structures (such as code blocks, memory maps, emulation traces, and binary structures) from specific rendering backends by standardizing their representation into tokenized variable-length tables (`vltable`). These tables can then be styled and rendered via terminal formatters, `rich`, `textual`, or `Qt6` graphical interfaces.

For details on specific UI components, see the child pages:
- [Views and Token Rendering](#6.1)
- [CLI, Server and App Entrypoints](#6.2)
- [Graphics Engines: Qt, rich, textual](#6.3)

---

## UI Architecture and Data Flow

The following diagram illustrates how amoco objects flow through the UI subsystem, from high-level views to tokenized tables and out to various rendering engines.

```mermaid
graph TD
    A["AmocoObject"] -->|Wrapped by| B["View amoco/ui/views.py"]
    B -->|Calls _vltable| C["vltable amoco/ui/render.py"]
    C -->|Token Rows| D["tokenrow amoco/ui/render.py"]
    D -->|Rendered by| E["Graphics Engine amoco/ui/graphics"]
    E -->|Target| F["Terminal / Pygments"]
    E -->|Target| G["Rich / Textual"]
    E -->|Target| H["Qt6 Windows"]
```
*Sources: [amoco/ui/views.py:41-108](), [amoco/ui/render.py:69-155]()*

---

## 6.1 Views and Token Rendering

Views (`amoco/ui/views.py`) represent amoco elements as positionable, boxed objects bound to a configured graphics engine [amoco/ui/views.py:41-48](). Subclasses such as `StructView` and `dataView` specialize the `_vltable` method to format structure fields [amoco/ui/views.py:112-150]() or byte arrays [amoco/ui/views.py:155-207](). 

Token rendering relies on `vltable` and `tokenrow` constructs [amoco/ui/render.py:69-116]() which integrate with `pygments` tokens [amoco/ui/render.py:27-28]() to handle spacing, column sizing, and searching.

For full details, see [Views and Token Rendering](#6.1).

*Sources: [amoco/ui/views.py:41-207](), [amoco/ui/render.py:69-116]()*

---

## 6.2 CLI, Server and App Entrypoints

Amoco provides a Click-based command-line interface (`amoco/ui/app.py`) invoked via the `amoco` console script [amoco/ui/app.py:8-25](). It supports subcommands like `load_program`, `bin_info`, and `emul_program` [amoco/ui/app.py:20-25](), and handles interactive console spawning using either IPython or standard CPython `code.InteractiveConsole` [amoco/ui/app.py:51-99](). Interactive session management and daemons are handled via `srv.py`.

For full details, see [CLI, Server and App Entrypoints](#6.2).

*Sources: [amoco/ui/app.py:8-130]()*

---

## 6.3 Graphics Engines: Qt, rich, textual

The graphics abstraction layer (`amoco.ui.graphics`) dispatches views to appropriate GUI or TUI backends. This includes `Qt6` window implementations (`graphwin`, `taskwin`, `hexview`, `binfmtview`, `structview`), custom color models/brushes, and modern terminal UI engines powered by `rich` and `textual`.

For full details, see [Graphics Engines: Qt, rich, textual](#6.3).

*Sources: [amoco/ui/views.py:34-36]()*

---

# Page: Views and Token Rendering

# Views and Token Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/ui/render.py](amoco/ui/render.py)
- [amoco/ui/views.py](amoco/ui/views.py)
- [tests/test_ui_render.py](tests/test_ui_render.py)

</details>



This leaf page covers the engine-agnostic view architecture and token-based rendering system in `amoco`. It details how binary structures, code blocks, control-flow maps, memory zones, and emulation traces are transformed into structured text elements using `amoco/ui/views.py` and `amoco/ui/render.py`.

---

## 1. Overview of the UI Layer

The `amoco` framework separates its internal representation of binary analysis objects (such as instructions, code blocks, structural headers, and memory maps) from their visual presentation on screen or in terminal outputs. 

The user interface layer is structured around:
- **`View` Subclasses (`amoco/ui/views.py`)**: Engine-agnostic wrappers representing displayable elements like blocks, structures, memory maps, and execution logs [amoco/ui/views.py:41]().
- **Token Tables (`amoco/ui/render.py`)**: Variable-length tables (`vltable`) containing tokenized rows (`tokenrow`) that bind `pygments` tokens (`Token.Literal`, `Token.Register`, `Token.Constant`, etc.) to strings [amoco/ui/render.py:16]().
- **Graphics Engines (`amoco/ui/graphics`)**: Renderers that ingest `vltable` instances to produce terminal output, Qt applications, Rich tables, or Textual widgets [amoco/ui/views.py:20]().

### Architectural Data Flow

```mermaid
graph TD
    A["Amoco Object\n(block, struct, DataIO, cfg)"] -->|wrapped by| B["View Subclass\n(blockView, StructView, dataView, ...)"]
    B -->|implements _vltable| C["vltable instance\n(amoco/ui/render.py)"]
    C -->|contains| D["tokenrow objects\n(lists of (Token, str))"]
    D -->|rendered via| E["Graphics Engine\n(term, rich_, Qt)"]
    
    subgraph "Natural Language Space"
        A
    end
    subgraph "Code Entity Space"
        B -->|amoco/ui/views.py| C
        C -->|amoco/ui/render.py| D
        D -->|amoco/ui/graphics| E
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
*Sources: [amoco/ui/views.py:11](), [amoco/ui/render.py:11]()*

---

## 2. Base View Class (`View`)

All high-level visual components inherit from the `View` base class, which inherits from the active graphics `Engine` [amoco/ui/views.py:41](). 

### Core Attributes and Properties

| Attribute / Property | Type | Description |
| :--- | :--- | :--- |
| `of` | `object` | The underlying `amoco` element associated with the view [amoco/ui/views.py:54](). |
| `obj` | `EngineObject` | Lazy-constructed engine-specific graphic element [amoco/ui/views.py:55](). |
| `w`, `h` | `int` | Width and height dimensions of the view [amoco/ui/views.py:59]()-[amoco/ui/views.py:60](). |
| `xy` | `tuple[int, int]` | Coordinates `(x, y)` of the view box [amoco/ui/views.py:61](). |

- **Lazy Object Creation**: The `obj` property checks for a cached `_obj` attribute; if absent, it invokes `self.engine.builder(self)` upon first access [amoco/ui/views.py:71]().
- **String and Rich Representation**: Calling `__str__()` invokes the engine's pretty-printer (`self.engine.pp(self)`), while `__rich__()` formats the underlying token table using Rich tables [amoco/ui/views.py:102]()-[amoco/ui/views.py:107]().

```mermaid
graph TD
    View_init["View.__init__(of)"] --> View_obj["View.obj (property)"]
    View_obj --> CheckAttr{"hasattr(self, '_obj')?"}
    CheckAttr -->|No| Build["self._obj = self.engine.builder(self)"]
    CheckAttr -->|Yes| ReturnObj["return self._obj"]
    Build --> ReturnObj

    style View_init fill:none,stroke:#000,stroke-width:2px
    style View_obj fill:none,stroke:#000,stroke-width:2px
    style CheckAttr fill:none,stroke:#000,stroke-width:2px
    style Build fill:none,stroke:#000,stroke-width:2px
    style ReturnObj fill:none,stroke:#000,stroke-width:2px
```
*Sources: [amoco/ui/views.py:67](), [amoco/ui/views.py:70]()*

---

## 3. Specialized View Subclasses

`amoco` defines several views tailored to specific analysis data types:

```mermaid
graph TD
    View["View (amoco/ui/views.py)"] --> StructView["StructView"]
    View --> dataView["dataView"]
    View --> blockView["blockView"]
    View --> execView["execView"]
    View --> emulView["emulView"]
    View --> mmapView["mmapView"]

    style View fill:none,stroke:#000,stroke-width:2px
    style StructView fill:none,stroke:#000,stroke-width:2px
    style dataView fill:none,stroke:#000,stroke-width:2px
    style blockView fill:none,stroke:#000,stroke-width:2px
    style execView fill:none,stroke:#000,stroke-width:2px
    style emulView fill:none,stroke:#000,stroke-width:2px
    style mmapView fill:none,stroke:#000,stroke-width:2px
```
*Sources: [amoco/ui/views.py:41](), [amoco/ui/views.py:112](), [amoco/ui/views.py:155]()*

### 3.1. `StructView`
- **Purpose**: Displays structures derived from `system.structs.StructFormatter` [amoco/ui/views.py:112]().
- **Implementation**: Implements `_vltable` by iterating over structure fields, formatting key names and values using designated formatters, and assembling a `vltable` [amoco/ui/views.py:123]().

### 3.2. `dataView`
- **Purpose**: Implements hexadecimal memory and stream dumps for `system.core.DataIO` objects [amoco/ui/views.py:155]().
- **Attributes**: Maintains `cur` (current offset), `nbb` (number of bytes per line), and `nbl` (number of lines) [amoco/ui/views.py:166]().
- **Hexdump Generation**: Formats addresses via `Token.Address`, bytes via literal hex tokens, and data gaps as `??` placeholders [amoco/ui/views.py:196]().

---

## 4. Token Rendering (`vltable` and `tokenrow`)

The rendering subsystem located in `amoco/ui/render.py` manages tabulation, column alignment, and filtering.

### 4.1. `vltable` Structure
A `vltable` (variable-length table) represents tabulated tokens backed by `pygments` styles [amoco/ui/render.py:69]().

```mermaid
graph TD
    vltable["vltable"] --> rows["rows (list of tokenrow)"]
    vltable --> rowparams["rowparams (dict: colsize, hidden_c, formatter)"]
    vltable --> colsize["colsize (column width mappings)"]
    vltable --> update["update() (recomputes column widths)"]
    vltable --> addrow["addrow(toks)"]
    vltable --> addcolumn["addcolumn(lot, c)"]
    vltable --> grep["grep(regex, col, invert)"]

    style vltable fill:none,stroke:#000,stroke-width:2px
    style rows fill:none,stroke:#000,stroke-width:2px
    style rowparams fill:none,stroke:#000,stroke-width:2px
    style colsize fill:none,stroke:#000,stroke-width:2px
    style update fill:none,stroke:#000,stroke-width:2px
    style addrow fill:none,stroke:#000,stroke-width:2px
    style addcolumn fill:none,stroke:#000,stroke-width:2px
    style grep fill:none,stroke:#000,stroke-width:2px
```
*Sources: [amoco/ui/render.py:69]()-[amoco/ui/render.py:206]()*

### 4.2. Key Token Utilities
- **`TokenListJoin(j, lst)`**: Inserts a separator token or string `j` between elements in list `lst` [amoco/ui/render.py:30]().
- **`LambdaTokenListJoin(j, f)`**: Returns a lambda wrapping `TokenListJoin` for instruction formatting pipelines [amoco/ui/render.py:61]().

---

## 5. Icons and Glyphs

The `amoco.ui.render.icons` module provides structural characters and graphical symbols used across block views and control flow graphs (e.g., branch connectors, separators `icons.sep`, and block borders).

Sources:
- [amoco/ui/views.py]()
- [amoco/ui/render.py]()
- [tests/test_ui_render.py]()

---

# Page: CLI, Server and App Entrypoints

# CLI, Server and App Entrypoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/ui/app.py](amoco/ui/app.py)
- [amoco/ui/cli.py](amoco/ui/cli.py)
- [amoco/ui/srv.py](amoco/ui/srv.py)

</details>



This page covers the entrypoints for interacting with the `amoco` framework from the command line, interactive shells, and dedicated server environments. The main components include the `Click`-based console application script (`amoco/ui/app.py`), the command-line interface (`amoco/ui/cli.py`), and the background/interactive session server (`amoco/ui/srv.py`).

## 1. Console Script and `Click` Frontend (`amoco/ui/app.py`)

The `amoco` package exposes a command-line script configured via `Click` [amoco/ui/app.py:8-25](). It provides global flags for logging and configuration, as well as several subcommands (`load_program`, `bin_info`, `emul_program`).

### Key Functions and Classes

- `AliasedGroup`: A subclass of `click.Group` [amoco/ui/app.py:34-45]() that allows users to invoke subcommands using unique prefixes (e.g., `bin_inf` instead of `bin_info`).
- `spawn_console(ctx, exec_lines=None)`: Starts an interactive REPL based on IPython (if available) or standard CPython with `readline` support [amoco/ui/app.py:51-99](). It configures banners, color settings, and initial execution lines.
- `spawn_emul(ctx, fallback=True)`: Initializes an emulator session server via `amoco.ui.srv.srv` and starts a control loop [amoco/ui/app.py:101-116]().
- `spawn_gui(ctx)`: Loads the graphic user interface engine and displays the current object [amoco/ui/app.py:118-130]().
- `cli`: The root `click.group` entrypoint handling global options (`--verbose`, `--debug`, `--quiet`, `--config`) [amoco/ui/app.py:135-168]().

```mermaid
graph TD
    A["User Shell Command: amoco"] --> B["cli @click.group amoco/ui/app.py:136"]
    B --> C{Subcommand Specified?}
    C -- No --> D["spawn_console amoco/ui/app.py:51"]
    C -- Yes --> E["Run Subcommand"]
    E --> F["load_program amoco/ui/app.py:172"]
    E --> G["bin_info amoco/ui/app.py:186"]
    E --> H["emul_program amoco/ui/app.py:208"]
    F --> I{"--gui Flag?"}
    I -- Yes --> J["spawn_gui amoco/ui/app.py:118"]
    I -- No --> D
```

Sources: `amoco/ui/app.py`

---

## 2. Interactive Session Server (`amoco/ui/srv.py`)

The `amoco.ui.srv` module provides a multiprocessing-backed session server (`srv`) that manages state and executes high-level commands, suitable for a GDB-like prompt [amoco/ui/srv.py:7-13]().

### Core Components

- `DefineSrvCommand`: A decorator used to dynamically register command classes onto the `srv` command registry [amoco/ui/srv.py:36-54]().
- `srv`: The server class handling command dispatching, process management via `multiprocessing`, command history, and synchronization queues (`ctrl`, `msgs`, `outs`) [amoco/ui/srv.py:57-125]().
- Built-in commands:
  - `hello`: Reports daemon PID and loaded objects [amoco/ui/srv.py:130-145]().
  - `history` (`h`): Displays issued command history [amoco/ui/srv.py:150-159]().
  - `load`: Instantiates an emulation target for a given file [amoco/ui/srv.py:164-182]().
  - `save` / `restore`: Database persistence integration using SQLAlchemy (`amoco.db`) [amoco/ui/srv.py:187-231]().

```mermaid
graph TD
    subcode["Code Entity Space: srv.py"]
    S["srv class amoco/ui/srv.py:57"] --> C["cmdcli_builder amoco/ui/cli.py:27"]
    S --> P["multiprocessing.Process amoco/ui/srv.py:110"]
    P --> M["mainloop amoco/ui/srv.py:82"]
    M --> D["do_cmd amoco/ui/srv.py:70"]
    D --> R["DefineSrvCommand amoco/ui/srv.py:36"]
    R --> CMD["cmd_hello / cmd_load / cmd_save / cmd_restore amoco/ui/srv.py:130-212"]
end
```

Sources: `amoco/ui/srv.py`, `amoco/ui/cli.py`

---

## 3. Command-Line Interface Prompt (`amoco/ui/cli.py`)

The `amoco.ui.cli` module bridges the user input loop with the `srv` session server by building a dynamic `cmd.Cmd` subclass [amoco/ui/cli.py:7-14]().

### Key Functions and Classes

- `cmdcli_builder(srv)`: Dynamically generates a `cmdcli` class with `do_*` and `help_*` methods corresponding to all commands registered in `srv.cmds` [amoco/ui/cli.py:27-34]().
- `cmdcli_core`: Subclass of `cmd.Cmd` that manages prompt styling using token-based rendering, command parsing, and redirection of input either to a background daemon thread or a direct synchronous call [amoco/ui/cli.py:37-94]().

```mermaid
graph TD
    subcode["Code Entity Space: cli.py & srv.py"]
    U["User Input"] --> CLI["cmdcli_core.default amoco/ui/cli.py:68"]
    CLI --> CHK{"srv._src is alive?"}
    CHK -- Yes --> Q["srv.ctrl.put(line) amoco/ui/cli.py:73"]
    CHK -- No --> DIR["srv._do_cmd(0, line) amoco/ui/cli.py:78"]
    Q --> ML["mainloop amoco/ui/srv.py:82"]
    ML --> DC["do_cmd amoco/ui/srv.py:70"]
    DC --> OUT["srv.outs.put() amoco/ui/srv.py:100"]
    DIR --> OUT
    OUT --> CLI
end
```

Sources: `amoco/ui/cli.py`, `amoco/ui/srv.py`

---

# Page: Graphics Engines: Qt, rich, textual

# Graphics Engines: Qt, rich, textual

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/system/utils.py](amoco/system/utils.py)
- [amoco/ui/graphics/__init__.py](amoco/ui/graphics/__init__.py)
- [amoco/ui/graphics/qt_/binfmtview.py](amoco/ui/graphics/qt_/binfmtview.py)
- [amoco/ui/graphics/qt_/brushes.py](amoco/ui/graphics/qt_/brushes.py)
- [amoco/ui/graphics/qt_/colors.py](amoco/ui/graphics/qt_/colors.py)
- [amoco/ui/graphics/qt_/graphwin.py](amoco/ui/graphics/qt_/graphwin.py)
- [amoco/ui/graphics/qt_/hexview.py](amoco/ui/graphics/qt_/hexview.py)
- [amoco/ui/graphics/qt_/models.py](amoco/ui/graphics/qt_/models.py)
- [amoco/ui/graphics/qt_/structview.py](amoco/ui/graphics/qt_/structview.py)
- [amoco/ui/graphics/qt_/taskwin.py](amoco/ui/graphics/qt_/taskwin.py)
- [tests/test_ui_qt.py](tests/test_ui_qt.py)

</details>



## Purpose and Scope
This section covers the user interface graphics subsystems and rendering engines in `amoco`, focusing on the dynamic loading of graphics engines (`qt`, `rich`, `textual`), the comprehensive Qt6 desktop environment (`amoco/ui/graphics/qt_/`), and underlying data models, view hierarchies, color palettes, and structural visualization tools.

Sources:
`amoco/ui/graphics/__init__.py:1-48`

## Graphics Engine Loader and Configuration
`amoco` provides a modular graphics architecture where the active UI engine is dynamically resolved via `load_engine()` in `amoco/ui/graphics/__init__.py`. Depending on the configuration variable `conf.UI.graphics`, the framework selects among `qt`, `textual`, `gtk`, or defaults to `rich`.

```mermaid
graph TD
    A["User Config: conf.UI.graphics"] -->|load_engine()| B{"Engine Type"}
    B -->|qt| C["amoco.ui.graphics.qt_"]
    B -->|textual| D["amoco.ui.graphics.textual_"]
    B -->|gtk| E["amoco.ui.graphics.gtk_"]
    B -->|default| F["amoco.ui.graphics.rich_"]
    C --> G["Engine.engine = qt_engine"]
    D --> H["Engine.engine = textual_engine"]
    E --> I["Engine.engine = gtk_engine"]
    F --> J["Engine.engine = rich_engine"]
```
*Figure 1: Graphics Engine Dispatch Architecture*

Sources:
`amoco/ui/graphics/__init__.py:10-48`

## Qt6 Desktop Environment (`amoco/ui/graphics/qt_`)
The Qt6 graphics backend leverages PySide6 to offer desktop windows for binary analysis tasks, structure inspection, hexadecimal memory dumps, and control flow graph visualization.

### Task Window Layout (`TaskWindow`)
`TaskWindow` is a subclass of `QMainWindow` defined in `amoco/ui/graphics/qt_/taskwin.py`. It constructs a multi-dock interface containing binary format trees (`BinFmtView`), metadata views (`InfoView`), and a central hexadecimal viewer (`HexView`).

```mermaid
graph TD
    TW["TaskWindow(QMainWindow)"] --> M["menuBar & viewMenu"]
    TW --> D1["QDockWidget: BinFmtView"]
    TW --> D2["QDockWidget: InfoView"]
    TW --> CW["Central Widget: HexView"]
    D1 --> BFV["BinFmtView(PEView/ELFView/MachOView)"]
    D2 --> IV["InfoView(task)"]
    CW --> HV["HexView(QAbstractScrollArea)"]
    HV --> MOD["DataIOModel"]
```
*Figure 2: Qt6 Task Window Component Hierarchy*

Key methods of `TaskWindow`:
- `__init__(self, v)`: Initializes window title, menus, docks, and central `HexView` linked to `v.of.bin.dataio` [amoco/ui/graphics/qt_/taskwin.py:20-31]().
- `createDocks(self, task)`: Sets up dock widgets for file structures and task info [amoco/ui/graphics/qt_/taskwin.py:36-39]().
- `binfmt_clicked(self, index)`: Synchronizes binary format tree node selections with `HexView` byte highlighting and offset navigation [amoco/ui/graphics/qt_/taskwin.py:90-111]().

Sources:
`amoco/ui/graphics/qt_/taskwin.py:20-114`

### Binary Formats and Structure Trees
Binary loaders (`ELF`, `PE`, `Mach-O`) expose internal structures parsed via the struct definition framework. `BinFmtView` (`amoco/ui/graphics/qt_/binfmtview.py`) builds `QTreeView` models wrapping `StructItem` nodes (`amoco/ui/graphics/qt_/structview.py`).

| Class | Base Class | Role |
| :--- | :--- | :--- |
| `BinFmtView_core` | `QTreeView` | Monospaced tree view with 3 columns: name, value, size [amoco/ui/graphics/qt_/binfmtview.py:25-49]() |
| `ELFView` | `BinFmtView_core` | ELF header, program headers (`Phdr`), and section headers (`Shdr`) tree setup [amoco/ui/graphics/qt_/binfmtview.py:76-117]() |
| `PEView` | `BinFmtView_core` | PE DOS/NT headers, optional headers, and sections [amoco/ui/graphics/qt_/binfmtview.py:54-70]() |
| `StructItem` | `QStandardItem` | Maps `StructCore` fields into recursive tree rows with automatic offset tracking and colorization [amoco/ui/graphics/qt_/structview.py:16-54]() |

Sources:
`amoco/ui/graphics/qt_/binfmtview.py:1-125`, `amoco/ui/graphics/qt_/structview.py:16-55`

### Hexadecimal View and Data Models
`HexView` (`amoco/ui/graphics/qt_/hexview.py`) is a custom `QAbstractScrollArea` designed for high-performance rendering of large binary blobs without full widget instantiation per line. It interfaces with `DataIOModel` (`amoco/ui/graphics/qt_/models.py`).

- **Data Binding**: `HexView.setData(dataio)` initializes a `DataIOModel`, sets vertical scrollbar limits based on byte size, and constructs a grayscale `QImage` overview [amoco/ui/graphics/qt_/hexview.py:59-86]().
- **Dynamic Painting**: `paintEvent()` calculates visible lines from the scroll position and renders hex bytes, ASCII equivalents, and active color highlights [amoco/ui/graphics/qt_/hexview.py:92-111]().
- **Interactivity**: Mouse press/move/release events update byte range selections, emit `clicked` signals with color associations, and update status bar coordinates [amoco/ui/graphics/qt_/hexview.py:143-200]().

Sources:
`amoco/ui/graphics/qt_/hexview.py:19-200`, `amoco/ui/graphics/qt_/models.py:10-38`

### Control Flow Graphs (`graphwin.py`)
`amoco/ui/graphics/qt_/graphwin.py` provides interactive control flow graph visualization using `QGraphicsScene` and `QGraphicsView`.

- `createFuncGraph(self, f)`: Instantiates a `GraphScene` from function layout suggestions and wraps it in a `GraphView` [amoco/ui/graphics/qt_/graphwin.py:46-50]().
- `GraphScene`: Manages nodes (`Node_basic`, `Node_codeblock`) and edges (`Edge_basic`), supporting graph routing and step-by-step drawing [amoco/ui/graphics/qt_/graphwin.py:53-90]().
- `GraphView`: Subclass of `QGraphicsView` providing anti-aliased rendering, mouse wheel zooming, and key scaling [amoco/ui/graphics/qt_/graphwin.py:94-126]().
- `Node_basic`: Movable, focusable `QGraphicsItem` representing a function or code block node with drop shadow effects and double-click label editing [amoco/ui/graphics/qt_/graphwin.py:131-215]().

Sources:
`amoco/ui/graphics/qt_/graphwin.py:46-215`, `tests/test_ui_qt.py:1-20`

## Rich and Textual Engines
In addition to Qt6 and GTK, `amoco` integrates terminal-based graphics engines:
- **Rich Engine (`amoco/ui/graphics/rich_`)**: Utilizes Python's `rich` library for formatted terminal printing, syntax highlighting, and table rendering of views and token rows.
- **Textual Engine (`amoco/ui/graphics/textual_`)**: Implements full TUI (Text User Interface) applications using the `textual` framework for interactive terminal navigation.

Sources:
`amoco/ui/graphics/__init__.py:7-47`

## Resources, Brushes, and Styling
Qt views rely on centralized color palettes and brush definitions (`amoco/ui/graphics/qt_/brushes.py`, `colors.py`) to maintain dark-mode consistency across hex views, graphs, and structured trees.

| Module | Key Constants / Structures | Role |
| :--- | :--- | :--- |
| `brushes.py` | `background`, `foreground`, `framebox`, `selection`, `xv_bg` | Defines UI element background and selection RGB colors [amoco/ui/graphics/qt_/brushes.py:9-17]() |
| `colors.py` | `palette_trbg` | Dictionary of transparent RGBA QColors (`Inchworm`, `CornFlowerBlue`, `SuperPink`, etc.) used for multi-region hex highlighting [amoco/ui/graphics/qt_/colors.py:9-31]() |

Sources:
`amoco/ui/graphics/qt_/brushes.py:1-18`, `amoco/ui/graphics/qt_/colors.py:1-31`

---

# Page: Testing and Project Infrastructure

# Testing and Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [amoco/system/baremetal/imx6.py](amoco/system/baremetal/imx6.py)
- [amoco/system/baremetal/psx.py](amoco/system/baremetal/psx.py)
- [amoco/system/fs/ufs.py](amoco/system/fs/ufs.py)
- [tests/conftest.py](tests/conftest.py)

</details>



The testing and project infrastructure of `amoco` ensures code reliability, repeatable builds, continuous integration (CI), and up-to-date documentation. The codebase relies on standard Python packaging tools, `pytest` for test execution, Travis CI for automated verification, and Sphinx for documentation generation.

---

## 7.1. Test Suite Organization

The test suite is structured around modular test files covering different subsystems of the framework, including architecture decoding (`amoco.arch`), symbolic algebra (`amoco.cas`), system emulation (`amoco.system`), and user interface components (`amoco.ui`). Shared test setup, register fixtures, and binary sample discovery are centralized in `tests/conftest.py` [tests/conftest.py:1-124].

```mermaid
graph TD
    TestRoot["tests/"] --> Conftest["tests/conftest.py"]
    Conftest --> FixtureM["m() mapper fixture"]
    Conftest --> FixtureAmap["amap() module mapper"]
    Conftest --> FixtureRegs["Register fixtures: a, b, w, x, y, z, r"]
    Conftest --> FixtureSamples["samples session fixture"]
    Conftest --> FixtureX86["x86samples fixture"]
    TestRoot --> SampleCorpus["tests/samples/"]
```
*Figure 7.1: Test Suite Fixture and Sample Layout.*

For detailed information on test discovery, architecture-specific test files, conftest fixtures, and the sample binary corpus, see [Test Suite Organization](#7.1).

**Sources:**
- `tests/conftest.py` [tests/conftest.py:1-124]

---

## 7.2. Documentation and Packaging

Project metadata, dependencies, installation scripts, and continuous integration workflows tie the codebase together. Automated test execution and build validation are configured via `.travis.yml` [.travis.yml:1-16], specifying dependencies like `z3-solver` and `SQLAlchemy` [.travis.yml:7-11].

```mermaid
graph TD
    TravisCI[".travis.yml"] -->|Installs deps| Req["requirements.txt"]
    TravisCI -->|Installs Z3| Z3["z3-solver"]
    TravisCI -->|Installs DB| SQL["SQLAlchemy"]
    TravisCI -->|Runs setup| Setup["setup.py"]
    Setup -->|Executes tests| Pytest["pytest runner"]
```
*Figure 7.2: Continuous Integration Pipeline Structure.*

For detailed coverage of Sphinx documentation in `doc/`, packaging specifications in `setup.py`, licensing, and `.gitignore` configurations, see [Documentation and Packaging](#7.2).

**Sources:**
- `.travis.yml` [.travis.yml:1-16]

---

# Page: Test Suite Organization

# Test Suite Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [tests/samples/arm/extract_thumb.raw](tests/samples/arm/extract_thumb.raw)
- [tests/samples/x64/continue.elf64](tests/samples/x64/continue.elf64)
- [tests/samples/x64/flow.elf64](tests/samples/x64/flow.elf64)
- [tests/samples/x64/loop_simple.elf64](tests/samples/x64/loop_simple.elf64)
- [tests/samples/x64/merge.elf64](tests/samples/x64/merge.elf64)
- [tests/samples/x86/blocks.raw](tests/samples/x86/blocks.raw)
- [tests/test_arch_armv7.py](tests/test_arch_armv7.py)
- [tests/test_arch_armv8.py](tests/test_arch_armv8.py)
- [tests/test_arch_ppc.py](tests/test_arch_ppc.py)
- [tests/test_arch_tricore.py](tests/test_arch_tricore.py)
- [tests/test_arch_wasm.py](tests/test_arch_wasm.py)
- [tests/test_system_elf.py](tests/test_system_elf.py)

</details>



## Purpose and Scope

The `amoco` test suite provides automated regression testing, architectural verification, loader validation, and symbolic execution checks using the `pytest` framework. The tests are structured to isolate individual ISA decoders, architecture semantics, binary format parsers, and system-level emulations. Sample binaries under `tests/samples/` supply real-world artifacts (ELF executables and raw machine code snippets) to verify loaders and disassembly sweeps.

Sources: `tests/test_arch_armv8.py:1-64`, `tests/test_system_elf.py:1-21`

---

## Pytest Layout and Architecture Test Modules

The test suite is organized into modular files targeting specific subsystems under the root `tests/` directory. Architecture tests configure the UI and CAS formatters to use deterministic outputs (such as `"Null"` formatters and disabled unicode) to ensure consistent assertion checks across platforms.

```mermaid
graph TD
    subgraph "Natural Language Space: Test Categories"
        A["Architecture Decoders"] --> B["System & Loader Parsers"]
        B --> C["Sample Binaries Integration"]
    end

    subgraph "Code Entity Space: Test Modules"
        D["tests/test_arch_armv8.py"]
        E["tests/test_arch_armv7.py"]
        F["tests/test_arch_ppc.py"]
        G["tests/test_arch_tricore.py"]
        H["tests/test_arch_wasm.py"]
        I["tests/test_system_elf.py"]
    end

    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    B --> I
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```

### Architecture Decoders and Semantics
Architecture-specific tests validate instruction decoding accuracy (mnemonics, operands, scale factors) and functional map updates (`amap`). For instance:
* **ARMv8 / AArch64**: Verified in `tests/test_arch_armv8.py`, testing `ADRP`, `CSINC`, `LDR`, and SIMD scalar/vector instructions (`test_decoder_000` through `test_decoder_005`), as well as abstract mapping execution (`test_asm_000`) [tests/test_arch_armv8.py:8-64]().
* **ARMv7 / Thumb**: Verified in `tests/test_arch_armv7.py`, testing memory access instructions like `STR`, `STRT`, and bitfield manipulations (`BFI`, `BFC`) [tests/test_arch_armv7.py:9-60]().
* **PowerPC**: Verified in `tests/test_arch_ppc.py`, validating store instructions (`stw`, `stfd`) and rotation operations (`rldcl`) [tests/test_arch_ppc.py:10-29]().
* **TriCore & WebAssembly**: Verified respectively in `tests/test_arch_tricore.py` and `tests/test_arch_wasm.py`, confirming immediate loads, control flow jumps (`JI`, `RET`), reference types, and selection constructs [tests/test_arch_tricore.py:10-42](), [tests/test_arch_wasm.py:10-45]().

Sources: `tests/test_arch_armv8.py:8-64`, `tests/test_arch_armv7.py:9-60`, `tests/test_arch_ppc.py:10-30`, `tests/test_arch_tricore.py:10-43`, `tests/test_arch_wasm.py:10-46`

---

## System Loaders and Binary Parsers

System-level tests inspect how `amoco` parses container formats such as ELF 32-bit and 64-bit binaries. The test runner iterates over discovery fixtures to parse headers, ELF magic bytes, and architecture classifications.

```mermaid
graph TD
    subgraph "Natural Language Space: Binary Ingestion"
        T1["Test Runner"] --> T2["File I/O Stream"]
        T2 --> T3["ELF Header Parser"]
    end

    subgraph "Code Entity Space: System Modules"
        S1["tests/test_system_elf.py"] --> S2["amoco/system/elf.py:Elf"]
        S2 --> S3["amoco/system/core.py:DataIO"]
    end

    T3 --> S2
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```

### ELF Parsing Verification
The module `tests/test_system_elf.py` implements validation routines `test_parser_elf32` and `test_parser_elf64` to verify header structures across sample binaries [tests/test_system_elf.py:5-20]():
* `Elf(DataIO(f))` constructs the parser state.
* Asserts `p.Ehdr.e_ident.ELFMAG == b"ELF"` [tests/test_system_elf.py:10]().
* Asserts proper class identification (`EI_CLASS == 1` for 32-bit, `EI_CLASS == 2` for 64-bit) [tests/test_system_elf.py:11]().

Sources: `tests/test_system_elf.py:1-21`

---

## Sample Binaries (`tests/samples`)

The `tests/samples/` directory holds architectural raw binary blobs and ELF files used for integration tests.

| Path | Format / Architecture | Purpose / Role in Test Suite |
| --- | --- | --- |
| `tests/samples/arm/extract_thumb.raw` | Raw Binary (ARM Thumb) | Provides raw byte streams for testing Thumb decoder streams. |
| `tests/samples/x64/loop_simple.elf64` | ELF64 Executable | Tests control flow and loop analysis over standard 64-bit ELF sections [tests/samples/x64/loop_simple.elf64:1-15](). |
| `tests/samples/x64/flow.elf64` | ELF64 Executable | Used for control-flow graph and block connectivity assertions [tests/samples/x64/flow.elf64:1-6](). |
| `tests/samples/x64/merge.elf64` | ELF64 Executable | Tests path-merging logic in static analysis. |
| `tests/samples/x64/continue.elf64` | ELF64 Executable | Validates loop continuation and branching edge cases. |
| `tests/samples/x86/blocks.raw` | Raw Binary (x86) | Supplies basic block raw byte sequences for sweep disassembly testing. |

Sources: `tests/samples/x64/loop_simple.elf64:1-15`, `tests/samples/x64/flow.elf64:1-6`, `tests/samples/x86/blocks.raw:1-3`

---

## Fixtures and Configuration (`conftest.py`)

Test environments rely on `pytest` configuration and shared fixtures to prep execution parameters. Configuration settings explicitly modify global traits and rendering parameters to isolate test assertions from user settings.

```python
from amoco.config import conf

conf.UI.formatter = "Null"
conf.Cas.unicode = False
conf.UI.unicode = False
```

As seen across multiple test modules (e.g., `tests/test_arch_ppc.py` and `tests/test_arch_tricore.py`), disabling unicode and setting the formatter to `"Null"` guarantees predictable string representations during assertions [tests/test_arch_ppc.py:1-6](), [tests/test_arch_tricore.py:1-6](). Additionally, file-discovery fixtures like `samples` supply paths to binaries under `tests/samples/` for loader tests [tests/test_system_elf.py:5]().

Sources: `tests/test_arch_ppc.py:1-6`, `tests/test_arch_tricore.py:1-6`, `tests/test_system_elf.py:5-21`

---

# Page: Documentation and Packaging

# Documentation and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.rst](README.rst)
- [amoco/arch/__init__.py](amoco/arch/__init__.py)
- [amoco/arch/arm/__init__.py](amoco/arch/arm/__init__.py)
- [amoco/arch/arm/v7/__init__.py](amoco/arch/arm/v7/__init__.py)
- [doc/binfmtview.png](doc/binfmtview.png)
- [doc/conf.py](doc/conf.py)
- [doc/gui_load.png](doc/gui_load.png)
- [doc/index.rst](doc/index.rst)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope
This page details the project infrastructure, packaging configuration, documentation setup, licensing, and ignore rules for `amoco`. It covers how python distribution is managed via `setup.py`, how Sphinx builds API documentation from docstrings and reStructuredText sources under `doc/`, how dependencies and optional extras are structured, and how the codebase enforces open-source licensing (GPLv2-or-later).

---

## Python Packaging (`setup.py`) and Dependencies

The package metadata, dependency specifications, entry points, and optional feature flags are defined in `setup.py`. The project uses `setuptools` to package modules while excluding testing artifacts and documentation source directories from distributions `[setup.py:1-50]()`.

### Core Dependencies and Extras
`amoco` distinguishes between mandatory runtime dependencies and optional feature sets (extras). Mandatory dependencies provide core parsing, trait-based configuration, terminal styling, and graph layout support `[setup.py:57-64]`:
- `grandalf>=0.8` (graph layout)
- `crysp>=1.2` (cryptographic/binary utils)
- `pyparsing` (assembly parsers)
- `traitlets` (type-checked configuration traits)
- `pygments` / `rich` (terminal rendering)

Optional capabilities are grouped under `extras_require["app"]`, enabling the full graphical user interface, database persistence, SMT solving, and interactive shells `[setup.py:68-78]`:
- `click`, `prompt_toolkit>=3.0.28`, `IPython` (interactive CLI and consoles)
- `sqlalchemy` (database ORM and state persistence)
- `z3-solver` (symbolic path-predicate analysis)
- `PySide6`, `textual` (Qt and terminal-based graphical interfaces)
- `ccrawl>=1.9` (control flow traversal utilities)

Console script entry points map the command-line interface command `amoco` directly to `amoco.ui.app:cli` with the `app` extra enabled `[setup.py:65-67]`.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        NL_Core["Core Package Installation"]
        NL_Extras["Application & GUI Extras"]
        NL_CLI["Command Line Interface"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        S["setup.py"] --> IR["install_requires"]
        S --> ER["extras_require"]
        S --> EP["console_scripts"]
        EP --> CLI["amoco.ui.app:cli"]
        IR --> GR["grandalf>=0.8"]
        IR --> TR["traitlets"]
        ER --> Z3["z3-solver"]
        ER --> QT["PySide6"]
    end

    NL_Core --> S
    NL_Extras --> ER
    NL_CLI --> EP
```
Sources: `setup.py:1-85`, `requirements.txt:1-10`

---

## Documentation Infrastructure (`doc/`)

The documentation is authored in reStructuredText (`.rst`) and compiled using Sphinx. The documentation root is `doc/index.rst`, which defines the top-level navigation tree (`toctree`) covering user guides and API references `[doc/index.rst:44-72]()`.

### Sphinx Configuration (`doc/conf.py`)
The Sphinx configuration file `doc/conf.py` sets up path bindings to the source package, enables built-in and third-party extensions, and handles ReadTheDocs environment detection `[doc/conf.py:15-113]()`:
- **Path Resolution**: Inserts `../amoco` into `sys.path` so `sphinx.ext.autodoc` can inspect live module docstrings `[doc/conf.py:21-21]()`.
- **Extensions**: Configures `sphinx.ext.autodoc`, `sphinx.ext.napoleon` (Google/NumPy docstring parsing), `sphinx.ext.intersphinx`, `sphinx.ext.viewcode`, `sphinx.ext.graphviz`, `sphinx.ext.inheritance_diagram`, and `sphinxcontrib.ansi` `[doc/conf.py:31-40]`.
- **Theme Handling**: Checks the `READTHEDOCS` environment variable (`on_rtd`). If building locally, it loads and applies `sphinx_rtd_theme` `[doc/conf.py:105-113]`.

```mermaid
graph TD
    subgraph Natural_Language_Space_Docs ["Documentation Pipeline"]
        N_Root["Documentation Master File"]
        N_Conf["Sphinx Build Config"]
    end

    subgraph Code_Entity_Space_Docs ["Code Entity Space"]
        IDX["doc/index.rst"] --> TOCC["toctree directives"]
        CONF["doc/conf.py"] --> EXT["sphinx.ext.autodoc"]
        CONF --> THM["sphinx_rtd_theme"]
        EXT --> PKG["amoco package"]
    end

    N_Root --> IDX
    N_Conf --> CONF
```
Sources: `doc/index.rst:1-81`, `doc/conf.py:15-199`

---

## Licensing and Open Source Compliance

`amoco` is distributed under the GNU General Public License v2.0 or later (GPL-2.0-or-later). The full legal text is stored in `LICENSE` at the repository root `[LICENSE:1-133]`. Metadata classifiers in `setup.py` explicitly declare this license compliance for package indexes `[setup.py:38-48]()`, and `README.rst` cites the SPDX identifier `[README.rst:79-85]()`.

Sources: `README.rst:79-85`, `setup.py:31-48`, `LICENSE:1-133`

---

## Repository Ignores and Version Control (`.gitignore`)

To keep the repository clean of compilation artifacts, local caches, and private test payloads, `.gitignore` specifies exclusion rules for version control `[.gitignore:1-12]()`:
- Editor and swap files (`*.swp`, `tags`, `*.pyc`)
- Build and distribution directories (`build/`, `dist/`, `*.egg-info`, `.eggs/`)
- Documentation build outputs (`doc/_build`)
- Test caches and private test samples (`tests/priv`, `tests/.cache`, `.pytest_cache/`)

Sources: `.gitignore:1-13`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/arch/core.py](amoco/arch/core.py)
- [amoco/cas/expressions.py](amoco/cas/expressions.py)
- [amoco/system/core.py](amoco/system/core.py)
- [amoco/ui/render.py](amoco/ui/render.py)
- [amoco/ui/views.py](amoco/ui/views.py)
- [tests/test_arch_x86.py](tests/test_arch_x86.py)

</details>



## Purpose and Scope

This page provides precise technical definitions and code pointers for core `amoco`-specific terms, data structures, classes, and architectural concepts across the framework. It bridges natural language descriptions with their corresponding implementations in the codebase.

Sources: `[amoco/cas/expressions.py:1-12]`, `[amoco/system/core.py:7-15]`, `[amoco/arch/core.py:4-16]()`

---

## 1. Computer Algebra System (CAS) and Expressions

Amoco relies on a symbolic Computer Algebra System (CAS) to represent program states, register contents, and memory values.

*   **`exp`**: The core base class for all symbolic and concrete expressions in amoco, defining attributes like `size`, `sf` (sign flag), and methods for evaluation, substitution, and pretty printing `[amoco/cas/expressions.py:107-123]()`.
*   **`cst`**: Constant expression class representing literal integer values of a specific bit-width `[amoco/cas/expressions.py:50-58]()`.
*   **`slc` (Slicer)**: An expression type representing a bit-slice extraction from another expression (e.g., extracting bits `[7:0]` from a 32-bit register) `[amoco/cas/expressions.py:61-78]()`, `[amoco/cas/expressions.py:227-228]()`.
*   **`vec` (Vector)**: Vector expression type used for SIMD/GPU/multimedia register representations `[amoco/cas/expressions.py:97]()`.
*   **`top`**: Represents an unconstrained, unknown, or top lattice value of a given bit size, returned during abstract evaluation when precise state cannot be determined `[amoco/cas/expressions.py:151-152]()`.
*   **`mapper`**: A mapping object that associates memory locations, registers, or variables with symbolic expressions, tracking program state changes `[amoco/system/core.py:50]()`, `[amoco/system/core.py:74-78]()`.
*   **`fmap` (Functional Map)**: A functional representation mapping instruction effects over machine states (registers and memory) during symbolic execution and static analysis.

```mermaid
graph TD
  subgraph Natural_Language_Space
    A["Base Expression"]
    B["Constant Literal"]
    C["Bit-Slice"]
    D["Vector SIMD"]
    E["Unknown/Top State"]
    F["State Mapper"]
  end
  subgraph Code_Entity_Space
    A -->|"class exp"| AC["amoco/cas/expressions.py:107"]
    B -->|"class cst"| BC["amoco/cas/expressions.py:53"]
    C -->|"slicer / __getitem__"| CC["amoco/cas/expressions.py:227"]
    D -->|"et_vec"| DC["amoco/cas/expressions.py:97"]
    E -->|"top()"| EC["amoco/cas/expressions.py:151"]
    F -->|"class mapper"| FC["amoco/cas/mapper.py"]
  end
```

Sources: `[amoco/cas/expressions.py:50-152]`, `[amoco/cas/expressions.py:227-228]`, `[amoco/system/core.py:50]`, `[amoco/system/core.py:74-78]()`

---

## 2. Architecture and Disassembly

*   **`ispec`**: A function decorator and specification building block used to define instruction decoding patterns, bit-field extraction rules, and operand parsing `[amoco/arch/core.py:11-14]()`.
*   **`ISPECS`**: Collections or lists of compiled instruction specifications evaluated sequentially or via lookup trees by the disassembler to decode raw byte streams.
*   **`uarch` (Microarchitecture)**: A dictionary mapping instruction semantics handlers (`i_*` functions) to instruction mnemonics, defining how each instruction updates the `fmap` or CPU state `[amoco/arch/core.py:53-55]()`, `[amoco/arch/core.py:120-142]()`.
*   **`ModRM`**: The x86 architectural byte field governing memory addressing modes and register operands (`Mod` and `R/M` fields combined with `Reg/Opcode`).
*   **`REX`**: The x86-64 instruction prefix byte used to specify 64-bit operand sizes, extended registers (`r8`-`r15`), and control flags.
*   **`ISPEC directives`**: Declarative syntax rules embedded within architecture definition files to match bit patterns (e.g., `imm`, `reg`, fields).

```mermaid
graph TD
  subgraph Natural_Language_Space
    N1["Instruction Decoder Spec"]
    N2["Microarchitecture Semantics"]
    N3["x86 Addressing Byte"]
    N4["x86-64 Extension Prefix"]
  end
  subgraph Code_Entity_Space
    N1 -->|"ispec decorator"| C1["amoco/arch/core.py:11"]
    N2 -->|"CPU.uarch"| C2["amoco/arch/core.py:53"]
    N3 -->|"ModRM parser"| C3["amoco/arch/x86/"]
    N4 -->|"REX prefix"| C4["amoco/arch/x86/"]
  end
```

Sources: `[amoco/arch/core.py:11-14]`, `[amoco/arch/core.py:53-55]`, `[amoco/arch/core.py:120-142]()`

---

## 3. Memory and System Layer

*   **`MemoryZone`**: Contiguous blocks or segments of virtual memory managed by the memory subsystem, storing raw bytes or symbolic expressions.
*   **`datadiv`**: Data division structures that organize memory zones into logical sections (code, data, BSS, heap, stack).
*   **`CoreExec`**: The foundational task/process base class representing a memory-mapped binary executable program, providing instruction/data fetchers and execution state management `[amoco/system/core.py:28-54]()`.
*   **`EmuData`**: Emulator persistence data structures used to store execution traces, snapshots, and database-backed states (`db.py` ORM).

Sources: `[amoco/system/core.py:28-54]`, `[amoco/system/memory.py:1-18]()`

---

## 4. User Interface and Rendering

*   **`vltable` (Variable Length Table)**: A tabulated data container that utilizes Pygments tokens to structure multi-row, multi-column text representations for terminal and graphical rendering `[amoco/ui/render.py:69-95]()`.
*   **`token`**: A basic render tuple `(TokenType, string)` representing styled lexical units in output streams `[amoco/ui/render.py:16]()`.

Sources: `[amoco/ui/render.py:16]`, `[amoco/ui/render.py:69-95]()`

---

## 5. Static Analysis and Disassembly Strategies

*   **`lsweep` (Linear Sweep)**: A disassembly strategy that decodes instructions sequentially from a starting address to an ending address without following control-flow branches.
*   **`fforward` (Forward Recursive Descent)**: A control-flow-aware disassembly strategy that recursively follows taken and fall-through branches from discovered basic blocks.
*   **`lbackward` (Backward Analysis)**: A solver-assisted backward slicing or analysis strategy used to resolve indirect jumps and complex control-flow targets.

Sources: `[amoco/sa/]`, `[amoco/cfg.py]()`