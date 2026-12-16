# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [flake.lock](flake.lock)
- [package.json](package.json)

</details>



This page introduces the `gws` (Google Workspace CLI) repository: what the tool does, its key capabilities, and a map to the major systems documented in this wiki. For installation steps and first commands, see [Installation and Quick Start](#1.1). For the foundational concepts that distinguish `gws` from static API clients, see [Core Concepts](#1.2).

---

## What is `gws`?

`gws` is a Rust binary (published as `@googleworkspace/cli` on npm) that provides a unified command-line interface to all Google Workspace APIs — Drive, Gmail, Calendar, Sheets, Docs, Chat, Admin, and more. It is explicitly designed for two audiences: **human operators** who want structured access to Workspace without writing `curl` calls, and **AI agents / LLM workflows** where every response must be structured JSON.

The central design decision is that `gws` ships **no static command list**. Instead, it reads Google's [Discovery Service](https://developers.google.com/discovery) at runtime and builds its entire command surface dynamically from the returned JSON schema. This means new API endpoints added by Google are automatically available in `gws` without a code change.

The project is structured as a Cargo workspace containing two primary crates: `google-workspace-cli` (the binary) and `google-workspace` (the library).

Sources: [README.md:1-21](), [package.json:1-57](), [Cargo.toml:15-17](), [AGENTS.md:3-9](), [AGENTS.md:45-53]()

---

## Key Capabilities

| Capability | Description |
|---|---|
| Dynamic command surface | Commands are generated at runtime from Google Discovery Documents; see [Dynamic Command Generation](#4.1) |
| Structured output | All responses are JSON (or YAML/CSV/table via `--format`); see [Output Formats](#2.3) |
| Multiple auth methods | Interactive OAuth, service accounts, access tokens, CI export; see [Authentication](#2.2) |
| AI Agent Skills | 40+ `SKILL.md` files for OpenClaw and Gemini CLI; see [Skills](#3.1) |
| Pagination | `--page-all` auto-fetches all result pages as NDJSON; see [Pagination and File Operations](#2.4) |
| Response sanitization | `--sanitize` integrates Google Cloud Model Armor; see [Model Armor Sanitization](#2.5) |
| Service helpers | High-level helpers like `+append`, `+upload`, `+send`, `+read`; see [Service Helpers](#4.5) |

Sources: [README.md:19-21](), [README.md:81-105](), [CHANGELOG.md:81-95](), [AGENTS.md:64-77]()

---

## System Landscape

The following diagram maps the major runtime components to their source files and external systems, reflecting the Cargo workspace structure.

**Diagram: `gws` System Landscape (Code Entities)**

```mermaid
graph TD
    subgraph Consumers["Consumers"]
        Human["Human\n(terminal)"]
        Agent["AI / LLM Agent"]
        GeminiExt["Gemini CLI Extension"]
    end

    subgraph BinaryCrate["google-workspace-cli (crates/google-workspace-cli/src/)"]
        main["main.rs\n(entry point,\ntwo-phase parse)"]
        commands["commands.rs\n(clap::Command tree builder)"]
        executor["executor.rs\n(HTTP execution,\npagination, upload)"]
        auth_cmd["auth_commands.rs\n(gws auth handlers)"]
        cred_store["credential_store.rs\n(AES-256-GCM storage)"]
        formatter["formatter.rs\n(JSON/YAML/CSV/table)"]
        helpers["helpers/\n(SheetsHelper, DriveHelper,\nGmailHelper, etc.)"]
        output["output.rs\n(terminal sanitization)"]
    end

    subgraph LibraryCrate["google-workspace (crates/google-workspace/src/)"]
        services["services.rs\n(alias resolution)"]
        discovery["discovery.rs\n(fetch + cache\nDiscovery Documents)"]
        client["client.rs\n(HTTP client + retry)"]
        validate["validate.rs\n(input validation)"]
    end

    subgraph Google["Google Cloud / Workspace"]
        DiscoveryAPI["Discovery Service\n(RestDescription JSON)"]
        WorkspaceAPIs["Workspace APIs\n(Drive, Gmail, Calendar, etc.)"]
        OAuth2["Google OAuth2"]
        ModelArmor["Cloud Model Armor"]
    end

    subgraph SkillsEcosystem["Skills Ecosystem"]
        SkillFiles["skills/gws-*/SKILL.md"]
        Registry["registry/personas.toml\nregistry/recipes.toml"]
    end

    Human -->|"argv"| main
    Agent -->|"argv"| main
    GeminiExt -->|"argv"| main

    main --> services
    main --> discovery
    discovery -->|"HTTP GET"| DiscoveryAPI
    main --> commands
    main --> executor
    main --> helpers
    helpers --> executor
    executor --> client
    executor --> auth_cmd
    auth_cmd --> cred_store
    cred_store -->|"token exchange"| OAuth2
    client -->|"HTTPS"| WorkspaceAPIs
    executor -->|"--sanitize"| ModelArmor
    executor --> formatter
    executor --> validate
    formatter --> output
    output -->|"stdout"| Human
    output -->|"stdout"| Agent
    SkillFiles -.->|"npx skills add"| Agent
    Registry -.->|"consumed by\ngenerate_skills.rs"| SkillFiles
```

Sources: [AGENTS.md:45-77](), [Cargo.toml:15-17](), [CHANGELOG.md:83-95](), [CHANGELOG.md:16-17]()

---

## Two-Phase Execution Model

Every `gws` invocation follows a two-phase parsing strategy that bridges the static `clap` argument parser with the dynamic Discovery Document.

**Diagram: Two-Phase Parse and Execute Flow**

```mermaid
sequenceDiagram
    actor User
    participant main as "main.rs"
    participant services as "services.rs"
    participant discovery as "discovery.rs"
    participant commands as "commands.rs"
    participant auth as "auth_commands.rs"
    participant executor as "executor.rs"
    participant Google as "Google Workspace API"

    User->>main: "gws drive files list --params {...}"

    rect rgb(240,240,240)
        Note over main,commands: "Phase 1 — identify service, build command tree"
        main->>services: "resolve 'drive' → API name + version"
        main->>discovery: "fetch Discovery Document (cached)"
        discovery-->>main: "RestDescription JSON schema"
        main->>commands: "build recursive clap::Command tree"
        commands-->>main: "fully-formed Command"
    end

    rect rgb(240,240,240)
        Note over main,Google: "Phase 2 — re-parse, validate, execute"
        main->>main: "re-parse argv against dynamic tree"
        main->>auth: "get_token(required scopes)"
        auth-->>main: "Bearer token"
        main->>executor: "execute_method(method, params, body, token)"
        executor->>Google: "HTTPS request"
        Google-->>executor: "JSON response"
        executor-->>User: "formatted output (JSON / table / YAML / CSV)"
    end
```

Sources: [AGENTS.md:39-44](), [AGENTS.md:64-77]()

---

## Wiki Map

The following table shows how this wiki is organized and what each section covers.

| Section | Title | What it covers |
|---|---|---|
| [Installation and Quick Start](#1.1) | Installation and Quick Start | `npm install`, `cargo install`, first commands |
| [Core Concepts](#1.2) | Core Concepts | Discovery Service, two-phase parse, agent-first design |
| [CLI Usage](#2) | CLI Usage | Command syntax, flags, global options |
| [Command Syntax and Flags](#2.1) | Command Syntax and Flags | `--params`, `--json`, `--fields`, `--dry-run`, `--format` |
| [Authentication](#2.2) | Authentication | OAuth setup, service accounts, CI export, env vars |
| [Output Formats](#2.3) | Output Formats | JSON, YAML, CSV, table, NDJSON for pagination |
| [Pagination and File Operations](#2.4) | Pagination and File Operations | `--page-all`, `--upload`, `--output` |
| [Model Armor Sanitization](#2.5) | Model Armor Sanitization | `--sanitize`, warn/block modes |
| [AI Agent Integration](#3) | AI Agent Integration | Skills and Gemini extension overview |
| [Skills](#3.1) | Skills | OpenClaw `SKILL.md`, personas, recipes |
| [Gemini CLI Extension](#3.2) | Gemini CLI Extension | `gemini-extension.json`, `CONTEXT.md` |
| [Internal Architecture](#4) | Internal Architecture | Source module responsibilities and pipeline |
| [Dynamic Command Generation](#4.1) | Dynamic Command Generation | `services.rs`, `discovery.rs`, `commands.rs` |
| [Request Execution and HTTP Client](#4.2) | Request Execution and HTTP Client | `executor.rs`, `client.rs` |
| [Credential and Token Management](#4.3) | Credential and Token Management | `credential_store.rs`, `token_storage.rs`, `oauth_config.rs` |
| [Output Formatter](#4.4) | Output Formatter | `formatter.rs`, `OutputFormat` enum |
| [Service Helpers](#4.5) | Service Helpers | `Helper` trait, `SheetsHelper`, `DriveHelper`, etc. |
| [Skills System](#5) | Skills System | `SKILL.md` lifecycle: generation, validation, publication |
| [Skill Generation](#5.1) | Skill Generation | `generate_skills.rs`, `generate-skills.yml` |
| [Skill Publication](#5.2) | Skill Publication | `publish-skills.yml`, ClawHub, `clawhub sync` |
| [Development Guide](#6) | Development Guide | Build, test, lint, release |
| [Project Structure](#6.1) | Project Structure | Workspace layout, dependencies, directory roles |
| [CI Pipeline](#6.2) | CI Pipeline | `ci.yml` jobs: test, lint, smoketest, coverage |
| [Release Process](#6.3) | Release Process | Changesets, `version-sync.sh`, npm publish |

Sources: [README.md:24-37](), [AGENTS.md:45-77](), [package.json:19-24]()

---

## Project Metadata

| Field | Value |
|---|---|
| Binary name | `gws` |
| npm package | `@googleworkspace/cli` |
| Current version | `0.22.5` |
| Language | Rust (binary), Node.js/pnpm (tooling) |
| License | Apache-2.0 |
| Package manager | pnpm 10 |
| Minimum Node | 18 |

Sources: [package.json:1-32](), [Cargo.toml:15-17](), [CHANGELOG.md:3]()

---

# Page: Installation and Quick Start

# Installation and Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [npm/.gitignore](npm/.gitignore)
- [npm/install.js](npm/install.js)
- [npm/package.json](npm/package.json)
- [npm/platform.js](npm/platform.js)
- [npm/run.js](npm/run.js)
- [scripts/version-sync.sh](scripts/version-sync.sh)

</details>



This page covers how to install `gws` and run your first commands. It focuses on getting a working setup from zero — installing the binary, authenticating, and verifying the connection with basic API calls.

For a deeper explanation of how `gws` generates its command surface dynamically, see [Core Concepts](1.2). For full authentication configuration options including service accounts and CI flows, see [Authentication](2.2).

---

## Prerequisites

| Requirement | Purpose | Required for |
|---|---|---|
| Node.js 18+ | Install via npm package | npm install method [README.md:41-41]() |
| Rust + Cargo | Build from source | source install method [README.md:58-59]() |
| `gcloud` CLI | Automated Cloud project setup | `gws auth setup` only [README.md:42-42]() |
| Google account | OAuth login | All methods [README.md:43-43]() |

---

## Installation

### Option 1: npm (recommended)

```bash
npm install -g @googleworkspace/cli
```

This installs a wrapper script `run.js` [npm/package.json:16-16]() that automatically downloads the correct platform-native binary for your architecture [npm/install.js:102-165]().

Supported platforms (mapped to Rust target triples in `platform.js`):

| Platform | Target Triple | Artifact Name |
|---|---|---|
| macOS ARM | `aarch64-apple-darwin` | `google-workspace-cli-aarch64-apple-darwin.tar.gz` |
| macOS x86 | `x86_64-apple-darwin` | `google-workspace-cli-x86_64-apple-darwin.tar.gz` |
| Linux x86 (GNU) | `x86_64-unknown-linux-gnu` | `google-workspace-cli-x86_64-unknown-linux-gnu.tar.gz` |
| Linux x86 (musl) | `x86_64-unknown-linux-musl` | `google-workspace-cli-x86_64-unknown-linux-musl.tar.gz` |
| Windows x64 | `x86_64-pc-windows-msvc` | `google-workspace-cli-x86_64-pc-windows-msvc.zip` |

Sources: [npm/package.json:49-78](), [npm/platform.js:15-79](), [README.md:49-53]()

### Option 2: Build from Source

```bash
cargo install --git https://github.com/googleworkspace/cli --locked
```

This compiles the Rust binary from the repository. The workspace contains two primary crates: the library `google-workspace` and the CLI binary `google-workspace-cli` [AGENTS.md:49-52]().

Sources: [README.md:58-59](), [AGENTS.md:45-52]()

---

## First-Run: Authentication Setup

`gws` requires a Google OAuth2 credential before it can call any API. The fastest path for a new user is the interactive setup command:

```bash
gws auth setup
```

This command uses a TUI (Terminal User Interface) to walk you through:
1. Creating or selecting a Google Cloud project (requires `gcloud`) [README.md:129-129]()
2. Enabling required Workspace APIs.
3. Creating an OAuth 2.0 Desktop client.
4. Completing the browser-based consent flow.

After `auth setup` completes, credentials are encrypted at rest (AES-256-GCM) [README.md:122-122](). The encryption key is stored in your OS keyring or a local file fallback `~/.config/gws/.encryption_key` [README.md:122-122]().

For subsequent sessions:

```bash
gws auth login
```

Sources: [README.md:76-77](), [README.md:120-129](), [crates/google-workspace-cli/src/auth_commands.rs:1-71]()

---

## Verifying the Installation

Once authenticated, run a simple Drive list to confirm the connection:

```bash
gws drive files list --params '{"pageSize": 5}'
```

A successful response is structured JSON. `gws` uses `serde_json` for all output by default [README.md:85-86]().

```json
{
  "files": [
    { "id": "1abc...", "name": "My Doc", "mimeType": "application/vnd.google-apps.document" }
  ]
}
```

All `gws` output is structured JSON to support AI agents and piping to tools like `jq` [README.md:104-104]().

Sources: [README.md:78-78](), [README.md:104-105](), [crates/google-workspace-cli/src/main.rs:1-100]()

---

## Key First Commands

The table below shows the commands most useful when first exploring `gws`.

| Command | What it does |
|---|---|
| `gws --help` | Lists all available services and global flags |
| `gws drive --help` | Lists all Drive resources (e.g., `files`, `changes`) |
| `gws drive files --help` | Lists all methods on the `files` resource (e.g., `list`, `get`, `create`) |
| `gws drive files list --help` | Shows parameters for the `list` method |
| `gws schema drive.files.list` | Prints the full request/response JSON schema [README.md:101-101]() |
| `gws drive files list --dry-run` | Previews the HTTP request without sending it [README.md:98-98]() |

### Schema Introspection

The `schema` command allows you to inspect API method schemas directly from the Discovery Documents [crates/google-workspace-cli/src/schema.rs:1-20]():

```bash
# Inspect method parameters and response shape
gws schema drive.files.list
```

This is handled by `crates/google-workspace-cli/src/schema.rs`, which parses the `RestDescription` fetched via `crates/google-workspace/src/discovery.rs`.

Sources: [README.md:101-101](), [crates/google-workspace-cli/src/schema.rs:1-20]()

---

## How the Binary Resolves a Command

`gws` uses a **two-phase argument parsing** strategy [AGENTS.md:40-44]().

**Diagram: gws command resolution path**

```mermaid
sequenceDiagram
    actor User
    participant main as "crates/google-workspace-cli/src/main.rs"
    participant services as "crates/google-workspace/src/services.rs"
    participant discovery as "crates/google-workspace/src/discovery.rs"
    participant commands as "crates/google-workspace-cli/src/commands.rs"
    participant executor as "crates/google-workspace-cli/src/executor.rs"

    User->>main: "gws drive files list --params '{...}'"
    main->>main: "Extract service name 'drive'"
    main->>services: "resolve 'drive' → API name + version"
    services-->>main: "('drive', 'v3')"
    main->>discovery: "fetch_discovery_document('drive', 'v3')"
    discovery-->>main: "RestDescription JSON"
    main->>commands: "build_cli(&doc)"
    commands-->>main: "clap::Command tree"
    main->>main: "re-parse argv with full Command tree"
    main->>executor: "execute_method(...)"
    executor-->>User: "JSON response to stdout"
```

Sources: [AGENTS.md:40-44](), [crates/google-workspace-cli/src/main.rs:1-100](), [crates/google-workspace/src/services.rs:1-50]()

---

## Installation Path to First API Call

This diagram bridges the installation process to the runtime execution logic.

**Diagram: Installation and auth module flow**

```mermaid
flowchart TD
    npm["npm install -g @googleworkspace/cli"]
    cargo["cargo install --git ..."]
    binary["gws binary (crates/google-workspace-cli/src/main.rs)"]
    authsetup["gws auth setup (crates/google-workspace-cli/src/auth_commands.rs)"]
    gcloud["gcloud CLI"]
    oauth["Browser OAuth consent"]
    TokenStorage["crates/google-workspace-cli/src/token_storage.rs\nEncryptedTokenStorage"]
    CredStore["crates/google-workspace-cli/src/credential_store.rs\nCredentialStore"]
    Keyring["keyring crate\n(OS Secure Storage)"]
    CredFile["~/.config/gws/credentials.enc"]
    driveList["gws drive files list"]
    executor["crates/google-workspace-cli/src/executor.rs\nexecute_method()"]
    Google["Google Workspace API"]

    npm --> binary
    cargo --> binary
    binary --> authsetup
    authsetup --> gcloud
    gcloud --> oauth
    oauth --> TokenStorage
    TokenStorage --> CredStore
    CredStore --> Keyring
    CredStore --> CredFile
    CredFile --> driveList
    driveList --> executor
    executor --> Google
    Google --> executor
    executor -->|"JSON to stdout"| User
```

Sources: [npm/install.js:102-165](), [crates/google-workspace-cli/src/main.rs:1-100](), [crates/google-workspace-cli/src/credential_store.rs:1-50](), [crates/google-workspace-cli/src/token_storage.rs:1-50]()

---

## Environment Variable Shortcuts

If you have existing credentials, you can bypass interactive setup using environment variables [README.md:110-118]().

```bash
# Use a pre-obtained access token
export GOOGLE_WORKSPACE_CLI_TOKEN=$(gcloud auth print-access-token)
gws drive files list

# Use a service account key file
export GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE=/path/to/service-account.json
gws drive files list
```

The credential source priority is:

| Priority | Source | Environment Variable |
|---|---|---|
| 1 | Access token | `GOOGLE_WORKSPACE_CLI_TOKEN` |
| 2 | Credentials file | `GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE` |
| 3 | Encrypted store | `~/.config/gws/credentials.enc` |

Sources: [README.md:110-118](), [crates/google-workspace-cli/src/auth.rs:1-50]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)

</details>



This page explains the foundational ideas that make `gws` work differently from a conventional CLI or API client wrapper. It covers the runtime command-generation mechanism, how argument parsing is structured around it, how output is always structured for machine consumption, and why the tool is built with AI agents as first-class users.

For day-to-day command usage see [CLI Usage](). For internal implementation details, see [Internal Architecture]().

---

## The Google Discovery Service as a Command Source

Most CLI tools ship a fixed, pre-compiled list of commands. `gws` does not. Every time it runs, it fetches a **Discovery Document** from Google's Discovery Service — a JSON schema that describes every resource, method, URL path, query parameter, and request body for a given API [README.md:19-20](). The tool then builds its entire command surface from that document at runtime [AGENTS.md:5-9]().

This has a direct consequence: when Google adds a new method or field to a Workspace API, `gws` picks it up automatically without a code change or release [README.md:19-20]().

### Discovery Document Structure

The Rust types that model this document are defined in `crates/google-workspace/src/discovery.rs`, primarily `RestDescription` [crates/google-workspace/src/discovery.rs:29-45](), `RestResource` [crates/google-workspace/src/discovery.rs:64-69](), and `RestMethod` [crates/google-workspace/src/discovery.rs:74-93](). The fetch-and-cache logic also lives there; documents are cached to avoid redundant network calls [crates/google-workspace/src/discovery.rs:187-215]().

The mapping from a user-facing alias (e.g., `drive`) to the Discovery API name and version (e.g., `"drive"`, `"v3"`) is maintained in the `SERVICES` constant in `crates/google-workspace/src/services.rs` [crates/google-workspace/src/services.rs:26-129]().

**Discovery Document Fetch and Cache Flow**

```mermaid
flowchart LR
    A["gws drive ..."] --> B["services::resolve_service()"]
    B --> C["(api_name, version)"]
    C --> D["discovery::fetch_discovery_document()"]
    D --> E{"Disk cache\nvalid?"}
    E -- "Yes" --> F["Deserialize cached JSON"]
    E -- "No" --> G["HTTP GET Discovery URL"]
    G --> H["Write to cache"]
    H --> F
    F --> I["RestDescription struct"]
```
Sources: [crates/google-workspace/src/discovery.rs:187-215](), [crates/google-workspace/src/services.rs:132-147](), [crates/google-workspace-cli/src/main.rs:142-156]()

---

## Two-Phase Argument Parsing

Standard CLI tools can build their `clap::Command` tree at program startup because commands are statically known. `gws` cannot do this — the command tree depends on which Discovery Document was fetched [AGENTS.md:40-44](). This drives a **two-phase parse** strategy [crates/google-workspace-cli/src/main.rs:161-175]().

### Phase 1: Identify service, fetch schema, build command tree
The CLI reads the initial arguments to extract the service name (e.g., `drive`) [crates/google-workspace-cli/src/main.rs:63-100](). The Discovery Document for that service is fetched [crates/google-workspace-cli/src/main.rs:153-156](). `commands::build_cli()` in `crates/google-workspace-cli/src/commands.rs` recursively walks the `RestDescription` and constructs a `clap::Command` tree: one subcommand per resource, one per sub-resource, and one per method [crates/google-workspace-cli/src/main.rs:159]().

### Phase 2: Re-parse, validate, and execute
With the full command tree available, `crates/google-workspace-cli/src/main.rs` calls `cli.try_get_matches_from()` on the original arguments [crates/google-workspace-cli/src/main.rs:166](). The matched subcommand path determines the specific API method to execute. Authentication, HTTP construction, and output formatting follow [crates/google-workspace-cli/src/main.rs:203-231]().

**Two-Phase Parse Sequence**

```mermaid
sequenceDiagram
    participant main as "crates/google-workspace-cli/src/main.rs"
    participant svc as "crates/google-workspace/src/services.rs"
    participant disc as "crates/google-workspace/src/discovery.rs"
    participant cmd as "crates/google-workspace-cli/src/commands.rs"
    participant exec as "crates/google-workspace-cli/src/executor.rs"

    main->>svc: "resolve_service(argv[1])"
    svc-->>main: "(api_name, version)"
    main->>disc: "fetch_discovery_document(api_name, version)"
    disc-->>main: "RestDescription"
    main->>cmd: "build_cli(&doc)"
    cmd-->>main: "clap::Command tree"
    Note over main: "Phase 1 complete"
    main->>main: "cli.try_get_matches_from(sub_args)"
    main->>exec: "execute_method(...)"
```
Sources: [crates/google-workspace-cli/src/main.rs:62-231](), [crates/google-workspace/src/services.rs:132-147](), [crates/google-workspace/src/discovery.rs:187-215](), [AGENTS.md:40-44]()

---

## Command Syntax

The general form of every `gws` invocation follows directly from the structure of a Discovery Document:

```bash
gws <service> <resource> [sub-resource] <method> [flags]
```

| Token | Source | Example |
|---|---|---|
| `service` | `SERVICES` alias in `services.rs` [crates/google-workspace/src/services.rs:26-129]() | `drive` |
| `resource` | Top-level key in `RestDescription.resources` [crates/google-workspace/src/discovery.rs:41]() | `files` |
| `sub-resource` | Nested key in `RestResource.resources` [crates/google-workspace/src/discovery.rs:68]() | `permissions` |
| `method` | Key in `RestResource.methods` [crates/google-workspace/src/discovery.rs:66]() | `list` |

Three special top-level commands bypass the standard Discovery lookup:
- `gws schema <service.resource.method>` — handled in `crates/google-workspace-cli/src/schema.rs`, prints request/response schema [crates/google-workspace-cli/src/main.rs:115-127]().
- `gws auth <subcommand>` — handled in `crates/google-workspace-cli/src/auth_commands.rs`, manages credentials [crates/google-workspace-cli/src/main.rs:136-139]().
- `gws generate-skills` — internal command for generating AI skill documentation [crates/google-workspace-cli/src/main.rs:130-133]().

Sources: [crates/google-workspace-cli/src/main.rs:115-139](), [crates/google-workspace/src/discovery.rs:41-68]()

---

## Structured JSON Output

All output from `gws` — successful API responses, errors, and metadata — is structured JSON written to stdout [README.md:4](). Errors are written to stdout as JSON via `GwsError` serialization, not as free-form text to stderr [crates/google-workspace-cli/src/main.rs:57]().

This is intentional. It allows pipelines like:
```bash
gws drive files list --params '{"pageSize": 10}' | jq '.files[].name'
```
and means AI agents and scripts can always parse `gws` output without special-casing error conditions [README.md:85]().

The `crates/google-workspace-cli/src/formatter.rs` module controls rendering. While JSON is the default, `--format table`, `--format yaml`, and `--format csv` are available [crates/google-workspace-cli/src/main.rs:178-189](). Paginated output uses NDJSON (one JSON object per line) when `--page-all` is set [README.md:104]().

**Output Format Routing**

```mermaid
flowchart TD
    R["JSON response\nfrom Google API"] --> E["executor::execute_method()"]
    E --> F["formatter::format_value()"]
    F --> J{"OutputFormat"}
    J -- "Json" --> J2["stdout: pretty JSON\nor NDJSON if paginated"]
    J -- "Table" --> T["stdout: column-aligned table"]
    J -- "Yaml" --> Y["stdout: YAML document(s)"]
    J -- "Csv" --> C["stdout: CSV with header row"]
```
Sources: [crates/google-workspace-cli/src/main.rs:178-189](), [crates/google-workspace/src/error.rs:46](), [README.md:85-104]()

---

## Agent-First Design

`gws` treats AI agents as first-class consumers [README.md:3-4](). Several design choices reinforce this:

1.  **Structured output everywhere**: LLMs can parse API responses, errors, and metadata without text processing [README.md:85]().
2.  **Schema introspection**: `gws schema` allows an agent to inspect parameter shapes before constructing a call [README.md:101]().
3.  **Service helpers**: Common operations (like multipart uploads or email encoding) are simplified via helper commands (prefixed with `+`) injected by the `Helper` trait [crates/google-workspace-cli/src/main.rs:204]().
4.  **Skills**: The system generates `SKILL.md` files from Discovery Documents to teach LLMs how to use the CLI [AGENTS.md:5-9]().

**Integration Surfaces for Agents**

```mermaid
flowchart TD
    subgraph "Agent surfaces"
        CLI2["gws CLI\n(main.rs)"]
        SKILLS["skills/SKILL.md\n(generate_skills.rs)"]
    end

    subgraph "Agent consumers"
        GEMINI["Gemini CLI\n(gemini-extension.json)"]
        LLM["Generic LLM\n(npx skills add)"]
    end

    GEMINI --> CLI2
    LLM --> SKILLS
    SKILLS -.->|"instructs"| LLM
```
Sources: [README.md:3-4](), [crates/google-workspace-cli/src/main.rs:126-132](), [AGENTS.md:5-9]()

---

## Key Invariants

| Invariant | Where Enforced |
|---|---|
| All stdout output is valid JSON or a structured format | `main.rs:57`, `formatter.rs` |
| API schemas are never compiled in — always fetched at runtime | `main.rs:17-18`, `AGENTS.md:8` |
| Service aliases are the single source of truth for supported APIs | `services.rs:26-129` |
| Input paths are validated against traversal and injection | `validate.rs`, `AGENTS.md:107-116` |
| Credentials are encrypted at rest (AES-256-GCM) | `credential_store.rs`, `README.md:122` |

Sources: [crates/google-workspace-cli/src/main.rs:17-57](), [crates/google-workspace/src/services.rs:26-129](), [crates/google-workspace/src/validate.rs:107](), [README.md:122](), [AGENTS.md:8-107]()

---

# Page: CLI Usage

# CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)

</details>



This section is the day-to-day reference for the `gws` command-line interface. It covers the general command structure, the most commonly used flags, and the authentication, output, pagination, and sanitization behaviors at a summary level. Each of those topics is covered in depth in the sub-pages:

- For command syntax and all flag definitions, see [Command Syntax and Flags](#2.1).
- For all authentication modes and credential precedence, see [Authentication](#2.2).
- For JSON, table, YAML, and CSV output, see [Output Formats](#2.3).
- For `--page-all`, `--upload`, and `--output`, see [Pagination and File Operations](#2.4).
- For response sanitization with Model Armor, see [Model Armor Sanitization](#2.5).
- For AI agent integration (skills, Gemini CLI extension), see [AI Agent Integration](#3).

---

## What `gws` Does

`gws` is a single binary that exposes the entire Google Workspace REST surface as a command-line interface. It does not ship a hard-coded command tree. Instead, it fetches Google's [Discovery Service](https://developers.google.com/discovery) documents at runtime and builds its `clap::Command` tree dynamically [crates/google-workspace-cli/src/main.rs:136-150](). When Google adds an API endpoint, `gws` picks it up automatically [README.md:19-22]().

All successful responses—as well as errors and download metadata—are emitted as structured JSON on stdout by default, making the tool equally usable by humans, shell scripts, and AI agents [README.md:83-86]().

Sources: [crates/google-workspace-cli/src/main.rs:136-150](), [README.md:19-22](), [README.md:83-86]()

---

## Command Structure

The CLI uses a **two-phase argument parsing** strategy [AGENTS.md:40-44](). First, it extracts the service name to fetch the correct Discovery Document, then it constructs and executes the full command tree.

The general invocation pattern is:

```bash
gws <service> <resource> [sub-resource] <method> [flags]
```

| Segment | Example | Description |
|---|---|---|
| `service` | `drive` | Google Workspace API name or alias. Resolved in `services.rs` [crates/google-workspace/src/services.rs:1-10](). |
| `resource` | `files` | Top-level resource from the Discovery Document. |
| `sub-resource` | `permissions` | Optional nested resource (e.g. `drive files permissions list`). |
| `method` | `list` | API method: `list`, `get`, `create`, `update`, `delete`, `patch`, etc. |

### Schema Introspection

Before executing an unfamiliar method, you can inspect its request and response schema without making an API call [crates/google-workspace-cli/src/schema.rs:14-25]():

```bash
gws schema drive.files.list
gws schema sheets.spreadsheets.create
```

### Help at Every Level

`--help` works at every node in the dynamic tree, providing documentation pulled directly from the Discovery Service [README.md:83-85]():

```bash
gws --help
gws drive --help
gws drive files list --help
```

Sources: [crates/google-workspace-cli/src/main.rs:136-150](), [crates/google-workspace-cli/src/schema.rs:14-25](), [AGENTS.md:40-44](), [README.md:83-85]()

---

## Key Flags at a Glance

The following global flags apply across most methods. Full definitions are in [Command Syntax and Flags](#2.1).

| Flag | Argument | Purpose |
|---|---|---|
| `--params` | `'<JSON>'` | URL query parameters (e.g. `pageSize`, `q`) [README.md:78](). |
| `--json` | `'<JSON>'` | Request body for POST / PUT / PATCH methods [README.md:92](). |
| `--fields` | `'<mask>'` | Restricts response fields. Critical for reducing token volume in AI workflows. |
| `--dry-run` | *(none)* | Prints the request without executing it. Use before mutating operations [README.md:98](). |
| `--format` | `json\|table\|yaml\|csv` | Output format. Default is `json` [crates/google-workspace-cli/src/formatter.rs:24-30](). |
| `--page-all` | *(none)* | Auto-paginates; emits one JSON object per page (NDJSON) [README.md:104](). |
| `--upload` | `<path>` | Local file path for multipart upload [README.md:32](). |
| `--output` | `<path>` | Local file path for binary download. |
| `--sanitize` | `<template>` | Model Armor template for response scanning [crates/google-workspace-cli/src/helpers/modelarmor.rs:10-20](). |

Sources: [crates/google-workspace-cli/src/formatter.rs:24-30](), [README.md:78-104](), [crates/google-workspace-cli/src/helpers/modelarmor.rs:10-20]()

---

## Common Usage Patterns

The diagram below maps common usage patterns to the flags and code entities they exercise.

**Diagram: Usage Patterns to Code Entity Mapping**

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        R["Reading Data\n(GET / LIST)"]
        W["Writing Data\n(POST / PUT / PATCH)"]
        P["Paginated Listing"]
        S["Schema Introspection"]
    end

    subgraph "Code Entity Space"
        main["main.rs\nrun()"]
        executor["executor.rs\nexecute_method()"]
        formatter["formatter.rs\nOutputFormat"]
        discovery["discovery.rs\nfetch_discovery_document()"]
        schema["schema.rs\nhandle_schema_command()"]
        helpers["helpers/mod.rs\nget_helper()"]
    end

    R --> main
    W --> main
    P --> main
    S --> main

    main --> discovery
    main --> schema
    main --> helpers
    main --> executor
    executor --> formatter
```

Sources: [crates/google-workspace-cli/src/main.rs:136-250](), [crates/google-workspace-cli/src/executor.rs:48-60](), [crates/google-workspace-cli/src/formatter.rs:24-30](), [crates/google-workspace/src/discovery.rs:152-160](), [crates/google-workspace-cli/src/schema.rs:14-25](), [crates/google-workspace-cli/src/helpers/mod.rs:1-20]()

### Reading and Writing Data

```bash
# List Drive files with a query parameter
gws drive files list --params '{"pageSize": 10}'

# Create a spreadsheet with a JSON body
gws sheets spreadsheets create --json '{"properties": {"title": "Q1 Budget"}}'
```

### File Operations

`gws` handles multipart uploads and smart MIME inference automatically [AGENTS.md:125-138]().

```bash
# Upload a markdown file and convert it to a Google Doc
gws drive files create \
  --json '{"name":"My Doc","mimeType":"application/vnd.google-apps.document"}' \
  --upload notes.md
```

Sources: [README.md:88-98](), [AGENTS.md:125-138]()

---

## Authentication Summary

`gws` resolves credentials in a specific priority order [README.md:113-118](). The first source found is used.

| Priority | Source | Mechanism |
|---|---|---|
| 1 | `GOOGLE_WORKSPACE_CLI_TOKEN` | Pre-obtained access token env var. |
| 2 | `GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE` | Path to service account or exported OAuth JSON. |
| 3 | OS Keyring | Encrypted credentials via `gws auth login`. |
| 4 | `~/.config/gws/client_secret.json` | Manual OAuth client configuration. |

For first-time desktop setup [README.md:76-77]():

```bash
gws auth setup    # Creates Cloud project and logs you in (uses TUI)
gws auth login    # Subsequent logins or scope changes
```

Full detail on every auth mode, including the Ratatui-based `setup_tui.rs`, is in [Authentication](#2.2).

Sources: [README.md:76-77](), [README.md:113-118](), [crates/google-workspace-cli/src/auth_commands.rs:1-50]()

---

## Output Formats

By default, all responses are emitted as JSON. Pass `--format` to switch between supported types [crates/google-workspace-cli/src/formatter.rs:24-30]():

```bash
gws drive files list --params '{"pageSize": 5}' --format table
gws drive files list --params '{"pageSize": 5}' --format yaml
gws drive files list --params '{"pageSize": 5}' --format csv
```

When `--page-all` is active, the JSON format emits **NDJSON** (Newline Delimited JSON). Other formats handle pagination by repeating headers (CSV) or using multi-document delimiters (YAML). See [Output Formats](#2.3) for details.

Sources: [crates/google-workspace-cli/src/formatter.rs:24-30](), [README.md:104]()

---

## Response Sanitization

The `--sanitize` flag routes API responses through **Google Cloud Model Armor** to protect against prompt injection when output is consumed by an LLM [crates/google-workspace-cli/src/helpers/modelarmor.rs:10-20]().

```bash
export GOOGLE_WORKSPACE_CLI_SANITIZE_TEMPLATE="projects/P/locations/L/templates/T"
export GOOGLE_WORKSPACE_CLI_SANITIZE_MODE="warn" # or "block"
gws gmail users messages get --params '{"userId": "me", "id": "MSG_123"}' --sanitize
```

Full documentation is in [Model Armor Sanitization](#2.5).

Sources: [crates/google-workspace-cli/src/helpers/modelarmor.rs:10-20]()

---

## Runtime Flow Summary

The diagram below shows how a single `gws` invocation moves through the major source modules.

**Diagram: Invocation to Module Dispatch**

```mermaid
sequenceDiagram
    actor User
    participant main as "main.rs"
    participant services as "services.rs"
    participant discovery as "discovery.rs"
    participant commands as "commands.rs"
    participant auth as "auth.rs"
    participant executor as "executor.rs"
    participant formatter as "formatter.rs"

    User->>main: "gws drive files list"
    main->>services: "resolve alias"
    main->>discovery: "fetch_discovery_document()"
    discovery-->>main: "RestDescription"
    main->>commands: "build_cli(doc)"
    main->>auth: "get_token()"
    main->>executor: "execute_method()"
    executor-->>formatter: "format_value()"
    formatter-->>User: "stdout (JSON/Table/etc)"
```

Sources: [crates/google-workspace-cli/src/main.rs:136-250](), [crates/google-workspace/src/services.rs:1-10](), [crates/google-workspace/src/discovery.rs:152-160](), [crates/google-workspace-cli/src/commands.rs:159-170](), [crates/google-workspace-cli/src/executor.rs:48-60]()

---

# Page: Command Syntax and Flags

# Command Syntax and Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)

</details>



This page documents the general invocation syntax for `gws`, all flags accepted by the command executor, and concrete usage patterns for reading and writing data.

For credential setup and auth-specific flags, see [Authentication](2.2). For `--format` and how different formats handle pagination, see [Output Formats](2.3). For `--page-all`, `--page-limit`, `--upload`, and `--output`, see [Pagination and File Operations](2.4). For `--sanitize`, see [Model Armor Sanitization](2.5). For the mechanics of how the command tree is built at runtime, see [Dynamic Command Generation](4.1).

---

## Command Structure

The canonical invocation form is:

```bash
gws <service> <resource> [sub-resource] <method> [flags]
```

Each positional segment maps to a layer in the Google Discovery Document hierarchy:

| Segment | Example values | Resolved by |
|---|---|---|
| `service` | `drive`, `gmail`, `calendar`, `sheets` | [crates/google-workspace/src/services.rs:1-124]() (alias → API name + version) |
| `resource` | `files`, `users`, `events` | [crates/google-workspace/src/discovery.rs:48-73]() `RestResource` map |
| `sub-resource` | `messages`, `labels` | Recursive `RestResource` in [crates/google-workspace-cli/src/commands.rs:166-175]() |
| `method` | `list`, `get`, `create` | [crates/google-workspace/src/discovery.rs:75-93]() `RestMethod` map |

The command tree is built dynamically at runtime: `gws` fetches the Discovery Document for the requested service, then constructs a `clap::Command` tree from it [crates/google-workspace-cli/src/main.rs:152-159](). No static list of commands is compiled in. When Google Workspace adds a new API method, `gws` picks it up on the next invocation without a code change [README.md:19-22]().

**Diagram: argv Segments to Code Entities**

```mermaid
flowchart LR
    subgraph "argv positional segments"
        SVC["service\ne.g. drive"]
        RES["resource\ne.g. files"]
        SUB["sub-resource\noptional"]
        MTH["method\ne.g. list"]
    end

    subgraph "Phase 1 — crates/google-workspace-cli/src/main.rs"
        SV["crates/google-workspace/src/services.rs\nresolve_alias"]
        DC["crates/google-workspace/src/discovery.rs\nfetch_discovery_document"]
        CM["crates/google-workspace-cli/src/commands.rs\nbuild_cli"]
    end

    subgraph "Phase 2 — crates/google-workspace-cli/src/main.rs"
        RP["re-parse argv against\ndynamic clap tree"]
        EX["crates/google-workspace-cli/src/executor.rs\nexecute_method"]
    end

    SVC --> SV
    SV -->|"api_name + version"| DC
    DC -->|"RestDescription"| CM
    CM -->|"clap::Command"| RP
    RES --> RP
    SUB --> RP
    MTH --> RP
    RP --> EX
```

Sources: [crates/google-workspace-cli/src/main.rs:62-175](), [crates/google-workspace/src/services.rs:1-124](), [AGENTS.md:40-50](), [README.md:19-22]()

---

## Built-in Help

`--help` is available at every level of the command hierarchy. Output is generated from the Discovery Document description fields [crates/google-workspace-cli/src/commands.rs:21-24]().

```bash
gws --help
gws drive --help
gws drive files --help
gws drive files list --help
```

Sources: [crates/google-workspace-cli/src/commands.rs:76-79](), [crates/google-workspace-cli/src/commands.rs:91-98]()

---

## Flags Reference

### Data Flags

| Flag | Argument | HTTP mapping |
|---|---|---|
| `--params` | `'<JSON object>'` | Keys map to URL path parameters and query string parameters [crates/google-workspace-cli/src/commands.rs:100-104]() |
| `--json` | `'<JSON object>'` | Serialized as the HTTP request body (`Content-Type: application/json`) [crates/google-workspace-cli/src/commands.rs:114-121]() |
| `--fields` | `'<field mask>'` | Convenience shorthand for `{"fields": "..."}` inside `--params` |

`--params` and `--json` can be required simultaneously. For example, a `patch` call needs the resource identifier in `--params` and the update payload in `--json` [README.md:95-98]().

### Execution Flags

| Flag | Argument | Behavior |
|---|---|---|
| `--dry-run` | _(none)_ | Prints the request (URL, method, body) without executing it [crates/google-workspace-cli/src/commands.rs:37-42]() |
| `--api-version` | `<version>` | Overrides the default API version [crates/google-workspace-cli/src/main.rs:73-94]() |
| `--format` | `json` \| `table` \| `yaml` \| `csv` | Selects output format (default: `json`) [crates/google-workspace-cli/src/commands.rs:44-49]() |

### File Flags

| Flag | Argument | Purpose |
|---|---|---|
| `--upload` | `<local path>` | Sends the file as a multipart upload [crates/google-workspace-cli/src/commands.rs:124-131]() |
| `--upload-content-type`| `<MIME>` | Explicit MIME type for upload [crates/google-workspace-cli/src/commands.rs:132-137]() |
| `--output` | `<local path>` | Writes a binary response to disk [crates/google-workspace-cli/src/commands.rs:106-111]() |

### Pagination Flags

| Flag | Argument | Default | Purpose |
|---|---|---|---|
| `--page-all` | _(none)_ | off | Auto-fetches all result pages; emits NDJSON [crates/google-workspace-cli/src/commands.rs:143-147]() |
| `--page-limit` | `<N>` | `10` | Maximum pages when using `--page-all` [crates/google-workspace-cli/src/commands.rs:148-154]() |
| `--page-delay` | `<MS>` | `100` | Delay between page requests [crates/google-workspace-cli/src/commands.rs:155-161]() |

### Sanitization Flag

| Flag | Argument | Purpose |
|---|---|---|
| `--sanitize` | `<template>` | Routes response through Model Armor [crates/google-workspace-cli/src/commands.rs:30-35]() |

Sources: [crates/google-workspace-cli/src/commands.rs:20-161](), [crates/google-workspace-cli/src/main.rs:178-201](), [README.md:87-105]()

---

## Diagram: Flag-to-Executor Processing

**Diagram: How Each Flag Routes Through `crates/google-workspace-cli/src/executor.rs`**

```mermaid
flowchart TD
    subgraph "Flags"
        P["--params"]
        JS["--json"]
        DR["--dry-run"]
        UP["--upload"]
        OP["--output"]
        PA["--page-all"]
        SA["--sanitize"]
        FMT["--format"]
    end

    subgraph "crates/google-workspace-cli/src/executor.rs"
        PIV["parse_and_validate_inputs"]
        BHR["build_http_request"]
        PL["pagination loop"]
        MU["multipart upload construction"]
        BS["binary response streaming"]
    end

    subgraph "crates/google-workspace-cli/src/formatter.rs"
        FV["format_value\nformat_value_paginated"]
    end

    P --> PIV
    PIV --> BHR
    JS --> BHR
    DR -->|"print + return"| BHR
    UP --> MU
    MU --> BHR
    BHR --> PL
    PA --> PL
    PL --> BS
    OP --> BS
    SA --> FV
    FMT --> FV
```

Sources: [crates/google-workspace-cli/src/main.rs:204-220](), [AGENTS.md:64-77](), [crates/google-workspace-cli/src/commands.rs:20-161]()

---

## Usage Patterns

### Reading Data

```bash
# List Drive files with search filter
gws drive files list --params '{"q": "name contains \"Report\"", "pageSize": 10}'

# Get a specific Gmail message
gws gmail users messages get --params '{"userId": "me", "id": "MSG_123"}'
```

Sources: [README.md:87-105]()

### Writing Data

```bash
# Create a spreadsheet (JSON body)
gws sheets spreadsheets create --json '{"properties": {"title": "Q1 Budget"}}'

# Send a Chat message (Params for parent, JSON for body)
gws chat spaces messages create \
  --params '{"parent": "spaces/xyz"}' \
  --json '{"text": "Deploy complete."}'
```

Sources: [README.md:91-98]()

### Multipart File Upload

```bash
# Upload to Drive
gws drive files create --json '{"name": "report.pdf"}' --upload ./report.pdf
```

Sources: [crates/google-workspace-cli/src/commands.rs:124-131]()

### Schema Introspection

The `schema` command allows inspecting the expected JSON structure for any method without making an API call.

```bash
# View list method schema
gws schema drive.files.list

# Resolve all $ref pointers in the schema
gws schema drive.files.list --resolve-refs
```

Sources: [crates/google-workspace-cli/src/main.rs:115-127](), [README.md:101]()

---

## The `--params` and `--json` Contract

| Flag | Destination | Implementation |
|---|---|---|
| `--params` | URL Path + Query | `crates/google-workspace-cli/src/executor.rs` injects into URL template or query string |
| `--json` | HTTP Body | `crates/google-workspace-cli/src/executor.rs` sets as request body with `application/json` |

Sources: [crates/google-workspace-cli/src/commands.rs:100-121](), [crates/google-workspace-cli/src/main.rs:68-71]()

---

# Page: Authentication

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/google-workspace-cli/src/auth.rs](crates/google-workspace-cli/src/auth.rs)
- [crates/google-workspace-cli/src/credential_store.rs](crates/google-workspace-cli/src/credential_store.rs)
- [docs/skills.md](docs/skills.md)
- [skills/gws-script-push/SKILL.md](skills/gws-script-push/SKILL.md)
- [skills/gws-script/SKILL.md](skills/gws-script/SKILL.md)

</details>



This page covers all authentication methods supported by `gws`, the `gws auth` subcommands, how credentials are resolved at runtime, how OAuth scopes are selected, and how credentials are stored on disk. For implementation details of the AES-256-GCM encryption layer, `EncryptedTokenStorage`, and the OS keyring integration, see [4.3]().

## Methods Overview

| Method | Entry Point | When to Use |
|---|---|---|
| Interactive setup | `gws auth setup` → `gws auth login` | First-time local desktop use with TUI wizard |
| Manual OAuth client | Place `client_secret.json` → `gws auth login` | When automated project creation is not available |
| Service account | `GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE` → service account JSON | Server-to-server, domain-wide delegation |
| Pre-obtained token | `GOOGLE_WORKSPACE_CLI_TOKEN` env var | When `gcloud` or another tool already mints tokens |
| Headless / CI | `gws auth export` → `GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE` | CI pipelines without a browser |

---

## Credential Resolution Precedence

At the start of every authenticated command, the runtime resolves credentials in a fixed priority order via `get_token` in `crates/google-workspace-cli/src/auth.rs`. The first source that yields a value is used; later sources are not consulted.

| Priority | Source | Variable / File |
|---|---|---|
| 0 | Environment access token | `GOOGLE_WORKSPACE_CLI_TOKEN` [crates/google-workspace-cli/src/auth.rs:206-206]() |
| 1 | Credentials file env var | `GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE` [crates/google-workspace-cli/src/auth.rs:207-207]() |
| 2 | Encrypted credentials store | `~/.config/gws/credentials.enc` [crates/google-workspace-cli/src/auth.rs:208-208]() |
| 3 | Plaintext credentials | `~/.config/gws/credentials.json` [crates/google-workspace-cli/src/auth.rs:209-209]() |
| 4 | Application Default Credentials | `GOOGLE_APPLICATION_CREDENTIALS` or `~/.config/gcloud/...` [crates/google-workspace-cli/src/auth.rs:210-210]() |

**Credential Resolution Decision Tree**

```mermaid
flowchart TD
    START["gws command invoked"] --> TENV{"GOOGLE_WORKSPACE_CLI_TOKEN set?"}
    TENV -->|"yes"| TOKEN["Use as Bearer token directly<br/>(no file read)"]
    TENV -->|"no"| FENV{"GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE set?"}
    FENV -->|"yes"| FILE["Load file: service account<br/>or authorized_user JSON"]
    FENV -->|"no"| ECHECK{"credentials.enc exists?<br/>~/.config/gws/"}
    ECHECK -->|"yes"| ENC["credential_store::load_encrypted()<br/>AES-256-GCM decrypt"]
    ECHECK -->|"no"| PCHECK{"credentials.json exists?<br/>~/.config/gws/"}
    PCHECK -->|"yes"| PLAIN["Load plaintext credentials.json"]
    PCHECK -->|"no"| ADC["Check Application Default Credentials (ADC)"]
```

Sources: [crates/google-workspace-cli/src/auth.rs:203-214](), [crates/google-workspace-cli/src/auth_commands.rs:120-125]()

---

## `gws auth` Subcommands

All `gws auth` commands are dispatched through `handle_auth_command` in `crates/google-workspace-cli/src/auth_commands.rs`.

**`gws auth` Dispatch to Implementation Functions**

```mermaid
flowchart LR
    INPUT["gws auth subcommand"] --> DISP["handle_auth_command(args)<br/>src/auth_commands.rs"]
    DISP -->|"login"| LOGIN["handle_login(args)"]
    DISP -->|"setup"| SETUP["run_setup(args)<br/>src/setup_tui.rs"]
    DISP -->|"status"| STATUS["handle_status()"]
    DISP -->|"export"| EXPORT["handle_export(unmasked)"]
    DISP -->|"logout"| LOGOUT["handle_logout()"]
    DISP -->|"empty or --help"| HELP["print USAGE string"]
```

| Subcommand | Function | Description |
|---|---|---|
| `login` | `handle_login` | Runs browser OAuth flow, saves encrypted credentials |
| `setup` | `run_setup` | Ratatui-based TUI wizard: gcloud project, APIs, OAuth client |
| `status` | `handle_status` | Prints JSON credential report with live token check |
| `export` | `handle_export` | Decrypts and prints credentials to stdout |
| `logout` | `handle_logout` | Removes `credentials.enc`, `credentials.json`, `token_cache.json` |

Sources: [crates/google-workspace-cli/src/auth_commands.rs:132-169]()

---

## Auth Module Relationships

**Module Dependency Map**

```mermaid
flowchart TD
    AC["src/auth_commands.rs<br/>handle_login() handle_status()<br/>handle_export() handle_logout()"] --> OC
    AC --> CS
    AC --> TS
    SU["src/setup_tui.rs<br/>run_setup()<br/>Ratatui Terminal UI"] --> OC
    SU --> AC
    OC["src/oauth_config.rs<br/>load_client_config()<br/>save_client_config()"] --> F1["client_secret.json"]
    CS["src/credential_store.rs<br/>encrypt() decrypt()<br/>save_encrypted() load_encrypted()"] --> KR["OS Keyring"]
    CS --> EKF[".encryption_key file"]
    CS --> F2["credentials.enc"]
    TS["src/token_storage.rs<br/>EncryptedTokenStorage<br/>impl yup_oauth2::TokenStorage"] --> CS
```

Sources: [crates/google-workspace-cli/src/auth_commands.rs:15-25](), [crates/google-workspace-cli/src/token_storage.rs:23-29]()

---

## Interactive Setup: `gws auth setup`

`gws auth setup` runs a staged TUI wizard automating Google Cloud project configuration. It uses `ratatui` for a rich terminal interface. The flow is implemented in `run_setup` in `crates/google-workspace-cli/src/setup_tui.rs`.

**`run_setup` Wizard Stages**

The TUI orchestrates several automated steps:
1. **Check Gcloud**: Verifies `gcloud` is installed and authenticated.
2. **Account Selection**: Selects the Google account for the project.
3. **Project Configuration**: Selects or creates a Google Cloud project.
4. **Enable APIs**: Enables necessary Workspace APIs (Drive, Sheets, etc.).
5. **OAuth Client**: Creates or selects an OAuth 2.0 Client ID.

After setup completes, the OAuth client credentials are saved to `~/.config/gws/client_secret.json` via `save_client_config` [crates/google-workspace-cli/src/oauth_config.rs:61-88](). Run `gws auth login` to complete the OAuth consent flow.

Sources: [crates/google-workspace-cli/src/oauth_config.rs:56-58]()

---

## OAuth Login: `gws auth login`

`handle_login` in `crates/google-workspace-cli/src/auth_commands.rs` orchestrates the OAuth 2.0 flow using `yup_oauth2`. It uses `EncryptedTokenStorage` as the persistence backend [crates/google-workspace-cli/src/token_storage.rs:25-29]().

**OAuth Login Sequence**

```mermaid
sequenceDiagram
    participant U as "User / CLI"
    participant HL as "handle_login()"
    participant IFA as "yup_oauth2 Authenticator"
    participant G as "Google OAuth2"
    participant CS as "credential_store"

    U->>HL: gws auth login
    HL->>IFA: build with EncryptedTokenStorage
    IFA-->>U: prints URL to stderr
    U->>G: user approves in browser
    G-->>IFA: refresh token
    HL->>CS: save_encrypted(authorized_user)
    CS-->>U: credentials.enc written (AES-256-GCM)
```

`EncryptedTokenStorage` encrypts cached tokens at rest using AES-256-GCM [crates/google-workspace-cli/src/token_storage.rs:82-82]().

### Client Credential Resolution

`resolve_client_credentials` in `crates/google-workspace-cli/src/auth_commands.rs` checks:
1. `GOOGLE_WORKSPACE_CLI_CLIENT_ID` + `GOOGLE_WORKSPACE_CLI_CLIENT_SECRET` env vars.
2. `~/.config/gws/client_secret.json` via `load_client_config` [crates/google-workspace-cli/src/oauth_config.rs:91-98]().

### Login Flags

| Flag | Scope Set | Constant |
|---|---|---|
| `--scopes <csv>` | Custom scope URLs | — |
| `--readonly` | Read-only variants | `READONLY_SCOPES` [crates/google-workspace-cli/src/auth_commands.rs:84-92]() |
| `--full` | All scopes including restricted | `FULL_SCOPES` [crates/google-workspace-cli/src/auth_commands.rs:71-81]() |
| _(none)_ | Safe defaults | `DEFAULT_SCOPES` [crates/google-workspace-cli/src/auth_commands.rs:63-63]() |

Sources: [crates/google-workspace-cli/src/auth_commands.rs:46-54](), [crates/google-workspace-cli/src/token_storage.rs:109-126]()

---

## Service Account

Point `GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE` to a service account key JSON. `load_credentials_inner` in `crates/google-workspace-cli/src/auth.rs` detects the `type` field and returns a `Credential::ServiceAccount`.

For **Domain-Wide Delegation**, set `GOOGLE_WORKSPACE_CLI_IMPERSONATED_USER` to the email of the user to impersonate.

Sources: [crates/google-workspace-cli/src/auth.rs:207-207]()

---

## Pre-Obtained Access Token

```bash
export GOOGLE_WORKSPACE_CLI_TOKEN=$(gcloud auth print-access-token)
```

This bypasses all credential loading logic in `get_token` [crates/google-workspace-cli/src/auth.rs:206-206]().

---

## Headless / CI Credential Export

`gws auth export` decrypts `credentials.enc` and prints the `authorized_user` JSON. Without `--unmasked`, secrets are masked via `mask_secret` [crates/google-workspace-cli/src/auth_commands.rs:25-39]().

```bash
gws auth export --unmasked > credentials.json
export GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE=credentials.json
```

Sources: [crates/google-workspace-cli/src/auth_commands.rs:160-163]()

---

## OAuth Scope Selection

Scopes are resolved by `resolve_scopes` in `crates/google-workspace-cli/src/auth_commands.rs`.

**Scope Resolution Flow**

```mermaid
flowchart TD
    A["resolve_scopes()"] --> B{"--scopes flag?"}
    B -->|"yes"| CUSTOM["Use custom list"]
    B -->|"no"| C{"--readonly flag?"}
    C -->|"yes"| RO["READONLY_SCOPES"]
    C -->|"no"| DEF["DEFAULT_SCOPES"]
```

Sources: [crates/google-workspace-cli/src/auth_commands.rs:46-81]()

---

## Credential Storage

| File | Written By | Protection |
|---|---|---|
| `credentials.enc` | `save_encrypted()` | AES-256-GCM [crates/google-workspace-cli/src/credential_store.rs:20-20]() |
| `client_secret.json` | `save_client_config()` | Atomic write [crates/google-workspace-cli/src/oauth_config.rs:84-85]() |
| `token_cache.json` | `EncryptedTokenStorage` | AES-256-GCM [crates/google-workspace-cli/src/token_storage.rs:82-82]() |
| `.encryption_key` | `resolve_key()` | 0600 permissions [crates/google-workspace-cli/src/credential_store.rs:59-61]() |

The encryption key is stored in the OS keyring via the `keyring` crate [crates/google-workspace-cli/src/credential_store.rs:22-22](). If the keyring is unavailable (e.g., Docker), `GOOGLE_WORKSPACE_CLI_KEYRING_BACKEND=file` forces the use of the `.encryption_key` file [crates/google-workspace-cli/src/credential_store.rs:153-157]().

Sources: [crates/google-workspace-cli/src/credential_store.rs:153-175](), [crates/google-workspace-cli/src/token_storage.rs:80-97]()

---

# Page: Model Armor Sanitization

# Model Armor Sanitization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/google-workspace-cli/registry/personas.toml](crates/google-workspace-cli/registry/personas.toml)
- [crates/google-workspace-cli/registry/recipes.toml](crates/google-workspace-cli/registry/recipes.toml)
- [crates/google-workspace-cli/src/generate_skills.rs](crates/google-workspace-cli/src/generate_skills.rs)
- [crates/google-workspace-cli/src/helpers/modelarmor.rs](crates/google-workspace-cli/src/helpers/modelarmor.rs)
- [crates/google-workspace-cli/templates/modelarmor/jailbreak.json](crates/google-workspace-cli/templates/modelarmor/jailbreak.json)
- [skills/gws-modelarmor-create-template/SKILL.md](skills/gws-modelarmor-create-template/SKILL.md)
- [skills/gws-modelarmor-sanitize-prompt/SKILL.md](skills/gws-modelarmor-sanitize-prompt/SKILL.md)
- [skills/gws-modelarmor-sanitize-response/SKILL.md](skills/gws-modelarmor-sanitize-response/SKILL.md)
- [skills/gws-modelarmor/SKILL.md](skills/gws-modelarmor/SKILL.md)

</details>



This page explains the `--sanitize` flag, the `GOOGLE_WORKSPACE_CLI_SANITIZE_TEMPLATE` and `GOOGLE_WORKSPACE_CLI_SANITIZE_MODE` environment variables, and how `gws` integrates Google Cloud Model Armor to scan API responses for prompt injection or sensitive data before they reach a caller.

This page covers the *user-facing configuration* and *runtime behavior* of sanitization. For the internal request execution pipeline that invokes sanitization, see [Internal Architecture > Request Execution and HTTP Client](4.2).

---

## What It Does

When sanitization is enabled, `gws` serializes each API response to a JSON string and submits it to a [Google Cloud Model Armor](https://cloud.google.com/security/products/model-armor) template endpoint before printing output. If the template reports a match (e.g., prompt injection, PII, or safety violations), the CLI either warns on stderr or blocks the response entirely, depending on the configured mode.

This is designed for AI agent pipelines where Workspace API responses (like Gmail message bodies or Drive file content) may contain user-controlled text that a malicious actor could craft to hijack an LLM's context.

---

## Configuration

### CLI Flag

```bash
--sanitize <TEMPLATE_RESOURCE_PATH>
```

The template resource path is the full Cloud resource name of a Model Armor template:
`projects/<PROJECT>/locations/<LOCATION>/templates/<TEMPLATE_ID>`

**Example:**
```bash
gws gmail users messages get \
  --params '{"userId": "me", "id": "18a3b2c1d0e9f8"}' \
  --sanitize "projects/my-project/locations/us-central1/templates/my-template"
```

### Environment Variables

| Variable | Description | Default |
|---|---|---|
| `GOOGLE_WORKSPACE_CLI_SANITIZE_TEMPLATE` | Default template resource path; used when `--sanitize` is not explicitly passed | _(none)_ |
| `GOOGLE_WORKSPACE_CLI_SANITIZE_MODE` | `warn` or `block` — controls what happens on a match | `warn` |

When both the `--sanitize` flag and `GOOGLE_WORKSPACE_CLI_SANITIZE_TEMPLATE` are set, the CLI flag takes precedence.

Sources: [crates/google-workspace-cli/src/helpers/modelarmor.rs:51-66](), [crates/google-workspace-cli/src/helpers/modelarmor.rs:68-79]()

---

## Sanitization Modes

The `SanitizeMode` enum defines how the CLI reacts to a `MATCH_FOUND` state from the Model Armor service.

| Mode | Behavior on `MATCH_FOUND` |
|---|---|
| `warn` (default) | Prints a warning to stderr; continues and outputs the full response, including a `_sanitization` field. |
| `block` | Suppresses the original response; prints an error JSON to stdout; exits with a non-zero code. |

Sources: [crates/google-workspace-cli/src/helpers/modelarmor.rs:41-47](), [crates/google-workspace-cli/src/helpers/modelarmor.rs:68-79]()

---

## How It Works at Runtime

The sanitization logic is integrated into the response handling loop. Before any JSON data is formatted for the terminal, it is passed through the Model Armor helper if a template is configured.

**Diagram: Model Armor call flow within response handling**

```mermaid
flowchart TD
    A["API HTTP response\n(JSON body text)"] --> B["serde_json::from_str"]
    B --> C{"sanitize_template\nSome(template)?"}
    C -- "None" --> G["format_value / format_value_paginated\n→ stdout"]
    C -- "Some(template)" --> D["serialize json_val to string\nModelArmorHelper::sanitize_text"]
    D --> E{"filter_match_state\n== 'MATCH_FOUND'?"}
    E -- "No match" --> F["insert '_sanitization' field\ninto json_val object"]
    F --> G
    E -- "Match found" --> H["eprintln! warning to stderr"]
    H --> I{"SanitizeMode?"}
    I -- "Warn" --> F
    I -- "Block" --> J["println! blocked error JSON\nreturn Err(GwsError::Other)"]
```

Sources: [crates/google-workspace-cli/src/helpers/modelarmor.rs:26-38](), [crates/google-workspace-cli/src/helpers/modelarmor.rs:205-250]()

---

## Code Entities

The following diagram maps the logical sanitization flow to specific code entities and their locations.

**Diagram: Code symbols involved in sanitization**

```mermaid
flowchart LR
    subgraph "CLI Entry & Config"
        main["crates/google-workspace-cli/src/main.rs\n(Arg parsing &\nEnv Var resolution)"]
    end

    subgraph "Execution Pipeline"
        executor["crates/google-workspace-cli/src/executor.rs\nexecute_method()\nparse_and_validate_inputs()"]
    end

    subgraph "Sanitization Logic"
        helper["crates/google-workspace-cli/src/helpers/modelarmor.rs\nModelArmorHelper\nSanitizeConfig struct"]
        res["crates/google-workspace-cli/src/helpers/modelarmor.rs\nSanitizationResult struct"]
    end

    main -- "SanitizeConfig" --> executor
    executor -- "calls" --> helper
    helper -- "returns" --> res
    res -- "match_state" --> executor
```

Sources: [crates/google-workspace-cli/src/helpers/modelarmor.rs:49-54](), [crates/google-workspace-cli/src/helpers/modelarmor.rs:81-81]()

### Key Symbols

| Symbol | Location | Role |
|---|---|---|
| `SanitizeConfig` | [crates/google-workspace-cli/src/helpers/modelarmor.rs:50-54]() | Holds the `template` string and `SanitizeMode` parsed from flags/env. |
| `SanitizationResult` | [crates/google-workspace-cli/src/helpers/modelarmor.rs:27-38]() | Deserialized response from Model Armor API containing `filter_match_state`. |
| `ModelArmorHelper` | [crates/google-workspace-cli/src/helpers/modelarmor.rs:81-81]() | Implements the `Helper` trait; provides `+sanitize-prompt` and `+sanitize-response` subcommands. |
| `regional_base_url` | [crates/google-workspace-cli/src/helpers/modelarmor.rs:86-88]() | Constructs the required regional endpoint (e.g., `modelarmor.us-central1.rep.googleapis.com`). |
| `extract_location` | [crates/google-workspace-cli/src/helpers/modelarmor.rs:92-100]() | Parses the GCP region from the full template resource name. |

---

## Response Shape

### Warn Mode (match found)
The original response is forwarded to stdout with an additional `_sanitization` field appended. A warning is emitted to stderr.

### Block Mode (match found)
The original response is suppressed. stdout receives a standardized error object:
```json
{
  "error": "Content blocked by Model Armor",
  "sanitizationResult": {
    "filterMatchState": "MATCH_FOUND",
    "invocationResult": "BLOCK",
    "filterResults": { ... }
  }
}
```

Sources: [crates/google-workspace-cli/src/helpers/modelarmor.rs:27-38]()

---

## Sanitization Helpers

The `ModelArmorHelper` also provides direct subcommands for manual sanitization checks, useful for testing templates or sanitizing outbound prompts *before* they are sent to an LLM.

*   `gws modelarmor +sanitize-prompt`: Used for inbound safety (user -> model) [skills/gws-modelarmor-sanitize-prompt/SKILL.md:14-18]().
*   `gws modelarmor +sanitize-response`: Used for outbound safety (model -> user) [skills/gws-modelarmor-sanitize-response/SKILL.md:14-18]().
*   `gws modelarmor +create-template`: Helper to bootstrap a new template with basic safety presets like `jailbreak` [skills/gws-modelarmor-create-template/SKILL.md:14-18]().

Sources: [crates/google-workspace-cli/src/helpers/modelarmor.rs:103-195](), [skills/gws-modelarmor/SKILL.md:22-29]()

---

## Sanitization and Pagination

When `--page-all` is active, sanitization runs on **each page** independently before it is printed. 
1. If a page is clean, it is printed with the `_sanitization` metadata.
2. If a match is found in `block` mode, the CLI prints the error JSON and **terminates the pagination loop immediately**, preventing further pages from being fetched.

Sources: [crates/google-workspace-cli/src/helpers/modelarmor.rs:26-38](), [crates/google-workspace-cli/src/helpers/modelarmor.rs:41-47]()

---

# Page: AI Agent Integration

# AI Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTEXT.md](CONTEXT.md)
- [README.md](README.md)
- [gemini-extension.json](gemini-extension.json)

</details>



This page covers the integration surfaces through which AI agents and LLMs interact with `gws`: OpenClaw skills and the Gemini CLI extension. It also explains the design principles that ensure `gws` behaves predictably as a programmatic tool.

**Note:** The standalone `gws mcp` command has been removed from the codebase; MCP integration is now handled via the skills system. [README.md:31-31]()

For operational details on individual surfaces, see:
- [Skills](#3.1) — OpenClaw skill installation, categories, and workflow helpers.
- [Gemini CLI Extension](#3.2) — `gemini-extension.json` and `CONTEXT.md` usage rules.

For the internal pipeline that produces JSON output, see [Internal Architecture](#4).

---

## Agent-First Design

`gws` treats AI agents as first-class consumers. Two properties make this work:

1.  **All output is structured JSON.** Every successful response, error, and dry-run preview is a JSON object on `stdout`. Agents do not need to parse prose or apply regex to extract values. [README.md:3-4](), [AGENTS.md:5-5]()
2.  **Commands are introspectable.** Any method's full request/response schema can be retrieved with `gws schema <service>.<resource>.<method>`, giving an agent enough type information to build valid `--params` and `--json` payloads. [crates/google-workspace-cli/src/main.rs:68-74](), [CONTEXT.md:7-7]()

```bash
# Agent discovers what parameters drive.files.list accepts
gws schema drive.files.list

# Agent lists 10 files, receives JSON it can parse
gws drive files list --params '{"pageSize": 10}'
```

Sources: [README.md:84-105](), [CONTEXT.md:68-74]()

---

## Integration Surfaces

The diagram below maps the integration surfaces to the code entities and configuration files that define them.

**Diagram: Natural Language to Code Entity Space (Integration)**

```mermaid
graph TD
    subgraph "Natural Language Space (Agent Inputs)"
        NL1["'List my recent emails'"]
        NL2["'Create a budget sheet'"]
        NL3["'Summarize this meeting'"]
    end

    subgraph "Integration Surface (Mapping)"
        OC["OpenClaw Skills\n(skills/gws-*/SKILL.md)"]
        GE["Gemini Extension\n(gemini-extension.json)"]
        CX["CONTEXT.md\n(Rules of Engagement)"]
    end

    subgraph "Code Entity Space (gws binary)"
        M["main.rs\nrun()"]
        E["executor.rs\nexecute_method()"]
        H["helpers/mod.rs\nHelper Trait"]
        S["schema.rs\nhandle_schema()"]
    end

    NL1 --> OC
    NL2 --> GE
    NL3 --> OC
    
    OC -->|"invokes"| M
    GE -->|"references"| CX
    CX -->|"guides"| M
    
    M --> S
    M --> H
    M --> E
```

Sources: [crates/google-workspace-cli/src/main.rs:64-77](), [gemini-extension.json:1-6](), [CONTEXT.md:1-10]()

---

## Skills

The repository ships `SKILL.md` files under `skills/`. These are generated dynamically from Discovery Documents and registry files. Each file provides a machine-readable interface for agents to understand how to invoke `gws` for specific tasks. [AGENTS.md:45-61]()

**Skill categories:**

| Category | Source / Registry | Description |
|----------|-------------------|-------------|
| **Service Skills** | Discovery APIs | Core API methods (Drive, Gmail, etc.). |
| **Helper Skills** | `helpers/` module | Enhanced commands like `+send` or `+upload`. |
| **Workflow Helpers** | `WorkflowHelper` | High-level tasks like `+standup-report` or `+meeting-prep`. |
| **Agent Personas** | `registry/personas.toml` | Specialized role definitions (e.g., Executive Assistant). |
| **Recipes** | `registry/recipes.toml` | Multi-step sequences for common business processes. |

For details on installation and the full catalog, see [Skills](#3.1).

Sources: [crates/google-workspace-cli/src/main.rs:130-133](), [AGENTS.md:45-61]()

---

## Gemini CLI Extension

The `gemini-extension.json` file allows the `gws` toolset to be installed directly into the Gemini CLI. This integration relies on `CONTEXT.md` to provide the LLM with operational boundaries and best practices. [gemini-extension.json:1-7]()

**Key Operating Rules from `CONTEXT.md`:**
*   **Context Window Protection:** Agents are instructed to ALWAYS use field masks (e.g., `--params '{"fields": "id,name"}'`) to avoid overwhelming their context window with massive Google API responses. [CONTEXT.md:8-8]()
*   **Dry-Run Safety:** Agents must use the `--dry-run` flag for any mutating operations (create, update, delete) to validate JSON payloads. [CONTEXT.md:9-9]()
*   **Schema First:** If a payload structure is unknown, agents must run `gws schema` before execution. [CONTEXT.md:7-7]()

For details on installation and configuration, see [Gemini CLI Extension](#3.2).

Sources: [CONTEXT.md:1-35](), [gemini-extension.json:1-6]()

---

## Agent-Friendly Output Properties

`gws` is engineered to provide predictable, machine-readable output across all command types.

**Diagram: Output Pipeline to Code**

```mermaid
flowchart TD
    subgraph "Request Execution"
        EM["executor.rs\nexecute_method()"]
        DR["dry_run flag\n(returns JSON preview)"]
    end

    subgraph "Formatting Engine"
        F["formatter.rs\nOutputFormat::Json"]
        EJ["error.rs\nprint_error_json()"]
    end

    subgraph "Sanitization"
        MA["helpers/modelarmor.rs\nModelArmorHelper"]
    end

    EM --> DR
    EM --> F
    EM -->|"on failure"| EJ
    F -->|"optional"| MA
    MA -->|"Safe JSON"| STDOUT["STDOUT (JSON/NDJSON)"]
```

| Property | Mechanism | Why it matters for agents |
|----------|-----------|--------------------------|
| **JSON-only stdout** | `OutputFormat::Json` | Agents parse stdout directly without text processing. [AGENTS.md:5-5]() |
| **Structured errors** | `print_error_json()` | Consistent error shapes for automated retry logic. [crates/google-workspace/src/error.rs:60-60]() |
| **NDJSON pagination** | `--page-all` | Agents process large result sets line-by-line via NDJSON. [CONTEXT.md:30-30]() |
| **Output Sanitization** | `--sanitize` | Prevents prompt injection by screening API responses through Model Armor. [CONTEXT.md:34-34]() |

Sources: [crates/google-workspace-cli/src/main.rs:178-202](), [CONTEXT.md:26-35](), [AGENTS.md:107-116]()

---

# Page: Skills

# Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/gws-admin-reports/SKILL.md](skills/gws-admin-reports/SKILL.md)
- [skills/gws-calendar-agenda/SKILL.md](skills/gws-calendar-agenda/SKILL.md)
- [skills/gws-calendar-insert/SKILL.md](skills/gws-calendar-insert/SKILL.md)
- [skills/gws-calendar/SKILL.md](skills/gws-calendar/SKILL.md)
- [skills/gws-chat-send/SKILL.md](skills/gws-chat-send/SKILL.md)
- [skills/gws-chat/SKILL.md](skills/gws-chat/SKILL.md)
- [skills/gws-classroom/SKILL.md](skills/gws-classroom/SKILL.md)
- [skills/gws-docs-write/SKILL.md](skills/gws-docs-write/SKILL.md)
- [skills/gws-docs/SKILL.md](skills/gws-docs/SKILL.md)
- [skills/gws-drive-upload/SKILL.md](skills/gws-drive-upload/SKILL.md)
- [skills/gws-events/SKILL.md](skills/gws-events/SKILL.md)
- [skills/gws-forms/SKILL.md](skills/gws-forms/SKILL.md)
- [skills/gws-gmail-forward/SKILL.md](skills/gws-gmail-forward/SKILL.md)
- [skills/gws-gmail-read/SKILL.md](skills/gws-gmail-read/SKILL.md)
- [skills/gws-gmail-reply-all/SKILL.md](skills/gws-gmail-reply-all/SKILL.md)
- [skills/gws-gmail-reply/SKILL.md](skills/gws-gmail-reply/SKILL.md)
- [skills/gws-gmail-send/SKILL.md](skills/gws-gmail-send/SKILL.md)
- [skills/gws-gmail/SKILL.md](skills/gws-gmail/SKILL.md)
- [skills/gws-keep/SKILL.md](skills/gws-keep/SKILL.md)
- [skills/gws-meet/SKILL.md](skills/gws-meet/SKILL.md)
- [skills/gws-shared/SKILL.md](skills/gws-shared/SKILL.md)
- [skills/gws-sheets-read/SKILL.md](skills/gws-sheets-read/SKILL.md)
- [skills/gws-sheets/SKILL.md](skills/gws-sheets/SKILL.md)

</details>



This page explains what OpenClaw skills are in the context of `gws`, how to install them into an AI agent, and catalogs all available skill categories: service skills, helper skills, workflow helpers, agent personas, and recipes.

For the technical pipeline that **generates** and **publishes** skill files, see the Skills System section ([5]()), specifically Skill Generation ([5.1]()) and Skill Publication ([5.2]()). Note that the standalone `gws mcp` command has been removed from the codebase; MCP integration is now handled via these standardized skills.

---

## What Are OpenClaw Skills?

An OpenClaw skill is a structured Markdown file (`SKILL.md`) that teaches an AI agent how to use a specific tool or accomplish a specific task. Each file contains a YAML frontmatter block (machine-readable metadata) and a Markdown body (human- and agent-readable instructions).

The `gws` repository ships 100+ pre-generated skill files under the `skills/` directory. These are auto-generated from the Google Discovery API by `crates/google-workspace-cli/src/generate_skills.rs` and are kept in sync by an hourly CI workflow.

**Skill frontmatter structure** (from [skills/gws-gmail-send/SKILL.md:1-11]()):

```yaml
---
name: gws-gmail-send
description: "Gmail: Send an email."
metadata:
  version: 0.22.5
  openclaw:
    category: "productivity"
    requires:
      bins:
        - gws
    cliHelp: "gws gmail +send --help"
---
```

Persona and recipe skills are now defined in `.toml` format within the `registry/` directory, migrated from the previous `.yaml` format [crates/google-workspace-cli/src/generate_skills.rs:24-25]().

Sources: [skills/gws-gmail-send/SKILL.md:1-11](), [skills/gws-shared/SKILL.md:1-11](), [crates/google-workspace-cli/src/generate_skills.rs:24-25]()

---

## Installation

Three installation methods are supported via the `npx skills` CLI:

```bash
# Install all skills at once (npx skills CLI)
npx skills add github:googleworkspace/cli

# Install only specific service skills
npx skills add https://github.com/googleworkspace/cli/tree/main/skills/gws-drive
npx skills add https://github.com/googleworkspace/cli/tree/main/skills/gws-gmail

# OpenClaw: symlink from the cloned repo (stays in sync)
ln -s $(pwd)/skills/gws-* ~/.openclaw/skills/

# OpenClaw: copy specific skills
cp -r skills/gws-drive skills/gws-gmail ~/.openclaw/skills/
```

The `gws-shared` skill includes instructions for browser-based OAuth (`gws auth login`) and service account setup via `GOOGLE_APPLICATION_CREDENTIALS` [skills/gws-shared/SKILL.md:19-27]().

Skills are also published to ClawHub (the OpenClaw public registry) by the `publish-skills.yml` GitHub Actions workflow.

Sources: [skills/gws-shared/SKILL.md:19-27]()

---

**Diagram: Skill distribution paths**

```mermaid
flowchart LR
    Repo["skills/gws-*/SKILL.md"]
    NPX["npx skills add\ngithub:googleworkspace/cli"]
    OpenClaw["~/.openclaw/skills/"]
    ClawHub["ClawHub registry"]
    Agent["AI / LLM Agent"]

    Repo --> NPX
    NPX --> OpenClaw
    Repo -->|"ln -s or cp"| OpenClaw
    Repo -->|"clawhub sync"| ClawHub
    ClawHub --> OpenClaw
    OpenClaw --> Agent
```

---

## Skill Categories

Skills are grouped into five categories. The category is declared in the frontmatter under `metadata.openclaw.category`.

| Category | Naming Pattern | Source | OpenClaw Category |
|---|---|---|---|
| Shared | `gws-shared` | Hardcoded template | `productivity` |
| Service | `gws-<alias>` | Google Discovery API | `productivity` |
| Helper | `gws-<alias>-<short>` | `Helper` trait implementations | `productivity` |
| Persona | `persona-<name>` | `registry/personas.toml` | `persona` |
| Recipe | `recipe-<name>` | `registry/recipes.toml` | `recipe` |

Sources: [skills/gws-shared/SKILL.md:7-7](), [skills/gws-gmail/SKILL.md:7-7](), [skills/gws-gmail-send/SKILL.md:7-7](), [crates/google-workspace-cli/src/generate_skills.rs:24-25]()

---

**Diagram: Skill category taxonomy and generator associations**

```mermaid
flowchart TD
    generate["handle_generate_skills()\nsrc/generate_skills.rs"]

    subgraph "Service and Helper Skills"
        services_loop["for entry in SERVICES\nsrc/services.rs"]
        render_service["render_service_skill()"]
        render_helper["render_helper_skill()"]
    end

    subgraph "Persona Skills"
        personas_toml["registry/personas.toml\n(PersonaRegistry)"]
        render_persona["render_persona_skill()"]
    end

    subgraph "Recipe Skills"
        recipes_toml["registry/recipes.toml\n(RecipeRegistry)"]
        render_recipe["render_recipe_skill()"]
    end

    shared["generate_shared_skill()\n→ skills/gws-shared/SKILL.md"]

    generate --> shared
    generate --> services_loop
    services_loop --> render_service
    services_loop --> render_helper
    generate --> personas_toml
    personas_toml --> render_persona
    generate --> recipes_toml
    recipes_toml --> render_recipe

    render_service --> out1["skills/gws-ALIAS/SKILL.md"]
    render_helper --> out2["skills/gws-ALIAS-SHORT/SKILL.md"]
    render_persona --> out3["skills/persona-NAME/SKILL.md"]
    render_recipe --> out4["skills/recipe-NAME/SKILL.md"]
```

Sources: [crates/google-workspace-cli/src/generate_skills.rs:24-100]()

---

### The `gws-shared` Skill

`skills/gws-shared/SKILL.md` is a prerequisite for all service and helper skills. Every generated skill body opens with a prerequisite warning [skills/gws-gmail/SKILL.md:16-16]().

Its content covers:
- **Authentication**: `gws auth login` and `GOOGLE_APPLICATION_CREDENTIALS` [skills/gws-shared/SKILL.md:19-27]().
- **Global Flags**: `--format`, `--dry-run`, and `--sanitize` [skills/gws-shared/SKILL.md:29-35]().
- **Method Flags**: `--params`, `--json`, `--upload`, `--output`, and pagination controls like `--page-all` [skills/gws-shared/SKILL.md:43-53]().
- **Security Rules**: Never output secrets, always confirm write/delete commands, and use `--dry-run` [skills/gws-shared/SKILL.md:55-60]().

Sources: [skills/gws-shared/SKILL.md:1-83](), [skills/gws-gmail/SKILL.md:16-16]()

---

### Service Skills

One service skill is generated per supported API (e.g., `gws-drive`, `gws-gmail`, `gws-calendar`, `gws-chat`, `gws-meet`).

Each service skill contains:
- A table of **Helper Commands** for that service with links to specific helper skills [skills/gws-gmail/SKILL.md:22-32]().
- A list of **API Resources** and methods (e.g., `users.messages`, `spaces.members`) [skills/gws-chat/SKILL.md:28-60]().
- **Discovering Commands**: Instructions for using `gws <service> --help` and `gws schema <service>.<resource>.<method>` to inspect parameters [skills/gws-meet/SKILL.md:40-52]().

Sources: [skills/gws-gmail/SKILL.md:1-70](), [skills/gws-chat/SKILL.md:1-75](), [skills/gws-meet/SKILL.md:1-53]()

---

### Helper Skills

Helper skills correspond to the custom commands that start with `+` in the `gws` command tree. These are named `gws-<alias>-<short>` (e.g., `gws-gmail-send`, `gws-gmail-reply`, `gws-calendar-insert`).

Each helper skill contains:
- **Usage Synopsis**: Literal command line examples [skills/gws-gmail-forward/SKILL.md:20-24]().
- **Flags Table**: Detailed breakdown of required and optional flags [skills/gws-gmail-send/SKILL.md:26-39]().
- **Caution Block**: A specific warning for write commands (e.g., "confirm with the user before executing") [skills/gws-calendar-insert/SKILL.md:52-53]().
- **Tips**: Implementation-specific details, such as how `+reply` automatically sets `In-Reply-To` and `References` headers [skills/gws-gmail-reply/SKILL.md:54-54]().

Sources: [skills/gws-gmail-send/SKILL.md:1-67](), [skills/gws-gmail-forward/SKILL.md:1-70](), [skills/gws-gmail-reply/SKILL.md:1-66](), [skills/gws-calendar-insert/SKILL.md:1-58]()

---

### Workflow Helper Skills

Workflow helpers are specialized skills for the `workflow` service, providing cross-service productivity tools. These are implemented in `crates/google-workspace-cli/src/helpers/workflow.rs`.

| Skill Name | Command | Purpose |
|---|---|---|
| `gws-workflow-standup-report` | `gws workflow +standup-report` | Today's meetings + open tasks summary |
| `gws-workflow-meeting-prep` | `gws workflow +meeting-prep` | Agenda, attendees, and linked docs |
| `gws-workflow-email-to-task` | `gws workflow +email-to-task` | Convert Gmail to Google Tasks |
| `gws-workflow-weekly-digest` | `gws workflow +weekly-digest` | Meetings + unread email count |
| `gws-workflow-file-announce` | `gws workflow +file-announce` | Announce Drive files in Chat |

Sources: [skills/gws-calendar-agenda/SKILL.md:1-56]() (Contextual reference for helper structure).

---

### Agent Personas and Recipes

**Personas** are role-based skill bundles defined in `registry/personas.toml`. They provide behavioral instructions and define which services and workflows an agent should use for a specific role (e.g., Executive Assistant, Project Manager).

**Recipes** are multi-step task sequences defined in `registry/recipes.toml`. They provide literal command sequences for complex operations, such as:
- **Read Spreadsheet**: `gws sheets +read --spreadsheet <ID> --range <RANGE>` [skills/gws-sheets-read/SKILL.md:21-23]().
- **Agenda View**: `gws calendar +agenda --today` [skills/gws-calendar-agenda/SKILL.md:21-23]().

---

**Diagram: Skill entity relationships in Code Space**

```mermaid
classDiagram
    class PersonaRegistry {
        +name: String
        +title: String
        +services: Vec~String~
        +instructions: Vec~String~
    }

    class RecipeRegistry {
        +name: String
        +title: String
        +steps: Vec~String~
        +services: Vec~String~
    }

    class SkillMetadata {
        +category: String
        +requires_bins: Vec~String~
        +requires_skills: Vec~String~
    }

    PersonaRegistry ..> SkillMetadata : "generates frontmatter"
    RecipeRegistry ..> SkillMetadata : "generates frontmatter"
    SkillMetadata --o SKILL_MD : "written to"
```

Sources: [crates/google-workspace-cli/src/generate_skills.rs:24-100](), [skills/gws-gmail-send/SKILL.md:1-12]()

---

# Page: Gemini CLI Extension

# Gemini CLI Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTEXT.md](CONTEXT.md)
- [README.md](README.md)
- [gemini-extension.json](gemini-extension.json)

</details>



This page covers the `gws` Gemini CLI extension: what it declares in its manifest, how it is installed, and how `CONTEXT.md` shapes agent behavior once the extension is active.

For the broader AI integration picture including OpenClaw skills, see the AI Agent Integration overview at [3.0](). For skills installed via `npx skills add`, see [3.1]().

---

## Overview

The `gws` Gemini CLI extension connects the `gws` binary to the [Gemini CLI](https://github.com/google-gemini/gemini-cli) agent runtime. Once installed, the Gemini CLI agent gains:

- Direct access to every `gws` command (the full Google Workspace API surface generated dynamically from Discovery Documents).
- A set of operating rules encoded in `CONTEXT.md` that guide safe and efficient API usage.

Authentication is handled entirely by `gws` itself. The extension does not manage tokens — it inherits whatever credentials `gws` has already been given (see [2.2]() for authentication setup).

---

## The Extension Manifest: `gemini-extension.json`

The file `gemini-extension.json` is the entry point that Gemini CLI reads when installing or loading the extension.

[gemini-extension.json:1-6]()

| Field | Value | Purpose |
|---|---|---|
| `name` | `"google-workspace-cli"` | Identifier for the extension inside the Gemini CLI registry |
| `version` | `"latest"` | Version pinning strategy |
| `description` | `"CLI tool for managing Google Workspace resources dynamically using Discovery APIs."` | Human-readable summary shown during install |
| `contextFileName` | `"CONTEXT.md"` | Tells Gemini CLI which file to load as the agent's system context |

The manifest is deliberately minimal. There is no tool registration, no schema declaration, and no command wrapping. The extension relies entirely on `gws` already being on `PATH` and on the instructions in `CONTEXT.md` to guide the agent in invoking it correctly.

**Sources:** [gemini-extension.json:1-6]()

---

## Installation

```bash
# Step 1: authenticate gws (one-time)
gws auth setup

# Step 2: install the extension into Gemini CLI
gemini extensions install https://github.com/googleworkspace/cli
```

Gemini CLI fetches the repository root, reads `gemini-extension.json`, and loads `CONTEXT.md` into the agent's context window for every subsequent session.

Because `gws` manages its own encrypted credential store, no additional credential passing is required after `gws auth setup` completes. Environment variables like `GOOGLE_WORKSPACE_CLI_TOKEN` or `GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE` can also be used to provide credentials to the underlying binary without modifying the extension configuration.

**Sources:** [gemini-extension.json:1-6](), [README.md:107-118]()

---

## The Agent Context: `CONTEXT.md`

`CONTEXT.md` is the file pointed to by `contextFileName` in the manifest. Gemini CLI injects its contents as system-level context for every agent interaction.

**Diagram: Extension Load Flow**

```mermaid
sequenceDiagram
    actor "User" as U
    participant "gemini CLI" as G
    participant "gemini-extension.json" as M
    participant "CONTEXT.md" as C
    participant "gws binary" as B

    U->>G: "gemini extensions install <repo-url>"
    G->>M: "reads manifest"
    M-->>G: "contextFileName = CONTEXT.md"
    G->>C: "loads CONTEXT.md into agent context"
    Note over G,C: "Context is injected for every subsequent session"
    U->>G: "natural language request"
    G->>B: "invokes gws commands"
    B-->>G: "structured JSON output"
    G-->>U: "response"
```

**Sources:** [gemini-extension.json:5-5](), [CONTEXT.md:1-4]()

---

### Agent Operating Rules

`CONTEXT.md` opens with three explicit "Rules of Engagement" that constrain how the Gemini agent uses `gws` to ensure efficiency and safety:

[CONTEXT.md:5-10]()

| Rule | Directive | Rationale |
|---|---|---|
| **Schema Discovery** | Run `gws schema <resource>.<method>` first to inspect the schema | Prevents malformed requests by ensuring the agent knows the exact JSON payload structure. |
| **Context Window Protection** | ALWAYS use field masks by appending `--params '{"fields": "id,name"}'` | Workspace APIs (Drive, Gmail) return massive blobs that can overwhelm the context window. |
| **Dry-Run Safety** | Always use the `--dry-run` flag for mutating operations (create, update, delete) | Validates the JSON payload before actual execution to prevent accidental data loss. |

**Sources:** [CONTEXT.md:5-10]()

---

### Core Syntax and Key Flags

`CONTEXT.md` documents the canonical command structure and the primary flags the agent is expected to use for interacting with Workspace APIs.

[CONTEXT.md:11-35]()

| Flag | Argument | Purpose |
|---|---|---|
| `--params` | `'<JSON>'` | URL/query parameters (e.g., `id`, `q`, `pageSize`). |
| `--json` | `'<JSON>'` | Request body for POST/PUT/PATCH methods. |
| `--page-all` | *(none)* | Auto-paginates results and outputs NDJSON (one JSON object per line). |
| `--fields` | `'<MASK>'` | Limits the response fields (critical for AI context window efficiency). |
| `--upload` | `<PATH>` | Files for multipart uploads (e.g., `drive files create`). |
| `--output` | `<PATH>` | Destination for binary downloads (e.g., `drive files get`). |
| `--sanitize` | `<TEMPLATE>` | Sanitizes output using Google Cloud Model Armor. |

The agent is also instructed to use `--help` at every level (service, resource, method) for introspection.

**Sources:** [CONTEXT.md:11-35]()

---

### Usage Patterns

`CONTEXT.md` provides templated usage patterns that map natural language intents to concrete `gws` commands.

[CONTEXT.md:36-75]()

**Diagram: CONTEXT.md Patterns to Code Entities**

```mermaid
flowchart TD
    subgraph "Natural Language Space (CONTEXT.md)"
        P1["1. Reading Data\n(GET/LIST)"]
        P2["2. Writing Data\n(POST/PUT/PATCH)"]
        P3["3. Pagination\n(NDJSON)"]
        P4["4. Schema Introspection"]
    end

    subgraph "Code Entity Space (gws binary)"
        F1["--fields (field mask)"]
        F2["--params (query params)"]
        F3["--json (request body)"]
        F4["--page-all"]
        F5["gws schema <resource>.<method>"]
        
        subgraph "Internal Modules"
            E1["crates/google-workspace-cli/src/executor.rs\n(execute_method)"]
            E2["crates/google-workspace-cli/src/formatter.rs\n(format_value_paginated)"]
            E3["crates/google-workspace-cli/src/schema.rs\n(handle_schema)"]
        end
    end

    P1 --> F1
    P1 --> F2
    P2 --> F3
    P2 --> F2
    P3 --> F4
    P4 --> F5

    F1 --> E1
    F2 --> E1
    F3 --> E1
    F4 --> E2
    F5 --> E3
```

**Sources:** [CONTEXT.md:36-75](), [crates/google-workspace-cli/src/executor.rs:1-10](), [crates/google-workspace-cli/src/schema.rs:1-10]()

---

## Security and Sanitization

Because `gws` is frequently invoked by AI agents like Gemini, CLI arguments are treated as potentially adversarial. The binary implements strict validation against path traversal and control characters in `crates/google-workspace/src/validate.rs`.

Furthermore, the Gemini agent can utilize the `--sanitize` flag to pass API responses through Google Cloud Model Armor before they enter the agent's context window. This provides an additional layer of safety for PII or sensitive data handling.

**Sources:** [AGENTS.md:99-106](), [CONTEXT.md:34-34](), [crates/google-workspace/src/validate.rs:1-10]()

---

## Relationship to Other Integration Surfaces

The Gemini CLI extension is one of two primary ways to connect an AI agent to `gws` (note: the standalone MCP server binary has been removed; MCP functionality is now handled via skills).

| Integration | Mechanism | Configuration | Scope |
|---|---|---|---|
| **Gemini CLI Extension** | `gemini-extension.json` + `CONTEXT.md` | `gemini extensions install` | Full `gws` command surface via shell invocation. |
| **OpenClaw Skills** | `SKILL.md` files | `npx skills add` | Curated skill files for specific workflows, personas, and recipes. |

**Diagram: AI Integration Entry Points**

```mermaid
graph TD
    subgraph "Repository Assets"
        GEJ["gemini-extension.json"]
        CTX["CONTEXT.md"]
        SKL["skills/*.md\n(OpenClaw Skills)"]
    end

    subgraph "Agent Runtimes"
        GCli["Gemini CLI"]
        Claw["OpenClaw / Claude / IDEs"]
    end

    GCli -->|"loads context"| CTX
    GCli -->|"reads manifest"| GEJ
    GCli -->|"shell exec"| GWS["gws binary"]

    Claw -->|"imports"| SKL
    SKL -->|"shell exec"| GWS
```

**Sources:** [gemini-extension.json:1-6](), [CONTEXT.md:1-4](), [README.md:31-31]()

---

# Page: Internal Architecture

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

# Page: Dynamic Command Generation

# Dynamic Command Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)

</details>



This page documents how `gws` constructs its entire command surface at runtime from Google API Discovery Documents. It covers the four modules that collaborate to produce a fully-formed `clap::Command` tree for any registered service: `crates/google-workspace/src/services.rs`, `crates/google-workspace/src/discovery.rs`, `crates/google-workspace-cli/src/commands.rs`, and the two-phase parsing logic in `crates/google-workspace-cli/src/main.rs`.

For information on how the resulting command tree is *executed* after parsing, see [Request Execution and HTTP Client](4.2). For how the same `build_cli` output is used to generate skill documentation, see [Skill Generation](5.1).

---

## Overview

`gws` does not use pre-generated Rust API client crates. Instead, it fetches the Google Discovery Service JSON schema at invocation time and builds a `clap` command tree from scratch [README.md:19-19](). This means every resource, sub-resource, and method available in the Discovery Document automatically becomes a CLI subcommand — with no code changes required when the upstream API evolves [AGENTS.md:7-9]().

The process runs in two sequential phases on every invocation:

1.  **Phase 1 — Schema resolution**: Read `argv[1]` as a service alias, resolve it to a `(api_name, version)` pair, fetch the Discovery Document (from network or cache), and build the `clap::Command` tree [crates/google-workspace-cli/src/main.rs:142-159]().
2.  **Phase 2 — Re-parse and dispatch**: Re-parse the full `argv` against the dynamic tree, walk the resulting `ArgMatches` to identify the target `RestMethod`, authenticate, and execute [crates/google-workspace-cli/src/main.rs:161-175]().

---

## Module Responsibilities

| Module | Key Exports | Role |
| :--- | :--- | :--- |
| `crates/google-workspace/src/services.rs` | `SERVICES`, `resolve_service()` | Maps user-facing aliases to `(api_name, version)` [crates/google-workspace/src/services.rs:26-129]() |
| `crates/google-workspace/src/discovery.rs` | `fetch_discovery_document()`, `RestDescription` | Fetches and deserializes Discovery JSON; caches on disk [crates/google-workspace/src/discovery.rs:187-212]() |
| `crates/google-workspace-cli/src/commands.rs` | `build_cli()` | Recursively constructs a `clap::Command` tree from a `RestDescription` [crates/google-workspace-cli/src/commands.rs:20-71]() |
| `crates/google-workspace-cli/src/main.rs` | `run()`, `parse_service_and_version()` | Orchestrates both phases; handles special-case commands [crates/google-workspace-cli/src/main.rs:62-204]() |

Sources: [AGENTS.md:54-77](), [crates/google-workspace-cli/src/main.rs:62-204]()

---

## Phase 1: Service Resolution

### Alias Resolution (`crates/google-workspace/src/services.rs`)

`crates/google-workspace/src/services.rs` defines a static array `SERVICES` of `ServiceEntry` structs [crates/google-workspace/src/services.rs:26-129](). Each entry carries:
*   `aliases` — one or more CLI-facing names (e.g., `["drive"]`, `["gmail"]`)
*   `api_name` — the canonical Google API name used in the Discovery URL (e.g., `"drive"`, `"gmail"`)
*   `version` — the default API version (e.g., `"v3"`, `"v4"`)
*   `description` — a short human-readable description

`resolve_service(alias)` scans `SERVICES` looking for a matching alias and returns `(api_name, version)` [crates/google-workspace/src/services.rs:132-147]().

**Version override** is supported via the `--api-version <VER>` flag, which is extracted during the initial scan of `argv` in `crates/google-workspace-cli/src/main.rs` [crates/google-workspace-cli/src/main.rs:82-88]().

Sources: [crates/google-workspace/src/services.rs:26-147](), [crates/google-workspace-cli/src/main.rs:73-94]()

---

### Discovery Document Fetch (`crates/google-workspace/src/discovery.rs`)

`fetch_discovery_document(api_name, version)` downloads and deserializes a `RestDescription` from the Google Discovery Service. Responses are cached on disk (24hr TTL) to avoid redundant network calls [crates/google-workspace/src/discovery.rs:187-212]().

The core data structures returned are:

**`RestDescription`** — top-level API descriptor [crates/google-workspace/src/discovery.rs:27-45]()
*   `name: String`
*   `base_url: Option<String>`
*   `resources: HashMap<String, RestResource>`
*   `schemas: HashMap<String, JsonSchema>`

**`RestResource`** — a named group of methods (e.g., `files`, `messages`) [crates/google-workspace/src/discovery.rs:63-69]()
*   `methods: HashMap<String, RestMethod>`
*   `resources: HashMap<String, RestResource>` (sub-resources, arbitrarily nested)

**`RestMethod`** — a single API operation [crates/google-workspace/src/discovery.rs:72-93]()
*   `http_method: String`
*   `path: String`
*   `parameters: HashMap<String, MethodParameter>`
*   `request: Option<SchemaRef>`
*   `supports_media_upload: bool`

The `workflow` service is a synthetic exception: it has no Discovery Document and uses a hardcoded `RestDescription` [crates/google-workspace-cli/src/main.rs:145-150]().

Sources: [crates/google-workspace/src/discovery.rs:27-212](), [crates/google-workspace-cli/src/main.rs:145-156]()

---

### Command Tree Construction (`crates/google-workspace-cli/src/commands.rs`)

`build_cli(doc: &RestDescription) -> Command` translates the `RestDescription` into a tree of `clap::Command` nodes [crates/google-workspace-cli/src/commands.rs:20-71]().

**Command generation diagram:**

```mermaid
flowchart TD
    A["build_cli(doc: &RestDescription)"]
    A --> B["root clap::Command\n(named 'gws')"]
    B --> C["for each resource in\ndoc.resources"]
    C --> D["build_resource_command(name, resource)"]
    D --> E["leaf clap::Command\n(method name)\nwith --params, --json,\n--upload, --output,\n--page-all flags"]
    D --> F["nested clap::Command\n(sub-resource name)"]
    F --> G["recursive call to\nbuild_resource_command"]
    B --> H["helper::inject_commands()\n(SheetsHelper, DriveHelper, etc.)"]
```

Sources: [crates/google-workspace-cli/src/commands.rs:20-182](), [crates/google-workspace-cli/src/main.rs:159-159]()

The root command is given global flags like `--sanitize`, `--dry-run`, and `--format` [crates/google-workspace-cli/src/commands.rs:29-49](). Each `RestResource` becomes a subcommand; each `RestMethod` within it becomes a leaf subcommand [crates/google-workspace-cli/src/commands.rs:75-182]().

The helper system also participates here: registered `Helper` implementations inject their `+prefixed` commands (e.g., `+append`) at the top level via `inject_commands()` [crates/google-workspace-cli/src/commands.rs:52-55]().

---

## Phase 2: Argument Parsing and Method Resolution

### Filtering argv (`crates/google-workspace-cli/src/main.rs`)

Before the re-parse, `gws` identifies the service name (the first non-flag argument) and filters `argv` [crates/google-workspace-cli/src/main.rs:74-100]().

-   Drops `argv[0]` and the service name, as the dynamic root command represents the service.
-   Strips `--api-version` and its value [crates/google-workspace-cli/src/main.rs:162-164]().
-   Prepends `"gws"` as a synthetic `argv[0]` for `clap`.

The cleaned args are then parsed with `cli.try_get_matches_from(&sub_args)` [crates/google-workspace-cli/src/main.rs:166-175]().

Sources: [crates/google-workspace-cli/src/main.rs:74-100](), [crates/google-workspace-cli/src/main.rs:161-175]()

---

## Full Two-Phase Flow

**Two-phase invocation sequence:**

```mermaid
sequenceDiagram
    actor User
    participant Main as "main::run()"
    participant SVC as "services::resolve_service()"
    participant DISC as "discovery::fetch_discovery_document()"
    participant BUILD as "commands::build_cli()"
    participant CLAP as "clap::Command"

    User->>Main: gws drive files list --params '{"pageSize":5}'
    Note over Main: Phase 1: Schema Resolution
    Main->>SVC: resolve_service("drive")
    SVC-->>Main: ("drive", "v3")
    Main->>DISC: fetch_discovery_document("drive", "v3")
    DISC-->>Main: RestDescription
    Main->>BUILD: build_cli(&RestDescription)
    BUILD-->>Main: clap::Command tree
    Note over Main: Phase 2: Re-parse & Dispatch
    Main->>CLAP: try_get_matches_from(filtered_argv)
    CLAP-->>Main: ArgMatches
    Note over Main: Execute Method (executor.rs)
```

Sources: [crates/google-workspace-cli/src/main.rs:62-204](), [crates/google-workspace/src/services.rs:132-147](), [crates/google-workspace/src/discovery.rs:187-212](), [crates/google-workspace-cli/src/commands.rs:20-71]()

---

## Special Commands Bypassing the Two-Phase Flow

Several top-level commands are dispatched before Phase 1 runs. These do not require building the full dynamic tree:

| argv[1] | Handler | Purpose |
| :--- | :--- | :--- |
| `schema` | `schema::handle_schema_command()` | Introspect API method schemas [crates/google-workspace-cli/src/main.rs:115-127]() |
| `generate-skills` | `generate_skills::handle_generate_skills()` | Build skill documentation [crates/google-workspace-cli/src/main.rs:130-133]() |
| `auth` | `auth_commands::handle_auth_command()` | Manage credentials [crates/google-workspace-cli/src/main.rs:136-139]() |
| `--version` | inline | Print version and exit [crates/google-workspace-cli/src/main.rs:108-112]() |

Sources: [crates/google-workspace-cli/src/main.rs:102-139]()

---

## Data Model: Discovery to clap Mapping

**Mapping from Discovery JSON to Code Entities:**

```mermaid
flowchart LR
    subgraph "Discovery Document (discovery.rs)"
        RD["RestDescription"]
        RR["RestResource"]
        RM["RestMethod"]
        MP["MethodParameter"]
    end

    subgraph "CLI Command Tree (commands.rs)"
        ROOT["root Command ('gws')"]
        RCMD["resource Command"]
        MCMD["method Command"]
        PARG["Arg ('--params')"]
    end

    RD -->|"build_cli()"| ROOT
    RD --"resources"--> RR
    RR -->|"build_resource_command()"| RCMD
    RR --"methods"--> RM
    RM -->|"subcommand()"| MCMD
    RM --"parameters"--> MP
    MCMD --"arg()"--> PARG
```

Sources: [crates/google-workspace/src/discovery.rs:27-93](), [crates/google-workspace-cli/src/commands.rs:20-164]()

---

## Error Handling

Errors in the two-phase flow are converted to `GwsError` variants and emitted as structured JSON via `print_error_json()` [crates/google-workspace-cli/src/main.rs:56-59]().

| Failure point | `GwsError` variant | Example |
| :--- | :--- | :--- |
| Unknown service alias | `GwsError::Validation` | `"Unknown service 'foo'"` [crates/google-workspace/src/services.rs:142-146]() |
| Discovery fetch failure | `GwsError::Discovery` | Network timeout or 404 [crates/google-workspace-cli/src/main.rs:155-155]() |
| clap parse error | `GwsError::Validation` | Missing required subcommand [crates/google-workspace-cli/src/main.rs:174-174]() |

`clap` errors of kind `DisplayHelp` or `DisplayVersion` are printed to stdout and the process exits cleanly (not an error path) [crates/google-workspace-cli/src/main.rs:168-173]().

Sources: [crates/google-workspace-cli/src/main.rs:46-59](), [crates/google-workspace-cli/src/main.rs:166-175](), [crates/google-workspace/src/services.rs:142-146]()

---

# Page: Request Execution and HTTP Client

# Request Execution and HTTP Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/google-workspace-cli/src/auth_commands.rs](crates/google-workspace-cli/src/auth_commands.rs)
- [crates/google-workspace/src/client.rs](crates/google-workspace/src/client.rs)
- [skills/gws-drive/SKILL.md](skills/gws-drive/SKILL.md)

</details>



This page documents the request execution pipeline in `crates/google-workspace-cli/src/executor.rs` and the HTTP client layer in `crates/google-workspace/src/client.rs`. Together these modules bridge the parsed CLI command to an authenticated HTTPS request and handle all response processing, including JSON output, binary file streaming, pagination, schema validation, and error classification.

For how commands are parsed and the `RestMethod` struct is produced from a Discovery Document, see [4.1](). For output formatting applied to the final JSON values, see [4.4](). For the Model Armor sanitization feature (`--sanitize`), see [2.5]().

---

## Overview

Every `gws` invocation that reaches an API (i.e., not a helper command or a dry-run early exit) flows through `execute_method` in `crates/google-workspace-cli/src/executor.rs`. The function orchestrates validation, URL construction, authentication attachment, HTTP dispatch, response routing, and pagination.

**Request execution pipeline diagram:**

```mermaid
flowchart TD
    E["execute_method()"] --> PV["parse_and_validate_inputs()"]
    PV --> BU["build_url()"]
    PV --> VS["validate_body_against_schema()"]
    E --> DR{"dry_run?"}
    DR -- "yes" --> DRO["print dry_run JSON, return"]
    DR -- "no" --> LOOP["pagination loop"]
    LOOP --> BC["client::build_client()"]
    LOOP --> BHR["build_http_request()"]
    BHR --> MUP{"is_upload?"}
    MUP -- "yes" --> BMB["build_multipart_body()"]
    MUP -- "no" --> BODY["attach JSON body"]
    BHR --> SEND["send_with_retry()"]
    SEND --> STATUS{"HTTP status"}
    STATUS -- "error" --> HER["handle_error_response()"]
    STATUS -- "success, JSON" --> HJR["handle_json_response()"]
    STATUS -- "success, binary" --> HBR["handle_binary_response()"]
    HJR --> NEXT{"nextPageToken?"}
    NEXT -- "yes, page_all" --> LOOP
    NEXT -- "no" --> DONE["return Ok(...)"]
    HBR --> DONE
```

Sources: [crates/google-workspace-cli/src/executor.rs:354-473](), [crates/google-workspace/src/client.rs:45-62]()

---

## `crates/google-workspace/src/client.rs` — HTTP Client Construction

### `build_client`

[crates/google-workspace/src/client.rs:45-47]()

`build_client` constructs a `reqwest::Client` with a fixed default header via `build_client_inner`:

| Header | Value format |
|---|---|
| `x-goog-api-client` | `gl-rust/<pkg-name>-<pkg-version>` |

The header value is assembled at compile time using `env!("CARGO_PKG_NAME")` and `env!("CARGO_PKG_VERSION")`. This identifies the client to Google's APIs for quota and telemetry purposes [crates/google-workspace/src/client.rs:27-43]().

### `send_with_retry`

[crates/google-workspace/src/client.rs:67-101]()

`send_with_retry` wraps a request builder factory and retries automatically on HTTP 429 (Too Many Requests) responses and transient network errors (timeouts or connection failures). It respects the `Retry-After` header and falls back to exponential backoff.

| Attempt | Wait before retry |
|---|---|
| 0 → 1 | `Retry-After` header value, or 1 s (2^0) |
| 1 → 2 | `Retry-After` header value, or 2 s (2^1) |
| 2 → 3 | `Retry-After` header value, or 4 s (2^2) |
| 3 (final) | no wait, return response as-is |

The constant `MAX_RETRIES` is set to `3` [crates/google-workspace/src/client.rs:21](). The backoff base is `2u64.saturating_pow(attempt)` [crates/google-workspace/src/client.rs:109](). The delay is capped at `MAX_RETRY_DELAY_SECS` (60 seconds) [crates/google-workspace/src/client.rs:24-110]().

Sources: [crates/google-workspace/src/client.rs:15-111]()

---

## `crates/google-workspace-cli/src/executor.rs` — Request Execution

### Key Types

The executor uses several structures to manage the state of a request and its pagination.

| Type | Role |
|---|---|
| `AuthMethod` | Tracks if `OAuth` or `None` (no auth) is used [crates/google-workspace-cli/src/executor.rs:35-41](). |
| `UploadSource` | Mutually exclusive source for media: `File` on disk or in-memory `Bytes` [crates/google-workspace-cli/src/executor.rs:49-61](). |
| `PaginationConfig` | Configuration for `page_all`, `page_limit`, and `page_delay_ms` [crates/google-workspace-cli/src/executor.rs:64-72](). |
| `ExecutionInput` | Validated parameters, body, URL, and upload flags [crates/google-workspace-cli/src/executor.rs:86-92](). |

**Type diagram:**

```mermaid
classDiagram
    class AuthMethod {
        <<enum>>
        OAuth
        None
    }
    class PaginationConfig {
        +bool page_all
        +u32 page_limit
        +u64 page_delay_ms
        default() PaginationConfig
    }
    class ExecutionInput {
        -Map params
        -Option~Value~ body
        -String full_url
        -Vec~String, String~ query_params
        -bool is_upload
    }
    class GwsError {
        <<enum>>
        Auth(String)
        Validation(String)
        Api ~code reason enable_url~
        Other(anyhow)
    }
    execute_method ..> AuthMethod
    execute_method ..> PaginationConfig
    execute_method ..> ExecutionInput
    parse_and_validate_inputs ..> ExecutionInput
    handle_error_response ..> GwsError
```

Sources: [crates/google-workspace-cli/src/executor.rs:35-92](), [crates/google-workspace/src/error.rs:1-50]()

---

### `execute_method` — Main Entry Point

[crates/google-workspace-cli/src/executor.rs:354-473]()

This is the central dispatcher for all API calls. It handles the lifecycle from input validation to the final formatted output.

**Signature:**
```rust
pub async fn execute_method(
    doc: &RestDescription,
    method: &RestMethod,
    params_json: Option<&str>,
    body_json: Option<&str>,
    token: Option<&str>,
    auth_method: AuthMethod,
    output_path: Option<&str>,
    upload_path: Option<&str>,
    dry_run: bool,
    pagination: &PaginationConfig,
    sanitize_template: Option<&str>,
    sanitize_mode: &SanitizeMode,
    output_format: &OutputFormat,
    capture_output: bool,
) -> Result<Option<Value>, GwsError>
```

**Dry-run behavior:** when `dry_run` is `true`, `execute_method` returns a JSON object containing `url`, `method`, `query_params`, `body`, and `is_multipart_upload` without making any network call [crates/google-workspace-cli/src/executor.rs:372-389]().

**`capture_output` mode:** when `true`, output is collected into `captured_values` rather than printed. If a single page is captured, the raw `Value` is returned; multiple pages yield a `Value::Array` [crates/google-workspace-cli/src/executor.rs:464-472]().

---

### `parse_and_validate_inputs`

[crates/google-workspace-cli/src/executor.rs:95-157]()

Parses the raw `--params` and `--json` strings and validates them against the Discovery Document.

1. **Params:** Deserializes `params_json` into `Map<String, Value>` [crates/google-workspace-cli/src/executor.rs:102-107]().
2. **Body:** Deserializes `body_json`. If `method.request` specifies a `$ref`, calls `validate_body_against_schema` [crates/google-workspace-cli/src/executor.rs:109-122]().
3. **Required Parameters:** Checks that all required path and general parameters are present in `params` [crates/google-workspace-cli/src/executor.rs:124-145]().
4. **URL Construction:** Calls `build_url` to produce the full URL and query parameters [crates/google-workspace-cli/src/executor.rs:147]().

---

### `build_url`

[crates/google-workspace-cli/src/executor.rs:475-536]()

Constructs the target URL from the `RestDescription` base and the method's path template.

- **Base URL:** Uses `doc.base_url` if present; otherwise concatenates `doc.root_url + doc.service_path` [crates/google-workspace-cli/src/executor.rs:482-489]().
- **Path template:** Prefers `method.flat_path` over `method.path` [crates/google-workspace-cli/src/executor.rs:491]().
- **Parameter substitution:** Replaces `{key}` and `{+key}` placeholders with values from `params`. Remaining params become query string entries [crates/google-workspace-cli/src/executor.rs:495-523]().
- **Upload URL:** When `is_media_upload` is true, uses the `simple` upload path from the Discovery Document [crates/google-workspace-cli/src/executor.rs:526-531]().

```mermaid
flowchart LR
    A["doc.base_url or\n(root_url + service_path)"] --> B["base_url"]
    C["method.flat_path or\nmethod.path"] --> D["path_template"]
    B --> E["concat base + path"]
    D --> F["substitute {key} placeholders\nfrom params"]
    F --> G["remaining params → query_params map"]
    E --> H["full_url"]
    G --> H
    I["upload=true\n→ media_upload.protocols.simple.path"] --> H
```

Sources: [crates/google-workspace-cli/src/executor.rs:475-536]()

---

### `build_http_request`

[crates/google-workspace-cli/src/executor.rs:161-201]()

Assembles a `reqwest::RequestBuilder` given the validated inputs and pagination state.

- **Auth:** If `auth_method == OAuth`, calls `.bearer_auth(token)` [crates/google-workspace-cli/src/executor.rs:184-188]().
- **Quota Project:** Sets the `x-goog-user-project` header if a project ID is available from ADC or config [crates/google-workspace-cli/src/executor.rs:191-193]().
- **Pagination:** Appends `pageToken` to query params if provided [crates/google-workspace-cli/src/executor.rs:196-198]().
- **Body/Upload:** On the first page (`pages_fetched == 0`), it attaches the JSON body or builds a multipart upload body if `is_upload` is true [crates/google-workspace-cli/src/executor.rs:203-248]().

Sources: [crates/google-workspace-cli/src/executor.rs:161-248]()

---

### `build_multipart_body`

[crates/google-workspace-cli/src/executor.rs:624-659]()

Builds a `multipart/related` body compatible with Google's simple upload protocol.

- **Boundary:** Uses a random `u64` to generate a boundary string `gws_boundary_<hex>` [crates/google-workspace-cli/src/executor.rs:630]().
- **Metadata:** The first part is the JSON metadata [crates/google-workspace-cli/src/executor.rs:634-640]().
- **Media:** The second part is the raw file bytes, with a `Content-Type` inferred from metadata or defaulting to `application/octet-stream` [crates/google-workspace-cli/src/executor.rs:642-648]().

Sources: [crates/google-workspace-cli/src/executor.rs:624-659]()

---

### `handle_json_response`

[crates/google-workspace-cli/src/executor.rs:251-341]()

Processes a successful JSON response body.

1. **Sanitization:** If `sanitize_template` is provided, runs content through Model Armor [crates/google-workspace-cli/src/executor.rs:271-308]().
2. **Output:** Formats the JSON for the terminal (table, CSV, etc.) or captures it if requested [crates/google-workspace-cli/src/executor.rs:310-323]().
3. **Pagination Logic:** If `page_all` is enabled and `nextPageToken` is present, it updates the loop state to fetch the next page after a `page_delay_ms` sleep [crates/google-workspace-cli/src/executor.rs:325-340]().

Sources: [crates/google-workspace-cli/src/executor.rs:251-341]()

---

### `handle_binary_response`

[crates/google-workspace-cli/src/executor.rs:344-389]()

Streams a non-JSON response body to disk.

- **Path Resolution:** Uses `output_path` or generates a filename based on the `Content-Type` header using `mime_to_extension` [crates/google-workspace-cli/src/executor.rs:353-366]().
- **Streaming:** Streams chunks from the response to a file using `tokio::fs::File` [crates/google-workspace-cli/src/executor.rs:374-383]().
- **MIME Mapping:** Maps Google-specific MIME types (like `application/vnd.google-apps.spreadsheet`) to standard extensions like `.xlsx` [crates/google-workspace-cli/src/executor.rs:870-902]().

Sources: [crates/google-workspace-cli/src/executor.rs:344-389](), [crates/google-workspace-cli/src/executor.rs:870-902]()

---

### `handle_error_response`

[crates/google-workspace-cli/src/executor.rs:607-667]()

Converts an HTTP error response into a typed `GwsError`.

- **Auth Hint:** If a 401/403 occurs without auth, it suggests running `gws auth login` [crates/google-workspace-cli/src/executor.rs:617-623]().
- **Structured Errors:** Parses Google's standard error JSON to extract `code`, `message`, and `reason` [crates/google-workspace-cli/src/executor.rs:632-648]().
- **Enable URL Extraction:** If the error is `accessNotConfigured`, it attempts to extract a GCP console link from the message via `extract_enable_url` [crates/google-workspace-cli/src/executor.rs:649-657]().

Sources: [crates/google-workspace-cli/src/executor.rs:607-667](), [crates/google-workspace-cli/src/executor.rs:593-605]()

---

### Schema Validation

[crates/google-workspace-cli/src/executor.rs:710-855]()

`validate_body_against_schema` performs deep recursive validation of the request body against the Discovery Document's schema definitions.

- **Required Fields:** Ensures all mandatory properties are present [crates/google-workspace-cli/src/executor.rs:743-751]().
- **Type Checking:** Validates that values match the expected Discovery type (`string`, `integer`, `boolean`, etc.) [crates/google-workspace-cli/src/executor.rs:782-824]().
- **Recursive Refs:** Resolves `$ref` pointers to other schemas within the same Discovery Document [crates/google-workspace-cli/src/executor.rs:773-780]().

Sources: [crates/google-workspace-cli/src/executor.rs:710-855]()

---

## Full Execution Sequence

**Sequence diagram for a paginated list call:**

```mermaid
sequenceDiagram
    participant main as "crates/google-workspace-cli/src/main.rs"
    participant exec as "executor::execute_method"
    participant pvi as "parse_and_validate_inputs"
    participant client as "client::build_client"
    participant retry as "client::send_with_retry"
    participant Google as "Google Workspace API"
    participant fmt as "formatter::format_value_paginated"

    main->>exec: "execute_method(doc, method, params, ...)"
    exec->>pvi: "validate params + body, build URL"
    pvi-->>exec: "ExecutionInput { full_url, query_params, body }"

    loop "pagination loop (page_all=true)"
        exec->>client: "build_client()"
        client-->>exec: "reqwest::Client"
        exec->>retry: "send_with_retry(request_builder_factory)"
        retry->>Google: "request.send()"
        Google-->>retry: "HTTP 200 + JSON body"
        retry-->>exec: "Response"
        exec->>fmt: "format_value_paginated(json_val, format, is_first_page)"
        fmt-->>exec: "printed to stdout"
        exec->>exec: "check nextPageToken"
        alt "token present and pages_fetched < page_limit"
            exec->>exec: "sleep(page_delay_ms), set page_token"
        else "no token"
            exec->>exec: "break"
        end
    end

    exec-->>main: "Ok(None)"
```

Sources: [crates/google-workspace-cli/src/executor.rs:391-462](), [crates/google-workspace/src/client.rs:67-101]()

---

# Page: Credential and Token Management

# Credential and Token Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/google-workspace-cli/src/auth.rs](crates/google-workspace-cli/src/auth.rs)
- [crates/google-workspace-cli/src/credential_store.rs](crates/google-workspace-cli/src/credential_store.rs)
- [docs/skills.md](docs/skills.md)
- [skills/gws-script-push/SKILL.md](skills/gws-script-push/SKILL.md)
- [skills/gws-script/SKILL.md](skills/gws-script/SKILL.md)

</details>



This page covers the internal implementation of authentication credential storage, encryption, and lifecycle management across four source modules: `src/oauth_config.rs`, `src/credential_store.rs`, `src/token_storage.rs`, and `src/auth_commands.rs`. It also documents `src/fs_util.rs`, which provides the atomic write primitives used throughout.

For a user-facing description of how to authenticate (running `gws auth login`, placing `client_secret.json`, using service accounts or environment variables), see [Authentication (2.2)]().

---

## Module Overview

The credential system is split into four focused modules with clear responsibilities:

| Module | Responsibility |
|---|---|
| `src/oauth_config.rs` | Serialize/deserialize `client_secret.json` (Google Cloud Console format) |
| `src/credential_store.rs` | AES-256-GCM encrypt/decrypt; OS keyring key management; atomic file writes |
| `src/token_storage.rs` | `EncryptedTokenStorage`: bridge between `yup-oauth2` token lifecycle and encrypted disk storage |
| `src/auth_commands.rs` | `gws auth` subcommand dispatch; OAuth flow orchestration; scope selection |
| `src/fs_util.rs` | `atomic_write` / `atomic_write_async` used by credential_store and token_storage |

**Module dependency diagram: `gws auth` subsystem**

```mermaid
graph TD
    auth_commands["src/auth_commands.rs\n(handle_auth_command)"]
    oauth_config["src/oauth_config.rs\n(InstalledConfig, ClientSecretFile)"]
    credential_store["src/credential_store.rs\n(encrypt, decrypt, save_encrypted)"]
    token_storage["src/token_storage.rs\n(EncryptedTokenStorage)"]
    fs_util["src/fs_util.rs\n(atomic_write, atomic_write_async)"]
    yup_oauth2["yup-oauth2\n(AuthorizedUserAuthenticator, TokenStorage)"]
    keyring["OS Keyring\n(keyring crate)"]

    auth_commands --> oauth_config
    auth_commands --> credential_store
    auth_commands --> token_storage
    token_storage --> credential_store
    credential_store --> fs_util
    token_storage --> fs_util
    credential_store --> keyring
    token_storage --> yup_oauth2
    auth_commands --> yup_oauth2
```

Sources: [crates/google-workspace-cli/src/auth_commands.rs:132-169](), [crates/google-workspace-cli/src/credential_store.rs:19-25](), [crates/google-workspace-cli/src/token_storage.rs:25-29](), [crates/google-workspace-cli/src/oauth_config.rs:35-53](), [crates/google-workspace-cli/src/fs_util.rs:20-42]()

---

## Configuration Directory

All credential files live under a single config directory resolved by `config_dir()` in `src/auth_commands.rs`:

- Default: `~/.config/gws/` on all platforms for consistency [crates/google-workspace-cli/src/auth_commands.rs:99-103]().
- Override: `GOOGLE_WORKSPACE_CLI_CONFIG_DIR` environment variable [crates/google-workspace-cli/src/auth_commands.rs:95-97]().
- Legacy: Falls back to OS-specific paths (e.g., `~/Library/Application Support/gws`) if they already exist [crates/google-workspace-cli/src/auth_commands.rs:110-115]().

| File | Purpose |
|---|---|
| `client_secret.json` | OAuth client ID and secret (Google Cloud Console format) |
| `credentials.enc` | Encrypted `authorized_user` JSON (access + refresh token) |
| `.encryption_key` | Base64-encoded 32-byte AES key (file fallback if OS keyring unavailable) |
| `token_cache.json` | Encrypted cache for individual access tokens [crates/google-workspace-cli/src/auth_commands.rs:127-129]() |

---

## OAuth Client Configuration (`src/oauth_config.rs`)

This module handles the Google Cloud Console "installed application" JSON file format.

### Data Structures

```
ClientSecretFile
└── installed: InstalledConfig
    ├── client_id: String
    ├── client_secret: String
    ├── project_id: String
    ├── auth_uri: String
    ├── token_uri: String
    ├── auth_provider_x509_cert_url: String
    └── redirect_uris: Vec<String>
```

`InstalledConfig` [crates/google-workspace-cli/src/oauth_config.rs:37-47]() is the flattened view that callers use; `ClientSecretFile` [crates/google-workspace-cli/src/oauth_config.rs:51-53]() wraps it in an `installed` key to match the exact JSON format produced by the Google Cloud Console.

### Key Functions

| Function | Behavior |
|---|---|
| `client_config_path()` | Returns `{config_dir}/client_secret.json` [crates/google-workspace-cli/src/oauth_config.rs:56-58]() |
| `save_client_config(...)` | Serializes to `ClientSecretFile`, writes atomically via `fs_util::atomic_write` [crates/google-workspace-cli/src/oauth_config.rs:61-88]() |
| `load_client_config()` | Reads and deserializes `client_secret.json`, returns `InstalledConfig` [crates/google-workspace-cli/src/oauth_config.rs:91-98]() |

Sources: [crates/google-workspace-cli/src/oauth_config.rs:35-98]()

---

## Credential Store and Encryption (`src/credential_store.rs`)

This module owns the encryption key lifecycle and the encrypted credential file.

### Encryption Scheme

Credentials are encrypted with **AES-256-GCM** using the `aes_gcm` crate. The on-disk format is:

```
[ nonce (12 bytes) ][ ciphertext + authentication tag ]
```

The `encrypt()` function generates a fresh random nonce per call [crates/google-workspace-cli/src/credential_store.rs:242-250](). The `decrypt()` function reads the first 12 bytes as the nonce and decrypts the remainder [crates/google-workspace-cli/src/credential_store.rs:253-264]().

### Encryption Key Management (`resolve_key`)

The 32-byte AES key is resolved through a priority chain implemented in `resolve_key()`. The backend is controlled by `GOOGLE_WORKSPACE_CLI_KEYRING_BACKEND` (`"keyring"` or `"file"`) [crates/google-workspace-cli/src/credential_store.rs:154-184]().

**Key resolution flowchart**

```mermaid
flowchart TD
    A["resolve_key() called"]
    B{"Backend == Keyring?"}
    C["Try OS Keyring\n(KeyringProvider::get_password)"]
    D{"Key found?"}
    E["Return Key"]
    F["Try .encryption_key file\n(read_key_file)"]
    G{"File found?"}
    H["Return Key +\nRepopulate Keyring"]
    I["Generate random key\n(generate_random_key)"]
    J["Save to Keyring + File\n(atomic_write)"]
    K["Try .encryption_key file ONLY"]

    A --> B
    B -- yes --> C
    C --> D
    D -- yes --> E
    D -- no --> F
    F --> G
    G -- yes --> H
    G -- no --> I
    I --> J
    B -- no --> K
    K --> G
```

Sources: [crates/google-workspace-cli/src/credential_store.rs:186-240]()

On Unix, both the `.encryption_key` file and its parent directory are created with restrictive permissions (`0o600` / `0o700`) [crates/google-workspace-cli/src/credential_store.rs:28-44]().

### Public API

| Function | Description |
|---|---|
| `encrypted_credentials_path()` | `{config_dir}/credentials.enc` [crates/google-workspace-cli/src/credential_store.rs:267-269]() |
| `save_encrypted(json)` | Encrypts and atomically writes credentials JSON [crates/google-workspace-cli/src/credential_store.rs:285-290]() |
| `load_encrypted()` | Reads and decrypts credentials from default path [crates/google-workspace-cli/src/credential_store.rs:272-274]() |
| `encrypt(plaintext)` | Low-level: returns `nonce ++ ciphertext` [crates/google-workspace-cli/src/credential_store.rs:242-250]() |
| `decrypt(data)` | Low-level: decrypts `nonce ++ ciphertext` [crates/google-workspace-cli/src/credential_store.rs:253-264]() |

Sources: [crates/google-workspace-cli/src/credential_store.rs:242-290]()

---

## Token Storage (`src/token_storage.rs`)

`EncryptedTokenStorage` implements the `yup_oauth2::storage::TokenStorage` trait so that `yup-oauth2`'s `AuthorizedUserAuthenticator` stores and retrieves OAuth tokens in encrypted form rather than plaintext [crates/google-workspace-cli/src/token_storage.rs:25-29]().

### Structure

```
EncryptedTokenStorage
├── file_path: PathBuf          -- path to the encrypted token cache file
└── cache: Arc<Mutex<Option<HashMap<String, TokenInfo>>>>
                                -- in-memory cache; None until first get/set
```

The in-memory cache is initialized lazily. Cache keys are constructed from the sorted, deduplicated, space-joined scope list via `cache_key(scopes: &[&str])` [crates/google-workspace-cli/src/token_storage.rs:99-105]().

### `TokenStorage` Implementation

| Method | Behavior |
|---|---|
| `set(scopes, token)` | Initializes cache; inserts token under scope key; serializes entire map to JSON, encrypts, atomically writes via `fs_util::atomic_write_async` [crates/google-workspace-cli/src/token_storage.rs:110-126]() |
| `get(scopes)` | Initializes cache; looks up scope key; returns `Option<TokenInfo>` [crates/google-workspace-cli/src/token_storage.rs:128-144]() |

Sources: [crates/google-workspace-cli/src/token_storage.rs:108-144]()

---

## Auth Command Handlers (`src/auth_commands.rs`)

This module provides `handle_auth_command(args: &[String])`, dispatched from `src/main.rs`.

### Subcommand Dispatch

| Subcommand | Handler | Summary |
|---|---|---|
| `login` | `run_login` | Runs OAuth browser flow, saves encrypted credentials [crates/google-workspace-cli/src/auth_commands.rs:174-176]() |
| `setup` | `crate::setup::run_setup` | Interactive GCP project + OAuth client setup [crates/google-workspace-cli/src/auth_commands.rs:159]() |
| `status` | `handle_status` | Prints credential state, masked client ID, live token validity [crates/google-workspace-cli/src/auth_commands.rs:159]() |
| `export` | `handle_export` | Prints decrypted credentials (masked by default) [crates/google-workspace-cli/src/auth_commands.rs:160-163]() |
| `logout` | `handle_logout` | Removes `credentials.enc`, `client_secret.json`, `token_cache.json` [crates/google-workspace-cli/src/auth_commands.rs:164]() |

Sources: [crates/google-workspace-cli/src/auth_commands.rs:132-169]()

### Scope Sets

Three scope-set constants are defined:

| Constant | Contents |
|---|---|
| `MINIMAL_SCOPES` | drive, spreadsheets, gmail.modify, calendar, documents, presentations, tasks [crates/google-workspace-cli/src/auth_commands.rs:46-54]() |
| `READONLY_SCOPES` | `.readonly` variants of MINIMAL_SCOPES [crates/google-workspace-cli/src/auth_commands.rs:84-92]() |
| `FULL_SCOPES` | MINIMAL_SCOPES + pubsub + cloud-platform [crates/google-workspace-cli/src/auth_commands.rs:71-81]() |

Sources: [crates/google-workspace-cli/src/auth_commands.rs:46-92]()

---

## Atomic File Writes (`src/fs_util.rs`)

Both `credential_store.rs` and `token_storage.rs` use `fs_util` to prevent corrupt partial-write states.

| Function | Signature | Use |
|---|---|---|
| `atomic_write` | `(path: &Path, data: &[u8])` | Sync; uses `tempfile::NamedTempFile` and `persist()` [crates/google-workspace-cli/src/fs_util.rs:30-42]() |
| `atomic_write_async` | `(path: &Path, data: &[u8])` | Async; uses `create_new(true)` (O_EXCL) and `rename()` [crates/google-workspace-cli/src/fs_util.rs:48-107]() |

Sources: [crates/google-workspace-cli/src/fs_util.rs:15-107]()

---

## Environment Variables Reference

| Variable | Effect |
|---|---|
| `GOOGLE_WORKSPACE_CLI_CONFIG_DIR` | Overrides the config directory [crates/google-workspace-cli/src/auth_commands.rs:95]() |
| `GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE` | Overrides the plaintext credentials path [crates/google-workspace-cli/src/auth_commands.rs:121]() |
| `GOOGLE_WORKSPACE_CLI_KEYRING_BACKEND` | Controls key storage (`"keyring"` or `"file"`) [crates/google-workspace-cli/src/credential_store.rs:161]() |
| `GOOGLE_WORKSPACE_CLI_TOKEN` | Pre-obtained access token; bypasses all credential loading [crates/google-workspace-cli/src/auth.rs:206]() |
| `GOOGLE_WORKSPACE_PROJECT_ID` | Overrides the project ID for quota/billing [crates/google-workspace-cli/src/auth.rs:91]() |

Sources: [crates/google-workspace-cli/src/auth_commands.rs:95-125](), [crates/google-workspace-cli/src/credential_store.rs:161](), [crates/google-workspace-cli/src/auth.rs:91-206]()

---

# Page: Service Helpers

# Service Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/sheets-append-range.md](.changeset/sheets-append-range.md)
- [crates/google-workspace-cli/src/helpers/gmail/forward.rs](crates/google-workspace-cli/src/helpers/gmail/forward.rs)
- [crates/google-workspace-cli/src/helpers/gmail/mod.rs](crates/google-workspace-cli/src/helpers/gmail/mod.rs)
- [crates/google-workspace-cli/src/helpers/gmail/reply.rs](crates/google-workspace-cli/src/helpers/gmail/reply.rs)
- [crates/google-workspace-cli/src/helpers/gmail/send.rs](crates/google-workspace-cli/src/helpers/gmail/send.rs)
- [crates/google-workspace-cli/src/helpers/sheets.rs](crates/google-workspace-cli/src/helpers/sheets.rs)
- [crates/google-workspace/src/services.rs](crates/google-workspace/src/services.rs)
- [skills/gws-sheets-append/SKILL.md](skills/gws-sheets-append/SKILL.md)

</details>



## Purpose and Scope

Service helpers are ergonomic shortcut commands that sit on top of the generic Discovery-driven command surface. Rather than requiring users to manually craft `--params` and `--json` request bodies for common operations, each helper encapsulates the parameter construction behind purpose-built, named flags. Helpers are identified in the command tree by a `+` prefix (e.g., `+append`, `+send`, `+upload`).

This page documents the `Helper` trait interface, how helpers are registered and dispatched in `crates/google-workspace-cli/src/main.rs`, and the technical implementation of the Sheets, Docs, Drive, Chat, Gmail, Calendar, Events, Workflow, Model Armor, and Script helpers.

---

## The `Helper` Trait

Every service helper implements the `Helper` trait. The trait provides a standard interface for extending the CLI's command tree and handling execution before the generic method dispatcher takes over.

| Method | Signature | Responsibility |
|---|---|---|
| `inject_commands` | `(&self, cmd: Command, doc: &RestDescription) -> Command` | Adds `+`-prefixed subcommands to the `clap::Command` tree during the build phase. |
| `handle` | `(&self, doc, matches, sanitize_config) -> Pin<Box<dyn Future<Output = Result<bool, GwsError>>>>` | Inspects `ArgMatches` for a matching `+` subcommand; returns `Ok(true)` if consumed, `Ok(false)` to fall through. |

The `handle` method returns a boxed pinned future (`Pin<Box<dyn Future ...>>`). Because Rust trait methods cannot use `async fn` syntax for object-safe traits, implementations wrap their async blocks with `Box::pin(async move { ... })`.

Sources: [crates/google-workspace-cli/src/helpers/mod.rs:26-41](), [crates/google-workspace-cli/src/helpers/sheets.rs:26-31](), [crates/google-workspace-cli/src/helpers/sheets.rs:105-110]()

---

## Registration and Dispatch

### Command Injection
When `crates/google-workspace-cli/src/commands.rs` assembles the CLI tree, it iterates through known services and calls the corresponding helper's `inject_commands` method. This allows helpers to appear as first-class subcommands under their respective services (e.g., `gws sheets +append`).

### Dispatch in `main.rs`
The execution loop in `crates/google-workspace-cli/src/main.rs` attempts to dispatch to a helper before executing generic Discovery methods. If a helper's `handle` method returns `Ok(true)`, it indicates the command was a helper-specific action and execution stops.

**Diagram 1: Helper Execution Pipeline**

```mermaid
sequenceDiagram
    participant Main as "Main Loop (src/main.rs)"
    participant Helper as "Concrete Helper (e.g. SheetsHelper)"
    participant Executor as "Executor (src/executor.rs)"
    participant API as "Google API Endpoint"

    Main->>Helper: "handle(doc, matches, sanitize_config)"
    Note over Helper: "Check for '+' subcommand"
    alt "Subcommand matches (e.g. +append)"
        Helper->>Helper: "parse_args(matches)"
        Helper->>Helper: "build_request_body(config)"
        Helper->>Executor: "execute_method(doc, method, params, body, ...)"
        Executor->>API: "HTTP POST/GET"
        API-->>Executor: "JSON Response"
        Executor-->>Helper: "Result<Value, GwsError>"
        Helper-->>Main: "Ok(true)"
    else "No match"
        Helper-->>Main: "Ok(false)"
        Note over Main: "Fallback to generic Discovery execution"
    end
```

Sources: [crates/google-workspace-cli/src/helpers/sheets.rs:111-157](), [crates/google-workspace-cli/src/main.rs:172-184]()

---

## Concrete Implementations

**Diagram 2: Helper Map — Code Entities to CLI Commands**

```mermaid
graph TD
    subgraph "Helper Implementations"
        SH["SheetsHelper<br/>src/helpers/sheets.rs"]
        DH["DocsHelper<br/>src/helpers/docs.rs"]
        DRH["DriveHelper<br/>src/helpers/drive.rs"]
        CH["ChatHelper<br/>src/helpers/chat.rs"]
        GH["GmailHelper<br/>src/helpers/gmail/mod.rs"]
        WH["WorkflowHelper<br/>src/helpers/workflows.rs"]
        CLH["CalendarHelper<br/>src/helpers/calendar.rs"]
        EH["EventsHelper<br/>src/helpers/events/mod.rs"]
        MAH["ModelArmorHelper<br/>src/helpers/modelarmor.rs"]
        SCH["ScriptHelper<br/>src/helpers/script.rs"]
    end

    subgraph "CLI Command Space"
        Append["sheets +append"]
        Read["sheets +read"]
        Write["docs +write"]
        Upload["drive +upload"]
        ChatSend["chat +send"]
        GmailSend["gmail +send"]
        GmailReply["gmail +reply"]
        GmailForward["gmail +forward"]
        GmailTriage["gmail +triage"]
        GmailWatch["gmail +watch"]
        CalendarAgenda["calendar +agenda"]
        EventsSub["events +subscribe"]
        EventsRenew["events +renew"]
        Standup["workflow +standup-report"]
        MeetingPrep["workflow +meeting-prep"]
        EmailTask["workflow +email-to-task"]
        WeeklyDigest["workflow +weekly-digest"]
        FileAnnounce["workflow +file-announce"]
        MAConfig["modelarmor +configure"]
        ScriptRun["script +run"]
    end

    SH --> Append
    SH --> Read
    DH --> Write
    DRH --> Upload
    CH --> ChatSend
    GH --> GmailSend
    GH --> GmailReply
    GH --> GmailForward
    GH --> GmailTriage
    GH --> GmailWatch
    CLH --> CalendarAgenda
    EH --> EventsSub
    EH --> EventsRenew
    WH --> Standup
    WH --> MeetingPrep
    WH --> EmailTask
    WH --> WeeklyDigest
    WH --> FileAnnounce
    MAH --> MAConfig
    SCH --> ScriptRun
```

Sources: [crates/google-workspace-cli/src/helpers/sheets.rs:24](), [crates/google-workspace-cli/src/helpers/chat.rs:24](), [crates/google-workspace-cli/src/helpers/gmail/mod.rs:43](), [crates/google-workspace-cli/src/helpers/workflows.rs:27](), [crates/google-workspace-cli/src/helpers/calendar.rs:25](), [crates/google-workspace-cli/src/helpers/events/mod.rs:27](), [crates/google-workspace-cli/src/helpers/modelarmor.rs:36](), [crates/google-workspace-cli/src/helpers/script.rs:24]()

### SheetsHelper
Provides simplified access to Google Sheets.
- **`+append`**: Appends rows to a spreadsheet. It supports simple comma-separated strings via `--values` or complex 2D arrays via `--json-values`. It targets the `spreadsheets.values.append` method [crates/google-workspace-cli/src/helpers/sheets.rs:33-71]().
- **`+read`**: Reads a specific A1 range from a spreadsheet using `spreadsheets.values.get` [crates/google-workspace-cli/src/helpers/sheets.rs:74-100]().

### DocsHelper
- **`+write`**: Appends plain text to the end of a Google Doc. It uses `documents.batchUpdate` with an `insertText` request [crates/google-workspace-cli/src/helpers/docs.rs:33-58]().

### DriveHelper
- **`+upload`**: Uploads a local file to Google Drive.
- **MIME Detection**: The helper utilizes the generic executor's multipart upload logic. It determines the filename from the path if `--name` is omitted and performs MIME type detection based on file extension [crates/google-workspace-cli/src/helpers/drive.rs:129-139]().

### ChatHelper
- **`+send`**: Sends a plain text message to a Google Chat space. It maps to `spaces.messages.create` [crates/google-workspace-cli/src/helpers/chat.rs:33-58]().

### GmailHelper
The Gmail helper is a complex implementation covering messaging and monitoring.
- **`+send`**: Constructs a MIME message using the `mail-builder` crate and sends it via `users.messages.send` [crates/google-workspace-cli/src/helpers/gmail/send.rs:18-45]().
- **`+reply` / `+reply-all`**: Handles threading, recipient de-duplication, and original message quoting [crates/google-workspace-cli/src/helpers/gmail/reply.rs:18-141]().
- **`+forward`**: Forwards a message including original attachments and inline images [crates/google-workspace-cli/src/helpers/gmail/forward.rs:18-95]().
- **`+triage`**: Lists unread messages with metadata (Sender, Subject, Date) [crates/google-workspace-cli/src/helpers/gmail/triage.rs:24-179]().
- **`+watch`**: Sets up Gmail push notifications via Google Cloud Pub/Sub [crates/google-workspace-cli/src/helpers/gmail/watch.rs:10-184]().

### CalendarHelper
- **`+agenda`**: Lists upcoming events for a user, formatting them into a readable schedule [crates/google-workspace-cli/src/helpers/calendar.rs:164-180]().

### EventsHelper
- **`+subscribe`**: Subscribes to Workspace Events (e.g., Google Drive changes) via Pub/Sub [crates/google-workspace-cli/src/helpers/events/subscribe.rs:105-190]().
- **`+renew`**: Renews an existing event subscription [crates/google-workspace-cli/src/helpers/events/renew.rs:34-113]().

### WorkflowHelper
Synthetic "cross-service" helpers that reside in the `workflow` namespace.
- **`+standup-report`**: Combines Calendar events and Tasks into a summary [crates/google-workspace-cli/src/helpers/workflows.rs:84-103]().
- **`+meeting-prep`**: Fetches the next meeting and associated attendees [crates/google-workspace-cli/src/helpers/workflows.rs:105-132]().
- **`+email-to-task`**: Converts a Gmail message into a Google Task [crates/google-workspace-cli/src/helpers/workflows.rs:134-159]().
- **`+weekly-digest`**: Generates a summary of the week's activity [crates/google-workspace-cli/src/helpers/workflows.rs:161-186]().
- **`+file-announce`**: Announces a new Drive file to a Chat space [crates/google-workspace-cli/src/helpers/workflows.rs:188-213]().

---

## Technical Details

### Argument Parsing and Validation
Helpers use `clap` for argument definition but often implement custom parsing logic (e.g., `parse_append_args` in [crates/google-workspace-cli/src/helpers/sheets.rs:273-292]()) to convert CLI flags into internal configuration structs.

### Authentication Scopes
Helpers dynamically resolve the required OAuth scopes from the Discovery Document whenever possible to ensure they use the minimum necessary permissions. For example, the Gmail `+send` helper resolves scopes from the `messages.send` method [crates/google-workspace-cli/src/helpers/gmail/send.rs:32-33]().

### Error Handling
Helpers wrap errors in the `GwsError` enum. Common errors include `Discovery` (missing method in schema), `Auth` (token acquisition failure), and `Validation` (invalid resource names) [crates/google-workspace-cli/src/error.rs:19-40]().

Sources: [crates/google-workspace-cli/src/helpers/sheets.rs:115-123](), [crates/google-workspace-cli/src/error.rs:89-97]()

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/generate-skills.yml](.github/workflows/generate-skills.yml)
- [.github/workflows/publish-skills.yml](.github/workflows/publish-skills.yml)
- [crates/google-workspace-cli/registry/personas.toml](crates/google-workspace-cli/registry/personas.toml)
- [crates/google-workspace-cli/registry/recipes.toml](crates/google-workspace-cli/registry/recipes.toml)
- [crates/google-workspace-cli/src/generate_skills.rs](crates/google-workspace-cli/src/generate_skills.rs)
- [crates/google-workspace-cli/src/helpers/modelarmor.rs](crates/google-workspace-cli/src/helpers/modelarmor.rs)
- [crates/google-workspace-cli/templates/modelarmor/jailbreak.json](crates/google-workspace-cli/templates/modelarmor/jailbreak.json)

</details>



This page covers the full lifecycle of `SKILL.md` files in the `gws` repository: how they are generated from Google Discovery Documents and registry TOML files, how CI enforces that committed files stay current, and how they are published to ClawHub.

For how to *install* or *use* skills in an agent context, see the AI Agent Integration page ([AI Agent Integration](#3)) and the Skills usage page ([Skills](#3.1)). For the detailed internals of `src/generate_skills.rs`, see Skill Generation ([Skill Generation](#5.1)). For the publication workflow mechanics, see Skill Publication ([Skill Publication](#5.2)).

---

## Overview

`SKILL.md` files are structured Markdown documents consumed by AI agents. Each file describes one unit of capability — a Google Workspace service, a helper command, an agent persona, or a multi-step recipe — in a format that OpenClaw-compatible agents (Gemini CLI, Claude Desktop, VS Code, etc.) can load at runtime.

The files live under `skills/` in the repository, organized one-skill-per-directory:

```
skills/
  gws-shared/SKILL.md       # Global auth, flags, security rules
  gws-drive/SKILL.md        # Drive API resource reference
  gws-drive-upload/SKILL.md # +upload helper
  gws-gmail/SKILL.md
  persona-executive-assistant/SKILL.md
  recipe-label-and-archive-emails/SKILL.md
  ...
```

Every file is **generated, not hand-authored**. The source of truth is the Google Discovery Service (for API structure) and `registry/personas.toml` / `registry/recipes.toml` (for higher-level skills).

---

## Skill Categories

| Category | Name prefix | Source data | Example |
|----------|-------------|-------------|---------|
| Service | `gws-<alias>` | Discovery Document per service | `gws-drive/SKILL.md` |
| Helper | `gws-<alias>-<short>` | `clap` metadata from `helpers/` | `gws-drive-upload/SKILL.md` |
| Shared | `gws-shared` | Hardcoded template in `src/generate_skills.rs` | `gws-shared/SKILL.md` |
| Persona | `persona-<name>` | `registry/personas.toml` | `persona-exec-assistant/SKILL.md` |
| Recipe | `recipe-<name>` | `registry/recipes.toml` | `recipe-label-and-archive-emails/SKILL.md` |

Sources: [crates/google-workspace-cli/src/generate_skills.rs:104-107](), [crates/google-workspace-cli/src/generate_skills.rs:172-183](), [crates/google-workspace-cli/src/generate_skills.rs:27-28]()

---

## Architecture: Data Flow

**Diagram: Skills generation data flow (code entity view)**

```mermaid
flowchart TD
    subgraph "Inputs"
        Discovery["discovery::fetch_discovery_document()"]
        PersonasTOML["registry/personas.toml\n(PERSONAS_TOML const)"]
        RecipesTOML["registry/recipes.toml\n(RECIPES_TOML const)"]
        ServicesTable["services::SERVICES\n(static ServiceEntry slice)"]
    end

    subgraph "crates/google-workspace-cli/src/generate_skills.rs"
        Entry["handle_generate_skills()"]
        SharedGen["generate_shared_skill()"]
        ServiceRender["render_service_skill()"]
        HelperRender["render_helper_skill()"]
        PersonaRender["render_persona_skill()"]
        RecipeRender["render_recipe_skill()"]
        WriteSkill["write_skill()"]
    end

    subgraph "Outputs"
        SkillDirs["skills/gws-*/SKILL.md"]
        DocsIndex["docs/skills.md"]
    end

    Discovery --> Entry
    PersonasTOML --> Entry
    RecipesTOML --> Entry
    ServicesTable --> Entry

    Entry --> SharedGen
    Entry --> ServiceRender
    Entry --> HelperRender
    Entry --> PersonaRender
    Entry --> RecipeRender

    SharedGen --> WriteSkill
    ServiceRender --> WriteSkill
    HelperRender --> WriteSkill
    PersonaRender --> WriteSkill
    RecipeRender --> WriteSkill

    WriteSkill --> SkillDirs
    WriteSkill --> DocsIndex
```

Sources: [crates/google-workspace-cli/src/generate_skills.rs:81-203]()

---

## SKILL.md File Structure

Every generated file shares a common shape:

**Diagram: SKILL.md anatomy**

```mermaid
block-beta
    columns 1
    A["YAML frontmatter\n(name, version, description, openclaw metadata)"]
    B["Title and prerequisite notice\n(link to gws-shared)"]
    C["Content body\n(varies by category — see table below)"]
    D["Footer cross-references"]
```

The frontmatter fields that the OpenClaw protocol reads:

| Field | Value |
|-------|-------|
| `name` | Skill identifier, e.g. `gws-drive` |
| `version` | Always `1.0.0` (auto-generated) |
| `description` | Formatted and truncated description |
| `metadata.openclaw.category` | `productivity`, `security`, `persona`, or `recipe` |
| `metadata.openclaw.requires.bins` | `["gws"]` |
| `metadata.openclaw.requires.skills` | List of dependency skill names |

Sources: [crates/google-workspace-cli/src/generate_skills.rs:41-72]()

---

## Body Content by Category

### Service Skills (`render_service_skill`)

Generated by iterating `services::SERVICES`, fetching the Discovery Document via `discovery::fetch_discovery_document`, and building the CLI tree with `commands::build_cli`. The rendered sections include helper commands (starting with `+`) and resource-level methods. Specific methods like `delete` or `emptyTrash` are excluded via `BLOCKED_METHODS`.

Sources: [crates/google-workspace-cli/src/generate_skills.rs:32-39](), [crates/google-workspace-cli/src/generate_skills.rs:104-170]()

### Helper Skills (`render_helper_skill`)

One file per `+command` registered by a service's `Helper` implementation. These include specialized tools like `+triage` for Gmail or `+upload` for Drive. The skills include usage, flags, and examples extracted from `clap` metadata.

Sources: [crates/google-workspace-cli/src/generate_skills.rs:172-202]()

### Shared Skill (`generate_shared_skill`)

A single hardcoded template covering authentication, global flags, CLI syntax reference, and security rules. Every other skill's prerequisite notice points back to this file.

Sources: [crates/google-workspace-cli/src/generate_skills.rs:90-94]()

### Persona Skills (`render_persona_skill`)

Deserialized from `registry/personas.toml` (embedded as `PERSONAS_TOML`). Each `PersonaEntry` defines specific instructions and workflows (e.g., `+standup-report`) for roles like `exec-assistant` or `project-manager`.

Sources: [crates/google-workspace-cli/src/generate_skills.rs:27](), [crates/google-workspace-cli/registry/personas.toml:1-13]()

### Recipe Skills (`render_recipe_skill`)

Deserialized from `registry/recipes.toml` (embedded as `RECIPES_TOML`). Each `RecipeEntry` contains a sequence of steps to achieve a goal, such as `label-and-archive-emails` or `draft-email-from-doc`.

Sources: [crates/google-workspace-cli/src/generate_skills.rs:28](), [crates/google-workspace-cli/registry/recipes.toml:1-11]()

---

## Generation Command

The entry point is the `generate-skills` subcommand:

```bash
cargo run -- generate-skills [--output-dir <DIR>]
```

`handle_generate_skills` validates the output path via `validate_safe_output_dir` to prevent path traversal.

Sources: [crates/google-workspace-cli/src/generate_skills.rs:81-85]()

---

## Workflow Lifecycle

**Diagram: Three-workflow pipeline (file and workflow names as code entities)**

```mermaid
sequenceDiagram
    participant Schedule as "hourly cron"
    participant GenWF as "generate-skills.yml"
    participant CIWF as "ci.yml (skills job)"
    participant PubWF as "publish-skills.yml"
    participant GWSBin as "cargo run -- generate-skills"
    participant Repo as "skills/** + docs/skills.md"
    participant ClawHub as "clawhub sync --root skills"

    Schedule ->> GenWF: trigger (hourly)
    GenWF ->> GWSBin: run
    GWSBin ->> Repo: write SKILL.md files
    GenWF ->> GenWF: git diff skills/ docs/skills.md
    alt "drift detected"
        GenWF ->> Repo: open PR (chore/sync-skills)\nwith .changeset/sync-skills.md
    end

    Note over CIWF: Runs on every PR and push to main
    CIWF ->> GWSBin: cargo run -- generate-skills
    CIWF ->> CIWF: git diff --exit-code skills/
    alt "drift detected"
        CIWF -->> CIWF: fail job
    end

    Note over PubWF: Runs hourly + on push/PR touching skills/**
    PubWF ->> PubWF: clawhub login --token CLAWHUB_TOKEN
    alt "pull_request"
        PubWF ->> ClawHub: clawhub sync --root skills --all --dry-run
    else "push or schedule"
        PubWF ->> ClawHub: clawhub sync --root skills --all
    end
```

Sources: [.github/workflows/generate-skills.yml:15-105](), [.github/workflows/publish-skills.yml:1-56]()

---

## CI Drift Check and Publication

The `generate-skills.yml` workflow runs hourly to detect if Google Discovery API specs have changed. If drift is found, it automatically opens a PR with a changeset. 

Publication to ClawHub is handled by `publish-skills.yml`, which uses `clawhub sync` to push the generated `skills/` directory. It includes a dry-run mode for PRs and a concurrency group to prevent parallel publish conflicts.

Sources: [.github/workflows/generate-skills.yml:71-105](), [.github/workflows/publish-skills.yml:18-20](), [.github/workflows/publish-skills.yml:49-56]()

For details, see [Skill Generation](#5.1) and [Skill Publication](#5.2).

---

# Page: Skill Generation

# Skill Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/generate-skills.yml](.github/workflows/generate-skills.yml)
- [.github/workflows/publish-skills.yml](.github/workflows/publish-skills.yml)
- [crates/google-workspace-cli/registry/personas.toml](crates/google-workspace-cli/registry/personas.toml)
- [crates/google-workspace-cli/registry/recipes.toml](crates/google-workspace-cli/registry/recipes.toml)
- [crates/google-workspace-cli/src/generate_skills.rs](crates/google-workspace-cli/src/generate_skills.rs)
- [crates/google-workspace-cli/src/helpers/modelarmor.rs](crates/google-workspace-cli/src/helpers/modelarmor.rs)
- [crates/google-workspace-cli/templates/modelarmor/jailbreak.json](crates/google-workspace-cli/templates/modelarmor/jailbreak.json)
- [skills/recipe-backup-sheet-as-csv/SKILL.md](skills/recipe-backup-sheet-as-csv/SKILL.md)
- [skills/recipe-compare-sheet-tabs/SKILL.md](skills/recipe-compare-sheet-tabs/SKILL.md)
- [skills/recipe-create-events-from-sheet/SKILL.md](skills/recipe-create-events-from-sheet/SKILL.md)
- [skills/recipe-create-expense-tracker/SKILL.md](skills/recipe-create-expense-tracker/SKILL.md)
- [skills/recipe-find-free-time/SKILL.md](skills/recipe-find-free-time/SKILL.md)
- [skills/recipe-generate-report-from-sheet/SKILL.md](skills/recipe-generate-report-from-sheet/SKILL.md)
- [skills/recipe-log-deal-update/SKILL.md](skills/recipe-log-deal-update/SKILL.md)
- [skills/recipe-plan-weekly-schedule/SKILL.md](skills/recipe-plan-weekly-schedule/SKILL.md)
- [skills/recipe-post-mortem-setup/SKILL.md](skills/recipe-post-mortem-setup/SKILL.md)
- [skills/recipe-sync-contacts-to-sheet/SKILL.md](skills/recipe-sync-contacts-to-sheet/SKILL.md)

</details>



This page describes how `SKILL.md` files are generated from the `gws` binary and how the `generate-skills.yml` GitHub Actions workflow keeps them synchronized with the live Google Discovery API. It covers the code in `src/generate_skills.rs` and the associated CI automation.

For information on how generated skills are published to ClawHub and external registries, see [Skill Publication](). For a user-facing overview of what skills are and how to install them, see [Skills]().

---

## Purpose

The `gws generate-skills` subcommand produces a set of Markdown files (`SKILL.md`) that serve as machine-readable documentation bundles for AI agents. Each file corresponds to a single Google Workspace service, a per-helper command, an agent persona, or a multi-step recipe. The files live under `skills/` and are indexed in `docs/skills.md`.

---

## Entry Point

The command is dispatched in `src/main.rs` at [crates/google-workspace-cli/src/main.rs:97-100](). It collects any trailing arguments and delegates to the async handler:

```bash
gws generate-skills [--output-dir <DIR>] [--filter <SUBSTRING>]
```

The implementation resides in `handle_generate_skills` [crates/google-workspace-cli/src/generate_skills.rs:81-259]().

| CLI Flag | Default | Purpose |
|---|---|---|
| `--output-dir` | `skills` | Root directory under which skill subdirectories are written [crates/google-workspace-cli/src/generate_skills.rs:82-85](). |
| `--filter` | _(none)_ | Substring match; only emit skills whose name contains this string [crates/google-workspace-cli/src/generate_skills.rs:86-86](). |

---

## Data Sources

**Generation pipeline overview:**

```mermaid
flowchart TD
    A["services::SERVICES\n(static slice)"] --> B["discovery::fetch_discovery_document\n(cached HTTP)"]
    B --> C["commands::build_cli\n(clap Command tree)"]
    C --> D["render_service_skill"]
    C --> E["render_helper_skill\n(subcommands starting with '+')"]
    F["PERSONAS_TOML\n(registry/personas.toml)"] --> G["render_persona_skill"]
    H["RECIPES_TOML\n(registry/recipes.toml)"] --> I["render_recipe_skill"]
    J["generate_shared_skill\n(hardcoded content)"] --> K["write_skill"]
    D --> K
    E --> K
    G --> K
    I --> K
    K --> L["skills/gws-NAME/SKILL.md"]
    D & E & G & I --> M["SkillIndexEntry"]
    M --> N["write_skills_index\n-> docs/skills.md"]
```
Sources: [crates/google-workspace-cli/src/generate_skills.rs:104-140](), [crates/google-workspace-cli/src/generate_skills.rs:207-251]()

There are four categories of data source:

| Source | How Loaded | Contents |
|---|---|---|
| `services::SERVICES` | Imported from `src/services.rs` | Static list of known API aliases, versions, and descriptions [crates/google-workspace-cli/src/generate_skills.rs:104-105](). |
| Google Discovery API | `discovery::fetch_discovery_document` | API schema including resource/method descriptions and scopes [crates/google-workspace-cli/src/generate_skills.rs:124-134](). |
| `registry/personas.toml` | `include_str!` at compile time | Persona definitions [crates/google-workspace-cli/src/generate_skills.rs:27-27](). |
| `registry/recipes.toml` | `include_str!` at compile time | Recipe definitions [crates/google-workspace-cli/src/generate_skills.rs:28-28](). |

The registry files have been migrated from YAML to TOML and are embedded into the binary at compile time [crates/google-workspace-cli/src/generate_skills.rs:27-28]().

---

## Generation Flow

**Function-level dataflow in `handle_generate_skills`:**

```mermaid
sequenceDiagram
    participant CLI as "gws generate-skills"
    participant hgs as "handle_generate_skills"
    participant disc as "discovery::fetch_discovery_document"
    participant cmds as "commands::build_cli"
    participant fs as "write_skill / write_skills_index"

    CLI->>hgs: "args: --output-dir, --filter"
    hgs->>hgs: "parse_output_dir / parse_filter"
    hgs->>hgs: "generate_shared_skill → write_skill(gws-shared)"
    loop "for each entry in services::SERVICES"
        hgs->>disc: "fetch_discovery_document(api_name, version)"
        disc-->>hgs: "RestDescription"
        hgs->>cmds: "build_cli(&doc)"
        cmds-->>hgs: "clap::Command tree"
        hgs->>hgs: "render_service_skill → write_skill(gws-ALIAS)"
        loop "for each helper subcommand (+*)"
            hgs->>hgs: "render_helper_skill → write_skill(gws-ALIAS-SHORT)"
        end
    end
    hgs->>hgs: "toml::from_str(PERSONAS_TOML)"
    loop "for each PersonaEntry"
        hgs->>hgs: "render_persona_skill → write_skill(persona-NAME)"
    end
    hgs->>hgs: "toml::from_str(RECIPES_TOML)"
    loop "for each RecipeEntry"
        hgs->>hgs: "render_recipe_skill → write_skill(recipe-NAME)"
    end
    hgs->>fs: "write_skills_index(index)"
    fs-->>CLI: "docs/skills.md written"
```
Sources: [crates/google-workspace-cli/src/generate_skills.rs:81-259]()

---

## Output Structure

Each skill is written to a subdirectory of `--output-dir` by `write_skill` [crates/google-workspace-cli/src/generate_skills.rs:284-293]():

```
skills/
├── gws-shared/SKILL.md          ← hardcoded shared reference
├── gws-drive/SKILL.md           ← service skill
├── gws-drive-upload/SKILL.md    ← helper skill
├── gws-gmail/SKILL.md
├── gws-gmail-send/SKILL.md
├── persona-NAME/SKILL.md
├── recipe-NAME/SKILL.md
...
docs/
└── skills.md                    ← generated index (only written when no --filter)
```

The naming convention is:

| Skill Type | Directory Name | Source |
|---|---|---|
| Shared reference | `gws-shared` | `generate_shared_skill` [crates/google-workspace-cli/src/generate_skills.rs:645-715]() |
| Service | `gws-<alias>` | `render_service_skill` [crates/google-workspace-cli/src/generate_skills.rs:350-461]() |
| Helper | `gws-<alias>-<short>` | `render_helper_skill` [crates/google-workspace-cli/src/generate_skills.rs:463-643]() |
| Persona | `persona-<name>` | `render_persona_skill` [crates/google-workspace-cli/src/generate_skills.rs:717-786]() |
| Recipe | `recipe-<name>` | `render_recipe_skill` [crates/google-workspace-cli/src/generate_skills.rs:788-845]() |

---

## Renderers

### `render_service_skill`
[crates/google-workspace-cli/src/generate_skills.rs:350-461]()

Produces the service-level `SKILL.md`. Its structure:
1. **YAML frontmatter** — `name`, `version`, `description`, `metadata.openclaw` block.
2. **Prerequisite notice** — always points to `gws-shared/SKILL.md` [crates/google-workspace-cli/src/generate_skills.rs:381-381]().
3. **Helper Commands table** — links to each per-helper skill file [crates/google-workspace-cli/src/generate_skills.rs:392-411]().
4. **API Resources section** — for each resource subcommand, lists its methods with descriptions sourced from the Discovery Document via `lookup_method_description` [crates/google-workspace-cli/src/generate_skills.rs:864-883]().
5. **Discovering Commands section** — shows `gws <alias> --help` usage.

### `render_helper_skill`
[crates/google-workspace-cli/src/generate_skills.rs:463-643]()

Produces a focused skill for a single `+`-prefixed subcommand (e.g., `+read`, `+upload`). It uses the `clap::Command`'s argument metadata to emit:
- **Flags table** — required flag, default value, and help text for each argument [crates/google-workspace-cli/src/generate_skills.rs:536-557]().
- **Examples section** — parsed from `after_help` text by scanning for `EXAMPLES:` and `TIPS:` headers [crates/google-workspace-cli/src/generate_skills.rs:582-624]().
- **Write caution block** — appended for known write operations (e.g., `send`, `write`, `upload`, `append`) [crates/google-workspace-cli/src/generate_skills.rs:496-512]().

### `generate_shared_skill`
[crates/google-workspace-cli/src/generate_skills.rs:645-715]()

Writes a hardcoded `gws-shared/SKILL.md`. This file documents authentication methods, global flags, CLI syntax, and security rules. It is referenced by every other skill via a prerequisite notice.

### `render_persona_skill`
[crates/google-workspace-cli/src/generate_skills.rs:717-786]()

Deserializes `PersonaEntry` structs from `PERSONAS_TOML` [crates/google-workspace-cli/src/generate_skills.rs:207-212](). Each persona references a list of service aliases and workflow command names. The rendered file includes the persona description, a list of relevant `gws workflow *` commands, and a bulleted instruction list.

### `render_recipe_skill`
[crates/google-workspace-cli/src/generate_skills.rs:788-845]()

Deserializes `RecipeEntry` structs from `RECIPES_TOML` [crates/google-workspace-cli/src/generate_skills.rs:232-237](). Each recipe has a `category`, a list of service dependencies, an optional caution note, and a numbered steps list.

---

## Skills Index (`docs/skills.md`)

`write_skills_index` [crates/google-workspace-cli/src/generate_skills.rs:295-344]() is called only when no `--filter` is active. It groups `SkillIndexEntry` values into four sections (Services, Helpers, Personas, Recipes) and writes a Markdown table with relative links to each `SKILL.md`.

---

## Data Structures

```mermaid
classDiagram
    class "PersonaRegistry" {
        +personas: Vec~PersonaEntry~
    }
    class "PersonaEntry" {
        +name: String
        +title: String
        +description: String
        +services: Vec~String~
        +workflows: Vec~String~
        +instructions: Vec~String~
        +tips: Vec~String~
    }
    class "RecipeRegistry" {
        +recipes: Vec~RecipeEntry~
    }
    class "RecipeEntry" {
        +name: String
        +title: String
        +description: String
        +category: String
        +services: Vec~String~
        +steps: Vec~String~
        +caution: Option~String~
    }
    class "SkillIndexEntry" {
        +name: String
        +description: String
        +category: String
    }
    "PersonaRegistry" --> "PersonaEntry"
    "RecipeRegistry" --> "RecipeEntry"
```
Sources: [crates/google-workspace-cli/src/generate_skills.rs:41-78]()

---

## CI Workflows

### `generate-skills.yml` — Regenerate on Drift
[.github/workflows/generate-skills.yml:1-120]()

```mermaid
flowchart TD
    T1["schedule: 0 * * * *\n(hourly)"] --> J
    T2["workflow_dispatch"] --> J
    T3["push (non-main branch)"] --> J
    J["job: generate\n(ubuntu-latest)"]
    J --> S1["cargo run -- generate-skills"]
    S1 --> S2{"git diff skills/ docs/skills.md"}
    S2 -- "no changes" --> S3["exit (nothing to do)"]
    S2 -- "changed" --> S4{"trigger type?"}
    S4 -- "schedule / dispatch" --> S5["create .changeset/sync-skills.md"]
    S5 --> S6["peter-evans/create-pull-request\nbranch: chore/sync-skills"]
    S4 -- "push event" --> S7["git commit\ngit push (skip ci)"]
```
Sources: [.github/workflows/generate-skills.yml:15-119]()

Key behaviors:
- **Hourly cron** and **manual dispatch**: opens or updates a PR against `main` on the branch `chore/sync-skills` [.github/workflows/generate-skills.yml:85-104](). Includes an auto-generated changeset file at `.changeset/sync-skills.md` [.github/workflows/generate-skills.yml:71-83]().
- **Push to non-main branch**: commits the regenerated files directly to that branch with `[skip ci]` to avoid recursive triggers [.github/workflows/generate-skills.yml:107-119]().
- A `concurrency` group cancels any in-progress run for the same branch [.github/workflows/generate-skills.yml:25-27]().

---

## Validation

The `test_registry_references` test in [crates/google-workspace-cli/src/generate_skills.rs:935-994]() enforces referential integrity at compile/test time:
- Every `service` listed in a `PersonaEntry` or `RecipeEntry` must correspond to an entry in `services::SERVICES`.
- Every `workflow` listed in a `PersonaEntry` must correspond to a real subcommand injected by the `WorkflowHelper`.

Sources: [crates/google-workspace-cli/src/generate_skills.rs:935-994]()

---

# Page: Skill Publication

# Skill Publication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/generate-skills.yml](.github/workflows/generate-skills.yml)
- [.github/workflows/publish-skills.yml](.github/workflows/publish-skills.yml)
- [skills/gws-chat/SKILL.md](skills/gws-chat/SKILL.md)

</details>



This page documents the `publish-skills.yml` GitHub Actions workflow, which is responsible for synchronizing the generated `SKILL.md` files in the `skills/` directory to the [ClawHub](https://clawhub.dev) OpenClaw skill registry. It covers all trigger types, authentication, the dry-run safety mechanism, the concurrency strategy, and the rationale for the hourly schedule.

For information on how `SKILL.md` files are generated from Google Discovery Documents, see [Skill Generation](5.1). For the user-facing description of what skills are and how to install them, see [Skills](3.1).

---

## Overview

The publish workflow lives at [`.github/workflows/publish-skills.yml:1-56`]() and has one job: `publish`. It installs the `clawhub` CLI, authenticates with a token secret, then calls `clawhub sync` to push skill files to the ClawHub registry.

**Publish pipeline summary:**

```mermaid
graph TD
    subgraph "Triggers [.github/workflows/publish-skills.yml:3-16]"
        T1["push to main\n(skills/**)"]
        T2["pull_request to main\n(skills/**)"]
        T3["schedule: hourly cron\n0 * * * *"]
        T4["workflow_dispatch\n(manual trigger)"]
    end

    T1 --> ConcurrencyGate["concurrency group:\ngithub.workflow\ncancel-in-progress: false"]
    T2 --> ConcurrencyGate
    T3 --> ConcurrencyGate
    T4 --> ConcurrencyGate

    subgraph "Execution Environment [.github/workflows/publish-skills.yml:23-37]"
        ConcurrencyGate --> Checkout["actions/checkout@v4"]
        Checkout --> NodeSetup["actions/setup-node@v4\n(Node 20)"]
        NodeSetup --> InstallCLI["npm i -g clawhub@0.7.0"]
    end

    subgraph "Authentication [.github/workflows/publish-skills.yml:39-48]"
        InstallCLI --> Auth["clawhub login --token CLAWHUB_TOKEN"]
    end

    subgraph "Sync Logic [.github/workflows/publish-skills.yml:49-55]"
        Auth --> IsPR{"github.event_name\n== pull_request?"}
        IsPR -->|"yes"| DryRun["clawhub sync --root skills --all --dry-run"]
        IsPR -->|"no"| RealSync["clawhub sync --root skills --all"]
    end
```

**Sources:** [`.github/workflows/publish-skills.yml:1-56`]()

---

## Triggers

The workflow responds to four distinct event types. Each has a different purpose.

| Trigger | Condition | Purpose |
|---|---|---|
| `push` | `branches: [main]`, paths `skills/**` or the workflow file | Publish immediately on merge to `main` |
| `pull_request` | `branches: [main]`, same paths | Validate with a dry run before merging |
| `schedule` | `cron: "0 * * * *"` (top of every hour) | Drip-publish to stay within ClawHub rate limits |
| `workflow_dispatch` | Manual | On-demand full sync |

### Path Filters

Both `push` and `pull_request` triggers are scoped to changes under `skills/**` or to the workflow file itself [`.github/workflows/publish-skills.yml:6-13`](). This prevents the job from running on unrelated commits (e.g., Rust source changes, documentation edits).

```yaml
paths:
  - "skills/**"
  - ".github/workflows/publish-skills.yml"
```

### Hourly Schedule and Rate Limit Strategy

The `schedule` trigger fires regardless of whether `skills/` changed [`.github/workflows/publish-skills.yml:14-15`](). This is intentional: the ClawHub registry imposes rate limits on bulk sync operations. Running the sync hourly ensures that a large batch of skill files generated upstream (by the `generate-skills.yml` workflow) gets spread across multiple hourly windows rather than being submitted all at once. `clawhub sync` is designed to be idempotent, so re-publishing an already-current skill is harmless.

---

## Concurrency Control

The `concurrency` block uses the workflow name as its group key and sets `cancel-in-progress: false` [`.github/workflows/publish-skills.yml:18-20`]():

```yaml
concurrency:
  group: ${{ github.workflow }}
  cancel-in-progress: false
```

This ensures:
- Only one publish run is active at a time.
- Queued runs are **not** cancelled — they execute in order after the active run finishes.
- This prevents simultaneous `clawhub sync` calls that could produce duplicate or partial uploads or corrupt the remote state.

Compare this with `generate-skills.yml`, which uses `cancel-in-progress: true` because generating skills twice in parallel is wasteful; publishing twice in parallel is dangerous.

**Concurrency Flow:**

```mermaid
sequenceDiagram
    participant R1 as "Run A (push)"
    participant R2 as "Run B (schedule)"
    participant Gate as "concurrency group: publish-skills-workflow"

    R1->>Gate: "acquire lock"
    Note over Gate: "cancel-in-progress: false"
    R2->>Gate: "request lock (queued)"
    Gate-->>R1: "runs to completion"
    Note over Gate: "lock released"
    Gate-->>R2: "lock acquired; runs to completion"
```

**Sources:** [`.github/workflows/publish-skills.yml:18-20`]()

---

## Job Steps

The single `publish` job runs on `ubuntu-latest` with `contents: read` permissions [`.github/workflows/publish-skills.yml:23-28`](). It includes a safety check to skip fork PRs where secrets like `CLAWHUB_TOKEN` are unavailable [`.github/workflows/publish-skills.yml:25`]().

### Step 1 – Checkout

```yaml
- uses: actions/checkout@v4
```

Checks out the repository at the triggering commit [`.github/workflows/publish-skills.yml:30`](). No write permission is needed since the job only reads `skills/` and calls an external CLI.

### Step 2 – Node.js Setup

```yaml
- uses: actions/setup-node@v4
  with:
    node-version: "20"
```

The `clawhub` CLI is a Node.js package, so Node 20 is required [`.github/workflows/publish-skills.yml:32-34`]().

### Step 3 – Install ClawHub CLI

```yaml
- name: Install ClawHub CLI
  run: npm i -g clawhub@0.7.0
```

Installs a pinned version (`0.7.0`) of the `clawhub` CLI globally [`.github/workflows/publish-skills.yml:36-37`](). The version is pinned to avoid unexpected breaking changes from upstream ClawHub releases.

### Step 4 – Authentication

```yaml
- name: Authenticate ClawHub
  env:
    CLAWHUB_TOKEN: ${{ secrets.CLAWHUB_TOKEN }}
  run: |
    if [ -z "$CLAWHUB_TOKEN" ]; then
      echo "::error::CLAWHUB_TOKEN secret is not set"
      exit 1
    fi
    clawhub login --token "$CLAWHUB_TOKEN"
```

The `CLAWHUB_TOKEN` repository secret is passed to `clawhub login` [`.github/workflows/publish-skills.yml:39-47`](). The guard clause (`-z "$CLAWHUB_TOKEN"`) fails the job explicitly with an error annotation rather than letting the login command fail with a cryptic error message.

### Step 5 – Publish Skills (dry-run vs real)

```yaml
- name: Publish skills
  run: |
    if [ "${{ github.event_name }}" = "pull_request" ]; then
      clawhub sync --root skills --all --dry-run
    else
      clawhub sync --root skills --all
    fi
```

[`.github/workflows/publish-skills.yml:49-55`]()

| Event | Command | Effect |
|---|---|---|
| `pull_request` | `clawhub sync --root skills --all --dry-run` | Validates all skill files without publishing |
| `push`, `schedule`, `workflow_dispatch` | `clawhub sync --root skills --all` | Publishes all skills to ClawHub |

The `--root skills` flag points the CLI at the `skills/` directory, where each subdirectory (e.g., `skills/gws-chat/`) is a separately versioned skill package. The `--all` flag syncs every skill found under that root rather than a single named skill.

---

## Relationship to Other Workflows

The `publish-skills.yml` workflow is the final stage in the skill lifecycle.

```mermaid
flowchart LR
    subgraph "Source Space (Local Repo)"
        SK["skills/ directory\n(SKILL.md files)"]
    end

    subgraph "Workflow Space (.github/workflows/)"
        GSW["generate-skills.yml\n(cargo run -- generate-skills)"]
        PSW["publish-skills.yml\n(clawhub sync)"]
    end

    subgraph "Registry Space (External)"
        CH["ClawHub Registry"]
    end

    GSW -->|"updates via PR"| SK
    SK -->|"read by"| PSW
    PSW -->|"pushes to"| CH
```

**Sources:** [`.github/workflows/publish-skills.yml`](), [`.github/workflows/generate-skills.yml`]()

The workflows operate at different layers:

| Workflow | Role | Writes to repo? |
|---|---|---|
| `generate-skills.yml` | Regenerates `SKILL.md` files from Discovery API; opens PR on drift [`.github/workflows/generate-skills.yml:59-105`]() | Yes (via PR) |
| `publish-skills.yml` | Publishes the committed `SKILL.md` files to ClawHub [`.github/workflows/publish-skills.yml:49-55`]() | No |

---

## Secrets Required

| Secret | Used by | Purpose |
|---|---|---|
| `CLAWHUB_TOKEN` | `clawhub login --token` | Authenticates the `clawhub` CLI against the ClawHub registry |

The token is accessed via `${{ secrets.CLAWHUB_TOKEN }}` and is never echoed to logs. If the secret is absent, the workflow fails immediately with a GitHub Actions error annotation before attempting the login step [`.github/workflows/publish-skills.yml:43-46`]().

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/google-workspace-cli/Cargo.toml](crates/google-workspace-cli/Cargo.toml)
- [crates/google-workspace/Cargo.toml](crates/google-workspace/Cargo.toml)
- [flake.lock](flake.lock)
- [package.json](package.json)

</details>



This page is the entry point for contributors to the `gws` binary and surrounding tooling. It covers prerequisites, local build and test commands, the changeset policy, and the key security invariants that must be maintained when modifying the code. For a more detailed breakdown of topics, refer to the sub-pages:

- **Project layout, Cargo dependencies, and the `scripts/` directory** → see page [Project Structure](#6.1)
- **CI jobs (lint, test, coverage, smoketest)** → see page [CI Pipeline](#6.2)
- **End-to-end release pipeline** → see page [Release Process](#6.3)

---

## Prerequisites

The repository is a polyglot project: the `gws` binary is written in Rust, but Node.js tooling drives changesets, version synchronization, and pre-commit hooks. The project is organized as a Cargo workspace containing the CLI binary and a shared library crate.

| Requirement | Minimum | Notes |
|---|---|---|
| Rust (stable) | 1.78+ | Install via `rustup` [Cargo.toml:17]() |
| Node.js | 18 | Required by `@changesets/cli` [package.json:29-31]() |
| pnpm | 10.0.0 | **Use `pnpm`, not `npm`** — enforced by `packageManager` [package.json:32]() |
| git | any | `lefthook` hooks are installed on `pnpm install` [package.json:21]() |

Sources: [package.json:29-32](), [Cargo.toml:15-18]()

---

## Repository Setup

After cloning, run `pnpm install` to register the `lefthook` pre-commit hooks. This is handled automatically via the `prepare` script.

```bash
git clone https://github.com/googleworkspace/cli.git
cd cli
pnpm install   # installs lefthook and @changesets/cli [package.json:21]
cargo build    # compile the gws binary in dev mode [package.json:20]
```

Sources: [package.json:19-24]()

---

## Build and Test Commands

The project uses a standard Rust workflow for the binary and library, with Node.js scripts wrapping release-related tasks.

**Diagram: Local Development Commands and Their Entry Points**

```mermaid
flowchart TD
    dev["Developer Workstation"]

    subgraph "Rust (cargo)"
        build["cargo build\n(dev profile)"]
        build_dist["cargo build --profile dist\n(LTO thin, optimized)"]
        test["cargo test"]
        clippy["cargo clippy -- -D warnings"]
    end

    subgraph "Node.js (pnpm)"
        pnpm_test["pnpm test\n(delegates to cargo test)"]
        version_sync["pnpm run version-sync\n(scripts/version-sync.sh)"]
        tag_release["pnpm run tag-release\n(scripts/tag-release.sh)"]
    end

    subgraph "Output Entities"
        bin["target/debug/gws"]
        bin_dist["target/release/gws"]
        lib_crate["crates/google-workspace"]
        cli_crate["crates/google-workspace-cli"]
    end

    dev --> build --> bin
    dev --> build_dist --> bin_dist
    dev --> test
    dev --> clippy
    dev --> pnpm_test
    dev --> version_sync
    dev --> tag_release
    
    bin --> cli_crate
    bin_dist --> cli_crate
    cli_crate --> lib_crate
```

| Task | Command |
|---|---|
| Compile (dev) | `cargo build` |
| Compile (optimized) | `cargo build --profile dist` [Cargo.toml:20-23]() |
| Run all tests | `cargo test` [package.json:20]() |
| Lint (clippy) | `cargo clippy -- -D warnings` |
| Format check | `cargo fmt --all -- --check` |
| Sync version to `Cargo.toml` | `pnpm run version-sync` [package.json:22]() |
| Create release tag | `pnpm run tag-release` [package.json:23]() |

Sources: [Cargo.toml:15-23](), [package.json:19-24](), [crates/google-workspace-cli/Cargo.toml:28-30]()

---

## Changeset Policy

Every pull request **must** include a changeset file. Changesets drive the automated version bump and changelog generation. This is managed by `@changesets/cli` [package.json:54]().

Create a file at `.changeset/<descriptive-name>.md` with this structure:

```markdown
---
"@googleworkspace/cli": patch
---

Brief description of the change
```

Use the bump type that matches the scope of the change:

| Bump type | When to use |
|---|---|
| `patch` | Bug fixes, chores, dependency updates [CHANGELOG.md:5]() |
| `minor` | New features, new service support, new flags [CHANGELOG.md:59-61]() |
| `major` | Breaking changes to CLI interface or output format |

Sources: [package.json:54](), [CHANGELOG.md:1-83]()

---

## Key Architecture Constraint for Contributors

**Do not add Google API-specific Rust crates** (e.g., `google-drive3`, `google-sheets4`) to `Cargo.toml`. The entire API surface is generated at runtime from the Google Discovery Service via the `google-workspace` library crate. Adding new services requires only registering the alias and verifying the Discovery URL pattern in the library.

This constraint ensures the binary remains dynamic and lightweight. The CLI crate `google-workspace-cli` depends on the local `google-workspace` library crate [crates/google-workspace-cli/Cargo.toml:33]().

Sources: [crates/google-workspace-cli/Cargo.toml:32-68](), [crates/google-workspace/Cargo.toml:28-36]()

---

## Security Requirements for New Code

The CLI is frequently invoked by AI/LLM agents, so all user-supplied inputs must be treated as potentially adversarial. Recent security hardening includes migrating the skills registry from YAML to TOML to improve supply chain security [CHANGELOG.md:16-19]() and implementing strict OS keychain integration for credential storage on macOS and Windows [CHANGELOG.md:38-41]().

**Diagram: Input Validation and Security Entities**

```mermaid
flowchart LR
    input["User / Agent Input"]

    subgraph "crates/google-workspace-cli/src"
        setup_tui["setup_tui.rs\n(Interactive Auth)"]
        cred_store["credential_store.rs\n(AES-256-GCM / Keyring)"]
        token_storage["token_storage.rs\n(EncryptedTokenStorage)"]
    end

    subgraph "Security Controls"
        keyring["OS Keyring\n(macOS/Windows)"]
        aes["AES-256-GCM\n(aes-gcm crate)"]
        masking["mask_secret\n(UTF-8 safe)"]
    end

    input --> setup_tui
    setup_tui --> cred_store
    cred_store --> keyring
    cred_store --> aes
    token_storage --> aes
    input --> masking
```

| Security Measure | Implementation | Rejects / Prevents |
|---|---|---|
| Credential Storage | `credential_store.rs` | Plaintext storage (uses AES-256-GCM and OS Keyring) [CHANGELOG.md:38-41]() |
| Secret Masking | `mask_secret` | Multi-byte UTF-8 panics and secret exposure [CHANGELOG.md:133-134]() |
| Dependency Audit | `cargo-audit` / `cargo-deny` | Vulnerable or non-compliant dependencies [CHANGELOG.md:7-8]() |
| Binary Integrity | `SHA256 checksum` | Tampered npm binary downloads [CHANGELOG.md:17]() |

Sources: [CHANGELOG.md:7-41](), [crates/google-workspace-cli/Cargo.toml:35,70-78]()

---

## Environment Variables

| Variable | Effect |
|---|---|
| `GOOGLE_WORKSPACE_CLI_TOKEN` | Pre-obtained OAuth2 access token (highest priority) |
| `GOOGLE_WORKSPACE_CLI_SANITIZE_MODE` | Sets Model Armor mode (`warn` vs `block`) |
| `GOOGLE_WORKSPACE_CLI_LOG` | Stderr log filter (e.g., `gws=debug`) |

`.env` files are loaded automatically via the `dotenvy` crate [crates/google-workspace-cli/Cargo.toml:39]().

Sources: [crates/google-workspace-cli/Cargo.toml:39](), [package.json:5-15]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/google-workspace-cli/Cargo.toml](crates/google-workspace-cli/Cargo.toml)
- [crates/google-workspace/Cargo.toml](crates/google-workspace/Cargo.toml)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [package.json](package.json)
- [scripts/coverage.sh](scripts/coverage.sh)

</details>



This page describes the physical layout of the `googleworkspace/cli` repository, the role of each directory and key file, the dependency surface of the Rust workspace, and the build profiles used for distribution. For information about the CI pipeline that validates this structure, see [CI Pipeline](#6.2). For the release process that uses the `scripts/` directory, see [Release Process](#6.3).

---

## Repository Layout

The repository is a polyglot Rust and Node.js project. It uses a **Cargo workspace** for the core logic and a Node.js/pnpm wrapper for release orchestration and git hook management.

**Repository directory tree**

```mermaid
graph TD
    root["/ (repo root)"]

    root --> crates["crates/"]
    root --> skills["skills/\n(generated SKILL.md files)"]
    root --> registry["registry/\n(personas.toml, recipes.toml)"]
    root --> scripts["scripts/\n(release & sync helpers)"]
    root --> docs["docs/\n(skills.md index)"]
    root --> dot_changeset[".changeset/\n(changeset markdown files)"]
    root --> CargoToml["Cargo.toml (workspace)"]
    root --> CargoLock["Cargo.lock"]
    root --> PackageJson["package.json"]

    crates --> cli_crate["google-workspace-cli/\n(Binary: gws)"]
    crates --> lib_crate["google-workspace/\n(Library)"]

    cli_crate --> cli_src["src/"]
    cli_src --> main["main.rs"]
    cli_src --> auth["auth_commands.rs"]
    cli_src --> helpers["helpers/ (*_helper.rs)"]

    lib_crate --> lib_src["src/"]
    lib_src --> client["client.rs"]
    lib_src --> discovery["discovery.rs"]
    lib_src --> services["services.rs"]
```

Sources: [Cargo.toml:15-17](), [package.json:1-57](), [CHANGELOG.md:83-95]()

---

## Polyglot Configuration Files

Two manifest files coexist at the repository root, each serving a different layer of the toolchain.

| File | Language/Tool | Purpose |
|---|---|---|
| `Cargo.toml` | Rust / Cargo | Defines the workspace members: `google-workspace-cli` and `google-workspace`. |
| `Cargo.lock` | Rust / Cargo | Pinned transitive dependency tree (committed for reproducible builds). |
| `package.json` | Node.js / pnpm | Version of truth, npm scripts for release orchestration, and dev tooling. |
| `flake.nix` | Nix | Reproducible development shell and build environment. |

The `scripts/version-sync.sh` script propagates the version string from `package.json` into the `Cargo.toml` of the CLI crate during the release process.

Sources: [Cargo.toml:15-17](), [package.json:1-4](), [flake.nix:1-77](), [CHANGELOG.md:75-79]()

---

## Cargo Workspace Structure

The project is split into two primary crates within the `crates/` directory to allow for programmatic reuse of the Google Workspace logic.

### 1. `google-workspace` (Library)
Located in `crates/google-workspace`, this crate provides the core API client logic without CLI-specific overhead.
- **`discovery.rs`**: Handles fetching and caching Google Discovery Documents.
- **`services.rs`**: Contains the service registry and alias resolution.
- **`client.rs`**: Implements the `reqwest` HTTP client with retry logic and standard headers.

### 2. `google-workspace-cli` (Binary)
Located in `crates/google-workspace-cli`, this is the consumer-facing `gws` tool.
- **`main.rs`**: The entry point that implements the two-phase argument parsing.
- **`auth_commands.rs`**: Handlers for `gws auth` subcommands.
- **`helpers/`**: Service-specific high-level commands (e.g., `GmailHelper`, `DriveHelper`).

Sources: [crates/google-workspace/Cargo.toml:16-19](), [crates/google-workspace-cli/Cargo.toml:16-31](), [CHANGELOG.md:83-95]()

---

## Key Rust Dependencies

The project uses a modern Rust stack optimized for async I/O and terminal interaction.

| Crate | Role |
|---|---|
| `clap` | Argument parsing with `derive` and `string` features for dynamic trees. |
| `tokio` | Async runtime for all I/O operations. |
| `reqwest` | HTTP client; configured with `rustls-tls-native-roots` for security. |
| `serde` / `serde_json` | Primary serialization/deserialization framework. |
| `yup-oauth2` | Manages the OAuth2 token lifecycle and refresh. |
| `aes-gcm` | AES-256-GCM encryption for secure local credential storage. |
| `keyring` | OS-native keychain integration (macOS/Windows) for encryption keys. |
| `ratatui` | Terminal UI framework used for interactive `auth setup`. |
| `toml` | Used for parsing the migrated `registry/` files, replacing `serde_yaml`. |
| `mail-builder` | RFC-compliant MIME construction for Gmail helpers. |

**Dev-only dependencies**:
- `serial_test`: Used to serialize tests that touch global state like the credential store.
- `tempfile`: For isolated filesystem testing.

Sources: [crates/google-workspace-cli/Cargo.toml:32-81](), [CHANGELOG.md:16-18]()

---

## Build Profiles

The root `Cargo.toml` defines a `profile.dist` used for production binary distribution.

```toml
[profile.dist]
inherits = "release"
lto = "thin"
```

- **`inherits = "release"`**: Uses standard release optimizations.
- **`lto = "thin"`**: Enables Thin Link-Time Optimization to reduce binary size and improve performance while maintaining reasonable link times.

Sources: [Cargo.toml:19-23]()

---

## Node.js Tooling (`package.json`)

Node.js is used strictly for development lifecycle management. There is no JavaScript runtime code in the final binary.

- **`pnpm`**: The preferred package manager (v10.0.0).
- **`@changesets/cli`**: Manages the versioning and changelog generation via markdown files in `.changeset/`.
- **`lefthook`**: Manages git hooks to ensure linting and formatting are run before commits.
- **`provenance`**: Enabled in `publishConfig` to provide verifiable build chains for the npm package.

Sources: [package.json:25-32](), [package.json:53-56]()

---

## Data Directories (`skills/`, `registry/`)

### `skills/`
Contains auto-generated Markdown files (e.g., `skills/gws-drive/SKILL.md`). These are generated from Discovery Documents and service definitions. They are used by AI agents to understand the CLI's capabilities.

### `registry/`
Contains the configuration for the skills system. These files were migrated from YAML to **TOML** to improve security and reduce dependencies.
- `registry/personas.toml`: Definitions for agent personas.
- `registry/recipes.toml`: High-level workflow definitions.

Sources: [CHANGELOG.md:16-18]()

---

## `scripts/` Directory

Utility scripts for maintaining the repository and preparing releases.

| Script | Purpose |
|---|---|
| `scripts/version-sync.sh` | Propagates the `package.json` version to the CLI crate's `Cargo.toml`. |
| `scripts/tag-release.sh` | Automates the creation of Git tags for new releases. |
| `scripts/coverage.sh` | Generates code coverage reports using `cargo-llvm-cov`. |

Sources: [package.json:22-23](), [scripts/coverage.sh:1-35](), [CHANGELOG.md:75-79]()

---

# Page: CI Pipeline

# CI Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gemini/config.yaml](.gemini/config.yaml)
- [.gemini/style_guide.md](.gemini/style_guide.md)
- [.github/workflows/audit.yml](.github/workflows/audit.yml)
- [.github/workflows/automation.yml](.github/workflows/automation.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/policy.yml](.github/workflows/policy.yml)
- [.github/workflows/release-changesets.yml](.github/workflows/release-changesets.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [deny.toml](deny.toml)

</details>



This page documents the Continuous Integration (CI) infrastructure for the `gws` repository, primarily defined in [`.github/workflows/ci.yml:1-331`](). The pipeline ensures code quality, security policy compliance, and cross-platform compatibility for the Rust-based CLI.

---

## Triggers and Concurrency

The CI workflow is triggered on every push to the `main` branch and on every pull request targeting `main` [`.github/workflows/ci.yml:17-21`]().

To optimize runner usage, concurrency groups are defined based on the workflow name and the git reference. In-progress runs are cancelled for non-`main` branches when new commits are pushed [`.github/workflows/ci.yml:23-25`]().

---

## Pipeline Architecture

The pipeline is composed of several specialized jobs that execute in parallel where possible. The `smoketest` job is the only one with a strict dependency, requiring a successful `build-linux` artifact [`.github/workflows/ci.yml:256-258`]().

### Job Dependency & Data Flow

```mermaid
graph TD
    subgraph "Change Detection"
        CH["Detect Changes\n(dorny/paths-filter)"]
    end

    subgraph "Validation Jobs"
        T["test\n(cargo test)"]
        L["lint\n(rustfmt + clippy)"]
        D["deny\n(cargo-deny)"]
        PC["policy-check\n(Cargo.toml + changesets)"]
        SK["skills\n(drift detection)"]
        COV["coverage\n(llvm-cov)"]
        NX["nix\n(flake check)"]
    end

    subgraph "Build & Integration"
        BL["build-linux\n(x86_64)"]
        BM["build-matrix\n(arm/mac/win)"]
        ST["smoketest\n(Live API Exercises)"]
    end

    CH -- "rust: true" --> T
    CH -- "rust: true" --> L
    CH -- "rust: true" --> D
    CH -- "rust: true" --> PC
    CH -- "rust: true" --> SK
    CH -- "rust: true" --> COV
    CH -- "rust: true" --> BL
    CH -- "rust: true" --> BM
    CH -- "nix: true" --> NX

    BL -- "artifact: gws-linux-x86_64" --> ST
```

**Sources:** [`.github/workflows/ci.yml:32-258`]()

---

## Job Details

### 1. Detect Changes (`changes`)
Uses `dorny/paths-filter` to determine if subsequent jobs should run. It specifically looks for changes in Rust source files (`**/*.rs`), `Cargo.toml`, `build.rs`, and Nix configuration [`.github/workflows/ci.yml:33-54`]().

### 2. Test (`test`)
Executes `cargo test --workspace --verbose` on a matrix of `ubuntu-latest` and `macos-latest` [`.github/workflows/ci.yml:59-95`](). It utilizes `sccache` for compiler caching [`.github/workflows/ci.yml:73-87`]() and `rust-cache` for Cargo dependencies [`.github/workflows/ci.yml:88-92`]().

### 3. Lint (`lint`)
Ensures code adheres to style guidelines and best practices:
*   **Formatting:** Runs `cargo fmt --all -- --check` [`.github/workflows/ci.yml:145-151`]().
*   **Static Analysis:** Runs `cargo clippy --workspace -- -D warnings` to treat all lints as errors [`.github/workflows/ci.yml:152-154`]().

### 4. Cargo Deny (`deny`)
Uses `EmbarkStudios/cargo-deny-action` to enforce dependency policies [`.github/workflows/ci.yml:155-167`](). Configuration in `deny.toml` checks for:
*   **Advisories:** Known vulnerable crate versions using the `rustsec` database [`deny.toml:15-18`]().
*   **Licenses:** An allowlist including `Apache-2.0`, `MIT`, and `BSD` variants [`deny.toml:20-36`]().
*   **Bans:** Rejects wildcard dependencies and warns on multiple versions of the same crate [`deny.toml:38-42`]().

### 5. Policy Check (`policy-check`)
Enforces project-specific constraints defined in `.gemini/style_guide.md` and `AGENTS.md`:
*   **No Generated Crates:** Blocks the addition of `google-*` crates (e.g., `google-drive3`) in `Cargo.toml` because `gws` must remain dynamic [`.github/workflows/policy.yml:35-42`]().
*   **Changeset Requirement:** For PRs affecting Rust files, it verifies a `.changeset/*.md` file exists [`.github/workflows/policy.yml:44-57`]().
*   **Package Name Validation:** Ensures changesets use the correct NPM scope `@googleworkspace/cli` [`.github/workflows/policy.yml:58-67`]().

### 6. Skills Drift Detection (`skills`)
Verifies that the generated documentation and agent skills are up-to-date. It runs `cargo run -- generate-skills --output-dir skills` and checks for git diffs in the `skills/` directory [`.github/workflows/ci.yml:169-208`]().

### 7. Coverage (`coverage`)
Generates a code coverage report using `cargo-llvm-cov`.
*   **Toolchain:** Requires `llvm-tools-preview` [`.github/workflows/coverage.yml:36-39`]().
*   **Execution:** Runs `cargo llvm-cov --all-features --workspace --lcov --output-path lcov.info` [`.github/workflows/coverage.yml:46-47`]().
*   **Integration:** Uploads results to Codecov [`.github/workflows/coverage.yml:49-55`]().

### 8. Multi-Platform Build Matrix
Builds the release binary for five major targets to ensure cross-compilation remains functional:
*   `x86_64-unknown-linux-gnu` (Linux)
*   `aarch64-unknown-linux-gnu` (Linux ARM64, using `aarch64-linux-gnu-gcc` linker)
*   `x86_64-apple-darwin` (macOS Intel)
*   `aarch64-apple-darwin` (macOS Silicon)
*   `x86_64-pc-windows-msvc` (Windows)

**Sources:** [`.github/workflows/ci.yml:192-254`](), [`deny.toml:4-13`]()

---

## Smoketest Integration

The `smoketest` job is a critical integration test that runs the compiled Linux binary against live Google APIs [`.github/workflows/ci.yml:256-331`]().

### Execution Flow
1.  **Binary Retrieval:** Downloads the `gws-linux-x86_64` artifact built in the previous stage [`.github/workflows/ci.yml:271-274`]().
2.  **Credential Setup:** Decodes a base64-encoded service account key from `GOOGLE_CREDENTIALS_JSON` into `/tmp/credentials.json` [`.github/workflows/ci.yml:276-279`]().
3.  **API Exercises:** Executes a series of commands across multiple services:
    *   `drive files list` (with pagination check) [`.github/workflows/ci.yml:292-302`]().
    *   `gmail users messages list` [`.github/workflows/ci.yml:304-309`]().
    *   `calendar events list` [`.github/workflows/ci.yml:311-316`]().
    *   `slides presentations get` [`.github/workflows/ci.yml:318-323`]().
4.  **Error Handling:** Verifies that unknown services correctly exit with code 1 [`.github/workflows/ci.yml:325-327`]().
5.  **Cleanup:** Securely removes the credentials file [`.github/workflows/ci.yml:329-331`]().

**Sources:** [`.github/workflows/ci.yml:256-331`]()

---

## Automation & Auxiliary Workflows

Beyond `ci.yml`, the repository employs several automation workflows:

*   **`automation.yml`**: Handles automatic formatting (`cargo fmt`) on push [`.github/workflows/automation.yml:31-54`](), PR labeling via `actions/labeler` [`.github/workflows/automation.yml:55-64`](), and Gemini-powered code reviews [`.github/workflows/automation.yml:65-143`]().
*   **`release-changesets.yml`**: Orchestrates the release process using the `changesets/action`. It handles version syncing across `package.json` and `Cargo.toml` via `pnpm run version-sync` [`.github/workflows/release-changesets.yml:15-73`]().
*   **`audit.yml`**: Performs daily security audits of the dependency graph using `cargo-audit` [`.github/workflows/audit.yml:15-46`]().
*   **`stale.yml`**: Automatically closes inactive PRs after 72 hours of silence [`.github/workflows/stale.yml:15-37`]().
*   **`cla.yml`**: Manages Google Contributor License Agreement labeling based on check run outcomes [`.github/workflows/cla.yml:25-61`]().

### Automation Data Flow

```mermaid
graph LR
    subgraph "PR Events"
        OP["PR Opened"]
        SY["PR Synchronized"]
        RV["Review Submitted"]
    end

    subgraph "Automation Actions"
        LB["File Labeler\n(labeler.yml)"]
        GR["Gemini Review\n(automation.yml)"]
        CL["CLA Check\n(cla.yml)"]
    end

    OP --> LB
    SY --> GR
    RV --> GR
    OP --> CL
```

**Sources:** [`.github/workflows/automation.yml:1-143`](), [`.github/workflows/release-changesets.yml:1-73`](), [`.github/workflows/cla.yml:1-61`](), [`.github/workflows/audit.yml:1-46`](), [`.github/workflows/stale.yml:1-37`]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [crates/google-workspace-cli/README.md](crates/google-workspace-cli/README.md)
- [npm/.gitignore](npm/.gitignore)
- [npm/install.js](npm/install.js)
- [npm/package.json](npm/package.json)
- [npm/platform.js](npm/platform.js)
- [scripts/tag-release.sh](scripts/tag-release.sh)
- [scripts/version-sync.sh](scripts/version-sync.sh)

</details>



This page documents the end-to-end pipeline for versioning and releasing `gws` — from authoring a changeset on a feature branch through to multi-platform binary artifacts on GitHub and an npm package in the registry with provenance attestation.

---

## Overview

The release system is composed of three distinct stages that trigger each other automatically:

1.  **Changesets**: Contributors annotate PRs with semantic version intents; CI collects them into a "Release PR".
2.  **Version Sync**: When the Release PR is merged, `package.json`, `Cargo.toml`, and `Cargo.lock` are bumped atomically, and a Git tag is pushed.
3.  **Build & Publish**: The Git tag triggers a multi-platform build pipeline that produces binaries, generates installers, creates a GitHub Release, and publishes to the npm registry.

**Pipeline Overview Diagram:**

```mermaid
flowchart TD
    PR["Feature PR\n(.changeset/*.md)"]
    MainPush["Push to main"]
    ReleaseWorkflow[".github/workflows/release-changesets.yml\n(changesets/action)"]
    ReleasePR["Release PR\n(chore: release versions)"]
    MergeReleasePR["Merge Release PR"]
    VersionSync["scripts/version-sync.sh\n(pnpm changeset version\n+ awk Cargo.toml\n+ version-sync.sh)"]
    TagRelease["scripts/tag-release.sh\n(git tag v{VERSION}\ngit push origin v{VERSION})"]
    DistWorkflow[".github/workflows/release.yml\n(GitHub Actions)"]
    Artifacts["GitHub Release\n(binaries + installers)"]
    NPM["npm registry\n(wombat-dressing-room)"]

    PR -->|"merged to main"| MainPush
    MainPush --> ReleaseWorkflow
    ReleaseWorkflow -->|"pending changesets"| ReleasePR
    ReleasePR -->|"merged"| MergeReleasePR
    MergeReleasePR --> ReleaseWorkflow
    ReleaseWorkflow -->|"no pending changesets"| VersionSync
    VersionSync --> TagRelease
    TagRelease -->|"v*.*.* tag pushed"| DistWorkflow
    DistWorkflow --> Artifacts
    DistWorkflow --> NPM
```

Sources: [.github/workflows/release.yml:1-17](), [scripts/version-sync.sh:1-50](), [scripts/tag-release.sh:1-18]()

---

## Stage 1 — Changesets

Every PR that modifies the project must include a changeset file under `.changeset/`. This is enforced by CI policy checks. A changeset file follows the `@changesets/cli` format:

```markdown
---
"@googleworkspace/cli": patch
---

Brief description of the change
```

| Bump type | When to use |
|-----------|-------------|
| `patch`   | Bug fixes, dependency updates, internal chores |
| `minor`   | New features (non-breaking) |
| `major`   | Breaking changes |

---

## Stage 2 — Release PR and Version Bump

The release workflow uses `changesets/action` to manage the lifecycle. When changesets are present on `main`, the action opens or updates a "Release PR". When that PR is merged, the action executes the custom versioning and publishing scripts.

### `version-sync.sh`

The `version-sync.sh` script is the core of the version propagation logic. It ensures that the version defined by the changeset is applied across the entire polyglot workspace.

1.  **Changeset Consumption**: Runs `pnpm changeset version` to update `package.json` [scripts/version-sync.sh:8]().
2.  **Version Extraction**: Reads the new version from the root `package.json` [scripts/version-sync.sh:11]().
3.  **Rust Workspace Update**: Iterates through `crates/*/Cargo.toml` and uses `awk` to update the `version` field specifically within the `[package]` section [scripts/version-sync.sh:15-23]().
4.  **Dependency Sync**: Updates internal crate dependencies (e.g., `google-workspace-cli` depending on `google-workspace`) to match the new version [scripts/version-sync.sh:26-27]().
5.  **NPM Installer Sync**: Updates the version in `npm/package.json` [scripts/version-sync.sh:30-34]().
6.  **Lockfile Generation**: Runs `cargo generate-lockfile` to ensure `Cargo.lock` is consistent [scripts/version-sync.sh:37]().
7.  **Skill Regeneration**: Runs `cargo run -- generate-skills` so that the generated markdown skills reflect the new CLI version [scripts/version-sync.sh:45]().

### `tag-release.sh`

The `tag-release.sh` script acts as the "publish" command for the changeset action. Instead of publishing to a registry directly, it creates the Git tag that triggers the final build pipeline.

1.  Reads the version from `package.json` [scripts/tag-release.sh:7]().
2.  Checks for existing tags on `origin` to ensure idempotency [scripts/tag-release.sh:10-13]().
3.  Creates and pushes the `v<VERSION>` tag [scripts/tag-release.sh:16-17]().

**Version Propagation Sequence:**

```mermaid
sequenceDiagram
    participant CS as "changesets/action"
    participant VSH as "scripts/version-sync.sh"
    participant Cargo as "Cargo.toml / Cargo.lock"
    participant NPM as "npm/package.json"
    participant Skills as "skills/*.md"

    CS->>VSH: "Executes version-sync.sh"
    VSH->>VSH: "pnpm changeset version"
    VSH->>Cargo: "awk rewrite [package].version"
    VSH->>Cargo: "cargo generate-lockfile"
    VSH->>NPM: "node rewrite version"
    VSH->>Skills: "cargo run -- generate-skills"
    VSH->>CS: "git add changed files"
    CS->>CS: "Commit & Push to Release PR"
```

Sources: [scripts/version-sync.sh:1-50](), [scripts/tag-release.sh:1-18]()

---

## Stage 3 — Build and Artifact Distribution

The `release.yml` workflow triggers on new tags matching `v*` [.github/workflows/release.yml:14-16](). It manages a complex build matrix to produce optimized binaries for all supported platforms.

### Build Matrix and Cross-Compilation

The workflow builds for 7 distinct targets using a mix of native runners and `cross` for Linux cross-compilation [.github/workflows/release.yml:42-70]().

| Target | Runner | Archive | Method |
|--------|--------|---------|--------|
| `aarch64-apple-darwin` | `macos-latest` | `tar.gz` | `cargo build` |
| `x86_64-apple-darwin` | `macos-latest` | `tar.gz` | `cargo build` |
| `aarch64-unknown-linux-gnu` | `ubuntu-latest` | `tar.gz` | `cross build` |
| `aarch64-unknown-linux-musl` | `ubuntu-latest` | `tar.gz` | `cross build` |
| `x86_64-unknown-linux-gnu` | `ubuntu-latest` | `tar.gz` | `cargo build` |
| `x86_64-unknown-linux-musl` | `ubuntu-latest` | `tar.gz` | `cross build` |
| `x86_64-pc-windows-msvc` | `windows-latest` | `zip` | `cargo build` |

Sources: [.github/workflows/release.yml:42-70](), [.github/workflows/release.yml:82-89]()

### Packaging and Provenance

For each target, the workflow:
1.  Builds the binary in `--release` mode with `--locked` dependencies [.github/workflows/release.yml:85-87]().
2.  Stages the binary alongside `LICENSE`, `README.md`, and `CHANGELOG.md` [.github/workflows/release.yml:96-97]().
3.  Calculates a `SHA256` checksum [.github/workflows/release.yml:99, 110]().
4.  **Attestation**: Generates build provenance using `actions/attest-build-provenance` to provide a verifiable link between the GitHub Actions run and the uploaded artifact [.github/workflows/release.yml:113-118]().

### GitHub Release Creation

The `release` job aggregates all binaries and checksums [.github/workflows/release.yml:133-137](). It creates a GitHub Release with:
*   Automatic release notes generation [.github/workflows/release.yml:183]().
*   A custom "Installation" header providing `curl` and `PowerShell` snippets [.github/workflows/release.yml:148-177]().
*   Prerelease flagging if the version contains a hyphen (e.g., `0.22.3-beta.1`) [.github/workflows/release.yml:34-38, 144-146]().

---

## Stage 4 — NPM Registry Publication

The `@googleworkspace/cli` package on npm is a "wrapper" package that handles the download of the correct platform-specific binary during installation.

### NPM Publication Workflow

The `publish-npm` job runs after the GitHub Release is finalized [.github/workflows/release.yml:187-188]().
*   It publishes from the `npm/` directory [.github/workflows/release.yml:200]().
*   It uses **Provenance Attestation** (`provenance: true`) to link the npm package to the source repository and build workflow [npm/package.json:46]().
*   The registry is configured to `https://wombat-dressing-room.appspot.com` [npm/package.json:47]().

### The NPM Installer (`install.js`)

When a user runs `npm install -g @googleworkspace/cli`, the following happens:
1.  **Platform Detection**: `npm/platform.js` maps the Node.js `os.type()` and `os.arch()` to the corresponding Rust target triple [npm/platform.js:15-45](). It also detects `musl` vs `glibc` on Linux [npm/platform.js:47-61]().
2.  **Download**: `npm/install.js` fetches the binary archive from the GitHub Release URL corresponding to the package version [npm/install.js:19-22, 102-105]().
3.  **Verification**: It downloads the `.sha256` file and verifies the integrity of the downloaded archive before extraction [npm/install.js:135-148]().
4.  **Extraction**: It extracts the archive (`tar` on Unix, `Expand-Archive` on Windows) to a local `bin/` directory [npm/install.js:76-100]().
5.  **Execution**: The `run.js` script (defined as the `gws` bin in `package.json`) simply spawns the downloaded native binary [npm/package.json:15-17]().

**NPM Installation Logic:**

```mermaid
flowchart TD
    Install["npm install -g @googleworkspace/cli"]
    PostInstall["node install.js"]
    Detect["platform.js: getPlatform()"]
    Download["fetch(GitHub Release Asset)"]
    Verify["crypto.createHash('sha256')"]
    Extract["extract(archive, ./bin)"]
    VersionFile["write .version file"]

    Install --> PostInstall
    PostInstall --> Detect
    Detect --> Download
    Download --> Verify
    Verify -->|"Match"| Extract
    Extract --> VersionFile
    Verify -->|"Mismatch"| Fail["Throw Checksum Error"]
```

Sources: [npm/install.js:102-165](), [npm/platform.js:1-87](), [npm/package.json:1-80]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [flake.lock](flake.lock)
- [package.json](package.json)
- [skills/gws-shared/SKILL.md](skills/gws-shared/SKILL.md)
- [skills/gws-sheets-read/SKILL.md](skills/gws-sheets-read/SKILL.md)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within the `gws` (Google Workspace CLI) repository. It is intended to help onboarding engineers understand the mental model and implementation details of the system.

## Core Concepts

### Discovery Service
The Google API Discovery Service is the source of truth for the CLI's command surface. Instead of hard-coding every API method, `gws` fetches a **Discovery Document** (a JSON description of a REST API) and generates a `clap::Command` tree at runtime [crates/google-workspace-cli/src/main.rs:17-20]().

*   **Implementation**: `crates/google-workspace/src/discovery.rs` defines the `RestDescription` and `RestMethod` structs used to deserialize these documents [crates/google-workspace/src/discovery.rs:30-31]().
*   **Data Flow**: `crates/google-workspace-cli/src/main.rs` identifies the service, calls `discovery::fetch_discovery_document`, and passes the result to `commands::build_cli` [crates/google-workspace-cli/src/main.rs:152-159]().

### Two-Phase Argument Parsing
Because the CLI's available flags and subcommands depend on which Google service is being called, the binary performs parsing in two distinct steps [AGENTS.md:40-44]().

1.  **Phase 1**: Extract the service name (e.g., `drive`, `gmail`) from `std::env::args` [crates/google-workspace-cli/src/main.rs:63-100]().
2.  **Phase 2**: Fetch the schema for that service and use it to build a dynamic `clap::Command` tree for final parsing [crates/google-workspace-cli/src/main.rs:158-166]().

### Discovery-to-Code Mapping

The following diagram illustrates how natural language CLI commands are mapped to internal code entities through the Discovery-driven architecture.

**Command Resolution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["'gws drive files list'"]
    end

    subgraph "Code Entity Space"
        Main["crates/google-workspace-cli/src/main.rs::run()"]
        Discovery["crates/google-workspace/src/discovery.rs::fetch_discovery_document()"]
        CmdBuilder["crates/google-workspace-cli/src/commands.rs::build_cli()"]
        Executor["crates/google-workspace-cli/src/executor.rs::execute_method()"]
        
        UserCmd -->|"1. Identify Service"| Main
        Main -->|"2. Fetch JSON"| Discovery
        Discovery -->|"3. Return RestDescription"| CmdBuilder
        CmdBuilder -->|"4. Construct clap::Command"| Main
        Main -->|"5. Dispatch"| Executor
    end
```
Sources: [crates/google-workspace-cli/src/main.rs:62-175](), [crates/google-workspace/src/discovery.rs:30-31](), [AGENTS.md:40-44]()

---

## Technical Terms & Jargon

### Helper
A "Helper" is a specialized Rust module that provides high-level, opinionated subcommands (prefixed with `+`) that wrap standard Discovery methods to simplify complex tasks (e.g., `+send`, `+read`, `+upload`) [crates/google-workspace-cli/src/main.rs:204-207]().

*   **Registration**: Helpers are defined in `crates/google-workspace-cli/src/helpers/` and registered in `crates/google-workspace-cli/src/helpers/mod.rs`.
*   **Trait**: Helpers implement a `handle` function that intercepts the execution flow before the generic `executor` takes over [crates/google-workspace-cli/src/main.rs:204-210]().

### Model Armor
An optional security layer that sanitizes API responses to prevent LLM prompt injection or data leakage when the CLI is used by AI agents [crates/google-workspace-cli/src/executor.rs:18-19]().

*   **Config**: Controlled via `--sanitize` or `GOOGLE_WORKSPACE_CLI_SANITIZE_TEMPLATE` [crates/google-workspace-cli/src/main.rs:191-201]().
*   **Modes**: `Warn` (logs violations) or `Block` (prevents output) [crates/google-workspace-cli/src/main.rs:197-199]().

### NDJSON (Newline Delimited JSON)
The format used for paginated output when `--page-all` is active. Each page of results is printed as a single JSON object followed by a newline, allowing consumers like `jq` to process streams efficiently [README.md:103-105]().

### Skill
A "Skill" is a Markdown file (`SKILL.md`) generated from the Discovery Document that provides an LLM agent with a description of a service's capabilities and example commands [crates/google-workspace-cli/src/generate_skills.rs:32-33]().

---

## Internal Components

### Credential Store
The system responsible for managing OAuth2 tokens and client secrets. It uses AES-256-GCM encryption for "at-rest" security [README.md:123-125]().

*   **Keyring**: It attempts to use the OS keyring for the encryption key, strictly using native OS keychain on macOS and Windows [CHANGELOG.md:38-41]().
*   **Code**: `crates/google-workspace-cli/src/credential_store.rs` handles the file-level encryption [crates/google-workspace-cli/src/main.rs:26]().

### Executor
The engine that performs the actual HTTP communication with Google APIs [crates/google-workspace-cli/src/executor.rs:15-19]().

*   **Function**: `execute_method` is the primary entry point [crates/google-workspace-cli/src/executor.rs:256]().
*   **Responsibilities**: Handles `multipart` uploads, response validation against schema, and the auto-pagination loop [crates/google-workspace-cli/src/executor.rs:15-19]().

### Execution Pipeline

The diagram below shows the data flow from a validated command to an HTTP request.

**Request Execution Pipeline**
```mermaid
graph LR
    subgraph "Input Processing"
        Validate["parse_and_validate_inputs()"]
        BuildURL["build_url()"]
    end

    subgraph "HTTP Layer"
        BuildReq["build_http_request()"]
        Client["crates/google-workspace/src/client.rs::send_with_retry()"]
    end

    subgraph "Output"
        Format["crates/google-workspace-cli/src/formatter.rs::format_value()"]
    end

    Validate --> BuildURL
    BuildURL --> BuildReq
    BuildReq --> Client
    Client --> Format
```
Sources: [crates/google-workspace-cli/src/executor.rs:95-157](), [crates/google-workspace-cli/src/executor.rs:161-210](), [crates/google-workspace/src/client.rs:108-112]()

---

## Abbreviations

| Abbreviation | Meaning | Context |
| :--- | :--- | :--- |
| **ADC** | Application Default Credentials | Fallback auth mechanism using `gcloud` or environment-defined service accounts [crates/google-workspace-cli/src/auth.rs:48-58](). |
| **CWD** | Current Working Directory | Used in path validation to ensure files are read/written within the safe project scope [crates/google-workspace/src/validate.rs:47-49](). |
| **GWS** | Google Workspace | The target ecosystem for the CLI [crates/google-workspace-cli/src/main.rs:15](). |
| **MCP** | Model Context Protocol | Integration surface for exposing tools to AI assistants; handled via skills in this repo [README.md:195-200](). |
| **TOCTOU** | Time-of-check to time-of-use | A race condition vulnerability the CLI mitigates during atomic file writes [CHANGELOG.md:53-61](). |

Sources: [crates/google-workspace-cli/src/auth.rs:48-58](), [crates/google-workspace/src/validate.rs:47-49](), [crates/google-workspace-cli/src/main.rs:15](), [CHANGELOG.md:53-61](), [README.md:195-200]()