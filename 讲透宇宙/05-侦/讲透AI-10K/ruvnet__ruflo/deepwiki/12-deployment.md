<!-- source: DeepWiki mcp.deepwiki.com · repo ruvnet/ruflo · page 12 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/helpers/metrics-db.mjs](.claude/helpers/metrics-db.mjs)
- [docs/dream-cycle/dream-gist-2026-10-18.md](docs/dream-cycle/dream-gist-2026-10-18.md)
- [v3/@claude-flow/cli/.claude/helpers/metrics-db.mjs](v3/@claude-flow/cli/.claude/helpers/metrics-db.mjs)
- [v3/@claude-flow/cli/__tests__/config-adapter.test.ts](v3/@claude-flow/cli/__tests__/config-adapter.test.ts)
- [v3/@claude-flow/cli/__tests__/mcp-client.test.ts](v3/@claude-flow/cli/__tests__/mcp-client.test.ts)
- [v3/@claude-flow/cli/__tests__/memory-durability-2584.test.ts](v3/@claude-flow/cli/__tests__/memory-durability-2584.test.ts)
- [v3/@claude-flow/cli/__tests__/p1-commands.test.ts](v3/@claude-flow/cli/__tests__/p1-commands.test.ts)
- [v3/@claude-flow/deployment/README.md](v3/@claude-flow/deployment/README.md)
- [v3/@claude-flow/deployment/src/publisher.ts](v3/@claude-flow/deployment/src/publisher.ts)
- [v3/@claude-flow/deployment/src/release-manager.ts](v3/@claude-flow/deployment/src/release-manager.ts)
- [v3/@claude-flow/hooks/src/__tests__/reasoningbank.test.ts](v3/@claude-flow/hooks/src/__tests__/reasoningbank.test.ts)
- [v3/@claude-flow/hooks/src/reasoningbank/index.ts](v3/@claude-flow/hooks/src/reasoningbank/index.ts)
- [v3/@claude-flow/hooks/tsconfig.json](v3/@claude-flow/hooks/tsconfig.json)
- [v3/@claude-flow/mcp/.claude/helpers/metrics-db.mjs](v3/@claude-flow/mcp/.claude/helpers/metrics-db.mjs)
- [v3/@claude-flow/providers/README.md](v3/@claude-flow/providers/README.md)
- [v3/@claude-flow/shared/src/hooks/README.md](v3/@claude-flow/shared/src/hooks/README.md)
- [v3/mcp/__tests__/session-tools.test.ts](v3/mcp/__tests__/session-tools.test.ts)
- [v3/mcp/__tests__/system-tools.test.ts](v3/mcp/__tests__/system-tools.test.ts)
- [v3/mcp/__tests__/task-tools.test.ts](v3/mcp/__tests__/task-tools.test.ts)
- [v3/mcp/tools/config-tools.ts](v3/mcp/tools/config-tools.ts)

</details>



This page documents Ruflo's deployment management system, covering environment-based deployments, background process management, and the RVFA (RuVector Format Appliance) self-contained distribution format.

The deployment system provides three primary mechanisms:

1.  **Environment Management**: Deploy Ruflo to dev/staging/prod environments with versioning, rollback, and monitoring capabilities.

2.  **RVFA Appliance**: Build and distribute self-contained binary appliances containing the complete Ruflo runtime, dependencies, models, and data in a single portable file.

3.  **RuVocal Chat UI**: A SvelteKit-based web interface for swarm interaction, including an in-browser WASM MCP server.

---

## Deployment Architecture

The following diagrams bridge high-level deployment commands to the underlying code entities responsible for appliance lifecycle, local inference, and environment release management.

### Deployment Control Plane
```mermaid
graph TB
    subgraph "CLI_Interface [v3/@claude-flow/cli/src/commands]"
        DeployCmd["deploymentCommand<br/>(deployment.ts:1-50)"]
        ApplianceCmd["applianceCommand<br/>(appliance.ts:92-140)"]
        SignCmd["signCommand<br/>(appliance-advanced.ts:10-30)"]
        PublishCmd["publishCommand<br/>(appliance-advanced.ts:31-60)"]
        DaemonCmd["daemonCommand<br/>(process.ts:48-139)"]
        GuidanceCmd["guidanceCommand<br/>(guidance.ts:22-98)"]
    end
    
    subgraph "Appliance_Engine [v3/@claude-flow/cli/src/appliance]"
        RvfaBuilder["RvfaBuilder<br/>(rvfa-builder.ts:30-90)"]
        RvfaReader["RvfaReader<br/>(rvfa-format.ts:20-60)"]
        RuvllmBridge["RuvllmBridge<br/>(ruvllm-bridge.ts:124-172)"]
        GgufEngine["GgufEngine<br/>(gguf-engine.ts:148-158)"]
    end
    
    subgraph "Process_Runtime"
        PidManager["writePidFile<br/>(process.ts:12-48)"]
        DaemonState["daemonState<br/>(process.ts:99-139)"]
    end

    ApplianceCmd --> RvfaBuilder
    RvfaBuilder --> RvfaReader
    RuvllmBridge --> GgufEngine
    DaemonCmd --> PidManager
    PidManager --> DaemonState
    
    subgraph "Distribution_Artifacts"
        RVF[".rvf Appliance"]
        NPM["NPM Registry"]
    end
    
    RvfaBuilder --> RVF
    PublishCmd --> NPM
```
Sources: [v3/@claude-flow/cli/src/commands/appliance.ts:92-140](), [v3/@claude-flow/cli/src/appliance/ruvllm-bridge.ts:124-172](), [v3/@claude-flow/cli/src/appliance/gguf-engine.ts:148-158](), [v3/@claude-flow/cli/src/commands/process.ts:48-139](), [v3/@claude-flow/cli/src/commands/deployment.ts:1-50](), [v3/@claude-flow/cli/src/commands/guidance.ts:22-98]()

### Release Pipeline Entities
```mermaid
graph LR
    subgraph "Deployment_Package [@claude-flow/deployment]"
        RM["ReleaseManager<br/>(release-manager.ts:47-138)"]
        PUB["Publisher<br/>(publisher.ts:11-112)"]
        TYPES["DeploymentTypes<br/>(types.ts:1-120)"]
    end

    subgraph "Actions"
        BUMP["bumpVersion()"]
        TAG["createGitTag()"]
        PACK["npm pack"]
        PUSH["npm publish"]
    end

    RM --> BUMP
    RM --> TAG
    PUB --> PACK
    PUB --> PUSH
    BUMP -.-> TYPES
```
Sources: [v3/@claude-flow/deployment/src/release-manager.ts:47-138](), [v3/@claude-flow/deployment/src/publisher.ts:11-112](), [v3/@claude-flow/deployment/src/types.ts:1-120]()

---

## Environment Management

Ruflo supports multi-environment lifecycle management for traditional server-based deployments and background daemon services. This enables synchronized version controls, rollback capabilities, and configuration management across dev, staging, and production environments.

The CLI provides a suite of commands for managing environment and process state:
- `deployment`: Pushes new versions to target environments and manages environment-specific configuration and deployment logs [v3/@claude-flow/cli/src/commands/deployment.ts:1-50]().
- `status`: Monitors health status and active version info across environments [v3/@claude-flow/cli/src/commands/status.ts:12-60]().
- `process daemon`: Controls background daemon lifecycle processes (`start`, `stop`, `restart`, `status`) via PID file management (`.claude-flow/daemon.pid`) [v3/@claude-flow/cli/src/commands/process.ts:48-139]().
- `migrate`: Ensures database schema and configuration migrations align across versions [v3/@claude-flow/cli/src/commands/migrate.ts:1-79]().

For full details on environment commands, deployment workflows, rollback, and deployment logs, see **[Environment Management](#12.1)**.

Sources: [v3/@claude-flow/cli/src/commands/deployment.ts:1-50](), [v3/@claude-flow/cli/src/commands/process.ts:48-139](), [v3/@claude-flow/cli/src/commands/migrate.ts:1-79]()

---

## RVFA Appliance

RVFA (RuVector Format Appliance) bundles the entire Ruflo runtime environment—including kernel components, runtime, models, supporting data, and verification logic—into a single portable binary for air-gapped deployments.

The `appliance build` CLI command supports multiple build profiles (`cloud`, `hybrid`, `offline`). The appliance lifecycle is managed by `RvfaBuilder` for construction [v3/@claude-flow/cli/src/commands/appliance.ts:92-140]() and `RvfaReader` for inspection [v3/@claude-flow/cli/src/commands/appliance.ts:141-160]().

Local inference is routed via `RuvllmBridge` through a 3-tier strategy (Agent Booster WASM, Local GGUF Model via `GgufEngine`, and Cloud API fallback) [v3/@claude-flow/cli/src/appliance/ruvllm-bridge.ts:124-172](), [v3/@claude-flow/cli/src/appliance/gguf-engine.ts:148-158]().

For comprehensive RVFA build and runtime pipeline details, see **[RVFA Appliance](#12.2)**.

Sources: [v3/@claude-flow/cli/src/commands/appliance.ts:92-160](), [v3/@claude-flow/cli/src/appliance/ruvllm-bridge.ts:124-172](), [v3/@claude-flow/cli/src/appliance/gguf-engine.ts:148-158]()

---

## RuVocal Chat UI and Goal UI

Ruflo includes rich user interfaces for interaction and research planning:
- **RuVocal Chat UI**: A SvelteKit-based chat interface bundled within `ruflo/` supporting OpenAI-compatible APIs, Docker/nginx deployment, and an embedded MCP bridge.
- **Goal UI**: A specialized GOAP-based research planning interface accessible at `goal.ruv.io`.

Automated release management is handled via `ReleaseManager` and `Publisher` in `@claude-flow/deployment` [v3/@claude-flow/deployment/src/release-manager.ts:47-138](), [v3/@claude-flow/deployment/src/publisher.ts:11-112]().

For detailed documentation on RuVocal and Goal UI, see **[RuVocal Chat UI and Goal UI](#12.3)**.

Sources: [v3/@claude-flow/deployment/src/release-manager.ts:47-138](), [v3/@claude-flow/deployment/src/publisher.ts:11-112]()

---

## Summary of Operations

| Operation             | CLI Command               | Core Code Entity             | File Reference                             |
|-----------------------|---------------------------|------------------------------|--------------------------------------------|
| Build Appliance       | `ruflo appliance build`   | `RvfaBuilder`                | [v3/@claude-flow/cli/src/commands/appliance.ts:92-140]()             |
| Inspect RVF           | `ruflo appliance inspect` | `RvfaReader`                 | [v3/@claude-flow/cli/src/commands/appliance.ts:141-160]()            |
| Daemon Control        | `ruflo process daemon`    | `daemonCommand`              | [v3/@claude-flow/cli/src/commands/process.ts:48-139]()               |
| Prepare Release       | (internal API)             | `ReleaseManager`             | [v3/@claude-flow/deployment/src/release-manager.ts:47-138]()         |
| Publish to NPM        | (internal API)             | `Publisher`                  | [v3/@claude-flow/deployment/src/publisher.ts:11-112]()               |
| Guidance Policy Compile| `ruflo guidance compile`  | `GuidanceCompiler`           | [v3/@claude-flow/cli/src/commands/guidance.ts:22-98]()               |

Sources: [v3/@claude-flow/cli/src/commands/appliance.ts:92-160](), [v3/@claude-flow/cli/src/commands/process.ts:48-139](), [v3/@claude-flow/cli/src/commands/deployment.ts:1-50](), [v3/@claude-flow/cli/src/commands/guidance.ts:22-98](), [v3/@claude-flow/deployment/src/release-manager.ts:47-138](), [v3/@claude-flow/deployment/src/publisher.ts:11-112]()

---

For detailed workflows and child page references, consult:
- **[Environment Management](#12.1)**
- **[RVFA Appliance](#12.2)**
- **[RuVocal Chat UI and Goal UI](#12.3)**

---

