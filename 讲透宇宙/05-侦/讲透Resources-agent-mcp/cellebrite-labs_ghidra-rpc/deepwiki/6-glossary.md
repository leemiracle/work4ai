<!-- source: DeepWiki mcp.deepwiki.com · repo cellebrite-labs/ghidra-rpc · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [SKILL.md](SKILL.md)
- [docs/internals.md](docs/internals.md)
- [ghidra_rpc/server/tools/search.py](ghidra_rpc/server/tools/search.py)

</details>



## Purpose and Scope

This page provides exact definitions and code pointers for core domain terms, architecture classes, and Ghidra API concepts used throughout the `ghidra-rpc` codebase. It serves as a technical reference linking high-level reverse engineering terminology to concrete classes, functions, and modules within `ghidra_rpc/`.

---

## 1. Core Architectural & JVM Terms

### PyGhidra
The Python-to-Java bridge package (`pyghidra`) that initializes a Ghidra JVM instance inside a CPython process, enabling direct interaction with Ghidra's API via Jython/JPype-like bindings.
- **Code Pointer**: Initialized in `ghidra_rpc/server/launcher.py` [ghidra_rpc/server/launcher.py:1-60]().

### GPR
Ghidra Project Repository file extension (`.gpr`). Represents a persistent multi-binary workspace managed by Ghidra's project system.
- **Code Pointer**: Referenced as `project_gpr` in session persistence config `ghidra_rpc/session.py:1-50]().

### ProgramInfo
A server-side wrapper container holding a loaded Ghidra `Program` instance alongside its associated `FlatProgramAPI` handle and metadata.
- **Code Pointer**: Defined in `ghidra_rpc/server/context.py` [ghidra_rpc/server/context.py:20-65]().

### DecompilerPool
A managed pool of decompiler client instances (`DecompInterface`) used to service parallel or reentrant decompilation queries safely across connection threads.
- **Code Pointer**: Defined in `ghidra_rpc/server/context.py` [ghidra_rpc/server/context.py:120-180]().

### CodeBrowser
Ghidra's primary GUI tool plugin interface. In GUI execution mode, the daemon discovers open programs by querying the active `CodeBrowser` tool instance.
- **Code Pointer**: Managed via `GuiContext` in `ghidra_rpc/server/context.py` [ghidra_rpc/server/context.py:200-280]().

### EDT (Swing Event Dispatch Thread)
Java's single-threaded execution context for UI operations. `GuiContext` dispatches navigation and tool commands onto the EDT using `SwingUtilities`.
- **Code Pointer**: Used in GUI invocation routines within `ghidra_rpc/server/context.py` [ghidra_rpc/server/context.py:220-250]() and `ghidra_rpc/server/_gui_launcher.py` [ghidra_rpc/server/_gui_launcher.py:1-40]().

Diagram: Natural Language Space to Code Entity Space - Server Context Architecture

```mermaid
graph TD
    UserConcept[""User Analysis Request""] --> Dispatcher[""server/main.py:handle_request""]
    Dispatcher --> Context[""context.py:HeadlessContext / GuiContext""]
    Context --> ProgramHolder[""context.py:ProgramInfo""]
    Context --> DecompPool[""context.py:DecompilerPool""]
    ProgramHolder --> ProgramAPI[""FlatProgramAPI""]
    ProgramHolder --> GhidraProgram[""ghidra.program.model.listing.Program""]
```
Sources: [ghidra_rpc/server/main.py:1-80](), [ghidra_rpc/server/context.py:20-280]()

---

## 2. Transport & State Terms

### Session
A persistent record tracking active daemon configurations, project paths, socket endpoints, and installation directories.
- **Code Pointer**: Defined in `ghidra_rpc/session.py` [ghidra_rpc/session.py:1-75]().

### Socket Descriptor / Endpoint
The local IPC communication channel. On POSIX systems, this is a Unix domain socket (`/tmp/ghidra-rpc-<hash>.sock`). On Windows, where `AF_UNIX` is unreliable in standard Python builds, it is a token-authenticated loopback TCP port descriptor.
- **Code Pointer**: Managed in `ghidra_rpc/transport.py` [ghidra_rpc/transport.py:1-90]().

### Short Name / Storage Identifier
The canonical key or filename assigned to an open program within the project or session registry (e.g., the base filename of the loaded binary).
- **Code Pointer**: Used in binary lookup methods across `ghidra_rpc/server/tools/analysis.py` [ghidra_rpc/server/tools/analysis.py:15-50]().

Diagram: Natural Language Space to Code Entity Space - Transport and Session Registry

```mermaid
graph TD
    ClientCLI[""cli.py:Click Commands""] --> ClientTransport[""client.py:send_request""]
    ClientTransport --> SocketFile[""transport.py:endpoint_directory""]
    SocketFile -->|POSIX| UnixSocket[""AF_UNIX Socket File""]
    SocketFile -->|Windows| TCPToken[""127.0.0.1 TCP + Auth Token""]
    UnixSocket --> DaemonServer[""server/main.py:SocketServer""]
    TCPToken --> DaemonServer
    DaemonServer --> SessionManager[""session.py:Session""]
```
Sources: [ghidra_rpc/transport.py:1-95](), [ghidra_rpc/session.py:1-75](), [ghidra_rpc/server/main.py:1-60]()

---

## 3. Analysis & RE Domain Terms

### P-code / High P-code
Ghidra's intermediate representation (IR) language. Low P-code models machine instructions in fine-grained register/memory micro-operations, while high P-code represents SSA (Static Single Assignment) form utilized by the decompiler.
- **Code Pointer**: Handled in `ghidra_rpc/server/tools/cfg.py` [ghidra_rpc/server/tools/cfg.py:40-110]().

### TMode (Processor Context)
Processor-specific execution state flags (e.g., ARM Thumb vs. ARM mode transition bits) tracked via Ghidra's register context database.
- **Code Pointer**: Retrieved/modified via `ghidra_rpc/server/tools/processor_context.py` [ghidra_rpc/server/tools/processor_context.py:1-60]().

### DTM (DataTypeManager)
Ghidra's Data Type Manager, responsible for organizing and persisting structs, unions, enums, and primitive data types within a project or program archive.
- **Code Pointer**: Implemented in `ghidra_rpc/server/tools/data_types.py` [ghidra_rpc/server/tools/data_types.py:1-90]().

### Correlator & BSim
Binary similarity matching and function correlation engines used in Version Tracking to align functions across different binary builds or compiler versions.
- **Code Pointer**: Wrapped in `ghidra_rpc/server/tools/version_tracking.py` [ghidra_rpc/server/tools/version_tracking.py:20-120]().

### Thunk
A wrapper function whose sole purpose is to forward execution to another target function (often seen in import address table trampolines or redirected calls).
- **Code Pointer**: Queried via function property iterators in `ghidra_rpc/server/tools/analysis.py` [ghidra_rpc/server/tools/analysis.py:60-110]().

### DEX (Dalvik Executable)
Android application bytecode format. Special handling is required when loading multi-dex APK packages to correctly resolve namespace and string symbol structures.
- **Code Pointer**: Documented in workflow guides (`docs/flows/android-apk.md`) and handled through Ghidra's built-in DEX loader framework via `ghidra_rpc/server/tools/analysis.py` [ghidra_rpc/server/tools/analysis.py:20-45]().

Sources: [ghidra_rpc/server/tools/cfg.py:40-110](), [ghidra_rpc/server/tools/processor_context.py:1-60](), [ghidra_rpc/server/tools/data_types.py:1-90](), [ghidra_rpc/server/tools/version_tracking.py:20-120](), [ghidra_rpc/server/tools/analysis.py:20-110]()