<!-- source: DeepWiki mcp.deepwiki.com · repo rtfmkiesel/advantage · page 4 Frida Instrumentation Scripts · fetched 2026-11-16 -->

# Frida Instrumentation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida/rpc_dump_contracts.js](frida/rpc_dump_contracts.js)
- [frida/rpc_dump_requests.js](frida/rpc_dump_requests.js)

</details>



The `frida/` directory contains JavaScript instrumentation scripts designed for reconnaissance and reverse engineering of the Lenovo Vantage RPC mechanism. These scripts leverage the Frida dynamic instrumentation toolkit to intercept calls within the `VantageRpcClient.dll` module. 

By monitoring the communication between legitimate Lenovo components, researchers can discover the available RPC surface area—specifically "Contracts" and "Commands"—which are required parameters for the `advantage` tool.

### Reconnaissance Workflow

Before using `advantage` to trigger an RPC call, a researcher must identify a valid target. The Frida scripts facilitate this by hooking the primary export used for RPC communication.

**System to Code Mapping: RPC Interception**

The following diagram illustrates how the Frida scripts bridge the gap between a running process and the underlying code entities in `VantageRpcClient.dll`.

| System Concept | Code Entity |
| :--- | :--- |
| **RPC Entry Point** | `MakeRpcRequest` (Exported Function) |
| **Module Target** | `VantageRpcClient.dll` |
| **Data Format** | UTF-8 Encoded JSON Strings |
| **Hooking Engine** | `Interceptor.attach` |

**RPC Hooking Architecture**
```mermaid
graph TD
    subgraph "Target Process (e.g., LenovoVantage.exe)"
        A["VantageRpcClient.dll"] -- "Exports" --> B["MakeRpcRequest"]
    end

    subgraph "Frida Script Context"
        C["Process.enumerateModules()"] -- "Locates" --> A
        D["mod.getExportByName('MakeRpcRequest')"] -- "Resolves" --> B
        E["Interceptor.attach(exp, ...)"] -- "Hooks" --> B
    end

    B -- "Intercepts args[0] (Pointer)" --> F["requestPtr.readUtf8String(length)"]
    F --> G["JSON.parse(strData)"]
    G --> H["Data Processing (Deduplication or Unwrapping)"]
```
Sources: [frida/rpc_dump_contracts.js:4-18](), [frida/rpc_dump_requests.js:31-45]()

---

### Contract and Command Discovery

The `rpc_dump_contracts.js` script is used to map the available API surface. It specifically targets the `contract` and `command` fields within the JSON request objects passed to `MakeRpcRequest`. To prevent log spam, it maintains an internal state to ensure each unique pair is only logged once.

For details, see [rpc_dump_contracts.js — Contract Discovery](#4.1).

**Discovery Logic Flow**
```mermaid
graph LR
    subgraph "JSON Request Structure"
        JSON["{ 'contract': '...', 'command': '...', 'payload': '...' }"]
    end

    subgraph "rpc_dump_contracts.js"
        P["JSON.parse(strData)"]
        S["knownCC (Set)"]
        L["console.log(cc)"]
    end

    JSON --> P
    P -- "Extract" --> CC["contract:command"]
    CC --> S
    S -- "New Unique Pair?" --> L
```
Sources: [frida/rpc_dump_contracts.js:1-1, 28-35]()

---

### Full Request Analysis

While discovering contracts is useful for mapping, understanding the structure of the `payload` requires deeper inspection. `rpc_dump_requests.js` provides a more verbose output by recursively unwrapping the JSON data. This is necessary because the Lenovo RPC protocol often embeds JSON strings within other JSON strings (nested serialization).

The script utilizes a normalization pipeline consisting of `tryParseJSON` and `unwrapJSON` to produce a human-readable, pretty-printed representation of the entire request.

For details, see [rpc_dump_requests.js — Full Request Logging](#4.2).

**Data Normalization Pipeline**
| Function | Responsibility |
| :--- | :--- |
| `tryParseJSON` | Attempts to parse a string as JSON; returns the original value if parsing fails. |
| `unwrapJSON` | Recursively traverses objects and arrays, applying `tryParseJSON` to every string field. |
| `JSON.stringify` | Outputs the fully expanded object with indentation for analysis. |

Sources: [frida/rpc_dump_requests.js:1-28, 55-57]()

---

