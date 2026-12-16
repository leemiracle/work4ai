<!-- source: DeepWiki mcp.deepwiki.com · repo argoproj/argo-workflows · page 4 Operations Guide · fetched 2026-11-19 -->

# Operations Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.go](config/config.go)
- [config/config_test.go](config/config_test.go)
- [config/controller.go](config/controller.go)
- [config/controller_test.go](config/controller_test.go)
- [docs/workflow-controller-configmap.md](docs/workflow-controller-configmap.md)
- [docs/workflow-controller-configmap.yaml](docs/workflow-controller-configmap.yaml)
- [manifests/quick-start-minimal.yaml](manifests/quick-start-minimal.yaml)
- [manifests/quick-start-mysql.yaml](manifests/quick-start-mysql.yaml)
- [manifests/quick-start-postgres.yaml](manifests/quick-start-postgres.yaml)
- [util/sqldb/connection_timeout_test.go](util/sqldb/connection_timeout_test.go)
- [util/sqldb/sqldb.go](util/sqldb/sqldb.go)
- [util/sqldb/sqldb_test.go](util/sqldb/sqldb_test.go)
- [workflow/controller/config.go](workflow/controller/config.go)
- [workflow/controller/config_test.go](workflow/controller/config_test.go)

</details>



This guide provides comprehensive operational documentation for deploying, configuring, and maintaining Argo Workflows in production environments. It covers installation procedures, configuration management, authentication, monitoring, resource management, and high availability for cluster operators and platform teams.

For workflow creation and API usage, see [User Guide](#3). For development and extension topics, see [Developer Guide](#5). For architectural details, see [Architecture](#2).

## Operational Architecture Overview

Argo Workflows consists of three main operational components that require separate deployment, configuration, and operational considerations. The system utilizes a `workflow-controller-configmap` to manage global settings and supports persistent storage via SQL databases.

### Deployment Components

```mermaid
graph TB
    subgraph "Control Plane - argo namespace"
        [workflow-controller] --> [Config]
        [argo-server] --> [Config]
        [Config] -- "config/config.go" --> [workflow-controller-configmap]
    end
    
    subgraph "Persistence Layer"
        [workflow-controller] -- "persist/sqldb" --> [SQL_DB]
        [SQL_DB] -- "Postgres/MySQL" --> [Tables]
    end
    
    subgraph "Workflow Execution"
        [workflow-controller] -- "Reconcile" --> [Workflow_Pods]
        [Workflow_Pods] -- "argoexec" --> [Emissary_Executor]
    end
    
    subgraph "Monitoring"
        [workflow-controller] -- "Prometheus" --> [Metrics_9090]
        [workflow-controller] -- "Liveness" --> [Healthz_6060]
    end

    style [workflow-controller-configmap] stroke-dasharray: 5 5
```

Sources: [config/config.go:26-28](), [workflow/controller/config.go:21-35](), [docs/workflow-controller-configmap.yaml:1-6]()

## Component Configuration

### Installation and Deployment
Argo Workflows can be installed using official release manifests (minimal, PostgreSQL, or MySQL variants). As of version 4.1, a CRD installer image is introduced to manage large schema updates. Installation options include cluster-wide, namespace-scoped, or managed-namespace patterns.

For details, see [Installation and Deployment](#4.1).
Sources: [manifests/quick-start-minimal.yaml:1-16](), [manifests/quick-start-postgres.yaml:1-16](), [manifests/quick-start-mysql.yaml:1-16]()

### Configuration Management
The `workflow-controller-configmap` is the central source of truth for the `Config` struct defined in `config/config.go`. It manages critical operational parameters such as `parallelism`, `namespaceParallelism`, and `resourceRateLimit` to prevent API server flooding. The controller dynamically updates these settings via the `updateConfig` function.

For details, see [Configuration](#4.2).
Sources: [config/config.go:68-75](), [workflow/controller/config.go:21-35](), [docs/workflow-controller-configmap.yaml:19-35]()

## Security and Authentication

### Authentication and Authorization
Argo Server supports multiple authentication modes. SSO configuration is managed within the `Config` struct under the `SSO` field. RBAC is enforced through Kubernetes ServiceAccounts, and the controller can be restricted to specific namespaces using the `namespace` selector in the configuration.

For details, see [Authentication and Authorization](#4.3).
Sources: [config/config.go:118-120](), [docs/workflow-controller-configmap.yaml:16-17]()

### Security Hardening
Operational security includes configuring `executor` and `mainContainer` customizations globally. Version 4.1 introduces the `InitlessPod` configuration, which omits the `argoexec` init container in favor of an image-volume based binary delivery for enhanced security and performance.

For details, see [Security](#4.4).
Sources: [config/config.go:35-40](), [config/config.go:137-144](), [workflow/controller/config.go:139-145]()

## Health and Monitoring

### Monitoring and Observability
The controller exposes Prometheus metrics and OpenTelemetry (OTLP) tracing. The `MetricsConfig` and `TelemetryConfig` structures in the code define how these are emitted. Structured logging and tracing spans (added in v4.1) provide deep visibility into the reconciliation loop.

For details, see [Monitoring and Observability](#4.5).
Sources: [config/config.go:60-67](), [workflow/controller/config.go:22-27]()

### Garbage Collection
Resource lifecycle is managed through several fields in the `Config` struct, including `PodGCGracePeriodSeconds` and `PodGCDeleteDelayDuration`. Artifact GC policies ensure that external storage (S3, GCS, etc.) is cleaned up alongside completed workflows.

For details, see [Garbage Collection](#4.6).
Sources: [config/config.go:92-100](), [docs/workflow-controller-configmap.yaml:113-117]()

## Scaling and Lifecycle

### High Availability and Scaling
Scaling is handled through `instanceID` segregation, allowing multiple controllers to operate in a single cluster without conflict. Persistence configuration enables `NodeStatusOffload` to SQL databases, reducing the pressure on the Kubernetes `etcd` for large workflows. Version 4.1 adds hot-reload support for `namespaceParallelism`.

For details, see [High Availability and Scaling](#4.7).
Sources: [config/config.go:50-58](), [workflow/controller/config.go:37-65](), [docs/workflow-controller-configmap.yaml:7-14]()

### Upgrading
Upgrades involve migrating database schemas and CRDs. The controller includes a `Migrate` function that automatically handles DB table updates unless `SkipMigration` is set. Version 4.0 and 4.1 introduced breaking changes regarding how mutexes, semaphores, and schedules are defined.

For details, see [Upgrading](#4.8).
Sources: [workflow/controller/config.go:96-109](), [util/sqldb/sqldb.go:28-43]()

## Operations Reconciliation Logic

This diagram maps the controller's internal configuration update logic to the system entities.

```mermaid
sequenceDiagram
    participant CM as ConfigMap (K8s)
    participant WFC as WorkflowController (workflow/controller/config.go)
    participant TH as Throttler
    participant DB as SQL Database (util/sqldb)

    CM->>WFC: Update Event
    WFC->>WFC: updateConfig(ctx)
    WFC->>TH: UpdateParallelism(Config.Parallelism)
    WFC->>TH: UpdateNamespaceParallelismDefault(Config.NamespaceParallelism)
    Note over WFC, DB: If Persistence Enabled
    WFC->>DB: NewSessionProxy(...)
    WFC->>DB: ConfigureDBSession(ConnectionPool)
    WFC->>WFC: initDB(ctx) / Migrate(...)
```

Sources: [workflow/controller/config.go:21-56](), [workflow/controller/config.go:96-109](), [config/controller.go:38-57]()

---

