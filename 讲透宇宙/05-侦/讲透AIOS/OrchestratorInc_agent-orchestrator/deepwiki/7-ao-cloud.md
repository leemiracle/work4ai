<!-- source: DeepWiki mcp.deepwiki.com · repo OrchestratorInc/agent-orchestrator · page 7 AO Cloud · fetched 2026-11-16 -->

# AO Cloud

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/optional-private-submodule.yml](.github/workflows/optional-private-submodule.yml)
- [.gitmodules](.gitmodules)
- [cloud/.env.example](cloud/.env.example)
- [cloud/README.md](cloud/README.md)
- [cloud/cmd/ao-cloud/main.go](cloud/cmd/ao-cloud/main.go)
- [cloud/docs/deployment.md](cloud/docs/deployment.md)
- [cloud/go.mod](cloud/go.mod)
- [cloud/internal/auth/auth.go](cloud/internal/auth/auth.go)
- [cloud/internal/auth/workos_identity_test.go](cloud/internal/auth/workos_identity_test.go)
- [cloud/internal/auth/workos_profile.go](cloud/internal/auth/workos_profile.go)
- [cloud/internal/config/config.go](cloud/internal/config/config.go)
- [cloud/internal/config/workos_test.go](cloud/internal/config/workos_test.go)
- [cloud/scripts/workos-copy-environment.py](cloud/scripts/workos-copy-environment.py)
- [contracts/cloud/openapi.yaml](contracts/cloud/openapi.yaml)
- [docs/cloud-development.md](docs/cloud-development.md)
- [docs/cloud-refactor.md](docs/cloud-refactor.md)
- [packages/cloud-client/README.md](packages/cloud-client/README.md)
- [packages/cloud-client/src/client.ts](packages/cloud-client/src/client.ts)
- [packages/cloud-client/src/index.ts](packages/cloud-client/src/index.ts)
- [packages/cloud-client/src/schema.ts](packages/cloud-client/src/schema.ts)
- [packages/cloud-client/src/types.ts](packages/cloud-client/src/types.ts)
- [packages/cloud-client/test/client.test.ts](packages/cloud-client/test/client.test.ts)
- [test/submodule/optional-private-checkout.sh](test/submodule/optional-private-checkout.sh)

</details>



## Purpose and Scope

AO Cloud provides an optional hosted control plane and remote worker infrastructure, enabling coding agent sessions to execute inside isolated cloud sandboxes rather than purely on local desktop host environments [docs/cloud-development.md:1-10](). The architecture splits into a server-side Go control plane (`cloud/`) [cloud/go.mod:1-3](), shared client SDKs and OpenAPI contracts (`contracts/cloud/`, `packages/cloud-client/`) [docs/cloud-development.md:5-7](), and infrastructure deployment runbooks (`cloud/docs/deployment.md`) [docs/cloud-development.md:47-55]().

This is a parent page providing a high-level system overview. For detailed technical specifications, configuration options, and operations, refer to the child pages:
- [Cloud Control Plane Service](#7.1)
- [Cloud Client & Desktop Integration](#7.2)
- [Cloud Deployment & Operations](#7.3)

---

## Architecture Overview

The cloud architecture bridges desktop clients and web interfaces to remote worker sandboxes via a centralized Go control plane [docs/cloud-development.md:1-10](). The system manages tenant authentication, project sync, GitHub App integrations, and dynamic sandbox provisioning [cloud/cmd/ao-cloud/main.go:1-32]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      ClientDesktop["Desktop UI Client"]
      HostedControlPlane["Hosted Control Plane"]
      SandboxWorker["Remote Sandbox Worker"]
    end

    subgraph "CodeEntitySpace"
      CC["CloudClient packages/cloud-client/src/client.ts"]
      Main["Main Entrypoint cloud/cmd/ao-cloud/main.go"]
      Cfg["Config Loader cloud/internal/config/config.go"]
      Auth["WorkOS Resolver cloud/internal/auth/workos_profile.go"]
      Rec["Sandbox Reconciler reconcile.Reconciler"]
      OpenAPI["API Contract contracts/cloud/openapi.yaml"]
    end

    ClientDesktop -->|HTTP REST| CC
    CC -.->|Implements| OpenAPI
    Main -->|Loads Config| Cfg
    Main -->|Initializes Auth| Auth
    Main -->|Spawns Reconciler| Rec
    Rec -->|Manages Lifecycles| SandboxWorker
```

*Sources: [docs/cloud-development.md:1-10](), [contracts/cloud/openapi.yaml:1-15](), [packages/cloud-client/src/client.ts:74-126](), [cloud/cmd/ao-cloud/main.go:1-32](), [cloud/go.mod:1-3]()]*

---

## Sub-Topics and Child Pages

### 7.1 Cloud Control Plane Service
The backend server (`ao-cloud`) runs as a stateless HTTP service backed by PostgreSQL [cloud/docs/deployment.md:1-8](). It coordinates API handlers, WorkOS token authentication and profile resolution [cloud/internal/auth/workos_profile.go:31-54](), durable storage schemas, sandbox worker orchestration [cloud/cmd/ao-cloud/main.go:95-176](), and GitHub App webhook event ingestion.
- For details, see [Cloud Control Plane Service](#7.1).

*Sources: [cloud/cmd/ao-cloud/main.go:1-176](), [cloud/docs/deployment.md:1-8](), [cloud/internal/auth/workos_profile.go:31-54]()*

### 7.2 Cloud Client & Desktop Integration
Desktop communication with the cloud control plane is mediated through OpenAPI specifications (`contracts/cloud/openapi.yaml`) [contracts/cloud/openapi.yaml:1-15]() and the `packages/cloud-client` TypeScript library (`packages/cloud-client/src/client.ts`) [packages/cloud-client/src/client.ts:74-126](). The Electron renderer utilizes these clients to manage remote session creation, API authentication tokens, workspace selectors, and credential storage.
- For details, see [Cloud Client & Desktop Integration](#7.2).

*Sources: [contracts/cloud/openapi.yaml:1-15](), [packages/cloud-client/src/client.ts:74-126](), [packages/cloud-client/src/schema.ts:1-20]()*

### 7.3 Cloud Deployment & Operations
Production and staging environments utilize containerized deployments orchestrated via ECS/Fargate, Dockerfiles, and compose configurations [docs/cloud-development.md:11-35](). Release flows enforce immutable image tagging, automated database migrations via `ao-cloud-migrate`, security scanning, and target health validation [cloud/docs/deployment.md:10-48]().
- For details, see [Cloud Deployment & Operations](#7.3).

*Sources: [docs/cloud-development.md:11-35](), [cloud/docs/deployment.md:10-48]()*

---

