<!-- source: DeepWiki mcp.deepwiki.com · repo sensepost/objection · page 7 Memory Operations · fetched 2026-11-16 -->

# Memory Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/generic/memory.ts](agent/src/generic/memory.ts)
- [agent/src/rpc/memory.ts](agent/src/rpc/memory.ts)
- [objection/commands/memory.py](objection/commands/memory.py)
- [tests/commands/test_memory.py](tests/commands/test_memory.py)

</details>



This document describes the memory inspection and manipulation capabilities in objection. These operations allow security researchers to examine loaded modules, dump memory regions, search for and replace patterns, and write arbitrary bytes to memory addresses in mobile applications.

## Memory Operations Overview

Objection provides a set of generic memory operations that work across both iOS and Android platforms. These operations leverage the Frida instrumentation toolkit to interact with the memory of the target application via an RPC bridge connecting the Python CLI host and the TypeScript Frida agent.

```mermaid
---
title: "Memory Operations Architecture"
---
flowchart TD
    subgraph "Python CLI Host"
        CLI["CLI Interface"] --> MemoryCommands["Memory Commands\nobjection/commands/memory.py"]
        MemoryCommands --> StateConnection["State Connection"]
    end
    subgraph "Frida Agent"
        StateConnection -->|"RPC"| MemoryRPC["Memory RPC\nagent/src/rpc/memory.ts"]
        MemoryRPC --> FridaMemoryAPI["Frida Memory API\nagent/src/generic/memory.ts"]
    end
    FridaMemoryAPI --> AppMemory["Target Application Memory"]
```
Sources: [objection/commands/memory.py](), [agent/src/generic/memory.ts](), [agent/src/rpc/memory.ts]()

---

## 7.1. Memory Dump and Inspection

Objection allows inspecting process memory by enumerating loaded modules, listing their exports, and dumping memory regions (such as all `rw-` ranges or specific regions starting from a base address). To prevent overwhelming the RPC channel when transferring large buffers, large memory regions are split into manageable chunks using a defined `BLOCK_SIZE` strategy (`40960000` bytes).

For detailed information on `dump_all`, `dump_from_base`, `BLOCK_SIZE` chunking, `list_modules`, `list_exports` with JSON output, and the agent-side `NativePointer`/`Process.enumerateRanges` implementation, see [Memory Dump and Inspection](#7.1).

Sources: [objection/commands/memory.py:107-287](), [agent/src/generic/memory.ts:3-29](), [agent/src/rpc/memory.ts:5-8]()

---

## 7.2. Memory Search and Patch

Beyond passive inspection, objection supports active memory analysis through pattern searching (supporting hex patterns with wildcards, string searches, and offset-only output) as well as memory patching via pattern replacement and direct byte writing. These utilities leverage Frida's `Memory.scanSync` engine on the agent side alongside string-to-hex conversion helpers.

For detailed information on `find_pattern` (`--string`, `--offsets-only`), `replace_pattern`, `write` commands, and the `Memory.scanSync` agent implementation, see [Memory Search and Patch](#7.2).

Sources: [objection/commands/memory.py:290-387](), [agent/src/generic/memory.ts:31-63](), [agent/src/rpc/memory.ts:9-11]()

---

## Function Reference

| Command | Description | Arguments |
|---------|-------------|-----------|
| `memory list modules` | Lists loaded modules | `[--json <file>]` |
| `memory list exports` | Lists exports from a module | `<module_name> [--json <file>]` |
| `memory dump all` | Dumps all writable memory | `<local_destination>` |
| `memory dump from_base` | Dumps memory from an address | `<base_address> <size> <local_destination>` |
| `memory search` | Searches for patterns | `"<pattern>" [--string] [--offsets-only]` |
| `memory replace` | Replaces patterns | `"<search_pattern>" "<replace_value>" [--string-pattern] [--string-replace]` |
| `memory write` | Writes bytes to memory | `"<address>" "<pattern>" [--string]` |

Sources: [objection/commands/memory.py]()

---

