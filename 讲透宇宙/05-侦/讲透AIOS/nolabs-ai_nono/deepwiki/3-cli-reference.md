<!-- source: DeepWiki mcp.deepwiki.com · repo nolabs-ai/nono · page 3 CLI Reference · fetched 2026-11-16 -->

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

