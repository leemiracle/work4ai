# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/release.yml](.github/release.yml)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docker/wolfi/payload/native-sources.json](docker/wolfi/payload/native-sources.json)
- [evals/triage-finding/package.json](evals/triage-finding/package.json)
- [evals/triage-finding/pnpm-lock.yaml](evals/triage-finding/pnpm-lock.yaml)
- [plugins/codex-security/mcp-app/package.json](plugins/codex-security/mcp-app/package.json)
- [plugins/codex-security/mcp-app/pnpm-lock.yaml](plugins/codex-security/mcp-app/pnpm-lock.yaml)
- [sdk/typescript/AGENTS.md](sdk/typescript/AGENTS.md)
- [sdk/typescript/README.md](sdk/typescript/README.md)
- [sdk/typescript/docs/cli.md](sdk/typescript/docs/cli.md)
- [sdk/typescript/docs/hosted-scans.md](sdk/typescript/docs/hosted-scans.md)
- [sdk/typescript/package.json](sdk/typescript/package.json)
- [sdk/typescript/pnpm-lock.yaml](sdk/typescript/pnpm-lock.yaml)
- [sdk/typescript/pnpm-workspace.yaml](sdk/typescript/pnpm-workspace.yaml)
- [sdk/typescript/scripts/check-package.mjs](sdk/typescript/scripts/check-package.mjs)
- [sdk/typescript/src/api.ts](sdk/typescript/src/api.ts)
- [sdk/typescript/src/cli.ts](sdk/typescript/src/cli.ts)
- [sdk/typescript/src/hosted-scan.ts](sdk/typescript/src/hosted-scan.ts)
- [sdk/typescript/src/scan-executor.ts](sdk/typescript/src/scan-executor.ts)
- [sdk/typescript/tests-ts/api.test.ts](sdk/typescript/tests-ts/api.test.ts)
- [sdk/typescript/tests-ts/cli-authentication.test.ts](sdk/typescript/tests-ts/cli-authentication.test.ts)
- [sdk/typescript/tests-ts/cli-patch.test.ts](sdk/typescript/tests-ts/cli-patch.test.ts)
- [sdk/typescript/tests-ts/cli-skills.test.ts](sdk/typescript/tests-ts/cli-skills.test.ts)
- [sdk/typescript/tests-ts/cli-verify-fix.test.ts](sdk/typescript/tests-ts/cli-verify-fix.test.ts)
- [sdk/typescript/tests-ts/cli.test.ts](sdk/typescript/tests-ts/cli.test.ts)
- [sdk/typescript/tests-ts/hosted-scan.test.ts](sdk/typescript/tests-ts/hosted-scan.test.ts)
- [sdk/typescript/tests-ts/package-tar-listing.test.ts](sdk/typescript/tests-ts/package-tar-listing.test.ts)

</details>



Codex Security is an advanced security analysis platform designed for agentic security scanning, validation, and remediation of source code repositories [README.md:1-5](). It is delivered as a TypeScript SDK and a command-line interface (`cs` / `codex-security`) that orchestrates specialized analysis engines [sdk/typescript/package.json:34-37](), [sdk/typescript/README.md:3-6]().

The major components of the platform include the TypeScript SDK and CLI (`sdk/typescript`) [sdk/typescript/package.json:2-4](), the bundled `codex-security` plugin featuring Model Context Protocol (MCP) applications and Python execution scripts [sdk/typescript/package.json:42-60](), a persistent SQLite workbench database for state and scan history, a dedicated GitHub Action (`github-action`) [README.md:10](), and a secure container deployment image [README.md:21-22]().

## System Architecture

Codex Security bridges high-level developer workflows with a low-level execution engine that manages sandbox permissions, credential homes, and agentic reasoning loops [sdk/typescript/README.md:76-79]().

### Conceptual Mapping: Natural Language to Code Entities

The following diagram bridges natural language security concepts to specific code entities and files within the monorepo.

**Concept to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User / Developer"]
        B["Security Scan"]
        C["Vulnerability Finding"]
        D["Authentication"]
    end

    subgraph "Code Entity Space"
        A -->|invokes| E["codex-security CLI"]
        E -->|instantiates| F["CodexSecurity Class"]
        F -->|manages| G["ScanTarget"]
        G -->|points to| H["Repository / Diff"]
        
        F -->|triggers| I["_bundled_plugin"]
        I -->|defines| J["Scan Skills"]
        J -->|outputs| K["FindingsDocument"]
        
        F -->|verifies| L["CodexLoginHandle"]
    end

    style E stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
    style K stroke-dasharray: 5 5
```
Sources: [sdk/typescript/README.md:29-44](), [sdk/typescript/_bundled_plugin/.codex-plugin/plugin.json:1-20]()

### Component Interaction

The runtime bootstrap process connects the TypeScript orchestrator (`runtime.ts`) with the bundled plugin and database persistence layers [sdk/typescript/src/api.ts:165-173]().

**System Interaction Flow**
```mermaid
sequenceDiagram
    participant U as "User / CLI"
    participant SDK as "CodexSecurity Class"
    participant RT as "runtime.ts"
    participant PL as "_bundled_plugin (Python)"
    participant DB as "Workbench (SQLite)"

    U->>SDK: run(target, options)
    SDK->>RT: bootstrapPlugin()
    RT->>PL: execute skill (e.g. security-scan)
    PL->>PL: normalize_candidates.py
    PL->>DB: register-cli-scan
    PL->>PL: finalize_scan_contract.py
    PL-->>SDK: return ScanResult
    SDK-->>U: Output Findings/SARIF
```
Sources: [sdk/typescript/README.md:32-44](), [sdk/typescript/_bundled_plugin/.codex-plugin/plugin.json:18-20](), [sdk/typescript/README.md:85]()

## Key Components and Wiki Navigation

The wiki is organized into major functional areas. Since this is a parent page, high-level summaries are provided below with pointers to detailed child pages:

- [Getting Started](#1.1) — Installation prerequisites, authentication options (ChatGPT login, API key, device auth, Bedrock), first scan walkthrough, and sample applications (`invoice-desk`, `security-workflow-sample`, `custom-validation`, `normalized-import`) [sdk/typescript/docs/cli.md:63-156](), [sdk/typescript/README.md:8-37](). For details, see [Getting Started](#1.1).
- [Repository Structure and Build System](#1.2) — Monorepo layout (`sdk/typescript`, `plugins/codex-security`, `github-action`, `docker`, `evals`, `examples`), pnpm workspaces, the TypeScript compilation pipeline, `plugin-files.json` manifest packaging (`build-plugin.mjs`), and Rust native module integration [sdk/typescript/package.json:62-85](), [sdk/typescript/scripts/check-package.mjs:1-46](). For details, see [Repository Structure and Build System](#1.2).
- [Project Configuration](#1.3) — Declarative project configuration files (YAML/JSON), `project-config.schema.json` validation using Zod and Ajv, `resolveScanSettings`, and provenance tracking across default, legacy, project, and CLI sources [sdk/typescript/package.json:31-33](). For details, see [Project Configuration](#1.3).

Sources: [sdk/typescript/package.json:1-129](), [sdk/typescript/README.md:1-85]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agent-workflows.md](docs/agent-workflows.md)
- [docs/bedrock.md](docs/bedrock.md)
- [docs/plugin-connectors.md](docs/plugin-connectors.md)
- [examples/README.md](examples/README.md)
- [examples/github-actions/README.md](examples/github-actions/README.md)
- [examples/invoice-desk/README.md](examples/invoice-desk/README.md)
- [examples/invoice-desk/walkthrough.md](examples/invoice-desk/walkthrough.md)
- [sdk/typescript/README.md](sdk/typescript/README.md)
- [sdk/typescript/docs/cli.md](sdk/typescript/docs/cli.md)
- [sdk/typescript/scripts/check-package.mjs](sdk/typescript/scripts/check-package.mjs)
- [sdk/typescript/src/api.ts](sdk/typescript/src/api.ts)
- [sdk/typescript/src/auth.ts](sdk/typescript/src/auth.ts)
- [sdk/typescript/src/cli.ts](sdk/typescript/src/cli.ts)
- [sdk/typescript/tests-ts/api.test.ts](sdk/typescript/tests-ts/api.test.ts)
- [sdk/typescript/tests-ts/auth.test.ts](sdk/typescript/tests-ts/auth.test.ts)
- [sdk/typescript/tests-ts/cli-authentication.test.ts](sdk/typescript/tests-ts/cli-authentication.test.ts)
- [sdk/typescript/tests-ts/cli-patch.test.ts](sdk/typescript/tests-ts/cli-patch.test.ts)
- [sdk/typescript/tests-ts/cli-skills.test.ts](sdk/typescript/tests-ts/cli-skills.test.ts)
- [sdk/typescript/tests-ts/cli-verify-fix.test.ts](sdk/typescript/tests-ts/cli-verify-fix.test.ts)
- [sdk/typescript/tests-ts/cli.test.ts](sdk/typescript/tests-ts/cli.test.ts)
- [sdk/typescript/tests-ts/package-tar-listing.test.ts](sdk/typescript/tests-ts/package-tar-listing.test.ts)

</details>



Codex Security is a security analysis platform that uses generative AI to find, validate, and remediate vulnerabilities. This page covers the initial setup, authentication workflows (including ChatGPT login, API keys, device authorization, and Bedrock), first scan walkthrough, and pointers to examples and sample applications.

## Purpose and Scope

This document details the installation prerequisites, credential configuration, and bootstrap routines required to execute your first repository scan using either the `codex-security` CLI (or its short alias `cs`) [sdk/typescript/docs/cli.md:3-6]() or the TypeScript SDK (`CodexSecurity`) [README.md:9-10](). It also outlines the pointer paths for reference implementations like `invoice-desk`, `security-workflow-sample`, `custom-validation`, and `normalized-import`.

---

## Prerequisites

Before installing, ensure your environment meets the following operating system and toolchain requirements:

| Requirement | Version / Spec | Notes |
| :--- | :--- | :--- |
| **Node.js** | 22.13.0+ within 22.x, 24.x, or 26.x | Required for the CLI, TypeScript runtime, and worker execution. [README.md:39-40]() |
| **Python** | 3.10+ | Required for running underlying plugin scripts and workbench database helpers. [README.md:39-40]() |
| **Operating System** | macOS, Linux, or Windows | Native modules and POSIX permission checks (or Windows equivalent ACLs) are enforced. [README.md:10]() |

*Note: If using Python 3.10, the `tomli` package must be installed for TOML parsing.* [README.md:39-40]()

Sources: [README.md:39-40](), [sdk/typescript/README.md:10-12]()

---

## Installation

The package is distributed via npm as `@openai/codex-security`. You can install it globally to access the `codex-security` and `cs` command-line interfaces, or locally as a project dependency for the TypeScript SDK [README.md:42-47, 106-110]().

```bash
# Global CLI installation
npm install --global @openai/codex-security

# Local SDK installation
npm install @openai/codex-security
```

Sources: [README.md:42-47, 106-110](), [sdk/typescript/README.md:13-28]()

---

## Authentication

Codex Security supports multiple authentication workflows, including ChatGPT login, device code flow, environment API keys, and AWS Bedrock credentials.

### 1. Interactive Sign-In (`login`)
For local interactive use, sign in with ChatGPT:
```bash
codex-security login
```
[sdk/typescript/docs/cli.md:68]()

### 2. Device Code Flow (`--device-auth`)
On remote or headless servers where a local browser cannot be opened, use device authorization:
```bash
codex-security login --device-auth
```
[sdk/typescript/docs/cli.md:80]()

### 3. API Key (`OPENAI_API_KEY` / `CODEX_API_KEY`)
For automated environments and CI/CD pipelines, supply an API key through environment variables or pipe it into the login command:
```bash
printenv OPENAI_API_KEY | codex-security login --with-api-key
```
[sdk/typescript/docs/cli.md:71-75]()

### 4. AWS Bedrock Provider Authentication
When configuring model providers to run through AWS Bedrock, the runtime inspects environment variables such as `AWS_BEARER_TOKEN_BEDROCK`, standard AWS credentials (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN`), profiles, or web identity tokens [sdk/typescript/tests-ts/api.test.ts:195-230]().

### Authentication Flow and Credential Home Architecture
The following diagram maps the logical authentication pathways to the underlying code entities (`auth.ts`, `api.ts`, and `runtime.ts`).

**Authentication Resolution Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User / CI Environment"]
        AuthChoice["Auth Method Choice"]
    end

    subgraph "Code Entity Space"
        CLI["cli.ts (main)"]
        AuthModule["auth.ts"]
        RuntimeModule["runtime.ts"]
        CredHome["configuredCodexHome()"]
        ApiModule["api.ts"]
    end

    User -->|"login / login --device-auth"| CLI
    CLI --> AuthModule
    AuthModule -->|"accountStatus()"| CredHome
    
    User -->|"OPENAI_API_KEY / --with-api-key"| CLI
    CLI --> ApiModule
    ApiModule -->|"environmentEntry()"| RuntimeModule
    
    AuthModule -->|"requires_openai_auth=true"| CredHome
```
Sources: [sdk/typescript/src/auth.ts:60-140](), [sdk/typescript/src/api.ts:65-76](), [sdk/typescript/docs/cli.md:63-100]()

---

## First Scan Walkthrough

To execute your first scan, navigate to your repository directory and run the scanner.

### Using the CLI
```bash
# Basic scan of the current repository
cs scan .
```
[README.md:49-52]()

To fail the command in CI when high or critical findings are detected, pass `--fail-on-severity`:
```bash
cs scan . --fail-on-severity high
```
[README.md:48-50]()

### Using the TypeScript SDK
Create an instance of `CodexSecurity` and invoke `.run()` within an asynchronous context:

```ts
import { CodexSecurity } from "@openai/codex-security";

const security = new CodexSecurity();
try {
  const result = await security.run(".");
  console.log(result.reportPath);
  console.log(`${result.findings.findings.length} findings`);
} finally {
  await security.close();
}
```
[sdk/typescript/README.md:57-66]()

### Execution Pipeline Architecture
The execution pipeline bridges user initiation to low-level coordination and worker processes.

**Scan Execution Data Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Target["Repository / Path Scope"]
        Output["Markdown Report & Findings"]
    end

    subgraph "Code Entity Space"
        SDKClass["CodexSecurity.run()"]
        ScanExecutor["scan-executor.ts"]
        DeepScan["deep-scan/ coordinator"]
        Workbench["workbench_db.py"]
    end

    Target --> SDKClass
    SDKClass --> ScanExecutor
    ScanExecutor --> DeepScan
    DeepScan --> Workbench
    Workbench --> Output
```
Sources: [sdk/typescript/src/api.ts:1-50](), [sdk/typescript/src/scan-executor.ts:1-20]()

---

## Pointers to Examples and Sample Apps

The repository provides several sample applications and integration guides under the `examples/` directory to help you test custom setups, validation hooks, and imports:

- **`invoice-desk`**: A deliberately vulnerable sample application complete with end-to-end CI scan workflows used as regression test targets [examples/invoice-desk/README.md]() and walkthrough guides [examples/invoice-desk/walkthrough.md]().
- **`security-workflow-sample`**: Demonstrates agentic security workflows and integration patterns.
- **`custom-validation`**: Shows how to hook custom validation logic and prompt overlays into findings review.
- **`normalized-import`**: Illustrates how third-party scanner outputs (such as Semgrep, Snyk, and Wiz) are ingested and normalized into Codex Security's canonical structure.

Sources: [examples/README.md](), [examples/invoice-desk/README.md]()

---

# Page: Repository Structure and Build System

# Repository Structure and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/wolfi/payload/native-sources.json](docker/wolfi/payload/native-sources.json)
- [docs/scanner-imports/README.md](docs/scanner-imports/README.md)
- [docs/scanner-imports/schema-guide.md](docs/scanner-imports/schema-guide.md)
- [evals/triage-finding/package.json](evals/triage-finding/package.json)
- [evals/triage-finding/pnpm-lock.yaml](evals/triage-finding/pnpm-lock.yaml)
- [plugins/codex-security/mcp-app/helpers-main.ts](plugins/codex-security/mcp-app/helpers-main.ts)
- [plugins/codex-security/mcp-app/package.json](plugins/codex-security/mcp-app/package.json)
- [plugins/codex-security/mcp-app/pnpm-lock.yaml](plugins/codex-security/mcp-app/pnpm-lock.yaml)
- [plugins/codex-security/mcp-app/scripts/build_mcp_app.mjs](plugins/codex-security/mcp-app/scripts/build_mcp_app.mjs)
- [plugins/codex-security/native/Cargo.lock](plugins/codex-security/native/Cargo.lock)
- [plugins/codex-security/native/Cargo.toml](plugins/codex-security/native/Cargo.toml)
- [plugins/codex-security/native/README.md](plugins/codex-security/native/README.md)
- [plugins/codex-security/native/build.mts](plugins/codex-security/native/build.mts)
- [plugins/codex-security/native/check.mts](plugins/codex-security/native/check.mts)
- [plugins/codex-security/native/notices.mts](plugins/codex-security/native/notices.mts)
- [plugins/codex-security/native/src/lib.rs](plugins/codex-security/native/src/lib.rs)
- [plugins/codex-security/plugin-files.json](plugins/codex-security/plugin-files.json)
- [plugins/codex-security/skills/publish-findings/SKILL.md](plugins/codex-security/skills/publish-findings/SKILL.md)
- [sdk/typescript/.gitignore](sdk/typescript/.gitignore)
- [sdk/typescript/package.json](sdk/typescript/package.json)
- [sdk/typescript/pnpm-lock.yaml](sdk/typescript/pnpm-lock.yaml)
- [sdk/typescript/pnpm-workspace.yaml](sdk/typescript/pnpm-workspace.yaml)
- [sdk/typescript/scripts/build-plugin.mjs](sdk/typescript/scripts/build-plugin.mjs)
- [sdk/typescript/scripts/package-dist-files.mjs](sdk/typescript/scripts/package-dist-files.mjs)
- [sdk/typescript/src/external-findings-local.ts](sdk/typescript/src/external-findings-local.ts)
- [sdk/typescript/src/external-findings-publish.ts](sdk/typescript/src/external-findings-publish.ts)
- [sdk/typescript/src/external-findings-read.ts](sdk/typescript/src/external-findings-read.ts)
- [sdk/typescript/src/index.ts](sdk/typescript/src/index.ts)
- [sdk/typescript/tests-ts/build-plugin.test.ts](sdk/typescript/tests-ts/build-plugin.test.ts)
- [sdk/typescript/tests-ts/external-findings-publish.test.ts](sdk/typescript/tests-ts/external-findings-publish.test.ts)
- [sdk/typescript/tests-ts/fixtures/loaded-bundle-build.mjs](sdk/typescript/tests-ts/fixtures/loaded-bundle-build.mjs)
- [sdk/typescript/tests-ts/fixtures/locked-bundle-build.mjs](sdk/typescript/tests-ts/fixtures/locked-bundle-build.mjs)

</details>



This page details the monorepo layout, the TypeScript-based build pipeline, package distribution scripts, plugin manifest architecture, and the native Rust module build system that power `@openai/codex-security` and its associated analysis tooling.

## Monorepo Layout

The codebase is organized as a monorepo that separates the TypeScript SDK and CLI from the core analysis plugin, native components, container configurations, and evaluation harnesses.

| Directory | Purpose |
| :--- | :--- |
| `sdk/typescript` | Primary workspace containing the core SDK, CLI entrypoints, and packaging scripts [sdk/typescript/package.json:8-12](). |
| `plugins/codex-security` | Core analysis plugin containing MCP applications, analysis skills, Python scripts, and native modules [plugins/codex-security/plugin-files.json:1-161](). |
| `github-action` | GitHub Action packaging wrapper for CI/CD workflow integration. |
| `docker` | Multi-stage container definitions, Wolfi base payloads, and SBOM verification assets. |
| `evals` | Promptfoo and custom evaluation harnesses (`triage-finding`, SASTbench, secret-discovery) [evals/triage-finding/package.json:1-39](). |
| `examples` | Reference sample applications (`invoice-desk`, `security-workflow-sample`) used for integration testing. |
| `.github` | CI/CD GitHub Actions workflow graphs, check scripts, and shared composite actions. |

**Sources:** [sdk/typescript/package.json:8-12](), [plugins/codex-security/plugin-files.json:1-161](), [evals/triage-finding/package.json:1-39]()

## pnpm Workspaces and Package Interdependencies

The repository utilizes `pnpm` workspaces to manage dependencies across packages such as the TypeScript SDK, MCP applications, and evaluation harnesses without redundant installations.

```mermaid
graph TD
    subgraph "Natural Language Space (Workspace Definition)"
        WS["pnpm Workspaces Root"]
        EV["Evaluation Harnesses"]
        MCP["MCP Server App"]
    end

    subgraph "Code Entity Space (Monorepo Packages)"
        TS["sdk/typescript (@openai/codex-security)"]
        MA["plugins/codex-security/mcp-app (codex-security-mcp-app)"]
        EF["evals/triage-finding (codex-security-triage-finding-evals)"]
    end

    WS --> TS
    WS --> MA
    WS --> EF
    TS -. "depends on SDK" .-> MA
    EF -. "imports SDK" .-> TS
```

**Sources:** [sdk/typescript/package.json:88-94](), [plugins/codex-security/mcp-app/package.json:12-20](), [evals/triage-finding/package.json:32-35]()

## TypeScript Build Pipeline and Packaging

The build pipeline transforms source files into distributable ESM modules, bundles analysis assets, and validates distribution tarballs.

### Build Lifecycle and Scripts
1.  **Cleaning**: The `dist` directory is cleared using `node --run clean` [sdk/typescript/package.json:64]().
2.  **Plugin Defaults Generation**: Generates default configuration and schema embeddings via `scripts/generate-plugin-defaults.mjs` [sdk/typescript/package.json:65]().
3.  **Compilation**: `tsc -p tsconfig.build.json` compiles the TypeScript codebase into `dist/` [sdk/typescript/package.json:65]().
4.  **Plugin Packaging**: `node scripts/build-plugin.mjs` compiles and bundles the analysis plugin and native assets into `_bundled_plugin/` [sdk/typescript/package.json:69]().
5.  **Distribution File Listing**: `scripts/package-dist-files.mjs` defines the exhaustive array of transpiled JavaScript modules (`api`, `cli`, `scan-executor`, `auth`, etc.) included in the npm package payload [sdk/typescript/scripts/package-dist-files.mjs:1-213]().

**Sources:** [sdk/typescript/package.json:62-71](), [sdk/typescript/scripts/package-dist-files.mjs:1-213]()

## Plugin Manifest and Asset Integration (`plugin-files.json`)

The `_bundled_plugin` directory embeds analysis skills, schemas, and Python helpers directly into the SDK package so the CLI operates self-containedly.

### Manifest Structure
The manifest file `plugins/codex-security/plugin-files.json` dictates which files are shipped:
*   `externalOwnedExact`: External configuration files like `.codex-plugin/plugin.json` and `OWNERS` [plugins/codex-security/plugin-files.json:2-2]().
*   `shippedExact`: Exhaustive list of shippable assets including `.app.json`, `.mcp.json`, core reference documentation (`references/core-scan.md`, `references/scan-contract.md`), JSON schemas, and Python analysis scripts (`scripts/workbench_db.py`, `scripts/finalize_scan_contract.py`) [plugins/codex-security/plugin-files.json:3-161]().

```mermaid
graph TD
    subgraph "Natural Language Space (Security Skills & References)"
        NS1["Security Scan Skill"]
        NS2["Attack Path Analysis Reference"]
    end

    subgraph "Code Entity Space (Bundled Assets)"
        PF["plugins/codex-security/plugin-files.json"]
        SK["skills/security-scan/SKILL.md"]
        REF["references/core-scan.md"]
        PY["scripts/workbench_db.py"]
    end

    PF --> SK
    PF --> REF
    PF --> PY
    NS1 -.-> SK
    NS2 -.-> REF
```

**Sources:** [plugins/codex-security/plugin-files.json:1-161]()

## Native Rust Module Build (`plugins/codex-security/native`)

To enforce strict security permissions on credential homes (POSIX `0700` and Windows DACL/ACL inspection) with high performance, Codex Security includes a native Rust N-API module located in `plugins/codex-security/native`.

### Crate Structure and Build Configuration
*   **`Cargo.toml`**: Configures the crate `codex-security-native` as a `cdylib`, utilizing `napi` (`=3.16.1`) and `napi-derive` (`=3.7.0`) for Node.js bindings [plugins/codex-security/native/Cargo.toml:1-15](). Platform-specific dependencies include `libc` for Unix and `windows-sys` for Windows system calls [plugins/codex-security/native/Cargo.toml:16-20]().
*   **Build Scripts**: `build.mts` and `check.mts` compile the Rust code via `napi-build`, placing output binaries (`unix.node` or `windows.node`) into target architecture folders specified by the plugin manifest [plugins/codex-security/plugin-files.json:19-30]().
*   **Notices Generation**: `notices.mts` produces third-party license notices for exact N-API release versions.

```mermaid
graph TD
    subgraph "Natural Language Space (Native Permissions)"
        NP["Strict Credential Home Permissions"]
        WP["Windows DACL Inspection"]
    end

    subgraph "Code Entity Space (Rust Module)"
        CT["plugins/codex-security/native/Cargo.toml"]
        LR["plugins/codex-security/native/src/lib.rs"]
        BM["plugins/codex-security/native/build.mts"]
        ND["mcp/native/darwin-arm64/unix.node"]
    end

    NP --> LR
    WP --> LR
    CT --> BM
    BM --> ND
```

**Sources:** [plugins/codex-security/native/Cargo.toml:1-28](), [plugins/codex-security/plugin-files.json:17-30]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/project-configuration.md](docs/project-configuration.md)
- [sdk/typescript/schemas/project-config.schema.json](sdk/typescript/schemas/project-config.schema.json)
- [sdk/typescript/src/config.ts](sdk/typescript/src/config.ts)
- [sdk/typescript/src/multiscan.ts](sdk/typescript/src/multiscan.ts)
- [sdk/typescript/src/project-config-schema.ts](sdk/typescript/src/project-config-schema.ts)
- [sdk/typescript/src/project-config.ts](sdk/typescript/src/project-config.ts)
- [sdk/typescript/src/scan-settings.ts](sdk/typescript/src/scan-settings.ts)
- [sdk/typescript/tests-ts/api-preflight-config.test.ts](sdk/typescript/tests-ts/api-preflight-config.test.ts)
- [sdk/typescript/tests-ts/cli-project-config.test.ts](sdk/typescript/tests-ts/cli-project-config.test.ts)
- [sdk/typescript/tests-ts/config.test.ts](sdk/typescript/tests-ts/config.test.ts)
- [sdk/typescript/tests-ts/multiscan-checkout.test.ts](sdk/typescript/tests-ts/multiscan-checkout.test.ts)
- [sdk/typescript/tests-ts/multiscan-recovery.test.ts](sdk/typescript/tests-ts/multiscan-recovery.test.ts)
- [sdk/typescript/tests-ts/multiscan.test.ts](sdk/typescript/tests-ts/multiscan.test.ts)
- [sdk/typescript/tests-ts/project-config.test.ts](sdk/typescript/tests-ts/project-config.test.ts)
- [sdk/typescript/tests-ts/scan-resume.test.ts](sdk/typescript/tests-ts/scan-resume.test.ts)

</details>



## Purpose and Scope

This page documents the declarative project configuration subsystem in Codex Security. It covers declarative configuration files (YAML/JSON), JSON schema validation via Ajv and Zod (`project-config.schema.json`), settings resolution via `resolveScanSettings`, configuration provenance tracking (`ConfigurationSource`), and the override precedence order governing defaults, legacy user settings, project files, and CLI/SDK options.

Sources: `docs/project-configuration.md:1-11`, `sdk/typescript/src/project-config.ts:1-120`

---

## 1. Declarative Project Configuration Files

Codex Security supports declarative configuration files in YAML or JSON format, allowing operators to persist scan scopes, cost limits, finding thresholds, and native Codex engine overrides. Project configuration files are located via the `-c` / `--config` CLI flag or the `CODEX_SECURITY_PROJECT_CONFIG` environment variable [docs/project-configuration.md:4-48]().

The loading entrypoint is `readProjectConfig()` in `sdk/typescript/src/project-config.ts`, which resolves paths, handles home directory expansions, and parses YAML (with alias-expansion guards) or JSON inputs [sdk/typescript/src/project-config.ts:134-182]().

```mermaid
graph TD
    A["CLI Flag or ENV Variable"] -->|"-c FILE or CODEX_SECURITY_PROJECT_CONFIG"| B["readProjectConfig(file, directory)"]
    B --> C{"File Extension"}
    C -->|".json"| D["JSON.parse()"]
    C -->|".yaml / .yml"| E["yaml.parseDocument() with maxAliasCount"]
    D --> F["requireProjectConfig()"]
    E --> F
    F --> G["ResolvedProjectConfigSource"]

    subgraph "Code Entities"
    B -.->|"defined in"| H["sdk/typescript/src/project-config.ts"]
    F -.->|"defined in"| I["sdk/typescript/src/project-config.ts"]
    end
```

Sources: `docs/project-configuration.md:1-67`, `sdk/typescript/src/project-config.ts:134-182`

---

## 2. Schema Validation (Zod and Ajv)

Project configuration files are strictly validated against a canonical JSON schema (`project-config.schema.json`) using two validation engines to ensure safety and type correctness across both TypeScript runtime execution and schema-aware editors:

1. **Ajv Validation**: Compiled once at module load time in `sdk/typescript/src/project-config.ts` using `Ajv` with `allErrors: true` against `projectConfigJsonSchema()` [sdk/typescript/src/project-config.ts:41-44]().
2. **Zod Validation**: Defined via `ProjectConfigInputSchema` in `sdk/typescript/src/project-config-schema.ts` to provide runtime type checking and inference for TypeScript consumers.

```mermaid
graph TD
    A["ProjectConfigInput"] --> B["validateProjectConfig (Ajv)"]
    A --> C["ProjectConfigInputSchema (Zod)"]
    B --> D{"Valid?"}
    C --> D
    D -->|No| E["ConfigurationError"]
    D -->|Yes| F["Accepted Configuration Input"]

    subgraph "Code Entities"
    B -.->|"sdk/typescript/src/project-config.ts"| G["validateProjectConfig"]
    C -.->|"sdk/typescript/src/project-config-schema.ts"| H["ProjectConfigInputSchema"]
    end
```

Sources: `sdk/typescript/src/project-config.ts:41-44`, `sdk/typescript/tests-ts/project-config.test.ts:213-223`

---

## 3. Settings Resolution and `resolveScanSettings`

Once a project configuration file is read and validated, `resolveScanSettings()` maps the high-level declarative fields (`scan`, `policy`, `limits`, `codex`) into internal `ScanSettings` and `ResolvedScanSettings` objects [sdk/typescript/src/project-config.ts:111-132]().

The mapping from declarative project keys to internal provenance keys is defined in `PROJECT_SETTING_KEYS`:

| Project File Path | Internal Setting Key | Description |
| :--- | :--- | :--- |
| `scan.mode` | `scan.mode` | Execution mode (`standard` or `deep`) [sdk/typescript/src/project-config.ts:61]() |
| `scan.max_time_minutes` | `scan.max_time_minutes` | Scan time limitation in minutes [sdk/typescript/src/project-config.ts:62]() |
| `scan.scope` | `scan.scope` | Repository target paths or diff base [sdk/typescript/src/project-config.ts:65]() |
| `policy.fail_on_severity` | `policy.fail_on_severity` | Severity threshold to fail CI/CD exits [sdk/typescript/src/project-config.ts:70]() |
| `limits.max_cost_usd_per_scan` | `limits.max_cost_usd_per_scan` | Dollar cost cap per individual scan [sdk/typescript/src/project-config.ts:71]() |

Sources: `sdk/typescript/src/project-config.ts:59-85`, `sdk/typescript/tests-ts/project-config.test.ts:154-211`

---

## 4. Provenance and Precedence

Codex Security tracks the provenance of every configuration option using the `ConfigurationSource` union type: `"default" | "legacy" | "project" | "cli"` [sdk/typescript/src/project-config.ts:58]().

The `configurationSources()` helper constructs an immutable source map combining default baseline values, per-user legacy configuration files, declarative project configuration files, and explicit CLI/SDK overrides [sdk/typescript/src/project-config.ts:91-109]().

```mermaid
graph TD
    A["Default Baseline Values"] --> D["Resolved Configuration & Provenance Map"]
    B["Legacy User Settings ($CODEX_HOME/config.toml)"] --> D
    C["Project File (YAML/JSON via -c)"] --> D
    E["CLI / SDK Explicit Overrides"] --> D

    subgraph "Precedence Order (Lowest to Highest)"
    A --> B
    B --> C
    C --> E
    end

    subgraph "Code Entities"
    D -.->|"configurationSources()"| F["sdk/typescript/src/project-config.ts"]
    end
```

Sources: `sdk/typescript/src/project-config.ts:58-109`, `docs/project-configuration.md:110-125`

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sdk/typescript/README.md](sdk/typescript/README.md)
- [sdk/typescript/docs/cli.md](sdk/typescript/docs/cli.md)
- [sdk/typescript/scripts/check-package.mjs](sdk/typescript/scripts/check-package.mjs)
- [sdk/typescript/src/api.ts](sdk/typescript/src/api.ts)
- [sdk/typescript/src/artifact-export.ts](sdk/typescript/src/artifact-export.ts)
- [sdk/typescript/src/cli-help.ts](sdk/typescript/src/cli-help.ts)
- [sdk/typescript/src/cli-integrations.ts](sdk/typescript/src/cli-integrations.ts)
- [sdk/typescript/src/cli-mcp.ts](sdk/typescript/src/cli-mcp.ts)
- [sdk/typescript/src/cli.ts](sdk/typescript/src/cli.ts)
- [sdk/typescript/src/command-words.ts](sdk/typescript/src/command-words.ts)
- [sdk/typescript/tests-ts/api.test.ts](sdk/typescript/tests-ts/api.test.ts)
- [sdk/typescript/tests-ts/artifact-export.test.ts](sdk/typescript/tests-ts/artifact-export.test.ts)
- [sdk/typescript/tests-ts/cli-authentication.test.ts](sdk/typescript/tests-ts/cli-authentication.test.ts)
- [sdk/typescript/tests-ts/cli-diagnostics.test.ts](sdk/typescript/tests-ts/cli-diagnostics.test.ts)
- [sdk/typescript/tests-ts/cli-export.test.ts](sdk/typescript/tests-ts/cli-export.test.ts)
- [sdk/typescript/tests-ts/cli-fixtures.ts](sdk/typescript/tests-ts/cli-fixtures.ts)
- [sdk/typescript/tests-ts/cli-help.test.ts](sdk/typescript/tests-ts/cli-help.test.ts)
- [sdk/typescript/tests-ts/cli-integrations.test.ts](sdk/typescript/tests-ts/cli-integrations.test.ts)
- [sdk/typescript/tests-ts/cli-patch.test.ts](sdk/typescript/tests-ts/cli-patch.test.ts)
- [sdk/typescript/tests-ts/cli-scan-import.test.ts](sdk/typescript/tests-ts/cli-scan-import.test.ts)
- [sdk/typescript/tests-ts/cli-scan-logs.test.ts](sdk/typescript/tests-ts/cli-scan-logs.test.ts)
- [sdk/typescript/tests-ts/cli-skills.test.ts](sdk/typescript/tests-ts/cli-skills.test.ts)
- [sdk/typescript/tests-ts/cli-verify-fix.test.ts](sdk/typescript/tests-ts/cli-verify-fix.test.ts)
- [sdk/typescript/tests-ts/cli.test.ts](sdk/typescript/tests-ts/cli.test.ts)
- [sdk/typescript/tests-ts/package-tar-listing.test.ts](sdk/typescript/tests-ts/package-tar-listing.test.ts)

</details>



The `codex-security` CLI (with short alias `cs`) is the primary interface for executing AI-powered security analysis, managing scan history, and integrating with development workflows [sdk/typescript/docs/cli.md:3-6](). It acts as a robust wrapper around the TypeScript SDK, orchestrating the full lifecycle of security scans from preflight checks to artifact exports [sdk/typescript/src/cli.ts:32-36]().

### Command Hierarchy

The CLI is structured around a command tree built using the `incur` framework [sdk/typescript/src/cli.ts:67](), providing schema validation, automatic help generation, and shell completions.

```mermaid
graph TD
    subgraph "CLI Entry Point"
        ROOT["codex-security / cs"]
    end

    subgraph "Primary Commands"
        ROOT --> SCAN["scan"]
        ROOT --> BULK["bulk-scan"]
        ROOT --> SCANS["scans (History)"]
    end

    subgraph "Utility & Integration"
        ROOT --> EXPORT["export"]
        ROOT --> HOOK["install-hook"]
        ROOT --> SKILLS["validate / patch / verify-fix"]
        ROOT --> INFO["info / completions / --mcp"]
    end

    SCANS --> S_LIST["list"]
    SCANS --> S_SHOW["show"]
    SCANS --> S_RERUN["rerun"]
    SCANS --> S_COMP["compare"]

    style ROOT stroke-width:4px
```
**Sources:** [sdk/typescript/src/cli.ts:67-72](), [sdk/typescript/docs/cli.md:3-16]()

---

### Global Flags, Output Modes, and Diagnostics

The CLI provides global flags to control output formatting, verbosity, and diagnostic behavior across commands:

| Flag / Option | Description |
| :--- | :--- |
| `--json` | Outputs machine-readable JSON to `stdout` and disables interactive progress indicators [sdk/typescript/docs/cli.md:12-16](). |
| `--schema` | Prints the JSON schema representing the command's arguments and options [sdk/typescript/tests-ts/cli.test.ts:99-108](). |
| `--format` | Specifies target formats for exports and inspection (e.g., `json`, `csv`, `sarif`) [sdk/typescript/docs/cli.md:18-20](). |
| `--verbose` | Emits detailed trace logs and diagnostic payloads to `stderr` [sdk/typescript/tests-ts/cli.test.ts:228-239](). |

**Sources:** [sdk/typescript/src/cli.ts:67-80](), [sdk/typescript/tests-ts/cli.test.ts:99-108]()

---

### Signal Handling and Terminal State

The CLI ensures clean terminal states and safe termination under interruption:

*   **Signal Listeners (`SIGINT`, `SIGTERM`):** Managed via `listenForAbort` [sdk/typescript/src/cli.ts:6](), capturing interruption signals to abort active scans, release process locks, and gracefully close worker pools.
*   **Alternate Screen & Cursor Restoration:** Interactive terminal components like `ScanDashboard` utilize alternate buffers and control codes to ensure cursor visibility and prompt recovery [sdk/typescript/src/cli.ts:64-66]().

**Sources:** [sdk/typescript/src/cli.ts:6](), [sdk/typescript/src/cli.ts:64-66]()

---

### Detailed Command Groups

The CLI functionality is divided into four major areas, each documented in detail on its own child page:

#### 1. Scan Commands
Single repository scans, diff scans, path scopes, and scan history workflows (`list`, `show`, `rerun`, `compare`).
*   **Key Entities:** `ScanTarget`, `ScanSettings`, `ScanResult`.
*   **For details, see [Scan Commands](#2.1).**

#### 2. Export, Validate, Patch, and Utility Commands
Exporting findings (SARIF/CSV/JSON), running validation prompts, patching code via the TUI, checking owners, installing hooks, and running in MCP server mode.
*   **Key Entities:** `ArtifactExportArguments`, `FindingPatch`, `VerificationModeSchema`.
*   **For details, see [Export, Validate, Patch, and Utility Commands](#2.2).**

#### 3. Bulk Scan and Multi-Repository Campaigns
Campaign execution engine for large-scale multi-repository reviews using worker pools, inventory files, and resume ledgers.
*   **Key Entities:** `runMultiscan`, `BulkScanDiscoveryDependencies`.
*   **For details, see [Bulk Scan and Multi-Repository Campaigns](#2.3).**

#### 4. Terminal Dashboard and Progress Reporting
Alternate screen buffer TUI rendering progress events, activity streams, worker updates, and interactive budget increase prompts.
*   **Key Entities:** `ScanDashboard`, `ScanProgressTracker`, `ScanCostTracker`.
*   **For details, see [Terminal Dashboard and Progress Reporting](#2.4).**

---

### Code Mapping: CLI Commands to Internal SDK and Workbench Entities

The following diagram bridges the natural language space of CLI execution to the internal code entity space (`CodexSecurity` SDK, SQLite workbench persistence layers, and Python runtime helpers).

```mermaid
graph LR
    subgraph "Natural Language Space (CLI Commands)"
        CLI_SCAN["'codex-security scan'"]
        CLI_LIST["'codex-security scans list'"]
        CLI_EXP["'codex-security export'"]
    end

    subgraph "Code Entity Space (SDK & Backend Modules)"
        CS_CLASS["CodexSecurity Class\n(sdk/typescript/src/api.ts)"]
        WB_DB["workbench_db.py\n(plugins/codex-security)"]
        FIN_EXP["finalize_scan_contract.py\n(plugins/codex-security/scripts)"]
    end

    CLI_SCAN -- "invokes run()" --> CS_CLASS
    CLI_LIST -- "queries records" --> WB_DB
    CLI_EXP -- "executes exporter" --> FIN_EXP

    style CS_CLASS stroke-dasharray: 5 5
    style WB_DB stroke-dasharray: 5 5
    style FIN_EXP stroke-dasharray: 5 5
```
**Sources:** [sdk/typescript/src/cli.ts:32-90](), [sdk/typescript/src/api.ts:50-120]()

---

# Page: Scan Commands

# Scan Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/codex-security/mcp-app/src/workbench/severity.ts](plugins/codex-security/mcp-app/src/workbench/severity.ts)
- [plugins/codex-security/mcp-app/tests/test_workbench_severity.ts](plugins/codex-security/mcp-app/tests/test_workbench_severity.ts)
- [sdk/typescript/README.md](sdk/typescript/README.md)
- [sdk/typescript/docs/cli.md](sdk/typescript/docs/cli.md)
- [sdk/typescript/scripts/check-package.mjs](sdk/typescript/scripts/check-package.mjs)
- [sdk/typescript/src/api.ts](sdk/typescript/src/api.ts)
- [sdk/typescript/src/classify-scan-severity.ts](sdk/typescript/src/classify-scan-severity.ts)
- [sdk/typescript/src/classify-severity.ts](sdk/typescript/src/classify-severity.ts)
- [sdk/typescript/src/cli.ts](sdk/typescript/src/cli.ts)
- [sdk/typescript/src/feedback.ts](sdk/typescript/src/feedback.ts)
- [sdk/typescript/src/knowledge-base.ts](sdk/typescript/src/knowledge-base.ts)
- [sdk/typescript/src/scan-comparison.ts](sdk/typescript/src/scan-comparison.ts)
- [sdk/typescript/src/scan-logs.ts](sdk/typescript/src/scan-logs.ts)
- [sdk/typescript/src/scan-sessions.ts](sdk/typescript/src/scan-sessions.ts)
- [sdk/typescript/src/session-lines.ts](sdk/typescript/src/session-lines.ts)
- [sdk/typescript/src/severity-store.ts](sdk/typescript/src/severity-store.ts)
- [sdk/typescript/tests-ts/api-provider-isolation.test.ts](sdk/typescript/tests-ts/api-provider-isolation.test.ts)
- [sdk/typescript/tests-ts/api.test.ts](sdk/typescript/tests-ts/api.test.ts)
- [sdk/typescript/tests-ts/classify-scan-severity.test.ts](sdk/typescript/tests-ts/classify-scan-severity.test.ts)
- [sdk/typescript/tests-ts/classify-severity.test.ts](sdk/typescript/tests-ts/classify-severity.test.ts)
- [sdk/typescript/tests-ts/cli-authentication.test.ts](sdk/typescript/tests-ts/cli-authentication.test.ts)
- [sdk/typescript/tests-ts/cli-patch.test.ts](sdk/typescript/tests-ts/cli-patch.test.ts)
- [sdk/typescript/tests-ts/cli-skills.test.ts](sdk/typescript/tests-ts/cli-skills.test.ts)
- [sdk/typescript/tests-ts/cli-verify-fix.test.ts](sdk/typescript/tests-ts/cli-verify-fix.test.ts)
- [sdk/typescript/tests-ts/cli.test.ts](sdk/typescript/tests-ts/cli.test.ts)
- [sdk/typescript/tests-ts/feedback.test.ts](sdk/typescript/tests-ts/feedback.test.ts)
- [sdk/typescript/tests-ts/knowledge-base.test.ts](sdk/typescript/tests-ts/knowledge-base.test.ts)
- [sdk/typescript/tests-ts/package-tar-listing.test.ts](sdk/typescript/tests-ts/package-tar-listing.test.ts)
- [sdk/typescript/tests-ts/scan-comparison.test.ts](sdk/typescript/tests-ts/scan-comparison.test.ts)
- [sdk/typescript/tests-ts/scan-logs.test.ts](sdk/typescript/tests-ts/scan-logs.test.ts)

</details>



The `codex-security` CLI provides a comprehensive suite of commands for executing and managing security scans. These commands interface directly with the `CodexSecurity` SDK class and underlying native routines to perform repository analysis, vulnerability discovery, differential assessments, and historical results management.

## Primary Scan Execution

The `scan` command is the primary entry point for analyzing a repository. It supports full repository scans, targeted path scans, differential scans against Git references, and working-tree evaluations.

### Scan Targets and Modes

The CLI determines the scan scope and execution mode based on provided arguments and flags:

| Target Type | Command Pattern | Implementation Detail |
| :--- | :--- | :--- |
| **Full Repository** | `codex-security scan [repo]` | Scans all files within the repository root `[sdk/typescript/src/targets.ts:165-167]()`. |
| **Path-limited** | `codex-security scan [repo] --path <file>` | Restricts analysis to specified files or directories `[sdk/typescript/src/targets.ts:230-260]`. |
| **Diff (Refs)** | `codex-security scan [repo] --diff <base>...<head>` | Scans the delta between two Git references `[sdk/typescript/src/targets.ts:193-207]()`. |
| **Working Tree** | `codex-security scan [repo] --working-tree` | Scans uncommitted changes against a base (default `HEAD`) `[sdk/typescript/src/targets.ts:209-216]()`. |

**Analysis Modes (`--mode`):**
*   `standard`: Optimized for speed and coverage of common vulnerabilities using standard single-pass or worker execution `[sdk/typescript/src/cli.ts:160]()`.
*   `deep`: Performs multi-pass deep scan analysis (`runDeepScan`) for complex logic flaws and thorough architecture evaluation `[sdk/typescript/src/cli.ts:160]`, `[sdk/typescript/src/deep-scan.ts:124-126]()`.

### Key Flags and Controls

*   `--knowledge-base <path>`: Provides supplementary documentation (e.g., architecture descriptions, threat models, PDF/DocX/Markdown files) processed via `readKnowledgeBaseSnapshot` and `prepareKnowledgeBase` to supply contextual awareness to the LLM `[sdk/typescript/src/cli.ts:155]`, `[sdk/typescript/src/knowledge-base.ts:63-67]`, `[sdk/typescript/src/knowledge-base.ts:152-157]()`.
*   `--max-cost <usd>`: Sets a hard financial limit on scan execution tracked through `ScanCostTracker`. The process terminates if polling indicates the budget is exceeded, throwing a `ScanCostLimitExceededError` `[sdk/typescript/src/cli.ts:169]`, `[sdk/typescript/src/cost.ts:108-115]()`.
*   `--fail-on-severity <level>`: Returns exit code `1` if findings at or above the specified severity threshold (`critical`, `high`, `medium`, `low`) are discovered `[sdk/typescript/src/cli.ts:168]()`.

Sources: `[sdk/typescript/src/cli.ts:152-173]()`, `[sdk/typescript/src/targets.ts:158-217]()`, `[sdk/typescript/src/knowledge-base.ts:63-190]()`, `[sdk/typescript/src/cost.ts:108-115]()`

---

## Scan Prompts and Configuration

Scan prompts and instructions guide the agentic execution during a run. The CLI and SDK resolve scan prompts via `resolveScanPrompts` and prompt file helpers `[sdk/typescript/src/api.ts:151]()`. 

Supplementary files, such as custom prompt overlays and knowledge base snapshots, are staged into isolated temporary directories with strict permission guarantees (`0o600` for files, `0o700` for directories) before being handed to the execution environment `[sdk/typescript/src/knowledge-base.ts:164-175]()`.

Sources: `[sdk/typescript/src/api.ts:151-152]()`, `[sdk/typescript/src/knowledge-base.ts:152-190]()`

---

## Scan Lifecycle and Data Flow

The following diagram illustrates the lifecycle from CLI command invocation through SDK preflight, workbench state recording, and plugin execution.

```mermaid
sequenceDiagram
    participant CLI as "cli.ts (main)"
    participant SDK as "CodexSecurity Class"
    participant WB as "workbench_db.py"
    participant PL as "Bundled Plugin"

    CLI->>SDK: "new CodexSecurity(config)"
    CLI->>SDK: ".run(options)"
    activate SDK
    SDK->>SDK: ".preflight()"
    SDK->>WB: "start-scan (via runtime.ts)"
    SDK->>PL: "bootstrapPlugin (Python)"
    PL-->>SDK: "ScanManifest / Findings"
    SDK->>WB: "complete-scan"
    deactivate SDK
    SDK-->>CLI: "ScanResult"
    CLI->>CLI: "renderScanHistory()"
```
Sources: `[sdk/typescript/src/cli.ts:235-243]()`, `[sdk/typescript/src/api.ts:32-36]`, `[sdk/typescript/src/runtime.ts:65-67]()`

---

## The `scans` Subcommand Group

The `scans` command group provides management, querying, and comparative analysis of historical scan results stored in the local SQLite workbench database `[sdk/typescript/src/cli.ts:135-141]()`.

### Commands

| Subcommand | Purpose | Key Flags / Options |
| :--- | :--- | :--- |
| `list` | Displays a summary table of historical scans for a repository `[sdk/typescript/src/cli.ts:135]()`. | `--format json`, `--scan-root` |
| `show` | Provides detailed findings and metadata for a specific `scanId` `[sdk/typescript/src/cli.ts:136]()`. | `--format json` |
| `rerun` | Re-executes a previous scan using its exact stored configuration and target parameters `[sdk/typescript/src/cli.ts:137]()`. | N/A |
| `match` | Semantically matches findings between two scans to identify persisting issues `[sdk/typescript/src/cli.ts:138]()`. | `--all` |
| `compare` | Renders a visual diff between two scans, highlighting new, resolved, and persisting findings `[sdk/typescript/src/cli.ts:141]()`. | N/A |

Sources: `[sdk/typescript/src/cli.ts:135-141]()`, `[sdk/typescript/src/api.ts:230-234]()`

---

## Semantic Matching and Scan Comparison

The `scans match` and `scans compare` commands rely on comparison helpers (`matchScanFindingsInternal` and `runReadOnlyCodex`) to determine whether findings across distinct scan runs share a root cause despite location shifts or wording changes `[sdk/typescript/src/scan-comparison.ts:69-96]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        P["comparisonPrompt"] -->|LLM Semantic Reasoning| M["MatchResult"]
        M -->|Grouping Logic| G["Same Root Cause"]
    end

    subgraph "Code Entity Space"
        S1["RepositoryFinding (Scan A)"] -->|occurrenceId / fingerprint| P
        S2["RepositoryFinding (Scan B)"] -->|occurrenceId / fingerprint| P
        G -->|Status Classification| R["resolved / persisting / new"]
    end
```
Sources: `[sdk/typescript/src/scan-comparison.ts:69-135]`, `[sdk/typescript/src/scan-history-renderer.ts:16-23]()`

---

## Scan Logs and Activity

Scan execution emits detailed activity streams and progress events. The SDK and CLI capture these events via `scanActivitiesFromEvent`, `scanProgressUpdatesFromEvent`, and session log pollers (`findScanSession`) `[sdk/typescript/src/api.ts:119-120]`, `[sdk/typescript/src/api.ts:229-240]()`. 

These activity feeds power the terminal UI renderers, live progress bars, and JSON log projections (`scanLogsJson`) during both standard and deep scan executions `[sdk/typescript/src/cli.ts:80]`, `[sdk/typescript/src/cli-scan-logs-json.ts]`.

Sources: `[sdk/typescript/src/cli.ts:80]`, `[sdk/typescript/src/api.ts:119-120]`, `[sdk/typescript/src/api.ts:229-240]()`

---

# Page: Export, Validate, Patch, and Utility Commands

# Export, Validate, Patch, and Utility Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/references/core-scan.md](plugins/codex-security/references/core-scan.md)
- [plugins/codex-security/references/scan-prologue.md](plugins/codex-security/references/scan-prologue.md)
- [plugins/codex-security/references/security-guidance.md](plugins/codex-security/references/security-guidance.md)
- [plugins/codex-security/skills/security-scan/SKILL.md](plugins/codex-security/skills/security-scan/SKILL.md)
- [plugins/codex-security/skills/security-scan/references/desktop-scan.md](plugins/codex-security/skills/security-scan/references/desktop-scan.md)
- [sdk/typescript/src/artifact-export.ts](sdk/typescript/src/artifact-export.ts)
- [sdk/typescript/src/cli-help.ts](sdk/typescript/src/cli-help.ts)
- [sdk/typescript/src/cli-integrations.ts](sdk/typescript/src/cli-integrations.ts)
- [sdk/typescript/src/cli-mcp.ts](sdk/typescript/src/cli-mcp.ts)
- [sdk/typescript/src/codeowners.ts](sdk/typescript/src/codeowners.ts)
- [sdk/typescript/src/command-words.ts](sdk/typescript/src/command-words.ts)
- [sdk/typescript/src/custom-validation-prompt.ts](sdk/typescript/src/custom-validation-prompt.ts)
- [sdk/typescript/src/custom-validation.ts](sdk/typescript/src/custom-validation.ts)
- [sdk/typescript/src/owner-evidence.ts](sdk/typescript/src/owner-evidence.ts)
- [sdk/typescript/src/patch-tui.tsx](sdk/typescript/src/patch-tui.tsx)
- [sdk/typescript/src/suggest-owners.ts](sdk/typescript/src/suggest-owners.ts)
- [sdk/typescript/tests-ts/artifact-export.test.ts](sdk/typescript/tests-ts/artifact-export.test.ts)
- [sdk/typescript/tests-ts/cli-diagnostics.test.ts](sdk/typescript/tests-ts/cli-diagnostics.test.ts)
- [sdk/typescript/tests-ts/cli-export.test.ts](sdk/typescript/tests-ts/cli-export.test.ts)
- [sdk/typescript/tests-ts/cli-fixtures.ts](sdk/typescript/tests-ts/cli-fixtures.ts)
- [sdk/typescript/tests-ts/cli-help.test.ts](sdk/typescript/tests-ts/cli-help.test.ts)
- [sdk/typescript/tests-ts/cli-integrations.test.ts](sdk/typescript/tests-ts/cli-integrations.test.ts)
- [sdk/typescript/tests-ts/cli-scan-import.test.ts](sdk/typescript/tests-ts/cli-scan-import.test.ts)
- [sdk/typescript/tests-ts/cli-scan-logs.test.ts](sdk/typescript/tests-ts/cli-scan-logs.test.ts)
- [sdk/typescript/tests-ts/cli-suggest-owners.test.ts](sdk/typescript/tests-ts/cli-suggest-owners.test.ts)
- [sdk/typescript/tests-ts/codeowners.test.ts](sdk/typescript/tests-ts/codeowners.test.ts)
- [sdk/typescript/tests-ts/custom-validation.test.ts](sdk/typescript/tests-ts/custom-validation.test.ts)
- [sdk/typescript/tests-ts/fixtures/patch-large-excerpt.ts](sdk/typescript/tests-ts/fixtures/patch-large-excerpt.ts)
- [sdk/typescript/tests-ts/patch-tui.test.ts](sdk/typescript/tests-ts/patch-tui.test.ts)
- [sdk/typescript/tests-ts/suggest-owners.test.ts](sdk/typescript/tests-ts/suggest-owners.test.ts)

</details>



This page details the implementation and data flow for the `codex-security` CLI utility commands. These commands facilitate data portability (export), AI-assisted remediation and verification (validate/patch), and environment integration (hooks, completions, suggest-owners, and MCP).

## Export Command

The `export` command transforms internal scan artifacts into standardized formats for ingestion by third-party tools. It operates independently of the main Codex scan engine and does not require an active API session [sdk/typescript/tests-ts/cli-export.test.ts:44-55]().

### Supported Formats
The CLI supports primary export formats defined in `ARTIFACT_EXPORT_FILENAMES` [sdk/typescript/src/artifact-export.ts:31-37]():
*   **SARIF**: Static Analysis Results Interchange Format (`results.sarif`) for IDE and CI integration.
*   **CSV**: A flat representation of findings (`findings.csv`) for spreadsheet analysis.
*   **JSON**: The canonical `findings.json` document type.
*   **ServiceNow AVIT**: Format (`servicenow-avit.csv`) via `--avit-template`.
*   **Markdown**: Threat model documentation (`threatmodel.md`).

### Implementation and Data Flow
The export logic is executed via `exportArtifact` or helper scripts running Python within the bundled plugin [sdk/typescript/src/artifact-export.ts:143-210](). To ensure security, the CLI redacts sensitive credentials and restricts `PYTHONPATH` before spawning the exporter process [sdk/typescript/tests-ts/cli-export.test.ts:26-42]().

**Data Flow: Exporting Scan Results**
```mermaid
graph TD
    subgraph "CLI Space (TypeScript)"
        A["cli.ts: main()"] -->|"--format sarif"| B["artifact-export.ts: runArtifactHelper()"]
        B --> C["runtime.ts: resolvePluginPython()"]
    end

    subgraph "Plugin Space (Python)"
        C --> D["finalize_scan_contract.py"]
        D --> E["Findings JSONL"]
        E --> F["SARIF/CSV/JSON Output"]
    end

    F -->|Stream| G["stdout / File"]
    
    Sources: [sdk/typescript/src/artifact-export.ts:31-37, 143-210](), [sdk/typescript/tests-ts/cli-export.test.ts:26-55]()
```

## Validate and Patch Commands

These commands leverage specific "skills" and custom validation workflows within the bundled plugin to perform targeted AI operations on findings.

### Validate and Custom Validation Prompts
The `validate` command re-verifies findings. Custom validation paths use specialized prompts and schemas (`custom-validation.ts`, `custom-validation-prompt.ts`) to isolate evaluation outcomes, ensure proper sanitization, and collect structured dispositions (`reportable`, `suppressed`, `not_applicable`, `deferred`) [sdk/typescript/src/custom-validation.ts:39-60]().

### Patch Command and Verify-Fix TUI
The `patch` command utilizes the `fix-finding` skill and includes an interactive Terminal User Interface (`PatchTui` in `patch-tui.tsx`) to review findings ordered by severity, inspect source evidence, and select items for remediation [sdk/typescript/src/patch-tui.tsx:46-51, 118-142]().

**Natural Language Space to Code Entity Space: Patch TUI and Validation**
```mermaid
graph LR
    subgraph "Natural Language (User Intent)"
        UI1["'Select findings to patch'"]
        UI2["'Custom validate candidates'"]
    end

    subgraph "Code Entity Space (codex-security)"
        UI1 -->|patch-tui.tsx| CMD1["PatchTui component"]
        UI2 -->|custom-validation.ts| CMD2["runCustomValidation()"]
        
        CMD1 -->|Selection Record| S1["PatchSelection"]
        CMD2 -->|JSON Output| S2["CustomValidationResult"]
        
        S1 --> P1["src/patch.ts"]
        S2 --> P2["src/custom-validation-prompt.ts"]
    end
    
    Sources: [sdk/typescript/src/patch-tui.tsx:46-51](), [sdk/typescript/src/custom-validation.ts:41-60]()
```

## Utility and Integration Commands

### Git Hook Integration (`install-hook`)
The `install-hook` command automates the setup of a git `pre-commit` hook to block commits if `codex-security scan` detects vulnerabilities above a specified severity threshold.

### Suggest Owners (`suggest-owners`)
The `suggest-owners` command maps findings to code owners using repository heuristics and CODEOWNERS integration (`suggest-owners.ts`, `codeowners.ts`).

### System Info and Completions
*   **`info`**: Displays versioning information for the CLI, SDK, and the bundled plugin [sdk/typescript/src/cli.ts:80-83]().
*   **`completions`**: Generates shell completion scripts using the `incur` library.

### MCP Server Mode
The CLI can be launched in **Model Context Protocol (MCP)** mode (`cli-mcp.ts`), exposing scan capabilities as tools and resources for MCP-compliant LLM clients.

Sources: [sdk/typescript/src/cli.ts:1-251](), [sdk/typescript/src/artifact-export.ts:1-222](), [sdk/typescript/src/patch-tui.tsx:1-768](), [sdk/typescript/src/custom-validation.ts:1-514]()

---

# Page: Bulk Scan and Multi-Repository Campaigns

# Bulk Scan and Multi-Repository Campaigns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/project-configuration.md](docs/project-configuration.md)
- [sdk/typescript/schemas/project-config.schema.json](sdk/typescript/schemas/project-config.schema.json)
- [sdk/typescript/src/bulk-scan-discovery.ts](sdk/typescript/src/bulk-scan-discovery.ts)
- [sdk/typescript/src/component-scan.ts](sdk/typescript/src/component-scan.ts)
- [sdk/typescript/src/cost.ts](sdk/typescript/src/cost.ts)
- [sdk/typescript/src/multiscan.ts](sdk/typescript/src/multiscan.ts)
- [sdk/typescript/src/project-config-schema.ts](sdk/typescript/src/project-config-schema.ts)
- [sdk/typescript/src/project-config.ts](sdk/typescript/src/project-config.ts)
- [sdk/typescript/src/scan-dashboard.ts](sdk/typescript/src/scan-dashboard.ts)
- [sdk/typescript/src/scan-settings.ts](sdk/typescript/src/scan-settings.ts)
- [sdk/typescript/tests-ts/bulk-scan-discovery.test.ts](sdk/typescript/tests-ts/bulk-scan-discovery.test.ts)
- [sdk/typescript/tests-ts/cli-project-config.test.ts](sdk/typescript/tests-ts/cli-project-config.test.ts)
- [sdk/typescript/tests-ts/component-scan.test.ts](sdk/typescript/tests-ts/component-scan.test.ts)
- [sdk/typescript/tests-ts/cost.test.ts](sdk/typescript/tests-ts/cost.test.ts)
- [sdk/typescript/tests-ts/multiscan-checkout.test.ts](sdk/typescript/tests-ts/multiscan-checkout.test.ts)
- [sdk/typescript/tests-ts/multiscan-recovery.test.ts](sdk/typescript/tests-ts/multiscan-recovery.test.ts)
- [sdk/typescript/tests-ts/multiscan.test.ts](sdk/typescript/tests-ts/multiscan.test.ts)
- [sdk/typescript/tests-ts/project-config.test.ts](sdk/typescript/tests-ts/project-config.test.ts)
- [sdk/typescript/tests-ts/scan-dashboard.test.ts](sdk/typescript/tests-ts/scan-dashboard.test.ts)
- [sdk/typescript/tests-ts/scan-resume.test.ts](sdk/typescript/tests-ts/scan-resume.test.ts)

</details>



The bulk scan and multi-repository campaign engine (`runMultiscan`) provides high-throughput orchestration for running security scans across multiple repositories concurrently. It manages GitHub repository discovery via the GraphQL API, parses CSV inventory files, enforces supervisor locks and batch cost pools, maintains a durable ledger (`results.jsonl`) for crash recovery and resumability, and isolates checkouts using secure protection roots [sdk/typescript/src/multiscan.ts:176-218](), [sdk/typescript/src/bulk-scan-discovery.ts:120-191]().

## Repository Discovery and Wizard

When no inventory CSV is provided, the `runBulkScanWizard` function provides an interactive terminal discovery flow to query repositories from GitHub [sdk/typescript/src/bulk-scan-discovery.ts:120-130](). It relies on authenticated GitHub clients and executes GraphQL queries against the host [sdk/typescript/src/bulk-scan-discovery.ts:133-143]().

### Discovery Workflow and Data Flow

```mermaid
graph TD
    subgraph "Code Entity Space (bulk-scan-discovery.ts)"
        WIZ["runBulkScanWizard()"] --> GH["createAuthenticatedGitHub()"]
        GH --> SEL["selectGitHubOwner()"]
        SEL --> DIS["discoverGitHubRepositories()"]
        DIS --> Q["GITHUB_REPOSITORIES_QUERY"]
        DIS --> CSV["repositories.csv"]
    end

    subgraph "Natural Language Space"
        User["Operator"] -->|Interactive Prompts| WIZ
        WIZ -->|Selects Organization| SEL
        Q -->|Fetches Active Repositories| User
    end
```

1. **Authentication**: `createAuthenticatedGitHub` resolves credentials using the local `gh` environment [sdk/typescript/src/bulk-scan-discovery.ts:108-117]().
2. **Owner Selection**: `selectGitHubOwner` retrieves user organizations and prompts the operator to select a target account or personal namespace [sdk/typescript/src/bulk-scan-discovery.ts:193-225]().
3. **Repository Discovery**: `discoverGitHubRepositories` runs the `GITHUB_REPOSITORIES_QUERY` GraphQL operation to locate non-archived, non-fork repositories pushed within the last 90 days [sdk/typescript/src/bulk-scan-discovery.ts:11-31]().
4. **Inventory Persistence**: Selected repositories are serialized using `Papa.unparse` and written to `repositories.csv` inside the designated output directory with secure permissions (`0600`) [sdk/typescript/src/bulk-scan-discovery.ts:181-189]().

Sources: [sdk/typescript/src/bulk-scan-discovery.ts:11-31](), [sdk/typescript/src/bulk-scan-discovery.ts:108-117](), [sdk/typescript/src/bulk-scan-discovery.ts:181-189](), [sdk/typescript/src/bulk-scan-discovery.ts:193-225]()

## Inventory Management (`repositories.csv`)

The campaign worklist is defined via an inventory CSV parsed by `parseInventory` [sdk/typescript/src/multiscan.ts:88-190](). Each row represents a discrete task targeting a specific revision, mode, and optional subdirectory scope [sdk/typescript/tests-ts/multiscan.test.ts:52-56]().

| Column | Description |
| :--- | :--- |
| `id` | Unique task identifier used for directory naming and ledger correlation [sdk/typescript/tests-ts/multiscan.test.ts:52-56]() |
| `repository` | Absolute local path, absolute clone path, or remote URL of the target repository [sdk/typescript/src/multiscan.ts:210-212]() |
| `revision` | Target Git commit OID (revision hash) to check out and scan [sdk/typescript/tests-ts/multiscan.test.ts:52-56]() |
| `scope` | Optional subdirectory path to restrict the scan boundary |
| `mode` | Optional scan mode (`standard` or `deep`) overriding global settings |

Sources: [sdk/typescript/src/multiscan.ts:88-190](), [sdk/typescript/tests-ts/multiscan.test.ts:52-56]()

## Parallel Execution, Worker Pools, and Checkout Protection

The engine executes tasks concurrently using a worker pool controlled by the `workers` option [sdk/typescript/src/multiscan.ts:126-181](). 

- **Worker Concurrency**: Asynchronous worker loops pull tasks from the shared queue until exhaustion [sdk/typescript/src/multiscan.ts:138-144]().
- **Checkout Protection Roots**: Local sources and their Git protection roots are evaluated via `gitProtectionRoots` to ensure checkouts do not overlap with restricted system paths or traverse parent links unsafely [sdk/typescript/src/multiscan.ts:213-218]().
- **Signal Handling**: Execution honors an `AbortSignal` to propagate cancellations across active workers and subprocesses [sdk/typescript/src/multiscan.ts:155-179]().

Sources: [sdk/typescript/src/multiscan.ts:126-218](), [sdk/typescript/tests-ts/multiscan.test.ts:184-190]()

## Ledger-Based Resumability and `results.jsonl`

Resumability is driven by a append-only ledger file named `results.jsonl` in the campaign output directory [sdk/typescript/src/multiscan.ts:105-105]().

1. **Receipt Appends**: Every successful or failed run appends a `MultiscanReceipt` JSON object containing attempt metadata, cost usage, and exit status to `results.jsonl` [sdk/typescript/src/multiscan.ts:90-106]().
2. **Skipping Completed Tasks**: Upon restarting, `runMultiscan` reads existing receipts from the ledger; tasks with a completed status and verified artifact directories are skipped automatically [sdk/typescript/src/multiscan.ts:109-113]().

Sources: [sdk/typescript/src/multiscan.ts:90-113](), [sdk/typescript/src/multiscan.ts:176-178]()

## Supervisor Locks and Concurrency Safety

To prevent multiple campaign processes from corrupting shared output directories or racing on checkouts, file-based locking is enforced.

```mermaid
sequenceDiagram
    participant CLI as "runMultiscan()"
    participant Lock as "Supervisor Lock"
    participant Ledger as "results.jsonl Ledger"

    CLI->>Lock: "acquireLock()" with lease
    Note over Lock: "Enforces single writer per outputDir"
    Lock-->>CLI: "Lock Granted"
    CLI->>Ledger: "Read existing receipts"
    CLI->>CLI: "Dispatch worker pool tasks"
    CLI->>Ledger: "Append MultiscanReceipt"
    CLI->>Lock: "Release lease / close"
```

The supervisor lock maintains leases (`LOCK_LEASE_MS`) and heartbeats (`LOCK_HEARTBEAT_MS`) to protect against orphaned processes and stale lock files [sdk/typescript/src/multiscan.ts:81-82]().

Sources: [sdk/typescript/src/multiscan.ts:81-82](), [sdk/typescript/src/multiscan.ts:176-218]()

## Batch Cost Pools and Cost Tracking

Campaigns manage spending across large inventories through `BatchCostPool` and cost tracking limits [sdk/typescript/src/multiscan.ts:36-36]().

- **Per-Scan Limits**: Controlled via `maxCostUsd`, bounding individual repository execution costs [sdk/typescript/src/multiscan.ts:145-145]().
- **Total Campaign Budget**: Controlled via `maxTotalCostUsd`, which dynamically scales or halts remaining queued repository attempts once cumulative token costs cross the threshold [sdk/typescript/src/multiscan.ts:146-146]().
- **Overrun Accounting**: Observed token overruns from active workers are reconciled before dispatching subsequent repository attempts in the queue [sdk/typescript/tests-ts/multiscan.test.ts:86-124]().

Sources: [sdk/typescript/src/multiscan.ts:36-36](), [sdk/typescript/src/multiscan.ts:145-146](), [sdk/typescript/tests-ts/multiscan.test.ts:86-124]()

---

# Page: Terminal Dashboard and Progress Reporting

# Terminal Dashboard and Progress Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [github-action/scripts/setup-ubuntu-sandbox.sh](github-action/scripts/setup-ubuntu-sandbox.sh)
- [sdk/typescript/src/component-scan.ts](sdk/typescript/src/component-scan.ts)
- [sdk/typescript/src/cost.ts](sdk/typescript/src/cost.ts)
- [sdk/typescript/src/scan-activity.ts](sdk/typescript/src/scan-activity.ts)
- [sdk/typescript/src/scan-dashboard.ts](sdk/typescript/src/scan-dashboard.ts)
- [sdk/typescript/src/scan-history-renderer.ts](sdk/typescript/src/scan-history-renderer.ts)
- [sdk/typescript/src/worker-progress.ts](sdk/typescript/src/worker-progress.ts)
- [sdk/typescript/tests-ts/component-scan.test.ts](sdk/typescript/tests-ts/component-scan.test.ts)
- [sdk/typescript/tests-ts/cost.test.ts](sdk/typescript/tests-ts/cost.test.ts)
- [sdk/typescript/tests-ts/scan-activity.test.ts](sdk/typescript/tests-ts/scan-activity.test.ts)
- [sdk/typescript/tests-ts/scan-dashboard.test.ts](sdk/typescript/tests-ts/scan-dashboard.test.ts)
- [sdk/typescript/tests-ts/scan-history-renderer.test.ts](sdk/typescript/tests-ts/scan-history-renderer.test.ts)
- [sdk/typescript/tests-ts/worker-progress.test.ts](sdk/typescript/tests-ts/worker-progress.test.ts)

</details>



## Purpose and Scope
This page documents the terminal user interface (TUI) and telemetry subsystems of Codex Security, located primarily in `sdk/typescript/src/scan-dashboard.ts` [sdk/typescript/src/scan-dashboard.ts:1-227](), `sdk/typescript/src/scan-activity.ts` [sdk/typescript/src/scan-activity.ts:1-120](), `sdk/typescript/src/worker-progress.ts` [sdk/typescript/src/worker-progress.ts:1-153](), and `sdk/typescript/src/scan-history-renderer.ts` [sdk/typescript/src/scan-history-renderer.ts:1-124](). It details the `ScanDashboard` class implementation—including alternate screen buffering, view toggling, TTY raw input handling, budget prompts, worker progress tracking, activity stream processing, and historical scan rendering.

---

## 1. Terminal Dashboard Architecture (`ScanDashboard`)

The `ScanDashboard` class manages a live, interactive TTY screen that renders scan progression, active tool calls, command execution, and cost metrics in real time.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AlternateScreenBuffer"] --> B["ActivityStreamView"]
        A --> C["WorkerDetailsView"]
        D["UserKeypress"] --> E["InteractiveBudgetPrompt"]
    end

    subgraph "Code Entity Space"
        F["ScanDashboard (#stream, #options)"] --> G["enterAlternateScreenBuffer"]
        F --> H["handleKeys"]
        F --> I["renderFrame"]
        J["ScanCostTracker"] --> F
    end

    A -.-> F
    B -.-> F
    C -.-> F
    D -.-> H
    E -.-> H

    classDef default stroke:#333,stroke-width:2px;
```
*Sources: `sdk/typescript/src/scan-dashboard.ts:52-227`*

### Alternate Screen Buffer and Terminal State
When initialized on a TTY stream, the dashboard switches to the alternate screen buffer, hides the cursor, and enables alternate scrolling to prevent cluttering the user's shell history:
* `ENTER_ALTERNATE_SCREEN`: `\u001B[?1049h` [sdk/typescript/src/scan-dashboard.ts:54]()
* `HIDE_CURSOR`: `\u001B[?25l` [sdk/typescript/src/scan-dashboard.ts:52]()
* `ENABLE_ALTERNATE_SCROLL`: `\u001B[?1007h` [sdk/typescript/src/scan-dashboard.ts:56]()

When stopped or interrupted, it restores the primary screen buffer and shows the cursor via `EXIT_ALTERNATE_SCREEN` (`\u001B[?1049l`) and `SHOW_CURSOR` (`\u001B[?25h`) [sdk/typescript/src/scan-dashboard.ts:53-55]().

### Backpressure and Flow Control
The dashboard respects terminal backpressure using the stream's `writableNeedDrain` property [sdk/typescript/src/scan-dashboard.ts:68](). If the terminal buffer is congested, incoming events are queued without blocking the execution loop, and rendered once the stream drains [sdk/typescript/tests-ts/scan-dashboard.test.ts:134-152]().

*Sources: `sdk/typescript/src/scan-dashboard.ts:52-110`, `sdk/typescript/tests-ts/scan-dashboard.test.ts:134-152`*

---

## 2. Scan Activity Stream (`scan-activity.ts`)

The activity stream parses raw event payloads emitted by underlying execution steps (such as `item.started`, `item.completed`, and `mcp_tool_call`) into structured `ScanActivity` objects [sdk/typescript/src/scan-activity.ts:13-20]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        EV["RawAgentEvent"] --> PARSE["ParseCommandOrTool"]
        PARSE --> EXTRACT["ExtractRepositoryPaths"]
    end

    subgraph "Code Entity Space"
        EV --> A["scanActivityFromEvent"]
        A --> B["commandDetails"]
        A --> C["toolDescription"]
        B --> D["literalPosixWord"]
        B --> E["unwrapCommand"]
    end

    classDef default stroke:#333,stroke-width:2px;
```
*Sources: `sdk/typescript/src/scan-activity.ts:53-120`*

### Activity Kinds and Statuses
`ScanActivity` items fall into four discrete kinds: `command`, `tool`, `reasoning`, and `message`, with statuses `running`, `completed`, or `failed` [sdk/typescript/src/scan-activity.ts:11-20]().

### Path Extraction and Sanitization
Commands and tools are scrubbed of shell wrapper syntax (e.g., `/bin/sh -c`, `pwsh -Command`) via `unwrapCommand` [sdk/typescript/src/scan-activity.ts:168-196](). Filenames and file paths referenced in arguments or command lines are extracted safely using `literalPosixWord` [sdk/typescript/src/scan-activity.ts:152-166](), ensuring paths inside the repository are accurately mapped for UI display and tracking.

*Sources: `sdk/typescript/src/scan-activity.ts:1-120`*

---

## 3. Worker Progress and Status Events (`worker-progress.ts`)

Long-running scans output structured progress markers embedded in agent stdout or messages. These are parsed by `worker-progress.ts` to update progress bars and phase statuses.

```mermaid
graph TD
    subgraph "Natural Language Space"
        TXT["AgentStdoutText"] --> FENCE["StripMarkdownFences"]
        FENCE --> PARSE["ParseJsonProgressMarker"]
    end

    subgraph "Code Entity Space"
        TXT --> A["scanProgressUpdatesFromText"]
        A --> B["linesOutsideFences"]
        A --> C["scanProgressFromMarker"]
        C --> D["scanProgressSchema"]
    end

    classDef default stroke:#333,stroke-width:2px;
```
*Sources: `sdk/typescript/src/worker-progress.ts:99-138`*

### Progress Markers
The parser looks for specific string prefixes outside Markdown code fences (`linesOutsideFences`) to prevent parsing documentation examples as real activity [sdk/typescript/src/worker-progress.ts:109-131]()]:
* `CODEX_SECURITY_SCAN_PROGRESS`: Contains a `ScanProgress` payload with `phase`, `filesCompleted`, and `filesTotal` [sdk/typescript/src/worker-progress.ts:6-29]().
* `CODEX_SECURITY_WORKER_STATUS`: Contains dispatch metrics such as worker phase, `planned`, and `started` counts [sdk/typescript/src/worker-progress.ts:5-12, 68-70]().

*Sources: `sdk/typescript/src/worker-progress.ts:1-154`*

---

## 4. Cost Tracking and Budget Prompts

The TUI integrates with `ScanCostTracker` and `readScanBudgetUsage` to monitor token consumption and expenditure in real time [sdk/typescript/src/cost.ts:46-111]().

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Budget Reading** | `readScanBudgetUsage` [sdk/typescript/src/cost.ts:46]() | Queries workbench for aggregate token counts (`inputTokens`, `outputTokens`), thread counts, and coverage. |
| **Cost Estimation** | `estimateScanCost` [sdk/typescript/src/cost.ts:22]() | Applies pricing models to compute estimated USD expenditure. |
| **Budget Prompts** | `ScanDashboard.#budget` [sdk/typescript/src/scan-dashboard.ts:185]() | Renders interactive prompts when a scan approaches or exceeds cost limits, allowing user continuation or aborting. |

*Sources: `sdk/typescript/src/cost.ts:46-111`, `sdk/typescript/src/scan-dashboard.ts:185-190`*

---

## 5. Scan History and Comparison Rendering

Historical scan data, differences, and workbench records are formatted for terminal output using `renderScanHistory` [sdk/typescript/src/scan-history-renderer.ts:63-67]().

### Supported Commands
The renderer supports multiple history command modes [sdk/typescript/src/scan-history-renderer.ts:11-12]():
* `list`: Renders historical scan inventories.
* `show`: Renders detailed properties and findings for a single scan.
* `findings`: Displays repository-wide findings.
* `compare`: Renders comparative scan deltas (e.g., resolved vs. new findings).
* `match-all`: Displays aggregated match results.

### Severity Badges and Formatting
Findings are rendered with color-coded severity labels (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`, `INFORMATIONAL`) [sdk/typescript/src/scan-history-renderer.ts:35-41]() and status symbols (`✓` for resolved, `↻` for reopened, `+` for new) [sdk/typescript/src/scan-history-renderer.ts:25-33](). Text wrapping handles arbitrary unicode, CJK characters, and ANSI control code stripping via `string-width` and helper sanitizers [sdk/typescript/src/scan-history-renderer.ts:50-124]().

*Sources: `sdk/typescript/src/scan-history-renderer.ts:1-187`*

---

# Page: TypeScript SDK

# TypeScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/scanner-imports/continuum.md](docs/scanner-imports/continuum.md)
- [docs/scanner-imports/workbench.md](docs/scanner-imports/workbench.md)
- [sdk/typescript/README.md](sdk/typescript/README.md)
- [sdk/typescript/docs/cli.md](sdk/typescript/docs/cli.md)
- [sdk/typescript/docs/sdk.md](sdk/typescript/docs/sdk.md)
- [sdk/typescript/scripts/check-package.mjs](sdk/typescript/scripts/check-package.mjs)
- [sdk/typescript/src/api.ts](sdk/typescript/src/api.ts)
- [sdk/typescript/src/cli.ts](sdk/typescript/src/cli.ts)
- [sdk/typescript/src/continuum-findings.ts](sdk/typescript/src/continuum-findings.ts)
- [sdk/typescript/src/errors.ts](sdk/typescript/src/errors.ts)
- [sdk/typescript/src/external-import-contract.ts](sdk/typescript/src/external-import-contract.ts)
- [sdk/typescript/src/security-policy-cli.ts](sdk/typescript/src/security-policy-cli.ts)
- [sdk/typescript/src/stored-finding-projection.ts](sdk/typescript/src/stored-finding-projection.ts)
- [sdk/typescript/src/version.ts](sdk/typescript/src/version.ts)
- [sdk/typescript/tests-ts/api.test.ts](sdk/typescript/tests-ts/api.test.ts)
- [sdk/typescript/tests-ts/cli-authentication.test.ts](sdk/typescript/tests-ts/cli-authentication.test.ts)
- [sdk/typescript/tests-ts/cli-patch.test.ts](sdk/typescript/tests-ts/cli-patch.test.ts)
- [sdk/typescript/tests-ts/cli-skills.test.ts](sdk/typescript/tests-ts/cli-skills.test.ts)
- [sdk/typescript/tests-ts/cli-verify-fix.test.ts](sdk/typescript/tests-ts/cli-verify-fix.test.ts)
- [sdk/typescript/tests-ts/cli.test.ts](sdk/typescript/tests-ts/cli.test.ts)
- [sdk/typescript/tests-ts/continuum-findings.test.ts](sdk/typescript/tests-ts/continuum-findings.test.ts)
- [sdk/typescript/tests-ts/errors.test.ts](sdk/typescript/tests-ts/errors.test.ts)
- [sdk/typescript/tests-ts/package-tar-listing.test.ts](sdk/typescript/tests-ts/package-tar-listing.test.ts)
- [sdk/typescript/tests-ts/update-notice.test.ts](sdk/typescript/tests-ts/update-notice.test.ts)

</details>



The `@openai/codex-security` SDK provides a high-level TypeScript API for orchestrating security scans. It manages the lifecycle of the bundled Python plugin, handles authentication, tracks scan costs in real-time, and enforces security boundaries for scan artifacts. The SDK is designed to be used both by the official CLI and as a library for custom integrations.

Sources: [sdk/typescript/src/api.ts:210-242](), [sdk/typescript/README.md:1-67]()

---

### Core Architecture

The SDK is centered around the `CodexSecurity` class [sdk/typescript/src/api.ts:210-210](), which acts as the primary entry point for all operations. It bridges the gap between the high-level scan requests and the underlying `Codex` agentic runtime.

The following diagram illustrates the relationship between the SDK's public API surface and the internal execution entities.

**SDK to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Application / CLI"]
        ScanRequest["Scan Request"]
        ScanResult["Scan Result"]
    end

    subgraph "Code Entity Space (TypeScript SDK)"
        CS["CodexSecurity Class"]
        SO["ScanOptions Interface"]
        RT["runtime.ts (Plugin Bootstrap)"]
        CT["ScanCostTracker"]
        WS["ScanWorkerStatus"]
    end

    subgraph "Execution Space"
        BP["_bundled_plugin (Python)"]
        CA["Codex Agent Runtime"]
    end

    User -->|instantiates| CS
    User -->|provides| SO
    CS -->|calls run()| RT
    RT -->|launches| BP
    CS -->|monitors| CT
    CS -->|emits| WS
    BP -->|executes via| CA
    CS -->|returns| ScanResult
```
Sources: [sdk/typescript/src/api.ts:210-242](), [sdk/typescript/src/runtime.ts:50-69](), [sdk/typescript/src/cost.ts:22-22](), [sdk/typescript/src/worker-progress.ts:45-47]()

---

### Main API Surface and Exports

The SDK exports a set of core classes, types, and functions from its entry point. For details on the primary orchestrator, see [CodexSecurity Class and Scan Lifecycle](#3.1).

- **`CodexSecurity`**: Main orchestrator class for scans, preflight checks, and authentication management.
- **`ScanOptions`**: Configuration options for running scans, event hooks (`onActivity`, `onProgress`, `onCost`, `onMeasurement`), and modes.
- **`ScanResult`**: Container holding findings, coverage documents, metrics, and report paths.
- **`CodexLoginHandle`**: Manages active authentication sessions (API keys or ChatGPT credentials).
- **Error Hierarchy**: Standardized error classes extending `CodexSecurityError`.

Sources: [sdk/typescript/src/api.ts:1-241](), [sdk/typescript/src/errors.ts:1-58]()

---

### SDK Sub-Topics and Child Pages

The SDK's responsibilities are divided across several specialized modules, detailed in the child pages below:

- **CodexSecurity Class and Scan Lifecycle**: For details on the constructor, `run()`, `preflight()`, `close()`, event hooks, and scan recovery/resume, see [CodexSecurity Class and Scan Lifecycle](#3.1).
- **Runtime, Credential Home, and Plugin Bootstrap**: For details on credential home preparation, strict permission enforcement (POSIX 0700 and Windows DACL/ACL inspection), locks, plugin bootstrap, and Python interpreter probing, see [Runtime, Credential Home, and Plugin Bootstrap](#3.2).
- **Scan Targets and Configuration**: For details on `ScanTarget` types, `normalizeTarget`, scan modes, deep scan settings, configuration merging, and the knowledge base feature, see [Scan Targets and Configuration](#3.3).
- **Cost Tracking and Budgets**: For details on `ScanCostTracker`, token aggregation, pricing contexts, estimation, batch cost pools, budget-increase prompts, and `ScanCostLimitExceededError`, see [Cost Tracking and Budgets](#3.4).
- **Authentication and Credentials**: For details on ChatGPT login, device code flow, API keys, AWS Bedrock and command providers, and credential storage isolation, see [Authentication and Credentials](#3.5).
- **Data Models and the Scan Contract**: For details on canonical JSON schemas (`ScanManifest`, `FindingsDocument`, `CoverageDocument`), finding fields, sealing, fingerprints, and size limits, see [Data Models and the Scan Contract](#3.6).
- **Severity Classification and Security Policy**: For details on severity rubric classification, severity stores, review records, and `SECURITY.md` policy generation, see [Severity Classification and Security Policy](#3.7).
- **Deduplication and Finding Workflows**: For details on the deduplication subsystem, review records, prompts, host protocols, and finding state machines, see [Deduplication and Finding Workflows](#3.8).

Sources: [sdk/typescript/src/api.ts:1-241](), [sdk/typescript/src/errors.ts:1-58]()

---

### Monitoring and Cost Control

Because scans utilize LLMs, the SDK provides robust mechanisms to track and limit costs. The `ScanCostTracker` polls session logs to aggregate token usage across all agent threads.

**Scan Execution Flow**
```mermaid
sequenceDiagram
    participant App as "User Application"
    participant SDK as "CodexSecurity"
    participant RT as "Runtime/Plugin"
    participant CT as "ScanCostTracker"

    App->>SDK: run(repository, options)
    SDK->>SDK: preflight()
    SDK->>RT: bootstrapPlugin()
    RT-->>SDK: Plugin Ready
    SDK->>CT: start tracking
    loop Scan Progress
        RT->>SDK: ScanEvent (token_count)
        SDK->>CT: update cost
        CT-->>App: onCost(ScanCost)
        SDK-->>App: onWorkerStatus(ScanWorkerStatus)
    end
    RT->>SDK: Scan Complete
    SDK->>App: ScanResult
```
Sources: [sdk/typescript/src/api.ts:237-330](), [sdk/typescript/src/cost.ts:22-22](), [sdk/typescript/src/worker-progress.ts:45-47]()

For details, see [Cost Tracking and Budgets](#3.4).

---

### Error Hierarchy

All SDK errors inherit from `CodexSecurityError` [sdk/typescript/src/errors.ts:4-9](). The error hierarchy allows for precise handling of common failure modes:

*   `AuthenticationRequiredError`: Triggered when no valid credentials are found [sdk/typescript/src/errors.ts:1-20]().
*   `ScanCostLimitExceededError`: Raised if the estimated USD cost exceeds the user-defined `maxCostUsd` [sdk/typescript/src/errors.ts:41-41]().
*   `OutputInsideProtectedRootError`: A security guard preventing artifacts from being written into the source repository [sdk/typescript/src/errors.ts:19-19]().
*   `PluginPythonUnavailableError`: Raised if a valid Python interpreter cannot be found during bootstrap [sdk/typescript/src/errors.ts:25-35]().

Sources: [sdk/typescript/src/errors.ts:1-58]()

---

### Versioning and Update Notices

The SDK package (`@openai/codex-security`) maintains strict semantic versioning rules prior to `1.0`, where minor releases may change public APIs. Interactive update notices and background checks monitor the public npm registry, honoring environment variables such as `CODEX_SECURITY_NO_UPDATE_NOTICE=1` to disable notification banners.

Sources: [sdk/typescript/README.md:22-31](), [sdk/typescript/docs/cli.md:43-62]()

---

# Page: CodexSecurity Class and Scan Lifecycle

# CodexSecurity Class and Scan Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/release.yml](.github/release.yml)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [sdk/typescript/AGENTS.md](sdk/typescript/AGENTS.md)
- [sdk/typescript/README.md](sdk/typescript/README.md)
- [sdk/typescript/docs/cli.md](sdk/typescript/docs/cli.md)
- [sdk/typescript/docs/hosted-scans.md](sdk/typescript/docs/hosted-scans.md)
- [sdk/typescript/scripts/check-package.mjs](sdk/typescript/scripts/check-package.mjs)
- [sdk/typescript/src/api.ts](sdk/typescript/src/api.ts)
- [sdk/typescript/src/cli.ts](sdk/typescript/src/cli.ts)
- [sdk/typescript/src/hosted-scan.ts](sdk/typescript/src/hosted-scan.ts)
- [sdk/typescript/src/scan-executor.ts](sdk/typescript/src/scan-executor.ts)
- [sdk/typescript/tests-ts/api-events.test.ts](sdk/typescript/tests-ts/api-events.test.ts)
- [sdk/typescript/tests-ts/api-post-scan.test.ts](sdk/typescript/tests-ts/api-post-scan.test.ts)
- [sdk/typescript/tests-ts/api.test.ts](sdk/typescript/tests-ts/api.test.ts)
- [sdk/typescript/tests-ts/cli-authentication.test.ts](sdk/typescript/tests-ts/cli-authentication.test.ts)
- [sdk/typescript/tests-ts/cli-patch.test.ts](sdk/typescript/tests-ts/cli-patch.test.ts)
- [sdk/typescript/tests-ts/cli-skills.test.ts](sdk/typescript/tests-ts/cli-skills.test.ts)
- [sdk/typescript/tests-ts/cli-verify-fix.test.ts](sdk/typescript/tests-ts/cli-verify-fix.test.ts)
- [sdk/typescript/tests-ts/cli.test.ts](sdk/typescript/tests-ts/cli.test.ts)
- [sdk/typescript/tests-ts/hosted-scan.test.ts](sdk/typescript/tests-ts/hosted-scan.test.ts)
- [sdk/typescript/tests-ts/package-tar-listing.test.ts](sdk/typescript/tests-ts/package-tar-listing.test.ts)
- [sdk/typescript/tests-ts/plugin-finding-detail-contract.test.ts](sdk/typescript/tests-ts/plugin-finding-detail-contract.test.ts)
- [sdk/typescript/tests-ts/scan-recovery.test.ts](sdk/typescript/tests-ts/scan-recovery.test.ts)
- [sdk/typescript/tests-ts/support/api-client.ts](sdk/typescript/tests-ts/support/api-client.ts)
- [sdk/typescript/tests-ts/support/api-events.ts](sdk/typescript/tests-ts/support/api-events.ts)

</details>



The `CodexSecurity` class serves as the primary entry point for the TypeScript SDK, orchestrating repository security scans, preflight validations, cost tracking, recovery workflows, and hosted scan execution.

## Purpose and Scope

This page covers the architectural design and implementation details of the `CodexSecurity` class and its supporting execution mechanisms. It details the constructor configuration, the `run()` execution pipeline, preflight checks, resource cleanup via `close()`, the `ScanOptions` configuration contract, real-time telemetry hooks (`onActivity`, `onProgress`, `onCost`, `onMeasurement`), the scan executor (`ScanExecutor`), scan recovery/resume logic, and hosted scans.

---

## The `CodexSecurity` Class

The `CodexSecurity` class encapsulates interactions with the underlying `codex` execution environment and the bundled Python security plugin [sdk/typescript/src/api.ts:210-235](). 

### Constructor and Configuration
The constructor accepts an optional `CodexSecurityConfig` object, allowing custom overrides for model selection, provider endpoints, and sandbox behavior [sdk/typescript/src/api.ts:228-235](). It initializes internal state trackers and prepares the execution context.

### `preflight()`
The `preflight()` method inspects the scan environment and target repository configuration without initiating a full scan execution [sdk/typescript/src/api.ts:244-247](). It returns a `ScanPreflight` contract containing:
* Resolved `NormalizedTarget` representing the scan scope [sdk/typescript/src/api.ts:164-175]().
* Effective authentication mode (`ScanAuthMode`) and credential source [sdk/typescript/src/api.ts:103-112]().
* Selected model configuration and reasoning effort settings [sdk/typescript/src/api.ts:96-102]().
* Calculated output and archive paths [sdk/typescript/src/api.ts:260-264]().

### `run()`
The primary execution method. It takes a repository path or target specification along with optional `ScanOptions`. It wraps execution in an operation tracker to enforce single-operation concurrency limits on the instance [sdk/typescript/src/api.ts:237-242]().

### `close()`
Releases resources, terminates active child processes, cleans up temporary workspace directories, and clears any active login handles [sdk/typescript/src/api.ts:365-385]().

Sources: [sdk/typescript/src/api.ts:210-385]()

---

## ScanOptions and Event Hooks

The `ScanOptions` interface provides callback hooks that allow consumers to monitor scan progression, token usage, worker states, and performance metrics in real time.

| Hook | Parameter Type | Description |
| :--- | :--- | :--- |
| `onActivity` | `ScanActivity` | Triggered when distinct security investigation activities or tool calls occur [sdk/typescript/src/api.ts:229-230]() |
| `onProgress` | `ScanProgress` | Reports phase transitions (`discovery`, `analyzing`, `finalizing`) and worker status updates [sdk/typescript/src/api.ts:235-240]() |
| `onCost` | `ScanCost` | Emitted when token usage updates, providing an estimated USD cost evaluation [sdk/typescript/src/api.ts:108-115]() |
| `onMeasurement` | `ScanUsageMeasurement` | Reports detailed telemetry measurements and session token aggregates [sdk/typescript/src/api.ts:110-117]() |

Sources: [sdk/typescript/src/api.ts:108-240](), [sdk/typescript/src/cost.ts:100-117]()

---

## The Scan Execution Pipeline and Executor

The scan lifecycle executes through a structured pipeline managed by `ScanExecutor` to uphold the Protected Root security model and guarantee environment integrity.

Title: Mapping Scan Concepts to Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[ "Scan Request" ]
        B[ "Security Boundary" ]
        C[ "Progress Tracking" ]
        D[ "Scan Result" ]
    end

    subgraph "Code Entity Space"
        A --> E[ "CodexSecurity.run" ]
        E --> F[ "normalizeTarget" ]
        
        B --> G[ "requireModelSafeOutputDir" ]
        B --> H[ "createIsolatedHome" ]
        
        C --> I[ "ScanCostTracker" ]
        C --> J[ "workerStatusFromEvent" ]
        
        D --> K[ "ScanResult" ]
        K --> L[ "ScanManifest" ]
    end
```
Sources: [sdk/typescript/src/api.ts:237-340](), [sdk/typescript/src/scan-executor.ts:1-50](), [sdk/typescript/src/cost.ts:100-115](), [sdk/typescript/src/result.ts:30-46]()

### Execution Flow in `run()`
1. **Target Normalization**: Validates target repository paths and resolves branch references or diff scopes [sdk/typescript/src/api.ts:249-251]().
2. **Environment Preflight**: Probes the Python interpreter, bootstraps the plugin manifest, and sets up the isolated `CODEX_HOME` [sdk/typescript/src/api.ts:253-254]().
3. **Output Isolation**: Creates a private, secure output directory outside the repository tree [sdk/typescript/src/api.ts:260-264]().
4. **Workbench Initialization**: Connects to the SQLite workbench database to register the scan transaction [sdk/typescript/src/api.ts:278-282]().
5. **Execution & Streaming**: Delegates to `ScanExecutor` to spawn the Codex thread and stream events through progress and cost listeners [sdk/typescript/src/api.ts:311-320]().
6. **Result Assembly**: Finalizes the scan contract, loads generated findings and coverage artifacts, and instantiates a `ScanResult` [sdk/typescript/src/api.ts:322-337]().

Sources: [sdk/typescript/src/api.ts:237-340](), [sdk/typescript/src/scan-executor.ts:1-80]()

---

## Scan Recovery, Resume, and Hosted Scans

Codex Security supports resuming interrupted scans and executing hosted scans through specialized protocol handlers.

Title: Mapping Recovery and Hosted Scan Concepts to Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[ "Interrupted Scan" ]
        B[ "Scan Resume" ]
        C[ "Hosted Scan Execution" ]
        D[ "Hosted Protocol" ]
    end

    subgraph "Code Entity Space"
        A --> E[ "explicitlyCanceled" ]
        A --> F[ "ScanInterruptedError" ]
        
        B --> G[ "runWorkbench" ]
        B --> H[ "matchCompletedScan" ]
        
        C --> I[ "runHostedScanProtocol" ]
        D --> J[ "ExternalPublicationError" ]
        D --> K[ "ScanExecutionResultSchema" ]
    end
```
Sources: [sdk/typescript/src/cli.ts:4-4](), [sdk/typescript/src/api.ts:176-187](), [sdk/typescript/src/hosted-scan-protocol.ts:1-30]()

### Recovery and Resume Mechanics
When a scan is interrupted due to network failures, explicit cancellations (`explicitlyCanceled`), or resource constraints (`ScanInterruptedError`), state persisted in the SQLite workbench allows resumption [sdk/typescript/src/api.ts:185-186](). The resume mechanism queries active scan records via `runWorkbench`, matches existing findings and coverage artifacts, and picks up execution from the last valid checkpoint.

### Hosted Scans
Hosted scans are orchestrated via `runHostedScanProtocol`, which coordinates remote execution environments, validates payloads against `ScanExecutionResultSchema`, and handles remote telemetry streams [sdk/typescript/src/cli.ts:176-176](). Errors during remote execution are caught and normalized into typed errors such as `ExternalPublicationError` or `ScanExecutionError`.

Sources: [sdk/typescript/src/cli.ts:176-176](), [sdk/typescript/src/scan-executor.ts:1-90](), [sdk/typescript/src/api.ts:176-187]()

---

# Page: Runtime, Credential Home, and Plugin Bootstrap

# Runtime, Credential Home, and Plugin Bootstrap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [evals/triage-finding/sastbench/scripts/sastbench-lib.mts](evals/triage-finding/sastbench/scripts/sastbench-lib.mts)
- [plugins/codex-security/.mcp.json](plugins/codex-security/.mcp.json)
- [plugins/codex-security/mcp-app/src/deep-scan/executor.ts](plugins/codex-security/mcp-app/src/deep-scan/executor.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts](plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts)
- [plugins/codex-security/mcp-app/src/helpers/helper-files.ts](plugins/codex-security/mcp-app/src/helpers/helper-files.ts)
- [plugins/codex-security/mcp-app/src/helpers/inventory-git.ts](plugins/codex-security/mcp-app/src/helpers/inventory-git.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_parent_sandbox.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_parent_sandbox.ts)
- [plugins/codex-security/mcp-app/tests/test_node_launcher.ts](plugins/codex-security/mcp-app/tests/test_node_launcher.ts)
- [plugins/codex-security/scripts/dispatch_inventory_tool](plugins/codex-security/scripts/dispatch_inventory_tool)
- [plugins/codex-security/scripts/launch_codex_security_mcp](plugins/codex-security/scripts/launch_codex_security_mcp)
- [plugins/codex-security/scripts/launch_codex_security_mcp.cmd](plugins/codex-security/scripts/launch_codex_security_mcp.cmd)
- [sdk/typescript/src/deep-scan.ts](sdk/typescript/src/deep-scan.ts)
- [sdk/typescript/src/provider-profile.ts](sdk/typescript/src/provider-profile.ts)
- [sdk/typescript/src/runtime.ts](sdk/typescript/src/runtime.ts)
- [sdk/typescript/src/trusted-executable.ts](sdk/typescript/src/trusted-executable.ts)
- [sdk/typescript/tests-ts/api-deep-scan-runtime-routing.test.ts](sdk/typescript/tests-ts/api-deep-scan-runtime-routing.test.ts)
- [sdk/typescript/tests-ts/api-direct-deep-scan.test.ts](sdk/typescript/tests-ts/api-direct-deep-scan.test.ts)
- [sdk/typescript/tests-ts/api-runtime-storage.test.ts](sdk/typescript/tests-ts/api-runtime-storage.test.ts)
- [sdk/typescript/tests-ts/direct-deep-scan.test.ts](sdk/typescript/tests-ts/direct-deep-scan.test.ts)
- [sdk/typescript/tests-ts/inventory-input.test.ts](sdk/typescript/tests-ts/inventory-input.test.ts)
- [sdk/typescript/tests-ts/mcp-launcher.test.ts](sdk/typescript/tests-ts/mcp-launcher.test.ts)
- [sdk/typescript/tests-ts/runtime.test.ts](sdk/typescript/tests-ts/runtime.test.ts)
- [sdk/typescript/tests-ts/support/temporary-directories.ts](sdk/typescript/tests-ts/support/temporary-directories.ts)
- [sdk/typescript/tests-ts/support/usage-rollout.ts](sdk/typescript/tests-ts/support/usage-rollout.ts)
- [sdk/typescript/tests-ts/trusted-executable.test.ts](sdk/typescript/tests-ts/trusted-executable.test.ts)

</details>



The runtime system in `@openai/codex-security` is responsible for preparing the execution environment required to run security scans. This includes preparing and locking isolated credential homes, enforcing strict POSIX and Windows filesystem permissions, resolving and bootstrapping the bundled or archive-based plugin, resolving trusted system executables, probing Python interpreters, and orchestrating workbench execution.

## Plugin Resolution and Marketplace

The SDK supports two primary modes for plugin resolution: using a bundled plugin shipped within the npm package or extracting a plugin from a ZIP archive. The system organizes these into a marketplace structure within the user's state directory.

### Key Functions
- `bundledPluginRoot()`: Locates the plugin directory by checking `bundledPluginCandidates`, searching for a directory containing a valid `.codex-plugin/plugin.json` manifest [sdk/typescript/src/runtime.ts:9]().
- `createMarketplace()`: Creates a structured marketplace directory, projecting local plugin files while ensuring only files allowed by the manifest contract are copied [sdk/typescript/tests-ts/runtime.test.ts:59-61]().
- `extractPluginZip()`: Handles secure extraction of plugin ZIP files, enforcing strict limits on entry counts, file sizes, and total expanded size to prevent zip-bomb attacks [sdk/typescript/src/runtime.ts:143-146]().

### Plugin Discovery Flow

**Title: Plugin Resolution Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Configuration"["User Configuration"]
        "NPM Package Distribution"["NPM Package Distribution"]
        "State Directory Storage"["State Directory Storage"]
    end

    subgraph "Code Entity Space"
        direction TB
        C["CodexSecurity Class"] -->|checks| P["config.pluginPath"]
        P -->|undefined| B["bundledPluginRoot()"]
        B -->|searches| BC["bundledPluginCandidates()"]
        BC -->|looks in| D1["dist/_bundled_plugin"]
        BC -->|looks in| D2["_bundled_plugin"]
        
        P -->|defined| RPP["resolvePluginPath()"]
        RPP -->|is .zip| EPZ["extractPluginZip()"]
        RPP -->|is dir| CM["createMarketplace()"]
        
        CM -->|writes to| MK["MARKETPLACE_NAME"]
    end
```
Sources: [sdk/typescript/src/runtime.ts:9](), [sdk/typescript/src/runtime.ts:124-141](), [sdk/typescript/tests-ts/runtime.test.ts:56-73]()

## Credential Home Preparation and Strict Permission Enforcement

To safeguard user credentials and API tokens, the runtime maintains an isolated credential home directory (`codexSecurityCredentialHome`) and enforces strict access controls [sdk/typescript/tests-ts/runtime.test.ts:81]().

### Permission Enforcement Rules
- **POSIX Systems**: Enforces strict `0700` permissions on the credential directory and private files using `chmod` [sdk/typescript/tests-ts/runtime.test.ts:16](). It validates output ancestry via `requirePrivateCredentialHome`, `requireSecureCredentialHome`, and `requireOutputDirectoryOwnership` [sdk/typescript/tests-ts/runtime.test.ts:98-103]().
- **Windows Systems**: Inspects Access Control Lists (ACLs) and Discretionary Access Control Lists (DACLs) using PowerShell scripts and helper functions such as `inspectWindowsCredentialAcl`, `streamWindowsCredentialAclDescriptors`, and `isLocalWindowsCredentialVolume` to ensure unauthorized principals lack access [sdk/typescript/tests-ts/runtime.test.ts:85-112]().

### Security Enforcement Flow

**Title: Credential Home and Permission Verification**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Filesystem Root"["Filesystem Root"]
        "Credential Security Guard"["Credential Security Guard"]
        "Platform Permission Enforcer"["Platform Permission Enforcer"]
    end

    subgraph "Code Entity Space"
        direction TB
        PCH["prepareCodexSecurityCredentialHome()"] -->|POSIX| RPCH["requirePrivateCredentialHome()"]
        RPCH -->|enforces| CHMOD["chmod(0700)"]
        
        PCH -->|Windows| IWCA["inspectWindowsCredentialAcl()"]
        IWCA -->|spawns| WCSA["windowsCredentialAncestorAclScript()"]
        WCSA -->|validates| DACL["DACL/ACL Descriptors"]
    end
```
Sources: [sdk/typescript/tests-ts/runtime.test.ts:75-113](), [sdk/typescript/src/runtime.ts:91]()

## Credential Home Locks

To prevent concurrent scan processes from corrupting shared credential states or sqlite databases within the state directory, the runtime implements a robust file-locking mechanism.

### Key Functions and Mechanisms
- `acquireCodexSecurityCredentialHomeLock()`: Acquires an exclusive lock on `.codex-security-scan.lock` using process heartbeats (`CREDENTIAL_LOCK_HEARTBEAT_MILLISECONDS`) and polling loops (`CREDENTIAL_LOCK_POLL_MILLISECONDS`) [sdk/typescript/tests-ts/runtime.test.ts:75]().
- **Stale Lock Recovery**: Handles incomplete or abandoned locks exceeding `INCOMPLETE_CREDENTIAL_LOCK_MILLISECONDS` by verifying active process IDs up to `MAX_PROCESS_ID`.

Sources: [sdk/typescript/tests-ts/runtime.test.ts:75](), [sdk/typescript/src/runtime.ts:148-154]()

## Trusted Executable Resolution

During multi-repository campaigns and sandbox preflights, the runtime must resolve system binaries (such as `git`, `python`, or `node`) safely, avoiding path traversal or untrusted local overrides within checkouts.

### Key Functions
- `resolveTrustedExecutable()`: Resolves a candidate executable by filtering out entries located within protected scan roots (`protectedRoot`) [sdk/typescript/src/trusted-executable.ts:134-138]().
- `inspectTrustedExecutable()`: Validates absolute and relative `PATH` entries, checking real paths and discarding unsafe directories [sdk/typescript/src/trusted-executable.ts:149-153]().
- `withProtectedExecutableRoots()`: Manages an `AsyncLocalStorage` scope (`campaignScope`) that tracks protected repository roots during multi-repository scans [sdk/typescript/src/trusted-executable.ts:33-89]().

Sources: [sdk/typescript/src/trusted-executable.ts:17-111](), [sdk/typescript/src/trusted-executable.ts:134-153]()

## Python Interpreter Probing

The plugin relies on an external Python 3.10+ interpreter for its backend scripts.

### Validation Steps
1. **Trusted Search**: Locates candidate Python binaries via `resolvePluginPython()` while ensuring the path does not reside within protected checkouts [sdk/typescript/tests-ts/runtime.test.ts:71]().
2. **Interpreter Probing**: Executes the candidate binary using `isPythonPathCandidate()` and `pluginExecutionEnvironment()` to verify runtime capability and sanitize environment variables [sdk/typescript/tests-ts/runtime.test.ts:64-89]().

Sources: [sdk/typescript/tests-ts/runtime.test.ts:1-3](), [sdk/typescript/tests-ts/runtime.test.ts:69-89]()

## Provider Profiles and Runtime State

The runtime maintains persistent state directories and interacts with the Python workbench database layer (`workbench_db.py`).

### Key Functions
- `runWorkbench()`: Spawns the Python workbench script using isolated Node/Python execution environments (`workbenchEnvironment()`), ensuring sensitive API keys are properly scrubbed or passed securely [sdk/typescript/tests-ts/runtime.test.ts:105-106]().
- `codexSecurityStateDirectory()`: Computes or retrieves the isolated state container path for sessions, locks, and logs [sdk/typescript/tests-ts/runtime.test.ts:83]().

Sources: [sdk/typescript/tests-ts/runtime.test.ts:83](), [sdk/typescript/tests-ts/runtime.test.ts:105-106](), [sdk/typescript/src/runtime.ts:112-119]()

---

# Page: Scan Targets and Configuration

# Scan Targets and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/project-configuration.md](docs/project-configuration.md)
- [plugins/codex-security/mcp-app/src/workbench/severity.ts](plugins/codex-security/mcp-app/src/workbench/severity.ts)
- [plugins/codex-security/mcp-app/tests/test_workbench_severity.ts](plugins/codex-security/mcp-app/tests/test_workbench_severity.ts)
- [sdk/typescript/schemas/project-config.schema.json](sdk/typescript/schemas/project-config.schema.json)
- [sdk/typescript/src/classify-scan-severity.ts](sdk/typescript/src/classify-scan-severity.ts)
- [sdk/typescript/src/classify-severity.ts](sdk/typescript/src/classify-severity.ts)
- [sdk/typescript/src/config.ts](sdk/typescript/src/config.ts)
- [sdk/typescript/src/knowledge-base.ts](sdk/typescript/src/knowledge-base.ts)
- [sdk/typescript/src/multiscan.ts](sdk/typescript/src/multiscan.ts)
- [sdk/typescript/src/project-config-schema.ts](sdk/typescript/src/project-config-schema.ts)
- [sdk/typescript/src/project-config.ts](sdk/typescript/src/project-config.ts)
- [sdk/typescript/src/scan-settings.ts](sdk/typescript/src/scan-settings.ts)
- [sdk/typescript/src/severity-store.ts](sdk/typescript/src/severity-store.ts)
- [sdk/typescript/src/targets.ts](sdk/typescript/src/targets.ts)
- [sdk/typescript/tests-ts/api-preflight-config.test.ts](sdk/typescript/tests-ts/api-preflight-config.test.ts)
- [sdk/typescript/tests-ts/api-provider-isolation.test.ts](sdk/typescript/tests-ts/api-provider-isolation.test.ts)
- [sdk/typescript/tests-ts/classify-scan-severity.test.ts](sdk/typescript/tests-ts/classify-scan-severity.test.ts)
- [sdk/typescript/tests-ts/classify-severity.test.ts](sdk/typescript/tests-ts/classify-severity.test.ts)
- [sdk/typescript/tests-ts/cli-project-config.test.ts](sdk/typescript/tests-ts/cli-project-config.test.ts)
- [sdk/typescript/tests-ts/config.test.ts](sdk/typescript/tests-ts/config.test.ts)
- [sdk/typescript/tests-ts/knowledge-base.test.ts](sdk/typescript/tests-ts/knowledge-base.test.ts)
- [sdk/typescript/tests-ts/multiscan-checkout.test.ts](sdk/typescript/tests-ts/multiscan-checkout.test.ts)
- [sdk/typescript/tests-ts/multiscan-recovery.test.ts](sdk/typescript/tests-ts/multiscan-recovery.test.ts)
- [sdk/typescript/tests-ts/multiscan.test.ts](sdk/typescript/tests-ts/multiscan.test.ts)
- [sdk/typescript/tests-ts/project-config.test.ts](sdk/typescript/tests-ts/project-config.test.ts)
- [sdk/typescript/tests-ts/scan-resume.test.ts](sdk/typescript/tests-ts/scan-resume.test.ts)
- [sdk/typescript/tests-ts/targets.test.ts](sdk/typescript/tests-ts/targets.test.ts)

</details>



This section details how Codex Security defines, validates, and normalizes the subjects of a security scan, alongside the configuration system, scan modes, and the knowledge base feature that govern the execution of underlying AI agents.

## Scan Targets

A `ScanTarget` represents the scope of analysis. The SDK supports three primary categories of targets: full repositories, specific file paths, and Git-based differences.

### ScanTarget Types

| Type | Description | Code Entity |
| :--- | :--- | :--- |
| **Repository** | Scans the entire directory content. | `"repository"` |
| **Paths** | Scans a specific subset of files or directories. | `readonly string[]` |
| **DiffTarget** | Scans changes between refs or the working tree. | `DiffTarget` class |

### Target Normalization
The target resolution and normalization subsystem converts raw user input into a standardized `NormalizedTarget` structure [sdk/typescript/src/targets.ts:125-132](). This process ensures that all paths are relative to the repository root and that Git references are properly validated.

1.  **Repository Validation**: The target path is resolved and checked for directory existence [sdk/typescript/src/targets.ts:134-162]().
2.  **Path Sanitization**: For path-based targets, the system inspects components to prevent traversal or invalid filesystem entries.
3.  **Git Ref Resolution**: For `DiffTarget`, Git commands bind human-readable references to concrete commit specifications.

### DiffTarget Specifications
The `DiffTarget` class [sdk/typescript/src/targets.ts:65-95]() provides explicit constructors for differential analysis:
*   **Refs**: Compares two distinct Git references (`base` and `head`) [sdk/typescript/src/targets.ts:80-88]().
*   **Working Tree**: Compares a base reference against the uncommitted state of the working tree [sdk/typescript/src/targets.ts:90-94]().

Sources: [sdk/typescript/src/targets.ts:57-120](), [sdk/typescript/tests-ts/targets.test.ts:20-35]()

---

## Configuration System and Overrides

Codex Security uses a hierarchical configuration system that merges internal defaults with project-level files and explicit CLI/SDK overrides.

### Data Flow: Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLT["Project Configuration YAML/JSON"]
        ENV["Environment Variables CODEX_API_KEY"]
    end

    subgraph "Code Entity Space"
        CSC["CodexSecurityConfig sdk/typescript/src/config.ts"]
        DDC["DEFAULT_CODEX_CONFIG sdk/typescript/src/config.ts"]
        MCC["mergedCodexConfig sdk/typescript/src/config.ts"]
        SMC["scanModelConfiguration sdk/typescript/src/config.ts"]
    end

    NLT -->|parsed into| CSC
    CSC --> MCC
    DDC --> MCC
    MCC --> SMC
    ENV --> SMC
```
Sources: [sdk/typescript/src/config.ts:15-90](), [sdk/typescript/src/project-config.ts:1-30]()

### CodexSecurityConfig and Overrides
The `CodexSecurityConfig` interface [sdk/typescript/src/config.ts:15-19]() accepts `codexOverrides`, which are deep-merged with `DEFAULT_CODEX_CONFIG` [sdk/typescript/src/config.ts:70-90]().

*   **Default Model**: The system targets `gpt-5.6-sol` with `xhigh` reasoning effort by default [sdk/typescript/src/config.ts:70-90]().
*   **Validation**: Overrides undergo strict validation to prevent invalid parameters or unauthorized modifications to core plugin execution properties.

### Atomic Configuration Writing
When the SDK needs to serialize or persist configuration states, it writes configuration atomically [sdk/typescript/src/config.ts:3-4]():
1.  **Atomicity**: Data is written via temporary files followed by an atomic rename operation.
2.  **Permissions**: Files are created with restricted permissions (`0o600`) to safeguard sensitive parameters.

Sources: [sdk/typescript/src/config.ts:1-125](), [sdk/typescript/tests-ts/config.test.ts:48-120]()

---

## Scan Modes and Deep Scan Settings

The execution engine supports distinct operational modes determining scan depth and thoroughness.

### Scan Modes
*   **Standard**: Executes a single-pass analytical sweep over the target repository or path scope.
*   **Deep**: Engages multi-pass discovery workflows, iterative subagent execution, and deep reasoning loops.

### Deep Scan Configuration Settings
Deep scan behaviors are governed by parameters such as `workers`, `maxDiscoveryRuns`, `stopAfterNoNew`, and maximum time constraints [sdk/typescript/tests-ts/scan-resume.test.ts:196-210](). These settings can be declared in project configurations or overridden via API options [docs/project-configuration.md:90-100]().

Sources: [docs/project-configuration.md:85-125](), [sdk/typescript/tests-ts/scan-resume.test.ts:180-210]()

---

## The Knowledge Base Feature

The knowledge base feature allows operators to supply auxiliary reference documents (such as architecture guides, compliance requirements, or internal security rubrics) to inform the scanning agents.

### Document Processing Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        DOC["User Document Paths markdown, txt, pdf, docx"]
    end

    subgraph "Code Entity Space"
        KBS["readKnowledgeBaseSnapshot sdk/typescript/src/knowledge-base.ts"]
        PKB["prepareKnowledgeBase sdk/typescript/src/knowledge-base.ts"]
        TMP["Temporary Directory 0o600 Files"]
    end

    DOC -->|discovered & validated| KBS
    KBS -->|extracted & normalized| PKB
    PKB -->|written securely| TMP
```
Sources: [sdk/typescript/src/knowledge-base.ts:48-190](), [sdk/typescript/tests-ts/knowledge-base.test.ts:31-88]()

### Implementation Details
*   **Supported Formats**: `.md`, `.markdown`, `.txt`, `.pdf`, and `.docx` [sdk/typescript/src/knowledge-base.ts:27-33]().
*   **Text Extraction**: 
    *   PDF documents are parsed to extract operator text streams [sdk/typescript/src/knowledge-base.ts:121-123]().
    *   DOCX archives are unpacked to read and sanitize `word/document.xml` contents [sdk/typescript/src/knowledge-base.ts:124-125]().
*   **Isolation**: Extracted textual assets are deposited into restricted temporary storage directories with strict permission enforcement prior to being fed into the scan context [sdk/typescript/src/knowledge-base.ts:152-190]().

Sources: [sdk/typescript/src/knowledge-base.ts:35-190](), [sdk/typescript/tests-ts/knowledge-base.test.ts:90-140]()

---

# Page: Cost Tracking and Budgets

# Cost Tracking and Budgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/scripts/snapshot_sqlite.py](plugins/codex-security/scripts/snapshot_sqlite.py)
- [plugins/codex-security/scripts/workbench/storage.py](plugins/codex-security/scripts/workbench/storage.py)
- [plugins/codex-security/scripts/workbench_publication.py](plugins/codex-security/scripts/workbench_publication.py)
- [plugins/codex-security/scripts/workbench_scan_usage.py](plugins/codex-security/scripts/workbench_scan_usage.py)
- [plugins/codex-security/scripts/workbench_validation.py](plugins/codex-security/scripts/workbench_validation.py)
- [plugins/codex-security/tests/test_finding_issue_receipts.py](plugins/codex-security/tests/test_finding_issue_receipts.py)
- [plugins/codex-security/tests/test_workbench_scan_archive.py](plugins/codex-security/tests/test_workbench_scan_archive.py)
- [plugins/codex-security/tests/test_workbench_scan_usage.py](plugins/codex-security/tests/test_workbench_scan_usage.py)
- [sdk/typescript/src/component-scan.ts](sdk/typescript/src/component-scan.ts)
- [sdk/typescript/src/cost-model.ts](sdk/typescript/src/cost-model.ts)
- [sdk/typescript/src/cost.ts](sdk/typescript/src/cost.ts)
- [sdk/typescript/src/scan-dashboard.ts](sdk/typescript/src/scan-dashboard.ts)
- [sdk/typescript/tests-ts/component-scan.test.ts](sdk/typescript/tests-ts/component-scan.test.ts)
- [sdk/typescript/tests-ts/cost-context.test.ts](sdk/typescript/tests-ts/cost-context.test.ts)
- [sdk/typescript/tests-ts/cost-model.property.test.ts](sdk/typescript/tests-ts/cost-model.property.test.ts)
- [sdk/typescript/tests-ts/cost.test.ts](sdk/typescript/tests-ts/cost.test.ts)
- [sdk/typescript/tests-ts/scan-dashboard.test.ts](sdk/typescript/tests-ts/scan-dashboard.test.ts)
- [sdk/typescript/tests-ts/workbench-compressed-usage.test.ts](sdk/typescript/tests-ts/workbench-compressed-usage.test.ts)

</details>



This page details the mechanisms used by the Codex Security SDK and CLI to monitor financial costs, aggregate token usage across parent and worker threads, enforce cost boundaries, and manage interactive budget adjustments.

## Cost Tracking Architecture and `ScanCostTracker`

The `ScanCostTracker` class is responsible for aggregating token usage and estimating USD costs during a scan. It coordinates polling session JSONL artifacts and querying the workbench database via `readScanBudgetUsage` to capture spending across primary scan threads and delegated worker threads `[sdk/typescript/src/cost.ts:46-111]()`.

### Implementation and Data Flow

The tracker monitors execution sessions within the designated storage directories `[sdk/typescript/src/cost.ts:112]()`. It links parent threads and child worker threads to assemble a unified usage picture `[sdk/typescript/src/cost.ts:46-111]()`.

**Cost Tracking & Thread Aggregation Data Flow**

```mermaid
graph TD
    subgraph "Code Entity Space"
        S1["ScanCostTracker.refresh()"]
        S2["readScanBudgetUsage()"]
        S3["workbenchArgs('read-scan-usage')"]
        S4["estimateScanCost(model, usage, context)"]
        S5["tokenUsage(value)"]
    end

    subgraph "Natural Language Space"
        P1["Poll Session Files & Workbench DB"]
        P2["Aggregate Parent & Worker Tokens"]
        P3["Calculate USD Cost Range"]
    end

    P1 --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> P3
```
Sources: [sdk/typescript/src/cost.ts:46-111](), [sdk/typescript/src/cost-model.ts:129-208]()

## Pricing and Estimation (`cost-model.ts`)

Cost calculation is centralized in `sdk/typescript/src/cost-model.ts`, which defines pricing tables for standard models in nanodollars per token `[sdk/typescript/src/cost-model.ts:58-116]()`. The `estimateScanCost` function normalizes raw usage via `tokenUsage` and evaluates short-context and long-context rates against published provider pricing `[sdk/typescript/src/cost-model.ts:129-230]()`.

| Model | Input (per 1M) | Cached Input (per 1M) | Cache Write (per 1M) | Output (per 1M) |
| :--- | :--- | :--- | :--- | :--- |
| `gpt-5.5` | $5.00 | $0.50 | $5.00 | $30.00 |
| `gpt-5.6` / `-sol` | $4.00 | $0.40 | $5.00 | $20.00 |
| `gpt-6-sol` | $2.00 | $0.20 | $2.50 | $10.00 |
| `gpt-6-cyber` | $20.00 | $2.00 | $25.00 | $100.00 |

Sources: [sdk/typescript/src/cost-model.ts:58-116](), [sdk/typescript/src/cost-model.ts:129-230]()

## Batch Cost Pools and Cost Limits

When executing multi-repository campaigns or component-level scans across multiple workers, `BatchCostPool` coordinates budget allocation and enforces spending limits `[sdk/typescript/src/component-scan.ts:167-174]()`. 

If a scan or batch exceeds its permitted expenditure threshold (`maxCostUsd` or `maxTotalCostUsd`), the engine throws a `ScanCostLimitExceededError` `[sdk/typescript/src/component-scan.ts:41]()`.

**Cost Limit Enforcement Flow**

```mermaid
graph TD
    subgraph "Code Entity Space"
        C1["BatchCostPool"]
        C2["scanCodexHome()"]
        C3["ScanCostLimitExceededError"]
        C4["ScanDashboard"]
    end

    subgraph "Natural Language Space"
        N1["Allocate Share per Component"]
        N2["Monitor Cumulative Token Cost"]
        N3["Trigger Budget Prompt or Abort Scan"]
    end

    C1 --> N1
    N1 --> C2
    C2 --> C3
    C3 --> C4
    C4 --> N3
```
Sources: [sdk/typescript/src/component-scan.ts:41](), [sdk/typescript/src/component-scan.ts:167-174](), [sdk/typescript/src/scan-dashboard.ts:185-190]()

## Budget-Increase Prompts and Terminal Dashboard Integration

The terminal dashboard (`ScanDashboard` in `sdk/typescript/src/scan-dashboard.ts`) handles interactive budget events `[sdk/typescript/src/scan-dashboard.ts:153-190]()`. When a scan approaches or hits configured budget constraints, `ScanDashboard` renders budget-increase prompt structures, allowing operators to dynamically authorize higher cost limits or abort execution safely `[sdk/typescript/src/scan-dashboard.ts:185-190]()`.

Sources: [sdk/typescript/src/scan-dashboard.ts:153-190](), [sdk/typescript/tests-ts/scan-dashboard.test.ts:209-212]()

---

# Page: Authentication and Credentials

# Authentication and Credentials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/.mcp.json](plugins/codex-security/.mcp.json)
- [plugins/codex-security/mcp-app/src/deep-scan/executor.ts](plugins/codex-security/mcp-app/src/deep-scan/executor.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts](plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_parent_sandbox.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_parent_sandbox.ts)
- [sdk/typescript/src/auth.ts](sdk/typescript/src/auth.ts)
- [sdk/typescript/src/runtime.ts](sdk/typescript/src/runtime.ts)
- [sdk/typescript/tests-ts/api-credentials.test.ts](sdk/typescript/tests-ts/api-credentials.test.ts)
- [sdk/typescript/tests-ts/api-runtime-storage.test.ts](sdk/typescript/tests-ts/api-runtime-storage.test.ts)
- [sdk/typescript/tests-ts/auth.test.ts](sdk/typescript/tests-ts/auth.test.ts)
- [sdk/typescript/tests-ts/runtime.test.ts](sdk/typescript/tests-ts/runtime.test.ts)

</details>



This page covers the authentication and credential management subsystems implemented in `sdk/typescript/src/auth.ts` and managed via `sdk/typescript/src/runtime.ts`. It details ChatGPT login flows, device code authentication, ambient and stored API keys, AWS Bedrock and command providers, isolated credential home storage with strict permissions, account status checking, logout procedures, and credential isolation tests.

---

## Overview of Authentication Flows

Authentication is coordinated through `sdk/typescript/src/auth.ts`, which wraps executable spawn operations for the underlying `codex` binary [sdk/typescript/src/auth.ts:1-21]. The system supports multiple authentication strategies:
1. **Ambient API Keys**: Credentials imported directly from environment variables such as `OPENAI_API_KEY` or `CODEX_API_KEY` [sdk/typescript/src/auth.ts:39-48]().
2. **Stored API Keys**: Keys provided via non-interactive login commands and persisted inside the configured Codex home directory [sdk/typescript/tests-ts/auth.test.ts:118-129]().
3. **Interactive Device Authorization**: ChatGPT-based authentication where verification URLs and one-time codes are parsed from child process output streams [sdk/typescript/tests-ts/auth.test.ts:172-183]().
4. **Command and Bedrock Providers**: Custom command-line authentication helpers and AWS Bedrock/OIDC credential handoffs [plugins/codex-security/.mcp.json:27-42](), [sdk/typescript/tests-ts/api-credentials.test.ts:38-184]().

**Sources:** [sdk/typescript/src/auth.ts:1-21](), [sdk/typescript/src/auth.ts:39-48](), [sdk/typescript/tests-ts/auth.test.ts:118-183](), [plugins/codex-security/.mcp.json:27-42]()

---

## Interactive Login and `CodexLoginHandle`

Interactive login processes (such as ChatGPT device code authentication) are managed by the `CodexLoginHandle` class defined in `sdk/typescript/src/auth.ts` [sdk/typescript/src/auth.ts:94-220]().

### Instruction Extraction and Data Flow
`CodexLoginHandle` spawns the `codex` login process with `stdio: ["pipe", "pipe", "pipe"]` and monitors `stdout` and `stderr` streams for verification URLs and user codes [sdk/typescript/src/auth.ts:121-138]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        Handle["CodexLoginHandle [sdk/typescript/src/auth.ts:94]"]
        Spawn["spawn() [sdk/typescript/src/auth.ts:121]"]
        Record["#recordOutput() [sdk/typescript/src/auth.ts:133]"]
        UrlReady["#urlReady Promise [sdk/typescript/src/auth.ts:97]"]
        DeviceReady["#deviceReady Promise [sdk/typescript/src/auth.ts:98]"]
    end

    Spawn -- "ChildProcessWithoutNullStreams" --> Handle
    Handle -- "stdout/stderr data event" --> Record
    Record -- "parse URL and code" --> UrlReady
    Record -- "parse device code" --> DeviceReady

    subgraph "Natural Language Space"
        URL["Verification URL (\"https://127.auth.example.test/device\")"]
        Code["One-Time User Code (\"8356-V2EGR\")"]
    end

    UrlReady -.-> URL
    DeviceReady -.-> Code
```
**Sources:** [sdk/typescript/src/auth.ts:94-138](), [sdk/typescript/tests-ts/auth.test.ts:172-183]()

### Process Termination and Stream Flushing
To prevent hanging handles when processes exit or get canceled, `CodexLoginHandle` implements graceful termination with a fallback timeout:
* **Grace Period**: `cancel()` sends `SIGTERM`, waiting up to `LOGIN_CHILD_TERMINATION_GRACE_MS` (1,000ms) before issuing `SIGKILL` and destroying pipes [sdk/typescript/src/auth.ts:23-24](), [sdk/typescript/src/auth.ts:199-218]().
* **Instruction Waiters**: Callers can await `waitForInstructions({ deviceCode: true })` to block until instructions are successfully parsed without waiting for process completion [sdk/typescript/src/auth.ts:192-197]().

**Sources:** [sdk/typescript/src/auth.ts:23-24](), [sdk/typescript/src/auth.ts:192-218](), [sdk/typescript/tests-ts/auth.test.ts:172-183]()

---

## API Keys, Ambient Import, and Command Providers

### API Key Login (`loginApiKey`)
Non-interactive API key authentication passes keys directly into the `stdin` stream of the `codex login --with-api-key` subcommand [sdk/typescript/tests-ts/auth.test.ts:118-129](). The SDK filters out restricted ambient environment keys (`OPENAI_API_KEY`, `CODEX_API_KEY`) when managing isolated configurations where necessary [sdk/typescript/src/auth.ts:39-48]().

### Command-Based and Bedrock Providers
The SDK supports external credential providers defined in TOML configuration profiles [sdk/typescript/tests-ts/api-credentials.test.ts:68-124](). This includes:
* **Command Providers**: Spawning external helper scripts or binaries (configured via `auth.command`) to retrieve dynamic tokens or execute custom authentication handshakes without importing ambient keys into untrusted contexts [sdk/typescript/tests-ts/api-credentials.test.ts:68-83]().
* **AWS Bedrock and OIDC Providers**: Propagating AWS credential variables (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN`, `AWS_BEARER_TOKEN_BEDROCK`, `AWS_ROLE_ARN`, etc.) through runtime boundaries into deep worker execution environments [plugins/codex-security/.mcp.json:27-42](), [plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts:140-147]().

**Sources:** [sdk/typescript/src/auth.ts:39-48](), [sdk/typescript/tests-ts/auth.test.ts:118-129](), [sdk/typescript/tests-ts/api-credentials.test.ts:68-124](), [plugins/codex-security/.mcp.json:27-42]()

---

## Credential Storage and Isolation

### Credential Home Directory (`CODEX_HOME`)
Credentials, tokens, and configuration files are stored within an isolated credential home directory [sdk/typescript/tests-ts/auth.test.ts:78-83](). The active home directory is resolved via `configuredCodexHome()`, defaulting to `~/.codex` if `CODEX_HOME` is unset [sdk/typescript/src/auth.ts:51-59]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        Home["configuredCodexHome() [sdk/typescript/src/auth.ts:51]"]
        ReadConfig["readCodexHomeConfig() [sdk/typescript/src/auth.ts:62]"]
        Parser["parse() (smol-toml) [sdk/typescript/src/auth.ts:68]"]
        File["config.toml [sdk/typescript/src/auth.ts:66]"]
    end

    Home -- "join(home, config.toml)" --> File
    File -- "readFile()" --> ReadConfig
    ReadConfig -- "parse TOML" --> Parser

    subgraph "Natural Language Space"
        TOML["Model Provider & Auth Config File"]
    end

    Parser -.-> TOML
```
**Sources:** [sdk/typescript/src/auth.ts:51-83](), [sdk/typescript/tests-ts/auth.test.ts:78-96]()

### Strict Permission Enforcement
To ensure credential isolation, the runtime enforces strict permissions on state directories and credential files:
* **POSIX Systems**: Enforces strict directory ownership and permissions (POSIX `0700` and file permissions `0600`) to prevent unauthorized local user access [sdk/typescript/tests-ts/runtime.test.ts:98-116]().
* **Windows Systems**: Inspects and validates Windows Access Control Lists (DACL/ACL inspection via `inspectWindowsCredentialAcl`) to guarantee that sensitive credential volumes remain private [sdk/typescript/tests-ts/runtime.test.ts:85-88]().

**Sources:** [sdk/typescript/tests-ts/runtime.test.ts:85-116](), [sdk/typescript/tests-ts/api-credentials.test.ts:171-176]()

---

## Account Status and Logout

Account lifecycle management is handled by calling underlying CLI inspection commands:
* **Account Status**: `accountStatus()` executes `codex login status`, parses stdout/stderr, and returns an `AccountStatus` object indicating authentication state and details [sdk/typescript/src/auth.ts:89-92](), [sdk/typescript/tests-ts/auth.test.ts:163-170]().
* **Logout**: `logout()` executes `codex logout` to clear stored session tokens and remove local login markers from the credential home [sdk/typescript/tests-ts/auth.test.ts:163-170]().

**Sources:** [sdk/typescript/src/auth.ts:89-92](), [sdk/typescript/tests-ts/auth.test.ts:163-170]()

---

# Page: Data Models and the Scan Contract

# Data Models and the Scan Contract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/mcp-app/src/artifact-contracts.ts](plugins/codex-security/mcp-app/src/artifact-contracts.ts)
- [plugins/codex-security/mcp-app/tests/test_artifact_contracts.ts](plugins/codex-security/mcp-app/tests/test_artifact_contracts.ts)
- [plugins/codex-security/mcp-app/tests/test_artifact_foundation.ts](plugins/codex-security/mcp-app/tests/test_artifact_foundation.ts)
- [plugins/codex-security/references/final-report.md](plugins/codex-security/references/final-report.md)
- [plugins/codex-security/schemas/definitions/artifact-common.schema.json](plugins/codex-security/schemas/definitions/artifact-common.schema.json)
- [plugins/codex-security/scripts/finalize_scan_contract.py](plugins/codex-security/scripts/finalize_scan_contract.py)
- [plugins/codex-security/scripts/report_projection.py](plugins/codex-security/scripts/report_projection.py)
- [plugins/codex-security/tests/test_finalize_scan_contract.py](plugins/codex-security/tests/test_finalize_scan_contract.py)
- [plugins/codex-security/tests/test_report_projection.py](plugins/codex-security/tests/test_report_projection.py)
- [plugins/codex-security/tests/test_windows_scan_local_files.py](plugins/codex-security/tests/test_windows_scan_local_files.py)
- [sdk/typescript/src/cloud-publish.ts](sdk/typescript/src/cloud-publish.ts)
- [sdk/typescript/src/contract.ts](sdk/typescript/src/contract.ts)
- [sdk/typescript/src/findings-import.ts](sdk/typescript/src/findings-import.ts)
- [sdk/typescript/src/import-scan.ts](sdk/typescript/src/import-scan.ts)
- [sdk/typescript/tests-ts/cli-cloud-publish.test.ts](sdk/typescript/tests-ts/cli-cloud-publish.test.ts)
- [sdk/typescript/tests-ts/cloud-publish.test.ts](sdk/typescript/tests-ts/cloud-publish.test.ts)
- [sdk/typescript/tests-ts/contract.test.ts](sdk/typescript/tests-ts/contract.test.ts)
- [sdk/typescript/tests-ts/findings-import-literal-fields.test.ts](sdk/typescript/tests-ts/findings-import-literal-fields.test.ts)
- [sdk/typescript/tests-ts/findings-import-record-endings.test.ts](sdk/typescript/tests-ts/findings-import-record-endings.test.ts)
- [sdk/typescript/tests-ts/findings-import.test.ts](sdk/typescript/tests-ts/findings-import.test.ts)
- [sdk/typescript/tests-ts/import-scan.test.ts](sdk/typescript/tests-ts/import-scan.test.ts)

</details>



This page details the canonical JSON schemas, data models, sealing mechanisms, and contract validation logic that govern completed scans in Codex Security. These contracts ensure strict interoperability between the Python execution engine (`plugins/codex-security/scripts/finalize_scan_contract.py`), the TypeScript SDK (`sdk/typescript/src/contract.ts`), and the persistent workbench.

## Overview of Canonical Documents

A completed scan bundle is structured around three primary JSON documents stored within the scan directory (`<scan_dir>`). Once finalized and sealed, these files become immutable references representing the scan state [plugins/codex-security/references/final-report.md:3-4]().

| Document | Primary Role | Size / Integrity Constraints |
| :--- | :--- | :--- |
| `scan-manifest.json` | Immutable record containing metadata, targets, timestamps, and artifact SHA-256 hashes. | Bounded to 16 MiB; requires production validation. |
| `findings.json` | Semantic security finding items, including evidence, attack paths, and remediation guidance. | Bounded to 128 MiB; must contain unique occurrence identifiers. |
| `coverage.json` | Structured summary of reviewed code surfaces and inventory execution strategies. | Bounded to 32 MiB; mirrors scan scope constraints. |

Sources: [plugins/codex-security/references/final-report.md:3-4](), [sdk/typescript/src/contract.ts:28-44]()

### Scan Finalization and Contract Loading Flow

The following diagram bridges the natural language concepts of scan finalization to the exact code entities responsible for generating and validating the scan contract.

**Scan Finalization and Contract Loading Flow**
```mermaid
graph TD
    subgraph "Python Execution Space"
        A["Candidate Ledger (.jsonl)"] --> B["finalize_scan.py & finalize_scan_contract.py"]
        B --> C["scan-manifest.json"]
        B --> D["findings.json"]
        B --> E["coverage.json"]
        B --> F["report.md Projection (report_projection.py)"]
    end

    subgraph "TypeScript SDK Space"
        C & D & E --> G["loadContract() (sdk/typescript/src/contract.ts)"]
        G --> H["loadContractWithScanDirectory() (sdk/typescript/src/contract.ts)"]
        H --> I["loadSealedContract() (plugins/codex-security/mcp/helpers.mjs)"]
        I --> J["validateExpectation() (sdk/typescript/src/contract.ts)"]
        J --> K["LoadedContract Object"]
    end

    style B stroke-width:2px
    style G stroke-width:2px
    style I stroke-width:2px
```
Sources: [plugins/codex-security/scripts/finalize_scan_contract.py:1-40](), [sdk/typescript/src/contract.ts:84-119]()

---

## Canonical Data Models

The TypeScript SDK exposes interfaces mirroring the core JSON schemas to provide strict type safety during analysis, import, and publication [sdk/typescript/src/contract.ts:6-10]().

### ScanManifest and Target Contracts
The `ScanManifest` structure captures scan parameters, execution metadata, and output artifacts. Code targets are classified by `TargetKind`, which dictates required coordinate fields:
*   `git_revision`: Requires an exact immutable `revision` [plugins/codex-security/scripts/finalize_scan_contract.py:48-56]().
*   `git_worktree`: Requires a `snapshotDigest` [plugins/codex-security/scripts/finalize_scan_contract.py:48-57]().
*   `git_diff`: Requires `snapshotDigest` and change set metadata [plugins/codex-security/scripts/finalize_scan_contract.py:48-58]().
*   `directory_snapshot`: Requires a `snapshotDigest` computed over local files [plugins/codex-security/scripts/finalize_scan_contract.py:48-59]().

Snapshot digests are deterministically formatted as `codex-security-snapshot/v1:sha256:<hex>` [sdk/cloud-publish.ts:133-134]().

Sources: [plugins/codex-security/scripts/finalize_scan_contract.py:48-60](), [sdk/typescript/src/cloud-publish.ts:130-135]()

### FindingsDocument and Finding Fields
The `FindingsDocument` wraps an array of individual `Finding` records [sdk/typescript/src/findings-import.ts:116-174](). Each finding instance incorporates the following canonical property groups:
*   **Severity & Confidence**: Calibrated vulnerability levels (`critical`, `high`, `medium`, `low`, `informational`) and confidence evaluations (`high`, `medium`, `low`) with supporting rationales [plugins/codex-security/scripts/finalize_scan_contract.py:46-47]().
*   **Taxonomy**: Categorization tags, rule identifiers (`ruleId`), and mapped Common Weakness Enumeration (`cwe`) keys [plugins/codex-security/references/final-report.md:22]().
*   **Locations**: File paths and exact line intervals (`startLine`, `endLine`) designating the vulnerability or affected control point [plugins/codex-security/references/final-report.md:23]().
*   **Code Evidence**: Structured code snippets (`codeEvidence`) displaying exact lines and contextual explanations [plugins/codex-security/tests/test_report_projection.py:159-173]().
*   **Attack Path & Remediation**: Narrative or structured paths outlining reachability alongside markdown instructions (`remediation`), regression tests (`remediationTests`), and defensive controls (`preventiveControls`) [plugins/codex-security/references/final-report.md:24-26]().

Sources: [plugins/codex-security/references/final-report.md:22-26](), [sdk/typescript/src/findings-import.ts:116-174]()

---

## Sealing, Identity, and Fingerprinting

Scan finalization relies on deterministic cryptographic sealing to prevent tampering or accidental drift between generated artifacts and manifest claims [plugins/codex-security/scripts/finalize_scan_contract.py:2-10]().

### Fingerprint Derivation
Finding identities are anchored by `deriveFindingIdentity`, ensuring stability across code shifts without depending solely on mutable line numbers [sdk/typescript/src/contract.ts:17-19](). Fingerprints incorporate:
1.  **Target Identifier**: Scope or repository generation hash [plugins/codex-security/references/final-report.md:40]().
2.  **Rule ID**: The governing vulnerability family [plugins/codex-security/references/final-report.md:22]().
3.  **Anchor**: A semantic root-control marker [plugins/codex-security/references/final-report.md:22]().
4.  **Instance Suffix**: Differentiates parallel sibling vulnerabilities within the same component [plugins/codex-security/references/final-report.md:23]().

Sources: [plugins/codex-security/references/final-report.md:22-40](), [sdk/typescript/src/contract.ts:17-19]()

---

## Contract Validation Logic and `loadContract`

The TypeScript entrypoint `loadContract` in `sdk/typescript/src/contract.ts` enforces rigorous validation checks before exposing scan records to downstream consumers [sdk/typescript/src/contract.ts:84-89]().

### Validation Execution Flow
The following diagram highlights the code-level validation steps executed during contract loading.

**Contract Validation and Error Translation Flow**
```mermaid
graph TD
    subgraph "sdk/typescript/src/contract.ts"
        A["loadContract(scanDirectory, options)"] --> B["translateContractError()"]
        B --> C["loadSealedContract() (mcp/helpers.mjs)"]
        C --> D["Verify Size Limits & JSON Schemas"]
        D --> E["validateExpectation(manifest, mode, expectation)"]
        E --> F["validatedFileDigests.set(manifest, fileDigests)"]
        F --> G["Return LoadedContract"]
    end

    style A stroke-width:2px
    style B stroke-width:2px
    style E stroke-width:2px
```
Sources: [sdk/typescript/src/contract.ts:63-119](), [sdk/typescript/src/contract.ts:168-221]()

### Key Validation Checks
*   **Error Translation**: `translateContractError` wraps lower-level parsing failures into standardized `ContractValidationError` or `ContractSchemaError` exceptions [sdk/typescript/src/contract.ts:63-82]().
*   **Producer & Version Verification**: `validateExpectation` asserts that the manifest producer equals `codex-security-plugin` and that its version matches the host runtime expectation [sdk/typescript/src/contract.ts:175-184]().
*   **Target & Mode Consistency**: Validates that coverage modes and target kinds (`git_diff`, `git_worktree`, etc.) align with caller options and repository state [sdk/typescript/src/contract.ts:186-215]().
*   **Cryptographic Seal Verification**: Confirms that file digests recomputed across findings, coverage, and manifest artifacts match sealed receipts [sdk/typescript/src/contract.ts:40-44](), [sdk/typescript/src/contract.ts:113-113]().

Sources: [sdk/typescript/src/contract.ts:40-119](), [sdk/typescript/src/contract.ts:168-221]()

---

# Page: Severity Classification and Security Policy

# Severity Classification and Security Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/mcp-app/src/workbench/severity.ts](plugins/codex-security/mcp-app/src/workbench/severity.ts)
- [plugins/codex-security/mcp-app/tests/test_workbench_severity.ts](plugins/codex-security/mcp-app/tests/test_workbench_severity.ts)
- [plugins/codex-security/references/default-severity-rubric.md](plugins/codex-security/references/default-severity-rubric.md)
- [plugins/codex-security/skills/threat-model-visualize/scripts/build_explorer.py](plugins/codex-security/skills/threat-model-visualize/scripts/build_explorer.py)
- [plugins/codex-security/tests/test_threat_model_projection.py](plugins/codex-security/tests/test_threat_model_projection.py)
- [plugins/codex-security/tests/test_threat_model_visualize.py](plugins/codex-security/tests/test_threat_model_visualize.py)
- [plugins/codex-security/tests/test_track_findings_skill.py](plugins/codex-security/tests/test_track_findings_skill.py)
- [sdk/typescript/docs/classify-severity-records.md](sdk/typescript/docs/classify-severity-records.md)
- [sdk/typescript/scripts/generate-plugin-defaults.mjs](sdk/typescript/scripts/generate-plugin-defaults.mjs)
- [sdk/typescript/src/classify-scan-severity.ts](sdk/typescript/src/classify-scan-severity.ts)
- [sdk/typescript/src/classify-severity-records.ts](sdk/typescript/src/classify-severity-records.ts)
- [sdk/typescript/src/classify-severity.ts](sdk/typescript/src/classify-severity.ts)
- [sdk/typescript/src/component-plan.ts](sdk/typescript/src/component-plan.ts)
- [sdk/typescript/src/default-severity-rubric.ts](sdk/typescript/src/default-severity-rubric.ts)
- [sdk/typescript/src/knowledge-base.ts](sdk/typescript/src/knowledge-base.ts)
- [sdk/typescript/src/security-policy.ts](sdk/typescript/src/security-policy.ts)
- [sdk/typescript/src/severity-review.ts](sdk/typescript/src/severity-review.ts)
- [sdk/typescript/src/severity-store.ts](sdk/typescript/src/severity-store.ts)
- [sdk/typescript/tests-ts/api-policy.test.ts](sdk/typescript/tests-ts/api-policy.test.ts)
- [sdk/typescript/tests-ts/api-provider-isolation.test.ts](sdk/typescript/tests-ts/api-provider-isolation.test.ts)
- [sdk/typescript/tests-ts/classify-scan-severity.test.ts](sdk/typescript/tests-ts/classify-scan-severity.test.ts)
- [sdk/typescript/tests-ts/classify-severity-records.test.ts](sdk/typescript/tests-ts/classify-severity-records.test.ts)
- [sdk/typescript/tests-ts/classify-severity.test.ts](sdk/typescript/tests-ts/classify-severity.test.ts)
- [sdk/typescript/tests-ts/knowledge-base.test.ts](sdk/typescript/tests-ts/knowledge-base.test.ts)
- [sdk/typescript/tests-ts/security-policy.test.ts](sdk/typescript/tests-ts/security-policy.test.ts)
- [sdk/typescript/tests-ts/severity-review.test.ts](sdk/typescript/tests-ts/severity-review.test.ts)
- [sdk/typescript/tests-ts/support/security-policy.ts](sdk/typescript/tests-ts/support/security-policy.ts)

</details>



## Purpose and Scope
This page details the severity classification subsystem, the default severity rubrics, severity persistence (`SeverityStore`), security policy generation (`SECURITY.md`), threat model projections, and automatic component planning. These components enable consistent, rubric-driven evaluation of security findings, automated security policy drafting, and repository structure analysis.

---

## 1. Default Severity Rubric and Classification Engine

The severity classification engine evaluates finding documents and standalone findings against standardized rubrics using read-only Codex execution. The entry points are `classifySeverity` and `classifyScanSeverity`, defined in `sdk/typescript/src/classify-severity.ts` and `sdk/typescript/src/classify-scan-severity.ts`.

### Classification Mechanics
`classifySeverity` validates finding unique identifiers, loads either a user-supplied rubric path or the default rubric snapshot via `getDefaultSeverityRubric`, and computes digests using `workflowDigest` [sdk/typescript/src/classify-severity.ts:130-174](). Each finding is assessed independently over configurable classification runs (defaulting to 3) [sdk/typescript/src/classify-severity.ts:130]().

The scan-level variant, `classifyScanSeverityInternal`, resolves completed scan contracts, validates expected scan IDs, and persists assessments through `SeverityStore` without modifying immutable scan artifacts [sdk/typescript/src/classify-scan-severity.ts:45-158]().

### Diagram: Severity Classification Data Flow
```mermaid
graph TD
    FindingIn["FindingDocument / Findings"] -->|classifySeverity| CheckUnique["Validate findingId uniqueness"]
    CheckUnique --> LoadRubric["getDefaultSeverityRubric() or rubricPath"]
    LoadRubric --> RunReview["reviewSeverity() / runReadOnlyCodex()"]
    RunReview --> Checkpoint["SeverityStore Checkpoint Load/Save"]
    Checkpoint --> Result["SeverityClassification Output JSON"]

    subgraph "Natural Language & Code Mapping"
        NL["Rubric Text & Prompt Instructions"] -->|Parsed by| CodeEngine["classifySeverityInternal() in classify-severity.ts"]
        CodeEngine -->|Invokes| Store["SeverityStore in severity-store.ts"]
    end
```
*Sources: [sdk/typescript/src/classify-severity.ts:114-188](), [sdk/typescript/src/classify-scan-severity.ts:102-158]()*

---

## 2. Severity Store and Review Records

`SeverityStore` handles persistence of findings assessment records, classification run metadata, and rubrics within the scan directory or global workbench state.

### Implementation Details
`SeverityStore` reads and writes classification records, enforcing protected root validation and checking input hashes (`inputSha256`) against cached checkpoints [sdk/typescript/src/classify-severity.ts:170-182](). If the input finding matches the cached signature, re-classification is skipped to optimize cost and execution time.

### Sources: [sdk/typescript/src/classify-severity.ts:170-182](), [sdk/typescript/src/classify-scan-severity.ts:121-158]()

---

## 3. Security Policy Generation (`SECURITY.md`)

Security policy generation automates the creation and updating of repository-level `SECURITY.md` guidelines, threat models, and architectural specifications.

### Stages and Targets
Policy generation proceeds through three stages (`architecture`, `threat_model`, `policy`), managed by `resolveSecurityPolicyTarget` and execution workflows in `sdk/typescript/src/security-policy.ts` [sdk/typescript/src/security-policy.ts:52-222](). 

1. **Architecture**: Scans repository structure and builds `project-spec.md`.
2. **Threat Model**: Generates `threatmodel.md` identifying assets, boundaries, and entry points.
3. **Policy**: Drafts or updates `SECURITY.md` incorporating user answers and structural findings.

Files are stored securely in persistent output directories with restricted POSIX permissions (`0700` for directories, `0600` for files) [sdk/typescript/tests-ts/security-policy.test.ts:65-122]().

### Diagram: Security Policy Pipeline
```mermaid
graph TD
    Target["resolveSecurityPolicyTarget()"] --> StageArch["Stage: architecture"]
    StageArch --> StageThreat["Stage: threat_model"]
    StageThreat --> StagePolicy["Stage: policy"]
    StagePolicy --> WriteDraft["Write security-policy draft & diff"]

    subgraph "Code Entity Mapping"
        SecTarget["SecurityPolicyTarget struct"] -->|Passed to| PolicyRunner["InternalSecurity.securityPolicy()"]
        PolicyRunner -->|Executes| StageExecutor["securityPolicyUnifiedDiff()"]
    end
```
*Sources: [sdk/typescript/src/security-policy.ts:52-222](), [sdk/typescript/tests-ts/security-policy.test.ts:64-122]()*

---

## 4. Threat Models and Component Plans

### Threat Model Projection
Threat models define the boundaries, assets, and trust levels of a target project. The validation and export logic (tested in `plugins/codex-security/tests/test_threat_model_projection.py`) ensures user-authored Markdown threat models retain their format while appending standardized provenance headers, snapshot digests, and scope boundaries [plugins/codex-security/tests/test_threat_model_projection.py:32-61]().

### Component Planning
`planComponents` in `sdk/typescript/src/component-plan.ts` partitions large repositories into manageable, non-overlapping components for parallel or segmented standard security scans [sdk/typescript/src/component-plan.ts:70-136]().

- **Batching**: Files are inventoried and batched to respect Codex prompt input limits (`MAX_PLANNING_PROMPT_CHARS = 1_048_576`) [sdk/typescript/src/component-plan.ts:139-164]().
- **Normalization**: Paths are normalized via `normalizeComponentPlan` and validated against repository file trees to prevent path traversal or inventory duplication [sdk/typescript/src/component-plan.ts:50-68]().

### Sources: [sdk/typescript/src/component-plan.ts:50-164](), [plugins/codex-security/tests/test_threat_model_projection.py:32-61]()

---

# Page: Deduplication and Finding Workflows

# Deduplication and Finding Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/scripts/workbench_finding_workflows.py](plugins/codex-security/scripts/workbench_finding_workflows.py)
- [sdk/typescript/docs/dedupe-records.md](sdk/typescript/docs/dedupe-records.md)
- [sdk/typescript/scripts/fixtures/package-deep-spawn.mjs](sdk/typescript/scripts/fixtures/package-deep-spawn.mjs)
- [sdk/typescript/scripts/test-timings.json](sdk/typescript/scripts/test-timings.json)
- [sdk/typescript/src/deduplication/codex-review.ts](sdk/typescript/src/deduplication/codex-review.ts)
- [sdk/typescript/src/deduplication/deduplication-prompts.ts](sdk/typescript/src/deduplication/deduplication-prompts.ts)
- [sdk/typescript/src/deduplication/deduplication-reviewer.ts](sdk/typescript/src/deduplication/deduplication-reviewer.ts)
- [sdk/typescript/src/deduplication/deduplication.ts](sdk/typescript/src/deduplication/deduplication.ts)
- [sdk/typescript/src/deduplication/finding-schema.ts](sdk/typescript/src/deduplication/finding-schema.ts)
- [sdk/typescript/src/deduplication/records.ts](sdk/typescript/src/deduplication/records.ts)
- [sdk/typescript/src/deduplication/refusal.ts](sdk/typescript/src/deduplication/refusal.ts)
- [sdk/typescript/src/deduplication/review.ts](sdk/typescript/src/deduplication/review.ts)
- [sdk/typescript/src/deduplication/scan.ts](sdk/typescript/src/deduplication/scan.ts)
- [sdk/typescript/src/finding-retrieval.ts](sdk/typescript/src/finding-retrieval.ts)
- [sdk/typescript/src/finding-workflow.ts](sdk/typescript/src/finding-workflow.ts)
- [sdk/typescript/src/host-protocol.ts](sdk/typescript/src/host-protocol.ts)
- [sdk/typescript/src/host-records-protocol.ts](sdk/typescript/src/host-records-protocol.ts)
- [sdk/typescript/src/validation-records.ts](sdk/typescript/src/validation-records.ts)
- [sdk/typescript/tests-ts/api-validation.test.ts](sdk/typescript/tests-ts/api-validation.test.ts)
- [sdk/typescript/tests-ts/api-workflow.test.ts](sdk/typescript/tests-ts/api-workflow.test.ts)
- [sdk/typescript/tests-ts/cli-dedupe.test.ts](sdk/typescript/tests-ts/cli-dedupe.test.ts)
- [sdk/typescript/tests-ts/cli-error-diagnostics.test.ts](sdk/typescript/tests-ts/cli-error-diagnostics.test.ts)
- [sdk/typescript/tests-ts/codex-review.test.ts](sdk/typescript/tests-ts/codex-review.test.ts)
- [sdk/typescript/tests-ts/dedupe-records.test.ts](sdk/typescript/tests-ts/dedupe-records.test.ts)
- [sdk/typescript/tests-ts/finding-deduplication.test.ts](sdk/typescript/tests-ts/finding-deduplication.test.ts)
- [sdk/typescript/tests-ts/finding-workflow-integration.test.ts](sdk/typescript/tests-ts/finding-workflow-integration.test.ts)
- [sdk/typescript/tests-ts/finding-workflow-publication.test.ts](sdk/typescript/tests-ts/finding-workflow-publication.test.ts)
- [sdk/typescript/tests-ts/fixtures/codex-review.mjs](sdk/typescript/tests-ts/fixtures/codex-review.mjs)
- [sdk/typescript/tests-ts/fixtures/records-review-attribution.json](sdk/typescript/tests-ts/fixtures/records-review-attribution.json)
- [sdk/typescript/tests-ts/validation-records.test.ts](sdk/typescript/tests-ts/validation-records.test.ts)

</details>



This page covers the technical implementation of the deduplication subsystem, the host-to-model protocol, validation records, finding workflow state machines, and cross-component deduplication in Codex Security.

## Purpose and Scope

The deduplication and finding workflow subsystem processes findings produced by local scans or external tool imports, groups semantically identical issues using LLM review models (`CodexReviewRunner`), enforces strict JSON schemas (`finding-schema.ts`), tracks asynchronous work via durable database state machines (`FindingWorkflow`), and supports both cloud-backed and local embedding spaces (`local.ts`, `scan.ts`).

Sources: `sdk/typescript/src/deduplication/codex-review.ts:1-213]`, `sdk/typescript/src/deduplication/deduplication.ts:1-192]`, `sdk/typescript/src/finding-workflow.ts:1-50]()`

---

## 1. Deduplication Subsystem Architecture

The deduplication core is orchestrated by `CodexReviewRunner` [sdk/typescript/src/deduplication/codex-review.ts:149-161]() and `FindingDeduplicator` [sdk/typescript/src/deduplication/deduplication.ts:18-27](). It ingests findings, runs screening and pair-review stages, and computes contradiction-free subgroups using a greedy optimization pass (`contradictionFreeSubgroups`) [sdk/typescript/src/deduplication/deduplication.ts:96-102]().

```mermaid
graph TD
    subgraph Natural Language Space
        A["Model Screening Stage"] --> B["Pair Review Stage"]
        B --> C["Contradiction Resolution"]
    end
    subgraph Code Entity Space
        D["CodexReviewRunner.run"] --> E["CodexDeduplicationReviewer.screen"]
        E --> F["CodexDeduplicationReviewer.reviewPair"]
        F --> G["contradictionFreeSubgroups"]
    end
    A -.-> D
    B -.-> E
    B -.-> F
    C -.-> G

    classDef default fill:#none,stroke:#000,stroke-width:1px;
```
*Figure 1: Bridging Natural Language review stages to Code Entity Space.*

Sources: `sdk/typescript/src/deduplication/codex-review.ts:149-213]`, `sdk/typescript/src/deduplication/deduplication.ts:18-102]`, `sdk/typescript/src/deduplication/deduplication-reviewer.ts:118-194]()`

---

## 2. Prompts, Schemas, and Record Normalization

Review requests are governed by structured JSON schemas defined with `zod` in `finding-schema.ts` and `deduplication-reviewer.ts`. The system enforces that `SAME` decisions preserve canonical identities and valid references [sdk/typescript/src/deduplication/deduplication-reviewer.ts:59-81](). 

Record normalization allows bulk ingestion through `deduplicateRecords` in `records.ts` [sdk/typescript/src/deduplication/records.ts:14-17](), mapping external observations to internal finding types or failing fast on schema mismatches.

Sources: `sdk/typescript/src/deduplication/deduplication-reviewer.ts:1-45]`, `sdk/typescript/src/deduplication/finding-schema.ts:1-50]`, `sdk/typescript/src/deduplication/records.ts:1-90]()`

---

## 3. Host Protocol and Validation Records

The host protocol manages communication between the scanning runner and downstream review workers via JSON-line messaging streams (`host-records-protocol.ts` and `host-protocol.ts`). Validation records verify that candidate attributes, metadata, and security evidence remain untampered throughout multi-stage reviews.

Sources: `sdk/typescript/src/host-records-protocol.ts:1-50]`, `sdk/typescript/src/validation-records.ts:1-50]()`

---

## 4. Finding Workflow State Machine

Finding workflows track long-running review, publication, and deduplication tasks. The `FindingWorkflow` class in TypeScript [sdk/typescript/src/finding-workflow.ts:1-60]() bridges to the Python workbench backend (`plugins/codex-security/scripts/workbench_finding_workflows.py`) to persist state changes, manage stage locks, and handle retries on failure.

```mermaid
graph TD
    subgraph State Machine Concepts
        H["Workflow Initialization"] --> I["Stage Begin: Bind/Scan"]
        I --> J["Stage Processing: Dedupe / Publish"]
        J --> K["Workflow Complete / Fail"]
    end
    subgraph Code Entity Space
        L["FindingWorkflow.constructor"] --> M["runWorkbench('finding-workflow')"]
        M --> N["workbench_finding_workflows.py"]
        N --> O["Database Checkpoint Persistence"]
    end
    H -.-> L
    I -.-> M
    J -.-> N
    K -.-> O

    classDef default fill:#none,stroke:#000,stroke-width:1px;
```
*Figure 2: Finding workflow state machine execution mapping.*

Sources: `sdk/typescript/src/finding-workflow.ts:1-100]`, `plugins/codex-security/scripts/workbench_finding_workflows.py:1-50]()`

---

## 5. Cross-Component and Local Deduplication

When a centralized Findings API is absent, `LocalDeduplication` (`local.ts`) and `deduplicateScanDirectory` (`scan.ts`) execute vector embedding comparisons and neighborhood lookups locally. Embedding usage is tracked separately from model token totals via `EmbeddingUsageObserver` [sdk/typescript/src/deduplication/scan.ts:63-79]() to maintain precise billing metrics across worker threads.

Sources: `sdk/typescript/src/deduplication/local.ts:1-50]`, `sdk/typescript/src/deduplication/scan.ts:63-108]()`

---

# Page: Findings Import, Publication, and Integrations

# Findings Import, Publication, and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/scanner-imports/README.md](docs/scanner-imports/README.md)
- [docs/scanner-imports/schema-guide.md](docs/scanner-imports/schema-guide.md)
- [plugins/codex-security/skills/publish-findings/SKILL.md](plugins/codex-security/skills/publish-findings/SKILL.md)
- [sdk/typescript/scripts/package-dist-files.mjs](sdk/typescript/scripts/package-dist-files.mjs)
- [sdk/typescript/src/external-findings-local.ts](sdk/typescript/src/external-findings-local.ts)
- [sdk/typescript/src/external-findings-publish.ts](sdk/typescript/src/external-findings-publish.ts)
- [sdk/typescript/src/external-findings-read.ts](sdk/typescript/src/external-findings-read.ts)
- [sdk/typescript/src/index.ts](sdk/typescript/src/index.ts)
- [sdk/typescript/src/linear.ts](sdk/typescript/src/linear.ts)
- [sdk/typescript/src/publication-events.ts](sdk/typescript/src/publication-events.ts)
- [sdk/typescript/src/publication-store.ts](sdk/typescript/src/publication-store.ts)
- [sdk/typescript/src/publication.ts](sdk/typescript/src/publication.ts)
- [sdk/typescript/src/publish.ts](sdk/typescript/src/publish.ts)
- [sdk/typescript/tests-ts/cli-publish.test.ts](sdk/typescript/tests-ts/cli-publish.test.ts)
- [sdk/typescript/tests-ts/external-findings-publish.test.ts](sdk/typescript/tests-ts/external-findings-publish.test.ts)
- [sdk/typescript/tests-ts/linear.test.ts](sdk/typescript/tests-ts/linear.test.ts)
- [sdk/typescript/tests-ts/publication-check.test.ts](sdk/typescript/tests-ts/publication-check.test.ts)
- [sdk/typescript/tests-ts/publication-events.test.ts](sdk/typescript/tests-ts/publication-events.test.ts)
- [sdk/typescript/tests-ts/publication-integration.test.ts](sdk/typescript/tests-ts/publication-integration.test.ts)
- [sdk/typescript/tests-ts/publication-store.test.ts](sdk/typescript/tests-ts/publication-store.test.ts)
- [sdk/typescript/tests-ts/publication.test.ts](sdk/typescript/tests-ts/publication.test.ts)
- [sdk/typescript/tests-ts/publish.test.ts](sdk/typescript/tests-ts/publish.test.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of how security findings move into, through, and out of Codex Security. The subsystem handles ingesting third-party scanner reports, normalizing them into canonical contracts, persisting them in local workbenches, publishing them to Codex Security Cloud or issue trackers like Linear, and executing remediation. 

For deep technical specifications, refer to the child pages:
- [Scanner Imports and Normalization](#4.1)
- [Publication to Cloud and Issue Trackers](#4.2)
- [Remediation and Patching](#4.3)

Sources: [sdk/typescript/scripts/package-dist-files.mjs:34-79](), [sdk/typescript/src/index.ts:134-222]()

---

## 4.1 Scanner Imports and Normalization

Codex Security ingests findings from a wide variety of third-party SAST, SCA, container, and infrastructure-as-code (IaC) scanners. The entrypoint function `readExternalFindings()` dispatches incoming reports based on the requested vendor provider [sdk/typescript/src/external-findings-read.ts:190-191](). 

Per-vendor normalizers translate native formats (such as Semgrep, Snyk, Endor Labs, Wiz, Veracode, AWS Inspector, OpenGrep, AWS Continuum, GitHub Code Scanning/Dependabot/Advisories, Tenable, and CrowdStrike) into a unified internal representation defined by the external import contract (`validateImportRequest`, `validateExternalEvidence`) [sdk/typescript/src/external-import-contract.ts:110-119](). Each imported dataset is tracked via a stable `sourceKey` and verified against repository boundary checks [sdk/typescript/src/external-findings-local.ts:118-131]().

For details, see [Scanner Imports and Normalization](#4.1).

### Diagram: Scanner Ingestion and Normalization Flow

```mermaid
graph TD
    A["RawScannerReport"] -->|readExternalFindings| B["readExternalFindings()"]
    B -->|Dispatch| C{Provider}
    C -->|Semgrep| D["normalizeSemgrepFindings()"]
    C -->|Snyk| E["normalizeSnykFile()"]
    C -->|Endor| F["normalizeEndorFindings()"]
    C -->|Wiz| G["readWizSelection()"]
    D --> H["ExternalFindingsContract"]
    E --> H
    F --> H
    G --> H
    H -->|validateImportRequest| I["LocalWorkbenchStorage"]
```
Sources: [sdk/typescript/src/external-findings-read.ts:190-191](), [sdk/typescript/src/external-findings-local.ts:118-131]()

Sources: [sdk/typescript/scripts/package-dist-files.mjs:38-79](), [sdk/typescript/src/external-findings-read.ts:190-191](), [sdk/typescript/src/external-import-contract.ts:110-119]()

---

## 4.2 Publication to Cloud and Issue Trackers

Once findings reside in the local workbench or are parsed from a scan session, they can be published to Codex Security Cloud or synchronized with issue tracking systems [plugins/codex-security/skills/publish-findings/SKILL.md:1-29](). 

The publishing pipeline is orchestrated via `prepareExternalPublication()` [sdk/typescript/src/external-findings-publish.ts:220-221]() and `publishScan()` [sdk/typescript/src/publish.ts:239-242](). It verifies user credentials, performs repository lookup against Cloud endpoints, enforces import policies, manages import locks, and supports saved submission resumes. Issue-tracker integrations (such as the Linear client created by `createLinearClient()`) map canonical security findings to remote issues via `prepareScanPublication()` and `recordPublishedIssues()` [sdk/typescript/src/linear.ts:41-44](), [sdk/typescript/src/publication-store.ts:65-68]().

For details, see [Publication to Cloud and Issue Trackers](#4.2).

### Diagram: Cloud and Issue-Tracker Publication Architecture

```mermaid
graph TD
    A["StoredWorkbenchFindings"] -->|prepareExternalPublication| B["prepareExternalPublication()"]
    B -->|CloudEndpoint| C["CodexCloudPublisher"]
    A -->|publishScan| D["publishScan()"]
    D -->|createLinearClient| E["LinearAPIClient"]
    E -->|recordPublishedIssues| F["RemoteTrackerIssues"]
```
Sources: [sdk/typescript/src/external-findings-publish.ts:220-221](), [sdk/typescript/src/publish.ts:239-242](), [sdk/typescript/src/linear.ts:41-44](), [sdk/typescript/src/publication-store.ts:65-68]()

Sources: [plugins/codex-security/skills/publish-findings/SKILL.md:1-29](), [sdk/typescript/src/external-findings-publish.ts:220-221](), [sdk/typescript/src/publish.ts:239-242]()

---

## 4.3 Remediation and Patching

Remediation bridges the gap between identified vulnerabilities and applied code modifications. The framework supports both local and hosted remediation pathways managed by `remediation.ts` and `hosted-remediation.ts` (`runHostedRemediation()`) [sdk/typescript/src/index.ts:8-11]().

The pipeline executes through defined stages: patch generation, risk assessment (`FindingPatch`, `FindingVerification`), trust prompts, and execution. The workbench maintains a remediation state machine that tracks whether a finding has an unassessed patch, a verified fix (via the `verify-fix` skill), or a failed application attempt.

For details, see [Remediation and Patching](#4.3).

Sources: [sdk/typescript/src/index.ts:8-22](), [sdk/typescript/scripts/package-dist-files.mjs:141-141]()

---

# Page: Scanner Imports and Normalization

# Scanner Imports and Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/scanner-imports/blackduck.md](docs/scanner-imports/blackduck.md)
- [docs/scanner-imports/endor.md](docs/scanner-imports/endor.md)
- [docs/scanner-imports/github-code-scanning.md](docs/scanner-imports/github-code-scanning.md)
- [docs/scanner-imports/github-dependabot.md](docs/scanner-imports/github-dependabot.md)
- [docs/scanner-imports/github-security-advisories.md](docs/scanner-imports/github-security-advisories.md)
- [docs/scanner-imports/inspector.md](docs/scanner-imports/inspector.md)
- [docs/scanner-imports/opengrep.md](docs/scanner-imports/opengrep.md)
- [docs/scanner-imports/semgrep.md](docs/scanner-imports/semgrep.md)
- [docs/scanner-imports/snyk.md](docs/scanner-imports/snyk.md)
- [docs/scanner-imports/sonar.md](docs/scanner-imports/sonar.md)
- [docs/scanner-imports/veracode.md](docs/scanner-imports/veracode.md)
- [docs/scanner-imports/wiz.md](docs/scanner-imports/wiz.md)
- [sdk/typescript/src/endor-findings.ts](sdk/typescript/src/endor-findings.ts)
- [sdk/typescript/src/external-findings-import.ts](sdk/typescript/src/external-findings-import.ts)
- [sdk/typescript/src/external-findings.ts](sdk/typescript/src/external-findings.ts)
- [sdk/typescript/src/github-dependabot-findings.ts](sdk/typescript/src/github-dependabot-findings.ts)
- [sdk/typescript/src/github-findings.ts](sdk/typescript/src/github-findings.ts)
- [sdk/typescript/src/inspector-findings.ts](sdk/typescript/src/inspector-findings.ts)
- [sdk/typescript/src/opengrep-findings.ts](sdk/typescript/src/opengrep-findings.ts)
- [sdk/typescript/src/record.ts](sdk/typescript/src/record.ts)
- [sdk/typescript/src/scanner-import.ts](sdk/typescript/src/scanner-import.ts)
- [sdk/typescript/src/semgrep-findings.ts](sdk/typescript/src/semgrep-findings.ts)
- [sdk/typescript/src/semgrep-platform-findings.ts](sdk/typescript/src/semgrep-platform-findings.ts)
- [sdk/typescript/src/snyk-findings.ts](sdk/typescript/src/snyk-findings.ts)
- [sdk/typescript/src/veracode-findings.ts](sdk/typescript/src/veracode-findings.ts)
- [sdk/typescript/src/wiz-csv.ts](sdk/typescript/src/wiz-csv.ts)
- [sdk/typescript/src/wiz-findings.ts](sdk/typescript/src/wiz-findings.ts)
- [sdk/typescript/tests-ts/cli-import-snyk.test.ts](sdk/typescript/tests-ts/cli-import-snyk.test.ts)
- [sdk/typescript/tests-ts/external-findings-import.test.ts](sdk/typescript/tests-ts/external-findings-import.test.ts)
- [sdk/typescript/tests-ts/external-findings-local-helpers.ts](sdk/typescript/tests-ts/external-findings-local-helpers.ts)
- [sdk/typescript/tests-ts/external-findings-local.test.ts](sdk/typescript/tests-ts/external-findings-local.test.ts)
- [sdk/typescript/tests-ts/github-dependabot-findings.test.ts](sdk/typescript/tests-ts/github-dependabot-findings.test.ts)
- [sdk/typescript/tests-ts/inspector-findings.test.ts](sdk/typescript/tests-ts/inspector-findings.test.ts)
- [sdk/typescript/tests-ts/opengrep-findings.test.ts](sdk/typescript/tests-ts/opengrep-findings.test.ts)
- [sdk/typescript/tests-ts/scanner-import.test.ts](sdk/typescript/tests-ts/scanner-import.test.ts)
- [sdk/typescript/tests-ts/semgrep-findings-local.test.ts](sdk/typescript/tests-ts/semgrep-findings-local.test.ts)
- [sdk/typescript/tests-ts/semgrep-findings.test.ts](sdk/typescript/tests-ts/semgrep-findings.test.ts)
- [sdk/typescript/tests-ts/semgrep-platform-collector.test.ts](sdk/typescript/tests-ts/semgrep-platform-collector.test.ts)
- [sdk/typescript/tests-ts/semgrep-platform-selection-file.test.ts](sdk/typescript/tests-ts/semgrep-platform-selection-file.test.ts)
- [sdk/typescript/tests-ts/veracode-findings.test.ts](sdk/typescript/tests-ts/veracode-findings.test.ts)
- [sdk/typescript/tests-ts/wiz-findings.test.ts](sdk/typescript/tests-ts/wiz-findings.test.ts)

</details>



## Purpose and Scope
This section covers the external findings import and normalization subsystem in Codex Security. It details how third-party scanner reports (from vendors such as Semgrep, Snyk, Endor, Wiz, Veracode, Inspector, Opengrep, Continuum, GitHub code scanning/Dependabot/advisories, Tenable, and CrowdStrike) are ingested, validated against the external import contract, normalized into canonical data structures, and persisted to local workbench storage or published downstream.

Sources: `sdk/typescript/src/scanner-import.ts:1-176](), [docs/scanner-imports/semgrep.md:1-115]()`

## External Import Contract and Data Structures
The external import contract defines the boundary between third-party JSON/SARIF scanner payloads and the internal canonical findings format (`ExternalFindings`, `ExternalFinding`). 

- `ExternalFindings`: Contains a read count, an array of normalized findings (`ExternalFindings.findings`), an array of excluded records (`ExternalFindings.excluded`), and optional report diagnostics.
- `ExternalFinding`: Consists of a unique `source_finding_id` and a validated `evidence` record (title, description, severity, locations, packages, advisory IDs, and raw `source_data`).

Validators like `validateExternalEvidence` ensure conformance with Cloud or local ingestion rules (e.g., checking byte sizes, UTF-8 constraints, and valid severity enums like `critical`, `high`, `medium`, `low`, `unknown`).

```mermaid
graph TD
    RawScannerReport["RawScannerReport"] --> readExternalFindings["readExternalFindings"]
    readExternalFindings --> normalizeVendorFindings["normalizeVendorFindings"]
    normalizeVendorFindings --> validateExternalEvidence["validateExternalEvidence"]
    validateExternalEvidence --> CanonicalExternalFindings["CanonicalExternalFindings"]

    subgraph "Code Entity Space"
        readExternalFindings
        normalizeVendorFindings
        validateExternalEvidence
    end
```
Sources: `sdk/typescript/src/scanner-import.ts:1-639](), [sdk/typescript/src/external-findings.ts:1-100]()`

## Dispatch Architecture and Normalizer Routing
The dispatch layer reads raw multi-vendor reports, inspects their format headers or structure (such as SARIF version identifiers, proprietary plugin bundles, or vendor-specific schema keys), and routes them to the appropriate per-vendor normalizer function.

```mermaid
graph TD
    InputPayload["InputPayload"] --> normalizeSemgrepFindings["normalizeSemgrepFindings"]
    InputPayload --> normalizeSnykFindingsExport["normalizeSnykFindingsExport"]
    InputPayload --> normalizeEndorFindings["normalizeEndorFindings"]
    InputPayload --> normalizeWizFindings["normalizeWizFindings"]

    subgraph "Dispatcher Code Entities"
        normalizeSemgrepFindings
        normalizeSnykFindingsExport
        normalizeEndorFindings
        normalizeWizFindings
    end
```
Sources: `sdk/typescript/src/semgrep-findings.ts:1-212](), [sdk/typescript/src/snyk-findings.ts:1-181](), [sdk/typescript/src/endor-findings.ts:1-196]()`

## Per-Vendor Normalization Mechanics

### Semgrep
Semgrep reports can be ingested as CLI/CI JSON, self-contained SARIF 2.1.0, or platform API/MCP exports (`semgrep-platform-findings/v1` or guardian selections). 
- **Identity Derivation:** Uses `extra.fingerprint` (JSON) or `matchBasedId/v1` (SARIF). Falls back to a deterministic rule-path-range hash via `stableId("semgrep-location", ...)` if fingerprints are absent [sdk/typescript/src/semgrep-findings.ts:73-107]().
- **SARIF Validation:** Enforces self-contained SARIF files by rejecting external property references and checking `executionSuccessful` flags [sdk/typescript/src/scanner-import.ts:68-143]().

Sources: `docs/scanner-imports/semgrep.md:1-115](), [sdk/typescript/src/semgrep-findings.ts:1-212]()`

### Snyk
Snyk findings can be loaded from native `snyk test` JSON, `snyk-findings-export/v1` plugin bundles, Open Source SARIF, or REST API issues.
- **Native JSON / Plugin Bundles:** Maps dependency paths, advisories, package names, installed versions, and fix versions (`remediation.fixedIn`).
- **Identity Derivation:** Uses package coordinate, manifest path, and advisory identity (`snykIdentity`, `pluginIdentity`) [sdk/typescript/src/snyk-findings.ts:29-71]().

Sources: `docs/scanner-imports/snyk.md:1-145](), [sdk/typescript/src/snyk-findings.ts:1-181]()`

### Endor Labs
Endor findings ingest JSON finding exports or list responses (`ListFindingsResponse`).
- **Data Mapping:** Extracts dependency package names, file paths (`dependency_file_paths`), vulnerability metadata, and optional SAST/AI-SAST code locations [sdk/typescript/src/endor-findings.ts:111-196]().
- **Pagination Checks:** Verifies pagination envelopes (`next_page_id`, `next_page_token`) to ensure complete data exports [sdk/typescript/src/endor-findings.ts:49-101]().

Sources: `docs/scanner-imports/endor.md:1-100](), [sdk/typescript/src/endor-findings.ts:1-383]()`

### Wiz
Wiz findings support JSON vulnerability exports, API resource nodes, and CSV format exports (`wiz-code-vulnerability-csv`).
- **CSV & JSON Parsing:** `readWizCsv` parses comma-separated exports while ensuring required headers (`ID`, `Name`, `DetailedName`, `AssetID`, etc.) are present [sdk/typescript/src/wiz-csv.ts:9-49]().
- **Mapping:** Extracts package vulnerabilities, container image digests, repository branch asset paths, and CVSS/vendor severities [sdk/typescript/src/wiz-findings.ts:33-124]() and [sdk/typescript/src/wiz-csv.ts:85-138]().

Sources: `docs/scanner-imports/wiz.md:1-120](), [sdk/typescript/src/wiz-findings.ts:1-191](), [sdk/typescript/src/wiz-csv.ts:1-138]()`

### GitHub Code Scanning, Dependabot, and Advisories
- **Dependabot:** Ingests newline-delimited JSON (`.jsonl`) REST alert payloads. Extracts package ecosystems, affected version ranges, manifest paths, and advisory references [docs/scanner-imports/github-dependabot.md:1-78]() and `sdk/typescript/src/github-dependabot-findings.ts`.
- **Code Scanning / Advisories:** Normalizes SARIF or advisory JSON feeds into canonical finding records.

Sources: `docs/scanner-imports/github-dependabot.md:1-79](), [sdk/typescript/src/github-dependabot-findings.ts:1-100]()`

## Local Workbench Storage and Publication Pipeline
Once normalized, external findings pass through local preparation steps (`prepareNormalizedLocalImport`) which validate serializability, compute stable record hashes, and upsert records into the SQLite workbench database (`workbench.sqlite3`) [sdk/typescript/tests-ts/external-findings-local.test.ts:128-186]().
- **Dry-Run and Preview:** The CLI and SDK support `--dry-run` to preview created, updated, and unchanged record counts without writing to disk [sdk/typescript/tests-ts/wiz-findings.test.ts:172-196]().
- **Cloud Publication:** `prepareExternalPublication` packages normalized findings for upload to the Codex Security Cloud findings service [sdk/typescript/tests-ts/wiz-findings.test.ts:10-20]().

Sources: `sdk/typescript/src/external-findings-import.ts:1-150](), [sdk/typescript/tests-ts/external-findings-local.test.ts:128-200]()`

## Source Keys and Identity Semantics
Every imported finding collection is bound to a **source key** (e.g., `example/project/main/native-sca`) and a **source repository URL**. 
- Source keys isolate findings from different scanner tools or branches into distinct namespaces within the workbench or Cloud storage.
- Fingerprints and match IDs ensure that updating a report moves or updates existing finding occurrences rather than duplicating them.

Sources: `docs/scanner-imports/snyk.md:16-29](), [docs/scanner-imports/semgrep.md:37-50]()`

---

# Page: Publication to Cloud and Issue Trackers

# Publication to Cloud and Issue Trackers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/scanner-imports/README.md](docs/scanner-imports/README.md)
- [docs/scanner-imports/schema-guide.md](docs/scanner-imports/schema-guide.md)
- [plugins/codex-security/mcp-app/src/artifact-contracts.ts](plugins/codex-security/mcp-app/src/artifact-contracts.ts)
- [plugins/codex-security/mcp-app/tests/test_artifact_contracts.ts](plugins/codex-security/mcp-app/tests/test_artifact_contracts.ts)
- [plugins/codex-security/mcp-app/tests/test_artifact_foundation.ts](plugins/codex-security/mcp-app/tests/test_artifact_foundation.ts)
- [plugins/codex-security/schemas/definitions/artifact-common.schema.json](plugins/codex-security/schemas/definitions/artifact-common.schema.json)
- [plugins/codex-security/skills/publish-findings/SKILL.md](plugins/codex-security/skills/publish-findings/SKILL.md)
- [sdk/typescript/docs/findings-service.md](sdk/typescript/docs/findings-service.md)
- [sdk/typescript/scripts/package-dist-files.mjs](sdk/typescript/scripts/package-dist-files.mjs)
- [sdk/typescript/src/cloud-publish.ts](sdk/typescript/src/cloud-publish.ts)
- [sdk/typescript/src/external-findings-local.ts](sdk/typescript/src/external-findings-local.ts)
- [sdk/typescript/src/external-findings-publish.ts](sdk/typescript/src/external-findings-publish.ts)
- [sdk/typescript/src/external-findings-read.ts](sdk/typescript/src/external-findings-read.ts)
- [sdk/typescript/src/findings-client.ts](sdk/typescript/src/findings-client.ts)
- [sdk/typescript/src/findings-errors.ts](sdk/typescript/src/findings-errors.ts)
- [sdk/typescript/src/findings-import.ts](sdk/typescript/src/findings-import.ts)
- [sdk/typescript/src/import-scan.ts](sdk/typescript/src/import-scan.ts)
- [sdk/typescript/src/index.ts](sdk/typescript/src/index.ts)
- [sdk/typescript/src/linear.ts](sdk/typescript/src/linear.ts)
- [sdk/typescript/src/publication-events.ts](sdk/typescript/src/publication-events.ts)
- [sdk/typescript/src/publication-store.ts](sdk/typescript/src/publication-store.ts)
- [sdk/typescript/src/publication.ts](sdk/typescript/src/publication.ts)
- [sdk/typescript/src/publish.ts](sdk/typescript/src/publish.ts)
- [sdk/typescript/src/server/errors.ts](sdk/typescript/src/server/errors.ts)
- [sdk/typescript/tests-ts/cli-cloud-publish.test.ts](sdk/typescript/tests-ts/cli-cloud-publish.test.ts)
- [sdk/typescript/tests-ts/cli-publish.test.ts](sdk/typescript/tests-ts/cli-publish.test.ts)
- [sdk/typescript/tests-ts/cloud-publish.test.ts](sdk/typescript/tests-ts/cloud-publish.test.ts)
- [sdk/typescript/tests-ts/custom-publish.test.ts](sdk/typescript/tests-ts/custom-publish.test.ts)
- [sdk/typescript/tests-ts/external-findings-publish.test.ts](sdk/typescript/tests-ts/external-findings-publish.test.ts)
- [sdk/typescript/tests-ts/findings-client-retry.test.ts](sdk/typescript/tests-ts/findings-client-retry.test.ts)
- [sdk/typescript/tests-ts/findings-import-literal-fields.test.ts](sdk/typescript/tests-ts/findings-import-literal-fields.test.ts)
- [sdk/typescript/tests-ts/findings-import-record-endings.test.ts](sdk/typescript/tests-ts/findings-import-record-endings.test.ts)
- [sdk/typescript/tests-ts/findings-import.test.ts](sdk/typescript/tests-ts/findings-import.test.ts)
- [sdk/typescript/tests-ts/import-scan.test.ts](sdk/typescript/tests-ts/import-scan.test.ts)
- [sdk/typescript/tests-ts/linear.test.ts](sdk/typescript/tests-ts/linear.test.ts)
- [sdk/typescript/tests-ts/publication-check.test.ts](sdk/typescript/tests-ts/publication-check.test.ts)
- [sdk/typescript/tests-ts/publication-events.test.ts](sdk/typescript/tests-ts/publication-events.test.ts)
- [sdk/typescript/tests-ts/publication-integration.test.ts](sdk/typescript/tests-ts/publication-integration.test.ts)
- [sdk/typescript/tests-ts/publication-store.test.ts](sdk/typescript/tests-ts/publication-store.test.ts)
- [sdk/typescript/tests-ts/publication.test.ts](sdk/typescript/tests-ts/publication.test.ts)
- [sdk/typescript/tests-ts/publish.test.ts](sdk/typescript/tests-ts/publish.test.ts)

</details>



This page details the architecture and implementation of the Codex Security external publication subsystem, the Cloud publishing pipeline, publication stores and event ledgers, findings service clients, Linear integration, and the agentic `publish-findings` skill.

---

## 1. Cloud Publishing Pipeline and External Publication (`prepareExternalPublication`)

The Cloud publishing pipeline handles the ingestion, validation, and upload of normalized security findings from various static analysis tools and vendors to Codex Security Cloud or local workbenches. The core orchestration function `prepareExternalPublication` and `prepareNormalizedExternalPublication` reside in `[sdk/typescript/src/external-findings-publish.ts:1-2238]()`.

### Key Components & Data Flow
- **Credentials & Environment**: The pipeline reads authenticated user credentials via `readCloudCredentials` defined in `[sdk/typescript/src/cloud-publish.ts:1-100]()`.
- **Repository Lookup & Normalization**: Repositories are mapped using helper utilities such as `hostedRepositoryUrlKey` and `normalizeHostedGitRepositoryUrl` from `[sdk/typescript/src/hosted-git-repository.ts:1-100]()`.
- **Import Policy & Validation**: Payloads are validated against strict JSON schemas via `validateImportRequest`, `validateExternalEvidence`, and `validateImportReceipt` from `[sdk/typescript/src/external-import-contract.ts:1-120]()`.
- **Saved Submissions & Resumption**: When network drops or execution halts occur mid-publication, state is saved as a `savedSubmission` checkpoint allowing transactional resumption or safe cleanup.

```mermaid
graph TD
    A["User CLI / SDK Call"] --> B["prepareExternalPublication()"]
    B --> C["readCloudCredentials()"]
    B --> D["readExternalFindings()"]
    D --> E["validateImportRequest()"]
    E --> F["snapshotNormalizedFindings()"]
    F --> G["Upload to Findings Service / Private Inbox"]
    G --> H["ExternalPublicationResult"]

    subCode1["sdk/typescript/src/external-findings-publish.ts"]
    subCode2["sdk/typescript/src/cloud-publish.ts"]
    subCode3["sdk/typescript/src/external-import-contract.ts"]
    
    classDef code fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class B,C,D,E,F code;
```
*Diagram 1: Natural Language to Code Entity mapping for the External Publication pipeline.*

Sources: `[sdk/typescript/src/external-findings-publish.ts:1-193]`, `[sdk/typescript/src/cloud-publish.ts:1-50]`, `[sdk/typescript/src/external-import-contract.ts:1-126]()`

---

## 2. Publication Store, Events, and Telemetry

Local tracking of published artifacts, issues, and sync states is managed through the publication store and event recording engines.

- **Publication Store (`publication-store.ts`)**: Provides functions like `preparePublicationStore`, `inspectPublicationStore`, and `recordPublishedIssues` to track what findings have been pushed to target bug trackers or cloud destinations [[sdk/typescript/src/publication.ts:1-75]()].
- **Publication Events (`publication-events.ts`)**: Manages claim resolutions (`resolvePublicationClaims`, `collectPublicationEvents`), mapping raw finding entities to issue identifiers [[sdk/typescript/src/publication-events.ts:1-64]()].
- **Telemetry (`publication-telemetry.ts`)**: Emits anonymized or structured diagnostic telemetry via `PublicationTelemetryRecorder` and `PublicationTelemetryObserver` [[sdk/typescript/src/publication.ts:3-6]()].

Sources: `[sdk/typescript/src/publication.ts:30-70]`, `[sdk/typescript/src/publication-events.ts:1-64]`, `[sdk/typescript/src/publication-store.ts:1-70]()`

---

## 3. Findings Service Client and Import Engine

The findings service acts as the transport and synchronization bridge between local findings representations and the hosted backend APIs.

- **Client Design (`findings-client.ts`)**: Implements authenticated HTTP transport, request retries (`findings-client-retry.test.ts`), and error normalization (`findings-errors.ts`).
- **Import Dispatch (`findings-import.ts`)**: Routes incoming scanner formats (Semgrep, Snyk, Wiz, GitHub, Trivy, etc.) through appropriate vendor normalizers before insertion into local SQLite-backed workbenches or transmission to the cloud.

Sources: `[sdk/typescript/src/findings-client.ts:1-100]`, `[sdk/typescript/src/findings-import.ts:1-100]`, `[sdk/typescript/src/external-findings-read.ts:1-100]()`

---

## 4. Linear Integration and Scan Issue Publication

Codex Security supports direct publication of scan findings as issues into Linear teams and projects [[sdk/typescript/src/linear.ts:1-100]()].

### Core Functions & Flow
- `publishScan(scanDirectory, options)`: Orchestrates the high-level publication of a completed scan directory [[sdk/typescript/src/publish.ts:239-242]()].
- `publishScanInternal`: Coordinates the preparation phase, spawning sub-processes if necessary, writing handoff files (`issues.jsonl`, `publication.json`), and reconciling created issues [[sdk/typescript/src/publish.ts:33-41]()].
- **Linear Client Factory**: `createLinearClient` and `resolveLinearApiKey` establish connection with the Linear GraphQL API using API keys or OAuth tokens [[sdk/typescript/src/linear.ts:1-80]()].

```mermaid
graph TD
    A["publishScan()"] --> B["publishScanInternal()"]
    B --> C["prepareScanPublication()"]
    C --> D["createLinearClient()"]
    D --> E["Linear GraphQL API"]
    E --> F["recordPublishedIssues()"]
    F --> G["PublishScanResult"]

    subCodeLinear["sdk/typescript/src/linear.ts"]
    subCodePublish["sdk/typescript/src/publish.ts"]
    subCodeStore["sdk/typescript/src/publication-store.ts"]

    classDef code fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class B,C,D,F code;
```
*Diagram 2: Scan Publication and Linear Integration flow mapping.*

Sources: `[sdk/typescript/src/publish.ts:30-242]`, `[sdk/typescript/src/linear.ts:1-85]`, `[sdk/typescript/src/publication-store.ts:1-68]()`

---

## 5. The `publish-findings` Skill and Agent Integration

Agent workflows interact with the publication subsystem through the `publish-findings` skill defined in the plugin directory [[plugins/codex-security/skills/publish-findings/SKILL.md:1-29]()].

### Skill Capabilities
- **Evidence Selection**: Guides agents to select specific repositories, refs, and exact finding IDs from fresh scans or cached CI artifacts.
- **Vendor Normalization**: Translates raw outputs from Trivy, Semgrep, Snyk, GitHub, AWS Continuum, Checkmarx, and Wiz into standardized contract objects.
- **Local vs. Cloud Scoping**: Directs outputs either to local workbench databases (`--to local`) or cloud ingest endpoints (`--to cloud`) based on user intent and provider restrictions (e.g., Tenable and CrowdStrike support local-only ingestion).

Sources: `[plugins/codex-security/skills/publish-findings/SKILL.md:1-29]`, `[sdk/typescript/src/external-findings-read.ts:40-90]`, `[sdk/typescript/src/external-findings-local.ts:117-185]()`

---

# Page: Remediation and Patching

# Remediation and Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/mcp-app/src/deep-scan/project-config.ts](plugins/codex-security/mcp-app/src/deep-scan/project-config.ts)
- [plugins/codex-security/mcp-app/src/helpers/validate-patch-risk-assessment.ts](plugins/codex-security/mcp-app/src/helpers/validate-patch-risk-assessment.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_project_config.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_project_config.ts)
- [plugins/codex-security/skills/finding-discovery/SKILL.md](plugins/codex-security/skills/finding-discovery/SKILL.md)
- [plugins/codex-security/skills/security-diff-scan/SKILL.md](plugins/codex-security/skills/security-diff-scan/SKILL.md)
- [plugins/codex-security/skills/verify-fix/SKILL.md](plugins/codex-security/skills/verify-fix/SKILL.md)
- [plugins/codex-security/tests/source_cases.py](plugins/codex-security/tests/source_cases.py)
- [plugins/codex-security/tests/test_windows_report_e2e.py](plugins/codex-security/tests/test_windows_report_e2e.py)
- [plugins/codex-security/tests/test_workbench_remediation_cancellation.py](plugins/codex-security/tests/test_workbench_remediation_cancellation.py)
- [plugins/codex-security/tests/test_workbench_remediation_retry.py](plugins/codex-security/tests/test_workbench_remediation_retry.py)
- [plugins/codex-security/tests/workbench_test_support.py](plugins/codex-security/tests/workbench_test_support.py)
- [sdk/typescript/docs/hosted-remediation.md](sdk/typescript/docs/hosted-remediation.md)
- [sdk/typescript/scripts/smoke-hosted-remediation.mjs](sdk/typescript/scripts/smoke-hosted-remediation.mjs)
- [sdk/typescript/src/hosted-remediation-protocol.ts](sdk/typescript/src/hosted-remediation-protocol.ts)
- [sdk/typescript/src/hosted-remediation.ts](sdk/typescript/src/hosted-remediation.ts)
- [sdk/typescript/src/remediation.ts](sdk/typescript/src/remediation.ts)
- [sdk/typescript/tests-ts/cli-patch-results.test.ts](sdk/typescript/tests-ts/cli-patch-results.test.ts)
- [sdk/typescript/tests-ts/cli-patch-trust.test.ts](sdk/typescript/tests-ts/cli-patch-trust.test.ts)
- [sdk/typescript/tests-ts/cli-skill-native-config.test.ts](sdk/typescript/tests-ts/cli-skill-native-config.test.ts)
- [sdk/typescript/tests-ts/cli-verify-fix-output-isolation.test.ts](sdk/typescript/tests-ts/cli-verify-fix-output-isolation.test.ts)
- [sdk/typescript/tests-ts/fixtures/native-skill-model-catalog.json](sdk/typescript/tests-ts/fixtures/native-skill-model-catalog.json)
- [sdk/typescript/tests-ts/fixtures/runtime-zip-descriptor.mjs](sdk/typescript/tests-ts/fixtures/runtime-zip-descriptor.mjs)
- [sdk/typescript/tests-ts/fixtures/skill-auth.mjs](sdk/typescript/tests-ts/fixtures/skill-auth.mjs)
- [sdk/typescript/tests-ts/fixtures/skill-native-config.mjs](sdk/typescript/tests-ts/fixtures/skill-native-config.mjs)
- [sdk/typescript/tests-ts/fixtures/stored-daybreak-workers.mjs](sdk/typescript/tests-ts/fixtures/stored-daybreak-workers.mjs)
- [sdk/typescript/tests-ts/fixtures/verify-fix-stderr-isolation.ts](sdk/typescript/tests-ts/fixtures/verify-fix-stderr-isolation.ts)
- [sdk/typescript/tests-ts/hosted-remediation.test.ts](sdk/typescript/tests-ts/hosted-remediation.test.ts)
- [sdk/typescript/tests-ts/patch-risk-contract.test.ts](sdk/typescript/tests-ts/patch-risk-contract.test.ts)
- [sdk/typescript/tests-ts/repository-findings.test.ts](sdk/typescript/tests-ts/repository-findings.test.ts)
- [sdk/typescript/tests-ts/runtime-zip-descriptor.test.ts](sdk/typescript/tests-ts/runtime-zip-descriptor.test.ts)
- [sdk/typescript/tests-ts/support/hosted-remediation.mjs](sdk/typescript/tests-ts/support/hosted-remediation.mjs)

</details>



## Overview and Scope

This page documents the remediation and patching subsystem in Codex Security. The subsystem covers local and hosted patch generation, finding verification via the `verify-fix` skill, patch risk assessments, patch results, user trust prompts, and the state machine managed by the SQLite workbench for tracking remediation lifecycles.

Remediation operates via dedicated instruction prompts and execution protocols defined in `sdk/typescript/src/remediation.ts` [sdk/typescript/src/remediation.ts:1-132]() and hosted executor wrappers [sdk/typescript/docs/hosted-remediation.md:1-137]().

```mermaid
graph TD
    subgraph Natural Language Space
        A["Fix Finding Request"] --> B["Verify Fix Instruction"]
        C["Patch Risk Assessment"] --> D["Trust Prompt & User Opt-in"]
    end
    subgraph Code Entity Space
        A --> E["remediationPrompt() sdk/typescript/src/remediation.ts:75"]
        B --> F["runHostedRemediation() sdk/typescript/tests-ts/hosted-remediation.test.ts:5"]
        C --> G["validate-patch-risk-assessment plugins/codex-security/mcp/helpers.mjs:31"]
        D --> H["runCodexSkillCommand() sdk/typescript/src/cli.js:15"]
    end
```
Sources: `sdk/typescript/src/remediation.ts` [sdk/typescript/src/remediation.ts:1-132](), `sdk/typescript/docs/hosted-remediation.md` [sdk/typescript/docs/hosted-remediation.md:1-137](), `sdk/typescript/tests-ts/hosted-remediation.test.ts` [sdk/typescript/tests-ts/hosted-remediation.test.ts:1-191]()

---

## Local and Hosted Remediation Architecture

Remediation requests handle either code patching (`operation: "patch"`) or fix verification (`operation: "verify"`). The core logic constructs prompts combining skills, finding definitions, and instructions [sdk/typescript/src/remediation.ts:31-41]().

| Component / Function | File Path | Role |
| :--- | :--- | :--- |
| `remediationPrompt` | `sdk/typescript/src/remediation.ts` [sdk/typescript/src/remediation.ts:75-78]() | Builds prompt payloads for fix-finding and verify-fix skills. |
| `verificationBatches` | `sdk/typescript/src/remediation.ts` [sdk/typescript/src/remediation.ts:43-47]() | Batches findings within token limits for verification. |
| `runHostedRemediation` | `sdk/typescript/src/hosted-remediation.ts` | Executes hosted patch/verify operations without local state. |
| `FindingPatchSchema` | `sdk/typescript/src/remediation.ts` [sdk/typescript/src/remediation.ts:8-14]() | Validates patch outputs (`verified`, `no_change`, `blocked`, `failed`). |

```mermaid
sequenceDiagram
    participant Host as "Host / CLI"
    participant SDK as "remediation.ts"
    participant Exec as "RemediationExecutor"
    Host->>SDK: "runHostedRemediation()"
    SDK->>Exec: "run(request, options)"
    Note over Exec: "Workspace-write for patch, Read-only for verify"
    Exec--->>SDK: "Execution Receipt"
    SDK--->>Host: "HostedRemediationResult"
```
Sources: `sdk/typescript/src/remediation.ts` [sdk/typescript/src/remediation.ts:1-132](), `sdk/typescript/docs/hosted-remediation.md` [sdk/typescript/docs/hosted-remediation.md:1-137]()

---

## Verification and the `verify-fix` Skill

Fix verification runs either statically or in standard mode. Static verification uses source analysis without executing runtime tests [sdk/typescript/src/remediation.ts:28-30]().

- **Standard Verification**: Executes environment setup, builds, tests, and runtime checks in a `read-only` sandbox [sdk/typescript/docs/hosted-remediation.md:57-72]().
- **Static Verification**: Evaluates code paths without building or executing applications. Material proof gaps yield `blocked` or `inconclusive` results [sdk/typescript/docs/hosted-remediation.md:67-72]().

Finding verification schemas enforce strict verification verdicts:
```typescript
export const FindingVerificationSchema = z.object({
  id: z.string(),
  status: z.enum(["fixed", "still_vulnerable", "inconclusive"]),
  evidence: z.string().trim().min(1),
});
```
Sources: `sdk/typescript/src/remediation.ts` [sdk/typescript/src/remediation.ts:18-24](), `sdk/typescript/docs/hosted-remediation.md` [sdk/typescript/docs/hosted-remediation.md:1-137]()

---

## Patch Risk Assessment and Trust Prompts

Patch risk assessments evaluate the safety, regression likelihood, recoverability, and applicability of applied changes [sdk/typescript/tests-ts/patch-risk-contract.test.ts:40-100](). Validation checks enforce JSON Schema compliance against `patch-risk-assessment.schema.json` [sdk/typescript/tests-ts/patch-risk-contract.test.ts:25-29]().

```mermaid
graph TD
    subgraph Natural Language Space
        A["User Trust Prompt"] --> B["--external-sandbox Opt-in"]
    end
    subgraph Code Entity Space
        A --> C["runCodexSkillCommand() sdk/typescript/src/cli.js:15"]
        B --> D["validateText() sdk/typescript/tests-ts/patch-risk-contract.test.ts:102"]
        D --> E["Ajv2020 Schema Validator sdk/typescript/tests-ts/patch-risk-contract.test.ts:129"]
    end
```
Sources: `sdk/typescript/tests-ts/patch-risk-contract.test.ts` [sdk/typescript/tests-ts/patch-risk-contract.test.ts:1-202](), `sdk/typescript/tests-ts/cli-patch-results.test.ts` [sdk/typescript/tests-ts/cli-patch-results.test.ts:1-125]()

---

## Remediation State Machine in the Workbench

The workbench database tracks finding remediation through a formal state machine managed via helper modules [plugins/codex-security/tests/workbench_test_support.py:49-116](). 

States include:
1. `idle`: No remediation active.
2. `requested`: Remediation task queued with a unique token.
3. `generated`: A patch file has been produced (`remediation.patch`) [plugins/codex-security/tests/test_workbench_remediation_cancellation.py:41-48]().
4. `applied`: Patch changes written to the working tree.
5. `verifying` / `verified` / `failed`: Validation outcomes.

```mermaid
stateDiagram-v2
    [*] --> idle
    idle --> requested: "start()"
    requested --> generated: "generate()"
    generated --> applied: "apply action"
    applied --> verifying: "verify action"
    verifying --> verified: "success verdict"
    verifying --> failed: "failure or error"
    generated --> idle: "cancel()"
    applied --> generated: "cancel()"
    verifying --> applied: "cancel()"
```
Sources: `plugins/codex-security/tests/workbench_test_support.py` [plugins/codex-security/tests/workbench_test_support.py:49-116](), `plugins/codex-security/tests/test_workbench_remediation_cancellation.py` [plugins/codex-security/tests/test_workbench_remediation_cancellation.py:1-128](), `plugins/codex-security/tests/test_workbench_remediation_retry.py` [plugins/codex-security/tests/test_workbench_remediation_retry.py:1-172]()

---

# Page: Codex Security Plugin

# Codex Security Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/.app.json](plugins/codex-security/.app.json)
- [plugins/codex-security/mcp-app/helpers-main.ts](plugins/codex-security/mcp-app/helpers-main.ts)
- [plugins/codex-security/mcp-app/scripts/build_mcp_app.mjs](plugins/codex-security/mcp-app/scripts/build_mcp_app.mjs)
- [plugins/codex-security/plugin-files.json](plugins/codex-security/plugin-files.json)
- [plugins/codex-security/pyproject.toml](plugins/codex-security/pyproject.toml)
- [plugins/codex-security/requirements-test.txt](plugins/codex-security/requirements-test.txt)
- [plugins/codex-security/scripts/workbench_constants.py](plugins/codex-security/scripts/workbench_constants.py)
- [plugins/codex-security/scripts/workbench_source_scopes.py](plugins/codex-security/scripts/workbench_source_scopes.py)
- [plugins/codex-security/skills/cloud-findings/SKILL.md](plugins/codex-security/skills/cloud-findings/SKILL.md)
- [plugins/codex-security/skills/cloud-findings/agents/openai.yaml](plugins/codex-security/skills/cloud-findings/agents/openai.yaml)
- [plugins/codex-security/tests/test_git_inventory_regressions.py](plugins/codex-security/tests/test_git_inventory_regressions.py)
- [plugins/codex-security/tests/test_plugin_contract.py](plugins/codex-security/tests/test_plugin_contract.py)
- [plugins/codex-security/tests/test_scan_contract_examples.py](plugins/codex-security/tests/test_scan_contract_examples.py)
- [sdk/typescript/.gitignore](sdk/typescript/.gitignore)
- [sdk/typescript/scripts/build-plugin.mjs](sdk/typescript/scripts/build-plugin.mjs)
- [sdk/typescript/tests-ts/build-plugin.test.ts](sdk/typescript/tests-ts/build-plugin.test.ts)
- [sdk/typescript/tests-ts/fixtures/loaded-bundle-build.mjs](sdk/typescript/tests-ts/fixtures/loaded-bundle-build.mjs)
- [sdk/typescript/tests-ts/fixtures/locked-bundle-build.mjs](sdk/typescript/tests-ts/fixtures/locked-bundle-build.mjs)
- [sdk/typescript/tests-ts/plugin-apps.test.ts](sdk/typescript/tests-ts/plugin-apps.test.ts)

</details>



This page provides an overview of the `plugins/codex-security` package, which serves as the core Python- and TypeScript-based execution engine for Codex Security. It houses the domain logic for security scanning, vulnerability analysis, finding triage, and remediation, packaging them alongside agent skills, Python helper scripts, reference documents, an MCP application, and native Rust modules.

As a PARENT page, this section offers a high-level architectural summary of the plugin components. For in-depth technical details, refer to the child pages linked throughout.

Sources: [plugins/codex-security/plugin-files.json:1-161](), [plugins/codex-security/tests/test_plugin_contract.py:1-62]()

---

## Plugin Manifest and App Definition

The Codex Security plugin is defined by a declarative manifest at `.codex-plugin/plugin.json`, which configures its identity, version, available skills directory, and MCP server bindings [plugins/codex-security/tests/test_plugin_contract.py:23-39](). Connection definitions and optional integrations (such as the Cloud connection) are registered via `.app.json` and `.mcp.json` [plugins/codex-security/tests/test_plugin_contract.py:63-83]().

```mermaid
graph TD
    subgraph "Plugin Definition"
        Manifest[".codex-plugin/plugin.json"]
        AppJson[".app.json"]
        McpJson[".mcp.json"]
    end

    subgraph "Execution Assets"
        Skills["skills/"]
        Scripts["scripts/"]
        References["references/"]
        Native["native/"]
    end

    Manifest --> Skills
    Manifest --> McpJson
    AppJson --> CloudConn["codex-security-cloud"]
    McpJson --> McpServer["codex-security MCP"]
    McpServer --> Scripts
    Skills --> References
```
Sources: [plugins/codex-security/plugin-files.json:1-35](), [plugins/codex-security/tests/test_plugin_contract.py:23-83]()

---

## 5.1 Skills and Agent Workflows

The `skills/` directory contains modular agent definitions and Markdown contracts (`SKILL.md`) paired with YAML configurations (`agents/openai.yaml`) [plugins/codex-security/tests/test_plugin_contract.py:91-116](). These skills govern security workflows ranging from broad repository audits (`security-scan`, `deep-security-scan`, `security-diff-scan`) to focused triage, validation, attack path analysis, and patching (`fix-finding`, `verify-fix`, `triage-finding`, `define-security-policy`).

For details on skill contracts, frontmatter validation, and agent dispatch, see [Skills and Agent Workflows](#5.1).

Sources: [plugins/codex-security/plugin-files.json:122-161](), [plugins/codex-security/tests/test_plugin_contract.py:91-116]()

---

## 5.2 Python Plugin Scripts

The `scripts/` directory houses a comprehensive library of Python helpers that perform artifact finalization, report projections, candidate normalization, inventory generation, and SQLite database snapshots [plugins/codex-security/plugin-files.json:66-121](). These scripts bridge the gap between unstructured LLM outputs and deterministic code entity models.

For details on script APIs, helper execution, and the pytest test suite layout, see [Python Plugin Scripts](#5.2).

Sources: [plugins/codex-security/plugin-files.json:66-121](), [plugins/codex-security/pyproject.toml:1-8]()

---

## 5.3 Scan Artifacts and Reference Documents

Codex Security relies on strict schemas and canonical reference documents stored under `references/` and `schemas/` [plugins/codex-security/plugin-files.json:36-65](). These documents define finding schemas, scan manifest structures, artifact storage conventions, and core guidance rules (such as `core-scan.md`, `scan-prologue.md`, and `final-report.md`) that guide agent behavior during multi-pass investigations.

For details on artifact layouts, storage conventions, and report/SARIF projections, see [Scan Artifacts and Reference Documents](#5.3).

Sources: [plugins/codex-security/plugin-files.json:36-65]()

---

## 5.4 Native Rust Module

The `native/` directory contains a high-performance Rust crate (`lib.rs`, `windows.rs`, `unix.rs`) compiled into native node bindings (`.node`) across multiple platforms [sdk/typescript/tests-ts/build-plugin.test.ts:1-30](). These native modules support fast file system scanning, path validation, and platform-specific POSIX/Windows permission hardening.

For details on the Rust build scripts, binding `.mts` wrappers, prebuilt artifact caching, and CI workflows, see [Native Rust Module](#5.4).

Sources: [plugins/codex-security/plugin-files.json:17-30](), [sdk/typescript/tests-ts/build-plugin.test.ts:128-185]()

---

## Natural Language to Code Entity Mapping

The following diagrams bridge natural language workflow intent to concrete code entities within the Codex Security plugin.

### Diagram 1: Finding Discovery & Normalization
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_Disc["'Discover vulnerabilities and candidates'"]
        NL_Norm["'Normalize finding metadata and CWEs'"]
    end

    subgraph "Code Entity Space"
        Skill_Disc["finding-discovery/SKILL.md"]
        Script_Norm["finalize_scan_contract.py"]
        Schema_Finding["schemas/findings.schema.json"]
    end

    NL_Disc -- "Invokes agent" --> Skill_Disc
    NL_Norm -- "Executed by" --> Script_Norm
    Script_Norm -- "Validates against" --> Schema_Finding
```
Sources: [plugins/codex-security/plugin-files.json:58-74](), [plugins/codex-security/tests/test_plugin_contract.py:91-116]()

### Diagram 2: Policy & Remediation Execution
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_Policy["'Define security policy and threat model'"]
        NL_Fix["'Fix vulnerability and verify patch'"]
    end

    subgraph "Code Entity Space"
        Skill_Policy["define-security-policy/SKILL.md"]
        Skill_Fix["fix-finding/SKILL.md"]
        Ref_Guidance["references/security-guidance.md"]
        Script_Workbench["workbench_remediation.py"]
    end

    NL_Policy -- "Guided by" --> Skill_Policy
    NL_Policy -- "Uses ref" --> Ref_Guidance
    NL_Fix -- "Triggered by" --> Skill_Fix
    Skill_Fix -- "Managed by" --> Script_Workbench
```
Sources: [plugins/codex-security/plugin-files.json:50-108](), [plugins/codex-security/tests/test_plugin_contract.py:91-116]()

---

# Page: Skills and Agent Workflows

# Skills and Agent Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/.app.json](plugins/codex-security/.app.json)
- [plugins/codex-security/.codex-plugin/plugin.json](plugins/codex-security/.codex-plugin/plugin.json)
- [plugins/codex-security/mcp-app/server.ts](plugins/codex-security/mcp-app/server.ts)
- [plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts](plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts)
- [plugins/codex-security/mcp-app/src/server/handoff-tools.ts](plugins/codex-security/mcp-app/src/server/handoff-tools.ts)
- [plugins/codex-security/mcp-app/src/server/tool-annotations.ts](plugins/codex-security/mcp-app/src/server/tool-annotations.ts)
- [plugins/codex-security/mcp-app/tests/test_mcp_app_smoke.ts](plugins/codex-security/mcp-app/tests/test_mcp_app_smoke.ts)
- [plugins/codex-security/references/core-scan.md](plugins/codex-security/references/core-scan.md)
- [plugins/codex-security/references/scan-prologue.md](plugins/codex-security/references/scan-prologue.md)
- [plugins/codex-security/references/security-guidance.md](plugins/codex-security/references/security-guidance.md)
- [plugins/codex-security/skills/cloud-findings/SKILL.md](plugins/codex-security/skills/cloud-findings/SKILL.md)
- [plugins/codex-security/skills/cloud-findings/agents/openai.yaml](plugins/codex-security/skills/cloud-findings/agents/openai.yaml)
- [plugins/codex-security/skills/deep-security-scan/SKILL.md](plugins/codex-security/skills/deep-security-scan/SKILL.md)
- [plugins/codex-security/skills/deep-security-scan/agents/openai.yaml](plugins/codex-security/skills/deep-security-scan/agents/openai.yaml)
- [plugins/codex-security/skills/security-diff-scan/agents/openai.yaml](plugins/codex-security/skills/security-diff-scan/agents/openai.yaml)
- [plugins/codex-security/skills/security-scan/SKILL.md](plugins/codex-security/skills/security-scan/SKILL.md)
- [plugins/codex-security/skills/security-scan/agents/openai.yaml](plugins/codex-security/skills/security-scan/agents/openai.yaml)
- [plugins/codex-security/skills/security-scan/references/desktop-scan.md](plugins/codex-security/skills/security-scan/references/desktop-scan.md)
- [plugins/codex-security/skills/threat-model-visualize/scripts/build_explorer.py](plugins/codex-security/skills/threat-model-visualize/scripts/build_explorer.py)
- [plugins/codex-security/skills/track-findings/agents/openai.yaml](plugins/codex-security/skills/track-findings/agents/openai.yaml)
- [plugins/codex-security/tests/test_plugin_contract.py](plugins/codex-security/tests/test_plugin_contract.py)
- [plugins/codex-security/tests/test_threat_model_projection.py](plugins/codex-security/tests/test_threat_model_projection.py)
- [plugins/codex-security/tests/test_threat_model_visualize.py](plugins/codex-security/tests/test_threat_model_visualize.py)
- [plugins/codex-security/tests/test_track_findings_skill.py](plugins/codex-security/tests/test_track_findings_skill.py)
- [sdk/typescript/src/custom-validation-prompt.ts](sdk/typescript/src/custom-validation-prompt.ts)
- [sdk/typescript/src/custom-validation.ts](sdk/typescript/src/custom-validation.ts)
- [sdk/typescript/tests-ts/custom-validation.test.ts](sdk/typescript/tests-ts/custom-validation.test.ts)
- [sdk/typescript/tests-ts/plugin-apps.test.ts](sdk/typescript/tests-ts/plugin-apps.test.ts)

</details>



The Codex Security plugin implements a comprehensive suite of specialized security analysis capabilities known as **Skills**. Each skill is a self-contained agentic workflow defined by a `SKILL.md` contract and an `agents/openai.yaml` configuration [plugins/codex-security/tests/test_plugin_contract.py:91-116](). These skills orchestrate the transition from raw source code and natural language objectives into validated, triaged, and published security findings.

Sources: `[plugins/codex-security/tests/test_plugin_contract.py:91-116]()`

---

## The SKILL.md and agents/openai.yaml Contract

Every skill located within the plugin's `skills/` directory follows a strict dual-file structural contract [plugins/codex-security/tests/test_plugin_contract.py:91-116]():
*   `SKILL.md`: Contains YAML frontmatter declaring `name` and `description`, followed by Markdown instructions detailing the agent's objective, artifact access requirements, procedural steps, and hard guardrails [plugins/codex-security/tests/test_plugin_contract.py:101-109]().
*   `agents/openai.yaml`: Configures the agent interface, including `display_name`, `short_description`, and `default_prompt` under an `interface` object [plugins/codex-security/tests/test_plugin_contract.py:110-116]().

### Entity Mapping: Natural Language to Agent Configuration
```mermaid
graph TD
    subgraph "Natural Language Space"
        NLUser["User Prompt requesting Security Audit"]
    end

    subgraph "Agent Contract Space"
        SkillMd["skills/security-scan/SKILL.md"]
        AgentYaml["skills/security-scan/agents/openai.yaml"]
        Frontmatter["YAML Frontmatter: name & description"]
        Interface["interface: display_name, default_prompt"]
    end

    subgraph "Code Entity Space"
        PluginContract["test_plugin_contract.py"]
        TestEverySkill["test_every_skill_has_valid_frontmatter_and_agent_interface()"]
    end

    NLUser --> SkillMd
    SkillMd --> Frontmatter
    AgentYaml --> Interface
    Frontmatter --> PluginContract
    Interface --> PluginContract
    PluginContract --> TestEverySkill
```
Sources: `[plugins/codex-security/tests/test_plugin_contract.py:91-116]()`, `[plugins/codex-security/skills/security-scan/SKILL.md:1-10]()`

---

## Primary Scan Workflows

Codex Security provides three primary entry-point workflows depending on the scan target and scope: `security-scan`, `deep-security-scan`, and `security-diff-scan` [plugins/codex-security/skills/deep-security-scan/SKILL.md:1-4]().

### Standard Scan (`security-scan`)
Audits an entire repository or scoped path in a single structured pass [plugins/codex-security/references/core-scan.md:1-17](). It initializes target configuration, loads threat models, invokes discovery through core files like `references/core-scan.md`, and records provisional findings via bound artifact tools such as `record_codex_security_scan_draft` [plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts:38-44](), `[plugins/codex-security/references/core-scan.md:7-16]()`.

### Deep Scan (`deep-security-scan`)
Runs repeated standard security scans or worker-based passes of a repository or scoped path when exhaustive audits are requested [plugins/codex-security/skills/deep-security-scan/SKILL.md:1-4](). Workers exchange investigation leads and verify each other's evidence, stopping when consecutive passes add nothing new or time budgets are reached [plugins/codex-security/skills/deep-security-scan/SKILL.md:6-9]().

### Diff Scan (`security-diff-scan`)
Targeted at Pull Requests, commits, branches, or working-tree changes [plugins/codex-security/skills/deep-security-scan/SKILL.md:1-4](). It anchors discovery strictly to changed code and direct supporting files using `prepare_codex_security_review_items` [plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts:80-92]().

Sources: `[plugins/codex-security/skills/deep-security-scan/SKILL.md:1-14]()`, `[plugins/codex-security/references/core-scan.md:1-17]()`, `[plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts:38-92]()`

---

## Core Analysis and Validation Skills

Analysis skills handle candidate discovery, deep validation, and remediation patching.

### Finding Discovery and Validation
*   `finding-discovery`: Investigates code for technically plausible vulnerabilities, tagging locations as entry points, sources, controls, or sinks [plugins/codex-security/references/core-scan.md:3-9]().
*   `validation`: Produces evidence-backed assessments of candidates using dynamic execution or static fallback rules [sdk/typescript/src/custom-validation.ts:41-60]().
*   `fix-finding` and `verify-fix`: Propose remediation patches and verify whether fixes successfully address findings without regressions [sdk/typescript/src/custom-validation.ts:28-38]().

### Entity Mapping: Validation and Draft Recording
```mermaid
graph TD
    subgraph "Natural Language Space"
        ValidateReq["User Request: Validate Candidate Vulnerability"]
    end

    subgraph "Skill Contract Space"
        ValidationSkill["skills/validation/SKILL.md"]
        CoreScan["references/core-scan.md"]
    end

    subgraph "Code Entity Space"
        CompactTools["compact-artifact-tools.ts"]
        RecordValidations["record_codex_security_candidate_validations()"]
        CustomVal["custom-validation.ts"]
        RunCustomVal["runCustomValidation()"]
    end

    ValidateReq --> ValidationSkill
    ValidationSkill --> CoreScan
    CoreScan --> CompactTools
    CompactTools --> RecordValidations
    RecordValidations --> CustomVal
    CustomVal --> RunCustomVal
```
Sources: `[plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts:138-150]()`, `[sdk/typescript/src/custom-validation.ts:194-205]()`, `[plugins/codex-security/references/core-scan.md:14-16]()`

---

## Architecture, Threat Modeling, and Visualization Skills

Architecture and governance skills define system scope, threat boundaries, and policies.

*   `threat-model` and `threat-model-visualize`: Parse service boundaries and assets, building self-contained HTML explorers via scripts like `build_explorer.py` [plugins/codex-security/tests/test_threat_model_visualize.py:14-18]().
*   `define-security-policy`: Manages `SECURITY.md` files, resolving hierarchical security policies from repository roots down to specific scopes [plugins/codex-security/references/core-scan.md:26-27]().

Sources: `[plugins/codex-security/skills/threat-model-visualize/scripts/build_explorer.py:1-35]()`, `[plugins/codex-security/references/core-scan.md:26-27]()`, `[plugins/codex-security/tests/test_threat_model_visualize.py:14-18]()`

---

## Triage, Tracking, and Cloud Publication Skills

Findings are managed, tracked, and synchronized externally through dedicated integration skills.

*   `triage-finding`: Evaluates and dispositions finding records (e.g., reported, suppressed, rejected, deferred) [sdk/typescript/src/custom-validation.ts:39-60]().
*   `track-findings` and `publish-findings`: Interface with external issue trackers and cloud services (such as GitHub, Linear, and Atlassian) using declared app connections [plugins/codex-security/tests/test_track_findings_skill.py:16-41]().
*   `cloud-findings`: Manages publication pipelines to cloud storage and analytics platforms [plugins/codex-security/tests/test_plugin_contract.py:73-83]().

Sources: `[plugins/codex-security/tests/test_track_findings_skill.py:16-41]()`, `[plugins/codex-security/tests/test_plugin_contract.py:73-83]()`, `[sdk/typescript/src/custom-validation.ts:39-60]()`

---

# Page: Python Plugin Scripts

# Python Plugin Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/secret-discovery/fixtures.mts](evals/secret-discovery/fixtures.mts)
- [evals/secret-discovery/test_discovery.mts](evals/secret-discovery/test_discovery.mts)
- [evals/secret-discovery/test_runtime.mts](evals/secret-discovery/test_runtime.mts)
- [evals/triage-finding/scripts/test-triage-provider.mts](evals/triage-finding/scripts/test-triage-provider.mts)
- [plugins/codex-security/pyproject.toml](plugins/codex-security/pyproject.toml)
- [plugins/codex-security/references/final-report.md](plugins/codex-security/references/final-report.md)
- [plugins/codex-security/requirements-test.txt](plugins/codex-security/requirements-test.txt)
- [plugins/codex-security/scripts/finalize_scan_contract.py](plugins/codex-security/scripts/finalize_scan_contract.py)
- [plugins/codex-security/scripts/finding_preview.py](plugins/codex-security/scripts/finding_preview.py)
- [plugins/codex-security/scripts/report_projection.py](plugins/codex-security/scripts/report_projection.py)
- [plugins/codex-security/scripts/validate_scan_contract.py](plugins/codex-security/scripts/validate_scan_contract.py)
- [plugins/codex-security/scripts/workbench_constants.py](plugins/codex-security/scripts/workbench_constants.py)
- [plugins/codex-security/scripts/workbench_source_scopes.py](plugins/codex-security/scripts/workbench_source_scopes.py)
- [plugins/codex-security/tests/LAYER1_FOLLOWUPS.md](plugins/codex-security/tests/LAYER1_FOLLOWUPS.md)
- [plugins/codex-security/tests/finalize_sarif_cases.py](plugins/codex-security/tests/finalize_sarif_cases.py)
- [plugins/codex-security/tests/test_cli_dry_runs.py](plugins/codex-security/tests/test_cli_dry_runs.py)
- [plugins/codex-security/tests/test_finalize_scan_contract.py](plugins/codex-security/tests/test_finalize_scan_contract.py)
- [plugins/codex-security/tests/test_finding_preview.py](plugins/codex-security/tests/test_finding_preview.py)
- [plugins/codex-security/tests/test_git_inventory_regressions.py](plugins/codex-security/tests/test_git_inventory_regressions.py)
- [plugins/codex-security/tests/test_partial_coverage_projection.py](plugins/codex-security/tests/test_partial_coverage_projection.py)
- [plugins/codex-security/tests/test_report_projection.py](plugins/codex-security/tests/test_report_projection.py)
- [plugins/codex-security/tests/test_sarif_projection.py](plugins/codex-security/tests/test_sarif_projection.py)
- [plugins/codex-security/tests/test_scan_contract_examples.py](plugins/codex-security/tests/test_scan_contract_examples.py)
- [plugins/codex-security/tests/test_windows_scan_local_files.py](plugins/codex-security/tests/test_windows_scan_local_files.py)
- [sdk/typescript/src/contract.ts](sdk/typescript/src/contract.ts)
- [sdk/typescript/tests-ts/contract.test.ts](sdk/typescript/tests-ts/contract.test.ts)
- [sdk/typescript/tests-ts/provider-profile.test.ts](sdk/typescript/tests-ts/provider-profile.test.ts)

</details>



Python helper scripts in `plugins/codex-security/scripts/` serve as the deterministic data pipeline, finalization engine, and projection utility for Codex Security. They handle scan contract sealing, markdown report generation, bounded finding previews for workbench storage, git inventory management, and contract validation.

## Scan Contract Finalization and Validation

The sealing and finalization subsystem is anchored by `finalize_scan_contract.py` and `validate_scan_contract.py`. These components ensure that generated scan artifacts (`scan-manifest.json`, `findings.json`, `coverage.json`) conform to strict schemas, size budgets, and cryptographic verification rules before publication.

### Core Sealing Architecture

`finalize_scan_contract.py` defines structured error classes to categorize validation failures and coordinate retry logic during scan finalization [plugins/codex-security/scripts/finalize_scan_contract.py:108-127]().

*   `ContractError`: Base class raised when a completed scan violates additive contract constraints [plugins/codex-security/scripts/finalize_scan_contract.py:108-110]().
*   `ScanLocalIOError`: Raised when local disk I/O operations fail independently of path safety checks [plugins/codex-security/scripts/finalize_scan_contract.py:112-114]().
*   `MissingScanLocalFileError`: Triggered when an expected scan artifact or its containing directory is absent [plugins/codex-security/scripts/finalize_scan_contract.py:116-118]().
*   `RecoverableContractError`: Raised when finalization can be safely re-attempted before cloud publication [plugins/codex-security/scripts/finalize_scan_contract.py:120-122]().
*   `SealedArtifactError`: Raised when an export operation attempts to overwrite an already sealed contract artifact [plugins/codex-security/scripts/finalize_scan_contract.py:124-126]().

The TypeScript SDK interfaces with these Python scripts via `loadContract` in `sdk/typescript/src/contract.ts`, which invokes bundled helper processes to verify file integrity and parse structured documents [sdk/typescript/src/contract.ts:84-119]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        InputScan["Raw Scan Directory"]
        SealReq["Finalize and Seal Contract"]
        ValidOut["Verified Sealed Artifacts"]
    end

    subgraph "Code Entity Space"
        FC["finalize_scan_contract.py"]
        VC["validate_scan_contract.py"]
        LC["loadContract() in contract.ts"]
        RE["report_projection.py"]
    end

    InputScan --> FC
    FC --> VC
    VC --> RE
    FC --> ValidOut
    ValidOut --> LC
```
*Sources:* [plugins/codex-security/scripts/finalize_scan_contract.py:108-127](), [sdk/typescript/src/contract.ts:84-119]().

Sources:
* `plugins/codex-security/scripts/finalize_scan_contract.py`
* `sdk/typescript/src/contract.ts`

---

## Report Projection

`report_projection.py` converts canonical JSON scan records into standardized Markdown reports (`report.md`) [plugins/codex-security/scripts/report_projection.py:1-3](). It implements text sanitization, deep report identification, and threat model integration.

### Projection Logic and Formatting

The script enforces markdown safety by escaping special punctuation, handling inline code spans without breaking URLs, and mapping severity sorting rules [plugins/codex-security/scripts/report_projection.py:14-16, 49-70]().

*   `uses_deep_presentation`: Determines whether to apply deep-report formatting based on the coverage mode (`deep_repository`) or the presence of deep-child candidate identifiers in scoped paths [plugins/codex-security/scripts/report_projection.py:152-160]().
*   `_deep_report_id`: Extracts stable identifiers from finding extensions (`reportId`, `ledgerRowId`, `instance`, or `occurrenceId`) [plugins/codex-security/scripts/report_projection.py:111-130]().
*   `_escape_markdown`: Sanitizes arbitrary text inputs to prevent markdown injection while preserving valid inline code and autolinks [plugins/codex-security/scripts/report_projection.py:49-70]().

Sources:
* `plugins/codex-security/scripts/report_projection.py`

---

## Finding Preview and Byte Budgeting

`finding_preview.py` builds bounded previews of stored findings for workbench list responses, applying token and byte caps across sections like root cause, validation, attack path, and code evidence [plugins/codex-security/scripts/finding_preview.py:1-34]().

### Bounded Preview Construction

`bounded_finding_details` processes raw finding dictionaries to allocate fixed byte limits per field category, ensuring large code snippets or deep narratives do not exhaust list response budgets [plugins/codex-security/scripts/finding_preview.py:29-34]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        RawFinding["Raw Finding Object"]
        BudgetAlloc["Allocate Byte Budgets"]
        BoundedPreview["Workbench List Preview"]
    end

    subgraph "Code Entity Space"
        FP["finding_preview.py"]
        BFD["bounded_finding_details()"]
        DFS["bounded_finding_section()"]
        VC["workbench_constants.py"]
    end

    RawFinding --> FP
    FP --> BFD
    BFD --> DFS
    DFS --> VC
    DFS --> BoundedPreview
```
*Sources:* [plugins/codex-security/scripts/finding_preview.py:29-34]().

Sources:
* `plugins/codex-security/scripts/finding_preview.py`
* `plugins/codex-security/scripts/workbench_constants.py`

---

## Normalization, Inventory Helpers, and Source Scopes

Python inventory helpers and workspace utilities (such as those tested in `test_git_inventory_regressions.py` and `test_windows_scan_local_files.py`) govern how repositories are indexed and discovered [plugins/codex-security/tests/test_git_inventory_regressions.py:1-3](), [plugins/codex-security/tests/test_windows_scan_local_files.py:1-3]().

*   **Git Inventory Handling:** Manages root commits, worktree modifications, submodule boundaries, and optional object database replacements via `workbench_target` helpers [plugins/codex-security/tests/test_git_inventory_regressions.py:23-47, 95-102]().
*   **Path Validation:** Enforces strict operating system-specific protections against Windows filesystem aliases (`NUL`, `COM1`, trailing dots/spaces) and directory traversal attempts [plugins/codex-security/tests/test_windows_scan_local_files.py:28-43]().

Sources:
* `plugins/codex-security/tests/test_git_inventory_regressions.py`
* `plugins/codex-security/tests/test_windows_scan_local_files.py`

---

## Pytest Suite Layout and Test Infrastructure

The testing infrastructure for Python scripts is configured via `pyproject.toml` and `requirements-test.txt` [plugins/codex-security/pyproject.toml:1-8](), [plugins/codex-security/requirements-test.txt:1-11]().

### Configuration and Markers

`pyproject.toml` defines pytest options, test paths, and platform-specific markers used across CI pipelines [plugins/codex-security/pyproject.toml:1-7]():

*   `cross_platform`: Exercises source contracts across Linux, macOS, and Windows runners [plugins/codex-security/pyproject.toml:3-4]().
*   `native_macos`: Runs platform-specific contract tests on macOS [plugins/codex-security/pyproject.toml:5]().
*   `native_windows`: Runs platform-specific Win32 file descriptor and ACL tests on Windows [plugins/codex-security/pyproject.toml:6]().

Linter rules are strictly defined using `ruff` with targeted selections for error handling, style consistency, and type safety [plugins/codex-security/pyproject.toml:9-150]().

Sources:
* `plugins/codex-security/pyproject.toml`
* `plugins/codex-security/requirements-test.txt`

---

# Page: Scan Artifacts and Reference Documents

# Scan Artifacts and Reference Documents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/mcp-app/artifact-writer-main.ts](plugins/codex-security/mcp-app/artifact-writer-main.ts)
- [plugins/codex-security/mcp-app/main.ts](plugins/codex-security/mcp-app/main.ts)
- [plugins/codex-security/mcp-app/src/artifact-context.ts](plugins/codex-security/mcp-app/src/artifact-context.ts)
- [plugins/codex-security/mcp-app/src/artifact-discovery.ts](plugins/codex-security/mcp-app/src/artifact-discovery.ts)
- [plugins/codex-security/mcp-app/src/artifact-inventory.ts](plugins/codex-security/mcp-app/src/artifact-inventory.ts)
- [plugins/codex-security/mcp-app/src/artifact-io.ts](plugins/codex-security/mcp-app/src/artifact-io.ts)
- [plugins/codex-security/mcp-app/src/artifact-schema-loader.ts](plugins/codex-security/mcp-app/src/artifact-schema-loader.ts)
- [plugins/codex-security/mcp-app/src/artifact-storage.ts](plugins/codex-security/mcp-app/src/artifact-storage.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/artifacts.ts](plugins/codex-security/mcp-app/src/deep-scan/artifacts.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/registry.ts](plugins/codex-security/mcp-app/src/deep-scan/registry.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/templates.ts](plugins/codex-security/mcp-app/src/deep-scan/templates.ts)
- [plugins/codex-security/mcp-app/src/helpers/generate-inventory.ts](plugins/codex-security/mcp-app/src/helpers/generate-inventory.ts)
- [plugins/codex-security/mcp-app/src/helpers/normalize-candidates.ts](plugins/codex-security/mcp-app/src/helpers/normalize-candidates.ts)
- [plugins/codex-security/mcp-app/src/record.ts](plugins/codex-security/mcp-app/src/record.ts)
- [plugins/codex-security/mcp-app/src/stdio-transport.ts](plugins/codex-security/mcp-app/src/stdio-transport.ts)
- [plugins/codex-security/mcp-app/src/workbench-arguments.ts](plugins/codex-security/mcp-app/src/workbench-arguments.ts)
- [plugins/codex-security/mcp-app/tests/test_artifact_discovery.ts](plugins/codex-security/mcp-app/tests/test_artifact_discovery.ts)
- [plugins/codex-security/mcp-app/tests/test_artifact_inventory.ts](plugins/codex-security/mcp-app/tests/test_artifact_inventory.ts)
- [plugins/codex-security/mcp-app/tests/test_artifact_schema_loader.ts](plugins/codex-security/mcp-app/tests/test_artifact_schema_loader.ts)
- [plugins/codex-security/mcp-app/tests/test_artifact_storage_regressions.ts](plugins/codex-security/mcp-app/tests/test_artifact_storage_regressions.ts)
- [plugins/codex-security/mcp-app/tests/test_candidate_inventory.ts](plugins/codex-security/mcp-app/tests/test_candidate_inventory.ts)
- [plugins/codex-security/mcp-app/tests/test_compact_artifact_server.ts](plugins/codex-security/mcp-app/tests/test_compact_artifact_server.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_host_shutdown.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_host_shutdown.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_scope.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_scope.ts)
- [plugins/codex-security/mcp-app/tests/test_normalize_candidates.ts](plugins/codex-security/mcp-app/tests/test_normalize_candidates.ts)
- [plugins/codex-security/mcp-app/tests/test_stdio_transport.ts](plugins/codex-security/mcp-app/tests/test_stdio_transport.ts)
- [plugins/codex-security/references/final-report.md](plugins/codex-security/references/final-report.md)
- [plugins/codex-security/scripts/finalize_scan_contract.py](plugins/codex-security/scripts/finalize_scan_contract.py)
- [plugins/codex-security/scripts/report_projection.py](plugins/codex-security/scripts/report_projection.py)
- [plugins/codex-security/tests/test_finalize_scan_contract.py](plugins/codex-security/tests/test_finalize_scan_contract.py)
- [plugins/codex-security/tests/test_report_projection.py](plugins/codex-security/tests/test_report_projection.py)
- [plugins/codex-security/tests/test_windows_scan_local_files.py](plugins/codex-security/tests/test_windows_scan_local_files.py)
- [sdk/typescript/src/contract.ts](sdk/typescript/src/contract.ts)
- [sdk/typescript/src/workbench-arguments.ts](sdk/typescript/src/workbench-arguments.ts)
- [sdk/typescript/tests-ts/candidate-normalizer.test.ts](sdk/typescript/tests-ts/candidate-normalizer.test.ts)
- [sdk/typescript/tests-ts/contract.test.ts](sdk/typescript/tests-ts/contract.test.ts)
- [sdk/typescript/tests-ts/workbench-arguments.test.ts](sdk/typescript/tests-ts/workbench-arguments.test.ts)

</details>



This page documents the canonical structure, path conventions, metadata standards, storage security, and reporting projections for Codex Security scan artifacts. It covers the hierarchical directory layout used by the TypeScript SDK and Python plugin, artifact storage isolation conventions, schema validation contracts, core reference documents (`core-scan.md`, `scan-prologue.md`, `final-report.md`, `security-guidance.md`, `artifact-storage.md`), and the projection mechanisms that turn structured JSON findings into human-readable Markdown reports and machine-readable SARIF outputs.

---

## 1. Canonical Scan Artifact Directory Layout

Codex Security enforces a rigid hierarchical directory structure to segregate raw code inputs, intermediate execution ledgers, final semantic contracts, and export projections. The root scan directory (`scan_dir`) is typically initialized within secure temporary storage or designated workspace volumes [plugins/codex-security/scripts/finalize_scan_contract.py:89-94]().

### Directory Layout Overview

| Directory / Path | Description | Supporting Code / Script |
| :--- | :--- | :--- |
| `scan_dir` | Root container for a specific scan execution lifecycle. | [plugins/codex-security/scripts/finalize_scan_contract.py:37-39]() |
| `artifacts_dir` | Storage repository for raw, intermediate, and standalone files. | [plugins/codex-security/mcp-app/src/artifact-storage.ts:157-158]() |
| `context_dir` / `01_context/` | Phase 1 context artifacts, environment fingerprints, and threat models. | [plugins/codex-security/scripts/finalize_scan_contract.py:98-101]() |
| `discovery_dir` / `02_discovery/` | Phase 2 discovered files, file lists, and candidate ledgers (`candidate_ledger.jsonl`). | [plugins/codex-security/tests/test_windows_scan_local_files.py:46-50]() |
| `coverage_dir` / `03_coverage/` | Phase 3 surface evaluation ledgers and tracked file coverage. | [plugins/codex-security/scripts/finalize_scan_contract.py:153-154]() |
| `findings_dir` / `findings/` | Phase 4/5 validated finding records and individual Markdown writeups (`findings/<slug>/<slug>.md`). | [plugins/codex-security/scripts/report_projection.py:31-31]() |
| `exports/` | Final serialized projection outputs (`results.sarif`, `findings.csv`, `findings.json`, `threatmodel.md`). | [plugins/codex-security/scripts/finalize_scan_contract.py:89-95]() |

Sources: [plugins/codex-security/scripts/finalize_scan_contract.py:89-95](), [plugins/codex-security/mcp-app/src/artifact-storage.ts:157-161]()

---

## 2. Artifact Storage Conventions and Isolation

Artifact management across the TypeScript MCP application and Python script runners relies on strict boundary enforcement, preventing directory traversal and restricting access to sensitive state [plugins/codex-security/mcp-app/src/artifact-io.ts:105-110]().

### Storage Modes and Security Boundaries
* **Persistent vs. Temporary Storage**: Standalone phase documents and scans can operate in `temporary` or `persistent` modes. Temporary storage generates isolated temporary directories [plugins/codex-security/mcp-app/src/artifact-storage.ts:103-116]() under strict file ownership (`geteuid` validation checks) [plugins/codex-security/mcp-app/src/artifact-storage.ts:121-126](). Persistent storage requires output directories to reside strictly outside the target repository to prevent source tree pollution [plugins/codex-security/mcp-app/src/artifact-storage.ts:68-76]().
* **POSIX & Windows IO Safety**: Writing artifacts relies on descriptor-relative I/O and strict atomic replacement mechanisms to guard against symlink and TOCTOU races [plugins/codex-security/scripts/finalize_scan_contract.py:36-39](). On Windows platforms, filesystem aliases (`NUL`, `COM1`, trailing dots/spaces) are actively scrubbed and rejected [plugins/codex-security/tests/test_windows_scan_local_files.py:30-42]().
* **Permission Enforcement**: Newly created artifact directories enforce `0o700` permissions (owner-only access) [plugins/codex-security/mcp-app/src/artifact-io.ts:205-205]().

**Data Flow: Artifact Storage & Path Validation**
```mermaid
graph TD
    subgraph "Natural Language Space (Model / User Request)"
        A["RequestSaveArtifact"]
        B["SpecifyArtifactPath"]
    end

    subgraph "Code Entity Space (Artifact Subsystem)"
        direction TB
        C["saveCodexSecurityArtifact"]
        D["supplementalPath"]
        E["components"]
        F["artifactSourcePath"]
        G["filesystem_io"]
    end

    A -->|Input Payload| C
    B -->|Relative Path| C
    C -->|Validate Schema| D
    D -->|Split & Sanitize| E
    E -->|Enforce Portable Relative| F
    F -->|Realpath & Root Check| G

    style C stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```
Sources: [plugins/codex-security/mcp-app/src/artifact-storage.ts:130-173](), [plugins/codex-security/mcp-app/src/artifact-io.ts:82-112]()

---

## 3. Artifact Schemas and Semantic Contracts

A completed scan is sealed into a **Semantic Bundle** governed by strict JSON schemas [sdk/typescript/src/contract.ts:84-117](). The sealing process validates document consistency, computes cryptographic hashes, and freezes the bundle against subsequent modification [plugins/codex-security/scripts/finalize_scan_contract.py:2-3]().

### Core Canonical Documents
1. **`scan-manifest.json`**: Contains execution metadata, target identification hashes, producer details (`codex-security-plugin`), and an artifact inventory ledger with SHA-256 integrity hashes [plugins/codex-security/tests/test_finalize_scan_contract.py:150-165]().
2. **`findings.json`**: Structured array of findings carrying strict schema validation [sdk/typescript/src/contract.ts:8-10](), complete with rule IDs, taxonomies (CWE categories), severity ratings, confidence metrics, and code evidence fragments [plugins/codex-security/tests/test_report_projection.py:28-41]().
3. **`coverage.json`**: Details repository traversal strategies, included/excluded paths, and surfacemap coverage statistics [plugins/codex-security/tests/test_report_projection.py:42-50]().

**Natural Language Space to Code Entity Space: Scan Sealing Contract**
```mermaid
graph TD
    subgraph "Natural Language Space (Security Audit)"
        NL1["DescribeVulnerabilityFinding"]
        NL2["DefineReviewScope"]
    end

    subgraph "Code Entity Space (Contract Engine)"
        direction TB
        CE1["findings.json"]
        CE2["coverage.json"]
        CE3["scan-manifest.json"]
        CE4["finalize_scan_contract.py"]
        CE5["loadContract()"]
    end

    NL1 -->|Draft Findings| CE1
    NL2 -->|Scope Settings| CE2
    CE1 -->|Input Validation| CE4
    CE2 -->|Input Validation| CE4
    CE4 -->|Cryptographic Seal| CE3
    CE3 -->|Parsed & Verified| CE5

    style CE4 stroke-dasharray: 5 5
    style CE5 stroke-dasharray: 5 5
```
Sources: [plugins/codex-security/scripts/finalize_scan_contract.py:2-3](), [sdk/typescript/src/contract.ts:84-117](), [plugins/codex-security/tests/test_report_projection.py:16-51]()

---

## 4. Reference Documents and Policies

The Codex Security plugin embeds a dedicated set of canonical reference markdown documents inside its distribution layout. These documents instruct agent workflows and execution runtimes on expected formatting and operational invariants.

### Core Reference Files
* **`core-scan.md`**: Defines core scanning phases, execution handoffs, and baseline runtime expectations.
* **`scan-prologue.md`**: Guides session initialization, preflight validation steps, and initial repository discovery.
* **`final-report.md`**: Specifies how canonical documents (`scan-manifest.json`, `findings.json`) are projected into human-readable reports, outlining submission responsibilities for standard, diff, and deep scan workers [plugins/codex-security/references/final-report.md:1-16]().
* **`security-guidance.md`**: Outlines vulnerability taxonomies, secure remediation patterns, and classification rubrics.
* **`artifact-storage.md`**: Governs persistence rules, temporary file lifecycles, and storage boundary isolation.

Sources: [plugins/codex-security/references/final-report.md:1-58]()

---

## 5. Report and SARIF Projections

Post-scan finalization automatically generates standardized export projections [plugins/codex-security/scripts/finalize_scan_contract.py:89-94](). These exports transform structured semantic JSON documents into portable analysis formats.

### Projection Subsystems
* **Markdown Report Projection (`report_projection.py`)**: Converts manifest, findings, and coverage files into a readable Markdown report (`report.md`) [plugins/codex-security/scripts/report_projection.py:2-3](). It normalizes block syntax, sanitizes injected headings, escapes inline code contexts, and organizes findings by severity order (`critical`, `high`, `medium`, `low`, `informational`) [plugins/codex-security/scripts/report_projection.py:14-14, 71-83]().
* **SARIF Export (`results.sarif`)**: Projects vulnerabilities into the OASIS SARIF 2.1.0 specification [plugins/codex-security/scripts/finalize_scan_contract.py:45-45](). It maps internal severity categories (`critical`, `high`, `medium`, `low`, `informational`) to SARIF levels (`error`, `warning`, `note`) [plugins/codex-security/scripts/finalize_scan_contract.py:62-68]() and security scores [plugins/codex-security/scripts/finalize_scan_contract.py:69-75](), calculating partial fingerprints for stable tracking across revisions [plugins/codex-security/tests/test_finalize_scan_contract.py:116-120]().
* **Threat Model Projection**: Extracts threat models and provenance details from scan manifests to generate structured threat profiles (`exports/threatmodel.md`) [plugins/codex-security/scripts/finalize_scan_contract.py:95-187]().

Sources: [plugins/codex-security/scripts/report_projection.py:2-46](), [plugins/codex-security/scripts/finalize_scan_contract.py:45-75]()

---

# Page: Native Rust Module

# Native Rust Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/actions/native-cache-key/action.yml](.github/actions/native-cache-key/action.yml)
- [.github/actions/native-cache-key/key.sh](.github/actions/native-cache-key/key.sh)
- [.github/workflows/native-artifacts.yml](.github/workflows/native-artifacts.yml)
- [.github/workflows/native-musl.yml](.github/workflows/native-musl.yml)
- [.github/workflows/native-unix.yml](.github/workflows/native-unix.yml)
- [.github/workflows/native-windows.yml](.github/workflows/native-windows.yml)
- [plugins/codex-security/native/Cargo.lock](plugins/codex-security/native/Cargo.lock)
- [plugins/codex-security/native/Cargo.toml](plugins/codex-security/native/Cargo.toml)
- [plugins/codex-security/native/README.md](plugins/codex-security/native/README.md)
- [plugins/codex-security/native/binding.mts](plugins/codex-security/native/binding.mts)
- [plugins/codex-security/native/build.mts](plugins/codex-security/native/build.mts)
- [plugins/codex-security/native/check.mts](plugins/codex-security/native/check.mts)
- [plugins/codex-security/native/notices.mts](plugins/codex-security/native/notices.mts)
- [plugins/codex-security/native/proof-process-windows.mts](plugins/codex-security/native/proof-process-windows.mts)
- [plugins/codex-security/native/proof-windows-wide.mts](plugins/codex-security/native/proof-windows-wide.mts)
- [plugins/codex-security/native/proof-windows.mts](plugins/codex-security/native/proof-windows.mts)
- [plugins/codex-security/native/proof.mts](plugins/codex-security/native/proof.mts)
- [plugins/codex-security/native/src/lib.rs](plugins/codex-security/native/src/lib.rs)
- [plugins/codex-security/native/src/unix.rs](plugins/codex-security/native/src/unix.rs)
- [plugins/codex-security/native/src/windows.rs](plugins/codex-security/native/src/windows.rs)
- [plugins/codex-security/native/windows-binding.mts](plugins/codex-security/native/windows-binding.mts)
- [plugins/codex-security/native/windows-files.mts](plugins/codex-security/native/windows-files.mts)
- [plugins/codex-security/native/windows-files.test.mts](plugins/codex-security/native/windows-files.test.mts)
- [plugins/codex-security/native/windows-process.mts](plugins/codex-security/native/windows-process.mts)
- [sdk/typescript/tests-ts/container-release-workflow.test.ts](sdk/typescript/tests-ts/container-release-workflow.test.ts)
- [sdk/typescript/tests-ts/native-artifact-cache.test.ts](sdk/typescript/tests-ts/native-artifact-cache.test.ts)

</details>



The native module in `plugins/codex-security/native` provides operating system primitives and performance-critical operations that Node.js does not expose natively [plugins/codex-security/native/README.md:1-3](). It implements raw user account resolution on Unix [plugins/codex-security/native/README.md:3](), raw environment variable reading preserving non-UTF8 binary data, Windows safe path and handle traversal [plugins/codex-security/native/README.md:3](), and sealed scan read root validations. Built using `napi-rs` [plugins/codex-security/native/Cargo.toml:13-14](), the crate compiles to dynamic libraries (`cdylib`) [plugins/codex-security/native/Cargo.toml:9-10]` loaded via TypeScript binding wrappers.

---

## 1. Rust Crate Architecture and OS Primitives

The Rust crate `codex-security-native` is configured via `plugins/codex-security/native/Cargo.toml` [plugins/codex-security/native/Cargo.toml:2]() with edition `2021` [plugins/codex-security/native/Cargo.toml:4]() and Rust version `1.97` [plugins/codex-security/native/Cargo.toml:5](). It depends on `napi` (`=3.16.1`) and `napi-derive` (`=3.7.0`) for Node-API 8 bindings [plugins/codex-security/native/Cargo.toml:13-14](). 

Platform-specific dependencies include `libc` (`=0.2.191`) for Unix account lookups [plugins/codex-security/native/Cargo.toml:16-17]() and `windows-sys` (`=0.61.2`) for Windows file systems, job objects, and security APIs [plugins/codex-security/native/Cargo.toml:19-20]().

The codebase is split into:
- `lib.rs`: Entrypoint exporting NAPI module initializers.
- `unix.rs`: Unix-specific implementations for raw user accounts and environment variables.
- `windows.rs`: Windows-specific implementations (`WindowsHandle`, path normalization, wide character validation, and directory enumeration) [plugins/codex-security/native/src/windows.rs:1-112]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["lib.rs"] --> B["unix.rs"]
    A --> C["windows.rs"]
    B --> D["libc::getpwuid_r"]
    C --> E["windows_sys::Win32::Storage::FileSystem"]
    C --> F["windows_sys::Win32::Security"]
    end
    subnl ["Natural Language Space"]
    N1["Crate Entrypoint"] --> N2["Unix Account & Env Lookups"]
    N1 --> N3["Windows Handle & Path Primitives"]
    end
    style A stroke:#000
    style B stroke:#000
    style C stroke:#000
    style D stroke:#000
    style E stroke:#000
    style F stroke:#000
```
*Figure 1: Natural Language to Code Mapping for Rust Native Crate Structure.*

Sources: `[plugins/codex-security/native/Cargo.toml:1-28](), [plugins/codex-security/native/src/windows.rs:1-30]()`

---

## 2. TypeScript Binding Wrappers and OS Safety

The native node addon communicates with TypeScript through wrapper modules such as `binding.mts` and `windows-binding.mts` [plugins/codex-security/native/README.md:33,60]().

### Unix Bindings
- `userHome`: Looks up raw username bytes directly through the operating system via `libc`, returning raw home-directory byte buffers or missing results without invoking Git [plugins/codex-security/native/README.md:33]().
- `unixEnvironment`: Reads named environment values as raw byte arrays, preserving the distinction between empty and unset values and avoiding Node's UTF-8 replacement behavior on undecodable bytes [plugins/codex-security/native/README.md:33]().

### Windows Bindings
- `WindowsHandle`: Owns a non-inheritable file handle through Rust's `File`; explicit `close()` and garbage collection release handles without entering Node's CRT descriptor table [plugins/codex-security/native/README.md:60]().
- `wide_path`: Validates UTF-16LE buffer inputs, rejects NUL code units, and adds null terminators for Win32 API interoperability [plugins/codex-security/native/src/windows.rs:67-80]().
- Sealed Scan Read Operations (`scan-read-binding.mts`): Opens ancestors with attribute-read/traversal access without delete sharing, enabling chunked reads and cancellation checks [plugins/codex-security/native/README.md:62]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    TS1["binding.mts"] --> Rust1["unix.rs"]
    TS2["windows-binding.mts"] --> Rust2["windows.rs"]
    Rust1 --> Libc["libc API"]
    Rust2 --> WinSys["windows_sys API"]
    end
    subnl ["Natural Language Space"]
    NL1["Unix User & Env Bindings"] --> NL2["OS Native Account & Bytes lookup"]
    NL3["Windows Handle & Sealed Scan Bindings"] --> NL4["Safe Win32 File Descriptor Management"]
    end
    style TS1 stroke:#000
    style TS2 stroke:#000
    style Rust1 stroke:#000
    style Rust2 stroke:#000
    style Libc stroke:#000
    style WinSys stroke:#000
```
*Figure 2: Binding Wrappers and Platform Execution Flow.*

Sources: `[plugins/codex-security/native/README.md:33-62](), [plugins/codex-security/native/src/windows.rs:67-93]()`

---

## 3. Build, Check, and License Notices Generation

Compilation and artifact validation are driven by helper scripts in `plugins/codex-security/native/`:
- `build.mts`: Compiles the Rust crate via `napi` build tools for the active host architecture.
- `check.mts`: Enforces symbol version constraints (e.g., ensuring GNU Linux artifacts import no glibc version newer than `2.28`, macOS artifacts target `11.0` or earlier, and musl artifacts conform to expected ELF linkage) [plugins/codex-security/native/README.md:46-52]().
- `notices.mts`: Executes `cargo metadata --locked` to extract locked registry crate dependencies, collates license files, incorporates pinned standard library notices (`COPYRIGHT-library.html`, `Apache-2.0.txt`, etc.), and writes the bundle to `dist/THIRD_PARTY_NOTICES.txt` [plugins/codex-security/native/notices.mts:1-89]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    Script1["notices.mts"] --> CargoMeta["cargo metadata"]
    Script1 --> OutputNotice["dist/THIRD_PARTY_NOTICES.txt"]
    Script2["check.mts"] --> ELFCheck["glibc/musl/macOS Symbol Checks"]
    Script3["build.mts"] --> NapiBuild["napi build.mjs"]
    end
    subnl ["Natural Language Space"]
    NL1["Notices Generation"] --> NL2["Third-Party License Collation"]
    NL3["Artifact Verification"] --> NL4["Platform Compatibility & Symbol Floor Validation"]
    end
    style Script1 stroke:#000
    style Script2 stroke:#000
    style Script3 stroke:#000
    style CargoMeta stroke:#000
    style OutputNotice stroke:#000
    style ELFCheck stroke:#000
    style NapiBuild stroke:#000
```
*Sources: [plugins/codex-security/native/notices.mts:1-89](), [plugins/codex-security/native/README.md:46-56]()*

---

## 4. Prebuilt Artifact Caching and CI Workflows

Native binaries are built across multi-platform matrices and coordinated through GitHub Actions defined in `.github/workflows/native-artifacts.yml` [:.github/workflows/native-artifacts.yml:1-131](), `.github/workflows/native-unix.yml` [:.github/workflows/native-unix.yml:1-178](), `.github/workflows/native-windows.yml` [:.github/workflows/native-windows.yml:1-116](), and `.github/workflows/native-musl.yml` [:.github/workflows/native-musl.yml:1-113]().

### Caching Strategy & Key Computation
- `native-cache-key`: Computes cache keys using git hashes of committed native source files (`plugins/codex-security/native/src/lib.rs`, helper scripts, proof files) [sdk/typescript/tests-ts/native-artifact-cache.test.ts:17-43]().
- Reuses verified weekly payloads via `actions/cache/restore` when all inputs match [:.github/workflows/native-artifacts.yml:58-65]() and saves fresh payloads on pushes to `main` [:.github/workflows/native-artifacts.yml:121-130]().
- Platform matrices build `linux-x64-gnu`, `linux-arm64-gnu`, `darwin-x64`, `darwin-arm64`, `win32-x64`, `win32-arm64`, and musl variants [:.github/workflows/native-unix.yml:37-59](), [:.github/workflows/native-windows.yml:21-30](), [:.github/workflows/native-musl.yml:19-32](), uniting them into a universal package under the `bundle` job [:.github/workflows/native-artifacts.yml:94-120]().

Sources: `[sdk/typescript/tests-ts/native-artifact-cache.test.ts:17-164](), [.github/workflows/native-artifacts.yml:1-130]()`

---

# Page: MCP App and Deep Scan Engine

# MCP App and Deep Scan Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/.codex-plugin/plugin.json](plugins/codex-security/.codex-plugin/plugin.json)
- [plugins/codex-security/mcp-app/server.ts](plugins/codex-security/mcp-app/server.ts)
- [plugins/codex-security/mcp-app/src/executable-path.ts](plugins/codex-security/mcp-app/src/executable-path.ts)
- [plugins/codex-security/mcp-app/src/python_command.ts](plugins/codex-security/mcp-app/src/python_command.ts)
- [plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts](plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts)
- [plugins/codex-security/mcp-app/src/server/handoff-tools.ts](plugins/codex-security/mcp-app/src/server/handoff-tools.ts)
- [plugins/codex-security/mcp-app/src/server/tool-annotations.ts](plugins/codex-security/mcp-app/src/server/tool-annotations.ts)
- [plugins/codex-security/mcp-app/src/workbench-client.ts](plugins/codex-security/mcp-app/src/workbench-client.ts)
- [plugins/codex-security/mcp-app/tests/test_artifact_storage.ts](plugins/codex-security/mcp-app/tests/test_artifact_storage.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_stdio_lifecycle.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_stdio_lifecycle.ts)
- [plugins/codex-security/mcp-app/tests/test_mcp_app_smoke.ts](plugins/codex-security/mcp-app/tests/test_mcp_app_smoke.ts)
- [plugins/codex-security/mcp-app/tests/test_python_command.ts](plugins/codex-security/mcp-app/tests/test_python_command.ts)
- [plugins/codex-security/mcp-app/tests/test_start_scan_errors.ts](plugins/codex-security/mcp-app/tests/test_start_scan_errors.ts)
- [plugins/codex-security/references/artifact-storage.md](plugins/codex-security/references/artifact-storage.md)
- [plugins/codex-security/skills/deep-security-scan/SKILL.md](plugins/codex-security/skills/deep-security-scan/SKILL.md)
- [plugins/codex-security/skills/deep-security-scan/agents/openai.yaml](plugins/codex-security/skills/deep-security-scan/agents/openai.yaml)
- [plugins/codex-security/skills/security-diff-scan/agents/openai.yaml](plugins/codex-security/skills/security-diff-scan/agents/openai.yaml)
- [plugins/codex-security/skills/security-scan/agents/openai.yaml](plugins/codex-security/skills/security-scan/agents/openai.yaml)
- [plugins/codex-security/skills/track-findings/agents/openai.yaml](plugins/codex-security/skills/track-findings/agents/openai.yaml)
- [sdk/typescript/src/executable-path.ts](sdk/typescript/src/executable-path.ts)

</details>



## Purpose and Scope

The `plugins/codex-security/mcp-app` directory contains the Model Context Protocol (MCP) server implementation, artifact tools, the workbench client bridge, and the deep scan orchestration engine. This app exposes standardized JSON-RPC tools and resources that allow LLM agents and IDE hosts to control security scans, manage worker coordination, and exchange structured artifacts [plugins/codex-security/mcp-app/server.ts:1-47]().

This is a parent page providing a high-level overview. For detailed technical specifications, refer to the child pages linked throughout.

## Architecture and Big Picture

The MCP application bridges natural language instructions from an LLM agent with internal Python workbench helpers and TypeScript execution primitives. The server initializes tool and resource registrations over `stdio`, routing operations through the workbench client interface [plugins/codex-security/mcp-app/src/workbench-client.ts:23-54]().

### Natural Language Space to Code Entity Space: MCP Tool Dispatch

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["User Request: Run Deep Security Scan"]
        LLM["LLM Agent"]
    end

    subgraph "MCP Integration Layer"
        Server["plugins/codex-security/mcp-app/server.ts: McpServer"]
        Tools["plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts: registerCompactArtifactTools"]
    end

    subgraph "Code Entity Space"
        Workbench["plugins/codex-security/mcp-app/src/workbench-client.ts: runWorkbench()"]
        Coordinator["plugins/codex-security/mcp-app/src/deep-scan/registry.ts: DeepScanCoordinator"]
    end

    NL --> LLM
    LLM -->|"call_tool('start_codex_security_deep_scan')"| Server
    Server --> Tools
    Tools --> Workbench
    Workbench --> Coordinator
```
Sources: [plugins/codex-security/mcp-app/server.ts:1-47](), [plugins/codex-security/mcp-app/src/workbench-client.ts:23-54](), [plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts:76-167]()

### Natural Language Space to Code Entity Space: Deep Scan Engine

```mermaid
graph TD
    subgraph "Natural Language Space"
        ScanReq["Exhaustive Multi-Pass Audit"]
    end

    subgraph "Orchestration Layer"
        Engine["plugins/codex-security/mcp-app/src/deep-scan/engine.ts: startDeepScanEngine"]
        Store["plugins/codex-security/mcp-app/src/deep-scan/store.ts: WorkbenchDeepScanStore"]
    end

    subgraph "Execution Layer"
        Sandbox["plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts: resolveDeepWorkerParentSandbox"]
        Registry["plugins/codex-security/mcp-app/src/deep-scan/registry.ts: DeepScanCoordinatorRegistry"]
    end

    ScanReq --> Engine
    Engine --> Store
    Engine --> Sandbox
    Sandbox --> Registry
```
Sources: [plugins/codex-security/mcp-app/server.ts:29-41](), [plugins/codex-security/mcp-app/src/deep-scan/registry.ts:1-35]()

---

## 6.1 MCP Server, Tools, and Launchers

The MCP server implementation (`server.ts`) registers tools, resources, and stdio communication handlers. It integrates compact artifact management tools, handoff verification tools, and workbench process bridging. Launch scripts like `launch_codex_security_mcp` establish execution environments and wire dependencies.

For details, see [MCP Server, Tools, and Launchers](#6.1).

Sources: [plugins/codex-security/mcp-app/server.ts:1-47](), [plugins/codex-security/mcp-app/src/server/handoff-tools.ts:42-102]()

---

## 6.2 Deep Scan Coordinator and Workers

The deep scan engine (`deep-scan/`) coordinates iterative standard security scans. It manages worker execution loops, iteration stop conditions, registries, templates, and same-fix detection while handling errors and maintaining scan stores.

For details, see [Deep Scan Coordinator and Workers](#6.2).

Sources: [plugins/codex-security/mcp-app/server.ts:28-45](), [plugins/codex-security/skills/deep-security-scan/SKILL.md:1-14]()

---

## 6.3 Worker Execution and Sandboxing

Worker execution relies on `CodexSdkWorkerExecutor` and permission preflight checks. Deep workers operate under strict read-only permission profiles, verifying parent sandboxes and interacting with the `cs_artifacts` server.

For details, see [Worker Execution and Sandboxing](#6.3).

Sources: [plugins/codex-security/mcp-app/server.ts:34-40]()

---

## 6.4 Artifact Drafts and Validation

Artifact management governs draft recovery, validation of deep-scan artifacts, coverage publication, and schema loading. It enforces strict contract rules and finite-write guarantees for scan outputs.

For details, see [Artifact Drafts and Validation](#6.4).

Sources: [plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts:38-45]()

---

# Page: MCP Server, Tools, and Launchers

# MCP Server, Tools, and Launchers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [plugins/codex-security/.codex-plugin/plugin.json](plugins/codex-security/.codex-plugin/plugin.json)
- [plugins/codex-security/mcp-app/server.ts](plugins/codex-security/mcp-app/server.ts)
- [plugins/codex-security/mcp-app/src/executable-path.ts](plugins/codex-security/mcp-app/src/executable-path.ts)
- [plugins/codex-security/mcp-app/src/helpers/helper-files.ts](plugins/codex-security/mcp-app/src/helpers/helper-files.ts)
- [plugins/codex-security/mcp-app/src/python_command.ts](plugins/codex-security/mcp-app/src/python_command.ts)
- [plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts](plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts)
- [plugins/codex-security/mcp-app/src/server/handoff-tools.ts](plugins/codex-security/mcp-app/src/server/handoff-tools.ts)
- [plugins/codex-security/mcp-app/src/server/tool-annotations.ts](plugins/codex-security/mcp-app/src/server/tool-annotations.ts)
- [plugins/codex-security/mcp-app/src/workbench-client.ts](plugins/codex-security/mcp-app/src/workbench-client.ts)
- [plugins/codex-security/mcp-app/tests/deep_scan_executable_cases.ts](plugins/codex-security/mcp-app/tests/deep_scan_executable_cases.ts)
- [plugins/codex-security/mcp-app/tests/deep_scan_executor_fixture.ts](plugins/codex-security/mcp-app/tests/deep_scan_executor_fixture.ts)
- [plugins/codex-security/mcp-app/tests/support/deep-scan-executor-module.ts](plugins/codex-security/mcp-app/tests/support/deep-scan-executor-module.ts)
- [plugins/codex-security/mcp-app/tests/test_artifact_storage.ts](plugins/codex-security/mcp-app/tests/test_artifact_storage.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_stdio_lifecycle.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_stdio_lifecycle.ts)
- [plugins/codex-security/mcp-app/tests/test_helper_files.ts](plugins/codex-security/mcp-app/tests/test_helper_files.ts)
- [plugins/codex-security/mcp-app/tests/test_mcp_app_smoke.ts](plugins/codex-security/mcp-app/tests/test_mcp_app_smoke.ts)
- [plugins/codex-security/mcp-app/tests/test_node_launcher.ts](plugins/codex-security/mcp-app/tests/test_node_launcher.ts)
- [plugins/codex-security/mcp-app/tests/test_python_command.ts](plugins/codex-security/mcp-app/tests/test_python_command.ts)
- [plugins/codex-security/mcp-app/tests/test_start_scan_errors.ts](plugins/codex-security/mcp-app/tests/test_start_scan_errors.ts)
- [plugins/codex-security/mcp-app/tests/windows_executable_cancellation_cases.ts](plugins/codex-security/mcp-app/tests/windows_executable_cancellation_cases.ts)
- [plugins/codex-security/mcp-app/tests/windows_executable_first_launch_cases.ts](plugins/codex-security/mcp-app/tests/windows_executable_first_launch_cases.ts)
- [plugins/codex-security/references/artifact-storage.md](plugins/codex-security/references/artifact-storage.md)
- [plugins/codex-security/scripts/dispatch_inventory_tool](plugins/codex-security/scripts/dispatch_inventory_tool)
- [plugins/codex-security/scripts/launch_codex_security_mcp](plugins/codex-security/scripts/launch_codex_security_mcp)
- [plugins/codex-security/scripts/launch_codex_security_mcp.cmd](plugins/codex-security/scripts/launch_codex_security_mcp.cmd)
- [plugins/codex-security/skills/deep-security-scan/SKILL.md](plugins/codex-security/skills/deep-security-scan/SKILL.md)
- [plugins/codex-security/skills/deep-security-scan/agents/openai.yaml](plugins/codex-security/skills/deep-security-scan/agents/openai.yaml)
- [plugins/codex-security/skills/security-diff-scan/agents/openai.yaml](plugins/codex-security/skills/security-diff-scan/agents/openai.yaml)
- [plugins/codex-security/skills/security-scan/agents/openai.yaml](plugins/codex-security/skills/security-scan/agents/openai.yaml)
- [plugins/codex-security/skills/track-findings/agents/openai.yaml](plugins/codex-security/skills/track-findings/agents/openai.yaml)
- [sdk/typescript/src/executable-path.ts](sdk/typescript/src/executable-path.ts)
- [sdk/typescript/tests-ts/mcp-launcher.test.ts](sdk/typescript/tests-ts/mcp-launcher.test.ts)

</details>



The purpose and scope of this page is to detail the Model Context Protocol (MCP) server layer (`plugins/codex-security/mcp-app/server.ts` [plugins/codex-security/mcp-app/server.ts:1-192]()), its tool and resource registrations, compact artifact handlers (`plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts` [plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts:1-120]()), scan handoff mechanisms, tool annotations, stdio transport implementations, project MCP configuration (`.mcp.json`), workbench-process bridging (`plugins/codex-security/mcp-app/src/workbench-client.ts` [plugins/codex-security/mcp-app/src/workbench-client.ts:1-46]()), and the native shell launcher scripts (`plugins/codex-security/scripts/launch_codex_security_mcp` [plugins/codex-security/scripts/launch_codex_security_mcp:1-141]()).

---

## 1. MCP Server Initialization and Stdio Transport

The Codex Security MCP server initializes using the `@modelcontextprotocol/sdk` package [plugins/codex-security/mcp-app/server.ts:15-16](). It instantiates an `McpServer` instance and binds communication to a standard input/output transport layer (`CodexSecurityStdioTransport`) [plugins/codex-security/mcp-app/server.ts:5](). 

The server registers comprehensive Zod validation schemas [plugins/codex-security/mcp-app/server.ts:17-192]() for workspace parameters, differential targets (`diffTargetSchema`) [plugins/codex-security/mcp-app/server.ts:103-120](), Daybreak verified access snapshots [plugins/codex-security/mcp-app/server.ts:58-95](), and scan lifecycle commands.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Security Request"] --> B["Tool Invocation Message"]
    end

    subgraph "Code Entity Space"
        B --> C["McpServer (server.ts)"]
        C --> D["CodexSecurityStdioTransport (stdio-transport.js)"]
        D --> E["Zod Validation Schemas (server.ts)"]
        E --> F["Workbench Bridge (workbench-client.ts)"]
    end

    Sources: plugins/codex-security/mcp-app/server.ts:1-192, plugins/codex-security/mcp-app/src/workbench-client.ts:1-46
```

Sources: `plugins/codex-security/mcp-app/server.ts:1-192`, `plugins/codex-security/mcp-app/src/workbench-client.ts:1-46`

---

## 2. Tool Registrations, Compact Artifacts, and Handoffs

Tool execution is modularized across specialized registrations. Compact artifact tools (`plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts` [plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts:76-120]()) manage incremental changed-file review item inventories, candidate records, candidate validation entries, and attack paths without flooding context windows.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Review Diff Changes"] --> B["Prepare Review Items Tool"]
        C["Analyze Findings"] --> D["Record Validation Tool"]
    end

    subgraph "Code Entity Space"
        B --> E["registerCompactArtifactTools (compact-artifact-tools.ts)"]
        E --> F["prepare_codex_security_review_items"]
        D --> G["record_codex_security_candidate_validations"]
        F --> H["RunArtifactWorkbench"]
        G --> H
    end

    Sources: plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts:1-120
```

Scan handoff tools (`plugins/codex-security/mcp-app/src/server/handoff-tools.ts` [plugins/codex-security/mcp-app/src/server/handoff-tools.ts:1-35]()) manage claims and state recovery tokens across agent turns. Tool annotations (`plugins/codex-security/mcp-app/src/server/tool-annotations.ts` [plugins/codex-security/mcp-app/src/server/tool-annotations.ts:1-11]()) categorize reading versus writing behavior (`readingAnnotations`, `writingAnnotations` [plugins/codex-security/mcp-app/server.ts:6-9]()).

Sources: `plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts:1-120`, `plugins/codex-security/mcp-app/src/server/handoff-tools.ts:1-35`, `plugins/codex-security/mcp-app/src/server/tool-annotations.ts:1-15`

---

## 3. MCP Configuration and Runtime Launchers

The MCP application configuration file (`.mcp.json`) defines the `codex-security` server entry [plugins/codex-security/mcp-app/tests/test_mcp_app_smoke.ts:69-74]():
- **Command**: `./scripts/launch_codex_security_mcp` [plugins/codex-security/mcp-app/tests/test_mcp_app_smoke.ts:71-72]()
- **Arguments**: `["--stdio"]` [plugins/codex-security/mcp-app/tests/test_mcp_app_smoke.ts:74]()
- **Tool Timeout**: `349,200` seconds [plugins/codex-security/mcp-app/tests/test_mcp_app_smoke.ts:75]()
- **Environment Inheritance**: Passes provider keys (`OPENAI_API_KEY`, `AWS_*`, `GOOGLE_CLOUD_*`), proxy configurations, runtime paths, and certificate bundles [plugins/codex-security/mcp-app/tests/test_mcp_app_smoke.ts:77-135]().

The POSIX launcher script (`plugins/codex-security/scripts/launch_codex_security_mcp` [plugins/codex-security/scripts/launch_codex_security_mcp:1-141]()) probes candidate Node paths (including managed runtimes and `CODEX_MCP_NODE_PATH`), validating native SQLite and addon module compatibility (`can_load_native`) before executing `server.mjs` [plugins/codex-security/scripts/launch_codex_security_mcp:62-116]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Launch MCP Server Session"] --> B["Execute launch_codex_security_mcp"]
    end

    subgraph "Code Entity Space"
        B --> C["Probe Candidate Nodes (launch_codex_security_mcp)"]
        C --> D["can_load_native check (node:sqlite)"]
        D -->|Supported| E["Launch server.mjs via node"]
        D -->|Fallback| F["System Node Installation (/usr/bin/node)"]
        F --> E
    end

    Sources: plugins/codex-security/scripts/launch_codex_security_mcp:1-142, plugins/codex-security/mcp-app/tests/test_mcp_app_smoke.ts:69-137
```

Sources: `plugins/codex-security/scripts/launch_codex_security_mcp:1-142`, `plugins/codex-security/mcp-app/tests/test_mcp_app_smoke.ts:69-137`

---

## 4. Workbench-Process Bridging

The TypeScript MCP layer interacts with the Python persistence layer through `runWorkbench` in `plugins/codex-security/mcp-app/src/workbench-client.ts` [plugins/codex-security/mcp-app/src/workbench-client.ts:37-54](). 

`runWorkbench` resolves a usable Python interpreter via `resolvePythonCommand` [plugins/codex-security/mcp-app/src/python_command.ts:28-96]() and executes `workbench_db.py` [plugins/codex-security/mcp-app/src/workbench-client.ts:113-115]() with serialized JSON arguments piped through `stdin` [plugins/codex-security/mcp-app/src/workbench-client.ts:133-136](). Output is parsed as a JSON object [plugins/codex-security/mcp-app/src/workbench-client.ts:152-156]() representing workspace state, scan results, or triage updates. Timeouts are dynamically scaled based on command duration profiles [plugins/codex-security/mcp-app/src/workbench-client.ts:68-97]().

Sources: `plugins/codex-security/mcp-app/src/workbench-client.ts:1-162`, `plugins/codex-security/mcp-app/src/python_command.ts:28-96`

---

# Page: Deep Scan Coordinator and Workers

# Deep Scan Coordinator and Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/mcp-app/src/deep-scan/coordinator.ts](plugins/codex-security/mcp-app/src/deep-scan/coordinator.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/engine.ts](plugins/codex-security/mcp-app/src/deep-scan/engine.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/errors.ts](plugins/codex-security/mcp-app/src/deep-scan/errors.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/iteration.ts](plugins/codex-security/mcp-app/src/deep-scan/iteration.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/response.ts](plugins/codex-security/mcp-app/src/deep-scan/response.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/same-fix.ts](plugins/codex-security/mcp-app/src/deep-scan/same-fix.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/store.ts](plugins/codex-security/mcp-app/src/deep-scan/store.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/types.ts](plugins/codex-security/mcp-app/src/deep-scan/types.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/worker-runner.ts](plugins/codex-security/mcp-app/src/deep-scan/worker-runner.ts)
- [plugins/codex-security/mcp-app/tests/clock_workbench.py](plugins/codex-security/mcp-app/tests/clock_workbench.py)
- [plugins/codex-security/mcp-app/tests/deep_scan_coordinator_fixture.ts](plugins/codex-security/mcp-app/tests/deep_scan_coordinator_fixture.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_comparison_context.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_comparison_context.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_coordinator.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_coordinator.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_errors.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_errors.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_iterations.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_iterations.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_logging.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_logging.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_publication_integration.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_publication_integration.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_same_fix.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_same_fix.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_store.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_store.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_store_integration.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_store_integration.ts)
- [plugins/codex-security/tests/deep_deadline_crash.py](plugins/codex-security/tests/deep_deadline_crash.py)
- [plugins/codex-security/tests/test_deep_deadline_recovery_edges.py](plugins/codex-security/tests/test_deep_deadline_recovery_edges.py)
- [plugins/codex-security/tests/test_deep_scan_deadline_contracts.py](plugins/codex-security/tests/test_deep_scan_deadline_contracts.py)
- [plugins/codex-security/tests/test_deep_scan_deadline_recovery.py](plugins/codex-security/tests/test_deep_scan_deadline_recovery.py)
- [plugins/codex-security/tests/test_deep_scan_deadline_surface_links.py](plugins/codex-security/tests/test_deep_scan_deadline_surface_links.py)
- [plugins/codex-security/tests/test_deep_scan_publication_authority.py](plugins/codex-security/tests/test_deep_scan_publication_authority.py)
- [plugins/codex-security/tests/test_deep_scan_publication_replay.py](plugins/codex-security/tests/test_deep_scan_publication_replay.py)
- [plugins/codex-security/tests/test_deep_scan_stop_conditions.py](plugins/codex-security/tests/test_deep_scan_stop_conditions.py)
- [plugins/codex-security/tests/test_deep_security_scan_concurrency_guard.py](plugins/codex-security/tests/test_deep_security_scan_concurrency_guard.py)
- [plugins/codex-security/tests/test_runtime_settings.py](plugins/codex-security/tests/test_runtime_settings.py)
- [plugins/codex-security/tests/test_workbench_draft_publication.py](plugins/codex-security/tests/test_workbench_draft_publication.py)
- [plugins/codex-security/tests/test_workbench_recovery_outcome_validation.py](plugins/codex-security/tests/test_workbench_recovery_outcome_validation.py)

</details>



### Purpose and Scope
This page details the implementation of the Deep Scan orchestration engine in Codex Security (`plugins/codex-security/mcp-app/src/deep-scan/`), covering the `DeepScanCoordinator`, `DeepScanWorkerRunner`, `WorkbenchDeepScanStore`, iteration loops, deduplication (`same-fix.ts`), error classification, and state persistence. The deep scan subsystem runs independent Standard security scans across repository slices, merges findings, detects duplicates, and commits sealed scan contracts.

---

### 1. Coordinator and Engine Orchestration

The deep scan lifecycle is managed by `DeepScanCoordinator` (`[plugins/codex-security/mcp-app/src/deep-scan/coordinator.ts:105-186]()`), which coordinates execution states, heartbeats, and discovery deadlines. It is initialized via `startDeepScanEngine` (`[plugins/codex-security/mcp-app/src/deep-scan/engine.ts:18-99]()`), which bridges the SDK / MCP adapter with the underlying Python workbench and `CodexSdkWorkerExecutor`.

```mermaid
graph TD
    subgraph "Natural Language Space: Orchestration & Registration"
        Engine[""Start Deep Scan Engine""]
        Registry[""Coordinator Registry Lease""]
        Coord[""Deep Scan Coordinator Loop""]
    end

    subgraph "Code Entity Space: Implementation Classes"
        StartEngine[""startDeepScanEngine() (engine.ts)""]
        StartOrJoin[""startOrJoinDeepScanCoordinator() (registry.ts)""]
        CoordinatorClass[""DeepScanCoordinator (coordinator.ts)""]
        StoreClass[""WorkbenchDeepScanStore (store.ts)""]
    end

    Engine --> StartEngine
    StartEngine --> StartOrJoin
    StartOrJoin --> Registry
    Registry --> CoordinatorClass
    CoordinatorClass --> StoreClass
```
*Sources: [plugins/codex-security/mcp-app/src/deep-scan/coordinator.ts:105-186](), [plugins/codex-security/mcp-app/src/deep-scan/engine.ts:18-99]()*,

The coordinator starts background loops, schedules heartbeat intervals (`COORDINATOR_HEARTBEAT_INTERVAL_MS`), and enforces global discovery timeout windows (`DEFAULT_DISCOVERY_TIMEOUT_HOURS`) (`[plugins/codex-security/mcp-app/src/deep-scan/coordinator.ts:56-57]()`). If ownership changes or the generation becomes stale, `WorkbenchDeepScanStore` (`[plugins/codex-security/mcp-app/src/deep-scan/store.ts:117-210]()`) throws ownership or generation errors, terminating local execution safely.

*Sources: [plugins/codex-security/mcp-app/src/deep-scan/coordinator.ts:55-186](), [plugins/codex-security/mcp-app/src/deep-scan/store.ts:117-210](), [plugins/codex-security/mcp-app/src/deep-scan/engine.ts:18-99]()*

---

### 2. Persistence Layer and Store

State mutations, workspace initialization, and worker records are backed by the Python workbench via `WorkbenchDeepScanStore` (`[plugins/codex-security/mcp-app/src/deep-scan/store.ts:117-191]()`). 

The store serializes write operations through an ordered promise queue (`writeTail`) to avoid race conditions across concurrent asynchronous worker updates. It supports retryable persistence commands (`upsert-deep-scan-worker`, `record-deep-scan-iteration`, `finish-deep-scan`, `record-deep-scan-publication-failure`) (`[plugins/codex-security/mcp-app/src/deep-scan/store.ts:110-116]()`) with exponential backoff on transient errors.

*Sources: [plugins/codex-security/mcp-app/src/deep-scan/store.ts:1-191]()*,

---

### 3. Worker Execution and Runner

The `DeepScanWorkerRunner` (`[plugins/codex-security/mcp-app/src/deep-scan/worker-runner.ts:76-213]()`) controls prompt rendering, worker attempts, artifact validation, and retry logic for individual discovery runs.

```mermaid
graph TD
    subgraph "Natural Language Space: Worker Execution"
        Render[""Render Discovery Prompt""]
        RunWorker[""Execute Worker With Retries""]
        Validate[""Validate Discovery Artifacts""]
        StoreCommit[""Commit Worker State in SQLite""]
    end

    subgraph "Code Entity Space: Functions & Classes"
        PromptFn[""renderDiscoveryPrompt() (templates.ts)""]
        RunnerClass[""DeepScanWorkerRunner.runDiscoveryWorker() (worker-runner.ts)""]
        ValidateFn[""validateDiscoveryArtifacts() (artifact-validation.ts)""]
        StoreUpdate[""store.updateWorker() (store.ts)""]
    end

    Render --> PromptFn
    RunWorker --> RunnerClass
    Validate --> ValidateFn
    StoreCommit --> StoreUpdate
```
*Sources: [plugins/codex-security/mcp-app/src/deep-scan/worker-runner.ts:76-213]()*,

`runDiscoveryWorker` sets up worker-specific artifact directories (`artifacts/workersRoot/workerLabel/output`), reads any available false-positive feedback files, calls `renderDiscoveryPrompt`, queues the worker state via `store.updateWorker`, and executes the model turn (`[plugins/codex-security/mcp-app/src/deep-scan/worker-runner.ts:79-141]()`).

*Sources: [plugins/codex-security/mcp-app/src/deep-scan/worker-runner.ts:76-213](), [plugins/codex-security/mcp-app/src/deep-scan/types.ts:62-125]()*

---

### 4. Iterations, Stop Conditions, and Deduplication

Deep scans iterate through discovery rounds until saturation or stop conditions are hit:
* `stopAfterNoNew`: Halts when a set number of consecutive iterations yield no novel findings.
* `maxDiscoveryRuns`: Hard cap on total discovery attempts.
* `stopAfterConsecutiveErrors`: Terminates if worker execution fails repeatedly.

When duplicate findings or similar fixes are encountered, `confirmSources` (`[plugins/codex-security/mcp-app/src/deep-scan/same-fix.ts:124-178]()`) evaluates findings in context using structured model outputs (`sourceSchema`), grading pairs independently to confirm whether two reported vulnerabilities share an identical narrow fix or require distinct remediation paths.

*Sources: [plugins/codex-security/mcp-app/src/deep-scan/same-fix.ts:1-179]()*,

---

### 5. Error Taxonomy and Response Handling

Error handling distinguishes between transient failures, policy refusals, and terminal non-retryable issues:
* `DeepScanNonRetryableError`: Raised for permanent conditions such as safety policy blocks or exhausted usage limits (`[plugins/codex-security/mcp-app/src/deep-scan/errors.ts:21-26]()`).
* `codexWorkerTurnError`: Parses raw error strings, recognizing cybersecurity policy refusals (`CYBERSECURITY_POLICY_REFUSAL_MESSAGES`) and quota violations (`USAGE_LIMIT_MESSAGES`) to prevent infinite retry loops (`[plugins/codex-security/mcp-app/src/deep-scan/errors.ts:38-49]()`).
* `DeepScanOwnershipChangedError`: Indicates that another coordinator instance has acquired a newer generation lease for the scan (`[plugins/codex-security/mcp-app/src/deep-scan/errors.ts:52-60]()`).

*Sources: [plugins/codex-security/mcp-app/src/deep-scan/errors.ts:1-121](), [plugins/codex-security/mcp-app/src/deep-scan/store.ts:47-108]()*,

---

# Page: Worker Execution and Sandboxing

# Worker Execution and Sandboxing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/.mcp.json](plugins/codex-security/.mcp.json)
- [plugins/codex-security/mcp-app/src/deep-scan/executor.ts](plugins/codex-security/mcp-app/src/deep-scan/executor.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts](plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/permission-profile-preflight.ts](plugins/codex-security/mcp-app/src/deep-scan/permission-profile-preflight.ts)
- [plugins/codex-security/mcp-app/src/server/workbench-process.ts](plugins/codex-security/mcp-app/src/server/workbench-process.ts)
- [plugins/codex-security/mcp-app/tests/deep_scan_executable_cases.ts](plugins/codex-security/mcp-app/tests/deep_scan_executable_cases.ts)
- [plugins/codex-security/mcp-app/tests/deep_scan_executor_fixture.ts](plugins/codex-security/mcp-app/tests/deep_scan_executor_fixture.ts)
- [plugins/codex-security/mcp-app/tests/support/deep-scan-executor-module.ts](plugins/codex-security/mcp-app/tests/support/deep-scan-executor-module.ts)
- [plugins/codex-security/mcp-app/tests/support/fake-codex-source.ts](plugins/codex-security/mcp-app/tests/support/fake-codex-source.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_parent_sandbox.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_parent_sandbox.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_permission_profile_preflight.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_permission_profile_preflight.ts)
- [plugins/codex-security/mcp-app/tests/test_helper_files.ts](plugins/codex-security/mcp-app/tests/test_helper_files.ts)
- [plugins/codex-security/mcp-app/tests/test_workbench_state.ts](plugins/codex-security/mcp-app/tests/test_workbench_state.ts)
- [plugins/codex-security/mcp-app/tests/windows_executable_cancellation_cases.ts](plugins/codex-security/mcp-app/tests/windows_executable_cancellation_cases.ts)
- [plugins/codex-security/mcp-app/tests/windows_executable_first_launch_cases.ts](plugins/codex-security/mcp-app/tests/windows_executable_first_launch_cases.ts)
- [sdk/typescript/src/runtime.ts](sdk/typescript/src/runtime.ts)
- [sdk/typescript/tests-ts/api-runtime-storage.test.ts](sdk/typescript/tests-ts/api-runtime-storage.test.ts)
- [sdk/typescript/tests-ts/deep-scan-worker-shutdown.test.ts](sdk/typescript/tests-ts/deep-scan-worker-shutdown.test.ts)
- [sdk/typescript/tests-ts/runtime.test.ts](sdk/typescript/tests-ts/runtime.test.ts)

</details>



This page documents the technical architecture of worker execution, sandboxing enforcement, permission profile preflighting, and binary executable resolution for the deep scan engine in Codex Security. It covers the core implementation of `CodexSdkWorkerExecutor`, parent sandbox validation via `resolveDeepWorkerParentSandbox`, read-only worker permission profiles, runtime preflight checks, and the `cs_artifacts` server bridge.

---

## 1. `CodexSdkWorkerExecutor` Implementation and Execution Flow

The `CodexSdkWorkerExecutor` class serves as the primary implementation of the `CodexWorkerExecutor` interface, managing the lifecycle of deep scan worker turns using the underlying Codex SDK (`plugins/codex-security/mcp-app/src/deep-scan/executor.ts:101-113]`).

### Key Methods and Data Structures
* `run(request: CodexWorkerRequest)`: Executes a single worker turn, processing diagnostics, thread IDs, turn IDs, and token usage metrics [plugins/codex-security/mcp-app/src/deep-scan/executor.ts:115-119]().
* `compareFindings(...)`: Handles finding comparisons by invoking a specialized turn with structured output schemas [plugins/codex-security/mcp-app/src/deep-scan/executor.ts:121-137]().
* `getCodexExecutable(...)`: Manages the resolution, pinning, and concurrent safety of the binary executable used to spawn worker subprocesses [plugins/codex-security/mcp-app/src/deep-scan/executor.ts:139-180]().
* `runTurn(...)`: Coordinates artifact context preparation, permission profile bindings, and subprocess spawning [plugins/codex-security/mcp-app/src/deep-scan/executor.ts:182-215]().

```mermaid
graph TD
    A["CodexSdkWorkerExecutor"] --> B["run(request)"]
    A --> C["compareFindings(...)"]
    A --> D["getCodexExecutable(...)"]
    A --> E["runTurn(request)"]
    E --> F["verify parentSandbox"]
    E --> G["resolve workerPermissionProfile"]
    E --> H["Codex.runTurn()"]

    classDef default stroke:#000,fill:none;
```
*Title: CodexSdkWorkerExecutor Structural Flow*

Sources: [plugins/codex-security/mcp-app/src/deep-scan/executor.ts:101-215]()

---

## 2. Parent Sandbox Resolution (`resolveDeepWorkerParentSandbox`)

To guarantee strict isolation, deep scan workers never inherit parent write access or unverified permissions. The function `resolveDeepWorkerParentSandbox` extracts and validates parent sandbox metadata supplied by the host process [plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts:24-32]().

### Validation Logic
1. **Metadata Verification**: Ensures the request contains trusted capabilities under `CODEX_SANDBOX_STATE_META_CAPABILITY` [plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts:6-6], [plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts:174-199]().
2. **Managed Profile Check**: Asserts that the parent permission profile is explicitly of type `managed` with a restricted filesystem definition [plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts:35-47]().
3. **Denial and Grant Filtering**: Parses filesystem entries to accumulate absolute filesystem denies (`filesystemDenies` and `literalFilesystemDenies`) while explicitly rejecting unexpected glob grants or root write permissions [plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts:62-171]().

```mermaid
graph TD
    Z["resolveDeepWorkerParentSandbox(extra)"] --> Y["trustedSandboxState(extra)"]
    Y --> X["Validate profile.type === 'managed'"]
    X --> W["Parse filesystem.entries"]
    W --> V["Collect absolute filesystemDenies"]
    W --> U["Verify root read access"]
    U --> T["Return DeepWorkerParentSandbox"]

    classDef default stroke:#000,fill:none;
```
*Title: Parent Sandbox Resolution Flow*

Sources: [plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts:24-172]()

---

## 3. Read-Only Permission Profile and Preflight

Deep workers operate under a tightly restricted read-only profile identified by the stable constant `DEEP_SCAN_WORKER_PERMISSION_PROFILE_ID` (`codex_security_deep_scan_worker`) [plugins/codex-security/mcp-app/src/deep-scan/permission-profile-preflight.ts:14-15]().

### Permission-Profile Preflight
Before spawning a worker, the runtime invokes `preflightDeepScanWorkerPermissionProfile` and `readDeepScanRuntimeConfig` to query the native app-server layer [plugins/codex-security/mcp-app/src/deep-scan/permission-profile-preflight.ts:63-71]() via JSON-RPC. 

| RPC Method / Check | Role in Preflight |
| :--- | :--- |
| `config/read` | Inspects effective configuration layers and plugin MCP registrations [plugins/codex-security/mcp-app/src/deep-scan/permission-profile-preflight.ts:73-77]() |
| `plugin/read` | Verifies portable plugin summary installation and server enablement status [plugins/codex-security/mcp-app/src/deep-scan/permission-profile-preflight.ts:82-87]() |
| `permissionProfile/list` | Confirms that the `codex_security_deep_scan_worker` profile ID is recognized and permitted [plugins/codex-security/mcp-app/tests/test_deep_scan_permission_profile_preflight.ts:98-98]() |
| `thread/read` | Reads the exact parent turn program context when tracking subagent boundaries [plugins/codex-security/mcp-app/src/deep-scan/permission-profile-preflight.ts:148-153]() |

Sources: [plugins/codex-security/mcp-app/src/deep-scan/permission-profile-preflight.ts:14-173]()

---

## 4. Codex Executable Resolution and Pinning

Workers must execute against a verified, immutable binary instance. The `CodexSdkWorkerExecutor` pins the selected executable upon initialization through `bindCodexExecutable` [plugins/codex-security/mcp-app/src/deep-scan/executor.ts:139-180]().

### Resolution Strategy
* **Executable Discovery**: Resolves the path using `executablePathForSpawn` and configured environment overrides [plugins/codex-security/mcp-app/src/deep-scan/executor.ts:36-39]().
* **Integrity Snapshot**: Captures file stats, identity metadata (`BigIntStats`), and SHA-256 digests to protect against TOCTOU replacements or concurrent binary alterations during scan execution [plugins/codex-security/mcp-app/src/deep-scan/executor.ts:85-89]().

```mermaid
graph TD
    M["CodexSdkWorkerExecutor"] --> N["getCodexExecutable()"]
    N --> O["bindCodexExecutable()"]
    O --> P["executablePathForSpawn()"]
    O --> Q["Capture BigIntStats & Hash"]
    Q --> R["Return BoundCodexExecutable"]

    classDef default stroke:#000,fill:none;
```
*Title: Codex Executable Pinning Pipeline*

Sources: [plugins/codex-security/mcp-app/src/deep-scan/executor.ts:85-180]()

---

## 5. The `cs_artifacts` Server Integration

Inter-process communication and artifact synchronization rely on the Model Context Protocol (MCP) server configuration defined in `.mcp.json` [plugins/codex-security/.mcp.json:1-69]().

### Configuration and Environment Mapping
The `codex-security` server definition provisions execution options via `./scripts/launch_codex_security_mcp` [plugins/codex-security/.mcp.json:3-6]() and passes down essential workspace, credential, and proxy environment variables:
* **Storage and State**: `CODEX_HOME`, `CODEX_SECURITY_STATE_DIR`, `CODEX_SECURITY_SCAN_DIR` [plugins/codex-security/.mcp.json:8-54]()
* **Authentication Tokens**: `OPENAI_API_KEY`, `OPENROUTER_API_KEY`, `AWS_ACCESS_KEY_ID`, etc. [plugins/codex-security/.mcp.json:20-42]()
* **Artifact Boundaries**: `CODEX_SECURITY_INCLUDE_PATHS_FILE`, `CODEX_SECURITY_KNOWLEDGE_BASE` [plugins/codex-security/.mcp.json:46-47]()

Sources: [plugins/codex-security/.mcp.json:1-69]()

---

# Page: Artifact Drafts and Validation

# Artifact Drafts and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/mcp-app/artifact-writer-main.ts](plugins/codex-security/mcp-app/artifact-writer-main.ts)
- [plugins/codex-security/mcp-app/main.ts](plugins/codex-security/mcp-app/main.ts)
- [plugins/codex-security/mcp-app/src/artifact-context.ts](plugins/codex-security/mcp-app/src/artifact-context.ts)
- [plugins/codex-security/mcp-app/src/artifact-discovery.ts](plugins/codex-security/mcp-app/src/artifact-discovery.ts)
- [plugins/codex-security/mcp-app/src/artifact-inventory.ts](plugins/codex-security/mcp-app/src/artifact-inventory.ts)
- [plugins/codex-security/mcp-app/src/artifact-io.ts](plugins/codex-security/mcp-app/src/artifact-io.ts)
- [plugins/codex-security/mcp-app/src/artifact-scan-draft.ts](plugins/codex-security/mcp-app/src/artifact-scan-draft.ts)
- [plugins/codex-security/mcp-app/src/artifact-schema-loader.ts](plugins/codex-security/mcp-app/src/artifact-schema-loader.ts)
- [plugins/codex-security/mcp-app/src/coverage-publication.ts](plugins/codex-security/mcp-app/src/coverage-publication.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/artifact-validation.ts](plugins/codex-security/mcp-app/src/deep-scan/artifact-validation.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/artifacts.ts](plugins/codex-security/mcp-app/src/deep-scan/artifacts.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/registry.ts](plugins/codex-security/mcp-app/src/deep-scan/registry.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/templates.ts](plugins/codex-security/mcp-app/src/deep-scan/templates.ts)
- [plugins/codex-security/mcp-app/src/helpers/generate-inventory.ts](plugins/codex-security/mcp-app/src/helpers/generate-inventory.ts)
- [plugins/codex-security/mcp-app/src/helpers/normalize-candidates.ts](plugins/codex-security/mcp-app/src/helpers/normalize-candidates.ts)
- [plugins/codex-security/mcp-app/src/record.ts](plugins/codex-security/mcp-app/src/record.ts)
- [plugins/codex-security/mcp-app/src/stdio-transport.ts](plugins/codex-security/mcp-app/src/stdio-transport.ts)
- [plugins/codex-security/mcp-app/tests/test_artifact_discovery.ts](plugins/codex-security/mcp-app/tests/test_artifact_discovery.ts)
- [plugins/codex-security/mcp-app/tests/test_artifact_inventory.ts](plugins/codex-security/mcp-app/tests/test_artifact_inventory.ts)
- [plugins/codex-security/mcp-app/tests/test_artifact_scan_draft.ts](plugins/codex-security/mcp-app/tests/test_artifact_scan_draft.ts)
- [plugins/codex-security/mcp-app/tests/test_artifact_scan_draft_recovery.ts](plugins/codex-security/mcp-app/tests/test_artifact_scan_draft_recovery.ts)
- [plugins/codex-security/mcp-app/tests/test_artifact_schema_loader.ts](plugins/codex-security/mcp-app/tests/test_artifact_schema_loader.ts)
- [plugins/codex-security/mcp-app/tests/test_candidate_inventory.ts](plugins/codex-security/mcp-app/tests/test_candidate_inventory.ts)
- [plugins/codex-security/mcp-app/tests/test_compact_artifact_server.ts](plugins/codex-security/mcp-app/tests/test_compact_artifact_server.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_artifact_validation.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_artifact_validation.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_host_shutdown.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_host_shutdown.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_scope.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_scope.ts)
- [plugins/codex-security/mcp-app/tests/test_normalize_candidates.ts](plugins/codex-security/mcp-app/tests/test_normalize_candidates.ts)
- [plugins/codex-security/mcp-app/tests/test_scan_draft_finite_writes.ts](plugins/codex-security/mcp-app/tests/test_scan_draft_finite_writes.ts)
- [plugins/codex-security/mcp-app/tests/test_stdio_transport.ts](plugins/codex-security/mcp-app/tests/test_stdio_transport.ts)
- [plugins/codex-security/mcp-app/tests/test_worker_report_publication.ts](plugins/codex-security/mcp-app/tests/test_worker_report_publication.ts)
- [sdk/typescript/tests-ts/candidate-normalizer.test.ts](sdk/typescript/tests-ts/candidate-normalizer.test.ts)

</details>



## Purpose and Scope

This page documents the artifact management subsystem of Codex Security, located primarily within `plugins/codex-security/mcp-app/src/`. This subsystem manages artifact input/output (IO), runtime context binding, dynamic Zod-to-JSON schema generation for Model Context Protocol (MCP) tools, artifact contracts, progressive scan draft recording, crash recovery, deep-scan artifact validation, and coverage publication. These mechanisms ensure that scan intermediates and terminal results remain atomic, schema-compliant, and resilient against interruptions.

---

## 1. Artifact IO, Context, and Schema Loading

The MCP app interacts with the filesystem through controlled helpers that enforce strict path boundaries and prevent escape attacks.

### Context Binding and Path Resolution
`ArtifactContext` defined in `plugins/codex-security/mcp-app/src/artifact-io.ts` provides host-owned state for any file read or write operation. Model tool inputs are never permitted to construct or override context roots directly. 
- `artifactSourcePath()` checks that any target path exists, is a regular file, and strictly resolves within the bound root directory (`[plugins/codex-security/mcp-app/src/artifact-io.ts:82-112]()`).
- `artifactDestination()` ensures parent directories are created with secure permissions (`0o700`) prior to writing (`[plugins/codex-security/mcp-app/src/artifact-io.ts:191-214]`).

### Tool Schema Projection
To bridge Zod validation schemas with MCP tool declarations, `projectArtifactToolSchema()` in `plugins/codex-security/mcp-app/src/artifact-schema-loader.ts` converts input-mode JSON schemas and sanitizes property constraints (`[plugins/codex-security/mcp-app/src/artifact-schema-loader.ts:6-12]()`). It rewrites unsupported Zod constructs (such as empty `not` guards) into valid `propertyNames` constraints without altering the underlying validation behavior (`[plugins/codex-security/mcp-app/src/artifact-schema-loader.ts:15-55]()`).

```mermaid
graph TD
    subgraph Natural Language Space
        A["Model Tool Input"] --> B["Schema Projection Layer"]
        B --> C["Strict Filesystem Boundary"]
    end
    subgraph Code Entity Space
        A -->|"Zod Type Validation"| D["projectArtifactToolSchema (artifact-schema-loader.ts:6)"]
        D --> E["artifactSourcePath (artifact-io.ts:82)"]
        E --> F["artifactDestination (artifact-io.ts:191)"]
    end
```
*Figure 1: Bridging model inputs to safe filesystem entities.*

**Sources:** `plugins/codex-security/mcp-app/src/artifact-io.ts:16-112`, `plugins/codex-security/mcp-app/src/artifact-schema-loader.ts:1-55`

---

## 2. Artifact Contracts and Schema Definitions

Artifact contracts establish the structural rules for manifests, findings, and coverage documents.

### Canonical Schemas and Draft Inputs
Schemas are bound from JSON definitions and adapted using Zod (`[plugins/codex-security/mcp-app/src/artifact-scan-draft.ts:28-48]()`). 
- `scanDraftInputSchema` validates compact tool inputs submitted by models during execution (`[plugins/codex-security/mcp-app/src/artifact-scan-draft.ts:34-36]()`).
- `canonicalScanDraftInputSchema` handles richer, file-authored payloads where scan IDs and structural extensions are host-owned or require full structural verification (`[plugins/codex-security/mcp-app/src/artifact-scan-draft.ts:68-126]()`).

**Sources:** `plugins/codex-security/mcp-app/src/artifact-scan-draft.ts:28-126`

---

## 3. Artifact Scan Draft and Recovery

Scan drafts permit incremental progress storage during long-running discovery and deep scan workflows.

### Checkpointing and Immutable Head Management
Workers save progress checkpoints under `checkpoints/` without overwriting the primary `result.json` until validation succeeds (`[plugins/codex-security/mcp-app/src/artifact-scan-draft.ts]()`). 
- The head checkpoint (`checkpoint-head.json`) points to the latest valid snapshot.
- Raw drafts and reconciled states remain immutable, ensuring that interrupted scans or retries can rejoin prompt-only checkpoints or recover candidate identities without losing validated findings (`[plugins/codex-security/mcp-app/tests/test_artifact_scan_draft.ts:158-192]()`).

```mermaid
graph TD
    subgraph Natural Language Space
        A["Incremental Discovery Progress"] --> B["Checkpoint Persistence"]
        B --> C["Crash Recovery & Resume"]
    end
    subgraph Code Entity Space
        A -->|"Record Draft"| D["recordCodexSecurityScanDraft (artifact-scan-draft.ts)"]
        D --> E["saveScanDraftCheckpoint (artifact-scan-draft.ts)"]
        E --> F["checkpoint-head.json"]
        F --> G["parsePersistedScanDraft (artifact-validation.ts)"]
    end
```
*Figure 2: Scan draft checkpointing and crash recovery flow.*

**Sources:** `plugins/codex-security/mcp-app/src/artifact-scan-draft.ts`, `plugins/codex-security/mcp-app/tests/test_artifact_scan_draft.ts:158-192`

---

## 4. Deep-Scan Artifact Validation

Deep scan orchestrators validate worker results prior to merging them into the aggregate scan ledger.

### Validation Functions
- `parseScanUnion()` asserts that an incoming aggregate or worker payload conforms to the required schema and marks incomplete runs as invalid (`[plugins/codex-security/mcp-app/src/deep-scan/artifact-validation.ts:52-58]()`).
- `validateDiscoveryArtifacts()` inspects worker output paths, checks recorded receipt ownership, and ensures deferred items or unresolved candidate closures do not violate scan rules (`[plugins/codex-security/mcp-app/src/deep-scan/artifact-validation.ts:61-140]()`).
- `scanCoverage()` projects and hashes worker-local candidate identifiers to prevent namespace collisions when combining multi-worker coverage data (`[plugins/codex-security/mcp-app/src/deep-scan/artifact-validation.ts:143-189]()`).

**Sources:** `plugins/codex-security/mcp-app/src/deep-scan/artifact-validation.ts:30-189`

---

## 5. Coverage Publication and Finite-Write Guarantees

Coverage documents track surface reviews, explicit exclusions, and deferred items.

### Coverage Publication and Validation
- `validateRetainedCoverage()` and `validateWorkerReport()` ensure coverage receipts match expected structures and reference valid artifact paths (`[plugins/codex-security/mcp-app/src/coverage-publication.ts]()`).
- `workerCoverageReceiptLocation()` resolves receipt file references relative to worker boundaries (`[plugins/codex-security/mcp-app/src/artifact-scan-draft.ts:116-120]()`).
- Finite-write guarantees are enforced by writing data atomically (via temporary files followed by atomic renames) and verifying that all numeric outputs comply with finite representation rules (`[plugins/codex-security/mcp-app/src/helpers/json.js]()`).

**Sources:** `plugins/codex-security/mcp-app/src/artifact-scan-draft.ts:116-120`, `plugins/codex-security/mcp-app/src/deep-scan/artifact-validation.ts:8-10`

---

# Page: Workbench: State Persistence and Scan History

# Workbench: State Persistence and Scan History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/scripts/workbench_cli.py](plugins/codex-security/scripts/workbench_cli.py)
- [plugins/codex-security/scripts/workbench_db.py](plugins/codex-security/scripts/workbench_db.py)
- [plugins/codex-security/scripts/workbench_native_indexes.py](plugins/codex-security/scripts/workbench_native_indexes.py)
- [plugins/codex-security/scripts/workbench_scan_history.py](plugins/codex-security/scripts/workbench_scan_history.py)
- [plugins/codex-security/scripts/workbench_target_state.py](plugins/codex-security/scripts/workbench_target_state.py)
- [plugins/codex-security/tests/test_workbench_native_index_queries.py](plugins/codex-security/tests/test_workbench_native_index_queries.py)
- [plugins/codex-security/tests/test_workbench_scan_history.py](plugins/codex-security/tests/test_workbench_scan_history.py)
- [plugins/codex-security/tests/test_workbench_scan_history_queries.py](plugins/codex-security/tests/test_workbench_scan_history_queries.py)
- [sdk/typescript/tests-ts/cli-scan-prompts.test.ts](sdk/typescript/tests-ts/cli-scan-prompts.test.ts)
- [sdk/typescript/tests-ts/cli-workbench.test.ts](sdk/typescript/tests-ts/cli-workbench.test.ts)
- [sdk/typescript/tests-ts/workbench-scan-history.test.ts](sdk/typescript/tests-ts/workbench-scan-history.test.ts)

</details>



The Workbench serves as the persistent state layer for Codex Security, utilizing a SQLite database (`workbench.sqlite3`) [plugins/codex-security/scripts/workbench_db.py:187-189]() to manage workspaces, scan runs, findings, triage records, and remediation tracking. By decoupling ephemeral scan execution from long-term repository history, the workbench supports finding deduplication, incremental scans, multi-repository campaigns, and persistent security workflows across sessions.

### System Architecture Overview

The workbench bridges **Natural Language Space** (user intent, titles, summaries, and triage notes) and **Code Entity Space** (files, line ranges, repository generations, and git revisions). It is implemented via Python scripts in `plugins/codex-security/scripts/` [plugins/codex-security/scripts/workbench_db.py:1-45]() invoked by the TypeScript SDK and CLI.

```mermaid
graph TD
    subgraph "Execution Space"
        A["finalize_scan_contract.py"] -- "Scan Contract" --> B["workbench_db.py"]
    end

    subgraph "Workbench (Code Entity Space)"
        B -- "SQL Mutations" --> C[("workbench.sqlite3")]
        D["workbench_native_indexes.py"] -- "Queries" --> C
        E["workbench_scan_history.py"] -- "Scans & Comparisons" --> C
    end

    C -- "History & State" --> A
```
Sources: [plugins/codex-security/scripts/workbench_db.py:1-55](), [plugins/codex-security/scripts/workbench_scan_history.py:1-44]()

---

## 7.1. Workbench Database, Schema, and Migrations

The database connection layer manages connection pooling, WAL mode, foreign key enforcement, and schema migrations. Lifecycle commands such as `create-workspace`, `start-scan`, `complete-scan`, and `fail-scan` control state transitions via `workbench_db.py` and `workbench_cli.py` [plugins/codex-security/scripts/workbench_cli.py:57-82]().

For detailed technical documentation on database connections, migrations, and lifecycle commands, see [Workbench Database, Schema, and Migrations](#7.1).

Sources: [plugins/codex-security/scripts/workbench_db.py:1-105](), [plugins/codex-security/scripts/workbench_cli.py:57-82]()

---

## 7.2. Indexes, Queries, and Scan History

To deliver high-performance terminal UI rendering and historical comparisons, the workbench provides specialized read-only query modules. `workbench_native_indexes.py` implements global finding indexes, repository lists, and staleness ranking [plugins/codex-security/scripts/workbench_native_indexes.py:1-34](). `workbench_scan_history.py` handles scan history listing, search casefolding, and scan comparison operations [plugins/codex-security/scripts/workbench_scan_history.py:1-68]().

For detailed technical documentation on indexes, queries, and scan history rendering, see [Indexes, Queries, and Scan History](#7.2).

Sources: [plugins/codex-security/scripts/workbench_native_indexes.py:1-34](), [plugins/codex-security/scripts/workbench_scan_history.py:1-68]()

---

## 7.3. Target State, Saved Results, and Usage Accounting

Target state tracking (`workbench_target.py` and `workbench_target_state.py`) maps worktree identities and repository generations to findings [plugins/codex-security/scripts/workbench_target_state.py:1-40](). Additionally, the workbench manages saved results, retained code coverage, deferred identities, usage accounting, and database snapshotting [plugins/codex-security/scripts/workbench_db.py:40-46]().

For detailed technical documentation on target identity, saved results, and usage accounting, see [Target State, Saved Results, and Usage Accounting](#7.3).

Sources: [plugins/codex-security/scripts/workbench_db.py:40-46](), [plugins/codex-security/scripts/workbench_target_state.py:1-40]()

---

# Page: Workbench Database, Schema, and Migrations

# Workbench Database, Schema, and Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/mcp-app/src/windows-path.ts](plugins/codex-security/mcp-app/src/windows-path.ts)
- [plugins/codex-security/mcp-app/src/workbench/database.ts](plugins/codex-security/mcp-app/src/workbench/database.ts)
- [plugins/codex-security/mcp-app/src/workbench/migrations.ts](plugins/codex-security/mcp-app/src/workbench/migrations.ts)
- [plugins/codex-security/mcp-app/tests/test_workbench_database.ts](plugins/codex-security/mcp-app/tests/test_workbench_database.ts)
- [plugins/codex-security/scripts/deep_scan_workbench.py](plugins/codex-security/scripts/deep_scan_workbench.py)
- [plugins/codex-security/scripts/workbench_cli.py](plugins/codex-security/scripts/workbench_cli.py)
- [plugins/codex-security/scripts/workbench_db.py](plugins/codex-security/scripts/workbench_db.py)
- [plugins/codex-security/scripts/workbench_native_indexes.py](plugins/codex-security/scripts/workbench_native_indexes.py)
- [plugins/codex-security/scripts/workbench_scan_history.py](plugins/codex-security/scripts/workbench_scan_history.py)
- [plugins/codex-security/scripts/workbench_schema.py](plugins/codex-security/scripts/workbench_schema.py)
- [plugins/codex-security/scripts/workbench_target_state.py](plugins/codex-security/scripts/workbench_target_state.py)
- [plugins/codex-security/shared/workbench-history-repairs.json](plugins/codex-security/shared/workbench-history-repairs.json)
- [plugins/codex-security/shared/workbench-migrations.json](plugins/codex-security/shared/workbench-migrations.json)
- [plugins/codex-security/tests/test_checkpoint_schema.py](plugins/codex-security/tests/test_checkpoint_schema.py)
- [plugins/codex-security/tests/test_workbench_db.py](plugins/codex-security/tests/test_workbench_db.py)
- [plugins/codex-security/tests/test_workbench_deep_scan.py](plugins/codex-security/tests/test_workbench_deep_scan.py)
- [plugins/codex-security/tests/test_workbench_native_index_queries.py](plugins/codex-security/tests/test_workbench_native_index_queries.py)
- [plugins/codex-security/tests/test_workbench_scan_history.py](plugins/codex-security/tests/test_workbench_scan_history.py)
- [plugins/codex-security/tests/test_workbench_scan_history_queries.py](plugins/codex-security/tests/test_workbench_scan_history_queries.py)
- [plugins/codex-security/tests/test_workbench_setup_and_migrations.py](plugins/codex-security/tests/test_workbench_setup_and_migrations.py)
- [sdk/typescript/src/saved-scan-bootstrap.ts](sdk/typescript/src/saved-scan-bootstrap.ts)
- [sdk/typescript/src/windows-path.ts](sdk/typescript/src/windows-path.ts)
- [sdk/typescript/tests-ts/cli-scan-prompts.test.ts](sdk/typescript/tests-ts/cli-scan-prompts.test.ts)
- [sdk/typescript/tests-ts/cli-workbench.test.ts](sdk/typescript/tests-ts/cli-workbench.test.ts)
- [sdk/typescript/tests-ts/saved-scan-bootstrap.test.ts](sdk/typescript/tests-ts/saved-scan-bootstrap.test.ts)
- [sdk/typescript/tests-ts/support/workbench-fixtures.ts](sdk/typescript/tests-ts/support/workbench-fixtures.ts)
- [sdk/typescript/tests-ts/workbench-scan-history.test.ts](sdk/typescript/tests-ts/workbench-scan-history.test.ts)

</details>



## Purpose and Scope
This page details the persistent state layer of Codex Security, implemented as a local SQLite database (`workbench.sqlite3`). It covers the connection architecture, WAL mode, foreign key constraints, cross-process locking mechanisms, schema definition via `workbench_schema.py`, historical migrations in `shared/workbench-migrations.json`, the TypeScript migrations mirror (`migrations.ts`), checkpoint management, and atomic scan lifecycle commands (`create-workspace`, `start-scan`, `complete-scan`, `fail-scan`).

---

## Database Architecture and Connection Management

The workbench database acts as the single source of truth for workspaces, scans, findings, triage states, and remediation records. The core connection and execution logic are implemented in `plugins/codex-security/scripts/workbench_db.py` [plugins/codex-security/scripts/workbench_db.py:1-4] and mirrored in TypeScript via `plugins/codex-security/mcp-app/src/workbench/database.ts` [plugins/codex-security/mcp-app/src/workbench/database.ts:1-30].

### WAL Mode, Foreign Keys, and Timeouts
To support concurrent readers and asynchronous workers (such as deep scan runners), the database connection enforces specific SQLite pragmas:
*   **Write-Ahead Logging (WAL)**: Enabled to allow concurrent read and write operations without blocking (`PRAGMA journal_mode = WAL`) [plugins/codex-security/mcp-app/src/workbench/database.ts:115]().
*   **Foreign Key Constraints**: Enforced to maintain referential integrity across related tables like `scans`, `workspaces`, and `finding_occurrences` (`PRAGMA foreign_keys = ON`) [plugins/codex-security/mcp-app/src/workbench/database.ts:115]().
*   **Busy Timeout**: Configured to prevent immediate `sqlite3.OperationalError` (database is locked) exceptions under contention (`PRAGMA busy_timeout = 5000`) [plugins/codex-security/mcp-app/src/workbench/database.ts:115]().

### Cross-Process Scan Completion Locking
When concurrent processes attempt to finalize or complete a scan (`complete-scan`), the workbench uses a file-based locking strategy via `scan_completion_lock` in `plugins/codex-security/scripts/workbench_db.py` [plugins/codex-security/scripts/workbench_db.py:192-213]():
*   **POSIX**: Leverages `fcntl.flock` with `LOCK_EX` for exclusive multi-process access [plugins/codex-security/scripts/workbench_db.py:220-222]().
*   **Windows**: Uses `msvcrt` file locking on an open file descriptor inside `state_dir() / "completion-locks"` [plugins/codex-security/scripts/workbench_db.py:223-229]().

**Database Connection and Locking Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Open Workbench Connection"]
        B["Finalize Scan Artifacts"]
    end

    subgraph "Code Entity Space (workbench_db.py)"
        A --> C["database_path()"]
        C --> D[("workbench.sqlite3")]
        D --> E["PRAGMA journal_mode = wal"]
        D --> F["PRAGMA foreign_keys = ON"]
        
        B --> G["scan_completion_lock()"]
        G --> H["acquire_completion_file_lock()"]
        H --> I["fcntl.flock / msvcrt"]
    end
    
    Sources: [plugins/codex-security/scripts/workbench_db.py:187-229]()
```
Sources: [plugins/codex-security/scripts/workbench_db.py:187-229](), [plugins/codex-security/mcp-app/src/workbench/database.ts:115]()

---

## Schema Evolution, Migrations, and History Repairs

Schema changes are versioned and applied sequentially. The authoritative definition of migrations resides in `plugins/codex-security/shared/workbench-migrations.json` [plugins/codex-security/shared/workbench-migrations.json:1-15], with Python execution helpers in `plugins/codex-security/scripts/workbench_schema.py` [plugins/codex-security/scripts/workbench_schema.py:97-104] and a TypeScript mirror in `plugins/codex-security/mcp-app/src/workbench/migrations.ts` [plugins/codex-security/mcp-app/src/workbench/migrations.ts:31-33].

### Migration Structure
Each migration entry contains a monotonic `version`, a descriptive `name`, and an array of DDL `statements` [plugins/codex-security/shared/workbench-migrations.json:1-15]:
*   **Version 1**: Initial schema establishing `workspaces`, `scans`, `scan_progress`, `scan_artifacts`, `findings`, `finding_occurrences`, and `finding_locations` [plugins/codex-security/shared/workbench-migrations.json:2-14].
*   **Version 3**: Finding management schema adding `finding_triage` and `finding_remediation_attempts` [plugins/codex-security/shared/workbench-migrations.json:25-32].
*   **Version 11-12**: Deep scan orchestration state tables (`deep_scan_runs`, `deep_scan_workers`, etc.).
*   **Version 72+**: External finding import selections, provenance, and advanced indexing [plugins/codex-security/tests/test_workbench_setup_and_migrations.py:122-123].

History repairs and backward compatibility are managed via `shared/workbench-history-repairs.json`, allowing legacy database profiles to safely upgrade through historical schema splits without data loss.

**Migration Application Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Initialize or Upgrade Database"]
    end

    subgraph "Code Entity Space (workbench_schema.py & migrations.ts)"
        A --> B["apply_schema_migrations()"]
        B --> C["Read PRAGMA user_version"]
        C --> D["workbench-migrations.json"]
        D --> E["Execute pending DDL statements"]
        E --> F["Record version in schema_migrations table"]
    end
    
    Sources: [plugins/codex-security/scripts/workbench_db.py:97-104](), [plugins/codex-security/shared/workbench-migrations.json:1-15]()
```
Sources: [plugins/codex-security/scripts/workbench_db.py:97-104](), [plugins/codex-security/shared/workbench-migrations.json:1-15](), [plugins/codex-security/mcp-app/src/workbench/migrations.ts:31-33]()

---

## Checkpoint Schema

The checkpoint subsystem stores intermediate state snapshots and recovery contexts for deep scans and long-running remediation tasks. Tables such as `deep_scan_runs`, `deep_scan_workers`, and `scan_progress` maintain checkpoint columns [plugins/codex-security/tests/test_workbench_db.py:71-107] that record:
*   Coordinator manifests and iteration counters [plugins/codex-security/tests/test_workbench_db.py:172-184].
*   Retained checkpoint heads (`retained_checkpoint_heads_json`) [plugins/codex-security/tests/test_workbench_deep_scan.py:166].
*   Worker usage gaps and worker thread history [plugins/codex-security/tests/test_workbench_deep_scan.py:134].

---

## Scan Lifecycle Commands

Scans transition through explicit states managed by CLI commands parsed in `plugins/codex-security/scripts/workbench_cli.py` [plugins/codex-security/scripts/workbench_cli.py:45-158] and executed against `workbench_db.py`.

### Core Lifecycle Commands
1.  **`create-workspace`**: Sets up a workspace entity with a specified `workspace-id`, target path, mode (`diff`, `standard`, `deep`), and default scope [plugins/codex-security/scripts/workbench_cli.py:57-65]().
2.  **`start-scan` / `start-headless-standard-scan`**: Transitions the workspace into an active scanning state by creating a record in the `scans` table with `status='running'` and `phase='preflight'` [plugins/codex-security/scripts/workbench_cli.py:81-116]().
3.  **`complete-scan`**: Ingests final artifacts, validates the seal manifest, and updates scan status to `complete` [plugins/codex-security/scripts/workbench_db.py:192-213]().
4.  **`fail-scan`**: Records failure metadata, updating the scan status to `failed` and capturing the failure message [plugins/codex-security/scripts/workbench_db.py:1-4]().

**Scan Lifecycle Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User requests workspace creation"]
        B["Scan execution begins"]
        C["Scan finishes or fails"]
    end

    subgraph "Code Entity Space (workbench_cli.py & workbench_db.py)"
    A --> CMD1["create-workspace"]
    CMD1 --> DB1["INSERT INTO workspaces"]
    
    B --> CMD2["start-scan"]
    CMD2 --> DB2["INSERT INTO scans (status='running')"]
    
    C --> CMD3["complete-scan / fail-scan"]
    CMD3 --> DB3["UPDATE scans (status='complete' or 'failed')"]
    end

    Sources: [plugins/codex-security/scripts/workbench_cli.py:57-116](), [plugins/codex-security/scripts/workbench_db.py:187-229]()
```
Sources: [plugins/codex-security/scripts/workbench_cli.py:57-116](), [plugins/codex-security/scripts/workbench_db.py:187-229]()

---

# Page: Indexes, Queries, and Scan History

# Indexes, Queries, and Scan History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/scripts/workbench_cli.py](plugins/codex-security/scripts/workbench_cli.py)
- [plugins/codex-security/scripts/workbench_db.py](plugins/codex-security/scripts/workbench_db.py)
- [plugins/codex-security/scripts/workbench_native_indexes.py](plugins/codex-security/scripts/workbench_native_indexes.py)
- [plugins/codex-security/scripts/workbench_scan_history.py](plugins/codex-security/scripts/workbench_scan_history.py)
- [plugins/codex-security/scripts/workbench_target_state.py](plugins/codex-security/scripts/workbench_target_state.py)
- [plugins/codex-security/tests/test_workbench_native_index_queries.py](plugins/codex-security/tests/test_workbench_native_index_queries.py)
- [plugins/codex-security/tests/test_workbench_scan_history.py](plugins/codex-security/tests/test_workbench_scan_history.py)
- [plugins/codex-security/tests/test_workbench_scan_history_queries.py](plugins/codex-security/tests/test_workbench_scan_history_queries.py)
- [sdk/typescript/src/scan-comparison.ts](sdk/typescript/src/scan-comparison.ts)
- [sdk/typescript/src/scan-history-renderer.ts](sdk/typescript/src/scan-history-renderer.ts)
- [sdk/typescript/tests-ts/cli-scan-prompts.test.ts](sdk/typescript/tests-ts/cli-scan-prompts.test.ts)
- [sdk/typescript/tests-ts/cli-workbench.test.ts](sdk/typescript/tests-ts/cli-workbench.test.ts)
- [sdk/typescript/tests-ts/deep-scan-workbench.test.ts](sdk/typescript/tests-ts/deep-scan-workbench.test.ts)
- [sdk/typescript/tests-ts/scan-comparison.test.ts](sdk/typescript/tests-ts/scan-comparison.test.ts)
- [sdk/typescript/tests-ts/scan-history-renderer.test.ts](sdk/typescript/tests-ts/scan-history-renderer.test.ts)
- [sdk/typescript/tests-ts/workbench-scan-history.test.ts](sdk/typescript/tests-ts/workbench-scan-history.test.ts)

</details>



The Workbench state layer provides a high-performance query interface over the SQLite persistence layer. It is responsible for aggregating finding occurrences across multiple scans, determining finding "staleness" based on scan coverage, performing scan comparisons, and projecting historical scan data for the CLI and UI renderers.

## Native Finding and Repository Indexes

The system uses `workbench_native_indexes.py` to provide optimized views of security findings and repository metadata. It abstracts complex SQLite window functions and recursive coverage checks into high-level Python functions.

### Active Finding Logic

A finding is considered "active" if it was detected in a previous scan and has not been "covered" by a more recent successful scan. The active finding logic performs the following steps:

1. **Ranking**: It uses a Common Table Expression (CTE) with `ROW_NUMBER()` partitioned by `target_id` and `finding_id` to identify the most recent occurrence of every unique finding [plugins/codex-security/tests/test_workbench_native_index_queries.py:1-108]().
2. **Staleness Check**: For each latest occurrence, the system checks subsequent completed scans for that target. If a newer scan's coverage includes the file path where the finding was located, but that scan did not report the finding, it is considered resolved and filtered out [plugins/codex-security/tests/test_workbench_native_index_queries.py:110-168]().
3. **Triage Integration**: Triage statuses (e.g., `open`, `fixed`) are joined directly into the finding rows, with `updated_at` reflecting the maximum of the scan time or the triage modification time [plugins/codex-security/tests/test_workbench_native_index_queries.py:110-168]().

### Repository Discovery

The `list_repositories` function aggregates data across the `security_targets` and `scans` tables to provide a summary of all scanned projects. It calculates finding counts per repository and identifies the "latest" scan status for each unique `target_id` [plugins/codex-security/scripts/workbench_scan_history.py:46-60]().

### Natural Language to Code Entity Mapping: Indexing

```mermaid
graph TD
    FindingDeduplication["FindingDeduplication"] -->|RowNumberPartition| WindowFunction["ROW_NUMBER() OVER (PARTITION BY finding_id)"]
    CoverageStaleness["CoverageStaleness"] -->|CheckCoverage| ScanCoversPath["scan_covers_path"]
    GlobalFindingList["GlobalFindingList"] -->|QueryEntry| ListGlobalFindings["list_global_findings"]
    RepositoryList["RepositoryList"] -->|DashboardEntry| ListRepositories["list_repositories"]
```

| System Concept | Code Entity (Python) | Role |
| :--- | :--- | :--- |
| Finding Deduplication | `ROW_NUMBER() OVER (PARTITION BY ...)` | Ensures only the latest version of a finding is indexed [plugins/codex-security/tests/test_workbench_native_index_queries.py:1-108](). |
| Coverage Staleness | `scan_covers_path` | Logic to determine if a finding should be hidden because a new scan "missed" it [plugins/codex-security/scripts/workbench_scan_history.py:161-166](). |
| Global Finding List | `list_global_findings` | Primary entry point for searching findings across all repositories [plugins/codex-security/tests/test_workbench_native_index_queries.py:110-168](). |
| Repository List | `list_repositories` | Entry point for the Workbench "Home" view [plugins/codex-security/scripts/workbench_scan_history.py:46-60](). |

**Sources:**
- [plugins/codex-security/scripts/workbench_scan_history.py:46-60]()
- [plugins/codex-security/tests/test_workbench_native_index_queries.py:1-168]()

---

## Scan History and Repository Detection

`workbench_scan_history.py` manages the temporal relationship between scans. A critical feature is **Same-Repository Detection**, which allows the system to link scans even if absolute paths differ across CI runners or developer machines.

### Repository Identity Algorithm

The system determines if two scan targets are the same repository using fallback checks:
1. **Target ID Match**: Direct database ID match [plugins/codex-security/scripts/workbench_scan_history.py:62-70]().
2. **Git Common Directory**: Resolves the absolute path of the `.git` common directory using `git rev-parse --git-common-dir` [plugins/codex-security/scripts/workbench_scan_history.py:71-80]().
3. **Origin URL**: Parses the Git `remote` origin URL, normalizing SSH and HTTPS URLs to a `(host, path)` tuple [plugins/codex-security/scripts/workbench_scan_history.py:81-100]().

### Data Flow: Scan History Projection

```mermaid
graph TD
    CLISpace["CLI_scans_list"] -->|SDKInvocation| SDKSpace["CodexSecurity_onWorkbench"]
    SDKSpace -->|DispatchHistory| PythonScriptSpace["workbench_scan_history.py"]
    PythonScriptSpace -->|ListScans| ListScansFunc["list_scans"]
    PythonScriptSpace -->|CompareScans| CompareScansFunc["compare_scans"]
    ListScansFunc -->|QueryDB| DatabaseSpace["SQLite_scans_table"]
    CompareScansFunc -->|QueryDB| DatabaseSpace
```

**Sources:**
- [plugins/codex-security/scripts/workbench_scan_history.py:46-176]()
- [sdk/typescript/tests-ts/cli-workbench.test.ts:33-45]()

---

## Workbench Constants and Constraints

`workbench_constants.py` defines canonical enums and size limits used across the Python workbench scripts and the TypeScript SDK.

### Key Enumerations
- **Severities**: `critical`, `high`, `medium`, `low`, `informational` [plugins/codex-security/scripts/workbench_cli.py:11-24]().
- **Remediation States**: Tracks the lifecycle of a fix from `idle` through `requested`, `generated`, `applied`, and `verified` [plugins/codex-security/scripts/workbench_cli.py:11-24]().
- **Phases**: `preflight`, `threat_model`, `discovery`, `validation`, `attack_path`, `reporting` [plugins/codex-security/scripts/workbench_cli.py:11-24]().

### Size and Truncation Limits
Strict byte limits are enforced to keep SQLite database operations performant:
- **Finding Title**: 512 bytes [plugins/codex-security/scripts/workbench_db.py:70-81]().
- **Finding Summary**: 2,000 bytes [plugins/codex-security/scripts/workbench_db.py:70-81]().
- **Code Evidence Snippet**: 1,500 bytes [plugins/codex-security/scripts/workbench_db.py:70-81]().
- **Patch Preview**: 16,000 bytes [plugins/codex-security/scripts/workbench_db.py:70-81]().

**Sources:**
- [plugins/codex-security/scripts/workbench_db.py:66-81]()
- [plugins/codex-security/scripts/workbench_cli.py:11-24]()

---

## Scan History Renderer and Scan Comparison

The `scan-history-renderer.ts` module is a TypeScript utility used by the CLI to transform Workbench query results into human-readable terminal output. Semantic scan comparison is handled via `scan-comparison.ts`.

### Rendering Modes
The renderer supports four primary command outputs:
1. **`list`**: A tabular view of scans, including dates, modes, finding counts, and status icons (`✓` for complete, `●` for running) [sdk/typescript/src/scan-history-renderer.ts:11-21]().
2. **`show`**: Detailed view of a single scan, listing findings grouped by severity with their file paths [sdk/typescript/src/scan-history-renderer.ts:63-124]().
3. **`compare`**: A diff-style view showing `Resolved`, `New`, and `Persisting` findings between two scan IDs [sdk/typescript/src/scan-history-renderer.ts:63-124]().
4. **`match-all`**: Visualizes finding matches across multiple scan versions [sdk/typescript/src/scan-history-renderer.ts:11-21]().

### Visual Elements
- **Severity Coloring**: Maps `CRITICAL`/`HIGH` to red (ANSI 31), `MEDIUM` to yellow (ANSI 33), and `LOW` to cyan (ANSI 36) [sdk/typescript/src/scan-history-renderer.ts:35-42]().
- **Stale Scan Detection**: Scans marked as `running` but not updated for over 24 hours are treated as stale [sdk/typescript/src/scan-history-renderer.ts:23]().
- **Unicode Icons**: Uses `✓` (Resolved), `+` (New), and `●` (Persisting) to denote finding transitions [sdk/typescript/src/scan-history-renderer.ts:25-33]().

### Natural Language to Code Entity Mapping: Renderer

```mermaid
graph LR
    ResolvedIcon["Resolved_Icon_✓"] -->|StatusStyle| StatusStylesMap["STATUS_STYLES"]
    CriticalBadge["Critical_Badge_Red"] -->|SeverityColor| SeverityColorsMap["SEVERITY_COLORS"]
    WrapText["Wrap_Finding_Title"] -->|FormatCall| RenderScanHistoryFunc["renderScanHistory"]
    StatusStylesMap --> RenderScanHistoryFunc
    SeverityColorsMap --> RenderScanHistoryFunc
```

**Sources:**
- [sdk/typescript/src/scan-history-renderer.ts:11-62]()
- [sdk/typescript/src/scan-comparison.ts:88-108]()
- [sdk/typescript/tests-ts/scan-history-renderer.test.ts:1-70]()

---

# Page: Target State, Saved Results, and Usage Accounting

# Target State, Saved Results, and Usage Accounting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/scripts/snapshot_sqlite.py](plugins/codex-security/scripts/snapshot_sqlite.py)
- [plugins/codex-security/scripts/windows_scan_local_files.py](plugins/codex-security/scripts/windows_scan_local_files.py)
- [plugins/codex-security/scripts/workbench/retained_coverage.py](plugins/codex-security/scripts/workbench/retained_coverage.py)
- [plugins/codex-security/scripts/workbench/saved_sources.py](plugins/codex-security/scripts/workbench/saved_sources.py)
- [plugins/codex-security/scripts/workbench/storage.py](plugins/codex-security/scripts/workbench/storage.py)
- [plugins/codex-security/scripts/workbench_coverage_receipts.py](plugins/codex-security/scripts/workbench_coverage_receipts.py)
- [plugins/codex-security/scripts/workbench_feedback.py](plugins/codex-security/scripts/workbench_feedback.py)
- [plugins/codex-security/scripts/workbench_publication.py](plugins/codex-security/scripts/workbench_publication.py)
- [plugins/codex-security/scripts/workbench_remediation.py](plugins/codex-security/scripts/workbench_remediation.py)
- [plugins/codex-security/scripts/workbench_saved_results.py](plugins/codex-security/scripts/workbench_saved_results.py)
- [plugins/codex-security/scripts/workbench_scan_start.py](plugins/codex-security/scripts/workbench_scan_start.py)
- [plugins/codex-security/scripts/workbench_scan_usage.py](plugins/codex-security/scripts/workbench_scan_usage.py)
- [plugins/codex-security/scripts/workbench_target.py](plugins/codex-security/scripts/workbench_target.py)
- [plugins/codex-security/scripts/workbench_validation.py](plugins/codex-security/scripts/workbench_validation.py)
- [plugins/codex-security/tests/test_deep_coverage_recovery.py](plugins/codex-security/tests/test_deep_coverage_recovery.py)
- [plugins/codex-security/tests/test_deep_scan_successful_publication.py](plugins/codex-security/tests/test_deep_scan_successful_publication.py)
- [plugins/codex-security/tests/test_finding_issue_receipts.py](plugins/codex-security/tests/test_finding_issue_receipts.py)
- [plugins/codex-security/tests/test_saved_deferred_identity.py](plugins/codex-security/tests/test_saved_deferred_identity.py)
- [plugins/codex-security/tests/test_windows_workbench_output_permissions.py](plugins/codex-security/tests/test_windows_workbench_output_permissions.py)
- [plugins/codex-security/tests/test_workbench_checkpoint_heads.py](plugins/codex-security/tests/test_workbench_checkpoint_heads.py)
- [plugins/codex-security/tests/test_workbench_completion_binding.py](plugins/codex-security/tests/test_workbench_completion_binding.py)
- [plugins/codex-security/tests/test_workbench_db_exports.py](plugins/codex-security/tests/test_workbench_db_exports.py)
- [plugins/codex-security/tests/test_workbench_feedback.py](plugins/codex-security/tests/test_workbench_feedback.py)
- [plugins/codex-security/tests/test_workbench_native_indexes.py](plugins/codex-security/tests/test_workbench_native_indexes.py)
- [plugins/codex-security/tests/test_workbench_prompt_only_scan.py](plugins/codex-security/tests/test_workbench_prompt_only_scan.py)
- [plugins/codex-security/tests/test_workbench_saved_source_order.py](plugins/codex-security/tests/test_workbench_saved_source_order.py)
- [plugins/codex-security/tests/test_workbench_scan_archive.py](plugins/codex-security/tests/test_workbench_scan_archive.py)
- [plugins/codex-security/tests/test_workbench_scan_usage.py](plugins/codex-security/tests/test_workbench_scan_usage.py)
- [plugins/codex-security/tests/test_workbench_standard_deep_results.py](plugins/codex-security/tests/test_workbench_standard_deep_results.py)
- [plugins/codex-security/tests/test_workbench_target.py](plugins/codex-security/tests/test_workbench_target.py)
- [sdk/typescript/tests-ts/windows-scan-output.test.ts](sdk/typescript/tests-ts/windows-scan-output.test.ts)
- [sdk/typescript/tests-ts/workbench-compressed-usage.test.ts](sdk/typescript/tests-ts/workbench-compressed-usage.test.ts)

</details>



## Purpose and Scope
This page details the implementation of target state discovery, worktree identity determination, saved scan results retention, coverage recovery, scan usage accounting, and SQLite snapshotting within the Codex Security workbench. These subsystems ensure cryptographic and structural stability of scan targets, track token consumption across worker threads, and manage persistent scan states in the workbench database.

---

## 1. Target Generation and Worktree Identity
The workbench resolves target repositories and computes worktree content integrity using scripts in `workbench_target.py` and `workbench_scan_start.py`. 

Worktree and directory content digests are calculated to bind scan results to a specific file-state version. For committed diffs and ranges, `diff_snapshot_digest` derives an identity hash, whereas working-tree scans utilize content digests directly [plugins/codex-security/scripts/workbench_target.py:44-70]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Target Resolution Space"]
        A["Target Directory Path"] --> B["Git Repository Check"]
        B -->|Unversioned| C["Directory Content Digest"]
        B -->|Versioned / Worktree| D["Worktree Content Digest"]
        B -->|Commit / Range Diff| E["Committed Diff Snapshot Digest"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        C --> F["directory_content_digest()"]:::code
        D --> G["worktree_content_digest()"]:::code
        E --> H["diff_snapshot_digest()"]:::code
        F --> I["scan_target_identity()"]:::code
        G --> I
        H --> I
    end

    classDef code font-family:monospace;
```
*Sources: [plugins/codex-security/scripts/workbench_target.py:44-70](), [plugins/codex-security/scripts/workbench_scan_start.py:63-90]()*

The function `scan_target_identity` extracts the current revision, snapshot content digest, and platform-safe filesystem device and inode identifiers (`serialize_filesystem_identity`) [plugins/codex-security/scripts/workbench_scan_start.py:63-90](). On Windows, `prepare_cli_scan_target` handles pinned resume checkouts to avoid TOCTOU race conditions [plugins/codex-security/scripts/workbench_scan_start.py:100-111]().

Sources:
- [plugins/codex-security/scripts/workbench_target.py:44-70]()
- [plugins/codex-security/scripts/workbench_scan_start.py:63-111]()

---

## 2. Scan Initiation and Archiving
Scan lifecycles begin via initialization routines that secure output paths and prepare archival directories when re-running scans.

The `archive_scan` context manager validates that prior scan directories are siblings and handles empty-directory constraints or archival renaming [plugins/codex-security/scripts/workbench_scan_start.py:140-188]().

| Function / Helper | File Path | Role |
| :--- | :--- | :--- |
| `scan_target_identity` | `scripts/workbench_scan_start.py` | Computes target revision, digest, device, and inode |
| `prepare_cli_scan_target` | `scripts/workbench_scan_start.py` | Sets up Windows resume checkouts securely |
| `archive_scan` | `scripts/workbench_scan_start.py` | Archives prior scan output directories prior to overwriting |

Sources:
- [plugins/codex-security/scripts/workbench_scan_start.py:140-188]()

---

## 3. Saved Results and Retained Coverage
The workbench maintains semantic scan drafts and threat models without requiring complete analysis reruns through helpers in `workbench_saved_results.py`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Saved Results & Recovery Flow"]
        A["Stored Scan Record"] --> B["Verify Manifest Binding"]
        B --> C["Read Saved Threat Model"]
        B --> D["Refresh Completed Scan Contract"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        B --> E["db.verify_manifest_binding()"]:::code
        C --> F["_read_saved_threat_model()"]:::code
        D --> G["refresh_completed_scan()"]:::code
        F --> H["threat_model_fields()"]:::code
    end

    classDef code font-family:monospace;
```
*Sources: [plugins/codex-security/scripts/workbench_saved_results.py:87-141]()*

`threat_model_fields` inspects scan directories, verifies manifest bindings, and extracts saved threat model provenance or marks it unavailable when verification fails [plugins/codex-security/scripts/workbench_saved_results.py:87-108](). `refresh_completed_scan` finalizes saved scan structures and reconciles recorded manifest digests [plugins/codex-security/scripts/workbench_saved_results.py:111-141]().

Sources:
- [plugins/codex-security/scripts/workbench_saved_results.py:87-141]()

---

## 4. Deferred Identity and Publication/Validation Tables
Deferred findings and review records track items pending follow-up across scan interruptions. When scans are canceled or stopped, recovery pathways check saved checkpoints against the sealed manifest digest. If a late checkpoint is submitted after cancellation, it is rejected to preserve the integrity of the frozen scan seal.

Publication and validation tables link external scanner imports, source scopes, and validation outcomes directly to the SQLite backing store (`workbench_db.py`).

Sources:
- [plugins/codex-security/scripts/workbench_saved_results.py:143-182]()

---

## 5. Feedback and Scan Usage Accounting
Scan usage is tracked by gathering session events, token counters, and rollout logs across parent and worker execution threads via `workbench_scan_usage.py`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Token & Usage Accounting Flow"]
        A["Session Events & Rollouts"] --> B["Collect Scan Usage Safely"]
        B --> C["Reconcile Completed Scan Cost"]
        C --> D["Merge Scan Usage Fields"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        B --> E["collect_scan_usage_safely()"]:::code
        C --> F["reconcile_completed_scan_cost()"]:::code
        D --> G["merge_scan_usage_fields()"]:::code
    end

    classDef code font-family:monospace;
```
*Sources: [plugins/codex-security/scripts/workbench_scan_usage.py:72-185]()*

`reconcile_completed_scan_cost` persists authoritative SDK execution costs while retaining granular worker token counts and coverage metrics [plugins/codex-security/scripts/workbench_scan_usage.py:72-106](). `merge_scan_usage_fields` reconciles overlapping measurements without double-counting thread execution [plugins/codex-security/scripts/workbench_scan_usage.py:108-185](). Feedback items are fetched via `workbench_feedback.py` to annotate scan findings.

Sources:
- [plugins/codex-security/scripts/workbench_scan_usage.py:72-185]()
- [plugins/codex-security/scripts/workbench_feedback.py]()

---

## 6. Database Snapshotting
To safely back up or export workbench state without locking active operations, `snapshot_sqlite.py` provides read-only SQLite URI helpers (`readonly_sqlite_uri`) that establish consistent point-in-time database snapshots.

Sources:
- [plugins/codex-security/scripts/snapshot_sqlite.py]()

---

# Page: Security Model and Sandboxing

# Security Model and Sandboxing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/.mcp.json](plugins/codex-security/.mcp.json)
- [plugins/codex-security/mcp-app/src/deep-scan/executor.ts](plugins/codex-security/mcp-app/src/deep-scan/executor.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts](plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts)
- [plugins/codex-security/mcp-app/src/helpers/inventory-git.ts](plugins/codex-security/mcp-app/src/helpers/inventory-git.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_parent_sandbox.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_parent_sandbox.ts)
- [sdk/typescript/src/runtime.ts](sdk/typescript/src/runtime.ts)
- [sdk/typescript/src/trusted-executable.ts](sdk/typescript/src/trusted-executable.ts)
- [sdk/typescript/tests-ts/api-runtime-storage.test.ts](sdk/typescript/tests-ts/api-runtime-storage.test.ts)
- [sdk/typescript/tests-ts/inventory-input.test.ts](sdk/typescript/tests-ts/inventory-input.test.ts)
- [sdk/typescript/tests-ts/runtime.test.ts](sdk/typescript/tests-ts/runtime.test.ts)
- [sdk/typescript/tests-ts/trusted-executable.test.ts](sdk/typescript/tests-ts/trusted-executable.test.ts)

</details>



Codex Security is designed to analyze untrusted codebases. Because the scanning process involves executing Python-based skills, interacting with local filesystems, and managing API credentials, the system implements a multi-layered security architecture to prevent unauthorized file access, credential leakage, and execution of malicious shims.

The security model focuses on primary areas: protected roots, output isolation, credential home permissions, trusted executables, environment sanitization, and sandboxed deployment.

### High-Level Architecture

The following diagram illustrates how the `CodexSecurity` orchestration layer bridges the gap between high-level scan requests and the low-level sandboxed execution environment.

**Scan Orchestration to Sandbox Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space (Agent/Model)"
        A["Skill Instructions (SKILL.md)"]
        B["Model Output (Proposed Patches)"]
    end

    subgraph "Code Entity Space (TypeScript SDK)"
        C["CodexSecurity.run()"]
        D["resolveTrustedExecutable()"]
        E["prepareOutputDir()"]
        F["resolveDeepWorkerParentSandbox()"]
    end

    subgraph "Code Entity Space (Plugin/OS)"
        G["Codex Worker Sandbox"]
        H["Protected Root (Repository)"]
        I["Output Directory (Artifacts)"]
    end

    A --> C
    C --> D
    C --> E
    C --> F
    D -- "Sanitizes PATH" --> G
    E -- "Enforces Isolation" --> I
    F -- "Restricts Permissions" --> G
    G -- "Read-Only Mount" --> H
    G -- "Write Mount" --> I
```
Sources: [sdk/typescript/src/runtime.ts:20-25](), [sdk/typescript/src/trusted-executable.ts:134-147](), [plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts:24-32]()

---

### Protected Roots and Output Isolation

The system uses a **Protected Root** concept to define the boundary of the repository under scan. To prevent "scan-in-scan" loops and accidental exposure of findings, the SDK enforces strict rules ensuring that output directories and state stores reside outside the repository being scanned.

The SDK validates relative paths, manages descriptor-relative I/O to defend against symlink and TOCTOU attacks, and handles Windows-specific path restrictions and ACL inheritance.

For details, see [Path Protection and Output Isolation](#8.1).

Sources: [sdk/typescript/src/runtime.ts:86-89](), [sdk/typescript/src/targets.ts:20-22]()

---

### Credential Home Permissions

The SDK isolates authentication credentials, session databases, and configuration state within a dedicated credential home directory managed by `prepareCodexSecurityCredentialHome` [sdk/typescript/src/runtime.ts:91-92]() and `requirePrivateCredentialHome` [sdk/typescript/src/runtime.ts:98-98](). 

On POSIX platforms, strict permissions (such as `0700`) are enforced to ensure that private keys and tokens cannot be read by other local users. On Windows, the runtime inspects Discretionary Access Control Lists (DACLs) using helper utilities like `inspectWindowsCredentialAcl` to verify volume ownership and secure ancestry before storing sensitive materials [sdk/typescript/tests-ts/runtime.test.ts:85-88]().

Sources: [sdk/typescript/tests-ts/runtime.test.ts:75-113](), [sdk/typescript/src/runtime.ts:91-103]()

---

### Trusted Executable Resolution

To prevent a malicious repository from hijacking system commands (e.g., by placing a fake `git` binary in `node_modules/.bin`), the SDK implements `resolveTrustedExecutable` [sdk/typescript/src/trusted-executable.ts:134-138]() and `inspectTrustedExecutable` [sdk/typescript/src/trusted-executable.ts:149-153]().

This subsystem:
* **Sanitizes PATH**: Strips any directory entries that fall within the designated protected roots [sdk/typescript/src/trusted-executable.ts:166-167]().
* **Validates Binaries**: Verifies executable permissions and checks wrapper safety.
* **Canonicalization**: Resolves symlinks via `realpath` to prevent directory traversal or bypasses [sdk/typescript/src/trusted-executable.ts:44-46]().

**Executable Resolution Flow**
```mermaid
graph LR
    subgraph "Input"
        Candidate["'git'"]
        Env["Environment PATH"]
        Root["Protected Root"]
    end

    subgraph "inspectTrustedExecutable()"
        Step1["Filter PATH entries inside Root"]
        Step2["Check executable permissions"]
        Step3["Validate file existence & canonical path"]
    end

    subgraph "Result"
        Trusted["/usr/bin/git"]
        CleanEnv["Sanitized PATH"]
    end

    Candidate --> Step2
    Env --> Step1
    Root --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Trusted
    Step3 --> CleanEnv
```
Sources: [sdk/typescript/src/trusted-executable.ts:134-200](), [sdk/typescript/tests-ts/trusted-executable.test.ts:154-188]()

---

### Environment Sanitization and Redaction

Before launching helper processes or dispatching prompts to model workers, the runtime sanitizes execution environments [plugins/codex-security/.mcp.json:7-64](). Sensitive keys (such as `OPENAI_API_KEY`, `CODEX_API_KEY`, and alternative provider secrets) are filtered or securely routed through controlled IPC channels, preventing leakage into untrusted plugin scripts.

Environment variables are normalized to ensure consistent behavior across platforms, stripping malformed entries and guarding against dynamic loader injections (`LD_PRELOAD`, `DYLD_INSERT_LIBRARIES`).

Sources: [sdk/typescript/src/runtime.ts:157-164](), [plugins/codex-security/.mcp.json:7-64]()

---

### Sandboxed Deployment

When running in containerized environments, the system leverages multi-stage Docker builds, secure entrypoint scripts, and strict sandbox profile definitions. The `resolveDeepWorkerParentSandbox` function ensures that background workers operate under read-only restrictions with explicit filesystem grant/deny policies [plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts:24-32]().

For details, see [Docker Container Deployment](#8.2).

Sources: [plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts:24-52]()

---

### Security Best Practices for Users

* **Permissions**: Only scan code you own or have explicit authorization to assess.
* **Review**: Always review proposed patches and remediation workflows before applying them to production source code.
* **Storage**: Store scan outputs, logs, and state databases in secure locations, as they contain snippets of source code and detailed vulnerability telemetry.

Sources: [sdk/typescript/src/runtime.ts:148-154]()

---

# Page: Path Protection and Output Isolation

# Path Protection and Output Isolation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/.mcp.json](plugins/codex-security/.mcp.json)
- [plugins/codex-security/mcp-app/src/deep-scan/executor.ts](plugins/codex-security/mcp-app/src/deep-scan/executor.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts](plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_parent_sandbox.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_parent_sandbox.ts)
- [plugins/codex-security/references/final-report.md](plugins/codex-security/references/final-report.md)
- [plugins/codex-security/scripts/finalize_scan_contract.py](plugins/codex-security/scripts/finalize_scan_contract.py)
- [plugins/codex-security/scripts/report_projection.py](plugins/codex-security/scripts/report_projection.py)
- [plugins/codex-security/scripts/windows_scan_local_files.py](plugins/codex-security/scripts/windows_scan_local_files.py)
- [plugins/codex-security/scripts/workbench_remediation.py](plugins/codex-security/scripts/workbench_remediation.py)
- [plugins/codex-security/scripts/workbench_scan_start.py](plugins/codex-security/scripts/workbench_scan_start.py)
- [plugins/codex-security/scripts/workbench_target.py](plugins/codex-security/scripts/workbench_target.py)
- [plugins/codex-security/tests/test_finalize_scan_contract.py](plugins/codex-security/tests/test_finalize_scan_contract.py)
- [plugins/codex-security/tests/test_report_projection.py](plugins/codex-security/tests/test_report_projection.py)
- [plugins/codex-security/tests/test_windows_scan_local_files.py](plugins/codex-security/tests/test_windows_scan_local_files.py)
- [plugins/codex-security/tests/test_windows_workbench_output_permissions.py](plugins/codex-security/tests/test_windows_workbench_output_permissions.py)
- [plugins/codex-security/tests/test_workbench_target.py](plugins/codex-security/tests/test_workbench_target.py)
- [sdk/typescript/src/contract.ts](sdk/typescript/src/contract.ts)
- [sdk/typescript/src/runtime.ts](sdk/typescript/src/runtime.ts)
- [sdk/typescript/tests-ts/api-runtime-storage.test.ts](sdk/typescript/tests-ts/api-runtime-storage.test.ts)
- [sdk/typescript/tests-ts/contract.test.ts](sdk/typescript/tests-ts/contract.test.ts)
- [sdk/typescript/tests-ts/runtime.test.ts](sdk/typescript/tests-ts/runtime.test.ts)
- [sdk/typescript/tests-ts/windows-scan-output.test.ts](sdk/typescript/tests-ts/windows-scan-output.test.ts)

</details>



Codex Security implements strict path protection and output isolation to ensure that scan artifacts do not contaminate the source code being analyzed, prevent path injection, and protect against time-of-check to time-of-use (TOCTOU) file substitution attacks. These security constraints are enforced across the TypeScript SDK (`sdk/typescript/src/runtime.ts` [sdk/typescript/src/runtime.ts:1-230]()), the core Python finalization routines (`plugins/codex-security/scripts/finalize_scan_contract.py` [plugins/codex-security/scripts/finalize_scan_contract.py:1-42]()), and platform-specific secure file input/output wrappers (`plugins/codex-security/scripts/windows_scan_local_files.py` [plugins/codex-security/scripts/windows_scan_local_files.py:1-21]()).

---

## Protected Roots and Output-Outside-Repository Rules

The system enforces a strict separation between the **Protected Root** (the repository or directory being scanned) and the **Output Directory** (where results and artifacts are stored).

### Protected Root Concept
A "Protected Root" is the canonical path of the scan target. To prevent accidental modification of the source code or the introduction of scan artifacts into version control, the SDK requires that output directories reside entirely outside the target repository's directory tree [sdk/typescript/src/runtime.ts:20-21]().

### Path Validation Rules
1. **`requireOutputOutsideRepository`**: The output directory cannot be a subdirectory of the protected root. If a violation is detected, the system throws an `OutputInsideProtectedRootError` [sdk/typescript/src/runtime.ts:84-88]().
2. **`requirePrivateOutputDirectory`**: On POSIX systems, output directories must have restricted permissions (`chmod 700`) to ensure that sensitive vulnerability findings are not world-readable [sdk/typescript/src/runtime.ts:98-103]().
3. **`MODEL_UNSAFE_PATH`**: Paths are validated against a regular expression pattern that blocks control characters and Unicode separators (e.g., `\u0000-\u001f`, `\u2028`, `\u2029`) to prevent path injection or model instruction manipulation [sdk/typescript/src/runtime.ts:147-147]().

**Output Directory Validation and Protected Root Flow**
```mermaid
graph TD
    subgraph "PathValidation"
        A["Start prepareOutputDir"] --> B["requireModelSafeOutputDir()"]
        B --> C{"Path exists?"}
        C -- "No" --> D["mkdir(recursive, mode: 700)"]
        C -- "Yes" --> E{"Is Directory?"}
        E -- "No" --> F["Throw OutputDirectoryError"]
        E -- "Yes" --> G{"Is Empty?"}
        G -- "No" --> H{"archiveExisting?"}
        H -- "No" --> I["Throw OutputDirectoryError"]
        H -- "Yes" --> J["planOutputArchive()"]
        G -- "Yes" --> K["requirePrivateOutputDirectory()"]
        K --> L["requireOutputOutsideRepository()"]
        L --> M["Return Canonical Path"]
    end

    style F stroke-dasharray: 5 5
    style I stroke-dasharray: 5 5
```
**Sources:** [sdk/typescript/src/runtime.ts:198-250](), [sdk/typescript/src/errors.ts:19-29]()

---

## Private Output Directories and POSIX Permissions

When scan directories or state homes are provisioned on POSIX systems, ownership and mode bits are strictly asserted to enforce container and local isolation.

### Implementation Functions
* **`requireOutputDirectoryOwnership`**: Verifies that created output directories are owned by the active user ID and lack group or world permissions [sdk/typescript/tests-ts/runtime.test.ts:98-104]().
* **`preparePolicyOutputDirectory`**: Prepares policy outputs under strict privacy guidelines, ensuring file descriptor flags and creation modes prevent ambient leakage [sdk/typescript/tests-ts/runtime.test.ts:98-104]().

**Sources:** [sdk/typescript/src/runtime.ts:1-230](), [sdk/typescript/tests-ts/runtime.test.ts:95-113]()

---

## Safe POSIX Relative Path Validation and Model Safety

Relative path expressions provided by model outputs or external manifests must be rigorously validated before filesystem access occurs.

### Validation Primitives
* **`canonicalizeModelSafePath`**: Normalizes and inspects path components, rejecting directory traversal attempts (`..`), absolute path escapes when scoping is enforced, and non-printable control characters [sdk/typescript/tests-ts/runtime.test.ts:74-83]().
* **`safeScopePath`**: Evaluates scope strings to guarantee that path inclusion lists do not reference files outside the repository boundary or exploit symbolic links [sdk/typescript/src/contract.ts:13-19]().

**Sources:** [sdk/typescript/src/runtime.ts:1-230](), [sdk/typescript/src/contract.ts:1-21](), [sdk/typescript/tests-ts/runtime.test.ts:74-113]()

---

## Symlink and TOCTOU Defenses via Descriptor-Relative IO

To prevent time-of-check to time-of-use (TOCTOU) race conditions—where an attacker replaces a directory component with a symbolic link between validation and file access—Codex Security relies on descriptor-relative I/O and secure opening strategies.

### POSIX Strategies
POSIX finalization uses descriptor-relative routines (`dir_fd`, `O_NOFOLLOW`) via helper scripts like `plugins/codex-security/scripts/finalize_scan_contract.py` [plugins/codex-security/scripts/finalize_scan_contract.py:36-40]() and `plugins/codex-security/scripts/workbench_target.py` [plugins/codex-security/scripts/workbench_target.py:27-30]() to ensure atomic file handles and prevent redirection attacks.

**Scan-Local IO and TOCTOU Defense Architecture**
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        Finalizer["finalize_scan_contract.py"] --> PosixIO["posix_scan_local_files.py"]
        Finalizer --> WinIO["windows_scan_local_files.py"]
        PosixIO --> DescriptorOp["descriptor_relative_writes_available()"]
        WinIO --> CreateFile["CreateFileW(FILE_FLAG_OPEN_REPARSE_POINT)"]
    end

    subgraph "NaturalLanguageSpace"
        DescriptorOp --> PosixCheck["Reject Symlinks & Enforce dir_fd"]
        CreateFile --> WinCheck["Reject Reparse Points & Junctions"]
    end
```
**Sources:** [plugins/codex-security/scripts/finalize_scan_contract.py:36-40](), [plugins/codex-security/scripts/windows_scan_local_files.py:1-20]()

---

## Windows-Specific Path and Permission Handling

Because Windows does not natively support POSIX `dir_fd` file descriptors or `O_NOFOLLOW` semantics, Codex Security implements a specialized Win32 API layer in `plugins/codex-security/scripts/windows_scan_local_files.py` [plugins/codex-security/scripts/windows_scan_local_files.py:1-21]() to guarantee safety.

### Windows Defensive Mechanisms
1. **Reparse Point Rejection**: Every directory handle is opened with `FILE_FLAG_OPEN_REPARSE_POINT` [plugins/codex-security/scripts/windows_scan_local_files.py:7-8](), rejecting all symbolic links, mount points, and directory junctions.
2. **Handle Locking**: Directory handles remain open without `FILE_SHARE_DELETE` during read, write, or delete operations, preventing an attacker from renaming or replacing validated ancestors mid-operation [plugins/codex-security/scripts/windows_scan_local_files.py:9-13]().
3. **Atomic Renames**: Temporary files are written and securely renamed into place using Win32 file rename information classes, avoiding collision or substitution vulnerabilities [plugins/codex-security/scripts/windows_scan_local_files.py:12-14]().
4. **ACL Inspection**: Windows credential and output directories undergo strict Access Control List (ACL) inspection via `inspectWindowsCredentialAcl` and companion PowerShell/Win32 inspection scripts to ensure proper inheritance and user ownership [sdk/typescript/tests-ts/runtime.test.ts:84-88]().

**Sources:** [plugins/codex-security/scripts/windows_scan_local_files.py:1-115](), [sdk/typescript/tests-ts/runtime.test.ts:84-113]()

---

## CODEX_HOME and State Isolation

Codex Security uses a dedicated state directory, typically nested within `CODEX_HOME`, to isolate persistent data like the scan workbench SQLite database and cached plugins.

### Isolation Mechanisms
* **`CODEX_HOME` Isolation**: By default, state directories reside at `$CODEX_HOME/state/plugins/codex-security` [sdk/typescript/src/runtime.ts:1-230](). When unset, `CODEX_HOME` defaults to `~/.codex` [sdk/typescript/src/runtime.ts:1-230]().
* **`createIsolatedHome`**: During plugin bootstrap, the SDK can generate a temporary, isolated home directory to ensure that execution environments remain pristine and do not leak ambient configuration [sdk/typescript/src/runtime.ts:59-62]().
* **Persistent Scan Roots**: For every repository scanned, a unique subdirectory is created under the state directory using a safe prefix of the repository name, avoiding database collisions across workspaces [sdk/typescript/src/runtime.ts:91-94]().

### Environment Sanitization
When invoking the Python-based workbench (`runWorkbench`), sensitive environment variables (`OPENAI_API_KEY`, `CODEX_API_KEY`, and related credential tokens) are filtered out to prevent subprocess leakage [sdk/typescript/src/runtime.ts:105-113]().

**Sources:** [sdk/typescript/src/runtime.ts:50-120](), [sdk/typescript/tests-ts/runtime.test.ts:1-125]()

---

# Page: Docker Container Deployment

# Docker Container Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/audit-pnpm-lockfiles/action.yml](.github/actions/audit-pnpm-lockfiles/action.yml)
- [.github/workflows/action-ci.yml](.github/workflows/action-ci.yml)
- [.github/workflows/container-ci.yml](.github/workflows/container-ci.yml)
- [.github/workflows/container-release.yml](.github/workflows/container-release.yml)
- [.github/workflows/container-validate.yml](.github/workflows/container-validate.yml)
- [.github/workflows/workflow-quality.yml](.github/workflows/workflow-quality.yml)
- [Dockerfile](Dockerfile)
- [docker/README.md](docker/README.md)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [docker/verify-container-release-version.sh](docker/verify-container-release-version.sh)
- [docker/wolfi/release-sbom.py](docker/wolfi/release-sbom.py)
- [docker/wolfi/tests/test_tokenizer_inventory.py](docker/wolfi/tests/test_tokenizer_inventory.py)
- [docker/wolfi/verify-public.py](docker/wolfi/verify-public.py)
- [sdk/typescript/tests-ts/container-entrypoint.test.ts](sdk/typescript/tests-ts/container-entrypoint.test.ts)

</details>



The Codex Security container deployment model provides a hardened, non-interactive execution environment optimized for bulk scanning, automated repository evaluation, and CI/CD integration. It leverages multi-stage builds, non-root execution, strict volume isolation, custom seccomp profiles, and automated SBOM and release verification.

## Purpose and Scope

This page documents the containerization architecture of Codex Security. It covers the multi-stage `Dockerfile` design, the entrypoint wrapper script (`docker/entrypoint.sh`), Wolfi-based lightweight runner images, software bill of materials (SBOM) enrichment scripts, release version verification, and the GitHub Actions workflows responsible for container validation and publishing.

---

## Dockerfile Multi-Stage Build Architecture

The container build is organized into multiple stages inside the `Dockerfile` to separate build-time tooling from the final lean runtime environments [Dockerfile:1-78]().

### Build Stages Breakdown
1. **`base` stage**: Establishes the foundational Node environment (`node:26.13-bookworm-slim`) and installs essential system packages (`ca-certificates`, `git`, `openssh-client`, `python3`) [Dockerfile:3-8]().
2. **`package` stage**: Uses corepack and `pnpm` to install monorepo dependencies, run TypeScript type checks, build package bundles, and generate package `.tgz` tarballs (`check-package.mjs`) [Dockerfile:9-28]().
3. **`runtime` stage**: A clean baseline image that adds the entrypoint wrapper and Git helper, creates the non-root user `codex-security` (`10001:10001`), and prepares standard volume mount points (`/input`, `/output`, `/state`) [Dockerfile:29-48]().
4. **`scanner-release` stage**: Used for official release builds. It binds a verified npm tarball and runtime dependency lock, installs dependencies via `npm ci --ignore-scripts`, links the `codex-security` and `cs` binaries, and drops privileges to user `10001:10001` [Dockerfile:53-64]().
5. **`scanner` stage**: Used for local and pull request testing. It copies the locally compiled package tarball from the `package` stage, installs it globally, and configures non-root execution [Dockerfile:67-78]().

### Container Build Flow

```mermaid
graph TD
    subgraph "Build Stages"
        BASE["node:26.13-bookworm-slim (base)"] --> PKG["package stage (pnpm pack)"]
        BASE --> RT["runtime stage (user 10001)"]
        PKG -->|"(tgz package)"| SCAN["scanner stage (local/PR)"]
        RT --> SCAN
        REL["release-inputs"] -->|"(verified tarball & lock)"| RELSCAN["scanner-release stage"]
        RT --> RELSCAN
    end

    subgraph "Target Images"
        SCAN -->|Image| LOCAL["codex-security:local"]
        RELSCAN -->|Image| PROD["ghcr.io/openai/codex-security"]
    end
```
Sources: [Dockerfile:1-78]()

Sources: [Dockerfile:1-78]()

---

## Entrypoint and Git Credential Handling

The `docker/entrypoint.sh` script intercepts container invocation to ensure valid CLI parameter structures and inject secure Git authentication tokens without writing persistent credentials to disk [docker/entrypoint.sh:1-99]().

### Bulk-Scan Validation
The entrypoint parses arguments to ensure that `bulk-scan` is never executed in interactive discovery mode inside the container. It enforces that a repository CSV file is explicitly supplied as an argument [docker/entrypoint.sh:5-64]().

### Git Credential Injection
When `GH_TOKEN` or `GITHUB_TOKEN` is provided in the container environment, the entrypoint configures dynamic Git credential helpers:
1. Validates `CODEX_SECURITY_GIT_HOST` (defaulting to `github.com`) against malformed hostnames [docker/entrypoint.sh:66-74]().
2. Safely increments `GIT_CONFIG_COUNT` and injects temporary `GIT_CONFIG_KEY_n` and `GIT_CONFIG_VALUE_n` variables to route requests through `/usr/local/bin/codex-security-git-credential` [docker/entrypoint.sh:76-97]().

```mermaid
graph TD
    subgraph "Entrypoint Execution"
        START["Entrypoint Invocation"] --> PARSE["Parse CLI Arguments"]
        PARSE --> CHECK_BULK{Is bulk-scan?}
        CHECK_BULK -->|Yes| VAL_CSV["Verify Repository CSV Provided"]
        CHECK_BULK -->|No| CHECK_AUTH{GH_TOKEN / GITHUB_TOKEN set?}
        VAL_CSV --> CHECK_Auth
        CHECK_AUTH -->|Yes| CONFIG_GIT["Inject GIT_CONFIG_COUNT & Credential Helper"]
        CHECK_AUTH -->|No| EXEC["exec codex-security"]
        CONFIG_GIT --> EXEC
    end
```
Sources: [docker/entrypoint.sh:1-99](), [docker/git-credential.sh:1-31]()

Sources: [docker/entrypoint.sh:1-99](), [docker/git-credential.sh:1-31]()

---

## Wolfi Payload, SBOM Generation, and Public Verification

In addition to Debian-based images, Codex Security supports lightweight Wolfi-based container images for Linux `amd64` (`X.Y.Z-wolfi-amd64`) [docker/README.md:1-12]().

### SBOM Enrichment (`docker/wolfi/release-sbom.py`)
To comply with supply chain security standards, container release pipelines generate and enrich Software Bill of Materials (SBOM) documents:
* `docker/wolfi/release-sbom.py` accepts apko's single-image SPDX JSON document and a public component inventory (`public-components.json`) [docker/wolfi/release-sbom.py:1-86]().
* It injects installed npm packages, bundled embedding tokenizer libraries, and native binaries with precise Package URLs (`purl`), SHA-512/SHA-256 checksums, and containment relationships (`CONTAINS`) [docker/wolfi/release-sbom.py:11-76]().
* It generates a unique SPDX document namespace derived from a SHA-256 hash of the enriched content [docker/wolfi/release-sbom.py:72-76]().

Sources: [docker/README.md:1-12](), [docker/wolfi/release-sbom.py:1-86]()

---

## Release Version Verification

Container publishing relies on automated pre-flight checks to prevent tag collisions and manage semantic version backfills.

* **`docker/verify-container-release-version.sh`**: Queries the GitHub Packages API via `gh api --paginate` to inspect existing container image versions and OCI manifest annotations [docker/verify-container-release-version.sh:1-78]()
* It determines whether a release candidate requires a `latest` tag update, a semantic version `backfill`, or should be rejected due to an immutable existing tag collision [docker/verify-container-release-version.sh:20-75]().
* Unit tests in `sdk/typescript/tests-ts/container-entrypoint.test.ts` validate entrypoint parsing behaviors, flag preservation, and version verification mocks under varied container environments [sdk/typescript/tests-ts/container-entrypoint.test.ts:48-127]().

Sources: [docker/verify-container-release-version.sh:1-78](), [sdk/typescript/tests-ts/container-entrypoint.test.ts:48-127]()

---

## Container CI and Release Workflows

Container images are validated, built, and signed through a structured set of GitHub Actions workflows.

### Workflow Orchestration
* **`container-ci.yml`**: Manages manual dispatch triggers, calling native artifact preparation and container validation jobs [.github/workflows/container-ci.yml:1-15]().
* **`container-validate.yml`**: Runs across matrix architectures (`amd64` and `arm64`), checks `.dockerignore` rules to ensure sensitive files and secrets are excluded, builds candidate images using Docker Buildx with OCI provenance (`mode=max`) and embedded SBOMs, and verifies runtime execution [.github/workflows/container-validate.yml:1-170]().
* **`container-release.yml`**: Triggers on `container-v*` tags or manual dispatches, verifies source commit ancestry against official npm releases, and dispatches downstream publishing pipelines [.github/workflows/container-release.yml:1-41]().

```mermaid
classDiagram
    class ContainerReleaseWorkflow {
        +container-release.yml
        +Verify source commit ancestry
        +Dispatch release backfill
    }
    class ContainerValidationJob {
        +container-validate.yml
        +Check .dockerignore exclusions
        +Buildx OCI image with SBOM
        +Verify image architecture
    }
    class ReleaseVersionVerifier {
        +verify-container-release-version.sh
        +Inspect package tags via gh api
        +Resolve latest/backfill status
    }
    class SBOMEnricher {
        +release-sbom.py
        +Enrich apko SPDX document
        +Inject purl and checksums
    }

    ContainerReleaseWorkflow --> ContainerValidationJob : triggers
    ContainerValidationJob --> ReleaseVersionVerifier : validates version
    ContainerValidationJob --> SBOMEnricher : generates SBOM
```
Sources: [.github/workflows/container-release.yml:1-41](), [.github/workflows/container-ci.yml:1-15](), [.github/workflows/container-validate.yml:1-170](), [docker/verify-container-release-version.sh:1-78](), [docker/wolfi/release-sbom.py:1-86]()

Sources: [.github/workflows/container-release.yml:1-41](), [.github/workflows/container-ci.yml:1-15](), [.github/workflows/container-validate.yml:1-170](), [docker/verify-container-release-version.sh:1-78](), [docker/wolfi/release-sbom.py:1-86]()

---

# Page: CI/CD, Release, and Distribution

# CI/CD, Release, and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/check-ci-results.mjs](.github/scripts/check-ci-results.mjs)
- [.github/scripts/select-ci-checks.mjs](.github/scripts/select-ci-checks.mjs)
- [.github/scripts/test-ci-selection.mjs](.github/scripts/test-ci-selection.mjs)
- [.github/scripts/test-verify-pr-source.mjs](.github/scripts/test-verify-pr-source.mjs)
- [.github/scripts/verify-pr-source.mjs](.github/scripts/verify-pr-source.mjs)
- [.github/workflows/node-ci.yml](.github/workflows/node-ci.yml)
- [.github/workflows/test-quality.yml](.github/workflows/test-quality.yml)
- [docs/ci.md](docs/ci.md)
- [sdk/typescript/TESTING.md](sdk/typescript/TESTING.md)
- [sdk/typescript/tests-ts/container-ci-workflow.test.ts](sdk/typescript/tests-ts/container-ci-workflow.test.ts)
- [sdk/typescript/tests-ts/skeleton.test.ts](sdk/typescript/tests-ts/skeleton.test.ts)
- [sdk/typescript/tests-ts/workflow-quality.test.ts](sdk/typescript/tests-ts/workflow-quality.test.ts)

</details>



This page provides an overview of the automation, testing, release, and distribution infrastructure for Codex Security. The system utilizes GitHub Actions workflows, Bun and pnpm monorepo tooling, automated container builds, and rigorous validation gates to ensure cross-platform compatibility, secure credential handling, and reproducible artifact distribution.

For detailed information, refer to the child pages covering CI pipelines, release automation, the GitHub Action package, testing infrastructure, and evaluation harnesses.

---

## 9.1. GitHub Actions CI Pipelines

The primary validation pipeline is defined in `.github/workflows/node-ci.yml`, which orchestrates change classification, static checks, native module compilation, multi-platform test shards, and security evaluation contracts [.github/workflows/node-ci.yml:1-161](). The workflow dynamically selects required checks based on the pull request diff using `.github/scripts/select-ci-checks.mjs` [.github/workflows/node-ci.yml:58-64]().

Key pipeline stages include:
* **classify changes**: Analyzes modified paths to determine required test matrices [.github/workflows/node-ci.yml:23-46]().
* **static-checks**: Runs TypeScript typechecking, formatting checks, and dependency lockfile audits [.github/workflows/node-ci.yml:86-133]().
* **native**: Compiles and caches native Rust modules via `native-artifacts.yml` [.github/workflows/node-ci.yml:134-145]().
* **test**: Executes sharded test suites across Linux, macOS, and Windows runners [.github/workflows/node-ci.yml:135-149]().

For deep technical details, see [GitHub Actions CI Pipelines](#9.1).

Sources: [.github/workflows/node-ci.yml:1-161](), [.github/scripts/select-ci-checks.mjs:1-175]().

## 9.2. Release Automation and Publishing

Release automation manages rolling release PRs, semantic version calculations, and secure artifact distribution. Publishing workflows enforce strict dependency verification and generate cryptographic provenance for npm packages and container images.

Releases are governed by instructions in `RELEASING.md` and executed via GitHub workflows that build packages, verify packaging integrity using `sdk/typescript/scripts/check-package.mjs`, and publish to registries with SLSA provenance [sdk/typescript/TESTING.md:66-82]().

For deep technical details, see [Release Automation and Publishing](#9.2).

Sources: [sdk/typescript/TESTING.md:66-82]().

## 9.3. GitHub Action

The `github-action/` package wraps the Codex Security CLI and SDK for consumption as a standard GitHub Action. It parses action inputs via `action.yml`, executes main runner workflows in `main.ts`, manages runtime resolution, and posts scan results back to pull requests as comments or SARIF uploads. The package bundles its output into `dist/index.cjs` for execution [.github/workflows/node-ci.yml:79-85]().

For deep technical details, see [GitHub Action](#9.3).

Sources: [.github/workflows/node-ci.yml:79-85]().

## 9.4. Testing Infrastructure

The testing architecture is centered around `sdk/typescript/tests-ts/`, leveraging Bun's test runner for high-performance test execution with sharding and randomized seeds [sdk/typescript/TESTING.md:33-120](). It incorporates dependency injection patterns for CLI and API integration tests, Python `pytest` suites for plugin validation, and isolated devcontainer configurations.

For deep technical details, see [Testing Infrastructure](#9.4).

Sources: [sdk/typescript/TESTING.md:1-140]().

## 9.5. Evaluation Harnesses

The `evals/` directory houses evaluation suites including the `triage-finding` Promptfoo suite (assertions, calibration datasets, SASTbench), secret-discovery, standard-time-budget, check-skills, and workflow-routing evals [sdk/typescript/TESTING.md:41](). These harnesses validate model response quality and execute automatically via the `eval-contracts` job in CI [.github/workflows/node-ci.yml:42]().

For deep technical details, see [Evaluation Harnesses](#9.5).

Sources: [.github/workflows/node-ci.yml:1-46](), [sdk/typescript/TESTING.md:33-42]().

---

## CI/CD and Distribution Entity Mapping

The following diagrams illustrate the relationship between workflow definitions, selection scripts, and release execution components within the codebase.

### CI Workflow Job Topology
```mermaid
graph TD
    classDef file fill:none,stroke:none;
    
    Workflow["node-ci.yml"] --> Classify["classify-changes job"]
    Classify --> Select["select-ci-checks.mjs"]
    Select --> Static["static-checks job"]
    Select --> Native["native job"]
    Native --> Package["package job"]
    Package --> Test["test shards"]
    
    subgraph "Sources"
        Workflow --- CIFile[".github/workflows/node-ci.yml"]
        Select --- SelectScript[".github/scripts/select-ci-checks.mjs"]
        Test --- TestDir["sdk/typescript/tests-ts/"]
    end
    
    class CIFile,SelectScript,TestDir file;
```
Sources: [.github/workflows/node-ci.yml:22-155](), [.github/scripts/select-ci-checks.mjs:70-132]().

### Release and Packaging Flow
```mermaid
graph LR
    classDef file fill:none,stroke:none;

    Source["TypeScript Source"] --> Build["pnpm build"]
    Build --> Pack["pnpm pack"]
    Pack --> Tarball["Release Tarball .tgz"]
    Tarball --> Check["check-package.mjs"]
    Check --> Publish["npm publish --provenance"]

    subgraph "Code Entities"
        Check --- CheckScript["sdk/typescript/scripts/check-package.mjs"]
        Publish --- TestFile["sdk/typescript/TESTING.md"]
    end

    class CheckScript,TestFile file;
```
Sources: [sdk/typescript/TESTING.md:54-82]().

---

# Page: GitHub Actions CI Pipelines

# GitHub Actions CI Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/audit-pnpm-lockfiles/action.yml](.github/actions/audit-pnpm-lockfiles/action.yml)
- [.github/actions/check-action-candidate/action.yml](.github/actions/check-action-candidate/action.yml)
- [.github/actions/download-native/action.yml](.github/actions/download-native/action.yml)
- [.github/actions/setup-tools/action.yml](.github/actions/setup-tools/action.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/scripts/check-ci-results.mjs](.github/scripts/check-ci-results.mjs)
- [.github/scripts/select-ci-checks.mjs](.github/scripts/select-ci-checks.mjs)
- [.github/scripts/test-ci-selection.mjs](.github/scripts/test-ci-selection.mjs)
- [.github/scripts/test-verify-pr-source.mjs](.github/scripts/test-verify-pr-source.mjs)
- [.github/scripts/verify-pr-source.mjs](.github/scripts/verify-pr-source.mjs)
- [.github/workflows/node-ci.yml](.github/workflows/node-ci.yml)
- [.github/workflows/test-quality.yml](.github/workflows/test-quality.yml)
- [.github/workflows/workflow-quality.yml](.github/workflows/workflow-quality.yml)
- [docker/wolfi/release-sbom.py](docker/wolfi/release-sbom.py)
- [docker/wolfi/tests/test_tokenizer_inventory.py](docker/wolfi/tests/test_tokenizer_inventory.py)
- [docker/wolfi/verify-public.py](docker/wolfi/verify-public.py)
- [docs/ci.md](docs/ci.md)
- [plugins/codex-security/mcp-app/tsconfig.json](plugins/codex-security/mcp-app/tsconfig.json)
- [sdk/typescript/TESTING.md](sdk/typescript/TESTING.md)
- [sdk/typescript/tests-ts/container-ci-workflow.test.ts](sdk/typescript/tests-ts/container-ci-workflow.test.ts)
- [sdk/typescript/tests-ts/skeleton.test.ts](sdk/typescript/tests-ts/skeleton.test.ts)
- [sdk/typescript/tests-ts/workflow-quality.test.ts](sdk/typescript/tests-ts/workflow-quality.test.ts)

</details>



## Purpose and Scope

This page documents the GitHub Actions continuous integration (CI) architecture for `openai/codex-security`, centered on the primary workflow pipeline defined in `.github/workflows/node-ci.yml` [/.github/workflows/node-ci.yml:1-161](). It covers change classification, check selection, execution job graphs, auxiliary quality workflows, Dependabot automation, and shared composite actions.

---

## 1. Job Graph and Pipeline Execution

The primary CI pipeline is defined in `.github/workflows/node-ci.yml` [/.github/workflows/node-ci.yml:1-161](). It triggers on pushes to `main`, pull request synchronization events, scheduled cron runs, and manual dispatches [/.github/workflows/node-ci.yml:5-13](). 

The pipeline begins with change classification (`classify-changes`) to dynamically determine which downstream jobs are required, minimizing redundant compute on documentation-only or isolated test changes [/.github/workflows/node-ci.yml:23-46]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Change Classifier"] --> B["Static Code Analysis"]
        B --> C["Native Module Build"]
        C --> D["Package Verification"]
        D --> E["Test Shards & Matrix"]
        E --> F["Final CI Gate"]
    end

    subgraph "Code Entity Space"
        G[".github/workflows/node-ci.yml: classify-changes"] --> H[".github/workflows/node-ci.yml: static-checks"]
        G --> I[".github/workflows/node-ci.yml: native"]
        I --> J[".github/workflows/node-ci.yml: package"]
        J --> K[".github/workflows/node-ci.yml: test shards"]
        K --> L[".github/workflows/node-ci.yml: ci"]
    end

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
    style I fill:none
    style J fill:none
    style K fill:none
    style L fill:none
```

### Key Pipeline Jobs

- **`classify-changes`**: Inspects Git diffs using `.github/scripts/select-ci-checks.mjs` and verifies PR source edits via `.github/scripts/verify-pr-source.mjs` [/.github/workflows/node-ci.yml:52-64](). Outputs boolean flags indicating whether source builds, container tests, package checks, or eval contracts are required [/.github/workflows/node-ci.yml:31-45]().
- **`static-checks`**: Sets up TypeScript tools [.github/actions/setup-tools](), installs locked dependencies, runs type checks, formatting inspections, and production dependency audits [/.github/workflows/node-ci.yml:86-133]().
- **`native`**: Calls `native-artifacts.yml` to compile or restore cached native Rust modules [.github/workflows/node-ci.yml:134-145]().
- **`package`**: Builds and inspects the npm distribution tarball [.github/workflows/node-ci.yml:151-161]().
- **Test Shards & Matrices**: Executes distributed test suites across Linux, macOS, and Windows (`windows-test`, `compatibility`) using Bun and pinned Node.js release lines [sdk/typescript/tests-ts/skeleton.test.ts:62-72]().
- **`ci` gate**: Acts as the required status check anchor that aggregates downstream results.

Sources: [/.github/workflows/node-ci.yml:1-161](), [sdk/typescript/tests-ts/skeleton.test.ts:62-72]()

---

## 2. CI Check Selection and PR Source Verification

To prevent unnecessary builds on documentation updates or trivial edits, the repository relies on programmatic change selection scripts.

```mermaid
graph TD
    subgraph "Natural Language Space"
        M["Pull Request Event"] --> N["Path Filtering"]
        N --> O["Matrix Optimization"]
        O --> P["Conditional Job Execution"]
    end

    subgraph "Code Entity Space"
        Q[".github/workflows/node-ci.yml"] --> R[".github/scripts/select-ci-checks.mjs"]
        R --> S[".github/scripts/verify-pr-source.mjs"]
        S --> T["classify-changes Outputs"]
    end

    style M fill:none
    style N fill:none
    style O fill:none
    style P fill:none
    style Q fill:none
    style R fill:none
    style S fill:none
    style T fill:none
```

### Selection Logic (`select-ci-checks.mjs`)
The script `select-ci-checks.mjs` categorizes modified file paths against regular expressions for documentation, ordinary source code, Python tests, SDK tests, action files, and evaluation harnesses [/.github/scripts/select-ci-checks.mjs:6-16](). 

- **Documentation-only changes**: Bypasses heavy SDK test suites, selecting only static checks and markdown linters [docs/ci.md:8-9]().
- **Targeted SDK tests**: If only top-level test modules under `sdk/typescript/tests-ts/` are modified, shards run while skipping container validation and plugin suites [docs/ci.md:12]().
- **Full qualification**: Edits to core build tooling, shared schemas, or product source trigger the complete compatibility and python matrices [docs/ci.md:16]().

Sources: [/.github/scripts/select-ci-checks.mjs:1-175](), [docs/ci.md:1-35]()

---

## 3. Workflow Quality and Test Quality Workflows

Aside from `node-ci`, dedicated workflows enforce quality gates across workflow definitions and test runner layouts.

- **`workflow-quality.yml`**: Runs `actionlint` for GitHub Actions syntax validation, `shellcheck` for shell script correctness, and `zizmor` for security vulnerability scanning of workflow configurations [/.github/workflows/workflow-quality.yml:11-46]().
- **`test-quality.yml`**: Evaluates shard-layout comparisons across operating systems (`ubuntu-latest`, `macos-latest`, `windows-latest`) and test execution matrices, ensuring test runtime stability and property-seed isolation [/.github/workflows/test-quality.yml:1-149]().

Sources: [/.github/workflows/workflow-quality.yml:1-46](), [/.github/workflows/test-quality.yml:1-149]()

---

## 4. Dependabot and Shared Composite Actions

Dependency updates are automated via Dependabot, while repetitive workflow steps are abstracted into shared composite actions.

### Dependabot Configuration (`dependabot.yml`)
Dependabot manages updates across npm ecosystems, Python requirements, GitHub Actions, Docker containers, Cargo, and Devcontainers [/.github/dependabot.yml:1-113](). It groups minor and patch updates for third-party dependencies while applying a 7-day security cooldown (excluding `@openai/*` packages) [/.github/dependabot.yml:14-40]().

### Composite Actions
- **`setup-tools`**: Configures pnpm, Bun, and caching dependencies.
- **`audit-pnpm-lockfiles`**: Installs Trivy [.github/actions/audit-pnpm-lockfiles:10-13](), generates CycloneDX SBOMs for MCP apps, evaluation tools, and embedding tokenizers, and fails on `HIGH` or `CRITICAL` vulnerabilities [.github/actions/audit-pnpm-lockfiles:14-34]().
- **`download-native`**: Prepares and restores prebuilt native Rust modules.

Sources: [/.github/dependabot.yml:1-113](), [/.github/actions/audit-pnpm-lockfiles:1-35]()

---

# Page: Release Automation and Publishing

# Release Automation and Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release-notes.md](.github/release-notes.md)
- [.github/release-pr-state.json](.github/release-pr-state.json)
- [.github/workflows/node-github-release.yml](.github/workflows/node-github-release.yml)
- [.github/workflows/node-release-cut.yml](.github/workflows/node-release-cut.yml)
- [.github/workflows/node-release-labels.yml](.github/workflows/node-release-labels.yml)
- [.github/workflows/node-release-pr.yml](.github/workflows/node-release-pr.yml)
- [.github/workflows/node-release.yml](.github/workflows/node-release.yml)
- [.github/workflows/validate-pr-title.yml](.github/workflows/validate-pr-title.yml)
- [RELEASING.md](RELEASING.md)
- [examples/github-actions/codex-security.yml](examples/github-actions/codex-security.yml)
- [github-action/package-lock.json](github-action/package-lock.json)
- [github-action/package.json](github-action/package.json)
- [sdk/typescript/scripts/fixtures/package-consumer.ts](sdk/typescript/scripts/fixtures/package-consumer.ts)
- [sdk/typescript/scripts/publish-github-release.mjs](sdk/typescript/scripts/publish-github-release.mjs)
- [sdk/typescript/scripts/release-automation.mjs](sdk/typescript/scripts/release-automation.mjs)
- [sdk/typescript/scripts/release-pr.mjs](sdk/typescript/scripts/release-pr.mjs)
- [sdk/typescript/scripts/smoke-package.mjs](sdk/typescript/scripts/smoke-package.mjs)
- [sdk/typescript/src/version.ts](sdk/typescript/src/version.ts)
- [sdk/typescript/tests-ts/action-release-workflow.test.ts](sdk/typescript/tests-ts/action-release-workflow.test.ts)
- [sdk/typescript/tests-ts/release-automation.test.ts](sdk/typescript/tests-ts/release-automation.test.ts)
- [sdk/typescript/tests-ts/release-pr.test.ts](sdk/typescript/tests-ts/release-pr.test.ts)
- [sdk/typescript/tests-ts/update-notice.test.ts](sdk/typescript/tests-ts/update-notice.test.ts)

</details>



This page covers the release automation, version calculation, release notes management, publishing pipelines, SLSA provenance, SBOM verification, package smoke checking, and operational governance defined in `RELEASING.md` for `openai/codex-security`.

---

## 1. Rolling Release PRs and Change Management

Codex Security uses rolling release pull requests to continuously aggregate merged changes into a prepared release candidate. The automation is coordinated by workflow definitions and scripted in `sdk/typescript/scripts/release-pr.mjs` and `sdk/typescript/scripts/release-automation.mjs`.

Pull request titles follow Conventional Commits (`<type>[optional scope][!]: <description>`) [RELEASING.md:23-27](). The title category determines whether a change is listed under Features, Fixes, Breaking Changes, or excluded entirely [RELEASING.md:41-50](). Breaking changes are identified via the `!` designator, a `BREAKING CHANGE:` footer, or the `breaking-change` label [sdk/typescript/scripts/release-pr.mjs:35-41]().

```mermaid
Title: "Release Plan Generation and Reconciliation Flow"

graph TD
    subcode ["Code Entity Space"]
        RP["sdk/typescript/scripts/release-pr.mjs"] --> H["readReleaseHistory()"]
        H --> CC["Conventional Commit Parser"]
        CC --> ISB["isBreakingChange()"]
        ISB --> NRV["nextReleaseVersion()"]
        NRV --> CRP["createReleasePlan()"]
        CRP --> RPR["reconcileReleasePullRequest()"]
    end

    subnl ["Natural Language Space"]
        PR["GitHub Pull Requests on main"] --> H
        RC["Rolling Release PR (release/next-*)"] --> RPR
    end

    classDef default stroke:#333,stroke-width:2px;
```
*Sources: `sdk/typescript/scripts/release-pr.mjs:1-140`(), `RELEASING.md:21-56`()*

The reconciler creates or updates a single ready-for-review proposal branch (`release/next-<base-version>`), updating version fields across `sdk/typescript/package.json`, `github-action/package.json`, and `github-action/package-lock.json` [RELEASING.md:106-125](). It never force-pushes, instead appending commits while preserving human-edited release notes sections [RELEASING.md:113-120]().

Sources: `sdk/typescript/scripts/release-pr.mjs:1-194`(), `RELEASING.md:21-125`()

---

## 2. Version Calculation and Release Notes Management

While the package remains on major version `0.x`, minor versions represent breaking changes and patch versions represent ordinary features or bug fixes [RELEASING.md:83-89](). Version calculation logic is implemented by `nextReleaseVersion()` in `sdk/typescript/scripts/release-pr.mjs:43-55`().

Release notes are managed inside `.github/release-notes.md` [.github/release-notes.md:1-27](). The file contains section markers (`<!-- release-section: highlights:start -->`, `<!-- release-section: upgrades:start -->`, etc.) that delineate generated change logs from human-authored highlights and upgrade migration notes [.github/release-notes.md:1-27](). State persistence for these sections is stored in `.github/release-pr-state.json` [.github/release-pr-state.json:1-14]().

```mermaid
Title: "Release Notes and State Architecture"

graph TD
    subcode ["Code Entity Space"]
        RNA["sdk/typescript/scripts/release-automation.mjs"] --> PNS["parseReviewedReleaseNotes()"]
        PNS --> VNR["validateReleaseNotes()"]
        RP["sdk/typescript/scripts/release-pr.mjs"] --> GNS["generateNoteSections()"]
        GNS --> URN["updateReleaseNotes()"]
        URN --> SPS[".github/release-pr-state.json"]
    end

    subnl ["Natural Language Space"]
        RN[".github/release-notes.md"] --> PNS
        RN --> VNR
    end

    classDef default stroke:#333,stroke-width:2px;
```
*Sources: `sdk/typescript/scripts/release-pr.mjs:79-173`(), `.github/release-notes.md:1-28`(), `.github/release-pr-state.json:1-14`()*

Sources: `sdk/typescript/scripts/release-pr.mjs:79-173`(), `.github/release-notes.md:1-28`(), `.github/release-pr-state.json:1-14`()

---

## 3. Release Workflows and GitHub Actions Pipelines

Publishing and verification are driven by specialized GitHub Actions workflows located in `.github/workflows/`:
- `node-release.yml`: Triggered on `npm-v*` push tags or workflow dispatch [.github/workflows/node-release.yml:1-8](). It performs release eligibility checks, verifies that the tag points to `main`, computes release modes (`publish` vs `recover`), validates `.github/release-notes.md`, signs Darwin binary artifacts, and runs production builds [.github/workflows/node-release.yml:22-150]().
- `node-github-release.yml`: Publishes verified GitHub releases, attaches SBOMs and archives, validates npm publication status, and coordinates container image releases [.github/workflows/node-github-release.yml:1-46]().
- `node-release-cut.yml`, `node-release-pr.yml`, and `node-release-labels.yml`: Automate rolling release PR creation, label management, and branch cuts.

```mermaid
Title: "Release Execution Pipeline Data Flow"

graph TD
    subcode ["Code Entity Space"]
        NR["node-release.yml"] --> EL["eligibility Job"]
        EL --> SD["sign-darwin Job"]
        EL --> RN["native Job"]
        RN --> NPM["npm Publish Step"]
        NPM --> GHR["node-github-release.yml"]
        GHR --> PGR["publishGitHubRelease()"]
    end

    subnl ["Natural Language Space"]
        TAG["npm-vX.Y.Z Git Tag"] --> NR
        GHR --> GHL["GitHub Release & Artifacts"]
    end

    classDef default stroke:#333,stroke-width:2px;
```
*Sources: `.github/workflows/node-release.yml:1-175`(), `.github/workflows/node-github-release.yml:1-46`()*

Sources: `.github/workflows/node-release.yml:1-175`(), `.github/workflows/node-github-release.yml:1-46`(), `sdk/typescript/tests-ts/release-automation.test.ts:1-192`()

---

## 4. Publishing, SLSA Provenance, SBOM Verification, and Smoke Tests

Once packages are published to npm and GitHub Releases, validation scripts ensure packaging integrity.

The package smoke check harness (`sdk/typescript/scripts/smoke-package.mjs`) unpacks the distribution tarball into an isolated temporary directory, verifies that CLI entrypoints resolve to absolute paths, tests nested deep scan worker execution (`smokeNestedDeepScanWorker`), and verifies MCP launcher bindings (`sdk/typescript/scripts/smoke-package.mjs:1-223`()).

```mermaid
Title: "Package Smoke Checking and Verification Architecture"

graph TD
    subcode ["Code Entity Space"]
        SP["sdk/typescript/scripts/smoke-package.mjs"] --> RA["resolveArchive()"]
        RA --> RUN["run() unpack & install"]
        RUN --> PF["pluginFiles() validation"]
        RUN --> SND["smokeNestedDeepScanWorker()"]
        SND --> MCP["MCP Launcher stdio IPC Check"]
    end

    subnl ["Natural Language Space"]
        TAR["Packed npm .tgz Tarball"] --> RA
        MCP --> VLD["Verified Bundle & Executable Integrity"]
    end

    classDef default stroke:#333,stroke-width:2px;
```
*Sources: `sdk/typescript/scripts/smoke-package.mjs:1-223`()*

Additionally, production dependency audits (`pnpm --dir sdk/typescript run audit:prod`) block publication if high or critical vulnerabilities are discovered in the locked dependency tree [RELEASING.md:76-81]().

Sources: `sdk/typescript/scripts/smoke-package.mjs:1-223`(), `RELEASING.md:76-81`()

---

# Page: GitHub Action

# GitHub Action

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release-notes.md](.github/release-notes.md)
- [.github/release-pr-state.json](.github/release-pr-state.json)
- [action.yml](action.yml)
- [examples/github-actions/codex-security.yml](examples/github-actions/codex-security.yml)
- [github-action/README.md](github-action/README.md)
- [github-action/dist/index.cjs](github-action/dist/index.cjs)
- [github-action/package-lock.json](github-action/package-lock.json)
- [github-action/package.json](github-action/package.json)
- [github-action/scripts/build.mjs](github-action/scripts/build.mjs)
- [github-action/scripts/check-metadata.ts](github-action/scripts/check-metadata.ts)
- [github-action/scripts/cli-integration.ts](github-action/scripts/cli-integration.ts)
- [github-action/src/inputs.ts](github-action/src/inputs.ts)
- [github-action/src/main.ts](github-action/src/main.ts)
- [github-action/src/reporting.ts](github-action/src/reporting.ts)
- [github-action/src/results.ts](github-action/src/results.ts)
- [github-action/src/runtime.ts](github-action/src/runtime.ts)
- [github-action/src/targets.ts](github-action/src/targets.ts)
- [github-action/tests/artifacts.test.ts](github-action/tests/artifacts.test.ts)
- [github-action/tests/bedrock-example.test.ts](github-action/tests/bedrock-example.test.ts)
- [github-action/tests/inputs.test.ts](github-action/tests/inputs.test.ts)
- [github-action/tests/main.test.ts](github-action/tests/main.test.ts)
- [github-action/tests/reporting.test.ts](github-action/tests/reporting.test.ts)
- [github-action/tests/results.test.ts](github-action/tests/results.test.ts)
- [github-action/tests/runtime.test.ts](github-action/tests/runtime.test.ts)
- [github-action/tests/targets.test.ts](github-action/tests/targets.test.ts)
- [sdk/typescript/src/git-remote.ts](sdk/typescript/src/git-remote.ts)

</details>



## Purpose and Scope

The `github-action/` package bridges the Codex Security TypeScript SDK/CLI and GitHub Actions workflows. It provides a composite or JavaScript-based GitHub Action wrapper that parses workflow inputs, prepares an isolated runtime environment (including Node.js dependencies, the pinned CLI, and sandbox checks), executes security scans across repositories or pull requests, analyzes findings against severity policies, uploads SARIF reports, and publishes workflow summary reports and step artifacts.

Sources: [github-action/package.json:1-41](), [github-action/src/main.ts:1-203]()

---

## Action Metadata and Inputs Parsing

The Action's metadata and input parameters are defined in `action.yml` and parsed via `parseInputs` in [github-action/src/inputs.ts:3-57](). The parser enforces strict typing, boundary checks, and mutual exclusivity constraints between options (e.g., ensuring `diff-base` is only supplied when `scope` is `diff`, and `max-time-hours` is only valid in `deep` scan mode).

```mermaid
graph TD
    A["WorkflowInputs"] --> B["parseInputs()"]
    B --> C["ScopeValidation"]
    B --> D["ModeValidation"]
    B --> E["CostAndBudgetParsing"]
    C --> F["scanArguments()"]
    D --> F
    E --> F
    F --> G["CLIInvocationArray"]

    subgraph CodeEntities
        B
        F
    end

    classDef default stroke:#000,fill:none;
```
*Figure 1: Input parsing and argument builder data flow bridging workflow inputs to CLI execution parameters.*

Sources: [github-action/src/inputs.ts:1-85]()

---

## Main Execution Flow

The primary entrypoint for the GitHub Action is `runAction` defined in [github-action/src/main.ts:54](). It orchestrates the end-to-end lifecycle of a workflow run: context resolution, target discovery, runtime environment setup, process execution of the pinned CLI, result analysis, and output reporting.

```mermaid
sequenceDiagram
    participant GH as "GitHubWorkflow"
    participant MA as "runAction()"
    participant IN as "parseInputs()"
    participant RT as "setupRuntime()"
    participant PR as "runProcess()"
    participant AN as "analyzeResults()"

    GH->>MA: Invoke Action
    MA->>IN: Parse action.yml inputs
    IN-->>MA: Return Inputs
    MA->>RT: setupRuntime()
    RT-->>MA: Return Runtime (paths, home, CLI)
    MA->>PR: Execute nodePath + cliPath + scanArguments
    PR-->>MA: ProcessResult (exit code, stdout)
    MA->>AN: analyzeResults()
    AN-->>MA: ScanResults (counts, policyStatus)
    MA->>GH: Set Action Outputs & Summary
```
*Figure 2: Sequence diagram depicting control flow through `runAction`, `setupRuntime`, `runProcess`, and `analyzeResults`.*

Sources: [github-action/src/main.ts:1-203](), [github-action/src/inputs.ts:1-85]()

---

## Runtime Resolution and Sandboxing

Runtime preparation is handled by [github-action/src/runtime.ts](), which sets up isolated configuration directories, verifies the Node.js environment, checks sandbox capabilities (such as Bubblewrap and AppArmor restrictions on Linux runners), and configures inference providers (`openai`, `amazon-bedrock`, `openrouter`, `fireworks`).

Sources: [github-action/src/runtime.ts:1-1](), [github-action/README.md:71-82]()

---

## Results Analysis, Reporting, and Artifacts

Once the security scan process completes, the results are analyzed via [github-action/src/results.ts]() to categorize findings by severity level (`critical`, `high`, `medium`, `low`, `informational`), evaluate the policy status against `fail-on-severity`, and determine SARIF upload readiness. Reporting modules ([github-action/src/reporting.ts]() and [github-action/src/artifacts.ts]()) construct GitHub step summaries, print console tables, and upload scan results and SARIF files using `@actions/artifact`.

Sources: [github-action/src/main.ts:1-10](), [github-action/src/results.ts:1-1](), [github-action/src/artifacts.ts:1-1]()

---

## Bundling and Testing Infrastructure

The Action package is bundled into a self-contained CommonJS artifact (`dist/index.cjs`) using esbuild via the build script [github-action/scripts/build.mjs](). 

Testing is divided into unit tests, input validation tests, and CLI integration tests. The CLI integration test suite ([github-action/scripts/cli-integration.ts]()) executes synthetic local scans against the locked CLI distribution or release candidates, validating that SARIF output files contain proper occurrence IDs and rule mappings without requiring active cloud connections.

```mermaid
graph TD
    subgraph TestHarness
        TI["cli-integration.ts"] --> CLI["bin/codex-security.mjs"]
        CLI --> SR["Scan Results (JSON)"]
        SR --> AR["analyzeResults()"]
        AR --> V["SARIF Validation & Occurrence IDs"]
    end

    subgraph TestFiles
        MT["tests/main.test.ts"]
        IT["tests/inputs.test.ts"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 3: Testing architecture illustrating integration checks between `cli-integration.ts`, `main.test.ts`, and result verification logic.*

Sources: [github-action/package.json:10-21](), [github-action/scripts/cli-integration.ts:1-112](), [github-action/tests/main.test.ts:1-130](), [github-action/tests/inputs.test.ts:1-107]()

---

## Example Workflows and Configurations

End-to-end usage examples demonstrate how to invoke Codex Security within GitHub Actions workflows, both for standard repository scans and pull request diffs using inference providers like Amazon Bedrock or OpenAI.

```yaml
name: Codex Security (Amazon Bedrock)
on:
  pull_request:
    types: [opened, reopened, synchronize, ready_for_review]
  workflow_dispatch:
jobs:
  scan:
    runs-on: ubuntu-24.04
    steps:
      - name: Set up Node.js
        uses: actions/setup-node@v7
        with:
          node-version: "24.21.0"
      - name: Check out the commit to scan
        uses: actions/checkout@v7
        with:
          fetch-depth: 0
          persist-credentials: false
      - name: Scan
        id: scan
        run: |
          codex-security scan "$GITHUB_WORKSPACE" --provider amazon-bedrock --mode standard
```
*Snippet 1: Simplified workflow snippet illustrating checkout and CLI scan invocation.*

Sources: [examples/github-actions/codex-security.yml:1-145](), [github-action/README.md:1-64]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bun-version](.bun-version)
- [.devcontainer/devcontainer-lock.json](.devcontainer/devcontainer-lock.json)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/install.sh](.devcontainer/install.sh)
- [.github/workflows/node-ci.yml](.github/workflows/node-ci.yml)
- [.github/workflows/test-quality.yml](.github/workflows/test-quality.yml)
- [.ona/README.md](.ona/README.md)
- [.ona/automations.yml](.ona/automations.yml)
- [.ona/devcontainer-lock.json](.ona/devcontainer-lock.json)
- [.ona/devcontainer.json](.ona/devcontainer.json)
- [evals/triage-finding/sastbench/assertions/sastbench-metrics.mts](evals/triage-finding/sastbench/assertions/sastbench-metrics.mts)
- [evals/triage-finding/types.ts](evals/triage-finding/types.ts)
- [sdk/typescript/TESTING.md](sdk/typescript/TESTING.md)
- [sdk/typescript/scripts/bun-test-timeout.mts](sdk/typescript/scripts/bun-test-timeout.mts)
- [sdk/typescript/scripts/run-ci-tests.mts](sdk/typescript/scripts/run-ci-tests.mts)
- [sdk/typescript/scripts/test-shards.mts](sdk/typescript/scripts/test-shards.mts)
- [sdk/typescript/scripts/update-test-timings.mts](sdk/typescript/scripts/update-test-timings.mts)
- [sdk/typescript/src/plugin-python-probe.ts](sdk/typescript/src/plugin-python-probe.ts)
- [sdk/typescript/tests-ts/api-file-profile-replay.test.ts](sdk/typescript/tests-ts/api-file-profile-replay.test.ts)
- [sdk/typescript/tests-ts/api-severity-rubric.test.ts](sdk/typescript/tests-ts/api-severity-rubric.test.ts)
- [sdk/typescript/tests-ts/compact-diff-scan.test.ts](sdk/typescript/tests-ts/compact-diff-scan.test.ts)
- [sdk/typescript/tests-ts/diff-rank-input.test.ts](sdk/typescript/tests-ts/diff-rank-input.test.ts)
- [sdk/typescript/tests-ts/finding-preview.test.ts](sdk/typescript/tests-ts/finding-preview.test.ts)
- [sdk/typescript/tests-ts/python-executable.test.ts](sdk/typescript/tests-ts/python-executable.test.ts)
- [sdk/typescript/tests-ts/sdk-scan-prompts.test.ts](sdk/typescript/tests-ts/sdk-scan-prompts.test.ts)
- [sdk/typescript/tests-ts/shell.test.ts](sdk/typescript/tests-ts/shell.test.ts)
- [sdk/typescript/tests-ts/skeleton.test.ts](sdk/typescript/tests-ts/skeleton.test.ts)
- [sdk/typescript/tests-ts/stopped-scan-results.test.ts](sdk/typescript/tests-ts/stopped-scan-results.test.ts)
- [sdk/typescript/tests-ts/support/python.ts](sdk/typescript/tests-ts/support/python.ts)
- [sdk/typescript/tests-ts/support/replay-worker-boundary.ts](sdk/typescript/tests-ts/support/replay-worker-boundary.ts)
- [sdk/typescript/tests-ts/support/shell.ts](sdk/typescript/tests-ts/support/shell.ts)
- [sdk/typescript/tests-ts/support/test-subprocess.ts](sdk/typescript/tests-ts/support/test-subprocess.ts)
- [sdk/typescript/tests-ts/test-shards.test.ts](sdk/typescript/tests-ts/test-shards.test.ts)
- [sdk/typescript/tests-ts/test-timings.test.ts](sdk/typescript/tests-ts/test-timings.test.ts)
- [sdk/typescript/tests-ts/workbench-nested-git-utf8.test.ts](sdk/typescript/tests-ts/workbench-nested-git-utf8.test.ts)
- [sdk/typescript/tests-ts/workbench-windows-compatibility.test.ts](sdk/typescript/tests-ts/workbench-windows-compatibility.test.ts)

</details>



## Purpose and Scope

The Codex Security test infrastructure provides a comprehensive framework to validate the TypeScript SDK, CLI commands, native Rust modules, and Python plugin scripts. It relies on **Bun** as the primary test runner for TypeScript/JavaScript modules, **pytest** for Python validation scripts, dependency injection (DI) for hermetic unit testing, automated test sharding and platform timing compensation for CI efficiency, and containerized development environments (`.devcontainer/` and `.ona/`).

---

## Test Suite Organization

The TypeScript test suite is housed in `sdk/typescript/tests-ts/`, accompanied by shared test helpers and fixture managers.

| Path / Component | Description |
| :--- | :--- |
| `sdk/typescript/tests-ts/*.test.ts` | Functional and unit test suites covering CLI operations, configuration resolution, diff parsing, and worker lifecycles. |
| `sdk/typescript/tests-ts/support/` | Shared testing support utilities including shell helpers (`shell.ts`), API event generators (`api-events.ts`), and temporary directories. |
| `sdk/typescript/tests-ts/cli-fixtures.ts` | CLI mocking utilities, stream interception, and synthetic credential dictionaries. |
| `sdk/typescript/tests-ts/plugin-root.ts` | Resolver for locating source versus bundled plugin runtimes during integration testing. |

**Sources:** [sdk/typescript/package.json:49-49](), [sdk/typescript/tests-ts/plugin-root.ts:1-20]()

---

## Bun Test Sharding and Timings

To optimize CI pipeline duration across Linux, macOS, and Windows runners, the test suite uses a dynamic sharding and file partitioning algorithm defined in `sdk/typescript/scripts/test-shards.mts` and executed via `sdk/typescript/scripts/run-ci-tests.mts`.

### Partitioning Algorithm
The partitioner (`partitionTests`) balances whole test files across a target number of shards using historical execution durations per platform (`test-timings.json`) [sdk/typescript/tests-ts/test-shards.test.ts:34-52](). Newly added test files without historical timing data are automatically distributed, while deleted files are ignored [sdk/typescript/tests-ts/test-shards.test.ts:54-71]().

**Test Sharding and Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        CIWorkflow["GitHub Actions CI"]
        TestRunner["Runner Shard Execution"]
    end

    subgraph "Code Entity Space"
        S["sdk/typescript/scripts/run-ci-tests.mts"] -- loads --> TS["sdk/typescript/scripts/test-shards.mts:partitionTests()"]
        TS -- reads --> TT["sdk/typescript/scripts/test-timings.json"]
        TS -- assigns --> F["Discovered .test.ts Files"]
        F -- executed by --> BT["bun test --shard"]
    end
```
**Sources:** [sdk/typescript/tests-ts/test-shards.test.ts:13-71](), [.github/workflows/test-quality.yml:41-91]()

---

## Dependency Injection Patterns for CLI and API Tests

To maintain hermetic unit tests that avoid external network calls and heavy live executions, the CLI and SDK use strict Dependency Injection (DI) patterns.

### `CliDependencies`
The CLI `main` entrypoint accepts an optional `dependencies` object, allowing test runners to mock internal services such as `CodexSecurity` creation, preflight checks, and environment probing.

```mermaid
graph TD
    subgraph "Natural Language Space"
        TestEnvironment["Test Environment"]
        MockStreams["Captured Output Streams"]
    end

    subgraph "Code Entity Space"
        T["tests-ts/cli-export.test.ts"] -- invokes --> M["src/cli.ts:main()"]
        F["tests-ts/cli-fixtures.ts:capture()"] -- injects --> S["stream: Pick<NodeJS.WriteStream>"]
        F -- injects --> D["dependencies: MainDependencies"]
        M -- uses --> S
        M -- uses --> D
        D -- overrides --> CS["createSecurity()"]
        D -- overrides --> FP["fakePreflight()"]
    end
```
**Sources:** [sdk/typescript/tests-ts/cli-fixtures.ts:17-137](), [sdk/typescript/tests-ts/cli-export.test.ts:44-67]()

### Key Test Support Utilities
*   **`capture(isTTY)`**: Intercepts `write` stream methods to assert buffered output without writing to actual TTY terminals [sdk/typescript/tests-ts/cli-fixtures.ts:123-137]().
*   **`SYNTHETIC_CREDENTIALS` & `REDACTED_CREDENTIALS`**: Dictionaries used to verify that export streams and logs properly scrub sensitive API keys and tokens [sdk/typescript/tests-ts/cli-fixtures.ts:19-121]().
*   **`completedEvents()`**: An asynchronous generator in `support/api-events.ts` that simulates Codex SDK `ThreadEvent` streams (`thread.started`, `turn.completed`) for scanning workflows [sdk/typescript/tests-ts/support/api-events.ts:48-64]().

**Sources:** [sdk/typescript/tests-ts/cli-fixtures.ts:19-137](), [sdk/typescript/tests-ts/support/api-events.ts:48-103]()

---

## Python pytest Suites

Python helper scripts located in `plugins/codex-security/scripts/` are tested using `pytest` and linted with `ruff`.

### Test Execution & Dependencies
*   **Dependencies**: Pinned test dependencies are declared in `plugins/codex-security/requirements-test.txt` [sdk/typescript/TESTING.md:127-131]().
*   **Configuration**: Settings for `pytest` and `ruff` are defined centrally in `plugins/codex-security/pyproject.toml` [sdk/typescript/TESTING.md:132-135]().
*   **Execution**: Tests load scripts directly from source without requiring an installed Python package distribution [sdk/typescript/TESTING.md:132-135]().

**Sources:** [sdk/typescript/TESTING.md:125-135]()

---

## Mutation and Property Tests

To verify robustness against regressions and input variations, the test pipeline incorporates property-based seeding and execution modes.

*   **Property Seeds**: CI workflows configure property test seeds via the `CODEX_SECURITY_PROPERTY_SEED` environment variable (using run numbers on main pushes or fixed seeds on pull requests) [.github/workflows/test-quality.yml:45-45]().
*   **Test Quality Workflows**: The `test-quality.yml` workflow executes expanded matrix shards across multiple operating systems to validate behavior under varied environmental conditions [.github/workflows/test-quality.yml:48-91]().

**Sources:** [.github/workflows/test-quality.yml:27-91]()

---

## Development Environments: `.devcontainer/` and `.ona/`

The codebase provides standardized containerized and automated development environments to ensure consistent test execution across host platforms.

### Devcontainer Configuration
The `.devcontainer/` directory defines a reproducible container setup using standard feature lockfiles:
*   **`devcontainer-lock.json`**: Pins container features including Docker-in-Docker, GitHub CLI, Node.js features, and Python features [.devcontainer/devcontainer-lock.json:1-24]().

### Ona Automations
The `.ona/` directory provides task configurations and automations (`automations.yml`) for local development flows, environment setup, and test runner tasks.

**Sources:** [.devcontainer/devcontainer-lock.json:1-24](), [.ona/automations.yml:1-1]()

---

# Page: Evaluation Harnesses

# Evaluation Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/secret-discovery/fixtures.mts](evals/secret-discovery/fixtures.mts)
- [evals/secret-discovery/test_discovery.mts](evals/secret-discovery/test_discovery.mts)
- [evals/secret-discovery/test_runtime.mts](evals/secret-discovery/test_runtime.mts)
- [evals/triage-finding/README.md](evals/triage-finding/README.md)
- [evals/triage-finding/assertions/github-rest-intake.mts](evals/triage-finding/assertions/github-rest-intake.mts)
- [evals/triage-finding/assertions/missing-input.mts](evals/triage-finding/assertions/missing-input.mts)
- [evals/triage-finding/assertions/output.mts](evals/triage-finding/assertions/output.mts)
- [evals/triage-finding/assertions/ticket-intake.mts](evals/triage-finding/assertions/ticket-intake.mts)
- [evals/triage-finding/assertions/triage-io.mts](evals/triage-finding/assertions/triage-io.mts)
- [evals/triage-finding/pnpm-workspace.yaml](evals/triage-finding/pnpm-workspace.yaml)
- [evals/triage-finding/promptfooconfig.calibration-smoke.yaml](evals/triage-finding/promptfooconfig.calibration-smoke.yaml)
- [evals/triage-finding/promptfooconfig.calibration.yaml](evals/triage-finding/promptfooconfig.calibration.yaml)
- [evals/triage-finding/promptfooconfig.yaml](evals/triage-finding/promptfooconfig.yaml)
- [evals/triage-finding/sastbench/promptfooconfig.sastbench.yaml](evals/triage-finding/sastbench/promptfooconfig.sastbench.yaml)
- [evals/triage-finding/sastbench/scripts/test-promptfoo-native-harness.mts](evals/triage-finding/sastbench/scripts/test-promptfoo-native-harness.mts)
- [evals/triage-finding/sastbench/scripts/test-sastbench-result.mts](evals/triage-finding/sastbench/scripts/test-sastbench-result.mts)
- [evals/triage-finding/scripts/generate-calibration-tests.mts](evals/triage-finding/scripts/generate-calibration-tests.mts)
- [evals/triage-finding/scripts/hydrate-calibration-repos.mts](evals/triage-finding/scripts/hydrate-calibration-repos.mts)
- [evals/triage-finding/scripts/runtime-vars.mts](evals/triage-finding/scripts/runtime-vars.mts)
- [evals/triage-finding/scripts/test-generate-calibration-tests.mts](evals/triage-finding/scripts/test-generate-calibration-tests.mts)
- [evals/triage-finding/scripts/test-hydrate-calibration-repos.mts](evals/triage-finding/scripts/test-hydrate-calibration-repos.mts)
- [evals/triage-finding/scripts/test-intake-assertions.mts](evals/triage-finding/scripts/test-intake-assertions.mts)
- [evals/triage-finding/scripts/test-promptfoo-runtime.mts](evals/triage-finding/scripts/test-promptfoo-runtime.mts)
- [evals/triage-finding/scripts/test-triage-io.mts](evals/triage-finding/scripts/test-triage-io.mts)
- [evals/triage-finding/scripts/test-triage-provider.mts](evals/triage-finding/scripts/test-triage-provider.mts)
- [evals/triage-finding/scripts/triage-provider.mts](evals/triage-finding/scripts/triage-provider.mts)
- [evals/triage-finding/tests/github-rest-intake.yaml](evals/triage-finding/tests/github-rest-intake.yaml)
- [evals/triage-finding/tests/input-types.yaml](evals/triage-finding/tests/input-types.yaml)
- [plugins/codex-security/tests/test_sarif_projection.py](plugins/codex-security/tests/test_sarif_projection.py)
- [sdk/typescript/tests-ts/provider-profile.test.ts](sdk/typescript/tests-ts/provider-profile.test.ts)

</details>



This leaf page documents the evaluation architecture under the `evals/` directory [evals/triage-finding/README.md:1-10](). It covers the `triage-finding` Promptfoo suite, assertions engine, calibration datasets, SASTbench integration, secret-discovery checks, workflow routing evaluations, and how `eval-contracts` execute within CI pipelines.

---

## 1. Overview of Evaluation Harnesses

The `evals/` directory houses testing suites that measure the accuracy, deterministic assertions, workflow routing, and contract adherence of Codex Security skills and agents. The primary suites include:
- `triage-finding`: Promptfoo evaluation harness validating `$codex-security:triage-finding` input source types and `triage-finding/v0` JSON outputs [evals/triage-finding/README.md:1-5]().
- Calibration datasets: Vulnerable and fixed commit pairs from open-source software paired with Promptfoo cases [evals/triage-finding/README.md:77-79]().
- SASTbench: Native Promptfoo harness evaluating precision, recall, and derived security metrics [evals/triage-finding/sastbench/scripts/test-promptfoo-native-harness.mts:32-75]().
- Secret-discovery and workflow-routing evals: Testing suites for secret detection mechanisms and routing logic.

```mermaid
graph TD
    sub-A["Promptfoo Configuration Files"]
    sub-B["Custom Assertions Engine"]
    sub-C["Calibration Repository Hydrator"]
    sub-D["Deterministic Test Suites"]

    sub-A -->|reads| sub-B
    sub-C -->|clones/checkouts| sub-D
    sub-B -->|validates JSON/YAML| sub-D

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: High-level architecture bridging Promptfoo configs to deterministic assertions.*

**Sources:**
- `evals/triage-finding/README.md:1-10`
- `evals/triage-finding/sastbench/scripts/test-promptfoo-native-harness.mts:32-75`

---

## 2. Triage-Finding Promptfoo Suite & Assertions

The `triage-finding` suite uses Promptfoo with the Codex SDK provider to evaluate assistant outputs against deterministic assertions [evals/triage-finding/README.md:1-7](). 

### Architecture and Data Flow
Promptfoo runs execute custom assertion scripts located in `evals/triage-finding/assertions/` [evals/triage-finding/README.md:63-70](). The core assertions include:
- `hasTriageJson` / `extractTriageResult`: Scans assistant outputs for fenced or raw JSON blocks conforming to `triage-finding/v0` [evals/triage-finding/assertions/output.mts:16-104]().
- `triage-io.mts`: Validates input order, `input_id`, `source_type`, verdict queues, contiguous rankings, and `$fix-finding` handoff behavior [evals/triage-finding/README.md:63-65](), [evals/triage-finding/scripts/test-triage-io.mts:24-153]().
- `github-rest-intake.mts`: Verifies GitHub source selection, REST endpoint paths, query parameters (`per_page=100`), and transport decisions [evals/triage-finding/README.md:69-75](), [evals/triage-finding/assertions/github-rest-intake.mts:15-189]().

```mermaid
graph TD
    sub-A["Promptfoo Model Output"] --> sub-B["extractTriageResult()"]
    sub-B --> sub-C["hasTriageJson()"]
    sub-C --> sub-D["triageIo() in triage-io.mts"]
    sub-D --> sub-E["Schema Validation /v0"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Data flow from raw LLM output to schema-validated triage results.*

**Sources:**
- `evals/triage-finding/README.md:63-75`
- `evals/triage-finding/assertions/output.mts:16-104`
- `evals/triage-finding/assertions/github-rest-intake.mts:15-189`
- `evals/triage-finding/scripts/test-triage-io.mts:24-153`

---

## 3. Calibration Datasets and Repository Hydration

The calibration dataset pairs vulnerable and fixed commits from public repositories to test model resilience [evals/triage-finding/README.md:77-79]().

### Hydration Mechanics
The repository hydrator script `hydrate-calibration-repos.mts` reads the calibration dataset, plans checkout jobs, and clones/fetches specific revisions into `artifacts/calibration-repos/` [evals/triage-finding/scripts/hydrate-calibration-repos.mts:15-117]().
- `ensureGitCheckout`: Initializes throwaway Git repositories, configures remotes, fetches requested commits with depth 1, and detaches HEAD [evals/triage-finding/scripts/hydrate-calibration-repos.mts:59-105]().
- It enforces strict directory checks, rejecting non-empty non-git directories to prevent data loss [evals/triage-finding/scripts/hydrate-calibration-repos.mts:70-75]().

```mermaid
graph TD
    sub-A["readCalibrationDataset()"] --> sub-B["plannedJobs()"]
    sub-B --> sub-C["ensureGitCheckout()"]
    sub-C --> sub-D["Git Fetch --depth 1"]
    sub-D --> sub-E["Checkout Detached FETCH_HEAD"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 3: Calibration dataset hydration data flow.*

**Sources:**
- `evals/triage-finding/README.md:77-79`
- `evals/triage-finding/scripts/hydrate-calibration-repos.mts:15-117`

---

## 4. SASTbench Integration and Metrics

SASTbench integration evaluates Codex Security on standard static analysis benchmark sets [evals/triage-finding/sastbench/scripts/test-promptfoo-native-harness.mts:10-75]().

### Derived Metrics and Evaluation Config
The Promptfoo configuration `promptfooconfig.sastbench.yaml` defines derived aggregate metrics [evals/triage-finding/sastbench/scripts/test-promptfoo-native-harness.mts:12-57]():
- `strict_precision`, `strict_recall`, `strict_f1`, `strict_f2`, `strict_mcc` [evals/triage-finding/sastbench/scripts/test-promptfoo-native-harness.mts:53-63]()
- `decided_coverage`, `true_positive_retention`, `unsafe_closure_rate` [evals/triage-finding/sastbench/scripts/test-promptfoo-native-harness.mts:64-68]()
- `strict_accuracy`: Computed as `(strict_tp + strict_tn) / max(positive_cases + negative_cases, 1)` [evals/triage-finding/sastbench/scripts/test-promptfoo-native-harness.mts:76-79]().

**Sources:**
- `evals/triage-finding/sastbench/scripts/test-promptfoo-native-harness.mts:10-79`

---

## 5. Secret-Discovery, Standard-Time-Budget, and Routing Evals

Additional evaluation suites validate specialized security capabilities:
- Secret-discovery evals (`evals/secret-discovery/`) test pattern matching and false-positive filtering for credential leaks.
- Standard-time-budget evals ensure scan tasks complete within allocated execution limits.
- Workflow-routing evals verify correct tool selection and argument construction across different repository hosting platforms.

**Sources:**
- `evals/triage-finding/README.md:1-5`

---

## 6. Continuous Integration (CI) and `eval-contracts` Execution

Evaluation contracts run in CI pipelines (such as `eval-contracts` and `node-ci.yml`) to ensure all assertions, prompt templates, and schema definitions remain valid [evals/triage-finding/README.md:25-31]().
- Deterministic checks run without model API calls using fixtures:
  ```bash
  (cd evals/triage-finding && node --run test:deterministic)
  ```
- Validation checks verify Promptfoo syntax and schema compliance before full evaluations execute [evals/triage-finding/README.md:35-40]().

**Sources:**
- `evals/triage-finding/README.md:25-40`

---

# Page: Examples and Sample Projects

# Examples and Sample Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-workflows.md](docs/agent-workflows.md)
- [docs/bedrock.md](docs/bedrock.md)
- [docs/plugin-connectors.md](docs/plugin-connectors.md)
- [examples/README.md](examples/README.md)
- [examples/github-actions/README.md](examples/github-actions/README.md)
- [examples/invoice-desk/README.md](examples/invoice-desk/README.md)
- [examples/invoice-desk/walkthrough.md](examples/invoice-desk/walkthrough.md)

</details>



## Purpose and Scope

The `examples/` directory and `docs/` guides provide practical reference implementations, deliberately vulnerable sample applications, continuous integration templates, and end-to-end workflow documentation for Codex Security. These assets demonstrate how to configure the CLI, integrate with cloud providers like Amazon Bedrock, execute local or automated scans, and manage finding lifecycles. 

For deep technical details on specific sample apps and walkthroughs, see [Sample Applications and Walkthroughs](#10.1). For comprehensive pipeline templates, connector setups, and configuration docs, see [Integration Guides](#10.2).

```mermaid
graph TD
    Root[""examples/ and docs/""] --> SampleApps[""Sample Applications""]
    Root --> CITemplates[""CI Integration Templates""]
    Root --> ConnectorDocs[""Connector & Agent Workflows""]
    
    SampleApps --> InvoiceDesk[""invoice-desk/app/server.mjs""]
    SampleApps --> NetSample[""network-reachability-sample/""]
    SampleApps --> CustomVal[""custom-validation/""]
    
    CITemplates --> GHAction[""examples/github-actions/codex-security.yml""]
    CITemplates --> AzurePipeline[""examples/azure-pipelines/""]
    
    ConnectorDocs --> AgentGuides[""docs/agent-workflows.md""]
    ConnectorDocs --> Connectors[""docs/plugin-connectors.md""]

    classDef default fill:none,stroke:none;
```
*Sources: [examples/README.md:1-13](), [docs/agent-workflows.md:1-13]()*

---

## 10.1 Sample Applications and Walkthroughs

Codex Security includes deliberately vulnerable synthetic applications and validation harnesses designed to test detection, triage, patching, and verification capabilities. The primary reference project is `invoice-desk`, which packages ten distinct seeded security scenarios inside a self-contained Node.js application (`examples/invoice-desk/app/server.mjs`) alongside automated behavior tests (`examples/invoice-desk/qa/app.test.mjs`) and CI regression workflows (`.github/workflows/invoice-desk-scan.yml`). Additional samples include `network-reachability-sample`, `custom-validation`, `normalized-import`, and `tenable-one` examples.

For a comprehensive breakdown of the synthetic applications, the step-by-step scan-to-patch walkthrough, and regression target configurations, see [Sample Applications and Walkthroughs](#10.1).

*Sources: [examples/README.md:3-12](), [examples/invoice-desk/README.md:1-50](), [examples/invoice-desk/walkthrough.md:1-40]*

---

## 10.2 Integration Guides

The documentation guides located in `docs/` cover agent capabilities, plugin connectors, project configuration schemas, third-party scanner imports, and secure execution environments. These guides explain how to leverage Amazon Bedrock (`docs/bedrock.md`), establish OIDC trust in CI pipelines, connect third-party platforms like Linear, GitHub, and Jira (`docs/plugin-connectors.md`), and execute prompt-driven security workflows (`docs/agent-workflows.md`).

For detailed instructions on configuring CI pipelines, setting up GitHub Actions or Azure Pipelines, and integrating external scanner reports, see [Integration Guides](#10.2).

```mermaid
graph TD
    NaturalLang[""Natural Language Request""] --> SkillExec[""plugins/codex-security/skills/security-scan/SKILL.md""]
    SkillExec --> CliExec[""sdk/typescript/src/cli.ts""]
    CliExec --> BedrockModel[""docs/bedrock.md (Amazon Bedrock)""]
    CliExec --> CloudPub[""docs/plugin-connectors.md (Cloud / Linear)""]

    classDef default fill:none,stroke:none;
```
*Sources: [docs/agent-workflows.md:30-45](), [docs/plugin-connectors.md:1-18](), [docs/bedrock.md:1-10]*

---

# Page: Sample Applications and Walkthroughs

# Sample Applications and Walkthroughs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/invoice-desk-target.mjs](.github/scripts/invoice-desk-target.mjs)
- [.github/scripts/invoice-desk-target.test.mjs](.github/scripts/invoice-desk-target.test.mjs)
- [.github/workflows/clean-merged-pr-caches.yml](.github/workflows/clean-merged-pr-caches.yml)
- [.github/workflows/invoice-desk-scan.yml](.github/workflows/invoice-desk-scan.yml)
- [.github/workflows/invoice-desk.yml](.github/workflows/invoice-desk.yml)
- [.github/zizmor.yml](.github/zizmor.yml)
- [docs/agent-workflows.md](docs/agent-workflows.md)
- [docs/bedrock.md](docs/bedrock.md)
- [docs/plugin-connectors.md](docs/plugin-connectors.md)
- [examples/README.md](examples/README.md)
- [examples/github-actions/README.md](examples/github-actions/README.md)
- [examples/invoice-desk/README.md](examples/invoice-desk/README.md)
- [examples/invoice-desk/walkthrough.md](examples/invoice-desk/walkthrough.md)
- [plugins/codex-security/references/core-scan.md](plugins/codex-security/references/core-scan.md)
- [plugins/codex-security/references/scan-prologue.md](plugins/codex-security/references/scan-prologue.md)
- [plugins/codex-security/references/security-guidance.md](plugins/codex-security/references/security-guidance.md)
- [plugins/codex-security/skills/security-scan/SKILL.md](plugins/codex-security/skills/security-scan/SKILL.md)
- [plugins/codex-security/skills/security-scan/references/desktop-scan.md](plugins/codex-security/skills/security-scan/references/desktop-scan.md)
- [sdk/typescript/src/custom-validation-prompt.ts](sdk/typescript/src/custom-validation-prompt.ts)
- [sdk/typescript/src/custom-validation.ts](sdk/typescript/src/custom-validation.ts)
- [sdk/typescript/tests-ts/custom-validation.test.ts](sdk/typescript/tests-ts/custom-validation.test.ts)
- [sdk/typescript/tests-ts/invoice-desk-workflow.test.ts](sdk/typescript/tests-ts/invoice-desk-workflow.test.ts)

</details>



## Purpose and Scope

This page documents the sample applications, testing fixtures, custom validation harnesses, and end-to-end continuous integration regression workflows included in Codex Security under `examples/` and associated CI configurations [examples/README.md:1-13](), [examples/invoice-desk/README.md:1-15](). These examples serve as QA regression targets, documentation walkthroughs for users integrating the TypeScript SDK/CLI, and functional templates for custom validation hooks and third-party scanner imports.

Sources: [examples/README.md:1-13](), [examples/invoice-desk/README.md:1-15]()

---

## Invoice Desk Sample Application and CI Regression Workflows

The `invoice-desk` sample application is a deliberately insecure, self-contained Node.js application used as an end-to-end regression target for Codex Security scans [examples/invoice-desk/README.md:1-11](). It exercises ten distinct vulnerability scenarios across loopback HTTP handling, in-memory storage, and workspace authorization boundaries without external database or cloud dependencies [examples/invoice-desk/README.md:24-38]().

### CI Scan Workflows

Automated regression scanning on GitHub Actions is defined in `.github/workflows/invoice-desk-scan.yml` and supported by helper scripts such as `.github/scripts/invoice-desk-target.mjs` [examples/invoice-desk/README.md:64-70](). The workflow targets either a scheduled main baseline or an active pull request head revision, establishing target integrity before invoking inference [examples/invoice-desk/README.md:83-99]().

```mermaid
graph TD
    A["GitHubWorkflowEvent"] -->|Trigger| B["resolveScanTarget [.github/scripts/invoice-desk-target.mjs:14-36]"]
    B -->|Check PR Eligibility| C["TargetJob [.github/workflows/invoice-desk-scan.yml:25-40]"]
    C -->|Output SHA & PR| D["CacheSetup [.github/workflows/invoice-desk-scan.yml:59-80]"]
    D -->|Restore NPM Cache| E["ScanJob [.github/workflows/invoice-desk-scan.yml:82-101]"]
    E -->|Isolate Source| F["invoice-desk-source.mjs [.github/workflows/invoice-desk-scan.yml:135-139]"]
    F -->|Inference Execution| G["CodexSecurityScan [.github/workflows/invoice-desk-scan.yml:149-163]"]
```
*Figure 1: Natural Language to Code Entity Mapping for Invoice Desk CI Regression Flow.*

Sources: [.github/workflows/invoice-desk-scan.yml:1-163](), [.github/scripts/invoice-desk-target.mjs:1-72](), [examples/invoice-desk/README.md:1-133]()

---

## Custom Validation Workflows

Codex Security supports custom validation integrations where external code or prompts supply evaluation predicates for scan candidates. The TypeScript module `sdk/typescript/src/custom-validation.ts` manages candidate output file generation, output directory security permissions (`chmod 0700`), and AJV-based response validation [sdk/typescript/src/custom-validation.ts:1-218](). Complementing this, `sdk/typescript/src/custom-validation-prompt.ts` builds strict system prompts and restricts available tools for validation tasks [sdk/typescript/src/custom-validation-prompt.ts:1-122]().

### Custom Validation Architecture

```mermaid
graph TD
    A["UserPrompt"] -->|Invoke| B["runCustomValidation [sdk/typescript/src/custom-validation.ts:194-205]"]
    B -->|Read Files| C["readScanFile [sdk/typescript/src/custom-validation.ts:208-214]"]
    B -->|Build Prompt| D["customDiscoveryPrompt [sdk/typescript/src/custom-validation-prompt.ts:90-122]"]
    D -->|Verify Hashes| E["source [sdk/typescript/src/custom-validation-prompt.ts:39-51]"]
    B -->|Write Status| F["writeCustomValidationStatus [sdk/typescript/src/custom-validation.ts:119-125]"]
    F -->|Persist JSON| G["writeJson [sdk/typescript/src/custom-validation.ts:84-117]"]
```
*Figure 2: Natural Language to Code Entity Mapping for Custom Validation Pipeline.*

Sources: [sdk/typescript/src/custom-validation.ts:1-218](), [sdk/typescript/src/custom-validation-prompt.ts:1-122](), [sdk/typescript/tests-ts/custom-validation.test.ts:1-51]()

---

## Network Reachability and Security Workflow Samples

Other sample projects under `examples/` provide configurations for specific deployment and analysis topologies:

| Sample Directory | Purpose and Key Characteristics |
| :--- | :--- |
| `examples/network-reachability-sample/` | Pairs identical vulnerable workers with differing security group and network ACL rules to contrast code-level findings with VPC reachability [examples/README.md:6-7](). |
| `examples/security-workflow-sample/` | Demonstrates agentic security analysis integration patterns and policy file organization. |
| `examples/custom-validation/` | Provides a local HTTP test harness demonstrating custom validation prompt integration [examples/README.md:7-8](). |
| `examples/github-actions/` & `examples/azure-pipelines/` | End-to-end CI templates using Amazon Bedrock OIDC authentication and SARIF upload steps [examples/README.md:8-10](). |

Sources: [examples/README.md:1-44](), [docs/agent-workflows.md:1-42]()

---

## Scanner Imports and Tenable One Integration

The platform includes adapters and import guides for ingesting third-party scanner outputs. The Tenable One integration guide (`docs/scanner-imports/tenable.md`) and associated CSV templates (`examples/findings.csv`, `examples/servicenow-avit-template.csv`) establish schemas for importing external findings into the local workbench or publishing them to Codex Security Cloud [examples/README.md:10-12]().

Sources: [examples/README.md:1-44](), [docs/plugin-connectors.md:60-70]()

---

# Page: Integration Guides

# Integration Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-workflows.md](docs/agent-workflows.md)
- [docs/bedrock.md](docs/bedrock.md)
- [docs/plugin-connectors.md](docs/plugin-connectors.md)
- [docs/scanner-imports/continuum.md](docs/scanner-imports/continuum.md)
- [docs/scanner-imports/semgrep.md](docs/scanner-imports/semgrep.md)
- [docs/scanner-imports/snyk.md](docs/scanner-imports/snyk.md)
- [docs/scanner-imports/sonar.md](docs/scanner-imports/sonar.md)
- [docs/scanner-imports/workbench.md](docs/scanner-imports/workbench.md)
- [examples/README.md](examples/README.md)
- [examples/github-actions/README.md](examples/github-actions/README.md)
- [examples/invoice-desk/README.md](examples/invoice-desk/README.md)
- [examples/invoice-desk/walkthrough.md](examples/invoice-desk/walkthrough.md)
- [sdk/typescript/docs/sdk.md](sdk/typescript/docs/sdk.md)
- [sdk/typescript/src/continuum-findings.ts](sdk/typescript/src/continuum-findings.ts)
- [sdk/typescript/src/external-import-contract.ts](sdk/typescript/src/external-import-contract.ts)
- [sdk/typescript/src/stored-finding-projection.ts](sdk/typescript/src/stored-finding-projection.ts)
- [sdk/typescript/tests-ts/cli-import-snyk.test.ts](sdk/typescript/tests-ts/cli-import-snyk.test.ts)
- [sdk/typescript/tests-ts/continuum-findings.test.ts](sdk/typescript/tests-ts/continuum-findings.test.ts)
- [sdk/typescript/tests-ts/semgrep-platform-collector.test.ts](sdk/typescript/tests-ts/semgrep-platform-collector.test.ts)

</details>



This page could not be generated properly.

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/project-configuration.md](docs/project-configuration.md)
- [plugins/codex-security/.mcp.json](plugins/codex-security/.mcp.json)
- [plugins/codex-security/mcp-app/src/deep-scan/executor.ts](plugins/codex-security/mcp-app/src/deep-scan/executor.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts](plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_parent_sandbox.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_parent_sandbox.ts)
- [plugins/codex-security/references/final-report.md](plugins/codex-security/references/final-report.md)
- [plugins/codex-security/scripts/finalize_scan_contract.py](plugins/codex-security/scripts/finalize_scan_contract.py)
- [plugins/codex-security/scripts/report_projection.py](plugins/codex-security/scripts/report_projection.py)
- [plugins/codex-security/scripts/workbench_cli.py](plugins/codex-security/scripts/workbench_cli.py)
- [plugins/codex-security/scripts/workbench_db.py](plugins/codex-security/scripts/workbench_db.py)
- [plugins/codex-security/scripts/workbench_native_indexes.py](plugins/codex-security/scripts/workbench_native_indexes.py)
- [plugins/codex-security/scripts/workbench_scan_history.py](plugins/codex-security/scripts/workbench_scan_history.py)
- [plugins/codex-security/scripts/workbench_target_state.py](plugins/codex-security/scripts/workbench_target_state.py)
- [plugins/codex-security/tests/test_finalize_scan_contract.py](plugins/codex-security/tests/test_finalize_scan_contract.py)
- [plugins/codex-security/tests/test_report_projection.py](plugins/codex-security/tests/test_report_projection.py)
- [plugins/codex-security/tests/test_windows_scan_local_files.py](plugins/codex-security/tests/test_windows_scan_local_files.py)
- [plugins/codex-security/tests/test_workbench_native_index_queries.py](plugins/codex-security/tests/test_workbench_native_index_queries.py)
- [plugins/codex-security/tests/test_workbench_scan_history.py](plugins/codex-security/tests/test_workbench_scan_history.py)
- [plugins/codex-security/tests/test_workbench_scan_history_queries.py](plugins/codex-security/tests/test_workbench_scan_history_queries.py)
- [sdk/typescript/README.md](sdk/typescript/README.md)
- [sdk/typescript/docs/cli.md](sdk/typescript/docs/cli.md)
- [sdk/typescript/schemas/project-config.schema.json](sdk/typescript/schemas/project-config.schema.json)
- [sdk/typescript/scripts/check-package.mjs](sdk/typescript/scripts/check-package.mjs)
- [sdk/typescript/src/api.ts](sdk/typescript/src/api.ts)
- [sdk/typescript/src/cli.ts](sdk/typescript/src/cli.ts)
- [sdk/typescript/src/contract.ts](sdk/typescript/src/contract.ts)
- [sdk/typescript/src/multiscan.ts](sdk/typescript/src/multiscan.ts)
- [sdk/typescript/src/project-config-schema.ts](sdk/typescript/src/project-config-schema.ts)
- [sdk/typescript/src/project-config.ts](sdk/typescript/src/project-config.ts)
- [sdk/typescript/src/runtime.ts](sdk/typescript/src/runtime.ts)
- [sdk/typescript/src/scan-settings.ts](sdk/typescript/src/scan-settings.ts)
- [sdk/typescript/tests-ts/api-runtime-storage.test.ts](sdk/typescript/tests-ts/api-runtime-storage.test.ts)
- [sdk/typescript/tests-ts/api.test.ts](sdk/typescript/tests-ts/api.test.ts)
- [sdk/typescript/tests-ts/cli-authentication.test.ts](sdk/typescript/tests-ts/cli-authentication.test.ts)
- [sdk/typescript/tests-ts/cli-patch.test.ts](sdk/typescript/tests-ts/cli-patch.test.ts)
- [sdk/typescript/tests-ts/cli-project-config.test.ts](sdk/typescript/tests-ts/cli-project-config.test.ts)
- [sdk/typescript/tests-ts/cli-scan-prompts.test.ts](sdk/typescript/tests-ts/cli-scan-prompts.test.ts)
- [sdk/typescript/tests-ts/cli-skills.test.ts](sdk/typescript/tests-ts/cli-skills.test.ts)
- [sdk/typescript/tests-ts/cli-verify-fix.test.ts](sdk/typescript/tests-ts/cli-verify-fix.test.ts)
- [sdk/typescript/tests-ts/cli-workbench.test.ts](sdk/typescript/tests-ts/cli-workbench.test.ts)
- [sdk/typescript/tests-ts/cli.test.ts](sdk/typescript/tests-ts/cli.test.ts)
- [sdk/typescript/tests-ts/contract.test.ts](sdk/typescript/tests-ts/contract.test.ts)
- [sdk/typescript/tests-ts/multiscan-checkout.test.ts](sdk/typescript/tests-ts/multiscan-checkout.test.ts)
- [sdk/typescript/tests-ts/multiscan-recovery.test.ts](sdk/typescript/tests-ts/multiscan-recovery.test.ts)
- [sdk/typescript/tests-ts/multiscan.test.ts](sdk/typescript/tests-ts/multiscan.test.ts)
- [sdk/typescript/tests-ts/package-tar-listing.test.ts](sdk/typescript/tests-ts/package-tar-listing.test.ts)
- [sdk/typescript/tests-ts/project-config.test.ts](sdk/typescript/tests-ts/project-config.test.ts)
- [sdk/typescript/tests-ts/runtime.test.ts](sdk/typescript/tests-ts/runtime.test.ts)
- [sdk/typescript/tests-ts/scan-resume.test.ts](sdk/typescript/tests-ts/scan-resume.test.ts)
- [sdk/typescript/tests-ts/workbench-scan-history.test.ts](sdk/typescript/tests-ts/workbench-scan-history.test.ts)

</details>



## Purpose and Scope
This page provides a comprehensive glossary of codebase-specific terms, jargon, abbreviations, and domain concepts used across the Codex Security TypeScript SDK, CLI, Python plugin scripts, Model Context Protocol (MCP) server, and persistent workbench layer. It maps high-level security concepts to their exact code implementations and data structures.

---

## 1. Scan Contracts and Findings

### Scan Contract
The canonical specification and structural requirements governing scan output artifacts, including `scan-manifest.json`, finding schemas, and coverage validation.
* **Code Pointer:** `[sdk/typescript/src/contract.ts:1-50]()`
* **Sources:** `[sdk/typescript/src/contract.ts:1-50]()`

### Sealed Scan
A finalized, immutable scan state where the manifest is cryptographically hashed, verified, and sealed against further modification.
* **Code Pointer:** `[plugins/codex-security/scripts/finalize_scan_contract.py:40-60]()`
* **Sources:** `[plugins/codex-security/scripts/finalize_scan_contract.py:40-60]()`

### Occurrence ID
A unique, persistent identifier generated per vulnerability instance found during scan execution, enabling stable tracking across triage and remediation cycles.
* **Code Pointer:** `[plugins/codex-security/scripts/workbench_db.py:165-170]()`
* **Sources:** `[plugins/codex-security/scripts/workbench_db.py:165-170]()`

### Fingerprint
A derived hash combining the Target ID, Rule ID, Anchor, and instance characteristics to maintain stable finding tracking across code refactoring and subsequent scans.
* **Code Pointer:** `[sdk/typescript/_bundled_plugin/references/scan-contract.md:53-57]()`
* **Sources:** `[sdk/typescript/_bundled_plugin/references/scan-contract.md:53-57]()`

### Coverage Document
An artifact detailing the exact files, directories, paths, and scope limitations successfully analyzed versus excluded during a scan run.
* **Code Pointer:** `[sdk/typescript/src/cli.ts:78-78]()`
* **Sources:** `[sdk/typescript/src/cli.ts:78-78]()`

---

## 2. Persistence and Workspaces

### Workbench
The persistent SQLite state layer holding workspaces, scan history, finding triage states, remediation records, and feedback metrics.
* **Code Pointer:** `[plugins/codex-security/scripts/workbench_db.py:1-25]()`
* **Sources:** `[plugins/codex-security/scripts/workbench_db.py:1-25]()`

### Workspace
A project-scoped logical grouping within the workbench database that segregates distinct codebases, repositories, or checkouts.
* **Code Pointer:** `[plugins/codex-security/scripts/workbench_db.py:60-65]()`
* **Sources:** `[plugins/codex-security/scripts/workbench_db.py:60-65]()`

### Repository Generation
A version-controlled iteration or snapshot identifier tracking changes in target repository structure and worktree identity over time.
* **Code Pointer:** `[plugins/codex-security/scripts/workbench_target_state.py:151-157]()`
* **Sources:** `[plugins/codex-security/scripts/workbench_target_state.py:151-157]()`

---

## 3. Execution Modes and Campaigns

### Deep Scan
An exhaustive, multi-pass analysis mode providing higher recall via iterative sub-agent prompting, verification, and artifact validation.
* **Code Pointer:** `[sdk/typescript/src/api.ts:121-126]()`
* **Sources:** `[sdk/typescript/src/api.ts:121-126]()`

### Component Scan
Scans targeted at distinct subdirectories, packages, or architectural boundaries within a larger monolithic repository.
* **Code Pointer:** `[README.md:21-22]()`
* **Sources:** `[README.md:21-22]()`

### Multiscan Campaign
An engine coordinating bulk, parallel scans across multiple disparate repositories using inventory lists and worker pools.
* **Code Pointer:** `[sdk/typescript/tests-ts/cli.test.ts:169-202]()`
* **Sources:** `[sdk/typescript/tests-ts/cli.test.ts:169-202]()`

### Ledger
The `results.jsonl` persistence log recording progress, token usage, and results during multiscan campaigns and session polling.
* **Code Pointer:** `[sdk/typescript/tests-ts/support/json.js:1-5]()`
* **Sources:** `[sdk/typescript/tests-ts/support/json.js:1-5]()`

### Supervisor Lock
File-based synchronization locks preventing race conditions in parallel multi-process scans and campaign execution.
* **Code Pointer:** `[plugins/codex-security/scripts/workbench_db.py:192-213]()`
* **Sources:** `[plugins/codex-security/scripts/workbench_db.py:192-213]()`

---

## 4. Security Infrastructure and Sandboxing

### Credential Home
An isolated configuration directory (`.codex-home`) storing authentication tokens, keys, and provider state securely away from user repositories.
* **Code Pointer:** `[sdk/typescript/docs/cli.md:130-135]()`
* **Sources:** `[sdk/typescript/docs/cli.md:130-135]()`

### Protected Root
Security boundaries preventing the scanner from writing output files or modifying assets within sensitive parent paths.
* **Code Pointer:** `[sdk/typescript/tests-ts/api.test.ts:58-58]()`
* **Sources:** `[sdk/typescript/tests-ts/api.test.ts:58-58]()`

### Parent Sandbox
The controlled execution environment and privilege containment configuration managed by the deep scan coordinator.
* **Code Pointer:** `[plugins/codex-security/mcp-app/tests/support/fake-codex-fixture.ts:30-32]()`
* **Sources:** `[plugins/codex-security/mcp-app/tests/support/fake-codex-fixture.ts:30-32]()`

### Permission Profile
Security profiles (such as read-only or restricted subagent profiles) enforced during deep scan worker execution.
* **Code Pointer:** `[plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts:28-32]()`
* **Sources:** `[plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts:28-32]()`

---

## 5. Workflow and Integration Concepts

### Handoff
Serialization mechanisms transferring state or context between MCP servers and workbench processes.
* **Code Pointer:** `[plugins/codex-security/scripts/workbench_db.py:58-58]()`
* **Sources:** `[plugins/codex-security/scripts/workbench_db.py:58-58]()`

### Source Key
Identifiers tracking external scanner origins (such as Semgrep or Snyk) during findings import and normalization.
* **Code Pointer:** `[sdk/typescript/src/cli.ts:131-158]()`
* **Sources:** `[sdk/typescript/src/cli.ts:131-158]()`

### Private Inbox
Secure, permission-restricted directories used to stage and ingest asynchronous scan submissions and local imports.
* **Code Pointer:** `[sdk/typescript/src/runtime.ts:140-150]()`
* **Sources:** `[sdk/typescript/src/runtime.ts:140-150]()`

### Saved Submission
Recorded payloads of external imports or cloud publications kept for resumption and audit.
* **Code Pointer:** `[sdk/typescript/src/api.ts:134-138]()`
* **Sources:** `[sdk/typescript/src/api.ts:134-138]()`

### Knowledge Base
Curated architecture, design, and security guidance files loaded to inform model prompts and policy generation.
* **Code Pointer:** `[sdk/typescript/src/knowledge-base.ts:189-194]()`
* **Sources:** `[sdk/typescript/src/knowledge-base.ts:189-194]()`

---

## 6. Ecosystem and Delivery Artifacts

### Daybreak
Opt-in feature flag and entitlement for advanced Trusted Access for Cyber capabilities.
* **Code Pointer:** `[sdk/typescript/src/cli.ts:7-7]()`
* **Sources:** `[sdk/typescript/src/cli.ts:7-7]()`

### SASTbench
Calibration and evaluation dataset suites used in eval harnesses to test triage and detection accuracy.
* **Code Pointer:** `[README.md:99-102]()`
* **Sources:** `[README.md:99-102]()`

### Native Artifact
Platform-specific compiled binaries or assets (such as Rust native modules) bundled with the extension or plugin.
* **Code Pointer:** `[sdk/typescript/scripts/check-package.mjs:1-29]()`
* **Sources:** `[sdk/typescript/scripts/check-package.mjs:1-29]()`

### plugin-files.json
The manifest enumerating all file paths required to bundle and distribute the Codex Security plugin.
* **Code Pointer:** `[sdk/typescript/scripts/check-package.mjs:37-41]()`
* **Sources:** `[sdk/typescript/scripts/check-package.mjs:37-41]()`

### MCP App
The Model Context Protocol server integration providing artifact tools, resources, and workbench bridging.
* **Code Pointer:** `[plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts:1-69]()`
* **Sources:** `[plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts:1-69]()`

### cs_artifacts
Dedicated local HTTP or IPC endpoints/servers exposed to serve artifacts securely to workers.
* **Code Pointer:** `[plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts:149-149]()`
* **Sources:** `[plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts:149-149]()`

---

## Implementation Diagrams

### Diagram 1: Natural Language Space to Code Entity Space - Scan Execution
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLScan[""Run a Deep Scan with Policy""]
    end

    subgraph "CodeEntitySpace"
        ClassCodexSec[""Class: CodexSecurity in sdk/typescript/src/api.ts""]
        RunMethod[""Method: run()""]
        Preflight[""Method: preflight()""]
        Target[""Function: normalizeTarget()""]

        ClassCodexSec --> RunMethod
        RunMethod --> Preflight
        RunMethod --> Target
    end

    NLScan -.-> RunMethod
```
**Sources:** `[sdk/typescript/src/api.ts:210-242]`, `[sdk/typescript/src/targets.ts:73-73]`

### Diagram 2: Natural Language Space to Code Entity Space - Persistence & Triage
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLTriage[""Triage Finding and Inspect History""]
    end

    subgraph "CodeEntitySpace"
        WorkbenchDB[""Script: workbench_db.py""]
        NativeIndexes[""Script: workbench_native_indexes.py""]
        TableOccurrences[""Table: finding_occurrences""]
        TableTriage[""Table: finding_triage""]

        WorkbenchDB --> TableOccurrences
        WorkbenchDB --> TableTriage
        NativeIndexes --> TableOccurrences
    end

    NLTriage -.-> WorkbenchDB
```
**Sources:** `[plugins/codex-security/scripts/workbench_db.py:2-23]`, `[plugins/codex-security/scripts/workbench_native_indexes.py:75-80]`

---

## Summary of Core Code Jargon

| Term | Domain | Code Reference |
| :--- | :--- | :--- |
| **Scan Contract** | Artifacts | `[sdk/typescript/src/contract.ts:1-50]()` |
| **Workbench** | Persistence | `[plugins/codex-security/scripts/workbench_db.py:1-25]()` |
| **Credential Home** | Security | `[sdk/typescript/docs/cli.md:130-135]()` |
| **Multiscan Campaign** | Execution | `[sdk/typescript/tests-ts/cli.test.ts:169-202]()` |
| **plugin-files.json** | Packaging | `[sdk/typescript/scripts/check-package.mjs:37-41]()` |

**Sources:** `[sdk/typescript/src/contract.ts:1-50]`, `[plugins/codex-security/scripts/workbench_db.py:1-25]`, `[sdk/typescript/scripts/check-package.mjs:37-41]`