<!-- source: DeepWiki mcp.deepwiki.com · repo mattpocock/sandcastle · page 5 Sandbox Infrastructure · fetched 2026-11-16 -->

# Sandbox Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DockerLifecycle.ts](src/DockerLifecycle.ts)
- [src/PodmanLifecycle.ts](src/PodmanLifecycle.ts)
- [src/SandboxProvider.ts](src/SandboxProvider.ts)
- [src/createClosingIfAbandoned.ts](src/createClosingIfAbandoned.ts)
- [src/mountUtils.test.ts](src/mountUtils.test.ts)
- [src/mountUtils.ts](src/mountUtils.ts)
- [src/sandboxes/docker.ts](src/sandboxes/docker.ts)
- [src/sandboxes/podman.test.ts](src/sandboxes/podman.test.ts)
- [src/sandboxes/podman.ts](src/sandboxes/podman.ts)
- [src/startSandbox.test.ts](src/startSandbox.test.ts)
- [src/startSandbox.ts](src/startSandbox.ts)

</details>



The sandbox infrastructure provides the execution environment for agents in Sandcastle. It abstracts underlying runtimes—such as Docker, Podman, Vercel, Daytona, E2B, Modal, and Sprites, as well as native host sandboxes like Bubblewrap (`bwrap`) and Seatbelt—into a unified `SandboxProvider` interface [src/SandboxProvider.ts:1-176](). This layer ensures that agents operate in isolation, protecting the host machine while allowing Sandcastle to manage file synchronization, command execution, and lifecycle cleanup.

For detailed documentation on specific subsystems, see the child pages:
- [SandboxProvider Abstraction](#5.1) — The `SandboxProvider` interface and variants (`BindMountSandboxProvider`, `IsolatedSandboxProvider`, native/no-sandbox), handle types, `ExecResult`, `InteractiveExecOptions`, `startSandbox`, `MountConfig`, and test providers.
- [Docker and Podman Providers](#5.2) — `src/sandboxes/docker.ts` and `podman.ts`: factory options, volume mount strategy, UID/GID matching, Windows path patching, `resolveGitVolumeMounts`, `DockerLifecycle`/`PodmanLifecycle`.
- [Remote Providers: Vercel, Daytona, E2B, Modal, Sprites](#5.3) — Isolated/remote sandbox providers: `vercel()`, `daytona()`, `e2b()`, `modal()`, `sprites()` — exec/file helpers, auth, peer-dependency model.
- [Sync-In and Sync-Out for Isolated Providers](#5.4) — Two-phase sync: `syncIn` (git bundle → copyIn → clone) and `syncOut` (committed/uncommitted/untracked extraction), save-then-apply pattern, `refs/sandcastle/sync-base`.
- [Native and No-Sandbox Providers](#5.5) — Host-level providers: `bwrap()` (Bubblewrap), `seatbelt()` (macOS sandbox-exec), preflight probes, containment guarantees, identity/toolchain mounts, `noSandbox()`.

---

## System Architecture

The sandbox layer bridges high-level orchestration logic with low-level container, VM, and host process runtimes. It categorizes execution environments into **Bind-Mount** (shared filesystem), **Isolated** (remote/no shared filesystem), **Native** (host container/sandbox process), and **No-Sandbox** (direct host execution) providers [src/SandboxProvider.ts:1-176]().

Diagram: "Sandbox Infrastructure Architecture Mapping"
```mermaid
graph TD
  subgraph "Natural Language Space"
    A["Sandbox Handle"]
    B["Provider Interface"]
    C["Isolated Environment"]
    D["Bind-Mount Environment"]
    E["Host/Native Execution"]
  end

  subgraph "Code Entity Space"
    A --- F["BindMountSandboxHandle / IsolatedSandboxHandle"]
    B --- G["SandboxProvider"]
    C --- H["createIsolatedSandboxProvider"]
    D --- I["createBindMountSandboxProvider"]
    E --- J["noSandbox / bwrap / seatbelt"]
    
    F --> K["src/SandboxProvider.ts"]
    G --> K
    H --> K
    I --> K
    J --> L["src/sandboxes/no-sandbox.ts"]
  end

  subgraph "Runtimes"
    M["docker() / podman()"]
    N["vercel() / daytona() / e2b()"]
    O["bwrap() / seatbelt() / noSandbox()"]
  end

  I -- "implemented by" --> M
  H -- "implemented by" --> N
  J -- "implemented by" --> O
```
**Sources:** [src/SandboxProvider.ts:1-176](), [src/startSandbox.ts:1-120]()

---

## SandboxProvider Abstraction

The `SandboxProvider` interface defines a pluggable contract for sandbox runtimes [src/SandboxProvider.ts:1-176](). Providers are split into primary variants based on filesystem sharing and containment strategy: `BindMountSandboxProvider`, `IsolatedSandboxProvider`, and `NoSandboxProvider` [src/SandboxProvider.ts:1-176]().

*   **`exec` Contract**: All providers must support line-by-line streaming via an `onLine` callback [src/SandboxProvider.ts:48-67](). This enables real-time logging and idle timeout enforcement. Buffered implementations that only yield output upon process exit do not satisfy this contract.
*   **Interactive Sessions**: Providers may optionally implement `interactiveExec` to support TTY-enabled sessions for interactive terminal workflows [src/SandboxProvider.ts:68-77]().
*   **Factory Helpers**: Utility functions like `createBindMountSandboxProvider` and `createIsolatedSandboxProvider` standardize provider construction and handle management [src/SandboxProvider.ts:1-176]().

For deep technical details, see [SandboxProvider Abstraction](#5.1).

**Sources:** [src/SandboxProvider.ts:1-176]()

---

## Provider Variants

### Docker and Podman Providers (Bind-Mount)
The `docker()` [src/sandboxes/docker.ts:143-146]() and `podman()` [src/sandboxes/podman.ts:158-161]() providers use local container runtimes. They mount a git worktree from the host directly into the container filesystem via `createBindMountSandboxProvider`.
*   **Mount Configuration**: Supports volume mounts, UID/GID mapping, SELinux volume labels (`z` / `Z`), resource limits (`--cpus`), and device passthrough [src/sandboxes/docker.ts:34-135](), [src/sandboxes/podman.ts:35-148](), [src/mountUtils.ts:8-130]().
*   **Lifecycle Management**: Handled via `DockerLifecycle` (`startContainer`, `removeContainer`, `buildImage`) [src/DockerLifecycle.ts:34-209]() and `PodmanLifecycle` [src/PodmanLifecycle.ts:1-68]().

For details, see [Docker and Podman Providers](#5.2).

**Sources:** [src/sandboxes/docker.ts:34-185](), [src/sandboxes/podman.ts:35-180](), [src/DockerLifecycle.ts:34-209](), [src/PodmanLifecycle.ts:1-68]()

### Remote Providers: Vercel, Daytona, E2B, Modal, Sprites (Isolated)
Isolated providers run in environments without host filesystem access (such as Firecracker microVMs or remote containers). 
*   Unlike bind-mount providers, isolated providers rely on explicit file transfer primitives (`copyIn` and `copyFileOut`) and two-phase sync (`syncIn` / `syncOut`) to manage repository state [src/SandboxProvider.ts:121-169]().

For details, see [Remote Providers: Vercel, Daytona, E2B, Modal, Sprites](#5.3) and [Sync-In and Sync-Out for Isolated Providers](#5.4).

**Sources:** [src/SandboxProvider.ts:121-169]()

### Native and No-Sandbox Providers
Host-level providers such as `bwrap()` (Bubblewrap on Linux/WSL2) and `seatbelt()` (macOS sandbox-exec) provide lightweight containerization directly on the host kernel. The `noSandbox()` provider bypasses containment entirely for direct execution.

For details, see [Native and No-Sandbox Providers](#5.5).

**Sources:** [src/startSandbox.ts:1-147]()

---

## Lifecycle, Synchronization, and Execution

The infrastructure manages container initialization, path translation, volume setup, and synchronization phases via `startSandbox` [src/startSandbox.ts:121-131]() and `createClosingIfAbandoned` [src/createClosingIfAbandoned.ts:1-29]().

Diagram: "Sandbox Initialization and Lifecycle Flow"
```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant S as startSandbox
    participant P as SandboxProvider
    participant H as SandboxHandle

    O->>S: startSandbox(options)
    S->>P: create(options)
    P-->>S: H (BindMountSandboxHandle / IsolatedSandboxHandle)
    S-->>O: StartSandboxResult (handle, sandbox, worktreePath)
    O->>H: exec(command, options)
    H-->>O: ExecResult
    O->>H: close()
    H-->>P: cleanup complete
```
*   **Transient Retries and Timeouts**: Container initialization sequences enforce timeouts (e.g., `CONTAINER_START_TIMEOUT_MS = 120_000`) and handle abandoned background creations via `createClosingIfAbandoned` [src/startSandbox.ts:90-196](), [src/createClosingIfAbandoned.ts:1-29]().
*   **Test Providers**: For testing without container runtimes, Sandcastle provides `testIsolated` (`src/sandboxes/test-isolated.ts`) and test bind-mount providers utilizing local temporary directories [src/startSandbox.ts:156-200]().

For details, see [Sync-In and Sync-Out for Isolated Providers](#5.4) and [Sandbox Lifecycle](#4.2).

**Sources:** [src/startSandbox.ts:1-196](), [src/createClosingIfAbandoned.ts:1-29](), [src/SandboxProvider.ts:1-176]()

---

