<!-- source: DeepWiki mcp.deepwiki.com · repo jehna/humanify · page 6 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [Cargo.toml](Cargo.toml)

</details>



This document provides a comprehensive guide for developers who want to contribute to or modify the Humanify JavaScript deobfuscation system. Humanify is a Rust-based tool that leverages the `oxc` ecosystem for high-performance AST manipulation and integrates with various LLM providers for intelligent identifier renaming.

## Development Environment Setup

Humanify is built with Rust. You will need the standard Rust toolchain to build and test the project.

### Prerequisites

- Rust (latest stable version)
- Cargo (Rust package manager)
- Git

### Getting Started

1. Clone the repository.
2. Build the project using Cargo: `cargo build`.
3. Set up environment variables for the LLM providers you intend to use (e.g., `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`).

```mermaid
flowchart LR
    subgraph "Initial Setup"
        Clone["git clone"] --> Build["cargo build"]
        Build --> EnvSetup["Set API Keys"]
    end
    
    subgraph "Development Cycle"
        Code["Edit .rs files"] --> Test["cargo test"]
        Test --> Run["cargo run -- ..."]
        Run --> Code
    end
    
    EnvSetup --> Code
```

Sources: [Cargo.toml:1-4](), [.gitignore:1-2]()

## Project Structure and Dependencies

Humanify is organized as a single Rust crate. It relies heavily on the `oxc` suite of tools for JavaScript processing and `reqwest` for API communication.

### Core Dependencies

| Library | Role in Humanify |
|---------|------------------|
| `oxc_ast`, `oxc_parser` | Parsing JavaScript into a typed Abstract Syntax Tree |
| `oxc_semantic` | Scope analysis and symbol table generation |
| `oxc_codegen` | Converting the transformed AST back into JavaScript string |
| `clap` | Command-line argument parsing and provider subcommands |
| `reqwest`, `tokio` | Asynchronous HTTP networking for LLM requests |

```mermaid
flowchart TB
    subgraph "External Ecosystems"
        OXC["oxc_* crates"] -- "AST/Semantic" --> Core["humanify core"]
        Reqwest["reqwest/tokio"] -- "Async I/O" --> LLM["LLM Providers"]
    end

    subgraph "Internal Modules"
        Core -- "Symbol IDs" --> Renamer["renamer.rs"]
        Renamer -- "Prompts" --> Ladder["ladder.rs"]
        Ladder -- "JSON" --> Strategy["strategy/"]
    end
```

Sources: [Cargo.toml:6-23]()

## CI/CD Workflows

Humanify uses GitHub Actions to ensure code quality and automate the release process. The primary workflows are defined in `.github/workflows/`.

### Continuous Integration (CI)
The main CI workflow triggers on every push to `main` and all pull requests. It performs formatting checks, linting with Clippy, and executes the unit/smoke test suite.

For details, see [CI/CD](#6.1).

### Release Process
The release workflow is triggered by Git tags (e.g., `v3.1.1`). It cross-compiles the `humanify` binary for multiple targets (Linux, macOS, Windows) and creates a GitHub Release with the attached artifacts.

For details, see [Dependency Management and Release](#6.2).

```mermaid
flowchart TD
    subgraph "GitHub Actions"
        Push["git push"] --> CI["ci.yml"]
        Tag["git tag v*"] --> Release["release.yml"]
    end

    subgraph "CI Steps"
        CI --> Fmt["cargo fmt --check"]
        CI --> Clippy["cargo clippy"]
        CI --> Test["cargo test"]
    end

    subgraph "Release Steps"
        Release --> Matrix["Build Matrix (x86/arm64)"]
        Matrix --> Pack["Package (.tar.gz / .zip)"]
        Pack --> GH["GitHub Release Artifacts"]
    end
```

Sources: [.github/workflows/ci.yml:1-34](), [.github/workflows/release.yml:1-120]()

## Testing Strategy

Humanify employs a multi-tiered testing strategy:

1.  **Unit Tests**: Located within the `src/` modules, testing specific logic like `CollisionResolver`.
2.  **Smoke Tests**: Validating CLI behavior using `assert_cmd`.
3.  **End-to-End (E2E) Tests**: Complex tests that invoke the binary against real or mocked LLM providers to verify the full transformation pipeline.

For details on writing and running tests, see [Testing](#5).

Sources: [Cargo.toml:25-28](), [.github/workflows/ci.yml:32-33]()

## Adding a New LLM Provider

To add a new LLM provider to Humanify, you generally need to:

1.  **Define the Command**: Add a new subcommand to the CLI in `src/main.rs`.
2.  **Implement ProviderKind**: Add the provider to the `ProviderKind` enum.
3.  **Configure Strategy**: Determine if the provider uses standard OpenAI JSON schemas or requires a custom `JsonStrategy` (e.g., Tool Calling).
4.  **Add E2E Workflow**: Create a new GitHub Action workflow in `.github/workflows/` to verify the provider integration.

For details on the provider layer, see [LLM Provider Layer](#4.3).

Sources: [Cargo.toml:19-21]()

---

