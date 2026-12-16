<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/agentscope · page 10 Testing Infrastructure · fetched 2026-11-13 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/unittest.yml](.github/workflows/unittest.yml)
- [src/agentscope/app/workspace_manager/__init__.py](src/agentscope/app/workspace_manager/__init__.py)
- [src/agentscope/workspace/__init__.py](src/agentscope/workspace/__init__.py)
- [tests/workspace_manager_applecontainer_test.py](tests/workspace_manager_applecontainer_test.py)

</details>



AgentScope employs a multi-tiered testing strategy to ensure the reliability of its SDK, model adapters, and execution environments. The infrastructure spans from local unit tests with mocked models to integration tests running in sandboxed containers and automated CI/CD pipelines.

### Testing Architecture Overview

The testing suite is designed to validate both the logic of the SDK and the connectivity of the model layer. It utilizes `pytest` for unit testing and specialized scripts for verifying LLM provider integrations.

#### Test Execution Flow
The following diagram illustrates how tests interact with different layers of the AgentScope ecosystem, mapping test execution mechanisms to codebase components.

**AgentScope Testing Data Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["pytestRunner"] --> B["UnitTests"]
        B --> C["MockModel"]
        C -.-> D["AgentLogic"]
    end

    subgraph "Sandboxed_Environments"
        E["IntegrationTests"] --> F["AppleContainerBackend"]
        F --> G["containerCLI"]
    end

    subgraph "External_Providers"
        H["run_tests.py"] --> I["ProviderScripts"]
        I --> J["RemoteLLMAPIs"]
    end

    subgraph "CI_CD_Automation"
        K["unittest.yml"] --> A
        L["pre-commit.yml"] --> M["pre_commit_run"]
    end

    style C stroke-dasharray: 5 5
```
Sources: [.github/workflows/unittest.yml:30-34](), [src/agentscope/workspace/__init__.py:13-13]()

---

### Unit & Integration Tests

The core of workspace and component testing resides in the `tests/` directory. It covers every major component, including agents, middleware, formatters, and storage backends. To avoid high API costs and latency during development, AgentScope provides comprehensive mocking utilities.

Mocking utilities allow developers to simulate complex LLM behaviors, including streaming responses, structured JSON outputs, and API exceptions, without making actual network calls. Specialized tests for sandboxed environments verify that shell commands and file I/O operate correctly within isolated containers via backends like `DockerBackend`, `K8sBackend`, or `BubblewrapBackend` [src/agentscope/workspace/__init__.py:8-14]().

For a detailed breakdown of test categories across agent, middleware, model, formatter, workspace, storage, service, permission, RAG, and tool tests, mocking patterns, and running specific test groups, see **[Unit & Integration Tests](#10.1)**.

Sources: [.github/workflows/unittest.yml:29-37](), [src/agentscope/workspace/__init__.py:1-35]()

---

### Model Example Scripts

Located in `scripts/model_examples/`, these scripts serve a dual purpose: they act as executable documentation for users and as a functional test suite for LLM provider adapters.

The unified runner `run_tests.py` provides a single entry point to detect available API keys and run provider-specific tests, while individual scripts exercise specific features like reasoning blocks, tool calling, and structured output across different providers.

For details on setting up environment variables, provider availability detection, unified runner usage, and issue triage utilities, see **[Model Example Scripts](#10.2)**.

Sources: [.github/workflows/unittest.yml:1-38]()

---

### Docker & Sandboxed Workspace Tests

AgentScope includes robust testing for its sandboxed execution layers. These tests ensure that tools (like Bash or File I/O) behave consistently across different backends.

Workspace managers and concrete backends such as `BubblewrapWorkspace` and `AppleContainerBackend` manage the lifecycle of isolated environments [src/agentscope/workspace/__init__.py:8-14](). Tests verify isolation policies, TTL-based eviction, and cache behavior, ensuring secure and reliable execution across container runtimes [tests/workspace_manager_applecontainer_test.py:38-195]().

Sources: [src/agentscope/app/workspace_manager/__init__.py:1-30](), [tests/workspace_manager_applecontainer_test.py:38-195](), [src/agentscope/workspace/__init__.py:1-35]()

---

### CI/CD Pipeline

The project uses GitHub Actions to automate testing across multiple operating systems and Python versions, ensuring code quality, style enforcement, and release stability.

| Component | Description |
| :--- | :--- |
| **Unit Testing** | `unittest.yml` runs on `ubuntu-latest`, `windows-latest`, and `macos-26` using `uv` [.github/workflows/unittest.yml:8-20]() |
| **Linux Isolation** | Automatically installs `bubblewrap` on Linux runners to test sandboxed workspaces [.github/workflows/unittest.yml:21-25]() |
| **Coverage** | Generates detailed coverage reports using `coverage run -m pytest` [.github/workflows/unittest.yml:30-37]() |
| **Pre-commit Hooks** | The `pre-commit.yml` workflow ensures code quality by running pre-commit checks on push and pull requests [.github/workflows/pre-commit.yml:1-29]() |
| **PyPI Publish** | The `publish-pypi.yml` workflow automates building and publishing the package to PyPI upon release events or manual dispatch [.github/workflows/publish-pypi.yml:1-45]() |
| **Stale Issues/PRs** | The `stale.yml` workflow automatically marks and closes inactive issues and pull requests to maintain repository hygiene [.github/workflows/stale.yml:1-35]() |

**CI/CD Entity Mapping**
```mermaid
graph LR
    subgraph "GitHubActionsWorkflow"
        A["unittest.yml"] --> B["Install_uv"]
        B --> C["Install_bubblewrap"]
        C --> D["pytest_tests"]
        D --> E["coverage_report"]
        F["pre-commit.yml"] --> G["pre_commit_run"]
        H["publish-pypi.yml"] --> I["build_package"]
        I --> J["publish_package"]
        K["stale.yml"] --> L["mark_stale_issues_prs"]
    end
    
    subgraph "CodeEntitySpace"
        D -- "targets" --> M["tests_directory"]
        C -- "dependency" --> N["BubblewrapWorkspace"]
        B -- "runner" --> O["pyproject.toml"]
        G -- "tool" --> P["pre-commit_config"]
        I -- "tool" --> Q["python_build"]
        J -- "destination" --> R["PyPI_registry"]
        L -- "tool" --> S["actions/stale@v10"]
    end
```
Sources: [.github/workflows/unittest.yml:1-38](), [src/agentscope/workspace/__init__.py:14-14](), [.github/workflows/pre-commit.yml:1-29](), [.github/workflows/publish-pypi.yml:1-45](), [.github/workflows/stale.yml:1-35]()

---

