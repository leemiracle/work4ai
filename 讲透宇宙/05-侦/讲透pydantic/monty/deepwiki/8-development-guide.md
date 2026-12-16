<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · page 8 Development Guide · fetched 2026-11-25 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)

</details>



This guide targets developers who want to contribute to Monty by adding features, fixing bugs, improving performance, or enhancing the build and testing infrastructure. It provides an overview of the development environment, workflow, and quality gates.

For application users, see [Getting Started](#2). For architectural details, see [Architecture Overview](#3).

---

## Purpose and Scope

This page gives a high-level overview of Monty’s development workflow, including:

- Tool prerequisites for building and testing.
- Repository and workspace structure.
- Core development workflow and automation.
- Key commands and their purposes.
- Testing strategy and CI/CD infrastructure.
- Code quality and security standards.

For details on each of these topics, see the linked child pages:
- [Build System](#8.1) — Makefile targets, uv/cargo/npm workflows, proto generation, WASM builds, release profiles
- [Testing](#8.2) — Test infrastructure: python test_cases, datatest/doctest/fixture crates, Rust integration tests, binding test suites, scripts/
- [CI/CD Pipeline](#8.3) — GitHub Actions: quality gates, matrices, miri/fuzz, docs, release publishing, branch-diff workflows
- [Code Quality and Agent Skills](#8.4) — Formatting/linting, pre-commit, CLAUDE.md conventions, .agents skills and review workflows
- [Reference Counting Patterns](#8.5) — Safe memory management conventions: `defer_drop!`, `HeapGuard`, avoiding leaks, refcount test cases
- [Contributing Guidelines](#8.6) — Pull request workflow, testing requirements, review process, releasing

Sources: [Makefile:1-186](), [CLAUDE.md:1-113]()

---

## Prerequisites

To develop Monty, you need the following installed:

| Tool | Purpose | Reference |
|---|---|---|
| Rust (stable, nightly) | Build Rust core and tooling, formatting | [Makefile:95-97](), [.github/workflows/ci.yml:40-52]() |
| Cargo | Rust package/build manager | [Makefile:10-11]() |
| uv | Python package/project manager | [Makefile:14-20](), [.github/workflows/ci.yml:63-67]() |
| Python 3.14 | Used for testing, binding validation | [.github/workflows/ci.yml:21](), [.github/workflows/ci.yml:152-157]() |
| Node.js 24+ | For JavaScript bindings and tests | [.github/workflows/ci.yml:70-73](), [Makefile:22-25]() |
| prek / pre-commit | Git hook tooling | [Makefile:29](), [.github/workflows/ci.yml:75-87]() |
| make | Development task automation | [Makefile:1-186]() |

Ensure these versions are installed to avoid unexpected build or test failures.

Sources: [Makefile:1-186](), [.github/workflows/ci.yml:21-157]()

---

## Repository Structure

Monty is organized as a multi-crate Rust workspace [Cargo.toml:1-19](), with dedicated crates for core functionality, bindings, and utilities.

Title: "System Components to Code Entities Mapping"
```mermaid
graph TB
    subgraph "Rust Workspace (Cargo.toml)"
        CORE["crates/monty"]
        RUNTIME["crates/monty-runtime"]
        TYPES["crates/monty-types"]
        PROTO["crates/monty-proto"]
    end

    subgraph "Language Bindings"
        PY_BIND["crates/monty-python"]
        JS_BIND["crates/monty-js"]
    end

    subgraph "Validation & Utilities"
        DATATEST["crates/monty-datatest"]
        BENCH["crates/monty-bench"]
    end

    CORE -.-> PY_BIND
    CORE -.-> JS_BIND
    RUNTIME -.-> CORE
    TYPES -.-> CORE
    DATATEST -.-> CORE
    BENCH -.-> CORE
```

**Workspace Details:**
- **`monty`**: Core logic and shared interpreter components [Cargo.toml:4]().
- **`monty-runtime`**: The primary VM implementation and default workspace member [Cargo.toml:7,20]().
- **`monty-python`**: Python bindings exposed as the `pydantic-monty` package [Cargo.toml:11]().
- **`monty-js`**: JavaScript/TypeScript bindings exposed as `@pydantic/monty` [Cargo.toml:12]().
- **`monty-types`**: Shared boundary types (e.g., `MontyObject`, `ExcType`) used across host and worker crates [CLAUDE.md:20-30]().

Sources: [Cargo.toml:1-20](), [CLAUDE.md:20-37](), [Makefile:31-35]()

---

## Development Workflow

Development tasks are orchestrated primarily via `make` and automated checks through `pre-commit`/`prek` and GitHub Actions.

Title: "High-Level Development Workflow Sequence"
```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Make as "Makefile"
    participant Prek as "prek-action"
    participant CI as "GitHubActions"

    Dev->>Make: "make install"
    Make->>Dev: "Dependencies & Hooks installed"
    Dev->>Dev: "Edit source code (Rust, Python, JS)"
    Dev->>Make: "make lint"
    Make->>Dev: "clippy and ruff checks pass"
    Dev->>Prek: "git commit"
    Prek-->>Dev: "Format/Lint validation"
    Dev->>CI: "git push / Pull Request"
    CI-->>Dev: "Cross-platform CI checks"
```

#### Daily Developer Loop

1. **Setup**: Run `make install` to install all dependencies and git hooks [Makefile:27-30]().
2. **Build**: Use `make dev-py` and `make build-js` to build bindings for quick iteration [Makefile:32-39](), [Makefile:53-55]().
3. **Lint**: Run `make lint` to ensure code correctness across all languages [Makefile:158-160]().
4. **Test**: Execute test targets like `cargo test` or `make test-js` [Makefile:61-65]().

Sources: [Makefile:27-160](), [.github/workflows/ci.yml:29-123]()

---

## Key Development Commands

The `Makefile` provides concise commands for common tasks.

| Command | Purpose | Key Notes |
|---|---|---|
| `make install` | Installs prerequisites, Python/JS deps, and hooks | Sets up development environment [Makefile:27-30]() |
| `make dev-py` | Builds Python package for development (debug) | Uses `maturin develop` [Makefile:32-40]() |
| `make build-js` | Builds JS package in debug mode | Uses `npm run build:debug` [Makefile:53-55]() |
| `make lint` | Runs Rust clippy, Python ruff, and import checks | Enforces code style [Makefile:158-160]() |
| `make generate-proto` | Regenerates protobuf code from schema | [Makefile:136-139]() |
| `make format` | Formats Rust, Python, JS, and Markdown code | [Makefile:122-123]() |

Sources: [Makefile:27-160]()

---

## Testing and CI/CD

Monty employs a layered testing strategy with cross-platform automation. For full details, see [Testing](#8.2) and [CI/CD Pipeline](#8.3).

- **Rust Unit Tests**: Internal logic and memory safety checks via `cargo test` [.github/workflows/ci.yml:127-171]().
- **Python Integration**: Binding tests via `pytest` and `maturin`.
- **JavaScript Integration**: Node.js and Browser tests via `vitest` and `playwright` [Makefile:61-86]().
- **Data-Driven Tests**: Runs canonical Python test cases using `monty-datatest` [Makefile:161-165]().

Sources: [.github/workflows/ci.yml:127-171](), [Makefile:61-86, 161-165]()

---

## Code Quality Standards

Maintaining safety and code quality is paramount for Monty. For full guidelines, see [Code Quality and Agent Skills](#8.4) and [Reference Counting Patterns](#8.5).

- **Sandbox Isolation**: The runtime must never access host files or environment variables except via the `MountTable` [CLAUDE.md:57-60, 74-76]().
- **Path Security**: All path resolution goes through secure resolution mechanisms to prevent traversal attacks [CLAUDE.md:82-86]().
- **Crate Boundaries**: Host-side crates must depend on `monty-types`, not the full `monty` interpreter, to keep the interpreter out of host binaries [CLAUDE.md:33-38]().

Sources: [CLAUDE.md:33-86]()

---

For detailed, step-by-step instructions and code examples, dive into the child pages specified at the top of this document:
- [Build System](#8.1)
- [Testing](#8.2)
- [CI/CD Pipeline](#8.3)
- [Code Quality and Agent Skills](#8.4)
- [Reference Counting Patterns](#8.5)
- [Contributing Guidelines](#8.6)

Sources: [Makefile:1-186](), [CLAUDE.md:1-113]()

---

