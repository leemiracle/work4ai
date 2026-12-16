# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fridump.py](fridump.py)

</details>



Fridump is an open-source memory dumping utility built upon the Frida framework [README.md:1-2]. Designed for penetration testers and application developers, it enables the extraction of accessible memory regions from processes running on various target platforms, including Android, iOS, and desktop operating systems [README.md:2]. By leveraging Frida's instrumentation capabilities, Fridump attaches to a target process, enumerates its virtual memory mappings, and reads byte arrays from specified protection rings without requiring native core dump generation.

The codebase is organized into a modular structure centered around execution orchestration, memory dumping logic, and post-processing helpers.

## Repository Layout

The repository consists of a core orchestrator script and companion modules that handle memory writing and utility functions:

* `fridump.py`: The primary entry point. It defines the command-line interface via `MENU()` [fridump.py:24-45], establishes the Frida session [fridump.py:72-79], injects the JavaScript memory agent [fridump.py:103-117], and iterates over memory ranges to perform the dump [fridump.py:129-146].
* `dumper.py`: Contains helper functions responsible for writing memory buffers to disk (`dump_to_file`) and chunking memory segments that exceed size thresholds (`splitter`) [fridump.py:140-144].
* `utils.py`: Houses support routines including terminal progress bar rendering (`printProgress`), message logging (`on_message`), and ASCII string extraction (`strings`) [fridump.py:116, fridump.py:146, fridump.py:157].

```mermaid
graph TD
  UserCLI["User CLI Input"] --> FridumpPy["fridump.py (MENU)"]
  FridumpPy --> FridaSession["Frida Session Attach"]
  FridaSession --> FridaAgent["JavaScript RPC Agent"]
  FridaAgent --> DumperPy["dumper.py (dump_to_file / splitter)"]
  DumperPy --> UtilsPy["utils.py (strings / printProgress)"]
```
Sources: [README.md:1-2](), [fridump.py:24-45](), [fridump.py:72-79](), [fridump.py:103-117](), [fridump.py:140-144](), [fridump.py:157]()

## Sub-Topics and Child Pages

Fridump's execution pipeline is divided into setup, command configuration, memory extraction, and post-processing. Detailed documentation for specific operational phases can be found in the following child pages:

* **Getting Started & Installation**: Covers environment prerequisites, installing the Frida Python package, setting up `frida-server` on mobile devices, locating target PIDs using `frida-ps`, and executing a basic memory dump. For details, see [Getting Started & Installation](#1.1).
* **CLI Reference**: Details all command-line arguments and flags (`-o`, `-U`, `-v`, `-r`, `-s`, `--max-size`), explaining their configuration parsing within `MENU()` [fridump.py:24-45]. For details, see [CLI Reference](#1.2).

```mermaid
graph TD
  Overview["Overview (Parent Page 1)"] --> Child1["1.1 Getting Started & Installation"]
  Overview --> Child2["1.2 CLI Reference"]
  Child1 --> CodeFlow["fridump.py Execution Pipeline"]
  Child2 --> ArgParsing["fridump.py: MENU()"]
```
Sources: [fridump.py:24-45](), [README.md:4-36]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Overview & Scope

This page covers the prerequisites, installation steps, device configuration (`frida-server` execution on Android and iOS), process identification (`frida-ps`), and running the first memory dump using Fridump. Fridump relies on the Frida instrumentation framework to attach to target processes, enumerate memory ranges, and extract data [README.md:1-60]().

---

## Prerequisites & Installation

To run Fridump, you need:
1. Python environment with the `frida` package installed [README.md:48-55]().
2. The corresponding `frida-server` binary running on the target device (Android/iOS) or local host [README.md:48-50]().

### Python Dependencies
Install Frida via `pip`:
```bash
pip install frida
```[README.md:51-54]()

### Cloning Fridump
Clone the repository and verify the CLI help menu:
```bash
git clone https://github.com/Nightbringer21/fridump.git
cd fridump
python fridump.py -h
```[README.md:42-46]()

---

## Setting Up Target Devices

### Android Setup
1. Download the appropriate `frida-server` binary for your device's architecture from the official Frida releases.
2. Push and execute `frida-server` on the device with root privileges [README.md:61]():
```bash
adb push frida-server /data/local/tmp/
adb shell "chmod 755 /data/local/tmp/frida-server"
adb shell "su -c '/data/local/tmp/frida-server &'"
```

### iOS Setup
1. Add the Frida repository to your jailbroken device's package manager (Cydia/Sileo).
2. Install **Frida** package, which automatically registers and starts `frida-server` as a daemon via launchd.

---

## Finding Target PIDs and Process Names

Before running Fridump, you must identify the target process name or PID using Frida's enumeration utilities.

* **List local processes:**
  ```bash
  frida-ps
  ```[README.md:25-27]()
* **List USB-connected device processes (Android/iOS):**
  ```bash
  frida-ps -U
  ```[README.md:28-30]()

---

## Performing Your First Dump

Once `frida-server` is active and the target process is identified, invoke `fridump.py`. 

### Example Commands

* **Dump an iOS application over USB:**
  ```bash
  fridump -U Safari
  ```[README.md:32-34]()

* **Dump an Android application over USB and automatically extract strings:**
  ```bash
  fridump -U -s com.example.WebApp
  ```[README.md:35]()

* **Dump local application read-only memory into a custom directory:**
  ```bash
  fridump -r -o /path/to/custom_dir process_name
  ```[README.md:36]()

### Execution Flow Diagram

The following diagram illustrates the initial setup and attachment workflow between the host running Fridump and the target device running `frida-server`.

```mermaid
graph TD
    A["HostMachine"] -->|"frida-ps -U"| B["USBDevice"]
    B -->|"frida-server"| C["TargetProcess"]
    A -->|"fridump.py -U process"| C
    C -->|"Memory Ranges"| A
    style A node
    style B node
    style C node
```
Sources: [README.md:9-36](), [README.md:48-61]()

---

Sources: [README.md:1-75]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fridump.py](fridump.py)

</details>



## Purpose and Scope

This document provides a technical reference for all command-line interface (CLI) flags supported by Fridump. It details how options are parsed via `argparse` inside the `MENU()` function and how these arguments configure runtime variables (`APP_NAME`, `DIRECTORY`, `USB`, `DEBUG_LEVEL`, `STRINGS`, `MAX_SIZE`, and `PERMS`) in `fridump.py`.

Sources: `[fridump.py:24-66]()`, `[README.md:9-23]()`

---

## Argument Parsing Architecture (`MENU()`)

The entrypoint script utilizes Python's `argparse.ArgumentParser` inside the `MENU()` function to process command-line parameters [fridump.py:24-45](). 

```mermaid
graph TD
    A["CLI Command"] --> B["MENU()"]
    B --> C["argparse.ArgumentParser"]
    C --> D["argparse.Namespace (args)"]
    D --> E["Runtime Configurations"]

    subcode: "Code Entities"
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```
*Diagram: CLI parsing architecture bridging user input to internal namespace.*

Sources: `[fridump.py:24-45]()`

---

## Detailed Flag Reference

The following table summarizes the arguments handled by `MENU()` [fridump.py:24-45]() and their corresponding variable mappings in `fridump.py`:

| Flag | Argument Type | Default Value | Mapped Variable | Description |
|---|---|---|---|---|
| `process` | Positional | N/A | `APP_NAME` | Target process name or PID for injection [fridump.py:30-31](), [fridump.py:53]() |
| `-o`, `--out` | String (`dir`) | `dump` | `DIRECTORY` | Output directory path for memory dumps [fridump.py:32-33](), [fridump.py:83-97]() |
| `-U`, `--usb` | Boolean Flag | `False` | `USB` | Attach to target process via USB device interface [fridump.py:34-35](), [fridump.py:72-73]() |
| `-v`, `--verbose` | Boolean Flag | `False` | `DEBUG_LEVEL` | Sets logging level to `logging.DEBUG` [fridump.py:36-37](), [fridump.py:64-66]() |
| `-r`, `--read-only` | Boolean Flag | `False` | `PERMS` | Changes memory permission filter from `rw-` to `r--` [fridump.py:38-39](), [fridump.py:59-62]() |
| `-s`, `--strings` | Boolean Flag | `False` | `STRINGS` | Triggers regex-based ASCII string extraction post-dump [fridump.py:40-41](), [fridump.py:151-160]() |
| `--max-size` | Integer (`bytes`) | `20971520` (20MB) | `MAX_SIZE` | Maximum threshold before chunking a memory range [fridump.py:42-43](), [fridump.py:122-123]() |

Sources: `[fridump.py:24-66]()`, `[README.md:9-23]()`

---

## Natural Language Space to Code Entity Space

The following diagram maps high-level user commands to internal code variables and functions inside `fridump.py`.

```mermaid
graph TD
    NL1["Target Process Name"] --> CE1["APP_NAME = arguments.process"]
    NL2["USB Device Switch (-U)"] --> CE2["USB = arguments.usb"]
    NL3["Read-Only Flag (-r)"] --> CE3["PERMS = 'r--'"]
    NL4["Max Size Threshold (--max-size)"] --> CE4["MAX_SIZE = arguments.max_size"]
    NL5["Strings Flag (-s)"] --> CE5["STRINGS = arguments.strings"]
    NL6["Output Directory (-o)"] --> CE6["DIRECTORY = arguments.out"]

    CE1 --> CE7["frida.attach / frida.get_usb_device"]
    CE2 --> CE7
    CE3 --> CE8["script.exports.enumerate_ranges"]
    CE4 --> CE9["dumper.splitter"]
    CE5 --> CE10["utils.strings"]
    CE6 --> CE11["os.makedirs / os.path.join"]

    subcode: "Mapping Natural Language to Code Entities"
    style NL1 fill:none
    style CE1 fill:none
```
*Diagram: Mapping CLI flags from Natural Language Space to execution logic.*

Sources: `[fridump.py:24-160]()`, `[README.md:9-37]()`

---

## Configuration and Validation Logic

Once `arguments = MENU()` returns the parsed namespace [fridump.py:50](), `fridump.py` executes conditional checks:

1. **Permissions (`PERMS`)**: Defaults to `'rw-'`. If `arguments.read_only` is true, it switches to `'r--'` [fridump.py:59-62]().
2. **Logging (`DEBUG_LEVEL`)**: Defaults to `logging.INFO`. If `arguments.verbose` is true, it switches to `logging.DEBUG` [fridump.py:56](), [fridump.py:64-66]().
3. **Directory Resolution (`DIRECTORY`)**: If `-o` is provided, the script validates that the directory exists using `os.path.isdir()`. If omitted, it defaults to `./dump`, creating it via `os.makedirs()` if missing [fridump.py:83-97]().
4. **Max Size Threshold (`MAX_SIZE`)**: Validates and overrides `20971520` bytes if `--max-size` is explicitly supplied [fridump.py:122-123]().

Sources: `[fridump.py:50-97]()`, `[fridump.py:122-123]()`

---

# Page: Architecture & Dump Pipeline

# Architecture & Dump Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dumper.py](dumper.py)
- [fridump.py](fridump.py)

</details>



The purpose of this page is to outline the end-to-end execution flow of `fridump`, transitioning from command-line argument parsing to establishing a Frida session, injecting the JavaScript agent, enumerating memory regions, and executing the dumping and chunking pipeline. 

As a parent page, this document provides a high-level architectural overview. Detailed technical mechanics are delegated to the child pages:
- [Frida Session & Agent Script](#2.1)
- [Memory Region Enumeration & Permissions](#2.2)
- [Writing Dumps to Disk](#2.3)

---

## End-to-End Pipeline Overview

The execution pipeline orchestrates control flow between Python and the target process via Frida's runtime bindings. Below is the mapping between conceptual pipeline steps and the underlying code entities.

```mermaid
graph TD
    sub5["Natural Language Space"]
    sub6["Code Entity Space"]

    CLI["Argument Parsing"] -->|Calls| MENU["MENU() in fridump.py:24-45"]
    Session["Session Attach"] -->|Invokes| Attach["frida.attach / frida.get_usb_device().attach in fridump.py:69-80"]
    AgentInject["Agent Injection"] -->|Loads JS| Script["script = session.create_script in fridump.py:103-117"]
    Enum["Range Enumeration"] -->|Calls RPC| Ranges["agent.enumerate_ranges in fridump.py:120"]
    Dump["Memory Dumping"] -->|Routes via size check| Dumper["dumper.dump_to_file or dumper.splitter in fridump.py:138-144"]

    style CLI fill:#fff,stroke:#000,stroke-width:1px
    style MENU fill:#fff,stroke:#000,stroke-width:1px
    style Session fill:#fff,stroke:#000,stroke-width:1px
    style Attach fill:#fff,stroke:#000,stroke-width:1px
    style AgentInject fill:#fff,stroke:#000,stroke-width:1px
    style Script fill:#fff,stroke:#000,stroke-width:1px
    style Enum fill:#fff,stroke:#000,stroke-width:1px
    style Ranges fill:#fff,stroke:#000,stroke-width:1px
    style Dump fill:#fff,stroke:#000,stroke-width:1px
    style Dumper fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `[fridump.py:24-144]()`

---

## 2.1. Frida Session & Agent Script

The tool initiates execution by parsing user options via `MENU()` [fridump.py:24-45]() and establishing a connection to the target process. Depending on the `-U`/`--usb` flag, it attaches locally or over USB [fridump.py:72-75](). Once attached, a Frida script containing JavaScript RPC exports (`enumerateRanges` and `readMemory`) is injected into the process space [fridump.py:103-117]().

For deep technical details on device attachment, JavaScript RPC export handlers, and message callback logging, see [Frida Session & Agent Script](#2.1).

Sources: `[fridump.py:24-45]`, `[fridump.py:69-80]`, `[fridump.py:103-117]()`

---

## 2.2. Memory Region Enumeration & Permissions

After loading the script, `fridump` invokes `agent.enumerate_ranges(PERMS)` [fridump.py:120]() to query memory segments matching specific access permissions. By default, it requests `rw-` permissions [fridump.py:59]`, or `r--` if `--read-only` is provided [fridump.py:61-62]`. Each returned range includes a base address and a size, which determine how the tool iterates through the process memory space [fridump.py:129-132]().

```mermaid
graph TD
    Start["Start Iteration"] --> CheckSize{"size > MAX_SIZE?"}
    CheckSize -->|Yes| Split["dumper.splitter() in dumper.py:21-39"]
    CheckSize -->|No| Dump["dumper.dump_to_file() in dumper.py:6-18"]
    Split --> Progress["Update Progress Bar"]
    Dump --> Progress
    Progress --> Next["Next Range"]

    style Start fill:#fff,stroke:#000,stroke-width:1px
    style CheckSize fill:#fff,stroke:#000,stroke-width:1px
    style Split fill:#fff,stroke:#000,stroke-width:1px
    style Dump fill:#fff,stroke:#000,stroke-width:1px
    style Progress fill:#fff,stroke:#000,stroke-width:1px
    style Next fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `[fridump.py:59-62]`, `[fridump.py:120]`, `[fridump.py:129-146]`, `[dumper.py:6-39]()`

For further details on permission filtering, threshold constraints, and exception tracking via `mem_access_viol`, see [Memory Region Enumeration & Permissions](#2.2).

Sources: `[fridump.py:59-62]`, `[fridump.py:120]`, `[fridump.py:129-146]()`

---

## 2.3. Writing Dumps to Disk

As memory regions are evaluated, their sizes are checked against `MAX_SIZE` (defaulting to 20,971,520 bytes) [fridump.py:42-43, 58](). If a region exceeds this limit, `dumper.splitter()` divides the region into smaller chunks [fridump.py:138-141](). Otherwise, `dumper.dump_to_file()` reads the memory buffer via the Frida agent and writes out `_dump.data` files into the specified output directory [dumper.py:6-18]().

For detailed chunking arithmetic, file naming conventions, and access violation handling, see [Writing Dumps to Disk](#2.3).

Sources: `[fridump.py:42-43]`, `[fridump.py:58]`, `[fridump.py:138-144]`, `[dumper.py:6-39]()`

---

# Page: Frida Session & Agent Script

# Frida Session & Agent Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fridump.py](fridump.py)
- [utils.py](utils.py)

</details>



## Purpose and Scope
This page details the implementation of the Frida session attachment, the configuration and injection of the Frida agent script, and the RPC export interface used by `fridump` to interact with target processes. It covers device/USB connection handling, JavaScript-side memory querying via `Process.enumerateRangesSync` and `Memory.readByteArray`, and Python-side asynchronous messaging management via `utils.on_message`.

---

## Session Attachment and Device Connection
Before injecting any agent script, `fridump` establishes a Frida session with the target process (`APP_NAME`). Depending on whether the `-U` / `--usb` command-line flag is set, the tool chooses between a USB-connected device or a local process.

```python
try:
    if USB:
        session = frida.get_usb_device().attach(APP_NAME)
    else:
        session = frida.attach(APP_NAME)
except Exception as e:
    print("Can't connect to App. Have you connected the device?")
    logging.debug(str(e))
    sys.exit()
```
*Sources: `fridump.py:69-80`*

---

## Agent Script & RPC Exports
Once the `session` object is initialized, `fridump` compiles and injects a JavaScript agent using `session.create_script()`. This script defines an `rpc.exports` object exposing two core functions to Python:
1. `enumerateRanges(prot)`: Wraps Frida's `Process.enumerateRangesSync(prot)` to fetch memory regions matching the requested permission mask (`PERMS`).
2. `readMemory(address, size)`: Wraps Frida's `Memory.readByteArray(ptr(address), size)` to read raw bytes from a target memory address.

```python
script = session.create_script(
    """'use strict';

    rpc.exports = {
      enumerateRanges: function (prot) {
        return Process.enumerateRangesSync(prot);
      },
      readMemory: function (address, size) {
        return Memory.readByteArray(ptr(address), size);
      }
    };

    """)
script.on("message", utils.on_message)
script.load()

agent = script.exports
ranges = agent.enumerate_ranges(PERMS)
```
*Sources: `fridump.py:103-120`, `utils.py:32-34`*

---

## Message Handling
The Python runtime registers an event listener on the injected script using `script.on("message", utils.on_message)`. The `utils.on_message` function handles asynchronous messages and data payloads sent back from the Frida agent environment:

```python
def on_message(message, data):
   print("[on_message] message:", message, "data:", data)
```
*Sources: `utils.py:31-34`*

---

## Architecture & Data Flow

The following sequence diagram illustrates the initialization of the Frida session, injection of the agent script, invocation of RPC methods, and handling of messages between Python and the target process.

```mermaid
sequenceDiagram
    participant CLI as "fridump.py"
    participant Frida as "frida"
    participant Target as "TargetProcess"
    participant Agent as "AgentScript"
    participant Utils as "utils.py"

    CLI->>Frida: frida.get_usb_device().attach(APP_NAME) / frida.attach(APP_NAME)
    Frida-->>CLI: return frida.core.Session
    CLI->>Frida: session.create_script(JavaScript)
    Frida->>Target: Inject Script
    CLI->>Agent: script.on("message", utils.on_message)
    CLI->>Agent: script.load()
    Agent-->>CLI: script.exports (agent)
    CLI->>Agent: agent.enumerate_ranges(PERMS)
    Agent->>Target: Process.enumerateRangesSync(prot)
    Target-->>Agent: Memory Ranges List
    Agent-->>CLI: ranges
    Target--)Agent: Post message / Log
    Agent--)Utils: utils.on_message(message, data)
```
*Sources: `fridump.py:69-120`, `utils.py:31-34`*

---

## Code Entity Association

The mapping between architectural components described in natural language and their concrete Python/JavaScript symbols is summarized below:

| Component Role | Symbol / Code Entity | File Location |
| :--- | :--- | :--- |
| CLI Argument Parser | `MENU()` | `fridump.py:24-45` |
| Frida Session Handle | `session` | `fridump.py:70-75` |
| JavaScript Agent Payload | `script` (string template) | `fridump.py:103-115` |
| RPC Memory Range Enumeration | `enumerateRanges` | `fridump.py:107-109` |
| RPC Memory Read | `readMemory` | `fridump.py:110-112` |
| Message Handler Callback | `utils.on_message` | `utils.py:32-34` |
| Export Proxy Interface | `agent` | `fridump.py:119` |

*Sources: `fridump.py:24-119`, `utils.py:31-34`*

---

# Page: Memory Region Enumeration & Permissions

# Memory Region Enumeration & Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fridump.py](fridump.py)

</details>



This page covers section 2.2 of the fridump wiki, detailing how memory regions are filtered, enumerated, and handled based on access permissions and size constraints.

## Purpose and Scope

The memory region enumeration and permissions subsystem is responsible for discovering target process memory mappings that match desired access flags (`rw-` or `r--`), iterating over these ranges via Frida's runtime instrumentation agent, respecting maximum size thresholds, and managing tracking states such as `mem_access_viol`. 

Fridump controls what memory is scraped by negotiating permission strings through an injected JavaScript agent, fetching memory ranges synchronously, and distributing them either directly to disk dumping functions or via chunking splitters if they exceed defined size limits.

---

## 1. Memory Permission Configurations (`PERMS`)

Fridump configures memory accessibility using the `PERMS` variable, which determines whether the tool inspects writable or read-only memory regions.

* **Default (`rw-`)**: By default, fridump targets read-write memory regions (`PERMS = 'rw-'`) [fridump.py:59](). This captures heaps, stacks, and writable data segments where application state, user inputs, and sensitive plaintext strings reside.
* **Read-Only (`r--`)**: When the `-r` / `--read-only` flag is passed via the CLI, `PERMS` is switched to `'r--'` [fridump.py:61-62](). This expands the dump scope to read-only regions (such as code segments and read-only data sections), increasing the volume of data dumped at the cost of potential access violations.

### Permission Mapping Table

| CLI Flag | Target `PERMS` Value | Description |
| :--- | :--- | :--- |
| Default (none) | `'rw-'` | Read-Write memory (heap, stack, data) [fridump.py:59]() |
| `-r`, `--read-only` | `'r--'` | Read-Only memory (code, constants) [fridump.py:61-62]() |

Sources: `fridump.py:58-63`

---

## 2. Iterating Ranges via Frida Agent

Once the session is initialized, fridump injects a Frida script containing `rpc.exports` [fridump.py:103-115](). The script exposes an `enumerateRanges` function that wraps Frida's `Process.enumerateRangesSync(prot)` API [fridump.py:106-109]().

```mermaid
graph TD
    A["fridump.py: Main Script"] -->|"agent.enumerate_ranges(PERMS)"| B["Frida RPC Export: enumerateRanges"]
    B -->|"Process.enumerateRangesSync(prot)"| C["Target Process Memory Space"]
    C -->|"Returns Array of Ranges"| B
    B -->|"ranges (list of dicts)"| A
    
    subgraph Legend
        P1["File: fridump.py"]
    end
```
*Diagram 1: Memory Range Enumeration Bridge to Code Entities*

Sources: `fridump.py:103-120`

---

## 3. Max-Size Thresholds & Range Dispatching

After receiving the list of memory regions, fridump iterates through every range, extracting its base address (`range["base"]`) and size (`range["size"]`) [fridump.py:129-131](). 

### Maximum Size Constraints
* **Default Threshold**: `MAX_SIZE` defaults to `20971520` bytes (20 MB) [fridump.py:58]().
* **User Override**: If `--max-size` is supplied via the CLI, `MAX_SIZE` is updated accordingly [fridump.py:122-123]().

### Dispatch Logic
If a region's size exceeds `MAX_SIZE`, fridump avoids attempting a single monolithic read that could cause resource exhaustion or crashes. Instead, it delegates the region to `dumper.splitter()` [fridump.py:138-142](). Otherwise, it calls `dumper.dump_to_file()` [fridump.py:143-144]().

```mermaid
graph TD
    A["For each range in ranges"] --> B{{"size > MAX_SIZE?"}}
    B -->|Yes| C["dumper.splitter(agent, base, size, MAX_SIZE, mem_access_viol, DIRECTORY)"]
    B -->|No| D["dumper.dump_to_file(agent, base, size, mem_access_viol, DIRECTORY)"]
    C --> E["Update mem_access_viol & Continue"]
    D --> F["Update mem_access_viol & Increment Progress Counter i"]
    
    subgraph Sources
        S1["fridump.py:129-146"]
    end
```
*Diagram 2: Memory Range Inspection and Dispatch Pipeline*

Sources: `fridump.py:129-146`

---

## 4. `mem_access_viol` Tracking

During memory reading and dumping operations, access violations or unreadable memory segments may trigger exceptions within the Frida agent or host script. Fridump tracks these occurrences using the `mem_access_viol` state variable [fridump.py:99]().

* **Initialization**: `mem_access_viol` starts as an empty string [fridump.py:99]().
* **State Propagation**: Both `dumper.splitter()` and `dumper.dump_to_file()` accept `mem_access_viol` as a parameter and return its updated state [fridump.py:140-144]().
* **Error Logging**: When permission or access faults occur during memory reading, the tracking variable captures or reflects errors, allowing the tool to log warnings or debug traces without abruptly terminating the entire dump pipeline.

Sources: `fridump.py:99`, `fridump.py:140-144`

---

## Sources

* `fridump.py`: Lines 58–63, 99, 103–120, 122–123, 129–146

---

# Page: Writing Dumps to Disk

# Writing Dumps to Disk

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dumper.py](dumper.py)

</details>



The purpose of this page is to document the memory dumping persistence pipeline in `fridump`. Specifically, this covers the implementation of `dumper.dump_to_file` and `splitter`, the `_dump.data` file naming convention, memory chunking mechanics for large regions, and the error-handling logic used when encountering memory access violations [dumper.py:1-39]().

---

## 1. File Naming and Persistence (`dump_to_file`)

When a memory region or chunk is targeted for extraction, `dumper.dump_to_file` handles reading the bytes from the target process via the Frida agent and writing them to the local disk [dumper.py:6-17](). 

The function signature and core steps are defined in `dumper.py`:
* **Filename Generation**: The output filename is derived directly from the base address of the memory region using the format `<base>_dump.data` [dumper.py:8]().
* **Memory Extraction**: It invokes `agent.read_memory(base, size)` to fetch the raw byte array from the Frida instrumentation session [dumper.py:9]().
* **File I/O**: The file is opened in binary write mode (`'wb'`) within the specified target `directory` and populated with the extracted byte stream [dumper.py:10-12]().

```mermaid
graph TD
    A["dumper.dump_to_file"] --> B["filename = str(base) + '_dump.data'"]
    B --> C["agent.read_memory(base, size)"]
    C --> D["open(os.path.join(directory, filename), 'wb')"]
    D --> E["f.write(dump)"]
    E --> F["f.close()"]
    
    sub5["Sources: dumper.py:6-17"]
    style sub5 fill:none,stroke:none
```

Sources: [dumper.py:6-17]()

---

## 2. Chunking Logic (`splitter`)

Memory regions discovered during enumeration can occasionally exceed the maximum permitted size threshold (`max_size`) configured via the CLI. To handle regions larger than this threshold without exhausting local resources or causing transmission bottlenecks, `dumper.splitter` splits the region into manageable chunks [dumper.py:21-39]().

The chunking algorithm works as follows:
* It computes the number of full chunks (`times = size / max_size`) and any remainder bytes (`diff = size % max_size`) [dumper.py:22-23]().
* It initializes a running base address `cur_base` parsed from the region's base [dumper.py:28-29]().
* It iterates through the full chunk count, calling `dump_to_file` iteratively for each `max_size` block while incrementing `cur_base` [dumper.py:31-34]().
* If any remainder bytes exist (`diff != 0`), it performs a final `dump_to_file` call for the remaining `diff` size [dumper.py:36-38]().

```mermaid
graph TD
    A["dumper.splitter"] --> B["times = size / max_size"]
    A --> C["diff = size % max_size"]
    B --> D{"time in range(int(times))"}
    D -->|True| E["dump_to_file(agent, cur_base, max_size, error, directory)"]
    E --> F["cur_base = cur_base + max_size"]
    D -->|False| G{"diff != 0"}
    G -->|True| H["dump_to_file(agent, cur_base, diff, error, directory)"]
    
    sub5["Sources: dumper.py:21-39"]
    style sub5 fill:none,stroke:none
```

Sources: [dumper.py:21-39]()

---

## 3. Error Handling and Access Violations

During memory dumping, interacting with unmapped or protected memory ranges can trigger faults within the target process or the Frida bridge. `dumper.dump_to_file` wraps the reading and writing operations in a `try...except` block to capture these exceptions gracefully [dumper.py:7-17]().

* **Exception Catching**: Any exception thrown by `agent.read_memory` or file operations is caught [dumper.py:14]().
* **Debugging & Notification**: The exception message is logged at the debug level using `logging.debug("[!]" + str(e))` and a warning string (`"Oops, memory access violation!"`) is printed to stdout [dumper.py:15-16]().
* **Return State**: The function returns the unmodified `error` counter or accumulator so that the calling loop can track failed regions [dumper.py:17]().

```mermaid
graph TD
    A["agent.read_memory or file write"] --> B{"Exception Thrown?"}
    B -->|Yes| C["logging.debug('[!] ' + str(e))"]
    C --> D["print('Oops, memory access violation!')"]
    D --> E["return error"]
    B -->|No| F["return error (success)"]
    
    sub5["Sources: dumper.py:7-17"]
    style sub5 fill:none,stroke:none
```

Sources: [dumper.py:7-17]()

---

# Page: Utilities & Post-Processing

# Utilities & Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils.py](utils.py)

</details>



The `utils.py` module supplies shared helper functions across `fridump`, managing terminal output updates, post-processing memory dumps for readable ASCII strings, and handling asynchronous messages emitted by the Frida runtime agent. 

```mermaid
graph TD
    TerminalProgressBar["Terminal Progress Bar"] -->|invokes| printProgress["utils.py:printProgress"]
    StringExtraction["ASCII String Extraction"] -->|invokes| strings["utils.py:strings"]
    MessageLogging["Frida Message Handler"] -->|invokes| on_message["utils.py:on_message"]
```
Sources: [utils.py:9-33]()

For specific implementation mechanics, see the child pages:
- [Strings Extraction](#3.1)
- [Progress Reporting & Logging](#3.2)

---

## 3.1 Strings Extraction

Post-processing memory dumps to isolate human-readable text is handled by the `utils.py:strings` function `[utils.py:20-30]()`. When enabled via the `-s` flag, this routine scans generated binary dump files, uses regular expressions to match printable character sequences followed by null terminators, and compiles the results into a centralized file.

For detailed information on regex patterns, minimum length thresholds, and output formats, see [Strings Extraction](#3.1).

Sources: [utils.py:20-30]()

---

## 3.2 Progress Reporting & Logging

To keep users informed during long memory dump operations, `utils.py` provides real-time terminal feedback via `utils.py:printProgress` `[utils.py:9-17]()`. This helper calculates completion percentages and renders a dynamic ASCII progress bar directly to standard output. 

Additionally, asynchronous communication from the injected Frida agent is managed by `utils.py:on_message` `[utils.py:32-33]()`, which intercepts and logs payloads received during script execution.

```mermaid
graph LR
    DumpFile["Binary Dump File"] -->|read by| stringsFunc["utils.py:strings"]
    stringsFunc -->|appends to| StringsTxt["strings.txt"]
    MemoryTask["Memory Dump Task"] -->|updates counter| progressFunc["utils.py:printProgress"]
    progressFunc -->|writes to| Terminal["Terminal Standard Output"]
```
Sources: [utils.py:9-33]()

For detailed information on logging levels, verbose configuration, and terminal progress indicators, see [Progress Reporting & Logging](#3.2).

Sources: [utils.py:9-33]()

---

# Page: Strings Extraction

# Strings Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fridump.py](fridump.py)
- [utils.py](utils.py)

</details>



## Purpose and Scope

Section 3.1 covers the post-processing utility of fridump designed to extract printable ASCII strings from raw memory dump files. Triggered via the command-line interface, this mechanism scans every file generated within the output directory, applies a regular expression to isolate null-terminated or printable byte sequences, and aggregates findings into a centralized `strings.txt` file. The core logic resides in `utils.strings()` [utils.py:20-30] and is orchestrated by the main execution loop in `fridump.py` [fridump.py:151-160].

Sources: [utils.py:20-30](), [fridump.py:151-160]()

---

## Command-Line Activation and File Iteration

When fridump is executed with the `-s` or `--strings` flag, `fridump.py` parses the argument into the `STRINGS` boolean configuration [fridump.py:40-41, 57]. Upon completion of the memory dumping phase, if `STRINGS` evaluates to true, the tool retrieves a listing of all files contained within the output directory via `os.listdir()` [fridump.py:152].

The main script iterates through each file name (`f1`) in the directory list, invoking `utils.strings(f1, DIRECTORY)` for each entry while updating a terminal progress bar via `utils.printProgress()` [fridump.py:156-159].

```mermaid
graph TD
    Start["CLI Execution with -s"] --> CheckFlag{{"STRINGS == True"}}
    CheckFlag -->|"Yes"| ListFiles["files = os.listdir(DIRECTORY)"]
    ListFiles --> Loop["For each file f1 in files"]
    Loop --> CallStrings["utils.strings(f1, DIRECTORY)"]
    CallStrings --> Progress["utils.printProgress()"]
    Progress --> Loop
    CheckFlag -->|"No"| End["Skip Extraction"]
    
    sub: "Code Entity Space"
    Start -.-> FridumpMain["fridump.py:151"]
    ListFiles -.-> OsList["os.listdir()"]
    CallStrings -.-> UtilsStrings["utils.py:20"]
    Progress -.-> PrintProg["utils.printProgress()"]
end
```
*Figure 1: Control flow from CLI argument `-s` to file iteration and string extraction.*

Sources: [fridump.py:40-160](), [utils.py:9-30]()

---

## Implementation of `utils.strings`

The `utils.strings(filename, directory, min=4)` function handles file I/O, pattern matching, and output consolidation [utils.py:20-30]. 

1. **Path Resolution**: It constructs absolute file paths for both the individual memory dump (`path`) and the cumulative results file (`strings_file = os.path.join(directory, "strings.txt")`) [utils.py:21-22].
2. **File Reading**: The target dump file is opened using `encoding='Latin-1'` to safely ingest arbitrary binary byte streams without decoding exceptions [utils.py:23].
3. **Regex Extraction**: It reads the file contents and executes `re.findall("[\x20-\x7E]+\x00", infile.read())` to locate sequences of printable ASCII characters (hex values `0x20` to `0x7E`) terminated by a null byte (`\x00`) [utils.py:24].
4. **Filtering and Persistence**: The resulting list (`str_list`) is iterated, filtering out any matches whose length does not exceed the minimum threshold (`min`, default `4`) [utils.py:26-27]. Valid strings are written to `strings.txt` in append mode (`"a"`) and optionally logged when verbose logging is enabled [utils.py:25, 28-29].

```mermaid
graph TD
    Input["Open Dump File Path"] --> Read["infile.read() with Latin-1 Encoding"]
    Read --> Regex["re.findall('[\x20-\x7E]+\\x00')"]
    Regex --> Iterate["Iterate str_list matches"]
    Iterate --> LengthCheck{{"len(string) > min"}}
    LengthCheck -->|"Yes"| LogDebug["logging.debug(string)"]
    LogDebug --> Write["st.write(string + '\n')"]
    LengthCheck -->|"No"| Skip["Discard String"]
    
    sub: "Code Entity Space"
    Input -.-> OpenPath["utils.py:22"]
    Read -.-> ReadFile["utils.py:23"]
    Regex -.-> ReFind["utils.py:24"]
    Write -.-> WriteSt["utils.py:29"]
end
```
*Figure 2: Data transformation pipeline inside `utils.strings`.*

Sources: [utils.py:20-30]()

---

## Logging and Output Integration

During extraction, if the `-v` / `--verbose` flag was specified at startup, `DEBUG_LEVEL` is set to `logging.DEBUG`, causing each extracted string that passes length validation to be emitted to standard error via `logging.debug(string)` [fridump.py:36-37, 64-66; utils.py:28]. All matching strings across all processed dump files are systematically appended to the single `strings.txt` artifact in the target output directory [utils.py:21, 25].

Sources: [fridump.py:36-66](), [utils.py:21-29]()

---

# Page: Progress Reporting & Logging

# Progress Reporting & Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fridump.py](fridump.py)
- [utils.py](utils.py)

</details>



## Purpose & Scope
This page covers the implementation details of progress tracking and logging mechanisms within `fridump`. It details the configuration of logging levels via command-line arguments, the initialization of the Python `logging` module, and the text-based progress bar (`printProgress`) used during memory dumping and string extraction phases.

Sources: `[fridump.py:36-67]`, `[utils.py:9-17]()`

---

## Logging Configuration & Verbose Mode

The logging behavior of `fridump` is controlled primarily by the `-v` / `--verbose` command-line flag defined in `MENU()` (`[fridump.py:36-37]()`). By default, the logging level is set to `logging.INFO` (`[fridump.py:56]()`). If the user supplies the verbose flag, `DEBUG_LEVEL` is elevated to `logging.DEBUG` (`[fridump.py:64-65]()`).

The configuration is applied globally using Python's standard `logging` library (`[fridump.py:66]()`):

```python
logging.basicConfig(format='%(levelname)s:%(message)s', level=DEBUG_LEVEL)
```

Throughout the dumping process, diagnostic details—such as base addresses, region sizes, splitting notifications, and extracted strings—are emitted using `logging.debug(...)` (`[fridump.py:133-139]`, `[utils.py:28]()`). When verbose mode is inactive, these debug messages are suppressed, leaving only standard informational output and progress metrics visible on the terminal.

### Diagram: Verbose Mode and Logging Pipeline
```mermaid
graph TD
    A["User CLI Input"] -->|"-v / --verbose"| B["MENU() [fridump.py:24-45]"]
    B --> C["arguments.verbose check [fridump.py:64-65]"]
    C -->|True| D["DEBUG_LEVEL = logging.DEBUG [fridump.py:65]"]
    C -->|False| E["DEBUG_LEVEL = logging.INFO [fridump.py:56]"]
    D --> F["logging.basicConfig [fridump.py:66]"]
    E --> F
    F --> G["Runtime Debug Logging [fridump.py:133-139]"]
```
Sources: `[fridump.py:24-67]`, `[fridump.py:133-139]`, `[utils.py:28]()`

---

## Terminal Progress Bar (`printProgress`)

To provide visual feedback during long-running operations—specifically memory region dumping and string extraction—`fridump` uses the `printProgress` helper function located in `utils.py` (`[utils.py:9-17]()`).

### Implementation Details

The `printProgress` function accepts current iteration counts, totals, customizable prefixes/suffixes, decimal precision, and total bar width:

```python
def printProgress (times, total, prefix ='', suffix ='', decimals = 2, bar = 100):
    filled = int(round(bar * times / float(total)))
    percents = round(100.00 * (times / float(total)), decimals)
    bar = '#' * filled + '-' * (bar - filled)
    sys.stdout.write('%s [%s] %s%s %s\r' % (prefix, bar, percents, '%', suffix)),
    sys.stdout.flush()
    if times == total:
        print("\n")
```

- **Calculation:** `filled` calculates the number of `#` characters proportional to completion. `percents` calculates the completion percentage (`[utils.py:10-11]()`).
- **Rendering:** It writes directly to `sys.stdout` using carriage return (`\r`) to overwrite the previous line in the terminal, followed by `sys.stdout.flush()` (`[utils.py:13-14]()`).
- **Completion:** When `times == total`, a trailing newline (`\n`) is printed to finalize the progress block (`[utils.py:15-16]()`).

### Call Sites

`printProgress` is invoked in two primary locations:
1. **Memory Dump Loop:** After successfully writing a memory range to disk, the counter `i` is incremented and progress is reported out of total ranges `l` (`[fridump.py:145-146]()`):
   ```python
   utils.printProgress(i, l, prefix='Progress:', suffix='Complete', bar=50)
   ```
2. **String Extraction Loop:** When `-s` / `--strings` is enabled, progress is tracked across all generated files in the output directory (`[fridump.py:158-159]()`):
   ```python
   utils.printProgress(i, l, prefix='Progress:', suffix='Complete', bar=50)
   ```

### Diagram: Progress Reporting Data Flow
```mermaid
graph TD
    A["Memory/String Iteration Loop [fridump.py:129]"] -->|Increment i [fridump.py:145] | B["printProgress Call [utils.py:9]"]
    B --> C["Calculate filled & percents [utils.py:10-11]"]
    C --> D["Construct string buffer [utils.py:12]"]
    D --> E["sys.stdout.write with carriage return \r [utils.py:13]"]
    E --> F["sys.stdout.flush [utils.py:14]"]
    F --> G{"times == total? [utils.py:15]"}
    G -->|Yes| H["Print newline \n [utils.py:16]"]
    G -->|No| I["Continue loop"]
```
Sources: `[utils.py:9-17]`, `[fridump.py:129-146]`, `[fridump.py:158-159]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dumper.py](dumper.py)
- [fridump.py](fridump.py)
- [utils.py](utils.py)

</details>



## Purpose and Scope

This section defines the key technical terms, variables, configuration flags, and runtime constructs used across the `fridump` codebase. It serves as a definitive reference mapping natural language concepts and architectural terms to their precise code implementations in `fridump.py`, `dumper.py`, and `utils.py`.

Sources: [fridump.py:1-160](), [dumper.py:1-39](), [utils.py:1-33]()

---

## Core Code Entities and Runtime Terms

### Agent (`agent`)
* **Definition**: The Frida scripting interface proxy object exposed via `script.exports` in Python, allowing synchronous calls from the host script into the injected JavaScript runtime environment.
* **Code Reference**: Defined in `fridump.py` at line 119 (`agent = script.exports`), initialized after loading the script injected into the target process [fridump.py:103-120]().

Sources: [fridump.py:103-120]()

### RPC Export (`rpc.exports`)
* **Definition**: JavaScript functions defined inside the injected Frida script block under `rpc.exports` that can be invoked remotely from Python. Fridump exposes two primary exports: `enumerateRanges` (wrapping `Process.enumerateRangesSync`) and `readMemory` (wrapping `Memory.readByteArray`).
* **Code Reference**: Defined inside the script string passed to `session.create_script()` in `fridump.py` [fridump.py:106-113]().

Sources: [fridump.py:106-113]()

### Permissions (`PERMS`)
* **Definition**: A configuration string filtering memory regions based on their protection flags. By default, it is set to `rw-` (Read-Write), but can be toggled to `r--` (Read-Only) via command-line arguments.
* **Code Reference**: Configured in `fridump.py` [fridump.py:59-62](), passed to `agent.enumerate_ranges(PERMS)` [fridump.py:120]().

Sources: [fridump.py:59-62](), [fridump.py:120]()

### Maximum Size (`MAX_SIZE`)
* **Definition**: The maximum allowable size (in bytes) for a single memory dump file. If a memory region exceeds `MAX_SIZE`, it is routed to the chunking logic. The default threshold is `20971520` bytes (20 MB).
* **Code Reference**: Initialized in `fridump.py` at line 58 (`MAX_SIZE = 20971520`) and optionally overridden via command-line arguments [fridump.py:42-43](), [fridump.py:122-123]().

Sources: [fridump.py:42-43](), [fridump.py:58](), [fridump.py:122-123]()

### Splitter (`dumper.splitter`)
* **Definition**: A utility function responsible for breaking down memory regions whose size exceeds `MAX_SIZE` into smaller sequential chunks, computing offsets, and invoking `dump_to_file` iteratively.
* **Code Reference**: Implemented in `dumper.py` [dumper.py:21-39]() and invoked from `fridump.py` [fridump.py:140-141]().

Sources: [dumper.py:21-39](), [fridump.py:140-141]()

### Memory Access Violation Tracker (`mem_access_viol`)
* **Definition**: A state variable tracking exception occurrences during memory reads. When `Memory.readByteArray` hits an unmapped or protected address, the exception is caught, logged, and handled without crashing the entire dump pipeline.
* **Code Reference**: Initialized in `fridump.py` at line 99 (`mem_access_viol = ""`), updated across `dumper.dump_to_file()` [dumper.py:6-17]() and `dumper.splitter()` [dumper.py:21-39]().

Sources: [fridump.py:99](), [dumper.py:6-17]()

### Frida Server (`frida-server`)
* **Definition**: The native daemon component that must run with root/elevated privileges on target mobile devices (Android/iOS) to allow the Frida host framework to communicate and inject into target processes.
* **Code Reference**: Documented as a prerequisite in `README.md` [README.md:50](), [README.md:61]().

Sources: [README.md:50](), [README.md:61]()

### USB Device (`USB`)
* **Definition**: A boolean flag (`-U`, `--usb`) indicating whether the target application runs on a physical device connected via USB rather than the local host environment.
* **Code Reference**: Parsed via `MENU()` [fridump.py:34-35]() and evaluated during session attachment using `frida.get_usb_device().attach(APP_NAME)` [fridump.py:72-73]().

Sources: [fridump.py:34-35](), [fridump.py:72-73]()

### Strings Output File (`strings.txt`)
* **Definition**: The text file generated when the `-s` / `--strings` flag is enabled, containing all ASCII string sequences extracted from the generated memory dump files using regular expressions.
* **Code Reference**: Generated by `utils.strings()` in `utils.py` [utils.py:20-30](), where `strings_file = os.path.join(directory, "strings.txt")` [utils.py:21]().

Sources: [utils.py:20-30]()

### Dump Directory (`DIRECTORY`)
* **Definition**: The target filesystem directory where all binary memory dump files (`*_dump.data`) and post-processed artifacts (`strings.txt`) are stored. Defaults to a `./dump` subfolder in the current working directory or a custom path supplied via `-o`.
* **Code Reference**: Configured and validated in `fridump.py` [fridump.py:83-97](), and passed as `directory` to dumping functions [dumper.py:6](), [dumper.py:21]().

Sources: [fridump.py:83-97](), [dumper.py:6](), [dumper.py:21]()

---

## Natural Language to Code Entity Mappings

Diagram 1 bridges high-level glossary terms to their concrete code identifiers across the codebase.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A1["Agent Proxy"]
        A2["RPC Function Exports"]
        A3["Chunk Splitter"]
        A4["Strings Extraction"]
    end

    subgraph CodeEntitySpace
        B1["script.exports_fridump.py"]
        B2["rpc.exports_fridump.py"]
        B3["dumper.splitter_dumper.py"]
        B4["utils.strings_utils.py"]
    end

    A1 -->|maps_to| B1
    A2 -->|maps_to| B2
    A3 -->|maps_to| B3
    A4 -->|maps_to| B4
```
Sources: [fridump.py:106-120](), [dumper.py:21-39](), [utils.py:20-30]()

---

## Runtime Variable Lifecycle

Diagram 2 illustrates how CLI inputs translate into configuration variables and flow through the execution pipeline.

```mermaid
graph TD
    CLI["MENU_fridump.py"] -->|arguments.max_size| MS["MAX_SIZE_fridump.py"]
    CLI -->|arguments.read_only| PR["PERMS_fridump.py"]
    PR -->|passed_to| ER["agent.enumerate_ranges_fridump.py"]
    ER -->|returns| RNG["ranges_array_fridump.py"]
    RNG -->|size > MAX_SIZE| SPLIT["dumper.splitter_dumper.py"]
    RNG -->|size <= MAX_SIZE| DUMP["dumper.dump_to_file_dumper.py"]
    SPLIT -->|calls| DUMP
    DUMP -->|writes| FILE["_dump.data_dumper.py"]
```
Sources: [fridump.py:42-62](), [fridump.py:120-146](), [dumper.py:6-39]()

---

## Summary Reference Table

| Term | Code Symbol / Function | File Path | Role / Description |
| :--- | :--- | :--- | :--- |
| **Agent** | `script.exports` | `fridump.py` [fridump.py:119-120]() | Proxy object executing remote JavaScript RPC calls. |
| **RPC Export** | `rpc.exports` | `fridump.py` [fridump.py:106-113]() | JS functions exposing `enumerateRanges` and `readMemory`. |
| **PERMS** | `PERMS` | `fridump.py` [fridump.py:59-62]() | Filter string for memory range permissions (`rw-` or `r--`). |
| **MAX_SIZE** | `MAX_SIZE` | `fridump.py` [fridump.py:58]() | Threshold in bytes triggering chunked dumping. |
| **Splitter** | `dumper.splitter()` | `dumper.py` [dumper.py:21-39]() | Slices oversize memory ranges into chunks. |
| **Memory Violation** | `mem_access_viol` | `fridump.py` [fridump.py:99]() | Tracks and catches read access exceptions. |
| **USB Device** | `USB` | `fridump.py` [fridump.py:34-35]() | Enables USB device target attachment via Frida. |
| **Strings Extraction** | `utils.strings()` | `utils.py` [utils.py:20-30]() | Regex-based ASCII pattern scanner saving to `strings.txt`. |
| **Dump Directory** | `DIRECTORY` | `fridump.py` [fridump.py:83-97]() | Output destination folder for dumps and artifacts. |

Sources: [fridump.py:34-120](), [dumper.py:6-39](), [utils.py:20-30]()