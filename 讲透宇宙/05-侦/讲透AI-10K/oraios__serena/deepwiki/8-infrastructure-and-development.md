<!-- source: DeepWiki mcp.deepwiki.com · repo oraios/serena · page 8 Infrastructure and Development · fetched 2026-11-19 -->

# Infrastructure and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docs.yaml](.github/workflows/docs.yaml)
- [.serena/memories/creating_pull_requests.md](.serena/memories/creating_pull_requests.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DOCKER.md](DOCKER.md)
- [Dockerfile](Dockerfile)
- [compose.yaml](compose.yaml)
- [docs/01-about/.gitignore](docs/01-about/.gitignore)
- [docs/autogen_docs.py](docs/autogen_docs.py)
- [resources/serena-video-placeholder.png](resources/serena-video-placeholder.png)

</details>



This page provides a high-level overview of Serena's development lifecycle, including the testing framework, containerization strategies, security model, documentation system, and contribution workflows. Serena is built with a focus on cross-platform reliability and support for a vast array of programming languages, necessitating a robust infrastructure.

## Testing Infrastructure

Serena employs a comprehensive testing suite powered by `pytest` to ensure the reliability of its semantic tools across different languages and operating systems. The infrastructure is designed to handle the complexity of starting and managing real language server processes.

*   **LSP Fixtures**: The test suite uses specialized fixtures like `language_server` and `project_context` (defined in `test/conftest.py`) to manage the lifecycle of `SolidLanguageServer` instances [test/conftest.py:165-195](). These fixtures often use `module` scope to minimize the overhead of restarting language servers between individual tests.
*   **Test Resource Repos**: For each supported language, Serena maintains a "test_repo" containing sample code with known semantic structures [test/conftest.py:61-64](). These are used to verify tools like `FindSymbolTool`, `FindReferencingSymbolsTool`, and `ReplaceSymbolBodyTool`.
*   **CI Workflow**: The GitHub Actions `pytest.yml` workflow executes the test suite on Ubuntu, Windows, and macOS [.github/workflows/pytest.yml:80-81](). It handles the installation of various language runtimes, ensuring every test lands in a specific marker-based batch (e.g., `jvm`, `native`, `niche`) to prevent race conditions during parallel execution [.github/workflows/pytest.yml:4-12]().

For details, see [Testing Infrastructure](#8.1).

### Language Server Test Lifecycle
The following diagram illustrates how the testing infrastructure bridges the gap between Python test code and the external Language Server processes.

```mermaid
graph TD
    subgraph "PythonTestSpace"
        A["pytest.mark.parametrize"] -- "LanguageServerId" --> B["language_server_fixture"]
        B --> C["start_ls_context"]
        C --> D["SolidLanguageServer.create()"]
    end

    subgraph "ExternalProcessSpace"
        D -- "spawn" --> E["LanguageServerProcess"]
        E -- "JSON-RPC" --> F["LSPFileBuffer"]
    end

    subgraph "CodeEntities"
        D -- "ref" --> G["solidlsp/ls.py:SolidLanguageServer"]
        E -- "ref" --> H["solidlsp/ls_config.py:LanguageServerId"]
    end
```
Sources: [test/conftest.py:165-195](), [src/solidlsp/ls_config.py:90-181](), [.github/workflows/pytest.yml:4-86]()

## Docker Deployment

Serena provides a Docker-based deployment option to simplify environment management and enhance security through isolation.

*   **Containerization**: The `Dockerfile` is based on `python:3.11-slim` and pre-installs essential runtimes like Node.js and Rust with `rust-analyzer` [Dockerfile:2-52](). It also includes `uv` for fast Python package management [Dockerfile:42]().
*   **Configuration**: When running in Docker, certain settings are automatically adjusted via `sed` during image build, such as disabling the `gui_log_window` and setting the `web_dashboard_listen_address` to `0.0.0.0` to allow external access [Dockerfile:66-68]().
*   **Volume Mounting**: Users must mount their projects and configuration directories as volumes (e.g., to `/workspaces/serena/config`) to persist data and project settings across container restarts [DOCKER.md:127-136]().

For details, see [Docker Deployment](#8.2).

Sources: [Dockerfile:1-77](), [DOCKER.md:1-40](), [compose.yaml:1-20]()

## Security Considerations

Serena's security model is built around trust boundaries between the local environment, the LLM agent, and the codebase being analyzed.

*   **Trust Assumptions**: Serena assumes a "local-first" trust model. However, risks arise when agents use tools like shell execution or modify files.
*   **Sandboxing**: Docker is the recommended method for sandboxing Serena to mitigate risks from arbitrary code execution or unauthorized file modifications by providing an isolated container environment [DOCKER.md:7-13]().
*   **Path Validation**: Tools that interact with the file system are designed to respect project boundaries and ignore patterns defined in `.gitignore` or `project.yml` via ignore specifications and path confinement checks.

For details, see [Security Considerations](#8.3).

Sources: [DOCKER.md:7-13](), [README.md:17-25]()

## Contributing Guide

Serena welcomes contributions ranging from new language server integrations to documentation improvements.

*   **Development Setup**: The project uses `uv` for dependency management. Contributors can set up their environment using `uv venv -p 3.13` and `uv sync --extra dev` [CONTRIBUTING.md:29-35]().
*   **Poe Tasks**: Common tasks like formatting and type-checking are managed via `poe` tasks defined in the environment [CONTRIBUTING.md:47-50]().
*   **Version Management**: Custom scripts automate the process of updating versions across configuration files and changelogs.

For details, see [Contributing Guide](#8.4).

### Contribution Flow to Code Entity Mapping
This diagram maps the natural language contribution steps to the specific files and tools used in the Serena repository.

```mermaid
graph LR
    subgraph "ContributionSteps"
        Step1["SetupEnvironment"] --> Step2["AddLSSupport"]
        Step2 --> Step3["RunTests"]
        Step3 --> Step4["BumpVersion"]
    end

    subgraph "CodeEntitySpace"
        Step1 -- "uses" --> CE1["pyproject.toml"]
        Step2 -- "implements" --> CE2["src/solidlsp/ls_config.py:LanguageServerId"]
        Step3 -- "runs" --> CE3["test/conftest.py"]
        Step4 -- "executes" --> CE4["scripts/bump_version.py"]
    end
```
Sources: [CONTRIBUTING.md:29-50](), [src/solidlsp/ls_config.py:90-181]()

## Documentation Site, Scripts and Evaluation

Serena maintains a comprehensive documentation structure alongside utility scripts for maintenance and evaluation.

*   **Documentation Site**: The `docs/` directory contains documentation sources built using Jekyll and automated tools such as `docs/autogen_docs.py` [docs/autogen_docs.py:1-149]() to generate API references and tool lists. CI workflows handle building and deploying pages [.github/workflows/docs.yaml:1-65]().
*   **Scripts and Utilities**: The `scripts/` directory houses maintenance utilities, prompt factory generators, news JSON builders, and profiling tools.
*   **Evaluation**: Evaluation documents and harness templates measure agent accuracy and tool effectiveness.

For details, see [Documentation Site, Scripts and Evaluation](#8.5).

Sources: [docs/autogen_docs.py:1-150](), [.github/workflows/docs.yaml:1-65]()

---

