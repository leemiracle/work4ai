<!-- source: DeepWiki mcp.deepwiki.com · repo rtfmkiesel/advantage · page 5 Registry & Diagnostic Helpers · fetched 2026-11-16 -->

# Registry & Diagnostic Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [registry/enable_vantage_cdp.reg](registry/enable_vantage_cdp.reg)
- [registry/enable_vantage_logs.reg](registry/enable_vantage_logs.reg)

</details>



The `registry/` directory contains supplementary configuration files used to augment the visibility of Lenovo Vantage internal operations during security research. These helpers facilitate debugging by exposing internal communication ports and increasing the verbosity of the service's telemetry.

### Overview of Diagnostic Capabilities

When auditing the Lenovo Vantage RPC surface, the default service configuration often suppresses detailed error messages and internal state transitions. The provided `.reg` files modify the behavior of the `VantageService` to assist in:
*   **Dynamic Analysis**: Enabling remote debugging interfaces for the core service.
*   **Forensics & Correlation**: Generating high-resolution trace logs to verify if an RPC command triggered the expected internal logic.

### Diagnostic Architecture

The following diagram illustrates how these registry modifications affect the `VantageService` environment and interact with the research workflow.

**Vantage Diagnostic Flow**
```mermaid
graph TD
    subgraph "Windows Registry (HKLM)"
        REG_CDP["WOW6432Node\Lenovo\VantageService"]
        REG_LOG["VantageService\FileLogger"]
    end

    subgraph "Lenovo Vantage Service"
        SVC_CORE["VantageService.exe"]
        CDP_SERVER["Chrome DevTools / Debug Port"]
        TRACE_ENG["Trace Logging Engine"]
    end

    REG_CDP -- "DebuggingPortEnabled='true'" --> CDP_SERVER
    REG_LOG -- "AllLogs='Trace'" --> TRACE_ENG
    
    RESEARCHER((Researcher)) -- "Inspect State" --> CDP_SERVER
    TRACE_ENG -- "Write to Disk" --> LOG_FILES[".log Files"]
    RESEARCHER -- "Analyze Logs" --> LOG_FILES
```
Sources: [registry/enable_vantage_cdp.reg:3-4](), [registry/enable_vantage_logs.reg:3-4]()

---

### Registry Components

| File | Registry Key | Value | Purpose |
| :--- | :--- | :--- | :--- |
| `enable_vantage_cdp.reg` | `...\Lenovo\VantageService` | `DebuggingPortEnabled="true"` | Enables the Chrome DevTools Protocol (CDP) port for the service. |
| `enable_vantage_logs.reg` | `...\VantageService\FileLogger` | `AllLogs="Trace"` | Sets the global logging level to the most verbose ("Trace") level. |

#### enable_vantage_cdp.reg — Debug Port {#5.1}

This helper targets the `HKLM\SOFTWARE\WOW6432Node\Lenovo\VantageService` key. By setting `DebuggingPortEnabled` to `"true"`, the Vantage service is instructed to open a debugging port. This is particularly useful for researchers who need to attach debuggers or inspect the internal state of the service's web-based components or orchestration logic.

For details on implementation and usage, see [enable_vantage_cdp.reg — Debug Port](#5.1).

**Sources:**
*   [registry/enable_vantage_cdp.reg:3-4]()

#### enable_vantage_logs.reg — Verbose Logging {#5.2}

This helper modifies the `FileLogger` subkey. Setting `AllLogs` to `"Trace"` overrides the default logging filters. In a research context, this is applied before executing commands via `advantage.exe` to capture the service's reaction to specific RPC payloads. It allows for the correlation of `MakeRpcRequest` calls with backend service errors or file system activities.

For details on log locations and correlation techniques, see [enable_vantage_logs.reg — Verbose Logging](#5.2).

**Sources:**
*   [registry/enable_vantage_logs.reg:3-4]()

### Research Session Integration

These helpers are typically applied at the start of a research session. Because they modify `HKEY_LOCAL_MACHINE`, administrative privileges are required to merge them. After merging, the `VantageService` usually requires a restart to pick up the new configuration.

**Typical Workflow:**
1.  Apply `enable_vantage_logs.reg`.
2.  Restart `VantageService`.
3.  Execute `advantage.exe -contract <C> -command <M>`.
4.  Examine logs for `Trace` level entries corresponding to the command execution.

**Sources:**
*   [registry/enable_vantage_cdp.reg:1-4]()
*   [registry/enable_vantage_logs.reg:1-4]()

---

