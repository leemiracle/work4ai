<!-- source: DeepWiki mcp.deepwiki.com · repo code-yeongyu/oh-my-openagent · page 7 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.ru.md](README.ru.md)
- [README.zh-cn.md](README.zh-cn.md)
- [assets/oh-my-opencode.schema.json](assets/oh-my-opencode.schema.json)
- [bin/oh-my-opencode.js](bin/oh-my-opencode.js)
- [bin/oh-my-opencode.test.ts](bin/oh-my-opencode.test.ts)
- [bin/platform.d.ts](bin/platform.d.ts)
- [bin/platform.js](bin/platform.js)
- [bin/platform.test.ts](bin/platform.test.ts)
- [docs/examples/coding-focused.jsonc](docs/examples/coding-focused.jsonc)
- [docs/examples/default.jsonc](docs/examples/default.jsonc)
- [docs/examples/planning-focused.jsonc](docs/examples/planning-focused.jsonc)
- [docs/guide/agent-model-matching.md](docs/guide/agent-model-matching.md)
- [docs/guide/installation.md](docs/guide/installation.md)
- [docs/guide/orchestration.md](docs/guide/orchestration.md)
- [docs/guide/overview.md](docs/guide/overview.md)
- [docs/reference/configuration.md](docs/reference/configuration.md)
- [docs/reference/features.md](docs/reference/features.md)
- [docs/reference/omo-json.md](docs/reference/omo-json.md)
- [postinstall.mjs](postinstall.mjs)
- [postinstall.test.ts](postinstall.test.ts)
- [script/build-schema-document.ts](script/build-schema-document.ts)
- [script/build-schema.test.ts](script/build-schema.test.ts)
- [script/build-schema.ts](script/build-schema.ts)
- [script/script-typecheck.test.ts](script/script-typecheck.test.ts)

</details>



This page provides a high-level overview of installation across harnesses for `oh-my-openagent` (also known as `oh-my-opencode`). It connects the available editions to provider authentication, configuration, platform binaries, troubleshooting, MCP OAuth, and OmO Native migration. For step-by-step instructions and implementation details, see the child pages below. [docs/guide/installation.md:3-11]()

Sources: [docs/guide/installation.md:3-11]()

---

## 1. Installation Editions Overview

The project offers two plugin editions and one standalone edition: **Ultimate** for OpenCode, **Light** for Codex CLI, and **OmO Native**, installed as `omo-ai`. Ultimate and Light load into an existing host; OmO Native is a standalone command with OMO built in. Choose based on the harness you use, or install both plugin editions if you want OMO available in either host. [docs/guide/installation.md:5-11]()

| Edition | Host or runtime | Install entry point |
| --- | --- | --- |
| Ultimate | OpenCode | `bunx oh-my-openagent install` |
| Light | Codex CLI | `npx lazycodex-ai install` |
| Both plugin editions | OpenCode and Codex CLI | `bunx oh-my-openagent install --platform=both` |
| OmO Native | Standalone `omo` command | `curl` installer or `omo-ai` package |

The native installer supports shell-script installation and package-manager installation; the README identifies `omo-ai` as the package name and distinguishes it from the unrelated npm package named `omo`. For edition selection and installer options, see [CLI Installation](#7.1) and [OmO Native Setup and Migration](#7.6). [docs/guide/installation.md:12-29](), [README.md:52-63]()

Sources: [docs/guide/installation.md:5-29](), [README.md:52-63]()

---

## 2. Quick Start & CLI Workflows

The install path depends on the selected edition: the plugin installers configure a host, while the native installer provides the standalone `omo` command. The OpenCode/Codex guide describes installer choices and managed installation targets; the README gives the native install entry points. [docs/guide/installation.md:12-27](), [README.md:52-63]()

### Installation Flow: User Commands and Code Entities

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        "Choose OpenCode" --> "bunx oh-my-openagent install"
        "Choose Codex CLI" --> "npx lazycodex-ai install"
        "Choose standalone OmO" --> "curl installer or omo-ai"
    end

    subgraph "Code Entity Space"
        "bunx oh-my-openagent install" --> "omo-agent-toolkit CLI"
        "npx lazycodex-ai install" --> "lazycodex-ai installer"
        "curl installer or omo-ai" --> "omo command"
        "omo command" --> "omo setup"
        "omo command" --> "omo doctor"
    end
```

The diagram summarizes documented user-facing commands and names; it does not imply that every command maps to a specific internal function. `omo setup` is the migration entry point described for users coming from OpenCode or LazyCodex, and `omo doctor` reports provider task-category availability and remnants of an earlier install. For installer modes and command behavior, see [CLI Installation](#7.1) and [OmO Native Setup and Migration](#7.6). [docs/guide/installation.md:12-27](), [README.md:66-67]()

Sources: [docs/guide/installation.md:12-27](), [README.md:66-67]()

---

## 3. Configuration & Migration Pipeline

The harnesses share a unified `omo.jsonc` configuration surface. User configuration lives at `~/.omo/omo.jsonc`; project configuration can live in `.omo/omo.jsonc`, with nearer project layers taking precedence. Harness-specific blocks and profiles provide further resolution layers. [docs/reference/configuration.md:3](), [docs/reference/configuration.md:47-61]()

A migration engine imports legacy configuration files rather than reading them at runtime. OmO Native’s `omo setup` also supports migration from OpenCode or LazyCodex, including provider keys, custom providers, MCP servers, skills, and model choices. See [OmO Native Setup and Migration](#7.6) for migration coverage and the setup plan/apply flow. [docs/reference/configuration.md:105-110](), [README.md:66-67]()

### Configuration and Migration: User Intent to Code Entities

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        "Configure OMO across harnesses" --> "omo.jsonc"
        "Migrate legacy configuration" --> "Migration engine"
        "Continue from OpenCode or LazyCodex" --> "omo setup"
    end

    subgraph "Code Entity Space"
        "omo.jsonc" --> "resolveOmoConfigPaths"
        "resolveOmoConfigPaths" --> "loader.ts"
        "Migration engine" --> "legacy configuration import"
        "omo setup" --> "providers, MCP servers, skills, model choices"
    end
```

The configuration reference names `resolveOmoConfigPaths` and the loader as part of configuration path resolution, and documents the migration engine’s role in importing legacy files. [docs/reference/omo-json.md:7-12](), [docs/reference/omo-json.md:39-48](), [docs/reference/configuration.md:105-110]()

Sources: [docs/reference/omo-json.md:7-12](), [docs/reference/omo-json.md:39-48](), [docs/reference/configuration.md:105-110](), [README.md:66-67]()

---

## 4. Provider Authentication & Platform Binaries

Provider authentication is a separate setup concern from installing the harness: credentials determine which providers and models are available after installation. The native `omo doctor` command reports which task categories connected providers can run. For provider-specific login and credential storage, see [Provider Authentication](#7.2). [README.md:66-67]()

Platform-specific binaries and runtime selection are covered separately from the harness install choices. See [Platform Binaries](#7.3) for package variants and platform selection; see [Troubleshooting Installation](#7.4) for installation checks and common issues. [docs/guide/installation.md:12-27]()

### Authentication and Platform Setup: User Intent to Code Entities

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        "Connect a model provider" --> "Provider authentication"
        "Install for this OS and CPU" --> "Platform binary selection"
        "Check provider task availability" --> "omo doctor"
    end

    subgraph "Code Entity Space"
        "Provider authentication" --> "auth.json"
        "Platform binary selection" --> "bin/platform.js"
        "omo doctor" --> "provider and category diagnostics"
    end
```

This diagram associates setup topics with the documented authentication store and platform-selection module; detailed behavior and supported cases are deferred to the child pages. [docs/guide/installation.md:3](), [README.md:66-67]()

Sources: [docs/guide/installation.md:3](), [README.md:66-67]()

---

## 5. Troubleshooting & MCP OAuth Authentication

Use the installation troubleshooting guide for common setup failures and verification steps. The README identifies `omo doctor` as a way to inspect provider task-category availability and leftovers from an earlier installation. [README.md:66-67]()

MCP OAuth is a distinct authentication path for MCP servers. The child page covers the OAuth 2.0, PKCE, and Dynamic Client Registration flow, along with related commands and token handling. For details, see [MCP OAuth Authentication](#7.5). [docs/reference/configuration.md:27-29]()

Sources: [README.md:66-67](), [docs/reference/configuration.md:27-29]()

---

## 6. Child Pages

- [CLI Installation](#7.1) — OpenCode and Codex installation, TUI and non-interactive modes, `--platform`, configuration generation, `omo-agent-toolkit`, and `omo-ai`.
- [Provider Authentication](#7.2) — Provider API keys and subscription authentication, credential storage, and `omo` login flows.
- [Platform Binaries](#7.3) — Platform packages, binary variants and selection, postinstall behavior, and development binaries.
- [Troubleshooting Installation](#7.4) — Common installation issues, binary errors, verification, doctor checks, and known issues.
- [MCP OAuth Authentication](#7.5) — OAuth 2.0, PKCE, and DCR for MCP servers, including commands and token handling.
- [OmO Native Setup and Migration](#7.6) — Standalone `omo-ai`, setup and migration, harness detection, imported assets, JSONC editing, launcher, and doctor.

Sources: [docs/guide/installation.md:3-29](), [docs/reference/configuration.md:43-110](), [README.md:52-69]()

---

