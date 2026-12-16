<!-- source: DeepWiki mcp.deepwiki.com · repo Nightbringer21/fridump · page 1 Overview · fetched 2026-11-16 -->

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

