<!-- source: DeepWiki mcp.deepwiki.com · repo googleworkspace/cli · page 4 Internal Architecture · fetched 2026-11-19 -->

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/google-workspace-cli/Cargo.toml](crates/google-workspace-cli/Cargo.toml)
- [crates/google-workspace/Cargo.toml](crates/google-workspace/Cargo.toml)
- [flake.lock](flake.lock)
- [package.json](package.json)

</details>



This page is a technical reference for the internals of the `gws` Rust binary. It covers the major source modules, their responsibilities, and how they compose into a complete request-execution pipeline across the Cargo workspace.

- Dynamic command generation → [Dynamic Command Generation](#4.1)
- HTTP client and executor → [Request Execution and HTTP Client](#4.2)
- Credential and token management → [Credential and Token Management](#4.3)
- Output formatter → [Output Formatter](#4.4)
- Service helpers → [Service Helpers](#4.5)

---

## Workspace Structure

The project is organized as a Cargo workspace containing two primary crates [Cargo.toml:15-17]().

| Crate | Path | Purpose |
|---|---|---|
| `google-workspace` | `crates/google-workspace/` | Library crate containing core Discovery models, service registry, and HTTP utilities [crates/google-workspace/Cargo.toml:16-19](). |
| `google-workspace-cli` | `crates/google-workspace-cli/` | Binary crate for the `gws` executable, containing CLI parsing, authentication, and formatting logic [crates/google-workspace-cli/Cargo.toml:16-19](). |

Sources: [Cargo.toml:15-17](), [AGENTS.md:47-52]()

---

## Source Module Map

The following table summarizes the primary modules across both crates and their responsibilities.

| Module | File | Responsibility |
|---|---|---|
| `main` | `crates/google-workspace-cli/src/main.rs` | Entry point, two-phase parse, and dispatch [crates/google-workspace-cli/src/main.rs:1-30](). |
| `services` | `crates/google-workspace/src/services.rs` | Service alias resolution to Discovery API names/versions [crates/google-workspace/src/services.rs:1-20](). |
| `discovery` | `crates/google-workspace/src/discovery.rs` | Serde models for Discovery Documents and async fetch/cache logic [crates/google-workspace/src/discovery.rs:1-25](). |
| `commands` | `crates/google-workspace-cli/src/commands.rs` | Recursive `clap::Command` tree construction from Discovery resources. |
| `executor` | `crates/google-workspace-cli/src/executor.rs` | HTTP request construction, pagination loops, and multipart uploads. |
| `auth` | `crates/google-workspace-cli/src/auth.rs` | Token acquisition via env vars, encrypted credentials, or ADC. |
| `credential_store`| `crates/google-workspace-cli/src/credential_store.rs`| AES-256-GCM encryption of credential files using OS keyring [crates/google-workspace-cli/src/credential_store.rs:1-30](). |
| `client` | `crates/google-workspace/src/client.rs` | `reqwest` client wrapper with retry logic and exponential backoff [crates/google-workspace/src/client.rs:1-20](). |
| `formatter` | `crates/google-workspace-cli/src/formatter.rs` | JSON, Table, YAML, and CSV rendering logic. |
| `helpers` | `crates/google-workspace-cli/src/helpers/` | High-level service wrappers (e.g., `+send`, `+upload`) [AGENTS.md:66-77](). |
| `validate` | `crates/google-workspace/src/validate.rs` | Path-traversal and URL safety validation [crates/google-workspace/src/validate.rs:1-20](). |

Sources: [AGENTS.md:54-77](), [crates/google-workspace-cli/src/main.rs:22-44]()

---

## Module Dependency Graph

The diagram below maps the relationships between core library components and CLI implementation modules.

**Module dependency overview**

```mermaid
graph TD
    subgraph "CLI Crate (google-workspace-cli)"
        main["main.rs\n(run)"]
        commands["commands.rs\n(build_cli)"]
        executor["executor.rs\n(execute_method)"]
        auth["auth.rs\n(get_token)"]
        formatter["formatter.rs\n(format_value)"]
        helpers["helpers/\n(Helper trait)"]
        credstore["credential_store.rs\n(AES-256-GCM)"]
        tokenstorage["token_storage.rs\n(EncryptedTokenStorage)"]
        authcmds["auth_commands.rs\n(handle_auth_command)"]
    end

    subgraph "Library Crate (google-workspace)"
        services["services.rs\n(resolve_service)"]
        discovery["discovery.rs\n(fetch_discovery_document)"]
        client["client.rs\n(send_with_retry)"]
        validate["validate.rs\n(validate_safe_path)"]
        error["error.rs\n(GwsError)"]
    end

    main --> services
    main --> discovery
    main --> commands
    main --> executor
    main --> helpers
    main --> auth
    main --> authcmds

    executor --> client
    executor --> formatter
    executor --> validate
    executor --> auth

    auth --> tokenstorage
    tokenstorage --> credstore
    
    helpers --> executor
    helpers --> validate
    
    commands --> discovery
```

Sources: [crates/google-workspace-cli/src/main.rs:22-44](), [AGENTS.md:47-77]()

---

## Two-Phase Argument Parsing

`gws` uses a two-phase strategy because the available subcommands depend on Discovery Documents fetched at runtime [AGENTS.md:40-44]().

**Phase 1: Service Identification**
1. Resolve the service alias (e.g., `drive`) to an API name and version via `services::resolve_service` [crates/google-workspace/src/services.rs:1-10]().
2. Fetch the Discovery Document via `discovery::fetch_discovery_document` [crates/google-workspace/src/discovery.rs:1-15]().
3. Build the dynamic `clap::Command` tree using `commands::build_cli`.

**Phase 2: Execution**
1. Re-parse `argv` against the dynamic tree.
2. Dispatch to a `helpers::Helper` if a specialized command (e.g., `+upload`) is matched.
3. Otherwise, authenticate via `auth::get_token` and call `executor::execute_method` for generic API interaction.

**Two-phase parse sequence**

```mermaid
sequenceDiagram
    actor User
    participant Main as "main.rs"
    participant Disc as "discovery.rs"
    participant Cmds as "commands.rs"
    participant Exec as "executor.rs"

    User ->> Main: gws drive files list
    Main ->> Disc: fetch_discovery_document("drive")
    Disc -->> Main: RestDescription
    Main ->> Cmds: build_cli(RestDescription)
    Cmds -->> Main: clap::Command
    Main ->> Main: parse(argv)
    Main ->> Exec: execute_method(...)
    Exec -->> User: JSON/Table Output
```

Sources: [AGENTS.md:40-44](), [crates/google-workspace-cli/src/main.rs:62-231]()

---

## Request Execution Pipeline

The execution pipeline handles the transformation of CLI arguments into HTTP requests and the subsequent formatting of responses.

**Request execution pipeline**

```mermaid
flowchart TD
    Start["executor::execute_method"] --> Val["validate::parse_and_validate_inputs"]
    Val --> Build["build_http_request"]
    Build --> Auth["Attach Bearer Token"]
    Auth --> Send["client::send_with_retry"]
    Send --> Page{"Pagination?"}
    Page -->|Yes| Loop["Pagination Loop\n(nextPageToken)"]
    Loop --> Form["formatter::format_value"]
    Page -->|No| Form
    Form --> Out["Stdout"]
```

Sources: [crates/google-workspace-cli/src/executor.rs:1-100](), [AGENTS.md:56]()

---

## Cross-Cutting Concerns

### Security and Validation
- **Path Safety**: `validate.rs` prevents path traversal (e.g., `../../.ssh`) by checking user-supplied paths against the current working directory [AGENTS.md:107-124]().
- **URL Encoding**: All user-supplied values in URL path segments are percent-encoded using `google-workspace::validate::encode_path_segment` [AGENTS.md:125-138]().
- **Credential Encryption**: Credentials are encrypted at rest using AES-256-GCM, with keys stored in the OS keyring (macOS Keychain, Windows Credential Manager) [crates/google-workspace-cli/src/credential_store.rs:1-50]().

### Error Handling
The system uses a unified `GwsError` enum defined in the library crate [crates/google-workspace/src/error.rs:1-30](). All errors are serialized to structured JSON on `stderr` to ensure they are machine-readable for AI agents [AGENTS.md:60]().

### Environment Variables
The CLI supports several environment variables for configuration and authentication [AGENTS.md:33-34]():
- `GOOGLE_WORKSPACE_CLI_TOKEN`: Direct access token override.
- `GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE`: Path to OAuth client secrets.
- `GOOGLE_WORKSPACE_CLI_KEYRING_BACKEND`: Set to `file` to force fallback from OS keyring.

Sources: [AGENTS.md:83-143](), [crates/google-workspace-cli/src/main.rs:191-201]()

---

