<!-- source: DeepWiki mcp.deepwiki.com · repo n8n-io/n8n · page 7 Configuration and Deployment · fetched 2026-11-19 -->

# Configuration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/@n8n/agents/src/__tests__/workspace/sandbox/create-workspace.test.ts](packages/@n8n/agents/src/__tests__/workspace/sandbox/create-workspace.test.ts)
- [packages/@n8n/agents/src/__tests__/workspace/sandbox/n8n-sandbox-filesystem.test.ts](packages/@n8n/agents/src/__tests__/workspace/sandbox/n8n-sandbox-filesystem.test.ts)
- [packages/@n8n/agents/src/__tests__/workspace/sandbox/n8n-sandbox-sandbox.test.ts](packages/@n8n/agents/src/__tests__/workspace/sandbox/n8n-sandbox-sandbox.test.ts)
- [packages/@n8n/agents/src/workspace/filesystem/n8n-sandbox-filesystem.ts](packages/@n8n/agents/src/workspace/filesystem/n8n-sandbox-filesystem.ts)
- [packages/@n8n/agents/src/workspace/sandbox/create-workspace.ts](packages/@n8n/agents/src/workspace/sandbox/create-workspace.ts)
- [packages/@n8n/agents/src/workspace/sandbox/n8n-sandbox-sandbox.ts](packages/@n8n/agents/src/workspace/sandbox/n8n-sandbox-sandbox.ts)
- [packages/@n8n/agents/src/workspace/sandbox/types.ts](packages/@n8n/agents/src/workspace/sandbox/types.ts)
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
- [packages/@n8n/scheduler/src/observability/metrics.ts](packages/@n8n/scheduler/src/observability/metrics.ts)
- [packages/@n8n/telemetry/src/events/credentials.ts](packages/@n8n/telemetry/src/events/credentials.ts)
- [packages/cli/src/__tests__/credentials-overwrites.test.ts](packages/cli/src/__tests__/credentials-overwrites.test.ts)
- [packages/cli/src/credentials-overwrites.ts](packages/cli/src/credentials-overwrites.ts)
- [packages/cli/src/metrics/__tests__/prometheus-metrics.service.test.ts](packages/cli/src/metrics/__tests__/prometheus-metrics.service.test.ts)
- [packages/cli/src/metrics/prometheus/__tests__/scheduler-metrics.service.test.ts](packages/cli/src/metrics/prometheus/__tests__/scheduler-metrics.service.test.ts)
- [packages/cli/src/metrics/prometheus/prometheus.service.ts](packages/cli/src/metrics/prometheus/prometheus.service.ts)
- [packages/cli/src/metrics/prometheus/scheduler-metrics.service.ts](packages/cli/src/metrics/prometheus/scheduler-metrics.service.ts)
- [packages/cli/src/modules/instance-ai/__tests__/instance-ai-sandbox.service.test.ts](packages/cli/src/modules/instance-ai/__tests__/instance-ai-sandbox.service.test.ts)
- [packages/cli/src/modules/instance-ai/sandbox/instance-ai-sandbox.service.ts](packages/cli/src/modules/instance-ai/sandbox/instance-ai-sandbox.service.ts)
- [packages/cli/src/services/__tests__/frontend.service.test.ts](packages/cli/src/services/__tests__/frontend.service.test.ts)
- [packages/cli/src/services/frontend.service.ts](packages/cli/src/services/frontend.service.ts)
- [packages/cli/test/integration/prometheus-metrics.test.ts](packages/cli/test/integration/prometheus-metrics.test.ts)
- [packages/frontend/@n8n/frontend-test-utils/src/defaults.ts](packages/frontend/@n8n/frontend-test-utils/src/defaults.ts)

</details>



This page provides a technical overview of how n8n is configured, built, and deployed. It covers the centralized configuration system, the CLI-driven process models, Docker packaging, and operational concerns such as licensing, observability, data stores, and security policy enforcement.

For detailed coverage of each topic, see the child pages:  
- **[Configuration System](#7.1)** — `GlobalConfig` class architecture, environment variable mapping via `@Env` decorators, config schema validation, and the `@n8n/config` package [packages/@n8n/config/src/index.ts:1-180]().  
- **[CLI Commands and Execution Modes](#7.2)** — Command implementation in `packages/cli/src/commands/`, process lifecycle, and the `BaseCommand` initialization sequence.  
- **[Docker Deployment](#7.3)** — Multi-stage `Dockerfile` structure, the `n8nio/n8n` and `n8nio/runners` images, and the multi-arch build pipeline.  
- **[Task Runners and Sandboxed Execution](#7.4)** — Architecture for secure execution of Code nodes using external runner processes and isolated sandboxing.  
- **[License Management and Feature Flags](#7.5)** — The `License` service, feature gating via `LICENSE_FEATURES`, and entitlement state management [packages/@n8n/constants/src/index.ts:12-60](), [packages/cli/src/services/frontend.service.ts:135-135]().  
- **[Observability and Telemetry](#7.6)** — Event bus architecture, Sentry integration, and telemetry relays for instance analytics, along with Prometheus metrics collection [packages/@n8n/config/src/configs/endpoints.config.ts:5-146]().  
- **[Data Store, Insights and Backend Modules](#7.7)** — Backend modules for structured data storage (Data Tables) and workflow execution analytics.  
- **[Security Settings, Redaction and Policy Enforcement](#7.8)** — Instance security settings, execution data redaction policies, and policy decision services.  
- **[Database Schema and Repositories](#7.9)** — The `@n8n/db` package, including entities, the repository layer, migrations, and access-scoped repositories.
- **[Breaking Changes and Migration Report](#7.10)** — Document the breaking-changes module: rule definitions (v3 rules), instance scanning and migration findings storage, diff/sync services, owner suggestion and assignment, notification emails, the REST API, and the editor-ui Migration Report settings views.

---

## Configuration Architecture

At the core of n8n's configuration management is the `GlobalConfig` class, which consolidates all runtime settings into a structured, type-safe object. It encompasses nested configuration areas such as database, authentication, workflows, user management, nodes, AI integrations, and deployment settings. This class serves as the primary interface to access configuration throughout the application and is implemented in the `@n8n/config` package [packages/@n8n/config/src/index.ts:1-180]().

### Environment Variable Mapping and Validation

Configuration properties in `GlobalConfig` are mapped to environment variables with the help of the `@Env` decorator. This pattern facilitates automatic validation and type enforcement using `zod` schemas, ensuring that configuration values conform to expected formats before server initialization proceeds.

Nested config classes are annotated with `@Config` and grouped under `GlobalConfig` with `@Nested` decorators. Examples include `InstanceAiConfig` for Instance AI settings [packages/@n8n/config/src/configs/instance-ai.config.ts:6-122](), `EndpointsConfig` for API and webhooks URLs [packages/@n8n/config/src/configs/endpoints.config.ts:150-171](), and `WorkflowsConfig` for workflow engine tuning [packages/@n8n/config/src/configs/workflows.config.ts:13-81]().

### Configuration Entity Diagram

Title: "GlobalConfigArchitectureAndEnvironmentMappings"

```mermaid
graph TD
  subgraph "GlobalConfig_(@n8n/config)"
    GC["GlobalConfig"]
    GC --> DB["DatabaseConfig"]
    GC --> EX["ExecutionsConfig"]
    GC --> TR["TaskRunnersConfig"]
    GC --> LC["LicenseConfig"]
    GC --> IA["InstanceAiConfig"]
    GC --> EP["EndpointsConfig"]
    GC --> WF["WorkflowsConfig"]
    GC --> CR["CredentialsConfig"]
  end

  DB --- DB_ENV["ENV: N8N_DB_TYPE, N8N_DB_POSTGRESDB_HOST"]
  EX --- EX_ENV["ENV: EXECUTIONS_MODE, EXECUTIONS_TIMEOUT"]
  TR --- TR_ENV["ENV: N8N_RUNNERS_MODE, N8N_RUNNERS_ENABLED"]
  IA --- IA_ENV["ENV: N8N_INSTANCE_AI_MODEL, N8N_INSTANCE_AI_MODEL_API_KEY"]
  EP --- EP_ENV["ENV: N8N_METRICS_ENABLE, N8N_ENDPOINT_REST"]
  WF --- WF_ENV["ENV: WORKFLOWS_DEFAULT_NAME, N8N_WORKFLOW_CALLER_POLICY_DEFAULT_OPTION"]
  CR --- CR_ENV["ENV: N8N_CREDENTIALS_OVERWRITE_DATA, N8N_CREDENTIALS_OVERWRITE_SKIP_TYPES"]

  style GC fill:none,stroke:#333,stroke-width:2px
  style DB fill:none,stroke:#333,stroke-width:1px
  style EX fill:none,stroke:#333,stroke-width:1px
  style TR fill:none,stroke:#333,stroke-width:1px
  style LC fill:none,stroke:#333,stroke-width:1px
  style IA fill:none,stroke:#333,stroke-width:1px
  style EP fill:none,stroke:#333,stroke-width:1px
  style WF fill:none,stroke:#333,stroke-width:1px
  style CR fill:none,stroke:#333,stroke-width:1px
```

This diagram links key natural language configuration concepts with precise code entities such as `GlobalConfig`, nested config classes, and their associated environment variable mappings.

**Sources:**  
[packages/@n8n/config/src/index.ts:1-180](),  
[packages/@n8n/config/src/configs/instance-ai.config.ts:6-122](),  
[packages/@n8n/config/src/configs/workflows.config.ts:13-81](),  
[packages/@n8n/config/src/configs/credentials.config.ts:1-18](),  
[packages/@n8n/config/src/configs/endpoints.config.ts:5-146](),  
[packages/@n8n/config/test/config.test.ts:39-258]()  

---

## CLI Commands and Process Modes

The n8n runtime is primarily orchestrated through CLI commands under the `cli` package. The executable `bin/n8n` serves as the entrypoint invoking subcommands that control distinct runtime roles:

| Command         | Description                                                                                 |
|-----------------|---------------------------------------------------------------------------------------------|
| `n8n start`     | Starts the main HTTP server hosting the UI, REST API, and workflow execution engine.         |
| `n8n worker`    | Runs a standalone background worker process for executing asynchronous jobs in queue mode.  |
| `n8n webhook`   | Starts a dedicated process for direct webhook requests, enhancing low latency in queue mode.|

The `BaseCommand` class manages shared initialization steps such as:

- Setting up error reporting (e.g., Sentry).  
- Bootstrapping database connections and running migrations.  
- Loading nodes and credentials into the runtime.  
- Initializing sandboxed task runners (JavaScript/Python) if enabled.

This command execution model ensures uniform startup procedures across modes and enables extensibility for future commands [packages/cli/src/services/frontend.service.ts:143-145]().

### CLI Process Mapping Diagram

Title: "CliEntrypointsAndInitializationRuntimeFlow"

```mermaid
graph LR
  subgraph "Command_Space"
    BIN_bin_n8n["bin/n8n executable"]
    CMD_start["n8n start"]
    CMD_worker["n8n worker"]
    CMD_webhook["n8n webhook"]
  end

  subgraph "Initialization_Services"
    INIT_BaseCommand["BaseCommand.initialize()"]
    DB_Migrate["DbConnection.migrate()"]
    LOAD_NODES["LoadNodesAndCredentials"]
    RUNNERS_Module["TaskRunnerModule (Sandbox Runners)"]
  end

  subgraph "Processes"
    MAIN_Process["Main n8n process"]
    WORKER_Process["Worker process"]
    WEBHOOK_Process["Webhook process"]
    TASK_RUNNER_Process["Task Runner processes"]
  end

  BIN_bin_n8n --> CMD_start
  BIN_bin_n8n --> CMD_worker
  BIN_bin_n8n --> CMD_webhook

  CMD_start --> INIT_BaseCommand
  CMD_worker --> INIT_BaseCommand
  CMD_webhook --> INIT_BaseCommand

  INIT_BaseCommand --> DB_Migrate
  INIT_BaseCommand --> LOAD_NODES
  INIT_BaseCommand --> RUNNERS_Module

  CMD_start --> MAIN_Process
  CMD_worker --> WORKER_Process
  CMD_webhook --> WEBHOOK_Process
  RUNNERS_Module --> TASK_RUNNER_Process

  style BIN_bin_n8n fill:none,stroke:#333,stroke-width:2px
  style CMD_start fill:none,stroke:#333,stroke-width:1px
  style CMD_worker fill:none,stroke:#333,stroke-width:1px
  style CMD_webhook fill:none,stroke:#333,stroke-width:1px
  style INIT_BaseCommand fill:none,stroke:#333,stroke-width:1px
  style DB_Migrate fill:none,stroke:#333,stroke-width:1px
  style LOAD_NODES fill:none,stroke:#333,stroke-width:1px
  style RUNNERS_Module fill:none,stroke:#333,stroke-width:1px
  style MAIN_Process fill:none,stroke:#333,stroke-width:2px
  style WORKER_Process fill:none,stroke:#333,stroke-width:2px
  style WEBHOOK_Process fill:none,stroke:#333,stroke-width:2px
  style TASK_RUNNER_Process fill:none,stroke:#333,stroke-width:2px
```

This visualization connects the executable entrypoint with the CLI commands, their common initialization sequence, and the resulting runtime processes.

**Sources:**  
[packages/cli/src/services/frontend.service.ts:143-145]()  

---

## Deployment and Packaging

### Docker Architecture

n8n provides official Docker images for containerized deployment, constructed via multi-stage builds for efficiency and compatibility.

- The main image (`n8nio/n8n`) includes the CLI, API server, frontend, and core runtime. Native modules such as `sqlite3` and `isolated-vm` are rebuilt for Alpine Linux compatibility during the build process, with the final minimal image optimized for size [docker/images/n8n/Dockerfile:1-61]().

- Separate task runner images (`n8nio/runners`) support secure sandboxed execution of JavaScript and Python within Code nodes. These runner images are built through layers: installing dependencies, creating relocatable Python virtual environments, including a task runner launcher binary, and setting appropriate permissions for isolation [docker/images/runners/Dockerfile:1-162]().

### Docker Multi-Arch Builds and CI Pipeline

The CI/CD system employs GitHub Actions to orchestrate multi-platform Docker builds (amd64, arm64). The pipeline performs:

- Context resolution including n8n version and release channel.  
- Parallel image builds and pushes to DockerHub and GitHub Container Registry.  
- Security and provenance steps such as Trivy scanning and SLSA L3 provenance generation [github/.github/workflows/docker-build-push.yml:1-179]().

### Deployment Architecture Diagram

Title: "DeploymentOrchestrationAndContainerTopology"

```mermaid
graph LR
  subgraph "Docker_Images"
    N8N_IMAGE["n8nio/n8n"]
    RUNNERS_IMAGE["n8nio/runners"]
  end

  subgraph "CI/CD_Pipeline"
    GH_ACTIONS["GitHub Actions"]
    DOCKER_BUILD["Docker Build (Multi-stage, Multi-arch)"]
    IMAGE_PUSH["Image Push (DockerHub, GHCR)"]
    SECURITY_SCAN["Security Scanning"]
    PROVENANCE_SIGN["Provenance Signing (SLSA L3)"]
  end

  subgraph "Runtime_Environment"
    N8N_CONTAINER["n8n Container (Main/Worker/Webhook)"]
    RUNNER_CONTAINER["Task Runner Container (Sandbox)"]
  end

  GH_ACTIONS --> DOCKER_BUILD
  DOCKER_BUILD --> N8N_IMAGE
  DOCKER_BUILD --> RUNNERS_IMAGE
  DOCKER_BUILD --> IMAGE_PUSH
  IMAGE_PUSH --> SECURITY_SCAN
  SECURITY_SCAN --> PROVENANCE_SIGN

  N8N_IMAGE --> N8N_CONTAINER
  RUNNERS_IMAGE --> RUNNER_CONTAINER

  style N8N_IMAGE fill:none,stroke:#333,stroke-width:2px
  style RUNNERS_IMAGE fill:none,stroke:#333,stroke-width:2px
  style GH_ACTIONS fill:none,stroke:#333,stroke-width:1px
  style DOCKER_BUILD fill:none,stroke:#333,stroke-width:1px
  style IMAGE_PUSH fill:none,stroke:#333,stroke-width:1px
  style SECURITY_SCAN fill:none,stroke:#333,stroke-width:1px
  style PROVENANCE_SIGN fill:none,stroke:#333,stroke-width:1px
  style N8N_CONTAINER fill:none,stroke:#333,stroke-width:2px
  style RUNNER_CONTAINER fill:none,stroke:#333,stroke-width:2px
```

This layered diagram illustrates how container images are built in CI and how they map to containers deployed in runtime environments.

**Sources:**  
[docker/images/n8n/Dockerfile:1-61](),  
[docker/images/runners/Dockerfile:1-162](),  
[.github/workflows/docker-build-push.yml:1-179]()  

---

## Licensing and Feature Management

n8n's enterprise and advanced feature control is implemented via a licensing service (`License`) and runtime state tracked in `LicenseState`. Feature flags are defined as constants in `@n8n/constants` and cover a wide range of capabilities such as SAML/LDAP SSO, variables, workflow reviews, AI features, and multi-main operations [packages/@n8n/constants/src/index.ts:12-60]().

License features dynamically impact backend API behavior and frontend UI availability. Additionally, environment variables prefixed with `N8N_ENV_FEAT_*` provide overrides at runtime, collected and processed by services like `FrontendService` [packages/cli/src/services/frontend.service.ts:151-161](), [packages/@n8n/api-types/src/frontend-settings.ts:50-80]().

### Feature Flag and License Relationship Diagram

Title: "LicenseEntitlementAndFeatureFlagIntegrationFlow"

```mermaid
graph LR
  ENV_FEAT["Environment Variables\n(N8N_ENV_FEAT_*)"]
  LIC_STATE["LicenseState\n(packages/@n8n/backend-common/src/license-state.ts)"]
  LIC_SERVICE["License Service\n(packages/cli/src/license.ts)"]
  FRONTEND_SVC["FrontendService\n(packages/cli/src/services/frontend.service.ts)"]
  FRONTEND_UI["Frontend UI & Backend Checks"]

  ENV_FEAT --> FRONTEND_SVC
  LIC_SERVICE --> LIC_STATE
  LIC_STATE --> FRONTEND_SVC
  FRONTEND_SVC --> FRONTEND_UI

  style ENV_FEAT fill:none,stroke:#333,stroke-width:2px
  style LIC_STATE fill:none,stroke:#333,stroke-width:1px
  style LIC_SERVICE fill:none,stroke:#333,stroke-width:1px
  style FRONTEND_SVC fill:none,stroke:#333,stroke-width:1px
  style FRONTEND_UI fill:none,stroke:#333,stroke-width:2px
```

This diagram clarifies how environmental feature flags and license state feed into the frontend service, which in turn controls what features are accessible to users.

**Sources:**  
[packages/@n8n/constants/src/index.ts:12-60](),  
[packages/cli/src/services/frontend.service.ts:151-161](),  
[packages/@n8n/api-types/src/frontend-settings.ts:50-80]()  

---

## Observability and Telemetry

n8n integrates comprehensive observability features to monitor health, usage, and errors.

- Errors and performance data are reported via Sentry, configured through `SentryConfig`.  
- Telemetry event emission and settings are controlled by `ITelemetrySettings`, allowing instance analytics collection and relay [packages/@n8n/api-types/src/frontend-settings.ts:28-31]().  
- An event bus architecture underpins crash recovery and provides configurable log retention and streaming capabilities [packages/@n8n/config/src/index.ts:190-200]().  
- Prometheus metrics are exposed through configurable HTTP endpoints, with fine-grained control over included metrics, labels, and workflow context [packages/@n8n/config/src/configs/endpoints.config.ts:5-146]().

### Observability Components Diagram

Title: "ObservabilityAndTelemetrySubsystemArchitecture"

```mermaid
graph TD
  SENTRY_CONFIG["SentryConfig\n(packages/@n8n/config/src/configs/sentry.config.ts)"]
  TELEMETRY_SETTINGS["ITelemetrySettings\n(packages/@n8n/api-types/src/frontend-settings.ts)"]
  EVENT_BUS_CONFIG["EventBusConfig\n(packages/@n8n/config/src/configs/event-bus.config.ts)"]
  PROMETHEUS_CONFIG["PrometheusMetricsConfig\n(packages/@n8n/config/src/configs/endpoints.config.ts)"]

  SENTRY_CONFIG --> OBSERVABILITY
  TELEMETRY_SETTINGS --> OBSERVABILITY
  EVENT_BUS_CONFIG --> OBSERVABILITY
  PROMETHEUS_CONFIG --> OBSERVABILITY

  OBSERVABILITY["Observability & Monitoring Subsystem"]

  style SENTRY_CONFIG fill:none,stroke:#333,stroke-width:1px
  style TELEMETRY_SETTINGS fill:none,stroke:#333,stroke-width:1px
  style EVENT_BUS_CONFIG fill:none,stroke:#333,stroke-width:1px
  style PROMETHEUS_CONFIG fill:none,stroke:#333,stroke-width:1px
  style OBSERVABILITY fill:none,stroke:#333,stroke-width:2px
```

The interplay of these components offers rich runtime insights essential for production management and debugging.

**Sources:**  
[packages/@n8n/api-types/src/frontend-settings.ts:28-31](),  
[packages/@n8n/config/src/index.ts:190-200](),  
[packages/@n8n/config/src/configs/endpoints.config.ts:5-146]()  

---

## Summary

This page has outlined key aspects of n8n's configuration and deployment framework:

- A centralized, type-safe configuration system in `GlobalConfig` backed by validated environment variables via the `@n8n/config` package, enabling structured and extensible configuration management.  
- CLI commands that manage distinct runtime modes (`start`, `worker`, `webhook`), sharing a consistent initialization and service loading lifecycle.  
- Docker image layering with multi-stage builds producing optimized images for n8n core and isolated task runners, built and deployed through an automated multi-architecture CI pipeline.  
- Enterprise license and feature flag control driving conditional feature availability in both backend and frontend.  
- Observability infrastructure encompassing error tracking, telemetry, event bus logging, and Prometheus metrics for operational monitoring.

Refer to the respective child pages below for in-depth exploration of each subdomain.

---

# Links to Child Pages

- [Configuration System](#7.1) — Detailed architecture of configuration classes, environment variable schema, and config loading lifecycle.  
- [CLI Commands and Execution Modes](#7.2) — Explanation of command implementations, modes, and initialization.  
- [Docker Deployment](#7.3) — Comprehensive guide on Dockerfiles, image structure, environment setups, and deployment.  
- [Task Runners and Sandboxed Execution](#7.4) — Architecture and usage of isolated runners for secure task execution.  
- [License Management and Feature Flags](#7.5) — Licensing system details, feature gating, and flag overrides.  
- [Observability and Telemetry](#7.6) — Event bus, telemetry, and monitoring tools and configurations.  
- [Data Store, Insights and Backend Modules](#7.7) — Backend data stores, analytics, and plugin modules.  
- [Security Settings, Redaction and Policy Enforcement](#7.8) — Security configurations and redaction policies.  
- [Database Schema and Repositories](#7.9) — Database layer, migrations, and repository abstractions.
- [Breaking Changes and Migration Report](#7.10) — Document the breaking-changes module: rule definitions (v3 rules), instance scanning and migration findings storage, diff/sync services, owner suggestion and assignment, notification emails, the REST API, and the editor-ui Migration Report settings views.

---

**All sources for this page content:**  
- `packages/@n8n/config/src/index.ts` [1-180]()  
- `packages/@n8n/config/test/config.test.ts` [39-258]()  
- `packages/cli/src/services/frontend.service.ts` [135-135](), [143-145](), [151-161]()  
- `packages/@n8n/config/src/configs/instance-ai.config.ts` [6-122]()  
- `packages/@n8n/config/src/configs/endpoints.config.ts` [5-146](), [150-171]()  
- `packages/@n8n/constants/src/index.ts` [12-60]()  
- `docker/images/n8n/Dockerfile` [1-61]()  
- `docker/images/runners/Dockerfile` [1-162]()  
- `.github/workflows/docker-build-push.yml` [1-179]()  
- `packages/@n8n/api-types/src/frontend-settings.ts` [28-31](), [50-80]()  
- `packages/@n8n/config/src/configs/workflows.config.ts` [13-81]()  
- `packages/@n8n/config/src/configs/credentials.config.ts` [1-18]()

---

