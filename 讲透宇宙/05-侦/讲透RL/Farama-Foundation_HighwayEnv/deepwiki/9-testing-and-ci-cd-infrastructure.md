<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/HighwayEnv · page 9 Testing and CI/CD Infrastructure · fetched 2026-11-13 -->

# Testing and CI/CD Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [tests/envs/test_actions.py](tests/envs/test_actions.py)
- [tests/envs/test_env_preprocessors.py](tests/envs/test_env_preprocessors.py)
- [tests/envs/test_time.py](tests/envs/test_time.py)
- [tests/graphics/test_render.py](tests/graphics/test_render.py)

</details>



This section provides an overview of the verification and deployment mechanisms for `highway-env`. The infrastructure is designed to ensure Gymnasium API compliance, physical simulation accuracy, and robust delivery through automated pipelines.

The infrastructure is divided into three primary domains:
1.  **Test Suite**: A comprehensive set of `pytest` modules covering environment logic, vehicle dynamics, observations, actions, rendering, and preprocessors [.github/workflows/build.yml:50-51](), [tests/graphics/test_render.py:11-23](), [tests/envs/test_actions.py:11-27]().
2.  **Build, Packaging, and CI Workflows**: GitHub Actions workflows and configuration files (`pyproject.toml`, `.github/workflows/build.yml`) that manage dependency resolution, cross-version testing, and coverage gates [.github/workflows/build.yml:23-51]().
3.  **Documentation Site and Contribution Process**: Sphinx-based documentation tree and contribution guidelines.

For detailed information, refer to the child pages:
- [Test Suite](#9.1)
- [Build, Packaging, and CI Workflows](#9.2)
- [Documentation Site and Contribution Process](#9.3)

### System Overview Diagram

The following diagram illustrates the relationship between the codebase, the testing framework, and the CI/CD pipeline.

**CI/CD and Testing Flow**
```mermaid
graph TD
    subgraph "Local Development"
        ["pyproject.toml"] --> ["uv sync"]
        ["Source Code"] --> ["pytest"]
    end

    subgraph "GitHub Actions CI"
        ["build.yml"] --> ["MatrixPythonVersions"]
        ["MatrixPythonVersions"] --> ["pytest --cov"]
    end

    subgraph "Distribution"
        ["pyproject.toml"] --> ["BuildSystem"]
    end

    ["Source Code"] -- "Push/PR" --> ["GitHubActionsCI"]
```
**Sources:** [.github/workflows/build.yml:1-51]()

---

### Test Suite

The test suite is located in the `tests/` directory and utilizes `pytest`. It focuses on validating that environments adhere to the Gymnasium interface and that physical and rendering behaviors remain stable.

Key components include:
*   **Environment and Action Testing**: Validating action spaces, rendering output shapes, and Gymnasium compliance [tests/envs/test_actions.py:11-27](), [tests/graphics/test_render.py:11-23]().
*   **Environment Preprocessors**: Testing wrapper extensions and helper pipelines [tests/envs/test_env_preprocessors.py:9-26]().
*   **Performance and Timing**: Benchmarking execution speed ratios via `test_running_time()` [tests/envs/test_time.py:27-40]().

For a detailed breakdown, see **[Test Suite](#9.1)**.

**Testing Entity Map**
```mermaid
graph LR
    subgraph "Test Modules"
        ["test_render.py"] --> ["test_render"]
        ["test_actions.py"] --> ["test_action_type"]
        ["test_env_preprocessors.py"] --> ["test_preprocessors"]
        ["test_time.py"] --> ["test_running_time"]
    end

    subgraph "Code Entities"
        ["test_render"] -.-> ["gym.make"]
        ["test_action_type"] -.-> ["AbstractEnv"]
        ["test_preprocessors"] -.-> ["AbstractEnv"]
        ["test_running_time"] -.-> ["timeit"]
    end
```
**Sources:** [tests/graphics/test_render.py:11-23](), [tests/envs/test_actions.py:19-27](), [tests/envs/test_env_preprocessors.py:9-26](), [tests/envs/test_time.py:27-40]()

---

### Build, Packaging, and CI Workflows

The project uses modern Python packaging standards with `uv` and GitHub Actions to automate the lifecycle of the software across multiple operating systems and Python versions (`3.10` through `3.14`) [.github/workflows/build.yml:21-36]().

*   **Dependency Management**: Defined with groups (e.g., test dependencies) resolved via `uv sync --group test` [.github/workflows/build.yml:49]().
*   **Continuous Integration**: The `build.yml` workflow executes the test suite with coverage reporting (`pytest -n logical --cov=./ --cov-report=xml`) on push and pull requests [.github/workflows/build.yml:3-13](), [.github/workflows/build.yml:51]().

For details on configuration files and specific workflow steps, see **[Build, Packaging, and CI Workflows](#9.2)**.

**Sources:** [.github/workflows/build.yml:1-51]()

---

### Documentation Site and Contribution Process

Documentation is maintained using Sphinx within the `docs/` tree, covering environments, dynamics, observations, actions, rewards, and graphics. Contribution guidelines, issue templates, and automated dependency updates via Dependabot coordinate community involvement.

For details, see **[Documentation Site and Contribution Process](#9.3)**.

**Sources:** [tests/envs/test_env_preprocessors.py:9-26]()

---

