<!-- source: DeepWiki mcp.deepwiki.com · repo weaviate/weaviate · page 11 Development and Operations · fetched 2026-11-19 -->

# Development and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pull_requests.yaml](.github/workflows/pull_requests.yaml)
- [Dockerfile](Dockerfile)
- [ci/docker_report.md.tpl](ci/docker_report.md.tpl)
- [ci/generate_docker_report.sh](ci/generate_docker_report.sh)
- [ci/push_docker.sh](ci/push_docker.sh)
- [deprecations/data.go](deprecations/data.go)
- [deprecations/deprecations.yml](deprecations/deprecations.yml)
- [deprecations/gen.go](deprecations/gen.go)
- [docker-compose-test.yml](docker-compose-test.yml)
- [docker-compose.yml](docker-compose.yml)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [test/acceptance/drop_vector_index/helpers_test.go](test/acceptance/drop_vector_index/helpers_test.go)
- [test/acceptance/drop_vector_index/lifecycle_test.go](test/acceptance/drop_vector_index/lifecycle_test.go)
- [test/acceptance/drop_vector_index/load_test.go](test/acceptance/drop_vector_index/load_test.go)
- [test/acceptance/drop_vector_index/multitenant_test.go](test/acceptance/drop_vector_index/multitenant_test.go)
- [test/acceptance/drop_vector_index/restart_test.go](test/acceptance/drop_vector_index/restart_test.go)
- [test/acceptance/drop_vector_index/rolling_restart_test.go](test/acceptance/drop_vector_index/rolling_restart_test.go)
- [test/acceptance/drop_vector_index/setup_test.go](test/acceptance/drop_vector_index/setup_test.go)
- [test/acceptance/drop_vector_index/writes_test.go](test/acceptance/drop_vector_index/writes_test.go)
- [test/acceptance_with_go_client/go.mod](test/acceptance_with_go_client/go.mod)
- [test/acceptance_with_go_client/go.sum](test/acceptance_with_go_client/go.sum)
- [test/benchmark_bm25/go.mod](test/benchmark_bm25/go.mod)
- [test/benchmark_bm25/go.sum](test/benchmark_bm25/go.sum)
- [test/integration/run.sh](test/integration/run.sh)
- [test/run.sh](test/run.sh)
- [tools/dev/restart_dev_environment.sh](tools/dev/restart_dev_environment.sh)
- [tools/dev/run_dev_server.sh](tools/dev/run_dev_server.sh)
- [tools/gen-code-from-swagger.sh](tools/gen-code-from-swagger.sh)
- [tools/test/run_ci_server.sh](tools/test/run_ci_server.sh)
- [usecases/schema/drop_vector_index_test.go](usecases/schema/drop_vector_index_test.go)

</details>



This page provides a high-level overview of Weaviate's build system, dependency management, CI/CD pipelines, testing infrastructure, deployment strategies, observability features, and operational tooling. It serves as a bridge linking the source code to the automated processes that build, test, deploy, and monitor the vector database.

---

## Build System and Dependencies

Weaviate is developed using **Go 1.27** with full module support, managed via `go.mod` which pins all dependencies explicitly [go.mod:1-114](). This ensures reproducible builds and safe upgrades.

### Dependency Highlights

Several key dependency categories shape Weaviate's capabilities:

| Category            | Representative Packages                                     | Role in Codebase                                |
|---------------------|-------------------------------------------------------------|------------------------------------------------|
| **Distributed State**| `github.com/hashicorp/raft` [go.mod:53-54](), `github.com/hashicorp/memberlist` [go.mod:52]() | Implements Raft consensus and cluster membership. |
| **Storage Engines**  | `go.etcd.io/bbolt` [go.mod:94](), `github.com/bits-and-blooms/bloom/v3` [go.mod:18]() | Persistence and efficient indexing support.   |
| **API Frameworks**   | `github.com/go-openapi/*` [go.mod:37-43](), `google.golang.org/grpc` [go.mod:111]() | Powers REST, GraphQL, and gRPC interfaces.      |
| **Cloud Integrations**| `cloud.google.com/go/storage` [go.mod:5](), `github.com/aws/aws-sdk-go-v2/service/s3` [go.mod:16]() | Backup and offloading support to cloud providers. |
| **Security**        | `github.com/casbin/casbin/v2` [go.mod:22](), `github.com/coreos/go-oidc/v3` [go.mod:26]() | Handles authentication and RBAC authorization.  |

For an in-depth look at the build system, dependency graph, and CI/CD integration, see [Build System, Dependencies, and CI/CD](#11.1).

---

## Docker Build and Orchestration

Weaviate uses a multi-stage Docker build optimized for producing minimal runtime images and supporting multiple CPU architectures like `amd64` and `arm64`.

### Dockerfile Multi-Stage Build

```mermaid
graph TD
    subgraph "Build Phase"
      BASE["build_base<br>(golang:1.27-alpine)"]
      BUILDER["server_builder<br>(Compiles /weaviate-server binary)"]
    end
    subgraph "Runtime Image"
      RUNTIME["weaviate<br>(alpine:3.24)"]
    end

    BASE -->|Setup Go Environment| BUILDER
    BUILDER -->|Produce /weaviate-server binary| RUNTIME
    BUILDER -->|Copy go-ego dictionaries| RUNTIME
```

This process ensures static linking with build-time injected metadata like Git revision, branch, build date, and user [Dockerfile:6-64]().

### Operational Deployment with Docker Compose

For local development, integration tests, and cluster simulations, Weaviate leverages Docker Compose configurations that can be programmatically controlled. The `Compose` structure defined in `test/docker/compose.go` abstracts deployment of multi-node clusters with customizable modules and service parameters [test/docker/compose.go:110-145]().

For deployment patterns, container orchestration details, and service dependencies, see [Deployment and Docker](#11.4).

---

## Continuous Integration and Delivery (CI/CD)

Weaviate's CI/CD pipeline is orchestrated via GitHub Actions workflows targeting code quality, security, and timely multi-architecture Docker image publishing.

### CI/CD Workflow Overview

The main pull request workflow defined in `.github/workflows/pull_requests.yaml` includes:

- **Static Code Analysis:** Linting using `golangci-lint`, OpenAPI spec linting, and internal goroutine/error group checks.
- **Security Scans:** Orca Security SAST (Static Application Security Testing) and container image vulnerability scanning ensure code and deploy artifacts are secure.
- **Build & Publish:** Automated multi-architecture Docker builds on both PR branches and tag releases, managed via `ci/push_docker.sh`. Release tags encode semantic versions, while preview tags reference branches and commit SHAs [ci/push_docker.sh:59-89](), [.github/workflows/pull_requests.yaml:22-106]().

For further details on dependencies, code generation, and CI/CD integration, see [Build System, Dependencies, and CI/CD](#11.1).

---

## Testing Infrastructure

Weaviate’s testing suite is designed for thoroughness and ease of maintenance, spanning unit, integration, and acceptance levels, along with language client verification.

### Test Organization

| Test Type           | Invocation / Location                                     | Purpose                                              |
|---------------------|-----------------------------------------------------------|-----------------------------------------------------|
| **Unit Tests**      | `go test ./...`                                           | Validate individual components in isolation.        |
| **Integration Tests**| `test/integration/run.sh`                                 | Validate component interplay (storage, indexes).    |
| **Acceptance Tests**| `test/acceptance/` + `test/acceptance_with_go_client/`   | End-to-end testing against a live server instance.  |
| **Go Client Tests** | `test/acceptance_with_go_client/`                         | Verify official Go client compatibility [test/acceptance_with_go_client/go.mod:15]() |

A unified test runner script `test/run.sh` simplifies execution and supports fine-grained test suite selection [test/run.sh:1-110]().

For details on test suites, organization, and utilities, see [Testing Infrastructure](#11.3).

---

## Configuration and Environment Variables

Weaviate supports extensive configuration via environment variables, runtime overrides, and configuration files. The main runtime expects configurations to be set dynamically or statically through environment variables.

For local development, the `tools/dev/run_dev_server.sh` script provides example environment setups (e.g., enabling debug logs, telemetry, cluster ports, module toggles) and runtime overrides that can be hot-loaded to facilitate iterative testing and debugging [tools/dev/run_dev_server.sh:1-133]().

For comprehensive explanations, see [Configuration and Environment Variables](#11.2).

---

## Observability: Metrics, Telemetry, and Tracing

Weaviate integrates observability features critical for production monitoring:

- **Metrics:** Collected via Prometheus client libraries (`github.com/prometheus/client_golang`) providing metrics on query rates, latencies, memory usage, etc.
- **Tracing:** Distributed tracing implemented through OpenTelemetry (`go.opentelemetry.io/otel`) facilitates insight into request flows and performance bottlenecks.

These metrics and traces expose HTTP debug endpoints and integrate with tooling like Grafana. For details, see [Observability: Metrics, Telemetry, and Tracing](#11.5).

---

## Deprecation Management

To provide clear migration paths and maintain API stability, Weaviate uses a code-generated deprecation system.

- Deprecations are maintained in YAML definitions (`deprecations/deprecations.yml`).
- These are compiled into Go maps (e.g., `ByID` in `deprecations/data.go`) which include metadata like affected API locations, version since deprecated, removal targets, and mitigation instructions [deprecations/data.go:44-109]().

This enables automated warnings and clear communication to users on deprecated features such as certain schema properties or API response fields.

For comprehensive details, see [Deprecation Management](#11.6).

---

## Concurrency, Resource Management, and Background Cycles

Weaviate employs concurrency patterns and resource management solutions to optimize performance and stability:

- Background job cycles managed via `cyclemanager` callbacks schedule regular maintenance tasks.
- Error handling employs error groups to aggregate concurrent task errors.
- Memory usage is monitored with the `memwatch` library.
- Concurrency budgets, load limiting, and cron-scheduled jobs help manage resource usage and error recovery.

For in-depth technical detail, see [Concurrency, Resource Management, and Background Cycles](#11.7).

---

## Linking Natural Language System Components to Code Entities

### Diagram: Natural Language "Build and Dependency Management" to Code Entities

```mermaid
graph TD
  NL_BuildSystem["Build System"]
  NL_Dependencies["Dependencies"]
  NL_CICD["CI/CD Pipeline"]

  CodeGoMod["go.mod (defines modules and versions)"]
  CodeGitHubActions[".github/workflows/pull_requests.yaml (CI workflow)"]
  CodePushDocker["ci/push_docker.sh (Docker tagging)"]

  NL_BuildSystem --> CodeGoMod
  NL_Dependencies --> CodeGoMod
  NL_CICD --> CodeGitHubActions
  NL_CICD --> CodePushDocker
```

### Diagram: Natural Language "Testing and Deployment" to Code Entities

```mermaid
graph TD
  NL_Testing["Testing Infrastructure"]
  NL_DockerDeployment["Docker and Orchestration"]
  NL_Config["Configuration & Environment"]

  CodeTestRunSh["test/run.sh (main test runner)"]
  CodeDockerComposeGo["test/docker/compose.go (cluster orchestration)"]
  CodeDockefile["Dockerfile (multi-stage container build)"]
  CodeDevServerSh["tools/dev/run_dev_server.sh (dev env config)"]

  NL_Testing --> CodeTestRunSh
  NL_DockerDeployment --> CodeDockerComposeGo
  NL_DockerDeployment --> CodeDockefile
  NL_Config --> CodeDevServerSh
```

---

Each of these sub-systems works together to provide a smooth developer experience and robust operational capabilities for Weaviate. For technical deep-dives, please consult the respective child pages:

- [Build System, Dependencies, and CI/CD](#11.1)
- [Configuration and Environment Variables](#11.2)
- [Testing Infrastructure](#11.3)
- [Deployment and Docker](#11.4)
- [Observability: Metrics, Telemetry, and Tracing](#11.5)
- [Deprecation Management](#11.6)
- [Concurrency, Resource Management, and Background Cycles](#11.7)

---

**Sources:**  
[go.mod:1-114](), [Dockerfile:6-64](), [.github/workflows/pull_requests.yaml:1-179](), [ci/push_docker.sh:59-89](), [test/docker/compose.go:79-145](), [test/run.sh:1-110](), [tools/dev/run_dev_server.sh:1-133](), [deprecations/data.go:44-109]()

---

