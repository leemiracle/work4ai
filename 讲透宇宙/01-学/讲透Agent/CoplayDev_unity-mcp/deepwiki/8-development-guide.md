<!-- source: DeepWiki mcp.deepwiki.com · repo CoplayDev/unity-mcp · page 8 Development Guide · fetched 2026-11-13 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e-bridge.yml](.github/workflows/e2e-bridge.yml)
- [.github/workflows/unity-tests.yml](.github/workflows/unity-tests.yml)
- [Server/tests/e2e/README.md](Server/tests/e2e/README.md)
- [Server/tests/e2e/bridge_smoke.py](Server/tests/e2e/bridge_smoke.py)
- [Server/tests/test_tool_test_symmetry.py](Server/tests/test_tool_test_symmetry.py)
- [tools/local_harness.py](tools/local_harness.py)
- [tools/tests/test_local_harness.py](tools/tests/test_local_harness.py)
- [website/docs/contributing/dev-setup.md](website/docs/contributing/dev-setup.md)
- [website/docs/contributing/testing.md](website/docs/contributing/testing.md)

</details>





This guide covers the development workflow for contributors and maintainers of MCP for Unity. It explains how to set up a development environment, test package changes locally, add new tools, manage versions, and execute releases. For information about deploying the system in production, see [Deployment and Operations](#9). For extending the system with custom tools in end-user projects, see [Custom Tools and Instance Control](#5.12).

---

## Development Environment Setup

### Prerequisites

MCP for Unity development requires:

- **Python 3.10+** with `uv` package manager [.github/workflows/e2e-bridge.yml:81-83]()
- **Unity 2021.3 LTS** or newer (package minimum) [website/docs/contributing/testing.md:11]()
- **Git** for version control
- **Docker** (optional, for cross-version Unity testing) [website/docs/contributing/testing.md:78-86]()

### Python Environment with uv

The server uses `uv` for dependency management. Install `uv` globally via the official installer. Set up the development environment:

```bash
cd Server
uv sync
uv pip install -e ".[dev]"  # Install all dependencies including dev tools
uv run pytest tests/ -v      # Run tests
```

The `Server/uv.lock` file pins exact dependency versions. When modifying `pyproject.toml`, update the lock file with `uv sync`.

### Unity Project Configuration

For testing Unity package changes:

1. Use the provided test project at `TestProjects/UnityMCPTests` [website/docs/contributing/dev-setup.md:27]()
2. Open this project in Unity to run EditMode tests via the Test Runner window [website/docs/contributing/testing.md:41]()
3. Use the local development setup (see [Local Package Deployment](#8.2)) to test changes in-place.

### Directory Structure

| Path | Purpose |
| :--- | :--- |
| `Server/` | Python MCP server, CLI, and FastMCP tool/resource registry [website/docs/contributing/dev-setup.md:26]() |
| `MCPForUnity/` | Unity package: Editor UI, C# tool handlers, and compatibility shims [website/docs/contributing/dev-setup.md:25]() |
| `TestProjects/` | Unity projects used for EditMode/PlayMode testing [website/docs/contributing/dev-setup.md:27]() |
| `tools/` | Release/build helpers, stress tools, and publishing scripts [website/docs/contributing/dev-setup.md:29]() |
| `docs/` | User, contributor, and reference documentation [website/docs/contributing/dev-setup.md:28]() |

**Sources:** [website/docs/contributing/dev-setup.md:23-31]()

For details, see [Development Environment Setup](#8.1).

---

## Local Package Deployment

Testing Unity package changes requires linking the local `MCPForUnity/` folder into a Unity project. For the fastest iteration, set the **Server Source Override** in the Unity Editor's Advanced Settings to your local `Server/` directory [website/docs/contributing/dev-setup.md:49-54]().

For details, see [Local Package Deployment](#8.2).

---

## Package Source Switching

The Unity Editor window and the `mcp_source.py` script support switching between PyPI, Git URLs, and local paths [website/docs/contributing/dev-setup.md:56-62]().

For details, see [Package Source Switching](#8.3).

---

## Testing Framework

The project maintains high coverage across both Python and C# codebases.

### Python Testing
Tests are located in `Server/tests/` and use `pytest`.
- **Symmetry Guard:** The `test_every_tool_module_has_test_coverage` test ensures every tool in `services/tools/` has a corresponding test file [Server/tests/test_tool_test_symmetry.py:56-64]().
- Run all: `cd Server && uv run pytest tests/ -v` [website/docs/contributing/testing.md:19]()

### Unity Testing
Unity tests are located in `TestProjects/UnityMCPTests/Assets/Tests/` [website/docs/contributing/testing.md:36]().
- **EditMode Tests:** Cover tool validation, scene paging, and domain reload resilience [website/docs/contributing/testing.md:38]().
- **Local Headless Harness:** Use `tools/local_harness.py` to boot a headless Hub-licensed Editor against `TestProjects/UnityMCPTests` and run smoke, EditMode, and PlayMode tests in one command [tools/local_harness.py:2-10](). This is the same entrypoint CI uses for the E2E bridge smoke test [.github/workflows/e2e-bridge.yml:1-7]().
- **Multi-version Check:** Use `tools/check-unity-versions.sh` to compile-check across the CI matrix (defined in `tools/unity-versions.json`) [website/docs/contributing/testing.md:73-80]().

For details, see [Testing Framework](#8.4) and [AI-Driven Testing](#8.5).

**Sources:** [Server/tests/test_tool_test_symmetry.py:56-64](), [website/docs/contributing/testing.md:19](), [website/docs/contributing/testing.md:36](), [website/docs/contributing/testing.md:38](), [tools/local_harness.py:2-10](), [website/docs/contributing/testing.md:73-80](), [.github/workflows/e2e-bridge.yml:1-7]()

---

## AI-Driven Testing

The `claude-nl-suite.yml` workflow (not provided in the snippets) uses AI to drive Unity. The `e2e-bridge.yml` workflow provides a deterministic, no-LLM counterpart for basic bridge smoke testing. It boots a headless Unity Editor and drives a fixed sequence of tool calls with exact assertions [Server/tests/e2e/README.md:1-6]().

### E2E Bridge Smoke Test Workflow
```mermaid
graph TD
    A[".github/workflows/e2e-bridge.yml"] --> B{Detect Unity License Secrets};
    B -- unity_ok == 'true' --> C[Install Python MCP Server];
    C --> D[Stage Unity License];
    D --> E[Warm up Project (import Library)];
    E --> F[Run tools/local_harness.py --ci];
    F --> G[Execute Server/tests/e2e/bridge_smoke.py];
    G --> H[Assert Exact Responses];
    H -- Success --> I[Pass];
    H -- Failure --> J[Fail];
    B -- unity_ok != 'true' --> K[Skip E2E Bridge Smoke];
```
The `tools/local_harness.py` script is central to this, providing a unified entry point for booting headless Unity, running tests, and aggregating results [tools/local_harness.py:2-10](). It defines specific exit codes for different failure types, such as bridge unreachable, project compile errors, or missing Unity licenses [tools/local_harness.py:20-34]().

For details, see [AI-Driven Testing](#8.5).

**Sources:** [Server/tests/e2e/README.md:1-6](), [tools/local_harness.py:2-10](), [tools/local_harness.py:20-34]()

---

## Adding New Tools

New tools must be implemented in both the Python server (for MCP exposure) and the Unity Editor (for execution).

### Tool Implementation Mapping

```mermaid
graph TD
    subgraph "Python Server (Server/src/services/tools/)"
        PT["manage_something.py<br/>@mcp_for_unity_tool"]
    end
    
    subgraph "Unity Editor (MCPForUnity/Editor/Tools/)"
        UH["ManageSomething.cs<br/>[McpForUnityTool]"]
        CR["CommandRegistry.cs"]
    end
    
    PT -- "send_with_unity_instance()" --> CR
    CR -- "InvokeCommandAsync" --> UH
    UH -- "HandleCommand(JObject params)" --> UH
```

### Tool Groups
Tools are organized into groups (e.g., `core`, `docs`, `vfx`) [website/docs/contributing/dev-setup.md:100-109](). Tools with `group=None` are meta-tools and always visible. The default enabled group is `core`. Tool visibility can be managed via the **Tools** tab in the Unity Editor window or using the `manage_tools` meta-tool [website/docs/contributing/dev-setup.md:116-149]().

### Documentation Sync
When adding or modifying tools, you must update the `manifest.json` and README files. Use the provided LLM prompt at `tools/UPDATE_DOCS_PROMPT.md` to automate this process.

For a step-by-step guide, see [Adding New Tools](#8.6).

**Sources:** [website/docs/contributing/dev-setup.md:86-98](), [website/docs/contributing/dev-setup.md:100-109](), [website/docs/contributing/dev-setup.md:116-149]()

---

## Version Management and Release Process

### Two-Branch Workflow

MCP for Unity uses a two-branch strategy to maintain stability while allowing rapid iteration:

#### Branch Roles and Code Flow

```mermaid
graph LR
    subgraph "Development Cycle (beta)"
        FeaturePR["Feature PR<br/>(to beta)"]
        BetaBranch["beta branch<br/>Integration"]
        BetaRelease["beta-release.yml<br/>Auto PyPI pre-release"]
    end
    
    subgraph "Stable Release (main)"
        PromotionPR["Promotion PR<br/>(beta to main)"]
        MainBranch["main branch<br/>Stable"]
        ReleaseWorkflow["release.yml<br/>Manual dispatch"]
        StableRelease["PyPI/Docker/GitHub<br/>Stable release"]
    end
    
    FeaturePR --> BetaBranch
    BetaBranch --> BetaRelease
    BetaBranch --> PromotionPR
    PromotionPR --> MainBranch
    MainBranch --> ReleaseWorkflow
    ReleaseWorkflow --> StableRelease
```

#### Beta Branch
- **Purpose:** Integration branch where feature PRs land. PRs should branch off `beta` [website/docs/contributing/dev-setup.md:8]().
- **Versioning:** Unity package uses `-beta.N` suffix (e.g., `9.4.0-beta.1`).
- **Auto-release:** Each push to `beta` triggers the `beta-release.yml` workflow, which increments the beta number and publishes to PyPI as a pre-release.

#### Main Branch
- **Purpose:** Stable releases matching production tags.
- **Manual release:** Triggered via the `release.yml` workflow dispatch on the `main` branch.

### Version Synchronization
The `tools/update_versions.py` script synchronizes the version string across the entire repository:
- `MCPForUnity/package.json`
- `Server/pyproject.toml`
- `manifest.json`
- `README.md` and internationalized docs

### Release Workflow
1. **Unity Tests Gate:** CI runs full tests on the `beta` branch.
2. **Merge:** The workflow merges `beta` into `main`.
3. **Version Bump:** Suffixes are stripped (e.g., `-beta.1` removed) and the version is bumped according to the user input (patch, minor, major).
4. **Tagging:** A Git tag (e.g., `v9.4.0`) is created.

For details, see [Version Management and Release Process](#8.7).

**Sources:** [website/docs/contributing/dev-setup.md:8](), [tools/update_versions.py:1-42]()

---

## Documentation Website

The documentation website is built using Docusaurus and located under the `website/` directory. It includes user guides, contributor documentation, and automatically generated tool references.

### Structure
- `website/docs/`: Contains Markdown files for documentation pages.
- `website/sidebars.js`: Defines the navigation structure of the documentation.
- `tools/generate_docs_reference.py`: This script automatically generates reference documentation for tools and resources from the codebase, ensuring the documentation stays in sync with the latest API.

### Deployment
The `docs-deploy.yml` GitHub Actions workflow handles the deployment of the documentation site. It builds the Docusaurus site and, on pushes to the `beta` branch, deploys it to GitHub Pages.

For details, see [Documentation Website](#8.8).

**Sources:** [website/docs/contributing/testing.md:113]()

---

