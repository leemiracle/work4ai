<!-- source: DeepWiki mcp.deepwiki.com · repo vxcontrol/pentagi · page 11 Installation & Deployment · fetched 2026-11-19 -->

# Installation & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [backend/cmd/installer/checker/checker.go](backend/cmd/installer/checker/checker.go)
- [backend/cmd/installer/checker/helpers.go](backend/cmd/installer/checker/helpers.go)
- [backend/cmd/installer/checker/helpers_test.go](backend/cmd/installer/checker/helpers_test.go)
- [backend/cmd/installer/checker/updates.go](backend/cmd/installer/checker/updates.go)
- [backend/cmd/installer/checker/updates_test.go](backend/cmd/installer/checker/updates_test.go)
- [backend/cmd/installer/wizard/controller/controller.go](backend/cmd/installer/wizard/controller/controller.go)
- [backend/cmd/installer/wizard/locale/locale.go](backend/cmd/installer/wizard/locale/locale.go)
- [backend/cmd/installer/wizard/models/server_settings_form.go](backend/cmd/installer/wizard/models/server_settings_form.go)
- [backend/docs/config.md](backend/docs/config.md)
- [backend/docs/installer/installer-troubleshooting.md](backend/docs/installer/installer-troubleshooting.md)
- [backend/go.mod](backend/go.mod)
- [backend/go.sum](backend/go.sum)
- [backend/pkg/config/config.go](backend/pkg/config/config.go)
- [backend/pkg/config/config_test.go](backend/pkg/config/config_test.go)
- [docker-compose-langfuse.yml](docker-compose-langfuse.yml)
- [docker-compose.yml](docker-compose.yml)
- [examples/guides/installation_configuration.md](examples/guides/installation_configuration.md)

</details>



This page serves as a high-level parent guide for installing, configuring, and deploying PentAGI across various environments. PentAGI is structured around an interactive terminal UI (TUI) installer, environment-based configuration via `pkg/config/config.go`, Docker Compose orchestration, and an automated update system. 

For detailed technical references, please navigate to the respective child pages:
- For the interactive wizard, prerequisite checks, and hardening migrations, see [Installer CLI & System Checks](#11.1).
- For environment variables, `.env` parsing, and provider configurations, see [Configuration Guide](#11.2).
- For container topologies, network isolation, and volume management, see [Docker Deployment & Networking](#11.3).
- For version checking, update channels, and factory reset workflows, see [Update & Maintenance](#11.4).

---

## System Requirements & Fact Validation

PentAGI validates its host environment prior to deployment using the `checker` package [backend/cmd/installer/checker/checker.go:11](). The system checks calculate memory overhead, verify Docker daemon accessibility, and test outbound connectivity against external container registries.

```mermaid
graph TB
    subgraph "Fact Verification Space"
        CH["checker.CheckHandler"]
        GA["checker.Gather()"]
        RES["checker.CheckResult"]
    end

    subgraph "System Targets"
        CPU["CPU/RAM Metrics"]
        DOC["Docker Engine API"]
        NET["Registry DNS & HTTP"]
    end

    CH --> GA
    GA --> CPU
    GA --> DOC
    GA --> NET
    GA --> RES
```

For detailed prerequisite validation, system check implementations, and troubleshooting steps for terminal constraints, see [Installer CLI & System Checks](#11.1).

Sources: [backend/cmd/installer/checker/checker.go:11-45](), [backend/cmd/installer/checker/helpers.go:42-87]()

---

## Configuration Management

Configuration is centralized around environment variables parsed into the `config.Config` struct via `godotenv` [backend/pkg/config/config.go:21](). Operators manage runtime parameters through `.env` files [backend/docs/config.md:101]() or container environment injection (`docker-compose.yml:37`).

```mermaid
graph TB
    subgraph "Configuration Space"
        ENV[".env / Environment Files"]
        NC["config.NewConfig()"]
        CFG["config.Config Struct"]
    end

    subgraph "Application Runtime"
        SRV["API Server"]
        LLM["LLM Controllers"]
        DOC["Sandbox Runtime"]
    end

    ENV --> NC
    NC --> CFG
    CFG --> SRV
    CFG --> LLM
    CFG --> DOC
```

For comprehensive documentation on environment variables, provider setup files under `examples/configs/`, and security settings, see [Configuration Guide](#11.2).

Sources: [backend/docs/config.md:101-125](), [backend/pkg/config/config.go:21-40](), [docker-compose.yml:37-151]()

---

## Docker Deployment & Orchestration

PentAGI relies on Docker Compose to orchestrate its core components, including the main `pentagi` API service, the `pgvector` database container, and optional companion services [docker-compose.yml:25](). Network isolation is maintained through dedicated bridge networks [docker-compose.yml:13]().

For detailed instructions on compose files, network configurations, volume mappings (`pentagi-data`, `pentagi-postgres-data`), and worker node TLS setups, see [Docker Deployment & Networking](#11.3).

Sources: [docker-compose.yml:1-23](), [docker-compose.yml:25-151]()

---

## Update & Maintenance

Component lifecycles and software updates are managed through the checker and installer modules, supporting multiple update channels (`preview`, `stable`, `nightly`) [.env.example:53-57](). The system queries update endpoints to synchronize component image versions [backend/cmd/installer/checker/checker.go:95-100]().

For procedures regarding version verification, component updates, and factory reset workflows, see [Update & Maintenance](#11.4).

Sources: [.env.example:53-57](), [backend/cmd/installer/checker/checker.go:95-100]()

---

## Post-Installation Validation

Once the stack is running, administrators can utilize built-in diagnostic binaries to verify component health [Dockerfile:114]():
- `ctester`: Validates LLM provider connectivity and agent chat behaviors [examples/guides/installation_configuration.md:48]().
- `etester`: Tests vector embedding generation and database storage [examples/guides/installation_configuration.md:63]().
- `ftester`: Executes target tool functions within the sandbox environment [examples/guides/installation_configuration.md:92]().

Sources: [Dockerfile:110-132](), [examples/guides/installation_configuration.md:48-92]()

---

