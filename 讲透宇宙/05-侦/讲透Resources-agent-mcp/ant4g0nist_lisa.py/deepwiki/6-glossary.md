<!-- source: DeepWiki mcp.deepwiki.com · repo ant4g0nist/lisa.py · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lisa.py](lisa.py)
- [server_generated.py](server_generated.py)

</details>



## Purpose and Scope
This page defines key terms, architectural concepts, binary analysis primitives, protocol components, and LLDB internals used throughout `lisa.py` and its associated MCP integration. Each entry provides technical context and code pointers to locate implementations within the repository.

---

## 1. AI and Communication Protocols

* **MCP (Model Context Protocol)**: An open standard protocol that enables AI models (such as Claude) to securely interact with local debugging tools and data sources. In this project, MCP bridges LLDB debugging capabilities to LLMs via a dedicated bridge process [`README.md:1-12`]().
* **FastMCP**: A high-level Python framework built on top of the Model Context Protocol that simplifies creating MCP servers by exposing decorated Python functions as tools [`README.md:20-20`]().
* **JSON-RPC 2.0**: A stateless, lightweight remote procedure call (RPC) protocol encoded in JSON. Used by the embedded server in `lisa.py` to forward commands from the MCP bridge to the active LLDB session [`README.md:10-10`]().
* **`@jsonrpc`**: A Python decorator used within `lisa.py` to register debugger methods as JSON-RPC endpoints.
* **`TypedDict`**: A typing construct from Python's `typing` module used in `server_generated.py` to define dictionary structures with specific key types and value types, ensuring strict type-safety for tool inputs and outputs [`server_generated.py:5-63`]().
* **`server_generated.py`**: An auto-generated module containing `TypedDict` data models and `@mcp.tool()` wrappers that expose LLDB debugging commands to FastMCP clients [`server_generated.py:1-154`]().
* **`lldbinit` (`~/.lldbinit`)**: The initialization file read by LLDB upon startup, where users load `lisa.py` via `command script import lisa.py` [`README.md:70-83`]().

### Diagram: AI and Protocol Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ClaudeDesktopClient"]
        B["MCPBridgeProcess"]
    end
    subgraph "CodeEntitySpace"
        C["server_generated.py"]
        D["lisa.py"]
        E["HTTPServer"]
    end
    A -->|"FastMCP Protocol"| B
    B -->|"subprocess stdio"| C
    C -->|"JSON-RPC Request"| E
    E -->|"JSONRPCHandler"| D
```
Sources: `README.md:1-157`, `server_generated.py:1-154`, `lisa.py:1-6540`

---

## 2. Binary Formats and Security Auditing

* **Mach-O**: The native file format for executables, object code, shared libraries, and core dumps on macOS and iOS. Parsed extensively within `lisa.py` for binary inspection and security auditing.
* **Load Command**: Metadata structures residing immediately after the Mach-O header that dictate how the kernel or dynamic linker loads the binary into virtual memory (e.g., `LC_LOAD_DYLIB`, `LC_SEGMENT_64`).
* **NList**: The structure used within Mach-O symbol tables (`LC_SYMTAB`) to store symbol names, types, section indices, and memory addresses.
* **Skinny / Universal Binary**: A skinny binary targets a single CPU architecture (e.g., `x86_64` or `arm64`), whereas a universal (fat) binary contains multiple architecture slices under a single fat header.
* **`checksec`**: A security auditing mechanism implemented in `lisa.py` that inspects Mach-O binaries and active targets for binary hardening mitigations.
* **PIE (Position Independent Executable)**: A compiler and linker hardening feature ensuring code can be loaded at a randomized base address in memory, working alongside ASLR.
* **Stack Canary**: A randomized cryptographic token placed on the stack prior to a function's return address to detect stack-based buffer overflows before function epilogue execution.
* **ARC (Automatic Reference Counting)**: A compiler feature that automatically inserts retain/release calls to manage object lifetimes in Objective-C and Swift.
* **NX (No-Execute) / W^X**: A memory protection feature ensuring that memory regions (such as the stack and heap) cannot be simultaneously writable and executable.
* **ASLR (Address Space Layout Randomization)**: A defense mechanism that randomly offsets the memory locations of program code, stack, heap, and libraries across executions.

---

## 3. Disassembly, Execution, and Exploitability Analysis

* **Capstone**: A multi-architecture disassembly framework utilized by `lisa.py`'s architecture classes and the `csdis` command for low-level instruction decoding [`lisa.py:20-20`]().
* **`SBTarget` / `SBFrame`**: Core classes in LLDB's Python Scripting API representing a debugging target (executable and loaded modules) and a stack frame within an active thread execution context.
* **Program Counter (`PC`)**: The CPU register holding the memory address of the instruction currently being executed by the active thread.
* **Stop Reason**: An LLDB status indicator explaining why a thread halted execution (e.g., breakpoint hit, watchpoint trigger, signal, or exception).
* **`EXC_BAD_ACCESS`**: A Mach kernel exception indicating that a thread attempted to access an invalid memory address (e.g., null pointer dereference or unmapped memory).
* **Exploitability Heuristic**: Algorithmic classification rules implemented in the `exploitable` command of `lisa.py` to evaluate crash severity and determine whether a fault state represents a potentially exploitable vulnerability based on registers, disassembly, and access types.

### Diagram: Binary Inspection and Exploit Analysis Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["BinaryInspection"]
        B["ExploitAnalysis"]
    end
    subgraph "CodeEntitySpace"
        C["checksec"]
        D["MachOParser"]
        E["exploitable"]
        F["CapstoneDecoder"]
    end
    A -->|"Load Commands & NList"| D
    A -->|"Security Properties"| C
    B -->|"Stop Reason & EXC_BAD_ACCESS"| E
    B -->|"Instruction Decoding"| F
```
Sources: `lisa.py:1-6540`, `README.md:1-157`