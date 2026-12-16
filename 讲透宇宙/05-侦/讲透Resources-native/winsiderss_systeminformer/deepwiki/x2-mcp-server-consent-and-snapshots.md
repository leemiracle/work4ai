<!-- source: DeepWiki mcp.deepwiki.com · repo winsiderss/systeminformer · extra page MCP Server, Consent, and Snapshots · fetched 2026-11-16 -->

# MCP Server, Consent, and Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/AgentTools/AgentTools.vcxproj](plugins/AgentTools/AgentTools.vcxproj)
- [plugins/AgentTools/AgentTools.vcxproj.filters](plugins/AgentTools/AgentTools.vcxproj.filters)
- [plugins/AgentTools/CMakeLists.txt](plugins/AgentTools/CMakeLists.txt)
- [plugins/AgentTools/agenttools.h](plugins/AgentTools/agenttools.h)
- [plugins/AgentTools/consent.c](plugins/AgentTools/consent.c)
- [plugins/AgentTools/main.c](plugins/AgentTools/main.c)
- [plugins/AgentTools/mcp.c](plugins/AgentTools/mcp.c)
- [plugins/AgentTools/schema.c](plugins/AgentTools/schema.c)
- [plugins/AgentTools/server.c](plugins/AgentTools/server.c)
- [plugins/AgentTools/target.c](plugins/AgentTools/target.c)
- [plugins/AgentTools/tooldev.c](plugins/AgentTools/tooldev.c)
- [plugins/AgentTools/toolmem.c](plugins/AgentTools/toolmem.c)
- [plugins/AgentTools/toolmod.c](plugins/AgentTools/toolmod.c)
- [plugins/AgentTools/toolnet.c](plugins/AgentTools/toolnet.c)
- [plugins/AgentTools/toolpe.c](plugins/AgentTools/toolpe.c)
- [plugins/AgentTools/toolproc.c](plugins/AgentTools/toolproc.c)
- [plugins/AgentTools/tools.c](plugins/AgentTools/tools.c)
- [plugins/AgentTools/toolstart.c](plugins/AgentTools/toolstart.c)
- [plugins/AgentTools/toolsvc.c](plugins/AgentTools/toolsvc.c)
- [plugins/AgentTools/toolsys.c](plugins/AgentTools/toolsys.c)
- [plugins/AgentTools/toolthrd.c](plugins/AgentTools/toolthrd.c)
- [plugins/AgentTools/toolwnd.c](plugins/AgentTools/toolwnd.c)

</details>



## Purpose and Scope

This section documents the implementation of the **named-pipe IPC server**, **MCP message handling**, **consent gating and session policies**, **target resolution with sequence numbers**, **event monitoring**, and **snapshot caching** inside the AgentTools plugin (`plugins/AgentTools/`) of System Informer. These subsystems establish a secure, controlled, and high-performance conduit for AI agents to interact with system diagnostic tools via the Model Context Protocol (MCP).

Sources: `plugins/AgentTools/agenttools.h:1-235` [plugins/AgentTools/agenttools.h:1-235]()

---

## 1. Named-Pipe IPC Server (MCP Server)

### Design Overview

The MCP server initializes a session-aware named-pipe IPC endpoint (`plugins/AgentTools/server.c:178-198`) that handles inbound client connections (`PAT_CONNECTION` states). Each client connection runs asynchronously, exchanging JSON-RPC messages framed over the named pipe (`plugins/AgentTools/server.c:50-74`).

### Pipe Security Descriptor and Integrity Controls

To prevent unauthorized or low-integrity access, `AtpCreatePipeSecurityDescriptor()` builds a custom security descriptor (`plugins/AgentTools/server.c:76-176`). It configures:
- Access control entries (ACEs) restricting interaction to the current user's security identifier (SID) or logon SID (`plugins/AgentTools/server.c:101-111`).
- Mandatory integrity labels (`AtpMediumLabelSid` or `AtpLowLabelSid`) (`plugins/AgentTools/server.c:114-114`).
- Optional sandboxed client access via the `S-1-15-2-1` (`ALL APPLICATION PACKAGES`) SID when `AllowSandboxedClients` is enabled (`plugins/AgentTools/server.c:38-45`, `plugins/AgentTools/server.c:137-148`).

### Pipe Naming and Lifecycle

Pipe names are partitioned by Windows session ID and elevation status (`plugins/AgentTools/server.c:178-198`):
- Non-elevated: `\\.\pipe\SystemInformer-SessionX`
- Elevated: `\\.\pipe\SystemInformer-Protected-SessionX`

`AtpCreatePipeInstance()` creates individual pipe instances for listening (`plugins/AgentTools/server.c:200-204`), while `AtpConnectionDeleteProcedure()` handles cleanup of closed connection blocks (`plugins/AgentTools/server.c:50-74`).

Sources: `plugins/AgentTools/server.c:1-204` [plugins/AgentTools/server.c:1-204]()

---

## 2. MCP Message Handling and Serialization

### JSON-RPC Framing and Helpers

Communication over the named pipe follows JSON-RPC 2.0 conventions adapted for MCP. File `plugins/AgentTools/mcp.c` provides extensive helper routines:
- `AtpSerialize()` converts internal JSON objects into UTF-8 byte streams (`plugins/AgentTools/mcp.c:145-150`).
- `AtpParseLiteral()` parses inbound JSON buffers into parser trees (`plugins/AgentTools/mcp.c:152-162`).
- `AtpSendError()` and `AtpSendLine()` handle transport-level framing and standard error codes (such as `AT_JSONRPC_INVALID_REQUEST`, `AT_JSONRPC_METHOD_NOT_FOUND`, etc.) (`plugins/AgentTools/mcp.c:235-266`).

### Protocol Versioning and Capabilities

The server negotiates protocol versions (`AT_MODERN_PROTOCOL_VERSION`, legacy array checks) and exposes server metadata (`AtpCreateServerInfo()`) along with capability descriptors (`AtpCreateCapabilities()`, advertising tool, resource, and prompt change notifications) (`plugins/AgentTools/mcp.c:14-233`).

Sources: `plugins/AgentTools/mcp.c:1-266` [plugins/AgentTools/mcp.c:1-266]()

---

## 3. Consent Gating and Session Policies

### Consent Lifecycle and Queuing

Sensitive operations and initial connections are gated by user consent (`plugins/AgentTools/consent.c:1-258`). Consent requests are represented by `AT_CONSENT_REQUEST` structures (`plugins/AgentTools/consent.c:14-47`) and managed serially through a dedicated work queue (`AtpConsentWorkQueue`) (`plugins/AgentTools/consent.c:49-74`).

### Requester Validation and Signer Checking

Before prompting the user, `AtpEnsureLauncherVerified()` inspects the cryptographic signature of the requesting launcher executable using `PhVerifyFile()`, sanitizing display strings for presentation in the consent UI (`plugins/AgentTools/consent.c:147-178`).

Sources: `plugins/AgentTools/consent.c:1-258` [plugins/AgentTools/consent.c:1-258]()

---

## 4. Target Resolution with Sequence Numbers

### Purpose and Mechanics

To protect against stale handles and PID/TID reuse by the kernel, target resolution maps JSON parameters (such as `pid` and `process_sequence_number`) to verified kernel/user objects. 

- `AtResolveProcessTarget()` cross-references requested process IDs with active `PH_PROCESS_ITEM` records and sequence numbers, opening a live handle only after confirming identity validity.
- `AtpResolveThreadTarget()` builds upon process resolution to validate thread identifiers and states.

Sources: `plugins/AgentTools/target.c:1-202` [plugins/AgentTools/target.c:1-202](), `plugins/AgentTools/toolproc.c:75-113` [plugins/AgentTools/toolproc.c:75-113]()

---

## 5. Event Monitoring and Snapshot Caching

### Event Subscriptions

Event monitors hook into System Informer's provider notifications (such as process creation, exit, and module loads) to asynchronously update connected MCP clients via capability change flags (`listChanged`) (`plugins/AgentTools/mcp.c:218-233`).

### Snapshot Caching

To reduce latency during heavy diagnostics, `snapshot.c` caches point-in-time snapshots of system state. Tool handlers query these cached views rather than repeatedly invoking expensive native enumeration APIs.

Sources: `plugins/AgentTools/snapshot.c:1-100` [plugins/AgentTools/snapshot.c:1-100](), `plugins/AgentTools/events.c:1-100` [plugins/AgentTools/events.c:1-100]()

---

## Diagrams

### Diagram: MCP Client Request and Consent Flow

```mermaid
sequenceDiagram
    participant Client as "MCPClient"
    participant Server as "AtpCreatePipeInstance"
    participant Conn as "PAT_CONNECTION"
    participant Consent as "AtConsentInitialize"
    participant Tool as "AtFindTool"

    Client->>Server: "ConnectNamedPipe"
    Server->>Conn: "AtpConnectionDeleteProcedure"
    Client->>Conn: "SimcpMcp JSON-RPC Request"
    Conn->>Consent: "AtpEnsureLauncherVerified"
    alt Consent Required
        Consent->>Consent: "AtpConsentWorkQueue"
        Consent-->>Conn: "User Approval / Denial"
    end
    Conn->>Tool: "Dispatch Tool Handler"
    Tool-->>Client: "AtpSendLine Response"
```

Sources: `plugins/AgentTools/server.c:1-204` [plugins/AgentTools/server.c:1-204](), `plugins/AgentTools/consent.c:1-258` [plugins/AgentTools/consent.c:1-258]()

### Diagram: Architecture of AgentTools IPC and Consent Subsystems

```mermaid
graph TD
    Pipe["Named Pipe IPC Server <br> server.c"] --> Conn["PAT_CONNECTION <br> server.c"]
    Conn --> MCP["MCP Message Parser <br> mcp.c"]
    MCP --> Consent["Consent WorkQueue <br> consent.c"]
    Consent --> Target["Target Resolver <br> target.c"]
    Target --> Tool["Tool Handlers <br> tools.c"]
    Tool --> Snapshot["Snapshot Cache <br> snapshot.c"]
```

Sources: `plugins/AgentTools/server.c:1-204` [plugins/AgentTools/server.c:1-204](), `plugins/AgentTools/consent.c:1-258` [plugins/AgentTools/consent.c:1-258](), `plugins/AgentTools/target.c:1-202` [plugins/AgentTools/target.c:1-202]()

---

## Sources

- `plugins/AgentTools/agenttools.h:1-235` [plugins/AgentTools/agenttools.h:1-235]()
- `plugins/AgentTools/server.c:1-204` [plugins/AgentTools/server.c:1-204]()
- `plugins/AgentTools/mcp.c:1-266` [plugins/AgentTools/mcp.c:1-266]()
- `plugins/AgentTools/consent.c:1-258` [plugins/AgentTools/consent.c:1-258]()
- `plugins/AgentTools/target.c:1-202` [plugins/AgentTools/target.c:1-202]()
- `plugins/AgentTools/toolproc.c:75-113` [plugins/AgentTools/toolproc.c:75-113]()

---

