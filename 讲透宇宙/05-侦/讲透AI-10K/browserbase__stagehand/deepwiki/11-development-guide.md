<!-- source: DeepWiki mcp.deepwiki.com · repo browserbase/stagehand · page 11 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/config.json](.changeset/config.json)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [justfile](justfile)
- [packages/cli/CHANGELOG.md](packages/cli/CHANGELOG.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/docs/v2/best-practices/contributing.mdx](packages/docs/v2/best-practices/contributing.mdx)
- [packages/docs/v2/first-steps/introduction.mdx](packages/docs/v2/first-steps/introduction.mdx)
- [packages/docs/v3/first-steps/introduction.mdx](packages/docs/v3/first-steps/introduction.mdx)
- [packages/sdk-go/README.md](packages/sdk-go/README.md)
- [packages/sdk-python/README.md](packages/sdk-python/README.md)
- [packages/sdk-python/scripts/generate.py](packages/sdk-python/scripts/generate.py)
- [packages/sdk-python/scripts/smoke.py](packages/sdk-python/scripts/smoke.py)
- [packages/sdk-python/src/stagehand/_validation.py](packages/sdk-python/src/stagehand/_validation.py)
- [packages/sdk-python/tests/test_generate.py](packages/sdk-python/tests/test_generate.py)
- [packages/sdk-python/tests/test_page.py](packages/sdk-python/tests/test_page.py)

</details>



This page provides a high-level overview for developers who want to contribute to or extend Stagehand. The project uses a protocol-first architecture with multi-language SDKs (TypeScript, Python, and Go), relying on a common JSON-RPC schema (`stagehand.v4.json`) to ensure parity and correctness across all implementations [README.md:43-50]().

This guide introduces the monorepo structure, core development workflows, builds, testing strategies, release process, and documentation tooling. Each topic links to more detailed child pages for in-depth explanations.

---

## Monorepo Structure and Packages

Stagehand is managed as a single `pnpm` workspace that organizes packages for the protocol, extension runtime, and language SDKs:

| Package | Directory | Purpose |
|---------|-----------|---------|
| **@browserbasehq/stagehand-protocol** | `packages/protocol/` | Defines JSON-RPC API schema, types, and protocol contract to drive SDKs and extension [turbo.json:15-18]() |
| **@browserbasehq/stagehand-extension** | `packages/extension/` | The browser runtime extension implementing protocol handlers [turbo.json:19-23]() |
| **@browserbasehq/stagehand (SDK-TS)** | `packages/sdk-ts/` | TypeScript SDK built from protocol specs [turbo.json:24-28]() |
| **stagehand (SDK-Python)** | `packages/sdk-python/` | Python SDK with Pydantic models generated from protocol schema [turbo.json:44-48]() |
| **sdk-go (SDK-Go)** | `packages/sdk-go/` | Go SDK with code generation for JSON-RPC bindings and types [turbo.json:49-60]() |
| **@browserbasehq/stagehand-evals** | `packages/evals/` | Evaluation harness for testing and benchmarking integrations [packages/evals/package.json:2-5]() |
| **integrations** | `packages/integrations/` | Framework connectors and session facades (MCP, Mastra, CrewAI, etc.) [pnpm-workspace.yaml:3-3]() |
| **docs** | `packages/docs/` | Documentation site source with Mintlify and versioned content |

For details on prerequisites, toolchain installation (Node, `pnpm`, `just`, `uv`, Go), and the `justfile` command runner, see [Development Environment Setup](#11.1).

Sources: [pnpm-workspace.yaml:1-4](), [turbo.json:14-65](), [README.md:128-131]()

---

## Development Workflow and Code Generation

A key feature of Stagehand’s development workflow is the protocol-first code generation pipeline, which drives multi-language parity and ensures consistent runtime behavior. The process starts with the single source-of-truth JSON schema (`stagehand.v4.json`) that defines all RPC methods, schemas, and messages.

### Bridge Diagram: Protocol to Code Generation

```mermaid
graph TD
  subgraph "Natural_Language_Protocol_Space"
    ProtocolFile["packages/protocol/stagehand.v4.json"]
  end

  subgraph "Code_Entity_Space"
    ProtocolFile -->|"just generate"| PyModels["packages/sdk-python/src/stagehand/_generated/models.py"]
    ProtocolFile -->|"just generate"| GoModels["packages/sdk-go/models.gen.go"]
    ProtocolFile -->|"just generate"| ExtensionBuild["packages/extension/dist/"]
  end

  subgraph "Parity_Verification"
    PyModels -- validated by --> ast_grep["ast-grep parity rules"]
    GoModels -- validated by --> ast_grep
    ast_grep --> Vitest["sdk-parity.test.ts in TypeScript SDK"]
  end
```
Sources: [justfile:11-17](), [packages/sdk-python/scripts/generate.py:26-28](), [turbo.json:14-60]()

---

## Build System Architecture

The Stagehand build system relies on Turbo to manage and cache builds respecting the package dependency graph.

### Bridge Diagram: Build DAG to Code Entities

```mermaid
graph LR
  subgraph "Natural_Language_Build_Space"
    TurboDag["Turbo Task DAG"]
  end

  subgraph "Code_Entity_Space"
    protocol["@browserbasehq/stagehand-protocol#build"] --> extension["@browserbasehq/stagehand-extension#build"]
    extension --> sdk_ts["@browserbasehq/stagehand#build"]
    protocol --> sdk_python_generate["packages/sdk-python/scripts/generate.py"]
    protocol --> sdk_go_generate["packages/sdk-go/internal/generator"]

    sdk_ts --> evals["@browserbasehq/stagehand-evals#build"]
    sdk_ts --> integrations["@browserbasehq/stagehand-integrations#build"]
  end
```
Sources: [turbo.json:14-43](), [.github/workflows/release.yml:105-106]()

For full Turbo config, caching details, tsconfig setup, and dependency version management via the `pnpm` catalog, see [Build System and Turbo](#11.2).

---

## Testing & Quality Infrastructure

Stagehand enforces cross-language parity and correctness through comprehensive test suites and code quality tools, including Vitest for unit/browser tests, Pytest for Python, Go tests, ast-grep and oxlint rule validations, package contract tests, protocol schema tests, and CTRF coverage reporting [justfile:38]().

For details on executing test suites and quality gates, see [Testing Infrastructure](#11.3).

Sources: [justfile:37-41](), [.github/workflows/release.yml:56-60]()

---

## Release Process and Multi-Language Coordination

Stagehand’s release process is automated via GitHub Actions workflows that coordinate versioning, building, and publishing across all supported languages:

- **TypeScript SDK**: Uses Changesets to manage version bumps and release pull requests, publishing packages to npm [.github/workflows/release.yml:19-75]().
- **Python SDK**: Uses `uv` with PEP 440-compliant alpha versions for pre-release snapshots [.github/workflows/release.yml:43-60]().
- **Go SDK**: Uses Go module versioning and Git tags.
- Changelogs from each language area are automatically consolidated with `consolidate-changelogs.ts` [justfile:20]().

### Bridge Diagram: Release Coordination Workflow

```mermaid
flowchart TD
    subgraph "Natural_Language_Release_Space"
      ReleaseWorkflow["GitHub Actions Release Workflow"]
    end

    subgraph "Code_Entity_Space"
      Source["GitHub main branch"]
      Changesets["changesets/action"]
      UVPython["scripts/release/python-alpha-version.ts"]
      GoRelease["Go module git tags"]
      Consolidate["scripts/release/consolidate-changelogs.ts"]
      PublishTS["_publish-typescript target"]
      PublishPy["PyPI wheels build.py"]
      PublishGo["Go SDK publish"]

      Source --> Changesets --> PublishTS
      Source --> UVPython --> PublishPy
      Source --> GoRelease --> PublishGo
      Changesets & UVPython & GoRelease --> Consolidate
    end
```
Sources: [.github/workflows/release.yml:1-220](), [scripts/release/consolidate-changelogs.ts:66-93](), [.changeset/config.json:1-23]()

For comprehensive details on the release workflow, see [Release Process and Changesets](#11.4).

---

## Documentation Site

The Stagehand documentation is generated and hosted from `packages/docs` using Mintlify tools, featuring versioned content, automated snippet synchronization via `sync-sdk-docs.js`, language selectors, OpenAPI references, and media assets.

For details on configuring navigation in `docs.json` and managing assets, see [Documentation Site](#11.5).

Sources: [justfile:43-45]()

---

## Related Child Pages

- [Development Environment Setup](#11.1)  
- [Build System and Turbo](#11.2)  
- [Testing Infrastructure](#11.3)  
- [Release Process and Changesets](#11.4)  
- [Documentation Site](#11.5)  

---

This page serves as the parent overview for developer guidance on Stagehand. Please refer to the linked child pages for deeper technical and operational specifics.

Sources:  
[README.md:43-50](), [pnpm-workspace.yaml:1-4](), [turbo.json:14-65](), [justfile:1-107](), [.github/workflows/release.yml:1-220](), [scripts/release/consolidate-changelogs.ts:66-93](), [packages/sdk-python/scripts/generate.py:26-28]()

---

