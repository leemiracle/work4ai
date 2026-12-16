<!-- source: DeepWiki mcp.deepwiki.com · repo waooAI/waoowaoo · extra page Worker Rollout & Production Operations · fetched 2026-11-12 -->

# Worker Rollout & Production Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/docker-publish.yml
- docs/architecture/modules/codex-runtime-rollout.md
- docs/architecture/modules/production-operations.md

</details>



This page details the strategies and mechanisms for deploying and managing Temporal workers and the Codex creative runtime in a production environment. It covers blue/green deployment patterns for Temporal workers, the `scripts/temporal/worker-rollout.sh` script, the use of immutable image digests and build IDs for reliable deployments, the management of Codex runtime containers, and the governance of host caches and database backups. The goal is to ensure robust, predictable, and safe production operations.

## Immutable Image Digests and Build IDs

Production deployments rely on immutable image digests and build IDs to guarantee that the exact same code that passed CI/CD tests is deployed. This prevents issues arising from mutable tags or unexpected changes in the build environment. The CI/CD pipeline, specifically the `docker-publish.yml` workflow, is responsible for building and pushing Docker images with unique digests.

The `docker-publish.yml` workflow builds two primary images:
1.  `ghcr.io/waooai/waoowaoo`: The main application image, built from `Dockerfile`.
2.  `ghcr.io/waooai/waoowaoo-codex-runtime`: The isolated Codex creative runtime image, built from `Dockerfile.codex-runtime`.

During the build process, Docker metadata actions extract tags based on branches, semantic versioning, and SHA hashes. The `build-push-action` then builds and pushes these images to the GitHub Container Registry, recording the immutable image digest in the GitHub step summary. This digest serves as the definitive identifier for the deployed artifact.

```mermaid
graph TD
    subgraph "CI/CD Workflow (.github/workflows/docker-publish.yml)"
        A[Push to main/tags] --> B{Build & Push Docker Image};
        B --> C{Checkout Code};
        C --> D{Login to Registry};
        D --> E[Extract Image Metadata];
        E --> F[Set up Buildx];
        F --> G{Build & Push Image};
        G -- "Image: ghcr.io/waooai/waoowaoo" --> H[Dockerfile];
        G -- "Image: ghcr.io/waooai/waoowaoo-codex-runtime" --> I[Dockerfile.codex-runtime];
        G --> J[Record Immutable Digest];
    end

    subgraph "Production Deployment"
        K[Deployment System] --> L{Pull Image by Digest};
        L --> M[Run Application/Codex Runtime];
    end

    J -- "Immutable Digest" --> L;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Immutable Image Build and Push Process**
Sources: [.github/workflows/docker-publish.yml:1-76]()

The principle of "only publish verified immutable identities" (PO-01) is a core invariant, ensuring that production deployments always consume precise source identities verified by CI [docs/architecture/modules/production-operations.md:14-17]().

## Blue/Green Temporal Worker Slots

Temporal worker rollouts employ a blue/green strategy to ensure zero-downtime deployments and safe transitions between worker versions. This involves routing new tasks to new worker versions while allowing old workers to gracefully drain their existing work.

The `scripts/temporal/worker-rollout.sh` script is the authoritative entry point for managing worker version routing and draining [docs/architecture/modules/production-operations.md:36](). The process ensures that new workers become the sole consumers of new tasks, and old workers are only stopped after they have completed all in-flight work. Forced deletion of old workers is prohibited if they still have execution facts [docs/architecture/modules/production-operations.md:20-23]().

This strategy adheres to the "Worker version switching must drain" (PO-02) invariant [docs/architecture/modules/production-operations.md:18-23]().

```mermaid
graph TD
    subgraph "Temporal Worker Rollout"
        A[New Code Commit] --> B{CI/CD Build & Push New Worker Image};
        B --> C[New Worker Version (Green)];
        C -- "Starts with new Task Queue" --> D[Temporal Task Queue Router];
        D -- "New Tasks" --> C;
        E[Old Worker Version (Blue)] -- "Continues processing existing tasks" --> F[Temporal Workflow Executions];
        D -- "Old Tasks" --> E;
        C -- "Registers with Temporal" --> G[Temporal Service];
        E -- "Registers with Temporal" --> G;
        H[scripts/temporal/worker-rollout.sh] -- "Updates Task Queue Routing" --> D;
        H -- "Monitors Old Worker Draining" --> E;
        E -- "Drains all tasks" --> I[Old Worker Stops];
        I -- "Old Worker Unregistered" --> G;
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#9f9,stroke:#333,stroke-width:2px
    style E fill:#f99,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Blue/Green Temporal Worker Rollout**
Sources: [scripts/temporal/worker-rollout.sh](), [docs/architecture/modules/production-operations.md:20-23]()

## Codex Runtime Container Management

The Codex creative runtime operates within isolated Docker containers, providing a secure and resource-constrained environment for AI agent execution. The management of these containers is critical for both security and operational stability.

Key invariants for Codex runtime management include:
*   **Unique Runtime (CRR-01)**: At most one runtime session per active `(userId, projectId)` and at most one active turn per project [docs/architecture/modules/codex-runtime-rollout.md:18-19]().
*   **Adapter Isolation (CRR-02)**: UI, routes, and business services interact with the runtime only through the `AssistantRuntime` adapter [docs/architecture/modules/codex-runtime-rollout.md:20-23]().
*   **Two-Layer Isolation (CRR-03)**: Production multi-tenant drivers must be containers with CPU, memory, PID, disk, and network limits. The Codex inner sandbox provides defense-in-depth. Production must not automatically degrade to local processes [docs/architecture/modules/codex-runtime-rollout.md:24-28]().
*   **WorkspaceResource as Project Fact (CRR-04)**: The runtime only materializes empty scratch, fixed configurations, and read-only mounted agent skills. It does not materialize project files or capture files at the end of a turn. Project production facts are directly appended by the server [docs/architecture/modules/codex-runtime-rollout.md:29-34]().
*   **Scratch has no Persistence (CRR-05)**: Runtime can create temporary files, but these are not observed, uploaded, or mapped as resources. Persistent content must explicitly call business operations [docs/architecture/modules/codex-runtime-rollout.md:35-38]().
*   **Idle can Stop (CRR-08)**: If there are no active turns, the runtime can be stopped, and scratch deleted. Persistent Codex home is always in persistent storage, not relying on completion or checkpoint callbacks for persistence [docs/architecture/modules/codex-runtime-rollout.md:50-53]().

The `src/lib/codex-runtime/docker-runtime-container.ts` module is responsible for dynamic runtime container boundaries [docs/architecture/modules/production-operations.md:38](). The `Dockerfile.codex-runtime` defines the container image itself [docs/architecture/modules/codex-runtime-rollout.md:79]().

```mermaid
graph TD
    subgraph "Codex Creative Runtime Architecture"
        A[User Request] --> B(AssistantRuntime Adapter);
        B --> C{Runtime Session Manager};
        C -- "Manages Placement, Ownership, Idle" --> D[Codex Runtime Container];
        D -- "Isolated Environment" --> E[Codex Sandbox];
        E -- "Read-only Mount" --> F[Agent Skills];
        E -- "Temporary Storage" --> G[Scratch Workspace];
        D -- "Container Definition" --> H[Dockerfile.codex-runtime];
        D -- "Container Management" --> I[src/lib/codex-runtime/docker-runtime-container.ts];
        E -- "Business Operations" --> J[Waoo Backend Services];
        J -- "Persists Project Facts" --> K[WorkspaceResource Database];
        C -- "Persistence" --> L[src/lib/assistant-runtime/persistence.ts];
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#9f9,stroke:#333,stroke-width:2px
    style E fill:#f99,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Codex Creative Runtime Management**
Sources: [docs/architecture/modules/codex-runtime-rollout.md:18-53](), [src/lib/codex-runtime/runtime-adapter.ts](), [src/lib/codex-runtime/runtime-session-manager.ts](), [src/lib/codex-runtime/docker-runtime-container.ts](), [Dockerfile.codex-runtime](), [src/lib/assistant-runtime/persistence.ts]()

## Host Cache and Database Backup Governance

Host cache and database backup governance are critical for data integrity and recovery. The system adheres to strict invariants to prevent data loss and ensure reliable recovery.

Key invariants include:
*   **Cleaning does not own business volumes (PO-04)**: Automated maintenance can only delete explicitly categorized rebuildable caches, non-in-use images, and bounded logs. Persistent volumes, currently running digests, and retained rollback digests are excluded from cleaning. Execution must be refused if the target identity or in-use status cannot be proven [docs/architecture/modules/production-operations.md:24-28]().
*   **Database log cleaning requires verified backups (PO-05)**: Binlog retention is managed solely by the database maintenance entry point. Logs beyond the retention window can only be deleted after a new backup is fully generated and integrity-verified. Backup failures must not proceed with log cleaning [docs/architecture/modules/production-operations.md:29-32]().
*   **Bounded logs for long-lived processes (PO-06)**: Compose services, dynamic runtimes, and local registries must use bounded log policies. New container entry points bypassing Compose must declare equivalent boundaries [docs/architecture/modules/production-operations.md:33-35]().

The `ee/ops/systemd/**` directory contains scripts for periodic maintenance scheduling [docs/architecture/modules/production-operations.md:39]().

```mermaid
graph TD
    subgraph "Host Cache & Database Backup Governance"
        A[Automated Maintenance] --> B{Identify Cleanable Items};
        B -- "Rebuildable Caches" --> C[Delete Cache];
        B -- "Non-in-use Images" --> D[Delete Image];
        B -- "Bounded Logs" --> E[Rotate/Delete Logs];
        B -- "Persistent Volumes" --> F{Refuse Deletion};
        B -- "Running Digests" --> F;
        B -- "Rollback Digests" --> F;

        G[Database Binlog Retention] --> H{New Backup Generated};
        H -- "Integrity Verified" --> I[Delete Old Binlogs];
        H -- "Backup Failed" --> J{Refuse Log Deletion};
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#9f9,stroke:#333,stroke-width:2px
    style D fill:#9f9,stroke:#333,stroke-width:2px
    style E fill:#9f9,stroke:#333,stroke-width:2px
    style F fill:#f99,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#9f9,stroke:#333,stroke-width:2px
    style J fill:#f99,stroke:#333,stroke-width:2px
```
**Diagram: Host Cache and Database Backup Governance**
Sources: [docs/architecture/modules/production-operations.md:24-35](), [ee/ops/systemd]()

---

