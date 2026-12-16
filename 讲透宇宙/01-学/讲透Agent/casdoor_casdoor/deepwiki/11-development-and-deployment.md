<!-- source: DeepWiki mcp.deepwiki.com · repo casdoor/casdoor · page 11 Development and Deployment · fetched 2026-11-13 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/sync.yml](.github/workflows/sync.yml)
- [Dockerfile](Dockerfile)
- [build.sh](build.sh)
- [conf/app.conf](conf/app.conf)
- [conf/conf.go](conf/conf.go)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [main.go](main.go)
- [object/adapter.go](object/adapter.go)
- [object/ormer.go](object/ormer.go)
- [web/crowdin.yml](web/crowdin.yml)
- [web/src/components/auth/SendCodeInput.tsx](web/src/components/auth/SendCodeInput.tsx)

</details>



This document covers the build processes, configuration management, and deployment options for Casdoor. It explains the CI/CD pipeline, Docker containerization, configuration system, and various deployment strategies available for running Casdoor in different environments.

For information about initial database setup and bootstrap data, see [Initial Data Setup](#11.3). For details about the build system configuration, see [Build System](#11.1).

## Build System Architecture

The Casdoor build system follows a multi-stage approach that separates frontend and backend builds, supports multiple architectures, and includes comprehensive testing and deployment automation.

### CI/CD Pipeline Flow

```mermaid
flowchart TD
    Push["Push/PR Trigger"] --> GoTests["go-tests"]
    GoTests --> |"MySQL Service"| TestRunner["Go Test Execution"]
    TestRunner --> Frontend["frontend"]
    TestRunner --> Backend["backend"]
    TestRunner --> Linter["linter"]
    TestRunner --> E2E["e2e"]

    Frontend --> |"Node 20, Yarn"| WebBuild["Web Build Process"]
    WebBuild --> BuildWeb["yarn install && yarn run build"]

    Backend --> |"Go 1.25.8"| GoBuild["Go Build Process"]
    GoBuild --> BuildBinary["go build -race -ldflags"]

    Linter --> |"golangci-lint"| LintCheck["Code Quality Check"]

    E2E --> |"Cypress + Chrome"| E2ETests["End-to-End Testing"]
    E2ETests --> CypressRun["cypress-io/github-action"]

    Frontend --> ReleaseCheck{"Release Required?"}
    Backend --> ReleaseCheck
    Linter --> ReleaseCheck
    E2E --> ReleaseCheck

    ReleaseCheck --> |"Yes"| GitHubRelease["github-release"]
    GitHubRelease --> GoReleaser["goreleaser/goreleaser-action"]
    GoReleaser --> DockerBuild["Multi-arch Docker Build"]
    DockerBuild --> DockerPush["Push to Docker Hub"]
    DockerPush --> HelmUpdate["Update Helm Charts"]
```

The CI/CD pipeline in [.github/workflows/build.yml:1-219]() orchestrates the entire build and deployment process through several parallel jobs that must complete successfully before triggering releases. The `github-release` job, triggered by `v*` tags, uses `goreleaser` to build and publish releases.

For details, see [Build System](#11.1).

Sources: [.github/workflows/build.yml:1-219]()

### Multi-Stage Docker Build Process

```mermaid
flowchart LR
    subgraph "Build Stages"
        NodeStage["FRONT Stage<br/>node:20.20.1"]
        GoStage["BACK Stage<br/>golang:1.25.8"]
        AlpineStage["STANDARD Stage<br/>alpine:latest"]
        DebianStage["ALLINONE Stage<br/>debian:latest"]
    end

    subgraph "Frontend Build"
        WebSource["/web source"] --> NodeStage
        NodeStage --> YarnInstall["yarn install --frozen-lockfile"]
        YarnInstall --> YarnBuild["NODE_OPTIONS=--max-old-space-size=4096<br/>yarn run build"]
        YarnBuild --> WebBuild["/web/build"]
    end

    subgraph "Backend Build"
        GoSource["Go source"] --> GoStage
        GoStage --> BuildScript["./build.sh"]
        BuildScript --> GoTest["go test -v -run TestGetVersionInfo"]
        GoTest --> ServerBinary["server_${BUILDX_ARCH}"]
    end

    subgraph "Runtime Images"
        AlpineStage --> StandardImage["casbin/casdoor"]
        DebianStage --> AllinoneImage["casbin/casdoor-all-in-one"]
    end

    WebBuild --> StandardImage
    WebBuild --> AllinoneImage
    ServerBinary --> StandardImage
    ServerBinary --> AllinoneImage
```

The Docker build process uses a multi-stage approach defined in [Dockerfile:1-71]() to optimize image size and support multiple deployment scenarios. It includes a `STANDARD` production image based on `alpine:latest` and an `ALLINONE` image based on `debian:latest` for quick trials. The `build.sh` script is executed in the `BACK` stage to compile the Go backend for various architectures.

Sources: [Dockerfile:1-71](), [build.sh:1-13]()

## Configuration Management System

Casdoor's configuration system provides flexible environment-based configuration with sensible defaults and Docker-aware networking adjustments.

### Configuration Resolution Flow

```mermaid
flowchart TD
    ConfigRequest["GetConfigString(key)"] --> EnvCheck{"Environment Variable<br/>Exists?"}
    EnvCheck --> |"Yes"| EnvValue["Return os.LookupEnv(key)"]
    EnvCheck --> |"No"| BeegoConfig["web.AppConfig.String(key)"]

    BeegoConfig --> EmptyCheck{"Value Empty?"}
    EmptyCheck --> |"No"| ReturnValue["Return Config Value"]
    EmptyCheck --> |"Yes"| DefaultCheck{"Special Default<br/>Required?"}

    DefaultCheck --> |"staticBaseUrl"| CDNDefault["https://cdn.casbin.org"]
    DefaultCheck --> |"logConfig"| LogDefault["logs/casdoor.log config"]
    DefaultCheck --> |"Other"| EmptyString["Return Empty String"]

    subgraph "Docker Adjustments"
        DockerCheck["RUNNING_IN_DOCKER=true"] --> HostReplace["Replace localhost with<br/>host.docker.internal or 172.17.0.1"]
    end
```

The configuration is primarily managed via `conf/app.conf` [conf/app.conf:1-43](). At runtime, the `main` function in [main.go:36-152]() initializes the application by setting up sessions (defaulting to `file` or `redis` if `redisEndpoint` is provided) and loading configuration values for database drivers and log adapters. Environment variables can override values defined in `app.conf` [conf/conf.go:33-40](). The `conf.GetConfigString` function [conf/conf.go:44-60]() handles this lookup order and provides default values for certain keys if not found.

For details, see [Configuration](#11.2).

Sources: [conf/app.conf:1-43](), [main.go:36-51](), [conf/conf.go:44-60](), [conf/conf.go:33-40]()

### Database Adapter Initialization

Casdoor uses an `Adapter` entity to manage database connections for multi-tenant data synchronization and internal storage.

```mermaid
classDiagram
    class Adapter {
        +String Type
        +String DatabaseType
        +String Host
        +Int Port
        +String User
        +String Password
        +String Database
        +InitAdapter() error
    }
    Adapter ..> xorm.Engine : creates
```

The `InitAdapter` method in [object/adapter.go:149-216]() dynamically constructs the `dataSourceName` based on the `DatabaseType` (supporting `mysql`, `postgres`, `mssql`, `sqlite`, etc.) and initializes the XORM engine. It also handles Docker-specific networking via `conf.ReplaceDataSourceNameByDocker` [conf/conf.go:96-107]() to ensure correct database connectivity within Docker environments.

Sources: [object/adapter.go:149-216](), [conf/conf.go:96-107]()

## Deployment Architectures

Casdoor supports multiple deployment patterns to accommodate different infrastructure requirements.

### Build and Execution Scripts

The `build.sh` script [build.sh:1-13]() automates the creation of multi-architecture binaries for `linux/amd64` and `linux/arm64`. It includes a network check to determine if a Go proxy (`goproxy.cn`) is required.

Sources: [build.sh:1-13]()

### Container Entrypoints and Orchestration

For Docker deployments, `docker-entrypoint.sh` [docker-entrypoint.sh:1-10]() provides fallback configuration, defaulting to `sqlite` if no `driverName` is provided via environment variables. The `docker-compose.yml` [docker-compose.yml:1-27]() provides a production-ready template with a `mysql:8.0.25` database and persistent volumes.

Sources: [docker-entrypoint.sh:1-10](), [docker-compose.yml:1-27]()

### Kubernetes and Helm

Casdoor provides a Helm chart for Kubernetes deployments, which can be installed via OCI registry.

Sources: [README.md:153-163]()

## Initial Data Setup

Casdoor requires initial data to function correctly, including a built-in organization, an administrator user, and default applications and certificates. This process is handled during application startup.

The `object.InitFlag()` function [object/ormer.go:52-69]() parses command-line flags, including `--createDatabase` and `--config`. The `object.CreateTables()` function [object/ormer.go:121-130]() ensures that necessary database tables are created. The `object.InitDb()` function [main.go:59-59]() then populates the database with initial data. This can also involve loading data from an `init_data.json` file, specified by the `initDataFile` configuration in `app.conf` [conf/app.conf:42-42]().

For details, see [Initial Data Setup](#11.3).

Sources: [object/ormer.go:52-69](), [object/ormer.go:121-130](), [main.go:59-59](), [conf/app.conf:42-42]()

## Payment and Subscription System

Casdoor includes a built-in e-commerce engine for managing digital products and user subscriptions. This system integrates multiple payment gateways and manages the full transaction lifecycle. The configuration allows setting quotas for organizations, users, and applications via the `quota` setting in `app.conf` [conf/app.conf:39-39]().

For details, see [Payment and Subscription System](#11.4).

Sources: [conf/app.conf:39-39]()

---

