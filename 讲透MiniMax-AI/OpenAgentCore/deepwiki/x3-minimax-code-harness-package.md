<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenAgentCore · extra page MiniMax Code Harness Package · fetched 2026-12-14 -->

# MiniMax Code Harness Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contracts/agents-api/harness-catalog.md](contracts/agents-api/harness-catalog.md)
- [deploy/distribution/Dockerfile](deploy/distribution/Dockerfile)
- [packages/mcode-harness/cancellation.test.mjs](packages/mcode-harness/cancellation.test.mjs)
- [packages/mcode-harness/check.mjs](packages/mcode-harness/check.mjs)
- [packages/mcode-harness/launch.mjs](packages/mcode-harness/launch.mjs)
- [packages/mcode-harness/snapshot.test.mjs](packages/mcode-harness/snapshot.test.mjs)
- [packages/mcode-harness/tool-executor.mjs](packages/mcode-harness/tool-executor.mjs)
- [scripts/generate-harness-catalog.py](scripts/generate-harness-catalog.py)
- [scripts/generate-harness-catalog.test.py](scripts/generate-harness-catalog.test.py)
- [scripts/harness-catalog/main.go](scripts/harness-catalog/main.go)
- [scripts/harness-catalog/main_test.go](scripts/harness-catalog/main_test.go)

</details>



This page details the `mcode-harness` package, which provides the MiniMax Code Harness adapter for OpenAgentCore. It covers how the harness is launched, its tool execution capabilities, snapshot and cancellation behavior, and the process of generating the harness catalog.

## MiniMax Code Harness Launch

The MiniMax Code Harness is launched via the `launch.mjs` script [packages/mcode-harness/launch.mjs:1-47](). This script is responsible for setting up the execution environment for the MiniMax Code tools.

The `launch.mjs` script performs several critical checks and configurations:
*   **Workspace Validation**: It verifies that the `profile.workspace` path is absolute and normalized, and matches the execution binding if provided [packages/mcode-harness/launch.mjs:8-9]().
*   **Network Policy**: It enforces network policies, ensuring that `profile.network` is 'enabled' and validates `allowedDomains` if `profile.network` is 'restricted' [packages/mcode-harness/launch.mjs:10-15]().
*   **Environment Variables**: It processes `toolEnvFile` to load environment variables for the tool's execution. It explicitly disallows inline `toolEnv` [packages/mcode-harness/launch.mjs:17-32]().
*   **Capability Root**: It validates the `capabilityRoot` path and ensures `skills` are only enabled if `capabilityRoot` is present [packages/mcode-harness/launch.mjs:33-34]().
*   **Cancellation Handling**: It sets up signal handlers for `SIGTERM` and `SIGINT` to gracefully cancel the child process [packages/mcode-harness/launch.mjs:37-38]().
*   **Child Process Spawning**: It spawns a Node.js child process to execute `dist/worker.mjs` within the specified workspace, piping `stdin`, `stdout`, and `stderr` [packages/mcode-harness/launch.mjs:42-43]().

### Launch Process Flow

```mermaid
graph TD
    A[launch.mjs execution] --> B{Load profile.json};
    B --> C{Validate workspace path};
    C --> D{Validate network policy & domains};
    D --> E{Process toolEnvFile};
    E --> F{Validate capabilityRoot & skills};
    F --> G{Setup SIGTERM/SIGINT handlers};
    G --> H{Create scratch directory};
    H --> I{Spawn child process: worker.mjs};
    I --> J{Pipe stdin/stdout/stderr};
    J --> K{Wait for child process to close};
    K --> L[Exit with status code];
    G -- "SIGTERM/SIGINT" --> M[Set cancelled flag];
    M --> I;
    M --> K;
    I -- "Child process error" --> L;
    I -- "Child process close" --> K;
```
Sources:
* [packages/mcode-harness/launch.mjs:1-47]()

## Tool Executor

The `ToolExecutor` class [packages/mcode-harness/tool-executor.mjs:8-65]() is responsible for managing the execution of tools within the MiniMax Code Harness. It provides a mechanism to execute a specific tool with given input and handles cancellation signals.

Key aspects of `ToolExecutor`:
*   **Initialization**: The constructor takes a `profile` (path to the JSON profile) and an optional `entrypoint` (defaults to `launch.mjs`) [packages/mcode-harness/tool-executor.mjs:13-15]().
*   **`execute` method**: This asynchronous method takes `tool`, `input`, and a `signal` (AbortSignal) as arguments [packages/mcode-harness/tool-executor.mjs:17-57]().
    *   It checks if the transport is closed [packages/mcode-harness/tool-executor.mjs:18]().
    *   It serializes the `tool` and `input` into a JSON request and checks if its byte length exceeds a defined limit (16MB) [packages/mcode-harness/tool-executor.mjs:20-21]().
    *   It spawns a child process using `process.execPath` and the `entrypoint` script, passing the `profile` as an argument [packages/mcode-harness/tool-executor.mjs:22-25]().
    *   It attaches an `abort` event listener to the provided `signal` to kill the child process if cancellation is requested [packages/mcode-harness/tool-executor.mjs:31]().
    *   It pipes the JSON request to the child's `stdin` and collects `stdout` [packages/mcode-harness/tool-executor.mjs:41]().
    *   It waits for the child process to close and then parses its `stdout` as a JSON result [packages/mcode-harness/tool-executor.mjs:44-48]().
    *   It validates the structure of the tool's result and checks the exit code for errors [packages/mcode-harness/tool-executor.mjs:48-51]().
*   **`close` method**: This method marks the transport as closed, stops all active tool calls, and waits for them to settle [packages/mcode-harness/tool-executor.mjs:59-64]().

### Tool Execution Flow

```mermaid
graph TD
    A[ToolExecutor.execute(tool, input, signal)] --> B{Is transport closed?};
    B -- Yes --> C[Throw Error];
    B -- No --> D{Serialize tool & input};
    D --> E{Check input size limit};
    E -- Exceeds --> C;
    E -- OK --> F[Spawn child process (launch.mjs)];
    F --> G{Add to active calls};
    G --> H{Attach signal listener for abort};
    H --> I{Pipe input to child.stdin};
    I --> J{Collect child.stdout};
    J --> K{Wait for child process to close};
    K --> L{Check for errors/aborted signal};
    L -- Error/Aborted --> M[Throw Error];
    L -- OK --> N{Parse child.stdout as JSON result};
    N --> O{Validate result structure};
    O -- Invalid --> M;
    O -- Valid --> P[Return result];
    G -- "Signal abort" --> Q[Kill child process];
    Q --> K;
    R[ToolExecutor.close()] --> S{Set closed flag};
    S --> T{Stop all active calls};
    T --> U[Wait for all calls to settle];
```
Sources:
* [packages/mcode-harness/tool-executor.mjs:8-65]()

## Snapshot and Cancellation Behavior

The MiniMax Code Harness implements specific behaviors for snapshots and cancellation to ensure secure and reliable execution.

### Snapshot Behavior

The `snapshot.test.mjs` [packages/mcode-harness/snapshot.test.mjs:1-74]() demonstrates the immutability of snapshots and the protection of sensitive directories.
*   **Protected Directories**: The harness can be configured with `protectedDirs` [packages/mcode-harness/snapshot.test.mjs:35](). Attempts to modify files within these directories (e.g., `attachment.txt`, `proof.sh`) are prevented [packages/mcode-harness/snapshot.test.mjs:51-53]().
*   **Capability Root**: The `capabilityRoot` defines a directory from which skills and attachments can be read [packages/mcode-harness/snapshot.test.mjs:35](). Files outside this root, especially in protected ancestors, are not accessible to the tool executor [packages/mcode-harness/snapshot.test.mjs:54]().
*   **Immutable Filesystem**: The tests verify that even if a tool attempts to write to a file within the `capabilityRoot` or change permissions, the original state remains unchanged after execution [packages/mcode-harness/snapshot.test.mjs:64-66]().

### Cancellation Behavior

The `cancellation.test.mjs` [packages/mcode-harness/cancellation.test.mjs:1-62]() verifies that cancellation signals (`SIGTERM`) are propagated correctly to child processes and that resources are cleaned up.
*   **Signal Propagation**: When a cancellation signal is received by the `launch.mjs` process, it propagates `SIGTERM` to its child process [packages/mcode-harness/launch.mjs:37]().
*   **Graceful Shutdown**: The tests simulate a long-running process with parent and child components. Upon cancellation, both the parent and child processes are expected to stop writing to their respective tick files, and no further writes should occur after a delay, indicating successful termination [packages/mcode-harness/cancellation.test.mjs:57-60]().
*   **Resource Cleanup**: The test ensures that temporary directories and files created during execution are removed after the test, even if cancellation occurs [packages/mcode-harness/cancellation.test.mjs:21-23]().

### Snapshot and Cancellation Interaction

```mermaid
graph TD
    A[Runtime Daemon] --> B[ToolExecutor.execute()];
    B --> C[launch.mjs];
    C --> D[worker.mjs (tool execution)];

    subgraph Snapshot Protection
        D -- "Attempt write to protectedDir" --> E{Filesystem check};
        E -- "Denied" --> F[Error/No change];
        D -- "Attempt read outside capabilityRoot" --> E;
        E -- "Denied" --> F;
    end

    subgraph Cancellation Flow
        B -- "AbortSignal.abort()" --> G[ToolExecutor sends SIGTERM to launch.mjs];
        C -- "Receives SIGTERM" --> H[launch.mjs sends SIGTERM to worker.mjs];
        D -- "Receives SIGTERM" --> I[worker.mjs terminates];
        H --> J[launch.mjs terminates];
        J --> K[ToolExecutor resolves with cancellation error];
    end
```
Sources:
* [packages/mcode-harness/launch.mjs:37-38]()
* [packages/mcode-harness/snapshot.test.mjs:1-74]()
* [packages/mcode-harness/cancellation.test.mjs:1-62]()

## Harness Catalog Generation

The harness catalog is a crucial component that registers available harnesses and their configurations within OpenAgentCore. It is automatically generated by the `scripts/generate-harness-catalog.py` script [scripts/generate-harness-catalog.py:1-151]().

### Catalog Structure

The catalog is defined in `internal/harnessconfig/builtin/catalog.json`. Each entry in this JSON file specifies:
*   `kind`: A unique identifier for the harness (e.g., `mcode`) [scripts/generate-harness-catalog.py:27]().
*   `label`: A human-readable display name (e.g., "MiniMax Code") [scripts/generate-harness-catalog.py:33]().
*   `configuration`: The Go package path for its configuration declaration (e.g., `mcode.Configuration`) [scripts/generate-harness-catalog.py:29]().
*   `profile`: The Go constructor for its Core qualification profile (e.g., `mcodeProfile`) [scripts/generate-harness-catalog.py:31]().

### Generation Process

The `generate-harness-catalog.py` script performs the following actions:
1.  **Loads `catalog.json`**: It reads and validates the `catalog.json` file [scripts/generate-harness-catalog.py:17-36]().
2.  **Generates Go files**:
    *   `internal/harnessconfig/builtin/registry.go`: This file contains a Go map that binds harness `kind`s to their respective `harnessconfig.Configuration` declarations [scripts/generate-harness-catalog.py:78-96](). It also provides functions to look up configurations and list available kinds [scripts/generate-harness-catalog.py:88-101]().
    *   `services/core/internal/engine/catalog_generated.go`: This file defines a `qualified` catalog that maps harness `kind`s to their `Profile` constructors [scripts/generate-harness-catalog.py:106-111]().
3.  **Generates Markdown documentation**:
    *   `contracts/agents-api/harness-catalog.md`: A human-readable table summarizing the registered harnesses, their display names, configuration declarations, and qualification constructors [scripts/generate-harness-catalog.py:112-121]().
    *   `contracts/agents-api/zh/harness-catalog.md`: The Chinese localized version of the documentation [scripts/generate-harness-catalog.py:123-132]().
4.  **Generates TypeScript client types**:
    *   `coreHarnessKinds`: An array of all registered harness kinds [scripts/generate-harness-catalog.py:53]().
    *   `coreHarnessNames`: A record mapping harness kinds to their display names [scripts/generate-harness-catalog.py:54-57]().
    *   `modelProviderProtocols`: An array of supported model provider protocols [scripts/generate-harness-catalog.py:59]().

The `scripts/harness-catalog/main.go` tool is used to project adapter-owned provider declarations and the model-provider protocol vocabulary for tooling [scripts/harness-catalog/main.go:1-37](). This ensures that the client-side and core components are aware of the capabilities and requirements of each harness.

### Harness Catalog Generation Flow

```mermaid
graph TD
    A[catalog.json] --> B[generate-harness-catalog.py];
    B --> C[internal/harnessconfig/builtin/registry.go];
    B --> D[services/core/internal/engine/catalog_generated.go];
    B --> E[contracts/agents-api/harness-catalog.md];
    B --> F[contracts/agents-api/zh/harness-catalog.md];
    B --> G[Client TypeScript types];

    H[scripts/harness-catalog/main.go] --> I{Query builtin.Kinds()};
    I --> J{Query builtin.Configuration()};
    J --> K[Generate provider declarations JSON];
    K --> L[Tooling/Client consumption];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style C fill:#bcf,stroke:#333,stroke-width:2px;
    style D fill:#bcf,stroke:#333,stroke-width:2px;
    style E fill:#cde,stroke:#333,stroke-width:2px;
    style F fill:#cde,stroke:#333,stroke-width:2px;
    style G fill:#def,stroke:#333,stroke-width:2px;
    style K fill:#fcc,stroke:#333,stroke-width:2px;
```
Sources:
* [scripts/generate-harness-catalog.py:1-151]()
* [contracts/agents-api/harness-catalog.md:1-12]()
* [scripts/harness-catalog/main.go:1-37]()
* [scripts/harness-catalog/main_test.go:1-27]()

---

