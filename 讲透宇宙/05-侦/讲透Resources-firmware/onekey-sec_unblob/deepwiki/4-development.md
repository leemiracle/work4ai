<!-- source: DeepWiki mcp.deepwiki.com · repo onekey-sec/unblob · page 4 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-dependencies/action.yml](.github/actions/setup-dependencies/action.yml)
- [.github/actions/setup-git-lfs/action.yml](.github/actions/setup-git-lfs/action.yml)
- [.github/workflows/CI.yml](.github/workflows/CI.yml)
- [.github/workflows/build-nix.yml](.github/workflows/build-nix.yml)
- [.github/workflows/check-mergeable.yml](.github/workflows/check-mergeable.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [Dockerfile](Dockerfile)
- [docs/api.md](docs/api.md)
- [docs/development.md](docs/development.md)
- [docs/extractors.md](docs/extractors.md)
- [docs/glossary.md](docs/glossary.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [docs/support.md](docs/support.md)
- [docs/unblob_architecture.webp](docs/unblob_architecture.webp)
- [tests/test_parser.py](tests/test_parser.py)

</details>



This page provides guidance for contributors to the unblob project, detailing how to set up a development environment, run tests, understand the continuous integration pipeline, and contribute new format handlers. For information about using unblob as a tool, see [Overview](#1) and [Installation](#1.2).

## Setting Up a Development Environment

Before you can contribute to unblob, you need to set up your development environment with the necessary tools and dependencies.

### Required Tools

To develop unblob, you'll need the following tools:

- **Python**: Version 3.10 or above (3.9 is the minimum, but 3.10+ is used in CI) [[docs/development.md:29-30](), [.github/workflows/CI.yml:96-96]()]
- **Git**: For version control [[docs/development.md:32-33]()]
- **Git LFS**: For handling large integration test files [[docs/development.md:41-42]()]
- **pre-commit**: For running checks like linters and formatters [[docs/development.md:38-40]()]
- **Rust**: For building performance-critical components via `maturin` [[docs/development.md:44-46]()]
- **uv**: The primary package manager for Python dependencies [[docs/development.md:35-36]()]

### Environment Setup Process

The diagram below shows the process for setting up a development environment:

```mermaid
flowchart TB
    start["Start Development Setup"] --> prereqs["Install Prerequisites"]
    prereqs --> clone["Clone Repository"]
    
    subgraph prereq["Prerequisites"]
        python["Python 3.10+"]
        git["Git"]
        gitlfs["Git LFS"]
        precommit["pre-commit"]
        rust["Rust Toolchain"]
        uv["uv Package Manager"]
    end
    
    subgraph setup["Setup Process"]
        clone --> lfs["Set up Git LFS: git lfs install"]
        lfs --> lfscheck["Git LFS checkout"]
        lfscheck --> deps["Install Dependencies: uv sync --all-extras --dev"]
        deps --> hooks["Set up pre-commit: pre-commit install"]
        hooks --> ready["Ready for Development"]
    end
    
    python -.-> prereqs
    git -.-> prereqs
    gitlfs -.-> prereqs
    precommit -.-> prereqs
    rust -.-> prereqs
    uv -.-> prereqs
```

Sources: [docs/development.md:25-106](), [.github/actions/setup-dependencies/action.yml:1-51]()

For detailed instructions, see [Setting Up Development Environment](#4.1).

## Testing

The testing framework consists of unit tests, integration tests, and Rust-specific tests. Integration tests are especially important for verifying the functionality of format handlers and require Git LFS to be initialized.

```mermaid
flowchart TB
    subgraph teststruct["Test Structure"]
        unit["Unit Tests"]
        integration["Integration Tests"]
        rust["Rust Math/Sandbox Tests"]
    end
    
    subgraph testcmds["Testing Commands"]
        pytest["uv run pytest --with-e2e"]
        cargotest["cargo test"]
    end
    
    subgraph integprocess["Integration Test Process"]
        input["tests/integration/.../__input__"]
        rununblob["unblob Engine"]
        compare["Verification"]
        expected["tests/integration/.../__output__"]
    end
    
    unit --> pytest
    integration --> pytest
    rust --> cargotest
    
    input --> rununblob
    rununblob --> compare
    expected --> compare
```

Sources: [docs/development.md:119-126](), [.github/workflows/CI.yml:113-113](), [.github/workflows/CI.yml:137-137]()

For details on test fixtures and running the full suite, see [Testing](#4.2).

## CI/CD Pipeline

The unblob project uses GitHub Actions for continuous integration and deployment. The pipeline automates building, testing, and multi-platform distribution.

```mermaid
flowchart TB
    trigger["Push / PR / Tag"] --> ci[".github/workflows/CI.yml"]
    
    subgraph checks["Static Analysis"]
        precommit["check_pre_commit"]
        pyright["check_pyright"]
        codeql["CodeQL Scan"]
    end
    
    subgraph tests["Execution"]
        pytests["run_python_tests (3.10-3.14)"]
        rusttests["run_rust_tests (Linux/macOS)"]
    end
    
    subgraph artifacts["Build & Release"]
        linuxwheels["build_linux_wheels (x86_64/aarch64)"]
        macoswheels["build_macos_wheels"]
        docker["build-image (GHCR)"]
        pypi["release (PyPI)"]
    end
    
    ci --> checks
    checks --> tests
    tests --> artifacts
```

Sources: [.github/workflows/CI.yml:1-153](), [.github/workflows/codeql-analysis.yml:1-53](), [.github/workflows/scorecard.yml:1-48]()

For details on workflow triggers and release management, see [CI/CD](#4.3).

## Writing Handlers for New Formats

Contributing to unblob often involves adding support for new file formats by creating a handler class.

### Handler Types

- **Handler**: Base abstract class for searching and validating chunks [[docs/development.md:133-152]()].
- **StructHandler**: Specialization for formats defined by C structures [[docs/development.md:173-192]()].
- **DirectoryHandler**: Used for multi-file formats where data is split across volumes [[docs/index.md:105-109]()].

### Example Implementation

Every handler must define `PATTERNS` for `Hyperscan` and implement `calculate_chunk` to determine the `end_offset` [[docs/development.md:133-166]()].

```python
class MyFormatHandler(StructHandler):
    NAME = "myformat"
    PATTERNS = [HexString("4D 59 46 4D 54")] # "MYFMT"
    C_DEFINITIONS = "typedef struct { uint32 size; } header_t;"
    HEADER_STRUCT = "header_t"

    def calculate_chunk(self, file, start_offset):
        header = self.parse_header(file)
        return ValidChunk(start_offset=start_offset, end_offset=start_offset + header.size)
```

Sources: [docs/development.md:133-192](), [docs/index.md:84-110]()

## Documentation

Documentation is built using `mkdocs` with the `material` theme. The `Documentation` workflow automatically deploys changes from the `main` or `docs` branches to GitHub Pages [[.github/workflows/documentation.yml:1-33]()].

To build locally:
```bash
uv sync --only-group docs
uv run mkdocs serve
```

Sources: [.github/workflows/documentation.yml:21-32](), [docs/development.md:114-118]()

For the style guide and deployment details, see [Documentation](#4.4).

---

