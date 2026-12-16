<!-- source: DeepWiki mcp.deepwiki.com · repo n8n-io/n8n · extra page Instance AI Sandboxing and Workspaces · fetched 2026-11-13 -->

# Instance AI Sandboxing and Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-build-daytona-snapshot.yml](.github/workflows/release-build-daytona-snapshot.yml)
- [packages/@n8n/agents/src/__tests__/workspace/base-sandbox.test.ts](packages/@n8n/agents/src/__tests__/workspace/base-sandbox.test.ts)
- [packages/@n8n/agents/src/__tests__/workspace/lifecycle.test.ts](packages/@n8n/agents/src/__tests__/workspace/lifecycle.test.ts)
- [packages/@n8n/agents/src/__tests__/workspace/sandbox/create-workspace.test.ts](packages/@n8n/agents/src/__tests__/workspace/sandbox/create-workspace.test.ts)
- [packages/@n8n/agents/src/__tests__/workspace/sandbox/daytona-sandbox.test.ts](packages/@n8n/agents/src/__tests__/workspace/sandbox/daytona-sandbox.test.ts)
- [packages/@n8n/agents/src/__tests__/workspace/sandbox/n8n-sandbox-filesystem.test.ts](packages/@n8n/agents/src/__tests__/workspace/sandbox/n8n-sandbox-filesystem.test.ts)
- [packages/@n8n/agents/src/__tests__/workspace/sandbox/n8n-sandbox-sandbox.test.ts](packages/@n8n/agents/src/__tests__/workspace/sandbox/n8n-sandbox-sandbox.test.ts)
- [packages/@n8n/agents/src/__tests__/workspace/sandbox/shell-command.test.ts](packages/@n8n/agents/src/__tests__/workspace/sandbox/shell-command.test.ts)
- [packages/@n8n/agents/src/__tests__/workspace/sandbox/workspace-root.test.ts](packages/@n8n/agents/src/__tests__/workspace/sandbox/workspace-root.test.ts)
- [packages/@n8n/agents/src/workspace/filesystem/daytona-filesystem.ts](packages/@n8n/agents/src/workspace/filesystem/daytona-filesystem.ts)
- [packages/@n8n/agents/src/workspace/filesystem/n8n-sandbox-filesystem.ts](packages/@n8n/agents/src/workspace/filesystem/n8n-sandbox-filesystem.ts)
- [packages/@n8n/agents/src/workspace/sandbox/base-sandbox.ts](packages/@n8n/agents/src/workspace/sandbox/base-sandbox.ts)
- [packages/@n8n/agents/src/workspace/sandbox/create-workspace.ts](packages/@n8n/agents/src/workspace/sandbox/create-workspace.ts)
- [packages/@n8n/agents/src/workspace/sandbox/daytona-sandbox.ts](packages/@n8n/agents/src/workspace/sandbox/daytona-sandbox.ts)
- [packages/@n8n/agents/src/workspace/sandbox/errors.ts](packages/@n8n/agents/src/workspace/sandbox/errors.ts)
- [packages/@n8n/agents/src/workspace/sandbox/index.ts](packages/@n8n/agents/src/workspace/sandbox/index.ts)
- [packages/@n8n/agents/src/workspace/sandbox/n8n-sandbox-sandbox.ts](packages/@n8n/agents/src/workspace/sandbox/n8n-sandbox-sandbox.ts)
- [packages/@n8n/agents/src/workspace/sandbox/run-in-sandbox.ts](packages/@n8n/agents/src/workspace/sandbox/run-in-sandbox.ts)
- [packages/@n8n/agents/src/workspace/sandbox/shell-command.ts](packages/@n8n/agents/src/workspace/sandbox/shell-command.ts)
- [packages/@n8n/agents/src/workspace/sandbox/types.ts](packages/@n8n/agents/src/workspace/sandbox/types.ts)
- [packages/@n8n/agents/src/workspace/sandbox/workspace-root.ts](packages/@n8n/agents/src/workspace/sandbox/workspace-root.ts)
- [packages/@n8n/agents/src/workspace/types.ts](packages/@n8n/agents/src/workspace/types.ts)
- [packages/@n8n/api-types/src/frontend-settings.ts](packages/@n8n/api-types/src/frontend-settings.ts)
- [packages/@n8n/config/src/configs/endpoints.config.ts](packages/@n8n/config/src/configs/endpoints.config.ts)
- [packages/@n8n/config/src/configs/instance-ai.config.ts](packages/@n8n/config/src/configs/instance-ai.config.ts)
- [packages/@n8n/config/src/configs/workflows.config.ts](packages/@n8n/config/src/configs/workflows.config.ts)
- [packages/@n8n/config/src/index.ts](packages/@n8n/config/src/index.ts)
- [packages/@n8n/config/test/config.test.ts](packages/@n8n/config/test/config.test.ts)
- [packages/@n8n/instance-ai/CLAUDE.md](packages/@n8n/instance-ai/CLAUDE.md)
- [packages/@n8n/instance-ai/README.md](packages/@n8n/instance-ai/README.md)
- [packages/@n8n/instance-ai/docs/ENGINEERING.md](packages/@n8n/instance-ai/docs/ENGINEERING.md)
- [packages/@n8n/instance-ai/docs/architecture.md](packages/@n8n/instance-ai/docs/architecture.md)
- [packages/@n8n/instance-ai/docs/configuration.md](packages/@n8n/instance-ai/docs/configuration.md)
- [packages/@n8n/instance-ai/docs/e2e-tests.md](packages/@n8n/instance-ai/docs/e2e-tests.md)
- [packages/@n8n/instance-ai/docs/memory.md](packages/@n8n/instance-ai/docs/memory.md)
- [packages/@n8n/instance-ai/docs/sandboxing.md](packages/@n8n/instance-ai/docs/sandboxing.md)
- [packages/@n8n/instance-ai/docs/streaming-protocol.md](packages/@n8n/instance-ai/docs/streaming-protocol.md)
- [packages/@n8n/instance-ai/evaluations/__tests__/workspace-tool-contract.test.ts](packages/@n8n/instance-ai/evaluations/__tests__/workspace-tool-contract.test.ts)
- [packages/@n8n/instance-ai/evaluations/latency/__tests__/args.test.ts](packages/@n8n/instance-ai/evaluations/latency/__tests__/args.test.ts)
- [packages/@n8n/instance-ai/evaluations/latency/__tests__/compare.test.ts](packages/@n8n/instance-ai/evaluations/latency/__tests__/compare.test.ts)
- [packages/@n8n/instance-ai/evaluations/latency/__tests__/metrics.test.ts](packages/@n8n/instance-ai/evaluations/latency/__tests__/metrics.test.ts)
- [packages/@n8n/instance-ai/evaluations/latency/args.ts](packages/@n8n/instance-ai/evaluations/latency/args.ts)
- [packages/@n8n/instance-ai/evaluations/latency/cli.ts](packages/@n8n/instance-ai/evaluations/latency/cli.ts)
- [packages/@n8n/instance-ai/evaluations/latency/metrics.ts](packages/@n8n/instance-ai/evaluations/latency/metrics.ts)
- [packages/@n8n/instance-ai/scripts/build-snapshot.cjs](packages/@n8n/instance-ai/scripts/build-snapshot.cjs)
- [packages/@n8n/instance-ai/src/logger.ts](packages/@n8n/instance-ai/src/logger.ts)
- [packages/@n8n/instance-ai/src/workspace/__tests__/create-workspace.test.ts](packages/@n8n/instance-ai/src/workspace/__tests__/create-workspace.test.ts)
- [packages/@n8n/instance-ai/src/workspace/__tests__/lazy-runtime-workspace.test.ts](packages/@n8n/instance-ai/src/workspace/__tests__/lazy-runtime-workspace.test.ts)
- [packages/@n8n/instance-ai/src/workspace/__tests__/sandbox-setup.test.ts](packages/@n8n/instance-ai/src/workspace/__tests__/sandbox-setup.test.ts)
- [packages/@n8n/instance-ai/src/workspace/__tests__/snapshot-image-context.test.ts](packages/@n8n/instance-ai/src/workspace/__tests__/snapshot-image-context.test.ts)
- [packages/@n8n/instance-ai/src/workspace/__tests__/snapshot-manager.test.ts](packages/@n8n/instance-ai/src/workspace/__tests__/snapshot-manager.test.ts)
- [packages/@n8n/instance-ai/src/workspace/create-workspace.ts](packages/@n8n/instance-ai/src/workspace/create-workspace.ts)
- [packages/@n8n/instance-ai/src/workspace/lazy-runtime-workspace.ts](packages/@n8n/instance-ai/src/workspace/lazy-runtime-workspace.ts)
- [packages/@n8n/instance-ai/src/workspace/sandbox-fs.ts](packages/@n8n/instance-ai/src/workspace/sandbox-fs.ts)
- [packages/@n8n/instance-ai/src/workspace/sandbox-setup.ts](packages/@n8n/instance-ai/src/workspace/sandbox-setup.ts)
- [packages/@n8n/instance-ai/src/workspace/snapshot-image-context.ts](packages/@n8n/instance-ai/src/workspace/snapshot-image-context.ts)
- [packages/@n8n/instance-ai/src/workspace/snapshot-manager.ts](packages/@n8n/instance-ai/src/workspace/snapshot-manager.ts)
- [packages/@n8n/scheduler/src/observability/metrics.ts](packages/@n8n/scheduler/src/observability/metrics.ts)
- [packages/@n8n/telemetry/src/events/credentials.ts](packages/@n8n/telemetry/src/events/credentials.ts)
- [packages/cli/src/__tests__/credentials-overwrites.test.ts](packages/cli/src/__tests__/credentials-overwrites.test.ts)
- [packages/cli/src/credentials-overwrites.ts](packages/cli/src/credentials-overwrites.ts)
- [packages/cli/src/metrics/__tests__/prometheus-metrics.service.test.ts](packages/cli/src/metrics/__tests__/prometheus-metrics.service.test.ts)
- [packages/cli/src/metrics/prometheus/__tests__/scheduler-metrics.service.test.ts](packages/cli/src/metrics/prometheus/__tests__/scheduler-metrics.service.test.ts)
- [packages/cli/src/metrics/prometheus/prometheus.service.ts](packages/cli/src/metrics/prometheus/prometheus.service.ts)
- [packages/cli/src/metrics/prometheus/scheduler-metrics.service.ts](packages/cli/src/metrics/prometheus/scheduler-metrics.service.ts)
- [packages/cli/src/modules/agents/__tests__/agent-sandbox-runtime.service.test.ts](packages/cli/src/modules/agents/__tests__/agent-sandbox-runtime.service.test.ts)
- [packages/cli/src/modules/agents/agent-sandbox-runtime.service.ts](packages/cli/src/modules/agents/agent-sandbox-runtime.service.ts)
- [packages/cli/src/modules/instance-ai/__tests__/instance-ai-sandbox.service.test.ts](packages/cli/src/modules/instance-ai/__tests__/instance-ai-sandbox.service.test.ts)
- [packages/cli/src/modules/instance-ai/sandbox/instance-ai-sandbox.service.ts](packages/cli/src/modules/instance-ai/sandbox/instance-ai-sandbox.service.ts)
- [packages/cli/src/services/__tests__/frontend.service.test.ts](packages/cli/src/services/__tests__/frontend.service.test.ts)
- [packages/cli/src/services/frontend.service.ts](packages/cli/src/services/frontend.service.ts)
- [packages/cli/test/integration/prometheus-metrics.test.ts](packages/cli/test/integration/prometheus-metrics.test.ts)
- [packages/frontend/@n8n/frontend-test-utils/src/defaults.ts](packages/frontend/@n8n/frontend-test-utils/src/defaults.ts)

</details>



## Purpose and Scope
This page details the technical architecture of Instance AI's sandboxing and workspace subsystem within n8n. It covers per-thread sandbox provisioning and lifecycle management via `InstanceAiSandboxService`, snapshot creation and management through `SnapshotManager`, sandbox providers (`n8n-sandbox` and Daytona) configured via `InstanceAiConfig` [packages/@n8n/config/src/configs/instance-ai.config.ts:7-171](), lazy workspace initialization via `sandbox-setup.ts` [packages/@n8n/instance-ai/src/workspace/sandbox-setup.ts:1-168](), and local access tooling via local gateway, computer-use, and browser integration packages.

---

## 1. Per-Thread Sandbox Workspace Provisioning and Lifecycle

Instance AI isolates workflow compilation and execution tasks by provisioning a dedicated remote sandbox and workspace per conversation thread. This sandbox lifecycle and provisioning are managed primarily by `InstanceAiSandboxService` [packages/cli/src/modules/instance-ai/sandbox/instance-ai-sandbox.service.ts:20-185]().

### Thread-Scoped Identity Derivation

- For the **`n8n-sandbox`** provider, deterministic UUIDv5 sandbox IDs are derived from a thread-scoped name with a fixed namespace constant to ensure stable sandbox remapping after restarts or process re-initialization [packages/cli/src/modules/instance-ai/sandbox/instance-ai-sandbox.service.ts:90-107]().
- For the **Daytona** provider, the sandbox ID is a slugified thread name with labels such as `n8n-builder` and `thread_id` included in the sandbox metadata [packages/cli/src/modules/instance-ai/sandbox/instance-ai-sandbox.service.ts:67-95]().

This deterministic naming strategy assures a unique but stable sandbox per thread, allowing reattachment after process restarts or across multi-main setups.

### Caching and TTL Eviction

`InstanceAiSandboxService` maintains an in-memory cache mapping thread IDs to `RuntimeSandboxEntry` instances [packages/cli/src/modules/instance-ai/sandbox/instance-ai-sandbox.service.ts:34-43](). Each entry tracks the workspace instance, provider configuration, and expiration time.

A cache Time-To-Live (TTL) defaults to 15 minutes and controls idle entry eviction [packages/cli/src/modules/instance-ai/sandbox/instance-ai-sandbox.service.ts:31](). Cache entries remain active if an active workflow run or suspended run/background task is bound to the thread [packages/cli/src/modules/instance-ai/sandbox/instance-ai-sandbox.service.ts:134-142]().

### Lifecycle Flow

Diagram Title: "Instance AI Sandbox Resolution Flow"

```mermaid
graph TD
    UserRequest[""User Request / Tool Call""] --> ResolveWorkspace[""InstanceAiSandboxService.resolveWorkspace""]
    ResolveWorkspace --> CacheCheck{""Cache Entry Exists?""}
    CacheCheck -- "Yes" --> Refresh[""Refresh expiresAt & Reuse Entry""]
    CacheCheck -- "No" --> ConfigResolve[""Resolve Provider Config & Fingerprint""]
    ConfigResolve --> SandboxCreate[""createSandbox & createWorkspace""]
    SandboxCreate --> SetupWorkspace[""setupSandboxWorkspace (Lazy & Idempotent)""]
    SetupWorkspace --> CacheStore[""Store in RuntimeSandboxEntry Cache""]
```

Sources: [packages/cli/src/modules/instance-ai/sandbox/instance-ai-sandbox.service.ts:20-185]()

---

## 2. Sandbox Providers: `n8n-sandbox` and Daytona Architecture

Instance AI supports two sandbox providers configured via `InstanceAiConfig` [packages/@n8n/config/src/configs/instance-ai.config.ts:78-104]():

### `n8n-sandbox` (Default Provider)
- Managed through HTTP API calls to the n8n sandbox microservice (`n8nSandboxServiceUrl`) [packages/@n8n/config/src/configs/instance-ai.config.ts:94-96]().
- Supports ephemeral sandboxes controlled by `sandboxEphemeral` (`N8N_INSTANCE_AI_SANDBOX_EPHEMERAL=true`), which deletes sandboxes once idle instead of stopping them [packages/@n8n/config/src/configs/instance-ai.config.ts:127-128]().
- Provides filesystem and command execution APIs.

### Daytona Provider
Daytona offers isolated Docker container sandboxes with rich lifecycle features (`daytonaApiUrl`, `daytonaApiKey`) [packages/@n8n/config/src/configs/instance-ai.config.ts:86-92]().
- **Direct Mode**: Uses admin-configured API keys to create sandboxes based on a base image (`sandboxImage`, default `daytonaio/sandbox:0.5.0`) [packages/@n8n/config/src/configs/instance-ai.config.ts:102-104]().
- **Proxy Mode**: Proxies sandbox requests via the managed AI service using short-lived provider tokens per user session. Proxy mode requires prebuilt versioned snapshots (`sandboxSnapshot`) [packages/@n8n/config/src/configs/instance-ai.config.ts:112-113]().

### Sandbox Creation Decision Logic

Diagram Title: "Sandbox Creation Decision Flow"

```mermaid
graph TD
    Config[""InstanceAiConfig""] --> EnabledCheck{""config.sandboxEnabled?"}
    EnabledCheck -- "No" --> ReturnUndefined[""Return undefined""]
    EnabledCheck -- "Yes" --> ProviderCheck{""config.sandboxProvider == 'daytona'?"}
    ProviderCheck -- "Yes" --> SnapshotCheck{""config.sandboxSnapshot set?"}
    SnapshotCheck -- "Yes" --> CreateWithSnapshot[""createSharedSandbox (with snapshot)""]
    SnapshotCheck -- "No" --> CreateWithImage[""createSharedSandbox (with image)""]
    ProviderCheck -- "No" --> CreateN8nSandbox[""createSharedSandbox (n8n-sandbox)""]
    CreateWithSnapshot --> SandboxInstance[""Sandbox Workspace Instance""]
    CreateWithImage --> SandboxInstance
    CreateN8nSandbox --> SandboxInstance
```

Sources: [packages/@n8n/config/src/configs/instance-ai.config.ts:78-114](), [packages/cli/src/modules/instance-ai/sandbox/instance-ai-sandbox.service.ts:114-160]()

---

## 3. Snapshot Manager and Daytona Image Baking (`SnapshotManager`)

The `SnapshotManager` class centralizes Daytona snapshot creation, validation, and retention management [packages/@n8n/instance-ai/src/workspace/snapshot-manager.ts:1-13](). It bakes prebuilt sandbox images that include consistent versions of the workflow SDK, runtime skills, and configuration.

### Image Staging and Build Pipeline
`SnapshotManager` stages workspace files (`package.json`, `tsconfig.json`, `build.mjs`, `workflow-diagnostics.mts`) under a temporary directory (`/tmp/n8n-workspace-bake`) and runs `npm install` with pinned flags (`NPM_INSTALL_FLAGS`, `--ignore-scripts --no-audit --no-fund`) [packages/@n8n/instance-ai/src/workspace/snapshot-manager.ts:52-53], [packages/@n8n/instance-ai/src/workspace/sandbox-setup.ts:113-128]().

### Snapshot Lifecycle and Error Handling
`SnapshotManager` implements robust error detection and cleanup helpers for Daytona snapshot operations:
- `isAlreadyExistsError()`: Detects 409 conflicts or name collisions [packages/@n8n/instance-ai/src/workspace/snapshot-manager.ts:86-91]().
- `isCreateFailedStateError()`: Detects when snapshot creation enters failed states (`error`, `build_failed`) so that stale records can be cleaned up and retried [packages/@n8n/instance-ai/src/workspace/snapshot-manager.ts:95-103]().
- `isTransientDaytonaError()`: Identifies 5xx, 408, 429 status codes or connection timeouts eligible for retry [packages/@n8n/instance-ai/src/workspace/snapshot-manager.ts:123-129]().
- `isQuotaExceededError()`: Detects quota limit rejections to trigger automated pruning [packages/@n8n/instance-ai/src/workspace/snapshot-manager.ts:135-138]().

Diagram Title: "Snapshot Manager Build and Pruning Flow"

```mermaid
graph TD
    EnsureImage[""SnapshotManager.ensureImage()""] --> StageFiles[""Stage Workspace Files""]
    StageFiles --> DockerfileBuild[""Construct Daytona Image Dockerfile""]
    DockerfileBuild --> NpmInstall[""Run npm install (pinned flags)""]
    NpmInstall --> SnapshotVerify[""Verify Snapshot Status""]
    SnapshotVerify --> CheckError{""Error Encountered?""}
    CheckError -- ""Transient / 409"" --> RetryOp[""Retry Operation / Cleanup Failed Record""]
    CheckError -- ""Quota Exceeded"" --> PruneOld[""Prune Aged/Excess Snapshots""]
    CheckError -- ""Success"" --> ActiveSnapshot[""Active Versioned Snapshot""]
```

Sources: [packages/@n8n/instance-ai/src/workspace/snapshot-manager.ts:1-153](), [packages/@n8n/instance-ai/src/workspace/sandbox-setup.ts:113-146]()

---

## 4. Workspace File Handling and Lazy Initialization (`sandbox-setup.ts`)

The `setupSandboxWorkspace()` function initializes the workspace filesystem lazily and idempotently upon first use [packages/@n8n/instance-ai/src/workspace/sandbox-setup.ts:2-49]().

### Workspace File Layout
| Path | Purpose |
|------|---------|
| `package.json` | Pinned `@n8n/workflow-sdk`, `tsx`, `typescript`, and node type dependencies [packages/@n8n/instance-ai/src/workspace/sandbox-setup.ts:11-14] |
| `tsconfig.json` | Strict TypeScript compiler configuration (`noEmit`, `skipLibCheck`) [packages/@n8n/instance-ai/src/workspace/sandbox-setup.ts:13]() |
| `src/workflow.ts` | Main workflow source file written by the agent [packages/@n8n/instance-ai/src/workspace/sandbox-setup.ts:17-18] |
| `chunks/*.ts` | Reusable node/workflow modules [packages/@n8n/instance-ai/src/workspace/sandbox-setup.ts:19-20] |
| `knowledge-base/` | Guides, technique catalogs, and curated templates [packages/@n8n/instance-ai/src/workspace/sandbox-setup.ts:21-28] |
| `.sandbox-initialized` | Setup marker file preventing redundant execution [packages/@n8n/instance-ai/src/workspace/sandbox-setup.ts:4-6] |

### Install Flags and Resolution
`resolveNpmInstallFlags()` selects appropriate install flags depending on the provider (`daytona` vs `n8n-sandbox`), utilizing `--prefer-offline` for Daytona snapshot bakes and `--prefer-online` metadata refresh for `n8n-sandbox` image caches [packages/@n8n/instance-ai/src/workspace/sandbox-setup.ts:142-146]().

Sources: [packages/@n8n/instance-ai/src/workspace/sandbox-setup.ts:1-168]()

---

## 5. Local Access Packages: `@n8n/local-gateway`, `@n8n/computer-use`, and `@n8n/mcp-browser`

Instance AI extends sandbox and agent capabilities through specialized local access packages that bridge isolated sandbox environments with local machines and browser contexts.

- **`@n8n/local-gateway`**: Establishes secure tunnels from sandboxed workflows back to local servers or internal networks without public exposure.
- **`@n8n/computer-use`**: Provides low-level desktop automation primitives, enabling mouse, keyboard, and OS-level operations from workflows or agents running inside sandboxes.
- **`@n8n/mcp-browser`**: Integrates Model Context Protocol browser extensions to allow agents to interact directly with DOM elements, capture screenshots, and perform UI test automation.

Sources: [packages/@n8n/instance-ai/docs/sandboxing.md:1-151]()

---

## Summary Diagrams: Bridging Natural Language Space to Code Entity Space

Diagram Title: "Natural Language to Sandbox Code Entity Mapping"

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NLRequest[""User Workflow Request / Prompt""]
        ThreadSession[""Conversation Thread ID Session""]
        SelectedProvider[""Sandbox Provider choice (n8n-sandbox / Daytona)""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        SandboxService[""InstanceAiSandboxService\n(packages/cli/src/modules/instance-ai/sandbox/instance-ai-sandbox.service.ts)""]
        ConfigClass[""InstanceAiConfig\n(packages/@n8n/config/src/configs/instance-ai.config.ts)""]
        SnapshotMgr[""SnapshotManager\n(packages/@n8n/instance-ai/src/workspace/snapshot-manager.ts)""]
        WorkspaceSetup[""setupSandboxWorkspace()\n(packages/@n8n/instance-ai/src/workspace/sandbox-setup.ts)""]
    end

    NLRequest --> SandboxService
    ThreadSession --> SandboxService
    SelectedProvider --> ConfigClass
    SandboxService --> SnapshotMgr
    SnapshotMgr --> WorkspaceSetup
```

Diagram Title: "Workspace Setup and Snapshot Management Entity Flow"

```mermaid
graph LR
    subgraph SnapshotModule["Snapshot & Image Module"]
        SnapshotMgrClass[""SnapshotManager\n(packages/@n8n/instance-ai/src/workspace/snapshot-manager.ts)""]
        StageFn[""stageWorkspaceFilesForImage()\n(packages/@n8n/instance-ai/src/workspace/snapshot-image-context.ts)""]
    end

    subgraph WorkspaceModule["Workspace Setup Module"]
        SetupFn[""setupSandboxWorkspace()\n(packages/@n8n/instance-ai/src/workspace/sandbox-setup.ts)""]
        NpmFlagsFn[""resolveNpmInstallFlags()\n(packages/@n8n/instance-ai/src/workspace/sandbox-setup.ts)""]
    end

    SnapshotMgrClass --> StageFn
    StageFn --> SetupFn
    SetupFn --> NpmFlagsFn
```

Sources: [packages/cli/src/modules/instance-ai/sandbox/instance-ai-sandbox.service.ts:20-185](), [packages/@n8n/config/src/configs/instance-ai.config.ts:7-171](), [packages/@n8n/instance-ai/src/workspace/snapshot-manager.ts:1-153](), [packages/@n8n/instance-ai/src/workspace/sandbox-setup.ts:1-168]()

---

