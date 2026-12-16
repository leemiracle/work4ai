<!-- source: DeepWiki mcp.deepwiki.com · repo googleworkspace/cli · page 7 Glossary · fetched 2026-11-19 -->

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