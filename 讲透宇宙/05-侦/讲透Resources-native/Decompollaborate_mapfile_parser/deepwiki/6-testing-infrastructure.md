<!-- source: DeepWiki mcp.deepwiki.com · repo Decompollaborate/mapfile_parser · page 6 Testing Infrastructure · fetched 2026-11-16 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linting.yml](.github/workflows/linting.yml)
- [.github/workflows/maturin_upload_pypi.yml](.github/workflows/maturin_upload_pypi.yml)
- [.github/workflows/md_lint.yml](.github/workflows/md_lint.yml)
- [.github/workflows/publish_crate.yml](.github/workflows/publish_crate.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [requirements.txt](requirements.txt)
- [tests/README.md](tests/README.md)

</details>



The `mapfile_parser` testing infrastructure is designed to ensure the accuracy of the parsing engine across multiple linker formats and platforms, while maintaining stability through a hybrid Rust/Python architecture. The suite relies on a comprehensive map file corpus, snapshot-based regression testing, and a multi-platform CI/CD pipeline.

## Test Strategy Overview

The repository employs a "Golden Master" or snapshot testing approach. Instead of manually writing assertions for every symbol in a map file, the suite parses a collection of real-world map files and compares the resulting data structures against saved expected outputs.

### Natural Language to Code Entity Mapping

The following diagram illustrates how the testing concepts map to specific scripts and workflows in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Test Corpus"]
        B["Snapshot Testing"]
        C["Integration Testing"]
        D["Multi-platform Validation"]
    end

    subgraph "Code Entity Space"
        A1["tests/maps/"]
        B1["tests/update_outputs.py"]
        B2["check_if_output_files_changed"]
        C1["check_frontends"]
        D1["maturin-action"]
        D2["ci_check_wheel.sh"]
    end

    A --> A1
    B --> B1
    B --> B2
    C --> C1
    D --> D1
    D --> D2
```

**Sources:**
- [.github/workflows/tests.yml:7-22]()
- [.github/workflows/tests.yml:118-133]()
- [.github/workflows/maturin_upload_pypi.yml:57-63]()
- [tests/README.md:3-13]()

## Map File Corpus and Snapshots

The core of the validation logic resides in `tests/maps/`, which contains a variety of map files organized by linker type (e.g., `gnuld`, `mwld`, `ld.lld`) and platform (e.g., `n64`, `gcn`, `wii`) [tests/README.md:5-8](). 

The script `tests/update_outputs.py` acts as the primary tool for generating and updating the expected JSON snapshots of these parsed maps [.github/workflows/tests.yml:53-55](). In CI, the `check_if_output_files_changed` job runs this script and uses `tj-actions/verify-changed-files` to ensure that no pull request inadvertently changes the parsing logic without an intentional update to the snapshots [.github/workflows/tests.yml:7-67]().

For details on the directory structure and how to add new test cases, see **[Test Map Corpus and Output Snapshots](#6.1)**.

**Sources:**
- [tests/README.md:1-13]()
- [.github/workflows/tests.yml:7-67]()

## CI/CD and Multi-Platform Validation

The CI infrastructure, powered by GitHub Actions, ensures the project remains healthy across its supported environments. The pipeline is split into three main categories:

1.  **Frontend Integration**: The `check_frontends` job validates that CLI tools like `sym_info`, `first_diff`, and `progress` do not crash when processing real maps [.github/workflows/tests.yml:118-189]().
2.  **Rust Core Integrity**: The `publish_crate.yml` workflow runs `cargo test` for the core logic and performs MSRV (Minimum Supported Rust Version) checks using `cargo-hack` [.github/workflows/publish_crate.yml:89-128]().
3.  **Cross-Platform Python Wheels**: Using `maturin`, the project builds and verifies wheels for Linux (x86_64, aarch64, armv7, etc.), Windows, and macOS [.github/workflows/maturin_upload_pypi.yml:17-46](). Built wheels are verified using `ci_check_wheel.sh` to ensure they are installable and functional on the target architectures [.github/workflows/maturin_upload_pypi.yml:78-91]().

For details on the automated workflows and release process, see **[CI/CD Pipeline](#6.2)**.

### Testing Lifecycle

The following diagram shows the lifecycle of a change as it passes through the testing infrastructure.

```mermaid
sequenceDiagram
    participant Developer
    participant Local as "Local Environment"
    participant CI as "GitHub Actions"
    
    Developer->>Local: Add new map to "tests/maps/"
    Developer->>Local: Run "update_outputs.py"
    Local-->>Developer: Generates .json snapshots
    Developer->>CI: Git Push
    
    rect rgb(240, 240, 240)
        Note right of CI: check_if_output_files_changed
        CI->>CI: Run "update_outputs.py"
        CI->>CI: verify-changed-files
    end
    
    rect rgb(240, 240, 240)
        Note right of CI: check_frontends
        CI->>CI: Invoke "mapfile_parser sym_info"
        CI->>CI: Invoke "mapfile_parser progress"
    end
    
    rect rgb(240, 240, 240)
        Note right of CI: Build & Verify
        CI->>CI: "cargo test"
        CI->>CI: "maturin build"
        CI->>CI: "ci_check_wheel.sh"
    end
```

**Sources:**
- [.github/workflows/tests.yml:1-189]()
- [.github/workflows/publish_crate.yml:1-150]()
- [.github/workflows/maturin_upload_pypi.yml:1-103]()

## Quality Control (Linting)

Beyond functional tests, the codebase undergoes strict static analysis:
*   **Python**: `mypy` for type checking and `ruff` for linting and formatting [.github/workflows/linting.yml:7-87]().
*   **Rust**: `cargo fmt` for style and `clippy` for idiomatic code, checked across multiple feature flag combinations (e.g., `serde`, `objdiff_report`) [.github/workflows/publish_crate.yml:7-87]().
*   **Documentation**: Markdown files are linted via `articulate/actions-markdownlint` [.github/workflows/md_lint.yml:7-17]().

**Sources:**
- [.github/workflows/linting.yml:1-87]()
- [.github/workflows/publish_crate.yml:1-88]()
- [.github/workflows/md_lint.yml:1-17]()

---

