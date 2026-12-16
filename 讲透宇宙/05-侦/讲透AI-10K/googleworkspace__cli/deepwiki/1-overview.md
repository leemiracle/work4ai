<!-- source: DeepWiki mcp.deepwiki.com · repo googleworkspace/cli · page 1 Overview · fetched 2026-11-19 -->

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

