<!-- source: DeepWiki mcp.deepwiki.com · repo contentauth/c2pa-rs · page 5 Development Guide · fetched 2026-11-28 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)

</details>



This guide provides comprehensive information for contributors working with the c2pa-rs codebase. It covers development environment setup, code quality standards, workflow processes, and the automated tooling infrastructure that maintains the project.

## Related Documentation

For specific development topics, refer to these sections:

- **[Examples and Tutorials](#5.1)** - Code examples demonstrating SDK features and common patterns
- **[Testing](#5.2)** - Testing infrastructure, fixtures, and how to run tests
- **[Build System](#5.3)** - Makefile targets, cross-compilation, and platform-specific builds
- **[Release Process](#5.4)** - Automated release workflow and versioning strategy
- **[Contributing](#5.5)** - CI/CD workflows, code quality checks, and PR requirements

## Development Environment Setup

### Prerequisites

To develop on c2pa-rs, you need:

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| Rust toolchain | 1.74.0 (MSRV) | Core development language |
| Cargo | (bundled with Rust) | Build system and package manager |
| Git | Any recent version | Version control |
| Make | (optional) | Convenience build commands |
| OpenSSL | 1.1.1 or 3.x | Default cryptography backend (unless using `rust_native_crypto`) |

### Initial Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/contentauth/c2pa-rs.git
   cd c2pa-rs
   ```

2. Build the workspace:
   ```bash
   cargo build --workspace
   ```

3. Run tests to verify setup:
   ```bash
   cargo test --workspace
   ```

4. (Optional) Install development tools:
   ```bash
   cargo install cargo-deny
   cargo install cargo-semver-checks
   cargo install commitlint-rs
   ```

### IDE Configuration

The repository includes `.gitignore` patterns for common IDEs but does not commit IDE-specific configurations. Excluded directories include:

- `.vscode/` - VS Code settings
- `.idea/` - JetBrains IDEs
- `.cargo/config.toml` - Local Cargo configuration

This allows developers to maintain their own IDE preferences without affecting the shared codebase.

**Sources:** [.gitignore:7-9]()

### Feature Flags

The SDK supports multiple feature flags that affect the build. Key flags include:

- `openssl` (default) - Use OpenSSL for cryptography
- `rust_native_crypto` - Use pure Rust cryptography (alternative to OpenSSL)
- `file_io` - Enable file system operations
- `http` - Enable HTTP client functionality
- `add_thumbnails` - Support automatic thumbnail generation

For detailed feature flag documentation, see [Core SDK](#2).

## Code Quality Standards and Tools

The project maintains code quality through automated tooling integrated into the development workflow. The following diagram shows how these tools are organized:

### Code Quality Tool Integration

```mermaid
graph TB
    subgraph "Local Development"
        Dev["Developer"]
        PreCommit["Pre-commit Checks<br/>(optional)"]
        Dev --> PreCommit
    end
    
    subgraph "Pull Request Validation"
        PRTitle[".github/workflows/pr_title.yml"]
        T1A[".github/workflows/tier1a.yml"]
        
        PRTitle --> CommitlintRS["commitlint-rs"]
        T1A --> Clippy["cargo clippy"]
        T1A --> Fmt["cargo fmt --check"]
        T1A --> Deny["cargo deny check"]
        T1A --> SemVer["cargo-semver-checks"]
        T1A --> Tests["cargo test"]
    end
    
    subgraph "Dependency Management"
        Dependabot[".github/dependabot.yml"]
        Dependabot --> CargoDeps["Cargo dependencies<br/>(daily)"]
        Dependabot --> ActionDeps["GitHub Actions<br/>(weekly)"]
    end
    
    subgraph "Configuration Files"
        CommitlintConfig[".commitlintrc.yml"]
        GitIgnore[".gitignore"]
        
        CommitlintRS --> CommitlintConfig
    end
    
    PreCommit -.->|"triggers"| PRTitle
    PreCommit -.->|"triggers"| T1A
    
    CargoDeps --> AutoPR["Auto-generated PRs<br/>with 'update' prefix"]
    ActionDeps --> AutoPR2["Auto-generated PRs<br/>with 'chore' prefix"]
```

**Sources:** [.github/dependabot.yml:1-23](), [.gitignore:1-17]()

### Linting and Formatting

The project enforces strict linting and formatting rules:

#### Clippy Configuration

All code must pass `cargo clippy` with no warnings. The CI enforces this on every pull request through the Tier 1A workflow.

#### Rustfmt Standards

Code formatting is enforced via `cargo fmt --check`. All code must be formatted according to the default Rustfmt configuration.

### Dependency Auditing

The project uses `cargo-deny` to audit dependencies for:

- **License compliance** - Ensures all dependencies use approved licenses
- **Security vulnerabilities** - Checks against the RustSec advisory database
- **Duplicate dependencies** - Identifies version conflicts

### Semantic Versioning Checks

The `cargo-semver-checks` tool validates API changes to ensure they follow semantic versioning rules. This prevents accidental breaking changes in patch releases.

### Dependency Update Automation

Dependabot is configured to automatically create pull requests for dependency updates:

| Package Ecosystem | Update Frequency | Commit Prefix | Cooldown Period |
|------------------|------------------|---------------|-----------------|
| Cargo (Rust dependencies) | Daily | `update` | 7 days |
| GitHub Actions | Weekly | `chore` | 7 days |

The cooldown period prevents excessive PRs for frequently-updated dependencies.

**Sources:** [.github/dependabot.yml:6-22]()

## Development Workflow

The c2pa-rs project uses a pull request-based workflow with automated quality gates and release management. The following diagram shows the complete process from code changes to published releases:

### Development Lifecycle

```mermaid
graph TD
    subgraph "Development"
        Code["Write Code"]
        LocalTest["Local Testing<br/>cargo test"]
        Commit["Commit Changes<br/>(Conventional Commits)"]
        
        Code --> LocalTest
        LocalTest --> Commit
    end
    
    subgraph "Pull Request"
        PR["Open PR"]
        PRTitleCheck[".github/workflows/pr_title.yml<br/>Validate PR title"]
        T1AChecks[".github/workflows/tier1a.yml<br/>Run quality checks"]
        Review["Code Review"]
        
        Commit --> PR
        PR --> PRTitleCheck
        PR --> T1AChecks
        PRTitleCheck --> Review
        T1AChecks --> Review
    end
    
    subgraph "Optional Extended Validation"
        Label["Add 'check-release' label"]
        T1BChecks[".github/workflows/tier1b.yml<br/>Extended platform tests"]
        
        PR -.->|"optional"| Label
        Label --> T1BChecks
    end
    
    subgraph "Merge and Release"
        Merge["Merge to main"]
        ReleasePRGen["release-plz release-pr<br/>Generate release PR"]
        ReleasePRMerge["Merge release PR"]
        PublishFlow["release-plz release<br/>Publish to crates.io"]
        GitHubRelease["Create GitHub Release<br/>Build binaries"]
        
        Review --> Merge
        Merge --> ReleasePRGen
        ReleasePRGen --> ReleasePRMerge
        ReleasePRMerge --> PublishFlow
        PublishFlow --> GitHubRelease
    end
```

**Sources:** [.github/workflows/pr_title.yml:1-112](), [release-plz.toml:1-72]()

### Conventional Commit Requirements

All commits and PR titles must follow the Conventional Commits specification. This is enforced through `commitlint-rs` in the PR title validation workflow.

#### Commit Type Mapping

| Type | Version Impact | Usage | Included in Changelog |
|------|---------------|-------|----------------------|
| `feat` | Minor bump | New features or API additions | Yes (Added section) |
| `fix` | Patch bump | Bug fixes | Yes (Fixed section) |
| `docs` | Patch bump | Documentation updates | Yes (Documentation section) |
| `perf` | Patch bump | Performance improvements | Yes (Performance section) |
| `refactor` | Patch bump | Code refactoring | Yes (Refactored section) |
| `test` | Patch bump | Test additions/changes | Yes (Testing section) |
| `update` | Patch bump | Dependency updates (Dependabot) | No |
| `chore` | No release | Maintenance work | No |
| `revert` | Patch bump | Revert previous changes | Yes (Reverted section) |

#### Valid Scopes

Commits may optionally include a scope from this list:

- `sdk` - Changes to the c2pa core library
- `c2patool` - Changes to the CLI tool
- `export_schema` - Changes to the schema export utility
- `make_test_images` - Changes to the test image generator

#### Commit Format Examples

Valid commit messages:
```
feat(sdk): add support for WebP format
fix(c2patool): correct thumbnail generation on Windows
docs: update installation instructions
chore: update CI configuration
```

Invalid commit messages (will be rejected):
```
Add new feature  # Missing type
feat add feature  # Missing colon
feat(invalid): new feature  # Invalid scope
```

**Sources:** [.commitlintrc.yml:1-49](), [.github/workflows/pr_title.yml:1-112]()

### Build Artifact Management

The `.gitignore` configuration ensures clean repositories by excluding generated files and platform-specific artifacts:

#### Ignored Patterns

| Pattern | Purpose |
|---------|---------|
| `/target/` | Primary Rust build output directory |
| `**/*.rs.bk` | Rustfmt backup files |
| `**/*.tmp*` | Temporary files from any tool |
| `.DS_Store` | macOS file system metadata |
| `.idea/` | JetBrains IDE configurations |
| `.vscode/` | VS Code configurations |
| `.secrets/` | Local development secrets |
| `.cargo/config.toml` | Local Cargo configuration overrides |
| `cli/target/` | CLI-specific test outputs |
| `/semver-checks/target/` | Semver check tool artifacts |

The repository only commits source code and essential configuration files. All IDE settings, build artifacts, and local development configurations remain untracked.

**Sources:** [.gitignore:1-17]()

## Workspace Organization

The c2pa-rs repository is structured as a Rust workspace containing multiple related crates:

### Publishable Crates

| Crate | Purpose | Version Group | Special Configuration |
|-------|---------|---------------|----------------------|
| `c2pa` | Core SDK library | `c2pa-rs` | Main crate, changelog in repo root |
| `c2patool` | Command-line tool | Independent | Includes binary builds |
| `c2pa-c-ffi` | C language bindings | `c2pa-rs` | Publishes with `rust_native_crypto` feature |

### Development-Only Crates

| Crate | Purpose | Publishing |
|-------|---------|------------|
| `c2pa_macros` | Internal macros | Disabled (`publish = false`) |
| `export_schema` | Schema generation utility | Disabled (`publish = false`) |
| `make_test_images` | Test asset generation | Disabled (`publish = false`) |

The version group system ensures that `c2pa` and `c2pa-c-ffi` maintain synchronized version numbers, as they represent different interfaces to the same core functionality.

**Sources:** [release-plz.toml:42-71]()

---

