<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-browser · page 8 Development · fetched 2026-11-13 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)

</details>



This section provides a guide for developers contributing to `agent-browser` or seeking to understand its internals. It outlines the development environment setup, build system, CI/CD workflows, repository organization, testing suites, and publishable SDK packages.

As a parent page, this document provides a high-level overview. For detailed technical information, refer to the following child pages:
- **Build System**: Details on Rust cross-compilation, Docker build scripts, binary packaging, post-installation download logic, and multi-platform distribution. See [Build System](#8.1).
- **CI/CD Pipeline**: Documentation on GitHub Actions workflows (`ci.yml`, `release.yml`), version synchronization scripts (`sync-version.js`, `check-version-sync.js`), and release automation. See [CI/CD Pipeline](#8.2).
- **Project Structure**: Overview of repository organization across workspace packages, core directories, and contributor conventions from `AGENTS.md`. See [Project Structure](#8.3).
- **Testing, Benchmarks and Evals**: Documentation on e2e tests, parity tests, performance benchmark suites, and the AI agent skill evaluation framework. See [Testing, Benchmarks and Evals](#8.4).
- **Examples and Integrations**: Overview of example environments, demo apps, Next.js integrations, and SSE streaming patterns. See [Examples and Integrations](#8.5).
- **SDK Packages (@agent-browser/sandbox and eve)**: Details on publishable npm packages for sandbox control and agent tool integration. See [SDK Packages (@agent-browser/sandbox and eve)](#8.6).
- **Documentation Site**: Overview of the Next.js documentation site, MDX content pipeline, and route tests. See [Documentation Site](#8.7).

Sources: [package.json:1-55](), [AGENTS.md:1-40]()

## Development Environment Setup

Development requires Node.js, pnpm, and a Rust toolchain. The project relies strictly on `pnpm` for package management across all workspaces [AGENTS.md:5-7]().

```mermaid
graph TD
    subgraph "Natural Language Space (Developer Tools)"
        NODE["Node.js Runtime"]
        PNPM["pnpm Workspace"]
        RUST["Rust Toolchain & Cargo"]
        DOCKER["Docker Build Environments"]
    end

    subgraph "Code Entity Space (Config & Scripts)"
        PKG["package.json"]
        CARGO["cli/Cargo.toml"]
        DOCKERFILE["docker/Dockerfile.build"]
        COMPOSE["docker/docker-compose.yml"]
    end

    NODE -- "Runs scripts in" --> PKG
    PNPM -- "Manages workspaces via" --> PKG
    RUST -- "Compiles CLI in" --> CARGO
    DOCKER -- "Builds via" --> DOCKERFILE
    DOCKER -- "Orchestrated by" --> COMPOSE
```

Sources: [package.json:6-10](), [package.json:26-30](), [AGENTS.md:5-7]()

## Build System and Compilation

The build pipeline compiles the Rust CLI binary (`agent-browser`) and packages it alongside Node.js runner scripts and embedded assets. Cross-compilation targets Linux, macOS, and Windows.

```mermaid
graph TB
    subgraph "Natural Language Space (Build Operations)"
        NATIVE_BUILD["Native Build"]
        CROSS_LINUX["Linux Cross-Build"]
        CROSS_WIN["Windows Cross-Build"]
        MACOS_BUILD["macOS Dual-Arch Build"]
    end

    subgraph "Code Entity Space (Build Commands)"
        CMD_NATIVE["package.json: build:native"]
        CMD_LINUX["package.json: build:linux"]
        CMD_WIN["package.json: build:windows"]
        CMD_MACOS["package.json: build:macos"]
    end

    NATIVE_BUILD --> CMD_NATIVE
    CROSS_LINUX --> CMD_LINUX
    CROSS_WIN --> CMD_WIN
    MACOS_BUILD --> CMD_MACOS
```

For detailed information on `build-all-platforms.sh`, Docker build containers, post-installation download logic, and native binary placement, see [Build System](#8.1).

Sources: [package.json:25-29]()

## CI/CD and Release Process

Releases are managed via manual single-PR version bumps, synchronization scripts, and GitHub Actions automation. Version synchronization ensures alignment between `package.json`, `cli/Cargo.toml`, and sub-packages.

For details on GitHub Actions workflows (`ci.yml`, `release.yml`), version synchronization (`sync-version.js`, `check-version-sync.js`), and the release checklist, see [CI/CD Pipeline](#8.2).

Sources: [package.json:23-31](), [AGENTS.md:45-59]()

## Project Structure and Conventions

The repository is organized into distinct directories for the CLI, dashboard, documentation, examples, skills, and evaluation suites. Contributors must adhere to guidelines defined in `AGENTS.md`, such as avoiding emojis in code, using kebab-case for CLI flags, and maintaining CLI/MCP parity [AGENTS.md:9-33]().

For details on directory organization (`cli/`, `packages/`, `docs/`, `examples/`, `skill-data/`, `benchmarks/`, `evals/`) and pnpm workspaces, see [Project Structure](#8.3).

Sources: [AGENTS.md:1-44]()

## Testing, Benchmarks and Evals

The testing infrastructure includes fast Rust unit tests, end-to-end native tests (`e2e_tests.rs`), CLI parity tests, launcher validation scripts, performance benchmarks, and an AI agent skill evaluation framework.

For details on test utilities, execution parameters, benchmark suites, and eval pipelines, see [Testing, Benchmarks and Evals](#8.4).

Sources: [package.json:33](), [AGENTS.md:104-115]()

## Examples, SDK Packages and Documentation Site

The repository includes ready-to-run integration examples, publishable npm packages for sandbox integration and agent tools, and a Next.js documentation site.

- **Examples**: Demonstrates Vercel Sandbox integration, SSE streaming, and agent chat apps [package.json:34](). See [Examples and Integrations](#8.5).
- **SDK Packages**: Publishable npm packages `@agent-browser/sandbox` and `@agent-browser/eve` for programmatic browser control. See [SDK Packages (@agent-browser/sandbox and eve)](#8.6).
- **Documentation Site**: Next.js Geistdocs site with MDX content pipeline, navigation config, and route tests [AGENTS.md:25-36](). See [Documentation Site](#8.7).

Sources: [package.json:34](), [AGENTS.md:25-36]()

---

