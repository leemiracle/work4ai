<!-- source: DeepWiki mcp.deepwiki.com · repo cellebrite-labs/ghidra-rpc · page 2 Client & Transport Layer · fetched 2026-11-16 -->

# Client & Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_rpc/cli.py](ghidra_rpc/cli.py)
- [ghidra_rpc/client.py](ghidra_rpc/client.py)

</details>



## Purpose & Scope

The client and transport layer provides the user-facing and programmatic entry points into the `ghidra-rpc` ecosystem. It bridges external user commands and API calls with the background Ghidra daemon through a robust local IPC mechanism, structured JSON-RPC messaging, and persistent session registries. 

This page serves as a high-level parent overview of the client architecture. For comprehensive implementation details, consult the child pages linked below:
- CLI Command Surface: See [CLI Command Surface](#2.1)
- Wire Protocol & Client Requests: See [Wire Protocol & Client Requests](#2.2)
- IPC Transport (Unix sockets & Windows TCP): See [IPC Transport (Unix sockets & Windows TCP)](#2.3)
- Sessions & Instance Registry: See [Sessions & Instance Registry](#2.4)

---

## 2.1. CLI Command Surface

The Command Line Interface (CLI) is defined using the `click` library in `ghidra_rpc/cli.py` [ghidra_rpc/cli.py:1-153] and acts as the primary operator-facing tool. It processes user input, validates parameters using custom types like `HexInt` [ghidra_rpc/cli.py:18-35], resolves project paths via `_resolve_project` [ghidra_rpc/cli.py:49-60], and standardizes output formatting into JSON streams using `_json_output` and `_json_error` [ghidra_rpc/cli.py:63-71]. 

Daemons and sessions are discovered dynamically by combining registry lookups with local socket file scanning under `_SOCKET_SCAN_DIR` [ghidra_rpc/cli.py:74-146]. For details on group commands, option parameters, and the complete subcommand catalog, see [CLI Command Surface](#2.1).

```mermaid
graph TD
    User["User CLI Input"] --> ClickGroup["cli() [ghidra_rpc/cli.py:149]"]
    ClickGroup --> ResolveProj["_resolve_project() [ghidra_rpc/cli.py:49]"]
    ClickGroup --> CommandRouting["Subcommand (e.g. start, decompile, analyze)"]
    CommandRouting --> OutputHandler["_json_output() / _json_error() [ghidra_rpc/cli.py:63]"]
    
    subgraph "Discovery & Registry"
        ScanDir["_SOCKET_SCAN_DIR [ghidra_rpc/cli.py:46]"] --> Discover["_discover_instances() [ghidra_rpc/cli.py:74]"]
    end
```
*Sources: ghidra_rpc/cli.py:1-149*

---

## 2.2. Wire Protocol & Client Requests

Communication between the client (or CLI) and the running daemon occurs over newline-delimited JSON request and response envelopes implemented in `ghidra_rpc/client.py` [ghidra_rpc/client.py:1-181]. The core request function, `send_request`, serializes commands alongside unique identifiers (`uuid.uuid4()`), handles operation-specific timeout derivation via `_derive_socket_timeout`, and raises explicit exceptions like `DaemonNotRunning` or `DaemonError` when faults occur [ghidra_rpc/client.py:13-134].

To streamline long-running operations or recover from stale states, `send_request_with_auto_restart` transparently attempts background daemon recovery using stored session metadata before retrying the payload [ghidra_rpc/client.py:137-181]. For detailed envelope schemas, network read buffers, and error recovery policies, see [Wire Protocol & Client Requests](#2.2).

```mermaid
graph TD
    ClientReq["Client Request Call"] --> DeriveTimeout["_derive_socket_timeout() [ghidra_rpc/client.py:40]"]
    DeriveTimeout --> TransportConn["transport.connect() [ghidra_rpc/client.py:96]"]
    TransportConn --> SendPayload["send_request() [ghidra_rpc/client.py:64]"]
    SendPayload --> CheckResp{"Response ok?"}
    CheckResp -- "Yes" --> ReturnData["Return Response Dict"]
    CheckResp -- "No" --> RaiseErr["Raise DaemonError [ghidra_rpc/client.py:18]"]
    
    subgraph "Auto-Restart Fallback"
        SendPayload -- "DaemonNotRunning" --> LoadSession["session_mod.load() [ghidra_rpc/client.py:164]"]
        LoadSession --> RestartDaemon["daemon_mod.start_background() [ghidra_rpc/client.py:171]"]
        RestartDaemon --> RetryReq["Retry send_request() [ghidra_rpc/client.py:178]"]
    end
```
*Sources: ghidra_rpc/client.py:1-181*

---

## 2.3. IPC Transport (Unix sockets & Windows TCP)

The transport layer abstracts operating system differences to establish a reliable, secure local communication channel between clients and the daemon runtime. On POSIX-compliant systems, it leverages local `AF_UNIX` domain sockets, while on Windows environments it utilizes token-authenticated loopback TCP socket descriptors. 

This abstraction is encapsulated behind helper utilities that handle connection handshakes and authentication tokens [ghidra_rpc/client.py:96]. For further information on socket descriptor creation, permission tightening, and platform-specific quirks, see [IPC Transport (Unix sockets & Windows TCP)](#2.3).

```mermaid
graph TD
    ConnectCall["transport.connect()"] --> PlatformCheck{"Operating System"}
    PlatformCheck -- "POSIX / Linux / macOS" --> UnixSocket["AF_UNIX Socket File"]
    PlatformCheck -- "Windows" --> WinTCP["Loopback TCP + Auth Token"]
    UnixSocket --> Established["Connected Socket Object"]
    WinTCP --> Established
```
*Sources: ghidra_rpc/client.py:96-106*

---

## 2.4. Sessions & Instance Registry

Managing active Ghidra projects requires tracking state across disparate CLI invocations. The session management system (`ghidra_rpc/session.py`) maintains persistence files, maps socket paths via deterministic hashing of project `.gpr` file locations, and coordinates instance discovery via `session_mod.load_all()`, registry registration, and unregistration hooks [ghidra_rpc/cli.py:101-144]. 

Orphaned daemons are swept up through dynamic scanning of `_SOCKET_SCAN_DIR` [ghidra_rpc/cli.py:46]. For more information on session file formats and registry lifecycle rules, see [Sessions & Instance Registry](#2.4).

```mermaid
graph TD
    LoadAll["session_mod.load_all() [ghidra_rpc/cli.py:101]"] --> RegistryEntries["Active Registry Entries"]
    ScanGlob["_SOCKET_SCAN_DIR.glob() [ghidra_rpc/cli.py:104]"] --> DiscoveredSockets["Raw Socket Files"]
    RegistryEntries --> MergeCandidates["Merge & Deduplicate Candidates"]
    DiscoveredSockets --> MergeCandidates
    MergeCandidates --> ProbeLive["_probe() / ping [ghidra_rpc/cli.py:88]"]
    ProbeLive --> PruneStale["session_mod.unregister() if stale [ghidra_rpc/cli.py:144]"]
```
*Sources: ghidra_rpc/cli.py:38-146*

---

