# Page: Overview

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

# Page: Installation and Configuration

# Installation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__init__.py](__init__.py)
- [plugin.json](plugin.json)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope
This page covers the technical requirements, manifest configuration, dependency specifications, Binary Ninja settings registration, and authentication prerequisites (such as Hex-Rays license files and TLS certificates) required to set up and configure the `lumina-binja` plugin.

---

## 1. Plugin Manifest Specification (`plugin.json`)
The plugin metadata is defined in `plugin.json`, which dictates the operational parameters, platform support, and target Binary Ninja versioning for `lumina-binja`. 

The manifest specifies:
- **Metadata Version & Type**: Core and UI integration.
- **Minimum Binary Ninja Version**: Requires at least version `3509` [plugin.json:35]().
- **Platforms**: Cross-platform support for Darwin, Linux, and Windows [plugin.json:17-21]().
- **Install Instructions**: Automatic package resolution via `requirements.txt` [plugin.json:22-26]().

```json
{
    "pluginmetadataversion": 2,
    "name": "Lumina-Binja",
    "type": ["core", "ui"],
    "minimumbinaryninjaversion": 3509
}
```

```mermaid
graph TD
    PluginJson["plugin.json"] -->|defines| Metadata[PluginMetadataVersion2]
    PluginJson -->|specifies| Platforms["Darwin, Linux, Windows"]
    PluginJson -->|enforces| MinVersion["minimumbinaryninjaversion: 3509"]
    PluginJson -->|triggers| InstallCmd["pip install -r requirements.txt"]
    
    sub5["Sources: plugin.json:1-36"]
    style sub5 fill:none,stroke:none
```
Sources: `plugin.json:1-36`()

---

## 2. Python Dependencies and `requirements.txt`
The plugin relies on external Python packages to parse disassembler outputs and serialize/deserialize Lumina RPC payloads. These are declared in `requirements.txt` and referenced under `dependencies` in the plugin manifest.

- **`capstone>=4.0.2`**: Used by the signature generation subsystem for linear disassembler instruction analysis (`sig/x86.py`).
- **`git+https://github.com/ubcctf/lumina_structs`**: Provides the binary serialization structures and packing logic required to communicate with Lumina servers.

```
capstone>=4.0.2
git+https://github.com/ubcctf/lumina_structs
```

```mermaid
graph TD
    ReqTxt["requirements.txt"] -->|depends_on| Capstone["capstone>=4.0.2"]
    ReqTxt -->|depends_on| LuminaStructs["lumina_structs (GitHub)"]
    PluginJsonDeps["plugin.json"] -->|mirrors| ReqTxt
    
    sub4["Sources: plugin.json:27-32, requirements.txt:1-2"]
    style sub4 fill:none,stroke:none
```
Sources: `plugin.json:27-32`(), `requirements.txt:1-2`()

---

## 3. Binary Ninja Settings Registration (`__init__.py`)
Upon loading, `__init__.py` interacts with Binary Ninja's `Settings` subsystem to register configuration keys under the `lumina` settings group. These settings define how `LuminaClient` establishes network connections.

The registered configuration parameters are:
- `lumina.host`: Host address of the Lumina server (string) [__init__.py:11]().
- `lumina.port`: Port for the Lumina server (string) [__init__.py:12]().
- `lumina.key`: Optional path to the authentication key/license file [__init__.py:13]().
- `lumina.cert`: Optional path to the TLS certificate file [__init__.py:14]().

```python
settings = Settings()

if 'lumina.host' not in settings.keys():
    settings.register_group('lumina', 'Lumina')
    settings.register_setting('lumina.host', '{"title" : "Lumina Host", "description" : "Host address for the Lumina server", "type" : "string"}')
    settings.register_setting('lumina.port', '{"title" : "Lumina Port", "description" : "Port for the Lumina server", "type" : "string"}')
    settings.register_setting('lumina.key',  '{"title" : "Lumina Key", "description" : "Path to the Key file to connect to the Lumina server with, if any", "type" : "string", "optional" : true}')
    settings.register_setting('lumina.cert', '{"title" : "Lumina TLS Certificate", "description" : "Path to the TLS Certificate for the Lumina server, if any", "type" : "string", "optional" : true}')
```

```mermaid
graph TD
    InitPy["__init__.py"] -->|instantiates| SettingsObj["Settings"]
    SettingsObj -->|checks| KeyCheck["lumina.host in keys"]
    KeyCheck -->|registers_group| LuminaGroup["lumina Group"]
    LuminaGroup -->|registers_setting| HostSetting["lumina.host"]
    LuminaGroup -->|registers_setting| PortSetting["lumina.port"]
    LuminaGroup -->|registers_setting| KeySetting["lumina.key"]
    LuminaGroup -->|registers_setting| CertSetting["lumina.cert"]
    HostSetting -->|initializes| ClientInit["LuminaClient"]

    sub3["Sources: __init__.py:4-18"]
    style sub3 fill:none,stroke:none
```
Sources: `__init__.py:4-18`()

---

## 4. Authentication, Hex-Rays License, and TLS Requirements
Connecting to official or protected Lumina servers (such as `lumina.hex-rays.com`) requires valid credentials:

1. **Hex-Rays License Key (`lumina.key`)**: 
   - A valid IDA Pro license file must be provided as the key file configuration parameter. The client parses this license file to extract the 6-byte user/license identifier needed during the `RPC_HELO` handshake.
2. **TLS Certificate (`lumina.cert`)**:
   - Official Hex-Rays Lumina servers require TLS validation using the official certificate (e.g., `lumina-cert-20191010`) [README.md:42](). This certificate path must be assigned to the `lumina.cert` setting.

```mermaid
graph TD
    UserConfig["User Configuration"] -->|supplies| LicenseFile["Hex-Rays License File"]
    UserConfig -->|supplies| TLSCert["TLS Certificate lumina-cert-20191010"]
    LicenseFile -->|mapped_to| SettingKey["lumina.key"]
    TLSCert -->|mapped_to| SettingCert["lumina.cert"]
    SettingKey -->|authenticated_by| LuminaClientConn["LuminaClient Connection Lifecycle"]
    SettingCert -->|secured_by| LuminaClientConn

    sub2["Sources: README.md:42"]
    style sub2 fill:none,stroke:none
```
Sources: `README.md:42`()

---

# Page: Plugin Entrypoints and Commands

# Plugin Entrypoints and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__init__.py](__init__.py)
- [client.py](client.py)

</details>



## Purpose and Scope
This page details the initialization sequence, configuration settings registration, and user-facing command bindings for the `lumina-binja` plugin. It describes how Binary Ninja's plugin system integrates with `__init__.py` [__init__.py:1-28]() and interfaces with the network client (`LuminaClient`) defined in `client.py` [client.py:14-150]().

Sources: `[__init__.py:1-28](), [client.py:14-150]()`

---

## Settings Registration
When the plugin is loaded by Binary Ninja, `__init__.py` checks whether the configuration group `lumina` is already present in the global `Settings` store [__init__.py:6-9](). If absent, it registers a setting group and four configuration options using Binary Ninja's `Settings.register_setting` API [__init__.py:10-14]().

| Setting Key | Type | Description | Optional |
| :--- | :--- | :--- | :--- |
| `lumina.host` | `string` | Host address for the Lumina server | No |
| `lumina.port` | `string` | Port for the Lumina server | No |
| `lumina.key` | `string` | Path to the Hex-Rays license key file | Yes |
| `lumina.cert` | `string` | Path to the TLS certificate file | Yes |

```mermaid
graph TD
    A["Binary Ninja Startup"] --> B["Settings() instance (__init__.py:6)"]
    B --> C{"Check lumina.host exists (__init__.py:9)"}
    C -->|No| D["Register group lumina (__init__.py:10)"]
    D --> E["Register lumina.host (__init__.py:11)"]
    D --> F["Register lumina.port (__init__.py:12)"]
    D --> G["Register lumina.key (__init__.py:13)"]
    D --> H["Register lumina.cert (__init__.py:14)"]
    C -->|Yes| I["Skip registration"]
```
*Figure 1: Settings initialization flow bridging Binary Ninja configuration API to internal keys.*

Sources: `[__init__.py:6-15]()`

---

## Plugin Command Registration and Wiring
Following settings registration, an instance of `LuminaClient` is instantiated [__init__.py:18](), which immediately attempts to connect and perform the handshake with the server [client.py:18](). 

Binary Ninja's `PluginCommand` class is used to register context-menu and command-palette entries [__init__.py:22-28](). These commands bind user interactions to methods on the `LuminaClient` instance, guarded by the validation callback `client.is_valid` [client.py:20-21]() where appropriate.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Pull Current Function"]
        NL2["Push Current Function"]
        NL3["Pull All Functions"]
        NL4["Push All Functions"]
        NL5["Reconnect Server"]
    end

    subgraph "Code Entity Space"
        PC1["PluginCommand.register_for_function"] --> LC1["client.pull_function_md"]
        PC2["PluginCommand.register_for_function"] --> LC2["client.push_function_md"]
        PC3["PluginCommand.register"] --> LC3["client.pull_all_mds"]
        PC4["PluginCommand.register"] --> LC4["client.push_all_mds"]
        PC5["PluginCommand.register"] --> LC5["client.reconnect"]
    end

    NL1 --> PC1
    NL2 --> PC2
    NL3 --> PC3
    NL4 --> PC4
    NL5 --> PC5
```
*Figure 2: Mapping from natural language menu entries to `PluginCommand` code entities and `LuminaClient` methods.*

The registered commands map as follows:
- **`Lumina\Pull current function metadata`**: Bound to `client.pull_function_md` with validator `client.is_valid` [__init__.py:22]()
- **`Lumina\Push current function metadata`**: Bound to `client.push_function_md` with validator `client.is_valid` [__init__.py:23]()
- **`Lumina\Pull all function metadata`**: Bound to `client.pull_all_mds` with validator `client.is_valid` [__init__.py:25]()
- **`Lumina\Push all function metadata`**: Bound to `client.push_all_mds` with validator `client.is_valid` [__init__.py:26]()
- **`Lumina\Reconnect`**: Bound directly to `client.reconnect` without validation constraints [__init__.py:28]()

Sources: `[__init__.py:1-28](), [client.py:14-22]()`

---

## Client Validation and Bulk Execution Flow
The `LuminaClient.is_valid` method checks whether the underlying socket connection exists and verifies that the current function's architecture is supported by checking `ARCH_MAPPING` [client.py:20-21]().

```mermaid
graph TD
    A["User Invokes Command"] --> B["LuminaClient.is_valid(bv, func)"]
    B --> C{"Socket Active?"}
    C -->|No| D["Return False"]
    C -->|Yes| E{"Function Provided?"}
    E -->|No| F["Return True"]
    E -->|Yes| G{"func.arch.name in ARCH_MAPPING?"}
    G -->|Yes| H["Return True"]
    G -->|No| I["Return False"]
```
*Figure 3: Validation logic inside `LuminaClient.is_valid`.*

For bulk operations such as `pull_all_mds` [client.py:96-121]() and `push_all_mds` [client.py:122-139](), the client spawns a background worker inheriting from Binary Ninja's `BackgroundTaskThread` to prevent blocking the UI thread during RPC exchanges.

Sources: `[client.py:20-21](), [client.py:96-139]()`

---

# Page: Supported Features and Limitations

# Supported Features and Limitations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [parsing.py](parsing.py)

</details>



## Purpose and Scope
This page details the implementation status of metadata kinds supported by `lumina-binja`, highlighting which components of IDA Pro's Lumina specification can be serialized and deserialized into Binary Ninja entities, as well as current architectural and protocol limitations. 

---

## Architecture Support Status
`lumina-binja` relies on architecture-specific signature generators mapping to `ARCH_MAPPING` in `[parsing.py:11]()`. Currently, full instruction disassembly and signature calculation are implemented exclusively for x86 and x86_64 architectures [README.md:9-10]. Other architectures, such as ARM and AArch64, are stubbed or unsupported [README.md:11].

| Architecture | Signature Support | Metadata Extraction | Status |
| :--- | :--- | :--- | :--- |
| `x86` / `x86_64` | Supported (`[sig/x86.py]()`) | Fully Operational | Active |
| `ARM` / `AArch64` | Unsupported | Not Implemented | Planned |

Sources: `[README.md:6-13]`, `[parsing.py:11]()`

---

## Supported Metadata Kinds
The plugin bridges several core metadata chunks defined in the Lumina protocol into Binary Ninja's internal representation during push (`[parsing.py:18-53]()`) and pull (`[parsing.py:116-154]()`) operations:

* **Function Names:** Automatically synchronized via `func.name` [parsing.py:45,122].
* **Comments:** 
  * Function-level comments (`MetadataType.MD_FUNC_CMT`, `MetadataType.MD_FUNC_REPCMT`) via `func.comment` [parsing.py:22-25,129-130].
  * Instruction-level comments (`MetadataType.MD_INSN_CMT`, `MetadataType.MD_INSN_REPCMT`) via `func.set_comment_at()` [parsing.py:28-34,125-128].
  * Extra/anterior/posterior comments (`MetadataType.MD_EXTRA_CMT`) via combined string formatting [parsing.py:131-136].
* **Function Type Info (`tinfo`):** Return types, parameter types, and generic calling conventions mapped using `construct_type` (`[type.py]()`) and assigned to `func.function_type` [parsing.py:137-140].
* **Stack Frame Information (`MD_FRAME_DESC`):** Stack variable names, sizes, offsets, and types [README.md:28-31]. Handled by clearing automatic stack variables via `func.delete_auto_stack_var()` and registering user variables via `func.create_user_stack_var()` [parsing.py:141-151].

Sources: `[README.md:14-31]`, `[parsing.py:18-155]`

---

## Unsupported Metadata Kinds and Limitations
Certain metadata categories present in Lumina databases or IDA Pro cannot be fully translated due to Binary Ninja API constraints or Lumina specification limits:

* **Structs and Enums:** Unsupported due to limitations in the current Lumina specification regarding composite type definitions [README.md:32].
* **Variable Comments:** Unsupported natively by Binary Ninja's internal variable comment architecture [README.md:19].
* **Custom Calling Conventions:** While generic calling conventions are parsed, custom calling conventions involving spoiled registers or arbitrary argument storage locations are currently unsupported by Binary Ninja [README.md:23-25].
* **Unrecognized Metadata Chunks:** Any unrecognized chunk types encountered during `apply_md()` are logged and skipped gracefully (`log_debug`) [parsing.py:152-155].

Sources: `[README.md:19-32]`, `[parsing.py:152-155]`

---

## Metadata Translation Mapping

The following diagram illustrates the relationship between Lumina network `MetadataType` protocol chunks and Binary Ninja `Function` API objects during translation (`[parsing.py:18-154]()`).

Title: "Lumina Metadata Chunk Translation Flow"

```mermaid
graph TD
    A["MetadataPayload"] --> B{"ChunkType"}
    B -->|MetadataType.MD_FUNC_CMT| C["FunctionComment"]
    B -->|MetadataType.MD_INSN_CMT| D["InstructionComment"]
    B -->|MetadataType.MD_TYPE_INFO| E["FunctionTypeInfo"]
    B -->|MetadataType.MD_FRAME_DESC| F["StackFrameInfo"]
    
    C -->|extract_md/apply_md| G["Function.comment"]
    D -->|extract_md/apply_md| H["Function.set_comment_at"]
    E -->|construct_type| I["Function.function_type"]
    F -->|stack_var_mapping| J["Function.create_user_stack_var"]
```

Sources: `[parsing.py:18-53]`, `[parsing.py:116-155]`

---

## Natural Language Space to Code Entity Space Mapping

This diagram maps conceptual metadata categories (Natural Language Space) to the actual functions, classes, and protocol structures (Code Entity Space) implemented across the codebase.

Title: "Concept to Code Entity Mapping"

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        N1["FunctionNames"]
        N2["CommentsAndNotes"]
        N3["TypeSignatures"]
        N4["StackVariables"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        C1["extract_md / apply_md"]
        C2["MetadataType.MD_INSN_CMT"]
        C3["construct_type / type.py"]
        C4["delete_auto_stack_var / create_user_stack_var"]
    end

    N1 -->|ProcessedBy| C1
    N2 -->|SerializedAs| C2
    N3 -->|ReconstructedVia| C3
    N4 -->|RemappedBy| C4
```

Sources: `[README.md:14-32]`, `[parsing.py:18-155]`

---

# Page: Lumina Client and Protocol

# Lumina Client and Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client.py](client.py)

</details>



The Lumina client layer handles network communication, socket management, authentication, and RPC serialization between Binary Ninja and a remote IDA Lumina server. Implemented via the `LuminaClient` class in `[client.py:14-19]`, the client abstracts raw TCP/TLS socket streams into structured RPC operations. 

```mermaid
graph TD
    Client["LuminaClient [client.py:14]"] --> Init["__init__ [client.py:15]"]
    Init --> Recon["reconnect [client.py:44]"]
    Client --> Send["send_and_recv_rpc [client.py:23]"]
    Client --> Pull["pull_all_mds [client.py:96]"]
    Client --> Push["push_all_mds [client.py:122]"]

    Sources: client.py:14-139
```

---

## 2.1 Connection Lifecycle and Authentication

For details, see [Connection Lifecycle and Authentication](#2.1).

The connection lifecycle is managed by `reconnect()` in `[client.py:44-90]`, which reads Binary Ninja settings for host, port, TLS certificates, and Hex-Rays license paths. It opens a standard socket connection, optionally wraps it in an `ssl.SSLContext` client stream, and parses local Hex-Rays license files to extract the 6-byte binary identifier (`id`). Following socket setup, it executes an `RPC_HELO` handshake to validate protocol compatibility and authentication parameters with the server.

```mermaid
graph TD
    Settings["Settings [client.py:45]"] --> Socket["socket.connect [client.py:54]"]
    Socket --> TLS["ssl.SSLContext [client.py:58]"]
    TLS --> License["HexraysLicense [client.py:68]"]
    License --> Helo["RPC_HELO [client.py:79]"]

    Sources: client.py:44-90
```

---

## 2.2 RPC Dispatch and Error Recovery

For details, see [RPC Dispatch and Error Recovery](#2.2).

All remote procedure calls are channeled through `send_and_recv_rpc()` defined in `[client.py:23-41]`. Thread-safety is enforced using a reentrant lock (`threading.RLock`) declared in `[client.py:17]` to prevent race conditions during concurrent requests or reconnect sequences. The method serializes requests into binary packets, exchanges them over the socket, and implements single-retry error handling upon encountering a `ConnectionError` or `con.StreamError`.

```mermaid
graph TD
    Call["send_and_recv_rpc [client.py:23]"] --> Lock["threading.RLock [client.py:17]"]
    Lock --> Build["rpc_message_build [client.py:26]"]
    Build --> SendRecv["socket.send / parse [client.py:28-30]"]
    SendRecv --> ErrorCheck["StreamError [client.py:33]"]
    ErrorCheck -->|Retry| Recon["reconnect [client.py:36]"]

    Sources: client.py:17-41
```

---

## 2.3 Pull and Push Workflows

For details, see [Pull and Push Workflows](#2.3).

Bulk and single-function metadata operations are offloaded to background threads using Binary Ninja's `BackgroundTaskThread` API to maintain UI responsiveness. Methods like `pull_all_mds()` (`[client.py:96-120]`) and `push_all_mds()` (`[client.py:122-139]`) iterate over binary functions, batching requests through parsing helpers and evaluating `ResultType` return statuses to report success metrics to the user log.

```mermaid
graph TD
    Workflow["WorkflowDispatch"] --> PullAll["pull_all_mds [client.py:96]"]
    Workflow --> PushAll["push_all_mds [client.py:122]"]
    PullAll --> Thread["BackgroundTaskThread [client.py:102]"]
    PushAll --> PushThread["BackgroundTaskThread [client.py:127]"]
    Thread --> Result["ResultType [client.py:115]"]
    PushThread --> PushResult["ResultType [client.py:136]"]

    Sources: client.py:96-139
```

---

# Page: Connection Lifecycle and Authentication

# Connection Lifecycle and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client.py](client.py)

</details>



## Purpose and Scope
This section details the connection establishment, secure transport wrapping, license parsing, protocol handshaking, and reconnection semantics implemented by `LuminaClient` in `client.py`. It covers how Binary Ninja communicates with a Lumina server, parses Hex-Rays license credentials to satisfy server authentication requirements, and handles network disruptions via thread-safe lock management and automatic single-retry semantics.

---

## Socket Setup and Configuration
The network connection lifecycle is managed entirely by the `LuminaClient` class (`client.py:14-90`). When an instance is initialized, it sets up an internal reentrant lock (`threading.RLock`) to serialize critical sections and immediately invokes `reconnect()` (`client.py:14-19`):

```python
class LuminaClient:
    def __init__(self) -> None:
        self.socket = None
        self.lock = threading.RLock()
        self.reconnect()
```
*(Source: `client.py:14-19`)*

The `reconnect()` method reads server connection parameters from Binary Ninja's configuration settings (`Settings()`), specifically `lumina.host` and `lumina.port` (`client.py:44-54`). It creates a standard TCP socket using Python's built-in `socket` module and initiates a connection to the remote endpoint.

```mermaid
graph TD
    A["Settings()"] -->|Get host/port| B["reconnect()"]
    B -->|socket.socket()| C["TCP Socket"]
    C -->|connect(host)| D["Server Endpoint"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Socket Setup Data Flow*
*(Sources: `client.py:44-55`)*

---

## Optional TLS Context
If a certificate path is configured under `lumina.cert`, `LuminaClient` wraps the raw TCP socket in an SSL/TLS context (`client.py:56-61`). 

```python
cert = s.get_string('lumina.cert')
if cert:
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.load_verify_locations(cert)
    self.socket = context.wrap_socket(self.socket, server_hostname=host[0])
```
*(Source: `client.py:56-61`)*

- `ssl.PROTOCOL_TLS_CLIENT` configures the socket to act as a TLS client.
- `context.load_verify_locations(cert)` loads the trusted certificate authority or server certificate.
- `context.wrap_socket(...)` upgrades the plain TCP socket to an encrypted TLS stream, validating against the configured `lumina.host`.

*(Sources: `client.py:56-61`)*

---

## Hex-Rays License Parsing and 6-Byte ID Extraction
Lumina servers require authentication via a Hex-Rays license file (`lumina.key`). The client reads this file to extract both the raw license data and a specific 6-byte binary identifier (`hexrays_id`) (`client.py:62-78`).

```python
key, id = b'', bytes(6)
try:
    keypath = s.get_string('lumina.key')
    if keypath:
        with open(keypath, 'rb') as kf:
            key = kf.read()
            if key.startswith(b'HEXRAYS_LICENSE'):
                id = bytes.fromhex(key.split(b' IDAPRO')[0].split(b'\n')[-1].replace(b'-', b'').decode())
                if len(id) != 6:
                    id = bytes(6)
                    raise ValueError()
except OSError:
    log.log_warn('Lumina key file path is invalid, ignoring...')
except ValueError:
    log.log_warn('Given Hexrays license file seems malformed, skipping parsing...')
```
*(Source: `client.py:62-78`)*

The parsing algorithm performs the following checks:
1. Verifies the file begins with the `HEXRAYS_LICENSE` magic header (`client.py:68`).
2. Splits the license text around the `IDAPRO` marker to locate the line containing the hardware/license identifier string (`client.py:70`).
3. Strips hyphens and converts the hex string into a 6-byte binary block (`client.py:70`).
4. Validates that the resulting byte array is exactly 6 bytes long; otherwise, it resets the ID to zeroed bytes and raises a `ValueError` (`client.py:71-73`).

*(Sources: `client.py:62-78`)*

---

## RPC_HELO Handshake
Once the socket and cryptographic material are ready, the client performs the initial handshake by transmitting an `RPC_HELO` command (`client.py:79-82`):

```python
resp, msg = self.send_and_recv_rpc(
    RPC_TYPE.RPC_HELO, 
    noretry=True, 
    protocol=2, 
    hexrays_license=key, 
    hexrays_id=id, 
    field_0x36=0
)
if not resp or resp.code != RPC_TYPE.RPC_OK:
    raise ConnectionError('Handshake failed ' + (f'({msg.message})' if resp and resp.code == RPC_TYPE.RPC_FAIL else '(connection failure)'))
```
*(Source: `client.py:79-82`)*

- **Protocol Version**: Set to `2`.
- **License Payloads**: Passes raw `hexrays_license` and the parsed 6-byte `hexrays_id`.
- **Validation**: Expects an `RPC_OK` response code. If the server returns `RPC_FAIL` or the connection drops, a `ConnectionError` is raised, triggering connection teardown (`client.py:80-89`).

*(Sources: `client.py:79-89`)*

---

## Reconnect Semantics and Thread Safety
To ensure thread safety during concurrent operations (such as background pulling or pushing), `LuminaClient` uses a reentrant lock (`threading.RLock`) (`client.py:17`).

```mermaid
graph TD
    subgraph "LuminaClient"
        A["send_and_recv_rpc()"] --> B["threading.RLock"]
        B --> C["rpc_message_build()"]
        C --> D["socket.send()"]
        D --> E["rpc_message_parse()"]
    end
    
    E -->|ConnectionError / StreamError| F["reconnect()"]
    F -->|Close Socket| G["socket.close()"]
    G --> H["socket.connect()"]
    H --> I["RPC_HELO Handshake"]
    I -->|Retry Request| A

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: RPC Dispatch and Reconnect Lifecycle*
*(Sources: `client.py:14-90`)*

When a network operation encounters a `ConnectionError` or `con.StreamError`, `send_and_recv_rpc` catches the exception and checks the `noretry` flag (`client.py:33-38`):

```python
except (ConnectionError, con.StreamError):
    log.log_warn('Disconnected from the Lumina server.' + ('' if noretry else ' Reconnecting...'))
    if not noretry:
        self.reconnect()
        return self.send_and_recv_rpc(code, **kwargs)  # retry
    return (None, None)
```
*(Source: `client.py:33-38`)*

- If `noretry` is `False`, it calls `self.reconnect()` to tear down the stale socket, establish a new TCP/TLS connection, perform the `RPC_HELO` handshake under lock protection, and transparently retry the original RPC command once (`client.py:33-38, 44-90`).
- If `noretry` is `True` (such as during the initial `RPC_HELO` handshake), it bypasses recursive retry loops to prevent infinite recursion on persistent connection failures (`client.py:33-38`).

*(Sources: `client.py:17-90`)*

---

# Page: RPC Dispatch and Error Recovery

# RPC Dispatch and Error Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client.py](client.py)

</details>



## Purpose and Scope
This page documents the RPC dispatch mechanism, thread-safety guarantees, packet serialization, and error recovery strategies implemented in the `lumina-binja` client. It details how `LuminaClient` communicates with Lumina servers via socket streams, serializes and parses packets using `lumina_structs`, maintains thread safety through re-entrant locks (`threading.RLock`), and handles stream drops with single-retry logic.

---

## 1. Thread-Safety via Re-entrant Locks (`RLock`)
Network operations and socket writing within `LuminaClient` are protected against concurrent access from multiple Binary Ninja background threads (such as bulk pull or push tasks). To prevent race conditions while permitting re-entrant execution—such as when the initialization handshake triggers an internal RPC call—`LuminaClient` uses a Python `threading.RLock` [client.py:17].

When `reconnect()` acquires the lock [client.py:46] and subsequently invokes `send_and_recv_rpc(..., noretry=True)` to perform the `RPC_HELO` handshake [client.py:79], standard locks would deadlock. The `RLock` implementation allows the same thread to acquire the lock multiple times safely.

```
+-------------------------------------------------------+
|                LuminaClient.__init__                  |
|                        [client.py:14-19]              |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|               threading.RLock Setup                   |
|                  [client.py:17]                       |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|                 reconnect() called                    |
|                  [client.py:44-90]                    |
+-------------------------------------------------------+
                           |
            (Acquires RLock [client.py:46])
                           |
                           v
+-------------------------------------------------------+
|           send_and_recv_rpc(RPC_HELO)                 |
|                  [client.py:79]                       |
+-------------------------------------------------------+
                           |
           (Re-enters RLock [client.py:25])
                           v
+-------------------------------------------------------+
|             Socket Handshake Completed                |
+-------------------------------------------------------+
```

Sources: `client.py:14-90`

---

## 2. The `send_and_recv_rpc` Dispatch Pipeline
All communication with the remote Lumina server flows through `LuminaClient.send_and_recv_rpc` [client.py:23-42]. This method handles payload construction, wire transmission, response parsing, and error isolation.

The method accepts an `RPC_TYPE` code, an optional `noretry` boolean flag, and arbitrary keyword arguments (`**kwargs`) representing command parameters [client.py:23].

### Data Flow and Execution Steps
1. **Critical Section Entry**: Acquires `self.lock` to ensure atomic socket write and read sequences [client.py:25].
2. **Payload Serialization**: Invokes `rpc_message_build` from `lumina_structs` to serialize the command code and arguments into bytes [client.py:26].
3. **Transmission**: Sends the serialized payload across the active socket `self.socket.send(payload)` [client.py:28].
4. **Reception & Parsing**: Reads and parses the response packet using `rpc_message_parse(self.socket)` [client.py:30], returning the parsed packet and message objects [client.py:32].

```
+-------------------------------------------------------------------+
|                  LuminaClient.send_and_recv_rpc                   |
|                           [client.py:23-42]                       |
+-------------------------------------------------------------------+
       |                                              |
       v (Acquires RLock [client.py:25])              v (Exception Caught [client.py:33])
+------------------------------+             +------------------------------+
|   rpc_message_build          |             | ConnectionError / StreamError|
|        [client.py:26]        |             |         [client.py:33]       |
+------------------------------+             +------------------------------+
       |                                              |
       v                                              v (If noretry=False [client.py:35])
+------------------------------+             +------------------------------+
|     self.socket.send(...)    |             |       self.reconnect()       |
|        [client.py:28]        |             |        [client.py:36]        |
+------------------------------+             +------------------------------+
       |                                              |
       v                                              v
+------------------------------+             +------------------------------+
|   rpc_message_parse(...)     |             | Recursive Retry Call         |
|        [client.py:30]        |             |        [client.py:37]        |
+------------------------------+             +------------------------------+
```

Sources: `client.py:23-42`

---

## 3. Packet Serialization via `lumina_structs`
The actual binary layout of Lumina RPC packets (such as headers, command codes, variable-length metadata fields, and cryptographic signatures) is delegated to the external `lumina_structs` package [client.py:4]. 

- `rpc_message_build(code, **kwargs)` packs Python keyword arguments into binary streams conforming to the Lumina wire protocol [client.py:26].
- `rpc_message_parse(self.socket)` consumes bytes from the underlying socket stream, returning a structured representation containing response codes, flags, and result payload bodies [client.py:30].

Sources: `client.py:4`, `client.py:26-30`

---

## 4. StreamError Handling and Single-Retry Logic
Network instability or server-side connection drops can occur during prolonged analysis sessions. `send_and_recv_rpc` implements fault-tolerance through exception handling and a controlled single-retry mechanism [client.py:33-38].

### Exception Handling Behavior
- **`ConnectionError` / `con.StreamError`**: Caught when the socket drops or malformed streams are encountered [client.py:33].
  - If `noretry` is `False`, the client logs a warning, triggers `self.reconnect()` to re-establish socket and authentication state, and retries the RPC call once recursively [client.py:34-37].
  - If `noretry` is `True` (preventing infinite loops during handshake routines like `RPC_HELO`), or if the retry fails, it returns `(None, None)` [client.py:35-38].
- **General Exceptions (`Exception`)**: Any unexpected exception is caught, logged as an error with its traceback type, and returns `(None, None)` to prevent crashing background analysis threads [client.py:39-41].

Sources: `client.py:33-41`

---

## 5. Code Entity Mapping

The following diagram bridges the natural language concepts to their concrete implementations in the codebase:

```
+---------------------------------------------------------------------------------+
|                       Code Entity Space: client.py                              |
|                                                                                 |
|  +-----------------------------+         +-----------------------------------+  |
|  | LuminaClient                |         | rpc_message_build / parse         |  |
|  | - client.py:14              |         | - lumina_structs                  |  |
|  +-----------------------------+         +-----------------------------------+  |
|                 |                                          ^                    |
|                 v                                          |                    |
|  +-----------------------------+         +-----------------------------------+  |
|  | send_and_recv_rpc           |-------->| Socket Transmission               |  |
|  | - client.py:23              |         | - self.socket.send/recv           |  |
|  +-----------------------------+         +-----------------------------------+  |
|                 |                                                               |
|                 +------------------+                                            |
|                 |                  |                                            |
|                 v                  v                                            |
|  +--------------------+  +--------------------+                                 |
|  | threading.RLock    |  | reconnect()        |                                 |
|  | - client.py:17     |  | - client.py:44     |                                 |
|  +--------------------+  +--------------------+                                 |
+---------------------------------------------------------------------------------+
```

Sources: `client.py:14-90`

---

# Page: Pull and Push Workflows

# Pull and Push Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client.py](client.py)
- [parsing.py](parsing.py)

</details>



## Purpose and Scope
This page details the implementation of single-function and bulk pull and push operations within `lumina-binja`. It covers how operations interact with the Lumina server via `LuminaClient.send_and_recv_rpc()`, how tasks execute asynchronously using Binary Ninja's `BackgroundTaskThread`, and how metadata responses are parsed and fed back via `ResultType` evaluations.

Sources: `client.py:1-165`, `parsing.py:1-155`

## Single-Function and Bulk Operations
The `LuminaClient` class provides methods to pull and push metadata either for individual functions or in bulk across an entire `BinaryView`.

### Bulk Pull Workflow (`pull_all_mds`)
`LuminaClient.pull_all_mds(bv)` [`client.py:96-120`] gathers all functions from the `BinaryView`, creates a copy of the function list to protect against iteration mutations [`client.py:99`], and leverages `craft_pull_md(bv, copy, self)` [`parsing.py:90-112`] to group functions by architecture [`parsing.py:92-93`]. For each architectural group, function signatures are computed [`parsing.py:105`], and a `PULL_MD` RPC packet is dispatched via `send_and_recv_rpc` [`client.py:108`].

### Bulk Push Workflow (`push_all_mds`)
`LuminaClient.push_all_mds(bv)` [`client.py:122-139`] extracts metadata for all functions in the binary view via `craft_push_md(bv, bv.functions)` [`parsing.py:57-81`]. This reads the original binary file from disk to calculate an MD5 checksum [`parsing.py:61-78`], iterates through all functions to extract comments, types, and frame descriptors [`parsing.py:64-70`], and sends a `PUSH_MD` RPC packet [`client.py:133`].

Sources: `client.py:96-139`, `parsing.py:57-112`

## BackgroundTaskThread Integration
To maintain UI responsiveness during potentially long-running cryptographic hashing and network I/O, pull and push operations run inside asynchronous subclasses of `BackgroundTaskThread`.

- **Bulk Pull Task (`RunPull`)**: Defined within `LuminaClient.pull_all_mds` [`client.py:102-119`]. It manages progress strings (`self.progress`) for sending requests and applying metadata [`client.py:106, 110`].
- **Bulk Push Task (`RunPush`)**: Defined within `LuminaClient.push_all_mds` [`client.py:127-138`]. It reports progress while computing binary checksums and extracting function metadata [`parsing.py:58-72`].

Sources: `client.py:96-139`, `parsing.py:57-81`

## ResultType Handling and User Feedback
Upon receiving responses from the Lumina server, `lumina-binja` checks result flags to provide feedback via the Binary Ninja logging subsystem (`Logger` / `log_info`).

- **Pull Results**: `msg.found` is evaluated against `ResultType.RES_OK` [`client.py:114-115`]. Successfully pulled chunks are applied via `apply_md(bv, copy[i], next(it))` [`client.py:116`]. A summary log records the success ratio (`Pulled X/Y functions successfully`) [`client.py:117`].
- **Push Results**: `msg.resultsFlags` is evaluated against `ResultType.RES_ADDED` [`client.py:136`]. A summary log records the push success count (`Pushed X/Y functions successfully`) [`client.py:136`].

Sources: `client.py:96-139`, `parsing.py:116-155`

## Workflows Architecture & Data Flow

### Bulk Pull Execution and Code Entity Mapping
```mermaid
graph TD
    A["UserTrigger"] --> B["LuminaClient.pull_all_mds"]
    subgraph client.py
        B --> C["RunPull(BackgroundTaskThread)"]
        C --> D["send_and_recv_rpc"]
    end
    subgraph parsing.py
        C --> E["craft_pull_md"]
        E --> F["ARCH_MAPPING[f.arch.name]"]
        D --> G["apply_md"]
    end
    G --> H["BinaryView"]
```
Sources: `client.py:96-120`, `parsing.py:90-155`

### Push Workflow Code Entity Interaction
```mermaid
graph TD
    A["UserPushAllTrigger"] --> B["LuminaClient.push_all_mds"]
    subgraph client.py
        B --> C["RunPush(BackgroundTaskThread)"]
        C --> D["send_and_recv_rpc"]
    end
    subgraph parsing.py
        C --> E["craft_push_md"]
        E --> F["extract_md"]
        F --> G["ARCH_MAPPING[f.arch.name].calc_func_metadata"]
    end
    D --> H["LuminaServer"]
```
Sources: `client.py:122-139`, `parsing.py:57-81`

---

# Page: Metadata Translation Layer

# Metadata Translation Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parsing.py](parsing.py)
- [type.py](type.py)

</details>



The Metadata Translation Layer bridges Binary Ninja's internal representation of analysis data—such as functions, variables, comments, and types—with Lumina's serialized binary metadata schemas. Managed primarily via `parsing.py` and `type.py`, this layer handles two core directions: serializing analysis data into push and pull payloads for the Lumina server, and reconstructing Binary Ninja code entities from received Lumina metadata chunks.

For detailed technical breakdowns, see the child pages:
- [Extracting and Crafting Metadata](#3.1)
- [Applying Metadata to Binary Ninja](#3.2)
- [Type Reconstruction (type.py)](#3.3)

Sources: [parsing.py:1-154](), [type.py:1-91]()

---

## 3.1 Extracting and Crafting Metadata

The extraction pipeline inspects Binary Ninja `Function` structures and translates them into Lumina metadata chunk structures. The `extract_md` function evaluates function comments, instruction comments, and signatures using signature generators [parsing.py:18-54](). `craft_push_md` calculates binary-level metadata such as file MD5 checksums and package payloads [parsing.py:57-82](). Conversely, `craft_pull_md` groups functions by architecture to build bulk query payloads for the Lumina server [parsing.py:90-112]().

For deep technical details, chunk type constants, and payload construction mechanics, see [Extracting and Crafting Metadata](#3.1).

Sources: [parsing.py:18-112]()

```mermaid
graph TD
    sub-title["Metadata Extraction and Push Pipeline"]
    BinaryView["BinaryView\n(bv.file.original_filename)"] -->|Read Bytes| FileBuffer["File Buffer"]
    FileBuffer -->|Transform['MD5'].encode| InputMD5["input_md5"]
    Function["Binary Ninja Function\n(func.comment, comments)"] -->|extract_md| MetadataChunks["Metadata Chunks\n(MD_FUNC_CMT, MD_INSN_CMT)"]
    MetadataChunks -->|gen.calc_func_metadata| Signature["Function Signature\n(signature)"]
    InputMD5 --> PushPayload["craft_push_md Container\n(PushMdOpt.PUSH_OVERRIDE_IF_BETTER)"]
    MetadataChunks --> PushPayload
    Signature --> PushPayload
```
Sources: [parsing.py:18-82]()

---

## 3.2 Applying Metadata to Binary Ninja

When metadata is retrieved from a Lumina server, `apply_md` translates the server's container responses back into Binary Ninja primitives [parsing.py:116-154](). It updates function names, assigns function and instruction-level comments, applies complex type signatures, and reconstructs stack frames by translating variable offsets between Lumina's stack layout and Binary Ninja's `rbp`-relative representation [parsing.py:122-151]().

For full code paths, offset translation formulas, and reanalysis triggers, see [Applying Metadata to Binary Ninja](#3.2).

Sources: [parsing.py:116-154]()

```mermaid
graph TD
    sub-title["Metadata Application to Binary Ninja Entities"]
    LuminaResponse["Lumina Container Response\n(info.metadata)"] -->|apply_md| ParseChunks["Chunk Iterator\n(info.metadata.serialized_data.chunks)"]
    ParseChunks -->|MD_INSN_CMT / MD_INSN_REPCMT| SetInsnComment["func.set_comment_at()\n(addr = func.start + c.offset)"]
    ParseChunks -->|MD_TYPE_INFO| SetType["construct_type()\n(func.function_type = t)"]
    ParseChunks -->|MD_FRAME_DESC| SetStack["func.delete_auto_stack_var()\nfunc.create_user_stack_var()"]
    SetStack --> Reanalyze["func.reanalyze()"]
```
Sources: [parsing.py:116-154]()

---

## 3.3 Type Reconstruction (`type.py`)

Type translation relies on `construct_type`, which dispatches Lumina `tinfo` structures to specific builders based on base type mappings [type.py:89-91](). It translates primitive types, pointers, arrays, functions, complex typedefs, and bitfields [type.py:11-60](). It also maps calling conventions and floating-point widths from Lumina specifications to Binary Ninja equivalents [type.py:24-31, 63-68]().

For detailed mappings of `basetype_mapping`, calling convention converters, and pointer modifiers, see [Type Reconstruction (type.py)](#3.3).

Sources: [type.py:1-91]()

```mermaid
graph TD
    sub-title["Lumina TInfo to Binary Ninja Type Dispatch"]
    TInfoContainer["Lumina TInfo Container\n(tinfo.typedef.basetype)"] -->|construct_type| Dispatch["basetype_mapping Dictionary"]
    Dispatch -->|BT_PTR| PtrBuilder["construct_ptr()\n(Type.pointer_of_width)"]
    Dispatch -->|BT_ARRAY| ArrayBuilder["construct_arr()\n(Type.array)"]
    Dispatch -->|BT_FUNC| FuncBuilder["construct_func()\n(Type.function & cc_mapping)"]
    Dispatch -->|BT_COMPLEX| ComplexBuilder["construct_cmplx()\n(lib.named_types / NamedTypeReference)"]
    Dispatch -->|BT_BITFIELD| BitfieldBuilder["construct_bitfield()\n(Byte Array Fallback)"]
    Dispatch -->|BT_INT8 to BT_INT128| IntBuilder["Type.int()\n(sign = not IntFlags.BTMT_USIGNED)"]
```
Sources: [type.py:11-87]()

---

# Page: Extracting and Crafting Metadata

# Extracting and Crafting Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parsing.py](parsing.py)

</details>



## Purpose and Scope
This page details the metadata translation and extraction layer located in `parsing.py`. It covers how Binary Ninja analysis structures (such as `Function`, `BinaryView`, comments, and signatures) are translated into Lumina-compatible dictionary structures. Specifically, this covers single-function extraction (`extract_md`), bulk push payload construction (`craft_push_md`), architecture-grouped pull query generation (`craft_pull_md`), and the handling of metadata chunk types.

Sources: `[parsing.py:1-154]()`

---

## 1. Single-Function Extraction (`extract_md`)

The function `extract_md` processes an individual Binary Ninja `Function` object and a signature generator (`Sig`), producing a dictionary structure containing the function's metadata chunks and its binary signature.

### Implementation Details
- **Comments**: Checks for function-level comments (`func.comment`) and maps them to `MetadataType.MD_FUNC_CMT`. Instruction-level comments (`func.comments`) are mapped to `MetadataType.MD_INSN_CMT` with relative offsets (`addr - func.start`) [parsing.py:21-34]().
- **Signature Calculation**: If valid metadata chunks exist, `gen.calc_func_metadata(func)` is invoked to compute the cryptographic signature, block bytes, and instruction mask [parsing.py:40-41]().
- **Return Value**: Returns a dictionary conforming to Lumina function info schemas, containing `metadata` (with `func_name`, `func_size`, and `serialized_data.chunks`) and `signature` (with version and signature hash) [parsing.py:43-51](). If no chunks are present, it returns `None` [parsing.py:52-53]().

```mermaid
graph TD
    subg1 ["Natural Language Space"]
    subg1 -->|"Function Analysis Data"| subg2

    subg2 ["Code Entity Space"]
    subg2 --> A["extract_md(bv, func, gen)"]
    A --> B{"func.comment / func.comments exists?"}
    B -- Yes --> C["Append MD_FUNC_CMT & MD_INSN_CMT Chunks"]
    B -- No --> D["Return None"]
    C --> E["gen.calc_func_metadata(func)"]
    E --> F["Return Metadata & Signature Dict"]
```
*Figure 1: Natural Language to Code Entity mapping for `extract_md`.*

Sources: `[parsing.py:18-54]()`

---

## 2. Crafting Push Payloads (`craft_push_md`)

When pushing metadata to a Lumina server, `craft_push_md` aggregates extraction results across a list of functions and builds the root push request structure.

### Key Operations
- **File Integrity**: Opens `bv.file.original_filename` in binary read mode to account for runtime patching since initial analysis, reading the raw binary buffer [parsing.py:61-62]().
- **MD5 Calculation**: Computes the MD5 checksum of the binary input using Binary Ninja's transform subsystem (`Transform['MD5'].encode(buf)`) [parsing.py:78]().
- **Iteration & Extraction**: Iterates through the provided `funcs` list, instantiating architecture-specific signature generators via `ARCH_MAPPING[f.arch.name](bv)` and calling `extract_md` [parsing.py:66-67](). Updates background task progress if a `BackgroundTask` instance is supplied [parsing.py:58-59, 71-72]().
- **Payload Schema**: Returns a dictionary specifying `type: PushMdOpt.PUSH_OVERRIDE_IF_BETTER`, file paths, `input_md5`, hostname, `funcInfos`, and `funcEas` [parsing.py:74-81]().

```mermaid
graph TD
    subg1 ["Natural Language Space"]
    subg1 -->|"Batch Binary Push Request"| subg2

    subg2 ["Code Entity Space"]
    subg2 --> A["craft_push_md(bv, funcs, task)"]
    A --> B["Read original_filename binary buffer"]
    B --> C["Transform['MD5'].encode(buf)"]
    C --> D["Iterate funcs & invoke extract_md"]
    D --> E["Lookup ARCH_MAPPING[f.arch.name]"]
    E --> F["Return Push Payload Dict with PushMdOpt"]
```
*Figure 2: Natural Language to Code Entity mapping for `craft_push_md`.*

Sources: `[parsing.py:57-82]()`

---

## 3. Pull Query Generation and Architecture Grouping (`craft_pull_md`)

Unlike IDA Pro, Binary Ninja supports multiple architectures within a single `BinaryView`. Therefore, pull queries must be segmented by architecture.

### Implementation Details
- **Sorting and Grouping**: Functions are sorted and grouped by architecture name (`f.arch.name`) using `itertools.groupby` [parsing.py:91-93]().
- **Signature Batching**: For each architectural group, signatures are calculated by iterating through the grouped functions and invoking `ARCH_MAPPING[func.arch.name](bv).calc_func_metadata(func)[0]` [parsing.py:101-105]().
- **Query Structuring**: Returns a list of query dictionaries (one per architecture group), each populated with `flags: 1`, an empty `types` list, and `funcInfos` containing the calculated signatures [parsing.py:108-110]().

Sources: `[parsing.py:90-112]()`

---

## 4. Metadata Chunk Types and Structure

Lumina encodes metadata as a sequence of typed chunks. The serialization and application layers (`extract_md` and `apply_md`) interact with several core `MetadataType` categories:

| Metadata Type Constant | Direction | Description | Code Reference |
|------------------------|-----------|-------------|----------------|
| `MetadataType.MD_FUNC_CMT` | Push / Pull | Function-level comments (`func.comment`) | `[parsing.py:22-25]`, `[parsing.py:129-130]()` |
| `MetadataType.MD_INSN_CMT` | Push / Pull | Instruction-level comments with relative offsets | `[parsing.py:28-34]`, `[parsing.py:125-128]()` |
| `MetadataType.MD_EXTRA_CMT` | Pull | Anterior and posterior extra comments | `[parsing.py:131-136]()` |
| `MetadataType.MD_TYPE_INFO` | Pull | Function prototype and type information (`tinfo`) | `[parsing.py:137-140]()` |
| `MetadataType.MD_FRAME_DESC` | Pull | Stack frame descriptions, variables, and offsets | `[parsing.py:141-151]()` |

Sources: `[parsing.py:22-34]`, `[parsing.py:124-151]()`

---

# Page: Applying Metadata to Binary Ninja

# Applying Metadata to Binary Ninja

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parsing.py](parsing.py)

</details>



This leaf page details the implementation of the metadata application layer in `lumina-binja`, responsible for translating Lumina metadata structures into Binary Ninja API calls. The core logic resides in `apply_md()` within `parsing.py`, which processes names, comments, function signatures, and stack frame descriptions.

---

## 1. The `apply_md` Entrypoint

The `apply_md` function accepts a Binary Ninja `BinaryView` (`bv`), a target `Function` (`func`), and a `Container` (`info`) holding the pulled metadata packet [parsing.py:116-116](). Unlike IDA Pro (which historically hardcoded a no-override flag preventing metadata application over auto-generated data), `lumina-binja` overwrites or updates existing data directly, relying on Binary Ninja's built-in undo system [parsing.py:119-121]().

```mermaid
graph TD
    A["apply_md"] --> B["FunctionNameAssignment"]
    A --> C["ChunkIteration"]
    C --> D["MD_INSN_CMT"]
    C --> E["MD_FUNC_CMT"]
    C --> F["MD_EXTRA_CMT"]
    C --> G["MD_TYPE_INFO"]
    C --> H["MD_FRAME_DESC"]
    C --> I["UnimplementedTypes"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [parsing.py:116-154]()*

---

## 2. Name and Comment Translation

### Function and Instruction Names
The function name is updated immediately using the `func_name` field provided in the metadata container [parsing.py:122-122]().

### Comment Types
Comments are categorized by their chunk type and applied via Binary Ninja's comment APIs:
* **Function Comments (`MetadataType.MD_FUNC_CMT`, `MetadataType.MD_FUNC_REPCMT`)**: Assigned directly to `func.comment` [parsing.py:129-130]().
* **Instruction Comments (`MetadataType.MD_INSN_CMT`, `MetadataType.MD_INSN_REPCMT`)**: Iterated over offsets, calculating absolute addresses (`func.start + c.offset`), and applied via `func.set_comment_at(addr, c.text)` [parsing.py:125-128]().
* **Extra Comments (`MetadataType.MD_EXTRA_CMT`)**: Anterior and posterior comments are merged with any existing comments at the target address using a delimiter (`' | '`) [parsing.py:131-136]().

Sources: [parsing.py:122-136]()

---

## 3. Type Application and `construct_type`

When a `MetadataType.MD_TYPE_INFO` chunk is encountered, `lumina-binja` extracts type information (`tinfo`) and names (`names`), delegating reconstruction to `construct_type()` [parsing.py:137-138](). The resulting type object is assigned directly to `func.function_type` [parsing.py:140-140]().

```mermaid
graph TD
    T["MetadataType.MD_TYPE_INFO"] --> U["construct_type(bv, md.data.tinfo, md.data.names)"]
    U --> V["BinaryNinjaFunctionType"]
    V --> W["func.function_type = t"]

    style T fill:#fff,stroke:#333,stroke-width:2px
    style U fill:#fff,stroke:#333,stroke-width:2px
    style W fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [parsing.py:137-140](), [type.py:1-1]() (via parsing.py imports)*

Sources: [parsing.py:137-140]()

---

## 4. Stack Frame Reconstruction and Offset Translation

Stack frame metadata (`MetadataType.MD_FRAME_DESC`) requires translating IDA Pro stack layout conventions into Binary Ninja's stack variable model [parsing.py:141-141](). 

### Offset Math and Variable Creation
IDA stack variable offsets are relative to the frame setup, requiring translation to account for frame size (`frsize`), register save areas (`frregs`), and Binary Ninja's stack direction (using stack/base pointer offsets):
1. **Type Resolution**: If variable type metadata exists, `construct_type` is invoked; otherwise, it defaults to a byte array of `var.nbytes` [parsing.py:145-145]().
2. **Variable Naming**: Uses the provided variable name or falls back to a deterministic format (`lumina_{hex(var.off)}`) [parsing.py:146-146]().
3. **Offset Calculation**: Computes the Binary Ninja stack offset using the formula `-(md.data.frsize - var.off + md.data.frregs)` [parsing.py:149-149]().
4. **Variable Mutation**: Deletes any conflicting auto-allocated stack variable and creates a user stack variable [parsing.py:149-150]().
5. **Reanalysis**: Triggers `func.reanalyze()` once frame updates complete [parsing.py:151-151]().

```mermaid
graph TD
    SF["MetadataType.MD_FRAME_DESC"] --> BV["Iterate md.data.vars"]
    BV --> TR["Construct or Default to Byte Array Type"]
    TR --> OC["Translate Offset: -(frsize - off + frregs)"]
    OC --> DA["func.delete_auto_stack_var"]
    DA --> CU["func.create_user_stack_var"]
    CU --> RA["func.reanalyze()"]

    style SF fill:#fff,stroke:#333,stroke-width:2px
    style OC fill:#fff,stroke:#333,stroke-width:2px
    style RA fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [parsing.py:141-151]()*

Sources: [parsing.py:141-151]()

---

## 5. Fallback for Unimplemented Metadata

Any unhandled metadata chunk types hit a fallback block that invokes `log_debug` with the unrecognized `md.type`, safely skipping application without disrupting the rest of the metadata container [parsing.py:152-154]().

Sources: [parsing.py:152-154]()

---

# Page: Type Reconstruction (type.py)

# Type Reconstruction (type.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [type.py](type.py)

</details>



## Purpose and Scope

The `type.py` module handles the translation and reconstruction of generic Lumina `tinfo` metadata structures into Binary Ninja native `Type` objects [type.py:1-8](). It bridges the gap between IDA Pro's type representation—provided by the `lumina_structs` library—and Binary Ninja's analysis engine, covering primitive integers, floating-point numbers, pointers, arrays, functions, calling conventions, complex named types, and bitfields.

---

## Dispatch Architecture and `construct_type`

The entry point for type reconstruction is `construct_type`, which inspects the base type stored in `tinfo.typedef.basetype` and delegates construction to specialized handlers via the `basetype_mapping` dictionary [type.py:70-91](). 

```mermaid
graph TD
    A["construct_type"] -->|Lookup basetype| B["basetype_mapping"]
    B -->|BT_VOID/BT_BOOL| C["Type Primitives"]
    B -->|BT_INT*| D["Type Integers"]
    B -->|BT_FLOAT| E["float_width_mapping"]
    B -->|BT_PTR| F["construct_ptr"]
    B -->|BT_ARRAY| G["construct_arr"]
    B -->|BT_FUNC| H["construct_func"]
    B -->|BT_COMPLEX| I["construct_cmplx"]
    B -->|BT_BITFIELD| J["construct_bitfield"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for `construct_type` dispatch logic.*

Sources: [type.py:70-91]()

---

## Primitive Types, Integers, and Floats

Primitive types are mapped directly inside `basetype_mapping` [type.py:70-86](). Integers evaluate their signedness by checking `tinfo.typedef.flags` against `IntFlags.BTMT_USIGNED` [type.py:72-76](), defaulting to signed unless unsigned flags are explicitly raised. Default integer sizes pull from `bv.arch.default_int_size` [type.py:77]().

Floating-point widths are resolved using `float_width_mapping`, which maps `FloatFlags` to byte sizes [type.py:63-68]():
* `FloatFlags.BTMT_FLOAT` $\rightarrow$ 4 bytes [type.py:64]()
* `FloatFlags.BTMT_DOUBLE` $\rightarrow$ 8 bytes [type.py:65]()
* `FloatFlags.BTMT_LNGDBL` $\rightarrow$ 10 bytes [type.py:66]()
* `FloatFlags.BTMT_SPECFLT` $\rightarrow$ 2 bytes [type.py:67]()

Sources: [type.py:63-86]()

---

## Pointers, Arrays, and Complex Types

Compound structures such as pointers, arrays, and complex types are processed by dedicated helper functions:

* **Pointers (`construct_ptr`)**: Reconstructs pointers using `Type.pointer_of_width` if `tinfo.data.ptrsize` is specified, or falls back to `Type.pointer` using the binary view's architecture [type.py:11-18](). Modifiers such as const and volatile are mapped from `Modifiers.BTM_CONST` and `Modifiers.BTM_VOLATILE` [type.py:15,17]().
* **Arrays (`construct_arr`)**: Constructs fixed-size arrays using `Type.array` with `tinfo.data.num_elems`, assuming a zero-based array base [type.py:19-22]().
* **Complex Types (`construct_cmplx`)**: Handles typedefs (`ComplexFlags.BTMT_TYPEDEF`) by searching platform type libraries (`bv.platform.type_libraries`) for matching named types [type.py:44-50](). If no library match is found, it instantiates a named type reference [type.py:50]().
* **Bitfields (`construct_bitfield`)**: Binary Ninja lacks native bitfield types; therefore, bitfields are treated as byte arrays calculated via `math.ceil(tinfo.data.bitsize / 8)` [type.py:57-60]().

```mermaid
graph TD
    A["construct_cmplx"] -->|Check BTMT_TYPEDEF| B["bv.platform.type_libraries"]
    B -->|Match found| C["lib.named_types"]
    B -->|No match| D["Type.named_type_reference"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 2: Data Flow for `construct_cmplx` resolving named types against Binary Ninja type libraries.*

Sources: [type.py:11-60]()

---

## Functions and Calling Conventions

Function signatures are reconstructed via `construct_func`, which processes return types, parameter lists, calling conventions, and stack adjustments [type.py:33-43]().

### Calling Convention Mapping (`cc_mapping`)
Lumina calling conventions are translated to Binary Ninja platform conventions using `cc_mapping` [type.py:24-31]():
* `CallingConvention.CM_CC_CDECL` / `CM_CC_ELLIPSIS` $\rightarrow$ `platform.cdecl_calling_convention` [type.py:25-26]()
* `CallingConvention.CM_CC_STDCALL` / `CM_CC_PASCAL` $\rightarrow$ `platform.stdcall_calling_convention` [type.py:27-28]()
* `CallingConvention.CM_CC_FASTCALL` / `CM_CC_THISCALL` $\rightarrow$ `platform.fastcall_calling_convention` [type.py:29-30]()

Stack offsets for arguments are evaluated when `tinfo.data.argloc.type == ArglocType.ALOC_STACK` [type.py:37-39](). Parameter names are consumed sequentially from the optional `names` list [type.py:42]().

Sources: [type.py:24-43]()

---

# Page: Signature Generation Subsystem

# Signature Generation Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sig/util.py](sig/util.py)
- [sig/x86.py](sig/x86.py)

</details>



The `sig/` package is responsible for computing function signatures compatible with IDA Pro's Lumina metadata sharing service. Because Binary Ninja uses different internal representations for instructions, relocations, and control flow compared to IDA Pro, this subsystem bridges the gap by performing architecture-specific linear disassemblies, filtering volatile references via relocation masking, and producing the standardized block-and-mask MD5 hashes expected by Lumina servers.

---

## Sig Base Class and Architecture Mapping

The foundational abstractions for signature generation reside in `sig/util.py`. The `Sig` class acts as an abstract base class that defines the common interface for all target architectures. Subclasses must implement the `calc_func_metadata` method, which accepts a Binary Ninja `Function` object and returns the calculated cryptographic hash alongside raw code bytes and mask bytes [sig/util.py:8-15]().

To avoid circular imports and enable on-demand loading of architecture-specific modules, a custom metaclass `_mapping` governs `ARCH_MAPPING`. This metaclass dynamically resolves and instantiates signature generators (such as `X86`) when requested by name [sig/util.py:17-30]().

For deep technical details on the abstract base contract, helper utilities like `hexdump`, and the lazy-loading metaclass architecture, see [Sig Base Class and Architecture Mapping](#4.1).

```mermaid
graph TD
    A["ARCH_MAPPING"] --> B["_mapping (metaclass)"]
    B --> C["Sig (sig/util.py)"]
    C --> D["X86 (sig/x86.py)"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Class hierarchy and lazy-loading architecture mapping.*

Sources: [sig/util.py:1-31]()

---

## x86 / x86_64 Signature Implementation

The concrete implementation for x86 and x86_64 architectures is implemented by the `X86` class in `sig/x86.py`. Rather than relying strictly on Binary Ninja's high-level LLIL or MLIL, the subsystem leverages the Capstone disassembly engine to linearly parse the function's address range from its starting address to the maximum extent of its address ranges [sig/x86.py:42-57]().

To handle relocations and volatile constants that change between binary compilations, `X86.calcrel` inspects instruction operands and computes a bitmask (`maskblock`) [sig/x86.py:23-40](). References to valid code locations or data variables—validated via `X86.valid_loc`—are masked out with `0xFF`, while stable instructions remain `0x00` [sig/x86.py:14-40](). Finally, the modified byte block and the corresponding mask block are concatenated and hashed using MD5 to yield the final Lumina signature hash [sig/x86.py:76-80]().

For detailed breakdowns of Capstone integration, relocation mask computation, and memory reference validation, see [x86 / x86_64 Signature Implementation](#4.2).

```mermaid
graph TD
    subgraph "Signature Generation Pipeline"
        F["Function (Binary Ninja)"] --> S["X86.calc_func_metadata"]
        S --> C["Cs (Capstone Disassembler)"]
        C --> D["CsInsn Instruction Stream"]
        D --> R["X86.calcrel (Relocation Masking)"]
        R --> V["X86.valid_loc (Reference Check)"]
        V --> M["MD5 Hash Computation"]
    end

    style F fill:none,stroke:#000,stroke-width:2px
    style S fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style R fill:none,stroke:#000,stroke-width:2px
    style V fill:none,stroke:#000,stroke-width:2px
    style M fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Flow of function data from Binary Ninja through Capstone and relocation masking to final MD5 signature calculation.*

Sources: [sig/x86.py:12-80]()

---

# Page: Sig Base Class and Architecture Mapping

# Sig Base Class and Architecture Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sig/util.py](sig/util.py)

</details>



## Purpose and Scope
This page details the implementation of the signature generation foundation provided in `sig/util.py`. It covers the `Sig` abstract base class contract, the lazy-loading `ARCH_MAPPING` metaclass mechanism used to resolve architecture-specific signature implementations without circular imports, and debugging helper utilities like `hexdump()`.

Sources: [sig/util.py:1-30]()

---

## The `Sig` Abstract Base Class
The `Sig` class serves as the abstract base for all architecture-specific signature generation classes in the `sig/` package [sig/util.py:7-15](). It holds references to the current binary view and provides a Binary Ninja reader wrapper.

- `__init__(self, bv: BinaryView)`: Initializes the signature generator with a BinaryView (`bv`) and instantiates a `BinaryReader(bv)` stored at `self.br` [sig/util.py:9-12]().
- `calc_func_metadata(self, func: Function) -> tuple[str, bytes, bytes]`: An abstract method contract that must be overridden by concrete subclasses (such as `X86`) to compute function signatures, instruction masks, and metadata [sig/util.py:13-15]().

```mermaid
graph TD
    SigBase["Sig"] --> X86Impl["X86"]
    SigBase --> InitMethod["__init__(bv: BinaryView)"]
    SigBase --> AbstractMethod["calc_func_metadata(func: Function)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Inheritance relationship and contract of the `Sig` base class.*

Sources: [sig/util.py:7-15]()

---

## Lazy-Loading Architecture Mapping (`ARCH_MAPPING`)
To prevent circular import issues between architectural signature modules (e.g., `sig/x86.py`) and core utility modules, `sig/util.py` implements a custom metaclass `_mapping` [sig/util.py:17-24]().

- `_mapping`: Inherits from `type` and delays the import of architecture modules until runtime [sig/util.py:19-24]().
- `__init__(self, name, bases, dict)`: Dynamically imports `X86` from `.x86` and populates `self.map` with mappings for `'x86_64'` and `'x86'` [sig/util.py:20-23]().
- `__iter__(self)`: Iterates over the keys in `self.map` [sig/util.py:25-26]().
- `__getitem__(self, name: str)`: Returns the architecture signature class corresponding to the target architecture name [sig/util.py:28-29]().
- `ARCH_MAPPING`: The interface class governed by the `_mapping` metaclass [sig/util.py:30]().

```mermaid
graph TD
    UserCode["ARCH_MAPPING[\"x86_64\"]"] --> Metaclass["_mapping.__getitem__"]
    Metaclass --> LazyImport["from .x86 import X86"]
    LazyImport --> MapLookup["self.map['x86_64']"]
    MapLookup --> ReturnClass["X86"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Runtime resolution flow inside the `ARCH_MAPPING` metaclass.*

Sources: [sig/util.py:17-30]()

---

## Hexdump Debugging Helper
The module defines a standalone utility function `hexdump(block)` to assist in visualizing raw byte sequences during signature debugging [sig/util.py:3-4]().

- `hexdump(block)`: Takes a byte block, slices it into 16-byte rows, formats each byte into its hexadecimal string representation, and prints the resulting grid to standard output [sig/util.py:3-4]().

Sources: [sig/util.py:3-4]()

---

# Page: x86 / x86_64 Signature Implementation

# x86 / x86_64 Signature Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sig/util.py](sig/util.py)
- [sig/x86.py](sig/x86.py)

</details>



The `sig/x86.py` module implements the x86 and x86_64 signature generation subsystem (`[sig/x86.py:1-80]()`). It translates Binary Ninja function analyses into the binary byte and mask representations required by IDA Pro's Lumina server. This includes linear disassembly using Capstone, validation of memory references, computation of relocation masks for relative displacements and immediates, and final MD5 hashing of the combined block and mask data.

---

## 1. Base Class Contract and Architecture Registration

The `X86` class inherits from the abstract base class `Sig` defined in `sig/util.py` (`[sig/util.py:8-15](), [sig/x86.py:12-12]()`). It implements the required contract method `calc_func_metadata(func)` (`[sig/x86.py:42-80]()`) which returns a tuple of `(hash, block, maskblock)`. 

The signature module uses a custom metaclass `_mapping` to lazily load architecture handlers, preventing circular imports while mapping both `'x86'` and `'x86_64'` string identifiers directly to the `X86` implementation class (`[sig/util.py:17-31]()`).

Sources: `[sig/util.py:1-31]()`, `[sig/x86.py:1-12]()`

---

## 2. Function Metadata Calculation and Disassembly Pipeline

The primary entry point for signature generation is `X86.calc_func_metadata(func)` (`[sig/x86.py:42-80]()`). It extracts the address boundaries of a function, reads the raw binary contents, performs a linear Capstone disassembly pass, and computes the volatile data mask.

```mermaid
graph TD
    sub5["X86.calc_func_metadata"] --> sub6["BinaryView.address_ranges"]
    sub6 --> sub7["BinaryReader.read"]
    sub7 --> sub8["Cs.disasm"]
    sub8 --> sub9["X86.calcrel"]
    sub9 --> sub10["hashlib.md5"]
```
*Figure 1: Control flow and data dependencies within `X86.calc_func_metadata`.*

Sources: `[sig/x86.py:42-80]()`

### Disassembly Steps
1. **Range Extraction**: Retrieves the start address (`func.start`) and maximum end address across all address ranges of the function (`[sig/x86.py:43-47]()`). Portions above `func.start` are ignored to optimize performance on binaries with extensive exception handlers (`[sig/x86.py:45-45]()`).
2. **Raw Byte Read**: Seeks to `func_start` and reads the entire contiguous block encompassing the function using `BinaryReader` (`[sig/x86.py:52-54]()`).
3. **Linear Disassembly**: Initializes Capstone with `CS_ARCH_X86` and `CS_MODE_64` (capable of handling 32-bit instructions as well) with `detail = True`, performing a linear disassembly sweep over the raw byte block (`[sig/x86.py:49-57]()`).
4. **Mask Application**: Iterates through each disassembled instruction (`CsInsn`), invokes `calcrel` to generate volatility masks, zeroes out volatile bytes in the block copy, and appends the mask bytes (`[sig/x86.py:61-74]()`).

Sources: `[sig/x86.py:42-80]()`

---

## 3. Reference Validation (`valid_loc`)

The `X86.valid_loc(offset, f)` method determines whether a given memory offset referenced by an instruction or operand represents a stable, valid cross-reference worthy of being preserved or masked in the signature (`[sig/x86.py:14-19]()`).

```mermaid
graph TD
    sub11["X86.valid_loc"] --> sub12{{"offset > 0x1000?"}}
    sub12 -- No --> sub13["Return False (Header Space)"]
    sub12 -- Yes --> sub14{{"Other Functions or DataVar Ref?"}}
    sub14 -- Yes --> sub15["Return True"]
    sub14 -- No --> sub16["Return False"]
```
*Figure 2: Evaluation logic inside `X86.valid_loc`.*

### Validation Rules
* **Header Space Exclusion**: Offsets below `0x1000` are rejected to avoid false positives from low-address constants frequently embedded in instruction immediates (`[sig/x86.py:18-19]()`).
* **Conflict Resolution**: Ensures containing functions do not conflict and that the target offset points directly to a valid instruction boundary or an existing `DataVariable` possessing valid code references (`[sig/x86.py:17-19]()`).

Sources: `[sig/x86.py:14-19]()`

---

## 4. Relocation Mask Computation (`calcrel`)

The `X86.calcrel(d, f)` method computes byte-level volatility masks for a given Capstone instruction `d` within function `f` (`[sig/x86.py:23-40]()`).

```latex
Mask Bytes: 0xFF (Volatile / Relocatable Address) vs 0x00 (Static Opcode / Immediate)
```

### Operand Analysis
* **Displacement Offsets (`d.disp_offset`)**: Inspects operands for memory references (`X86_OP_MEM`). If the memory access involves segment registers (`X86_REG_FS`, `X86_REG_GS`) or RIP-relative addressing that satisfies `valid_loc`, the corresponding displacement bytes in the mask are set to `\xFF`; otherwise, they are set to `\0` (`[sig/x86.py:29-32]()`).
* **Immediate Offsets (`d.imm_offset`)**: Evaluates immediate operands (`X86_OP_IMM`). If the immediate value points to a valid location according to `valid_loc`, the immediate bytes are marked with `\xFF` (`[sig/x86.py:35-38]()`).

Sources: `[sig/x86.py:23-40]()`

---

## 5. MD5 Signature Hash Generation

Once all instructions in the function block have been processed, `calc_func_metadata` constructs the final cryptographic identifier (`[sig/x86.py:76-80]()`). The masked instruction byte stream (`block`) and the accumulated volatility mask stream (`maskblock`) are concatenated and processed using MD5 (`[sig/x86.py:79-80]()`):

```python
hash = hashlib.md5(block + maskblock).digest()
```

This resulting digest, alongside the modified `block` and `maskblock`, is returned to the metadata extraction pipeline for transmission to the Lumina server (`[sig/x86.py:80-80]()`).

Sources: `[sig/x86.py:76-80]()`

---

# Page: Testing and IDA Validation

# Testing and IDA Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida-calc-all-metadata.py](ida-calc-all-metadata.py)
- [test.py](test.py)

</details>



The testing and validation subsystem provides accuracy-verification tooling designed to compare Binary Ninja signature generation and metadata calculation against IDA Pro's internal Lumina implementation. Because Lumina hashes must align precisely with IDA Pro to ensure metadata interoperability, the test harness automates running IDA Pro headlessly via Frida to intercept ground-truth hashes, while concurrently executing the Binary Ninja `sig/` subsystem to measure accuracy, catch instruction mismatches, and debug mask discrepancies.

For details on the specific child components, see [check_against_ida Harness](#5.1) and [Frida Instrumentation and IDA Script](#5.2).

```mermaid
graph TD
    A["ValidationPipeline"] --> B["check_against_ida"]
    A --> C["ida-calc-all-metadata.py"]
    B --> D["ARCH_MAPPING"]
    C --> E["idat64.exe"]
    
    sub: "Code Entity Space"
    style A stroke:#000,fill:none
    style B stroke:#000,fill:none
    style C stroke:#000,fill:none
    style D stroke:#000,fill:none
    style E stroke:#000,fill:none
```
Sources: [test.py:18-182](), [ida-calc-all-metadata.py:1-55]()

---

## 5.1. check_against_ida Harness

The validation harness coordinates a dual-execution pipeline where a target binary is analyzed simultaneously by a headless instance of IDA Pro and a Binary Ninja `BinaryView`. The `check_against_ida` function [test.py:18-182] spawns IDA Pro with an automation script, attaches a Frida instrumentation session to capture expected cryptographic hashes and metadata buffers, and then computes equivalent metadata using Binary Ninja's architecture mapping modules (`ARCH_MAPPING`) [test.py:8-10, 100].

For comprehensive technical details on the test execution loop, Capstone disassembly diffing, mask comparisons, and accuracy metrics reporting, see [check_against_ida Harness](#5.1).

```mermaid
graph TD
    F["BinaryNinjaView"] --> G["ARCH_MAPPING"]
    G --> H["calc_func_metadata"]
    H --> I["ActualHashes"]
    
    sub: "Code Entity Space"
    style F stroke:#000,fill:none
    style G stroke:#000,fill:none
    style H stroke:#000,fill:none
    style I stroke:#000,fill:none
```
Sources: [test.py:18-182]()

---

## 5.2. Frida Instrumentation and IDA Script

To extract ground-truth signatures without relying on an external network server, the validation framework pairs IDA Pro with the driver script `ida-calc-all-metadata.py` [ida-calc-all-metadata.py:1-56] and a Frida script injected into `ida64.dll` [test.py:34-87]. The helper script waits for auto-analysis to complete [ida-calc-all-metadata.py:17], iterates through all non-external functions [ida-calc-all-metadata.py:44-46], and programmatically triggers IDA's Lumina pull action (`LuminaIDAViewPullMd`) [ida-calc-all-metadata.py:48]. Concurrently, Frida intercepts key internal symbols (`calc_func_metadata`, `MD5Update`, `MD5Final`) to record exact function boundaries and MD5 inputs directly from memory [test.py:51-78].

For further details regarding memory address resolution, hook installation logic, and message payload construction, see [Frida Instrumentation and IDA Script](#5.2).

```mermaid
graph TD
    J["ida-calc-all-metadata.py"] --> K["LuminaIDAViewPullMd"]
    K --> L["calc_func_metadata"]
    L --> M["MD5Update"]
    M --> N["MD5Final"]
    
    sub: "Code Entity Space"
    style J stroke:#000,fill:none
    style K stroke:#000,fill:none
    style L stroke:#000,fill:none
    style M stroke:#000,fill:none
    style N stroke:#000,fill:none
```
Sources: [test.py:18-87](), [ida-calc-all-metadata.py:1-55]()

---

# Page: check_against_ida Harness

# check_against_ida Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test.py](test.py)

</details>



## Purpose and Scope

The `check_against_ida` harness (`test.py`) serves as the core accuracy-verification pipeline for `lumina-binja`. Its primary objective is to quantitatively measure how closely Binary Ninja's signature generation subsystem (`sig/`) matches IDA Pro's native Lumina function hashing and metadata calculation. By launching IDA Pro headlessly via `idat64.exe`, instrumenting its runtime execution using Frida to hook native functions (`calc_func_metadata`, `MD5Update`, `MD5Final`), and concurrently running Binary Ninja's signature generators over the same binary, the harness performs a rigorous differential analysis of hashes, instruction bytes, and reference masks.

Sources: `test.py:1-182`

---

## Pipeline Architecture and Workflow

The verification pipeline orchestrates multiple external and internal tools. It resolves IDA Pro base functions from `ida64.dll`, spawns a headless IDA instance running a helper script (`ida-calc-all-metadata.py`), attaches a Frida session to intercept cryptographic updates and signature generation buffers, and finally contrasts the captured data with Binary Ninja's analysis output using Capstone disassembly [test.py:1-182].

```mermaid
graph TD
    subgraph "Initialization"
    A["open_view ida64.dll" --> B["Resolve MD5Update/MD5Final/calc_func_metadata"]]
    end

    subgraph "IDA Pro & Frida Pipeline"
    C["subprocess.Popen idat64.exe -c -A -S ida-calc-all-metadata.py" --> D["frida.attach p.pid"]]
    D --> E["Interceptor.attach metadata, MD5Update, MD5Final"]
    E --> F["Send Hook Messages (funcptr, hash, bytes)"]
    end

    subgraph "Binary Ninja Analysis Pipeline"
    G["binaryninja.open_view binary" --> H["ARCH_MAPPING arch bv"]]
    H --> I["gen.calc_func_metadata f"]
    end

    subgraph "Differential Analysis"
    F --> J["Compare Expected vs Actual Hashes"]
    I --> J
    J --> K["Capstone Cs Disassembly & Mask Diffing"]
    K --> L["Report Accuracy Metrics & Mismatches"]
    end

    Sources: test.py:18-179
```

Sources: `test.py:18-179`

---

## IDA Headless Launch and Frida Instrumentation

The harness initiates by opening IDA Pro's `ida64.dll` view inside Binary Ninja *without* triggering full analysis, purely to extract the memory offsets of key internal functions (`MD5Update`, `MD5Final`, and `calc_func_metadata`) [test.py:18-23]. 

It then spawns a headless instance of IDA Pro (`idat64.exe`) using the `-c` (clean database), `-A` (automatic mode), and `-S` (script execution) flags, pointing it to `ida-calc-all-metadata.py` and the target binary [test.py:29-32].

```mermaid
sequenceDiagram
    participant Harness as check_against_ida (test.py)
    participant IDA as idat64.exe / ida64.dll
    participant Frida as Frida Interceptor

    Harness->>IDA: Spawn headless process (-c -A -S ida-calc-all-metadata.py)
    Harness->>Frida: frida.attach(p.pid)
    Frida->>IDA: Intercept calc_func_metadata (Capture start_ea)
    Frida->>IDA: Intercept MD5Update (Capture chunk buffers)
    Frida->>IDA: Intercept MD5Final (Capture 16-byte hash output)
    Frida->>Harness: send(funcptr + hash + bytes)
    Sources: test.py:32-92
```

The Frida script resolves the base address of `ida64.dll` and hooks the target symbols [test.py:36-87]:
- **`calc_func_metadata`**: Extracts the starting effective address (`start_ea`) of the function being processed from its arguments [test.py:51-56].
- **`MD5Update`**: Accumulates the raw byte buffers streamed into the MD5 hashing algorithm for each function [test.py:58-62].
- **`MD5Final`**: Captures the final 16-byte hash and triggers a Frida message back to Python containing the function pointer, hash hex, and raw byte stream [test.py:64-78].

Sources: `test.py:18-92`

---

## Binary Ninja Analysis and Signature Generation

Concurrently with the headless IDA execution, the harness loads the target binary into Binary Ninja via `binaryninja.open_view(binary, update_analysis=True)` [test.py:96]. 

Once analysis completes, it instantiates the appropriate architecture signature generator using `ARCH_MAPPING[arch](bv)` [test.py:100] and iterates over every function discovered in the Binary View:
- Calls `gen.calc_func_metadata(f)` for each function `f` [test.py:103].
- Stores successful calculation results in the `actual` dictionary keyed by function start addresses (`f.start`) [test.py:104].

Sources: `test.py:96-105`

---

## Diffing, Disassembly, and Accuracy Reporting

After waiting for the IDA subprocess to complete (`p.communicate()`) [test.py:108], the harness contrasts the `expected` list (gathered from IDA via Frida) against the `actual` dictionary (generated by Binary Ninja) [test.py:116-179].

```mermaid
graph TD
    A["Iterate expected results"] --> B{Addr in actual?}
    B -- No --> C["Increment missing count"]
    B -- Yes --> D{Hash matches actual?}
    D -- Yes --> E["Function matches"]
    D -- No --> F["Increment mismatch count"]
    F --> G["Capstone Disassembly (Cs)"]
    G --> H["Compare instruction strings (ida vs us)"]
    H --> I["Categorize: Differing, Only on IDA, Only on Binja"]
    I --> J["Check reference mask diffs"]
    J --> K["Print detailed diffs based on verbosity"]
    K --> L["Compute Final Accuracy Metric"]

    Sources: test.py:118-179
```

When hash mismatches occur and `verbosity > 1`, the harness utilizes Capstone (`Cs`) to disassemble both the Binary Ninja byte stream (`actual[addr][1]`) and the IDA byte stream (`bytes.fromhex(buf)`) [test.py:129-141]. It compares string representations of instructions to isolate:
- **Differing Instructions**: Instructions present at the same address with different disassemblies [test.py:146-151].
- **Exclusively IDA Instructions**: Instructions present only in the IDA stream [test.py:152-155].
- **Exclusively Binja Instructions**: Instructions present only in the Binary Ninja stream [test.py:152-155].
- **Mask Mismatches**: Cases where instruction strings match perfectly, but the reference masks differ [test.py:157-162].

Finally, it outputs statistical summaries detailing checked functions, missing functions, mismatches, and overall accuracy [test.py:179].

Sources: `test.py:116-180`

---

# Page: Frida Instrumentation and IDA Script

# Frida Instrumentation and IDA Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida-calc-all-metadata.py](ida-calc-all-metadata.py)
- [test.py](test.py)

</details>



## Purpose and Scope

This section covers the technical implementation of the testing and validation subsystem used to benchmark and verify signature generation accuracy in `lumina-binja` against IDA Pro's native implementation. Because IDA Pro's metadata calculation routines (`calc_func_metadata`, `MD5Update`, `MD5Final`) are proprietary and internal to `ida64.dll`, the verification harness (`test.py`) combines headless IDA execution via `idat64.exe`, a custom IDAPython driver script (`ida-calc-all-metadata.py`), and dynamic instrumentation using Frida to intercept signature hashes and intermediate disassembler buffers.

---

## Verification Pipeline Architecture

The following diagram bridges natural language concepts to the specific code entities involved in orchestrating the cross-tool validation workflow.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Verification Pipeline"]
        TestRunner["Test Runner"] -->|Spawns| HeadlessIDA["Headless IDA Pro"]
        HeadlessIDA -->|Executes Script| IDAScript["IDA Driver Script"]
        TestRunner -->|Attaches Frida| FridaScript["Frida Interceptor"]
        FridaScript -->|Sends Messages| MessageHandler["Python Message Handler"]
    end

    subgraph CodeEntitySpace["Code Entities"]
        TestRunnerCode["test.py:check_against_ida"] -->|subprocess.Popen| IDAProc["idat64.exe"]
        IDAProc -->| -S | IDAScriptCode["ida-calc-all-metadata.py"]
        TestRunnerCode -->|frida.attach| FridaInter["test.py:session.create_script"]
        FridaInter -->|Interceptor.attach| DLLFuncs["ida64.dll (calc_func_metadata, MD5Update, MD5Final)"]
        FridaInter -->|script.on('message')| MsgCallback["test.py:expected.append"]
    end
```
Sources: [test.py:18-92](), [ida-calc-all-metadata.py:1-55]()

---

## IDA Driver Script (`ida-calc-all-metadata.py`)

The IDAPython script `ida-calc-all-metadata.py` automates a headless IDA Pro instance (`idat64.exe`) to iterate through every function in a target binary and programmatically trigger Lumina metadata pull actions. This forces IDA to execute its internal signature generation pipeline.

### Initialization and UI Hooks
The script sets up UI hooks via `ida_kernwin.UI_Hooks` [ida-calc-all-metadata.py:29-32]() and waits for auto-analysis to complete (`ida_auto.auto_wait()`) [ida-calc-all-metadata.py:17](). It disables automatic Lumina pulls on startup to prevent unwanted network chatter (`AutoUseLumina`) [ida-calc-all-metadata.py:13-14](), points configuration directives to a local loopback Lumina server (`127.0.0.1:4443`) [ida-calc-all-metadata.py:24-26](), and opens the disassembly view (`IDA View-A`) [ida-calc-all-metadata.py:9-10]() to satisfy UI dependencies required by Lumina actions.

### Function Iteration Loop
Once analysis finishes, the `ready_to_run()` hook iterates through all non-imported functions using `ida_funcs.get_next_func()` [ida-calc-all-metadata.py:44](), skipping special segment addresses [ida-calc-all-metadata.py:46](), jumping to each function address via `ida_kernwin.jumpto(ea)` [ida-calc-all-metadata.py:47](), and invoking the UI action `LuminaIDAViewPullMd` [ida-calc-all-metadata.py:48](). Upon completion, it abandons the database and exits cleanly [ida-calc-all-metadata.py:50-51]().

```python
class Run(ida_kernwin.UI_Hooks):
    def __init__(self) -> None:
        ida_kernwin.UI_Hooks.__init__(self)

    def ready_to_run(self):
        ea = 0
        while (f:=ida_funcs.get_next_func(ea)):
            ea = f.start_ea
            if not ida_segment.is_spec_ea(ea):
                ida_kernwin.jumpto(ea)
                ida_kernwin.process_ui_action('LuminaIDAViewPullMd')

        ida_idp.process_config_directive('ABANDON_DATABASE=YES')
        ida_pro.qexit(0)
```
Sources: [ida-calc-all-metadata.py:1-55]()

---

## Frida Instrumentation and Hooking (`test.py`)

The test harness uses `frida` to attach to the spawned `idat64.exe` process and hook critical internal functions within `ida64.dll`. 

### Interception Data Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Interception Flow"]
        MetadataEntry["Function Metadata Calculation"] -->|Read Start Address| UpdateMD5["MD5 Update Accumulation"]
        UpdateMD5 -->|Collect Byte Chunks| FinalizeMD5["MD5 Finalization"]
        FinalizeMD5 -->|Read Hash & Buffers| TransmitPayload["Send Message to Python Test Runner"]
    end

    subgraph CodeEntitySpace["Code Entities"]
        MetaHook["Interceptor.attach(metadata)"] -->|args[2].readU64()| UpdateHook["Interceptor.attach(MD5Update)"]
        UpdateHook -->|args[1].readByteArray(args[2])| FinalHook["Interceptor.attach(MD5Final)"]
        FinalHook -->|this.hashAddr.readByteArray(16)| SendMsg["send(funcptr + hash + bytes)"]
    end
```
Sources: [test.py:51-78]()

### Hook Implementation Details
1. **`calc_func_metadata`**: Intercepted to capture the starting effective address (`start_ea`) of the function being processed [test.py:51-56](). The first parameter of `func_t` (argument index `2`) yields the function pointer (`funcptr`) [test.py:53]().
2. **`MD5Update`**: Intercepted to accumulate the raw byte stream evaluated during hashing [test.py:58-62](). Byte buffers are read dynamically using `args[1].readByteArray(args[2].toInt32())` [test.py:60]() and converted to hex strings [test.py:45-49]().
3. **`MD5Final`**: Intercepted on return (`onLeave`) to capture the resulting 16-byte MD5 digest from `args[0]` [test.py:64-77](). Once finalized, a composite payload containing the function address, MD5 hash, and accumulated instruction bytes is sent back to the Python runner [test.py:72]().

Sources: [test.py:18-88]()

---

## Message Payloads and IPC

The Frida script communicates with the `test.py` harness via Frida's messaging system (`send()`). The payload format concatenates space-separated tokens:

$$\text{Payload} = \langle\text{FunctionAddress}\rangle \parallel \text{" "} \parallel \langle\text{MD5Hash}\rangle \parallel \text{" "} \parallel \langle\text{AccumulatedInstructionBytes}\rangle$$

```python
script.on('message', lambda msg, _: expected.append((int((pl:=msg['payload'].split(' '))[0], 16), pl[1], pl[2], pl[3])))
```
Sources: [test.py:91]()

---

## Accuracy Verification and Diffing

The validation runner compares the expected hashes, instruction byte streams, and masks produced by IDA against those generated by Binary Ninja's signature subsystem (`ARCH_MAPPING[arch](bv).calc_func_metadata(f)`) [test.py:100-104]().

If a mismatch occurs under high verbosity settings (`verbosity > 1`) [test.py:137](), the harness disassembles both streams using `capstone` [test.py:129-141]() and computes set differences across instruction strings [test.py:144-155]() to isolate discrepancies in instruction selection, immediate values, or masking logic [test.py:157-174]().

Sources: [test.py:114-180]()

---

# Page: Glossary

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