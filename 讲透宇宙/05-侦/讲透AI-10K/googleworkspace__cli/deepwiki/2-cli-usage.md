<!-- source: DeepWiki mcp.deepwiki.com · repo googleworkspace/cli · page 2 CLI Usage · fetched 2026-11-19 -->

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

