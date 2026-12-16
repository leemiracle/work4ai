<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/httpx2 · page 10 Developer Guide and CI/CD · fetched 2026-11-25 -->

# Developer Guide and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/zizmor.yml](.github/workflows/zizmor.yml)
- [docs/advanced/extensions.md](docs/advanced/extensions.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/logging.md](docs/logging.md)
- [tests/test_benchmark_memory.py](tests/test_benchmark_memory.py)
- [wrangler.toml](wrangler.toml)

</details>



This page provides a high-level overview of the development lifecycle for the `httpx2` project. It covers the essential tools used for local development, the automated quality assurance pipelines, and the procedures for releasing new versions of the library.

## Development Workflow

The `httpx2` project utilizes a set of shell scripts located in the `scripts/` directory to standardize the development environment and ensure consistency across different contributors' machines. The workflow is designed around a strict "check-before-commit" philosophy, requiring 100% test coverage and rigorous type checking.

### Environment Setup and Maintenance
The development process begins with `scripts/install`, which leverages `uv` to manage dependencies and set up the workspace [docs/contributing.md:52-57](). Developers are encouraged to use `scripts/lint` to automatically format code using `ruff` and `scripts/check` to run static analysis, including `mypy` for type safety [docs/contributing.md:78-88]().

### Testing and Documentation
Testing is performed via `scripts/test`, which wraps `pytest` and handles the complexities of testing both sync and async implementations [docs/contributing.md:64-70](). A critical requirement for any contribution is maintaining full coverage; `scripts/coverage` is used to enforce a 100% threshold [docs/contributing.md:145-147](). For documentation, `scripts/docs` launches a local development server to preview changes in the `docs/` folder [docs/contributing.md:91-98]().

For details, see [Development Workflow](#10.1).

### Workflow Code Association
The following diagram maps the developer commands to the underlying tools and configuration files used in the repository.

**Developer Tooling Map**
```mermaid
graph LR
    subgraph "Developer Commands"
        INSTALL["scripts/install"]
        LINT["scripts/lint"]
        CHECK["scripts/check"]
        TEST["scripts/test"]
        DOCS["scripts/docs"]
    end

    subgraph "Code Entities & Tools"
        UV["uv (Package Manager)"]
        RUFF["ruff (Formatter/Linter)"]
        MYPY["mypy (Type Checker)"]
        PYTEST["pytest (Test Runner)"]
        MKDOCS["mkdocs (Doc Engine)"]
        UNASYNC["unasync.py (Code Gen)"]
    end

    INSTALL --> UV
    LINT --> RUFF
    CHECK --> MYPY
    CHECK --> UNASYNC
    TEST --> PYTEST
    DOCS --> MKDOCS
```
**Sources:** [docs/contributing.md:52-98](), [.github/workflows/main.yml:26-45]()

---

## CI/CD Pipelines and Release Process

The project relies on GitHub Actions to automate validation and deployment. Every pull request triggers a comprehensive suite of checks to ensure that new code does not break existing functionality or degrade code quality.

### Automated Pipelines
The primary **Test Suite** workflow runs on a matrix of Python versions ranging from 3.10 to 3.15 [.github/workflows/main.yml:18-19](). This workflow executes `scripts/check`, `scripts/build`, `scripts/test`, and `scripts/coverage` [.github/workflows/main.yml:35-45](). The **CodSpeed** workflow runs benchmarks for both instrumentation and memory usage on pushes and pull requests to `main` [.github/workflows/benchmark.yml:1-7, .github/workflows/benchmark.yml:33-36, .github/workflows/benchmark.yml:58-61](). A **Docs dispatch** workflow triggers a deployment to `pydantic/unified-docs` on successful merges to `main` [.github/workflows/main.yml:57-80](). Additionally, the **Zizmor** security scanner runs on all pushes and pull requests [.github/workflows/zizmor.yml:1-8, .github/workflows/zizmor.yml:24-25]().

### Release and Distribution
The release process is semi-automated. Maintainers update the changelog and create a GitHub release with a tag (e.g., `0.13.3`) [docs/contributing.md:162-169](). This triggers the **Publish** workflow, which builds the package using `uv build` and uploads the artifacts to PyPI using trusted publishing [docs/contributing.md:171-172, .github/workflows/publish.yml:35-67](). Cloudflare Wrangler redirects are also configured for the documentation site [wrangler.toml:1-10]().

For details, see [CI/CD Pipelines and Release Process](#10.2).

### CI/CD Logic Flow
This diagram illustrates the progression from a code push to a public release on PyPI.

**CI/CD Pipeline Architecture**
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub Actions
    participant CodSpeed as CodSpeed Benchmarks
    participant Zizmor as Zizmor Scanner
    participant UnifiedDocs as pydantic/unified-docs
    participant PyPI as PyPI Registry

    Dev->>GH: Push PR / Commit
    activate GH
    GH->>GH: "Test Suite" (scripts/check, scripts/test, scripts/coverage)
    GH->>CodSpeed: "CodSpeed" (Run benchmarks)
    GH->>Zizmor: "Zizmor" (Security scan)
    deactivate GH

    alt On successful merge to 'main'
        GH->>UnifiedDocs: "deploy-docs" (Dispatch event)
    end

    Dev->>GH: Tag Release (e.g., v0.1.0)
    activate GH
    GH->>GH: "Publish" (scripts/build)
    GH->>PyPI: "Publish" (uv publish --trusted-publishing)
    deactivate GH
```
**Sources:** [.github/workflows/main.yml:1-80](), [.github/workflows/publish.yml:1-67](), [.github/workflows/benchmark.yml:1-60](), [.github/workflows/zizmor.yml:1-25](), [docs/contributing.md:162-172]()

### Summary of Scripts
| Script | Purpose | Key Commands |
| :--- | :--- | :--- |
| `scripts/install` | Setup dev environment | `uv sync` |
| `scripts/lint` | Auto-format code | `ruff format` |
| `scripts/check` | Static analysis | `mypy`, `unasync` check |
| `scripts/test` | Execute unit tests | `pytest` |
| `scripts/coverage` | Verify 100% coverage | `pytest --cov` |
| `scripts/build` | Package distribution | `uv build` |
| `scripts/docs` | Local doc server | `mkdocs serve` |
| `scripts/publish` | Publish to PyPI (manual fallback) | `uv publish` |

**Sources:** [docs/contributing.md:59-98](), [docs/contributing.md:171-172]()

---

