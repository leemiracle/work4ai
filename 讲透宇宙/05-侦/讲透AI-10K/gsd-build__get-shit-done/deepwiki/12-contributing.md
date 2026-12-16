<!-- source: DeepWiki mcp.deepwiki.com · repo gsd-build/get-shit-done · page 12 Contributing · fetched 2026-11-19 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/3597-test-suite-split-node-matrix.md](.changeset/3597-test-suite-split-node-matrix.md)
- [.changeset/3597-windows-argv-overflow.md](.changeset/3597-windows-argv-overflow.md)
- [.changeset/fix-3126-global-skills-base-runtime.md](.changeset/fix-3126-global-skills-base-runtime.md)
- [.changeset/merry-lynx-wander.md](.changeset/merry-lynx-wander.md)
- [.changeset/steady-zebras-click.md](.changeset/steady-zebras-click.md)
- [.github/PULL_REQUEST_TEMPLATE/enhancement.md](.github/PULL_REQUEST_TEMPLATE/enhancement.md)
- [.github/PULL_REQUEST_TEMPLATE/feature.md](.github/PULL_REQUEST_TEMPLATE/feature.md)
- [.github/PULL_REQUEST_TEMPLATE/fix.md](.github/PULL_REQUEST_TEMPLATE/fix.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/auto-branch.yml](.github/workflows/auto-branch.yml)
- [.github/workflows/auto-label-issues.yml](.github/workflows/auto-label-issues.yml)
- [.github/workflows/branch-cleanup.yml](.github/workflows/branch-cleanup.yml)
- [.github/workflows/branch-naming.yml](.github/workflows/branch-naming.yml)
- [.github/workflows/close-draft-prs.yml](.github/workflows/close-draft-prs.yml)
- [.github/workflows/docs-required.yml](.github/workflows/docs-required.yml)
- [.github/workflows/hotfix.yml](.github/workflows/hotfix.yml)
- [.github/workflows/install-smoke.yml](.github/workflows/install-smoke.yml)
- [.github/workflows/pr-gate.yml](.github/workflows/pr-gate.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/require-issue-link.yml](.github/workflows/require-issue-link.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [TEST-EXAMPLES.md](TEST-EXAMPLES.md)
- [VERSIONING.md](VERSIONING.md)
- [bin/gsd-sdk.js](bin/gsd-sdk.js)
- [docs/TESTING-SUITES.md](docs/TESTING-SUITES.md)
- [scripts/changeset/parse.cjs](scripts/changeset/parse.cjs)
- [scripts/lint-docs-required.cjs](scripts/lint-docs-required.cjs)
- [scripts/run-tests.cjs](scripts/run-tests.cjs)
- [scripts/verify-tarball-sdk-dist.sh](scripts/verify-tarball-sdk-dist.sh)
- [tests/bug-2441-sdk-decouple.test.cjs](tests/bug-2441-sdk-decouple.test.cjs)
- [tests/bug-2647-outer-tarball-sdk-dist.test.cjs](tests/bug-2647-outer-tarball-sdk-dist.test.cjs)
- [tests/bug-3126-global-skills-base-runtime-path.test.cjs](tests/bug-3126-global-skills-base-runtime-path.test.cjs)
- [tests/changeset-new.test.cjs](tests/changeset-new.test.cjs)
- [tests/changeset-parse.test.cjs](tests/changeset-parse.test.cjs)
- [tests/run-tests-harness.test.cjs](tests/run-tests-harness.test.cjs)

</details>



This page provides guidelines for contributing to GSD, including local development setup, testing procedures, and pull request requirements. This guide is intended for developers who want to modify GSD's core functionality, add new commands, or fix bugs.

---

## Overview

GSD is structured as an npm package that installs into multiple AI runtimes (Claude Code, OpenCode, Gemini, Codex, Copilot, Antigravity, Windsurf, Augment, etc.). The codebase is organized into source files that get transformed during installation, a comprehensive test suite using Node's native runner, and build scripts for bundling hooks and validating syntax.

**Key contribution areas:**
- **Commands and workflows**: Markdown files in `commands/gsd/`.
- **Specialized agents**: Markdown files in `agents/`.
- **Runtime hooks**: JavaScript and shell scripts in `hooks/`.
- **Installer transformations**: Logic in `bin/install.js` that adapts source files for different runtimes. [bin/install.js:1-20]()
- **CLI utilities**: The core `gsd-tools` dispatcher (linked via `bin/gsd-sdk.js`) and its supporting library. [bin/gsd-sdk.js:1-10]()
- **SDK**: The TypeScript-based `@gsd-build/sdk` located in the `sdk/` directory. [sdk/package.json:1-16]()

Sources: [CONTRIBUTING.md:19-68](), [bin/install.js:1-20](), [sdk/package.json:1-16]()

---

## Local Development Setup

### Prerequisites

- **Node.js**: Version 22 (LTS) or 24 (Current) is required for development and testing. [.github/workflows/release.yml:29-29]()
- **npm**: Standard Node package manager.
- **Git**: For version control and using GSD's git-integrated features.

### Clone and Install

```bash
# Clone the repo
git clone https://github.com/gsd-build/get-shit-done.git
cd get-shit-done

# Install dependencies
npm install

# Build the SDK (required for the installer and certain tests)
npm run build:sdk

# Run tests
npm test
```
Sources: [CONTRIBUTING.md:5-15](), [.github/workflows/release.yml:180-183](), [.github/workflows/install-smoke.yml:121-123]()

### Repository Structure

**Repository Structure: Natural Language to Code Entity Mapping**

```mermaid
graph TB
    subgraph "Package_Root"
        PKG["package.json"]
        LOCK["package-lock.json"]
        CONTRIB["CONTRIBUTING.md"]
    end
    
    subgraph "Installation_Entry_Point"
        INSTALL["bin/install.js"]
        SDK_SHIM["bin/gsd-sdk.js"]
    end
    
    subgraph "Source_Definitions"
        CMD_DIR["commands/gsd/<br/>Slash command .md files"]
        AGENT_DIR["agents/<br/>gsd-planner.md<br/>gsd-executor.md"]
        HOOKS["hooks/"]
    end
    
    subgraph "CLI_Utilities"
        TOOLS["bin/gsd-sdk.js (gsd-tools)"]
        SCRIPTS_DIR["scripts/<br/>run-tests.cjs<br/>verify-tarball-sdk-dist.sh"]
    end
    
    subgraph "SDK_Source"
        SDK_SRC["sdk/src/"]
        SDK_DIST["sdk/dist/cli.js"]
    end
    
    subgraph "Testing"
        TESTS["tests/<br/>*.test.cjs"]
        HARNESS["scripts/run-tests.cjs"]
    end
    
    PKG --> INSTALL
    INSTALL --> CMD_DIR
    INSTALL --> AGENT_DIR
    SDK_SHIM --> SDK_DIST
    
    TESTS -.-> HARNESS
    SCRIPTS_DIR --> SDK_DIST
```
Sources: [bin/install.js:1-20](), [bin/gsd-sdk.js:1-10](), [scripts/run-tests.cjs:1-25](), [sdk/package.json:1-16]()

---

## Contribution Types and Approval Process

GSD enforces a strict **Issue-First Rule**. No code should be written before a maintainer approves the proposal. [CONTRIBUTING.md:94-102]()

| Type | Description | Required Label | Process |
| :--- | :--- | :--- | :--- |
| **Fix** | Corrects broken behavior or crashes. | `confirmed-bug` | Open Bug Report → Confirm → Fix. [CONTRIBUTING.md:23-31]() |
| **Enhancement** | Improves existing features (UX, speed). | `approved-enhancement` | Written proposal → Approval → Code. [CONTRIBUTING.md:37-47]() |
| **Feature** | Adds new commands, workflows, or concepts. | `approved-feature` | Discuss → Full Spec → Approval → Code. [CONTRIBUTING.md:53-64]() |

Sources: [CONTRIBUTING.md:19-68](), [.github/workflows/require-issue-link.yml:11-25]()

---

## Testing Standards

The project uses a custom cross-platform test runner `scripts/run-tests.cjs` which resolves globs and propagates coverage data. [scripts/run-tests.cjs:1-19]()

### Test Suites
Tests are categorized using filename suffix markers to manage execution time and environment needs. [docs/TESTING-SUITES.md:9-16]()

| Suite | Pattern | Description |
| :--- | :--- | :--- |
| `unit` | `*.test.cjs` | Default fast lane. Pure logic, no network. [docs/TESTING-SUITES.md:11-11]() |
| `integration`| `*.integration.test.cjs` | Cross-module flows and multi-tool orchestration. [docs/TESTING-SUITES.md:12-12]() |
| `install` | `*.install.test.cjs` | Real install/uninstall against sandboxes. [docs/TESTING-SUITES.md:13-13]() |
| `security` | `*.security.test.cjs` | Adversarial input and prompt-injection guards. [docs/TESTING-SUITES.md:14-14]() |
| `slow` | `*.slow.test.cjs` | Tests taking >5s or using high memory. [docs/TESTING-SUITES.md:15-15]() |

### Execution Commands
```bash
node scripts/run-tests.cjs --suite unit
node scripts/run-tests.cjs --suite security
```
Sources: [scripts/run-tests.cjs:25-26](), [docs/TESTING-SUITES.md:34-45]()

---

## Build and Release Pipelines

### Release Workflow
The release process (`.github/workflows/release.yml`) manages major and minor updates.
- **Create**: Initializes a `release/X.Y.0` branch and bumps versions. [.github/workflows/release.yml:64-116]()
- **RC**: Publishes pre-release versions to the `next` npm tag after passing smoke tests. [.github/workflows/release.yml:126-167]()
- **Finalize**: Promotes the validated RC to `@latest`.

### Hotfix Workflow
For patch releases (`X.Y.Z`), the `hotfix.yml` workflow auto-cherry-picks `fix:` and `chore:` commits from `main` that are missing from the base tag. [.github/workflows/hotfix.yml:3-15]()

### Release Process: Code Entity Space

```mermaid
graph TD
    subgraph "Workflow_Entry"
        WD["workflow_dispatch<br/>(release.yml)"]
    end

    subgraph "Validation_Gate"
        V_VER["validate-version"]
        V_SMOKE["install-smoke.yml"]
        V_TAR["scripts/verify-tarball-sdk-dist.sh"]
    end

    subgraph "Publishing"
        B_SDK["npm run build:sdk"]
        PACK["npm pack"]
        PUB["npm publish --tag next"]
    end

    WD --> V_VER
    V_VER --> B_SDK
    B_SDK --> V_TAR
    V_TAR --> V_SMOKE
    V_SMOKE --> PACK
    PACK --> PUB
```
Sources: [.github/workflows/release.yml:4-23](), [.github/workflows/release.yml:195-196](), [.github/workflows/install-smoke.yml:3-15]()

---

## Pull Request Guidelines

- **Issue Linking**: Every PR must link to an approved issue. PRs without a valid link (e.g., `Closes #123`) are automatically closed. [.github/workflows/require-issue-link.yml:21-59]()
- **Template Compliance**: PRs must use the correct template ([Fix](.github/PULL_REQUEST_TEMPLATE/fix.md), [Enhancement](.github/PULL_REQUEST_TEMPLATE/enhancement.md), [Feature](.github/PULL_REQUEST_TEMPLATE/feature.md)) and confirm all checklist items.
- **Documentation**: Any user-facing change must include updates to the relevant files in `docs/`. CI enforces this via `lint-docs-required.cjs`. [scripts/lint-docs-required.cjs:1-10]()
- **Changesets**: Use `.changeset/` fragments for versioning and changelog generation. [CONTRIBUTING.md:117-117]()

Sources: [CONTRIBUTING.md:106-120](), [.github/PULL_REQUEST_TEMPLATE/feature.md:89-108](), [.github/workflows/require-issue-link.yml:40-59]()

---

