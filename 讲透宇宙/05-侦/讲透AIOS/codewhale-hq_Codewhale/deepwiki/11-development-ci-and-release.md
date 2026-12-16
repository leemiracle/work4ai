<!-- source: DeepWiki mcp.deepwiki.com · repo codewhale-hq/Codewhale · page 11 Development, CI and Release · fetched 2026-11-16 -->

# Development, CI and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/nextest.toml](.config/nextest.toml)
- [.github/scripts/release-workflows.test.js](.github/scripts/release-workflows.test.js)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/release-artifacts.yml](.github/workflows/release-artifacts.yml)
- [.github/workflows/release-candidate.yml](.github/workflows/release-candidate.yml)
- [.github/workflows/release-parity.yml](.github/workflows/release-parity.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [crates/tui/AGENTS.md](crates/tui/AGENTS.md)
- [scripts/dev-cargo.sh](scripts/dev-cargo.sh)
- [scripts/dev-test.sh](scripts/dev-test.sh)
- [scripts/release/crates.sh](scripts/release/crates.sh)
- [scripts/release/windows-terminal-clipboard.mjs](scripts/release/windows-terminal-clipboard.mjs)
- [scripts/release/windows-terminal-clipboard.ps1](scripts/release/windows-terminal-clipboard.ps1)
- [scripts/test-tui-hermetic.sh](scripts/test-tui-hermetic.sh)
- [scripts/test_ci_migration_wiring.py](scripts/test_ci_migration_wiring.py)
- [scripts/with-hermetic-test-home.sh](scripts/with-hermetic-test-home.sh)
- [scripts/with-hermetic-test-home.test.sh](scripts/with-hermetic-test-home.test.sh)
- [web/AGENTS.md](web/AGENTS.md)

</details>



This parent page provides a high-level overview of the development workflow, testing infrastructure, continuous integration (CI) gates, and release engineering practices for Codewhale. Codewhale is maintained with strict code-first rules, comprehensive testing tiers, automated quality gates, and a deterministic release pipeline.

For detailed breakdowns of specific sub-topics, consult the child pages linked throughout this document.

---

## 11.1. Contributing and Repo Conventions

Contributor workflows are governed by canonical guidance files (`AGENTS.md` and `CLAUDE.md`) which define behavior, coding standards, and decision hierarchies such as the "ponytail method" (favoring the minimal code that works and reusing existing code) [AGENTS.md:7-23] [CLAUDE.md:1-12]. Maintainers follow direct-main permissions where verified slices land directly on `main` via focused gates, while external contributions go through standard review loops [AGENTS.md:66-70]. Development helper scripts handle environment set up, Hermes test isolation, and test execution [crates/tui/AGENTS.md:45-50].

For details, see [Contributing and Repo Conventions](#11.1).

Sources: `AGENTS.md:1-123` [], `CLAUDE.md:1-12` [], `crates/tui/AGENTS.md:1-58` []

---

## 11.2. Testing Infrastructure

Codewhale utilizes `cargo-nextest` configured via [.config/nextest.toml]() to execute test suites in isolated processes with strict timeout boundaries and test-group serialization [.|.config/nextest.toml:1-53]. Testing harnesses include cucumber PTY integration tests, golden snapshots, and portable session test crates that validate behavior across multiple platforms without leaking process-global state [.|.config/nextest.toml:4-8].

For details, see [Testing Infrastructure](#11.2).

Sources: [.config/nextest.toml:1-121] []

---

## 11.3. CI Pipelines and Budget Gates

Continuous integration is managed via GitHub Actions workflows [.[github/workflows/ci.yml:1-47]()]. Change-detection classifiers optimize build jobs by running heavy test paths selectively based on modified file paths [.[github/workflows/ci.yml:48-159]()]. CI gates enforce ratchet budgets, checking dead code counts, blocking calls, and runtime contracts using automated test scripts like `scripts/release-workflows.test.js` [.[github/scripts/release-workflows.test.js:1-72]()].

For details, see [CI Pipelines and Budget Gates](#11.3).

Sources: [.github/workflows/ci.yml:1-159] [], [.github/scripts/release-workflows.test.js:1-146] []

---

## 11.4. Release and Packaging

Releasing a new version of Codewhale requires traversing validation, parity checks, artifact building, and publishing pipelines [.[github/workflows/release.yml:1-149]()]. Version consistency is programmatically checked across workspace `Cargo.toml` files, `npm` packages, and extension descriptors [.[github/workflows/release.yml:84-111]()]. Crates are published in strict dependency order defined by `scripts/release/crates.sh` [scripts/release/crates.sh:1-44], followed by the generation of precompiled binaries, container images, and packaging manifests.

For details, see [Release and Packaging](#11.4).

Sources: [.github/workflows/release.yml:1-181] [], [.github/workflows/release-artifacts.yml:1-167] [], [.github/workflows/release-candidate.yml:1-140] [], `scripts/release/crates.sh:1-44` []

---

## Developer and CI Workflow Architecture

The following diagram bridges natural language specifications to the underlying code entities, scripts, and configuration files that execute local development and CI validation gates.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Developer Contribution"] --> B["Repo Guidance"]
        B --> C["Local Test Run"]
        C --> D["CI Push / PR"]
    end

    subgraph "CodeEntitySpace"
        B --> E["AGENTS.md"]
        B --> F["CLAUDE.md"]
        C --> G["scripts/dev-test.sh"]
        C --> H[".config/nextest.toml"]
        D --> I[".github/workflows/ci.yml"]
        I --> J["scripts/release-workflows.test.js"]
    end
```
Sources: `AGENTS.md:1-123` [], `CLAUDE.md:1-12` [], `[scripts/dev-test.sh]()` [], `[.config/nextest.toml:1-120]()` [], `[.github/workflows/ci.yml:1-47]()` [], `[.github/scripts/release-workflows.test.js:1-72]()` []

---

## Release Engineering Pipeline

The release pipeline coordinates candidate validation, parity testing, and sequential crate publishing.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Release Tag Push"] --> B["Candidate Validation"]
        B --> C["Workspace Parity Check"]
        C --> D["Artifact Compilation"]
        D --> E["Crate Publish Order"]
    end

    subgraph "CodeEntitySpace"
        A --> F[".github/workflows/release.yml"]
        B --> G[".github/workflows/release-candidate.yml"]
        C --> H[".github/workflows/release-parity.yml"]
        D --> I[".github/workflows/release-artifacts.yml"]
        E --> J["scripts/release/crates.sh"]
    end
```
Sources: `[.github/workflows/release.yml:1-181]()` [], `[.github/workflows/release-candidate.yml:1-139]()` [], `[.github/workflows/release-parity.yml:1-30]()` [], `[.github/workflows/release-artifacts.yml:1-50]()` [], `scripts/release/crates.sh:1-44` []

---

