<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex-security · page 1 Overview · fetched 2026-11-22 -->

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

