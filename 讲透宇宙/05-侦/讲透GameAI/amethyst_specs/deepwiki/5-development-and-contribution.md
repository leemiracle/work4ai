<!-- source: DeepWiki mcp.deepwiki.com · repo amethyst/specs · page 5 Development and Contribution · fetched 2026-11-12 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .github/workflows/website.yml
- CHANGELOG.md
- README.md
- deny.toml

</details>



This document provides comprehensive guidelines for developers who want to contribute to the Specs ECS framework. It covers the development workflow, testing infrastructure, CI/CD configuration, documentation practices, and dependency management. For information about specific features or systems within Specs, please refer to the respective wiki pages in the [Core Systems](#2) or [Advanced Features](#3) sections.

## Setting Up Your Development Environment

Before contributing to Specs, you need to set up your development environment. Specs requires Rust 1.70.0 or higher as its minimum supported Rust version (MSRV).

```mermaid
flowchart TD
    A["1. Fork Repository"] --> B["2. Clone Repository"]
    B --> C["3. Install Rust Toolchain (1.70.0+)"]
    C --> D["4. Install Development Tools"]
    D --> E["5. Run Tests"]
    E --> F["6. Make Changes"]
    F --> G["7. Submit PR"]
    
    D --> D1["cargo-hack"]
    D --> D2["mdbook (for documentation)"]
    D --> D3["cargo-deny (for dependency checks)"]
```

Sources: [README.md:34-34](), [.github/workflows/ci.yml:28-28]()

### Installation Steps

1. Fork the Specs repository at https://github.com/amethyst/specs
2. Clone your fork to your local machine
3. Ensure you have Rust 1.70.0 or higher installed
4. Install development tools (optional but recommended):
   - `cargo-hack` for testing multiple feature combinations
   - `mdbook` for documentation development
   - `cargo-deny` for dependency checking

## Contribution Guidelines

Specs welcomes contributions from developers of all experience levels. The project follows these basic guidelines:

- New contributors can look for issues labeled "easy" or "good first issue" to get started
- All contributions are assumed to be dual-licensed under Apache-2.0/MIT
- Follow the Rust formatting standards and use `cargo fmt` before submitting PRs
- Add tests for new functionality

Sources: [README.md:122-126]()

## Testing Infrastructure

Specs has a comprehensive testing infrastructure to ensure code quality and prevent regressions.

```mermaid
flowchart LR
    subgraph "Testing Process"
        A["Unit Tests"] --> B["Feature Combination Tests"]
        B --> C["Miri Tests (Advanced)"]
    end
    
    subgraph "Testing Commands"
        D["cargo test"]
        E["cargo hack test --workspace \n--each-feature"]
        F["./miri.sh"]
    end
    
    A --- D
    B --- E
    C --- F
```

Sources: [.github/workflows/ci.yml:58-64](), [.github/workflows/ci.yml:81-94]()

### Running Tests

To run the basic test suite:

```
cargo test
```

To test all feature combinations:

```
cargo hack test --workspace --each-feature
```

For advanced memory safety checks, you can use Miri (requires nightly Rust):

```
rustup toolchain install nightly --component miri
rustup override set nightly
cargo miri setup
./miri.sh
```

The CI system automatically runs tests on multiple platforms (Linux, macOS, Windows) and multiple Rust toolchains (stable, beta, nightly, and MSRV 1.70.0).

## CI/CD Configuration

Specs uses GitHub Actions for continuous integration and deployment of documentation.

```mermaid
graph TD
    subgraph "Continuous Integration"
        A["Push to Repository"] --> B["Trigger CI Workflow"]
        B --> C["Run on Multiple OS/Toolchains"]
        C --> D["Format Check"]
        C --> E["Feature Combination Tests"]
        C --> F["Miri Tests"]
    end
    
    subgraph "Documentation Deployment"
        G["Push to Master Branch"] --> H["Build Documentation"]
        H --> I["Build Tutorial Book"]
        H --> J["Generate API Docs"]
        H --> K["Build Website"]
        I --> L["Deploy to GitHub Pages"]
        J --> L
        K --> L
    end
```

Sources: [.github/workflows/ci.yml:1-94](), [.github/workflows/website.yml:1-120]()

### CI Workflow

The CI workflow is triggered on:
- Pushes to `main`, `master`, `staging`, and `trying` branches
- Pull requests to any branch

The CI process:
1. Runs tests on multiple operating systems (Linux, macOS, Windows)
2. Tests against multiple Rust toolchains (stable, beta, nightly, and 1.70.0)
3. Performs code formatting checks using `rustfmt`
4. Runs tests with all feature combinations using `cargo-hack`
5. Performs memory safety checks with Miri

### Documentation Workflow

The documentation workflow:
1. Builds the tutorial book with `mdbook`
2. Generates API documentation with `cargo doc`
3. Builds the website with Zola
4. Deploys the compiled documentation to GitHub Pages

## Documentation Guidelines

Good documentation is crucial for the Specs project. There are three main types of documentation:

```mermaid
graph TD
    A["Specs Documentation"] --> B["API Documentation"]
    A --> C["Tutorial Book"]
    A --> D["Website"]
    
    B --> B1["Inline Code Comments"]
    B --> B2["Module-level Documentation"]
    C --> C1["Getting Started Guide"]
    C --> C2["Advanced Tutorials"]
    D --> D1["Landing Page"]
    D --> D2["Reference Materials"]
```

Sources: [.github/workflows/website.yml:16-85]()

### API Documentation

- Use doc comments `///` for functions, structs, and modules
- Include examples where appropriate
- Document all public APIs
- Build with `cargo doc --all --features "parallel serde derive uuid_entity storage-event-control"`

### Tutorial Book

The tutorial book is written in Markdown and built with `mdbook`. It's located in the `docs/tutorials` directory.

### Building Documentation Locally

To build the documentation locally:

1. API documentation:
   ```
   cargo doc --all --features "parallel serde derive uuid_entity storage-event-control"
   ```

2. Tutorial book:
   ```
   cd docs/tutorials
   mdbook build
   ```

3. Website:
   ```
   cd docs/website
   zola build
   ```

## Dependency Management and Licensing

Specs uses `cargo-deny` to manage dependencies and ensure license compliance.

```mermaid
flowchart LR
    A["New Dependency"] --> B["License Check"]
    B --> C{"License Allowed?"}
    C -- "Yes" --> D["Version Check"]
    C -- "No" --> E["Reject Dependency"]
    D --> F{"Multiple Versions?"}
    F -- "Yes" --> G["Flag for Review"]
    F -- "No" --> H["Accept Dependency"]
```

Sources: [deny.toml:1-34]()

### Allowed Licenses

Specs only accepts dependencies with the following licenses:
- MIT
- Apache-2.0
- Unlicense
- BSD-3-Clause

Copyleft licenses are explicitly denied.

### Dependency Guidelines

When adding new dependencies:
- Avoid multiple versions of the same dependency
- Do not use wildcard version specifications
- Only use dependencies from known registries or Git repositories
- Be aware of security advisories for dependencies

## Release Process

The release process for Specs is documented in the changelog. Each release includes:

```mermaid
graph TD
    A["Prepare Release"] --> B["Update Version Number"]
    B --> C["Update CHANGELOG.md"]
    C --> D["Run Final Tests"]
    D --> E["Create Release Tag"]
    E --> F["Publish to crates.io"]
```

Sources: [CHANGELOG.md:1-155]()

### Changelog Format

The changelog follows a standard format with:
- Version number and release date
- List of changes with links to relevant PRs
- Breaking changes explicitly marked
- Changes to MSRV noted when applicable

Recent releases include:
- 0.20.0 (2023-09-24): MSRV update to 1.70.0, refactor of `Join` and related traits
- 0.19.0 (2023-06-10): MSRV update to 1.65.0, bug fixes in entity deletion
- 0.18.0 (2022-07-02): MSRV update to 1.56.1

## Contributing to Specific Components

Below is a table of the main components in Specs and how to contribute to each:

| Component | Description | Development Focus | Files |
|-----------|-------------|------------------|-------|
| Core ECS | Entity, Component, System traits | Performance, safety | `src/world/`, `src/storage/` |
| Storage System | Component storage implementations | Memory efficiency, access patterns | `src/storage/` |
| Dispatcher | System execution and parallelism | Dependency resolution, execution order | `src/dispatcher/` |
| Join System | Entity iteration and filtering | Performance, ergonomics | `src/join/` |
| Save/Load | Serialization and deserialization | Data preservation, backwards compatibility | `src/saveload/` |

When contributing to these components, consider:
1. The impact on existing code and backward compatibility
2. Performance implications, especially for hot paths
3. Thread safety when using parallel features
4. Proper documentation for new functionality

Sources: Based on system overviews in the provided repository description

## Getting Help

If you need help while contributing to Specs, you can:
- Join the [Specs Gitter channel](https://gitter.im/slide-rs/specs)
- Open an issue on GitHub for technical questions
- Ask questions in pull requests

Sources: [README.md:10-14]()

---

