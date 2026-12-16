<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenAgentCore · extra page Runtime Preparation and Environment Files · fetched 2026-12-14 -->

# Runtime Preparation and Environment Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/internal/dispatch/runtime_preparation.go](apps/daemon/internal/dispatch/runtime_preparation.go)
- [apps/daemon/internal/dispatch/runtime_preparation_test.go](apps/daemon/internal/dispatch/runtime_preparation_test.go)
- [apps/daemon/internal/localworkspace/runtime_initialization_process.go](apps/daemon/internal/localworkspace/runtime_initialization_process.go)
- [apps/daemon/internal/localworkspace/runtime_initialization_test.go](apps/daemon/internal/localworkspace/runtime_initialization_test.go)
- [apps/daemon/internal/localworkspace/snapshot_marker_test.go](apps/daemon/internal/localworkspace/snapshot_marker_test.go)
- [contracts/agents-api/environment-files.md](contracts/agents-api/environment-files.md)
- [contracts/agents-api/environments.md](contracts/agents-api/environments.md)
- [contracts/agents-api/zh/environment-files.md](contracts/agents-api/zh/environment-files.md)
- [contracts/agents-api/zh/environments.md](contracts/agents-api/zh/environments.md)
- [internal/agentdaemon/proto/runtime_prepare.go](internal/agentdaemon/proto/runtime_prepare.go)
- [internal/agentdaemon/proto/runtime_prepare_test.go](internal/agentdaemon/proto/runtime_prepare_test.go)
- [services/core/internal/execution/environment_file_write.go](services/core/internal/execution/environment_file_write.go)
- [services/core/internal/execution/environment_file_write_test.go](services/core/internal/execution/environment_file_write_test.go)
- [services/core/internal/execution/runtime_capabilities_test.go](services/core/internal/execution/runtime_capabilities_test.go)
- [services/core/internal/execution/runtime_compute_wake_test.go](services/core/internal/execution/runtime_compute_wake_test.go)
- [services/core/internal/execution/runtime_connections.go](services/core/internal/execution/runtime_connections.go)
- [services/core/internal/execution/runtime_initialization.go](services/core/internal/execution/runtime_initialization.go)
- [services/core/internal/execution/runtime_pending.go](services/core/internal/execution/runtime_pending.go)
- [services/core/internal/execution/runtime_pending_test.go](services/core/internal/execution/runtime_pending_test.go)
- [services/core/internal/execution/runtime_setup.go](services/core/internal/execution/runtime_setup.go)
- [services/core/internal/execution/runtime_setup_test.go](services/core/internal/execution/runtime_setup_test.go)
- [services/core/internal/runtimegateway/runtime_prepare_test.go](services/core/internal/runtimegateway/runtime_prepare_test.go)
- [services/core/tests/integration/runtime_initialization_test.go](services/core/tests/integration/runtime_initialization_test.go)

</details>



This page details the mechanisms for preparing and managing runtime environments within OpenAgentCore, focusing on the initialization process, capability negotiation, handling of pending connections, and the semantics of environment file operations. It covers how the Core service orchestrates the setup of execution resources for Sessions, whether hosted by OpenAgentCore or self-hosted by the user.

## Environment Lifecycle and Configuration

An `Environment` represents the execution resource for a `Session`, encompassing the machine, workspace, and prepared capabilities required by a `Harness`. Environments are not created independently but are configured as part of a `Session`'s `environment` configuration [contracts/agents-api/environments.md:5-6](). `Environment Templates` provide reusable preparation configurations that are resolved during `Session` creation [contracts/agents-api/environments.md:6-7]().

The lifecycle of an `Environment` involves several states: `pending`, `connected`, `disconnected`, `expired`, and `failed` [contracts/agents-api/environments.md:35-35](). The Core service creates an `Environment` record within the `Session` creation transaction, with its initial state being `pending` [contracts/agents-api/environments.md:41-41]().

Environments can be either `openai_hosted` or `self_hosted` [contracts/agents-api/environments.md:46-46]().
*   **`openai_hosted`**: The `Environment` is hosted by a configured Sandbox Provider (E2B, Docker, or microsandbox) [contracts/agents-api/environments.md:58-58](). Core manages the compute and filesystem lifetime [contracts/agents-api/environments.md:51-51](). Session creation commits the Session and Environment before the Worker provisions compute [contracts/agents-api/environments.md:60-61]().
*   **`self_hosted`**: The application owns the machine and provides a `workspace_directory` and optional `capability_directories` [contracts/agents-api/environments.md:70-71](). Core returns an `Environment ID`, `remote_url`, and an installation command for the daemon [contracts/agents-api/environments.md:71-72](). The application is responsible for the compute, workspace, and file lifetime [contracts/agents-api/environments.md:78-78]().

### Environment Setup Operations

The setup of an environment involves a series of operations defined by `environmentconfig.Setup` [services/core/internal/execution/runtime_setup.go:39-39](). These operations are translated into `runtimeSetupOperation` structs, each containing a `proto.RuntimePreparePayload` and associated data [services/core/internal/execution/runtime_setup.go:17-21]().

The `setupOperations` function [services/core/internal/execution/runtime_setup.go:39-79]() constructs a list of these operations, which can include:
*   **Configuration**: Setting environment variables (`env`) [services/core/internal/execution/runtime_setup.go:50-50]().
*   **Skill Installation**: Installing agent skills (`skill`) [services/core/internal/execution/runtime_setup.go:51-54]().
*   **Plugin Installation**: Installing agent plugins (`plugin`) [services/core/internal/execution/runtime_setup.go:55-57]().
*   **Package Installation**: Installing NPM or Python packages (`npm`, `python`) [services/core/internal/execution/runtime_setup.go:58-64]().
*   **Custom Commands**: Executing arbitrary setup commands (`setup`) [services/core/internal/execution/runtime_setup.go:65-69]().
*   **Finalization**: Specifying capability directories and installed plugins/skills (`finalize`) [services/core/internal/execution/runtime_setup.go:71-77]().

Each `runtimeSetupOperation` is executed by the `runRuntimeSetup` function [services/core/internal/execution/runtime_setup.go:85-105](), which sends a `proto.RuntimePreparePayload` to the runtime peer. The `BudgetMS` field in the payload specifies the allowed execution time for the operation [services/core/internal/execution/runtime_setup.go:95-96]().

#### Diagram: Environment Setup Data Flow

```mermaid
graph TD
    A[Session Configuration] --> B{environmentconfig.Setup};
    B --> C[setupOperations()];
    C --> D{List of runtimeSetupOperation};
    D -- For each operation --> E[runRuntimeSetup(ctx, peer, identity, operation)];
    E --> F[peer.PrepareRuntime(ctx, ..., payload, data)];
    F --> G{RuntimePrepareResultPayload};
    G -- Outcome: "completed" --> H[Success];
    G -- Outcome: "rejected" or "failed" --> I[runtimeStepFailure];
    G -- Other outcomes --> J[Error: "environment initialization operation unconfirmed"];

    subgraph Core Service
        B
        C
        D
        E
    end

    subgraph Runtime Daemon
        F
        G
    end
```
Sources:
- [services/core/internal/execution/runtime_setup.go:17-21]()
- [services/core/internal/execution/runtime_setup.go:39-39]()
- [services/core/internal/execution/runtime_setup.go:39-79]()
- [services/core/internal/execution/runtime_setup.go:85-105]()
- [services/core/internal/execution/runtime_setup.go:95-96]()

## Capability Negotiation

Capability negotiation is a critical part of runtime preparation, ensuring that the `Runtime` daemon has the necessary tools and configurations to execute `Turns`. The `proto.RuntimePreparePayload` [internal/agentdaemon/proto/runtime_prepare.go:40-58]() is the primary message used for this. It includes fields for `EnvironmentID`, `SessionID`, `Action` (e.g., "skill", "plugin", "file", "initialize", "finalize"), and metadata for the specific capability being prepared.

The `ValidRuntimePrepareRequest` function [internal/agentdaemon/proto/runtime_prepare.go:68-141]() validates these payloads, checking for:
*   **Budget**: `BudgetMS` must be within `RuntimePrepareMaxBudgetMS` [internal/agentdaemon/proto/runtime_prepare.go:70-71]().
*   **Identity**: Valid `EnvironmentID` and `SessionID` UUIDs [internal/agentdaemon/proto/runtime_prepare.go:72-77]().
*   **Metadata**: Exactly one metadata field (Skill, Plugin, Sources, File, Initialization) must be present for "begin" steps [internal/agentdaemon/proto/runtime_prepare.go:82-89]().
*   **Action-specific validation**: Checks specific to "skill", "plugin", "file", "initialize", and "finalize" actions [internal/agentdaemon/proto/runtime_prepare.go:91-117]().
*   **Digest and Size**: For actions other than "finalize" and "initialize", `SHA256` and `SizeBytes` are validated [internal/agentdaemon/proto/runtime_prepare.go:118-124]().
*   **Frame Size**: The marshaled payload must not exceed `RuntimePrepareMaxFrameBytes` [internal/agentdaemon/proto/runtime_prepare.go:125-126]().

For chunked transfers (e.g., for large files), `step` can be "chunk" or "commit" [internal/agentdaemon/proto/runtime_prepare.go:132-137](). The `ValidRuntimePrepareResult` function [internal/agentdaemon/proto/runtime_prepare.go:145-176]() validates the results returned by the runtime, ensuring that outcomes like "rejected", "failed", "unknown", "completed", "ready", and "received" are correctly reported with appropriate error codes and offsets.

#### Diagram: Runtime Preparation Message Flow

```mermaid
sequenceDiagram
    participant Core as "Core Service"
    participant Daemon as "Runtime Daemon"

    Core->>Daemon: proto.RuntimePreparePayload (Step: "begin", Action: "skill", Skill: {...}, SizeBytes: N, SHA256: "...")
    activate Daemon
    Daemon->>Daemon: Validate proto.RuntimePreparePayload
    alt Validation Success
        Daemon->>Core: proto.RuntimePrepareResultPayload (Outcome: "ready")
        Core->>Daemon: proto.RuntimePreparePayload (Step: "chunk", Offset: 0, Data: [...])
        Daemon->>Core: proto.RuntimePrepareResultPayload (Outcome: "received", Offset: M)
        Core->>Daemon: proto.RuntimePreparePayload (Step: "chunk", Offset: M, Data: [...])
        Daemon->>Core: proto.RuntimePrepareResultPayload (Outcome: "received", Offset: N)
        Core->>Daemon: proto.RuntimePreparePayload (Step: "commit")
        Daemon->>Core: proto.RuntimePrepareResultPayload (Outcome: "completed", SizeBytes: N)
    else Validation Failure or Error
        Daemon->>Core: proto.RuntimePrepareResultPayload (Outcome: "rejected" or "failed", ErrorCode: "...")
    end
    deactivate Daemon
```
Sources:
- [internal/agentdaemon/proto/runtime_prepare.go:40-58]()
- [internal/agentdaemon/proto/runtime_prepare.go:68-141]()
- [internal/agentdaemon/proto/runtime_prepare.go:70-71]()
- [internal/agentdaemon/proto/runtime_prepare.go:72-77]()
- [internal/agentdaemon/proto/runtime_prepare.go:82-89]()
- [internal/agentdaemon/proto/runtime_prepare.go:91-117]()
- [internal/agentdaemon/proto/runtime_prepare.go:118-124]()
- [internal/agentdaemon/proto/runtime_prepare.go:125-126]()
- [internal/agentdaemon/proto/runtime_prepare.go:132-137]()
- [internal/agentdaemon/proto/runtime_prepare.go:145-176]()

## Pending Connections and Provisioning

The Core service actively monitors and provisions pending `Environment` connections. The `runtimeLifecycle` component is responsible for this, particularly the `provisionPending` and `observeConnection` functions.

The `provisionPending` function [services/core/internal/execution/runtime_pending.go:15-40]() retrieves unallocated environments and attempts to provision them. This mechanism also recovers `Session` creations that were interrupted after their database commit [services/core/internal/execution/runtime_pending.go:12-14](). If an environment is successfully provisioned, its `pendingCursor` is updated [services/core/internal/execution/runtime_pending.go:28-28]().

The `observeConnection` function [services/core/internal/execution/runtime_connections.go:26-59]() checks the connection status of a runtime device. It retrieves the `SessionRuntimeDevice` and determines if a peer is connected. If a device is not registered, it is added to an `awaiting` map, and the `registry` is watched for its registration [services/core/internal/execution/runtime_connections.go:47-52](). Once a connection is established or its status changes, `observeRuntimeConnection` [services/core/internal/execution/runtime_connections.go:63-82]() updates the durable generation and revision of the environment's connection status in the database.

The `observeAwaitingConnections` function [services/core/internal/execution/runtime_connections.go:131-159]() periodically rechecks all outstanding devices in the `awaiting` map, attempting to observe their connections.

#### Diagram: Pending Connection Management

```mermaid
graph TD
    A[Core Service] --> B[runtimeLifecycle.provisionPending()];
    B --> C[reader.UnallocatedEnvironments()];
    C -- Environments --> D{Loop through Environments};
    D --> E[runtimeLifecycle.provision(ctx, tenantID, environmentID, provider)];
    E -- Success --> F[Update pendingCursor];
    E -- Failure --> G[Log Warning];

    A --> H[runtimeLifecycle.observeConnection(ctx, allocation)];
    H --> I[sessions.GetSessionRuntimeDevice()];
    I -- Not Found --> J[forgetAwaitingConnection()];
    I -- Found --> K[authorizedRuntimePeer()];
    K -- Connected --> L[observeRuntimeConnection(..., peer, true)];
    K -- Not Registered --> M[Add to awaiting map];
    M --> N[registry.WatchDevice()];
    K -- Other Error --> O[Log Error];

    A --> P[runtimeLifecycle.observeAwaitingConnections()];
    P --> Q{Loop through awaiting devices};
    Q --> R[reader.EnvironmentAllocation()];
    R -- Valid Allocation --> H;
    R -- Invalid/Not Found --> J;
```
Sources:
- [services/core/internal/execution/runtime_pending.go:12-14]()
- [services/core/internal/execution/runtime_pending.go:15-40]()
- [services/core/internal/execution/runtime_pending.go:28-28]()
- [services/core/internal/execution/runtime_connections.go:26-59]()
- [services/core/internal/execution/runtime_connections.go:47-52]()
- [services/core/internal/execution/runtime_connections.go:63-82]()
- [services/core/internal/execution/runtime_connections.go:131-159]()

## Environment File Write Semantics

The `Environment files` API allows listing and creating files within a `Session`'s workspace [contracts/agents-api/environment-files.md:5-5](). These operations are available for both `openai_hosted` and `self_hosted` environments [contracts/agents-api/environment-files.md:11-11]().

### Listing Files

`GET /agents/environments/{environment_id}/files` lists regular files directly within a specified directory, without recursion [contracts/agents-api/environment-files.md:20-20]().
*   Paths are absolute and start at `/workspace` [contracts/agents-api/environment-files.md:12-12]().
*   The API supports pagination with `limit`, `order`, and `page` parameters [contracts/agents-api/environment-files.md:24-27]().
*   Symbolic links are not followed [contracts/agents-api/environment-files.md:31-31]().
*   Errors include `invalid_request_error` for malformed paths or parameters [contracts/agents-api/environment-files.md:37-48]().

### Creating Files

`POST /agents/environments/{environment_id}/files` allows creating files either inline with Base64 encoded `data` or by referencing an existing `file_id` [contracts/agents-api/environment-files.md:50-57]().
*   The maximum size for inline `data` is 5 MiB, and for `file_id` content is 50 MiB [contracts/agents-api/environment-files.md:66-67]().
*   Missing parent directories are created with mode `0700`, and the file gets mode `0600` [contracts/agents-api/environment-files.md:61-61]().
*   Existing destinations are never overwritten; attempts to do so result in a `400` error [contracts/agents-api/environment-files.md:63-64]().
*   The `Worker.WriteEnvironmentFile` function [services/core/internal/execution/environment_file_write.go:39-65]() handles the core logic for writing files. It first waits for the runtime to be awake, then sends a `fileWriteRequest` to the worker's `fileWrites` channel.
*   The `runFileWrite` function [services/core/internal/execution/environment_file_write.go:67-148]() performs the actual write operation. It validates the request, checks ownership, retrieves environment and session details, and then calls `peer.WriteWorkspaceFile` to send the data to the runtime.
*   The write operation is recorded under a `Session` lock, and new writes are rejected if previous ones are unsettled [contracts/agents-api/environment-files.md:80-81]().
*   The runtime checks the complete body against a digest before mutation, preventing incomplete inputs from creating content [contracts/agents-api/environment-files.md:82-82]().
*   Only a confirmed receipt from the runtime settles the write as committed or rejected [contracts/agents-api/environment-files.md:83-83]().

#### Diagram: Environment File Write Process

```mermaid
graph TD
    A[Client] --> B[POST /agents/environments/{id}/files];
    B --> C[Core Service: Worker.WriteEnvironmentFile()];
    C --> D{Wait for Runtime Awake};
    D -- Runtime Awake --> E[Create fileWriteRequest];
    E --> F[Worker.fileWrites Channel];
    F --> G[Worker.runFileWrite(request)];
    G --> H{Validate Request & Ownership};
    H -- Valid --> I[peer.WriteWorkspaceFile(ctx, key.ID, payload, data)];
    I --> J{Runtime Daemon};
    J -- Outcome: "completed" --> K[SettleEnvironmentFileWrite(state: "committed")];
    J -- Outcome: "rejected" --> L[SettleEnvironmentFileWrite(state: "rejected")];
    J -- Other Outcome / Error --> M[Return ErrExecutionUnavailable];
    K --> N[Return Success (size)];
    L --> O[Return Specific Error (e.g., ErrEnvironmentFileDirectory)];
    H -- Invalid --> P[Return sessions.ErrInvalidInput];
```
Sources:
- [contracts/agents-api/environment-files.md:5-5]()
- [contracts/agents-api/environment-files.md:11-11]()
- [contracts/agents-api/environment-files.md:20-20]()
- [contracts/agents-api/environment-files.md:24-27]()
- [contracts/agents-api/environment-files.md:31-31]()
- [contracts/agents-api/environment-files.md:37-48]()
- [contracts/agents-api/environment-files.md:50-57]()
- [contracts/agents-api/environment-files.md:61-61]()
- [contracts/agents-api/environment-files.md:63-64]()
- [contracts/agents-api/environment-files.md:66-67]()
- [contracts/agents-api/environment-files.md:80-81]()
- [contracts/agents-api/environment-files.md:82-82]()
- [contracts/agents-api/environment-files.md:83-83]()
- [services/core/internal/execution/environment_file_write.go:39-65]()
- [services/core/internal/execution/environment_file_write.go:67-148]()

---

