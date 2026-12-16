<!-- source: DeepWiki mcp.deepwiki.com · repo wandb/wandb · page 9 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-pr-title.yml](.github/workflows/check-pr-title.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [noxfile.py](noxfile.py)
- [package_readme.md](package_readme.md)
- [pyproject.toml](pyproject.toml)
- [tests/system_tests/test_notebooks/test_jupyter_server/conftest.py](tests/system_tests/test_notebooks/test_jupyter_server/conftest.py)

</details>



This page provides a high-level overview of the development workflow, continuous integration and deployment (CI/CD) pipeline, testing infrastructure, and code generation strategies in the Weights & Biases (`wandb`) codebase. It serves as a parent page with links to more detailed child pages covering each sub-topic.

---

## Development Workflow

Development contributions to the `wandb` codebase follow a conventional and structured process to ensure code quality and maintain the stability of the project:

- Developers work on feature branches branching off `main`.
- Commit messages must conform to the [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) specification to classify changes clearly (e.g., `feat`, `fix`, `refactor`).
- Code formatting and linting are enforced automatically via pre-commit hooks, which run checks and regenerations such as:
  - Python linting and formatting (via Ruff).
  - Go and Rust code style checks with corresponding tooling.
  - Regeneration of protobuf and GraphQL code.
- Development environments are set up with Python (3.10+), Go (1.22+), and Rust toolchains to handle language-specific components and native binaries.
- Changes are pushed as pull requests on GitHub where automated checks validate correctness before merging.

This workflow promotes high-quality, well-tested, and maintainable contributions.

Sources: [CONTRIBUTING.md:1-151](), [.pre-commit-config.yaml:1-126]()

```mermaid
flowchart TD
    Fork["Fork Repository"] --> Branch["Create Feature Branch"]
    Branch --> Code["Implement Code Changes"]
    Code --> Hooks["Run Pre-commit Hooks"]
    Hooks --> Tests["Run Tests"]
    Tests --> PR["Submit Pull Request"]
    PR --> Review["Code Review"]
    Review --> Feedback["Address Feedback"]
    Feedback --> Merge["Merge to main"]
```

---

## CI/CD Pipeline

The `wandb` repository employs GitHub Actions workflows to automate the following:

- SDK release builds targeting multiplatform wheels and source distributions.
- Building and publishing launch agent binaries.
- Running pre-commit hooks on push and pull requests.
- Static code analysis with CodeQL.
- Requirement files regeneration for pinned dependencies.

Releases involve an orchestrated pipeline that triggers builds for different Python versions and target platforms, uploads artifacts to PyPI/TestPyPI, then runs verification tests to ensure correctness. Post-release workflows create development branches for continued iteration.

For detailed workings of these workflows, see the child page:
- [CI/CD Pipeline](#9.1) — GitHub Actions orchestration for builds, releases, and code verification.

Sources: [pyproject.toml:1-221](), [.github/workflows/check-pr-title.yml:1-45](), [.github/workflows/release-sdk.yml:1-559]()

---

## Testing Infrastructure

Testing is a critical part of the `wandb` development lifecycle:

- Python tests are run with `pytest` using configuration defined in `pyproject.toml`.
- The project uses Nox to orchestrate multi-version Python testing sessions, managing isolated environments for reproducibility.
- Tests are categorized as unit, system, and functional tests, organized under `tests/`.
- Fixtures and test helpers provide sandboxed backend spies and mocks for reproducible test environments.
- Go components are tested via `go test`, and Rust components use `cargo test`.
- Coverage data from Python and Go tests is collected and reports are combined.

The testing framework is designed for parallel test execution, per-test timeouts, and CI compatibility.

For comprehensive details, see:
- [Testing Infrastructure](#9.2) — Usage of pytest, Nox sessions, and test organization.

Sources: [noxfile.py:1-201](), [pyproject.toml:122-153]()

---

## Code Generation

The codebase extensively relies on automatic code generation for core internal APIs:

- Protocol Buffers define the core IPC and API message schemas, generating Python, Go, and Rust bindings.
- GraphQL schema code is regenerated using custom tooling for Python and Go clients.
- Multi-version support is maintained by generating versioned bindings, easing backward compatibility.
- Regenerations are triggered both manually during development and automatically as part of pre-commit hooks and CI steps.

The code generation system ensures message compatibility across language components and streamlines schema updates.

Refer to:
- [Code Generation](#9.3) — Protocol Buffer and GraphQL codegen workflows and tooling.

Sources: [.pre-commit-config.yaml:60-125](), [noxfile.py:20-32]()

---

## Build System and Packaging

Building the `wandb` Python package integrates several components:

- Hatch is the primary build backend (`hatchling`), coordinating builds and versioning.
- The `hatch_build.py` and `core/hatch.py` scripts orchestrate native builds, including compiling the Go-based `wandb-core` service and Rust binaries (e.g., GPU metrics and parquet wrapper).
- Build environments support flags for race detection, coverage instrumentation, and universal wheels.
- Python wheels are structured with binary extensions, vendored dependencies, and compiled binaries.
- Requirements files are pinned per Python version and platform to ensure consistent dependency resolution.

For complete information, see:
- [Build System and Packaging](#9.4) — Build orchestration, Cargo builds, and packaging layout.

Sources: [pyproject.toml:1-221](), [hatch_build.py:1-246](), [core/hatch.py:1-107]()

---

## Performance Benchmarking

The codebase includes specialized tools to measure runtime performance and load testing:

- `tools/perf` and `tools/bench` provide harnesses to benchmark API throughput and experiment logging speed.
- These utilities enable reproducible performance regression testing and system profiling.
- Metrics gathered help guide optimizations and verify operational SLAs for logging.

For details, see:
- [Performance Benchmarking](#9.5) — Benchmarking tools and workflows.

---

## Bridging Natural Language Concepts to Code Entities

To clarify the development and internal structure, the diagrams below map prominent natural language components and features in the W&B ecosystem to their corresponding code artifacts in the repository.

### Development Workflow Key Entities

```mermaid
graph TD
    Repo["GitHub Repository\n(wandb/wandb)"]
    Branch["Git Branch\n(feature/<desc>)"]
    Commits["Git Commits\n(conventional commits)"]
    PreCommit["Pre-commit Hooks\n(.pre-commit-config.yaml)"]
    CI["CI Workflows\n(GitHub Actions)"]
    PR["Pull Request\n(GitHub)"]
    Review["Code Review\n(GitHub)"]
    Merge["Main Branch\nPost-Merge"]
    Nox["Nox Sessions\n(noxfile.py)"]
    Pytest["Pytest Tests\n(tests/)"]

    Repo --> Branch
    Branch --> Commits
    Commits --> PreCommit
    PreCommit --> CI
    CI --> PR
    PR --> Review
    Review --> Merge
    Merge --> Nox
    Nox --> Pytest
```

### Language and Build Tool Chain

```mermaid
graph LR
    PythonSDK["Python SDK\n(wandb/)"]
    GoCore["wandb-core Service\n(core/cmd/wandb-core)"]
    RustBins["Rust Components\n(gpu_stats/, parquet-rust-wrapper/)"]
    ProtobufDefs["Protocol Buffers\n(api/proto/*.proto)"]
    GraphQLSchema["GraphQL Schema\n(api/graphql/*.graphql)"]
    CodeGen["Code Generation\n(protobuf & GraphQL tooling)"]
    HatchBuild["Build Scripts\n(hatch_build.py, core/hatch.py)"]
    Noxfile["Test Orchestration\n(noxfile.py)"]
    CIWorkflows["CI/CD Workflows\n(.github/workflows/)"]

    PythonSDK --> ProtobufDefs
    GoCore --> ProtobufDefs
    RustBins --> ProtobufDefs
    ProtobufDefs --> CodeGen
    GraphQLSchema --> CodeGen
    CodeGen --> PythonSDK
    CodeGen --> GoCore
    CodeGen --> RustBins
    HatchBuild --> PythonSDK
    HatchBuild --> GoCore
    HatchBuild --> RustBins
    Noxfile --> PythonSDK
    CIWorkflows --> Noxfile
    CIWorkflows --> HatchBuild
```

These depictions assist developers in visualizing how core components relate and where to locate code for specific functionalities.

---

For deeper, granular information about each area, please explore the dedicated child pages:

- [CI/CD Pipeline](#9.1)  
- [Testing Infrastructure](#9.2)  
- [Code Generation](#9.3)  
- [Build System and Packaging](#9.4)  
- [Performance Benchmarking](#9.5)  

---

# Summary

The development and testing process for `wandb` is a mature, multi-language workflow encompassing Python, Go, and Rust components. It is supported by robust CI/CD automation, comprehensive testing infrastructure, and automated code generation for internal APIs. Adhering to the defined conventions and toolings ensures high code quality, compatibility, and ease of contribution.

---

# Sources

- `CONTRIBUTING.md:1-151`  
- `.pre-commit-config.yaml:1-140`  
- `pyproject.toml:1-221`  
- `noxfile.py:1-201`  
- `.github/workflows/check-pr-title.yml:1-47`  
- `.github/workflows/release-sdk.yml:1-559`  
- `hatch_build.py:1-246`  
- `core/hatch.py:1-107`

---

