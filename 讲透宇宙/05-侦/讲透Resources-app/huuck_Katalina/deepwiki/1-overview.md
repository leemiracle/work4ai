<!-- source: DeepWiki mcp.deepwiki.com · repo huuck/Katalina · page 1 Overview · fetched 2026-11-16 -->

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

