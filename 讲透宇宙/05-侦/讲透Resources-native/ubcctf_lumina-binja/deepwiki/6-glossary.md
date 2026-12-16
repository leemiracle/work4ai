<!-- source: DeepWiki mcp.deepwiki.com · repo ubcctf/lumina-binja · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [client.py](client.py)
- [parsing.py](parsing.py)
- [sig/util.py](sig/util.py)
- [type.py](type.py)

</details>



## Purpose and Scope

This section defines key terminology, classes, data structures, and architectural components used throughout the `lumina-binja` codebase. It serves as a technical reference linking high-level concepts to their concrete code implementations in Binary Ninja and the Lumina protocol client.

---

## Core Definitions and Code Mappings

### BinaryView
`BinaryView` is Binary Ninja's core representation of a loaded binary file, providing APIs for reading/writing data, analyzing functions, querying architecture information, and managing types (`[binaryninja:1-1]()`).
- **Sources:** `[client.py:1-1]()`, `[sig/util.py:1-1]()`, `[parsing.py:1-1]()`

### Lumina and LuminaClient
`Lumina` is IDA Pro's metadata sharing server protocol [README.md:2] reimplemented in Python for Binary Ninja. `LuminaClient` (`[client.py:14-140]()`) manages the socket lifecycle, connection state protected by an `rlock` (`[client.py:17-17]()`), and thread-safe RPC dispatch (`[client.py:23-42]()`).
- **Sources:** `[README.md:1-2]()`, `[client.py:14-42]()`

### RPC_TYPE
An enumeration of Remote Procedure Call command codes (such as `RPC_HELO`, `PULL_MD`, `PUSH_MD`) used to communicate with the Lumina server.
- **Sources:** `[client.py:23-26]()`, `[client.py:79-80]()`

### MetadataType Chunks
`MetadataType` defines the categories of function metadata exchanged with Lumina servers (e.g., function names, instruction comments `MetadataType.MD_INSN_CMT`, function comments `MetadataType.MD_FUNC_CMT`, type information `MetadataType.MD_TYPE_INFO`, and stack frame layouts `MetadataType.MD_FRAME_DESC`).
- **Sources:** `[parsing.py:22-151]()`

### PushMdOpt
Push metadata options determining server-side conflict resolution policies when uploading function metadata (e.g., `PushMdOpt.PUSH_OVERRIDE_IF_BETTER`) (`[parsing.py:75-75]()`).
- **Sources:** `[parsing.py:75-75]()`

### tinfo
Type information structures parsed from Lumina payloads (`lumina_structs.tinfo`) that represent function prototypes, return types, parameters, modifiers, and complex types. These are translated into Binary Ninja `Type` objects via `construct_type` (`[type.py:1-91]()`).
- **Sources:** `[type.py:1-91]()`

### maskblock
A hashing mechanism component used in architecture-specific signature generators (e.g., `sig/x86.py`) combining instruction byte blocks and instruction masks for robust cross-disassembler matching.
- **Sources:** `[README.md:8-8]()`, `[parsing.py:41-41]()`

### Sig and ARCH_MAPPING
`Sig` (`[sig/util.py:8-15]()`) is the abstract base class defining the signature generation contract (`calc_func_metadata`). `ARCH_MAPPING` (`[sig/util.py:19-31]()`) is a subscriptable metaclass that lazy-loads architecture-specific signature implementations (such as `X86`) to prevent circular imports.
- **Sources:** `[sig/util.py:1-31]()`

### hexrays_id
A 6-byte binary identifier extracted from a valid Hex-Rays license file (`HEXRAYS_LICENSE`), parsed during initialization and passed to the server during the `RPC_HELO` handshake (`[client.py:68-79]()`).
- **Sources:** `[client.py:68-79]()`

### frsize and frregs
Stack frame parameters (`frsize`: frame size, `frregs`: register save area size) retrieved from metadata chunk `MetadataType.MD_FRAME_DESC` and used to compute stack variable offsets when reconstructing stack frames in Binary Ninja (`[parsing.py:143-150]()`).
- **Sources:** `[parsing.py:143-150]()`

### BackgroundTaskThread
Binary Ninja's background thread utility (`BackgroundTaskThread`) used to execute asynchronous bulk pull (`pull_all_mds`) and push (`push_all_mds`) operations without freezing the main user interface thread (`[client.py:102-119]()`, `[client.py:127-138]()`).
- **Sources:** `[client.py:100-139]()`

### lumina_structs
An underlying package containing construct-based binary layout definitions, binary serialization helpers (`rpc_message_build`, `rpc_message_parse`), and schema definitions for Lumina network packets (`[client.py:4-4]()`, `[parsing.py:7-9]()`).
- **Sources:** `[client.py:4-4]()`, `[parsing.py:7-9]()`

---

## Architecture-to-Code Mappings

The following diagrams bridge natural language concepts to their precise code entities in the codebase.

### Diagram 1: Client and Protocol Architecture

```mermaid
graph TD
    UserCommand["UserCommand"] -->|"calls"| LuminaClient["LuminaClient client.py:14"]
    LuminaClient -->|"send_and_recv_rpc"| RPCType["RPC_TYPE client.py:23"]
    RPCType -->|"rpc_message_build"| LuminaStructs["lumina_structs lumina_structs"]
    LuminaClient -->|"background thread"| BgTask["BackgroundTaskThread client.py:102"]
    BgTask -->|"pull/push all"| ParsingModule["parsing.py parsing.py:90"]
```
Sources: `[client.py:14-138]()`, `[parsing.py:90-112]()`

### Diagram 2: Metadata Extraction and Type Reconstruction Pipeline

```mermaid
graph TD
    Function["Function binaryninja"] -->|"extract_md"| Parsing["parsing.py parsing.py:18"]
    Parsing -->|"calc_func_metadata"| SigBase["Sig sig/util.py:8"]
    SigBase -->|"ARCH_MAPPING"| X86Impl["X86 sig/util.py:23"]
    Parsing -->|"apply_md"| TypeConstruct["construct_type type.py:89"]
    TypeConstruct -->|"basetype_mapping"| TInfo["tinfo lumina_structs.tinfo"]
```
Sources: `[parsing.py:18-151]()`, `[sig/util.py:8-31]()`, `[type.py:1-91]()`