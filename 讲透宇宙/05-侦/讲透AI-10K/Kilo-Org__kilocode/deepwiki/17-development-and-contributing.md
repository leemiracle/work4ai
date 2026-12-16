<!-- source: DeepWiki mcp.deepwiki.com · repo Kilo-Org/kilocode · page 17 Development and Contributing · fetched 2026-11-19 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [nix/bun.nix](nix/bun.nix)
- [packages/containers/bun-node/Dockerfile](packages/containers/bun-node/Dockerfile)
- [packages/kilo-docs/pages/contributing/development-environment.md](packages/kilo-docs/pages/contributing/development-environment.md)
- [packages/kilo-docs/pages/contributing/index.md](packages/kilo-docs/pages/contributing/index.md)
- [packages/kilo-jetbrains/script/sbom.ts](packages/kilo-jetbrains/script/sbom.ts)
- [packages/kilo-vscode/tests/setup/worker-url.ts](packages/kilo-vscode/tests/setup/worker-url.ts)
- [packages/kilo-vscode/tests/unit/project-state-handlers.test.ts](packages/kilo-vscode/tests/unit/project-state-handlers.test.ts)
- [packages/kilo-vscode/tests/unit/speech-to-text-prewarm.test.ts](packages/kilo-vscode/tests/unit/speech-to-text-prewarm.test.ts)
- [packages/kilo-vscode/webview-ui/agent-manager/project/state-handlers.ts](packages/kilo-vscode/webview-ui/agent-manager/project/state-handlers.ts)
- [packages/kilo-vscode/webview-ui/src/components/speech-to-text/SpeechToTextPrewarm.tsx](packages/kilo-vscode/webview-ui/src/components/speech-to-text/SpeechToTextPrewarm.tsx)
- [packages/opencode/script/kilocode/sbom.ts](packages/opencode/script/kilocode/sbom.ts)
- [packages/opencode/test/kilocode/sbom.test.ts](packages/opencode/test/kilocode/sbom.test.ts)
- [script/kilocode/bun-probe.test.ts](script/kilocode/bun-probe.test.ts)
- [script/kilocode/bun-probe.ts](script/kilocode/bun-probe.ts)
- [script/kilocode/bun.json](script/kilocode/bun.json)
- [script/kilocode/bun.test.ts](script/kilocode/bun.test.ts)
- [script/kilocode/bun.ts](script/kilocode/bun.ts)
- [script/kilocode/sbom-products.test.ts](script/kilocode/sbom-products.test.ts)
- [script/kilocode/sbom.test.ts](script/kilocode/sbom.test.ts)
- [script/kilocode/sbom.ts](script/kilocode/sbom.ts)
- [script/kilocode/sbom/deps.ts](script/kilocode/sbom/deps.ts)
- [script/kilocode/sbom/manifest.ts](script/kilocode/sbom/manifest.ts)
- [script/kilocode/sbom/model.ts](script/kilocode/sbom/model.ts)
- [script/kilocode/sbom/validate.ts](script/kilocode/sbom/validate.ts)

</details>



This page serves as a high-level orientation guide for contributors to the `kilocode` repository. It covers local development setup, prerequisites, monorepo structure, and high-level summaries of the build system, Nix environment, CI/CD pipeline, release process, testing, and upstream merge workflows. For exhaustive technical details, refer to the child pages: [Build System](#17.1), [Nix Build Environment](#17.2), [CI/CD Pipeline](#17.3), [Versioning and Releases](#17.4), [Testing Infrastructure](#17.5), and [Upstream Merge Process](#17.6).

Sources: [`CONTRIBUTING.md:1-179`]() , [`packages/kilo-docs/pages/contributing/development-environment.md:1-168`]()

---

## Prerequisites

Contributing to `kilocode` requires specific tool versions managed by the workspace configuration and build scripts.

| Tool | Purpose | Requirements & Notes |
| :--- | :--- | :--- |
| **Bun** | Package manager, runtime, bundler | Exactly version `1.4.4` (`Bun.revision` `38afee6c84fcf48c0edb2466aa4b27d287a59c30`). [`CONTRIBUTING.md:21-52`]() |
| **Java 21** | JetBrains plugin compilation and typechecks | Required for building and testing `@kilocode/kilo-jetbrains`. Install via SDKMAN (`21-tem`). [`CONTRIBUTING.md:22-36`]() |
| **Git** | Version control | Required for worktree management, snapshots, and upstream merges. |
| **Node.js** | Extension packaging & tool execution | Version `24.22.1` or newer recommended for running global npm commands to fetch pinned tools. [`CONTRIBUTING.md:44-50`]() |

Sources: [`CONTRIBUTING.md:19-53`]() , [`packages/kilo-docs/pages/contributing/development-environment.md:14-22`]()

---

## Monorepo Structure and Architecture

The codebase is structured as a Bun workspace monorepo utilizing Turborepo (`turbo.json`) for task orchestration across workspace packages.

| Directory | Package Name | Role / Purpose |
| :--- | :--- | :--- |
| `packages/opencode/` | `@kilocode/cli` | Core backend: AI agent runtime, local HTTP/SSE server, TUI (`[packages/opencode/src/index.ts]()`) |
| `packages/sdk/js/` | `@kilocode/sdk` | Generated TypeScript SDK for the local server API (`[packages/sdk/js/]()`) |
| `packages/kilo-vscode/` | `kilo-code` | VS Code extension, webview UI, and Agent Manager (`[packages/kilo-vscode/]()`) |
| `packages/kilo-jetbrains/` | `@kilocode/kilo-jetbrains` | IntelliJ Platform plugin with split backend/frontend modules (`[packages/kilo-jetbrains/]()`) |
| `packages/kilo-ui/` | `@kilocode/kilo-ui` | Shared SolidJS UI component libraries (`[packages/kilo-ui/]()`) |
| `script/` | N/A | Repository-level build, SBOM, test, and upstream merge scripts (`[script/kilocode/bun.ts]()`) |

### Diagram: Development Architecture — Interfaces to Code Entities

```mermaid
flowchart TD
  subgraph "Natural Language Space (Interfaces)"
    VSCE["kilo-code (VS Code Extension)"]
    JB["kilo-jetbrains (IntelliJ Plugin)"]
    TUI["TUI CLI Interface"]
  end

  subgraph "Code Entity Space (Core Logic)"
    CLI["@kilocode/cli (packages/opencode/src/index.ts)"]
    SDK["@kilocode/sdk (packages/sdk/js/)"]
    UI["@kilocode/kilo-ui (packages/kilo-ui/)"]
  end

  subgraph "Build & Tooling"
    Gen["script/generate.ts (SDK Generator)"]
    Bld["packages/opencode/script/build.ts (CLI Build Script)"]
  end

  VSCE -- "Connects via REST + SSE" --> SDK
  JB -- "Connects via RPC + HTTP" --> SDK
  TUI -- "Runs in-process with" --> CLI
  SDK -- "Generated from" --> CLI
  Gen -- "Updates" --> SDK
  Bld -- "Builds standalone binary" --> CLI
  CLI -- "Uses Shared UI Components" --> UI
```
Sources: [`CONTRIBUTING.md:48-64`]() , [`packages/opencode/script/build.ts:1-113`]()

---

## Getting Started and Development Workflow

To initialize your development workspace, install dependencies and launch the local environment:

```bash
# Clone and install dependencies
git clone https://github.com/Kilo-Org/kilocode.git
cd kilocode
bun install

# Run the local CLI / TUI in dev mode
bun dev

# Build and launch the VS Code extension in an isolated instance
bun run extension
bun run extension:isolated
```

Common verification checks from the repository root:
```bash
bun run lint
bun run typecheck
```

For backend API validation, start the server locally (`[packages/opencode/src/server/]()`) and inspect endpoints using `curl` or SDK clients, then regenerate the SDK via `./script/generate.ts` if server routes change [`CONTRIBUTING.md:84-92`]().

Sources: [`CONTRIBUTING.md:56-146`]() , [`packages/kilo-docs/pages/contributing/development-environment.md:23-168`]()

---

## Build System Overview

The build pipeline manages Bun-compiled CLI binaries targeting multiple operating systems, architectures, musl/glibc ABIs, and baseline CPU configurations. It stages embedded assets like tree-sitter WASMs, bundled console applications, and Bubblewrap (`bwrap`) sandbox binaries. 

For full details on Turbo workspaces, esbuild configurations, and caching policies, see [Build System](#17.1).

Sources: [`packages/opencode/script/build.ts:36-113`]() , [`script/kilocode/bun.ts:1-126`]()

---

## Nix Build Environment

The repository provides a Nix flake (`flake.nix`) ensuring reproducible builds and development shells (`devShells`). It defines helper scripts (`kilo-dev`, `kilo-install`, `kilo-bin`), node_modules derivations, and strict integrity checks via `hashes.json`.

For setup instructions and derivation structures, see [Nix Build Environment](#17.2).

Sources: [`nix/bun.nix:1-52`]()

---

## CI/CD Pipeline

GitHub Actions workflows under `.github/workflows/` orchestrate continuous integration and delivery. These workflows handle automated testing, type-checking, visual regression verification, documentation builds, CodeQL scans, and multi-target publishing.

For workflow files and runner definitions, see [CI/CD Pipeline](#17.3).

Sources: [`.github/workflows/publish.yml:78-128`]()

---

## Versioning and Releases

Releases are driven by changesets (`bunx changeset add`) and automated publishing scripts (`script/publish.ts`). The pipeline handles version bumping, changelog generation, and distribution to npm, Docker Hub (GHCR), AUR, Homebrew formulae, VS Code VSIX marketplace, and JetBrains plugin repositories.

For release channels and publishing steps, see [Versioning and Releases](#17.4).

Sources: [`CONTRIBUTING.md:123-127`]() , [`packages/kilo-docs/pages/contributing/index.md:65-90`]()

---

## Testing Infrastructure

Tests are organized per package and executed via Bun's native test runner (`bun test`). The testing suite incorporates CLI subprocess test fixtures, HTTP API exercise harnesses, Playwright visual regression checks, Storybook component tests, and the `http-recorder` cassette framework.

For package test execution rules, see [Testing Infrastructure](#17.5).

Sources: [`CONTRIBUTING.md:80-90`](), [`packages/kilo-vscode/tests/unit/project-state-handlers.test.ts:1-45`]()

---

## Upstream Merge Process

Because `kilocode` builds on top of upstream `opencode`, synchronization scripts (`script/upstream/`) manage upstream merges. Kilo-specific modifications within shared source files are protected using `// kilocode_change` annotations and automated checks (`script/check-opencode-annotations.ts`).

### Diagram: Upstream Sync Workflow with Code Markers

```mermaid
sequenceDiagram
  participant Upstream as "opencode GitHub Upstream"
  participant Script as "script/upstream/ Merge Scripts"
  participant Kilocode as "kilocode Local Workspace"
  participant Check as "script/check-opencode-annotations.ts"

  Upstream->>Script: "Pull upstream commits and apply transforms"
  Script->>Kilocode: "Merge changes preserving // kilocode_change markers"
  Kilocode->>Check: "Validate annotation boundaries and markers"
  Check-->>Kilocode: "Verification Success / Conflict Report"
```
Sources: [`.kilo/agent/upstream-merge.md:1-166`]() , [`CONTRIBUTING.md:126-126`]()

For details on merge utilities, transform codemods, and resolution policies, see [Upstream Merge Process](#17.6).

---

## Links to Child Pages

- [Build System](#17.1) — Bun workspaces, turbo.json, per-package scripts, CLI binary builds, esbuild, container targets, patches/
- [Nix Build Environment](#17.2) — Nix flake, devShells, overlays, scripts, node_modules derivation, hashes.json workflow
- [CI/CD Pipeline](#17.3) — GitHub Actions workflows: tests, typecheck, publish, docs builds, reusable setup actions
- [Versioning and Releases](#17.4) — Changesets, version bumping, multi-target publishing, changelogs, release channels
- [Testing Infrastructure](#17.5) — Test organization, Bun test runner, CLI fixtures, HTTP recorder, Playwright, Storybook
- [Upstream Merge Process](#17.6) — Scripted merge workflow, git utilities, transforms, codemods, marker management, reset tooling

Sources: [`CONTRIBUTING.md:1-179`]() , [`packages/kilo-docs/pages/contributing/development-environment.md:1-168`]()

---

