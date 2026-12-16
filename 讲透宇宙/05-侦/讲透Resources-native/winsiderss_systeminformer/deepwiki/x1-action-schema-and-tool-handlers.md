<!-- source: DeepWiki mcp.deepwiki.com · repo winsiderss/systeminformer · extra page Action Schema and Tool Handlers · fetched 2026-11-16 -->

# Action Schema and Tool Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/AgentTools/AgentTools.vcxproj](plugins/AgentTools/AgentTools.vcxproj)
- [plugins/AgentTools/AgentTools.vcxproj.filters](plugins/AgentTools/AgentTools.vcxproj.filters)
- [plugins/AgentTools/CMakeLists.txt](plugins/AgentTools/CMakeLists.txt)
- [plugins/AgentTools/agenttools.h](plugins/AgentTools/agenttools.h)
- [plugins/AgentTools/main.c](plugins/AgentTools/main.c)
- [plugins/AgentTools/schema.c](plugins/AgentTools/schema.c)
- [plugins/AgentTools/tooladpt.c](plugins/AgentTools/tooladpt.c)
- [plugins/AgentTools/tooldisk.c](plugins/AgentTools/tooldisk.c)
- [plugins/AgentTools/toolfile.c](plugins/AgentTools/toolfile.c)
- [plugins/AgentTools/toolfind.c](plugins/AgentTools/toolfind.c)
- [plugins/AgentTools/toolgpu.c](plugins/AgentTools/toolgpu.c)
- [plugins/AgentTools/toolhndl.c](plugins/AgentTools/toolhndl.c)
- [plugins/AgentTools/toolimg.c](plugins/AgentTools/toolimg.c)
- [plugins/AgentTools/toolmem.c](plugins/AgentTools/toolmem.c)
- [plugins/AgentTools/toolmod.c](plugins/AgentTools/toolmod.c)
- [plugins/AgentTools/toolnet.c](plugins/AgentTools/toolnet.c)
- [plugins/AgentTools/toolpe.c](plugins/AgentTools/toolpe.c)
- [plugins/AgentTools/toolproc.c](plugins/AgentTools/toolproc.c)
- [plugins/AgentTools/tools.c](plugins/AgentTools/tools.c)
- [plugins/AgentTools/toolstart.c](plugins/AgentTools/toolstart.c)
- [plugins/AgentTools/toolsvc.c](plugins/AgentTools/toolsvc.c)
- [plugins/AgentTools/toolsys.c](plugins/AgentTools/toolsys.c)
- [plugins/AgentTools/tooltask.c](plugins/AgentTools/tooltask.c)
- [plugins/AgentTools/toolthrd.c](plugins/AgentTools/toolthrd.c)
- [plugins/AgentTools/toolwnd.c](plugins/AgentTools/toolwnd.c)

</details>



This page documents the **AgentTools (MCP) plugin**'s core action schema (`AT_ACTION`) and its implementation of per-domain tool handlers within System Informer. It covers the structure and semantics of the `AT_ACTION` schema, security tiers, consent classes, target kinds, batching and pagination, and detailed explanations of the key tool handler modules responsible for executing actions across domain objects such as processes, threads, services, modules, memory, handles, disks, GPUs, networks, PE images, files, and windows.

---

## 1. Action Schema (`AT_ACTION`)

The `AT_ACTION` enumeration defines the universe of actions exposed by the AgentTools plugin to external AI agents over the Model Context Protocol (MCP). Each action maps to a specific capability, data query, or control operation in System Informer `[plugins/AgentTools/agenttools.h:72-202]()`.

### Key Structures

- **`AT_ACTION`** (enum): Enumerates supported actions, ranging from `AtActionConnect` to process, thread, service, disk, network, system, and file operations, terminating at `AtActionMaximum` `[plugins/AgentTools/agenttools.h:72-202]()`.
- **`AT_ACTION_INFO`** (struct): Defines metadata for each action, including its security tier, consent class, target kind, required target access mask, confirmation settings, and audit strings `[plugins/AgentTools/agenttools.h:224-235]()`.

Title: Action Schema Relations
```mermaid
classDiagram
    class AT_ACTION_INFO {
      +AT_ACTION Action
      +AT_TIER Tier
      +AT_CONSENT_CLASS Class
      +AT_TARGET_KIND TargetKind
      +ACCESS_MASK TargetAccess
      +PWSTR ConfirmSetting
      +PWSTR Verb
      +PWSTR Headline
      +PWSTR AuditName
    }

    class AT_ACTION {
      <<enumeration>>
      AtActionConnect
      AtActionListProcesses
      AtActionGetProcess
      AtActionSuspendProcess
      AtActionMaximum
    }

    class AT_TIER {
      <<enumeration>>
      AtTierRead
      AtTierSensitiveRead
      AtTierWrite
      AtTierNetworkEgress
    }

    class AT_CONSENT_CLASS {
      <<enumeration>>
      AtConsentClassNone
      AtConsentClassHandleNames
      AtConsentClassThreadStacks
      AtConsentClassProcessMemory
    }

    class AT_TARGET_KIND {
      <<enumeration>>
      AtTargetNone
      AtTargetProcess
      AtTargetThread
      AtTargetService
      AtTargetHandle
      AtTargetConnection
      AtTargetDevice
    }

    AT_ACTION_INFO --> AT_ACTION
    AT_ACTION_INFO --> AT_TIER
    AT_ACTION_INFO --> AT_CONSENT_CLASS
    AT_ACTION_INFO --> AT_TARGET_KIND
```

This static schema is initialized in `plugins/AgentTools/schema.c` (`AtActionInfo` array) and declared in `plugins/AgentTools/agenttools.h` `[plugins/AgentTools/schema.c:14-125](), [plugins/AgentTools/agenttools.h:64-235]()`.

### Security Tiers (`AT_TIER`)

- **`AtTierRead`**: Read-only, non-sensitive data queries `[plugins/AgentTools/agenttools.h:64-70]()`.
- **`AtTierSensitiveRead`**: Sensitive data reads requiring higher privileges or specific consent `[plugins/AgentTools/agenttools.h:64-70]()`.
- **`AtTierWrite`**: State-changing or control operations `[plugins/AgentTools/agenttools.h:64-70]()`.
- **`AtTierNetworkEgress`**: Network transmission or data exfiltration actions `[plugins/AgentTools/agenttools.h:64-70]()`.

### Consent Classes (`AT_CONSENT_CLASS`)

Determine the level of user consent needed, ranging from `AtConsentClassNone` to explicit consent for sensitive objects like handle names (`AtConsentClassHandleNames`), thread stacks (`AtConsentClassThreadStacks`), or process memory (`AtConsentClassProcessMemory`) `[plugins/AgentTools/agenttools.h:204-211]()`.

### Target Kinds (`AT_TARGET_KIND`)

Specifies the entity type addressed by an action, such as `AtTargetProcess`, `AtTargetThread`, `AtTargetService`, `AtTargetHandle`, `AtTargetConnection`, `AtTargetDevice`, or `AtTargetNone` for global/system-wide requests `[plugins/AgentTools/agenttools.h:213-222]()`.

Sources: `plugins/AgentTools/agenttools.h:64-235](), [plugins/AgentTools/schema.c:14-125]()`

---

## 2. Batching, Pagination, and Security

The plugin supports optional parameters (such as limits, offsets, or timeouts) interpreted by individual tool handlers to slice dataset returns and implement pagination. 

Security validation is enforced across multiple layers during dispatch:
1. Validating the required `AT_TIER` for the action `[plugins/AgentTools/tools.c:231-233]()`.
2. Checking user consent based on the action's `AT_CONSENT_CLASS`.
3. Verifying object access permissions (`TargetAccess`) on target handles and processes.
4. Confirming process elevation and kernel driver availability (`KsiLevel`, `PhGetOwnTokenAttributes`) `[plugins/AgentTools/tools.c:145-160]()`.
5. Emitting error hints in structured responses via helper routines like `AtAddErrorHints` `[plugins/AgentTools/tools.c:140-193]()`.

Error handling is centralized in `plugins/AgentTools/tools.c` using functions like `AtSetToolError`, `AtSetToolStatusError`, and `AtAddErrorHints` `[plugins/AgentTools/tools.c:14-62, 140-193]()`.

Sources: `plugins/AgentTools/tools.c:14-193, 231-233]()`

---

## 3. Tool Handlers Overview

Tool handlers partition execution across domain-specific files. Each module parses inputs, queries System Informer data structures, formats JSON outcomes, and enforces security constraints.

| Domain | Tool Handler File | Key Actions Handled |
| :--- | :--- | :--- |
| **Process** | `toolproc.c` `[plugins/AgentTools/toolproc.c:1-12]()` | Listing processes, getting process details, history, modules, threads, handles, memory regions, tokens, and windows `[plugins/AgentTools/schema.c:21-72]()`. |
| **Thread** | `toolthrd.c` `[plugins/AgentTools/toolthrd.c:1-12]()` | Thread suspension, resumption, termination, stack walking, wait chain analysis `[plugins/AgentTools/schema.c:108-111]()`. |
| **Service** | `toolsvc.c` `[plugins/AgentTools/toolsvc.c:1-12]()` | Service listing, configuration updates, start, stop, pause, continue, and restart `[plugins/AgentTools/schema.c:131-138]()`. |
| **Module** | `toolmod.c` | Module enumeration and symbol resolution. |
| **Memory** | `toolmem.c` | Reading and searching process virtual memory regions `[plugins/AgentTools/schema.c:199-200]()`. |
| **Handle** | `toolhndl.c` | Querying handle details and searching object handles system-wide `[plugins/AgentTools/schema.c:104, 110]()`. |
| **Disk** | `tooldisk.c` | Disk identity, performance metrics, and health information `[plugins/AgentTools/schema.c:140-142]()`. |
| **GPU** | `toolgpu.c` | GPU usage statistics, adapter enumeration, and process-level GPU metrics `[plugins/AgentTools/schema.c:154-156]()`. |
| **Network** | `toolnet.c` | Network adapters, routing, connection listing, and connection termination `[plugins/AgentTools/schema.c:144-150]()`. |
| **PE Image** | `toolpe.c` `[plugins/AgentTools/toolpe.c:1-12]()` | PE header parsing, signature verification, export/import enumeration, hashes `[plugins/AgentTools/schema.c:190-192]()`. |
| **File** | `toolfile.c` | File usage, scan results, hash lookups, and signature checks. |
| **Window** | `toolwnd.c` | Desktop window enumeration, window state changes, and closing windows `[plugins/AgentTools/schema.c:74-88]()`. |

Sources: `plugins/AgentTools/schema.c:21-200](), [plugins/AgentTools/toolproc.c:1-12](), [plugins/AgentTools/toolthrd.c:1-12](), [plugins/AgentTools/toolsvc.c:1-12](), [plugins/AgentTools/toolpe.c:1-12]()`

---

## 4. Data Flow and Key Implementations

### Action Execution Flow

1. **Input Reception**: An MCP request arrives containing an action name and JSON arguments.
2. **Action Lookup**: The string action identifier is mapped to an `AT_ACTION` enum via `AtFindTool` in `tools.c` `[plugins/AgentTools/tools.c:259-262]()`.
3. **Security Validation**: Access tiers, user consent, driver presence, and elevation requirements are checked against `AT_ACTION_INFO` `[plugins/AgentTools/tools.c:140-193, 231-233]()`.
4. **Dispatch**: Control transfers to the corresponding domain handler (e.g., `toolproc.c`, `toolthrd.c`, `toolsvc.c`).
5. **Data Acquisition**: The handler queries kernel/user-mode data providers or performs OS API calls.
6. **Serialization**: Results are serialized into JSON objects or arrays.
7. **Response Delivery**: Formatted JSON data or standard error envelopes are returned to the MCP caller `[plugins/AgentTools/tools.c:14-30]()`.

Sources: `plugins/AgentTools/tools.c:14-30, 140-193, 259-262]()`

---

## 5. Selected Tool Handler Details

### 5.1 Process Tool Handler (`toolproc.c`)
- Implements process listing, detail retrieval, environment parsing, and process mitigations `[plugins/AgentTools/schema.c:21-48]()`.
- Constructs JSON rows for processes containing PIDs, sequence numbers, parent PIDs, user accounts, session IDs, CPU/memory usage counters, and thread/handle counts `[plugins/AgentTools/toolproc.c:86-113]()`.
- Supports optional signature verification and known process command-line parsing `[plugins/AgentTools/toolproc.c:109-111, 158-202]()`.

### 5.2 Thread Tool Handler (`toolthrd.c`)
- Implements thread operations (suspend, resume, terminate, cancel I/O) `[plugins/AgentTools/schema.c:126-129]()`.
- Resolves thread states, wait reasons, start addresses, stack frames, and symbol resolution levels `[plugins/AgentTools/toolthrd.c:18-97, 193-238]()`.
- Integrates with the symbol provider subsystem (`PhCreateSymbolProvider`) to walk and symbolicate thread stacks `[plugins/AgentTools/toolthrd.c:99-112]()`.

### 5.3 Service Tool Handler (`toolsvc.c`)
- Manages Windows services (`AtActionListServices`, `AtActionGetService`, `AtActionStartService`, `AtActionStopService`, etc.) `[plugins/AgentTools/schema.c:131-138]()`.
- Enforces description length limits (`AT_SERVICE_DESCRIPTION_MAXIMUM`) and validates start type mappings (`AtParseServiceStartType`) `[plugins/AgentTools/toolsvc.c:16-48]()`.
- Serializes service properties, including accepted controls, state, binary paths, and verification results `[plugins/AgentTools/toolsvc.c:138-197]()`.

Sources: `plugins/AgentTools/toolproc.c:86-202](), [plugins/AgentTools/toolthrd.c:18-238](), [plugins/AgentTools/toolsvc.c:16-197]()`

---

## 6. Diagram: Natural Language Space to Code Entity Space Mapping

This diagram maps high-level domain concepts to their underlying implementation files, enums, and dispatch functions.

Title: DomainToCodeMapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        PROCESS["Process"]
        THREAD["Thread"]
        SERVICE["Service"]
        HANDLE["Handle"]
        MODULE["Module"]
        MEMORY["Memory"]
        DISK["Disk"]
        GPU["GPU"]
        NETWORK["Network"]
        PE["PE Image"]
        FILE["File"]
        WINDOW["Window"]
    end

    subgraph "Code Entity Space"
        TOOLPROC["toolproc.c"]
        TOOLTHRD["toolthrd.c"]
        TOOL_SVC["toolsvc.c"]
        TOOLHNDL["toolhndl.c"]
        TOOLMOD["toolmod.c"]
        TOOLMEM["toolmem.c"]
        TOOLDISK["tooldisk.c"]
        TOOLGPU["toolgpu.c"]
        TOOLNET["toolnet.c"]
        TOOLPE["toolpe.c"]
        TOOLFILE["toolfile.c"]
        TOOLWND["toolwnd.c"]

        ENUM_AT_ACTION["AT_ACTION enum (agenttools.h)"]
        STRUCT_AT_ACTION_INFO["AT_ACTION_INFO struct (schema.c)"]
        FUNC_AT_FIND_TOOL["AtFindTool() (tools.c)"]
        FUNC_AT_SET_ERROR["AtSetToolError() (tools.c)"]
    end

    PROCESS -->|Handled by| TOOLPROC
    THREAD -->|Handled by| TOOLTHRD
    SERVICE -->|Handled by| TOOL_SVC
    HANDLE -->|Handled by| TOOLHNDL
    MODULE -->|Handled by| TOOLMOD
    MEMORY -->|Handled by| TOOLMEM
    DISK -->|Handled by| TOOLDISK
    GPU -->|Handled by| TOOLGPU
    NETWORK -->|Handled by| TOOLNET
    PE -->|Handled by| TOOLPE
    FILE -->|Handled by| TOOLFILE
    WINDOW -->|Handled by| TOOLWND

    ENUM_AT_ACTION --> STRUCT_AT_ACTION_INFO
    STRUCT_AT_ACTION_INFO --> FUNC_AT_FIND_TOOL
    FUNC_AT_FIND_TOOL -->|Dispatches action| TOOLPROC
    FUNC_AT_FIND_TOOL -->|Dispatches action| TOOLTHRD
    FUNC_AT_FIND_TOOL -->|Dispatches action| TOOL_SVC
    FUNC_AT_SET_ERROR --> TOOLPROC
    FUNC_AT_SET_ERROR --> TOOLTHRD
    FUNC_AT_SET_ERROR --> TOOL_SVC
```

Sources: `plugins/AgentTools/schema.c:1-125](), [plugins/AgentTools/tools.c:1-262](), [plugins/AgentTools/toolproc.c:1-12](), [plugins/AgentTools/toolthrd.c:1-12](), [plugins/AgentTools/toolsvc.c:1-12]()`

---

## 7. Diagram: Action Handling Data Flow

This sequence diagram illustrates the processing pipeline from an incoming MCP client request through validation and domain handler dispatch.

Title: ActionHandlingSequence
```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant AgentTools as AgentTools Plugin (mcp.c / server.c)
    participant Core as System Informer Core / phlib
    participant ToolProc as toolproc.c
    participant ToolThrd as toolthrd.c
    participant ToolSvc as toolsvc.c

    Client->>AgentTools: "Send MCP request (action + args)"
    AgentTools->>AgentTools: "Parse action string and call AtFindTool()"
    AgentTools->>AgentTools: "Validate access tier, consent, elevation"
    AgentTools->>AgentTools: "Validate and parse arguments"
    alt TargetKind == Process
        AgentTools->>ToolProc: "Dispatch to process handler"
        ToolProc->>Core: "Query internal data / NT APIs"
        Core-->>ToolProc: "Return process items"
        ToolProc->>AgentTools: "JSON result or error"
    else TargetKind == Thread
        AgentTools->>ToolThrd: "Dispatch to thread handler"
        ToolThrd->>Core: "Query thread state / stack walk"
        Core-->>ToolThrd: "Return thread info"
        ToolThrd->>AgentTools: "JSON response"
    else TargetKind == Service
        AgentTools->>ToolSvc: "Dispatch to service handler"
        ToolSvc->>Core: "Query SCM / service status"
        Core-->>ToolSvc: "Return service items"
        ToolSvc->>AgentTools: "Response"
    end
    AgentTools->>Client: "MCP response (JSON result or error)"
```

Sources: `plugins/AgentTools/tools.c:14-262](), [plugins/AgentTools/toolproc.c:86-113](), [plugins/AgentTools/toolthrd.c:240-265](), [plugins/AgentTools/toolsvc.c:161-197]()`

---

## 8. References

- `plugins/AgentTools/agenttools.h` — Defines `AT_ACTION`, tiers, consent classes, target kinds, and `AT_ACTION_INFO` `[plugins/AgentTools/agenttools.h:64-235]()`
- `plugins/AgentTools/schema.c` — Static `AtActionInfo` metadata array `[plugins/AgentTools/schema.c:14-125]()`
- `plugins/AgentTools/tools.c` — Common tool utility functions, error management, and policy lookups `[plugins/AgentTools/tools.c:14-262]()`
- `plugins/AgentTools/toolproc.c` — Process domain handler implementation `[plugins/AgentTools/toolproc.c:86-202]()`
- `plugins/AgentTools/toolthrd.c` — Thread domain handler and stack walking implementation `[plugins/AgentTools/toolthrd.c:18-238]()`
- `plugins/AgentTools/toolsvc.c` — Service domain handler and configuration tools `[plugins/AgentTools/toolsvc.c:16-197]()`

Sources: `plugins/AgentTools/agenttools.h:64-235](), [plugins/AgentTools/schema.c:14-125](), [plugins/AgentTools/tools.c:14-262](), [plugins/AgentTools/toolproc.c:86-202](), [plugins/AgentTools/toolthrd.c:18-238](), [plugins/AgentTools/toolsvc.c:16-197]()`

---

