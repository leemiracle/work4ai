<!-- source: DeepWiki mcp.deepwiki.com · repo ubcctf/lumina-binja · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__init__.py](__init__.py)

</details>



`lumina-binja` is a Binary Ninja reimplementation of IDA Pro's Lumina metadata-sharing protocol [README.md:1-2](). It enables reverse engineers to collaborate across disassemblers by pulling and pushing function metadata—such as names, comments, signatures, and types—between Binary Ninja and public or private Lumina servers [README.md:6-8]().

This page serves as a high-level parent guide to the `lumina-binja` architecture, summarizing core subsystems and linking to detailed child pages.

## Architecture and Child Pages

The codebase is structured around a central client controller that coordinates network communication, metadata translation, and architecture-specific signature generation. 

The following child pages cover specific aspects of the plugin in detail:
- **Installation and Configuration**: See [Installation and Configuration](#1.1) for details on plugin manifests, Python dependencies (`capstone`, `lumina_structs`), `requirements.txt`, Binary Ninja configuration settings (`lumina.host`, `lumina.port`, `lumina.key`, `lumina.cert`), and Hex-Rays license and TLS certificate requirements [README.md:7]().
- **Plugin Entrypoints and Commands**: See [Plugin Entrypoints and Commands](#1.2) for how `__init__.py` registers settings and `PluginCommand` actions (pull/push current function, pull/push all, reconnect) and wires them to `LuminaClient` [__init__.py:1-28]().
- **Supported Features and Limitations**: See [Supported Features and Limitations](#1.3) for supported metadata types (function names, instruction/function comments, parameter/return types, stack frames) versus unsupported features (structs, enums, variable comments, custom calling conventions) and architecture support status [README.md:6-33]().

### System Architecture Map

The diagram below illustrates how Binary Ninja UI interactions flow through the plugin entrypoints down to the network, translation, and signature generation layers.

```mermaid
graph TD
    subgraph "UI Layer"
        PC["PluginCommands (__init__.py)"]
    end
    subgraph "Core Client"
        LC["LuminaClient (client.py)"]
    end
    subgraph "Subsystems"
        NET["Connection & RPC (connection.py, rpc.py)"]
        TR["Metadata Translation (metadata.py, type.py)"]
        SIG["Signature Generation (sig/)"]
    end
    PC -->|"Invokes actions"| LC
    LC -->|"Network RPC"| NET
    LC -->|"Translate Data"| TR
    LC -->|"Compute Hashes"| SIG
```
Sources: `__init__.py:1-28`, `README.md:1-42`

## Subsystem Overview

| Subsystem | Key Components | Description |
| --- | --- | --- |
| **Plugin Entrypoint** | `__init__.py` [__init__.py:1-28]() | Initializes settings groups (`lumina.host`, `lumina.port`, `lumina.key`, `lumina.cert`) and registers context menu commands. |
| **Client & Protocol** | `client.py`, `connection.py`, `rpc.py` | Manages socket sessions, optional TLS authentication via Hex-Rays license keys, RPC handshakes, and packet serialization. |
| **Metadata Translation** | `metadata.py`, `type.py` | Maps Binary Ninja types, stack frames, and comments to and from Lumina binary chunks. |
| **Signature Generation** | `sig/util.py`, `sig/x86.py` | Computes IDA-compatible function signatures using linear disassembly and block-level MD5 hashing. |

Sources: `__init__.py:1-28`, `README.md:1-42`

---

