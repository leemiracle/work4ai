<!-- source: DeepWiki mcp.deepwiki.com · repo akitaonrails/ai-memory · page 8 Deployment & Operations · fetched 2026-11-19 -->

# Deployment & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.md](.github/ISSUE_TEMPLATE/bug.md)
- [.github/ISSUE_TEMPLATE/feature.md](.github/ISSUE_TEMPLATE/feature.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.mailmap](.mailmap)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [bin/ai-memory](bin/ai-memory)
- [bin/ai-memory.ps1](bin/ai-memory.ps1)
- [crates/ai-memory-cli/tests/suite/cross_origin_e2e.rs](crates/ai-memory-cli/tests/suite/cross_origin_e2e.rs)
- [crates/ai-memory-cli/tests/suite/packaging.rs](crates/ai-memory-cli/tests/suite/packaging.rs)
- [docs/deploy.md](docs/deploy.md)
- [docs/https-via-proxy.md](docs/https-via-proxy.md)
- [docs/security.md](docs/security.md)
- [scripts/check-native-packaging.sh](scripts/check-native-packaging.sh)
- [scripts/install-git-hooks.sh](scripts/install-git-hooks.sh)
- [scripts/install-hooks.sh](scripts/install-hooks.sh)
- [tests/wrapper_upgrade.sh](tests/wrapper_upgrade.sh)

</details>



This section provides an overview of the deployment strategies, security architecture, and operational maintenance for `ai-memory`. As a single-binary Rust application, `ai-memory` is designed to be portable, moving easily between a local developer machine, systemd/launchd native services, and remote homelab environments.

This is a **PARENT** page. Deep technical implementation details are delegated to its child pages:
- **Docker & Native Packaging**: See [Docker & Native Packaging](#8.1) for multi-stage Dockerfile targets, compose files, shell wrappers (`bin/ai-memory`, `bin/ai-memory.ps1`), AUR packages, and systemd/launchd configs.
- **Security & Privacy Model**: See [Security & Privacy Model](#8.2) for network loopback binding, bearer tokens, host allowlisting, web basic auth, and privacy scrubbing.
- **CI/CD and Release Process**: See [CI/CD and Release Process](#8.3) for GitHub Actions workflows, cross-compilation, Nix flakes, and AUR sync.
- **Lifecycle Ops & Migrations**: See [Lifecycle Ops & Migrations](#8.4) for pre-migration snapshots, database/wiki migrations, backups, and graceful shutdown handlers.

---

## Deployment Options

`ai-memory` supports multiple deployment modes tailored to different operational requirements:

1.  **Native Binary**: Running the compiled Rust binary directly. Built natively using Cargo, via the reproducible Nix flake [`flake.nix:1-120`](), or packaged for Arch Linux via AUR [`packaging/aur/PKGBUILD:1-81`]() and [`packaging/aur/PKGBUILD-bin:1-55`]().
2.  **Docker (Local & Containerized)**: Using container wrappers like `bin/ai-memory` [`bin/ai-memory:1-25`]() and `bin/ai-memory.ps1` [`bin/ai-memory.ps1:1-13`]() to mount local volumes and expose the Model Context Protocol (MCP) server.
3.  **Homelab (Remote Server)**: Deploying a long-lived containerized server on a remote LAN host with persistent volumes and reverse-proxy TLS termination [`docs/deploy.md:1-127`]().

### Native Execution vs. Containerization

| Feature | Native Binary | Docker / Homelab |
| :--- | :--- | :--- |
| **Persistence** | `~/.local/share/ai-memory` | Docker Volume (`ai-memory-data`) |
| **Networking** | `127.0.0.1:49374` | `0.0.0.0:49374` (Inside container namespace) |
| **Update Path** | `cargo install` / `nix profile upgrade` | `ai-memory upgrade` wrapper [`bin/ai-memory:11-12`]() |
| **Service Integration** | systemd / launchd units [`packaging/systemd/ai-memory.service:1-40`](), [`packaging/systemd/ai-memory-user.service:1-40`]() | Docker compose service [`docs/deploy.md:28-30`]() |

For full setup guides, configuration files, and wrapper scripts, see [Docker & Native Packaging](#8.1).

Sources: [`bin/ai-memory:1-25`](), [`bin/ai-memory.ps1:1-13`](), [`flake.nix:1-120`](), [`packaging/aur/PKGBUILD:1-81`](), [`docs/deploy.md:1-50`](), [`packaging/systemd/ai-memory.service:1-40`](), [`packaging/systemd/ai-memory-user.service:1-40`]()

---

## Security Model

The security architecture of `ai-memory` follows the principle of least privilege, protecting sensitive developer knowledge across local and networked boundaries.

### Network Isolation & Authentication
By default, the server binds strictly to the loopback interface (`127.0.0.1`), preventing external access. When deployed across a LAN or exposed via containers, it enforces a **Bearer Token** verification header [`docs/deploy.md:74-105`]() and uses host allowlists (`AI_MEMORY_ALLOWED_HOSTS`) to mitigate DNS rebinding vectors.

### Data Privacy & Sanitization
Incoming hook payloads and agent interactions pass through privacy filtering layers before being indexed or written to the SQLite store and Markdown wiki. On Unix systems, application directories are initialized with strict `0700` permissions to isolate runtime artifacts.

### Code Entity Space: Security Middleware

```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Request" --> "Authentication Check"
        "Authentication Check" --> "Privacy Scrubbing"
    end

    subgraph "Code Entity Space"
        Request[Request] --> AuthMiddleware[AuthMiddleware]
        AuthMiddleware -- "Validates AI_MEMORY_AUTH_TOKEN" --> Sanitizer[Sanitizer]
        Sanitizer -- "Strips PII and Secrets" --> WriterHandle[WriterHandle]
    end
```

For detailed threat models, cryptographic token checks, and environment configurations, see [Security & Privacy Model](#8.2).

Sources: [`docs/deploy.md:74-105`]()

---

## Operational Maintenance

`ai-memory` is engineered for resilient background operation, supporting self-contained state recovery, automated sweeps, and signal-safe process management.

### Automated Tasks & Health Checks
*   **Memory Decay & Sweep**: Background maintenance runs execute the `forget-sweep` routine, pruning ephemeral episodic data while preserving pinned semantic pages.
*   **Process Lifecycle**: The server handles `SIGINT` and `SIGTERM` signals explicitly, bounding shutdown times to drain in-flight storage transactions rather than forcing hard `SIGKILL` termination.

### Backup & Recovery
Because Markdown files inside the git-versioned wiki act as the ultimate source of truth alongside the derived SQLite index, standard filesystem backups or version control operations provide a complete recovery path.

### System Health & Maintenance Components

```mermaid
graph LR
    subgraph "Maintenance Jobs"
        memory_forget_sweep["memory_forget_sweep (CLI)"]
        memory_status["memory_status (CLI)"]
        ai_memory_backup["ai-memory backup (CLI)"]
    end

    subgraph "Code Entities"
        DecayEngine[DecayEngine]
        HealthCheckCmd[HealthCheckCmd]
        SqliteOnlineBackup[SqliteOnlineBackup]
        WikiSourceOfTruth[WikiSourceOfTruth]
    end

    memory_forget_sweep --> DecayEngine
    memory_status --> HealthCheckCmd
    ai_memory_backup --> SqliteOnlineBackup
    DecayEngine --> WikiSourceOfTruth
    SqliteOnlineBackup --> WikiSourceOfTruth
```

For operational runbooks, backup scripts, and migration instructions, see [Lifecycle Ops & Migrations](#8.4).

Sources: [`docs/deploy.md:140-150`]()

---

## Release & CI/CD

The project utilizes automated workflows for testing, packaging, and publishing:
*   **CI Validation**: GitHub Actions workflows like `nix.yml` validate formatting, run unit and integration suites, and enforce deny policies for dependencies and licenses.
*   **Cross-Compilation & Publishing**: Release pipelines compile multi-architecture binaries (`x86_64`, `aarch64`), publish container images, and sync PKGBUILD definitions to the Arch User Repository (AUR).
*   **Reproducible Builds**: The repository includes a `flake.nix` configuration ensuring hermetic builds via Nix [`flake.nix:1-120`]().

For details on release automation, workflows, and contribution guidelines, see [CI/CD and Release Process](#8.3).

Sources: [`flake.nix:1-120`](), [`packaging/aur/PKGBUILD:1-81`]()

---

