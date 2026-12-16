# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [bindings/c/Cargo.toml](bindings/c/Cargo.toml)
- [crates/nono-cli/Cargo.toml](crates/nono-cli/Cargo.toml)
- [crates/nono-cli/README.md](crates/nono-cli/README.md)
- [crates/nono-proxy/Cargo.toml](crates/nono-proxy/Cargo.toml)
- [crates/nono/Cargo.toml](crates/nono/Cargo.toml)
- [crates/nono/README.md](crates/nono/README.md)
- [docs/cli/internals/application.mdx](docs/cli/internals/application.mdx)
- [docs/cli/internals/overview.mdx](docs/cli/internals/overview.mdx)

</details>



This page provides a high-level introduction to `nono`: what it is, why it exists, its key capabilities, and how its major components fit together. `nono` is a capability-based sandboxing system designed to run untrusted AI agents with OS-enforced isolation [[README.md:44-45](), [crates/nono/Cargo.toml:10-12]()].

This is a parent page. For detailed guides, see the child pages:
- [Getting Started](#1.1) — Installation, quickstart, and basic usage.
- [Architecture Overview](#1.2) — Workspace structure, library vs. CLI boundary, and trust models.
- [Project Governance and NEPs](#1.3) — Contribution workflows, security policy, and enhancement proposals.

## System Components

The project is organized as a Rust workspace containing three primary crates and a set of FFI bindings [crates/nono-cli/Cargo.toml:44-45]().

| Component | Crate / Path | Role |
| :--- | :--- | :--- |
| **Core Library** | `crates/nono` | Pure sandbox primitives, `CapabilitySet` logic, and platform backends [crates/nono/Cargo.toml:2-10]() |
| **CLI** | `crates/nono-cli` | User interface, `profile` management, and session orchestration [crates/nono-cli/Cargo.toml:2-10]() |
| **Proxy** | `crates/nono-proxy` | L7 network filtering and secure credential injection [crates/nono-proxy/Cargo.toml:10-12]() |
| **FFI Bindings** | `bindings/c` | C-compatible interface (`nono-ffi`) for integration with other languages [bindings/c/Cargo.toml:1-15]() |

Sources: [crates/nono-cli/Cargo.toml:44-45](), [crates/nono/Cargo.toml:2-10](), [crates/nono-proxy/Cargo.toml:10-12](), [bindings/c/Cargo.toml:1-15]()

### Logical Architecture

The following diagrams bridge natural language intent to concrete code entities within the workspace.

User Intent to Code Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["\"nono run --profile nolabs-ai/opencode\""]
    end

    subgraph "CodeEntitySpace_CLI"
        B["nono_cli::main"]
        C["Profile"]
        D["SandboxArgs"]
    end

    subgraph "CodeEntitySpace_Core"
        E["CapabilitySet"]
        F["LandlockBackend"]
        G["Seatbelt"]
    end

    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
    E --> F
    E --> G
```
Sources: [crates/nono-cli/Cargo.toml:29-31](), [crates/nono/Cargo.toml:10-12]()

Network and Tool Brokering Entity Mapping
```mermaid
graph TD
    subgraph "NetworkSpace"
        H["ProxyServer"]
        I["EndpointRule"]
        J["CredentialStore"]
    end

    subgraph "ToolSpace"
        K["tool_sandbox"]
        L["CommandPoliciesConfig"]
    end

    H --> I
    H --> J
    K --> L
```
Sources: [crates/nono-proxy/Cargo.toml:10-12](), [README.md:103-117]()

## Key Capabilities

*   **Zero-Latency Sandboxing**: Applies restrictions directly to process trees via kernel APIs without containers or VMs [README.md:44-45]().
*   **Credential Injection**: Keeps API keys out of the sandbox by having `nono-proxy` inject credentials dynamically [README.md:105-107](), [crates/nono-proxy/Cargo.toml:16-18]().
*   **L7 Network Filtering**: Fine-grained endpoint and domain policies to prevent data exfiltration [crates/nono-proxy/Cargo.toml:10-12]().
*   **Tool Sandboxing**: Isolates delegated tools (e.g., `git`, `gh`) into separate command sandboxes with dedicated policies [README.md:103-117]().
*   **Atomic Rollbacks and Audit**: Tamper-evident logging via Merkle structures and snapshot restoration [CHANGELOG.md:70-71]().

Sources: [README.md:44-117](), [crates/nono-proxy/Cargo.toml:10-18](), [CHANGELOG.md:70-71]()

## Component Interaction

Process Execution Flow
```mermaid
sequenceDiagram
    participant U as User
    participant S as nono_cli
    participant P as nono_proxy
    participant C as SandboxedChild

    U->>S: "nono run --profile agent-x"
    S->>S: "Load Profile & resolve groups"
    S->>P: "Start ProxyServer"
    S->>S: "fork()"
    S->>C: "apply CapabilitySet"
    C->>C: "restrict_self / sandbox_init"
    C->>P: "API Request"
    P->>P: "Inject Credential"
    P->>C: "Return Response"
```
Sources: [crates/nono-cli/Cargo.toml:44-45](), [crates/nono-proxy/Cargo.toml:10-12]()

## Child Sections

- [Getting Started](#1.1) — Installation, first-run quickstart, and basic usage patterns.
- [Architecture Overview](#1.2) — Workspace crates, supervisor/child trust model, and component interactions.
- [Project Governance and NEPs](#1.3) — Contribution workflows, security policy, and NEP processes.

Sources: [README.md:60-95](), [docs/cli/internals/overview.mdx:1-119]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/migration.rs](crates/nono-cli/src/migration.rs)
- [crates/nono-cli/src/package_status.rs](crates/nono-cli/src/package_status.rs)
- [crates/nono-cli/src/terminal_approval.rs](crates/nono-cli/src/terminal_approval.rs)
- [crates/nono-cli/src/terminal_prompt.rs](crates/nono-cli/src/terminal_prompt.rs)
- [docs/cli/clients/claude.mdx](docs/cli/clients/claude.mdx)
- [docs/cli/clients/codex.mdx](docs/cli/clients/codex.mdx)
- [docs/cli/clients/openclaw.mdx](docs/cli/clients/openclaw.mdx)
- [docs/cli/clients/opencode.mdx](docs/cli/clients/opencode.mdx)
- [docs/cli/clients/quickstart.mdx](docs/cli/clients/quickstart.mdx)
- [docs/cli/features/supervisor.mdx](docs/cli/features/supervisor.mdx)
- [docs/cli/getting_started/installation.mdx](docs/cli/getting_started/installation.mdx)
- [docs/cli/getting_started/quickstart.mdx](docs/cli/getting_started/quickstart.mdx)
- [docs/cli/usage/examples.mdx](docs/cli/usage/examples.mdx)
- [docs/cli/usage/troubleshooting.mdx](docs/cli/usage/troubleshooting.mdx)
- [docs/docs.json](docs/docs.json)

</details>



## Purpose and Scope

This page serves as the technical guide for installing, configuring, and executing AI coding agents and general processes under the `nono` sandbox engine. It details platform compatibility across Linux, macOS, and WSL2, package manager distributions, first-run quickstart patterns, package migration logic, supervisor-child process interaction, terminal approval hooks, and diagnostic introspection via `nono why`.

**Sources:** [docs/cli/getting_started/installation.mdx:1-110](), [docs/cli/getting_started/quickstart.mdx:1-170]()

---

## Installation and Supported Platforms

`nono` is distributed as a single binary (`nono-cli`) and leverages native kernel isolation primitives to enforce zero-latency sandbox boundaries.

### Platform Support Matrix

| Platform | Mechanism | Status |
|----------|-----------|--------|
| Linux (kernel 5.13+) | Landlock LSM | Supported [docs/cli/getting_started/installation.mdx:101]() |
| macOS | Seatbelt (`sandbox_init`) | Supported [docs/cli/getting_started/installation.mdx:102]() |
| Windows (WSL2) | Landlock LSM (via WSL2 kernel) | Supported [docs/cli/getting_started/installation.mdx:103-108]() |
| Windows (native) | — | Not supported [docs/cli/getting_started/installation.mdx:104]() |

### Package Manager Distributions

*   **Homebrew (macOS/Linux):** `brew install nono` [docs/cli/getting_started/installation.mdx:9]()
*   **Arch Linux (AUR):** `yay -S nono-ai-bin` (tracks official GitHub releases with SHA256 verification) [docs/cli/getting_started/installation.mdx:76-80]()
*   **Nix:** Available in `nixpkgs` as `pkgs.nono` or via `nix shell nixpkgs#nono` [docs/cli/getting_started/installation.mdx:58-69]()
*   **Debian/Ubuntu:** Official `.deb` packages via GitHub Releases [docs/cli/getting_started/installation.mdx:17-23]()
*   **Fedora (COPR):** Available via `always-further/nono` COPR repository [docs/cli/getting_started/installation.mdx:29-34]()
*   **Cargo:** `cargo install nono-cli` [crates/nono-cli/README.md:16]()

**Sources:** [docs/cli/getting_started/installation.mdx:6-110](), [crates/nono-cli/README.md:13-17]()

---

## Quickstart and Basic Usage Patterns

The primary command interface is `nono run`. By default, `nono` enforces a least-privilege model where sensitive paths (such as `~/.ssh`, `~/.aws`, and shell config files) are blocked, requiring explicit capability grants [docs/cli/getting_started/quickstart.mdx:6-16]().

### Basic Execution Patterns

```bash
# Grant read-write access to current directory only
nono run --allow . -- <COMMAND> [ARGS...]

# Separate read and write permissions for strict isolation
nono run --read ./src --write ./output -- cargo build

# Start an interactive sandboxed shell
nono shell --allow .
```
[docs/cli/getting_started/quickstart.mdx:10-77](), [crates/nono-cli/README.md:30-52]()

### Network Configuration

Network access is enabled by default. Use `--block-net` to disable outbound connections, or apply granular endpoint policies:
*   `--block-net`: Disables all outbound network traffic [docs/cli/getting_started/quickstart.mdx:41]()
*   `--network-profile <name>`: Applies named host filtering rules [docs/cli/getting_started/quickstart.mdx:47-51]()
*   `--allow-domain <domain>`: Permits specific upstream domains through the local proxy [docs/cli/getting_started/quickstart.mdx:53-54]()
*   `--open-port <port>`: Allows localhost IPC between sandboxed components (e.g., local MCP servers) [docs/cli/getting_started/quickstart.mdx:56-57]()

**Sources:** [docs/cli/getting_started/quickstart.mdx:1-60]()

---

## Profile Resolution and Auto-Migration

When invoking `nono run --profile <name>`, if the profile is not found locally, `nono` triggers an auto-migration check implemented in `crates/nono-cli/src/migration.rs` [crates/nono-cli/src/migration.rs:1-12]().

### Natural Language Space to Code Entity Space: Profile Migration Workflow

```mermaid
graph TD
    A["User Command: nono run --profile claude"] --> B["migration::check_and_run(profile_name: &str)"]
    B --> C{{"official_pack_for(profile_name)"}}
    C -->|Found in OFFICIAL_PACKS| D["OfficialPack::as_provider() -> ProfileProvider"]
    C -->|Not found| E["fetch_providers(profile_name) -> RegistryClient"]
    D --> F["confirm_pull(profile_name, &chosen)"]
    E --> F
    F -->|User Confirmed or NONO_AUTO_MIGRATE=1| G["package_cmd::run_pull(&chosen.pack_ref())"]
    G --> H["finalize_profile pipeline"]
    H --> I["Apply Kernel Sandbox (Landlock/Seatbelt)"]
```
**Sources:** [crates/nono-cli/src/migration.rs:43-157](), [docs/cli/getting_started/quickstart.mdx:47-64]()

---

## Runtime Architecture and Supervisor Model

`nono` operates on a supervisor-child trust model. The parent process remains unsandboxed to supervise the child, record audit logs, handle capability elevation requests, and manage proxy sessions.

### Natural Language Space to Code Entity Space: Supervisor IPC and Approval Architecture

```mermaid
graph LR
    subgraph "Sandboxed Child Process"
        A["Target Agent (claude/opencode)"] -->|Syscall / Open Request| B["Seccomp Notify / LSM Filter"]
    end

    subgraph "Unsandboxed Supervisor Process"
        B -->|IPC Request| C["TerminalApproval::request_approval(&self, request: &ApprovalRequest)"]
        C -->|Check TTY Availability| D["terminal_prompt::consent_prompt_available()"]
        D -->|Read Controlling TTY| E["terminal_prompt::read_consent_line(&str)"]
        E -->|Sanitize Input| F["sanitize_for_terminal(&str)"]
        F -->|Prompt Result| G["ApprovalDecision::Granted / Denied"]
    end

    G -->|Inject FD via SECCOMP_IOCTL_NOTIF_ADDFD| A
```
**Sources:** [crates/nono-cli/src/terminal_approval.rs:7-124](), [docs/cli/features/supervisor.mdx:6-57]()

---

## Diagnostic Introspection (`nono why`)

The `nono why` diagnostic subcommand inspects whether a filesystem path, network operation, kernel scope, or tool invocation is allowed or denied under the active profile and flags [docs/cli/getting_started/quickstart.mdx:79-82]().

*   **External Policy Check:** `nono why --path ~/.ssh/id_rsa --op read` [docs/cli/getting_started/quickstart.mdx:85]()
*   **Sandbox Capability Check:** `nono why --path ./src --op write --allow .` [docs/cli/getting_started/quickstart.mdx:88-90]()
*   **Programmatic JSON Output:** `nono why --json --path ~/.aws --op read` [docs/cli/getting_started/quickstart.mdx:92-94]()
*   **Self-Query (Inside Sandbox):** `nono run --allow-cwd -- nono why --self --path /var --op write --json` [docs/cli/getting_started/quickstart.mdx:100-102]()

### Stale File Grants (Linux)
On Linux, file-level grants bind to the target file's *inode* at sandbox initialization rather than its path string. If a file is replaced atomically (via write-temp-then-rename used by editors and config managers), subsequent accesses fail with `EACCES`. `nono why` detects this condition (`stale_file_grant`) by comparing startup inodes with current inodes [docs/cli/usage/troubleshooting.mdx:69-82]().

**Sources:** [docs/cli/getting_started/quickstart.mdx:79-116](), [docs/cli/usage/troubleshooting.mdx:69-82]()

---

## Agent Integrations and Client Ecosystem

`nono` provides pre-bundled registry packs and profiles for popular AI coding assistants:

*   **Claude Code:** `nono run --profile nolabs-ai/claude -- claude` [docs/cli/clients/claude.mdx:16-20]()
*   **Codex:** `nono run --profile nolabs-ai/codex -- codex --sandbox danger-full-access --ask-for-approval on-request` [docs/cli/clients/codex.mdx:30-34]()
*   **OpenCode:** `nono run --profile nolabs-ai/opencode -- opencode` [docs/cli/clients/opencode.mdx:18-22]()
*   **OpenClaw:** `nono run --profile nolabs-ai/openclaw -- openclaw` [docs/cli/clients/openclaw.mdx:8-12]()

**Sources:** [docs/cli/getting_started/quickstart.mdx:34-37](), [docs/cli/clients/claude.mdx:1-55](), [docs/cli/clients/codex.mdx:1-79](), [docs/cli/clients/opencode.mdx:1-33](), [docs/cli/clients/openclaw.mdx:1-27]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [bindings/c/Cargo.toml](bindings/c/Cargo.toml)
- [crates/nono-cli/Cargo.toml](crates/nono-cli/Cargo.toml)
- [crates/nono-cli/src/tool-sandbox/dynamic_providers.rs](crates/nono-cli/src/tool-sandbox/dynamic_providers.rs)
- [crates/nono-cli/src/trust_keystore.rs](crates/nono-cli/src/trust_keystore.rs)
- [crates/nono-cli/src/url_open.rs](crates/nono-cli/src/url_open.rs)
- [crates/nono-proxy/Cargo.toml](crates/nono-proxy/Cargo.toml)
- [crates/nono/Cargo.toml](crates/nono/Cargo.toml)
- [crates/nono/README.md](crates/nono/README.md)
- [crates/nono/src/broker_path.rs](crates/nono/src/broker_path.rs)
- [crates/nono/src/keystore.rs](crates/nono/src/keystore.rs)
- [crates/nono/src/lib.rs](crates/nono/src/lib.rs)
- [docs/cli/internals/application.mdx](docs/cli/internals/application.mdx)
- [docs/cli/internals/overview.mdx](docs/cli/internals/overview.mdx)

</details>



This page describes the structural design and component boundaries of the `nono` ecosystem. The system is architected as a multi-crate Rust workspace that separates low-level OS sandboxing primitives from high-level security policy, CLI orchestration, and network mediation.

## Workspace Structure

The codebase is organized into three primary crates and an FFI binding layer, each fulfilling a specific architectural role.

| Crate | Path | Responsibility |
|-------|------|----------------|
| `nono` | [crates/nono/Cargo.toml:1-13]() | **Core Library**: Platform-specific sandbox backends (Landlock/Seatbelt), capability models, and audit primitives [crates/nono/src/lib.r:1-10](). |
| `nono-cli` | [crates/nono-cli/Cargo.toml:1-32]() | **CLI Binary**: Policy resolution, profile management, session orchestration, and user interaction [crates/nono-cli/src/main.rs:1-10](). |
| `nono-proxy` | [crates/nono-proxy/Cargo.toml:1-12]() | **Network Proxy**: L7 filtering, TLS interception, and credential injection [crates/nono-proxy/Cargo.toml:10-12](). |
| `nono-ffi` | [bindings/c/Cargo.toml:1-15]() | **C FFI**: Exposes core library primitives to non-Rust consumers via `cdylib` and `staticlib` [bindings/c/Cargo.toml:13-15](). |

Sources: [Cargo.lock:1-5](), [crates/nono/Cargo.toml:2-13](), [crates/nono-cli/Cargo.toml:2-32](), [crates/nono-proxy/Cargo.toml:2-12](), [bindings/c/Cargo.toml:1-15]()

## Library-vs-CLI Boundary

A core design principle of `nono` is that the library (`nono`) is a **policy-free sandbox primitive**. It provides the enforcement mechanisms without embedding security profiles or restrictions. All security policies (e.g., blocking `~/.ssh`, protecting sensitive paths) are enforced via user-supplied profiles and orchestration logic within `nono-cli`.

### Responsibility Matrix

| Component | In `nono` (Library) | In `nono-cli` (CLI) |
|-----------|----------------------|----------------------|
| **Capabilities** | `CapabilitySet`, `FsCapability`, `UnixSocketCapability` [crates/nono/src/lib.rs:73-77]() | Profile merging, variable expansion, and group resolution. |
| **Execution** | `Sandbox::apply_auto` [crates/nono/src/lib.rs:100]() | `ExecStrategy` selection (Direct vs Supervised) and PTY proxy. |
| **State** | `SandboxState` [crates/nono/src/lib.rs:106]() | Session lifecycle management and state persistence. |
| **Keystore** | `load_secret_by_ref` [crates/nono/src/keystore.rs:10-21]() | URI parsing for `keystore://` and `file://` [crates/nono-cli/src/trust_keystore.rs:47-76](). |

Sources: [crates/nono/src/lib.rs:1-114](), [crates/nono-cli/src/trust_keystore.rs:26-40](), [docs/cli/internals/application.mdx:51-66]()

## Supervisor/Child Trust Model

`nono` establishes a strict trust hierarchy where the sandboxed child process is untrusted, while the supervisor and kernel enforce security boundaries.

### Trust Domains

1. **Kernel Space**: Fully trusted. Enforces Landlock (Linux) or Seatbelt (macOS) kernel primitives [crates/nono/src/lib.rs:42-46]().
2. **Supervisor (Parent)**: Trusted. The `nono-cli` process that mediates `ApprovalRequest` and `CapabilityRequest` via `SupervisorSocket` [crates/nono/src/lib.rs:107-110]().
3. **Sandboxed Child**: Untrusted. Executes target commands under kernel enforcement [docs/cli/internals/overview.mdx:107-113]().

### Component Interaction Diagram

```mermaid
graph TD
    subgraph TrustedDomain["Trusted Domain (Parent Process)"]
        CLI["nono_cli::main"]
        Proxy["nono_proxy::ProxyServer"]
        Keystore["nono::keystore::load_secret_by_ref"]
        Supervisor["nono::supervisor::SupervisorSocket"]
    end

    subgraph UntrustedDomain["Untrusted Domain (Child Process)"]
        Child["SandboxedAgentExec"]
    end

    subgraph KernelSpace["Kernel Space"]
        Enforcement["LandlockSeatbeltEnforcement"]
    end

    CLI -->|"Sandbox::apply_auto"| Child
    Child -->|"Syscalls"| Enforcement
    Enforcement -->|"EACCES"| Child
    Child -.->|"CredentialRequest"| Supervisor
    Supervisor -->|"FetchSecret"| Keystore
    Child -.->|"HTTPS"| Proxy
    Proxy -->|"InjectCredentials"| Internet["ExternalAPI"]

    style Child stroke-dasharray: 5 5
```

Sources: [crates/nono/src/lib.rs:15-40](), [crates/nono/src/keystore.rs:10-20](), [crates/nono/src/supervisor.rs:1-10](), [docs/cli/internals/overview.mdx:51-66]()

## Data Flow: Execution & Sandboxing

Command execution transitions through preparation, enforcement, and proxied execution phases.

### 1. Preparation & Capability Resolution
The CLI resolves a `CapabilitySet` [crates/nono/src/lib.rs:73-77]() from configuration profiles, canonicalizing paths via `try_canonicalize` [crates/nono/src/lib.rs:94]() to prevent symlink bypasses [docs/cli/internals/overview.mdx:25-33]().

### 2. Sandbox Application
The `Sandbox::apply_auto` [crates/nono/src/lib.rs:100]() method enforces rules. This operation is **irreversible** [crates/nono/src/lib.rs:34]().

### 3. Network Interception
Network traffic is routed through `nono-proxy`, filtering endpoints via `HostFilter` [crates/nono/src/lib.rs:93]() prior to upstream resolution.

### 4. Credential Injection
Secrets are loaded via backends (`op://`, `bw://`, `keystore://`) [crates/nono/src/keystore.rs:10-18]() and wrapped in `Zeroizing<String>` [crates/nono/src/keystore.rs:31]().

### Execution Data Flow Diagram

```mermaid
sequenceDiagram
    participant U as "nono_cli"
    participant K as "nono::keystore"
    participant S as "nono::sandbox::Sandbox"
    participant C as "ChildProcess"
    participant P as "nono_proxy::ProxyServer"

    U->>K: "load_secret_by_ref"
    K-->>U: "Zeroizing<String>"
    U->>S: "Sandbox::apply_auto"
    Note over S: "Kernel restricts process (Irreversible)"
    U->>C: "execvp"
    C->>P: "HTTPS Request"
    P->>P: "HostFilter Match & Inject Credentials"
    P->>Internet: "Authenticated Request"
```

Sources: [crates/nono/src/lib.rs:15-100](), [crates/nono/src/keystore.rs:10-35](), [crates/nono/src/net_filter.rs:1-10](), [docs/cli/internals/overview.mdx:99-105]()

## Key Implementation Entities

| Entity | Location | Role |
|--------|----------|------|
| `CapabilitySet` | [crates/nono/src/lib.rs:73-77]() | Primary container for filesystem, network, and IPC permissions. |
| `Sandbox` | [crates/nono/src/lib.rs:100]() | Entry point for platform-specific sandbox enforcement. |
| `LoadedSecret` | [crates/nono/src/keystore.rs:118-124]() | Container for a secret value and target environment variable. |
| `SupervisorSocket` | [crates/nono/src/lib.rs:107-110]() | IPC mechanism for sandboxed children to request privileged operations. |
| `ScrubPolicy` | [crates/nono/src/lib.rs:101-105]() | Redaction engine for sanitizing logs and diagnostics. |

Sources: [crates/nono/src/lib.rs:69-110](), [crates/nono/src/keystore.rs:118-125](), [crates/nono/src/supervisor.rs:1-10]()

---

# Page: Project Governance and NEPs

# Project Governance and NEPs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [MAINTAINERS.md](MAINTAINERS.md)
- [SECURITY.md](SECURITY.md)
- [docs/maintainers/releasing.md](docs/maintainers/releasing.md)
- [neps/0000-nep-process.md](neps/0000-nep-process.md)
- [neps/0003-keychain-authorisation-to-cli.md](neps/0003-keychain-authorisation-to-cli.md)
- [neps/0004-opt-in-linux-namespace-isolation.md](neps/0004-opt-in-linux-namespace-isolation.md)
- [neps/0005-windows-enforcement-backend.md](neps/0005-windows-enforcement-backend.md)
- [neps/NEP-template.md](neps/NEP-template.md)
- [neps/README.md](neps/README.md)
- [scripts/prepare-release.sh](scripts/prepare-release.sh)

</details>



## Purpose and Scope

This page defines the project governance structure, contribution workflows, security reporting policies, and the nono Enhancement Proposal (NEP) process for `nono`. It governs how changes—particularly those affecting security boundaries, platform enforcement backends, and public APIs—are proposed, reviewed, approved, and implemented across the codebase.

Sources: `GOVERNANCE.md` [GOVERNANCE.md:1-1](), `neps/README.md:1-16` [neps/README.md:1-16]()

---

## Project Governance and Maintainer Council

Project governance is managed by the Maintainer Council, which serves as the single source of truth for architectural and security decisions. The council is defined in `MAINTAINERS.md`:

- **Luke Hinds** (@lukehinds, Nolabs) [MAINTAINERS.md:10-10]()
- **Aleksy Siek** (@SequeI, Nolabs) [MAINTAINERS.md:11-11]()
- **Conor Gannon** (@connrg, Nolabs) [MAINTAINERS.md:12-12]()
- **Sal Kimmich** (Solutions Architect, onboarding contact) [MAINTAINERS.md:14-17]()

Changes to the maintainer council require explicit agreement from all current maintainers [MAINTAINERS.md:19-23](). Day-to-day decisions, issue triage, and PR reviews are coordinated through repository maintainers and automated checks.

Sources: `MAINTAINERS.md:1-24` [MAINTAINERS.md:1-23]()

---

## Contribution Workflow and Security Policy

### Contribution Guidelines
All external contributions and agent-proposed work must reference an existing GitHub issue before code is submitted [CONTRIBUTING.md:12-16](). Maintainers may perform routine, maintainer-directed changes without a tracking issue, but this exception does not bypass Developer Certificate of Origin (DCO) sign-off, security reviews, or NEP requirements [CONTRIBUTING.md:18-20]().

Before writing code, contributors must read `AGENTS.md` [CONTRIBUTING.md:38-42](). Key mandatory engineering constraints include:
- **Error Handling**: Use `NonoError` and `Result`. Production code must not contain `.unwrap()` or `.expect()` [AGENTS.md:42-44](), [CONTRIBUTING.md:47-49]().
- **Path Validation**: Use `Path::starts_with()` for path component comparisons rather than string prefix matching to prevent path spoofing vulnerabilities [CONTRIBUTING.md:51-54]().
- **Unsafe Blocks**: Restricted strictly to FFI boundaries, with each block accompanied by a `// SAFETY:` comment [AGENTS.md:43-44](), [CONTRIBUTING.md:56-58]().
- **Local Validation**: Before opening a PR, run `make ci` to execute Clippy (`-D warnings -D clippy::unwrap_used`), format checks, unit/integration tests, and dependency audits [CONTRIBUTING.md:94-102]().

Sources: `CONTRIBUTING.md:1-207` [CONTRIBUTING.md:1-207](), `AGENTS.md:1-83` [AGENTS.md:1-82](), `.github/pull_request_template.md:1-45` [.github/pull_request_template.md:1-44]()

### Security Policy and Vulnerability Reporting
Vulnerability management adheres to strict responsible disclosure guidelines outlined in `SECURITY.md`:
- **No Public Disclosure**: Never open public GitHub issues or discuss security vulnerabilities in public channels [SECURITY.md:5-9]().
- **Private Reporting**: Report vulnerabilities privately via GitHub Security Advisories (`https://github.com/nolabs-ai/nono/security/advisories/new`) [SECURITY.md:10-12]().
- **Threat Model**: `nono` is a kernel-enforced capability sandbox sharing the host kernel (`Landlock` on Linux, `Seatbelt` on macOS) [SECURITY.md:26-27](). A sandbox escape occurs when a process exceeds its effective policy [SECURITY.md:28-29](). Fail-secure behavior is mandatory: configuration or enforcement failures must deny access rather than failing open [AGENTS.md:21-24]().

Sources: `SECURITY.md:1-79` [SECURITY.md:1-78]()

```mermaid
graph TD
    A["ContributorSubmitPR"] --> B["GitHubActionsCI"]
    B --> C["make_ci"]
    C --> D["clippy_lints"]
    C --> E["fmt_check"]
    C --> F["cargo_test"]
    C --> G["dependency_audit"]
    D --> H{{"Passed?"}}
    E --> H
    F --> H
    G --> H
    H -- "Yes" --> I["MaintainerReview"]
    H -- "No" --> J["FailPR"]
    I --> K["MergeToMain"]

    subgraph "Code Entity Space"
    C
    D
    E
    F
    G
    end

    subgraph "Natural Language Space"
    A
    B
    H
    I
    J
    K
    end
```
*Figure 1: Contribution verification pipeline mapping natural language PR submission workflows to code-level validation checks.*

Sources: `CONTRIBUTING.md:88-103` [CONTRIBUTING.md:88-103](), `AGENTS.md:51-52` [AGENTS.md:51-52]()

---

## The NEP Process

Changes that are too consequential for a standard PR description require a **nono Enhancement Proposal (NEP)** stored under `neps/` [neps/README.md:1-7](). 

### When a NEP Is Required
A NEP is mandatory for:
- Major new features (e.g., new capability types, sandboxing primitives, or filesystem rollback subsystems) [neps/README.md:17-20]()
- Breaking changes to profile formats, CLI flags, or public library APIs [neps/README.md:21-22]()
- Removing or deprecating existing capabilities, profile fields, or public APIs [neps/README.md:23-24]()
- Modifying policy resolution or the group resolver's behavior [neps/README.md:25-25]()
- Altering the boundary between the `crates/nono` library and `crates/nono-cli` [neps/README.md:26-28]()

### NEP Lifecycle States
NEPs transition through specific lifecycle statuses defined in `neps/README.md`:

| Status | Meaning |
|---|---|
| `draft` | Under active authoring, not yet ready for a decision [neps/README.md:61-61]() |
| `proposed` | Complete, awaiting maintainer decision [neps/README.md:62-62]() |
| `accepted` | Approved; implementation may proceed [neps/README.md:63-63]() |
| `rejected` | Declined; kept for history, not implemented [neps/README.md:64-64]() |
| `implemented` | Accepted and shipped [neps/README.md:65-65]() |
| `superseded` | Replaced by a later NEP [neps/README.md:66-66]() |

Sources: `neps/README.md:1-76` [neps/README.md:1-76]()

```mermaid
graph TD
    A["DraftNEP"] --> B["OpenPR"]
    B --> C["StatusProposed"]
    C --> D{{"MaintainerReview"}}
    D -- "Approved" --> E["StatusAccepted"]
    D -- "Declined" --> F["StatusRejected"]
    E --> G["ImplementationPR"]
    G --> H["StatusImplemented"]
    E --> I["SupersededByNewNEP"]
    I --> J["StatusSuperseded"]

    subgraph "Code Entity Space"
    B
    G
    end

    subgraph "Natural Language Space"
    A
    C
    D
    E
    F
    H
    I
    J
    end
```
*Figure 2: NEP lifecycle and review state machine linking document authoring states to implementation PR workflows.*

Sources: `neps/README.md:33-67` [neps/README.md:33-67]()

---

## NEP Case Studies and Architectural Proposals

NEPs serve as the design records for major subsystem evolutions. Three notable examples illustrate how NEPs drive structural changes across the codebase:

### NEP-0003: Move macOS Keychain Authorisation to `nono-cli`
- **Status**: `accepted` [neps/0003-keychain-authorisation-to-cli.md:6-6]()
- **Summary**: Moved keychain access authorization out of the `crates/nono` library and into `nono-cli`, requiring an explicit `filesystem.bypass_protection` entry when a deny group covers the keychain [neps/0003-keychain-authorisation-to-cli.md:13-18]().
- **Implementation Impact**: Deleted `has_explicit_keychain_db_access` from the library, making `crates/nono` policy-free while centralizing EffectiveDenyPolicy evaluation in `nono-cli::policy` [neps/0003-keychain-authorisation-to-cli.md:63-71]().

Sources: `neps/0003-keychain-authorisation-to-cli.md:1-141` [neps/0003-keychain-authorisation-to-cli.md:1-141]()

### NEP-0004: Opt-in Linux Namespace Isolation
- **Status**: `draft` [neps/0004-opt-in-linux-namespace-isolation.md:6-6]()
- **Summary**: Proposes an opt-in, permanently default-off Linux isolation layer running sandboxed workloads inside unprivileged user and network namespaces (with `ipc` and `uts` as riders), layered above Landlock and seccomp [neps/0004-opt-in-linux-namespace-isolation.md:15-18]().
- **Architectural Goal**: Structurally removes local IPC escape classes (abstract AF_UNIX sockets, netlink, direct IP) rather than relying solely on syscall-by-syscall mediation [neps/0004-opt-in-linux-namespace-isolation.md:16-21]().

Sources: `neps/0004-opt-in-linux-namespace-isolation.md:1-141` [neps/0004-opt-in-linux-namespace-isolation.md:1-141]()

### NEP-0005: Windows Enforcement Backend
- **Status**: `draft` [neps/0005-windows-enforcement-backend.md:6-6]()
- **Summary**: Proposes a third OS enforcement backend for Windows, establishing a network-first backend built on the Windows Filtering Platform (WFP) feeding `crates/nono-proxy` [neps/0005-windows-enforcement-backend.md:15-20]().
- **Security Model**: Requires a one-time elevated install for persistent WFP filters and service accounts, while keeping every subsequent runtime execution strictly unprivileged and failing secure if the install is absent [neps/0005-windows-enforcement-backend.md:20-26]().

Sources: `neps/0005-windows-enforcement-backend.md:1-137` [neps/0005-windows-enforcement-backend.md:1-137]()

---

# Page: Core Sandbox Engine

# Core Sandbox Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/capability_ext.rs](crates/nono-cli/src/capability_ext.rs)
- [crates/nono-cli/src/output.rs](crates/nono-cli/src/output.rs)
- [crates/nono-cli/src/tool-sandbox/dynamic_providers.rs](crates/nono-cli/src/tool-sandbox/dynamic_providers.rs)
- [crates/nono-cli/src/trust_keystore.rs](crates/nono-cli/src/trust_keystore.rs)
- [crates/nono-cli/src/url_open.rs](crates/nono-cli/src/url_open.rs)
- [crates/nono/src/broker_path.rs](crates/nono/src/broker_path.rs)
- [crates/nono/src/capability.rs](crates/nono/src/capability.rs)
- [crates/nono/src/keystore.rs](crates/nono/src/keystore.rs)
- [crates/nono/src/lib.rs](crates/nono/src/lib.rs)
- [crates/nono/src/sandbox/macos.rs](crates/nono/src/sandbox/macos.rs)

</details>



The `nono` core library (`crates/nono`) is the central engine responsible for defining, validating, and enforcing the sandbox lifecycle. It provides a platform-agnostic capability model that is then translated into OS-specific primitives: Landlock and Seccomp on Linux, and Seatbelt on macOS [crates/nono/src/lib.rs:1-4]().

For detailed child topics, refer to the following guides:
- **[Capability Model](#2.1)** — Deep dive into `CapabilitySet`, `FsCapability`, `UnixSocketCapability`, `AccessMode`, and `CapabilitySource`.
- **[Linux Sandbox Backend (Landlock + Seccomp)](#2.2)** — Covers Landlock ABI versions, seccomp-notify loops, and AF_UNIX mediation.
- **[macOS Sandbox Backend (Seatbelt)](#2.3)** — Covers Seatbelt profile generation and sandbox extensions.
- **[Redaction and Output Hygiene](#2.4)** — Explains `ScrubPolicy`, diagnostic codes, and formatters.
- **[Supervisor IPC and URL Open Brokering](#2.5)** — Covers socket protocols, URL brokering, and PTY proxies.

---

## Capability Model

The sandbox is built around a "default-deny" capability model. Access must be explicitly granted through a `CapabilitySet` [crates/nono/src/lib.rs:18-26](). Capabilities are granular and categorized by resource type:

*   **Filesystem (`FsCapability`)**: Grants access to specific paths with an `AccessMode` (`Read`, `Write`, or `ReadWrite`), tracking its `CapabilitySource` [crates/nono/src/capability.rs:51-93](), [crates/nono/src/capability.rs:121-134]().
*   **Unix Sockets (`UnixSocketCapability`)**: Mediates `AF_UNIX` socket operations, distinguishing between `Connect` and `ConnectBind` modes [crates/nono/src/capability.rs:73-77]().
*   **Network (`NetworkMode`)**: Controls network access modes [crates/nono/src/lib.rs:73-77]().
*   **Resource Limits (`ResourceLimits`)**: Enforces hard caps on memory usage and process counts [crates/nono/src/lib.rs:95-95]().

### Capability Construction Pipeline

The following diagram illustrates how user intent (manifests/CLI) is transformed into the internal `CapabilitySet` structures.

**Intent to Capability Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        UI_FLAGS["--allow /tmp"]
        UI_PROF["Manifest: filesystem.grants"]
        UI_SOCK["--allow-unix-socket /var/run/docker.sock"]
    end

    subgraph "Code Entity Space (crates/nono)"
        direction LR
        CAP_SET["CapabilitySet"]
        FS_CAP["FsCapability"]
        UNIX_CAP["UnixSocketCapability"]
        
        UI_FLAGS -->|"FsCapability::new_dir()"| FS_CAP
        UI_PROF -->|"CapabilitySet::new()"| CAP_SET
        UI_SOCK -->|"UnixSocketCapability::new_file()"| UNIX_CAP
        
        FS_CAP -->|"caps.add_fs()"| CAP_SET
        UNIX_CAP -->|"caps.add_unix_socket()"| CAP_SET
    end

    subgraph "Platform Enforcement"
        CAP_SET -->|"Sandbox::apply_auto()"| BACKEND["Linux/macOS Backend"]
    end
```
**Sources:** [crates/nono/src/capability.rs:157-181](), [crates/nono/src/lib.rs:18-36]()

For a deep dive into deduplication, path validation, and protected paths, see **[Capability Model](#2.1)**.

---

## Sandbox Application Lifecycle

The sandbox lifecycle is designed to be irreversible. Once a process enters the sandbox, it cannot elevate its privileges or escape the restricted environment.

| Phase | Entity | Description |
| :--- | :--- | :--- |
| **Preparation** | `CapabilitySet` | Collects all `FsCapability`, `NetworkMode`, and `UnixSocketCapability` objects [crates/nono/src/capability.rs:121-122](). |
| **Validation** | `validate()` | Performs semantic checks on capability configurations [crates/nono/src/error.rs:1-15](). |
| **Activation** | `Sandbox::apply_auto` | Dispatches to the platform-specific implementation [crates/nono/src/lib.rs:34-36](). |
| **Supervision** | `SupervisorListener` | Handles process monitoring and brokered IPC requests [crates/nono/src/supervisor.rs:1-110](). |

**Sources:** [crates/nono/src/error.rs:1-15](), [crates/nono/src/lib.rs:34-36](), [crates/nono/src/supervisor.rs:1-110]()

---

## Platform Backends

`nono` abstracts the complexities of different OS sandboxing technologies into a unified interface [crates/nono/src/lib.rs:1-4]().

### Linux Sandbox Backend
On Linux, `nono` uses **Landlock LSM** for filesystem isolation and **Seccomp** (via `seccomp-notify`) for mediating network calls and `AF_UNIX` sockets [crates/nono/src/lib.rs:44-44](). For details, see **[Linux Sandbox Backend (Landlock + Seccomp)](#2.2)**.

### macOS Sandbox Backend
On macOS, `nono` leverages **Seatbelt** to generate S-expression rules and supports **Sandbox Extensions** (`extension_issue_file` / `extension_consume`) for runtime capability expansion [crates/nono/src/lib.rs:45-45](), [crates/nono/src/sandbox/macos.rs:34-40](). For details, see **[macOS Sandbox Backend (Seatbelt)](#2.3)**.

**Backend Dispatch Logic**
```mermaid
graph TD
    subgraph "Platform Agnostic"
        S_AUTO["Sandbox::apply_auto"]
    end

    subgraph "Platform Specific (crates/nono/src/sandbox/)"
        direction TB
        
        S_AUTO -->|cfg(target_os = 'linux')| LINUX["linux.rs"]
        S_AUTO -->|cfg(target_os = 'macos')| MACOS["macos.rs"]
        
        LINUX -->|"detect_abi()"| LANDLOCK["Landlock LSM"]
        LINUX -->|"install_seccomp_notify()"| SECCOMP["Seccomp Notify"]
        MACOS -->|"sandbox_init()"| SEATBELT["Seatbelt (XNU)"]
    end

    subgraph "Kernel Primitives"
        LANDLOCK -->|"sys_landlock_create_ruleset"| K_LL["Landlock LSM"]
        SECCOMP -->|"SECCOMP_RET_USER_NOTIF"| K_SC["User Notification"]
        SEATBELT -->|"sandbox_extension_consume"| K_EXT["Kernel Extensions"]
    end
```
**Sources:** [crates/nono/src/sandbox/macos.rs:24-43](), [crates/nono/src/lib.rs:97-100]()

---

## Redaction and Output Hygiene

A core responsibility of the engine is ensuring that sensitive data does not leak into logs or audit trails.

*   **Redaction**: The `ScrubPolicy` system identifies and replaces sensitive values in environment variables and headers [crates/nono/src/scrub.rs:1-105]().
*   **Audit Logging**: The `audit` module tracks all capability grants and violations [crates/nono/src/audit.rs:1-20]().
*   **Diagnostics**: Diagnostic codes and remediation details are structured via the `diagnostic` module [crates/nono/src/diagnostic.rs:1-83]().

For details, see **[Redaction and Output Hygiene](#2.4)**.

**Sources:** [crates/nono/src/audit.rs:1-20](), [crates/nono/src/diagnostic.rs:1-83](), [crates/nono/src/scrub.rs:1-105]()

---

## Supervisor IPC and URL Open Brokering

When sandboxed child processes need to perform privileged actions (such as opening authorized URLs or acquiring temporary secrets), they communicate with the host-side supervisor through secure IPC mechanisms [crates/nono/src/supervisor.rs:1-110]().

For details, see **[Supervisor IPC and URL Open Brokering](#2.5)**.

**Sources:** [crates/nono/src/supervisor.rs:1-110]()

---

# Page: Capability Model

# Capability Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/capability_ext.rs](crates/nono-cli/src/capability_ext.rs)
- [crates/nono-cli/src/output.rs](crates/nono-cli/src/output.rs)
- [crates/nono-cli/src/protected_paths.rs](crates/nono-cli/src/protected_paths.rs)
- [crates/nono-cli/tests/symlink_hop_run.rs](crates/nono-cli/tests/symlink_hop_run.rs)
- [crates/nono-cli/tests/symlink_hop_run_linux.rs](crates/nono-cli/tests/symlink_hop_run_linux.rs)
- [crates/nono/build.rs](crates/nono/build.rs)
- [crates/nono/schema/capability-manifest.schema.json](crates/nono/schema/capability-manifest.schema.json)
- [crates/nono/src/capability.rs](crates/nono/src/capability.rs)
- [crates/nono/src/manifest.rs](crates/nono/src/manifest.rs)
- [crates/nono/src/manifest_convert.rs](crates/nono/src/manifest_convert.rs)
- [crates/nono/src/path.rs](crates/nono/src/path.rs)
- [crates/nono/src/query.rs](crates/nono/src/query.rs)
- [crates/nono/src/sandbox/macos.rs](crates/nono/src/sandbox/macos.rs)
- [crates/nono/tests/capability_manifest_schema.rs](crates/nono/tests/capability_manifest_schema.rs)
- [crates/nono/tests/manifest_types.rs](crates/nono/tests/manifest_types.rs)
- [docs/cli/internals/capability-manifest.mdx](docs/cli/internals/capability-manifest.mdx)
- [scripts/lint-docs.sh](scripts/lint-docs.sh)

</details>



The **Capability Model** is the core abstraction in `nono` for defining and enforcing security boundaries. It transitions from high-level user intent (CLI flags, JSON profiles, and policy manifests) into a concrete, deduplicated, and validated `CapabilitySet` that platform-specific backends (Landlock or Seatbelt) can ingest.

## Data Flow: From Intent to Enforcement

The process of building capabilities follows a strict pipeline to ensure that permissions are canonicalized, validated against protected system paths, and deduplicated before being applied to a process.

### Capability Pipeline Diagram
The following diagram bridges natural language configuration and user intent to the code entities in `nono-cli` and `nono`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CLIArguments(--allow,--read)"]
        B["ProfileJSON(grants,network)"]
        C["PolicyGroups(policy.json)"]
        M["CapabilityManifest(JSON)"]
    end

    subgraph "CodeEntitySpace"
        D["SandboxArgs"]
        E["Profile"]
        F["finalize_profile()"]
        MA["CapabilityManifest"]
        G["CapabilitySet"]
        H["FsCapability"]
        I["UnixSocketCapability"]
        J["validate_requested_file()"]
    end

    subgraph "PlatformEnforcement"
        K["Linux: Landlock + Seccomp"]
        L["macOS: Seatbelt (S-expressions)"]
    end

    A --> D
    B --> E
    C --> F
    M --> MA
    D --> G
    E --> F
    F --> G
    MA -- "TryFrom" --> G
    G --> H
    G --> I
    G --> J
    J -- "ValidationPassed" --> K
    J -- "ValidationPassed" --> L
```
Sources: [crates/nono-cli/src/capability_ext.rs:6-13](), [crates/nono-cli/src/profile.rs:8-8](), [crates/nono/src/capability.rs:242-260](), [crates/nono/src/manifest_convert.rs:21-24](), [crates/nono-cli/src/capability_ext.rs:167-167]()

## Core Data Structures

### CapabilitySet
The `CapabilitySet` is the primary container for all resolved permissions, acting as the structural contract between the user configuration and the sandbox engine [crates/nono/src/capability.rs:242-260]().
*   **Filesystem**: Maintained via a collection of `FsCapability` entries [crates/nono/src/capability.rs:244-245]().
*   **Unix Sockets**: Maintained via `UnixSocketCapability` objects [crates/nono/src/capability.rs:246-247]().
*   **Network**: Represented by a `NetworkMode` governing proxy, blocked, or unrestricted traffic [crates/nono/src/capability.rs:248-249]().
*   **Resource Limits**: Ceilings for memory and process counts handled via `ResourceLimits` [crates/nono/src/capability.rs:258-259]().

Sources: [crates/nono/src/capability.rs:242-260](), [crates/nono/src/manifest_convert.rs:27-138]()

### FsCapability and CapabilitySource
`FsCapability` describes a permission granted to a filesystem path:
*   `original`: The raw path provided by the user or profile [crates/nono/src/capability.rs:124-124]().
*   `resolved`: The absolute canonicalized path [crates/nono/src/capability.rs:125-125]().
*   `access`: The `AccessMode` (`Read`, `Write`, or `ReadWrite`) [crates/nono/src/capability.rs:85-93]().
*   `is_file`: A boolean indicating if the target is a single file rather than a recursive directory [crates/nono/src/capability.rs:129-130]().
*   `source`: A `CapabilitySource` variant (`User`, `Profile`, `Group(String)`, or `System`) utilized for diagnostics and deduplication priorities [crates/nono/src/capability.rs:52-62]().

Sources: [crates/nono/src/capability.rs:52-62](), [crates/nono/src/capability.rs:85-93](), [crates/nono/src/capability.rs:121-134]()

### UnixSocketCapability
`UnixSocketCapability` mediates AF_UNIX communication sockets independently from general filesystem nodes:
*   `mode`: `UnixSocketMode::Connect` or `UnixSocketMode::ConnectBind`.
*   `scope`: `SocketScope::File`, `SocketScope::DirChildren`, or `SocketScope::DirSubtree`.

Sources: [crates/nono/src/capability.rs:186-225]()

## Path Resolution and Canonicalization

`nono` uses a hybrid resolution strategy to resolve paths that may not yet exist or contain complex symlink layers.

### Path Resolution Flow
```mermaid
graph TD
    subgraph "PathResolution"
        P["InputPath"]
        C1["std::fs::canonicalize()"]
        C2["try_canonicalize_ancestor_walk()"]
        R["ResolvedPathBuf"]
    end

    P --> C1
    C1 -- "Success" --> R
    C1 -- "PathNotFound/Error" --> C2
    C2 --> R
```
Sources: [crates/nono/src/path.rs:16-21](), [crates/nono/src/capability.rs:157-172]()

1.  **Direct Canonicalization**: `FsCapability::new_dir` and `new_file` attempt `path.canonicalize()` first to atomically resolve symlinks and check existence [crates/nono/src/capability.rs:157-171]().
2.  **Ancestor Walk Fallback**: When an intermediate or leaf component does not exist yet, `try_canonicalize_ancestor_walk` finds the deepest existing ancestor, canonicalizes it, and appends remaining components [crates/nono/src/path.rs:26-50]().
3.  **Symlink Hops**: `collect_symlink_hops` traces intermediate symlink targets so that explicit sandbox grants cover traversal points [crates/nono/src/path.rs:59-64]().

Sources: [crates/nono/src/capability.rs:157-185](), [crates/nono/src/path.rs:16-64]()

## Validation and Protection Logic

Before capability sets are applied, they are evaluated against internal state paths via `ProtectedRoots` (such as `~/.nono` and `$XDG_STATE_HOME/nono`) [crates/nono-cli/src/protected_paths.rs:9-26]().

### Overlap Rules
| Platform | Inside Protected Root | Parent of Protected Root |
| :--- | :--- | :--- |
| **Linux** | Hard Error [crates/nono-cli/src/protected_paths.rs:89-96]() | Hard Error [crates/nono-cli/src/protected_paths.rs:100-107]() |
| **macOS** | Hard Error [crates/nono-cli/src/protected_paths.rs:89-96]() | Allowed (Seatbelt supports deny-within-allow via platform rules) [crates/nono-cli/src/protected_paths.rs:100-107]() |

Sources: [crates/nono-cli/src/protected_paths.rs:34-45](), [crates/nono-cli/src/protected_paths.rs:74-111]()

## Building Capabilities from CLI and Profiles

The `nono-cli` layer bridges CLI flags and profile definitions into core structures via expansion routines [crates/nono-cli/src/capability_ext.rs:1-12]().
*   **Group Resolution**: Named policy groups are expanded through `policy::resolve_groups` to populate platform-specific or required capability grants [crates/nono-cli/src/policy.rs:40-48]().
*   **Unix Socket Sugar**: `add_cli_unix_socket_caps` registers the `UnixSocketCapability` while automatically coupling an implied read/write filesystem grant [crates/nono-cli/src/capability_ext.rs:130-164]().

Sources: [crates/nono-cli/src/capability_ext.rs:1-12](), [crates/nono-cli/src/capability_ext.rs:130-164]()

## Resource Enforcement and Port Limits

*   **Port Range Deduplication**: `merge_port_ranges` coalesces adjacent and overlapping TCP ranges [crates/nono/src/capability.rs:23-44](). On macOS, rule counts are clamped to `MACOS_PORT_RANGE_LIMIT` (16,384) to prevent kernel initialization crashes [crates/nono/src/capability.rs:11-16]().
*   **Resource Limits**: `ResourceLimits` tracks ceilings on memory consumption and maximum subprocesses, which are enforced by the supervisor process [crates/nono/src/resource.rs:7-12]().

Sources: [crates/nono/src/capability.rs:11-44](), [crates/nono/src/manifest_convert.rs:97-112]()

## Capability Manifest Schema

Portability across environments is facilitated by JSON-schema-backed capability manifests (`crates/nono/schema/capability-manifest.schema.json`) [crates/nono/schema/capability-manifest.schema.json:1-8](). These manifests define unresolved paths and configuration items that compile into a `CapabilitySet` via `TryFrom<&CapabilityManifest>` [crates/nono/src/manifest_convert.rs:21-24]().

Sources: [crates/nono/schema/capability-manifest.schema.json:1-45](), [crates/nono/src/manifest_convert.rs:21-24]()

---

# Page: Linux Sandbox Backend (Landlock + Seccomp)

# Linux Sandbox Backend (Landlock + Seccomp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-pr.yml](.github/workflows/release-pr.yml)
- [crates/nono-cli/src/exec_strategy.rs](crates/nono-cli/src/exec_strategy.rs)
- [crates/nono-cli/src/exec_strategy/clone_files.rs](crates/nono-cli/src/exec_strategy/clone_files.rs)
- [crates/nono-cli/src/exec_strategy/clone_files/tests.rs](crates/nono-cli/src/exec_strategy/clone_files/tests.rs)
- [crates/nono-cli/src/exec_strategy/supervisor_linux.rs](crates/nono-cli/src/exec_strategy/supervisor_linux.rs)
- [crates/nono-cli/src/lineage_cgroup.rs](crates/nono-cli/src/lineage_cgroup.rs)
- [crates/nono-cli/src/setup.rs](crates/nono-cli/src/setup.rs)
- [crates/nono/src/sandbox/linux.rs](crates/nono/src/sandbox/linux.rs)
- [crates/nono/src/sandbox/mod.rs](crates/nono/src/sandbox/mod.rs)
- [docs/cli/internals/landlock.mdx](docs/cli/internals/landlock.mdx)
- [docs/cli/internals/wsl2-feature-matrix.mdx](docs/cli/internals/wsl2-feature-matrix.mdx)
- [docs/cli/internals/wsl2.mdx](docs/cli/internals/wsl2.mdx)
- [tests/integration/test_wsl2.sh](tests/integration/test_wsl2.sh)

</details>



The Linux backend provides a multi-layered enforcement strategy that combines the **Landlock LSM** for filesystem and network "floors" with a **Seccomp-Notify** supervisor loop for dynamic capability expansion, fine-grained mediation, and command lineage attribution.

## Purpose and Scope

This page covers the technical implementation of nono's Linux enforcement architecture. It details Landlock ABI versioning, the seccomp user-notification loop, file descriptor injection, AF_UNIX socket mediation, cgroup v2 lineage tracking, 9P filesystem and WSL2 compatibility caveats, and learn-mode tracing.

Sources: [crates/nono/src/sandbox/linux.rs:1-11](), [crates/nono-cli/src/exec_strategy/supervisor_linux.rs:1-11](), [crates/nono-cli/src/lineage_cgroup.rs:1-13]()

---

## Architecture Overview and Trust Domains

The Linux enforcement layer operates on a fail-closed principle where the kernel enforces a static baseline, and any access beyond that baseline is trapped and mediated by a trusted supervisor process.

### Trust Domains
1. **Kernel Space**: Enforces Landlock ruleset restrictions and delivers Seccomp notifications via `SECCOMP_RET_USER_NOTIF`.
2. **Supervisor (Parent)**: An unsandboxed process managing the `seccomp-notify` file descriptor, performing FD injection, validating liveness, and evaluating approval backends [crates/nono-cli/src/exec_strategy/supervisor_linux.rs:3-11]().
3. **Sandboxed Child**: The untrusted agent process running under kernel restrictions [crates/nono-cli/src/exec_strategy/supervisor_linux.rs:3-5]().

### Natural Language to Code Entity Space: Execution Flow
This diagram maps conceptual sandbox operations to their concrete codebase entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Request"] --> B["Sandbox Init"]
        B --> C["System Call Trap"]
        C --> D["Policy Decision"]
    end

    subgraph "Code Entity Space"
        direction TB
        B1["Sandbox::apply_auto()"] --> B2["linux::detect_abi()"]
        B2 --> B3["linux::apply_landlock()"]
        B3 --> B4["linux::install_seccomp_notify()"]
        
        C1["recv_notif()"] --> C2["read_notif_path()"]
        C2 --> C3["resolve_notif_path()"]
        
        D1["handle_seccomp_notification()"] --> D2["ApprovalBackend"]
        D2 --> D3["inject_fd()"]
        D2 --> D4["deny_notif()"]
    end

    B -- "triggers" --> B1
    C -- "implemented by" --> C1
    D -- "orchestrated by" --> D1
```
Sources: [crates/nono/src/sandbox/mod.rs:104-106](), [crates/nono/src/sandbox/mod.rs:90-91](), [crates/nono/src/sandbox/mod.rs:123-125](), [crates/nono/src/sandbox/mod.rs:32-43](), [crates/nono-cli/src/exec_strategy/supervisor_linux.rs:184-186]()

---

## Landlock Enforcement (The Floor)

Landlock provides the static security floor. Once applied, restrictions are permanent and cannot be expanded by the child task.

### ABI Versioning and Features
nono probes the kernel to determine the highest supported Landlock ABI version [crates/nono/src/sandbox/linux.rs:177-186](). Features are enabled progressively:

| ABI Version | Minimum Kernel | Key Capabilities | Implementation Context |
| :--- | :--- | :--- | :--- |
| **V1** | 5.13+ | Basic filesystem access control | `LANDLOCK_RULE_PATH_BENEATH` [crates/nono/src/sandbox/linux.rs:18-18]() |
| **V2** | 5.19+ | File rename across directories (`Refer`) | Handled via `RulesetAttr` [crates/nono/src/sandbox/linux.rs:23-27]() |
| **V3** | 6.2+ | File truncation control (`Truncate`) | Handled via `RulesetAttr` [crates/nono/src/sandbox/linux.rs:23-27]() |
| **V4** | 6.7+ | TCP network `bind` and `connect` filtering | `LANDLOCK_RULE_NET_PORT` [crates/nono/src/sandbox/linux.rs:19-19]() |
| **V5** | 6.10+ | Device `ioctl` filtering | Syscall probe [crates/nono/src/sandbox/mod.rs:90-91]() |
| **V6** | 6.12+ | Signal and abstract UNIX socket scoping | `RawLandlockRulesetAttr.scoped` [crates/nono/src/sandbox/linux.rs:26-26]() |

### Prepared Landlock Sandbox
The `PreparedLandlockSandbox` struct allows for allocation-free application in a raw-cloned child [crates/nono/src/sandbox/linux.rs:128-135](). It uses `apply_raw()` to create the ruleset, add pre-opened file descriptors and port rules, and restrict the task using direct syscalls (`SYS_landlock_create_ruleset`, `SYS_landlock_add_rule`, `SYS_landlock_restrict_self`) [crates/nono/src/sandbox/linux.rs:144-213]().

Sources: [crates/nono/src/sandbox/linux.rs:1-213](), [crates/nono-cli/src/setup.rs:177-203](), [docs/cli/internals/landlock.mdx:40-80]()

---

## Seccomp-Notify Supervisor Loop & FD Injection

For operations Landlock cannot mediate or for dynamic on-demand access, nono deploys a `SECCOMP_RET_USER_NOTIF` filter monitored by an out-of-process supervisor.

### Notification Lifecycle
1. **Receive**: The supervisor blocks on `recv_notif()` awaiting trapped system calls (e.g., `openat`) [crates/nono/src/sandbox/mod.rs:39-39]().
2. **Path Resolution**: The supervisor reads the path from child memory via `/proc/PID/mem` and resolves relative paths using `resolve_notif_path` [crates/nono/src/sandbox/mod.rs:40-40](), [crates/nono-cli/src/exec_strategy/supervisor_linux.rs:162-162]().
3. **TOCTOU Protection**: Notification ID validation (`notif_id_valid`) establishes liveness, but security authorization relies entirely on the supervisor opening the path itself using `open_path_for_access()` [crates/nono-cli/src/exec_strategy/supervisor_linux.rs:3-11]().
4. **FD Injection**: If approved, the supervisor injects the resulting file descriptor into the child task using `inject_fd()` [crates/nono/src/sandbox/mod.rs:36-36]().

### Code Entity Space: Seccomp Mediation Components
This diagram associates supervisor subroutines with their implementation units.

```mermaid
graph LR
    subgraph "Supervisor Loop"
        SL["handle_seccomp_notification"]
    end

    subgraph "Memory & Path Utils"
        RP["read_notif_path"]
        RS["resolve_notif_path"]
        RT["read_tgid"]
    end

    subgraph "Kernel Interface"
        INJ["inject_fd"]
        CONT["continue_notif"]
        DENY["deny_notif"]
    end

    SL --> RP
    RP --> RS
    SL --> RT
    SL --> INJ
    SL --> CONT
    SL --> DENY
```
Sources: [crates/nono-cli/src/exec_strategy/supervisor_linux.rs:184-200](), [crates/nono-cli/src/exec_strategy/supervisor_linux.rs:98-107](), [crates/nono/src/sandbox/mod.rs:32-43]()

---

## AF_UNIX Mediation and Scoping

Linux IPC mediation is split between pathname socket interception and V6 kernel scoping.

### Pathname Unix Sockets
Pathname sockets can be restricted by setting `linux.af_unix_mediation = "pathname"` [crates/nono-cli/src/setup.rs:205-205](). This causes pathname `connect(2)` and `bind(2)` syscalls to trigger seccomp notifications, requiring explicit `filesystem.unix_socket*` capabilities [crates/nono-cli/src/setup.rs:206-206](). Classification is performed by `classify_af_unix` [crates/nono/src/sandbox/mod.rs:37-37]().

### Abstract Unix Sockets (Landlock V6)
Landlock V6 introduces `Scope::AbstractUnixSocket` [crates/nono/src/sandbox/linux.rs:10-10](), [docs/cli/internals/landlock.mdx:103-108](). When configured via `security.ipc_mode`, the kernel restricts the sandboxed domain from connecting to abstract sockets created outside its boundary [docs/cli/internals/landlock.mdx:117-120]().

Sources: [crates/nono/src/sandbox/linux.rs:8-42](), [docs/cli/internals/landlock.mdx:135-174]()

---

## Cgroup Lineage Attribution

Daemonized command callers (e.g., those using `setsid` followed by a double-fork and reparented to PID 1) break standard parent-PID attribution walks.

### Implementation
nono resolves this via `LineageMarker` in `crates/nono-cli/src/lineage_cgroup.rs`:
- **Self-Attachment**: Each mediated command self-attaches pre-exec to a per-command cgroup directory under `/sys/fs/cgroup/nono.session.<pid>/cmd_<name>` [crates/nono-cli/src/lineage_cgroup.rs:1-13](), [crates/nono-cli/src/lineage_cgroup.rs:130-138]().
- **Fail-Closed Semantics**: If no writable cgroup v2 base is available, lineage attribution disables itself and severed callers are denied [crates/nono-cli/src/lineage_cgroup.rs:1-13](), [crates/nono-cli/src/lineage_cgroup.rs:110-120]().
- **Zero Controllers**: No resource controllers are enabled; membership tracking alone bypasses the `EBUSY` no-internal-process constraint [crates/nono-cli/src/lineage_cgroup.rs:1-13]().

Sources: [crates/nono-cli/src/lineage_cgroup.rs:1-172]()

---

## 9P Filesystem and WSL2 Caveats

Running nono on WSL2 introduces specific platform limitations stemming from the Microsoft kernel and WSL interop architecture.

### WSL2 Feature Matrix Summary
- **Seccomp Conflict**: WSL2's init process (PID 1) claims the sole `wsl2` seccomp-notify listener slot, causing nono supervisor attachment to return `EBUSY` [docs/cli/internals/wsl2-feature-matrix.mdx:78-78]().
- **Proxy Degradation**: Without seccomp-notify, credential proxying cannot be kernel-enforced by default. Workloads require an explicit `wsl2_proxy_policy: "insecure_proxy"` opt-in [docs/cli/internals/wsl2-feature-matrix.mdx:65-78]().
- **Landlock Limitations**: Standard WSL kernels (6.6) provide Landlock ABI V3, lacking native TCP per-port filtering (requires ABI V4 / kernel 6.7+) [docs/cli/internals/wsl2-feature-matrix.mdx:6-7](), [docs/cli/internals/wsl2-feature-matrix.mdx:57-60]().

Sources: [docs/cli/internals/wsl2-feature-matrix.mdx:1-139](), [tests/integration/test_wsl2.sh:1-155]()

---

## Nono Learn Mode (Linux)

Learn mode leverages the supervisor loop to observe runtime denials and dynamically build capability profiles.

### Rate Limiting and Tracing Controls
- **Rate Limiter**: Implements a token-bucket algorithm (default 10 requests/sec with a burst of 5) to prevent compromised workloads from spamming interactive terminal approval prompts [crates/nono-cli/src/exec_strategy/supervisor_linux.rs:36-55]().
- **TGID Resolution**: Uses `read_tgid()` to inspect `/proc/<tid>/status` and retrieve the true thread group ID (`Tgid`), ensuring correct resolution of `/proc/self` symlinks for multi-threaded grandchildren [crates/nono-cli/src/exec_strategy/supervisor_linux.rs:128-146]().
- **Procfs Context**: `ProcfsAccessContext` tracks process and thread PIDs to securely handle thread-local procfs introspection [crates/nono-cli/src/exec_strategy.rs:132-156]().

Sources: [crates/nono-cli/src/exec_strategy/supervisor_linux.rs:34-146](), [crates/nono-cli/src/exec_strategy.rs:132-156]()

---

# Page: macOS Sandbox Backend (Seatbelt)

# macOS Sandbox Backend (Seatbelt)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/capability_ext.rs](crates/nono-cli/src/capability_ext.rs)
- [crates/nono-cli/src/macos_trust.rs](crates/nono-cli/src/macos_trust.rs)
- [crates/nono-cli/src/output.rs](crates/nono-cli/src/output.rs)
- [crates/nono-cli/tests/socket_access_run.rs](crates/nono-cli/tests/socket_access_run.rs)
- [crates/nono-proxy/src/tls_intercept/ca.rs](crates/nono-proxy/src/tls_intercept/ca.rs)
- [crates/nono-proxy/src/tls_intercept/cert_cache.rs](crates/nono-proxy/src/tls_intercept/cert_cache.rs)
- [crates/nono/src/capability.rs](crates/nono/src/capability.rs)
- [crates/nono/src/sandbox/macos.rs](crates/nono/src/sandbox/macos.rs)
- [docs/cli/internals/seatbelt.mdx](docs/cli/internals/seatbelt.mdx)

</details>



This page covers the macOS enforcement layer using Apple's Seatbelt framework (`Sandbox.kext`), detailing profile generation, S-expression rules, symlink pair handling, sandbox extensions (HMAC tokens), IPC/signal isolation, and macOS-specific exceptions like Keychain and mDNSResponder integration.

## Architecture and Lifecycle

The macOS backend operates by generating a Scheme-like S-expression profile at runtime based on the requested `CapabilitySet`. This profile is then compiled and enforced by the kernel via the `sandbox_init` API.

### Execution Flow
1.  **Capability Collection**: `CapabilitySet` is populated from CLI arguments, profiles, and system defaults [crates/nono-cli/src/capability_ext.rs:1-12]().
2.  **Profile Generation**: The backend translates these capabilities into a Seatbelt S-expression string [crates/nono/src/sandbox/macos.rs:252-255]().
3.  **Kernel Application**: The string is passed to the private but stable `sandbox_init` FFI binding [crates/nono/src/sandbox/macos.rs:23-26]().
4.  **Process Lockdown**: Once `sandbox_init` returns 0, the process (and all future children) is permanently restricted.

### Code Entity Space Map: macOS Backend

Title: "macOS Sandbox Implementation Map"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Grant File Access"]
        B["Restrict Network"]
        C["Dynamic Expansion"]
        D["Apply Lockdown"]
    end

    subgraph "Code Entity Space (crates/nono/src/sandbox/macos.rs)"
        A --> E["generate_macos_profile"]
        E --> E1["allow_file_read"]
        
        B --> E
        E --> E2["deny_network"]
        
        C --> F["extension_issue_file"]
        C --> G["extension_consume"]
        
        D --> H["sandbox_init"]
    end

    subgraph "Kernel Space (Seatbelt)"
        H --> I["Sandbox.kext"]
        G --> J["MACF Policy Engine"]
    end
```
Sources: [crates/nono/src/sandbox/macos.rs:23-43](), [crates/nono/src/sandbox/macos.rs:65-108](), [crates/nono/src/sandbox/macos.rs:123-140]()

---

## Seatbelt Profile Generation

The core of the macOS backend is the generation of the S-expression profile. nono follows a "Deny by Default" strategy [docs/cli/internals/seatbelt.mdx:30-32]().

### S-Expression Rules
The generator emits rules using the `(version 1)` syntax [docs/cli/internals/seatbelt.mdx:30](). Key rule mappings include:

| Resource | Seatbelt Rule | Description |
| :--- | :--- | :--- |
| **Read Access** | `(allow file-read*)` | Granted for user paths and system libraries [docs/cli/internals/seatbelt.mdx:49-61](). |
| **Write Access** | `(allow file-write*)` | Granted only when `AccessMode::Write` or `ReadWrite` is specified [crates/nono/src/capability.rs:86-93](). |
| **Metadata** | `(allow file-read-metadata)` | Allowed for parent directories to enable path resolution without exposing content [docs/cli/internals/seatbelt.mdx:64-65](). |
| **Executables** | `(allow file-map-executable)` | Required for `dyld` to load shared libraries [docs/cli/internals/seatbelt.mdx:52](). |
| **Network** | `(allow network*)` | Controlled via `NetworkMode`. If blocked, `(deny network*)` is emitted [docs/cli/internals/seatbelt.mdx:68-72](). |

### Path Resolution and Symlinks
To prevent path resolution failures (e.g., when a program needs to `lstat` parent components), nono collects parent directories and explicitly allows `file-read-metadata` for them [crates/nono/src/sandbox/macos.rs:178-200]().

On macOS, paths like `/tmp` are symlinks to `/private/tmp`. The backend handles these "symlink pairs" by resolving the physical path and granting access to both original and resolved paths [crates/nono/src/sandbox/macos.rs:189-193](). Symlink pairs can also be specified in policy configurations [crates/nono-cli/src/capability_ext.rs:8-12]().

### Port Range Limitations
macOS Seatbelt has a strict limit on the number of individual rules it can handle. Each port in a range becomes an individual rule. nono enforces a `MACOS_PORT_RANGE_LIMIT` of 16,384 (2¹⁴) to prevent `sandbox_init()` from crashing with `SIGILL` [crates/nono/src/capability.rs:11-16](). `merge_port_ranges` collapses overlapping or adjacent ranges into a minimal sorted list [crates/nono/src/capability.rs:23-44]().

Sources: [crates/nono/src/sandbox/macos.rs:178-200](), [crates/nono/src/capability.rs:11-44](), [crates/nono/src/capability.rs:86-93](), [docs/cli/internals/seatbelt.mdx:30-72]()

---

## Sandbox Extensions (HMAC Tokens)

nono supports dynamic capability expansion via macOS Sandbox Extensions. This allows an unsandboxed supervisor to grant access to specific files to an already-sandboxed process.

### Implementation Details
1.  **Issuance**: The supervisor calls `extension_issue_file`, which invokes the kernel FFI `sandbox_extension_issue_file`. This returns an HMAC-SHA256 authenticated token signed by the kernel [crates/nono/src/sandbox/macos.rs:34-85]().
2.  **Consumption**: The sandboxed process calls `extension_consume(token)`. This invokes `sandbox_extension_consume` to expand the sandbox for that process and its future children [crates/nono/src/sandbox/macos.rs:123-140]().
3.  **Security**: Tokens are path-specific and class-specific (e.g., `com.apple.app-sandbox.read` or `com.apple.app-sandbox.read-write`). They cannot be forged by the sandboxed process [crates/nono/src/sandbox/macos.rs:45-56]().

Title: "Sandbox Extension Data Flow"
```mermaid
sequenceDiagram
    participant S as "Supervisor"
    participant K as "Kernel"
    participant C as "Child"

    S->>K: "sandbox_extension_issue_file"
    K-->>S: "HMAC_Token"
    S->>C: "Send_Token_IPC"
    C->>K: "sandbox_extension_consume"
    K-->>C: "Handle_i64"
    Note over C,K: "Expanded_Access"
```
Sources: [crates/nono/src/sandbox/macos.rs:32-43](), [crates/nono/src/sandbox/macos.rs:65-108](), [crates/nono/src/sandbox/macos.rs:123-140]()

---

## Trust Store and Keychain Integration

For network interception, nono integrates with the macOS Keychain to persist its proxy CA. This is critical for tools that rely on the system trust store (e.g., Go binaries using `com.apple.trustd`) [crates/nono-cli/src/macos_trust.rs:1-8]().

### Implementation
*   **Keychain Storage**: The `load_or_generate_proxy_ca` function uses `security-framework` to store CA bundles under the service `nono-proxy-ca` [crates/nono-cli/src/macos_trust.rs:34-42]().
*   **System Trust**: It programmatically adds the certificate to the user trust store using `SecTrustSettingsDomain::kSecTrustSettingsDomainUser`, triggering a system authentication prompt if needed [crates/nono-cli/src/macos_trust.rs:17-20](), [crates/nono-cli/src/macos_trust.rs:128-143]().
*   **Persistence**: The CA material is stored as a generic password bundle containing key and certificate [crates/nono-cli/src/macos_trust.rs:115-119](). `EphemeralCa` handles reconstruction from this persisted material [crates/nono-proxy/src/tls_intercept/ca.rs:75-113]().

Sources: [crates/nono-cli/src/macos_trust.rs:34-143](), [crates/nono-proxy/src/tls_intercept/ca.rs:75-113]()

---

## IPC, Signals, and System Exceptions

The Seatbelt profile includes specific rules to balance isolation with system stability.

### macOS-Specific Exceptions and AF_UNIX
Certain system services require explicit rules to function within a sandbox:
*   **mDNSResponder**: Necessary for DNS resolution [docs/cli/internals/seatbelt.mdx:126-135]().
*   **Unix Sockets**: nono handles AF_UNIX sockets by adding `UnixSocketCapability` entries. These can be file-specific, directory-scoped, or subtree-scoped [crates/nono-cli/src/capability_ext.rs:82-121]().
*   **CLI Sugar**: The CLI automatically registers implied filesystem grants for every requested Unix socket grant to ensure the process can access the socket node on disk [crates/nono-cli/src/capability_ext.rs:130-164]().

Title: "Unix Socket Capability Mapping"
```mermaid
graph LR
    subgraph "CLI Argument Space"
        A["allow_unix_socket"]
        B["allow_unix_socket_bind"]
    end

    subgraph "Logic (capability_ext.rs)"
        A --> C["try_new_unix_socket_file"]
        B --> D["try_new_unix_socket_file_bind"]
        C --> E["add_cli_unix_socket_caps"]
    end

    subgraph "Seatbelt Output"
        E --> F["allow_file_read"]
        E --> G["allow_network_outbound"]
    end
```
Sources: [crates/nono-cli/src/capability_ext.rs:82-121](), [crates/nono-cli/src/capability_ext.rs:130-164](), [docs/cli/internals/seatbelt.mdx:152-169]()

---

# Page: Redaction and Output Hygiene

# Redaction and Output Hygiene

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/diagnostic/formatter.rs](crates/nono-cli/src/diagnostic/formatter.rs)
- [crates/nono-cli/src/tool-sandbox/protocol.rs](crates/nono-cli/src/tool-sandbox/protocol.rs)
- [crates/nono-cli/src/tool-sandbox/shim.rs](crates/nono-cli/src/tool-sandbox/shim.rs)
- [crates/nono-cli/src/tool-sandbox/url_shim.rs](crates/nono-cli/src/tool-sandbox/url_shim.rs)
- [crates/nono-cli/tests/tool_sandbox_shim_env.rs](crates/nono-cli/tests/tool_sandbox_shim_env.rs)
- [crates/nono/src/diagnostic/codes.rs](crates/nono/src/diagnostic/codes.rs)
- [crates/nono/src/diagnostic/records.rs](crates/nono/src/diagnostic/records.rs)
- [crates/nono/src/scrub.rs](crates/nono/src/scrub.rs)

</details>



## Purpose and Scope
This page explains the output hygiene and redaction architecture of `nono`, focusing on how sensitive data is prevented from leaking into logs, audit records, and diagnostic outputs. It covers the `ScrubPolicy` system in `[crates/nono/src/scrub.rs]()`, the structured diagnostic taxonomy and codes in `[crates/nono/src/diagnostic/codes.rs]()` and `[crates/nono/src/diagnostic/records.rs]()`, and the CLI output/diagnostic footer formatter in `[crates/nono-cli/src/diagnostic/formatter.rs]()`.

---

## The ScrubPolicy System

The nono sandbox implements a robust output hygiene system to ensure that sensitive information—such as API keys, tokens, and passwords—is not leaked into persistent logs, audit records, or diagnostic outputs. This system, primarily implemented in `[crates/nono/src/scrub.rs]()`, provides a best-effort safety net by redacting well-known secret-bearing patterns from command-line arguments, environment variables, HTTP headers, and URL query parameters.

Redaction is performed by the trusted supervisor before any data is committed to audit records or session metadata.

### Secure Default Policy
By default, nono applies a `secure_default()` policy `[crates/nono/src/scrub.rs:129-136]()` which includes:

| Category | Description | Examples |
| :--- | :--- | :--- |
| **Flags** | CLI arguments starting with `--` | `--token`, `--api-key`, `--password`, `--secret` `[crates/nono/src/scrub.rs:12-22]()` |
| **Headers** | HTTP header names (case-insensitive) | `authorization`, `cookie`, `x-api-key`, `proxy-authorization` `[crates/nono/src/scrub.rs:24-31]()` |
| **Query Keys** | URL query parameter keys | `access_token`, `secret`, `nonce`, `state`, `client_secret` `[crates/nono/src/scrub.rs:33-45]()` |
| **Env Vars** | Environment variable names | `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GH_TOKEN`, `AWS_SECRET_ACCESS_KEY` `[crates/nono/src/scrub.rs:47-62]()` |

### Implementation Detail: `REDACTED` Literal
When a value is identified as sensitive, it is replaced by the literal string `[REDACTED]` `[crates/nono/src/scrub.rs:10]()`.

### Policy Customization and Diffing
Users can extend or restrict the policy via configuration. Because altering the redaction policy affects the integrity and transparency of audit logs, any deviation from the secure default is tracked via `ScrubPolicyDiff` `[crates/nono/src/scrub.rs:83-106]()`, capturing `added_flags`, `removed_flags`, and corresponding deltas for headers, query keys, and environment variables.

Sources: `[crates/nono/src/scrub.rs:1-189]()`

---

## Diagnostic Record and Code Taxonomy

The core library defines a stable, structured diagnostic taxonomy in `[crates/nono/src/diagnostic/codes.rs]()` and `[crates/nono/src/diagnostic/records.rs]()` that is independent of CLI presentation. This taxonomy supports Rust, C FFI bindings, and JSON audit logging.

### `NonoDiagnosticCode` and Severity
Diagnostics are categorized by stable codes (`NonoDiagnosticCode`) and severity levels (`NonoDiagnosticSeverity`: `info`, `warning`, `error`) `[crates/nono/src/diagnostic/codes.rs:9-38]()`:
- **Sandbox Violations**: `SandboxDeniedPath`, `SandboxDeniedNetwork`, `SandboxDeniedUnixSocket`
- **Execution Failures**: `CommandNotFound`, `CommandFailedLikelySandbox`, `CommandFailedApplication`
- **Credentials & Environment**: `CredentialNotFound`, `CredentialUnavailable`, `CwdAccessRequired`
- **System & Trust**: `UnsupportedPlatformFeature`, `RollbackBudgetExceeded`, `ConfigurationError`, `TrustVerificationFailed`, `IoError`, `Cancelled`, `Other`

### Remediation Actions (`NonoRemediation`)
Structured diagnostics carry optional remediation actions (`NonoRemediation`) that describe how an error can be resolved `[crates/nono/src/diagnostic/codes.rs:41-65]()`:
- `GrantPath { path, access, is_file }` `[crates/nono/src/diagnostic/codes.rs:44-48]()`
- `GrantUnixSocket { path, bind }` `[crates/nono/src/diagnostic/codes.rs:49-52]()`
- `GrantNetwork`, `RunDiscovery`, `CheckPolicy`, `AllowCwd`, `DisableRollback` `[crates/nono/src/diagnostic/codes.rs:53-64]()`

### Denial Records
Detailed records for runtime denials are structured in `[crates/nono/src/diagnostic/records.rs]()`:
- `DenialRecord`: Records path, access mode, and `DenialReason` (`PolicyBlocked`, `InsufficientAccess`, `UserDenied`, `RateLimited`, `BackendError`, `UnixSocketDenied`) `[crates/nono/src/diagnostic/records.rs:9-34]()`.
- `IpcDenialRecord`: Tracks IPC denials with target resource, operation, reason, and structured remediation `[crates/nono/src/diagnostic/records.rs:36-47]()`.
- `UrlDenialRecord`: Records denied URL opens via origin and reason (`OriginNotAllowed`, `LocalhostNotAllowed`) without leaking OAuth tokens from query strings `[crates/nono/src/diagnostic/records.rs:73-91]()`.
- `SandboxViolation`: OS-native violation records recovered from unified logging (e.g., macOS sandboxd) `[crates/nono/src/diagnostic/records.rs:98-104]()`.

Sources: `[crates/nono/src/diagnostic/codes.rs:1-128]()`, `[crates/nono/src/diagnostic/records.rs:1-120]()`

---

## CLI Output and Diagnostic Formatter

While core diagnostics remain policy-free, the CLI product UX layer in `[crates/nono-cli/src/diagnostic/formatter.rs]()` handles terminal formatting, footer rendering, stderr analysis, and flag suggestions.

### Design Principles
- **Unmistakable boundary**: Diagnostics render as a dedicated `nono diagnostic` block to distinguish them from standard program output `[crates/nono-cli/src/diagnostic/formatter.rs:14-15]()`.
- **May vs was**: Phrased cautiously as "may be due to" rather than definitive causation, accounting for unrelated application non-zero exits `[crates/nono-cli/src/diagnostic/formatter.rs:16-17]()`.
- **Actionable**: Suggests precise CLI flags to grant required access (`--allow`, etc.) `[crates/nono-cli/src/diagnostic/formatter.rs:18]()`.
- **Mode-aware**: Adapts guidance between `Standard` and `Supervised` modes `[crates/nono-cli/src/diagnostic/formatter.rs:19]()`.

### Stderr Analysis and Sanitization
The formatter analyzes command error output via `analyze_error_output` `[crates/nono-cli/src/diagnostic/formatter.rs:150-154]()` to extract path hints, protected file references, and network block indicators. It also provides `sanitize_for_diagnostic` to strip ANSI escape sequences and control characters from untrusted program names or paths, preventing terminal injection attacks `[crates/nono-cli/src/diagnostic/formatter.rs:120-146]()`.

Sources: `[crates/nono-cli/src/diagnostic/formatter.rs:1-175]()`

---

## Redaction Flow and Data Transformation

The scrubbing engine processes strings using `scrub_value` `[crates/nono/src/scrub.rs:213-215]()` and `scrub_value_with_policy` `[crates/nono/src/scrub.rs:217-235]()` to handle complex formats such as flag arguments, query parameters, and environment settings.

### Diagram: Redaction Flow from Natural Language Space to Code Entity Space

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[UserCommandOrNetworkTraffic]
    end

    subgraph "CodeEntitySpace"
        B[scrub_value_with_policy]
        C[ScrubPolicy]
        D[REDACTED_Literal]
        E[AuditRecorder]
    end

    A -->|"Raw String (e.g. --token=123)"| B
    C -->|"Sensitivity Rules"| B
    B -->|"Match Found"| D
    D -->|"Redacted Output"| E
    E -->|"audit-events.ndjson"| F[AuditTrail]
```
Sources: `[crates/nono/src/scrub.rs:10-45]`, `[crates/nono/src/scrub.rs:213-235]`

### Diagram: Audit Event Scrubbing Sequence

```mermaid
sequenceDiagram
    participant S as "Supervisor / CLI"
    participant P as "ScrubPolicy"
    participant R as "Audit_System"
    participant F as "audit-events.ndjson"

    S->>R: record_session_started(argv)
    Note over R: R calls scrub_value_with_policy for each arg
    R->>P: is_sensitive_flag(arg)
    P-->>R: true
    R->>R: Replace value with "[REDACTED]"
    R->>F: Write Redacted AuditEvent
```
Sources: `[crates/nono/src/scrub.rs:71-76]`, `[crates/nono/src/scrub.rs:191-206]`, `[crates/nono/src/scrub.rs:217-235]`

---

## Key Functions and Structs

| Entity | Location | Role |
| :--- | :--- | :--- |
| `ScrubPolicy` | `[crates/nono/src/scrub.rs:71]()` | Holds sensitive keys for flags, headers, query params, and env vars. |
| `ScrubPolicyDiff` | `[crates/nono/src/scrub.rs:83]()` | Represents delta between a custom policy and secure default. |
| `scrub_value` | `[crates/nono/src/scrub.rs:213]()` | Entry point for scrubbing strings using secure default. |
| `NonoDiagnosticCode` | `[crates/nono/src/diagnostic/codes.rs:18]()` | Stable diagnostic error and warning codes. |
| `NonoRemediation` | `[crates/nono/src/diagnostic/codes.rs:41]()` | Structured remediation actions for diagnostics. |
| `DenialRecord` | `[crates/nono/src/diagnostic/records.rs:27]()` | Record of denied path access with reason. |
| `analyze_error_output` | `[crates/nono-cli/src/diagnostic/formatter.rs:150]()` | Extracts path and error hints from stderr output. |

Sources: `[crates/nono/src/scrub.rs:71-261]()`, `[crates/nono/src/diagnostic/codes.rs:1-128]()`, `[crates/nono-cli/src/diagnostic/formatter.rs:1-175]()`

---

# Page: Supervisor IPC and URL Open Brokering

# Supervisor IPC and URL Open Brokering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/app_runtime.rs](crates/nono-cli/src/app_runtime.rs)
- [crates/nono-cli/src/cli_bootstrap.rs](crates/nono-cli/src/cli_bootstrap.rs)
- [crates/nono-cli/src/connect_client.rs](crates/nono-cli/src/connect_client.rs)
- [crates/nono-cli/src/hook_runtime.rs](crates/nono-cli/src/hook_runtime.rs)
- [crates/nono-cli/src/open_url_runtime.rs](crates/nono-cli/src/open_url_runtime.rs)
- [crates/nono-cli/src/pty_proxy.rs](crates/nono-cli/src/pty_proxy.rs)
- [crates/nono-cli/src/remote_run.rs](crates/nono-cli/src/remote_run.rs)
- [crates/nono-cli/src/startup_runtime.rs](crates/nono-cli/src/startup_runtime.rs)
- [crates/nono-cli/src/tool-sandbox/token_broker.rs](crates/nono-cli/src/tool-sandbox/token_broker.rs)
- [crates/nono-cli/tests/url_open_integration.rs](crates/nono-cli/tests/url_open_integration.rs)
- [crates/nono-proxy/src/token.rs](crates/nono-proxy/src/token.rs)
- [crates/nono/src/supervisor/mod.rs](crates/nono/src/supervisor/mod.rs)
- [crates/nono/src/supervisor/socket.rs](crates/nono/src/supervisor/socket.rs)
- [crates/nono/src/supervisor/types.rs](crates/nono/src/supervisor/types.rs)
- [docs/protocols/remote-attach-v1.md](docs/protocols/remote-attach-v1.md)

</details>



This page details the inter-process communication (IPC) mechanisms used by `nono`'s supervisor process to mediate privileged actions for sandboxed child processes. It covers the Unix socket protocol, the types of messages exchanged, the URL open brokering system, the PTY proxy for session management, and session hooks. These components are crucial for enabling sandboxed applications to request and receive elevated privileges or interact with the host system in a controlled manner.

## Supervisor IPC Protocol

The `nono` supervisor and its sandboxed children communicate via Unix domain sockets. This IPC channel allows children to request capabilities or actions that they are not permitted to perform directly due to sandbox restrictions. The supervisor, running with higher privileges, evaluates these requests and, if approved, performs the action on behalf of the child.

### Socket Protocol and Framing

The communication protocol is built on length-prefixed JSON messages. Each message consists of a 4-byte `u32` (big-endian) indicating the payload length, followed by the JSON payload itself. The maximum message size is capped at 64 KiB to prevent memory exhaustion attacks from malicious messages [crates/nono/src/supervisor/socket.rs:23-23]().

```text
[4 bytes: u32 big-endian length][N bytes: JSON payload]
```

File descriptors (FDs) can also be passed between the supervisor and child using `SCM_RIGHTS` ancillary data. This is particularly important when the supervisor grants access to a filesystem path; it opens the file and sends the `OwnedFd` back to the child [crates/nono/src/supervisor/socket.rs:7-8,168-170]().

The `SupervisorSocket` struct [crates/nono/src/supervisor/socket.rs:47-50]() encapsulates the `UnixStream` and provides methods for sending and receiving messages and FDs.

**Key functions:**
*   `SupervisorSocket::pair()`: Creates a connected socket pair for supervisor-child IPC, typically used before `fork` [crates/nono/src/supervisor/socket.rs:59-72]().
*   `SupervisorSocket::bind()`: Binds a supervisor socket to a filesystem path, setting permissions to `0700` (owner only) [crates/nono/src/supervisor/socket.rs:75-101]().
*   `SupervisorSocket::connect()`: Connects to a supervisor socket at a given path [crates/nono/src/supervisor/socket.rs:104-115]().
*   `SupervisorSocket::send_message()` / `recv_message()`: Handles sending `SupervisorMessage` and receiving `SupervisorMessage` [crates/nono/src/supervisor/socket.rs:137-150]().
*   `SupervisorSocket::send_response()` / `recv_response()`: Handles sending `SupervisorResponse` and receiving `SupervisorResponse` [crates/nono/src/supervisor/socket.rs:153-166]().
*   `SupervisorSocket::send_fd()` / `recv_fd()`: Used for passing file descriptors via `SCM_RIGHTS` [crates/nono/src/supervisor/socket.rs:168-181]().

### Peer Authentication

To ensure that only trusted processes communicate, the supervisor performs peer authentication. On Unix-like systems, this involves checking the credentials of the connecting peer using `SO_PEERCRED` (Linux) or `LOCAL_PEERPID` (macOS) [crates/nono/src/supervisor/mod.rs:26-26](). The `check_peer_uid` function [crates/nono/src/supervisor/socket.rs:96-96]() verifies that the connecting process has the expected UID.

### Supervisor Message Types

The `SupervisorMessage` enum [crates/nono/src/supervisor/types.rs:10-10]() defines the types of requests a sandboxed child can send to the supervisor. The `SupervisorResponse` enum [crates/nono/src/supervisor/types.rs:26-26]() defines the corresponding responses from the supervisor.

**SupervisorMessage variants:**
*   `Capability(CapabilityRequest)`: A request for filesystem capability expansion.
*   `OpenUrl(UrlOpenRequest)`: A request to open a URL on the host system.
*   `CommandPolicy(CommandPolicyRequest)`: A request related to command execution policies.
*   `Network(NetworkRequest)`: A request for network access.
*   `Audit(AuditEntry)`: An audit event to be logged by the supervisor.

**SupervisorResponse variants:**
*   `CapabilityApproved { ... }`: Response to a `CapabilityRequest`.
*   `UrlOpened { ... }`: Response to an `OpenUrlRequest`.
*   `CommandPolicyApproved { ... }`: Response to a `CommandPolicyRequest`.
*   `NetworkApproved { ... }`: Response to a `NetworkRequest`.
*   `AuditAck`: Acknowledgment for an `AuditEntry`.

### Supervisor IPC Data Flow

The following diagram illustrates the general data flow for IPC between a sandboxed child and the supervisor.

```mermaid
graph TD
    subgraph "Sandboxed Child Process"
        C[Child Process]
        C -- "SupervisorMessage (e.g., OpenUrl)" --> S_SOCK_C[SupervisorSocket (child end)]
        S_SOCK_C -- "recv_response()" --> C
    end

    subgraph "Supervisor Process"
        S_SOCK_S[SupervisorSocket (supervisor end)]
        S_SOCK_S -- "send_response()" --> S_SOCK_C
        S_SOCK_S -- "recv_message()" --> SUP[Supervisor Logic]
        SUP -- "ApprovalBackend::request_approval()" --> AB[ApprovalBackend]
        AB -- "ApprovalDecision" --> SUP
        SUP -- "send_response()" --> S_SOCK_S
    end

    C -- "Unix Socket" --> S_SOCK_S
```
**Diagram: Supervisor IPC Data Flow**
Sources:
- [crates/nono/src/supervisor/socket.rs:137-166]()
- [crates/nono/src/supervisor/mod.rs:10-11]()
- [crates/nono/src/supervisor/types.rs:10-26]()

## URL Open Brokering

The URL open brokering system allows a sandboxed child process to request that the supervisor open a URL on the host system. This is crucial for scenarios where the sandboxed application needs to interact with external web services (e.g., OAuth flows) but is restricted from directly launching a browser.

### Mechanism

1.  **Child Request**: When a sandboxed application needs to open a URL, it invokes a helper binary, `nono open-url-helper` [crates/nono-cli/src/app_runtime.rs:145-145](). This helper is typically configured as the `BROWSER` environment variable on Linux or via a `PATH` shim on macOS.
2.  **Socket Connection**: The `open-url-helper` reads the supervisor socket path from the `NONO_SUPERVISOR_PATH` environment variable [crates/nono-cli/src/open_url_runtime.rs:17-22]() and connects to the supervisor's Unix domain socket.
3.  **IPC Message**: It then sends an `OpenUrl` message (containing a `UrlOpenRequest`) to the supervisor [crates/nono-cli/src/open_url_runtime.rs:34-34](). The `UrlOpenRequest` includes the URL, a request ID, the child's PID, and the session ID [crates/nono/src/supervisor/types.rs:100-105]().
4.  **Supervisor Approval**: The supervisor receives the `OpenUrl` request. It typically delegates the decision to an `ApprovalBackend` [crates/nono/src/supervisor/mod.rs:40-40](), which might prompt the user for approval or apply a policy.
5.  **Action and Response**: If approved, the supervisor opens the URL using the host's default browser. It then sends a `UrlOpened` response back to the child, indicating success or failure [crates/nono-cli/src/open_url_runtime.rs:36-52]().

### `UrlOpenRequest` Structure

The `UrlOpenRequest` struct [crates/nono/src/supervisor/types.rs:100-105]() contains:
*   `request_id`: A unique identifier for the request.
*   `url`: The URL to be opened.
*   `child_pid`: The PID of the requesting child process.
*   `session_id`: The ID of the `nono` session.

### URL Open Brokering Data Flow

```mermaid
graph TD
    subgraph "Sandboxed Environment"
        A[Sandboxed App] -- "Launches nono open-url-helper" --> B[nono open-url-helper]
        B -- "Reads NONO_SUPERVISOR_PATH" --> C{Environment}
        C -- "Connects to socket" --> D[SupervisorSocket (child)]
        D -- "SupervisorMessage::OpenUrl" --> E[SupervisorSocket (supervisor)]
    end

    subgraph "Supervisor Environment"
        E -- "Receives OpenUrl" --> F[Supervisor Logic]
        F -- "Delegates to ApprovalBackend" --> G[ApprovalBackend]
        G -- "ApprovalDecision" --> F
        F -- "Opens URL (e.g., xdg-open, open)" --> H[Host Browser]
        F -- "SupervisorResponse::UrlOpened" --> E
        E -- "Sends response" --> D
    end

    D -- "Unix Socket" --> E
    B -- "Exits with status" --> A
```
**Diagram: URL Open Brokering Data Flow**
Sources:
- [crates/nono-cli/src/open_url_runtime.rs:12-52]()
- [crates/nono/src/supervisor/types.rs:100-105]()
- [crates/nono/src/supervisor/mod.rs:40-40]()

## PTY Proxy

The PTY proxy, implemented in `crates/nono-cli/src/pty_proxy.rs`, enables detachable sandboxed sessions. The supervisor interposes a pseudo-terminal (PTY) between the real terminal and the sandboxed child process. This allows users to detach from a running session and reattach later from any terminal.

### Architecture

The PTY proxy works as follows:
1.  **PTY Creation**: The supervisor creates a PTY pair (`master` and `slave`) [crates/nono-cli/src/pty_proxy.rs:114-118]().
2.  **Child Connection**: The `slave` side of the PTY becomes the sandboxed child's stdin/stdout/stderr.
3.  **Supervisor Mediation**: The `master` side is held by the supervisor, which proxies I/O between the connected client (either the initial real terminal or an `attach` client) and the PTY master.
4.  **Attach Socket**: A Unix domain socket (`~/.nono/sessions/{id}.sock`) is created, allowing `nono attach` to connect to the running session [crates/nono-cli/src/pty_proxy.rs:13-14]().

```mermaid
graph TD
    RT[Real Terminal] -- "I/O" --> SUP_PTY[Supervisor (PTY Proxy)]
    SUP_PTY -- "I/O" --> PTY_M[PTY Master]
    PTY_M -- "I/O" --> PTY_S[PTY Slave]
    PTY_S -- "stdin/stdout/stderr" --> CHILD[Sandboxed Child]

    SUP_PTY -- "attach socket (~/.nono/sessions/{id}.sock)" --> ATTACH_CLI[nono attach client]
```
**Diagram: PTY Proxy Architecture**
Sources:
- [crates/nono-cli/src/pty_proxy.rs:8-14]()
- [crates/nono-cli/src/pty_proxy.rs:114-118]()

### Detach and Attach Functionality

*   **Detach**: When a user detaches, the supervisor continues to run the child process and maintains the PTY. The `attach` socket remains open for reattachment.
*   **Attach**: A `nono attach` command connects to the session's Unix socket. The supervisor then proxies I/O between the new terminal and the PTY master. Terminal settings (like window size) are synchronized.

The `pty_proxy.rs` module handles complex terminal escape sequences for entering/exiting alternate screens, resetting attributes, and managing cursor visibility to provide a seamless experience during attach/detach operations [crates/nono-cli/src/pty_proxy.rs:53-106]().

## Session Hooks

Session hooks provide a mechanism to execute custom scripts outside the sandbox at specific points in the session lifecycle. These hooks run with host privileges and can be used for setup (`before` hooks) or cleanup (`after` hooks).

### Hook Types and Execution

*   **`before` hooks**: Executed before the sandboxed child process starts. They can export environment variables that will be injected into the sandbox [crates/nono-cli/src/hook_runtime.rs:69-118]().
*   **`after` hooks**: Executed after the sandboxed child process exits. They receive the child's exit code [crates/nono-cli/src/hook_runtime.rs:120-162]().

Hooks are defined in the `profile::SessionHook` struct [crates/nono-cli/src/hook_runtime.rs:69-162]() and can specify a timeout.

### Security Considerations

Since hooks run with host privileges, `nono` implements several security measures [crates/nono-cli/src/hook_runtime.rs:10-23]():
*   **Path Validation**: Script paths are validated to be absolute, canonical, regular files, executable, owned by the current user or root, and not in a world-writable directory [crates/nono-cli/src/hook_runtime.rs:216-217]().
*   **Variable Expansion**: Script paths support variable expansion (`$WORKDIR`, `$HOME`, etc.) [crates/nono-cli/src/hook_runtime.rs:11-14]().
*   **Process Group Isolation**: Hooks are spawned in their own process group using `setpgid` to allow for clean timeout-based killing [crates/nono-cli/src/hook_runtime.rs:197-203]().
*   **Environment Filtering**: Dangerous environment variables are filtered before injection into the hook's environment [crates/nono-cli/src/hook_runtime.rs:106-109]().
*   **`NONO_ENV_FILE`**: `before` hooks export environment variables by writing to a designated file (`NONO_ENV_FILE`), preventing stdout parsing vulnerabilities [crates/nono-cli/src/hook_runtime.rs:185-187]().

### Hook Execution Data Flow

```mermaid
graph TD
    subgraph "Host Environment"
        CLI[nono CLI] -- "execute_before_hook()" --> H_CMD[Command::new(script)]
        H_CMD -- "Spawns Hook Process" --> HP[Hook Process]
        HP -- "Writes env vars to NONO_ENV_FILE" --> EF[NONO_ENV_FILE]
        EF -- "Reads env vars" --> H_CMD
        H_CMD -- "Returns filtered env vars" --> CLI
        CLI -- "Launches Sandboxed Child" --> SC[Sandboxed Child]
        SC -- "Exits with code" --> CLI
        CLI -- "execute_after_hook()" --> H_CMD_A[Command::new(script)]
        H_CMD_A -- "Spawns Hook Process" --> HP_A[Hook Process]
    end
```
**Diagram: Session Hook Execution Data Flow**
Sources:
- [crates/nono-cli/src/hook_runtime.rs:69-162]()
- [crates/nono-cli/src/hook_runtime.rs:185-187]()
- [crates/nono-cli/src/hook_runtime.rs:197-203]()

## Token Broker for Credential Isolation

The `TokenBroker` [crates/nono-cli/src/tool-sandbox/token_broker.rs:83-99]() is a critical component for credential isolation, particularly in the context of command mediation and proxying. It prevents real credential values from being exposed in the sandboxed agent's address space.

### How it Works

1.  **Nonce Generation**: When a credential is to be used by a sandboxed process, the `TokenBroker` replaces its real value with a unique nonce string (e.g., `nono_<64 hex chars>`) [crates/nono-cli/src/tool-sandbox/token_broker.rs:138-139](). The real value is stored securely within the supervisor's memory.
2.  **Capability-Bound Nonces**: Nonces can be associated with a `GrantSet` [crates/nono-cli/src/tool-sandbox/token_broker.rs:44-50](), which specifies which consumers (e.g., `"cmd.<command_name>"`, `"proxy.<route_id>"`) are allowed to redeem the nonce.
3.  **Resolution**:
    *   **Environment Variables**: Immediately before `execve`, the `resolve_env_entry` function replaces nonce environment variable values with their real counterparts.
    *   **L7 Header Injection**: For proxy requests, the `NonceResolver` trait [crates/nono-proxy/src/token.rs:27-69]() allows the proxy to resolve nonces found in request headers, substituting the real credential value before forwarding upstream.
4.  **Redaction**: When output is captured from a sandboxed process, the `scan_and_reissue` function redacts any broker nonce or broker-held value to prevent accidental leakage [crates/nono-cli/src/tool-sandbox/token_broker.rs:9-11]().
5.  **Zeroization**: All stored credential values are zeroed on drop via the `zeroize` crate, enhancing security [crates/nono-cli/src/tool-sandbox/token_broker.rs:29-29]().

### `TokenBroker` Structure

The `TokenBroker` [crates/nono-cli/src/tool-sandbox/token_broker.rs:93-99]() maintains:
*   `map`: A hash map storing nonces (phantom strings) to `(real_value, GrantSet)` pairs.
*   `phantom_names`: A map from phantom to credential name for named credentials.
*   `templates`: A list of `PhantomTemplate`s used to recognize templated phantoms.

### `NonceResolver` Trait

The `NonceResolver` trait [crates/nono-proxy/src/token.rs:27-69]() defines the interface for resolving nonces. The `TokenBroker` implements this trait.
*   `resolve()`: Resolves a bare nonce or templated phantom for a given consumer [crates/nono-proxy/src/token.rs:30-30]().
*   `rewrite_header_value()`: Rewrites a header value by replacing the first resolvable phantom with its real credential [crates/nono-proxy/src/token.rs:46-48]().
*   `contains_phantom()`: Checks if a value contains a phantom that the resolver would try to rewrite [crates/nono-proxy/src/token.rs:66-67]().

Sources:
- [crates/nono/src/supervisor/socket.rs]()
- [crates/nono/src/supervisor/types.rs]()
- [crates/nono/src/supervisor/mod.rs]()
- [crates/nono-cli/src/open_url_runtime.rs]()
- [crates/nono-cli/src/pty_proxy.rs]()
- [crates/nono-cli/src/hook_runtime.rs]()
- [crates/nono-cli/src/tool-sandbox/token_broker.rs]()
- [crates/nono-proxy/src/token.rs]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/cli.rs](crates/nono-cli/src/cli.rs)
- [crates/nono-cli/src/config/mod.rs](crates/nono-cli/src/config/mod.rs)
- [crates/nono-cli/src/main.rs](crates/nono-cli/src/main.rs)
- [docs/cli/features/credential-injection.mdx](docs/cli/features/credential-injection.mdx)
- [docs/cli/usage/flags.mdx](docs/cli/usage/flags.mdx)

</details>



The `nono-cli` binary serves as the primary interface for users and AI agents to interact with the sandbox engine [crates/nono-cli/src/main.rs:1-4](). It translates high-level user intent—expressed through flags, profiles, and subcommands—into low-level capability sets enforced by underlying OS primitives (`Landlock`/`Seccomp` on Linux and `Seatbelt` on macOS).

The CLI is built using `clap` and organizes its functionality into distinct command groups [crates/nono-cli/src/cli.rs:1-104](). The application entry point initializes tracing, themes, and legacy flag normalization before dispatching control to specific runtime modules [crates/nono-cli/src/main.rs:117-158]().

### Intent to Sandbox Flow

The following diagram bridges natural language user intent to the internal code entities responsible for setting up and executing the sandbox.

**User Intent to Sandbox Execution Flow**
```mermaid
graph TD
    User["UserPrompt"] --> CliParser["Cli crates/nono-cli/src/cli.rs"]
    CliParser --> SubCmd["Commands Enum crates/nono-cli/src/cli.rs"]
    
    subgraph "Preparation Pipeline"
        SubCmd -->|run/shell/wrap| SandboxArgs["SandboxArgs crates/nono-cli/src/cli.rs"]
        SandboxArgs --> ProfileLoader["profile_runtime::load_resolved crates/nono-cli/src/profile_runtime.rs"]
        ProfileLoader --> CapBuilder["CapabilitySetBuilder nono::CapabilitySet"]
    end

    subgraph "Execution Engine"
        CapBuilder --> Strategy["select_exec_strategy crates/nono-cli/src/execution_runtime.rs"]
        Strategy -->|Direct| ChildExec["run_wrap crates/nono-cli/src/execution_runtime.rs"]
        Strategy -->|Supervised| Supervisor["run_sandbox crates/nono-cli/src/supervised_runtime.rs"]
        Supervisor --> Platform["apply_sandbox nono::platform"]
    end

    Platform --> SandboxedProcess["IsolatedChildProcess"]
```
Sources: [crates/nono-cli/src/cli.rs:77-104](), [crates/nono-cli/src/main.rs:117-158](), [crates/nono-cli/src/execution_runtime.rs:1-50](), [crates/nono-cli/src/profile_runtime.rs:1-30]()

---

### Execution Commands

Execution subcommands are the primary entry points for running processes within the `nono` environment. They handle session initialization, environment sanitization, PTY proxying, and credential injection pipelines.

*   **`run`**: Executes a command inside a managed sandbox session, supporting network proxying, detached sessions, and audit logging [crates/nono-cli/src/cli.rs:127-152]().
*   **`shell`**: Spawns an interactive sandboxed shell (e.g., `bash` or `zsh`) with user-specified capabilities [crates/nono-cli/src/cli.rs:154-168]().
*   **`wrap`**: Applies the sandbox and `exec`s directly into the target binary, removing `nono` from the process tree entirely [crates/nono-cli/src/cli.rs:170-185]().

For details on execution strategies, session hooks, and environment sanitization, see [Execution Commands (run, shell, wrap)](#3.1).

Sources: [crates/nono-cli/src/cli.rs:127-185]()

---

### Profile Management Commands

Profiles allow users and organizations to codify complex security policies into reusable JSONC files, avoiding verbose CLI arguments.

*   **`init`**: Scaffolds a skeleton profile [docs/cli/usage/flags.mdx:142]().
*   **`list` / `show` / `diff`**: Introspect available profiles and view fully resolved inheritance chains [docs/cli/usage/flags.mdx:143-145]().
*   **`validate` / `groups`**: Verify profile syntax against schema definitions and inspect policy groups [docs/cli/usage/flags.mdx:146-147]().

For details on profile inheritance, variable expansion, and learn mode, see Profile Management Commands ([Profile Management Commands](#3.2)).

Sources: [docs/cli/usage/flags.mdx:133-152]()

---

### Diagnostic and Introspection Commands

Diagnostic subcommands provide runtime visibility, explain security decisions, and manage past session artifacts.

*   **`why`**: Queries the capability engine to explain why a specific path, host, or command is allowed or denied [docs/cli/usage/flags.mdx:113-124]().
*   **`audit`**: Inspects tamper-evident audit trails and verification bundles [crates/nono-cli/src/cli.rs:49]().
*   **`rollback`**: Manages filesystem snapshots and restoration points [crates/nono-cli/src/cli.rs:48]().

For details on query evaluation, audit trail verification, and filesystem rollback, see [Diagnostic and Introspection Commands (why, audit, rollback)](#3.3).

Sources: [crates/nono-cli/src/cli.rs:48-49](), [docs/cli/usage/flags.mdx:113-124]()

---

### Trust and Attestation Commands

The trust subsystem provides cryptographic verification of files, policies, and build artifacts consumed during execution.

*   **`keygen` / `sign` / `verify`**: Manages cryptographic keys, signs files, and verifies them against a `trust-policy.json` [docs/cli/usage/flags.mdx:153-168]().
*   **`sign-policy`**: Signs policy configuration files using DSSE/in-toto bundles [docs/cli/usage/flags.mdx:164]().

For details on the pre-execution scan, Sigstore keyless signing, and trust-policy management, see [Trust and Attestation Commands](#3.4).

Sources: [docs/cli/usage/flags.mdx:153-168]()

---

### Session Lifecycle and Remote Execution

Sessions coordinate long-running, detached, or remote executions.

*   **`ps` / `stop` / `logs` / `inspect`**: Lifecycle management for active or detached sandbox sessions [crates/nono-cli/src/cli.rs:40-47]().
*   **`attach` / `detach` / `connect`**: Interactive attachment to local runtime sessions or remote console endpoints [crates/nono-cli/src/cli.rs:41-45]().

For details on remote execution protocols and approval webhooks, see [Session Lifecycle and Remote Execution](#3.5).

Sources: [crates/nono-cli/src/cli.rs:40-47]()

---

### Subcommand Routing and Global Options

The CLI dispatches user subcommands to dedicated runtime implementation modules.

**Subcommand Dispatch to Runtime Modules**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        RunCmd["run subcommand"]
        ProfileCmd["profile subcommand"]
        AuditCmd["audit subcommand"]
        RollbackCmd["rollback subcommand"]
        TrustCmd["trust subcommand"]
    end

    subgraph "CodeEntitySpace"
        ExecModule["execution_runtime::run crates/nono-cli/src/execution_runtime.rs"]
        ProfileModule["profile_cmd::run crates/nono-cli/src/profile_cmd.rs"]
        AuditModule["audit_commands::run crates/nono-cli/src/audit_commands.rs"]
        RollbackModule["rollback_commands::run crates/nono-cli/src/rollback_commands.rs"]
        TrustModule["trust_cmd::run crates/nono-cli/src/trust_cmd.rs"]
    end

    RunCmd --> ExecModule
    ProfileCmd --> ProfileModule
    AuditCmd --> AuditModule
    RollbackCmd --> RollbackModule
    TrustCmd --> TrustModule
```
Sources: [crates/nono-cli/src/main.rs:5-96](), [crates/nono-cli/src/cli.rs:106-185]()

All commands support global options that control verbosity, theming, and data hygiene.

| Flag | Purpose | Source File |
| :--- | :--- | :--- |
| `--silent`, `-s` | Suppresses all banners and non-essential status output. | [crates/nono-cli/src/cli.rs:78-80]() |
| `--theme` | Selects the visual color theme (`mocha`, `tokyo-night`, etc.). | [crates/nono-cli/src/cli.rs:82-90]() |
| `--log-file` | Redirects internal tracing logs from `stderr` to a specified path. | [crates/nono-cli/src/cli.rs:92-100]() |

Sources: [crates/nono-cli/src/cli.rs:77-104]()

---

# Page: Execution Commands (run, shell, wrap)

# Execution Commands (run, shell, wrap)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/audit_attestation.rs](crates/nono-cli/src/audit_attestation.rs)
- [crates/nono-cli/src/audit_commands.rs](crates/nono-cli/src/audit_commands.rs)
- [crates/nono-cli/src/audit_integrity.rs](crates/nono-cli/src/audit_integrity.rs)
- [crates/nono-cli/src/audit_ledger.rs](crates/nono-cli/src/audit_ledger.rs)
- [crates/nono-cli/src/command_runtime.rs](crates/nono-cli/src/command_runtime.rs)
- [crates/nono-cli/src/exec_strategy.rs](crates/nono-cli/src/exec_strategy.rs)
- [crates/nono-cli/src/exec_strategy/clone_files/tests.rs](crates/nono-cli/src/exec_strategy/clone_files/tests.rs)
- [crates/nono-cli/src/exec_strategy/env_sanitization.rs](crates/nono-cli/src/exec_strategy/env_sanitization.rs)
- [crates/nono-cli/src/exec_strategy/supervisor_linux.rs](crates/nono-cli/src/exec_strategy/supervisor_linux.rs)
- [crates/nono-cli/src/execution_runtime.rs](crates/nono-cli/src/execution_runtime.rs)
- [crates/nono-cli/src/launch_runtime.rs](crates/nono-cli/src/launch_runtime.rs)
- [crates/nono-cli/src/profile_runtime.rs](crates/nono-cli/src/profile_runtime.rs)
- [crates/nono-cli/src/proxy_runtime.rs](crates/nono-cli/src/proxy_runtime.rs)
- [crates/nono-cli/src/rollback_runtime.rs](crates/nono-cli/src/rollback_runtime.rs)
- [crates/nono-cli/src/sandbox_prepare.rs](crates/nono-cli/src/sandbox_prepare.rs)
- [crates/nono-cli/src/setup.rs](crates/nono-cli/src/setup.rs)
- [crates/nono-cli/src/supervised_runtime.rs](crates/nono-cli/src/supervised_runtime.rs)
- [crates/nono-proxy/src/audit.rs](crates/nono-proxy/src/audit.rs)
- [crates/nono/src/audit.rs](crates/nono/src/audit.rs)
- [crates/nono/src/sandbox/linux.rs](crates/nono/src/sandbox/linux.rs)
- [crates/nono/src/sandbox/mod.rs](crates/nono/src/sandbox/mod.rs)
- [docs/cli/features/audit.mdx](docs/cli/features/audit.mdx)
- [docs/cli/features/environment.mdx](docs/cli/features/environment.mdx)
- [docs/cli/internals/security-model.mdx](docs/cli/internals/security-model.mdx)

</details>



This section documents the primary execution subcommands of `nono-cli`: `run`, `shell`, and `wrap`. These commands serve as the entry points for launching sandboxed processes, managing the transition from an unsandboxed CLI environment to an enforced sandbox via two distinct execution strategies.

## Overview of Execution Strategies

`nono` employs two primary strategies for executing commands, defined in the `ExecStrategy` enum [crates/nono-cli/src/exec_strategy.rs:174-184]():

| Strategy | Command | Implementation | Characteristics |
| :--- | :--- | :--- | :--- |
| **Direct** | `wrap` | `execvp` after sandbox application | Minimal overhead, no persistent parent, no audit/proxy. |
| **Supervised** | `run`, `shell` | `fork` + `exec` | Persistent parent provides PTY proxy, audit logs, and network proxying. |

### Selection Logic
The strategy is selected based on the subcommand and the presence of features that require a supervisor (e.g., `--rollback`, `--network-profile`). `select_exec_strategy` [crates/nono-cli/src/launch_runtime.rs:7-8]() determines the appropriate mode during the launch plan preparation. If features like the network proxy or audit trail are requested, the system defaults to `Supervised`.

Sources: [crates/nono-cli/src/exec_strategy.rs:174-184](), [crates/nono-cli/src/launch_runtime.rs:7-8]()

---

## The Sandbox Preparation Pipeline

Before any process is launched, `nono-cli` executes a complex preparation pipeline to resolve user intent into a concrete `LaunchPlan` [crates/nono-cli/src/launch_runtime.rs:32-42]().

### 1. Profile and Binary Resolution
The pipeline first resolves which binary to run. If a profile specifies a `binary` field, it takes precedence over trailing CLI arguments, provided it is a trusted user profile [crates/nono-cli/src/command_runtime.rs:56-75]().
*   **Key Function**: `resolve_program_from_profile_or_cli` [crates/nono-cli/src/command_runtime.rs:130-153]().
*   **Program Path**: The program is resolved to an absolute path using `resolve_program` [crates/nono-cli/src/exec_strategy.rs:61-74]() *before* the sandbox is applied to ensure it can be found even if its directory is not in the sandbox's allowed paths.

### 2. Capability Assembly
`prepare_sandbox` [crates/nono-cli/src/sandbox_prepare.rs:17-28]() merges capabilities from:
*   CLI flags (`--allow`, `--read`, `--write`, `--allow-file`) [crates/nono-cli/src/sandbox_prepare.rs:111-146]().
*   The selected Profile (including inherited base profiles via `extends`) [crates/nono-cli/src/profile_runtime.rs:8-62]().
*   System-protected paths (e.g., `~/.nono` and `~/.config/nono` are always blocked) [crates/nono-cli/src/sandbox_prepare.rs:15]().

### 3. Network and Proxy Intent
If network restrictions or credential injections are active, `prepare_proxy_launch_options` [crates/nono-proxy/src/server.rs]() (configured via [crates/nono-cli/src/proxy_runtime.rs:3]()) configures the L7 proxy parameters, including domain filters, endpoint rules, and TLS interception settings [crates/nono-cli/src/launch_runtime.rs:133-173]().

### 4. Preparation Data Flow
The following diagram illustrates the flow from Natural Language Space (CLI/Profiles) to Code Entity Space (`LaunchPlan`).

**Sandbox Preparation Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI["CLI Args (SandboxArgs)"]
        PROF["Profile JSONC (Profile struct)"]
    end

    subgraph "CodeEntitySpace"
        SA["SandboxArgs [crates/nono-cli/src/cli.rs]"]
        PP["PreparedProfile [crates/nono-cli/src/profile_runtime.rs]"]
        PS["prepare_sandbox() [crates/nono-cli/src/sandbox_prepare.rs]"]
        LP["LaunchPlan [crates/nono-cli/src/launch_runtime.rs]"]
        
        CLI --> SA
        PROF --> PP
        SA & PP --> PS
        PS --> LP
    end
    
    LP --> EXEC["execute_sandboxed() [crates/nono-cli/src/execution_runtime.rs]"]
```
Sources: [crates/nono-cli/src/sandbox_prepare.rs:1-28](), [crates/nono-cli/src/launch_runtime.rs:32-42](), [crates/nono-cli/src/command_runtime.rs:155-173](), [crates/nono-cli/src/profile_runtime.rs:8-62]()

---

## Supervised Execution (`run`, `shell`)

Supervised mode uses a fork-based model where the parent process (the Supervisor) remains unsandboxed to provide services to the sandboxed child.

### Process Lifecycle
1.  **Fork**: The process forks using `fork()` [crates/nono-cli/src/exec_strategy.rs:23](). The child prepares for lockdown while the parent sets up the supervisor loop [crates/nono-cli/src/exec_strategy.rs:8-12]().
2.  **Sandbox Application**: The child calls `apply_pre_fork_sandbox` which triggers `Sandbox::apply_auto()` or platform-specific variants like `apply_landlock_with_abi` [crates/nono-cli/src/execution_runtime.rs:20-62]().
3.  **PTY Proxying**: If interactive, the supervisor interposes a PTY using `PtyProxy` [crates/nono-cli/src/pty_proxy.rs]() to handle terminal I/O and support detachment [crates/nono-cli/src/pty_proxy.rs:3-16]().
4.  **Audit Recording**: The supervisor captures syscall violations and network events, which are then used for diagnostics and session history [crates/nono-cli/src/execution_runtime.rs:203-215]().

### PTY Proxy and Detachment
The `PtyProxy` allows sessions to persist even if the terminal is closed.
*   **Architecture**: `real terminal <-> supervisor (PTY proxy) <-> PTY master/slave <-> child` [crates/nono-cli/src/pty_proxy.rs]().
*   **Session Management**: Sessions are registered via `SessionRecord` [crates/nono-cli/src/session.rs:8]().

### Supervised Runtime Interaction and Entity Mapping

**Supervised Execution Flow**
```mermaid
sequenceDiagram
    participant S as "Supervisor (Parent) [crates/nono-cli/src/supervised_runtime.rs]"
    participant C as "Sandboxed Child [crates/nono-cli/src/exec_strategy.rs]"
    participant P as "PtyProxy [crates/nono-cli/src/pty_proxy.rs]"

    S->>C: fork()
    Note over C: apply_pre_fork_sandbox()
    C->>C: execve(resolved_program)
    loop I/O Proxying
        S->>P: master_fd read/write
        P->>S: AttachedClient I/O
    end
    Note over S: SupervisorListener captures messages
    C->>S: exit(code)
    S->>S: SessionRecord status update [crates/nono-cli/src/session.rs]
```
Sources: [crates/nono-cli/src/exec_strategy.rs:8-12](), [crates/nono-cli/src/pty_proxy.rs](), [crates/nono-cli/src/execution_runtime.rs:20-62](), [crates/nono-cli/src/session.rs:1-40]()

---

## Direct Execution (`wrap`)

Direct mode is designed for CI/CD and scripts where the overhead of a supervisor is undesirable. It minimizes attack surface by removing the persistent parent process entirely.

### Implementation Details
*   **No Parent**: The `nono` process replaces itself with the target command using `execvp` after applying the sandbox [crates/nono-cli/src/exec_strategy.rs:174-184]().
*   **Incompatibilities**: Features requiring a supervisor are rejected if used with `wrap` [crates/nono-cli/src/command_runtime.rs:23-41]().

### Fork Safety and Threading
`nono` enforces strict threading checks before forking to ensure `Sandbox::apply_auto()` is safe in multi-threaded contexts.
*   **ThreadingContext**: `Strict` (single-threaded) or `KeyringExpected` (allows background threads for D-Bus/Security.framework) [crates/nono-cli/src/exec_strategy.rs:157-172]().
*   **Limits**: Keyring threads are capped at `MAX_KEYRING_THREADS` (4) and crypto threads at `MAX_CRYPTO_THREADS` (12) [crates/nono-cli/src/exec_strategy.rs:87-97]().

Sources: [crates/nono-cli/src/exec_strategy.rs:174-184](), [crates/nono-cli/src/execution_runtime.rs:20-62](), [crates/nono-cli/src/exec_strategy.rs:157-172]()

---

## Command Preparation Reference

### `SandboxArgs` vs `WrapArgs`
*   `SandboxArgs`: The primary structure for `run` and `shell` arguments [crates/nono-cli/src/cli.rs]().
*   `WrapArgs`: A specialized subset for the `wrap` command [crates/nono-cli/src/cli.rs](), which omits supervisor-only features like session management.

### Environment Sanitization
`nono` scrubs dangerous environment variables and variables not explicitly allowed by the profile [crates/nono-cli/src/exec_strategy.rs:42-47]().
*   **Key Functions**: `validate_env_var_patterns` [crates/nono-cli/src/exec_strategy.rs:51]() and `validate_set_vars` [crates/nono-cli/src/exec_strategy.rs:52]().

### Summary Table: Feature Availability
| Feature | run / shell | wrap |
| :--- | :---: | :---: |
| Landlock / Seatbelt Enforcement | ✅ | ✅ |
| PTY Proxy / Detach | ✅ | ❌ |
| L7 Proxy / Credential Injection | ✅ | ❌ |
| Filesystem Rollback Snapshots | ✅ | ❌ |
| Audit Trail Integrity | ✅ | ❌ |
| Environment Sanitization | ✅ | ✅ |

Sources: [crates/nono-cli/src/exec_strategy.rs:42-52](), [crates/nono-cli/src/launch_runtime.rs:32-42](), [crates/nono-cli/src/command_runtime.rs:155-173]()

---

# Page: Profile Management Commands

# Profile Management Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/credential_runtime.rs](crates/nono-cli/src/credential_runtime.rs)
- [crates/nono-cli/src/pack_update_hint.rs](crates/nono-cli/src/pack_update_hint.rs)
- [crates/nono-cli/src/profile_cmd.rs](crates/nono-cli/src/profile_cmd.rs)
- [crates/nono-cli/src/profile_save_runtime.rs](crates/nono-cli/src/profile_save_runtime.rs)
- [crates/nono-cli/tests/manifest_roundtrip.rs](crates/nono-cli/tests/manifest_roundtrip.rs)
- [crates/nono-cli/tests/profile_cli.rs](crates/nono-cli/tests/profile_cli.rs)
- [docs/cli/features/managing-packs.mdx](docs/cli/features/managing-packs.mdx)
- [docs/cli/features/package-publishing.mdx](docs/cli/features/package-publishing.mdx)
- [docs/cli/features/profile-introspection.mdx](docs/cli/features/profile-introspection.mdx)

</details>



The `nono profile` subcommand group provides the administrative and introspective tooling required to manage the lifecycle of sandbox profiles. This includes scaffolding new profiles, validating JSONC schemas, comparing policy differences, listing available capability groups, and interactive learning/patching from runtime sandbox violations.

Sources: `[crates/nono-cli/src/profile_cmd.rs:1-6]()`, `[docs/cli/features/profile-introspection.mdx:1-7]()`

---

## Overview of Profile Subcommands

The profile management system is implemented in `crates/nono-cli/src/profile_cmd.rs`, which dispatches user intent to specific internal handler functions `[crates/nono-cli/src/profile_cmd.rs:39-51]()`.

| Subcommand | Implementation | Purpose |
|:---|:---|:---|
| `init` | `cmd_init` | Generates a skeleton profile JSON file `[crates/nono-cli/src/profile_cmd.rs:41]()`. |
| `list` | `cmd_list` | Lists all available profiles, separating presets, packs, and user profiles `[crates/nono-cli/src/profile_cmd.rs:42]()`. |
| `show` | `cmd_show` | Displays a fully resolved profile after inheritance and group merging `[crates/nono-cli/src/profile_cmd.rs:43]()`. |
| `diff` | `cmd_diff` | Computes side-by-side differences between two profiles `[crates/nono-cli/src/profile_cmd.rs:44]()`. |
| `validate` | `cmd_validate` | Verifies a profile against the JSON schema and internal consistency rules `[crates/nono-cli/src/profile_cmd.rs:45]`. |
| `groups` | `cmd_groups` | Lists available policy groups defined in `policy.json` `[crates/nono-cli/src/profile_cmd.rs:47]()`. |
| `schema` | `cmd_schema` | Prints the JSON Schema for editor integration `[crates/nono-cli/src/profile_cmd.rs:48]()`. |
| `guide` | `cmd_guide` | Prints the embedded Profile Authoring Guide `[crates/nono-cli/src/profile_cmd.rs:49]()`. |
| `promote` | `cmd_promote` | Moves a temporary or local profile into the user profile directory `[crates/nono-cli/src/profile_cmd.rs:46]()`. |

Sources: `[crates/nono-cli/src/profile_cmd.rs:39-51]()`, `[docs/cli/features/profile-introspection.mdx:10-184]()`

---

## Profile Introspection and Resolution

Nono profiles support multi-level inheritance via the `extends` field. The resolution engine merges profiles, applying child values as overrides for scalars and appends for lists.

### The Resolution Pipeline

The following diagram illustrates how user intent flows from the CLI command line into the core resolution engine and runtime capabilities, bridging natural language arguments to exact Rust code entities.

Title: Profile Resolution Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Command: 'nono run --profile my-agent'"]
    end

    subgraph "Code Entity Space"
        ProfileCmd["profile_cmd.rs:run_profile()"]
        Resolver["profile::finalize_profile()"]
        Policy["policy::load_embedded_policy()"]
        UserFiles["profile::get_user_profile_path()"]
        PackStore["profile::list_pack_store_profiles()"]
        CapSet["nono::CapabilitySet"]
    end

    User --> ProfileCmd
    ProfileCmd --> UserFiles
    ProfileCmd --> PackStore
    UserFiles --> Resolver
    PackStore --> Resolver
    Policy --> Resolver
    Resolver -->|"1. Resolve Inheritance"| Resolver
    Resolver -->|"2. Expand Variables"| Resolver
    Resolver -->|"3. Merge Groups"| Resolver
    Resolver --> CapSet
```
Sources: `[crates/nono-cli/src/profile_cmd.rs:39-51]`, `[crates/nono-cli/src/profile_cmd.rs:94-95]`, `[crates/nono-cli/src/profile_cmd.rs:109-110]`

---

## Interactive Learning and Profile Generation (Learn Mode)

Nono provides a "Learn Mode" to auto-generate or update profiles based on observed process behavior. This is handled by runtime profile patching when a `SandboxViolation` occurs.

### Runtime Profile Patching and Denial Selectors

The profile save runtime intercepts process exits if violations were recorded `[crates/nono-cli/src/profile_save_runtime.rs:233-248]()`. It extracts denial items (`DenialItem::Fs` and `DenialItem::Url`) using `extract_denial_items` `[crates/nono-cli/src/profile_save_runtime.rs:160-232]()` and offers interactive controls (`ItemAction` / `UrlItemAction`) to grant, suppress, or skip each observed violation `[crates/nono-cli/src/profile_save_runtime.rs:27-66]()`.

Title: Runtime Learning and Patching Flow
```mermaid
sequenceDiagram
    participant Child as "Sandboxed Process"
    participant Supervisor as "nono-cli (Supervisor)"
    participant SaveUI as "profile_save_runtime.rs"
    participant Patch as "build_run_profile_patch"

    Child->>Supervisor: Attempt denied access (EACCES/EPERM)
    Supervisor->>Supervisor: Record "nono::SandboxViolation"
    Child->>Supervisor: Exit
    Supervisor->>SaveUI: "offer_save_run_profile()"
    SaveUI->>Patch: "build_run_profile_patch()"
    Patch-->>SaveUI: "PreparedProfileSave"
    SaveUI->>User: Display Interactive Selector ("ItemAction::cycle()")
    User->>SaveUI: Select "Grant", "Suppress", or "Skip"
    SaveUI->>FileSystem: "write_profile()" (~/.config/nono/profiles/...)
```
Sources: `[crates/nono-cli/src/profile_save_runtime.rs:15-39]()`, `[crates/nono-cli/src/profile_save_runtime.rs:160-232]()`, `[crates/nono-cli/src/profile_save_runtime.rs:233-248]()`

---

## Profile Schema, Validation, and Manifest Export

Profiles are defined in JSONC (JSON with Comments). The CLI validates these files against an internal schema during the `validate` subcommand `[crates/nono-cli/src/profile_cmd.rs:45]()`.

### Manifest Export
For interoperability with external sandbox engines or for low-level debugging, `nono profile show --format manifest` generates a fully resolved, flattened JSON manifest `[crates/nono-cli/src/profile_cmd.rs:134]()`. This is verified through integration tests such as `test_show_format_manifest_default_profile` `[crates/nono-cli/tests/profile_cli.rs:200-223]()` and manifest round-trip fidelity suites `[crates/nono-cli/tests/manifest_roundtrip.rs:41-78]()`.

Sources: `[crates/nono-cli/src/profile_cmd.rs:45]`, `[crates/nono-cli/src/profile_cmd.rs:134]`, `[crates/nono-cli/tests/profile_cli.rs:200-223]`, `[crates/nono-cli/tests/manifest_roundtrip.rs:41-78]`

---

## Pack Integration and Update Hints

When executing a command via `nono run --profile`, the system checks for updates to any pack-provided profiles in the active inheritance chain `[crates/nono-cli/src/pack_update_hint.rs:49-109]()`.

1. **Registry References**: `cmd_init` identifies if a name is a registry reference (e.g., `org/name`) and provides actionable guidance `[crates/nono-cli/src/profile_cmd.rs:61-81]()`.
2. **Pack Presence**: The `list` command separates profiles into Built-in, Pack-provided, and User sections `[docs/cli/features/profile-introspection.mdx:69-105]()`.
3. **Update Hints**: Inline hints (`update available ... run: nono update`) are printed if a newer version of an installed pack exists `[crates/nono-cli/src/pack_update_hint.rs:49-109]()`. These checks query a 24-hour local cache and refresh out-of-process via helper routines like `run_refresh_helper` and `collect_profile_packs` `[crates/nono-cli/src/pack_update_hint.rs:112-169]()`.

Sources: `[crates/nono-cli/src/profile_cmd.rs:61-81]()`, `[crates/nono-cli/src/pack_update_hint.rs:49-169]()`, `[docs/cli/features/profile-introspection.mdx:69-105]()`

---

# Page: Diagnostic and Introspection Commands (why, audit, rollback)

# Diagnostic and Introspection Commands (why, audit, rollback)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/audit_attestation.rs](crates/nono-cli/src/audit_attestation.rs)
- [crates/nono-cli/src/audit_commands.rs](crates/nono-cli/src/audit_commands.rs)
- [crates/nono-cli/src/audit_integrity.rs](crates/nono-cli/src/audit_integrity.rs)
- [crates/nono-cli/src/audit_ledger.rs](crates/nono-cli/src/audit_ledger.rs)
- [crates/nono-cli/src/command_display.rs](crates/nono-cli/src/command_display.rs)
- [crates/nono-cli/src/query_ext.rs](crates/nono-cli/src/query_ext.rs)
- [crates/nono-cli/src/rollback_commands.rs](crates/nono-cli/src/rollback_commands.rs)
- [crates/nono-cli/src/rollback_preflight.rs](crates/nono-cli/src/rollback_preflight.rs)
- [crates/nono-cli/src/rollback_runtime.rs](crates/nono-cli/src/rollback_runtime.rs)
- [crates/nono-cli/src/sandbox_state.rs](crates/nono-cli/src/sandbox_state.rs)
- [crates/nono-cli/src/session.rs](crates/nono-cli/src/session.rs)
- [crates/nono-cli/src/session_commands.rs](crates/nono-cli/src/session_commands.rs)
- [crates/nono-cli/src/supervised_runtime.rs](crates/nono-cli/src/supervised_runtime.rs)
- [crates/nono-cli/src/why_runtime.rs](crates/nono-cli/src/why_runtime.rs)
- [crates/nono-proxy/src/audit.rs](crates/nono-proxy/src/audit.rs)
- [crates/nono/src/audit.rs](crates/nono/src/audit.rs)
- [crates/nono/src/undo/exclusion.rs](crates/nono/src/undo/exclusion.rs)
- [crates/nono/src/undo/mod.rs](crates/nono/src/undo/mod.rs)
- [crates/nono/src/undo/snapshot.rs](crates/nono/src/undo/snapshot.rs)
- [crates/nono/src/undo/types.rs](crates/nono/src/undo/types.rs)
- [docs/cli/features/audit.mdx](docs/cli/features/audit.mdx)
- [docs/cli/internals/security-model.mdx](docs/cli/internals/security-model.mdx)

</details>



This page documents the diagnostic and introspection subcommands of `nono-cli`: `why`, `audit`, and `rollback`. These tools allow users and automated agents to query current sandbox capability states, inspect tamper-evident audit trails, verify execution integrity, and manage filesystem snapshots for rollback and recovery.

Sources: [crates/nono-cli/src/why_runtime.rs:1-17](), [crates/nono-cli/src/audit_commands.rs:1-40](), [crates/nono-cli/src/rollback_commands.rs:1-74]()

## Sandbox State Queries (`why`)

The `nono why` command provides transparency into the sandbox enforcement layer. It allows a process or user to determine why a specific path, network domain, command, or scope query is allowed or denied based on the active `CapabilitySet`.

### Query Mechanism and Data Flow

When `nono run` executes a command, it persists the capability state to a secure temporary file and exports its path via the `NONO_CAP_FILE` environment variable [crates/nono-cli/src/sandbox_state.rs:1-5](). The `why --self` command reads this file to reconstruct the `SandboxState` [crates/nono-cli/src/why_runtime.rs:132-171]().

The query subsystem evaluates four primary resource types:
1. **Paths**: Evaluates `FsCapability` grants and checks against `sensitive_path` policy groups [crates/nono-cli/src/query_ext.rs:106-142](). It uses `try_canonicalize` to resolve symlinks correctly even for non-existent leaf paths [crates/nono-cli/src/query_ext.rs:116-120]().
2. **Network**: Resolves allowed domains from the profile using `resolve_allowed_domains` [crates/nono-cli/src/why_runtime.rs:19-54]() and compares them against target domains, including L7 method/path rules from `DomainEndpointState` [crates/nono-cli/src/why_runtime.rs:92-115]().
3. **Commands**: Inspects command policies to determine if tool invocations are allowed, denied, or require approval [crates/nono-cli/src/why_runtime.rs:3-16]().
4. **Scopes**: Queries Landlock-specific scope policies such as `signal` or `abstract-unix-socket` [crates/nono-cli/src/query_ext.rs:24-40]().

### Stale Grant Detection

On Linux, `nono why` detects stale file grants. Landlock rules bind to the specific inode present at sandbox creation [crates/nono-cli/src/sandbox_state.rs:105-108](). If a file is replaced via a write-temp-then-rename pattern, the new file lacks the sandbox grant even if the path matches. `SandboxState` records `dev` and `ino` at start time to surface these discrepancies [crates/nono-cli/src/sandbox_state.rs:90-103]().

### Code Entity Mapping: Why Command

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery[""Why can't I write to /etc?""]
        SelfQuery[""What are my current limits?""]
    end

    subgraph "CodeEntitySpace"
        CLI[""crate::cli::WhyArgs""]
        Runtime[""why_runtime::run_why""]
        State[""sandbox_state::SandboxState""]
        QueryExt[""query_ext::query_path""]
        CapSet[""nono::CapabilitySet""]
        StaleCheck[""why_runtime::detect_stale_file_grants""]
    end

    UserQuery --> CLI
    SelfQuery --> CLI
    CLI --> Runtime
    Runtime -->|Load via NONO_CAP_FILE| State
    State -->|Reconstruct| CapSet
    Runtime --> StaleCheck
    Runtime --> QueryExt
    QueryExt -->|Scan| CapSet
```
Sources: [crates/nono-cli/src/why_runtime.rs:117-171](), [crates/nono-cli/src/query_ext.rs:105-179](), [crates/nono-cli/src/sandbox_state.rs:21-58]()

## Audit Trail and Integrity (`audit`)

The audit system records all supervisor-observed events, including session lifecycle changes, capability decisions, proxy network events, and mediated tool invocations.

### Audit Storage and Structure

Audit logs are stored in structured JSON formats within session directories:
* `audit-events.ndjson`: Append-only stream of `AuditEventPayload` entries [crates/nono/src/audit.rs:27-100]().
* `ledger.ndjson`: Global index used to track sessions and prevent unauthorized event truncation [crates/nono-cli/src/audit_commands.rs:8]().
* `audit-attestation.bundle`: DSSE/in-toto bundle containing cryptographic signatures over the session audit root [crates/nono/src/audit.rs:43-47]().

### Audit Rollups

To keep `nono audit list` responsive, sessions store a denormalized `CommandPolicySummary` in their metadata [crates/nono-cli/src/audit_commands.rs:108-115](). If a session died prematurely, metadata summaries are recalculated from `audit-events.ndjson`.

### Integrity Verification

The `audit verify` command [crates/nono-cli/src/audit_commands.rs:35]() performs a verification sweep:
1. **Event Chain**: Validates rolling hashes and Merkle roots over `audit-events.ndjson` [crates/nono-cli/src/audit_integrity.rs:7]().
2. **Ledger Consistency**: Verifies the session digest against the global ledger [crates/nono-cli/src/audit_ledger.rs:8]().
3. **Attestation Check**: Validates DSSE bundles via `verify_audit_attestation` [crates/nono-cli/src/audit_attestation.rs:5]().

Sources: [crates/nono-cli/src/audit_commands.rs:30-40](), [crates/nono/src/audit.rs:26-100](), [crates/nono-cli/src/audit_integrity.rs:1-10]()

## Filesystem Rollback (`rollback`)

The rollback subsystem captures filesystem states before and during execution, enabling precise recovery and drift detection.

### Snapshot Manager

`SnapshotManager` coordinates `ObjectStore`, `ExclusionFilter`, and `MerkleTree` instances [crates/nono/src/undo/snapshot.rs:62-73]().
* **Baseline Creation**: `create_baseline` walks tracked roots, hashes file contents, and writes manifest `000.json` [crates/nono/src/undo/snapshot.rs:153-170]().
* **Incremental Snapshots**: `create_incremental` tracks modifications, additions, and deletions by comparing `mtime` and file hashes [crates/nono/src/undo/snapshot.rs:176-184]().
* **Walk Budget**: `WalkBudget` protects against runaway directory traversals by enforcing limits on total entry counts and byte sums [crates/nono/src/undo/snapshot.rs:28-42]().

### Preflight Checks

Before baseline creation, preflight utilities detect large unexcluded paths or uncommitted VCS states, warning users before heavy snapshots take place [crates/nono-cli/src/rollback_preflight.rs:1-34]().

### Code Entity Mapping: Rollback Lifecycle

```mermaid
graph LR
    subgraph "ExecutionPhase"
        Init[""rollback_runtime::initialize_rollback_state""]
        Snap[""undo::snapshot::SnapshotManager::create_baseline""]
        Restore[""undo::snapshot::SnapshotManager::restore_to""]
    end

    subgraph "StorageEntities"
        ObjStore[""undo::object_store::ObjectStore""]
        Merkle[""undo::merkle::MerkleTree""]
        Manifest[""undo::types::SnapshotManifest""]
    end

    subgraph "DataFlow"
        File[""Filesystem""] -->|Hash| Merkle
        Merkle -->|Root| Manifest
        File -->|Store| ObjStore
        ObjStore -->|Restore| File
    end

    Init --> Snap
    Snap --> Merkle
    Snap --> ObjStore
    Restore --> Manifest
    Restore --> ObjStore
```
Sources: [crates/nono/src/undo/snapshot.rs:62-170](), [crates/nono-cli/src/rollback_runtime.rs:19-27](), [crates/nono-cli/src/rollback_commands.rs:66-74]()

## Session Lifecycle Management

Session management subcommands (`ps`, `stop`, `attach`, `detach`, `logs`, `inspect`) coordinate active and historical sandbox sessions.

### Discovery and Filtering

The `discover_sessions` function scans session stores [crates/nono-cli/src/audit_commands.rs:47](). Filtering mechanisms support:
* **Time Windows**: `--today`, `--since`, and `--until` parameters [crates/nono-cli/src/audit_commands.rs:183-190]().
* **Command Matching**: Substring and argument queries.
* **Path Filtering**: Project root filters mapped against tracked capabilities [crates/nono-cli/src/rollback_commands.rs:87-96]().

### Rollback Subcommands
* `nono rollback list`: Enumerates snapshots and file changes [crates/nono-cli/src/rollback_commands.rs:80-165]().
* `nono rollback restore`: Reverts filesystem state to target snapshot numbers [crates/nono-cli/src/rollback_commands.rs:70]().
* `nono rollback verify`: Compares live filesystems against snapshot Merkle trees to detect unauthorized modifications [crates/nono-cli/src/rollback_commands.rs:71]().

Sources: [crates/nono-cli/src/session_commands.rs:1-35](), [crates/nono-cli/src/rollback_commands.rs:66-165](), [crates/nono-cli/src/audit_commands.rs:46-98]()

---

# Page: Trust and Attestation Commands

# Trust and Attestation Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sign-instruction-files.yml](.github/workflows/sign-instruction-files.yml)
- [crates/nono-cli/src/instruction_deny.rs](crates/nono-cli/src/instruction_deny.rs)
- [crates/nono-cli/src/tool-sandbox/dynamic_providers.rs](crates/nono-cli/src/tool-sandbox/dynamic_providers.rs)
- [crates/nono-cli/src/trust_cmd.rs](crates/nono-cli/src/trust_cmd.rs)
- [crates/nono-cli/src/trust_intercept.rs](crates/nono-cli/src/trust_intercept.rs)
- [crates/nono-cli/src/trust_keystore.rs](crates/nono-cli/src/trust_keystore.rs)
- [crates/nono-cli/src/trust_scan.rs](crates/nono-cli/src/trust_scan.rs)
- [crates/nono-cli/src/url_open.rs](crates/nono-cli/src/url_open.rs)
- [crates/nono/src/broker_path.rs](crates/nono/src/broker_path.rs)
- [crates/nono/src/keystore.rs](crates/nono/src/keystore.rs)
- [crates/nono/src/lib.rs](crates/nono/src/lib.rs)
- [crates/nono/src/trust/bundle.rs](crates/nono/src/trust/bundle.rs)
- [crates/nono/src/trust/dsse.rs](crates/nono/src/trust/dsse.rs)
- [crates/nono/src/trust/mod.rs](crates/nono/src/trust/mod.rs)
- [crates/nono/src/trust/policy.rs](crates/nono/src/trust/policy.rs)
- [crates/nono/src/trust/types.rs](crates/nono/src/trust/types.rs)
- [docs/cli/features/trust.mdx](docs/cli/features/trust.mdx)
- [docs/cli/internals/signing.mdx](docs/cli/internals/signing.mdx)
- [tests/integration/test_trust_cli.sh](tests/integration/test_trust_cli.sh)

</details>



## Purpose and Scope

This section documents the `nono trust` subcommand suite (`keygen`, `sign`, `verify`, `sign-policy`, `init`, `list`, `export-key`), which provides cryptographic verification of file provenance and integrity. It details the underlying `TrustPolicy` schema, the `TrustKeyRef` keystore abstraction, DSSE/in-toto attestation bundles, Sigstore keyless signing, and the pre-execution enforcement pipeline.

---

## 1. Trust Policy and Enforcement Structure

The foundation of the trust subsystem is the `trust-policy.json` file. This policy defines which files require attestation, authorized publishers, blocklists, and enforcement modes.

### Policy Schema and Merging
The `TrustPolicy` struct defines the configuration schema:
- **`predicate`**: Identifies the file as a nono policy using `TRUST_POLICY_PREDICATE` (`https://nono.sh/attestation/trust-policy/v1`) [crates/nono/src/trust/types.rs:16-48]().
- **`includes`**: Glob patterns identifying files that must be signed [crates/nono/src/trust/types.rs:33-33]().
- **`files`**: Explicit paths (supporting `~` expansion) to cover files outside the project root [crates/nono/src/trust/types.rs:34-41]().
- **`publishers`**: A collection of `Publisher` identities (Keyed or OIDC Keyless) [crates/nono/src/trust/types.rs:42-43]().
- **`blocklist`**: Explicit SHA-256 digests and blocked publishers [crates/nono/src/trust/types.rs:44-44]().
- **`enforcement`**: Mode of operation (`Deny`, `Warn`, or `Audit`) [crates/nono/src/trust/types.rs:46-47]().

`merge_policies` combines policies from embedded, user-level (`~/.config/nono/trust-policy.json`), and project levels with additive semantics [crates/nono/src/trust/policy.rs:62-149](). Publishers and patterns are unioned, while enforcement adopts the strictest level (`deny > warn > audit`) [crates/nono/src/trust/policy.rs:133-134]().

Sources: [crates/nono/src/trust/types.rs:16-48](), [crates/nono/src/trust/policy.rs:62-149]()

---

## 2. Key Management and Keystores

`nono` supports both **Keyed** (persistent keys) and **Keyless** (OIDC-based) signing via the `TrustKeyRef` and `TrustKeyStore` abstractions [crates/nono-cli/src/trust_keystore.rs:32-156]().

### Keystore Integration
- **System Keystore**: macOS Keychain or Linux Secret Service via `keystore://<name>` (defaulting to service `nono-trust`) [crates/nono-cli/src/trust_cmd.rs:19-20](), [crates/nono-cli/src/trust_keystore.rs:33-35]().
- **File-backed**: ECDSA P-256 keys stored directly at absolute paths via `file:///path/to/key.pem` [crates/nono-cli/src/trust_keystore.rs:36-38]().
- **Command Dispatch**: Keygen operations are executed by `run_keygen` using `aws_lc_rs::signature::EcdsaKeyPair`, while `run_export_key` and `run_init` manage public key extraction and policy scaffolding [crates/nono-cli/src/trust_cmd.rs:49-177](), [crates/nono-cli/src/trust_cmd.rs:183-228]().

Sources: [crates/nono-cli/src/trust_cmd.rs:19-177](), [crates/nono-cli/src/trust_keystore.rs:32-156]()

---

## 3. Attestation Format: DSSE and In-Toto

`nono` leverages the Sigstore bundle v0.3 JSON format containing DSSE envelopes and in-toto statements [crates/nono/src/trust/bundle.rs:9-13]().

### Data Flow: Natural Language to Code Entity

The following diagram maps logical attestation concepts to their concrete Rust code representations.

```mermaid
graph TD
    BundleLayer[""SigstoreBundle (sigstore_verify::types::Bundle)""] -->|contains| DsseLayer[""DsseEnvelope (crates/nono/src/trust/dsse.rs)""]
    DsseLayer -->|payload| StatementLayer[""InTotoStatement (crates/nono/src/trust/dsse.rs)""]
    StatementLayer -->|subject| SubjectLayer[""InTotoSubject (Digest+Name)""]
    StatementLayer -->|predicate| IdentityLayer[""SignerIdentity (crates/nono/src/trust/types.rs)""]
```
Sources: [crates/nono/src/trust/bundle.rs:9-35](), [crates/nono/src/trust/types.rs:260-278]()

### Verification Pipeline
Verification is executed via `verify_bundle` [crates/nono/src/trust/bundle.rs:164-210]():
1. Validates the DSSE envelope and Pre-Authentication Encoding (PAE).
2. Verifies ECDSA signatures against the public key or Fulcio certificate.
3. Checks Rekor inclusion proofs for keyless bundles.
4. Matches the target file SHA-256 digest against the `InTotoSubject`.
5. Extracts `SignerIdentity` from Fulcio OIDC certificate extensions (e.g., `1.3.6.1.4.1.57264.1.12` for Source Repository) [crates/nono/src/trust/bundle.rs:16-65]().

Sources: [crates/nono/src/trust/bundle.rs:16-65](), [crates/nono/src/trust/bundle.rs:164-210]()

---

## 4. Enforcement Mechanisms

### Pre-Execution Scan
Before sandbox activation, `load_scan_policy` scans the working directory for files matching policy include patterns [crates/nono-cli/src/trust_scan.rs:84-142](). If signed artifacts (`.bundle` or `.nono-trust.bundle`) fail verification under `deny` enforcement, execution aborts immediately [docs/cli/internals/signing.mdx:123-128]().

### Enforcement Data Flow and Code Mapping

```mermaid
graph TD
    CLIEntryPoint[""nono::run_trust or nono_cli::run""] --> ScanPolicy[""load_scan_policy (crates/nono-cli/src/trust_scan.rs)""]
    ScanPolicy --> FindFiles[""find_included_files_with_skip_dirs""]
    FindFiles --> EvalFile[""evaluate_file (crates/nono/src/trust/policy.rs)""]
    EvalFile --> VerifyBundle[""verify_bundle (crates/nono/src/trust/bundle.rs)""]
    VerifyBundle --> DecisionNode{"Verification Result"}
    DecisionNode -->|Blocklist / Failure| DenyAbort[""Abort Execution (NonoError::TrustVerification)""]
    DecisionNode -->|Success| ApplySandbox[""Sandbox::apply_auto / Supervisor Interception""]
```
Sources: [crates/nono-cli/src/trust_scan.rs:84-142](), [crates/nono/src/trust/policy.rs:162-184](), [crates/nono/src/trust/bundle.rs:164-210]()

---

## 5. Trust Commands Reference

| Command | Entry Point Function | Description |
| :--- | :--- | :--- |
| `nono trust keygen` | `run_keygen` | Generates ECDSA P-256 signing key pairs in keystore or file [crates/nono-cli/src/trust_cmd.rs:183-228](). |
| `nono trust init` | `run_init` | Scaffolds `trust-policy.json` with include patterns and public keys [crates/nono-cli/src/trust_cmd.rs:49-177](). |
| `nono trust sign` | `run_sign` | Creates `.bundle` sidecars for single files or `--all` matched files [crates/nono-cli/src/trust_cmd.rs:234-315](). |
| `nono trust verify` | `run_verify` | Verifies file signatures and policy compliance [crates/nono-cli/src/trust_cmd.rs:334-375](). |
| `nono trust sign-policy` | `run_sign_policy` | Cryptographically signs the `trust-policy.json` file itself [crates/nono-cli/src/trust_cmd.rs:317-332](). |
| `nono trust list` | `run_list` | Lists all files matching policy and their verification status [crates/nono-cli/src/trust_cmd.rs:377-398](). |
| `nono trust export-key` | `run_export_key` | Exports public key in base64 DER or PEM format [crates/nono-cli/src/trust_cmd.rs:400-441](). |

Sources: [crates/nono-cli/src/trust_cmd.rs:33-43](), [crates/nono-cli/src/trust_cmd.rs:49-441]()

---

# Page: Session Lifecycle and Remote Execution

# Session Lifecycle and Remote Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/app_runtime.rs](crates/nono-cli/src/app_runtime.rs)
- [crates/nono-cli/src/cli_bootstrap.rs](crates/nono-cli/src/cli_bootstrap.rs)
- [crates/nono-cli/src/connect_client.rs](crates/nono-cli/src/connect_client.rs)
- [crates/nono-cli/src/pty_proxy.rs](crates/nono-cli/src/pty_proxy.rs)
- [crates/nono-cli/src/remote_run.rs](crates/nono-cli/src/remote_run.rs)
- [crates/nono-cli/src/startup_prompt.rs](crates/nono-cli/src/startup_prompt.rs)
- [crates/nono-cli/src/startup_runtime.rs](crates/nono-cli/src/startup_runtime.rs)
- [crates/nono-cli/src/tool-sandbox/token_broker.rs](crates/nono-cli/src/tool-sandbox/token_broker.rs)
- [crates/nono-proxy/src/token.rs](crates/nono-proxy/src/token.rs)
- [docs/cli/features/session-lifecycle.mdx](docs/cli/features/session-lifecycle.mdx)
- [docs/cli/usage/developer-workflows.mdx](docs/cli/usage/developer-workflows.mdx)
- [docs/protocols/approval-webhook-v1.md](docs/protocols/approval-webhook-v1.md)
- [docs/protocols/remote-attach-v1.md](docs/protocols/remote-attach-v1.md)
- [docs/protocols/remote-run-v1.md](docs/protocols/remote-run-v1.md)
- [tests/fixtures/approval-poll-request-v1.json](tests/fixtures/approval-poll-request-v1.json)

</details>



## Purpose and Scope

This page covers the local session lifecycle management commands (`ps`, `stop`, `attach`, `detach`, `logs`, `inspect`), the terminal PTY proxy architecture, the remote-run and remote-attach v1 protocols, the approval webhook protocol, and terminal approval prompts. It details how interactive and background sandboxed sessions are supervised, how clients reconnect via Unix sockets or WebSockets, and how remote platforms integrate with `nono`.

Sources: `crates/nono-cli/src/pty_proxy.rs:1-17`, `crates/nono-cli/src/startup_runtime.rs:1-105`, `crates/nono-cli/src/connect_client.rs:1-40`, `docs/protocols/remote-attach-v1.md:1-20`, `docs/protocols/remote-run-v1.md:1-27`

---

## Local Session Lifecycle and PTY Proxy

Local supervised sessions can run interactively in the foreground or detach into the background using a PTY proxy architecture managed by the supervisor [crates/nono-cli/src/pty_proxy.rs:1-17]().

### Session Commands and Routing
When a user invokes session commands, the CLI dispatches execution via `app_runtime.rs` to local session management handlers in `session_commands` or process launching logic in `startup_runtime.rs`:
- `nono ps`: Lists active local (or remote) sessions [crates/nono-cli/src/app_runtime.rs:83-97]().
- `nono stop <session-id>`: Terminates a supervised session [crates/nono-cli/src/app_runtime.rs:98-100]().
- `nono detach`: Detaches the current terminal from a live session, leaving the child running [crates/nono-cli/src/app_runtime.rs:101-103]().
- `nono attach <session-id>`: Reconnects a terminal to an existing supervisor attach socket [crates/nono-cli/src/app_runtime.rs:104-106]().
- `nono logs <session-id>`: Streams or dumps stdout/stderr logs for a session [crates/nono-cli/src/app_runtime.rs:107-109]().
- `nono inspect <session-id>`: Inspects session metadata, profile settings, and runtime state [crates/nono-cli/src/app_runtime.rs:110-112]().

### Detached Launch & PTY Proxy Implementation
When launching with `--detached`, `run_detached_launch` sets up a new session using `libc::setsid()` in a `pre_exec` hook, redirects stderr to a temporary startup log, and spawns a background supervisor process [crates/nono-cli/src/startup_runtime.rs:26-57](). 

The supervisor interposes a PTY between the terminal and the sandboxed child [crates/nono-cli/src/pty_proxy.rs:1-13](). It exposes an attach Unix socket at `~/.nono/sessions/{id}.sock` [crates/nono-cli/src/pty_proxy.rs:12](). 

```mermaid
graph TD
    UserCommand ["User CLI Command"] --> AppRun [app_runtime::dispatch_command]
    AppRun -->|Run/Detach| StartupRt [startup_runtime::run_detached_launch]
    AppRun -->|Attach/Ps/Stop| SessionCmd [session_commands handlers]
    StartupRt -->|Spawn Supervisor| PtyProxy [pty_proxy::PtyProxy]
    PtyProxy -->|Unix Socket| AttachSock ["~/.nono/sessions/{id}.sock"]
    PtyProxy -->|Master/Slave Fd| ChildProc ["Sandboxed Child Process"]

    style UserCommand fill:#fff,stroke:#333,stroke-width:2px
    style AppRun fill:#fff,stroke:#333,stroke-width:2px
    style StartupRt fill:#fff,stroke:#333,stroke-width:2px
    style SessionCmd fill:#fff,stroke:#333,stroke-width:2px
    style PtyProxy fill:#fff,stroke:#333,stroke-width:2px
    style AttachSock fill:#fff,stroke:#333,stroke-width:2px
    style ChildProc fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Natural Language Space to Code Entity Space mapping for local session lifecycle commands.*

Sources: `crates/nono-cli/src/pty_proxy.rs:1-186`, `crates/nono-cli/src/startup_runtime.rs:26-105`, `crates/nono-cli/src/app_runtime.rs:83-112`

---

## Remote Execution Protocols (v1)

Remote execution allows users to submit agent runs to a hosted platform (`nono run --remote`) and attach terminal sessions securely via WebSockets (`nono connect`) [docs/protocols/remote-run-v1.md:1-14]().

### Remote-Run Protocol (`remote-run-v1`)
The `nono run --remote` subcommand validates remote arguments, discovers or accepts platform and console endpoints, authenticates via a Run personal access token (`NONO_RUN_TOKEN`), resolves a workspace via `GET /api/v1/workspaces`, and submits the run to `POST /api/v1/runs` [crates/nono-cli/src/remote_run.rs:90-180]().

1. **Workspace Selection**: Queries `/api/v1/workspaces` using the console token and prompts for or matches the target workspace [crates/nono-cli/src/remote_run.rs:156-157]().
2. **Run Submission**: Sends a JSON payload containing `agent_id`, `instructions`, `execution_mode: "persistent"`, and `workspace_id` with an `Idempotency-Key` header [crates/nono-cli/src/remote_run.rs:158-177]().
3. **Attachment Handoff**: Unless `--detach` is specified, the CLI polls `GET /api/v1/runs/{run_id}` until ready, then transitions to the remote-attach protocol using the returned `session.session_id` [docs/protocols/remote-run-v1.md:56-59]().

### Remote-Attach Protocol (`remote-attach-v1`)
The `nono connect` command executes console discovery, human device authorization, session listing, and WebSocket terminal attachment [crates/nono-cli/src/connect_client.rs:147-182](), [docs/protocols/remote-attach-v1.md:1-183]().

- **Console Discovery**: Queries `/api/v1/console` with P-256 signature headers signed by the enrolled device key to retrieve the absolute `console_url` and tenant ID [docs/protocols/remote-attach-v1.md:9-48]().
- **Human Authorization**: If no cached token is present, prompts for device code authorization (`/api/v1/auth/device/code`, `/poll`, `/access-token`) to obtain a short-lived console bearer token [docs/protocols/remote-attach-v1.md:62-121]().
- **WebSocket Upgrade**: Connects to `/api/v1/sessions/{global_session_id}/terminal` using header `Sec-WebSocket-Protocol: nono.terminal.v1` and the human bearer token [docs/protocols/remote-attach-v1.md:169-176]().

```mermaid
graph TD
    RemoteRunCli ["nono run --remote"] --> RemoteRunFn [remote_run::run]
    RemoteRunFn -->|POST /api/v1/runs| PlatformSvc ["Platform Runs API"]
    ConnectCli ["nono connect"] --> ConnectFn [connect_client::run_connect]
    ConnectFn -->|GET /api/v1/console| ConsoleDisc ["Console Discovery"]
    ConnectFn -->|Device Auth| DeviceAuth ["Device Auth API"]
    ConnectFn -->|WebSocket Upgrade nono.terminal.v1| TerminalWs ["Platform Terminal WebSocket"]

    style RemoteRunCli fill:#fff,stroke:#333,stroke-width:2px
    style RemoteRunFn fill:#fff,stroke:#333,stroke-width:2px
    style PlatformSvc fill:#fff,stroke:#333,stroke-width:2px
    style ConnectCli fill:#fff,stroke:#333,stroke-width:2px
    style ConnectFn fill:#fff,stroke:#333,stroke-width:2px
    style ConsoleDisc fill:#fff,stroke:#333,stroke-width:2px
    style DeviceAuth fill:#fff,stroke:#333,stroke-width:2px
    style TerminalWs fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Natural Language Space to Code Entity Space mapping for remote execution and terminal attachment.*

Sources: `crates/nono-cli/src/remote_run.rs:1-191`, `crates/nono-cli/src/connect_client.rs:147-2280`, `docs/protocols/remote-run-v1.md:1-66`, `docs/protocols/remote-attach-v1.md:1-183`

---

## Approval Webhook Protocol and Terminal Prompts

When sandboxed execution or tool mediation encounters privileged operations requiring operator authorization, `nono` supports webhook-based approvals and interactive terminal prompt sequences.

### Approval Webhook Protocol (`approval-webhook-v1`)
The platform or supervisor dispatches approval requests to external webhook endpoints when an action policy requires manual confirmation:
- **Request Payload**: Contains session metadata, requested command/capability, target resources, and a challenge nonce.
- **Response**: Returns a decision (`approve` or `deny`) along with cryptographic verification tokens.
- **Polling / Callbacks**: Polling endpoints (e.g., matching fixtures in `tests/fixtures/approval-poll-request-v1.json`) query approval status asynchronously.

### Terminal Approval Prompts & Startup Notifications
When running interactively, blocked executions or startup timeouts trigger terminal-safe prompts managed by `startup_prompt.rs` [crates/nono-cli/src/startup_prompt.rs:1-53]().
- `print_terminal_safe_stderr`: Checks if stderr is a terminal, normalizing newlines (`\r\n`) so prompts render correctly in raw terminal modes [crates/nono-cli/src/startup_prompt.rs:5-13]().
- `notify_startup_termination_for_child`: Pauses the PTY proxy terminal state, prints formatted startup blocks (`format_startup_blocked`), and outputs guidance on recommended profiles and timeout durations [crates/nono-cli/src/startup_prompt.rs:40-53]().

Sources: `crates/nono-cli/src/startup_prompt.rs:1-54`, `tests/fixtures/approval-poll-request-v1.json:1-1`

---

# Page: Profile and Policy System

# Profile and Profile System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/data/nono-profile.schema.json](crates/nono-cli/data/nono-profile.schema.json)
- [crates/nono-cli/data/policy.json](crates/nono-cli/data/policy.json)
- [crates/nono-cli/data/profile-authoring-guide.md](crates/nono-cli/data/profile-authoring-guide.md)
- [crates/nono-cli/src/policy.rs](crates/nono-cli/src/policy.rs)
- [crates/nono-cli/src/profile/builtin.rs](crates/nono-cli/src/profile/builtin.rs)
- [crates/nono-cli/src/profile/mod.rs](crates/nono-cli/src/profile/mod.rs)
- [crates/nono-cli/tests/schema_shape.rs](crates/nono-cli/tests/schema_shape.rs)
- [docs/cli/features/profile-authoring.mdx](docs/cli/features/profile-authoring.mdx)
- [docs/cli/features/profiles-groups.mdx](docs/cli/features/profiles-groups.mdx)

</details>



The **Profile and Policy System** defines the capability-based security posture for sandboxed processes in `nono`. It uses a layered approach where high-level **Profiles** (user-defined or built-in) compose granular **Policy Groups** to grant or deny access to system resources.

## System Architecture

The system transitions from abstract policy definitions to concrete OS-level enforcement through a multi-stage resolution pipeline.

### Natural Language to Code Entity Mapping: Resolution Flow
This diagram shows how a user's intent (Profile) is transformed into the internal `CapabilitySet` used by the sandbox backends.

```mermaid
graph TD
    subgraph "NaturalLanguage/ConfigurationSpace"
        UserIntent["User Profile (.jsonc)"]
        PolicyFile["policy.json (Built-in Groups)"]
    end

    subgraph "CodeEntitySpace(nono-cli)"
        ProfileStruct["Profile [crates/nono-cli/src/profile/mod.rs]"]
        PolicyMeta["ProfileMeta [crates/nono-cli/src/profile/mod.rs]"]
        FinalizePipeline["finalize_profile pipeline"]
    end

    subgraph "EnforcementSpace(nono-core)"
        CapSet["CapabilitySet [crates/nono/src/lib.rs]"]
    end

    UserIntent --> ProfileStruct
    PolicyFile --> ProfileStruct
    ProfileStruct --> FinalizePipeline
    FinalizePipeline --> CapSet
```
Sources: [crates/nono-cli/src/profile/mod.rs:39-50](), [crates/nono-cli/src/profile/builtin.rs:1-16](), [crates/nono-cli/data/nono-profile.schema.json:1-10]()

## Profiles and Inheritance

Profiles are the primary entry point for users. They are stored as JSONC files [docs/cli/features/profile-authoring.mdx:10-12]() and support a rich schema for defining filesystem access, environment variables, and tool-sandbox policies.

*   **Schema**: The structure is defined by the `Profile` struct and validated against `nono-profile.schema.json` [crates/nono-cli/data/nono-profile.schema.json:1-8]().
*   **Inheritance**: Profiles use the `extends` keyword to inherit properties. Merging follows a left-to-right order where child values override scalars and append to arrays [crates/nono-cli/data/profile-authoring-guide.md:47-70]().
*   **Variable Expansion**: Paths in profiles support expansion of environment variables like `$HOME`, `$WORKDIR`, and `$XDG_CONFIG_HOME` [crates/nono-cli/data/profile-authoring-guide.md:7-10]().
*   **Platform Overrides**: Per-OS patches can be applied via `platform_overrides` to adjust paths or security modes for `macos`, `linux`, or `windows` [crates/nono-cli/data/profile-authoring-guide.md:71-101]().
*   **Built-in Profiles**: A set of base profiles (e.g., `default`, `linux-host-compat`) is compiled into the binary via `policy.json` [crates/nono-cli/src/profile/builtin.rs:142-168]().

For details, see [Profile Schema and Lifecycle](#4.1).

## Policy Groups

The **Group-Based Policy Engine** manages reusable blocks of permissions defined in `policy.json`. This allows profiles to include or exclude complex sets of rules by name.

### Entity Mapping: Group Resolution
This diagram illustrates how `policy.json` groups are resolved into specific capability sets.

```mermaid
graph LR
    subgraph "policy.json [crates/nono-cli/data/policy.json]"
        G1["'deny_credentials'"]
        G2["'system_read_macos'"]
    end

    subgraph "CodeEntities"
        FilesystemConfig["FilesystemConfig [crates/nono-cli/src/profile/mod.rs]"]
        GroupsConfig["GroupsConfig [crates/nono-cli/data/nono-profile.schema.json]"]
    end

    subgraph "nono-core Capabilities"
        Read["FsCapability::Read"]
        Deny["FsCapability::Deny"]
    end

    G1 --> GroupsConfig
    G2 --> GroupsConfig
    GroupsConfig --> FilesystemConfig
    FilesystemConfig --> Deny
    FilesystemConfig --> Read
```
Sources: [crates/nono-cli/data/policy.json:7-32](), [crates/nono-cli/data/policy.json:145-186](), [crates/nono-cli/src/profile/mod.rs:133-178]()

*   **Platform Awareness**: Groups can be platform-specific using the `platform` field (e.g., `macos` or `linux`) [crates/nono-cli/data/policy.json:38-38](), [crates/nono-cli/data/policy.json:54-54]().
*   **Required Groups**: Certain groups, like `deny_credentials`, are marked `required: true` and are applied to all profiles by default [crates/nono-cli/data/policy.json:9-9]().
*   **Bypass Protection**: Profiles can explicitly override deny rules where permitted by system boundaries [crates/nono-cli/src/profile/mod.rs:1-172]().

For details, see [Group-Based Policy Engine](#4.2).

## Security and Environment Configuration

Beyond filesystem and network access, profiles control the execution environment and process-level isolation.

*   **Environment Sanitization**: `EnvironmentConfig` controls which variables are passed to the child, including allowlists, denylists, and explicit variable settings [crates/nono-cli/data/nono-profile.schema.json:65-71]().
*   **Security Isolation**: `SecurityConfig` defines isolation modes such as signal handling and process visibility [crates/nono-cli/data/nono-profile.schema.json:29-32]().
*   **Credential Capture**: Profiles define `credential_capture` and `credential_providers` for supervisor-mediated credential injection via the network proxy [crates/nono-cli/src/profile/mod.rs:10-13](), [crates/nono-cli/data/nono-profile.schema.json:132-145]().
*   **Tool Sandbox**: The `command_policies` section enables fine-grained control over specific command invocations [crates/nono-cli/data/nono-profile.schema.json:72-75]().

For details, see [Environment and Security Configuration](#4.3).

## Key Components Summary

| Component | Code Reference | Responsibility |
| :--- | :--- | :--- |
| **Profile** | [crates/nono-cli/src/profile/mod.rs:39-50]() | Top-level configuration object for a sandbox session. |
| **FilesystemConfig** | [crates/nono-cli/src/profile/mod.rs:133-172]() | Rules for files, directories, and AF_UNIX sockets. |
| **ProfileMeta** | [crates/nono-cli/src/profile/mod.rs:38-50]() | Metadata including name, version, and author. |
| **Built-in Profiles** | [crates/nono-cli/src/profile/builtin.rs:8-16]() | Retrieval of embedded profiles like `default`. |

Sources: [crates/nono-cli/src/profile/mod.rs:38-172](), [crates/nono-cli/src/profile/builtin.rs:8-16](), [crates/nono-cli/data/nono-profile.schema.json:1-150](), [crates/nono-cli/data/policy.json:1-10]()

---

# Page: Profile Schema and Lifecycle

# Profile Schema and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/data/nono-profile.schema.json](crates/nono-cli/data/nono-profile.schema.json)
- [crates/nono-cli/data/profile-authoring-guide.md](crates/nono-cli/data/profile-authoring-guide.md)
- [crates/nono-cli/src/profile/mod.rs](crates/nono-cli/src/profile/mod.rs)
- [crates/nono-cli/src/profile_cmd.rs](crates/nono-cli/src/profile_cmd.rs)
- [crates/nono-cli/src/profile_save_runtime.rs](crates/nono-cli/src/profile_save_runtime.rs)
- [crates/nono-cli/tests/manifest_roundtrip.rs](crates/nono-cli/tests/manifest_roundtrip.rs)
- [crates/nono-cli/tests/profile_cli.rs](crates/nono-cli/tests/profile_cli.rs)
- [crates/nono-cli/tests/schema_shape.rs](crates/nono-cli/tests/schema_shape.rs)

</details>



This page covers the core profile architecture in `nono`, detailing the `Profile` struct, JSONC serialization format, multi-level inheritance via `extends`, platform-specific overrides, runtime variable expansion (`$WORKDIR`, `$HOME`, `$XDG_*`), implicit default group merging, and the `finalize_profile` resolution pipeline along with schema-shape validation tests.

## Profile Schema and JSONC Format

Profiles provide named capability configurations for sandboxed processes `[crates/nono-cli/src/profile/mod.rs:1-5]()`. They are authored in **JSONC** (JSON with Comments), allowing inline documentation and trailing commas `[crates/nono-cli/data/profile-authoring-guide.md:3-10]()`.

The root structure is defined by the `Profile` struct and backed by the canonical schema at `crates/nono-cli/data/nono-profile.schema.json` `[crates/nono-cli/data/nono-profile.schema.json:1-126]()`. Key configuration blocks include:

| Section | Struct/Type | Purpose |
| :--- | :--- | :--- |
| `meta` | `ProfileMeta` | Profile metadata (name, version, description, author) `[crates/nono-cli/src/profile/mod.rs:38-50]()` |
| `extends` | `OneOf<String, Vec<String>>` | Base profile inheritance chain `[crates/nono-cli/data/nono-profile.schema.json:13-24]()` |
| `groups` | `GroupsConfig` | Inclusion and exclusion of policy groups from `policy.json` `[crates/nono-cli/data/nono-profile.schema.json:33-36]()` |
| `filesystem` | `FilesystemConfig` | Path-based read, write, allow, and AF_UNIX socket rules `[crates/nono-cli/src/profile/mod.rs:132-172]()` |
| `network` | `NetworkConfig` | Proxy settings, domain allowlists, and port binding rules `[crates/nono-cli/data/nono-profile.schema.json:45-48]()` |
| `security` | `SecurityConfig` | Process-level isolation modes (signal, IPC, process info) `[crates/nono-cli/data/nono-profile.schema.json:29-32]()` |
| `platform_overrides` | `HashMap<String, Profile>` | Per-OS patches applied after inheritance resolution `[crates/nono-cli/data/nono-profile.schema.json:141-143]()` |

### Conditional Path Deserialization
Path vectors (such as `filesystem.allow`, `filesystem.read`, etc.) support conditional compilation rules directly inside the JSON via a custom deserializer `deserialize_conditional_string_vec` `[crates/nono-cli/src/profile/mod.rs:79-130]()`. Entries can be plain strings or objects containing a `when` predicate evaluated against the current runtime host environment `[crates/nono-cli/src/profile/mod.rs:103-121]().`

Sources: [crates/nono-cli/src/profile/mod.rs:38-172](), [crates/nono-cli/data/nono-profile.schema.json:1-126](), [crates/nono-cli/data/profile-authoring-guide.md:1-123]()

## Multi-Level Inheritance and Platform Overrides

Profiles support inheritance via the `extends` field, which accepts either a single string or an array of base profile names `[crates/nono-cli/data/nono-profile.schema.json:13-24]()`.

### Inheritance Semantics
1. **Max Depth:** Inheritance chains are traversed up to a maximum depth of 10 `[crates/nono-cli/data/profile-authoring-guide.md:57]()`.
2. **Left-to-Right Merging:** When an array of bases is specified, they are merged left-to-right before the child profile is applied `[crates/nono-cli/data/nono-profile.schema.json:23-24]()`. Shared transitive bases are deduplicated so each profile is resolved at most once `[crates/nono-cli/data/nono-profile.schema.json:23-24]()`.
3. **Field Merge Rules:**
   * **Scalars:** Child values override base values `[crates/nono-cli/data/profile-authoring-guide.md:64]`.
   * **Arrays:** Child items are appended to base items and deduplicated (e.g., `filesystem.allow`, `groups.include`) `[crates/nono-cli/data/profile-authoring-guide.md:65]`.
   * **Maps:** Child keys are merged into the base map; matching keys take child values (e.g., `env_credentials`, `hooks`) `[crates/nono-cli/data/profile-authoring-guide.md:66]`.

### Platform Overrides
The `platform_overrides` block allows a profile to apply OS-specific patches (`macos`, `linux`, `windows`) after inheritance resolution `[crates/nono-cli/data/profile-authoring-guide.md:71-96]()`. Only the block matching the current host operating system is merged into the active profile. Nesting `extends` or another `platform_overrides` inside an override block is prohibited and yields a parse error `[crates/nono-cli/data/profile-authoring-guide.md:98]()`.

**Profile Resolution Pipeline**
```mermaid
graph TD
    A["ProfileJSONCFile"] -->|"Load"| B["ProfileStruct"]
    C["BaseProfileExtends"] -->|"MergeLeftToRight"| B
    D["PlatformOverrides"] -->|"ApplyCurrentOS"| B
    B -->|"finalize_profile"| E["PreparedSandbox"]
    E -->|"ApplyToEngine"| F["CapabilitySet"]

    subgraph NaturalLanguageSpace
        A
        C
        D
    end

    subgraph CodeEntitySpace
        B
        E
        F
    end
```
Sources: [crates/nono-cli/data/nono-profile.schema.json:13-24](), [crates/nono-cli/data/profile-authoring-guide.md:47-101]()

## Variable Expansion and Runtime Paths

Profile paths and arguments support dynamic variable expansion prior to sandbox setup `[crates/nono-cli/data/profile-authoring-guide.md:9-10]()`:
* `$HOME`: The user's home directory.
* `$WORKDIR`: The active working directory of the sandbox session.
* `$XDG_CONFIG_HOME`: Standard configuration base directory (`~/.config` if unset).
* `$NONO_CONFIG`: Internal configuration store directory.
* `$NONO_PACKAGES`: Directory where registry packs are installed.

Sources: [crates/nono-cli/data/profile-authoring-guide.md:7-12]()

## Finalization Pipeline and Schema-Shape Tests

The `finalize_profile` pipeline transforms the raw, inherited profile configuration into an executable security specification (`CapabilitySet` and related runtime state).

### Finalization Steps
1. **Variable Expansion:** All path strings and `command_args` undergo environment variable interpolation `[crates/nono-cli/data/profile-authoring-guide.md:9-10]()`.
2. **Group Resolution:** The engine resolves `groups.include` entries against policy definitions while omitting excluded groups `[crates/nono-cli/data/profile-authoring-guide.md:102-110]()`.
3. **Credential Verification:** Credential providers and route definitions are validated for structural and logical consistency `[crates/nono-cli/src/profile/mod.rs:18-20]()`.
4. **Deduplication and Conflict Checks:** Path grants are collapsed, and overlapping rules are validated.

### Schema-Shape Validation Tests
To protect against accidental regression or structural drift (such as reintroducing legacy patch namespaces or incorrect security subkeys), canonical schema tests run against `crates/nono-cli/data/nono-profile.schema.json` `[crates/nono-cli/tests/schema_shape.rs:1-6]`. These tests assert that top-level profile properties and sub-schemas (`NetworkConfig`, `Profile`) exactly match the Rust type models defined in the codebase `[crates/nono-cli/tests/schema_shape.rs:60-126]()`.

**Entity Association Diagram**
```mermaid
graph LR
    CLI["CLIUserInterface"] -->|"nono profile validate"| Validator["jsonschema::validator_for"]
    Validator -->|"Check Schema"| Schema["nono-profile.schema.json"]
    Schema -->|"Assert Properties"| Tests["schema_shape.rs"]

    subgraph "Test Space"
        Tests
        Validator
    end

    subgraph "Definition Space"
        Schema
    end
```
Sources: [crates/nono-cli/tests/schema_shape.rs:1-126](), [crates/nono-cli/data/nono-profile.schema.json:1-143]()

---

# Page: Group-Based Policy Engine

# Group-Based Policy Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/data/policy.json](crates/nono-cli/data/policy.json)
- [crates/nono-cli/src/policy.rs](crates/nono-cli/src/policy.rs)
- [crates/nono-cli/src/profile/builtin.rs](crates/nono-cli/src/profile/builtin.rs)
- [docs/cli/features/profile-authoring.mdx](docs/cli/features/profile-authoring.mdx)
- [docs/cli/features/profiles-groups.mdx](docs/cli/features/profiles-groups.mdx)
- [tests/integration/test_bypass_protection.sh](tests/integration/test_bypass_protection.sh)
- [tests/integration/test_exec_strategy.sh](tests/integration/test_exec_strategy.sh)
- [tests/integration/test_policy_queries.sh](tests/integration/test_policy_queries.sh)
- [tests/integration/test_sensitive_paths.sh](tests/integration/test_sensitive_paths.sh)

</details>



The Group-Based Policy Engine is the core component of the `nono-cli` that translates abstract security requirements into concrete, platform-specific capabilities. It manages the `policy.json` system, which defines reusable sets of allow/deny rules, platform-specific overrides, and the base profiles that govern sandbox execution.

## Policy Resolution Architecture

The engine functions as a pipeline that takes a list of requested group names and transforms them into a unified `CapabilitySet`. This process includes platform detection, recursive inclusion of required groups, and the enforcement of mandatory security blocks.

### Natural Language to Code Entity Mapping: Resolution Pipeline

This diagram illustrates how user-facing group names (e.g., "default") are resolved through the policy system into internal Rust data structures.

"Policy Resolution Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Use default profile'"]
        GroupName["'system_read_macos'"]
    end

    subgraph "Code Entity Space (crates/nono-cli/src/policy.rs)"
        PolicyStruct["Policy Struct"]
        GroupStruct["Group Struct"]
        ProfileDef["ProfileDef Struct"]
        ResolveFunc["resolve_policy_groups()"]
    end

    subgraph "Core Capability Space (crates/nono/src/capability.rs)"
        CapSet["CapabilitySet"]
        FsCap["FsCapability"]
    end

    UserIntent --> ProfileDef
    ProfileDef -- "groups.include" --> GroupName
    GroupName --> PolicyStruct
    PolicyStruct -- "HashMap lookup" --> GroupStruct
    GroupStruct --> ResolveFunc
    ResolveFunc -- "Filter by current_platform()" --> CapSet
    CapSet -- "contains" --> FsCap
```
Sources: [crates/nono-cli/src/policy.rs:21-29](), [crates/nono-cli/src/policy.rs:41-60](), [crates/nono-cli/src/policy.rs:113-152]()

## The policy.json Schema

The `policy.json` file is the central database for the policy engine, compiled into the binary via `include_str!`. It contains metadata, group definitions, and built-in profile definitions.

### Group Structure
A `Group` defines a collection of filesystem paths and behaviors. Groups can be restricted to specific platforms using the `platform` field or marked as `required` to prevent them from being excluded by user profiles.

| Field | Type | Description |
| :--- | :--- | :--- |
| `description` | `String` | Human-readable explanation of the group's purpose. |
| `platform` | `Option<String>` | If set (e.g., "macos", "linux"), the group only applies on that OS. |
| `required` | `bool` | If true, the group cannot be removed via profile exclusions. |
| `allow` | `AllowOps` | Paths granted `read`, `write`, or `readwrite` access. |
| `deny` | `DenyOps` | Paths denied `access` or specific operations like `unlink`. |
| `symlink_pairs`| `HashMap` | macOS-specific mapping of symlinks to real targets (e.g., `/etc` to `/private/etc`). |

Sources: [crates/nono-cli/src/policy.rs:41-60](), [crates/nono-cli/data/policy.json:6-34]()

### Platform-Specific Groups
The engine uses platform suffixes and explicit platform fields to handle OS differences. For example, `deny_keychains_macos` and `deny_keychains_linux` ensure that credential stores are blocked correctly regardless of the host environment. The engine filters these at resolution time using `current_platform()`.

Sources: [crates/nono-cli/data/policy.json:35-63](), [crates/nono-cli/src/policy.rs:198-204]()

## Capability Resolution Pipeline

The resolution process is handled by `resolve_policy_groups`. It follows a strict sequence to ensure security invariants:

1.  **Platform Filtering**: The engine identifies the current OS via `current_platform()`.
2.  **Mandatory Inclusion**: All groups marked `required: true` in `policy.json` are added to the active set, even if not explicitly requested by the profile [crates/nono-cli/data/policy.json:9]().
3.  **Expansion**: Group names requested in a profile's `groups.include` section are looked up in the `Policy` struct [crates/nono-cli/src/policy.rs:25]().
4.  **Platform Validation**: If a group has a `platform` field, it is skipped if it doesn't match the current OS.
5.  **Capability Generation**:
    *   `allow` blocks are converted into `FsCapability` objects with `CapabilitySource::Group(name)`.
    *   `deny` blocks are registered as `FsCapability` with `AccessMode::Deny` for validation against user-provided grants.

### Natural Language to Code Entity Mapping: Capability Source Tracking

"Capability Source Attribution"
```mermaid
graph LR
    subgraph "Natural Language Source"
        CLI["--allow /tmp"]
        Prof["profile.filesystem.allow"]
        Pol["policy.json Group"]
        Sys["Internal System Path"]
    end

    subgraph "Code Entity: CapabilitySource (crates/nono/src/capability.rs)"
        UserSource["CapabilitySource::User"]
        ProfileSource["CapabilitySource::Profile"]
        GroupSource["CapabilitySource::Group(String)"]
        SystemSource["CapabilitySource::System"]
    end

    subgraph "Code Entity: FsCapability"
        FSCap["FsCapability.source"]
    end

    CLI --> UserSource
    Prof --> ProfileSource
    Pol --> GroupSource
    Sys --> SystemSource

    UserSource --> FSCap
    ProfileSource --> FSCap
    GroupSource --> FSCap
    SystemSource --> FSCap
```
Sources: [crates/nono-cli/src/policy.rs:8-10]()

## Security Protections and Validation

### Bypass Protection
Groups like `deny_credentials` and `deny_shell_configs` are marked `required: true`. This ensures that sensitive paths (e.g., `~/.ssh`, `~/.aws`, `~/.zshrc`) are always denied unless a user explicitly uses `bypass_protection` or the `--bypass-protection` CLI flag [crates/nono-cli/data/policy.json:7-34]().

### Deny-Overlap Validation
When a user explicitly grants access to a path (e.g., via `--allow-cwd`) that overlaps with a `deny` rule in a required group, the engine performs overlap validation.
*   **Linux (Landlock)**: Landlock cannot enforce a deny under an allow. To maintain security, the engine re-runs validation after merging CLI arguments. If an overlap is found (e.g., granting `$HOME` while `~/.ssh` is denied), the sandbox fails to initialize.
*   **macOS (Seatbelt)**: The Seatbelt backend enforces deny-within-allow natively. However, the policy engine still tracks these to provide diagnostic information in `nono why`.

### macOS Symlink Handling
On macOS, many system paths are symlinks (e.g., `/etc` -> `/private/etc`). The policy engine uses `symlink_pairs` in groups like `system_read_macos` to ensure that both the symlink and the real target are handled correctly by the sandbox backend, preventing bypasses via path aliasing [crates/nono-cli/data/policy.json:186-191]().

## Resolution Pipeline Functions

| Function | File Path | Role |
| :--- | :--- | :--- |
| `current_platform` | `crates/nono-cli/src/policy.rs` | Returns "macos" or "linux" based on the build target. |
| `get_builtin` | `crates/nono-cli/src/profile/builtin.rs` | Retrieves a `Profile` definition from the compiled-in `policy.json`. |
| `resolve_policy_groups` | `crates/nono-cli/src/policy.rs` | The main entry point for transforming group names into a `CapabilitySet`. |
| `to_raw_profile` | `crates/nono-cli/src/policy.rs` | Converts a `ProfileDef` from `policy.json` into a standard `Profile` struct [crates/nono-cli/src/policy.rs:159-191](). |

Sources: [crates/nono-cli/src/policy.rs:159-191](), [crates/nono-cli/src/profile/builtin.rs:8-11]()

---

# Page: Environment and Security Configuration

# Environment and Security Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/config/user.rs](crates/nono-cli/src/config/user.rs)
- [crates/nono-cli/src/exec_strategy/env_sanitization.rs](crates/nono-cli/src/exec_strategy/env_sanitization.rs)
- [crates/nono-cli/tests/env_vars.rs](crates/nono-cli/tests/env_vars.rs)
- [crates/nono/src/env_glob.rs](crates/nono/src/env_glob.rs)
- [docs/cli/features/environment.mdx](docs/cli/features/environment.mdx)

</details>



This page covers the environment sanitization pipeline, glob matching semantics, user configuration file loading, and OS-level security constraints managed by `nono`. 

The configuration architecture is divided into two primary subsystems: `EnvironmentConfig`, which handles environment variable filtering, blocklists, and static injections, and `SecurityConfig`, which governs signal propagation, process visibility, capability elevation, and user-level settings.

---

## Environment Configuration and Glob Matching

The `EnvironmentConfig` structure regulates which environment variables are passed from the host shell into the sandboxed process. By default, processes inherit host variables, but strict production profiles employ allow-lists, deny-lists, and variable sanitization.

### Glob Pattern Grammar
Environment variable filtering and redaction share a unified pattern grammar implemented in `nono/src/env_glob.rs` [crates/nono/src/env_glob.rs:1-22](). The grammar is deliberately minimal to prevent ambiguity:
* `*` is the sole wildcard, matching any run of zero or more characters [crates/nono/src/env_glob.rs:19-21]().
* Matching is anchored to the full string; an un-wildcarded pattern requires an exact match [crates/nono/src/env_glob.rs:20-22]().
* Byte-exact matching is performed; case-insensitivity is achieved by lowercasing both sides prior to evaluation when `case_insensitive_vars` is enabled [crates/nono/src/env_glob.rs:36-38]().

```rust
pub fn env_var_glob_matches(pattern: &str, text: &str) -> bool { ... }
```
*(See implementation details in `[crates/nono/src/env_glob.rs:39-68]()`)*

Sources: [crates/nono/src/env_glob.rs:1-68](), [docs/cli/features/environment.mdx:36-65]()

---

## Environment Sanitization at Exec Time

When an execution strategy prepares a container or sandboxed child process, it enforces a multi-layer sanitization process to strip dangerous injection vectors before evaluating profile rules [crates/nono-cli/src/exec_strategy/env_sanitization.rs:3-8]().

### Sanitization Pipeline
1. **Inherited Filtering**: Variables are evaluated against `allow_vars` and `deny_vars` patterns [docs/cli/features/environment.mdx:12-18](). `deny_vars` always takes precedence over `allow_vars` [docs/cli/features/environment.mdx:134-145]().
2. **Dangerous Blocklist**: Regardless of allow-lists, `is_dangerous_env_var` strips linker, shell, and interpreter injection vectors [crates/nono-cli/src/exec_strategy/env_sanitization.rs:17-49]().
3. **Static Injection (`set_vars`)**: Explicit operator-defined variables are injected after filtering, subject to key validation (`validate_set_vars`) [docs/cli/features/environment.mdx:153-164]().
4. **Credential Injection**: `nono-proxy` injected credentials (`env_credentials`) take final priority, overriding collisions [docs/cli/features/environment.mdx:91-108]().

### Dangerous Variable Blocklist
The function `is_dangerous_env_var` blocks execution-hijacking variables across several runtimes:
* **Linker Injection**: `LD_PRELOAD`, `DYLD_INSERT_LIBRARIES`, and any variable starting with `LD_` or `DYLD_` [crates/nono-cli/src/exec_strategy/env_sanitization.rs:18-63]().
* **Shell & Interpreter Hooks**: `BASH_ENV`, `PROMPT_COMMAND`, `IFS`, `PYTHONPATH`, `NODE_OPTIONS`, `PERL5OPT`, `RUBYOPT`, and `JAVA_TOOL_OPTIONS` [crates/nono-cli/src/exec_strategy/env_sanitization.rs:19-46]().
* **Secret Management Tokens**: 1Password meta-credentials such as `OP_SERVICE_ACCOUNT_TOKEN` and `OP_SESSION_*` [crates/nono-cli/src/exec_strategy/env_sanitization.rs:51-58]().

Entity Mapping: Environment Policy to Sanitization Code
```mermaid
graph TD
    subgraph "Natural Language Space (Profile & Shell)"
        A["environment.allow_vars"]
        B["environment.deny_vars"]
        C["environment.set_vars"]
        D["HostEnvironment"]
    end

    subgraph "Code Entity Space (env_sanitization.rs)"
        E["matches_env_var_patterns()"]
        F["is_dangerous_env_var()"]
        G["is_loader_injection_env_var()"]
        H["validate_set_vars()"]
        I["PreparedChildEnvironment"]
    end

    D --> E
    A --> E
    B --> E
    E --> F
    F --> G
    C --> H
    F -.->|"Drops Match"| I
    H -.->|"Injects Valid Keys"| I
    E --> I
```
Sources: [crates/nono-cli/src/exec_strategy/env_sanitization.rs:1-171](), [docs/cli/features/environment.mdx:10-148]()

---

## Security Configuration and Process Isolation

The `SecurityConfig` section of profile definitions coordinates OS-level isolation primitives.

### Isolation Modes
* **Signal Mode**: Restricts or allows sandboxed processes from sending POSIX signals (`kill`, `sigqueue`) to processes outside their designated supervisor subtree [crates/nono-cli/data/profile-authoring-guide.md:87]().
* **Process Info Mode**: Mediates visibility into system process tables (`/proc` on Linux, `sysctl` on macOS) to prevent process enumeration attacks [crates/nono-cli/data/profile-authoring-guide.md:87]().
* **Capability Elevation**: Explicitly gates the capability to invoke `setuid`, `setgid`, or acquire privileged Linux capabilities [crates/nono-cli/data/profile-authoring-guide.md:87]().

Sources: [crates/nono-cli/data/nono-profile.schema.json:29-56]()

---

## User Configuration Files

User-level overrides, UI preferences, redaction policies, and trusted keys are loaded from `$XDG_CONFIG_HOME/nono/config.toml` (defaulting to `~/.config/nono/config.toml`) [crates/nono-cli/src/config/user.rs:1-12]().

### Redaction Settings and ScrubPolicy
The `RedactionSettings` struct translates user configuration rules into a `nono::ScrubPolicy` object used for auditing and log scrubbing [crates/nono-cli/src/config/user.rs:50-72]().

```rust
impl RedactionSettings {
    pub fn to_scrub_policy(&self) -> Result<nono::ScrubPolicy> { ... }
}
```
*(See implementation details in `[crates/nono-cli/src/config/user.rs:74-107]()`)*

Entity Mapping: User Configuration to Scrub Policy
```mermaid
graph TD
    subgraph "Natural Language Space (config.toml)"
        A["[redaction] extra_flags"]
        B["[redaction] extra_headers"]
        C["[redaction] unsafe_redaction_overrides"]
    end

    subgraph "Code Entity Space (user.rs & scrub.rs)"
        D["UserConfig"]
        E["RedactionSettings"]
        F["RedactionSettings::to_scrub_policy()"]
        G["nono::ScrubPolicy"]
    end

    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
```
Sources: [crates/nono-cli/src/config/user.rs:1-108]()

---

# Page: Network Proxy and Credential Injection

# Network Proxy and Credential Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/proxy_command.rs](crates/nono-cli/src/proxy_command.rs)
- [crates/nono-proxy/README.md](crates/nono-proxy/README.md)
- [crates/nono-proxy/src/connect.rs](crates/nono-proxy/src/connect.rs)
- [crates/nono-proxy/src/external.rs](crates/nono-proxy/src/external.rs)
- [crates/nono-proxy/src/lib.rs](crates/nono-proxy/src/lib.rs)

</details>



The `nono-proxy` component is a high-performance network interceptor that provides two critical security functions: **Credential Injection** and **L7 Endpoint Policy Enforcement**. By acting as a local reverse proxy, it allows sandboxed agents to communicate with external APIs (like OpenAI or Anthropic) using "phantom tokens" while the real secrets remain securely stored outside the sandbox [crates/nono-proxy/README.md:1-8]().

### System Overview

The proxy server binds to a local ephemeral port and handles traffic in three distinct modes [crates/nono-proxy/src/lib.rs:3-16]():
1. **CONNECT tunnel (`connect`)** — Host-filtered HTTPS tunnelling where TLS is end-to-end [crates/nono-proxy/src/connect.rs:1-11]().
2. **Reverse proxy (`reverse`)** — Credential injection for API calls, forwarding requests upstream [crates/nono-proxy/src/lib.rs:9-11]().
3. **External proxy (`external`)** — Enterprise proxy passthrough chaining CONNECT requests [crates/nono-proxy/src/external.rs:1-6]().

#### Proxy Data Flow and Code Entities

The following diagram illustrates how natural language concepts map to specific code entities within the `nono-proxy` crate and how they interact during a request lifecycle.

```mermaid
graph TD
    subgraph "Natural-Language-Space"
        ["UserNetworkPolicy"] -- "defines" --> ["NetworkPolicyConfig"]
        ["PhantomToken"] -- "sent-by" --> ["SandboxedClient"]
        ["RealAPISecret"] -- "stored-in" --> ["CredentialStore"]
    end

    subgraph "Code-Entity-Space-(nono-proxy)"
        PC["ProxyConfig [crates/nono-proxy/src/config.rs]"]
        CS["CredentialStore [crates/nono-proxy/src/credential.rs]"]
        ConnectHandler["handle_connect [crates/nono-proxy/src/connect.rs]"]
        ExternalHandler["connect_via_proxy [crates/nono-proxy/src/external.rs]"]
    end

    ["NetworkPolicyConfig"] --> PC
    PC --> CS
    ConnectHandler --> CS
    ExternalHandler --> PC
    ["SandboxedClient"] -.-> ConnectHandler
    ["CredentialStore"] -.-> CS
```
Sources: [crates/nono-proxy/src/lib.rs:1-45](), [crates/nono-proxy/src/connect.rs:45-57](), [crates/nono-proxy/src/external.rs:34-39](), [crates/nono-proxy/README.md:1-24]()

---

### Proxy Server Architecture

The proxy server is the entry point for all sandboxed network traffic. It can be initialized via the CLI standalone command [crates/nono-cli/src/proxy_command.rs:27-46]() or embedded within the supervisor runtime [crates/nono-proxy/src/lib.rs:41-53](). It enforces session token authentication and connection dispatch [crates/nono-proxy/src/lib.rs:3-16]().

For details, see [Proxy Server Architecture](#5.1).

Sources: [crates/nono-cli/src/proxy_command.rs:27-144](), [crates/nono-proxy/src/lib.rs:1-54]()

---

### Credential Management and Injection Modes

`nono` uses the **Phantom Token Pattern** to keep secrets out of the sandbox [crates/nono-proxy/README.md:21-23](). The agent sees a session-specific "phantom" token in its environment, which the proxy validates and swaps for the real secret at egress.

For details, see [Credential Management and Injection Modes](#5.2).

Sources: [crates/nono-proxy/README.md:17-24](), [crates/nono-proxy/src/lib.rs:49-54]()

---

### Network Policy and L7 Endpoint Rules

Network access is governed by host filtering rules, enterprise proxy chaining, and cloud metadata protection [crates/nono-proxy/src/connect.rs:1-12](), [crates/nono-proxy/src/external.rs:1-6](). The proxy validates targets against allowlists and hardcoded deny lists before routing traffic [crates/nono-proxy/README.md:17-20]().

For details, see [Network Policy and L7 Endpoint Rules](#5.3).

Sources: [crates/nono-proxy/src/connect.rs:45-98](), [crates/nono-proxy/src/external.rs:176-198]()

---

### TLS Interception

To perform L7 filtering and credential injection on HTTPS traffic, the proxy supports optional TLS interception handlers and upstream connection pooling [crates/nono-proxy/src/lib.rs:37-43]().

#### Interception Logic and Code Entities

```mermaid
graph LR
    subgraph "Interception-Components"
        ExtProxy["ExternalProxyModule [crates/nono-proxy/src/external.rs]"]
        ConnectModule["ConnectModule [crates/nono-proxy/src/connect.rs]"]
        ServerModule["ServerModule [crates/nono-proxy/src/server.rs]"]
    end

    subgraph "Connection-Flow"
        Client["SandboxedClient"]
        ProxyListener["ProxyListener"]
        UpstreamAPI["API-Upstream"]
    end

    Client -- "TLS-Tunnel" --> ProxyListener
    ProxyListener -- "Dispatch" --> ConnectModule
    ConnectModule -- "Passthrough" --> ExtProxy
    ExtProxy -- "UpstreamConn" --> UpstreamAPI
```
Sources: [crates/nono-proxy/src/connect.rs:1-12](), [crates/nono-proxy/src/external.rs:1-10](), [crates/nono-proxy/src/lib.rs:40-44]()

For details, see [TLS Interception](#5.4).

Sources: [crates/nono-proxy/src/connect.rs:1-57](), [crates/nono-proxy/src/external.rs:34-104]()

---

# Page: Proxy Server Architecture

# Proxy Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/data/network-policy.json](crates/nono-cli/data/network-policy.json)
- [crates/nono-cli/src/network_policy.rs](crates/nono-cli/src/network_policy.rs)
- [crates/nono-proxy/src/config.rs](crates/nono-proxy/src/config.rs)
- [crates/nono-proxy/src/connect.rs](crates/nono-proxy/src/connect.rs)
- [crates/nono-proxy/src/credential.rs](crates/nono-proxy/src/credential.rs)
- [crates/nono-proxy/src/external.rs](crates/nono-proxy/src/external.rs)
- [crates/nono-proxy/src/forward.rs](crates/nono-proxy/src/forward.rs)
- [crates/nono-proxy/src/jwt_phantom.rs](crates/nono-proxy/src/jwt_phantom.rs)
- [crates/nono-proxy/src/lib.rs](crates/nono-proxy/src/lib.rs)
- [crates/nono-proxy/src/line_reader.rs](crates/nono-proxy/src/line_reader.rs)
- [crates/nono-proxy/src/oauth_capture/mod.rs](crates/nono-proxy/src/oauth_capture/mod.rs)
- [crates/nono-proxy/src/oauth_capture/persist.rs](crates/nono-proxy/src/oauth_capture/persist.rs)
- [crates/nono-proxy/src/oauth_capture/rewrite.rs](crates/nono-proxy/src/oauth_capture/rewrite.rs)
- [crates/nono-proxy/src/reverse.rs](crates/nono-proxy/src/reverse.rs)
- [crates/nono-proxy/src/route.rs](crates/nono-proxy/src/route.rs)
- [crates/nono-proxy/src/server.rs](crates/nono-proxy/src/server.rs)
- [crates/nono-proxy/src/tls_intercept/h2_forward.rs](crates/nono-proxy/src/tls_intercept/h2_forward.rs)
- [crates/nono-proxy/src/tls_intercept/h2_probe.rs](crates/nono-proxy/src/tls_intercept/h2_probe.rs)
- [crates/nono-proxy/src/tls_intercept/handle.rs](crates/nono-proxy/src/tls_intercept/handle.rs)
- [crates/nono-proxy/src/tls_intercept/http1.rs](crates/nono-proxy/src/tls_intercept/http1.rs)
- [crates/nono-proxy/src/tls_intercept/websocket.rs](crates/nono-proxy/src/tls_intercept/websocket.rs)

</details>



The `nono-proxy` component is a high-performance, security-focused intercepting proxy designed to mediate all network traffic originating from sandboxed AI agents. It provides L7 visibility for credential injection and endpoint filtering while maintaining a transparent L4 tunnel for all other traffic.

Sources: [crates/nono-proxy/src/lib.rs:1-19]()

## Server Lifecycle and Startup

The proxy server lifecycle is managed via the `ProxyHandle` and `start` function [crates/nono-proxy/src/server.rs:52](), which control the initialization and execution of the background TCP listener loop.

### Initialization and Port Binding
Upon startup, the server binds to the IP address specified in `ProxyConfig::bind_addr` (defaulting to `127.0.0.1`) and `ProxyConfig::bind_port` [crates/nono-proxy/src/config.rs:30-36](). Specifying port `0` directs the OS to assign an ephemeral port [crates/nono-proxy/src/config.rs:34](), ensuring multiple `nono` sessions can run concurrently on the same host without port collisions. The actual assigned address is retrieved via `TcpListener::local_addr()` [crates/nono-proxy/src/server.rs:30-31]().

### Session Token Generation
Security is enforced via a session-specific token stored in `ProxyConfig::session_token` [crates/nono-proxy/src/config.rs:83-97](). When `require_auth` is enabled [crates/nono-proxy/src/config.rs:54-65](), incoming requests must present this token via the `Proxy-Authorization` header. This prevents unauthorized local processes from leveraging the proxy's credential injection capabilities. In sandboxed runs, nono generates 256 bits of cryptographic randomness [crates/nono-proxy/src/config.rs:89-91](); operators can override this using the standalone `--pass` flag [crates/nono-proxy/src/config.rs:88-89]().

### Startup Diagnostics
During initialization, the proxy loads configured credentials from system keystores or environment providers. Results are formatted into `ProxyDiagnostic` structures [crates/nono-proxy/src/credential.rs:170-174]() to surface missing secrets or configuration errors before the sandbox execution begins [crates/nono-proxy/src/credential.rs:15-16]().

Sources: [crates/nono-proxy/src/server.rs:1-35](), [crates/nono-proxy/src/config.rs:27-101](), [crates/nono-proxy/src/credential.rs:1-16]()

## Connection Dispatch Logic

The proxy operates a unified listener that inspects the first HTTP request line or method to categorize incoming TCP streams. The `classify_request_target` helper [crates/nono-proxy/src/server.rs:88-106]() distinguishes between forward-proxy absolute-form requests (`http://...` or `https://...`) and reverse-proxy origin-form requests (`/path`) [crates/nono-proxy/src/server.rs:71-79]().

### Dispatch Modes
Incoming connections are routed through four primary paths:
1.  **Transparent CONNECT (Mode 1)**: Handled by `handle_connect` [crates/nono-proxy/src/connect.rs:1-11]() for host-filtered L4 tunneling.
2.  **Reverse Proxy (Mode 2)**: Handled by `handle_reverse_proxy` [crates/nono-proxy/src/reverse.rs:86-135]() for path-prefix routing and credential injection.
3.  **Enterprise Passthrough (Mode 3)**: Chained through corporate upstream proxies via `external` handlers [crates/nono-proxy/src/external.rs:1-8]().
4.  **TLS Intercept (Mode 4)**: Handled by `handle_intercept_connect` [crates/nono-proxy/src/tls_intercept/handle.rs:1-12]() for L7 inspection on targeted domains.

Title: "Connection Dispatch Data Flow"
```mermaid
graph TD
    subgraph "Code Entity Space"
        TcpListener["TcpListener [server.rs]"]
        HandleConn["handle_connection() [server.rs]"]
        RequestTarget["classify_request_target() [server.rs]"]
        Mode1["handle_connect() [connect.rs]"]
        Mode2["handle_reverse_proxy() [reverse.rs]"]
        Mode3["handle_external_proxy() [external.rs]"]
        Mode4["handle_intercept_connect() [handle.rs]"]
    end

    Client["Sandboxed Client"] -->|TCP| TcpListener
    TcpListener --> HandleConn
    HandleConn --> RequestTarget
    RequestTarget -->|"CONNECT"| InterceptCheck{Requires Intercept?}
    InterceptCheck -->|Yes| Mode4
    InterceptCheck -->|No| ExtProxyCheck{External Proxy?}
    ExtProxyCheck -->|Yes| Mode3
    ExtProxyCheck -->|No| Mode1
    RequestTarget -->|"Absolute/Origin GET/POST"| Mode2
```
Sources: [crates/nono-proxy/src/server.rs:1-106](), [crates/nono-proxy/src/connect.rs:49-57](), [crates/nono-proxy/src/reverse.rs:86-135](), [crates/nono-proxy/src/tls_intercept/handle.rs:155-165]()

## Reverse Proxy and Credential Injection

The reverse proxy path intercepts requests sent to local service endpoints (`http://127.0.0.1:<port>/<service>/...`) and maps them to upstream APIs [crates/nono-proxy/src/reverse.rs:1-15]().

### Phantom Token Pattern
To prevent sandboxed code from accessing real API secrets, nono employs a phantom token pattern [crates/nono-proxy/src/reverse.rs:121-127]():
1.  The client sends the session token in place of the real API key.
2.  `handle_reverse_proxy` identifies the target service from the request path [crates/nono-proxy/src/reverse.rs:149-150]().
3.  The proxy validates the phantom token and looks up the real secret in the `CredentialStore` [crates/nono-proxy/src/reverse.rs:91-96]().
4.  The real credential is injected into the outgoing upstream request [crates/nono-proxy/src/reverse.rs:126-128]().

### Injection Modes
The `InjectMode` enum defines how credentials are merged into outbound requests [crates/nono-proxy/src/config.rs:13-25]():
*   `Header`: Injects into standard header keys like `Authorization` [crates/nono-proxy/src/credential.rs:38-43]().
*   `UrlPath`: Substitutes `{}` placeholders within URL paths [crates/nono-proxy/src/credential.rs:48-53]().
*   `QueryParam`: Appends or replaces query string parameters [crates/nono-proxy/src/credential.rs:56-61]().
*   `BasicAuth`: Encodes credentials as Base64 Basic authentication headers [crates/nono-proxy/src/credential.rs:91-95]().

Sources: [crates/nono-proxy/src/reverse.rs:1-135](), [crates/nono-proxy/src/config.rs:12-25](), [crates/nono-proxy/src/credential.rs:29-61]()

## Upstream Connection Pooling and Multiplexing

To optimize latency, `nono-proxy` manages upstream connections via the `UpstreamPool` and caching layers [crates/nono-proxy/src/pool.rs]() and [crates/nono-proxy/src/tls_intercept/mod.rs:23]().

### HTTP/1.1 and HTTP/2 Support
*   **HTTP/1.1**: Utilizes keep-alive connection pooling to reuse TCP sockets across sequential requests.
*   **HTTP/2**: Multiplexes concurrent streams over a single connection when `h2` is negotiated via ALPN in `forward_h2_connection` [crates/nono-proxy/src/tls_intercept/h2_forward.rs:56-67]().

Sources: [crates/nono-proxy/src/pool.rs](), [crates/nono-proxy/src/tls_intercept/h2_forward.rs:56-116]()

## WebSocket Tunneling and Upgrades

The proxy intercepts upgrade requests (such as WebSockets) during reverse proxy handling [crates/nono-proxy/src/reverse.rs:139-161](). Unrecognized or unconfigured upgrade attempts are rejected with `501 Not Implemented` [crates/nono-proxy/src/reverse.rs:151-161]() or `400 Bad Request` [crates/nono-proxy/src/reverse.rs:146-150](), preventing unmediated protocol tunneling outside of established safety policies.

Sources: [crates/nono-proxy/src/reverse.rs:139-165]()

## External Proxy Chaining

When deployed in enterprise environments requiring strict egress control, nono can chain outbound connections through an external corporate proxy [crates/nono-proxy/src/config.rs:119-122]().

### Configuration and Selection
`ExternalProxyConfig` specifies the upstream proxy endpoint and optional credentials [crates/nono-proxy/src/config.rs:122](). During `CONNECT` processing, the server evaluates whether target traffic must transit the external proxy or bypass it based on `no_proxy` rules [crates/nono-proxy/src/config.rs:132-138]().

Sources: [crates/nono-proxy/src/config.rs:119-143](), [crates/nono-proxy/src/external.rs:1-8]()

## Audit Trail and Visibility

Every connection attempt and L7 request generates security telemetry captured by `SharedAuditLog` [crates/nono-proxy/src/audit.rs]().

*   **L4 Auditing**: Records destination hosts, ports, and filter verdicts in `handle_connect` [crates/nono-proxy/src/connect.rs:85-98]().
*   **L7 Auditing**: Logs HTTP methods, request paths, response statuses, and associated route IDs [crates/nono-proxy/src/reverse.rs:64-84]().
*   **Hygiene**: Secret material and payload bodies are strictly redacted from audit records [crates/nono-proxy/src/credential.rs:126-150]().

Title: "Proxy Component Mapping"
```mermaid
graph LR
    subgraph "Natural Language Space"
        Config["Proxy Configuration"]
        Store["Credential Management"]
        Network["Network Policy"]
        Intercept["TLS Interception"]
        OAuth["OAuth Capture"]
    end

    subgraph "Code Entity Space"
        Config --> ProxyConfig["ProxyConfig [config.rs]"]
        Store --> CredStore["CredentialStore [credential.rs]"]
        Store --> RouteStore["RouteStore [route.rs]"]
        Network --> ResPolicy["ResolvedNetworkPolicy [network_policy.rs]"]
        Intercept --> CertCache["CertCache [cert_cache.rs]"]
        Intercept --> H2Cache["UpstreamH2Cache [tls_intercept/mod.rs]"]
        OAuth --> OAuthStore["OAuthCaptureStore [oauth_capture/mod.rs]"]
    end

    ProxyConfig --> RouteStore
    ResPolicy --> ProxyConfig
    CredStore --> LoadedCred["LoadedCredential [credential.rs]"]
    OAuthStore --> StoredToken["StoredOAuthToken [oauth_capture/mod.rs]"]
```
Sources: [crates/nono-proxy/src/audit.rs](), [crates/nono-proxy/src/config.rs:27-160](), [crates/nono-proxy/src/credential.rs:29-61](), [crates/nono-cli/src/network_policy.rs:97-107](), [crates/nono-proxy/src/route.rs:27-93]()

---

# Page: Credential Management and Injection Modes

# Credential Management and Injection Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/profile/credential_provider.rs](crates/nono-cli/src/profile/credential_provider.rs)
- [crates/nono-proxy/src/aws/endpoints.rs](crates/nono-proxy/src/aws/endpoints.rs)
- [crates/nono-proxy/src/aws/mod.rs](crates/nono-proxy/src/aws/mod.rs)
- [crates/nono-proxy/src/aws/route.rs](crates/nono-proxy/src/aws/route.rs)
- [crates/nono-proxy/src/aws/sign.rs](crates/nono-proxy/src/aws/sign.rs)
- [crates/nono-proxy/src/error.rs](crates/nono-proxy/src/error.rs)
- [crates/nono-proxy/src/forward.rs](crates/nono-proxy/src/forward.rs)
- [crates/nono-proxy/src/jwt_phantom.rs](crates/nono-proxy/src/jwt_phantom.rs)
- [crates/nono-proxy/src/oauth2.rs](crates/nono-proxy/src/oauth2.rs)
- [crates/nono-proxy/src/oauth_capture/mod.rs](crates/nono-proxy/src/oauth_capture/mod.rs)
- [crates/nono-proxy/src/oauth_capture/persist.rs](crates/nono-proxy/src/oauth_capture/persist.rs)
- [crates/nono-proxy/src/oauth_capture/rewrite.rs](crates/nono-proxy/src/oauth_capture/rewrite.rs)
- [crates/nono-proxy/src/test_env.rs](crates/nono-proxy/src/test_env.rs)
- [crates/nono-proxy/src/tls_intercept/h2_probe.rs](crates/nono-proxy/src/tls_intercept/h2_probe.rs)
- [docs/cli/features/sandboxed-oauth-logins.mdx](docs/cli/features/sandboxed-oauth-logins.mdx)

</details>



The `nono` proxy facilitates secure credential handling by preventing sensitive API keys from ever entering the sandboxed environment. This is achieved through the **Phantom Token Pattern**, where the agent process uses a non-sensitive session nonce, and the proxy transparently swaps it for a real credential before forwarding the request to the upstream provider.

## Phantom Token Pattern and Injection Modes

In reverse proxy mode, the proxy intercepts outgoing HTTP requests and injects credentials based on the `InjectMode` specified in the `RouteConfig` [crates/nono-proxy/src/config.rs](). The `LoadedCredential` struct encapsulates the materialized secret and its associated injection logic [crates/nono-proxy/src/credential.rs]().

### Injection Mode Variants
The system supports several `InjectMode` variants to accommodate different upstream API requirements [crates/nono-proxy/src/config.rs]():

| Mode | Description | Audit Mechanism |
| :--- | :--- | :--- |
| `Header` | Injects the credential into a specified HTTP header (e.g., `Authorization`). | `PhantomHeader` |
| `UrlPath` | Replaces a `{}` placeholder in the URL path with the credential. | `PhantomPath` |
| `QueryParam` | Appends or replaces a query parameter with the credential. | `PhantomQuery` |
| `BasicAuth` | Encodes the credential as a Base64 `Basic` auth header. | `PhantomHeader` |

**Data Flow: Phantom Token Replacement**
1. The sandboxed agent sends a request to `http://localhost:PORT/<service>/path` using a session token [crates/nono-proxy/src/reverse.rs]().
2. `handle_reverse_proxy` parses the service prefix and retrieves the `LoadedCredential` from the `CredentialStore` [crates/nono-proxy/src/reverse.rs]().
3. The proxy validates the incoming phantom token against the `session_token` [crates/nono-proxy/src/reverse.rs]().
4. The proxy materializes the real secret into the outgoing request. If it is a command-backed credential, `CmdCredentialRoute::materialize` is called [crates/nono-proxy/src/credential.rs]().

**Entity Association: Injection and Proxy Routing**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Sandboxed Agent Request"]
        B["Proxy Interception Layer"]
        C["Upstream API Target"]
    end

    subgraph "Code Entity Space"
        A --- D["handle_reverse_proxy"]
        B --- E["CredentialStore"]
        E --- F["LoadedCredential"]
        F --- G["InjectMode"]
        C --- H["UpstreamSpec"]
    end
```

**Sources:** [crates/nono-proxy/src/config.rs](), [crates/nono-proxy/src/credential.rs](), [crates/nono-proxy/src/reverse.rs]()

## Credential Sources and Resolution

`nono` supports multiple backend sources for retrieving credentials. These are defined in the `credential_key` field of a `CredentialDef` [crates/nono-cli/src/network_policy.rs]().

### Supported URI Schemes
*   **`env://<VAR>`**: Reads the credential from a host environment variable.
*   **`op://<vault>/<item>/<field>`**: Fetches secrets from 1Password using the `op` CLI.
*   **`apple-password://`**: (macOS) Retrieves credentials from the Apple Keychain.
*   **`bw://`**: Fetches secrets from Bitwarden.
*   **`cmd://`**: Executes a local command to retrieve a secret via a supervisor capture [crates/nono-proxy/src/credential.rs]().

### Credential Materialization
The `CmdCredentialRoute` handles credentials that are captured lazily. The supervisor captures the secret material (either a raw `Secret` string or a set of `Headers`) and materializes it into a `LoadedCredential` for a single request [crates/nono-proxy/src/credential.rs](). For AWS-specific routes, `sign_request` computes a fresh SigV4 signature by stripping incoming auth headers and resolving credentials via the Smithy `ProvideCredentials` trait [crates/nono-proxy/src/aws/sign.rs](). Re-signing specifically preserves non-auth `x-amz-*` headers like `X-Amz-Target` to ensure service compatibility [crates/nono-proxy/src/aws/sign.rs]().

**Sources:** [crates/nono-cli/src/network_policy.rs](), [crates/nono-proxy/src/credential.rs](), [crates/nono-proxy/src/aws/sign.rs]()

## OAuth2 Token Capture, Caching, and Persistence

For services requiring OAuth2, `nono` provides automated token management, response rewriting, and secure local persistence.

### OAuth Capture Store and Rewriting
The `OAuthCaptureStore` intercepts token endpoint responses, replaces real tokens with `nono_<64hex>` phantoms (or JWT-shaped phantoms via `jwt_shaped_phantom`), and stores the mapping in memory or an optional encrypted persistence file managed by `persist_tokens` and `load_persisted_tokens` [crates/nono-proxy/src/oauth_capture/mod.rs](), [crates/nono-proxy/src/jwt_phantom.rs](), [crates/nono-proxy/src/oauth_capture/persist.rs](). The `OAuthCaptureConfig` defines which endpoints should be intercepted for this process [crates/nono-proxy/src/config.rs](). Request bodies containing refresh tokens or nonces are similarly rewritten on egress via `OAuthCaptureStore::rewrite_request_body` [crates/nono-proxy/src/oauth_capture/rewrite.rs]().

### Token Caching
The `OAuth2Route` maintains a `TokenCache` to handle automatic refreshes, ensuring the sandboxed agent remains authenticated without handling refresh tokens [crates/nono-proxy/src/credential.rs](). The `TokenCache` uses a 30-second buffer (`EXPIRY_BUFFER_SECS`) before actual expiry to trigger a synchronous refresh via `TokenCache::get_or_refresh`, with graceful degradation to stale tokens if the token endpoint experiences transient outages [crates/nono-proxy/src/oauth2.rs]().

**Entity Association: OAuth2 Management**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["OAuth2 Provider"]
        B["Token Persistence Store"]
        C["API Request Router"]
    end

    subgraph "Code Entity Space"
        A --- D["OAuthCaptureConfig"]
        B --- E["OAuthCaptureStore"]
        C --- F["OAuth2Route"]
        F --- G["TokenCache"]
        G --- H["OAuth2ExchangeConfig"]
        E --- I["StoredOAuthToken"]
    end
```

**Sources:** [crates/nono-proxy/src/credential.rs](), [crates/nono-proxy/src/config.rs](), [crates/nono-proxy/src/oauth2.rs](), [crates/nono-proxy/src/oauth_capture/mod.rs](), [crates/nono-proxy/src/oauth_capture/persist.rs](), [crates/nono-proxy/src/oauth_capture/rewrite.rs](), [crates/nono-proxy/src/jwt_phantom.rs]()

## AWS SigV4 Signing and Header Policies

Outbound requests to AWS services are intercepted and dynamically signed using SigV4 rules.

### Header Strip Policy
When `sign_request` executes, only five auth-bearing headers are stripped via `is_aws_auth_header` [crates/nono-proxy/src/aws/sign.rs]():
- `Authorization`
- `X-Amz-Date`
- `X-Amz-Content-Sha256`
- `X-Amz-Security-Token`
- `X-Amz-Signature`

All other `x-amz-*` headers (such as `X-Amz-Target` and `X-Amz-Meta-*`) are preserved and included in the canonical signing request to maintain compatibility with services like Bedrock and S3 [crates/nono-proxy/src/aws/sign.rs]().

**Sources:** [crates/nono-proxy/src/aws/sign.rs]()

## Diagnostics and Availability

Credential loading occurs at proxy startup. `nono` performs proactive validation to ensure that configured routes have accessible credentials.

### Diagnostic Collection
The `CredentialLoadOutcome` struct aggregates the `CredentialStore` and any `ProxyDiagnostic` warnings encountered during startup [crates/nono-proxy/src/credential.rs](). Diagnostics use specific codes defined in `ProxyDiagnosticCode` to identify issues like missing credentials or malformed URIs [crates/nono-proxy/src/diagnostic.rs]().

### Route Diagnostics Summary
The `LoadedRoute` struct stores metadata about whether a route specifically requires a managed credential source [crates/nono-proxy/src/route.rs](). This allows the proxy to report failures even if the credential material itself failed to load, ensuring that fail-closed denial events in the audit log are descriptive [crates/nono-proxy/src/route.rs]().

**System Component Interaction: Diagnostic Flow**
```mermaid
sequenceDiagram
    participant CLI as "nono-cli"
    participant PS as "ProxyServer"
    participant CS as "CredentialStore"
    participant K as "Keystore (op, env, keyring)"

    CLI->>PS: start(ProxyConfig)
    PS->>CS: load_credentials()
    CS->>K: fetch(credential_key)
    K-->>CS: Secret or Error
    CS-->>PS: CredentialLoadOutcome (with ProxyDiagnostic)
    PS-->>CLI: ProxyHandle (includes diagnostics)
    CLI->>CLI: resolve_credentials()
    CLI->>User: Display Status Summary
```

**Sources:** [crates/nono-proxy/src/server.rs](), [crates/nono-proxy/src/credential.rs](), [crates/nono-proxy/src/route.rs](), [crates/nono-cli/src/network_policy.rs]()

---

# Page: Network Policy and L7 Endpoint Rules

# Network Policy and L7 Endpoint Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [crates/nono-cli/data/network-policy.json](crates/nono-cli/data/network-policy.json)
- [crates/nono-cli/src/network_policy.rs](crates/nono-cli/src/network_policy.rs)
- [crates/nono-proxy/src/config.rs](crates/nono-proxy/src/config.rs)
- [crates/nono-proxy/src/credential.rs](crates/nono-proxy/src/credential.rs)
- [crates/nono-proxy/src/filter.rs](crates/nono-proxy/src/filter.rs)
- [crates/nono-proxy/src/reverse.rs](crates/nono-proxy/src/reverse.rs)
- [crates/nono-proxy/src/route.rs](crates/nono-proxy/src/route.rs)
- [crates/nono-proxy/src/server.rs](crates/nono-proxy/src/server.rs)
- [crates/nono-proxy/src/tls_intercept/h2_forward.rs](crates/nono-proxy/src/tls_intercept/h2_forward.rs)
- [crates/nono-proxy/src/tls_intercept/handle.rs](crates/nono-proxy/src/tls_intercept/handle.rs)
- [crates/nono/src/net_filter.rs](crates/nono/src/net_filter.rs)
- [crates/nono/src/undo/merkle.rs](crates/nono/src/undo/merkle.rs)
- [crates/nono/src/undo/object_store.rs](crates/nono/src/undo/object_store.rs)
- [docs/cli/features/networking.mdx](docs/cli/features/networking.mdx)

</details>



## Purpose and Scope

This page covers the network policy architecture of `nono`, detailing how high-level natural language intent and configuration definitions (`network-policy.json`) translate into low-level runtime enforcement. It explains named network profiles (`minimal`, `developer`, `enterprise`), the policy resolution engine (`resolve_network_profile`), network filtering (`net_filter`, `ProxyFilter`), L7 endpoint rules (`EndpointRule`, `CompiledEndpointPolicy`, `EndpointPolicyDecision`), and domain partitioning (`partition_allow_domain`).

Sources: [crates/nono-cli/src/network_policy.rs:1-125](), [crates/nono-cli/data/network-policy.json:1-171](), [crates/nono-proxy/src/filter.rs:1-60]()

## Network Policy Architecture and JSON Schema

The network policy system provides a multi-layered approach to controlling outbound traffic from sandboxed agents. It transitions from declarative configurations in `network-policy.json` to runtime enforcement via `ProxyConfig` [crates/nono-proxy/src/config.rs:27-105]() and `ProxyFilter` [crates/nono-proxy/src/filter.rs:27-30]().

### Data Flow: From JSON to Enforcement

1. **Loading**: `load_network_policy` [crates/nono-cli/src/network_policy.rs:110-113]() parses the JSON file into a `NetworkPolicy` struct [crates/nono-cli/src/network_policy.rs:17-27]().
2. **Resolution**: `resolve_network_profile` [crates/nono-cli/src/network_policy.rs:120-134]() flattens named groups into host and suffix lists.
3. **Proxy Configuration**: Resolved lists populate `ProxyConfig` [crates/nono-proxy/src/config.rs:29-162](), which initializes `ProxyFilter` [crates/nono-proxy/src/filter.rs:31-38]().
4. **Enforcement**: The sandbox kernel backends (Landlock/Seatbelt) block direct outbound TCP connections, routing all allowed traffic through the proxy where domain allowlists and L7 policies are applied.

### Natural Language Space to Code Entity Space: Policy Pipeline

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_MIN["\"Minimal Profile\""]
        NL_DEV["\"Developer Profile\""]
        NL_ENT["\"Enterprise Profile\""]
        NL_GRP["\"LLM & Registry Groups\""]
    end

    subgraph "Code Entity Space"
        NP["NetworkPolicy\n[crates/nono-cli/src/network_policy.rs:19]"]
        NPD["NetworkProfileDef\n[crates/nono-cli/src/network_policy.rs:52]"]
        NG["NetworkGroup\n[crates/nono-cli/src/network_policy.rs:40]"]
        RNP["ResolvedNetworkPolicy\n[crates/nono-cli/src/network_policy.rs:97]"]
        PC["ProxyConfig\n[crates/nono-proxy/src/config.rs:29]"]
        PF["ProxyFilter\n[crates/nono-proxy/src/filter.rs:27]"]
    end

    NL_MIN --> NPD
    NL_DEV --> NPD
    NL_ENT --> NPD
    NL_GRP --> NG
    NPD --> RNP
    NG --> RNP
    NP --> RNP
    RNP --> PC
    PC --> PF
```
Sources: [crates/nono-cli/src/network_policy.rs:17-107](), [crates/nono-cli/data/network-policy.json:6-171](), [crates/nono-proxy/src/config.rs:29-52](), [crates/nono-proxy/src/filter.rs:27-38]()

## Named Network Profiles and Groups

`network-policy.json` organizes connectivity permissions into `groups`, `profiles`, and `credentials` [crates/nono-cli/src/network_policy.rs:19-27]().

### Presets
* **`minimal`**: Restricts access strictly to core LLM provider endpoints (`llm_apis`) [crates/nono-cli/data/network-policy.json:153-157]().
* **`developer`**: Composes `llm_apis`, `package_registries`, `github`, `gitlab`, `sigstore`, and `documentation` groups [crates/nono-cli/data/network-policy.json:123-132]().
* **`enterprise`**: Extends the developer configuration with cloud provider suffix groups: `google_cloud`, `azure`, and `aws_bedrock` [crates/nono-cli/data/network-policy.json:158-170]().

Sources: [crates/nono-cli/data/network-policy.json:6-171]()

## Policy Resolution: `resolve_network_profile`

The CLI resolves user-supplied profile names into concrete configuration structures via `resolve_network_profile` [crates/nono-cli/src/network_policy.rs:120-134]() and `resolve_groups` [crates/nono-cli/src/network_policy.rs:137-170]().

```rust
pub fn resolve_network_profile(
    policy: &NetworkPolicy,
    profile_name: &str,
) -> Result<ResolvedNetworkPolicy> {
    let profile = policy.profiles.get(profile_name).ok_or_else(|| {
        NonoError::ConfigParse(format!(
            "Network profile '{}' not found in policy",
            profile_name
        ))
    })?;

    let mut resolved = resolve_groups(policy, &profile.groups)?;
    resolved.profile_credentials = profile.credentials.clone();
    Ok(resolved)
}
```

This function looks up the requested profile definition, iterates over its referenced group names, and merges their host and suffix entries into a deduplicated `ResolvedNetworkPolicy` [crates/nono-cli/src/network_policy.rs:97-107]().

Sources: [crates/nono-cli/src/network_policy.rs:115-170]()

## Network Filtering (`net_filter` and `ProxyFilter`)

The proxy wraps `nono::net_filter::HostFilter` inside `ProxyFilter` to perform async domain evaluation and DNS-rebind protection [crates/nono-proxy/src/filter.rs:1-29]().

### DNS Rebinding Protection Flow
```mermaid
sequenceDiagram
    participant P as ProxyFilter (filter.rs)
    participant F as HostFilter (net_filter.rs)
    participant DNS as tokio::net::lookup_host

    P->>F: check_host(host) (pre-DNS check)
    alt Host denied
        F-->>P: DenyResult
    else Host allowed
        P->>DNS: lookup_host(host:port)
        DNS-->>P: Resolved IP Addresses
        P->>F: check_host_with_ips(host, resolved_ips)
        alt IP in cloud metadata / link-local
            F-->>P: Deny (SSRF Protection)
        else IP valid
            F-->>P: Allow (Returns resolved_addrs)
        end
    end
```
Sources: [crates/nono-proxy/src/filter.rs:69-117](), [crates/nono-proxy/src/filter.rs:162-171]()

## L7 Endpoint Rules and Policy Decisions

When requests target credentialed routes or require path-level granularity, the proxy initiates TLS interception and evaluates L7 endpoint rules [crates/nono-proxy/src/tls_intercept/handle.rs:1-12]().

### Data Structures
* `EndpointRule`: Defines method and path patterns governing access [crates/nono-cli/src/network_policy.rs:85-86]().
* `CompiledEndpointPolicy`: Pre-compiled rules evaluated per request [crates/nono-proxy/src/route.rs:45-47]().
* `EndpointPolicyDecision` / `EndpointPolicyOutcome`: Determines whether a request results in `Allow`, `Deny`, or requires an `Approve` intervention via approval webhooks [crates/nono-proxy/src/reverse.rs:19-25]().

**Request Evaluation Flow**
```mermaid
sequenceDiagram
    participant C as Sandboxed Client
    participant P as nono-proxy (reverse.rs)
    participant R as RouteStore (route.rs)
    participant E as EndpointPolicy (config.rs)

    C->>P: GET /openai/v1/chat (with Phantom Token)
    P->>R: lookup("openai")
    R-->>P: LoadedRoute { endpoint_policy, ... }
    P->>E: check_request(method, path)
    alt is EndpointPolicyOutcome::Allow
        E-->>P: Allow
        P->>P: Inject Real Credential
        P->>C: 200 OK (Forwarded Response)
    else is EndpointPolicyOutcome::Deny
        E-->>P: Deny
        P->>C: 403 Forbidden
    end
```
Sources: [crates/nono-proxy/src/reverse.rs:129-163](), [crates/nono-proxy/src/route.rs:30-102](), [crates/nono-proxy/src/config.rs:19-25](), [crates/nono-proxy/src/tls_intercept/handle.rs:156-172]()

## Domain Partitioning (`partition_allow_domain`)

During sandbox and profile finalization, allowlist entries provided via CLI flags (`--allow-domain`) or profile settings are parsed. Hostnames carrying specific path patterns (e.g., `https://github.com/my-org/**`) are partitioned: the base domain is added to the host filter allowlist, while the path constraints are compiled into `EndpointRule` entries attached to the corresponding `RouteConfig` [crates/nono-cli/src/network_policy.rs:85-86](), [crates/nono-proxy/src/config.rs:166-224]().

Sources: [crates/nono-cli/src/network_policy.rs:80-86](), [crates/nono-proxy/src/config.rs:166-224]()

## Key Functions and Classes Summary

| Entity | Location | Purpose |
| :--- | :--- | :--- |
| `NetworkPolicy` | `crates/nono-cli/src/network_policy.rs:19` | Root structure for parsing `network-policy.json`. |
| `resolve_network_profile` | `crates/nono-cli/src/network_policy.rs:120` | Resolves named network profile names into flat host lists and routes. |
| `resolve_groups` | `crates/nono-cli/src/network_policy.rs:137` | Resolves group name arrays into unified host and suffix lists. |
| `ProxyConfig` | `crates/nono-proxy/src/config.rs:29` | Configuration schema for the proxy server, routes, and filtering. |
| `ProxyFilter` | `crates/nono-proxy/src/filter.rs:27` | Async host filter wrapper enforcing domain lists and metadata protection. |
| `LoadedRoute` | `crates/nono-proxy/src/route.rs:30` | Route-level configuration holding pre-compiled endpoint policies and TLS data. |
| `CredentialDef` | `crates/nono-cli/src/network_policy.rs:62` | Defines credential upstream bindings and associated L7 endpoint rules. |

Sources: [crates/nono-cli/src/network_policy.rs:17-170](), [crates/nono-proxy/src/config.rs:29-122](), [crates/nono-proxy/src/filter.rs:27-46](), [crates/nono-proxy/src/route.rs:30-52]()

---

# Page: TLS Interception

# TLS Interception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/data/network-policy.json](crates/nono-cli/data/network-policy.json)
- [crates/nono-cli/src/macos_trust.rs](crates/nono-cli/src/macos_trust.rs)
- [crates/nono-cli/src/network_policy.rs](crates/nono-cli/src/network_policy.rs)
- [crates/nono-proxy/src/config.rs](crates/nono-proxy/src/config.rs)
- [crates/nono-proxy/src/credential.rs](crates/nono-proxy/src/credential.rs)
- [crates/nono-proxy/src/forward.rs](crates/nono-proxy/src/forward.rs)
- [crates/nono-proxy/src/jwt_phantom.rs](crates/nono-proxy/src/jwt_phantom.rs)
- [crates/nono-proxy/src/oauth_capture/mod.rs](crates/nono-proxy/src/oauth_capture/mod.rs)
- [crates/nono-proxy/src/oauth_capture/persist.rs](crates/nono-proxy/src/oauth_capture/persist.rs)
- [crates/nono-proxy/src/oauth_capture/rewrite.rs](crates/nono-proxy/src/oauth_capture/rewrite.rs)
- [crates/nono-proxy/src/reverse.rs](crates/nono-proxy/src/reverse.rs)
- [crates/nono-proxy/src/route.rs](crates/nono-proxy/src/route.rs)
- [crates/nono-proxy/src/server.rs](crates/nono-proxy/src/server.rs)
- [crates/nono-proxy/src/tls_intercept/ca.rs](crates/nono-proxy/src/tls_intercept/ca.rs)
- [crates/nono-proxy/src/tls_intercept/cert_cache.rs](crates/nono-proxy/src/tls_intercept/cert_cache.rs)
- [crates/nono-proxy/src/tls_intercept/h2_forward.rs](crates/nono-proxy/src/tls_intercept/h2_forward.rs)
- [crates/nono-proxy/src/tls_intercept/h2_probe.rs](crates/nono-proxy/src/tls_intercept/h2_probe.rs)
- [crates/nono-proxy/src/tls_intercept/handle.rs](crates/nono-proxy/src/tls_intercept/handle.rs)

</details>



This page covers the TLS interception subsystem in `nono-proxy`, which provides Layer 7 (L7) visibility into encrypted traffic to enforce endpoint policies and inject managed credentials. It details the `EphemeralCa` session CA, per-host leaf certificate generation via `rcgen`, `CertCache`, macOS trust-store integration via `--trust-proxy-ca`, and HTTP/2 multiplexing via `UpstreamH2Cache` and ALPN probing.

---

### 1. Ephemeral CA Management

The `EphemeralCa` type serves as the root of trust for intercepted TLS sessions, generating short-lived certificates exclusively for active proxy instances [crates/nono-proxy/src/tls_intercept/ca.rs:1-6]().

*   **Key Protection**: The private key is retained as raw PKCS#8 DER bytes wrapped in `Zeroizing<Vec<u8>>` to ensure immediate memory sanitization when dropped [crates/nono-proxy/src/tls_intercept/ca.rs:46-48]().
*   **Cryptography**: Uses ECDSA P-256 (`PKCS_ECDSA_P256_SHA256`), aligning with the `rustls` and `ring` cryptographic primitives used across the proxy [crates/nono-proxy/src/tls_intercept/ca.rs:10-28]().
*   **Validity Window**: Defaults to a 24-hour validity (`CA_VALIDITY_DEFAULT`), balancing session continuity with blast-radius limitation if file assets leak [crates/nono-proxy/src/tls_intercept/ca.rs:37-38]().
*   **Reconstruction**: `EphemeralCa::from_existing` reconstructs a CA from persisted materials, validating the key-certificate binding to prevent silent handshaking failures caused by concurrency corruption [crates/nono-proxy/src/tls_intercept/ca.rs:75-98]().

#### Ephemeral CA Code Entity Architecture
Title: "EphemeralCa Code Architecture"
```mermaid
graph TD
    subgraph "EphemeralCa Module (crates/nono-proxy/src/tls_intercept/ca.rs)"
        "EphemeralCa"["EphemeralCa struct"] --> "key_pkcs8_der"["Zeroizing<Vec<u8>>"]
        "EphemeralCa" --> "issuer"["Issuer<'static, KeyPair>"]
        "EphemeralCa" --> "generate"["EphemeralCa::generate()"]
        "EphemeralCa" --> "from_existing"["EphemeralCa::from_existing()"]
    end

    subgraph "Consumer Space"
        "CertCache"["CertCache"] -->|"Signs leaf certs"| "EphemeralCa"
    end
```
Sources: [crates/nono-proxy/src/tls_intercept/ca.rs:45-120]()

---

### 2. macOS Trust-Store Integration (`--trust-proxy-ca`)

To allow CLI tools (such as Go binaries like `gh` or `terraform`) that bypass environment variables like `SSL_CERT_FILE` and rely strictly on macOS system trust mechanisms (`com.apple.trustd`), `nono` integrates directly with macOS `Security.framework` [crates/nono-cli/src/macos_trust.rs:1-8]().

*   **Keychain Persistence**: The CA private key and public certificate are stored in the macOS Keychain under `KEYCHAIN_SERVICE` (`nono-proxy-ca`) [crates/nono-cli/src/macos_trust.rs:32-35]().
*   **Automatic Expiry Handling**: If a stored CA certificate expires, `try_ensure_trusted_ca` purges it, deletes legacy Keychain records, and provisions a replacement [crates/nono-cli/src/macos_trust.rs:53-61]().
*   **Trust Interactivity**: When trust is established or re-verified via `trust_cert`, macOS may display an authentication prompt to modify trust settings in the user domain [crates/nono-cli/src/macos_trust.rs:68-83](). User cancellations fall back gracefully to ephemeral interception [crates/nono-cli/src/macos_trust.rs:70-78]().

Sources: [crates/nono-cli/src/macos_trust.rs:1-147]()

---

### 3. Leaf Certificate Generation and CertCache

When an agent initiates a TLS handshake with an intercepted target, `nono-proxy` intercepts the Client Hello, extracts the SNI hostname, and dynamically provisions a leaf certificate using `CertCache` [crates/nono-proxy/src/tls_intercept/cert_cache.rs:1-7]().

*   **On-Demand Minting**: If a requested hostname lacks an active cache entry, `CertCache` invokes `mint_leaf`, generating a temporary ECDSA P-256 keypair signed by the `EphemeralCa` [crates/nono-proxy/src/tls_intercept/cert_cache.rs:135-143]().
*   **Extension Compliance**: Leaves include `use_authority_key_identifier_extension` set to `true` to satisfy strict modern cryptographic verification engines like OpenSSL 3.6+ and BoringSSL [crates/nono-proxy/src/tls_intercept/cert_cache.rs:148-152]().
*   **Server Config Resolution**: `CertCache` implements the `ResolvesServerCert` trait, allowing direct integration as a dynamic certificate provider in `rustls::ServerConfig` [crates/nono-proxy/src/tls_intercept/cert_cache.rs:107-114]().

#### CertCache Resolution Flow
Title: "CertCache Resolution Flow"
```mermaid
graph TD
    subgraph "Server Space"
        "TlsAcceptor"["TlsAcceptor"] -->|"Client Hello SNI"| "CertCache"["CertCache::resolve()"]
    end

    subgraph "Cache & Minting"
        "CertCache" -->|"Hit"| "CachedCert"["Arc<rustls::sign::CertifiedKey>"]
        "CertCache" -->|"Miss"| "MintLeaf"["mint_leaf()"]
        "MintLeaf" -->|"Signs via"| "EphemeralCa"["EphemeralCa"]
    end
```
Sources: [crates/nono-proxy/src/tls_intercept/cert_cache.rs:38-127]()

---

### 4. Upstream H2 Cache, ALPN Probing, and Multiplexing

For HTTP/2 traffic (such as gRPC services), `nono-proxy` uses the `h2` crate to negotiate and multiplex upstream/downstream request streams [crates/nono-proxy/src/tls_intercept/h2_forward.rs:1-11]().

*   **ALPN Handshaking**: The inbound connection negotiates ALPN (`h2` or `http/1.1`) during the TLS handshake [crates/nono-proxy/src/tls_intercept/h2_forward.rs:1-6]().
*   **Upstream Connection Pooling**: `select_h2_tls_connector_for_target` ensures that intercepted routes sharing an upstream host-port utilize consistent TLS client configurations and prevent configuration leaks across distinct upstreams [crates/nono-proxy/src/tls_intercept/handle.rs:83-120]().
*   **Concurrent Multiplexing**: `forward_h2_connection` spawns individual tasks for each inbound stream via `h2::server::Builder`, enabling high-throughput concurrent gRPC calls over a single upstream TLS channel [crates/nono-proxy/src/tls_intercept/h2_forward.rs:56-67](). Flow control parameters are configured with 2MiB initial stream windows and 16MiB connection windows [crates/nono-proxy/src/tls_intercept/h2_forward.rs:60-64]().

#### Interception and H2 Code Entity Mapping
Title: "Interception and H2 Code Entity Mapping"
```mermaid
classDiagram
    class InterceptCtx {
        +host: &str
        +port: u16
        +route_store: Arc~RouteStore~
        +cert_cache: Arc~CertCache~
        +tls_connector_h2: TlsConnector
    }

    class SharedH2Ctx {
        +host: String
        +port: u16
        +route_store: Arc~RouteStore~
        +credential_store: Arc~CredentialStore~
    }

    class H2Forwarder {
        +forward_h2_connection(io, ctx)
        +handle_h2_stream(request, respond, client_send, ctx)
    }

    InterceptCtx --> SharedH2Ctx : "Transforms into"
    SharedH2Ctx --> H2Forwarder : "Drives stream processing"
```
Sources: [crates/nono-proxy/src/tls_intercept/handle.rs:131-153](), [crates/nono-proxy/src/tls_intercept/h2_forward.rs:35-116]()

---

### 5. Framing and Security Limits

To prevent resource exhaustion (DoS) attacks during L7 proxying, strict limits govern parsing boundaries:
*   **Header Limits**: Aggregate header size blocks are restricted to `MAX_HEADER_SIZE` (64 KiB) [crates/nono-proxy/src/server.rs:37-39]().
*   **Connection Timeouts**: Upstream TCP connections are bound by a 30-second connection timeout (`UPSTREAM_CONNECT_TIMEOUT`) [crates/nono-proxy/src/forward.rs:33-33]().
*   **Hard-Fail Guarantees**: If certificate minting fails or an upstream rejects the proxy's TLS validation, `nono` terminates the connection rather than fallback to an uninspected transparent tunnel [crates/nono-proxy/src/tls_intercept/cert_cache.rs:114-127]().

Sources: [crates/nono-proxy/src/server.rs:37-39](), [crates/nono-proxy/src/forward.rs:33-33](), [crates/nono-proxy/src/tls_intercept/cert_cache.rs:107-127]()

---

# Page: Tool Sandbox and Command Policies

# Tool Sandbox and Command Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/command_policy.rs](crates/nono-cli/src/command_policy.rs)
- [crates/nono-cli/src/tool-sandbox/credentials.rs](crates/nono-cli/src/tool-sandbox/credentials.rs)
- [crates/nono-cli/src/tool-sandbox/env.rs](crates/nono-cli/src/tool-sandbox/env.rs)
- [crates/nono-cli/src/tool-sandbox/mod.rs](crates/nono-cli/src/tool-sandbox/mod.rs)
- [crates/nono-cli/src/tool-sandbox/platform/linux.rs](crates/nono-cli/src/tool-sandbox/platform/linux.rs)
- [crates/nono-cli/src/tool-sandbox/platform/macos.rs](crates/nono-cli/src/tool-sandbox/platform/macos.rs)
- [crates/nono-cli/src/tool-sandbox/policy.rs](crates/nono-cli/src/tool-sandbox/policy.rs)
- [docs/cli/features/tool-sandbox.mdx](docs/cli/features/tool-sandbox.mdx)

</details>



The **Tool Sandbox** subsystem provides a mechanism for fine-grained, per-command isolation within a larger sandboxed session. While the primary sandbox (see [Core Sandbox Engine](#2)) isolates the main agent process, the Tool Sandbox allows specific tools (e.g., `git`, `curl`, `kubectl`) to be launched into ephemeral, zero-trust child sandboxes with their own unique security policies. This prevents a compromised agent from abusing the broad permissions of its primary session to perform unauthorized actions via sub-processes.

For details on specific aspects, refer to the child pages:
- [Brokered Execution Lifecycle](#6.1)
- [Command Policy Configuration](#6.2)
- [Tool Sandbox Examples](#6.3)

---

### Command Policies Overview

Configuration for this subsystem is defined within the `command_policies` block of a profile. It enables the supervisor to act as a **Capability Broker**, materializing shims that intercept command execution and delegate the actual launch to the supervisor.

*   **Brokered Execution**: Commands are not executed directly. Instead, `nono` materializes a "shim" binary. When the agent calls a tool, the shim communicates with the supervisor to request a brokered launch [crates/nono-cli/src/tool-sandbox/platform/linux.rs:94-99]().
*   **Policy Chaining**: Policies can define which tools a specific command is allowed to invoke (the `can_use` field), creating a directed graph of trusted execution [docs/cli/features/tool-sandbox.mdx:67-73]().
*   **Dynamic Grants**: The system supports dynamic path expansion (e.g., `@git:config-files`) via dynamic providers to grant access to user-specific configuration without hardcoding paths in the profile [crates/nono-cli/src/tool-sandbox/mod.rs:65-65]().

### Conceptual Mapping: Policy to Code

The following diagram illustrates how natural language policy concepts map to specific structures in the `nono-cli` crate.

**Policy Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["CommandPolicy"]
        B["InvocationRule"]
        C["ChainingPermission"]
        D["DynamicPath"]
    end

    subgraph "Code Entity Space"
        A --> E["CommandPoliciesConfig"]
        E --> F["CommandPolicyConfig"]
        B --> G["CommandSandboxConfig"]
        C --> H["can_use"]
    end

    subgraph "Expansion Logic"
        D --> I["parse_token"]
        I --> J["read_files"]
    end
```
**Sources:** [crates/nono-cli/src/command_policy.rs:88-121](), [docs/cli/features/tool-sandbox.mdx:12-28]()

---

### Brokered Execution Lifecycle

The lifecycle of a tool invocation involves shim interception, supervisor authentication, and platform-specific sandbox application. The supervisor ensures that the child process receives only the capabilities defined for that specific "edge" in the command policy graph.

*   **Shim Materialization**: `nono` creates a temporary directory containing copies of the `nono` binary (`ShimIdentity`) named after the allowed tools [crates/nono-cli/src/tool-sandbox/platform/linux.rs:101-112]().
*   **Authentication**: The supervisor verifies the shim's identity using `peer_credentials` [crates/nono-cli/src/tool-sandbox/platform/linux.rs:35-35]() and inode verification (`FileId`) to prevent TOCTOU attacks [crates/nono-cli/src/tool-sandbox/platform/macos.rs:103-113]().
*   **Ancestry Walk**: The supervisor performs a trusted ancestry walk (limited by `ANCESTRY_DEPTH_LIMIT`) to ensure the command was invoked by a permitted caller [crates/nono-cli/src/tool-sandbox/platform/linux.rs:69-69]().

For a detailed walkthrough of the handshake, shim IPC protocol, supervisor authentication, and launch specification handling, see [Brokered Execution Lifecycle](#6.1).

**Execution Flow Diagram**
```mermaid
sequenceDiagram
    participant A as "ChildProcess"
    participant S as "ToolSandboxShimRequest"
    participant V as "ToolSandboxState"
    participant T as "ResolvedCommandBinary"

    A->>S: execve("git", args)
    S->>V: UnixStreamHandshake
    Note over V: Authenticate via peer_credentials
    V->>V: ResolvePlan
    V->>T: SupervisedLaunch
    T-->>V: ExitStatus
    V-->>S: ToolSandboxShimResponse
    S-->>A: Exit
```
**Sources:** [crates/nono-cli/src/tool-sandbox/platform/linux.rs:94-144](), [crates/nono-cli/src/tool-sandbox/platform/macos.rs:142-176](), [docs/cli/features/tool-sandbox.mdx:6-10]()

---

### Command Policy Configuration

Command policies are highly configurable, supporting invocation policies, intercept actions, stdio limits, and dynamic environment wiring.

| Feature | Description | Code Reference |
| :--- | :--- | :--- |
| **Invocation Policy** | Controls if a command is `allow`, `deny`, or requires manual approval. | [crates/nono-cli/src/tool-sandbox/command_policy_decision.rs:1-15]() |
| **Intercept Actions** | Mediates specific subcommands (e.g., `Capture` or `Respond` actions). | [crates/nono-cli/src/tool-sandbox/platform/macos.rs:6-9]() |
| **Stdio Limits** | Limits the amount of data a tool can write to prevent log flooding. | [crates/nono-cli/src/tool-sandbox/platform/linux.rs:64-67]() |
| **Dynamic Providers** | Expands dynamic profile tokens for runtime configuration mapping. | [crates/nono-cli/src/tool-sandbox/dynamic_providers.rs:1-10]() |

For full schema definitions, parsing rules, and validation details, see [Command Policy Configuration](#6.2).

**Sources:** [crates/nono-cli/src/command_policy.rs:88-121](), [docs/cli/features/tool-sandbox.mdx:46-94]()

---

### Tool Sandbox Examples

To demonstrate how these policies and sandbox profiles work in practice, the codebase includes several real-world examples in the `tool-sandbox-examples/` directory. These configurations cover common development and operational utilities:

- **GitHub CLI (`gh`)**: Demonstrates local socket credentials and scoped API permissions.
- **AWS CLI (`aws`)**: Illustrates credential brokering and SigV4 request signing.
- **Kubernetes (`kubectl`)**: Shows interactive approval workflows and cluster access boundaries.
- **Package Managers (`npm`)**: Mediates external module downloads and cache filesystem mounts.
- **SSH and Git (`git-ssh`)**: Restricts remote shell execution paths and private key access.
- **Container Daemons (`docker`)**: Manages socket mounting and network namespace controls.

For comprehensive configuration walkthroughs for each of these tools, see [Tool Sandbox Examples](#6.3).

**Sources:** [docs/cli/features/tool-sandbox.mdx:1-10]()

---

### Environment and Credential Isolation

Tool sandboxes do not inherit the full environment of the parent agent. Instead, they receive a sanitized environment filtered through pattern matching [crates/nono-cli/src/tool-sandbox/env.rs:8-30](). 

Crucially, the supervisor manages environment injection for brokered children:
*   **Chaining Control**: Injects connection identifiers to enable further tool calls [crates/nono-cli/src/tool-sandbox/env.rs:32-45]().
*   **URL Delegation**: Points browser environment variables at the internal URL open shim when requested [crates/nono-cli/src/tool-sandbox/env.rs:16-18]().
*   **Credential Isolation**: Real credential values are held by a token broker and resolved securely during child environment filtering [crates/nono-cli/src/tool-sandbox/platform/linux.rs:139-141](), [crates/nono-cli/src/tool-sandbox/credentials.rs:10-27]().

**Sources:** [crates/nono-cli/src/tool-sandbox/env.rs:8-51](), [crates/nono-cli/src/tool-sandbox/platform/linux.rs:139-144](), [crates/nono-cli/src/tool-sandbox/credentials.rs:10-27]()

---

# Page: Brokered Execution Lifecycle

# Brokered Execution Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/command_policy.rs](crates/nono-cli/src/command_policy.rs)
- [crates/nono-cli/src/diagnostic/formatter.rs](crates/nono-cli/src/diagnostic/formatter.rs)
- [crates/nono-cli/src/tool-sandbox/credentials.rs](crates/nono-cli/src/tool-sandbox/credentials.rs)
- [crates/nono-cli/src/tool-sandbox/env.rs](crates/nono-cli/src/tool-sandbox/env.rs)
- [crates/nono-cli/src/tool-sandbox/launch.rs](crates/nono-cli/src/tool-sandbox/launch.rs)
- [crates/nono-cli/src/tool-sandbox/mod.rs](crates/nono-cli/src/tool-sandbox/mod.rs)
- [crates/nono-cli/src/tool-sandbox/platform/linux.rs](crates/nono-cli/src/tool-sandbox/platform/linux.rs)
- [crates/nono-cli/src/tool-sandbox/platform/macos.rs](crates/nono-cli/src/tool-sandbox/platform/macos.rs)
- [crates/nono-cli/src/tool-sandbox/policy.rs](crates/nono-cli/src/tool-sandbox/policy.rs)
- [crates/nono-cli/src/tool-sandbox/protocol.rs](crates/nono-cli/src/tool-sandbox/protocol.rs)
- [crates/nono-cli/src/tool-sandbox/shim.rs](crates/nono-cli/src/tool-sandbox/shim.rs)
- [crates/nono-cli/src/tool-sandbox/url_shim.rs](crates/nono-cli/src/tool-sandbox/url_shim.rs)
- [crates/nono-cli/tests/tool_sandbox_keychain.rs](crates/nono-cli/tests/tool_sandbox_keychain.rs)
- [crates/nono-cli/tests/tool_sandbox_shim_env.rs](crates/nono-cli/tests/tool_sandbox_shim_env.rs)
- [docs/cli/features/tool-sandbox.mdx](docs/cli/features/tool-sandbox.mdx)

</details>



The Brokered Execution Lifecycle (referred to as the "Tool Sandbox" subsystem) provides a zero-trust mechanism for running specific agent-invoked tools in ephemeral, fine-grained sandboxes. Instead of granting the main agent session broad filesystem or network access, the supervisor acts as a **Capability Broker**. It materializes private shim binaries that intercept command invocations, perform policy checks via an IPC protocol, and launch tailored tool sandboxes.

## 1. High-Level Architecture

When tool mediation is active, the supervisor populates a temporary `shim_dir` with copies of the `nono` binary renamed to match allowed command names (e.g., `git`, `kubectl`). When an agent runs one of these commands, the shim communicates with the supervisor over a Unix domain socket to request an isolated child launch.

### Code Entity Space Map: Supervisor Runtime and IPC
The following diagram maps high-level architecture concepts to their concrete code entities in crates/nono-cli.

"Code Entity Space Map"
```mermaid
graph TD
    subgraph "Supervisor Process"
        A["PreparedToolSandboxRuntime"] --> B["ToolSandboxState"]
        B --> C["UnixListener (socket_path)"]
        B --> D["SharedBroker (token_broker)"]
        B --> E["ApprovalBackendRegistry (approval_backends)"]
    end

    subgraph "Sandboxed Agent Session"
        F["Shim Binary (shims_by_command)"]
    end

    subgraph "Ephemeral Tool Child"
        G["Target Binary (ResolvedCommandBinary)"]
    end

    F -- "ToolSandboxShimRequest" --> C
    C -- "ToolSandboxShimResponse" --> F
    F -- "execveat / execve" --> G
```
Sources: [crates/nono-cli/src/tool-sandbox/platform/linux.rs:93-142](), [crates/nono-cli/src/tool-sandbox/protocol.rs:43-62](), [crates/nono-cli/src/tool-sandbox/mod.rs:81-117]()

---

## 2. Shim Materialization and Environment

The supervisor prepares the runtime environment by creating a dedicated directory for shims and configuring environment variables.

1. **Materialization**: The supervisor copies the `nono` executable into a temporary `shim_dir`, creating one hardlink or copy for each command defined in `CommandPoliciesConfig` [crates/nono-cli/src/tool-sandbox/platform/linux.rs:108-125]().
2. **Shim Identity**: Each materialized shim is tracked via a `ShimIdentity` structure capturing its device and inode (`FileId`) at creation time to prevent TOCTOU replacements [crates/nono-cli/src/tool-sandbox/platform/macos.rs:109-113]().
3. **Environment Injection**: The agent session receives `TOOL_SANDBOX_SOCKET_ENV` pointing to the broker Unix socket and `TOOL_SANDBOX_SHIM_DIR_ENV` pointing to the shim directory [crates/nono-cli/src/tool-sandbox/protocol.rs:9-11]().
4. **Chaining Control**: Environment filters strip user-provided proxy control or loader injection variables while ensuring proper command-scoped proxy routing [crates/nono-cli/src/tool-sandbox/env.rs:32-45]().

Sources: [crates/nono-cli/src/tool-sandbox/platform/linux.rs:102-126](), [crates/nono-cli/src/tool-sandbox/env.rs:32-45](), [crates/nono-cli/src/tool-sandbox/protocol.rs:9-11]()

---

## 3. Supervisor Authentication and Trust

When a shim executes, it initiates a connection to the supervisor's Unix socket. The supervisor must verify the caller's identity and determine its lineage before granting access.

### Peer Authentication
* **Linux**: The supervisor calls `peer_credentials` on the incoming connection stream [crates/nono-cli/src/tool-sandbox/platform/linux.rs:35-35](). It verifies the caller's process executable via `/proc/<pid>/exe` against the expected inode and device of the materialized shim [crates/nono-cli/src/tool-sandbox/platform/linux.rs:126-126]().
* **macOS**: The supervisor uses `proc_pidpath` and `proc_pidinfo` with `PROC_PIDTBSDINFO` to validate process attributes and start timestamps (`pbi_start_tvsec`) to guard against PID reuse attacks [crates/nono-cli/src/tool-sandbox/platform/macos.rs:64-98]().

### Trusted Ancestry Walk
To enforce `can_use` and `from` chaining rules, the supervisor walks the process ancestry tree from the shim up to the parent session, bounded by `ANCESTRY_DEPTH_LIMIT` [crates/nono-cli/src/tool-sandbox/platform/linux.rs:69-69](). 
* **Lineage Tracking**: On Linux, `LineageMarker` attributes severed-ancestry processes (such as background daemons) back to their spawning command using cgroup markers [crates/nono-cli/src/tool-sandbox/platform/linux.rs:132-135]().

Sources: [crates/nono-cli/src/tool-sandbox/platform/linux.rs:35-69](), [crates/nono-cli/src/tool-sandbox/platform/macos.rs:64-98](), [crates/nono-cli/src/tool-sandbox/protocol.rs:161-197]()

---

## 4. IPC Protocol and Execution Flow

The communication between the shim and the supervisor relies on a length-prefixed JSON serialization frame format over a `UnixStream`, accompanied by file descriptor passing for standard I/O streams.

### Code Entity Space Map: Shim Handshake & Execution Pipeline
The sequence below illustrates the flow from the shim request to `execveat` execution, highlighting key functions and data structures.

"Code Entity Space Map"
```mermaid
sequenceDiagram
    participant S as Shim ("shim.rs")
    participant B as Broker ("linux.rs" / "macos.rs")
    participant C as Tool Child

    S->>B: "ToolSandboxShimRequest" (argv, env, cwd)
    Note over B: "peer_credentials" & Inode Check
    Note over B: Ancestry Walk & Policy Resolution
    B->>B: "resolve_credentials" via "SharedBroker"
    B-->>S: "ToolSandboxShimResponse" (exit_code, captured_stdout)
    Note over S: "recv_stdio_fds"
    S->>S: Apply Sandbox Rules ("nono::Sandbox::apply")
    S->>C: "execveat" (Linux) / "execve" (macOS)
```
Sources: [crates/nono-cli/src/tool-sandbox/protocol.rs:43-62](), [crates/nono-cli/src/tool-sandbox/platform/linux.rs:22-39](), [crates/nono-cli/src/tool-sandbox/platform/macos.rs:19-34]()

### TOCTOU-Safe Executions
* **Linux (`execveat`)**: After the supervisor validates the command and opens the binary, the child sandbox executes via `execveat` using an open file descriptor (`AT_EMPTY_PATH` or path-fd), eliminating race conditions where the target file on disk is modified between check and execution [crates/nono-cli/src/tool-sandbox/platform/linux.rs:30-46]().
* **macOS (`execve`)**: The launcher reads a serialized `ToolSandboxChildLaunchSpec` containing expected `dev`, `ino`, `size`, `mtime_nanos`, and `sha256` hashes to ensure the target binary has not been altered before `execve` [crates/nono-cli/src/tool-sandbox/protocol.rs:82-100]().

Sources: [crates/nono-cli/src/tool-sandbox/protocol.rs:82-100](), [crates/nono-cli/src/tool-sandbox/platform/linux.rs:30-46](), [crates/nono-cli/src/tool-sandbox/platform/macos.rs:37-46]()

---

## 5. Token Broker and Credential Isolation

To prevent sensitive API keys and tokens from residing in long-lived environment blocks of the agent session, nono implements a token broker architecture.

1. **Nonces**: The agent session receives opaque nonces instead of actual secrets [crates/nono-cli/src/tool-sandbox/token_broker.rs:3-10]().
2. **Resolution**: The supervisor's `SharedBroker` holds real credential values and swaps nonces for plaintext secrets during `filter_child_env` immediately before launching the child [crates/nono-cli/src/tool-sandbox/platform/linux.rs:139-141]().
3. **Grant Sets**: Each token nonce is bound to a `GrantSet` restricting redemption to specific command policies or proxy routes [crates/nono-cli/src/tool-sandbox/token_broker.rs:18-25]().

Sources: [crates/nono-cli/src/tool-sandbox/token_broker.rs:1-60](), [crates/nono-cli/src/tool-sandbox/platform/linux.rs:139-141](), [crates/nono-proxy/src/token.rs:11-20]()

---

## 6. Dynamic Path Expansion and URL Open Brokering

Command policies support dynamic path providers and URL open interception for flows like OAuth authentication.

| Token / Feature | Source Module | Expansion / Mediation Logic |
| :--- | :--- | :--- |
| `@git:config-files` | `dynamic_providers.rs` | Resolves git config files and `include.path` targets via `git config` [crates/nono-cli/src/tool-sandbox/dynamic_providers.rs:147-150]() |
| `@git:common-dir` | `dynamic_providers.rs` | Resolves main repository `.git` directories and worktree paths [crates/nono-cli/src/tool-sandbox/dynamic_providers.rs:108-124]() |
| URL Open Shim (`open`) | `url_shim.rs` | Intercepts browser-open requests in brokered children, forwarding them over a dedicated socket to the supervisor [crates/nono-cli/src/tool-sandbox/url_shim.rs:1-30]() |

Sources: [crates/nono-cli/src/tool-sandbox/dynamic_providers.rs:1-163](), [crates/nono-cli/src/tool-sandbox/url_shim.rs:1-76]()

---

# Page: Command Policy Configuration

# Command Policy Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/command_blocking_deprecation.rs](crates/nono-cli/src/command_blocking_deprecation.rs)
- [crates/nono-cli/src/command_policy.rs](crates/nono-cli/src/command_policy.rs)
- [crates/nono-cli/src/tool-sandbox/credentials.rs](crates/nono-cli/src/tool-sandbox/credentials.rs)
- [crates/nono-cli/src/tool-sandbox/dynamic_providers.rs](crates/nono-cli/src/tool-sandbox/dynamic_providers.rs)
- [crates/nono-cli/src/tool-sandbox/env.rs](crates/nono-cli/src/tool-sandbox/env.rs)
- [crates/nono-cli/src/tool-sandbox/mod.rs](crates/nono-cli/src/tool-sandbox/mod.rs)
- [crates/nono-cli/src/tool-sandbox/platform/linux.rs](crates/nono-cli/src/tool-sandbox/platform/linux.rs)
- [crates/nono-cli/src/tool-sandbox/platform/macos.rs](crates/nono-cli/src/tool-sandbox/platform/macos.rs)
- [crates/nono-cli/src/tool-sandbox/policy.rs](crates/nono-cli/src/tool-sandbox/policy.rs)
- [crates/nono-cli/src/trust_keystore.rs](crates/nono-cli/src/trust_keystore.rs)
- [crates/nono-cli/src/url_open.rs](crates/nono-cli/src/url_open.rs)
- [crates/nono/src/broker_path.rs](crates/nono/src/broker_path.rs)
- [crates/nono/src/keystore.rs](crates/nono/src/keystore.rs)
- [crates/nono/src/lib.rs](crates/nono/src/lib.rs)
- [docs/cli/features/tool-sandbox.mdx](docs/cli/features/tool-sandbox.mdx)

</details>



Command Policy Configuration defines the security boundaries for the **Tool Sandbox** subsystem. Unlike the primary sandbox which applies a single capability set to a long-running agent, Command Policies enable fine-grained, per-command isolation using a brokered execution model [docs/cli/features/tool-sandbox.mdx:6-9]().

## Schema Overview

The configuration is defined within the `command_policies` block of a profile. It uses a `CommandPoliciesConfig` structure to manage executable resolution, credential mapping, and command-to-command chaining rules [crates/nono-cli/src/command_policy.rs:1-5]().

### Top-Level Fields

| Field | Type | Description |
| :--- | :--- | :--- |
| `commands` | `BTreeMap<String, CommandPolicyConfig>` | Map of command names to their respective isolation policies [docs/cli/features/tool-sandbox.mdx:50](). |
| `executable_dirs` | `Vec<String>` | Extra directories used while resolving command names before shim `PATH` is prepended [docs/cli/features/tool-sandbox.mdx:52](). |
| `credentials` | `BTreeMap<String, CommandCredentialConfig>` | Named credentials available for injection into tool sandboxes [docs/cli/features/tool-sandbox.mdx:51](). |
| `deny_direct_exec_bypass` | `Vec<String>` | Canonical paths that must not bypass shim control [docs/cli/features/tool-sandbox.mdx:54](). |
| `allow_writable_executables` | `bool` | Profile-wide trust toggle for command targets writable by the sandbox [docs/cli/features/tool-sandbox.mdx:53](). |
| `approval_backends` | `object` | Named backends for `approve` decisions [docs/cli/features/tool-sandbox.mdx:55](). |

Sources: [docs/cli/features/tool-sandbox.mdx:44-58](), [crates/nono-cli/src/command_policy.rs:1-15]()

---

## Invocation Policies and Chaining

The Tool Sandbox uses a directed graph of "policy edges" to determine what a process can execute.

### The `from` and `can_use` Model
Policies are resolved based on the relationship between the **Caller** and the **Callee**:
*   **Session Callers**: Commands invoked directly by the agent use the `sandbox` shorthand or the `from.session` block [docs/cli/features/tool-sandbox.mdx:18]().
*   **Chained Callers**: If command `A` attempts to run command `B`, the broker checks if `B` is listed in `A.can_use` and resolves the policy from `B.from["A"]` [docs/cli/features/tool-sandbox.mdx:19]().
*   **Self-Invocation**: Implicitly allowed; a command can re-invoke itself using its current effective policy unless an explicit self-entry is defined [docs/cli/features/tool-sandbox.mdx:19]().

### Policy Actions
An `invocation_policy` can result in three outcomes:
1.  **Allow**: The command is launched with the specified `sandbox` configuration [docs/cli/features/tool-sandbox.mdx:80]().
2.  **Deny**: The execution is blocked immediately [docs/cli/features/tool-sandbox.mdx:77]().
3.  **Approve**: The execution requires manual or automated approval via an `approval_backend` [docs/cli/features/tool-sandbox.mdx:80]().

Sources: [docs/cli/features/tool-sandbox.mdx:12-27](), [docs/cli/features/tool-sandbox.mdx:73-80]()

---

## Sandbox Configuration (`CommandSandboxConfig`)

When a command is "allowed", it is launched into a fresh, ephemeral sandbox defined by the `CommandSandboxConfig` [crates/nono-cli/src/tool-sandbox/platform/linux.rs:153-158]().

### Filesystem and Network Grants
*   **`fs_read` / `fs_write`**: Arrays of directory paths granted to the tool [docs/cli/features/tool-sandbox.mdx:85]().
*   **`fs_read_file` / `fs_write_file`**: Arrays of specific file paths [docs/cli/features/tool-sandbox.mdx:86]().
*   **`network`**: Defines the child network grants [docs/cli/features/tool-sandbox.mdx:88]().
*   **`stdio`**: Defines byte limits for brokered stdout/stderr [docs/cli/features/tool-sandbox.mdx:93](). The `Capture` action buffers data up to `MAX_CAPTURE_STDOUT` (256 KiB) [crates/nono-cli/src/tool-sandbox/platform/linux.rs:65-67]().

### Dynamic Providers
Profile authors can use `@<provider>:<query>` tokens in path lists to resolve user-specific state at runtime [crates/nono-cli/src/tool-sandbox/dynamic_providers.rs:3-9]().
*   **`@git:config-files`**: Expands to the config files git actually read in the current context, including `include.path` targets [crates/nono-cli/src/tool-sandbox/dynamic_providers.rs:45-51]().
*   **`@git:hooks-path`**: Expands to the directory configured in `core.hooksPath` [crates/nono-cli/src/tool-sandbox/dynamic_providers.rs:152-162]().

### Intercept Rules
The `intercept` array allows for ordered argument-sequence mediation [docs/cli/features/tool-sandbox.mdx:68]().
*   **Match Config**: Rules match against `argv` (exact, prefix, contains) or `env` variables via `resolve_intercept_action` [crates/nono-cli/src/tool-sandbox/policy.rs:43-81]().
*   **Actions**: Actions include `Capture` and `Respond` (predefined responses) [docs/cli/features/tool-sandbox.mdx:100]().
*   **Sandbox Overrides**: An `intercept` rule may carry an optional `sandbox` override that applies only to that matched invocation [crates/nono-cli/src/tool-sandbox/policy.rs:8-11]().

Sources: [crates/nono-cli/src/tool-sandbox/dynamic_providers.rs:1-162](), [crates/nono-cli/src/tool-sandbox/policy.rs:43-81](), [docs/cli/features/tool-sandbox.mdx:78-100](), [crates/nono-cli/src/tool-sandbox/platform/linux.rs:65-67]()

---

## Binary Resolution and Caching

Nono maintains a `command-hash-cache.json` to optimize the resolution of command binaries [crates/nono-cli/src/command_policy.rs:146]().

*   **Cache Key**: Entries are keyed by a combination of device ID, inode, file size, and modification time (`{dev}:{ino}:{size}:{mtime_nanos}`) [crates/nono-cli/src/command_policy.rs:149-151]().
*   **Validation**: The cache is never authoritative. Nono re-opens and re-hashes the real binary at execution time on every platform to prevent the execution of unintended content [crates/nono-cli/src/command_policy.rs:124-127]().
*   **Storage**: The cache is stored in the user state directory [crates/nono-cli/src/command_policy.rs:154-158]().

Sources: [crates/nono-cli/src/command_policy.rs:88-158]()

---

## Data Flow and Implementation

### Policy Resolution Logic
This diagram maps the natural language "Can I run this?" to the internal resolution structures.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserIntent["Agent attempts: 'git commit'"]
    end

    subgraph "Code_Entity_Space"
        Config["CommandPoliciesConfig"]
        Binaries["ResolvedCommandBinaries"]
        Cache["CachedCommandHash"]
        Load["load_command_hash_cache()"]
    end

    subgraph "Execution_Policy_Space"
        Resolve["resolve_intercept_action()"]
        Match["intercept_args_match()"]
        MatchConfig["intercept_match_config_matches()"]
    end

    UserIntent --> Resolve
    Resolve --> Match
    Resolve --> MatchConfig
    Match --> Config
    MatchConfig --> Config
    Config --> Binaries
    Binaries --> Load
    Load --> Cache
```
Sources: [crates/nono-cli/src/command_policy.rs:88-133](), [crates/nono-cli/src/tool-sandbox/policy.rs:43-123]()

### Execution Brokering Flow
This diagram shows the transition from the shim request to the sandboxed child process via the broker.

```mermaid
graph TD
    subgraph "Shim_Process"
        Shim["tool-sandbox shim"]
    end

    subgraph "Broker_Supervisor"
        State["ToolSandboxState"]
        Decision["CommandPolicyDecision"]
        Launch["prepare_launcher_command()"]
        TokenBroker["SharedBroker"]
    end

    subgraph "Sandboxed_Child"
        Child["Exec: /usr/bin/git"]
        Sandbox["CommandSandboxConfig"]
        Env["apply_environment_set_vars()"]
    end

    Shim -- "ToolSandboxShimRequest" --> State
    State --> Decision
    Decision -- "Allow" --> Launch
    Launch --> TokenBroker
    Launch --> Child
    Child --> Sandbox
    Child --> Env
```
Sources: [crates/nono-cli/src/tool-sandbox/platform/linux.rs:101-142](), [crates/nono-cli/src/tool-sandbox/platform/linux.rs:19-21](), [crates/nono-cli/src/tool-sandbox/env.rs:84-117]()

---

## Validation and Diagnostics

The system enforces strict validation to maintain the security boundary:
*   **Command Not Found**: Nono provides a collapsed summary for unresolved commands on `PATH` to avoid flooding stderr [crates/nono-cli/src/command_policy.rs:62-77]().
*   **Validation Scope**: Validation can be performed at the `Syntax` level (schema check) or `Resolved` level (checking existence and hashes of binaries on the host) [crates/nono-cli/src/command_policy.rs:23-26]().
*   **Environment Sanitization**: The system rejects dangerous keys in `set_vars` and enforces allow-lists via `apply_environment_set_vars` and `apply_export_env` [crates/nono-cli/src/tool-sandbox/env.rs:84-160]().

Sources: [crates/nono-cli/src/command_policy.rs:22-33](), [crates/nono-cli/src/tool-sandbox/env.rs:84-160]()

---

# Page: Tool Sandbox Examples

# Tool Sandbox Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tool-sandbox-examples/README.md](tool-sandbox-examples/README.md)
- [tool-sandbox-examples/aws-cli/README.md](tool-sandbox-examples/aws-cli/README.md)
- [tool-sandbox-examples/docker-tool-sandbox/Dockerfile](tool-sandbox-examples/docker-tool-sandbox/Dockerfile)
- [tool-sandbox-examples/docker-tool-sandbox/README.md](tool-sandbox-examples/docker-tool-sandbox/README.md)
- [tool-sandbox-examples/docker-tool-sandbox/allowed.txt](tool-sandbox-examples/docker-tool-sandbox/allowed.txt)
- [tool-sandbox-examples/docker-tool-sandbox/demo-tool.rs](tool-sandbox-examples/docker-tool-sandbox/demo-tool.rs)
- [tool-sandbox-examples/docker-tool-sandbox/docker-tool-sandbox.yaml](tool-sandbox-examples/docker-tool-sandbox/docker-tool-sandbox.yaml)
- [tool-sandbox-examples/docker-tool-sandbox/profile.json](tool-sandbox-examples/docker-tool-sandbox/profile.json)
- [tool-sandbox-examples/docker-tool-sandbox/secret.txt](tool-sandbox-examples/docker-tool-sandbox/secret.txt)
- [tool-sandbox-examples/github-cli/README.md](tool-sandbox-examples/github-cli/README.md)
- [tool-sandbox-examples/github-cli/ghcli-1password-demo.yml](tool-sandbox-examples/github-cli/ghcli-1password-demo.yml)
- [tool-sandbox-examples/github-cli/ghcli-linux-demo.yml](tool-sandbox-examples/github-cli/ghcli-linux-demo.yml)
- [tool-sandbox-examples/github-cli/ghcli-macos-demo-approval.yml](tool-sandbox-examples/github-cli/ghcli-macos-demo-approval.yml)
- [tool-sandbox-examples/github-cli/ghcli-macos-demo.yml](tool-sandbox-examples/github-cli/ghcli-macos-demo.yml)
- [tool-sandbox-examples/github-cli/ghcli.yaml](tool-sandbox-examples/github-cli/ghcli.yaml)
- [tool-sandbox-examples/kubernetes-with-approval/README.md](tool-sandbox-examples/kubernetes-with-approval/README.md)
- [tool-sandbox-examples/kubernetes/README.md](tool-sandbox-examples/kubernetes/README.md)
- [tool-sandbox-examples/npm/README.md](tool-sandbox-examples/npm/README.md)

</details>



## Purpose and Scope

The `tool-sandbox-examples/` directory houses reference implementations and scripted demonstrations (`demonator`) illustrating how `nono` enforces command policies, brokered credentials, L7 endpoint filters, local approval workflows, and approval webhooks for standard developer tooling (`gh`, `kubectl`, `aws`, `npm`, `git`, and containerized runtimes) [tool-sandbox-examples/README.md:1-21](). 

These examples demonstrate the separation of concerns enforced by `nono`: high-privilege credentials and sensitive keys remain entirely on the host side or within the proxy supervisor, while sandboxed child processes receive ephemeral placeholder tokens and operate under strict filesystem, argv-prefix, and network endpoint constraints [tool-sandbox-examples/README.md:6-9]().

---

## 1. Docker Command-Policy Prototype (`docker-tool-sandbox/`)

The Docker tool sandbox prototype establishes a dual-boundary security model around a compiled utility (`demo-tool`) and standard Linux utilities (`cat`, `sed`, `curl`) [tool-sandbox-examples/docker-tool-sandbox/README.md:1-15](). The outer boundary consists of a container runtime configuration dropping all capabilities (`--cap-drop=ALL` and `--security-opt=no-new-privileges:true`), while the inner boundary consists of `nono` command-specific policies defined in `profile.json` [tool-sandbox-examples/docker-tool-sandbox/README.md:38-41]().

```text
Docker Container (--cap-drop=ALL)
└── nono (run --profile /opt/nono-tool/profile.json)
    ├── demo-tool (FsCapability / Argv Invocation Policy)
    ├── cat / sed (Pinned Executables / Fixture Gating)
    └── curl (Network Domain & L7 Endpoint Filtering)
```

### Profile and Invocation Architecture

The profile binds specific executables to distinct sandbox constraints and invocation policies [tool-sandbox-examples/docker-tool-sandbox/profile.json:29-169](). For instance, `demo-tool` is restricted to reading specified files, writing only to `/work/output`, and evaluating argv prefixes via its invocation policy [tool-sandbox-examples/docker-tool-sandbox/profile.json:31-68]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        A["Docker Container Boundary"] --> B["Command Policy Engine"]
        B --> C["Filesystem Read/Write Gating"]
        B --> D["L7 Endpoint Filtering"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        E["docker-tool-sandbox/Dockerfile"] --> F["tool-sandbox-examples/docker-tool-sandbox/profile.json"]
        F --> G["tool-sandbox-examples/docker-tool-sandbox/demo-tool.rs"]
        G --> H["std::fs::read_to_string"]
        G --> I["std::net::TcpStream"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> I
```
*Diagram 1: Bridging Natural Language Docker/Sandbox Boundaries to Code Entities (`demo-tool.rs`, `profile.json`, `Dockerfile`).*

### Source Citations
- Filesystem and command profiles: `tool-sandbox-examples/docker-tool-sandbox/profile.json:1-170`()
- Tool implementation: `tool-sandbox-examples/docker-tool-sandbox/demo-tool.rs:1-75`()
- Container setup: `tool-sandbox-examples/docker-tool-sandbox/Dockerfile:1-54`()

Sources: `tool-sandbox-examples/docker-tool-sandbox/README.md`, `tool-sandbox-examples/docker-tool-sandbox/profile.json`, `tool-sandbox-examples/docker-tool-sandbox/demo-tool.rs`, `tool-sandbox-examples/docker-tool-sandbox/Dockerfile`

---

## 2. GitHub CLI (`github-cli/`) and Approval Webhook Demos

The GitHub CLI example (`gh`) demonstrates credential brokering where real authentication tokens (stored in the OS keyring or environment) are intercepted and proxied by `nono`, passing phantom `GH_TOKEN` values to the sandboxed process [tool-sandbox-examples/README.md:89-92]().

### Approval and Endpoint Policies

When configured with approval mechanisms (`ghcli-macos-demo-approval.yml`), `nono` consults local approval webhooks (`approval-webhook-demo.py`) before permitting specific CLI operations or L7 API routes [tool-sandbox-examples/github-cli/ghcli-macos-demo-approval.yml:10-58]().

```mermaid
sequenceDiagram
    participant Child as "gh (Sandboxed Child)"
    participant Supervisor as "nono Proxy / Supervisor"
    participant Webhook as "approval-webhook-demo.py"
    participant API as "GitHub API (Upstream)"

    Child->>Supervisor: "API Request / Auth Token Request"
    Supervisor->>Webhook: "Evaluate Approval Policy (Command/Route/Args)"
    Webhook-->>Supervisor: "Grant / Deny Decision"
    alt Approved
        Supervisor->>API: "Inject Real Credential & Forward Request"
        API-->>Supervisor: "Response"
        Supervisor-->>Child: "Proxied Response / Phantom Token"
    else Denied
        Supervisor-->>Child: "403 Forbidden / Policy Error"
    end
```
*Diagram 2: Brokered Credential and Approval Webhook Interception Flow.*

### Source Citations
- Approval-backed demo script: `tool-sandbox-examples/github-cli/ghcli-macos-demo-approval.yml:1-62`()
- Example overview: `tool-sandbox-examples/README.md:13-21`()

Sources: `tool-sandbox-examples/README.md`, `tool-sandbox-examples/github-cli/ghcli-macos-demo-approval.yml`

---

## 3. AWS CLI SigV4 Credential Brokering (`aws-cli/`)

The `aws-cli` demonstration implements session-level AWS SigV4 credential brokering via `network.custom_credentials` routes [tool-sandbox-examples/aws-cli/README.md:1-17](). 

### Mechanism of SigV4 Brokering

Unlike per-command token injection used by `gh`, `aws_auth` operates at the network interception layer:
1. The sandboxed `aws` CLI operates with placeholder credentials (`AWS_ACCESS_KEY_ID=dummy-access-key`) [tool-sandbox-examples/aws-cli/README.md:27-28]().
2. Outbound HTTP requests targeting S3 hostnames are intercepted by `nono`'s TLS-interception proxy [tool-sandbox-examples/aws-cli/README.md:36-37]().
3. The proxy resolves real AWS credentials from the host environment or credential chain (`~/.aws/credentials`) and signs the payload using SigV4 before forwarding it upstream [tool-sandbox-examples/aws-cli/README.md:6-11]().
4. L7 `endpoint_policy` rules permit read operations (`GET`/`HEAD`) while blocking mutations (`PUT`/`POST`/`DELETE`) with `403 Forbidden` responses [tool-sandbox-examples/aws-cli/README.md:9-11]().

### Source Citations
- AWS CLI demo guide: `tool-sandbox-examples/aws-cli/README.md:1-76`()

Sources: `tool-sandbox-examples/aws-cli/README.md`

---

## 4. Kubernetes Command-Policy & Brokered Credential Demo (`kubernetes/`)

The Kubernetes demo runs `kubectl` through `nono` command policies, utilizing a custom `exec` credential helper (`nono-kube-token-helper`) to keep real ServiceAccount tokens out of the container or sandboxed environment [tool-sandbox-examples/kubernetes/README.md:1-44]().

### Kubeconfig and Token Helper Workflow

- **Token Helper**: `nono-kube-token-helper` reads `KUBERNETES_BEARER_TOKEN` and formats a Kubernetes `ExecCredential` response [tool-sandbox-examples/kubernetes/README.md:35-37]().
- **Front Proxy**: Generated kubeconfig files route `kubectl` requests through an HTTPS front proxy (`https://127.0.0.1:18766/kubernetes-api-staging`) forwarding to the `nono` proxy [tool-sandbox-examples/kubernetes/README.md:156-159]().
- **Policy Enforcement**: `kubectl get`, `kubectl describe`, `kubectl rollout`, and `kubectl scale` pass through command and L7 endpoint validation, whereas namespace deletions (`kubectl delete namespace`) are blocked at both argv and API layers [tool-sandbox-examples/kubernetes/README.md:12-20]().

### Source Citations
- Kubernetes demo guide and workflow: `tool-sandbox-examples/kubernetes/README.md:1-196`()

Sources: `tool-sandbox-examples/kubernetes/README.md`

---

## 5. NPM Environment Variable Credential Brokering (`npm/`)

The `npm` example demonstrates environment-variable-sourced token brokering typical of CI/CD pipelines [tool-sandbox-examples/npm/README.md:1-12]().

### Configuration Characteristics
- **Token Source**: `credential_key: env://NPM_TOKEN` reads the authentication token directly from the host process environment rather than the macOS keychain [tool-sandbox-examples/npm/README.md:5-9, 22-23]().
- **Dangerous Commands Override**: `npm` is included in `nono`'s built-in `dangerous_commands` security group due to install-time script execution risks; the profile explicitly overrides this via top-level command allow-listing [tool-sandbox-examples/npm/README.md:31-34]().
- **L7 Registry Filtering**: Read-only registry views (`npm view`) succeed, while publish or unpublish operations (`PUT`/`DELETE`) are blocked at the L7 proxy endpoint policy layer [tool-sandbox-examples/npm/README.md:9-11]().

### Source Citations
- NPM demo documentation: `tool-sandbox-examples/npm/README.md:1-70`()

Sources: `tool-sandbox-examples/npm/README.md`

---

## 6. Git-over-SSH Agent-Socket Brokering (`git-ssh/`)

The `git-ssh` demo coordinates SSH-agent socket brokering and command chaining [tool-sandbox-examples/README.md:125-132]().

### Key Mechanisms
- **SSH-Agent Brokering**: Private keys never enter the sandbox; instead, `ssh` communicates via a brokered agent socket managed by the supervisor [tool-sandbox-examples/README.md:128-129]().
- **Command Chaining (`can_use`)**: `git` commands instantiate scoped child sandboxes for underlying helper tools like `ssh`, ensuring granular argv and network isolation [tool-sandbox-examples/README.md:130-131]().
- **Operation Scoping**: Read-only git fetch/clone operations succeed, while `git push` mutations are blocked at the argument layer [tool-sandbox-examples/README.md:131-132]().

### Source Citations
- Git-SSH and tool summary: `tool-sandbox-examples/README.md:125-132`()

Sources: `tool-sandbox-examples/README.md`

---

# Page: Pack Registry and Package Management

# Pack Registry and Package Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/credential_runtime.rs](crates/nono-cli/src/credential_runtime.rs)
- [crates/nono-cli/src/pack_update_hint.rs](crates/nono-cli/src/pack_update_hint.rs)
- [crates/nono-cli/src/package.rs](crates/nono-cli/src/package.rs)
- [crates/nono-cli/src/package_cmd.rs](crates/nono-cli/src/package_cmd.rs)
- [crates/nono-cli/src/platform.rs](crates/nono-cli/src/platform.rs)
- [crates/nono-cli/src/wiring.rs](crates/nono-cli/src/wiring.rs)
- [docs/cli/features/managing-packs.mdx](docs/cli/features/managing-packs.mdx)
- [docs/cli/features/package-publishing.mdx](docs/cli/features/package-publishing.mdx)
- [docs/cli/features/profile-introspection.mdx](docs/cli/features/profile-introspection.mdx)

</details>



The nono pack system provides a secure, declarative mechanism for distributing and managing AI agent integrations. A **pack** is a signed bundle of artifacts—such as sandbox profiles, plugins, and agent-specific hooks—that are verified at install time and managed via a local lockfile.

The package management system ensures that agent configurations are portable, versioned, and cryptographically verified before they are applied to the user's environment. For deep technical details on package reference resolution, registry client internals, trust validation, and the lockfile schema, see **[Registry Client and Pack Lifecycle](#7.1)**. For details on declarative wiring directives, reversibility records, and variable expansion, see **[Wiring Engine](#7.2)**.

---

## Pack Management Overview and Lifecycle

The `nono` CLI manages the full lifecycle of a pack, from discovery in a remote registry to local installation and eventual removal [crates/nono-cli/src/package_cmd.rs:20-188]().

| Action | Command | Description |
|:---|:---|:---|
| **Search** | `nono search <query>` | Queries the registry for available packs [crates/nono-cli/src/package_cmd.rs:4-10]() |
| **Pull** | `nono pull <ns>/<name>` | Fetches, verifies, and installs a pack [crates/nono-cli/src/package_cmd.rs:20-117]() |
| **Update** | `nono update` | Checks for newer versions and applies updates [crates/nono-cli/src/package_cmd.rs:225-230]() |
| **Pin** | `nono pin <pack>` | Prevents a pack from being updated automatically [crates/nono-cli/src/package_cmd.rs:349-360]() |
| **Remove** | `nono remove <pack>` | Reverses wiring and deletes pack artifacts [crates/nono-cli/src/package_cmd.rs:119-188]() |

When a pack is pulled, the system follows a strict pipeline managed by `package_cmd::run_pull`:
1. **Resolution**: The `PackageRef` (e.g., `nolabs-ai/claude@1.2.0`) is parsed via `package::parse_package_ref` and resolved against the registry URL [crates/nono-cli/src/package_cmd.rs:21-23]().
2. **Verification**: Artifacts and trust bundles are downloaded. The CLI verifies cryptographic provenance and enforces **Signer Pinning** via `enforce_signer_pinning` [crates/nono-cli/src/package_cmd.rs:45-54]().
3. **Staging**: Verified artifacts are placed in the local pack store via `package::package_install_dir` [crates/nono-cli/src/package_cmd.rs:107]().
4. **Wiring**: The **Wiring Engine** executes declarative `WiringDirective` objects to integrate the pack with specific agents [crates/nono-cli/src/package.rs:61-62]().
5. **Locking**: The final state, including a `WiringRecord` list for reversibility, is committed to the `Lockfile` structure [crates/nono-cli/src/package.rs:108-134]().

### Pack Management Data Flow
```mermaid
graph TD
    subgraph "Registry_Space"
        R["registry_client::RegistryClient"]
        RB["trust_bundles"]
    end

    subgraph "nono_cli_Local"
        PC["package_cmd::run_pull"]
        RC["registry_client::resolve_registry_url"]
        WE["wiring::execute"]
        LF["package::Lockfile"]
    end

    subgraph "Filesystem"
        PS["package::package_install_dir"]
        AC["agent_configs"]
    end

    PC -->|"fetch_pull_response"| RC
    RC -->|"GET /pull"| R
    R -.->|"verify trust"| RB
    PC -->|"install_package"| PS
    PC -->|"reverse / apply"| WE
    WE -->|"modify files"| AC
    WE -->|"update_lockfile"| LF
```
Sources: `[crates/nono-cli/src/package_cmd.rs:20-117]`, `[crates/nono-cli/src/package.rs:108-134]`, `[crates/nono-cli/src/registry_client.rs:15-25]()`

---

## Registry Client and Pack Lifecycle

The `RegistryClient` handles all network communication with the nono registry [crates/nono-cli/src/registry_client.rs:15-25](). It manages the downloading of `PackageManifest` objects and `ArtifactEntry` files [crates/nono-cli/src/package.rs:40-96]().

A critical feature of the lifecycle is **Signer Pinning**. On first install, the signer's identity from the Sigstore attestation bundle is recorded in the `LockedPackage` [crates/nono-cli/src/package.rs:118-145](). Subsequent updates or re-pulls will fail if the signer identity changes, protecting against repository takeovers unless explicitly overridden with `--force` [crates/nono-cli/src/package_cmd.rs:49-54]().

For details on resolution, trust verification, and the lockfile schema, see **[Registry Client and Pack Lifecycle](#7.1)**.

Sources: `[crates/nono-cli/src/registry_client.rs:15-25]`, `[crates/nono-cli/src/package_cmd.rs:49-54]`, `[crates/nono-cli/src/package.rs:118-145]()`

---

## Wiring Engine

The **Wiring Engine** is responsible for the "last mile" of installation. Many agent integrations require specific files or configuration entries to be present in their respective configuration directories [crates/nono-cli/src/wiring.rs:1-10]().

Instead of custom code per agent, nono uses a closed vocabulary of `WiringDirective` types defined in `wiring.rs`:
* `Symlink`: Create links from agent directories to the pack store [crates/nono-cli/src/wiring.rs:51]()
* `WriteFile`: Copy a file from inside the pack to an absolute path [crates/nono-cli/src/wiring.rs:56]()
* `JsonMerge` / `YamlMerge`: Deep-merge patches into agent configuration files [crates/nono-cli/src/wiring.rs:58-62](), [crates/nono-cli/src/wiring.rs:87-96]()
* `TomlBlock`: Insert fenced, managed blocks into TOML files [crates/nono-cli/src/wiring.rs:81-86]()
* `JsonArrayAppend`: Idempotently extend JSON arrays [crates/nono-cli/src/wiring.rs:68-73]()

Every action taken by the engine is recorded as a `WiringRecord`. This allows `nono remove` to perfectly undo changes by replaying records in reverse, even if the original pack manifest is no longer available in the registry [crates/nono-cli/src/package_cmd.rs:119-160]().

For details on directive types, idempotency guarantees, platform predicates, and variable expansion, see **[Wiring Engine](#7.2)**.

Sources: `[crates/nono-cli/src/wiring.rs:39-96]`, `[crates/nono-cli/src/package.rs:127-134]`, `[crates/nono-cli/src/package_cmd.rs:119-160]()`

---

## Update and Migration Logic

Nono includes background update hints during `nono run`. If a pack-provided profile in the active `extends` chain has a newer version available in the registry, a non-blocking hint is displayed [crates/nono-cli/src/pack_update_hint.rs:49-109]().

These update checks are cached for 24 hours in local state storage (`pack-update-hints.json`) and refreshed out-of-process via `pack_update_hint::run_refresh_helper` to avoid introducing latency or additional threads before supervised mode forks [crates/nono-cli/src/pack_update_hint.rs:18-125]().

### Pack Update Hints Architecture
```mermaid
graph TD
    subgraph "nono_cli_runtime"
        HP["pack_update_hint::show_pack_update_hints"]
        CP["pack_update_hint::collect_profile_packs"]
        RH["pack_update_hint::run_refresh_helper"]
        PI["platform::PlatformInfo"]
    end

    HP -->|"inspects extends chain"| CP
    CP -->|"reads installed lockfile"| LF["package::read_lockfile"]
    HP -->|"spawns detached helper"| RH
    RH -->|"queries registry"| RC["registry_client::RegistryClient"]
    PI -->|"detects host OS"| DET["platform::detect"]
```
Sources: `[crates/nono-cli/src/pack_update_hint.rs:49-125]`, `[crates/nono-cli/src/platform.rs:48-65]()`

---

# Page: Registry Client and Pack Lifecycle

# Registry Client and Pack Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/build.rs](crates/nono-cli/build.rs)
- [crates/nono-cli/src/config/embedded.rs](crates/nono-cli/src/config/embedded.rs)
- [crates/nono-cli/src/credential_runtime.rs](crates/nono-cli/src/credential_runtime.rs)
- [crates/nono-cli/src/pack_update_hint.rs](crates/nono-cli/src/pack_update_hint.rs)
- [crates/nono-cli/src/package.rs](crates/nono-cli/src/package.rs)
- [crates/nono-cli/src/package_cmd.rs](crates/nono-cli/src/package_cmd.rs)
- [crates/nono-cli/src/platform.rs](crates/nono-cli/src/platform.rs)
- [crates/nono-cli/src/registry_client.rs](crates/nono-cli/src/registry_client.rs)
- [crates/nono-cli/src/update_check.rs](crates/nono-cli/src/update_check.rs)
- [crates/nono-cli/src/wiring.rs](crates/nono-cli/src/wiring.rs)
- [docs/cli/features/managing-packs.mdx](docs/cli/features/managing-packs.mdx)
- [docs/cli/features/package-publishing.mdx](docs/cli/features/package-publishing.mdx)
- [docs/cli/features/profile-introspection.mdx](docs/cli/features/profile-introspection.mdx)
- [tools/test-update-server.py](tools/test-update-server.py)

</details>



The purpose of this page is to cover `PackageRef` resolution, the `RegistryClient`, update checks, the pull/install pipeline (fetch → verify trust bundle → stage → wire), signer pinning, `run_update`, `run_pin`/`unpin`, and the `Lockfile` schema.

The `nono` pack system provides a secure, signed mechanism for distributing AI agent profiles, plugins, and environment-specific wiring. The lifecycle spans from resolving a `PackageRef` against a remote registry to local artifact staging, cryptographic verification via Sigstore, and declarative wiring into agent-specific configuration files.

Sources: [crates/nono-cli/src/package_cmd.rs:20-127](), [crates/nono-cli/src/package.rs:26-134](), [crates/nono-cli/src/registry_client.rs:24-155]()

---

## Package Resolution and Pull Pipeline

The pull pipeline is orchestrated by `run_pull` in `crates/nono-cli/src/package_cmd.rs` [crates/nono-cli/src/package_cmd.rs:20-127](). It transforms a user-supplied string (e.g., `nolabs-ai/claude@1.2.0`) into a verified local installation.

### 1. Resolution
The process begins by parsing a `PackageRef` [crates/nono-cli/src/package.rs:26-30](). If no version is specified, the client defaults to `"latest"` [crates/nono-cli/src/package_cmd.rs:25](). The `RegistryClient` then fetches a `PullResponse` containing artifact metadata and cryptographic bundles [crates/nono-cli/src/registry_client.rs:157-170](). `RegistryClient` utilizes OS-native trust stores (`TlsConfig::builder().root_certs(ureq::tls::RootCerts::PlatformVerifier).build()`) and attaches installation-context headers (`X-Nono-UUID`, `X-Nono-Platform`, `X-Nono-Arch`, `X-Nono-CI`, `X-Nono-CI-Provider`, `X-Nono-Install-Source`) via middleware [crates/nono-cli/src/registry_client.rs:42-150]().

### 2. Verification and Staging
Artifacts are downloaded and verified against Sigstore DSSE trust bundles. The pipeline enforces:
*   **Hash Integrity**: Every artifact's SHA256 must match the manifest [crates/nono-cli/src/package.rs:148-152]().
*   **Signer Pinning**: On first install, the signer's identity (derived from the trust bundle) is recorded. Subsequent updates must match this identity unless `--force` is used to prevent supply chain takeovers [crates/nono-cli/src/package_cmd.rs:49-54]().
*   **Platform Context**: Requests include platform and architecture headers to allow the registry to serve appropriate artifacts [crates/nono-cli/src/registry_client.rs:42-60]().

### Pull Pipeline Data Flow

This diagram associates the logical stages of a pull with the internal Rust structs and functions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'nono pull ns/name@ver'"]
        RegCheck["Registry Lookup"]
        Verify["Trust Verification"]
        Stage["Local Staging"]
        Wire["Agent Wiring"]
    end

    subgraph "Code Entity Space"
        PR["PackageRef"]
        RC["RegistryClient::fetch_pull_response"]
        DVA["download_and_verify_artifacts"]
        LM["load_manifest (PackageManifest)"]
        WI["wiring::execute"]
        LF["update_lockfile (Lockfile)"]
    end

    UserIntent --> PR
    PR --> RC
    RC --> DVA
    DVA --> LM
    LM --> WI
    WI --> LF

    style UserIntent stroke-dasharray: 5 5
```
Sources: [crates/nono-cli/src/package_cmd.rs:20-105](), [crates/nono-cli/src/package.rs:26-115](), [crates/nono-cli/src/registry_client.rs:42-170]()

---

## Wiring Engine and Directives

The wiring engine handles agent-specific installation steps. Instead of arbitrary scripts, `nono` uses a closed vocabulary of `WiringDirective` variants [crates/nono-cli/src/wiring.rs:39-97](). This ensures that every operation is reversible and idempotent.

### Directive Types
| Type | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `Symlink` | Creates links to pack assets | Replaces links if target differs; refuses if file exists [crates/nono-cli/src/wiring.rs:46-51]() |
| `WriteFile` | Copies files to absolute paths | Verifies on-disk hash before overwrite to protect user edits [crates/nono-cli/src/wiring.rs:53-56]() |
| `JsonMerge` | Deep-merges JSON objects | Object keys deep-merged; arrays replaced wholesale [crates/nono-cli/src/wiring.rs:58-62]() |
| `JsonArrayAppend` | Appends to JSON arrays | Idempotent via `key_field` matching [crates/nono-cli/src/wiring.rs:64-73]() |
| `TomlBlock` | Fenced text injection | Uses `# >>> nono:<id> >>>` markers [crates/nono-cli/src/wiring.rs:75-85]() |
| `YamlMerge` | Deep-merges YAML | Projects YAML onto JSON model for shared logic [crates/nono-cli/src/wiring.rs:87-96]() |

### Platform Predicates (`when`)
Directives can include a `when` field [crates/nono-cli/src/wiring.rs:106-115](). The engine evaluates these against `PlatformInfo` (OS, Linux distro, version) to skip irrelevant operations [crates/nono-cli/src/platform.rs:222-238]().

### Reversibility and `WiringRecord`
Every successful directive execution generates a `WiringRecord` [crates/nono-cli/src/wiring.rs:208-223](). These records are stored in the `Lockfile`. When `nono remove` is called, it replays these records in **reverse order** to restore the system to its pre-install state [crates/nono-cli/src/package_cmd.rs:161-168]().

Sources: [crates/nono-cli/src/wiring.rs:39-115](), [crates/nono-cli/src/platform.rs:222-238](), [crates/nono-cli/src/package_cmd.rs:161-168]()

---

## Lockfile Schema

The `Lockfile` (typically stored via `package::read_lockfile`) is the source of truth for the local pack state. The `LOCKFILE_VERSION` is currently `4` [crates/nono-cli/src/package.rs:23]().

```rust
pub struct LockedPackage {
    pub version: String,            // Installed semver
    pub installed_at: String,       // RFC3339 timestamp
    pub pinned: bool,               // If true, run_update skips this pack
    pub provenance: Option<PackageProvenance>, // Sigstore/GitHub metadata
    pub artifacts: BTreeMap<String, LockedArtifact>, // Path -> SHA256
    pub wiring_record: Vec<WiringRecord>, // List of applied changes
}
```
Sources: [crates/nono-cli/src/package.rs:118-134]()

---

## Pack Lifecycle Management

### Update Logic (`run_update`)
`run_update` iterates through the `Lockfile`. For each package:
1.  It checks the registry for a newer version [crates/nono-cli/src/package_cmd.rs:260-265]().
2.  If `pinned == true`, it skips the update unless `--force` is provided [crates/nono-cli/src/package_cmd.rs:270-275]().
3.  **Re-pull Semantics**: To ensure security and clean state, re-pulls reverse the prior wiring records *before* applying the new version. This ensures `prior_value` in the new records captures the user's true state, not a previous pack-written value [crates/nono-cli/src/package_cmd.rs:56-82]().

### Update Hints
When running agents, `nono` provides one-line hints if a newer version of an active pack is available via `show_pack_update_hints` [crates/nono-cli/src/pack_update_hint.rs:49-57]().
*   **Detached Refresh**: Stale cache entries (older than 24 hours) are refreshed by a detached helper process `run_refresh_helper` to avoid blocking agent startup [crates/nono-cli/src/pack_update_hint.rs:104-125]().
*   **Extends Chain Awareness**: The hint system walks the `extends` chain of the active profile to find all associated packs via `collect_profile_packs` [crates/nono-cli/src/pack_update_hint.rs:136-169]().

### Background CLI Update Checks
The CLI performs background checks for updates to the `nono` binary itself via `update.nono.sh` [crates/nono-cli/src/update_check.rs:45]().
*   **Throttling**: Checks are limited to once every 24 hours [crates/nono-cli/src/update_check.rs:39]().
*   **Privacy**: Uses a randomly generated UUID and coarse environment data (OS, Arch, CI provider); no PII is transmitted [crates/nono-cli/src/update_check.rs:6-15]().
*   **Opt-out**: Can be disabled via `NONO_NO_UPDATE_CHECK=1` or config [crates/nono-cli/src/update_check.rs:25-26]().

### Pinning and Unpinning
Users can prevent specific packs from being updated by `nono update` using the `pin` command, which sets the `pinned` field in the `LockedPackage` [crates/nono-cli/src/package_cmd.rs:319-335](). The `unpin` command restores automatic updates [crates/nono-cli/src/package_cmd.rs:337-353]().

### Removal Logic (`run_remove`)
1.  **Reverse Wiring**: Replays `wiring_record` in reverse. Failures abort the removal unless `--force` is used [crates/nono-cli/src/package_cmd.rs:161-170]().
2.  **Delete Artifacts**: Removes the pack directory in the local store [crates/nono-cli/src/package_cmd.rs:188-190]().
3.  **Cleanup Lockfile**: Removes the entry from the global `Lockfile` [crates/nono-cli/src/package_cmd.rs:194]().

### Management State Machine

This diagram bridges user-facing management actions to code entry points and lockfile state transitions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        CmdUninstalled["Pack Not Present"]
        CmdInstall["'nono pull'"]
        CmdUpdate["'nono update'"]
        CmdPin["'nono pin'"]
        CmdUnpin["'nono unpin'"]
        CmdRemove["'nono remove'"]
    end

    subgraph "Code Entity Space"
        FnPull["package_cmd::run_pull"]
        FnUpdate["package_cmd::run_update"]
        FnPin["package_cmd::run_pin"]
        FnUnpin["package_cmd::run_unpin"]
        FnRemove["package_cmd::run_remove"]
        StateLock["Lockfile & LockedPackage"]
    end

    CmdUninstalled --> CmdInstall
    CmdInstall --> FnPull
    FnPull --> StateLock

    StateLock --> CmdUpdate
    CmdUpdate --> FnUpdate
    FnUpdate --> StateLock

    StateLock --> CmdPin
    CmdPin --> FnPin
    FnPin --> StateLock

    StateLock --> CmdUnpin
    CmdUnpin --> FnUnpin
    FnUnpin --> StateLock

    StateLock --> CmdRemove
    CmdRemove --> FnRemove
    FnRemove --> StateLock

    style CmdUninstalled stroke-dasharray: 5 5
    style CmdInstall stroke-dasharray: 5 5
    style CmdUpdate stroke-dasharray: 5 5
    style CmdPin stroke-dasharray: 5 5
    style CmdUnpin stroke-dasharray: 5 5
    style CmdRemove stroke-dasharray: 5 5
```
Sources: [crates/nono-cli/src/package_cmd.rs:20-353](), [crates/nono-cli/src/package.rs:118-134](), [crates/nono-cli/src/pack_update_hint.rs:49-169]()

---

# Page: Wiring Engine

# Wiring Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/package.rs](crates/nono-cli/src/package.rs)
- [crates/nono-cli/src/package_cmd.rs](crates/nono-cli/src/package_cmd.rs)
- [crates/nono-cli/src/platform.rs](crates/nono-cli/src/platform.rs)
- [crates/nono-cli/src/wiring.rs](crates/nono-cli/src/wiring.rs)

</details>



The **Wiring Engine** is a declarative install-time subsystem responsible for placing files and modifying configurations in agent-specific locations. It allows `nono` packs to interact with host environments (e.g., modifying an AI agent's internal configuration or marketplace directories) using a closed vocabulary of idempotent operations [crates/nono-cli/src/wiring.rs:1-22]().

## Overview and Design Rules

The engine is designed to be agent-agnostic. The CLI does not contain logic for specific AI agents; instead, packs define their requirements as data within a `package.json::wiring` array [crates/nono-cli/src/package.rs:55-63](), [crates/nono-cli/src/wiring.rs:3-12]().

Key design constraints include:
*   **Reversibility**: Every directive records its actions into a `WiringRecord` stored in the lockfile. Uninstallation (`nono remove`) replays these records in reverse without re-evaluating the manifest [crates/nono-cli/src/wiring.rs:13-15]().
*   **Idempotency**: Re-running a directive with identical inputs results in a no-op, ensuring that repeated `pull` commands do not corrupt host state [crates/nono-cli/src/wiring.rs:21-22]().
*   **Variable Expansion**: Paths support a restricted set of variables (e.g., `$PACK_DIR`, `$HOME`) to ensure portability across different user environments [crates/nono-cli/src/wiring.rs:16-20]().

### Data Flow: Manifest to Lockfile

The following diagram illustrates how a `WiringDirective` defined in a pack manifest is processed and persisted as a `WiringRecord` within the `LockedPackage` [crates/nono-cli/src/package.rs:118-134]().

**Wiring Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Pack Manifest (package.json)"]
        B["Host Environment (Filesystem)"]
        C["Lockfile (nono.lock)"]
    end

    subgraph "Code Entity Space"
        A --> D["WiringDirective (Enum)"]
        D --> E["package_cmd::install_package()"]
        E --> G["wiring::execute()"]
        B --> G
        G --> F["WiringRecord (Struct)"]
        F --> H["LockedPackage::wiring_record"]
        H --> C
    end

    style D fill:none,stroke-dasharray: 5 5
    style F fill:none,stroke-dasharray: 5 5
```
Sources: [crates/nono-cli/src/package.rs:39-63](), [crates/nono-cli/src/wiring.rs:37-97](), [crates/nono-cli/src/package_cmd.rs:90-105](), [crates/nono-cli/src/package.rs:118-134]()

## Wiring Directive Types

The engine supports six primary directive types, defined in the `WiringDirective` enum [crates/nono-cli/src/wiring.rs:37-97]().

| Type | Description | Idempotency & Safety Mechanism |
| :--- | :--- | :--- |
| `Symlink` | Creates a symbolic link at `link` pointing to `target` [crates/nono-cli/src/wiring.rs:51](). | Replaces link if target differs; refuses if a real file/dir occupies the path [crates/nono-cli/src/wiring.rs:47-50](). |
| `WriteFile` | Copies a pack-relative `source` to an absolute `dest` [crates/nono-cli/src/wiring.rs:56](). | Verifies on-disk SHA256 before overwriting to ensure user edits aren't silently clobbered [crates/nono-cli/src/package.rs:12-14](). |
| `JsonMerge` | Deep-merges a JSON `patch` into a target `file` [crates/nono-cli/src/wiring.rs:62](). | Object keys are merged; arrays are replaced wholesale [crates/nono-cli/src/wiring.rs:59-61](). |
| `JsonArrayAppend` | Appends entries to a specific JSON array path [crates/nono-cli/src/wiring.rs:68](). | Checks `key_field` to prevent duplicate entries; records specific installed entries for clean reversal [crates/nono-cli/src/wiring.rs:65-67](), [crates/nono-cli/src/package.rs:17-18](). |
| `TomlBlock` | Inserts a fenced text block identified by `marker_id` [crates/nono-cli/src/wiring.rs:81](). | Replaces content between markers; lines outside the markers are never touched [crates/nono-cli/src/wiring.rs:78-80](). |
| `YamlMerge` | Deep-merges YAML mapping via JSON value model [crates/nono-cli/src/wiring.rs:96](). | Shared logic with `JsonMerge`; lossy on comments; rejects custom YAML tags [crates/nono-cli/src/wiring.rs:91-95](). |

Sources: [crates/nono-cli/src/wiring.rs:39-97](), [crates/nono-cli/src/package.rs:12-18]()

## Variable Expansion

Directives undergo variable expansion before execution. This ensures that packs can reference standard locations without hardcoding user-specific paths [crates/nono-cli/src/wiring.rs:16-20]().

*   `$PACK_DIR`: The directory where the pack artifacts are staged.
*   `$HOME`: The current user's home directory.
*   `$NS`: The pack's namespace (e.g., `nolabs-ai`).
*   `$PLUGIN`: The pack's name (the second segment of `<ns>/<pack>`).
*   `$XDG_CONFIG_HOME`: Standard XDG configuration directory.
*   `$NONO_CONFIG` / `$NONO_PACKAGES`: Internal nono storage paths.
*   `$NOW`: Current UTC timestamp [crates/nono-cli/src/wiring.rs:20]().

Sources: [crates/nono-cli/src/wiring.rs:16-20]()

## Platform Predicates (`when` field)

Directives can be conditionally executed based on the host platform using the `when` field. If the predicate does not match, the directive is converted to `WiringDirective::Skipped` and is ignored [crates/nono-cli/src/wiring.rs:40-44](), [crates/nono-cli/src/wiring.rs:105-115]().

The `platform.rs` module handles detection of OS (Linux, macOS, Windows) and distribution-specific metadata (e.g., `/etc/os-release` parsing for Linux) [crates/nono-cli/src/platform.rs:11-46](), [crates/nono-cli/src/platform.rs:183-208]().

**Platform Matching Logic**
```mermaid
graph LR
    subgraph "Platform Detection"
        OS["platform::detect()"]
        LX["platform::detect_linux()"]
        MW["platform::detect_macos()"]
        WIN["platform::detect_windows()"]
    end

    subgraph "Predicate Evaluation"
        C["platform::when_matches_current()"]
        P["platform::When::matches()"]
    end

    OS --> P
    LX --> P
    MW --> P
    WIN --> P
    P --> C
    C -- "true" --> E["Execute WiringDirective"]
    C -- "false" --> S["WiringDirective::Skipped"]
```
Sources: [crates/nono-cli/src/platform.rs:48-95](), [crates/nono-cli/src/platform.rs:222-238](), [crates/nono-cli/src/wiring.rs:105-115]()

## Reversibility and Re-pull Safety

The wiring engine uses a "reverse-before-apply" strategy for updates to ensure consistency and protect user modifications [crates/nono-cli/src/package_cmd.rs:56-62]().

### Re-pull (Update) Flow
During `run_pull`, if a pack is already installed:
1.  **Reverse Prior State**: `wiring::reverse()` is called on the existing `wiring_record` from the lockfile [crates/nono-cli/src/package_cmd.rs:70]().
2.  **Verify Integrity**: If any record fails to reverse (e.g., file disappeared or was edited), the update is aborted [crates/nono-cli/src/package_cmd.rs:71-82]().
3.  **Capture Baseline**: By reversing first, the new install captures `prior_value` against the user's true pre-install state, rather than against values written by a previous version of the pack [crates/nono-cli/src/package_cmd.rs:56-59]().

### Uninstall Flow
When `run_remove` is called:
1.  The engine retrieves the `wiring_record` from the `LockedPackage` [crates/nono-cli/src/package_cmd.rs:133-134]().
2.  `wiring::reverse` replays the records in **reverse order** [crates/nono-cli/src/wiring.rs:14-15](), [crates/nono-cli/src/package_cmd.rs:161]().
3.  Failures are surfaced. Without `--force`, a failure preserves the lockfile entry so the user can investigate [crates/nono-cli/src/package_cmd.rs:169-173]().

### Idempotency Guarantees
The `LOCKFILE_VERSION` (currently 4) incorporates several security-focused improvements [crates/nono-cli/src/package.rs:12-23]():
*   **No Clobber**: Re-pulls verify on-disk hashes to avoid overwriting user edits [crates/nono-cli/src/package.rs:13-14]().
*   **Clean Merges**: Re-pulls reverse the previous record set before applying new directives, preventing "stacked" merges [crates/nono-cli/src/package.rs:14-17]().
*   **Selective Reversal**: `JsonArrayAppend` tracks specific entries so uninstallation doesn't wipe unrelated items in the same array [crates/nono-cli/src/package.rs:17-18]().

Sources: [crates/nono-cli/src/package_cmd.rs:56-82](), [crates/nono-cli/src/package_cmd.rs:145-178](), [crates/nono-cli/src/wiring.rs:13-15](), [crates/nono-cli/src/package.rs:12-23]()

---

# Page: Audit Trail and Rollback

# Audit Trail and Rollback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/audit_attestation.rs](crates/nono-cli/src/audit_attestation.rs)
- [crates/nono-cli/src/audit_commands.rs](crates/nono-cli/src/audit_commands.rs)
- [crates/nono-cli/src/audit_integrity.rs](crates/nono-cli/src/audit_integrity.rs)
- [crates/nono-cli/src/audit_ledger.rs](crates/nono-cli/src/audit_ledger.rs)
- [crates/nono-cli/src/audit_session.rs](crates/nono-cli/src/audit_session.rs)
- [crates/nono-cli/src/rollback_runtime.rs](crates/nono-cli/src/rollback_runtime.rs)
- [crates/nono-cli/src/rollback_session.rs](crates/nono-cli/src/rollback_session.rs)
- [crates/nono-cli/src/state_paths.rs](crates/nono-cli/src/state_paths.rs)
- [crates/nono-cli/src/supervised_runtime.rs](crates/nono-cli/src/supervised_runtime.rs)
- [crates/nono-proxy/src/audit.rs](crates/nono-proxy/src/audit.rs)
- [crates/nono/src/audit.rs](crates/nono/src/audit.rs)
- [docs/cli/features/audit.mdx](docs/cli/features/audit.mdx)
- [docs/cli/internals/security-model.mdx](docs/cli/internals/security-model.mdx)

</details>



The Audit Trail and Rollback subsystems provide a tamper-evident record of agent activity and a mechanism for recovering filesystem state. These systems ensure that even if a sandboxed agent performs unauthorized or destructive actions, those actions are recorded in a verifiable log and can be reverted using content-addressable snapshots.

For deep technical details, see the child pages:
- [Audit Trail and Integrity](#8.1)
- [Filesystem Rollback](#8.2)

## System Overview

Nono implements a layered integrity model where the trusted supervisor process records events that the untrusted child process cannot modify [docs/cli/internals/security-model.mdx:93-96](). The supervisor is responsible for recording session metadata, observed events, and managing filesystem snapshots [docs/cli/internals/security-model.mdx:19-21](). The system consists of two primary components:

1.  **Audit Trail**: A tamper-evident log of supervisor decisions, network activity, and session metadata [crates/nono/src/audit.rs:1-6]().
2.  **Filesystem Rollback**: A content-addressable snapshot system that allows reverting changes made by the agent [crates/nono/src/undo/snapshot.rs:1-5]().

### Integrity Architecture

The following diagram illustrates the relationship between the trusted supervisor, the audit log, and the filesystem state, bridging natural language domain concepts to underlying code entities (`AuditRecorder`, `SnapshotManager`, `ObjectStore`, `AuditSigner`).

**Audit and Rollback Data Flow**
```mermaid
graph TD
    subgraph SupervisorDomain["SupervisedRuntimeContext"]
        A["AuditRecorder"] -- "records" --> B["audit-events.ndjson"]
        C["SnapshotManager"] -- "hashes" --> D["ObjectStore"]
        E["AuditSigner"] -- "signs" --> F["audit-attestation.bundle"]
    end

    subgraph AuditStorage["~/.local/state/nono/audit/"]
        B
        F
        G["session.json (SessionMetadata)"]
        H["ledger.ndjson (Global Ledger)"]
    end

    subgraph SnapshotStorage["~/.local/state/nono/rollbacks/"]
        D
        I["snapshots/ (Manifests)"]
    end

    A -- "finalizes" --> G
    G -- "appends to" --> H
```
Sources: [crates/nono-cli/src/supervised_runtime.rs:27-44](), [crates/nono-cli/src/audit_ledger.rs:15-21](), [crates/nono-cli/src/rollback_runtime.rs:112-113](), [docs/cli/features/audit.mdx:109-121]()

---

## Audit Trail and Integrity

The Audit Trail subsystem records every significant event during a `nono run` session. By default, Nono protects the recorded event log with an integrity layer consisting of a rolling hash chain and a Merkle tree [crates/nono/src/audit.rs:3-6]().

### Key Components
*   **`AuditRecorder`**: Manages the append-only `audit-events.ndjson` file and calculates the rolling hash chain [crates/nono/src/audit.rs:26-32]().
*   **Merkle Integrity**: Each event is treated as a leaf in a Merkle tree. A final `AuditIntegritySummary` commits to the event count and Merkle root [crates/nono/src/audit.rs:3-6]().
*   **Session Ledger**: A global `ledger.ndjson` file tracks all sessions on the host, providing a secondary chain of custody [crates/nono-cli/src/audit_ledger.rs:15-21]().
*   **Attestation**: Using `--audit-sign-key`, the supervisor can generate a DSSE/in-toto bundle (`audit-attestation.bundle`) to cryptographically sign the session results [crates/nono/src/audit.rs:43-47](), [docs/cli/features/audit.mdx:123-138]().

For implementation details on hash domains, rolling chain hashes, Merkle roots, session digests, and the three-point `verify` command, see [Audit Trail and Integrity](#8.1).

Sources: [crates/nono-cli/src/audit_commands.rs:31-40](), [crates/nono-cli/src/audit_ledger.rs:52-54](), [docs/cli/features/audit.mdx:140-153]()

---

## Filesystem Rollback

The Rollback subsystem allows users to "undo" filesystem modifications. It uses an `ObjectStore` to store file contents indexed by their SHA-256 hashes, ensuring that identical files across different sessions are only stored once.

### Key Components
*   **`SnapshotManager`**: Orchestrates the capture of baseline and incremental snapshots [crates/nono/src/undo/snapshot.rs:62-73]().
*   **`WalkBudget`**: Prevents runaway filesystem walks by enforcing limits on the number of entries and total bytes scanned [crates/nono/src/undo/snapshot.rs:28-42]().
*   **`ExclusionFilter`**: Implements `.gitignore` semantics to skip temporary files or large build artifacts during snapshots [crates/nono/src/undo/snapshot.rs:64-69]().
*   **Automatic Pruning**: Enforces storage limits by removing old sessions based on `max_sessions` and `max_storage_gb` configurations [crates/nono-cli/src/rollback_runtime.rs:115-141]().

**Rollback Command to Code Association**
```mermaid
graph LR
    subgraph CLICommandSpace["CLI Command Space"]
        CMD_LIST["nono audit list"]
        CMD_SHOW["nono audit show"]
        CMD_VERIFY["nono audit verify"]
        CMD_ROLLBACK["nono rollback restore"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        S_DISC["discover_sessions"]
        S_LOAD["load_session"]
        V_LOG["verify_audit_log"]
        V_LEDG["verify_session_in_ledger"]
        R_REST["SnapshotManager::restore"]
    end

    CMD_LIST --> S_DISC
    CMD_SHOW --> S_LOAD
    CMD_VERIFY --> V_LOG
    CMD_VERIFY --> V_LEDG
    CMD_ROLLBACK --> R_REST
```
Sources: [crates/nono-cli/src/audit_commands.rs:31-40](), [crates/nono-cli/src/audit_ledger.rs:52-54](), [crates/nono-cli/src/audit_integrity.rs:1-5]()

For details on incremental diffing, content-addressable storage trees, walk budgets, gitignore semantics, and atomic restore with symlink protection, see [Filesystem Rollback](#8.2).

Sources: [crates/nono-cli/src/rollback_runtime.rs:19-26](), [crates/nono-cli/src/audit_commands.rs:19-20]()

---

## Redaction and Privacy

To prevent sensitive data from leaking into audit logs or snapshots, Nono applies a `ScrubPolicy` to all recorded command lines and environment variables [crates/nono-cli/src/supervised_runtime.rs:92-93]().

*   **Redaction Policy**: Automatically scrubs common secret patterns like `--password` or `Authorization` headers [crates/nono-cli/src/audit_integrity.rs:51-66]().
*   **Policy Diffs**: If a session uses a non-default redaction policy, the diff (added flags, removed query keys) is recorded in the audit trail [crates/nono-cli/src/audit_integrity.rs:77-103]().

Sources: [docs/cli/features/audit.mdx:41-52](), [crates/nono-cli/src/supervised_runtime.rs:92-93](), [crates/nono-cli/src/audit_integrity.rs:77-103]()

---

# Page: Audit Trail and Integrity

# Audit Trail and Integrity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/audit_attestation.rs](crates/nono-cli/src/audit_attestation.rs)
- [crates/nono-cli/src/audit_client.rs](crates/nono-cli/src/audit_client.rs)
- [crates/nono-cli/src/audit_commands.rs](crates/nono-cli/src/audit_commands.rs)
- [crates/nono-cli/src/audit_integrity.rs](crates/nono-cli/src/audit_integrity.rs)
- [crates/nono-cli/src/audit_ledger.rs](crates/nono-cli/src/audit_ledger.rs)
- [crates/nono-cli/src/platform_client.rs](crates/nono-cli/src/platform_client.rs)
- [crates/nono-cli/src/rollback_runtime.rs](crates/nono-cli/src/rollback_runtime.rs)
- [crates/nono-cli/src/supervised_runtime.rs](crates/nono-cli/src/supervised_runtime.rs)
- [crates/nono-proxy/src/audit.rs](crates/nono-proxy/src/audit.rs)
- [crates/nono/src/audit.rs](crates/nono/src/audit.rs)
- [docs/cli/features/audit.mdx](docs/cli/features/audit.mdx)
- [docs/cli/internals/security-model.mdx](docs/cli/internals/security-model.mdx)
- [tests/integration/test_audit.sh](tests/integration/test_audit.sh)

</details>



The audit system in `nono` provides a tamper-evident record of all activities performed by a sandboxed agent. It is designed to ensure that the sandboxed process cannot modify its own activity logs, while providing cryptographic proof of the session's integrity and optional attestation via digital signatures.

## Overview of Audit Architecture

Audit recording is performed by the trusted supervisor (parent process) residing outside the sandbox boundary [docs/cli/internals/security-model.mdx:19-24](). This separation ensures that even if a sandboxed child process gains arbitrary code execution within its restricted environment, it cannot reach the audit files to delete or alter evidence of its actions [docs/cli/internals/security-model.mdx:26-27]().

### Data Flow and Code Entities

The following diagram illustrates the relationship between code entities in the supervisor domain and the persistent state stored in the filesystem.

**Audit Entity Relationship**
```mermaid
graph TD
    subgraph "Supervisor_Domain [nono-cli Supervised Runtime]"
        AuditRec["AuditRecorder"]
        IntSum["AuditIntegritySummary"]
        Signer["AuditSigner"]
        Proxy["nono_proxy::audit::SharedAuditLog"]
    end

    subgraph "Child_Domain [Sandboxed Child]"
        Agent["Agent Process"]
    end

    subgraph "Persistence_Layer [~/.local/state/nono/audit/]"
        EventsFile["audit-events.ndjson"]
        LedgerFile["ledger.ndjson"]
        MetaFile["session.json"]
        BundleFile["audit-attestation.bundle"]
    end

    Agent -- "Trapped Syscalls / Command Shims" --> AuditRec
    Proxy -- "NetworkAuditEvent" --> AuditRec
    AuditRec -- "append_event()" --> EventsFile
    AuditRec -- "finalize()" --> IntSum
    IntSum -- "Store in SessionMetadata" --> MetaFile
    Signer -- "write_audit_attestation()" --> BundleFile
    MetaFile -- "append_session()" --> LedgerFile
```
Sources: [crates/nono/src/audit.rs:245-250](), [crates/nono-cli/src/audit_integrity.rs:1-5](), [crates/nono-cli/src/audit_ledger.rs:23-50](), [docs/cli/internals/security-model.mdx:10-27](), [crates/nono-cli/src/supervised_runtime.rs:2-9]()

## AuditRecorder and Event Logging

The `AuditRecorder` class in `crates/nono/src/audit.rs` manages the append-only event log during a session [crates/nono/src/audit.rs:245-250](). It writes events to `audit-events.ndjson` in Newline Delimited JSON format [crates/nono/src/audit.rs:27]().

### Event Payload Variants
The system records several types of `AuditEventPayload` [crates/nono/src/audit.rs:49-99]():
*   **SessionStarted**: Records the redacted command line and start timestamp [crates/nono/src/audit.rs:52-62]().
*   **SessionEnded**: Records the exit code and duration [crates/nono/src/audit.rs:63-69]().
*   **CapabilityDecision**: Logs supervisor decisions regarding file or socket access [crates/nono/src/audit.rs:70-74]().
*   **Network**: Captures proxy-level decisions via `NetworkAuditEvent`, including allowed/denied hosts and credential injection events [crates/nono/src/audit.rs:84-88](), [crates/nono-proxy/src/audit.rs:155-190]().
*   **SandboxRuntime**: Captures platform-specific enforcement metadata like Landlock ABI versions [crates/nono/src/audit.rs:89-93]().
*   **CommandPolicy**: Records decisions made by the tool sandbox (e.g., shimmed git or npm calls) [crates/nono/src/audit.rs:94-98]().

### Redaction Policy
The `AuditRecorder` applies a `ScrubPolicy` to all logged events, ensuring that secrets like `--api-key` or `Authorization` headers are replaced with `[REDACTED]` before they hit the disk [crates/nono-cli/src/audit_integrity.rs:51-74](). If a non-default policy is used, the `ScrubPolicyDiff` is recorded in the session metadata to allow for later reconstruction of the scrubbing logic [crates/nono-cli/src/audit_integrity.rs:77-103]().

Sources: [crates/nono/src/audit.rs:49-99](), [crates/nono-cli/src/audit_integrity.rs:2-5](), [crates/nono-cli/src/audit_integrity.rs:51-103](), [crates/nono-proxy/src/audit.rs:1-9]()

## Integrity and Cryptographic Commitments

`nono` uses a three-layer integrity scheme to protect the audit trail: a rolling chain hash, a Merkle tree, and a global ledger.

### Rolling Chain Hash and Merkle Root
Each event in `audit-events.ndjson` is wrapped in an `AuditEventRecord` that includes:
1.  **Sequence Number**: A monotonic counter [crates/nono/src/audit.rs:205]().
2.  **Chain Hash**: A rolling SHA-256 hash that incorporates the hash of the previous event, ensuring the order of events cannot be changed [crates/nono/src/audit.rs:207]().
3.  **Leaf Hash**: A SHA-256 hash of the event payload itself [crates/nono/src/audit.rs:209]().

At the end of a session, `AuditRecorder::finalize()` produces an `AuditIntegritySummary` containing the final `chain_head` and the `merkle_root` of all event leaves [crates/nono/src/audit.rs:232-243]().

### The Audit Ledger
The `ledger.ndjson` file provides a global, cross-session integrity check. When a session ends, the supervisor appends a `LedgerRecord` to this file [crates/nono-cli/src/audit_ledger.rs:23-50]().
*   **Session Digest**: A hash of the entire `SessionMetadata` computed via `compute_session_digest` [crates/nono/src/audit.rs:1145-1155]().
*   **Ledger Chain**: Each ledger entry contains a `chain_hash` that links it to the previous session's entry, preventing the deletion of entire session directories from the history [crates/nono/src/audit.rs:1143]().
*   **Concurrency**: The ledger uses a `LedgerLock` (via `flock`) to ensure atomic appends when multiple nono sessions end simultaneously [crates/nono-cli/src/audit_ledger.rs:92-118]().

Sources: [crates/nono/src/audit.rs:200-243](), [crates/nono/src/audit.rs:1130-1160](), [crates/nono-cli/src/audit_ledger.rs:15-50](), [crates/nono-cli/src/audit_ledger.rs:92-118]()

## Audit Attestation (DSSE/in-toto)

For high-trust environments, `nono` supports signing the completed audit record using the `--audit-sign-key` flag [docs/cli/features/audit.mdx:155-163]().

The supervisor uses an `AuditSigner` to generate a **Dead Simple Signing Envelope (DSSE)** bundle [crates/nono-cli/src/audit_attestation.rs:12-16](). This bundle adheres to the **in-toto** statement format with a predicate type of `https://nono.sh/attestation/audit-session/alpha` [crates/nono/src/audit.rs:46-47]().

**Attestation Generation Flow**
```mermaid
graph LR
    subgraph "Session_Finalization [nono-cli Finalization]"
        Meta["SessionMetadata"] -- "sign_audit_attestation_bundle()" --> Bundle["DSSE Bundle"]
        Bundle -- "write_audit_attestation()" --> Disk["audit-attestation.bundle"]
    end
    
    subgraph "Entities [Code Entities]"
        Signer["AuditSigner"]
        KeyPair["trust::KeyPair"]
    end
    
    Signer --> KeyPair
    KeyPair -- "Signs Statement" --> Bundle
```
Sources: [crates/nono-cli/src/audit_attestation.rs:58-78](), [crates/nono/src/audit.rs:1040-1060](), [docs/cli/features/audit.mdx:123-153]()

## Verification Command

The `nono audit verify <SESSION_ID>` command performs a "three-point" verification to ensure the session is authentic.

| Verification Point | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Log Integrity** | `verify_audit_log` | Recomputes the rolling chain and Merkle root from `audit-events.ndjson` and compares them against `session.json` [crates/nono/src/audit.rs:470-500](). |
| **Ledger Check** | `verify_session_in_ledger` | Checks if the session's digest exists in the global `ledger.ndjson` and that the ledger's own hash chain is intact [crates/nono-cli/src/audit_ledger.rs:52-72](). |
| **Attestation** | `verify_audit_attestation` | Validates the DSSE signature in `audit-attestation.bundle` against a public key [crates/nono-cli/src/audit_attestation.rs:80-130](). |

Verification results are returned as a `LedgerVerificationResult` and `AuditAttestationVerificationResult`, which detail whether hashes matched and signatures were valid [crates/nono-cli/src/audit_ledger.rs:52-59](), [crates/nono-cli/src/audit_attestation.rs:85-130]().

Sources: [crates/nono-cli/src/audit_integrity.rs:4-5](), [crates/nono-cli/src/audit_ledger.rs:52-72](), [crates/nono-cli/src/audit_attestation.rs:80-130](), [crates/nono/src/audit.rs:470-500]()

---

# Page: Filesystem Rollback

# Filesystem Rollback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [crates/nono-cli/src/audit_session.rs](crates/nono-cli/src/audit_session.rs)
- [crates/nono-cli/src/command_display.rs](crates/nono-cli/src/command_display.rs)
- [crates/nono-cli/src/rollback_commands.rs](crates/nono-cli/src/rollback_commands.rs)
- [crates/nono-cli/src/rollback_preflight.rs](crates/nono-cli/src/rollback_preflight.rs)
- [crates/nono-cli/src/rollback_session.rs](crates/nono-cli/src/rollback_session.rs)
- [crates/nono-cli/src/session.rs](crates/nono-cli/src/session.rs)
- [crates/nono-cli/src/session_commands.rs](crates/nono-cli/src/session_commands.rs)
- [crates/nono-cli/src/state_paths.rs](crates/nono-cli/src/state_paths.rs)
- [crates/nono-proxy/src/filter.rs](crates/nono-proxy/src/filter.rs)
- [crates/nono/src/net_filter.rs](crates/nono/src/net_filter.rs)
- [crates/nono/src/undo/exclusion.rs](crates/nono/src/undo/exclusion.rs)
- [crates/nono/src/undo/merkle.rs](crates/nono/src/undo/merkle.rs)
- [crates/nono/src/undo/mod.rs](crates/nono/src/undo/mod.rs)
- [crates/nono/src/undo/object_store.rs](crates/nono/src/undo/object_store.rs)
- [crates/nono/src/undo/snapshot.rs](crates/nono/src/undo/snapshot.rs)
- [crates/nono/src/undo/types.rs](crates/nono/src/undo/types.rs)

</details>



The Filesystem Rollback system provides a high-fidelity mechanism for capturing, tracking, and reverting changes made to the host filesystem by sandboxed processes. It utilizes content-addressable storage (CAS) and Merkle-tree-based integrity verification to ensure that every modification, creation, or deletion can be inspected and undone with cryptographic certainty.

## Overview and Core Components

The rollback system is orchestrated by the `SnapshotManager` struct, which coordinates between the physical filesystem, an `ObjectStore` for content-addressable storage, an `ExclusionFilter` for path filtering, and a `MerkleTree` for integrity validation [crates/nono/src/undo/snapshot.rs:54-73]().

### Key Entities

| Entity | Role & Implementation Pointer |
| :--- | :--- |
| `SnapshotManager` | High-level orchestrator for baseline/incremental snapshots, change detection, and restoration [crates/nono/src/undo/snapshot.rs:62-73](). |
| `ObjectStore` | Content-addressable storage (CAS) that stores file blobs keyed by their SHA-256 hashes with sharded directory layouts [crates/nono/src/undo/object_store.rs:19-35](). |
| `ExclusionFilter` | Implements `.gitignore` semantics and custom glob patterns to filter tracked files per root [crates/nono/src/undo/exclusion.rs:53-70](). |
| `MerkleTree` | Cryptographic integrity tree committing to all tracked file states using domain-separated prefix hashing [crates/nono/src/undo/merkle.rs:1-25](). |
| `SnapshotManifest` | JSON document recording snapshot metadata, file states (`FileState`), symlinks, and the Merkle root [crates/nono/src/undo/types.rs:120-132]() |
| `WalkBudget` | Safety limits (`max_entries` and `max_bytes`) to prevent runaway directory walks in massive trees [crates/nono/src/undo/snapshot.rs:28-33](). |

### System Data Flow and Code Mapping

The following diagram maps high-level rollback concepts to their concrete code entities in the codebase:

**Rollback Component Architecture**
```mermaid
graph TD
    subgraph "nono-cli"
        RR["rollback_commands.rs"] --> SM["SnapshotManager"]
        RP["rollback_preflight.rs"] --> EF["ExclusionFilter"]
    end

    subgraph "nono (Core Library Space)"
        SM --> OS["ObjectStore"]
        SM --> EF["ExclusionFilter"]
        SM --> MT["MerkleTree"]
        SM --> WB["WalkBudget"]
    end

    subgraph "Storage & Manifests"
        OS --> BLOB["objects/{prefix}/{suffix}"]
        SM --> SNAP["snapshots/NNN.json"]
    end
```
**Sources:** [crates/nono-cli/src/rollback_commands.rs:18-22](), [crates/nono-cli/src/rollback_preflight.rs:12-16](), [crates/nono/src/undo/snapshot.rs:28-73](), [crates/nono/src/undo/object_store.rs:19-25]()

## Snapshot Lifecycle and Walk Operations

### 1. Preflight Scan
Before creating a baseline, the CLI runs a preflight check to detect large unexcluded directories (e.g., `.git`, `node_modules`, `target`) [crates/nono-cli/src/rollback_preflight.rs:1-10]().
- **Detection**: Uses name-based matching against `KNOWN_HEAVY_DIRS` and size-based detection (threshold of 10,000 files) [crates/nono-cli/src/rollback_preflight.rs:18-34]().
- **Bounded Walk**: Performs a shallow probe (`run_preflight`) to estimate total file count without excessive latency [crates/nono-cli/src/rollback_preflight.rs:85-138]().

### 2. Baseline Creation (`SnapshotManager::create_baseline`)
The `SnapshotManager` performs a baseline walk of all `tracked_paths` [crates/nono/src/undo/snapshot.rs:148-170]().
- **Walk and Store**: The system visits every file not excluded by the `ExclusionFilter`, enforcing the `WalkBudget` limits (`max_entries`: 300,000, `max_bytes`: 2 GiB) [crates/nono/src/undo/snapshot.rs:28-42]().
- **Hashing & CAS**: Files are hashed via SHA-256 and stored via `ObjectStore` [crates/nono/src/undo/snapshot.rs:153-154]().
- **Manifest**: Snapshot 0 is written to `snapshots/000.json` containing `FileState` records (`hash`, `size`, `mtime`, `permissions`) and the `MerkleTree` root [crates/nono/src/undo/snapshot.rs:157-166]().

### 3. Incremental Snapshot (`SnapshotManager::create_incremental`)
Incremental snapshots compare the current state to the previous manifest [crates/nono/src/undo/snapshot.rs:176-184]().
- **Fast Comparison**: Uses `mtime` and `size` as a fast check to skip unchanged files [crates/nono/src/undo/snapshot.rs:395-403]().
- **Change Types**: Detects `Created`, `Modified`, `Deleted`, and `PermissionsChanged` [crates/nono/src/undo/types.rs:135-144]().
- **Persistence**: Writes an incremental manifest and records the specific `Change` vector [crates/nono/src/undo/snapshot.rs:179-195]().

### 4. Atomic Restoration and Symlink Protection
Restoring a snapshot via `restore_to_snapshot` reverts the filesystem state [crates/nono/src/undo/snapshot.rs:218-245]().
- **Deletion**: Files present in the current state but absent in the target manifest are pruned [crates/nono/src/undo/snapshot.rs:232-237]().
- **Atomic Write**: Files are retrieved from the `ObjectStore`, written to a temporary staging file, validated via SHA-256 hash check, and atomically renamed into place [crates/nono/src/undo/object_store.rs:112-154]().
- **Symlink Protection**: Symlinks are tracked separately (`walks.symlinks`) and restored with explicit link validation to prevent path traversal vulnerabilities [crates/nono/src/undo/snapshot.rs:49-52]().

**Sources:** [crates/nono/src/undo/snapshot.rs:28-245](), [crates/nono/src/undo/object_store.rs:112-154](), [crates/nono-cli/src/rollback_preflight.rs:1-138]()

## Storage and Content-Addressable Object Store

The `ObjectStore` implements content-addressable storage (CAS) to deduplicate file contents across sessions and snapshots [crates/nono/src/undo/object_store.rs:1-25]().

- **Location**: Default storage resides under `$XDG_STATE_HOME/nono/audit/` or rollback state directories [crates/nono-cli/src/audit_session.rs:32-35]().
- **Sharding**: Objects are stored under `objects/{prefix}/{suffix}`, where `{prefix}` is the first two hex characters of the SHA-256 `ContentHash` [crates/nono/src/undo/types.rs:31-43]().
- **Integrity**: Every retrieval verifies the content against the expected `ContentHash` to guarantee immutability and detect corruption [crates/nono/src/undo/object_store.rs:129-144]().

**Sources:** [crates/nono/src/undo/object_store.rs:1-144](), [crates/nono/src/undo/types.rs:31-43](), [crates/nono-cli/src/audit_session.rs:32-35]()

## Exclusion Semantics and Merkle Tree Integrity

### Exclusion Semantics (`ExclusionFilter`)
The `ExclusionFilter` preserves `.gitignore` semantics by interpreting rules relative to the directory they originated from [crates/nono/src/undo/snapshot.rs:66-69]().
- Supports force-include patterns, gitignore file hierarchy walking, and custom glob patterns [crates/nono/src/undo/exclusion.rs:66-125]().

### Merkle Tree Integrity (`MerkleTree`)
Every snapshot computes a `MerkleTree` root that commits to the entire filesystem state [crates/nono/src/undo/merkle.rs:1-25]().
- **Leaf Nodes**: Computed as `SHA-256(0x00 || path_bytes || content_hash)` [crates/nono/src/undo/merkle.rs:109-120]().
- **Internal Nodes**: Computed as `SHA-256(0x01 || left_child || right_child)` [crates/nono/src/undo/merkle.rs:132-141]().
- **Domain Separation**: Uses distinct prefixes (`0x00` vs `0x01`) per RFC 6962 to prevent second-preimage attacks [crates/nono/src/undo/merkle.rs:19-23]().

**Sources:** [crates/nono/src/undo/exclusion.rs:53-125](), [crates/nono/src/undo/merkle.rs:1-141](), [crates/nono/src/undo/snapshot.rs:66-69]()

## Rollback CLI Commands

The `nono rollback` command group provides the interface for inspecting and reverting session states [crates/nono-cli/src/rollback_commands.rs:66-74]().

| Subcommand | Function | Code Entry Point |
| :--- | :--- | :--- |
| `list` | Lists sessions grouped by project path with change counts [crates/nono-cli/src/rollback_commands.rs:80](). | `cmd_list` |
| `show` | Displays specific file changes (diff-like) for a given session [crates/nono-cli/src/rollback_commands.rs:222](). | `cmd_show` |
| `restore` | Reverts the filesystem to the baseline or incremental state of a session [crates/nono-cli/src/rollback_commands.rs:315](). | `cmd_restore` |
| `verify` | Verifies the Merkle root and CAS integrity for a session [crates/nono-cli/src/rollback_commands.rs:400](). | `cmd_verify` |
| `cleanup` | Removes session data or prunes based on age/size rules [crates/nono-cli/src/rollback_commands.rs:468](). | `cmd_cleanup` |

**Sources:** [crates/nono-cli/src/rollback_commands.rs:66-468]()

## Code Entity Mapping

The following class diagram illustrates the primary structural relationships within the rollback library:

**Rollback Implementation Map**
```mermaid
classDiagram
    class SnapshotManager {
        +create_baseline() SnapshotManifest
        +create_incremental() (SnapshotManifest, Vec<Change>)
        +restore_to_snapshot() Result
        -walk_and_store() WalkResult
    }
    class ObjectStore {
        +store_file(path) ContentHash
        +retrieve_to(hash, target) Result
        -write_object(hash, content) Result
    }
    class ExclusionFilter {
        +is_excluded(path) bool
    }
    class MerkleTree {
        +from_manifest(files) MerkleTree
        +root() ContentHash
    }

    SnapshotManager --> ObjectStore : "persists blobs"
    SnapshotManager --> ExclusionFilter : "filters walk"
    SnapshotManager --> MerkleTree : "computes integrity"
    ObjectStore --> ContentHash : "indexed by"
```
**Sources:** [crates/nono/src/undo/snapshot.rs:62-184](), [crates/nono/src/undo/object_store.rs:19-50](), [crates/nono/src/undo/merkle.rs:30-45]()

---

# Page: C FFI Bindings

# C FFI Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/c/include/nono.h](bindings/c/include/nono.h)
- [bindings/c/src/capability_set.rs](bindings/c/src/capability_set.rs)
- [bindings/c/src/lib.rs](bindings/c/src/lib.rs)
- [bindings/c/src/state.rs](bindings/c/src/state.rs)
- [bindings/c/src/types.rs](bindings/c/src/types.rs)
- [crates/nono/src/error.rs](crates/nono/src/error.rs)
- [crates/nono/src/state.rs](crates/nono/src/state.rs)

</details>



The `nono-ffi` crate (located in `bindings/c`) provides a stable C ABI for the `nono` capability-based sandboxing library. This interface allows non-Rust consumers—such as Go, Python, Swift, and Node.js—to construct capability sets, query sandbox policies, and apply irreversible sandboxing to the current process.

The FFI layer is defined in `bindings/c/src/lib.rs` and exposes an opaque pointer-based API to manage memory safely across the language boundary [bindings/c/src/lib.rs:1-19]().

### API Architecture and Memory Model

The C API follows a consistent pattern for object lifecycle and error handling. Opaque handles are used for core Rust types to prevent implementation details from leaking into the C header.

*   **Opaque Handles**: Types like `NonoCapabilitySet`, `NonoQueryContext`, and `NonoSandboxState` are heap-allocated in Rust and managed via pointers [bindings/c/src/lib.rs:8-10]().
*   **Memory Ownership**: Strings (`char*`) and opaque handles returned by the library are caller-owned and must be freed using dedicated functions like `nono_string_free` or `nono_capability_set_free` [bindings/c/src/lib.rs:12-16]().
*   **Error Handling**: Functions generally return a `NonoErrorCode`. Detailed error messages are stored in thread-local storage and can be retrieved via `nono_last_error()` [bindings/c/src/lib.rs:46-51]().
*   **Diagnostic Codes**: The FFI also exposes `NonoDiagnosticCode` to provide structured error categories such as `NONO_DIAGNOSTIC_CODE_SANDBOX_DENIED_PATH` or `NONO_DIAGNOSTIC_CODE_TRUST_VERIFICATION_FAILED` [bindings/c/include/nono.h:116-133]().

#### C FFI Type Mapping
| C Type (FFI) | Rust Equivalent | Purpose |
| :--- | :--- | :--- |
| `NonoCapabilitySet*` | `nono::CapabilitySet` | Collection of allowed FS and Network resources [bindings/c/src/capability_set.rs:12-14]() |
| `NonoSandboxState*` | `nono::SandboxState` | Serializable snapshot of capabilities [bindings/c/src/state.rs:13-15]() |
| `NonoQueryContext*` | `nono::query::QueryContext` | Interface for checking permissions without applying them [bindings/c/src/query.rs:15-17]() |
| `NonoErrorCode` | `nono::NonoError` | Enum mapping Rust errors to stable integers [bindings/c/src/types.rs:154-185]() |

Sources: [bindings/c/src/lib.rs:1-51](), [bindings/c/src/types.rs:154-185](), [bindings/c/src/capability_set.rs:8-15](), [bindings/c/include/nono.h:116-133]()

---

## 9.1 C API Reference

The C API surface is exposed via `nono.h`, generated automatically using `cbindgen`. It provides capability set construction, filesystem and socket capability bindings, sandbox application routines, and error translation logic [bindings/c/src/lib.rs:87-159]().

For detailed documentation of every `extern "C"` function, parameter validation rules, memory lifecycle guidelines, cdylib/staticlib build targets, and safe wrapper patterns, see [C API Reference](#9.1).

Sources: [bindings/c/include/nono.h:1-111](), [bindings/c/src/lib.rs:87-159]()

---

## 9.2 Language Binding Ecosystem

The C FFI bindings serve as the foundational interface for higher-level downstream language runtimes. The ecosystem includes official bindings for Python (`nono-py`), TypeScript (`nono-ts`), and Go (`nono-go`). 

For information on how these bindings are versioned, tested, and released in synchronization with the core library via repository dispatch events and automated scripts, see [Language Binding Ecosystem](#9.2).

Sources: [bindings/c/src/lib.rs:1-40]()

---

# Page: C API Reference

# C API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [bindings/c/Cargo.toml](bindings/c/Cargo.toml)
- [bindings/c/include/nono.h](bindings/c/include/nono.h)
- [bindings/c/src/capability_set.rs](bindings/c/src/capability_set.rs)
- [bindings/c/src/lib.rs](bindings/c/src/lib.rs)
- [bindings/c/src/state.rs](bindings/c/src/state.rs)
- [bindings/c/src/types.rs](bindings/c/src/types.rs)
- [crates/nono-cli/Cargo.toml](crates/nono-cli/Cargo.toml)
- [crates/nono-proxy/Cargo.toml](crates/nono-proxy/Cargo.toml)
- [crates/nono/Cargo.toml](crates/nono/Cargo.toml)
- [crates/nono/src/error.rs](crates/nono/src/error.rs)
- [crates/nono/src/state.rs](crates/nono/src/state.rs)

</details>



The `nono-ffi` crate provides a stable C ABI for the `nono` sandboxing library, enabling integration with languages that support C FFI (Go, Swift, Python, Java, Zig, etc.) [bindings/c/src/lib.rs:1-5](). This interface allows external consumers to construct capability sets, query permission states, manage sandbox lifecycle, and apply sandboxing to child processes.

Sources: [bindings/c/src/lib.rs:1-5]()

## Build Artifacts and Integration

The FFI layer is built as a `cdylib` or `staticlib`, producing shared libraries (`libnono.so` on Linux, `libnono.dylib` on macOS) or static archives (`libnono.a`) [bindings/c/src/lib.rs:33-40](). The corresponding header file `nono.h` is automatically generated by `cbindgen` during the build process [bindings/c/include/nono.h:1-3]().

### Memory Ownership Rules
*   **Opaque Pointers:** Types like `NonoCapabilitySet*`, `NonoQueryContext*`, and `NonoSandboxState*` are caller-owned. They must be destroyed using their respective `_free()` functions (e.g., `nono_capability_set_free()`, `nono_sandbox_state_free()`) [bindings/c/src/lib.rs:6-10](). All `_free()` entrypoints are NULL-safe.
*   **Strings:** Any `char*` returned by the library is caller-owned and must be freed with `nono_string_free()` [bindings/c/src/lib.rs:12-13](). Passing `NULL` is safe.
*   **Borrowed Inputs:** `const char*` parameters passed into the library are borrowed; the library copies whatever data it needs to persist during execution [bindings/c/src/lib.rs:18-19]().

Sources: [bindings/c/src/lib.rs:6-19](), [bindings/c/src/lib.rs:33-40](), [bindings/c/include/nono.h:1-3]()

## System Architecture: FFI to Core Mapping

The following diagram bridges natural language capabilities to code entities across the FFI boundary, showing how C declarations map to internal Rust structs and functions.

### Natural Language to Code Entity Space: FFI Core Bridge
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_CAPS["Capability Set Management"]
        NL_STATE["Sandbox State Snapshot"]
        NL_QUERY["Permission Query Engine"]
        NL_ERR["Thread-Local Error Store"]
    end

    subgraph "CodeEntitySpace"
        C_CAPS["NonoCapabilitySet* in nono.h"]
        C_STATE["NonoSandboxState* in nono.h"]
        C_QUERY["NonoQueryContext* in nono.h"]
        C_ERR["NonoErrorCode in nono.h"]

        R_FFI_CAPS["capability_set::NonoCapabilitySet"]
        R_FFI_STATE["state::NonoSandboxState"]
        R_FFI_QUERY["query::NonoQueryContext"]
        R_MAP_ERR["map_error() in lib.rs"]

        R_CORE_CAPS["nono::CapabilitySet"]
        R_CORE_STATE["nono::SandboxState"]
        R_CORE_QUERY["nono::query::QueryContext"]
        R_CORE_ERR["nono::NonoError"]
    end

    NL_CAPS --> C_CAPS
    NL_STATE --> C_STATE
    NL_QUERY --> C_QUERY
    NL_ERR --> C_ERR

    C_CAPS --> R_FFI_CAPS
    C_STATE --> R_FFI_STATE
    C_QUERY --> R_FFI_QUERY
    C_ERR --> R_MAP_ERR

    R_FFI_CAPS -- "wraps" --> R_CORE_CAPS
    R_FFI_STATE -- "wraps" --> R_CORE_STATE
    R_FFI_QUERY -- "wraps" --> R_CORE_QUERY
    R_MAP_ERR -- "translates" --> R_CORE_ERR
```
Sources: [bindings/c/src/lib.rs:21-27](), [bindings/c/src/capability_set.rs:12-14](), [bindings/c/src/state.rs:13-15](), [bindings/c/src/query.rs:15-17]()

## Capability Set Construction

The `NonoCapabilitySet` is the primary object for defining sandbox policies. It aggregates filesystem, socket, and network permissions before they are committed to a sandbox or serialized.

### Key Functions
| Function | Purpose |
| :--- | :--- |
| `nono_capability_set_new()` | Allocates a new, empty capability set [bindings/c/src/capability_set.rs:29](). |
| `nono_capability_set_allow_path()` | Grants access to a directory and its contents [bindings/c/src/capability_set.rs:63](). |
| `nono_capability_set_allow_file()` | Grants access to a specific file [bindings/c/src/capability_set.rs:110](). |
| `nono_capability_set_set_network_blocked()` | Configures outbound network blocking [bindings/c/src/capability_set.rs:155](). |

### Access Modes
Filesystem capabilities require an access mode integer constant defined in `nono.h` [bindings/c/include/nono.h:21-26]():
*   `NONO_ACCESS_MODE_READ` (0) [bindings/c/include/nono.h:21]()
*   `NONO_ACCESS_MODE_WRITE` (1) [bindings/c/include/nono.h:23]()
*   `NONO_ACCESS_MODE_READ_WRITE` (2) [bindings/c/include/nono.h:25]()

### Introspection of Capabilities
The FFI provides index-based accessors to inspect the contents of a `NonoCapabilitySet` [bindings/c/src/fs_capability.rs:1-8]().
*   `nono_capability_set_fs_count()`: Returns the total number of FS capabilities [bindings/c/src/fs_capability.rs:17]().
*   `nono_capability_set_fs_resolved()`: Returns the canonicalized path at a specific index [bindings/c/src/fs_capability.rs:57]().
*   `nono_capability_set_fs_source_tag()`: Returns the origin (`User`, `Profile`, `Group`, `System`) of the capability [bindings/c/src/fs_capability.rs:131]().

Sources: [bindings/c/src/capability_set.rs:1-237](), [bindings/c/src/fs_capability.rs:1-180](), [bindings/c/include/nono.h:21-31]()

## Sandbox State and Queries

The API supports introspection of capabilities through `NonoQueryContext` and snapshot serialization via `NonoSandboxState`.

### State Lifecycle and Serialization Bridge
The following diagram connects the abstract concepts of state persistence and deserialization to their concrete code entities across the C/Rust boundary.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_SNAPSHOT["Capture Active Capabilities"]
        NL_SERIALIZE["Export to JSON String"]
        NL_RESTORE["Reconstruct Capability Set"]
    end

    subgraph "CodeEntitySpace"
        C_STATE_FROM["nono_sandbox_state_from_caps()"]
        C_STATE_JSON["nono_sandbox_state_to_json()"]
        C_STATE_CAPS["nono_sandbox_state_to_caps()"]

        R_STATE_STRUCT["nono::SandboxState"]
        R_CAPS_STRUCT["nono::CapabilitySet"]
    end

    NL_SNAPSHOT --> C_STATE_FROM
    NL_SERIALIZE --> C_STATE_JSON
    NL_RESTORE --> C_STATE_CAPS

    C_STATE_FROM --> R_STATE_STRUCT
    C_STATE_JSON --> R_STATE_STRUCT
    C_STATE_CAPS --> R_CAPS_STRUCT
    R_STATE_STRUCT -- "to_caps()" --> R_CAPS_STRUCT
```
Sources: [bindings/c/src/state.rs:26-37](), [bindings/c/src/state.rs:68-80](), [bindings/c/src/state.rs:121-136](), [crates/nono/src/state.rs:12-32]()

### State Serialization Functions
*   `nono_sandbox_state_from_caps()`: Snapshots a capability set into a `NonoSandboxState` handle [bindings/c/src/state.rs:26]().
*   `nono_sandbox_state_to_json()`: Serializes state to a caller-owned JSON string [bindings/c/src/state.rs:68]().
*   `nono_sandbox_state_from_json()`: Reconstructs a state handle from a JSON string [bindings/c/src/state.rs:91]().
*   `nono_sandbox_state_to_caps()`: Converts a state snapshot back into a validated `NonoCapabilitySet` [bindings/c/src/state.rs:121]().

Sources: [bindings/c/src/state.rs:8-136]()

## Error Handling and Diagnostics

Nono uses a thread-local error store to capture context when an FFI function returns a non-zero `NonoErrorCode` [bindings/c/src/lib.rs:46-51]().

### Error Retrieval Flow
1. Check the return value of an FFI function against `NonoErrorCode`.
2. If negative, call `nono_last_error()` to retrieve the human-readable string [bindings/c/src/lib.rs:15-16]().
3. Call `nono_last_diagnostic_code()` to obtain the structured `NonoDiagnosticCode` [bindings/c/src/lib.rs:73-75]().
4. Optionally call `last_remediation_json()` to fetch structured recovery guidance if supported [bindings/c/src/lib.rs:78-80]().

### Error Code Mapping
The `map_error` function explicitly translates internal `NonoError` variants to C-compatible `NonoErrorCode` enumerators [bindings/c/src/lib.rs:87-159]():

| Rust `NonoError` Variant | C `NonoErrorCode` Constant | Integer |
| :--- | :--- | :--- |
| `PathNotFound` | `NONO_ERROR_CODE_ERR_PATH_NOT_FOUND` | -1 [bindings/c/src/lib.rs:99]() |
| `ExpectedDirectory` | `NONO_ERROR_CODE_ERR_EXPECTED_DIRECTORY` | -2 [bindings/c/src/lib.rs:100]() |
| `ExpectedFile` / `ExpectedUnixSocket` | `NONO_ERROR_CODE_ERR_EXPECTED_FILE` | -3 [bindings/c/src/lib.rs:101-103]() |
| `PathCanonicalization` | `NONO_ERROR_CODE_ERR_PATH_CANONICALIZATION` | -4 [bindings/c/src/lib.rs:104]() |
| `NoCapabilities` / `NoCommand` | `NONO_ERROR_CODE_ERR_NO_CAPABILITIES` | -5 [bindings/c/src/lib.rs:105-107]() |
| `SandboxInit` / Landlock errors | `NONO_ERROR_CODE_ERR_SANDBOX_INIT` | -6 [bindings/c/src/lib.rs:109]() |
| `UnsupportedPlatform` | `NONO_ERROR_CODE_ERR_UNSUPPORTED_PLATFORM` | -7 [bindings/c/src/lib.rs:110]() |
| `BlockedCommand` | `NONO_ERROR_CODE_ERR_BLOCKED_COMMAND` | -8 [bindings/c/src/lib.rs:111]() |
| `ConfigParse` / Profile errors | `NONO_ERROR_CODE_ERR_CONFIG_PARSE` | -9 [bindings/c/src/lib.rs:119-136]() |
| `TrustVerification` etc. | `NONO_ERROR_CODE_ERR_TRUST_VERIFICATION` | -13 [bindings/c/src/lib.rs:143-149]() |

Sources: [bindings/c/src/lib.rs:46-159](), [crates/nono/src/error.rs:8-211](), [bindings/c/include/nono.h:50-111]()

## Platform Support Information

Before applying a sandbox, consumer applications can query host platform capabilities via `nono_sandbox_support_info()`. This returns a `NonoSupportInfo` struct containing an `is_supported` boolean and platform-specific detail strings (such as Landlock ABI version checks on Linux) [bindings/c/include/nono.h:230-243]().

Sources: [bindings/c/include/nono.h:230-243]()

---

# Page: Language Binding Ecosystem

# Language Binding Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/c/include/nono.h](bindings/c/include/nono.h)
- [bindings/c/src/capability_set.rs](bindings/c/src/capability_set.rs)
- [bindings/c/src/lib.rs](bindings/c/src/lib.rs)
- [bindings/c/src/state.rs](bindings/c/src/state.rs)
- [bindings/c/src/types.rs](bindings/c/src/types.rs)
- [crates/nono/src/error.rs](crates/nono/src/error.rs)
- [crates/nono/src/state.rs](crates/nono/src/state.rs)
- [scripts/downstream-workflows/bump-nono-docs.yml](scripts/downstream-workflows/bump-nono-docs.yml)
- [scripts/downstream-workflows/bump-nono-go.yml](scripts/downstream-workflows/bump-nono-go.yml)
- [scripts/downstream-workflows/bump-nono-py.yml](scripts/downstream-workflows/bump-nono-py.yml)
- [scripts/downstream-workflows/bump-nono-registry.yml](scripts/downstream-workflows/bump-nono-registry.yml)
- [scripts/downstream-workflows/bump-nono-ts.yml](scripts/downstream-workflows/bump-nono-ts.yml)
- [scripts/push-downstream-workflows.sh](scripts/push-downstream-workflows.sh)

</details>



The purpose of this page is to document the downstream language bindings (`nono-py`, `nono-ts`, `nono-go`) and the automated release synchronization system that keeps them aligned with the core Rust library (`nono`). This ecosystem relies on C FFI wrappers [bindings/c/src/lib.rs:1-5]() and `repository_dispatch` GitHub Actions workflows [scripts/downstream-workflows/bump-nono-go.yml:4-5]() to propagate core upgrades across all client wrappers seamlessly.

## Ecosystem Architecture & Repositories

The nono ecosystem bridges the core sandboxing engine into higher-level runtime environments. Downstream bindings consume `nono` either as native Rust extensions (`pyo3` for Python, `napi-rs` for TypeScript) or via compiled C FFI static libraries (`libnono_ffi.a`) for Go [bindings/c/src/lib.rs:1-5]().

| Repository | Language / Target | Integration Mechanism | Key Source Citations |
|:---|:---|:---|:---|
| `nono-py` | Python | Rust extension via `pyo3` | [scripts/downstream-workflows/bump-nono-py.yml:46-53]() |
| `nono-ts` | TypeScript / Node.js | Rust extension via `napi-rs` | [scripts/downstream-workflows/bump-nono-ts.yml:46-52]() |
| `nono-go` | Go | CGO linking to `libnono_ffi.a` | [scripts/downstream-workflows/bump-nono-go.yml:57-73]() |
| `nono-registry` | Service / Workspace | Cargo workspace dependency | [scripts/downstream-workflows/bump-nono-registry.yml:46-59]() |
| `nono-docs` | Documentation | Repository dispatch sync | [scripts/push-downstream-workflows.sh:14-20]() |

Sources:
- [bindings/c/src/lib.rs:1-5]()
- [scripts/downstream-workflows/bump-nono-go.yml:57-73]()
- [scripts/push-downstream-workflows.sh:14-20]()

## Automated Release Synchronization & Dispatch Flow

Synchronization across repositories is managed via GitHub `repository_dispatch` events triggered when a new version tag (`v*`) is pushed to `nolabs-ai/nono`. The script `scripts/push-downstream-workflows.sh` provisions and configures downstream workflow hooks [scripts/push-downstream-workflows.sh:1-94]().

Below is a diagram bridging the natural language workflow description to specific script and workflow code entities in the repository:

**Release Synchronization Pipeline**
```mermaid
sequenceDiagram
    autonumber
    participant CoreRelease as "release.yml (nolabs-ai/nono)"
    participant DispatchScript as "push-downstream-workflows.sh"
    participant GoWorkflow as "bump-nono-go.yml"
    participant PyWorkflow as "bump-nono-py.yml"

    CoreRelease->>DispatchScript: "Dispatch nono-release event"
    DispatchScript->>GoWorkflow: "Trigger repository_dispatch (types: [nono-release])"
    GoWorkflow->>GoWorkflow: "cargo build --release -p nono-ffi"
    DispatchScript->>PyWorkflow: "Trigger repository_dispatch (types: [nono-release])"
    PyWorkflow->>PyWorkflow: "sed update in Cargo.toml"
```

Sources:
- [scripts/downstream-workflows/bump-nono-py.yml:4-5]()
- [scripts/downstream-workflows/bump-nono-go.yml:4-5]()
- [scripts/push-downstream-workflows.sh:1-20]()

## Language-Specific Bump Mechanics

Downstream repositories maintain tailored `.github/workflows/bump-nono.yml` automation scripts to handle their specific dependency topologies.

### Rust-Based Bindings (`nono-py` and `nono-ts`)
For `nono-py` and `nono-ts`, version updates modify the workspace or crate dependencies in `Cargo.toml` using `sed` in-place replacements [scripts/downstream-workflows/bump-nono-py.yml:46-53](), [scripts/downstream-workflows/bump-nono-ts.yml:46-52](). For instance, `bump-nono-py.yml` targets both the `nono` core crate and `nono-proxy` dependencies [scripts/downstream-workflows/bump-nono-py.yml:51-52]().

### Go Bindings and C-FFI Cross-Compilation (`nono-go`)
Because Go cannot depend directly on Rust source crates, `bump-nono-go.yml` performs a multi-platform cross-compilation matrix [scripts/downstream-workflows/bump-nono-go.yml:17-40]():
1. Clones the core `nono` repository at the specific tag `NONO_VERSION` [scripts/downstream-workflows/bump-nono-go.yml:43-46]().
2. Invokes `cargo build --release --target ... -p nono-ffi` for targets including `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu` (via `cross`), `x86_64-apple-darwin`, and `aarch64-apple-darwin` [scripts/downstream-workflows/bump-nono-go.yml:25-64]().
3. Copies generated static archives (`libnono_ffi.a`) and shared headers (`nono.h`) into `internal/clib/${platform}/` and opens an automated pull request [scripts/downstream-workflows/bump-nono-go.yml:118-135]().

Sources:
- [scripts/downstream-workflows/bump-nono-go.yml:17-145]()
- [scripts/downstream-workflows/bump-nono-py.yml:46-53]()
- [scripts/downstream-workflows/bump-nono-ts.yml:46-52]()

## FFI Layer and Error Mapping Pipeline

The `nono-ffi` crate (`bindings/c`) exposes a stable C ABI (`nono.h`) [bindings/c/include/nono.h:1-12]() that maps complex Rust error variants into C-compatible integer codes (`NonoErrorCode`) while preserving diagnostics in thread-local storage [bindings/c/src/lib.rs:43-159]().

The following diagram bridges the high-level error handling concept to the concrete functions and variables defined in the FFI codebase:

**Error Mapping and Thread-Local Storage Architecture**
```mermaid
graph TD
    RustError["nono::NonoError (crates/nono/src/error.rs)"] -->|passed to| MapError["map_error() (bindings/c/src/lib.rs)"]
    MapError -->|returns| ErrCode["NonoErrorCode (bindings/c/src/types.rs)"]
    MapError -->|stores message| TlsError["LAST_ERROR (bindings/c/src/lib.rs)"]
    MapError -->|stores diag code| TlsDiag["LAST_DIAGNOSTIC_CODE (bindings/c/src/lib.rs)"]
    MapError -->|stores json| TlsRem["LAST_REMEDIATION_JSON (bindings/c/src/lib.rs)"]
    ClientCall["External C FFI Caller"] -->|receives| ErrCode
    ClientCall -->|invokes nono_last_error()| TlsError
```

Sources:
- [bindings/c/src/lib.rs:43-159]()
- [bindings/c/src/types.rs:148-185]()
- [crates/nono/src/error.rs:6-211]()

---

# Page: Infrastructure and CI/CD

# Infrastructure and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docs-dispatch.yml](.github/workflows/docs-dispatch.yml)
- [.github/workflows/pr-label.yml](.github/workflows/pr-label.yml)
- [.github/workflows/pr-summary.yml](.github/workflows/pr-summary.yml)
- [.github/workflows/project-automation.yml](.github/workflows/project-automation.yml)
- [Makefile](Makefile)
- [crates/nono-cli/src/approval_runtime.rs](crates/nono-cli/src/approval_runtime.rs)
- [scripts/run_all_tests.sh](scripts/run_all_tests.sh)
- [scripts/wsl-dev.sh](scripts/wsl-dev.sh)

</details>



This section provides an overview of the build, test, release, and packaging infrastructure for `nono`. The project utilizes GitHub Actions for continuous integration and delivery, ensuring cross-platform compatibility across Linux and macOS, binary portability, and secure artifact distribution.

## CI/CD Architecture Overview

The automation infrastructure is designed around workflows that handle code quality, multi-platform binary distribution, containerization, and supply chain security.

Title: "CI/CD Workflow Relationships"
```mermaid
graph TD
    subgraph "Development"
        PR["Pull Request"]
        Push["Push to Main"]
    end

    subgraph "CI Pipeline"
        CI["ci.yml"]
        Lint["Linting/Fmt"]
        Test["Unit/Integration Tests"]
        Portability["Portability Check (objdump)"]
    end

    subgraph "Release Process"
        Tag["Git Tag (v*)"]
        Rel["release.yml"]
        Cross["Cross-Compilation (cross)"]
        Attest["Attest (Actions Attest)"]
    end

    subgraph "Distribution"
        Img["image-build.yml"]
        GHCR["GHCR.io (Docker)"]
        Bin["GitHub Release (Tar/Deb/Rpm)"]
    end

    PR --> CI
    Push --> CI
    CI --> Lint
    CI --> Test
    CI --> Portability

    Tag --> Rel
    Rel --> Cross
    Rel --> Attest
    Attest --> Bin
    
    Rel -- "completed" --> Img
    Img --> GHCR
```
Sources: [.github/workflows/ci.yml:1-8]()

Title: "Mapping Automation Workflows and Scripts to Code Entities"
```mermaid
graph LR
    subgraph "Automation and Scripts"
        W_CI[".github/workflows/ci.yml"]
        MK["Makefile"]
        TST_SH["scripts/run_all_tests.sh"]
        WSL_SH["scripts/wsl-dev.sh"]
    end

    subgraph "Code Components"
        CLI["crates/nono-cli"]
        CORE["crates/nono"]
        PROXY["crates/nono-proxy"]
        FFI["bindings/c"]
    end

    W_CI -- "verifies" --> FFI
    W_CI -- "tests" --> CLI
    MK -- "builds target" --> CORE
    MK -- "runs clippy" --> PROXY
    TST_SH -- "orchestrates" --> CLI
    WSL_SH -- "syncs workspace" --> CORE
```
Sources: [.github/workflows/ci.yml:168-189](), [Makefile:21-28](), [scripts/run_all_tests.sh:1-45](), [scripts/wsl-dev.sh:1-35]()

---

## CI Pipeline
The CI pipeline (`ci.yml`) is the primary gatekeeper for code quality. It executes on every pull request and push to the `main` branch, featuring change detection, `actionlint`, `shellcheck`, cargo tests, FFI header synchronization, and portability assertions.

For details, see [CI Pipeline](#10.1).

Sources: [.github/workflows/ci.yml:1-120]()

---

## Release and Packaging
The release workflow manages the production of optimized binaries for multiple architectures, cross-compilation via `cross`, Crates.io publishing, and SLSA provenance attestation.

For details, see [Release and Packaging](#10.2).

Sources: [.github/workflows/ci.yml:1-8]()

---

## Container Images and Docker
`nono` provides official container images via GitHub Container Registry (GHCR) using multi-platform manifests and various `Dockerfile` variants (standard, CI, musl, chainguard).

For details, see [Container Images and Docker](#10.3).

Sources: [.github/workflows/image-build.yml:1-7]()

---

## Testing Infrastructure
The testing infrastructure combines cargo unit/integration tests with script-based suites (`scripts/run_all_tests.sh`) and WSL2 development workflows (`scripts/wsl-dev.sh`).

For details, see [Testing Infrastructure](#10.4).

Sources: [scripts/run_all_tests.sh:1-45](), [scripts/wsl-dev.sh:1-35](), [Makefile:9-66]()

---

## Local Development and Build Targets

Local orchestration is driven by `Makefile` targets and development scripts:

| Target / Script | Description |
| :--- | :--- |
| `make build` | Builds the core library (`nono`) and CLI (`nono-cli`) [Makefile:19-25]() |
| `make test` | Runs all workspace tests using `cargo test --workspace` [Makefile:50-54]() |
| `make check` | Runs `clippy` linter and format verification [Makefile:90-103]() |
| `scripts/run_all_tests.sh` | Orchestrates parallel execution of shell integration test suites [scripts/run_all_tests.sh:1-45]() |
| `scripts/wsl-dev.sh` | Syncs Windows checkouts to WSL2, builds, and runs WSL2 tests [scripts/wsl-dev.sh:1-35]() |

Sources: [Makefile:1-115](), [scripts/run_all_tests.sh:1-45](), [scripts/wsl-dev.sh:1-35]()

---

# Page: CI Pipeline

# CI Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/aur-publish.yml](.github/workflows/aur-publish.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docs-dispatch.yml](.github/workflows/docs-dispatch.yml)
- [.github/workflows/nix.yml](.github/workflows/nix.yml)
- [.github/workflows/pr-label.yml](.github/workflows/pr-label.yml)
- [.github/workflows/pr-summary.yml](.github/workflows/pr-summary.yml)
- [.github/workflows/project-automation.yml](.github/workflows/project-automation.yml)
- [.github/workflows/spire.yml](.github/workflows/spire.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [crates/nono-cli/src/approval_runtime.rs](crates/nono-cli/src/approval_runtime.rs)
- [crates/nono-cli/tests/spiffe_run.rs](crates/nono-cli/tests/spiffe_run.rs)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [packaging/aur/PKGBUILD](packaging/aur/PKGBUILD)
- [packaging/aur/README.md](packaging/aur/README.md)
- [packaging/aur/update.sh](packaging/aur/update.sh)
- [packaging/rpm/README.md](packaging/rpm/README.md)
- [packaging/rpm/nono-cli.spec.in](packaging/rpm/nono-cli.spec.in)
- [scripts/build-srpm.sh](scripts/build-srpm.sh)
- [scripts/run_all_tests.sh](scripts/run_all_tests.sh)
- [scripts/wsl-dev.sh](scripts/wsl-dev.sh)

</details>



The CI pipeline for `nono`, defined primarily in `.github/workflows/ci.yml` [.github/workflows/ci.yml:1-207](), provides automated validation for code quality, security, formatting, cross-platform compilation, and binary portability across Linux and macOS. It incorporates intelligent change detection, Nix flake evaluation, SPIFFE/SPIRE integration testing, and GitHub PR automation.

## Pipeline Architecture and Workflow Topology

The CI pipeline executes on `pull_request` and `push` events targeting the `main` branch [.github/workflows/ci.yml:3-7](). It establishes strict error conditions via `CARGO_TERM_COLOR: always`, `RUSTFLAGS: -Dwarnings`, and `RUST_BACKTRACE: "1"` [.github/workflows/ci.yml:12-15](). The workflow is organized as a Directed Acyclic Graph (DAG) where the `changes` job acts as the primary gatekeeper for code execution jobs [.github/workflows/ci.yml:18-120]().

Diagram: Workflow Dependency and Code Entity Flow
```mermaid
graph TD
    subgraph "Validation_Layer"
        AL["actionlint[.github/workflows/ci.yml:18-26]"]
        SC["shellcheck[.github/workflows/ci.yml:27-44]"]
        CH["changes[.github/workflows/ci.yml:45-116]"]
    end

    subgraph "Code_Quality_Layer"
        FMT["fmt[.github/workflows/ci.yml:169-185]"]
        CLP["clippy[Makefile:92-94]"]
        AUD["audit[Makefile:137-138]"]
    end

    subgraph "Functional_Validation"
        TST["test[.github/workflows/ci.yml:117-168]"]
        FFI["ffi-header[.github/workflows/ci.yml:186-207]"]
        SPIRE["spiffe[.github/workflows/spire.yml:29-124]"]
    end

    AL --> CH
    SC --> CH
    CH -- "run_code_jobs == true" --> FMT
    CH -- "run_code_jobs == true" --> CLP
    CH -- "run_code_jobs == true" --> AUD
    CH -- "run_code_jobs == true" --> TST
    CH -- "run_code_jobs == true" --> FFI
    CH -- "run_code_jobs == true" --> SPIRE

    TST -- "objdump" --> DBUS["libdbus Portability Check[.github/workflows/ci.yml:148-161]"]
```
Sources: [.github/workflows/ci.yml:1-207](), [.github/workflows/spire.yml:29-124](), [Makefile:92-138]()

## Change Detection and Optimization

The `changes` job evaluates git diffs to classify whether heavy compilation and test jobs must execute [.github/workflows/ci.yml:45-116](). Depending on whether the event is a pull request (`merge-base`) or a direct push (`direct`), it retrieves the array of modified files using `git diff --name-only` [.github/workflows/ci.yml:70-93]().

| Output Variable | Condition for `true` | Source Citation |
| :--- | :--- | :--- |
| `run_code_jobs` | Any modified file falls outside documentation, markdown files, licenses, or issue templates. | [.github/workflows/ci.yml:99-105]() |
| `run_docs_checks` | Changes intersect with `docs/`, `scripts/check-cli-doc-flags.sh`, or `crates/nono-cli/src/cli.rs`. | [.github/workflows/ci.yml:107-109]() |

Sources: [.github/workflows/ci.yml:45-116]()

## Code Quality, Linting, and Formatting

Before running full compilation, auxiliary validation jobs inspect action configurations, shell scripts, Rust formatting, and lints:

- **`actionlint`**: Validates GitHub Actions workflow syntax using `rhysd/actionlint` [.github/workflows/ci.yml:18-26]().
- **`shellcheck`**: Discovers all tracked shell scripts via `git ls-files -z -- '*.sh' '*.bash' '*.zsh'` and lints them with `shellcheck --external --severity=warning` [.github/workflows/ci.yml:27-44]().
- **`fmt`**: Ensures Rust code style compliance by executing `cargo fmt --all -- --check` under the stable toolchain [.github/workflows/ci.yml:169-185]().
- **`clippy`**: Enforces strict lints across all targets and features, forbidding warnings and unwrap usage (`-D warnings -D clippy::unwrap_used`) via the `Makefile` [Makefile:92-94]().

Sources: [.github/workflows/ci.yml:18-44](), [.github/workflows/ci.yml:169-185](), [Makefile:92-94]()

## Portability and Dependency Verification

To guarantee that the Linux binary runs on distributions lacking Desktop Bus daemon development libraries, `nono` enforces a strict pure-Rust zbus requirement.

### libdbus Portability Check
During the `test` job on Linux targets, the runner inspects the compiled debug binary `target/debug/nono` using `objdump -p` to parse ELF dynamic dependencies (`NEEDED`) [.github/workflows/ci.yml:148-161](). If `libdbus` is present in the linked library list, the job halts with an error signaling a regression away from the pure-Rust backend [.github/workflows/ci.yml:157-160]().

Sources: [.github/workflows/ci.yml:117-162]()

## Specialized Integration and FFI Workflows

### SPIFFE/SPIRE Integration Testing
Defined in `.github/workflows/spire.yml`, this workflow provisions a live `spire-server` and `spire-agent` instance using MUSL-based Linux binaries [.github/workflows/spire.yml:53-93](). It registers a workload entry for `spiffe://test.nono/nono-proxy` mapped to the current UNIX user ID [.github/workflows/spire.yml:95-103]() before executing proxy-level and binary-level integration tests via `cargo test -p nono-proxy --test spiffe_integration` and `cargo test -p nono-cli --test spiffe_run` [.github/workflows/spire.yml:112-124]().

### FFI Header Synchronization
The `ffi-header` job validates that C bindings remain synchronized with the Rust library implementation [.github/workflows/ci.yml:186-207](). It builds `nono-ffi` (which invokes `cbindgen` via `build.rs`) and asserts that `bindings/c/include/nono.h` has no uncommitted git diffs [.github/workflows/ci.yml:199-207]().

Sources: [.github/workflows/ci.yml:186-207](), [.github/workflows/spire.yml:1-124]()

## Nix Flake Builds and Evaluation

Nix packaging and reproducibility are validated via `.github/workflows/nix.yml` and `flake.nix` [._github/workflows/nix.yml:1-81](), [flake.nix:1-129]().

Diagram: Nix Flake Evaluation and Build Flow
```mermaid
graph TD
    subgraph "Execution_Environment"
        NX["nix.yml[.github/workflows/nix.yml:25-34]"]
        FLK["flake.nix[flake.nix:1-129]"]
    end

    subgraph "Platform_Runners"
        UBN["ubuntu-latest(x86_64/aarch64)"]
        MAC["macos-26-intel(x86_64-darwin)"]
        MACARM["macos-26(aarch64-darwin)"]
    end

    subgraph "Flake_Operations"
        CHK["nix flake check[.github/workflows/nix.yml:61-62]"]
        BLD["nix build[.github/workflows/nix.yml:64-65]"]
        PRE["nix build .#prebuilt[.github/workflows/nix.yml:70-72]"]
    end

    NX --> UBN & MAC & MACARM
    UBN & MAC & MACARM --> CHK
    CHK --> BLD
    BLD --> PRE
    FLK --> CHK
```
Sources: [.github/workflows/nix.yml:1-80](), [flake.nix:1-129]()

The flake reads version information directly from `crates/nono-cli/Cargo.toml` [flake.nix:15-16]() and supports four architectures (`x86_64-linux`, `aarch64-linux`, `x86_64-darwin`, `aarch64-darwin`) [flake.nix:18](). Due to Rust edition 2024 compiler requirements, `x86_64-darwin` pins to `nixpkgs-darwin-legacy` (`nixpkgs-26.05-darwin`) [flake.nix:9](), [flake.nix:21-24]().

Sources: [.github/workflows/nix.yml:1-80](), [flake.nix:1-129]()

## Local CI Orchestration and Testing Infrastructure

Developers can replicate CI validation locally using the project `Makefile` [Makefile:1-190]() and the integration test runner `scripts/run_all_tests.sh` [scripts/run_all_tests.sh:1-274]().

- **`make ci`**: Executes the local equivalent of pipeline checks including `check`, `test`, `test-doc`, `audit`, and `lint-docs` [Makefile:146-148]().
- **`scripts/run_all_tests.sh`**: Builds `nono-cli` with `test-trust-overrides` enabled [scripts/run_all_tests.sh:38-44]() and discovers all integration suites matching `tests/integration/test_*.sh` [scripts/run_all_tests.sh:96-103](). It runs suites in parallel up to max CPU limits, assigning isolated XDG state and configuration trees to prevent race conditions across audit ledgers and rollback roots [scripts/run_all_tests.sh:113-174]().

Sources: [Makefile:1-190](), [scripts/run_all_tests.sh:1-274]()

## PR and Project Automation Workflows

GitHub Actions workflows also automate PR classification, labeling, and board hygiene:

- **PR Review Summary (`pr-summary.yml`)**: Inspects pull request file sets via GitHub REST and GraphQL APIs to calculate line statistics, classify size (`Small`, `Medium`, `Large`), detect touched crates (`crates/nono`, `crates/nono-proxy`, `crates/nono-cli`, `bindings`), evaluate blast radius, and append an automated review summary comment [.github/workflows/pr-summary.yml:1-167]().
- **PR Auto-Label (`pr-label.yml`)**: Parses conventional commit prefixes (`feat`, `fix`, `docs`, `chore`, etc.) from pull request titles and synchronizes corresponding issue labels [.github/workflows/pr-label.yml:1-70]().
- **Project Automation (`project-automation.yml`)**: Runs scheduled reconciliation routines to remove the `triage` label from issues promoted out of the `Backlog` column on the `nono-core` GitHub Project board, and handles weekly backlog grooming for stale issues [.github/workflows/project-automation.yml:1-154]().

Sources: [.github/workflows/pr-summary.yml:1-167](), [.github/workflows/pr-label.yml:1-70](), [.github/workflows/project-automation.yml:1-154]()

---

# Page: Release and Packaging

# Release and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/attest-release.yml](.github/workflows/attest-release.yml)
- [.github/workflows/aur-publish.yml](.github/workflows/aur-publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/spire.yml](.github/workflows/spire.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/maintainers/releasing.md](docs/maintainers/releasing.md)
- [packaging/aur/PKGBUILD](packaging/aur/PKGBUILD)
- [packaging/aur/README.md](packaging/aur/README.md)
- [packaging/aur/update.sh](packaging/aur/update.sh)
- [packaging/rpm/README.md](packaging/rpm/README.md)
- [packaging/rpm/nono-cli.spec.in](packaging/rpm/nono-cli.spec.in)
- [scripts/build-rpm.sh](scripts/build-rpm.sh)
- [scripts/build-srpm.sh](scripts/build-srpm.sh)
- [scripts/prepare-release.sh](scripts/prepare-release.sh)

</details>



## Purpose and Scope
This page covers the infrastructure and scripts responsible for building, testing, verifying, packaging, and releasing `nono`. It documents the GitHub Actions release workflow (`.github/workflows/release.yml`), artifact generation (`.tar.gz`, `.deb`, `.rpm`, `.src.rpm`), supply chain security via SLSA provenance (`.github/workflows/attest-release.yml`), Arch User Repository (AUR) publishing (`.github/workflows/aur-publish.yml`), and the release preparation scripts (`scripts/prepare-release.sh` and `scripts/build-srpm.sh`).

---

## Release Workflow and Multi-Platform Matrix

The release pipeline is triggered automatically on version tag pushes matching `v*` or manually via a `workflow_dispatch` event [[.github/workflows/release.yml:3-12]](). The `build` job uses a matrix strategy to target distinct platform and architecture combinations [[.github/workflows/release.yml:21-53]]():

*   `x86_64-unknown-linux-gnu` (`ubuntu-22.04`)
*   `x86_64-apple-darwin` (`macos-latest`)
*   `aarch64-apple-darwin` (`macos-14`)
*   `aarch64-unknown-linux-gnu` (`ubuntu-22.04`, using `cross`)
*   `x86_64-unknown-linux-musl` (`ubuntu-22.04`)

Cross-compilation for ARM64 Linux relies on the `cross` utility [[.github/workflows/release.yml:70-73](), [.github/workflows/release.yml:80-82]()], while other targets utilize standard `cargo build --release` with the environment variable `NONO_INSTALL_SOURCE=github_release` [[.github/workflows/release.yml:74-78]()].

Sources: [.github/workflows/release.yml:1-85]()

---

## Portability Verification and OS-Specific Hardening

To guarantee binary compatibility and security compliance across hosts, binaries undergo rigorous verification prior to packaging.

### Linux Binary Portability (`libdbus` Check)
Portable `.tar.gz` artifacts carry no dynamic dependency metadata. To prevent regressions where the binary links against system libraries missing on target hosts, the pipeline uses `objdump` to inspect ELF `NEEDED` entries [[.github/workflows/release.yml:86-99]()]. It explicitly aborts if `libdbus` is detected, ensuring enforcement relies on the pure-Rust `zbus` keyring implementation [[.github/workflows/release.yml:59-60](), [.github/workflows/release.yml:100-104]()].

### macOS Signing and Notarization
macOS builds import a Developer ID certificate into a temporary keychain (`security create-keychain`) [[.github/workflows/release.yml:110-135]()], sign the Mach-O binary using `codesign` with the Hardened Runtime flag (`--options runtime`, `--identifier ai.nolabs.nono`) [[.github/workflows/release.yml:137-150]()], and submit the zipped binary to Apple's Notary Service via `xcrun notarytool` [[.github/workflows/release.yml:154-182]()].

### Code-Entity Space Bridge: Release Verification & Signing
The following diagram maps the execution path of `.github/workflows/release.yml` during binary verification, code signing, and notarization.

**Title: Release Verification and Signing Pipeline**
```mermaid
graph TD
    release_yml[".github/workflows/release.yml"] --> target_bin["target/${{ matrix.target }}/release/nono"]
    
    subgraph "Linux Validation Path"
        target_bin --> objdump_check["objdump -p (Verify NEEDED entries)"]
        objdump_check -->|grep '^libdbus'| fail_libdbus["::error::nono links libdbus"]
        objdump_check -->|clean| pass_linux["Proceed to Packaging"]
    end

    subgraph "macOS Signing & Notarization Path"
        target_bin --> import_cert["security import (Developer ID P12)"]
        import_cert --> codesign_exec["codesign --options runtime --sign"]
        codesign_exec --> notarize_exec["xcrun notarytool submit"]
        notarize_exec --> pass_macos["Proceed to Packaging"]
    end
```
Sources: [.github/workflows/release.yml:86-182]()

---

## Packaging Formats, RPMs, and AUR Publishing

The project generates multiple artifact types: portable `.tar.gz` archives, Debian packages (`.deb`), RPM packages, and Source RPMs (`.src.rpm`).

### RPM and Source RPM Generation
RPM package structures are defined via templates such as `packaging/rpm/nono-cli.spec.in` [[packaging/rpm/nono-cli.spec.in:1-38]()]. The helper script `scripts/build-srpm.sh` coordinates source RPM creation for Fedora COPR environments [[scripts/build-srpm.sh:1-90]]():
1. Runs `git archive` to package committed source code from `HEAD` [[scripts/build-srpm.sh:62]()].
2. Executes `cargo vendor` to embed workspace dependencies offline under a local `vendor/` directory [[scripts/build-srpm.sh:64-68]()].
3. Writes a local `.cargo/config.toml` redirecting `crates.io` to vendored sources [[scripts/build-srpm.sh:69-76]()].
4. Invokes `rpmbuild -bs` using the generated spec file [[scripts/build-rpm.sh:1](), scripts/build-srpm.sh:84-88()].

### Arch User Repository (AUR) Publishing
Automated publishing to the `nono-ai-bin` AUR package is managed by `.github/workflows/aur-publish.yml` [[.github/workflows/aur-publish.yml:1-177]()]. Upon successful completion of a stable release, the workflow clones the AUR repository via SSH [[.github/workflows/aur-publish.yml:149-151]()], executes `./packaging/aur/update.sh` to update `pkgver` and SHA256 checksums in `packaging/aur/PKGBUILD` and `packaging/aur/.SRCINFO` [[.github/workflows/aur-publish.yml:152-155]()], and pushes changes back to `aur.archlinux.org` [[.github/workflows/aur-publish.yml:157-168]()].

Sources: [.github/workflows/aur-publish.yml:1-177](), [packaging/rpm/nono-cli.spec.in:1-38](), [scripts/build-srpm.sh:1-89](), [packaging/aur/PKGBUILD:1-46]()

---

## Supply Chain Security and SLSA Provenance

To establish verifiable supply chain provenance, `.github/workflows/attest-release.yml` downloads release artifacts (`*.tar.gz`, `*.deb`, `*.rpm`) and generates cryptographically signed build provenance [[.github/workflows/attest-release.yml:1-44]](). It utilizes `actions/attest` with `id-token: write` and `attestations: write` permissions to link published binaries to the exact GitHub Actions workflow run and commit hash [[.github/workflows/attest-release.yml:19-44]]().

Sources: [.github/workflows/attest-release.yml:1-43]()

---

## Release Preparation and Automation Scripts

Release preparation is centralized in `scripts/prepare-release.sh` [[scripts/prepare-release.sh:1-156]()], which automates version inspection, SemVer validation, changelog generation, and manifest synchronization.

### Release Preparation Pipeline
1. Validates that the git worktree is clean and synchronized with `origin/main` [[scripts/prepare-release.sh:94-97]()].
2. Verifies version consistency across workspace manifests: `crates/nono/Cargo.toml`, `crates/nono-proxy/Cargo.toml`, `crates/nono-cli/Cargo.toml`, and `bindings/c/Cargo.toml` [[scripts/prepare-release.sh:99-110]()].
3. Computes the next version using `git-cliff` based on conventional commits (`feat` bumps minor, `fix` bumps patch) [[scripts/prepare-release.sh:47-74](), scripts/prepare-release.sh:91()].
4. Updates manifest versions and dependency links across crates [[scripts/prepare-release.sh:76-77]()].

### Code-Entity Space Bridge: Release Script & Packaging Orchestration
The following diagram connects the release preparation scripts and template files with their corresponding Cargo manifests and packaging outputs.

**Title: Release Preparation and Packaging Orchestration**
```mermaid
graph TD
    subgraph "Execution Script Space"
        prepare_release["scripts/prepare-release.sh"]
        build_srpm["scripts/build-srpm.sh"]
        aur_update["packaging/aur/update.sh"]
    end

    subgraph "Manifest & Config Space"
        core_toml["crates/nono/Cargo.toml"]
        proxy_toml["crates/nono-proxy/Cargo.toml"]
        cli_toml["crates/nono-cli/Cargo.toml"]
        ffi_toml["bindings/c/Cargo.toml"]
        spec_in["packaging/rpm/nono-cli.spec.in"]
        pkgbuild["packaging/aur/PKGBUILD"]
    end

    subgraph "Output Artifact Space"
        srpm_out["target/rpm/copr/SRPMS/*.src.rpm"]
        aur_info["packaging/aur/.SRCINFO"]
    end

    prepare_release -->|updates version| core_toml
    prepare_release -->|updates version| proxy_toml
    prepare_release -->|updates version| cli_toml
    prepare_release -->|updates version| ffi_toml

    build_srpm -->|reads template| spec_in
    build_srpm -->|vendors deps| srpm_out

    aur_update -->|updates metadata| pkgbuild
    aur_update -->|generates| aur_info
```
Sources: [scripts/prepare-release.sh:1-122](), [scripts/build-srpm.sh:1-89](), [packaging/rpm/nono-cli.spec.in:1-38](), [packaging/aur/PKGBUILD:1-46]()

---

# Page: Container Images and Docker

# Container Images and Docker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/image-build.yml](.github/workflows/image-build.yml)
- [Cross.toml](Cross.toml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile-CI](docker/Dockerfile-CI)
- [docker/Dockerfile-musl](docker/Dockerfile-musl)
- [docker/Dockerfile-musl-cross](docker/Dockerfile-musl-cross)
- [docker/Dockerfile.chainguard](docker/Dockerfile.chainguard)
- [docs/cli/internals/containers.mdx](docs/cli/internals/containers.mdx)

</details>



## Purpose and Scope

This page covers the containerization strategy for `nono`, detailing the automated container build workflows in `.github/workflows/image-build.yml` [`.github/workflows/image-build.yml:1-236`](), multi-platform Docker manifests, specialized Dockerfile variants (`Dockerfile`, `Dockerfile-CI`, `Dockerfile-musl`, `Dockerfile-musl-cross`, and `Dockerfile.chainguard`), cross-compilation support via `Cross.toml`, image signing mechanisms, and the integration patterns combining `nono` with container engines for defense-in-depth security.

Sources: [`.github/workflows/image-build.yml:1-236`](), [`docker/Dockerfile:1-40`](), [`docker/Dockerfile-CI:1-19`](), [`docker/Dockerfile-musl:1-54`](), [`docker/Dockerfile-musl-cross:1-63`](), [`docker/Dockerfile.chainguard:1-17`](), [`Cross.toml:1-8`]()

---

## Image Build Workflow (`image-build.yml`)

The image build lifecycle is automated via `.github/workflows/image-build.yml`. The workflow triggers upon the completion of a release workflow or manually via `workflow_dispatch` [`.github/workflows/image-build.yml:4-23`]().

### Build Pipeline Logic

1. **Parameter Resolution (`resolve` job)**: Determines the target git ref, computes version tags, and decides whether to push to the GitHub Container Registry (`ghcr.io`) [`.github/workflows/image-build.yml:32-76`]().
2. **Binary Compilation (`build-binaries` job)**: Compiles `nono-cli` for `x86_64-unknown-linux-gnu` and `aarch64-unknown-linux-gnu` targets using `cargo build` and `cross` respectively [`.github/workflows/image-build.yml:78-123`](). Binaries are uploaded as artifacts [`.github/workflows/image-build.yml:118-123`]().
3. **Image Assembly (`build-image` job)**: Downloads architecture-specific binaries, copies them into the `docker-context/` folder alongside `docker/Dockerfile-CI`, and executes multi-platform builds using Docker Buildx and QEMU [`.github/workflows/image-build.yml:124-213`]().

### Diagram: CI/CD Build and Artifact Flow

```mermaid
graph TD
    subgraph "SourceSpace"
        A["workflow:image-build.yml"]
        B["crates/nono-cli/"]
        C["docker/Dockerfile-CI"]
    end

    subgraph "BuildSpace_GitHubActions"
        D["job:resolve"]
        E["job:build-binaries"]
        F["job:build-image"]
        G["cross_build_aarch64"]
        H["cargo_build_x86_64"]
    end

    subgraph "RegistrySpace_GHCR"
        I["ghcr.io/nolabs-ai/nono:latest"]
        J["Multi-platform_Manifest"]
    end

    A --> D
    D --> E
    B --> H
    B --> G
    H --> E
    G --> E
    E -- "upload-artifact" --> F
    C --> F
    F -- "docker/build-push-action" --> J
    J --> I
```
Sources: [`.github/workflows/image-build.yml:1-236`](), [`docker/Dockerfile-CI:1-19`]()

---

## Dockerfile Variants

`nono` provides multiple Dockerfile configurations optimized for specific target environments and linking constraints:

| Variant | File Path | Base Image | Purpose & Characteristics |
| :--- | :--- | :--- | :--- |
| **Standard (CI)** | `docker/Dockerfile-CI` | `debian:bookworm-slim` | Copies prebuilt binaries via `TARGETARCH` argument [`.github/workflows/image-build.yml:137-153`](), [`docker/Dockerfile-CI:1-19`](). |
| **Self-Contained** | `docker/Dockerfile` | `rust:1-bookworm` | Multi-stage build compiling directly from source using `cargo build --release -p nono-cli` [`docker/Dockerfile:1-40`](). |
| **Musl (Native)** | `docker/Dockerfile-musl` | `rust:alpine3.21` | Statically linked build using Alpine Linux as a musl-native builder environment [`docker/Dockerfile-musl:1-54`](). |
| **Musl (Cross)** | `docker/Dockerfile-musl-cross` | `rust:1-bookworm` | Cross-compiles to `x86_64-unknown-linux-musl` using Debian with `musl-tools` and `musl-gcc` [`docker/Dockerfile-musl-cross:1-63`](). |
| **Hardened** | `docker/Dockerfile.chainguard` | `cgr.dev/chainguard/wolfi-base` | Minimal footprint container using Chainguard tools with zero `libdbus` dependency [`docker/Dockerfile.chainguard:1-17`](). |

### Build Constraints and Notes
- **Static Linking**: Musl variants eliminate glibc dependencies, producing fully statically linked binaries [`docker/Dockerfile-musl:3-8`](), [`docker/Dockerfile-musl-cross:3-10`]().
- **Keyring Limitations**: D-Bus is unavailable in musl builds; secrets must be provided via `env://`, `file://`, or `op://` credentials [`docker/Dockerfile-musl:9-10`](), [`docker/Dockerfile-musl-cross:11-13`]().
- **Crypto Dependencies**: Compiling under musl requires `cmake`, `clang`, `perl`, and `g++` to build cryptography primitives like `aws-lc-rs` and `ring` [`docker/Dockerfile-musl:17-28`](), [`docker/Dockerfile-musl-cross:21-29`]().

Sources: [`docker/Dockerfile:1-40`](), [`docker/Dockerfile-CI:1-19`](), [`docker/Dockerfile-musl:1-54`](), [`docker/Dockerfile-musl-cross:1-63`](), [`docker/Dockerfile.chainguard:1-17`]()

---

## Multi-Platform Manifests and Buildx

Official container images support multiple architectures (`linux/amd64` and `linux/arm64`) using Docker Buildx (`docker/setup-buildx-action`) and QEMU (`docker/setup-qemu-action`) [`.github/workflows/image-build.yml:197-213`]().

In `docker/Dockerfile-CI`, the `TARGETARCH` build argument maps the correct artifact binary into the image:
```dockerfile
ARG TARGETARCH
COPY nono-${TARGETARCH} /usr/bin/nono
```
Sources: [`.github/workflows/image-build.yml:150-153`](), [`docker/Dockerfile-CI:1-19`]()

---

## Cross-Compilation and `Cross.toml`

Cross-compilation for ARM64 Linux utilizes `cross-rs` configured via `Cross.toml` [`.github/workflows/image-build.yml:101-111`](), [`Cross.toml:1-8`]().

Because `nono`'s Linux keyring backend uses pure-Rust `zbus` Secret Service communication, it does not link to host `libdbus`, allowing `cross` builds to complete without target-specific system library injections [`Cross.toml:1-8`]().

Sources: [`.github/workflows/image-build.yml:101-111`](), [`Cross.toml:1-8`]()

---

## Image Signing and Cosign

Official images published to GHCR undergo security attestation and signing. During the workflow, Sigstore's `cosign` tool signs the image manifest using keyless signing with OIDC identity tokens (`id-token: write`) [`.github/workflows/image-build.yml:128-131`]().

Sources: [`.github/workflows/image-build.yml:128-131`]()

---

## Defense in Depth: nono + Docker

Combining `nono` with Docker offers layered security: Docker provides namespace and cgroup resource isolation, while `nono` provides capability-based, path-level filesystem restrictions and automatic credential blocking [`docs/cli/internals/containers.mdx:6-9`]().

### Comparison Table

| Aspect | nono | Docker Container |
| :--- | :--- | :--- |
| **Startup Overhead** | ~0ms | ~100-500ms |
| **Filesystem Model** | Path-level allow/deny | Separate container filesystem layer |
| **Credential Protection** | Automatic secret blocklist | Manual (avoiding sensitive mounts) |
| **Resource Limits** | Memory ceiling (cgroup v2) [docs/cli/internals/containers.mdx:107]() | Full CPU, memory, and I/O cgroups |
| **Process Visibility** | Shares host PID namespace | Isolated PID namespace |

### Implementation Pattern

Embedding `nono` inside a container image creates a hardened runner:

```dockerfile
FROM ubuntu:22.04
COPY --from=ghcr.io/nolabs-ai/nono:latest /usr/bin/nono /usr/bin/nono
RUN apt-get update && \
    apt-get install -y --no-install-recommends ca-certificates && \
    rm -rf /var/lib/apt/lists/*
ENTRYPOINT ["nono", "run", "--allow", "/work"]
```

Sources: [`docs/cli/internals/containers.mdx:1-212`](), [`docker/Dockerfile:35-40`]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/test_env.rs](crates/nono-cli/src/test_env.rs)
- [crates/nono-cli/tests/audit_attestation.rs](crates/nono-cli/tests/audit_attestation.rs)
- [crates/nono-cli/tests/audit_ledger.rs](crates/nono-cli/tests/audit_ledger.rs)
- [crates/nono-cli/tests/config_flag.rs](crates/nono-cli/tests/config_flag.rs)
- [crates/nono-cli/tests/deny_overlap_run.rs](crates/nono-cli/tests/deny_overlap_run.rs)
- [crates/nono-cli/tests/execution_strategy_run.rs](crates/nono-cli/tests/execution_strategy_run.rs)
- [crates/nono-cli/tests/rollback_run.rs](crates/nono-cli/tests/rollback_run.rs)
- [crates/nono-test-support/src/cli.rs](crates/nono-test-support/src/cli.rs)
- [docs/cli/development/index.mdx](docs/cli/development/index.mdx)
- [docs/cli/development/testing.mdx](docs/cli/development/testing.mdx)
- [tests/integration/test_binary_exec.sh](tests/integration/test_binary_exec.sh)
- [tests/integration/test_commands.sh](tests/integration/test_commands.sh)
- [tests/integration/test_edge_cases.sh](tests/integration/test_edge_cases.sh)
- [tests/integration/test_fs_access.sh](tests/integration/test_fs_access.sh)
- [tests/integration/test_gpu.sh](tests/integration/test_gpu.sh)
- [tests/integration/test_gpu_ollama.sh](tests/integration/test_gpu_ollama.sh)
- [tests/integration/test_network.sh](tests/integration/test_network.sh)
- [tests/integration/test_profiles.sh](tests/integration/test_profiles.sh)
- [tests/integration/test_rollback_dest_edge_cases.sh](tests/integration/test_rollback_dest_edge_cases.sh)
- [tests/integration/test_shell.sh](tests/integration/test_shell.sh)
- [tests/integration/test_system_paths.sh](tests/integration/test_system_paths.sh)
- [tests/lib/test_helpers.sh](tests/lib/test_helpers.sh)

</details>



The `nono` testing infrastructure is a multi-layered system designed to validate sandbox enforcement, policy resolution, and platform-specific behaviors across Linux, macOS, and WSL2. It combines Rust unit and integration tests for internal logic (`crates/nono-cli/tests`) with a comprehensive suite of shell-based integration tests (`tests/integration/*.sh`) and the `nono-test-support` harness.

## Test Orchestration

The primary entry point for running integration test suites is the orchestration script (`tests/run_integration_tests.sh` or through the developer script `./scripts/run_all_tests.sh`). This orchestrator handles the build process, environment setup, and parallel execution of test suites.

### Execution Flow and Orchestration
1. **Build**: Compiles `nono-cli` with the `test-trust-overrides` feature enabled [tests/run_integration_tests.sh:31-34]().
2. **Environment Setup**:
   * Creates temporary directories for trust configurations and keystores [tests/run_integration_tests.sh:62-68]().
   * Configures environment variables to suppress interactive prompts (e.g., `NONO_NO_MIGRATE`, `NONO_NO_SAVE_PROMPT`) [tests/run_integration_tests.sh:75-76]().
   * Snapshots the existing audit and rollback state to ensure a clean slate while preserving user data [tests/run_integration_tests.sh:85-112]().
3. **Parallel Execution**: Runs test suites defined in the test array respecting a concurrency limit (`MAX_JOBS`) [tests/run_integration_tests.sh:144-188](). It uses a per-suite timeout of 120 seconds to prevent hangs [tests/run_integration_tests.sh:174]().
4. **Cleanup**: Restores audit ledgers and removes temporary artifacts upon exit [tests/run_integration_tests.sh:114-141]().

**Integration Test Orchestration Flow**
```mermaid
graph TD
    subgraph "Orchestration Space [tests/run_integration_tests.sh]"
        A["cargo_build_test_trust_overrides"] --> B["setup_test_env"]
        B --> C["run_suites_in_parallel"]
        C --> D["test_fs_access.sh"]
        C --> E["test_network.sh"]
        C --> F["test_audit.sh"]
        C --> G["test_profiles.sh"]
        D & E & F & G --> H["cleanup_and_exit"]
    end
    
    subgraph "Environment Variables"
        B -.-> I["NONO_BIN"]
        B -.-> J["NONO_TRUST_TEST_USER_POLICY_PATH"]
        B -.-> K["NONO_NO_SAVE_PROMPT"]
    end
```
Sources: [tests/run_integration_tests.sh:1-188]()

## Rust Integration Tests (`crates/nono-cli/tests/`)

Rust-based integration tests in `crates/nono-cli/tests/` provide end-to-end validation of the sandbox engine using the `nono_test_support` crate [crates/nono-cli/tests/execution_strategy_run.rs:14]().

### Execution Strategy and Enforcement
Tests in `crates/nono-cli/tests/execution_strategy_run.rs` verify that the sandbox correctly denies access to paths outside the granted set on both Linux (Landlock) and macOS (Seatbelt) [crates/nono-cli/tests/execution_strategy_run.rs:86-118]().
* **`granted_path_exits_zero`**: Confirms that reading a file inside the granted set succeeds [crates/nono-cli/tests/execution_strategy_run.rs:154-168]().
* **`network_block_denies_outbound_tcp`**: Binds a local `TcpListener` and asserts that a sandboxed Python script cannot connect to it when `network.block: true` is set [crates/nono-cli/tests/execution_strategy_run.rs:174-200]().

### Socket Access Mediation and Deny Overlap Protection
* **Socket Access (`socket_access_run.rs`)**: Tests runtime enforcement for `AF_UNIX` sockets, including Linux pathname mediation via seccomp-notify and regression coverage for orphan connections [crates/nono-cli/tests/socket_access_run.rs:1-186]().
* **Deny Overlap Protection (`deny_overlap_run.rs`)**: Contains a critical regression test ensuring a profile-level `deny` rule for a path under the current working directory is not silently bypassed when `--allow-cwd` is passed [crates/nono-cli/tests/deny_overlap_run.rs:1-12](). The validator `validate_deny_overlaps` catches these conflicts during `prepare_sandbox` [crates/nono-cli/tests/deny_overlap_run.rs:23-64]().
* **Environment Isolation (`test_env.rs`)**: Provides test harness utilities such as `EnvVarGuard` and `with_isolated_config_home` to safely mutate environment variables and isolate XDG configuration directories across concurrent test threads [crates/nono-cli/src/test_env.rs:6-87]().

Sources: [crates/nono-cli/tests/execution_strategy_run.rs:1-200](), [crates/nono-cli/tests/socket_access_run.rs:1-186](), [crates/nono-cli/tests/deny_overlap_run.rs:1-64](), [crates/nono-cli/src/test_env.rs:1-179]()

## Specialized Integration Suites (`tests/integration/`)

Shell scripts located in `tests/integration/` test specific subsystems of the `nono` binary.

### Filesystem and System Paths (`test_system_paths.sh`)
Verifies that critical system directories (e.g., `/usr/bin`, `/etc`) remain readable but are protected against unauthorized writes [tests/integration/test_system_paths.sh:31-62](). Includes platform-specific checks for macOS (`/System/Library`, `/Library`) and Linux (`/proc/self`), as well as a regression test for grandchild `/proc/self` access (Issue #602) using `bun` [tests/integration/test_system_paths.sh:70-144]().

### Network Enforcement (`test_network.sh`)
Validates global blocking (`--block-net`) using tools like `curl`, `wget`, `ping`, and `nc` [tests/integration/test_network.sh:29-68](). On supported platforms, it verifies that proxy filtering blocks direct connection bypasses (e.g., `--noproxy`) [tests/integration/test_network.sh:84-101]().

### GPU and Device Access (`test_gpu.sh` & `test_gpu_ollama.sh`)
* **`test_gpu.sh`**: Probes for DRM render nodes (`/dev/dri/renderD*`), NVIDIA devices (`/dev/nvidia*`), AMD KFD (`/dev/kfd`), and WSL2 DXG (`/dev/dxg`), asserting that opening or issuing ioctls on these devices fails without `--allow-gpu` and succeeds with it [tests/integration/test_gpu.sh:27-131]().
* **`test_gpu_ollama.sh`**: End-to-end smoke tests verifying actual GPU inference execution inside the sandbox using `ollama` [tests/integration/test_gpu_ollama.sh:1-200]().

### Profile Machinery & Edge Cases
* **`test_profiles.sh`**: Verifies built-in profile loading, dry-run output rendering, and profile-based filesystem restrictions [tests/integration/test_profiles.sh:4-82]().
* **`test_edge_cases.sh`**: Tests symlink chains, path escapes, relative paths, path traversal (`..`), spaces, and non-existent path handling [tests/integration/test_edge_cases.sh:28-140]().
* **`test_binary_exec.sh`**: Exercises standard core utilities and language runtimes under the sandbox [tests/integration/test_binary_exec.sh:34-180]().

Sources: [tests/integration/test_system_paths.sh:1-179](), [tests/integration/test_network.sh:1-115](), [tests/integration/test_gpu.sh:1-135](), [tests/integration/test_gpu_ollama.sh:1-100](), [tests/integration/test_profiles.sh:1-107](), [tests/integration/test_edge_cases.sh:1-150](), [tests/integration/test_binary_exec.sh:1-195]()

## WSL2 Test Matrix

WSL2 presents unique validation challenges due to host kernel characteristics and Microsoft-built virtualization layers. The integration test suite probes for WSL2 features and adapts accordingly.

### WSL2 Compatibility Summary
| Feature Category | WSL2 Status | Requirement |
| :--- | :--- | :--- |
| **Filesystem** | Full Support | Landlock V1+ [docs/cli/internals/wsl2-feature-matrix.mdx:35-40]() |
| **Network (Block)** | Full Support | Seccomp `RET_ERRNO` [docs/cli/internals/wsl2-feature-matrix.mdx:55]() |
| **Network (Port)** | Unavailable | Requires Landlock V4 (Kernel 6.7+) [docs/cli/internals/wsl2-feature-matrix.mdx:57-59]() |
| **GPU** | Full Support | `/dev/dxg` passthrough [docs/cli/internals/wsl2-feature-matrix.mdx:96]() |
| **Proxy Enforcement** | Blocked (Default) | Fails secure due to `EBUSY` on seccomp-notify [docs/cli/internals/wsl2-feature-matrix.mdx:65-78]() |

Sources: [tests/integration/test_wsl2.sh:1-188](), [docs/cli/internals/wsl2-feature-matrix.mdx:1-144]()

## Test Support Harness (`nono-test-support`)

The `nono-test-support` crate provides a typed Rust API for driving the `nono` CLI in integration tests.

**Test Harness Logic to Code Space**
```mermaid
graph TD
    subgraph "Test Harness Code Space [nono_test_support]"
        NT["nono_test! macro"] --> S["NonoTest struct"]
        S --> SB["Sandboxed builder"]
        SB --> A["Argv struct"]
        SB --> P["Profile struct"]
        SB --> C["Completed result"]
    end

    subgraph "Assertion API"
        C --> AS["assert_success"]
        C --> AF["assert_failure"]
        C --> ASC["assert_stdout_contains"]
    end
```

### Key Components
* **`NonoTest`**: Manages temporary workspaces, profiles, and binary execution contexts for individual Rust integration tests.
* **`Sandboxed` Builder**: Provides fluent methods (`.allow_cwd()`, `.block_net()`, `.profile()`, `.exec()`) to configure and run binary invocations [crates/nono-test-support/src/cli.rs:152-205]().
* **`Argv`**: Encapsulates command arguments passed after the `--` separator [crates/nono-test-support/src/cli.rs:15-33]().

Sources: [crates/nono-test-support/src/cli.rs:1-277]()

## Test Helpers (`test_helpers.sh`)

Integration test scripts source `tests/lib/test_helpers.sh` for common assertions and environment helper functions:
* **`run_test`, `expect_success`, `expect_failure`**: Execute commands and validate expected exit codes [tests/lib/test_helpers.sh:47-112]().
* **`expect_output_contains`, `expect_output_not_contains`**: Assert string presence or absence in command output [tests/lib/test_helpers.sh:113-169]().
* **`require_working_sandbox`**: Probes the host system to ensure Landlock or Seatbelt sandboxing is operational [tests/lib/test_helpers.sh:281]().
* **`is_linux`, `is_macos`, `is_wsl2`**: Platform and environment detection helpers [tests/lib/test_helpers.sh:177-220]().

Sources: [tests/lib/test_helpers.sh:1-342]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/nono-cli/README.md](crates/nono-cli/README.md)
- [crates/nono-cli/data/network-policy.json](crates/nono-cli/data/network-policy.json)
- [crates/nono-cli/src/capability_ext.rs](crates/nono-cli/src/capability_ext.rs)
- [crates/nono-cli/src/command_policy.rs](crates/nono-cli/src/command_policy.rs)
- [crates/nono-cli/src/network_policy.rs](crates/nono-cli/src/network_policy.rs)
- [crates/nono-cli/src/output.rs](crates/nono-cli/src/output.rs)
- [crates/nono-cli/src/tool-sandbox/credentials.rs](crates/nono-cli/src/tool-sandbox/credentials.rs)
- [crates/nono-cli/src/tool-sandbox/env.rs](crates/nono-cli/src/tool-sandbox/env.rs)
- [crates/nono-cli/src/tool-sandbox/mod.rs](crates/nono-cli/src/tool-sandbox/mod.rs)
- [crates/nono-cli/src/tool-sandbox/platform/linux.rs](crates/nono-cli/src/tool-sandbox/platform/linux.rs)
- [crates/nono-cli/src/tool-sandbox/platform/macos.rs](crates/nono-cli/src/tool-sandbox/platform/macos.rs)
- [crates/nono-cli/src/tool-sandbox/policy.rs](crates/nono-cli/src/tool-sandbox/policy.rs)
- [crates/nono-proxy/src/config.rs](crates/nono-proxy/src/config.rs)
- [crates/nono-proxy/src/credential.rs](crates/nono-proxy/src/credential.rs)
- [crates/nono-proxy/src/reverse.rs](crates/nono-proxy/src/reverse.rs)
- [crates/nono-proxy/src/route.rs](crates/nono-proxy/src/route.rs)
- [crates/nono-proxy/src/server.rs](crates/nono-proxy/src/server.rs)
- [crates/nono-proxy/src/tls_intercept/h2_forward.rs](crates/nono-proxy/src/tls_intercept/h2_forward.rs)
- [crates/nono-proxy/src/tls_intercept/handle.rs](crates/nono-proxy/src/tls_intercept/handle.rs)
- [crates/nono/src/capability.rs](crates/nono/src/capability.rs)
- [crates/nono/src/sandbox/macos.rs](crates/nono/src/sandbox/macos.rs)
- [docs/cli/features/tool-sandbox.mdx](docs/cli/features/tool-sandbox.mdx)

</details>



This glossary defines the technical terms, abbreviations, and domain-specific concepts used across the `nono` codebase. It serves as a comprehensive reference for onboarding engineers to understand the mapping between security abstractions and their underlying implementations.

## Core Concepts

### CapabilitySet
The primary data structure representing the set of all permissions granted to a sandbox. It aggregates filesystem, network, signal, and IPC capabilities.
*   **Implementation**: Defined in the `nono` core library `[crates/nono/src/capability.rs:120-135]()`.
*   **Data Flow**: Constructed in `nono-cli` from `SandboxArgs` and `Profile` objects `[crates/nono-cli/src/capability_ext.rs:1-20]()`, then passed to the platform-specific backend for enforcement.

Sources: `[crates/nono/src/capability.rs:120-135]()`, `[crates/nono-cli/src/capability_ext.rs:1-20]()`

### Landlock
The Linux Security Module (LSM) used for unprivileged sandboxing. It allows a process to restrict itself (and its future children) by applying a strict "ruleset" to the kernel.
*   **Implementation**: `nono` interfaces with the Linux kernel via the `landlock` crate bindings `[crates/nono-cli/src/tool-sandbox/platform/linux.rs:30-39]()`.
*   **ABI Versions**: The engine probes for the highest supported ABI to determine available features like network filtering or signal scoping `[crates/nono-cli/src/tool-sandbox/platform/linux.rs:128-129]()`.

Sources: `[crates/nono-cli/src/tool-sandbox/platform/linux.rs:30-39](), [crates/nono-cli/src/tool-sandbox/platform/linux.rs:128-129]()`

### Seatbelt (Sandbox.kext)
The macOS kernel-level sandboxing mechanism. It uses S-expression based profiles to define mandatory access control (MAC) policies.
*   **Implementation**: `nono` generates ephemeral profiles at runtime and initializes them through the low-level macOS sandbox FFI API `[crates/nono/src/sandbox/macos.rs:24-43]()`.

Sources: `[crates/nono/src/sandbox/macos.rs:24-43]()`

### Tool Sandbox
A sub-system that provides fine-grained control over child processes and delegated CLI tools spawned by an agent. It uses specialized shims to intercept `exec` calls and verify them against command policies.
*   **State & Supervisor**: Maintained in `ToolSandboxState` and platform-specific execution loops `[crates/nono-cli/src/tool-sandbox/platform/linux.rs:101-144]()`.
*   **Broker**: A trusted supervisor that validates shim requests, enforces policies, and brokers nonces `[crates/nono-cli/src/tool-sandbox/platform/linux.rs:139-142]()`.

Sources: `[crates/nono-cli/src/tool-sandbox/platform/linux.rs:101-144]()`

## Network & Proxy Terms

### Phantom Token
A synthetic, high-entropy token generated by `nono-proxy` and injected into the sandboxed environment (usually via an environment variable). The sandboxed application uses this phantom token as a credential; the proxy intercepts the request, validates the token, and replaces it with the real upstream credential stored securely.
*   **Implementation**: Managed by the proxy server logic and credential stores `[crates/nono-proxy/src/server.rs:25-30]()`.

Sources: `[crates/nono-proxy/src/server.rs:25-30]()`

### TLS Interception (MITM)
The process where `nono-proxy` acts as a transparent intermediary for HTTPS traffic. It uses an `EphemeralCa` to generate leaf certificates on-the-fly, allowing the proxy to inspect L7 headers for credential injection or endpoint filtering.
*   **Implementation**: Managed via TLS interception utilities `[crates/nono-proxy/src/server.rs:24-25]()`.

Sources: `[crates/nono-proxy/src/server.rs:24-25]()`

### Credential Source
A URI-based specification for where to retrieve a real secret (e.g., `apple-password://`, `op://`, `env://`, `cmd://`).
*   **Implementation**: Loaded and resolved by `nono-proxy` credential loading modules `[crates/nono-proxy/src/credential.rs:29-61]()`.

Sources: `[crates/nono-proxy/src/credential.rs:29-61]()`

## Code Entity Mapping

### Sandbox Initialization Flow

**Sandbox Startup Architecture**
```mermaid
graph TD
    A["User runs 'nono run'"] --> B["Load Policy/Profile"]
    B --> C["Start Proxy"]
    C --> D["Apply Sandbox"]

    A --> Main["nono-cli/src/main.rs"]
    Main --> Args["SandboxArgs (nono-cli/src/cli.rs)"]
    Args --> Profile["Profile (nono-cli/src/profile/mod.rs)"]
    Profile --> Policy["policy::Policy (nono-cli/src/policy.rs)"]
    
    Policy --> Caps["CapabilitySet (crates/nono/src/capability.rs)"]
    
    Caps --> Proxy["nono-proxy/src/server.rs: TcpListener"]
    Proxy --> Apply["nono::Sandbox::apply (crates/nono/src/sandbox/mod.rs)"]
    
    Apply --> Linux["landlock (crates/nono-cli/src/tool-sandbox/platform/linux.rs)"]
    Apply --> MacOS["nix::fs (crates/nono-cli/src/tool-sandbox/platform/macos.rs)"]
```
Sources: `[crates/nono-cli/src/capability_ext.rs:1-20]`, `[crates/nono-proxy/src/server.rs:25-35]`, `[crates/nono-cli/src/tool-sandbox/platform/linux.rs:30-39]`, `[crates/nono/src/sandbox/macos.rs:24-43]`

### Proxy Request Dispatch

**Proxy Request Routing and Interception**
```mermaid
graph TD
    Req["HTTP Request from Sandbox"] --> Server["nono-proxy/src/server.rs"]
    Server --> Route["nono-proxy/src/route.rs: RouteStore"]
    
    Route --> TLS["tls_intercept/handle.rs"]
    Route --> Reverse["nono-proxy/src/reverse.rs"]
    
    Reverse --> Creds["nono-proxy/src/credential.rs: CredentialStore"]
    Creds --> Inject["InjectMode (nono-proxy/src/config.rs)"]
    
    Inject --> Remote["Remote API"]
```
Sources: `[crates/nono-proxy/src/server.rs:45-106]`, `[crates/nono-proxy/src/config.rs:13-25]`, `[crates/nono-proxy/src/credential.rs:29-61]`

## Technical Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Audit Trail** | A tamper-evident log of security events, signed using DSSE/in-toto. | `[crates/nono-cli/src/audit_integrity.rs:1-10]()` |
| **Direct Strategy** | Execution mode where `nono` applies the sandbox and then `execvp`s the target. | `[crates/nono-cli/src/tool-sandbox/platform/linux.rs:120-130]()` |
| **Supervised Strategy** | Execution mode using a supervisor process to monitor the sandboxed child. | `[crates/nono-cli/src/tool-sandbox/platform/linux.rs:94-100]()` |
| **Scrub Policy** | Logic for redacting sensitive information (tokens, keys) from console output and logs. | `[crates/nono-cli/src/tool-sandbox/platform/linux.rs:114-114]()` |
| **Wiring Engine** | Logic for installing "packs" by symlinking or merging config files into the environment. | `[crates/nono-cli/src/policy.rs:140-150]()` |
| **Endpoint Rule** | L7 filter in `network-policy.json` restricting traffic by HTTP method and path. | `[crates/nono-cli/src/network_policy.rs:82-86]()` |
| **DSSE** | Dead Simple Signing Envelope; used for authenticating audit bundles and instructions. | `[crates/nono-cli/src/trust_cmd.rs:1-15]()` |
| **InjectMode** | The method by which a credential is added to an upstream request (Header, Query, etc.). | `[crates/nono-proxy/src/config.rs:13-25]()` |
| **Learn Mode** | A state where `nono` records denials to auto-generate suggested profile grants. | `[crates/nono-cli/src/capability_ext.rs:1-10]()` |
| **Shim** | A binary proxy (materialized from the `nono` binary) that intercepts tool calls. | `[crates/nono-cli/src/tool-sandbox/platform/linux.rs:108-111]()` |

Sources: `[crates/nono-cli/src/policy.rs:1-154]`, `[crates/nono-cli/src/capability_ext.rs:1-163]`, `[crates/nono-proxy/src/server.rs:1-151]`, `[crates/nono-cli/src/tool-sandbox/platform/linux.rs:1-160]`