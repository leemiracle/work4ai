<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/craft-ai-integrations · page 10 Quality, CI and Contribution · fetched 2026-11-16 -->

# Quality, CI and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/mutation.yml](.github/workflows/mutation.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [deny.toml](deny.toml)

</details>



This page provides a high-level overview of the quality assurance, continuous integration (CI), and contribution guidelines for the `craft-ai-integrations` codebase. It outlines the verification strategy, including CI jobs, dependency policies, mutation testing, and rules for contributing to the project.

## CI Pipeline and Dependency Policy

The project employs a robust CI pipeline to ensure code quality and maintainability. This pipeline includes automated checks for code formatting, linting, and compilation for specific targets like WebAssembly (Wasm). It also enforces a strict dependency policy using `cargo-deny` to manage advisories, licenses, and source origins.

For details, see [CI Pipeline and Dependency Policy](#10.1).

### CI Workflow Overview

```mermaid
graph TD
    A[Push to main / Pull Request] --> B{GitHub Actions Trigger};
    B --> C[Lint Job];
    C --> C1[Format Check];
    C --> C2[Clippy Warnings];
    C --> C3[Wasm Target Check: craft-ai-core];
    C --> C4[Wasm Target Check: craft-ai-features];
    B --> D[Test Job];
    D --> D1[Run all workspace tests on Ubuntu];
    D --> D2[Run all workspace tests on Windows];
    D --> D3[Run all workspace tests on macOS];
    B --> E[Deny Job];
    E --> E1[Check Advisories];
    E --> E2[Check Licenses];
    E --> E3[Check Sources];
    C1 & C2 & C3 & C4 & D1 & D2 & D3 & E1 & E2 & E3 --> F{All Checks Pass?};
    F -- Yes --> G[Merge to main / PR Approved];
    F -- No --> H[Failure Notification];

    subgraph "CI Jobs (.github/workflows/ci.yml)"
        C; D; E;
    end
```
Sources: [.github/workflows/ci.yml:1-62]()

### Dependency Policy Enforcement

The `deny.toml` configuration [deny.toml:1-45]() defines the rules for `cargo-deny`. This includes:
*   **Advisories**: Denying yanked crates and ignoring specific known issues [deny.toml:6-12]().
*   **Licenses**: Allowing a predefined set of open-source licenses [deny.toml:14-36]().
*   **Sources**: Restricting allowed registries to `crates.io-index` [deny.toml:42-45]().

## Mutation Testing Harness

To ensure the effectiveness of the test suite, the project utilizes a mutation testing harness. This system deliberately introduces small, "mutant" changes (bugs) into the codebase and verifies that existing tests fail as a result. This helps identify areas where tests might be insufficient. The `tools/mutation/mutation_check.py` script orchestrates these checks, grouping them into specific cases.

For details, see [Mutation Testing Harness](#10.2).

### Mutation Testing Workflow

```mermaid
graph TD
    A[Developer Triggers Workflow] --> B{Select Mutation Group};
    B -- e.g., "u3" --> C[Checkout Code];
    C --> D[Install Rust Toolchain];
    D --> E[Restore Rust Cache];
    E --> F[Run tools/mutation/mutation_check.py];
    F -- Passes --> G[Mutation Caught];
    F -- Fails --> H[Mutant Survived];
    G --> I[Test Suite is Robust];
    H --> J[Improve Test Coverage];

    subgraph "Mutation Workflow (.github/workflows/mutation.yml)"
        B; C; D; E; F;
    end
```
Sources: [.github/workflows/mutation.yml:1-35]()

## Testing Conventions and Contributing

This section outlines the conventions for writing tests and the general rules for contributing to the project. It covers various test rig patterns, how ignored live tests are handled, coding standards, panic policies, and the process for reporting security vulnerabilities.

For details, see [Testing Conventions and Contributing](#10.3).

### Contribution Guidelines

Key contribution rules include:
*   **Test First**: Write failing tests before implementing new logic [CONTRIBUTING.md:30-32]().
*   **Deliberate-Bug Checks**: Safety rules must be verified with mutation tests [CONTRIBUTING.md:33-34]().
*   **Small Files**: Keep files under 500 lines to maintain readability and focus [CONTRIBUTING.md:35-37]().
*   **Wasm-Safe `ai-core`**: The `craft-ai-core` crate must remain small, Wasm-compatible, and free of I/O or async runtimes [CONTRIBUTING.md:38-40]().
*   **No Unsafe Code**: The workspace explicitly forbids `unsafe` Rust code [CONTRIBUTING.md:41]().
*   **Secret Handling**: No secrets in the repository or logs; use `ai-native` secret stores [CONTRIBUTING.md:42-43]().
*   **Clear Verification**: Explicitly state what was tested (live, scripted, or not at all) [CONTRIBUTING.md:44-45]().

### Security Reporting

Security vulnerabilities should be reported privately through GitHub's security advisory feature [SECURITY.md:7-9](). This ensures sensitive information is not exposed publicly. The project is particularly interested in issues related to API key handling, consent management, file downloads, network requests, and TLS configuration [SECURITY.md:16-24]().
Sources: [CONTRIBUTING.md:1-59](), [SECURITY.md:1-27](), [.github/ISSUE_TEMPLATE/config.yml:1-5]()

---

