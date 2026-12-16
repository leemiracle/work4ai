<!-- source: DeepWiki mcp.deepwiki.com · repo MakazhanAlpamys/Soup · page 11 Infrastructure and CI/CD · fetched 2026-11-19 -->

# Infrastructure and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [src/soup_cli/py.typed](src/soup_cli/py.typed)
- [src/soup_cli/utils/quant_menu.py](src/soup_cli/utils/quant_menu.py)
- [tests/test_bugfixes.py](tests/test_bugfixes.py)
- [tests/test_cli_subprocess.py](tests/test_cli_subprocess.py)

</details>



The Soup project utilizes a robust development infrastructure designed to ensure cross-platform compatibility, maintain code quality, and provide reproducible environments for LLM fine-tuning. The system integrates automated linting, multi-platform testing, and containerized deployment paths.

### Development Workflow Overview

The development lifecycle is governed by a set of automated gates and environment standards. Contributors are expected to use `pre-commit` hooks and follow a standardized build and test process.

*   **Local Setup**: Developers perform an editable install with `pip install -e ".[dev]"` to include testing dependencies [AGENTS.md:10-10]().
*   **Pre-commit Hooks**: The project uses `.pre-commit-config.yaml` to enforce linting (`ruff`), workflow validation (`actionlint`), and file hygiene (trailing whitespace, YAML/TOML validation) [ .pre-commit-config.yaml:26-62]().
*   **Path Safety**: To ensure cross-platform reliability, the codebase mandates `os.path.realpath` for path containment instead of `Path.resolve()` [AGENTS.md:23-23]().

### CI/CD Architecture

The CI/CD pipeline, defined in `.github/workflows/ci.yml`, executes on every push and pull request to the `main` branch [.github/workflows/ci.yml:3-7](). It is structured into three primary stages: Linting, Type-checking, and Testing.

#### CI Pipeline Logic
```mermaid
graph TD
    subgraph "GitHub Actions Workflow"
        Start["Push / PR to main"] --> Lint["Job: lint (ruff + actionlint)"]
        Start --> TypeCheck["Job: type-check (mypy)"]
        Start --> TestMatrix["Job: test (Matrix)"]
    end

    subgraph "Test Matrix Details"
        TestMatrix --> OS["OS: Ubuntu, Windows, macOS"]
        TestMatrix --> Py["Python: 3.10, 3.11, 3.12"]
    end

    subgraph "Infrastructure Guards"
        TestMatrix --> UTF8["Force PYTHONUTF8=1"]
        TestMatrix --> HFCache["HF Hub Cache Warming"]
    end

    Lint --> Success{All Pass?}
    TypeCheck --> Success
    OS --> Success
    Success -- Yes --> Ship["Ready to Ship"]
```
Sources: [.github/workflows/ci.yml:9-64](), [.github/workflows/ci.yml:92-108]()

For a deep dive into the workflow configuration, including the HF Hub cache warming strategy and UTF-8 enforcement, see **[CI/CD Pipeline](#11.1)**.

### Testing Strategy

The test suite is designed to catch platform-specific bugs, such as encoding issues on Windows or path separator mismatches.

*   **Subprocess Execution**: `tests/test_cli_subprocess.py` runs `soup` as a real process to verify exit code propagation and pipe buffering [tests/test_cli_subprocess.py:1-10]().
*   **Unicode Safety**: A dedicated suite ensures that CLI output remains ASCII-safe to prevent `UnicodeEncodeError` on systems with limited character sets [tests/test_bugfixes.py:13-25]().
*   **Smoke Tests**: Slow tests that involve model downloads and training are marked with `@pytest.mark.smoke` and are skipped by default to keep the CI fast [AGENTS.md:15-15]().

For details on the organization of unit and integration tests, as well as the startup-time guard, see **[Testing Strategy and Test Infrastructure](#11.2)**.

### Docker and Containerization

Soup provides official Docker support to ensure a consistent environment for GPU-accelerated training.

*   **Base Image**: Uses `nvidia/cuda:12.1.0-runtime-ubuntu22.04` to provide the necessary CUDA runtime [Dockerfile:2-2]().
*   **Build Pipeline**: The `.github/workflows/docker.yml` workflow automatically builds and publishes images to `ghcr.io` upon new releases [.github/workflows/docker.yml:4-10]().
*   **Orchestration**: A `docker-compose.yml` is provided, pre-configured with NVIDIA GPU reservations and `ipc: host` for efficient PyTorch multi-processing [docker-compose.yml:9-16]().

#### Infrastructure to Code Mapping
| System Component | Code Entity / File | Role |
| :--- | :--- | :--- |
| **Linting Engine** | `ruff` | Enforces `E, F, I, N, W` rules and line length of 100 [AGENTS.md:25-25]() |
| **Type System** | `src/soup_cli/py.typed` | Signals to static analyzers that the package supports typing [src/soup_cli/py.typed:1-1]() |
| **CI Environment** | `PYTHONUTF8: "1"` | Environment variable to prevent Windows encoding failures [.github/workflows/ci.yml:63-63]() |
| **Container Entry** | `ENTRYPOINT ["soup"]` | Defines the CLI as the primary interface for the Docker image [Dockerfile:32-32]() |

Sources: [Dockerfile:1-34](), [.github/workflows/docker.yml:1-55](), [docker-compose.yml:1-17](), [AGENTS.md:20-25]()

---

