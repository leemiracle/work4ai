<!-- source: DeepWiki mcp.deepwiki.com · repo Holzhaus/rekordcrate · page 10 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/changelog.yml](.github/workflows/changelog.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [build.rs](build.rs)
- [tests/tests_pdb.rs.in](tests/tests_pdb.rs.in)
- [tests/tests_setting.rs.in](tests/tests_setting.rs.in)

</details>



This document provides guidance for contributors who want to build, test, and contribute to the rekordcrate project. It covers the development environment setup, build system architecture, testing infrastructure, CI/CD pipeline, and contribution workflow.

For information about using rekordcrate as a library or CLI tool, see [Getting Started](#2). For API reference documentation, see [API Reference](#9).

## Development Environment Setup

### Prerequisites

The project requires:
- **Rust toolchain**: Latest stable Rust compiler
- **Python 3**: Required by pre-commit hooks
- **Git**: Version control and hooks

### Repository Setup

Clone the repository and install development dependencies:

```bash
git clone https://github.com/Holzhaus/rekordcrate
cd rekordcrate
cargo build
```

The project uses a build script that automatically generates tests from data files in the `data/` directory. The build script runs automatically during `cargo build` and `cargo test`.

### Cargo Features

The project uses several Cargo features:

| Feature | Purpose | Default |
|---------|---------|---------|
| `serde` | Enable serialization/deserialization support | Yes |
| `cli` | Build command-line interface | Yes |

Build without default features:
```bash
cargo build --no-default-features
```

Build with specific features:
```bash
cargo build --no-default-features --features serde
```

**Sources:** [build.rs:1-89](), [.github/workflows/build.yml:28-47]()

## Development Workflow

The following diagram shows the typical development workflow for contributing to rekordcrate:

```mermaid
graph TB
    subgraph "Developer Actions"
        DEV_CLONE["git clone"]
        DEV_BRANCH["git checkout -b feature-branch"]
        DEV_CODE["Edit source code"]
        DEV_TEST["cargo test"]
        DEV_COMMIT["git commit"]
        DEV_PUSH["git push"]
        DEV_PR["Create Pull Request"]
    end
    
    subgraph "Pre-commit Hooks"
        PRECOMMIT["pre-commit run"]
        PRECOMMIT_FMT["cargo fmt --check"]
        PRECOMMIT_CLIPPY["cargo clippy"]
        PRECOMMIT_REUSE["reuse lint"]
    end
    
    subgraph "Build Process"
        BUILD_RS["build.rs execution"]
        GLOB_DATA["Scan data/ directory"]
        GEN_TESTS["Generate tests from templates"]
        COMPILE["Compile Rust code"]
    end
    
    subgraph "CI Pipeline"
        CI_PRECOMMIT["Pre-commit Workflow"]
        CI_BUILD["Build Matrix Workflow"]
        CI_DOCS["Documentation Workflow"]
        CI_CHANGELOG["Changelog Workflow"]
    end
    
    DEV_CLONE --> DEV_BRANCH
    DEV_BRANCH --> DEV_CODE
    DEV_CODE --> DEV_TEST
    DEV_TEST --> BUILD_RS
    BUILD_RS --> GLOB_DATA
    GLOB_DATA --> GEN_TESTS
    GEN_TESTS --> COMPILE
    COMPILE --> DEV_COMMIT
    
    DEV_COMMIT --> PRECOMMIT
    PRECOMMIT --> PRECOMMIT_FMT
    PRECOMMIT --> PRECOMMIT_CLIPPY
    PRECOMMIT --> PRECOMMIT_REUSE
    
    PRECOMMIT --> DEV_PUSH
    DEV_PUSH --> DEV_PR
    
    DEV_PR --> CI_PRECOMMIT
    DEV_PR --> CI_BUILD
    DEV_PR --> CI_DOCS
    DEV_PR --> CI_CHANGELOG
```

**Sources:** [.github/workflows/pre-commit.yml:1-48](), [.github/workflows/build.yml:1-62]()

## Build System Architecture

### Overview

The build system uses a build script (`build.rs`) to automatically generate integration tests from real Rekordbox data files stored in the `data/` directory. This approach ensures that the parser is tested against actual file formats produced by Pioneer hardware and software.

### Build Script Structure

```mermaid
graph TB
    subgraph "build.rs Components"
        MAIN["main() function"]
        MACRO["write_test! macro"]
        RERUN["cargo:rerun-if-changed directive"]
    end
    
    subgraph "Input Files"
        DATA_DIR["data/ directory"]
        TEMPLATES["tests/*.rs.in templates"]
        
        DATA_DIR --> PDB_FILES["data/complete_export/*/PIONEER/rekordbox/export.pdb"]
        DATA_DIR --> ANLZ_FILES["data/complete_export/*/PIONEER/USBANLZ/*/*/ANLZ*.*"]
        DATA_DIR --> SETTING_FILES["data/complete_export/*/PIONEER/*.DAT"]
        DATA_DIR --> XML_FILES["data/xml/*.xml"]
        
        TEMPLATES --> PDB_TEMPLATE["tests/tests_pdb.rs.in"]
        TEMPLATES --> ANLZ_TEMPLATE["tests/tests_anlz.rs.in"]
        TEMPLATES --> SETTING_TEMPLATE["tests/tests_setting.rs.in"]
        TEMPLATES --> XML_TEMPLATE["tests/tests_xml.rs.in"]
    end
    
    subgraph "Output Files"
        OUT_DIR["OUT_DIR environment variable"]
        OUT_DIR --> GEN_PDB["tests_pdb.rs"]
        OUT_DIR --> GEN_ANLZ["tests_anlz.rs"]
        OUT_DIR --> GEN_SETTING["tests_setting.rs"]
        OUT_DIR --> GEN_XML["tests_xml.rs"]
    end
    
    MAIN --> RERUN
    RERUN --> DATA_DIR
    
    MAIN --> MACRO
    MACRO --> PDB_FILES
    MACRO --> PDB_TEMPLATE
    PDB_FILES --> GEN_PDB
    PDB_TEMPLATE --> GEN_PDB
    
    MACRO --> ANLZ_FILES
    MACRO --> ANLZ_TEMPLATE
    ANLZ_FILES --> GEN_ANLZ
    ANLZ_TEMPLATE --> GEN_ANLZ
    
    MACRO --> SETTING_FILES
    MACRO --> SETTING_TEMPLATE
    SETTING_FILES --> GEN_SETTING
    SETTING_TEMPLATE --> GEN_SETTING
    
    MACRO --> XML_FILES
    MACRO --> XML_TEMPLATE
    XML_FILES --> GEN_XML
    XML_TEMPLATE --> GEN_XML
```

**Sources:** [build.rs:1-89]()

### Build Script Components

The build script consists of:

1. **Rerun Directive** [build.rs:45-46](): Tells Cargo to rerun the build script when the `data/` directory changes
2. **write_test! Macro** [build.rs:15-42](): Generic macro that:
   - Creates an output file in `OUT_DIR`
   - Uses `glob` to find matching data files
   - Generates a test function for each data file using a template
   - Replaces `{name}` and `{filepath}` placeholders in templates
3. **Test Generation** [build.rs:52-88](): Four invocations of `write_test!` for each file type

### Test Template Format

Test templates use string interpolation with two placeholders:

| Placeholder | Purpose | Example |
|-------------|---------|---------|
| `{name}` | Test function name | `pdb_complete_export_usb1_PIONEER_rekordbox_export_pdb` |
| `{filepath}` | Absolute path to data file | `/path/to/data/complete_export/usb1/PIONEER/rekordbox/export.pdb` |

The name is generated by joining path components with underscores and replacing dots with underscores [build.rs:24-30]().

**Sources:** [build.rs:15-42](), [build.rs:24-30]()

## Test Generation Process

### PDB Test Generation

PDB tests verify that the parser can read headers and pages from real Rekordbox database files.

**Template:** [tests/tests_pdb.rs.in:1-24]()

**Generated test structure:**
1. Include file bytes using `include_bytes!` macro
2. Parse `Header` structure using `BinRead::read()`
3. Iterate through all tables in the header
4. Read pages for each table using `Header::read_pages()`
5. Print page contents for debugging

**Glob pattern:** `data/complete_export/*/PIONEER/rekordbox/export.pdb` [build.rs:54]()

### ANLZ Test Generation

ANLZ tests verify parsing of track analysis files including waveforms and beatgrids.

**Template:** Referenced in [build.rs:63-69]()

**Glob pattern:** `data/complete_export/*/PIONEER/USBANLZ/*/*/ANLZ*.*` [build.rs:64]()

### Setting Test Generation

Setting tests verify both parsing and serialization (roundtrip testing) of device configuration files.

**Template:** [tests/tests_setting.rs.in:1-14]()

**Generated test structure:**
1. Parse `Setting` structure from file bytes
2. Serialize the parsed structure back to bytes using `BinWrite::write()`
3. Assert that original and serialized bytes are identical

This roundtrip testing ensures that the parser and serializer are perfectly symmetric.

**Glob pattern:** `data/complete_export/*/PIONEER/*.DAT` [build.rs:73]()

**Sources:** [tests/tests_setting.rs.in:1-14](), [build.rs:71-79]()

### XML Test Generation

XML tests verify parsing of Rekordbox playlist export files.

**Glob pattern:** `data/xml/*.xml` [build.rs:83]()

**Sources:** [build.rs:81-88]()

## Testing Infrastructure

The project has three types of tests:

### Test Types

| Test Type | Location | Purpose |
|-----------|----------|---------|
| **Generated Tests** | `OUT_DIR/tests_*.rs` | Automated tests from real data files |
| **Unit Tests** | `src/*/test.rs` | Module-specific unit tests |
| **Integration Tests** | `tests/test_*.rs` | Manual integration tests |

### Running Tests

```bash
# Run all tests (triggers build script)
cargo test

# Run tests for specific module
cargo test pdb

# Run with specific features
cargo test --no-default-features --features serde

# Run tests with output
cargo test -- --nocapture
```

### Test Data Organization

The `data/` directory structure:

```
data/
├── complete_export/          # Full USB export directories
│   ├── usb1/
│   │   └── PIONEER/
│   │       ├── rekordbox/
│   │       │   └── export.pdb
│   │       ├── USBANLZ/
│   │       │   └── ANLZ*.DAT
│   │       └── *.DAT
│   └── usb2/
├── pdb/
│   └── unit_tests/          # Minimal PDB files for unit testing
└── xml/                     # XML playlist exports
```

Changes to any file in `data/` trigger a rebuild [build.rs:46]().

**Sources:** [build.rs:46]()

## CI/CD Pipeline

The project uses GitHub Actions with four main workflows:

### Workflow Architecture

```mermaid
graph TB
    subgraph "Triggering Events"
        PUSH["git push"]
        PR["Pull Request"]
        MAIN_PUSH["push to main branch"]
        TAG_PUSH["push tag (v*.*.*)"]
    end
    
    subgraph "Pre-commit Workflow"
        PC_CHECKOUT["actions/checkout@v5"]
        PC_CARGO["Generate Cargo.lock"]
        PC_PYTHON["Setup Python"]
        PC_RUN["pre-commit/action@v3.0.1"]
        PC_PATCH["Upload patch artifact"]
        
        PC_CHECKOUT --> PC_CARGO
        PC_CARGO --> PC_PYTHON
        PC_PYTHON --> PC_RUN
        PC_RUN -->|on failure| PC_PATCH
    end
    
    subgraph "Build Workflow"
        BUILD_FEATURES["Holzhaus/cargo-toml-features-action"]
        BUILD_MATRIX["Matrix: all feature combinations"]
        BUILD_PUBLISH["cargo publish --dry-run"]
        BUILD_TEST["cargo test"]
        BUILD_BENCH["cargo bench"]
        BUILD_DOC["cargo doc"]
        
        BUILD_FEATURES --> BUILD_MATRIX
        BUILD_MATRIX --> BUILD_PUBLISH
        BUILD_MATRIX --> BUILD_TEST
        BUILD_MATRIX --> BUILD_BENCH
        BUILD_MATRIX --> BUILD_DOC
    end
    
    subgraph "Docs Workflow"
        DOCS_CHECKOUT["actions/checkout@v5"]
        DOCS_BUILD["cargo doc --all-features"]
        DOCS_INDEX["Generate index.html redirect"]
        DOCS_DEPLOY["peaceiris/actions-gh-pages@v4"]
        
        DOCS_CHECKOUT --> DOCS_BUILD
        DOCS_BUILD --> DOCS_INDEX
        DOCS_INDEX --> DOCS_DEPLOY
    end
    
    subgraph "Changelog Workflow"
        CL_CHECKOUT["actions/checkout@v5 (fetch-depth: 0)"]
        CL_CACHE["Swatinem/rust-cache@v2"]
        CL_INSTALL["Install git-cliff"]
        CL_GENERATE["git-cliff --output CHANGELOG.md"]
        CL_COMMIT["EndBug/add-and-commit@v9"]
        
        CL_CHECKOUT --> CL_CACHE
        CL_CACHE --> CL_INSTALL
        CL_INSTALL --> CL_GENERATE
        CL_GENERATE --> CL_COMMIT
    end
    
    subgraph "Publish Job"
        PUB_CHECKOUT["actions/checkout@v5"]
        PUB_PUBLISH["cargo publish"]
        
        PUB_CHECKOUT --> PUB_PUBLISH
    end
    
    PUSH --> PC_CHECKOUT
    PR --> PC_CHECKOUT
    
    PUSH --> BUILD_FEATURES
    PR --> BUILD_FEATURES
    
    MAIN_PUSH --> DOCS_CHECKOUT
    MAIN_PUSH --> CL_CHECKOUT
    
    TAG_PUSH --> BUILD_FEATURES
    BUILD_MATRIX -->|on tag| PUB_CHECKOUT
```

**Sources:** [.github/workflows/pre-commit.yml:1-48](), [.github/workflows/build.yml:1-62](), [.github/workflows/docs.yml:1-68](), [.github/workflows/changelog.yml:1-45]()

### Pre-commit Workflow

**File:** [.github/workflows/pre-commit.yml:1-48]()

**Triggers:** Every push and pull request [.github/workflows/pre-commit.yml:4-6]()

**Purpose:** Enforces code quality standards before code review

**Steps:**
1. **Checkout:** Uses `actions/checkout@v5` [.github/workflows/pre-commit.yml:17-19]()
2. **Cargo Lock:** Generates `Cargo.lock` for consistent builds [.github/workflows/pre-commit.yml:21-24]()
3. **Python Setup:** Installs Python for pre-commit hooks [.github/workflows/pre-commit.yml:26-27]()
4. **Pre-commit Run:** Executes `pre-commit/action@v3.0.1` [.github/workflows/pre-commit.yml:29-32]()
5. **Patch Upload:** On failure, generates and uploads a patch file [.github/workflows/pre-commit.yml:34-47]()

The `SKIP: no-commit-to-branch` environment variable [.github/workflows/pre-commit.yml:32]() disables the check that prevents commits to main, since CI can commit to main.

### Build Workflow

**File:** [.github/workflows/build.yml:1-62]()

**Triggers:** Every push and pull request [.github/workflows/build.yml:3]()

**Purpose:** Tests all feature combinations and publishes on tags

**Jobs:**

1. **cargo-toml-features** [.github/workflows/build.yml:7-21]()
   - Generates all valid feature combinations using custom action
   - Outputs feature matrix for build job

2. **build** [.github/workflows/build.yml:23-47]()
   - Runs for each feature combination in parallel
   - Steps:
     - `cargo publish --dry-run`: Validates package for crates.io [.github/workflows/build.yml:41]()
     - `cargo test`: Runs all tests including generated tests [.github/workflows/build.yml:43]()
     - `cargo bench`: Runs benchmarks [.github/workflows/build.yml:45]()
     - `cargo doc`: Generates documentation [.github/workflows/build.yml:47]()

3. **publish** [.github/workflows/build.yml:49-61]()
   - Runs only on tag pushes: `startsWith(github.ref, 'refs/tags/')` [.github/workflows/build.yml:52]()
   - Publishes to crates.io using `CRATES_IO_TOKEN` secret [.github/workflows/build.yml:59-61]()

**Sources:** [.github/workflows/build.yml:1-62]()

### Documentation Workflow

**File:** [.github/workflows/docs.yml:1-68]()

**Triggers:** Pushes to main branch [.github/workflows/docs.yml:5-7]()

**Purpose:** Auto-generates and deploys rustdoc to GitHub Pages

**Steps:**
1. **Generate Docs:** `cargo doc --all-features --no-deps` [.github/workflows/docs.yml:28]()
2. **Index Generation:** Python script creates redirect to package docs [.github/workflows/docs.yml:30-61]()
3. **Deploy:** Uses `peaceiris/actions-gh-pages@v4` to publish to `gh-pages` branch [.github/workflows/docs.yml:63-67]()

The index file redirects from root to `/rekordcrate/` package documentation [.github/workflows/docs.yml:42-50]().

**Sources:** [.github/workflows/docs.yml:1-68]()

### Changelog Workflow

**File:** [.github/workflows/changelog.yml:1-45]()

**Triggers:** Pushes to main branch [.github/workflows/changelog.yml:5-7]()

**Purpose:** Automatically updates CHANGELOG.md using commit history

**Steps:**
1. **Checkout:** Uses `fetch-depth: 0` to get full git history [.github/workflows/changelog.yml:18-22]()
2. **Cache:** Uses `Swatinem/rust-cache@v2` [.github/workflows/changelog.yml:24-25]()
3. **Install:** Installs `git-cliff` version 0.9.2 [.github/workflows/changelog.yml:30-31]()
4. **Generate:** Runs `git-cliff --output CHANGELOG.md` [.github/workflows/changelog.yml:33-34]()
5. **Commit:** Uses `EndBug/add-and-commit@v9` if changes detected [.github/workflows/changelog.yml:39-44]()

The workflow checks for changes before committing [.github/workflows/changelog.yml:36-37]().

**Sources:** [.github/workflows/changelog.yml:1-45]()

## Contributing Guidelines

### Code Quality Tools

The project uses several tools to maintain code quality:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **rustfmt** | Code formatting | `.rustfmt.toml` |
| **clippy** | Linting and best practices | `Cargo.toml` |
| **reuse** | License header validation | `.reuse/` |
| **pre-commit** | Git hook automation | `.pre-commit-config.yaml` |

### Pre-commit Hooks

Install pre-commit hooks locally:

```bash
pip install pre-commit
pre-commit install
```

This runs the following checks on every commit:
- `cargo fmt --check`: Code formatting
- `cargo clippy`: Linting
- `reuse lint`: License compliance
- Trailing whitespace and EOF checks

### Contribution Workflow

1. **Fork and Clone**
   ```bash
   git clone https://github.com/YOUR_USERNAME/rekordcrate
   cd rekordcrate
   ```

2. **Create Feature Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make Changes**
   - Write code following Rust conventions
   - Add test data if adding new format support
   - Run `cargo test` to verify changes

4. **Commit**
   ```bash
   git add .
   git commit -m "feat: Add new feature"
   ```
   Pre-commit hooks run automatically

5. **Push and Create PR**
   ```bash
   git push origin feature/your-feature-name
   ```
   Create pull request on GitHub

### Commit Message Format

The project uses conventional commits for changelog generation:

- `feat:` - New features
- `fix:` - Bug fixes
- `docs:` - Documentation changes
- `test:` - Test additions or changes
- `refactor:` - Code refactoring
- `chore:` - Maintenance tasks

### Adding Test Data

To add new test data:

1. Place files in appropriate `data/` subdirectory:
   - `data/complete_export/*/` for full USB exports
   - `data/pdb/unit_tests/` for minimal PDB test cases
   - `data/xml/` for XML playlists

2. Run `cargo test` - build script automatically generates tests

3. Commit both the data files and updated test expectations

The build script will automatically discover new files matching the glob patterns and generate test cases [build.rs:20-40]().

**Sources:** [build.rs:20-40](), [build.rs:46]()

## Debugging Build Issues

### Common Issues

**Build script not regenerating tests:**
- Solution: Remove `target/` directory and rebuild
- Cause: Build script only reruns when `data/` changes [build.rs:46]()

**Test failures after adding data:**
- Check file format matches expected structure
- Run test with `--nocapture` to see parser output
- Verify file is in correct directory for glob pattern

**Feature combination failures:**
- Build locally with specific features: `cargo build --no-default-features --features FEATURES`
- Check `Cargo.toml` for feature dependencies

### Build Script Debugging

Enable build script output:
```bash
cargo clean
cargo build -vv 2>&1 | grep "Writing"
```

This shows which tests are being generated [build.rs:31]().

### CI Debugging

If CI fails but local tests pass:
- Check feature combinations: workflow tests all combinations
- Review uploaded patch artifact from pre-commit workflow
- Ensure `Cargo.lock` is committed and up-to-date

**Sources:** [build.rs:31](), [build.rs:46](), [.github/workflows/pre-commit.yml:34-47]()

---

For detailed information about specific subsystems:
- Build system implementation: See [Build System](#10.1)
- Testing strategies: See [Testing](#10.2)
- CI/CD configuration: See [CI/CD Pipeline](#10.3)
- Contribution process: See [Contributing Guidelines](#10.4)

---

