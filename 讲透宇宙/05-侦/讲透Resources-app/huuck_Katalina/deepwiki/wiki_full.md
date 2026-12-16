# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [vm.py](vm.py)

</details>



Katalina is a Python-based Dalvik bytecode emulator designed specifically for Android malware analysis [README.md:1-2](). Operating similarly to Unicorn for native code, Katalina provides a controlled environment to execute Android application bytecode (.dex) instruction by instruction [README.md:2](). It parses DEX file structures, manages register allocations and memory states, simulates Java/Android API calls, and supports executing specific application entrypoints or individual functions.

## System Architecture Map

Katalina's architecture centers around the `VM` class, which coordinates bytecode loading, DEX structure parsing, memory management, and instruction execution loops. The system integrates several core subsystems to parse `.dex` files, maintain call stacks, evaluate instructions, and mock native Java/Android library behaviors.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Virtual Machine Core"] --> B["DEX Parser"]
        A --> C["Instruction Pipeline"]
        A --> D["API Mocking Layer"]
        A --> E["CLI & Entrypoint Runner"]
    end
    subgraph "Code Entity Space"
        VM_Class["VM (vm.py)"] --> Dex_Class["Dex (dex.py)"]
        VM_Class --> Method_Class["Method (instructions.py)"]
        VM_Class --> Mock_Func["try_to_mock_method (mocks.py)"]
        Main_Script["main (main.py)"] --> VM_Class
    end
    A -.-> VM_Class
    B -.-> Dex_Class
    C -.-> Method_Class
    D -.-> Mock_Func
    E -.-> Main_Script
```
Sources: [vm.py:20-38](), [main.py:131-167]()

## Sub-Components and Navigation

For detailed documentation on specific subsystems, refer to the respective child pages:

* **Getting Started**: Covers installation requirements (Python >=3.10, `requirements.txt`), execution commands like `python3 main.py -xe classes.dex`, Windows/WSL caveats, and known framework limitations [README.md:1-33](). For details, see [Getting Started](#1.1).
* **CLI and Execution Entrypoints**: Details command-line flags (`-xe`, `-xm`, `-x`, `-dl`, `-j`), Android lifecycle entrypoint categories (`onCreate`, `onStart`, etc.), execution timeouts via `SIGALRM`, and denylist filtering [main.py:1-182](). For details, see [CLI and Execution Entrypoints](#1.2).

## High-Level Execution Flow

When an execution entrypoint or method is triggered via the command line interface, `main.py` instantiates the `VM` class [main.py:174](). The virtual machine loads the DEX container, builds method metadata dictionaries [vm.py:29](), initializes memory [vm.py:36](), and begins stepping through bytecode instructions via `call_method_at_offset` or `call_method_by_id` [vm.py:78,148]().

```mermaid
sequenceDiagram
    participant CLI as "main (main.py)"
    participant VM as "VM (vm.py)"
    participant Method as "Method (instructions.py)"
    participant Mem as "Memory (vm.py)"

    CLI->>VM: VM(dex_file_path, deny_list)
    VM->>VM: build_method_id_to_method_data_dict()
    CLI->>VM: call_method_by_id(method_id, args)
    VM->>Method: load_bytecode()
    loop Instruction Execution
        VM->>Method: current_instruction.execute(memory, registers)
        alt External API Call
            VM->>VM: try_to_mock_method()
        end
    end
    VM-->>CLI: return memory.last_return
```
Sources: [vm.py:20-146](), [main.py:117-174]()

Sources: [vm.py:20-146](), [main.py:1-182](), [README.md:1-33]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope
This page covers the initial setup, dependency management, execution workflows, platform-specific caveats, and operational limitations of Katalina. Katalina is a Dalvik bytecode emulator designed for Android malware analysis, executing bytecode instruction-by-instruction [README.md:1-2](). 

---

## 1. System Requirements and Installation

Katalina requires **Python >= 3.10** [README.md:2](). All external Python packages are specified in `requirements.txt` [requirements.txt:1-4]() and include binary parsers, crypto primitives, and utility iterators.

To set up the environment, clone the repository and install dependencies via `pip`:

```bash
pip install -r requirements.txt
```

### Dependencies Catalog
The runtime relies on the following core libraries:
* `kaitaistruct==0.10`: Used for parsing structured binary formats like DEX files via Kaitai Struct runtimes [requirements.txt:1]().
* `pycryptodome==3.18.0`: Provides cryptographic primitives utilized in API mocking (e.g., AES decryption) [requirements.txt:2]().
* `more-itertools==8.10.0`: Supplies advanced iteration tools for instruction streams and register tracking [requirements.txt:3]().
* `typing_extensions==4.5.0`: Backports typing features for Python 3.10 compatibility [requirements.txt:4]().

```mermaid
graph TD
    sub:Environment["Environment Setup"]
    sub:Environment -->|Requires| Py["Python >= 3.10 [README.md:2]"]
    Py -->|Installs| Req["requirements.txt [requirements.txt:1-5]"]
    Req -->|Includes| KS["kaitaistruct==0.10 [requirements.txt:1]"]
    Req -->|Includes| Crypto["pycryptodome==3.18.0 [requirements.txt:2]"]
    Req -->|Includes| MoreIt["more-itertools==8.10.0 [requirements.txt:3]"]
    Req -->|Includes| TypeExt["typing_extensions==4.5.0 [requirements.txt:4]"]
```
*Sources: [README.md:2](), [requirements.txt:1-4]()*

---

## 2. Running the Emulator

The primary entrypoint for emulation is `main.py`. To execute a target Dalvik Executable (`.dex`) file using the emulation flag (`-xe`), run:

```bash
python3 main.py -xe classes.dex
```

This command invokes the CLI argument parser, loads the DEX structure, initializes the virtual machine core, and begins stepping through bytecode instructions starting from the configured entrypoint.

```mermaid
graph LR
    User(["User Command"]) -->|Runs| CLI["python3 main.py -xe classes.dex [README.md:10]"]
    CLI -->|Parses| VM["VM Core Initialization"]
    VM -->|Executes| Dex["classes.dex Execution [README.md:10]"]
```
*Sources: [README.md:8-10]()*

---

## 3. Platform Caveats and WSL Requirements

Katalina relies on Unix-specific mechanisms (such as `SIGALRM`-based timeouts) for execution control and watchdog timers. Consequently, **native Windows support is broken** [README.md:33](). 

* **Recommendation**: Windows users must run Katalina inside the **Windows Subsystem for Linux (WSL)** to ensure signal handlers and timeout mechanisms execute properly without crashing [README.md:33]().

*Sources: [README.md:30-33]()*

---

## 4. Known Limitations and Feature Support

Because Dalvik emulation involves complex runtime states, Java class hierarchies, and native API surface areas, Katalina's support matrix is categorized into fully functional, partially functional, and broken features.

| Category | Status | Supported Features / Components |
| :--- | :--- | :--- |
| **Fully Working** | Stable [README.md:18-23]() | Most Dalvik instructions, same-class method invocations, static fields/methods, `String` APIs, `Base64` APIs |
| **Partially Working** | Experimental [README.md:25-28]() | Iterator APIs, Arrays APIs, cross-class non-static method invocations and field resolution |
| **Broken / Unsupported** | Unimplemented [README.md:30-32]() | MultiDex applications, File/Network I/O operations |

```mermaid
graph TD
    sub:Engine["Emulation Scope"] --> Full["Fully Working [README.md:18-23]"]
    sub:Engine --> Partial["Partially Working [README.md:25-28]"]
    sub:Engine --> Broken["Broken / Unsupported [README.md:30-32]"]

    Full --> Instr["Most Instructions [README.md:19]"]
    Full --> SameClass["Same-Class Invocations [README.md:20]"]
    Full --> Static["Static Fields & Methods [README.md:21]"]
    Full --> StrBase64["String & Base64 APIs [README.md:22-23]"]

    Partial --> Iter["Iterator APIs [README.md:26]"]
    Partial --> Arrays["Arrays APIs [README.md:27]"]
    Partial --> CrossClass["Cross-Class Non-Static [README.md:28]"]

    Broken --> MultiDex["MultiDex [README.md:31]"]
    Broken --> IO["I/O Subsystem [README.md:32]"]
```
*Sources: [README.md:18-32]()*

---

# Page: CLI and Execution Entrypoints

# CLI and Execution Entrypoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [utils.py](utils.py)

</details>



This page documents the command-line interface (CLI) implementation, argument parsing flags, Android lifecycle entrypoint discovery, execution timeout enforcement via `SIGALRM`, and method denylisting mechanisms in Katalina.

---

## 1. CLI Argument Parsing and Initialization

The command-line interface is driven by Python's standard `argparse` library within `main.py`. It accepts a positional DEX file path and a set of operational flags governing execution strategy, logging format, and filtering [main.py:131-164]().

The available flags are:
- `-v`, `--verbose`: Enables verbose diagnostic logging [main.py:133-135]().
- `-xe`, `--entrypoints`: Executes predefined Android lifecycle entry points [main.py:136-138]().
- `-xm`, `--match`: Executes functions matching a specified name pattern [main.py:140-143]().
- `-x`, `--execute`: Executes a specific function provided via its fully qualified name (FQCN) alongside string parameters [main.py:145-150]().
- `-dl`, `--denylist`: Specifies a comma-separated list of substrings to filter out methods from execution [main.py:152-157]().
- `-j`, `--json`: Replaces standard log handlers with `JsonFormatter` to output structured JSON records [main.py:159-161]().

If no DEX file is provided, the parser outputs the help menu and exits [main.py:165-168](). Otherwise, `VM` is initialized with the target DEX file and parsed denylist tokens [main.py:169-174]().

```mermaid
graph TD
    A["CLIInvocation"] --> B["main.py:main"]
    B --> C["argparse:parse_args"]
    C --> D["VM:__init__"]
    C --> E["JsonFormatter"]
    C --> F["deny_list"]
```

Sources: `main.py:131-182`

---

## 2. Android Lifecycle Entrypoints and Execution Modes

When the `-xe` flag or equivalent entrypoint trigger is invoked, `main.py` uses `call_entrypoints(vm: VM)` to discover and execute common Android component callback methods [main.py:117-130](). 

The entrypoints are categorized into functional groups:
- **Activities**: `onCreate`, `onStart`, `onRestart`, `onResume`, `onPause`, `onStop`, `onDestroy`, `onRestoreInstanceState` [main.py:118]()
- **Services**: `onServiceConnected`, `onStartCommand`, `onBind`, `onAccessibilityEvent`, `onCreateInputMethod`, `onGesture`, `onInterrupt`, `onSystemActionsChanged` [main.py:119]()
- **Receivers**: `onReceive` [main.py:120]()
- **Threads / Jobs**: `returnResult`, `onStartJob`, `onStopJob` [main.py:121]()
- **Application Loading**: `attachBaseContext` [main.py:122]()
- **UI Interactions**: `onActionItemClicked`, `onCheckboxClicked`, `onCheckedChanged`, `onClick`, `onCreateActionMode`, `onCreateContextMenu`, `onCreateDialog`, `onCreateOptionsMenu`, `onContextItemSelected`, `onDestroyActionMode`, `onItemCheckedStateChanged`, `onLongClick`, `onMenuItemClick`, `onOptionsItemSelected`, `onPrepareActionMode`, `onRadioButtonClicked`, `onTimeSet` [main.py:123]()
- **Network / Loading**: `loadUrl` [main.py:124]()

These lists are chained via `itertools.chain` [main.py:126]() and passed into `call_methods_by_name` with `do_branching: False` execution flags to limit path explosion during automated analysis [main.py:128-129]().

```mermaid
graph TD
    A["call_entrypoints"] --> B["itertools.chain"]
    B --> C["activities"]
    B --> D["services"]
    B --> E["receivers"]
    B --> F["ui"]
    C --> G["call_methods_by_name"]
    D --> G
    E --> G
    F --> G
    G --> H["vm:call_method_by_id"]
```

Sources: `main.py:117-130`

---

## 3. Timeouts and Signal Handling (`SIGALRM`)

To prevent emulator lockups or infinite loops during untrusted Dalvik bytecode execution, `main.py` implements a context manager `time_limit(seconds: int)` [main.py:24-35](). 

The mechanism relies on POSIX signals:
1. `signal.signal` registers a handler for `signal.SIGALRM` that raises `TimeoutException` [main.py:26-29]().
2. `signal.alarm(seconds)` schedules the alarm [main.py:30]().
3. Upon timeout, the `TimeoutException` is caught by caller functions (e.g., `call_methods_by_name`), triggering a call stack dump via `vm.print_call_stack()` and logging a warning [main.py:41-48]().
4. The `finally` block ensures the alarm is cleared using `signal.alarm(0)` [main.py:33-34]().

```mermaid
graph TD
    A["time_limit:contextmanager"] --> B["signal.signal:SIGALRM"]
    B --> C["signal.alarm:seconds"]
    C --> D["YieldExecution"]
    D --> E["TimeoutException"]
    D --> F["SuccessfulCompletion"]
    E --> G["vm:print_call_stack"]
    F --> H["signal.alarm:0"]
    G --> H
```

Sources: `main.py:21-52`, `main.py:110-115`

---

## 4. Denylist Filtering Mechanism

The denylist mechanism allows users to skip execution of specific packages, libraries, or class paths. 

When passed via `--denylist` (or `-dl`), the argument string is split into a list of tokens (`deny_list`) [main.py:169-171]() and supplied directly to the `VM` constructor [main.py:174](). During bytecode parsing or method resolution, the VM checks method fully qualified class names against this list to discard matching methods before scheduling them for interpretation.

Sources: `main.py:152-157`, `main.py:169-174`

---

# Page: Emulation Engine

# Emulation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instructions.py](instructions.py)
- [vm.py](vm.py)

</details>



## Purpose and Scope

The Emulation Engine forms the core runtime environment of Katalina, responsible for interpreting Dalvik bytecode (`.dex`), managing execution state, maintaining the call stack, dispatching instructions, and interfacing with memory and native API mocks. This page provides a high-level architectural overview of the VM core and its instruction pipeline. 

For granular technical details regarding method header parsing, register allocation, static/instance fields, and the complete catalog of instruction subclasses and opcode handlers, refer to the respective child pages:
- [VM, Methods and Memory](#2.1)
- [Instruction Set Implementation](#2.2)

---

## VM Core and Execution Architecture

The emulation lifecycle is anchored by the `VM` class defined in `vm.py`, which loads DEX files using `Dex.from_file()`, indexes methods via `build_method_id_to_method_data_dict()`, and initializes execution memory (`Memory`) `[vm.py:20-38]()`. 

The core execution loop is driven by `VM.call_method_at_offset()` and `VM.call_method_by_id()` `[vm.py:78-148]()`. It iterates through loaded instructions, checks branching logic (`do_branching`), handles external method invocations, and bridges unresolved methods to the mocking subsystem (`try_to_mock_method`) `[vm.py:98-114]()`.

```mermaid
graph TD
    A["VM.__init__"] --> B["Dex.from_file"]
    A --> C["VM.build_method_id_to_method_data_dict"]
    A --> D["Memory.__init__"]
    E["VM.call_method_at_offset"] --> F["Method.load_bytecode"]
    F --> G["Instruction.execute"]
    G --> H{"InstructionReturn.is_external_call"}
    H -- "Yes" --> I["try_to_mock_method"]
    H -- "No" --> J["VM.call_method_by_id"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: Natural Language Space to Code Entity Space bridging the high-level VM execution flow with classes and methods in `vm.py` and `instructions.py`.*

Sources: `[vm.py:20-38]()`, `[vm.py:78-148]()`, `[vm.py:98-114]()`

---

## Instruction Pipeline

Dalvik bytecode instructions are modeled by subclasses of the `Instruction` base class in `instructions.py`. Each instruction follows a strict lifecycle comprising three phases:
1. **Fetch**: Inspects the opcode and determines format masks (`self.fmt`) and prefixes/suffixes (`[instructions.py:28-90]()`).
2. **Decode**: Reads arguments from the byte stream (`fd`) using format decoding helpers like `decode_args_by_format()` (`[instructions.py:35-84]()`).
3. **Execute**: Performs the operation on memory or VM registers (`v`), returning an `InstructionReturn` object containing the next program counter (`pc`) or call target metadata (`[instructions.py:14-101]()`).

```mermaid
graph LR
    A["Instruction"] --> B["Instruction.fetch"]
    B --> C["Instruction.decode"]
    C --> D["Instruction.execute"]
    D --> E["InstructionReturn"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Instruction pipeline execution stages mapped to methods within `instructions.py`.*

Sources: `[instructions.py:14-101]()`

---

## Sub-Topics and Child Navigation

The emulation engine logic is further subdivided into specialized domains covered by child pages:

### 2.1 VM, Methods and Memory
* **VM Class & Call Stack**: Management of `self.call_stack`, program counter `self.pc`, and method invocation frames `[vm.py:20-148]()`.
* **Method Header Parsing**: Loading bytecode streams and allocating Dalvik registers (`v`).
* **Memory Model**: Static and instance field storage, object allocation, and heap management via `Memory`.
* For details, see [VM, Methods and Memory](#2.1).

Sources: `[vm.py:20-148]()`

### 2.2 Instruction Set Implementation
* **Instruction Lifecycle**: Detailed breakdown of fetch, decode, and execute phases across instruction format masks.
* **Control Flow and Branching**: Handling of `goto`, `if`, `switch`, `return`, and `throw` alongside `do_branching` flags.
* **Arithmetic & ALU**: Binary and unary operations, bit helpers (`helpers.py`), two's complement, and 32/64-bit register handling.
* **Fields, Arrays & Objects**: `sget`, `sput`, field operations (`IOp`), array manipulation (`ArrayOp`), `instance-of`, and `check-cast`.
* For details, see [Instruction Set Implementation](#2.2).

Sources: `[instructions.py:1-1264]()`

---

# Page: VM, Methods and Memory

# VM, Methods and Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vm.py](vm.py)

</details>



## Purpose and Scope

This section covers the core virtualization engine of Katalina, focusing on the `VM` class, method invocation mechanisms (`call_method_at_offset` and `call_method_by_id`), call stack management, method parsing and register allocation, and the memory subsystem handling static and instance fields.

Sources: [vm.py:1-154]()

---

## VM Class and Initialization

The `VM` class serves as the central orchestrator for emulating Dalvik bytecode. When instantiated with a path to a `.dex` file and an optional denylist, it initializes the DEX parser, builds method index correlations, sets up the binary stream reader, and initializes the `Memory` subsystem.

Key attributes and operations initialized in `VM.__init__`:
- `self.dex`: Parsed DEX structure via `Dex.from_file(dex_file_path)` [vm.py:23]().
- `self.method_data`: Dictionary mapping method indices to virtual/direct methods [vm.py:27,29]().
- `self.call_stack`: Tracking list for active method calls [vm.py:28]().
- `self.memory`: Instance of `Memory` initialized with the DEX object and binary file descriptor [vm.py:36]().
- `self.method_denylist`: Denylist of method signatures to skip during execution [vm.py:37]().

```mermaid
graph TD
    A["User Entrypoint"] --> B["VM.__init__(dex_file_path, deny_list)"]
    B --> C["Dex.from_file(dex_file_path)"]
    B --> D["VM.build_method_id_to_method_data_dict()"]
    B --> E["Memory(self.dex, self.fd)"]
    
    subgraph "Code Entities in vm.py"
    B
    D
    end

    Sources: [vm.py:20-38]()
```

Sources: [vm.py:20-38]()

---

## Method Resolution and Invocation (`call_method_at_offset` / `call_method_by_id`)

Execution flow is driven by fetching instructions, evaluating opcodes, and managing control flow changes. The `VM` provides two primary methods for entering and executing bytecode: `call_method_at_offset` and `call_method_by_id`.

### `call_method_at_offset`
This function seeks to the specified method offset, loads the method's bytecode, places any provided `method_args` into the tail of the register array `method.v` (growing downwards), and executes instructions in a loop until a return opcode (`0x0e`-`0x11`) or throw (`0x27`) is encountered [vm.py:78-146]().

During the execution loop:
1. It inspects whether the current instruction triggers an external call (`instruction_return.is_external_call`) [vm.py:101]().
2. If external, it checks if the method exists in `self.method_data`. If not found, it attempts native translation via `try_to_mock_method` [vm.py:108-113]().
3. If found locally, it checks the call stack limit (max 16 frames) and whether the method is denylisted before invoking `call_method_by_id` [vm.py:117-126]().

### `call_method_by_id`
Responsible for invoking methods by their DEX method index. Before execution, it ensures that any static initializer (`<clinit>`) for the target class has been executed [vm.py:148-154]().

```mermaid
graph TD
    VMCall["VM.call_method_at_offset"] --> Load["Method load_bytecode"]
    Load --> Loop["Instruction Execution Loop"]
    Loop --> CheckExternal{"is_external_call?"}
    CheckExternal -- Yes --> MockOrInvoke{"Method in method_data?"}
    MockOrInvoke -- No --> Mock["try_to_mock_method"]
    MockOrInvoke -- Yes --> InvokeId["VM.call_method_by_id"]
    CheckExternal -- No --> NextInstr["Advance PC / Branching"]
    
    Sources: [vm.py:78-154]()
```

Sources: [vm.py:78-154]()

---

## Call Stack and Execution Flow

Katalina maintains a call stack (`self.call_stack`) to track active execution contexts and formats fully qualified function names (`fqfn`) via `get_fqfn` [vm.py:28,70-71](). 

- **Call Stack Limits**: To prevent infinite recursion or stack exhaustion during emulation, call depth is capped at `16` frames [vm.py:117]().
- **Denylisting**: Methods whose fully qualified names match entries in `self.method_denylist` are skipped, returning `None` to the caller [vm.py:118-122]().
- **Logging**: `print_call_stack` formats and logs the active call hierarchy when debug logging is enabled [vm.py:63-69]().

Sources: [vm.py:28,63-71,117-126]()

---

## Method Header Parsing and Register Allocation

Methods in Katalina are represented by the `Method` class, instantiated with a binary stream, DEX reference, and execution flags [vm.py:74,80](). 

- **Register Allocation (`method.v`)**: Each method allocates a register array (`method.v`) used to hold local variables, parameters, and intermediate computation results.
- **Parameter Placement**: When invoking a method with arguments (`method_args`), the parameters are automatically placed into the tail registers of the callee (`method.v[-len(method_args):]`), accommodating Dalvik's convention where parameters occupy the highest-numbered registers of the frame [vm.py:85-86]().

Sources: [vm.py:74-86]()

---

## Memory Management (Static and Instance Fields)

The memory subsystem is managed by the `Memory` class, instantiated within the `VM` initialization phase [vm.py:36]() using the parsed `Dex` structure and the binary file stream `self.fd`.

- **Static Fields**: Managed across class boundaries, interacting with static initializers (`<clinit>`) tracked in `self.static_inits` [vm.py:25,151]().
- **Instance Fields**: Allocated and read/written during object instantiation and field operation instructions (such as `SGet`, `SPut`, and instance field instructions).

Sources: [vm.py:25,36,151]()

---

# Page: Instruction Set Implementation

# Instruction Set Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instructions.py](instructions.py)

</details>



## Purpose and Scope

This page outlines the instruction set architecture within the Katalina Dalvik bytecode emulator. It describes the lifecycle of instructions via the `Instruction` base class, how format masks and argument decoding function, and provides a high-level catalog of opcode subclasses [instructions.py:20-235](). 

As a parent page, this document delegates deep technical details to three specialized child pages:
- Control Flow and Branching: For details, see [Control Flow and Branching](#2.2.1) (covers `Goto`, `If`/`IfZ`, `Switch`, `Return`, `Throw`, and `do_branching` flags).
- Arithmetic, ALU and Bit Helpers: For details, see [Arithmetic, ALU and Bit Helpers](#2.2.2) (covers `BinOp`, `BinOp2Addr`, `BinOpLit`, `UnOp`, `Cmp`, and bitwise/arithmetic helpers).
- Fields, Arrays and Object Instructions: For details, see [Fields, Arrays and Object Instructions](#2.2.3) (covers `SGet`, `SPut`, `IOp`, `ArrayOp`, `NewInstance`, `CheckCast`, `InstanceOf`, and `Memory` interactions).

---

## 1. Instruction Base Class and Pipeline Lifecycle

The core abstraction for all Dalvik instructions in Katalina is the `Instruction` base class defined in `instructions.py` [instructions.py:20-101](). Every instruction implementation goes through a distinct three-phase lifecycle: `fetch()`, `decode()`, and `execute()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Fetch Phase"] --> B["Decode Phase"]
        B --> C["Execute Phase"]
    end
    subgraph "Code Entity Space"
        D["Instruction.fetch()"] --> E["Instruction.decode()"]
        E --> F["Instruction.execute()"]
        F --> G["InstructionReturn"]
    end
    A --> D
    B --> E
    C --> F
```
*Diagram 1: Instruction execution pipeline mapping conceptual phases to code methods.*

- **Fetch (`fetch`)**: Populates instruction metadata, configures the format mask (`self.fmt`), and identifies instruction prefixes or suffixes based on the bytecode opcode [instructions.py:88-89]().
- **Decode (`decode`)**: Consumes bytes from the file descriptor stream (`fd`), tracks the instruction memory address via `fd.tell()`, and decodes operands using `self.decode_args(fd)` [instructions.py:91-92]().
- **Execute (`execute`)**: Evaluates the instruction logic against the virtual register file (`v`) and `memory` state, computes the next program counter (`new_pc`), and returns an `InstructionReturn` object [instructions.py:14-19, 94-100]().

Sources: `instructions.py:20-101`

---

## 2. Format Masks and Argument Decoding

Dalvik instructions use packed bit formats (nibbles) to encode registers and immediate values. The `Instruction` base class provides `decode_args_by_format(fmt, fd)` to parse these bit layouts dynamically [instructions.py:35-80]().

- **Format Parsing**: The format integer (`fmt`) is processed nibble by nibble (`t = fmt & 0xF`) to determine argument lengths and signedness (`signed: t >= 0xA`) [instructions.py:39-46]().
- **Bit Manipulation**: Single-nibble arguments are unpacked and adjusted using two's complement helpers when signed [instructions.py:60-73](). Larger byte-aligned operands are read and similarly converted via `twos_complement` [instructions.py:74-79]().
- **Subclass Implementations**: Basic data movement and constant loading instructions like `Move`, `MoveResult`, `Return`, `Nop`, and `Const` inherit these mechanisms to ingest their respective operands [instructions.py:108-235]().

Sources: `instructions.py:35-235`

---

## 3. Opcode Subclass Catalog Overview

Katalina implements a broad catalog of opcode handlers derived from `Instruction`. These span simple moves, register returns, control flow operations, ALU computations, and object/field interactions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        I["Instruction Base"] --> M["Data Movement"]
        I --> CF["Control Flow"]
        I --> ALU["Arithmetic & ALU"]
        I --> OBJ["Objects & Fields"]
    end
    subgraph "Code Entity Space"
        base["Instruction"] --> mov["Move / MoveResult"]
        base --> ret["Return"]
        base --> cflow["Goto / If / Switch"]
        base --> arith["BinOp / UnOp / Cmp"]
        base --> mem["SGet / SPut / NewInstance"]
    end
    M --> mov
    M --> ret
    CF --> cflow
    ALU --> arith
    OBJ --> mem
```
*Diagram 2: Opcode subclass catalog hierarchy.*

### Categorized Subclasses
- **Movement & Constants**: `Move` [instructions.py:108-143](), `MoveResult` [instructions.py:145-175](), and `Const` handle register-to-register copies and constant loading.
- **Return Operations**: `Return` [instructions.py:178-206]() handles method termination and return values (including wide registers).
- **Control Flow**: Delegated to child page [Control Flow and Branching](#2.2.1).
- **Arithmetic & Logic**: Delegated to child page [Arithmetic, ALU and Bit Helpers](#2.2.2).
- **Objects, Arrays & Fields**: Delegated to child page [Fields, Arrays and Object Instructions](#2.2.3).

Sources: `instructions.py:108-235`

---

# Page: Control Flow and Branching

# Control Flow and Branching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instructions.py](instructions.py)
- [vm.py](vm.py)

</details>



## Purpose and Scope
This page details the implementation of control flow, branching, conditional jumps, switches, returns, and exception throwing within the Katalina emulator. It covers how the Virtual Machine (`VM`) coordinates the program counter (`PC`), how the `do_branching` configuration flag alters instruction sequencing, and how individual control flow instruction classes execute.

---

## 1. VM Dispatch Loop and Branching Mechanics
The heart of control flow execution resides in `VM.call_method_at_offset()`, which steps through method instructions sequentially or non-sequentially based on instruction opcodes and branch evaluation [vm.py:78-146](). 

When an instruction is evaluated, the loop checks whether the opcode falls within the unconditional/conditional jump range (`0x28` to `0x3d`) [vm.py:97-98](). If `method.do_branching` is enabled or if the instruction is outside the standard jump block, `current_instruction.execute()` is invoked to determine the target PC [vm.py:98-100](). Otherwise, the VM skips standard evaluation for branch instructions, incrementing the PC linearly by 2 bytes per instruction slot until a valid instruction address is resolved [vm.py:133-138]().

```mermaid
graph TD
    A[""VM.call_method_at_offset""] --> B["Fetch current_instruction"]
    B --> C{"Is Return or Throw?"}
    C -- "Yes" --> D["Execute Terminal Instruction"]
    C -- "No" --> E{"Is Opcode in Jump Range 0x28-0x3d?"}
    E -- "No" --> F["Execute Instruction Normally"]
    E -- "Yes" --> G{"Is method.do_branching True?"}
    G -- "Yes" --> F
    G -- "No" --> H["Linear PC Increment (PC += 2)"]
    F --> I["Update self.pc from InstructionReturn"]
    H --> I
    I --> B
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for `VM` instruction dispatch and branching logic.*

Sources: `vm.py:78-146`

---

## 2. Return and Method Exit Instructions
Method completion and value return are handled by the `Return` instruction class (opcodes `0x0e` through `0x11`) [instructions.py:178-206](). 

- **Void Return (`0x0e`)**: Performs no data transfer [instructions.py:199-200]().
- **Single-Word Return (`0x0f`, `0x11`)**: Stores the value of register `v[self.vA]` into `memory.last_return` [instructions.py:203-204]().
- **Wide Return (`0x10`)**: Stores a tuple containing `v[self.vA]` and `v[self.vA + 1]` into `memory.last_return` to accommodate 64-bit values [instructions.py:201-202]().

Return execution terminates the method emulation loop because the opcode range (`0x0e` to `0x11`) and throw opcode (`0x27`) satisfy the loop termination condition [vm.py:91]().

Sources: `vm.py:78-146`, `instructions.py:178-206`

---

## 3. Unconditional and Conditional Branching (`Goto`, `If`, `IfZ`)
Dalvik bytecode provides several families of branching instructions, categorized by their opcode ranges in `vm.py`:

| Opcode Range | Category | Description |
| :--- | :--- | :--- |
| `0x28` - `0x2a` | `GOTO` | Unconditional jumps (`goto`, `goto/16`, `goto/32`) |
| `0x2b` - `0x31` | `SWITCH` | Packed and sparse switch-case jumps |
| `0x32` - `0x37` | `IF-TEST` | Comparative conditional branches (`if-eq`, `if-ne`, `if-lt`, etc.) |
| `0x38` - `0x3d` | `IF-TESTZ` | Zero-comparative conditional branches (`if-eqz`, `if-nez`, etc.) |

When `method.do_branching` is active, conditional and unconditional jump instructions compute target offsets relative to their instruction address and return an `InstructionReturn` object containing the new PC [vm.py:98-130]().

```mermaid
graph TD
    A[""Instruction.execute""] --> B{"Opcode type"}
    B -- "Goto / Jmp-if / Jmp-ifZ" --> C["Calculate Target Offset"]
    C --> D["Return InstructionReturn(new_pc)"]
    B -- "Switch" --> E["Lookup Table / Target Offset"]
    E --> D
    B -- "Return" --> F["Set memory.last_return"]
    F --> D
    D --> G[""VM.call_method_at_offset" updates self.pc"]
```
*Diagram 2: Control flow instruction execution flow and `InstructionReturn` propagation.*

Sources: `vm.py:78-146`, `instructions.py:94-101`

---

## 4. Switch Dispatch
Switch-case branching (`0x2b` for packed-switch and `0x2c` for sparse-switch) reads payload data embedded immediately after or referenced by the switch instruction [vm.py:97](). The switch execution logic evaluates the value in the source register against the switch payload table, computes the target branch offset, and returns the corresponding instruction address via `InstructionReturn` [instructions.py:94-101]().

Sources: `vm.py:78-146`, `instructions.py:94-101`

---

# Page: Arithmetic, ALU and Bit Helpers

# Arithmetic, ALU and Bit Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [helpers.py](helpers.py)
- [instructions.py](instructions.py)

</details>



## Purpose and Scope
This page documents the arithmetic, logical, and bit-manipulation subsystems of Katalina, which correspond to section 2.2.2 of the wiki table of contents. It details how Dalvik binary operations (`BinOp`, `BinOp2Addr`, `BinOpLit`), unary operations (`UnOp`), and comparison operations (`Cmp`) are implemented, and dives into the shared helper functions defined in `helpers.py` (`alu_op`, two's complement arithmetic, logical shifts, and 32/64-bit handling).

---

## 1. Bit Manipulation and Helper Functions (`helpers.py`)

The core arithmetic and bitwise capabilities of the Katalina virtual machine are implemented as standalone functions in `helpers.py`. These functions handle conversion between raw byte streams and integers, sign extension using two's complement, bit shifts, and the central Arithmetic Logic Unit (`alu_op`).

### Key Functions
- `b2i(raw_bytes)`: Converts raw `bytes` into a little-endian integer [helpers.py:1-2]().
- `twos_complement(number, num_bytes)`: Computes the signed value of an integer given its byte-width [helpers.py:17-21](). If the most significant bit is set, it subtracts `1 << (num_bytes * 8)`.
- `logical_rshift(signed_integer, places, num_bits)` / `logical_lshift(...)`: Performs logical shifts by wrapping signed integers into unsigned values modulo `1 << num_bits` [helpers.py:28-34]().
- `alu_op(op, operand, b, c)`: Executes arithmetic and bitwise operations based on opcode and operand size selectors [helpers.py:38-111]().

Sources: [helpers.py:1-112]()

---

## 2. The Central ALU (`alu_op`)

The `alu_op` function acts as the ALU for the virtual machine, processing operations such as addition, subtraction, multiplication, division, modulo, bitwise AND/OR/XOR, and left/right/unsigned-right shifts.

```
+-------------------------------------------------------+
|                alu_op(op, operand, b, c)              |
+-------------------------------------------------------+
                           |
       +-------------------+-------------------+
       | (op selector)                         | (operand selector)
       v                                       v
+---------------+                      +---------------+
| 0x0: Add      |                      | 0x0: 32-bit   |
| 0x1: Sub      |                      |      (mask 32)|
| 0x2: Mul      |                      +---------------+
| 0x3: Div      |                      | 0x1: 64-bit   |
| 0x4: Rem      |                      |      (mask 64)|
| 0x5: And      |                      +---------------+
| 0x6: Or       |
| 0x7: Xor      |
| 0x8: Shl      |
| 0x9: Shr      |
| 0xa: UShr     |
+---------------+
```

### ALU Operation Logic
- **Arithmetic (`0x0` to `0x4`)**: Performs standard Python arithmetic on operands `b` and `c`. Division (`0x3`) wraps `ZeroDivisionError` to return `0` [helpers.py:58-61]().
- **Bitwise (`0x5` to `0x7`)**: Executes bitwise AND (`&`), OR (`|`), and XOR (`^`) [helpers.py:65-69]().
- **Shifts (`0x8`, `0x9`, `0xa`)**: Handles left shift, signed right shift, and unsigned right shift (`>>>`). It supports both 32-bit and 64-bit widths based on the `operand` parameter (where `operand == 0x1` signifies 64-bit/wide operations) [helpers.py:70-96]().
- **Sign Wrapping (`operand` matching)**: 
  - For `0x0` (32-bit), results are masked to 32 bits (`0xFFFFFFFF`) and sign-extended if they exceed `0x7FFFFFFF` [helpers.py:98-102]().
  - For `0x1` (64-bit), results are masked to 64 bits and sign-extended if they exceed `0x7FFFFFFFFFFFFFFF` [helpers.py:103-107]().

Sources: [helpers.py:38-112]()

---

## 3. Instruction Set Mapping for Arithmetic & ALU

Instructions in `instructions.py` utilize `alu_op` and helper decoding routines to process bytecode instructions.

```
+-------------------------------------------------------+
|                    Instruction                        |
|       (decode_args / decode_args_by_format)           |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|                 BinOp / BinOp2Addr                    |
|                (Executes via alu_op)                  |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|                        helpers                        |
|             (alu_op, twos_complement, etc.)           |
+-------------------------------------------------------+
```

### Data Flow for Argument Decoding
When arithmetic instructions are decoded, `Instruction.decode_args_by_format` reads nibbles and bytes from the file descriptor `fd`, applying `twos_complement` where signed values are specified by the instruction format mask [instructions.py:35-80]().

Sources: [instructions.py:35-101](), [helpers.py:1-112]()

---

## 4. Code Entity Association

| System Concept | Code Entity | File Path |
|---|---|---|
| Central ALU Dispatcher | `alu_op()` | `helpers.py:38` [helpers.py:38-38]() |
| Two's Complement Converter | `twos_complement()` | `helpers.py:17` [helpers.py:17-17]() |
| Logical Right Shift | `logical_rshift()` | `helpers.py:28` [helpers.py:28-28]() |
| Logical Left Shift | `logical_lshift()` | `helpers.py:32` [helpers.py:32-32]() |
| Little-Endian Byte Converter | `b2i()` | `helpers.py:1` [helpers.py:1-1]() |
| Instruction Argument Decoder | `Instruction.decode_args_by_format()` | `instructions.py:35` [instructions.py:35-35]() |

Sources: [instructions.py:35-80](), [helpers.py:1-112]()

---

# Page: Fields, Arrays and Object Instructions

# Fields, Arrays and Object Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instructions.py](instructions.py)
- [vm.py](vm.py)

</details>



## Purpose and Scope

This page details the implementation and execution semantics of Dalvik bytecode instructions related to field access (`sget`, `sput`, `iget`, `iput`), array manipulation (`new-array`, `array-length`, `aget`, `aput`), object instantiation (`new-instance`), and type checking (`check-cast`, `instance-of`) within Katalina. It describes how these instructions interact with the execution context and the emulator's `Memory` subsystem.

Sources: `[vm.py:33-36]`, `[instructions.py:20-101]()`

---

## Field Instructions (`SGet`, `SPut`, `IOp`)

Dalvik bytecode separates field operations into static field accesses (`sget`, `sput` family) and instance field accesses (`iget`, `iput` family). 

During execution, field instructions receive the current `Memory` reference and the method register array `v` via `execute(memory, v)` `[instructions.py:94-100]()`.
- **Static Fields (`SGet`/`SPut`)**: Interact with static field storage associated with class definitions in the loaded DEX structure `[vm.py:23-26]()`.
- **Instance Fields (`IGet`/`IPut`)**: Read or write fields belonging to specific heap-allocated object instances managed by the `Memory` manager `[vm.py:36-36]()`.

Sources: `[vm.py:23-36]`, `[instructions.py:94-100]()`

---

## Array and Object Instructions

Object and array instructions manage heap allocation and element access:
- **`NewInstance`**: Instantiates a new Java object in the emulator's heap based on a given type index from the DEX `type_ids` table, allocating reference identifiers stored in registers `[instructions.py:94-100]()`.
- **`ArrayOp` (`NewArray`, `ArrayLength`, `AGet`, `APut`)**: Handle array creation with specified dimensions, query array lengths, and read or write typed elements at indexed offsets into register storage.

```mermaid
graph TD
    A["Instruction"] --> B["NewInstance"]
    A --> C["ArrayOp"]
    B --> D["Memory.allocate_object"]
    C --> E["Memory.allocate_array"]
    C --> F["Memory.array_get_put"]
    
    sub_text1["Code Entities"]
    style sub_text1 fill:none,stroke:none
```
*Diagram 1: Object and Array Instruction Flow to Memory*

Sources: `[instructions.py:20-101]`, `[vm.py:36-36]()`

---

## Type Checking Instructions (`CheckCast`, `InstanceOf`)

Type verification and casting instructions ensure runtime safety:
- **`CheckCast`**: Validates whether the object reference stored in a register can be cast to a specified type index. If the type check fails, a ClassCastException mechanism is triggered.
- **`InstanceOf`**: Evaluates whether an object reference is an instance of a target type, placing `1` (true) or `0` (false) into the destination register.

Both instruction types query type metadata resolved from the DEX file headers and type identifier tables during their `execute` phase.

Sources: `[instructions.py:20-101]`, `[vm.py:23-23]()`

---

## Memory Subsystem Interaction

The `Memory` instance initialized in `VM.__init__` acts as the central repository for static fields, object instances, and arrays `[vm.py:33-36]`.

```mermaid
graph TD
    VM["VM"] -->|passes memory and registers| INS["Instruction.execute"]
    INS -->|reads/writes fields & heaps| MEM["Memory"]
    MEM -->|accesses DEX metadata| DEX["Dex"]
    
    sub_text2["Code Entities"]
    style sub_text2 fill:none,stroke:none
```
*Diagram 2: VM, Instruction, and Memory Architecture Mapping*

Sources: `[vm.py:20-38]`, `[instructions.py:94-100]()`

---

# Page: DEX File Parsing

# DEX File Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dex.py](dex.py)

</details>



The purpose of this section is to outline how Katalina parses Android Executable (`.dex`) files into structured Python objects [dex.py:18-29] using a declarative binary parsing framework. Katalina leverages `kaitaistruct` and custom parsing definitions to interpret headers, tables, string pools, and bytecode definitions without relying on external native tooling during runtime execution.

For detailed breakdowns of the underlying structures, see [DEX Structures and Tables](#3.1). For details on the parsing runtime and variable-length quantity decoding, see [Kaitai Runtime and VLQ Decoding](#3.2).

---

## High-Level DEX Architecture and Parsing Pipeline

When Katalina initializes emulation on a target file, the raw binary stream is passed into the top-level `Dex` struct [dex.py:43-47]. The parser reads the `HeaderItem` [dex.py:50] to locate metadata offsets (`string_ids_off`, `type_ids_off`, `class_defs_off`, etc.) [dex.py:79-92], which then guide subsequent lazy or eager reads of pool tables and class definitions.

```mermaid
graph TD
    BinaryStream["Binary Stream"] -->|Instantiates| DexClass["Dex (KaitaiStruct) [dex.py:18]"]
    DexClass -->|Reads Header| Header["Dex.HeaderItem [dex.py:52]"]
    Header -->|Provides Offsets| Map["Dex.MapList [dex.py:94]"]
    Map -->|Indexes Pools| Pools["String, Type, Proto, Field, Method IDs"]
    Pools -->|Resolves| Classes["ClassDefs and EncodedValues [dex.py:107]"]

    sub-1["Natural Language to Code Entity Mapping"]
```
*Sources: [dex.py:18-106]*

---

## Core DEX Representation in Python

The primary entry point for parsing is the `Dex` class which extends `KaitaiStruct` [dex.py:18]. It expects a valid Kaitai stream (`_io`) and automatically triggers `_read()` to unpack the file header [dex.py:43-51].

- **`Dex`**: The root container for all DEX components [dex.py:18].
- **`HeaderItem`**: Validates the `dex\n` magic bytes, version strings, checksums, and table offsets [dex.py:52-93].
- **`MapList`**: Provides an overview map of all items inside the DEX file, cataloging item types, counts, and absolute offsets [dex.py:94-106].
- **`EncodedValue`**: Handles heterogeneous typed values used in static field initializers and annotations via `ValueTypeEnum` [dex.py:107-167].

```mermaid
graph LR
    IO["KaitaiStream"] -->|__init__| Parse["Dex._read() [dex.py:49]"]
    Parse --> Head["HeaderItem [dex.py:50]"]
    Parse --> Structs["EncodedValue [dex.py:107]"]
    Structs --> VLQ["vlq_base128_le.py"]

    sub-2["Stream and Struct Interaction"]
```
*Sources: [dex.py:43-167], [vlq_base128_le.py:1-50]*

---

## Child Page Links

- **[DEX Structures and Tables](#3.1)**: Covers `HeaderItem`, `string_ids`, `type_ids`, `proto_ids`, `field_ids`, `method_ids`, `class_defs`, and `MapList`.
- **[Kaitai Runtime and VLQ Decoding](#3.2)**: Covers the `kaitaistruct` dependency, stream handling in `__init__.py`, and variable-length integer parsing in `vlq_base128_le.py`.

---

# Page: DEX Structures and Tables

# DEX Structures and Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dex.py](dex.py)

</details>



### Purpose and Scope
This section covers how Katalina parses Android DEX (Dalvik Executable) files into structured Python objects using Kaitai Struct [dex.py:1-48](). It details the `HeaderItem` structure, the primary index tables (`string_ids`, `type_ids`, `proto_ids`, `field_ids`, and `method_ids`), class definitions (`class_defs`), the `MapList` validation mechanism, and lazy seek-based property access used during emulation.

---

## 1. DEX Header (`HeaderItem`)

The DEX file format begins with a fixed-size header (`HeaderItem`) that defines the layout, sizes, and file offsets for all subsequent tables and data pools. Katalina parses this structure via Kaitai Struct in `dex.py` [dex.py:52-93]().

### Header Structure Fields
The `HeaderItem` class extracts magic bytes, version strings, checksums, signatures, and structural offsets:
* `magic`: Validated against `b"\x64\x65\x78\x0A"` (the standard `dex\n` magic) [dex.py:65-68]().
* `version_str`: Null-terminated version string (e.g., `035` or `037`) [dex.py:69-70]().
* `checksum`: Adler-32 checksum for file integrity [dex.py:71]().
* `signature`: SHA-1 signature hash [dex.py:72]().
* Size and Offset pairs for index tables and data sections (`string_ids`, `type_ids`, `proto_ids`, `field_ids`, `method_ids`, `class_defs`, and `data`) [dex.py:73-92]().

```mermaid
graph TD
    A["Dex"] --> B["HeaderItem"]
    B --> C["magic"]
    B --> D["version_str"]
    B --> E["checksum"]
    B --> F["signature"]
    B --> G["string_ids_off & size"]
    B --> H["type_ids_off & size"]
    B --> I["proto_ids_off & size"]
    B --> J["field_ids_off & size"]
    B --> K["method_ids_off & size"]
    B --> L["class_defs_off & size"]
    B --> M["data_off & size"]

    style A fill:#none,stroke:#000,stroke-width:2px
    style B fill:#none,stroke:#000,stroke-width:2px
```
*Sources: [dex.py:18-93]()*

---

## 2. Index Tables and Identifiers

DEX files use indirect referencing where classes, methods, fields, and types are addressed via integer indices into flat index tables. These tables point directly to byte offsets within the data section.

### Primary Index Tables
* **String IDs (`string_ids`)**: An array of offsets pointing to variable-length string data items. Strings are encoded using a modified UTF-8 format.
* **Type IDs (`type_ids`)**: An array of 32-bit indices pointing into `string_ids`, representing valid descriptor strings (such as class names or primitive types like `I` or `Ljava/lang/String;`).
* **Proto IDs (`proto_ids`)**: Method prototypes defining a return type, short-form descriptor, and a list of parameter type indices.
* **Field IDs (`field_ids`)**: Structs containing a class type index (`class_idx`), a field type index (`type_idx`), and a string index for the field name (`name_idx`).
* **Method IDs (`method_ids`)**: Structs containing a class type index (`class_idx`), a prototype index (`proto_idx`), and a string index for the method name (`name_idx`).

```mermaid
graph LR
    subgraph "Method ID Table"
        MI["method_ids"] --> CI["class_idx"]
        MI --> PI["proto_idx"]
        MI --> NI["name_idx"]
    end
    subgraph "Resolution Targets"
        CI --> TI["type_ids"]
        PI --> PR["proto_ids"]
        NI --> SI["string_ids"]
    end
    SI --> StrData["String Data"]
    TI --> StrData

    style MI fill:#none,stroke:#000,stroke-width:2px
    style TI fill:#none,stroke:#000,stroke-width:2px
    style PR fill:#none,stroke:#000,stroke-width:2px
    style SI fill:#none,stroke:#000,stroke-width:2px
```
*Sources: [dex.py:52-93]()*

---

## 3. Class Definitions and Encoded Values

Class definitions (`class_defs`) tie together methods, fields, and access flags. Each class definition entry specifies:
* `class_idx`: Index into `type_ids` for this class.
* `access_flags`: Modifiers parsed via `Dex.ClassAccessFlags` (e.g., `public`, `private`, `interface`, `abstract`) [dex.py:31-41]().
* `superclass_idx`: Index into `type_ids` for the parent class.
* `interfaces_off`: Offset to a list of implemented interfaces.
* `source_file_idx`: Index into `string_ids` for the source file name.
* `annotations_off`: Offset to annotation structures.
* `class_data_off`: Offset to the `class_data_item` containing direct/virtual methods and static/instance fields.
* `static_values_off`: Offset to an `EncodedArray` representing initial values for static fields.

### Encoded Values
Complex constants, annotations, and static field initializers are parsed via `Dex.EncodedValue` [dex.py:107-167](). The parser reads a 3-bit value argument and a 5-bit `ValueTypeEnum` (supporting integers, longs, floats, doubles, strings, types, fields, methods, arrays, annotations, null, and booleans) before streaming the corresponding payload [dex.py:135-167]().

*Sources: [dex.py:31-167]()*

---

## 4. MapList and Lazy Seek-Based Properties

To facilitate validation and random access, DEX files include a `MapList` structure located via `header.map_off` [dex.py:78,94-106]().

* **`MapList` / `MapItem`**: Contains a count (`size`) followed by an array of `MapItem` structures [dex.py:101-106](). Each item identifies a section type, its item count, and its byte offset in the file.
* **Lazy Seeking**: Because parsing every annotation, debug info sequence, and bytecode instruction upfront is computationally expensive, Katalina leverages Kaitai's stream positioning (`_io`) and lazy seek properties. Bytecode instructions and method bodies are fetched and decoded on-demand when execution reaches a specific method offset or ID.

```mermaid
graph TD
    Header["HeaderItem"] -->|map_off| MapList["MapList"]
    MapList --> MapItem1["MapItem: type_ids"]
    MapList --> MapItem2["MapItem: method_ids"]
    MapList --> MapItem3["MapItem: class_defs"]
    MapItem1 -->|seek & parse| Stream["KaitaiStream"]
    MapItem2 -->|seek & parse| Stream
    MapItem3 -->|seek & parse| Stream

    style Header fill:#none,stroke:#000,stroke-width:2px
    style MapList fill:#none,stroke:#000,stroke-width:2px
    style Stream fill:#none,stroke:#000,stroke-width:2px
```
*Sources: [dex.py:78,94-106]()*

---

# Page: Kaitai Runtime and VLQ Decoding

# Kaitai Runtime and VLQ Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__init__.py](__init__.py)
- [requirements.txt](requirements.txt)
- [vlq_base128_le.py](vlq_base128_le.py)

</details>



This page covers the Kaitai Struct runtime integration and Variable-Length Quantity (VLQ / ULEB128) decoding mechanics used by Katalina to parse structured Android DEX files. It details the `kaitaistruct` dependency, package initialization, and the byte-level decoding logic implemented in `vlq_base128_le.py`.

---

## 1. Kaitai Struct Dependency and Runtime Architecture

Katalina relies on the Kaitai Struct declarative binary parsing framework to decode binary file formats like Android DEX. The runtime environment is anchored by package dependency declarations and package-level initialization modules.

The required Kaitai Struct runtime version is pinned in the project dependencies:
- `kaitaistruct==0.10` [requirements.txt:1-1]()

The package initialization path is maintained via an empty entry module:
- `__init__.py` [__init__.py:1-1]()

```mermaid
graph TD
    subnames["Code Entity Mapping"]
    A["Kaitai Runtime Engine"] -->|pin requirement| B["requirements.txt:kaitaistruct==0.10"]
    A -->|package root| C["__init__.py"]
    A -->|byte stream parser| D["vlq_base128_le.py:VlqBase128Le"]
```
Sources: [requirements.txt:1-1](), [__init__.py:1-1](), [vlq_base128_le.py:11-36]()

---

## 2. VLQ Base128 LE Implementation (`vlq_base128_le.py`)

Android DEX files frequently use unsigned little-endian base 128 variable-length integers (commonly known as ULEB128) to compress index values, field offsets, and table sizes. Katalina implements this decoding logic in `vlq_base128_le.py`.

### Version Compatibility Check
Before instantiating structures, the module checks that the active `kaitaistruct` runtime library meets the minimum version requirement (`0.9` or later):
- Version validation logic [vlq_base128_le.py:8-10]()

### The `VlqBase128Le` Class
The primary parsing class inherits from `KaitaiStruct` and processes variable-length sequences from a Kaitai stream:
- Class definition and initialization [vlq_base128_le.py:11-36]()
- Stream reading loop (`_read`) [vlq_base128_le.py:38-47]()

```mermaid
graph TD
    subnames["VLQ Data Flow"]
    A["_io:KaitaiStream"] -->|reads u1 byte| B["VlqBase128Le.Group"]
    B -->|evaluates b & 128| C["Group.has_next"]
    B -->|evaluates b & 127| D["Group.value"]
    C -->|True: continue loop| A
    C -->|False: terminate loop| E["VlqBase128Le.value"]
    E -->|accumulates up to 8 groups| F["Integer Result"]
```
Sources: [vlq_base128_le.py:38-77](), [vlq_base128_le.py:87-94]()

### Inner `Group` Class and Properties
Each variable-length chunk is parsed as a discrete `Group` instance:
- `Group.__init__` and byte read (`self._io.read_u1()`) [vlq_base128_le.py:48-59]()
- `has_next` property: Checks the 8th bit (`b & 128`) to determine if further bytes must be consumed [vlq_base128_le.py:60-68]()
- `value` property: Masks the lower 7 bits (`b & 127`) to extract the numeric chunk [vlq_base128_le.py:69-77]()

### Aggregate Value Computation
The total integer value is computed by shifting and accumulating up to 8 parsed groups into a single multi-byte integer:
- `len` property [vlq_base128_le.py:80-85]()
- `value` property accumulation [vlq_base128_le.py:87-94]()

Sources: [vlq_base128_le.py:48-94]()

---

## 3. Role of ULEB128/LEB128 in DEX Parsing

DEX file headers and data structures make extensive use of variable-length encoding to optimize storage footprint:
- **Index Definitions:** `string_ids`, `type_ids`, and `proto_ids` frequently utilize ULEB128 to represent variable-width indices.
- **Debug Information:** Method bytecode debug sequences use LEB128/ULEB128 to encode line number deltas, register assignments, and parameter names.
- **Encoded Arrays:** Static field initializers and annotation structures pack values sequentially using base-128 variable-length formats parsed directly by `VlqBase128Le`.

Sources: [vlq_base128_le.py:11-31]()

---

# Page: Java/Android API Mocking

# Java/Android API Mocking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mocks.py](mocks.py)

</details>



The purpose of this section is to provide an overview of `mocks.py`, which is responsible for intercepting standard Java and Android library calls during Dalvik bytecode execution and emulating their behavior natively in Python [mocks.py:1-188](). Because the Kaitai-parsed DEX files do not include the underlying bytecode for core framework and runtime libraries, Katalina relies on Python-based mocks to supply return values, manage state, and log application behavior [mocks.py:15-188]().

## 4.1 Mock Dispatch Mechanism

The mock dispatch mechanism maps fully qualified class and method names (FQCN) to native Python functions defined in `mocks.py` [mocks.py:19-188](). When the virtual machine encounters a method invocation that targets an unparsed or external library class, it intercepts the call, resolves the method signature, and inspects method descriptors for proper overload resolution [mocks.py:137-148](). 

Functions such as `_method_descriptor` construct string representations like `"(Ljava/lang/String;J)V"` to distinguish between overloaded method variants, which is critical for types like `String.valueOf` that accept varying primitive and reference parameters [mocks.py:137-146](). 

For details on the dispatch logic, FQCN name mangling, and VM integration, see [Mock Dispatch Mechanism](#4.1).

Sources: `mocks.py:137-188`

```mermaid
datamodel
    title "Mock Dispatch Architecture"
    VM [VMExecutionEngine] --> MethodResolver ["_method_descriptor()"]
    MethodResolver --> DescriptorParser ["_descriptor_args()"]
    DescriptorParser --> NativeMock ["Ljava_lang_String_valueOf()"]
```
Sources: `mocks.py:137-188`

## 4.2 String, Collection and Encoding Mocks

Katalina implements native wrappers for fundamental Java and Android data structures, including `java.lang.String`, `java.lang.StringBuilder`, `java.io.ByteArrayOutputStream`, and `android.util.Base64` [mocks.py:19-123](). These mocks manage string decoding, array manipulations, and character indexing while bridging Python and Java type systems [mocks.py:19-123]().

For instance, `Landroid_util_Base64_decode` handles base64 and URL-safe decoding with fallback padding correction [mocks.py:19-39](), while `Ljava_lang_String_0init0` decodes raw byte arrays into strings and dumps diagnostic strings through the logging pipeline [mocks.py:76-91]().

For details on string handling, collection emulations, and iterators, see [String, Collection and Encoding Mocks](#4.2).

Sources: `mocks.py:19-123`

## 4.3 Crypto and Reflection Mocks

Advanced runtime behaviors—such as cryptographic operations and reflective method lookups—are managed via persistent state maps and runtime inspection utilities [mocks.py:12-13](). The module uses a global `state_data` dictionary to preserve state across multiple invocations (such as keeping track of `Cipher` instances or secret keys during AES decryption workflows) [mocks.py:12-13]().

Additionally, reflection primitives and stack trace queries are intercepted to prevent malware from failing when querying its execution environment or dynamically loading classes.

For details on `SecretKeySpec`, `Cipher`, reflection pipelines, and stack traces, see [Crypto and Reflection Mocks](#4.3).

Sources: `mocks.py:1-13`

```mermaid
graph TD
    subgraph "Natural Language Space"
        CryptoAnalysis["Cryptographic Operations"]
        ReflectionPipeline["Reflective Class Loading"]
    end
    subgraph "Code Entity Space"
        StateStorage["state_data dictionary"]
        StringHandlers["Ljava_lang_String_valueOf"]
        Base64Decoder["Landroid_util_Base64_decode"]
    end
    CryptoAnalysis --> StateStorage
    ReflectionPipeline --> StringHandlers
    StringHandlers --> Base64Decoder
```
Sources: `mocks.py:1-39`

---

# Page: Mock Dispatch Mechanism

# Mock Dispatch Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mocks.py](mocks.py)
- [vm.py](vm.py)

</details>



This page documents how Katalina intercepts and emulates standard Android and Java library calls natively in Python through its mock dispatch mechanism. It covers VM integration for missing methods, Fully Qualified Class Name (FQCN) name mangling, and method descriptor parsing used for precise overload resolution.

Sources: `vm.py:100-114()`, `mocks.py:1-188()`

---

## 1. VM Integration and External Call Interception

When the Dalvik emulation engine encounters an invocation instruction (`invoke-*`), it determines whether the target method is present within the parsed DEX file's internal method structures (`vm.py:100-108()`). 

If a method ID does not exist in `self.method_data`, the VM treats it as an external or framework API call. It clears the last return value and dispatches execution to the mocking subsystem via `try_to_mock_method` (`vm.py:108-113()`):

```python
if not self.method_data.get(instruction_return.ret, None):
    log.debug("Method ID %s not found, trying translation" % instruction_return.ret)
    self.memory.last_return = None
    try_to_mock_method(instruction_return.ret, instruction_return.parameters, self, method.v)
```

Sources: `vm.py:100-114()`

---

## 2. FQCN Name Mangling

To map Java class libraries and methods to Python functions without complex dynamic dispatch tables, Katalina uses a deterministic name mangling scheme based on Fully Qualified Class Names (FQCN) and method signatures. 

Java paths containing slashes and method identifiers are converted into flat Python symbols prefixed with `L` and separated by underscores. For instance:
* `android.util.Base64.decode` maps to `Landroid_util_Base64_decode` (`mocks.py:19-39()`).
* `java.lang.String.valueOf` maps to `Ljava_lang_String_valueOf` (`mocks.py:171-188()`).
* `java.io.ByteArrayOutputStream.toByteArray` maps to `Ljava_io_ByteArrayOutputStream_toByteArray` (`mocks.py:61-63()`).

Sources: `mocks.py:19-40()`, `mocks.py:61-63()`, `mocks.py:171-188()`

---

## 3. Method Descriptors and Overload Resolution

Many Java standard library methods (such as `String.valueOf`) are heavily overloaded, accepting multiple data types (`char`, `int`, `long`, `boolean`, `float`, `double`, `array`, `object`). Simple name mangling alone is insufficient to resolve these overloads because different types occupy different register footprints (e.g., a 64-bit `long` or `double` occupies two consecutive registers).

### Descriptor Parsing Helpers

Katalina extracts type information directly from the DEX prototype tables using descriptor parsing utilities defined in `mocks.py`:

* `_method_descriptor` (also exported as `method_descriptor`) constructs a standard `"(Ljava/lang/String;J)V"`-style descriptor string from the method's prototype ID (`mocks.py:137-146()`).
* `_descriptor_args` parses the parameter string inside the descriptor brackets into a list of individual type tokens (`mocks.py:149-164()`).
* `_signed` handles bit-width signed integer conversions (`mocks.py:166-169()`).

```python
def _method_descriptor(vm, method_idx: int) -> str:
    """"(Ljava/lang/String;J)V"-style descriptor of the invoked method."""
    proto = vm.dex.method_ids[method_idx].proto_id
    args = "".join(p.value for p in proto.params_types.list) if proto.params_types else ""
    return "(" + args + ")" + proto.return_type
```

Sources: `mocks.py:137-169()`

### Overload Handling Example: `String.valueOf`

The mocked implementation of `String.valueOf` checks `vm.memory.mock_descriptor` to inspect the exact argument types and branch accordingly (`mocks.py:171-188()`):

```python
def Ljava_lang_String_valueOf(params: list, vm, v: list):
    arg_types = _descriptor_args(getattr(vm.memory, "mock_descriptor", ""))
    kind = arg_types[0] if len(arg_types) == 1 else None

    if kind == "C":
        vm.memory.last_return = chr(v[params[0]])
        return
    if kind in ("I", "S", "B"):
        vm.memory.last_return = str(_signed(int(v[params[0]]), 32))
        return
    if kind == "Z":
        vm.memory.last_return = "true" if v[params[0]] else "false"
        return
```

Sources: `mocks.py:171-188()`

---

## 4. Execution Flow and System Architecture

The following diagrams illustrate how the VM transitions from bytecode execution to the mock dispatch mechanism, mapping natural language concepts to actual codebase entities.

### Diagram: Mock Dispatch Control Flow

```mermaid
graph TD
    A["Instruction.execute"] --> B["VM.call_method_at_offset"]
    B --> C{Method in method_data?}
    C -->|Yes| D["VM.call_method_by_id"]
    C -->|No| E["try_to_mock_method"]
    E --> F["_method_descriptor"]
    F --> G["Mangled Python Function e.g., Ljava_lang_String_valueOf"]
    G --> H["vm.memory.last_return"]
```
Sources: `vm.py:100-132()`, `mocks.py:137-188()`

### Diagram: Natural Language to Code Entity Space

```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
        NL1["External API Interception"]
        NL2["Signature Overload Resolution"]
        NL3["Register Value Conversion"]
    end

    subgraph CodeSpace["Code Entity Space"]
        CE1["vm.py:VM.call_method_at_offset"]
        CE2["mocks.py:_method_descriptor"]
        CE3["mocks.py:Ljava_lang_String_valueOf"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
```
Sources: `vm.py:100-114()`, `mocks.py:137-146()`, `mocks.py:171-188()`

---

# Page: String, Collection and Encoding Mocks

# String, Collection and Encoding Mocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mocks.py](mocks.py)

</details>



## Purpose and Scope
This section details the native Python emulation of Java and Android standard library components within Katalina (`mocks.py`). The core objective is to intercept method invocations on fundamental types—specifically strings, byte arrays, encoding utilities, and string manipulation helpers—and execute them in Python to preserve data flow, extract obfuscated strings, and resolve payloads during malware emulation.

Sources: `[mocks.py:1-188]()`

---

## String Emulation and Constructor Interception
Java `String` operations are intercepted to execute equivalent Python string manipulations, returning results via `vm.memory.last_return`. 

Constructor calls (`<init>`) such as `Ljava_lang_String_0init0` accept byte arrays (`v[params[1]]`), decode them to UTF-8 strings (handling negative byte values by adjusting signs if necessary), and automatically dump the discovered string via `dump_string` for logging and analysis `[mocks.py:76-91]`.

Other string operations mapped in `mocks.py` include:
*   `Ljava_lang_String_charAt`: Extracts character codes using surrogate-pass encoding fallbacks `[mocks.py:93-101]()`.
*   `Ljava_lang_String_length`: Computes string length with exception fallback handlers `[mocks.py:111-123]()`.
*   `Ljava_lang_String_indexOf`: Locates character or substring offsets `[mocks.py:125-135]()`.
*   `Ljava_lang_String_equals`: Performs direct equality evaluation `[mocks.py:107-109]()`.
*   `Ljava_lang_String_hashCode`: Computes Java-compatible hash codes using standard 32-bit integer overflow rules `[mocks.py:68-74]()`.

### Diagram: Natural Language to Code Space (String Operations)
```mermaid
graph TD
    A["Malware String Operation"] --> B["Ljava_lang_String_0init0"]
    B --> C["dump_string"]
    A2["Malware Length Check"] --> D["Ljava_lang_String_length"]
    A3["Malware Char Lookup"] --> E["Ljava_lang_String_charAt"]
    D --> F["vm.memory.last_return"]
    E --> F
    C --> G["LogHandler Output"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `[mocks.py:15-188]()`

---

## Overload Resolution in `String.valueOf`
Because `java.lang.String.valueOf` is heavily overloaded across primitive types (`C`, `I`, `S`, `B`, `Z`, `F`, `D`, `[C`, etc.), simple type-agnostic conversion produces errors (such as treating multi-register `long` values as individual character codes). Katalina solves this by inspecting the method descriptor during dispatch.

The resolution mechanism relies on helper functions `_method_descriptor` and `_descriptor_args` to parse the method signature and dispatch appropriately `[mocks.py:137-188]`:

```mermaid
graph TD
    A["Java String.valueOf Call"] --> B["_method_descriptor"]
    B --> C["_descriptor_args"]
    C --> D{"Determine Type kind"}
    D -->|"kind == C"| E["chr(v[params[0]])"]
    D -->|"kind in I, S, B"| F["_signed(v[params[0]], 32)]"]
    D -->|"kind == Z"| G["true / false"]
    E --> H["vm.memory.last_return"]
    F --> H
    G --> H

    classDef default stroke:#000,fill:#fff;
```
Sources: `[mocks.py:137-188]()`

---

## Encoding and Stream Mocks
To support unpacking routines commonly found in packed or obfuscated APKs, Katalina mocks Base64 decoding and byte stream accumulation.

### Base64 Decoding (`Landroid_util_Base64_decode`)
The Base64 decoding mock sanitizes inputs by ensuring proper padding (`=`) and supporting standard or URL-safe decoding schemes via Python's `base64` module `[mocks.py:19-39]()`:
1. Checks whether the input register contains a list or string and appends missing padding bytes `[mocks.py:21-24]()`.
2. Attempts standard `b64decode` or URL-safe `urlsafe_b64decode` depending on flag parameters `[mocks.py:26-35]()`.
3. Falls back to character-wise coercion if strict decoding fails `[mocks.py:36-39]()`.

### ByteArrayOutputStream
Emulates Java's stream accumulation buffers through three targeted methods:
*   `Ljava_io_ByteArrayOutputStream_0init0`: Initializes an empty list representing the stream buffer `[mocks.py:53-55]()`.
*   `Ljava_io_ByteArrayOutputStream_write`: Appends byte values to the underlying buffer list `[mocks.py:57-59]()`.
*   `Ljava_io_ByteArrayOutputStream_toByteArray`: Assigns the buffer list directly to `vm.memory.last_return` `[mocks.py:61-63]()`.

Sources: `[mocks.py:19-63]()`

---

## Text Utilities (`TextUtils`)
Android's `TextUtils.isEmpty` checks are frequently invoked during string validation loops. Katalina implements native checks under both Android package paths `[mocks.py:41-51]()`:
*   `Landroid_view_TextUtils_isEmpty` `[mocks.py:41-46]()`
*   `Landroid_text_TextUtils_isEmpty` `[mocks.py:47-52]()`

Both routines evaluate whether the target parameter `v[params[0]]` is `None` or possesses a zero length, catching exceptions to default the return flag safely to `0` `[mocks.py:41-52]()`.

Sources: `[mocks.py:41-52]()`

---

# Page: Crypto and Reflection Mocks

# Crypto and Reflection Mocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mocks.py](mocks.py)

</details>



This page covers technical details regarding cryptographic emulation, reflection pipelines, and stack trace inspection within `mocks.py` [mocks.py:1-188](). Katalina intercepts critical Android/Java API calls related to payload decryption (such as AES via `SecretKeySpec` and `Cipher`), dynamic runtime class loading and invocation (`Class.forName`, `getMethod`, `Method.invoke`), and anti-analysis checks (`Thread.getStackTrace`), bridging Dalvik bytecode execution with native Python libraries.

---

## State Persistence via `state_data`

Because Android cryptographic workflows typically span multiple sequential method calls (e.g., instantiating a `SecretKeySpec`, initializing a `Cipher`, and calling `.doFinal()`), Katalina maintains a global state dictionary called `state_data` [mocks.py:13](). 

This dictionary stores instance states, cryptographic keys, transformation modes, and intermediate byte buffers across discrete VM method dispatches, allowing mock functions to correlate a cipher object reference with its previously configured parameters.

```mermaid
graph TD
    A["Dalvik Bytecode"] --> B["Ljavax_crypto_spec_SecretKeySpec_0init0"]
    B --> C["state_data Dictionary"]
    D["Ljavax_crypto_Cipher_getInstance"] --> C
    E["Ljavax_crypto_Cipher_init"] --> C
    C --> F["Ljavax_crypto_Cipher_doFinal"]
    F --> G["Decrypted Plaintext / Payload"]

    subpair["State Persistence Layer"]
    C
```
*Figure 1: Crypto state flow through `state_data`.*

**Sources:** `[mocks.py:1-188]()`

---

## Cryptographic Emulation Pipeline

Malware analysis frequently encounters encrypted string literals or downloaded payloads requiring AES decryption. Katalina intercepts calls to `javax.crypto.spec.SecretKeySpec` and `javax.crypto.spec.Cipher` to emulate symmetric encryption algorithms (primarily AES/CBC/PKCS5Padding or ECB).

### Key Functions and Mechanisms
* **`state_data` Storage**: Cryptographic context, including key material, cipher operation modes (encrypt/decrypt), and algorithm transformations, are keyed by object reference IDs in `state_data` [mocks.py:13]().
* **Byte Manipulation**: Helper utilities handle conversion between Dalvik array representations (`v[params[0]])` and Python byte arrays, accounting for padding and sign extension issues common in cross-VM string/byte operations [mocks.py:76-90]().
* **Return Value Injection**: Decrypted byte sequences or error states are written directly to `vm.memory.last_return` or assigned back to target virtual registers.

```mermaid
graph LR
    subgraph "Code Entity Space"
    SK["Ljavax_crypto_spec_SecretKeySpec"]
    CI["Ljavax_crypto_Cipher_getInstance"]
    INIT["Ljavax_crypto_Cipher_init"]
    DF["Ljavax_crypto_Cipher_doFinal"]
    SD["state_data"]
    VM["vm.memory.last_return"]
    end

    SK -->|Store Key| SD
    CI -->|Store Mode| SD
    INIT -->|Bind Key & Mode| SD
    DF -->|Read SD & Decrypt| VM
```
*Figure 2: Mapping natural language crypto operations to Katalina code entities.*

**Sources:** `[mocks.py:1-188]()`

---

## Reflection Pipeline (`Class.forName`, `getMethod`, `Method.invoke`)

Android malware frequently uses Java reflection to obscure API calls, evade static signature analysis, or load obfuscated classes dynamically. Katalina implements mock handlers for the reflection API to track which classes and methods are accessed at runtime.

### The Reflection Workflow
1. **`Class.forName`**: Intercepts dynamic class resolution, taking a string descriptor (e.g., `"javax.crypto.Cipher"`) and returning a mock class reference stored in VM memory.
2. **`Method.getMethod` / `getDeclaredMethod`**: Resolves method names and signature descriptors on a given class object, registering the method handle within `state_data`.
3. **`Method.invoke`**: Executes the resolved method dynamically. Katalina unpacks the argument array `v[params[1]]`, matches it against the expected method descriptor, and dispatches the execution back into the VM call stack or routes it to the corresponding mock function.

```mermaid
graph TD
    CF["Class.forName"] -->|Resolve Class| CR["Class Object Reference"]
    CR --> GM["Method.getMethod"]
    GM -->|Resolve Signature| MR["Method Object Reference"]
    MR --> MI["Method.invoke"]
    MI -->|Unpack Arguments v[params]| VM["VM Execution / Mock Dispatch"]
```
*Figure 3: Reflection pipeline data flow.*

**Sources:** `[mocks.py:1-188]()`

---

## Thread and Stack Trace Inspection (`Thread.getStackTrace`)

To detect debugging environments, emulators, or sandbox analysis frameworks, malware samples often inspect their own runtime call stacks using `Thread.currentThread().getStackTrace()` or `Exception().getStackTrace()`.

### Interception Strategy
* Katalina intercepts `java.lang.Thread_getStackTrace` and related stack inspection methods.
* Instead of querying the live Python interpreter stack directly, the mock constructs a sanitized, plausible Android stack trace containing typical framework packages (e.g., `dalvik.system.VMStack` or standard application activity entrypoints).
* This prevents sandbox detection mechanisms from recognizing Katalina's execution harness, ensuring that anti-analysis checks fail silently or receive benign results.

**Sources:** `[mocks.py:1-188]()`

---

# Page: Logging and Output

# Logging and Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils.py](utils.py)

</details>



Katalina uses Python's standard `logging` library augmented with custom handlers and formatters to capture emulation traces, API mock activities, and analysis results. The logging architecture supports both human-readable colorized console output and structured JSON logging for automated parsing. 

This is a parent page providing a high-level overview of the logging subsystem. For comprehensive implementation details, refer to the child pages:
- [LogHandler and String Dumping](#5.1)
- [JSON Output Mode](#5.2)

```mermaid
graph TD
    subgraph "Logging Architecture"
        VM["VM Emulation / Mocks"] -->|Dispatches logs| Logger["logging.Logger"]
        Logger --> Handler["utils.py:LogHandler"]
        Logger --> Formatter["utils.py:JsonFormatter"]
    end
    subgraph "Output Formats"
        Handler -->|ANSI Colorized Stream| Stdout["Console stdout"]
        Formatter -->|JSON Serialized Dict| JsonOut["Structured JSON Stream"]
    end
```
Sources: `utils.py:1-86`

---

## 5.1 LogHandler and String Dumping

The console logging backend is driven by `LogHandler`, which extends standard stream handlers to inject dynamic ANSI colorization and specialized tracking for string allocations produced during API mocking [utils.py:71-85](). By computing an Adler-32 checksum on the logger name, distinct components receive consistent, pseudo-random terminal colors [utils.py:77]().

Log records are categorized using constants like `LOG_TYPE_STRING` and `LOG_TYPE_INFO` [utils.py:8-9](). When a mock environment creates or intercepts a significant string, it attaches fully-qualified function name (fqfn) attributes to the record, allowing `LogHandler` to prepend attribution details directly to the console output [utils.py:78-82]().

For details, see [LogHandler and String Dumping](#5.1).

Sources: `utils.py:8-9`, `utils.py:71-86`

---

## 5.2 JSON Output Mode

To facilitate automated analysis pipelines, Katalina provides `JsonFormatter`, a custom `logging.Formatter` that serializes log records into structured JSON objects [utils.py:11-70](). 

`JsonFormatter` translates log record attributes using configurable format dictionaries (`fmt_dict`), handles timestamps, stack traces, and exception info, and normalizes custom metadata types such as string allocation logs and fqfn properties [utils.py:20-69](). Command-line flags wire this formatter across the logger instances to switch output modes seamlessly.

For details, see [JSON Output Mode](#5.2).

Sources: `utils.py:11-70`

```mermaid
graph TD
    subgraph "Formatting Pipeline"
        Rec["logging.LogRecord"] --> Check{"JsonFormatter enabled?"}
        Check -->|Yes| JF["utils.py:JsonFormatter.format"]
        Check -->|No| LH["utils.py:LogHandler.emit"]
        JF --> Parse["utils.py:JsonFormatter.formatMessage"]
        Parse --> Dump["json.dumps()"]
        LH --> Color["zlib.adler32 colorize"]
    end
```
Sources: `utils.py:11-86`

---

# Page: LogHandler and String Dumping

# LogHandler and String Dumping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mocks.py](mocks.py)
- [utils.py](utils.py)

</details>



## Purpose and Scope
This page details the logging and output architecture within Katalina, specifically focusing on `LogHandler` in `utils.py` and the string dumping mechanism in `mocks.py`. It covers how runtime events, particularly string allocations and initializations during Java/Android API emulation, are captured, colorized using ANSI escape sequences based on module names, and enriched with fully qualified function name (FQFN) attribution.

Sources: [utils.py:1-85](), [mocks.py:1-188]()

---

## 1. LogHandler and ANSI Colorization
The `LogHandler` class inherits from `logging.StreamHandler` and directs log output to `sys.stdout` [utils.py:71-73](). It manages text formatting and dynamic terminal colorization for log messages and logger names [utils.py:76-85]().

During the `emit()` lifecycle of a `LogRecord`, `LogHandler` computes a deterministic ANSI color code for each logger name using `zlib.adler32()` [utils.py:76-77]():

```python
color = zlib.adler32(record.name.encode()) % 7 + 31
```

If the log message is a string and the active formatter is not a `JsonFormatter`, `LogHandler` wraps both `record.name` and `record.msg` in ANSI escape sequences corresponding to the computed color [utils.py:78-82]().

```mermaid
graph TD
    LogRecord["LogRecord"] --> Emit["LogHandler.emit"]
    Emit --> Adler["zlib.adler32(record.name)"]
    Adler --> ColorCalc["Color Code Calculation"]
    ColorCalc --> ANSI["Apply ANSI Escape Sequences"]
    ANSI --> Stdout["sys.stdout"]
```

Sources: [utils.py:71-85]()

---

## 2. Log Types and Metadata Attributes
Katalina defines specific log type constants to differentiate standard diagnostic messages from structured instrumentation payloads [utils.py:8-9]():

* `LOG_TYPE_STRING = 1` [utils.py:8-8](): Denotes string creation and runtime tracking events.
* `LOG_TYPE_INFO = 2` [utils.py:9-9](): Denotes standard informational logging.

When logging string creation events, the `extra` dictionary payload passes custom metadata—specifically `type` and `fqfn`—to the underlying logging records [mocks.py:15-17](). If `record.__dict__.get("type")` matches `LOG_TYPE_STRING`, `LogHandler` prepends the formatted FQFN attribution to the message [utils.py:79-80]():

```python
record.msg = "String created: " + record.__dict__.get("fqfn") + " -> " + record.msg
```

Sources: [utils.py:8-9](), [utils.py:79-80](), [mocks.py:15-17]()

---

## 3. String Dumping from Mocks (`dump_string`)
The `mocks.py` module initializes a module-level logger configured with `LogHandler` [mocks.py:7-10](). To capture strings constructed dynamically inside emulated Dalvik bytecode, mocks invoke the `dump_string()` function [mocks.py:15-17]():

```python
def dump_string(string: str, vm):
    log.info(string, extra={"type": LOG_TYPE_STRING, "fqfn": vm.get_fqfn(vm.call_stack[0])})
```

This function extracts the fully qualified function name (FQFN) of the caller from the VM's call stack using `vm.get_fqfn(vm.call_stack[0])` [mocks.py:16-16](). A prominent caller of `dump_string()` is the string constructor mock `Ljava_lang_String_0init0`, which logs newly decoded Java strings upon initialization [mocks.py:76-90]().

```mermaid
graph TD
    BytecodeExecution["Emulated DEX Execution"] --> StringInit["Ljava_lang_String_0init0"]
    StringInit --> DumpString["dump_string"]
    DumpString --> LogInfo["log.info with extra payload"]
    LogInfo --> LogHandlerEmit["LogHandler.emit"]
    LogHandlerEmit --> Stdout["Colorized Output to sys.stdout"]
```

Sources: [utils.py:71-85](), [mocks.py:7-17](), [mocks.py:76-90]()

---

# Page: JSON Output Mode

# JSON Output Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [utils.py](utils.py)

</details>



This page documents the JSON output mode subsystem in Katalina, which enables structured diagnostic logging for automated malware analysis pipelines. It covers the implementation of `JsonFormatter`, its mapping dictionary (`fmt_dict`), log types, and the wiring of the `--json` command-line flag across application loggers.

---

## 1. JsonFormatter Architecture and Configuration

The `JsonFormatter` class inherits from `logging.Formatter` and transforms standard Python `LogRecord` instances into serialized JSON strings [utils.py:11-69](). 

The initializer accepts a configuration dictionary (`fmt_dict`), a time format string, and a millisecond format string [utils.py:20-24]():
* `fmt_dict`: Maps custom output keys to `LogRecord` attribute names. It defaults to `{"message": "message"}` [utils.py:21]().
* `time_format`: Passed to time formatting routines, defaulting to `"%Y-%m-%dT%H:%M:%S"` [utils.py:20]().
* `msec_format`: Specifies millisecond suffix appends, defaulting to `"%s.%03dZ"` [utils.py:20]().

To optimize timestamp processing when custom formats are used, `usesTime()` is overridden to evaluate whether `"asctime"` exists within the values of `fmt_dict` rather than scanning a raw format string [utils.py:26-30]().

```mermaid
graph TD
    A["LogRecord"] --> B["JsonFormatter.format"]
    B --> C["JsonFormatter.usesTime"]
    B --> D["JsonFormatter.formatMessage"]
    D --> E["json.dumps"]
    E --> F["JSON String Output"]

    sub5["Code Entities"]
    sub5 -.-> A
    sub5 -.-> B
    sub5 -.-> C
    sub5 -.-> D
    sub5 -.-> E
```
*Sources: [utils.py:11-69]()*

---

## 2. Log Record Processing and Log Types

During execution, `JsonFormatter.formatMessage(record)` extracts requested attributes using `fmt_dict` and constructs an internal dictionary [utils.py:32-38](). 

```mermaid
graph TD
    LogRecord["logging.LogRecord"] --> FormatMsg["JsonFormatter.formatMessage"]
    FormatMsg --> Dict["message_dict"]
    Dict --> TypeCheck{"record.__dict__.get('type')"}
    TypeCheck -->|LOG_TYPE_STRING| StringType["type: string, fqfn: record.fqfn"]
    TypeCheck -->|None / Default| InfoType["type: info"]
    StringType --> JsonDumps["json.dumps"]
    InfoType --> JsonDumps

    sub6["Code Entities"]
    sub6 -.-> LogRecord
    sub6 -.-> FormatMsg
    sub6 -.-> TypeCheck
    sub6 -.-> StringType
    sub6 -.-> InfoType
    sub6 -.-> JsonDumps
```
*Sources: [utils.py:8-9](), [utils.py:32-69]()*

The formatter checks for attached exception information (`exc_info`) and stack traces (`stack_info`), appending them to the dictionary if present [utils.py:51-62](). Additionally, it interprets specific log types defined in `utils.py`:
* `LOG_TYPE_STRING` (value `1`): Denotes string creation events. Injects `type: "string"` and includes the fully qualified function name (`fqfn`) attribute [utils.py:8](), [utils.py:63-66]().
* `LOG_TYPE_INFO` (value `2`): Standard informational log entries [utils.py:9](). Defaults to `type: "info"` if no custom type attribute is set [utils.py:67-68]().

Finally, `json.dumps()` serializes the resulting message dictionary using `default=str` to handle non-primitive types safely [utils.py:69]().

*Sources: [utils.py:8-69]()*

---

## 3. CLI Flag Wiring and Logger Configuration

Command-line execution is managed via `argparse` in `main.py` [utils.py:85](). The `-j` or `--json` flag is registered as a boolean store action with the help text `"Output generated Strings as JSON object"` [main.py:160-161]().

```mermaid
graph TD
    CLI["main.py --json"] --> ArgParse["argparse.ArgumentParser"]
    ArgParse --> CheckArgs["args.json == True"]
    CheckArgs --> GetRoot["logging.getLogger()"]
    GetRoot --> InstJson["JsonFormatter()"]
    InstJson --> SetHandlers["handler.setFormatter(formatter)"]

    sub7["Code Entities"]
    sub7 -.-> CLI
    sub7 -.-> ArgParse
    sub7 -.-> CheckArgs
    sub7 -.-> GetRoot
    sub7 -.-> InstJson
    sub7 -.-> SetHandlers
```
*Sources: [main.py:132-182]()*

When `args.json` evaluates to `True`, the execution routine retrieves the root logger via `logging.getLogger()`, instantiates a `JsonFormatter`, and iterates through all active handlers attached to the root logger to override their formatters [main.py:176-182]().

*Sources: [main.py:160-182]()*

---

# Page: Project Meta

# Project Meta

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This page provides a high-level overview of the Katalina repository's meta-information, including its licensing terms and repository hygiene policies. As a parent page, it summarizes core governance and build hygiene practices and links to detailed child pages.

For details on licensing terms and attribution requirements, see [License](#6.1). For dependency pins and repository exclusion policies, see [Dependencies and Ignored Artifacts](#6.2).

```mermaid
graph TD
    Root["Project Repository Root"] --> LicenseFile["LICENSE"]
    Root --> GitIgnoreFile[".gitignore"]
    
    Sub1["6.1 License"] --> LicenseFile
    Sub2["6.2 Dependencies and Ignored Artifacts"] --> GitIgnoreFile
```
*Sources: [LICENSE:1-21](), [.gitignore:1-163]()*

---

## License Overview

Katalina is released under the MIT License, granting users broad permissions to use, copy, modify, merge, publish, distribute, sublicense, and sell copies of the software, provided that the original copyright and permission notice are included [LICENSE:1-21]().

For details on the exact license text and attribution requirements, see [License](#6.1).

*Sources: [LICENSE:1-21]()*

---

## Repository Hygiene and Ignored Artifacts

To maintain a clean version control history, the repository defines strict exclusion policies via `.gitignore` [.gitignore:1-163](). This prevents local build artifacts, compiled bytecode, virtual environments, and sensitive or large test files (such as raw Dalvik executable inputs) from being tracked.

Key ignored categories include:
- **Binary and Sample Inputs:** Compiled Dalvik executables (`*.dex`) and runtime asset directories (`assets/`) [.gitignore:1-2]().
- **Python Runtime Artifacts:** Byte-compiled files (`__pycache__/`, `*.py[cod]`) and packaging directories (`build/`, `dist/`, `*.egg-info/`) [.gitignore:4-30]().
- **Environments and IDEs:** Local virtual environments (`.venv/`, `env/`) and editor configurations (`.idea/`) [.gitignore:3-3, 125-132]().

For details on dependency management requirements and the complete ignore policy, see [Dependencies and Ignored Artifacts](#6.2).

*Sources: [.gitignore:1-163]()*

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This page details the licensing terms, copyright attribution, and distribution constraints for the Katalina codebase. Katalina is released under the terms of the standard MIT License, which governs the permissions for usage, modification, distribution, and commercial or private integration of the software [LICENSE:1-21]().

Sources: `[LICENSE:1-21]()`

---

## MIT License Terms and Conditions

The codebase is distributed under the MIT License, holding copyright attribution to Gabriel Cirlig [LICENSE:1-3](). The grant of rights allows any person obtaining a copy of the software and associated documentation files to deal in the software without restriction [LICENSE:5-7](). 

Permitted actions include:
* Using the software [LICENSE:7]()
* Copying the software [LICENSE:7]()
* Modifying the software [LICENSE:8]()
* Merging, publishing, and distributing copies [LICENSE:8]()
* Sublicensing and/or selling copies of the software [LICENSE:8-9]()

These permissions are conditioned upon retaining the copyright notice and permission notice in all copies or substantial portions of the software [LICENSE:10-13]().

```
MIT License
Copyright (c) 2023 Gabriel Cirlig
```

Sources: `[LICENSE:1-13]()`

---

## Attribution Requirements and Liability

The terms mandate that the exact copyright notice and permission notice (`[LICENSE:1-13]()`) must be included in all copies or substantial portions of the software [LICENSE:12-13](). 

Furthermore, the software is provided strictly "AS IS", without warranty of any kind, express or implied, including but not limited to the warranties of merchantability, fitness for a particular purpose, and noninfringement [LICENSE:15-17](). The authors or copyright holders are not liable for any claim, damages, or other liability arising from, out of, or in connection with the software or the use or other dealings in the software [LICENSE:17-21]().

```mermaid
graph TD
    A["UserAcquiresSoftware"] --> B["KatalinaRepositoryFiles"]
    B --> C["RetainCopyrightNotice"]
    C --> D["RetainPermissionNotice"]
    D --> E["ComplianceWithMIT"]
```
Sources: `[LICENSE:1-21]()`

```mermaid
graph LR
    A["GabrielCirligCopyright"] -->|GrantsTerms| B["MITLicense"]
    B -->|Permits| C["UseModifyDistributeSublicense"]
    B -->|Disclaims| D["ASISWarrantyAndLiability"]
```
Sources: `[LICENSE:1-21]()`

---

# Page: Dependencies and Ignored Artifacts

# Dependencies and Ignored Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [requirements.txt](requirements.txt)

</details>



This page outlines the third-party package dependencies required to run Katalina, defined in `requirements.txt`, alongside the repository hygiene and exclusion policy enforced by `.gitignore`. These configurations ensure reproducible environments and prevent transient binary files, test assets, and build caches from being committed to version control.

## 1. Python Package Dependencies

Katalina relies on a minimal set of pinned third-party Python packages for binary structure parsing, cryptographic operations, and utility helpers. These are specified in `requirements.txt` [requirements.txt:1-4]().

| Package | Version Pin | Role in Katalina |
| :--- | :--- | :--- |
| `kaitaistruct` | `0.10` | Provides the runtime library for parsing binary formats using Kaitai Struct declarative specifications. |
| `pycryptodome` | `3.18.0` | Powers native cryptographic mocks (e.g., AES decryption pipelines in `mocks.py`). |
| `more-itertools` | `8.10.0` | Supplies advanced iterator building blocks for instruction stream handling and decoding. |
| `typing_extensions` | `4.5.0` | Backports modern type hinting features for broader Python version compatibility (Python >= 3.10). |

```mermaid
graph TD
    A["Katalina Engine"] --> B["kaitaistruct==0.10"]
    A --> C["pycryptodome==3.18.0"]
    A --> D["more-itertools==8.10.0"]
    A --> E["typing_extensions==4.5.0"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```

*Title: Dependency Architecture*

Sources: [requirements.txt:1-4]()

---

## 2. Repository Hygiene and Ignored Artifacts

The `.gitignore` file [.gitignore:1-163]() establishes strict rules to keep the working tree clean of binary artifacts, local build environments, and temporary IDE files. 

### Key Exclusion Categories

1. **Dalvik Bytecode & Assets**: 
   - `*.dex`: Prevents compiled Android executable files from being checked into the repository [.gitignore:1-1()].
   - `assets/`: Excludes local input files, unpacking directories, or test sample folders [.gitignore:2-2()].
2. **Python Bytecode & Caches**:
   - `__pycache__/`, `*.py[cod]`, `*$py.class`: Ignores compiled python byte-compiled files [.gitignore:5-7()].
3. **Virtual Environments**:
   - `.env`, `.venv`, `env/`, `venv/`: Blocks local python virtual environments from tracking installed site-packages [.gitignore:125-132()].
4. **IDE & Tooling Meta**:
   - `.idea/`, `.vscode/`, `.mypy_cache/`: Excludes editor-specific configurations and static analysis caches [.gitignore:3-3(), .gitignore:144-146()].

```mermaid
graph TD
    Git["Git Repository (.gitignore)"] --> Dex["Binary Artifacts (*.dex, *.so)"]
    Git --> Assets["Input Assets (assets/)"]
    Git --> PyCache["Python Caches (__pycache__/, *.py[cod])"]
    Git --> Env["Virtual Environments (.venv/, venv/)"]
    Git --> Ide["IDE & Type Checkers (.idea/, .mypy_cache/)"]

    style Git fill:none,stroke:#000,stroke-width:2px
    style Dex fill:none,stroke:#000,stroke-width:1px
    style Assets fill:none,stroke:#000,stroke-width:1px
    style PyCache fill:none,stroke:#000,stroke-width:1px
    style Env fill:none,stroke:#000,stroke-width:1px
    style Ide fill:none,stroke:#000,stroke-width:1px
```

*Title: Exclusion Classification Flow*

Sources: [.gitignore:1-163]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dex.py](dex.py)
- [helpers.py](helpers.py)
- [instructions.py](instructions.py)
- [mocks.py](mocks.py)
- [vm.py](vm.py)

</details>



## Purpose and Scope
This page defines the core terminology, data structures, and architectural abstractions used across the Katalina Dalvik bytecode emulator codebase. It links high-level concepts (such as execution states, binary file formats, and emulation helpers) directly to their implementing classes, functions, and files in the repository.

---

## 1. DEX (Dalvik Executable)
The binary container format optimized for the Dalvik Virtual Machine (`.dex`), housing Android application classes, methods, fields, and bytecode. In Katalina, the DEX file structure is parsed using Kaitai Struct definitions [dex.py:1-30]().

- **Key Class**: `Dex` [dex.py:18-](), `Dex.HeaderItem` [dex.py:52-]().
- **Role**: Serves as the immutable metadata and bytecode container read during VM initialization [vm.py:22-23]().

```mermaid
graph TD
    A["FileBytes"] --> B["Dex.__init__"]
    B --> C["Dex.HeaderItem"]
    C --> D["Dex.MapList"]
    C --> E["Dex.ClassDefs"]
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```
*Figure 1: Natural Language Space to Code Entity Space mapping for DEX parsing structures.*

Sources: `dex.py:1-30`, `dex.py:52-93`, `vm.py:22-23`

---

## 2. FQCN & FQFN
- **FQCN (Fully Qualified Class Name)**: The absolute path and name of a Java/Android class, expressed in Dalvik descriptor format (e.g., `Ljava/lang/String;`).
- **FQFN (Fully Qualified Function Name)**: A fully qualified method identifier combining the class name, method name, and prototype descriptor [vm.py:70-71]().

- **Key Function**: `VM.get_fqfn(m_id)` [vm.py:70-71]() which formats `self.dex.method_ids[m_id]` into readable signatures.
- **Usage**: Employed extensively by the logging handler and mock dispatch engine to track execution traces.

Sources: `vm.py:70-71`, `mocks.py:16`

---

## 3. Registers (`v`) and Wide Registers
- **Registers (`v`)**: Virtual CPU registers allocated per method frame, represented as a Python list `method.v` inside the execution context.
- **Wide Registers**: 64-bit values (such as `long` and `double`) that span two adjacent register indices (`vA` and `vA + 1`). 
- **Implementation**: Handled explicitly during move, return, and math operations to prevent truncation [instructions.py:135-143](), [instructions.py:166-174](), [instructions.py:201-205]().

```mermaid
graph TD
    A["InstructionExecution"] --> B["Move.execute"]
    A --> C["Return.execute"]
    B --> D["WideRegisterSplit vA and vA+1"]
    C --> E["WideReturnTuple (vA, vA+1)"]

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```
*Figure 2: Register width handling across execution flows.*

Sources: `instructions.py:135-143`, `instructions.py:166-174`, `instructions.py:201-205`

---

## 4. Nibble
A 4-bit quantity packed two to a byte within Dalvik instruction streams.
- **Key Functions**: `nibble_at()` [helpers.py:13-14](), `lsb()` [helpers.py:5-6](), and `msb()` [helpers.py:9-10]().
- **Role**: Used by `Instruction.decode_args_by_format()` to unpack operand specifiers and register indexes from compact bytecode representations [instructions.py:35-80]().

Sources: `helpers.py:1-15`, `instructions.py:35-80`

---

## 5. Clinit (`<clinit>`)
The static class initializer method in Java bytecode (`<clinit>`).
- **Key Location**: `VM.call_method_by_id()` [vm.py:151-154]().
- **Role**: Automatically invoked by the VM the first time a class is referenced or instantiated, ensuring static fields and blocks are initialized before execution proceeds [vm.py:151-154]().

Sources: `vm.py:148-154`

---

## 6. Denylist (`deny_list`)
A security/performance filter mechanism that prevents the emulator from stepping into specific heavy or recursive methods.
- **Key Variable**: `deny_list` in `VM.__init__` [vm.py:21](), stored as `self.method_denylist` [vm.py:37]().
- **Role**: Checked prior to invoking external or internal method calls [vm.py:118-122](); matching methods return `None` immediately.

Sources: `vm.py:21`, `vm.py:37`, `vm.py:118-122`

---

## 7. Mock (`try_to_mock_method`)
A native Python substitution for standard Java/Android library methods that cannot or should not be emulated instruction-by-instruction.
- **Key Function**: `try_to_mock_method` [mocks.py:19-](), invoked from `VM.call_method_at_offset()` [vm.py:113]().
- **Role**: Intercepts unresolvable or native API calls (e.g., `String.valueOf`, `Base64.decode`), executes equivalent Python logic, and writes return values to `memory.last_return` [mocks.py:19-188]().

Sources: `mocks.py:1-188`, `vm.py:113`

---

## 8. ALU (Arithmetic Logic Unit)
The central helper module executing mathematical, logical, and bitwise shift operations for Dalvik instructions.
- **Key Function**: `alu_op(op, operand, b, c)` [helpers.py:38-111]().
- **Role**: Handles addition, subtraction, multiplication, division, modulo, bitwise AND/OR/XOR, and logical/arithmetic shifts with explicit 32-bit and 64-bit boundaries [helpers.py:50-96]().

Sources: `helpers.py:38-111`

---

## 9. VLQ (Variable Length Quantity) / LEB128
A compression format used in DEX files to store integers of varying magnitudes using variable numbers of bytes.
- **Key Dependency**: `vlq_base128_le.py` imported by `dex.py:15`().
- **Role**: Decodes delta-encoded indices (such as method index diffs in class definitions) within binary table structures.

Sources: `dex.py:15`, `vlq_base128_le.py`

---

## 10. Map List (`MapList`)
A structural table of contents contained within a DEX file header.
- **Key Class**: `Dex.MapList` [dex.py:94-106]().
- **Role**: Specifies the exact offsets, sizes, and types of all major sections (string IDs, type IDs, method IDs, class definitions) inside the binary file.

Sources: `dex.py:94-106`