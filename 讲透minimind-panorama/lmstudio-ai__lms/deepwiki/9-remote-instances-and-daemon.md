<!-- source: DeepWiki mcp.deepwiki.com · repo lmstudio-ai/lms · page 9 Remote Instances and Daemon · fetched 2026-11-26 -->

# Remote Instances and Daemon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/subcommands/daemon/down.ts](src/subcommands/daemon/down.ts)
- [src/subcommands/daemon/index.ts](src/subcommands/daemon/index.ts)
- [src/subcommands/daemon/status.ts](src/subcommands/daemon/status.ts)
- [src/subcommands/link/enable.ts](src/subcommands/link/enable.ts)
- [src/subcommands/link/status.ts](src/subcommands/link/status.ts)

</details>



This section covers the management of the background processes that power LM Studio and the networking capabilities used to connect multiple instances across different devices. These operations are handled primarily through the `lms link` and `lms daemon` command groups.

The `lms` CLI interacts with a background process that can be either the full LM Studio graphical application or a headless background process known as `llmster` [src/subcommands/daemon/status.ts:37-38]().

### System Architecture Overview

The following diagram illustrates the relationship between the CLI commands, the `LmsClient`, and the background processes (`llmster` or LM Studio).

**Process and Connection Architecture**
```mermaid
graph TD
    subgraph "CLI Space"
        A["lms daemon [up/down]"] -- "Spawns/Kills" --> D["llmster Process"]
        B["lms link [enable/status]"] -- "RPC via LmsClient" --> C["LmsClient"]
    end

    subgraph "Background Space"
        D -- "Exposes" --> E["Local API Server"]
        F["LM Studio App"] -- "Exposes" --> E
        C -- "connects to" --> E["tryFindLocalAPIServer"]
    end

    subgraph "Remote Space"
        G["Remote Device A"] <.. "LM Link Protocol" ..> E
        H["Remote Device B"] <.. "LM Link Protocol" ..> E
    end

    style D stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```
**Sources:** [src/subcommands/daemon/status.ts:22-40](), [src/subcommands/link/enable.ts:20-23]()

---

## LM Link

LM Link is a networking feature that allows local LM Studio instances to discover and communicate with other instances on different devices. This enables remote model resolution and distributed inference across a peer-to-peer network.

The `lms link` command group manages the lifecycle and configuration of this connection:
- **Enable/Disable**: Toggles the LM Link service on the local device using `client.repository.lmLink.setDisabled` [src/subcommands/link/enable.ts:22]().
- **Status Monitoring**: Displays whether the device is `online`, `offline`, or encountering blocking issues like `notLoggedIn`, `noAccess`, or `badVersion` [src/subcommands/link/status.ts:8-13](), [src/subcommands/link/status.ts:79-106]().
- **Peer Discovery**: Lists other available devices (peers) and the specific model instances currently loaded on them by checking `deviceIdentifier` metadata [src/subcommands/link/status.ts:157-178]().

For details, see [LM Link](#9.1).

**Sources:** [src/subcommands/link/index.ts:8-16](), [src/subcommands/link/enable.ts:10-12](), [src/subcommands/link/status.ts:15-17](), [src/subcommands/link/status.ts:34-60]()

---

## Daemon Management

The `llmster` daemon is the headless version of the LM Studio backend. It allows users to run LLM services in the background without keeping the GUI application open.

The `lms daemon` command group provides administrative control over this process:
- **Lifecycle**: Commands to start (`up`) and stop (`down`) the background process. Stopping the daemon involves calling `client.system.requestShutdown()` if the process is identified as `isDaemon` [src/subcommands/daemon/down.ts:25-27]().
- **Updates**: A dedicated `update` command that handles upgrading the `llmster` binary [src/subcommands/daemon/update.ts:5]().
- **Inspection**: The `status` command uses `tryFindLocalAPIServer` to detect the backend and `client.system.getInfo()` to retrieve the PID and version [src/subcommands/daemon/status.ts:22-39]().

For details, see [Daemon Management](#9.2).

**Sources:** [src/subcommands/daemon/index.ts:7-13](), [src/subcommands/daemon/status.ts:11-14](), [src/subcommands/daemon/down.ts:8-10]()

---

### Entity Mapping: Command to Code

This diagram maps the natural language commands to the specific TypeScript files and the `LmsClient` repositories responsible for their execution.

**Command Entity Mapping**
```mermaid
classDiagram
    class lms_link {
        +enable.ts
        +status.ts
        +shared.ts
    }
    class lms_daemon {
        +up.ts
        +down.ts
        +status.ts
        +update.ts
    }
    class LmsClient {
        +repository.lmLink
        +system.getInfo()
        +system.requestShutdown()
        +llm.listLoaded()
    }

    lms_link ..> LmsClient : "calls lmLink.status()"
    lms_link ..> LmsClient : "calls lmLink.setDisabled()"
    lms_daemon ..> LmsClient : "calls system.getInfo()"
    lms_daemon ..> LmsClient : "calls system.requestShutdown()"
```
**Sources:** [src/subcommands/link/enable.ts:22-23](), [src/subcommands/link/status.ts:34-41](), [src/subcommands/daemon/status.ts:30-31](), [src/subcommands/daemon/down.ts:24-27]()

---

