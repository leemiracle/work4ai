<!-- source: DeepWiki mcp.deepwiki.com · repo exoharness/exo · page 11 Development and Testing · fetched 2026-11-13 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.githooks/pre-commit](.githooks/pre-commit)
- [.githooks/pre-push](.githooks/pre-push)
- [.github/workflows/integration.yml](.github/workflows/integration.yml)
- [.oxlintrc.json](.oxlintrc.json)
- [AGENTS.md](AGENTS.md)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [crates/executor/src/adapter/runtime.rs](crates/executor/src/adapter/runtime.rs)
- [mise.toml](mise.toml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/precommit.mjs](scripts/precommit.mjs)

</details>



This page provides a high-level overview of the development workflow and testing strategies for the `exo` project. The codebase is a polyglot monorepo primarily consisting of a Rust-based substrate and a TypeScript-based harness runtime and tooling ecosystem.

## Development Workflow

The development environment is managed using `pnpm` for TypeScript/Node.js components and `cargo` for Rust components. The project uses `mise` to ensure consistent tool versions across development environments, including Node.js `22.15.0` and Rust `1.95` [mise.toml:1-5]().

### Build and Tooling
*   **Rust**: Standard `cargo` commands are used for building and managing the workspace crates. Debug binaries are emitted into `target/debug` [mise.toml:9]().
*   **TypeScript**: Managed via `pnpm`. The root `package.json` defines scripts for linting, formatting, and type-checking [package.json:7-25]().
*   **Quality Gates**: The project uses `oxlint` for high-performance linting and `oxfmt` for formatting TypeScript, JSON, and Markdown files [package.json:11-14](). Rust code is formatted via `rustfmt`.

### Pre-commit and Pre-push Pipeline
The project utilizes Git hooks to enforce code quality before commits and pushes:
1.  **Pre-commit**: A specialized script, `scripts/precommit.mjs`, orchestrates checks on staged files [scripts/precommit.mjs:1-71](). It runs `oxfmt`, `oxlint --fix`, and `rustfmt` only on modified files before running a full `pnpm check` [scripts/precommit.mjs:53-71]().
2.  **Pre-push**: Runs `cargo clippy` across the entire workspace to catch Rust-specific issues before code leaves the local machine [.githooks/pre-push:4]().

## Testing Strategy

The project employs a multi-tiered testing strategy to ensure the reliability of both the Rust substrate and the TypeScript harnesses.

### Rust Testing
Rust tests are divided into unit tests within crates and heavy integration tests. The integration suite covers real sandbox execution (Docker, local process) and model interactions.
For details, see [Rust Crate Structure and Testing](#11.1).

### TypeScript Testing
The TypeScript monorepo uses `vitest` for unit and component testing [package.json:18](). End-to-end (E2E) testing is performed via specialized scripts like `agent-harness-e2e.ts` that exercise the full agent turn loop [package.json:9]().
For details, see [TypeScript Package and Testing](#11.2).

## CI/CD Workflows

The project uses GitHub Actions to automate validation and testing across different operating systems.

### Integration Pipeline
The `integration.yml` workflow executes heavier tests that require specific environments, such as Docker. It runs a matrix across Linux (`ubuntu-latest`) and macOS (`macos-15`) to verify sandbox backends like `local-process` and `docker` [.github/workflows/integration.yml:24-39]().

### CI Process Topology

This diagram illustrates how CI jobs and local hooks map to the underlying code entities and quality tools.

```mermaid
graph TD
  subgraph "Local Hooks"
    PRE["pre-commit.mjs"]
    PUSH[".githooks/pre-push"]
  end

  subgraph "GitHub Actions (CI/CD)"
    INT["integration.yml"]
  end

  subgraph "Quality Tools"
    OXF["oxfmt"]
    OXL["oxlint"]
    RFMT["rustfmt"]
    CLIP["cargo clippy"]
    PCHK["pnpm check"]
  end

  PRE --> OXF
  PRE --> OXL
  PRE --> RFMT
  PRE --> PCHK
  PUSH --> CLIP
  
  INT --> DOCKER["cargo test --package exo (Docker)"]
  INT --> LOCAL["cargo test --package exo (Local)"]

  OXF -.-> ["package.json"]
  CLIP -.-> ["crates/executor/src/lib.rs"]
  DOCKER -.-> ["crates/exoharness/src/sandbox/container.rs"]
```
Sources: [.github/workflows/integration.yml:20-117](), [scripts/precommit.mjs:5-20](), [package.json:7-25](), [.githooks/pre-push:1-4]()

## Execution Layer Mapping

The development workflow ensures that the bridge between the Rust `TypeScriptExecutor` and the Node.js guest runtime remains stable. The `AdapterStore` and `run_worker_loop` manage the lifecycle of external platform connections [crates/executor/src/adapter/runtime.rs:16-22]().

```mermaid
graph LR
  subgraph "Rust Host Space"
    TSE["TypeScriptExecutor"]
    AS["AdapterStore"]
    RWL["run_worker_loop"]
  end

  subgraph "TypeScript Guest Space"
    PC["ProtocolClient (runner.ts)"]
    DH["defineHarness"]
  end

  TSE -- "spawns" --> PC
  RWL -- "WorkerCommand (stdio)" --> PC
  PC -- "invokes" --> DH
  AS -- "persists" --> DB[".exo/adapters/"]
```
Sources: [crates/executor/src/adapter/runtime.rs:22-28](), [crates/executor/src/adapter/store.rs:16](), [package.json:6-9]()

---

### Child Pages
*   **[Rust Crate Structure and Testing](#11.1)**: Details on the Rust workspace, `FakeExoHarness`, and integration tests.
*   **[TypeScript Package and Testing](#11.2)**: Details on `pnpm` workspaces, `vitest`, and E2E harness testing.

---

