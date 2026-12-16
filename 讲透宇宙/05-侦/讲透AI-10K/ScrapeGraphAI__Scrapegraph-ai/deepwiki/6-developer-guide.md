<!-- source: DeepWiki mcp.deepwiki.com · repo ScrapeGraphAI/Scrapegraph-ai · page 6 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.releaserc.yml](.releaserc.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [TESTING_INFRASTRUCTURE.md](TESTING_INFRASTRUCTURE.md)
- [docs/assets/scrapegraphai_logo.png](docs/assets/scrapegraphai_logo.png)
- [docs/assets/scrapegraphai_logo.svg](docs/assets/scrapegraphai_logo.svg)
- [pyproject.toml](pyproject.toml)
- [pytest.ini](pytest.ini)
- [tests/QUICKSTART.md](tests/QUICKSTART.md)
- [tests/README_TESTING.md](tests/README_TESTING.md)
- [tests/fixtures/helpers.py](tests/fixtures/helpers.py)
- [tests/fixtures/mock_server/__init__.py](tests/fixtures/mock_server/__init__.py)
- [tests/integration/__init__.py](tests/integration/__init__.py)
- [uv.lock](uv.lock)

</details>



This guide provides essential information for developers contributing to the ScrapeGraphAI project. It covers the development environment setup, codebase organization, contribution workflow, testing practices, and deployment processes.

**Target Audience**: Contributors, maintainers, and developers extending the framework.

**Related Pages**:
- For detailed project structure, see [Project Structure](#6.1)
- For contribution workflow, see [Contributing Guidelines](#6.2)
- For testing details, see [Testing Framework](#6.3)
- For CI/CD details, see [CI/CD Pipeline](#6.4)

## Getting Started with Development

### Prerequisites

**Required Software**:
- Python 3.12 or higher [pyproject.toml:68]()
- Git for version control
- `uv` for dependency management (recommended) [pyproject.toml:84-99]()

**Optional Tools**:
- Playwright for browser automation testing [pyproject.toml:27]()
- Node.js (v20+) for CI/CD automation tasks [github/workflows/release.yml:29]()

### Quick Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/ScrapeGraphAI/Scrapegraph-ai
   cd Scrapegraph-ai
   ```

2. **Set up development environment**:
   ```bash
   # Using uv (recommended)
   uv sync
   ```
   This command creates a virtual environment and installs all dependencies including dev-dependencies [CONTRIBUTING.md:13]().

3. **Install pre-commit hooks**:
   ```bash
   uv run pre-commit install
   ```

4. **Run tests to verify setup**:
   ```bash
   uv run pytest
   ```

Sources: [CONTRIBUTING.md:7-17](), [pyproject.toml:84-99](), [pyproject.toml:68](), [.github/workflows/release.yml:29]()

## Codebase Organization

The ScrapeGraphAI codebase follows a modular architecture with clear separation between graphs, nodes, utilities, and external integrations.

### Directory Structure

```mermaid
graph TB
    Root["scrapegraphai/"]
    
    Graphs["graphs/"]
    Nodes["nodes/"]
    Utils["utils/"]
    DocLoaders["docloaders/"]
    Models["models/"]
    Prompts["prompts/"]
    
    AbstractGraph["AbstractGraph<br/>abstract_graph.py"]
    BaseGraph["BaseGraph<br/>base_graph.py"]
    SmartScraper["SmartScraperGraph<br/>smart_scraper_graph.py"]
    
    BaseNode["BaseNode<br/>base_node.py"]
    FetchNode["FetchNode<br/>fetch_node.py"]
    ParseNode["ParseNode<br/>parse_node.py"]
    GenerateNode["GenerateAnswerNode<br/>generate_answer_node.py"]
    
    CleanupHTML["cleanup_html.py"]
    SchemaTransform["schema_trasform.py"]
    
    ChromiumLoader["ChromiumLoader<br/>chromium_loader.py"]
    
    Root --> Graphs
    Root --> Nodes
    Root --> Utils
    Root --> DocLoaders
    Root --> Models
    Root --> Prompts
    
    Graphs --> AbstractGraph
    Graphs --> BaseGraph
    Graphs --> SmartScraper
    
    Nodes --> BaseNode
    Nodes --> FetchNode
    Nodes --> ParseNode
    Nodes --> GenerateNode
    
    DocLoaders --> ChromiumLoader
```

**Key Directories**:
- **`graphs/`**: Graph implementations inheriting from `AbstractGraph`.
- **`nodes/`**: Processing nodes inheriting from `BaseNode`.
- **`utils/`**: Utility functions for HTML cleanup, schema transformation, and proxy rotation.
- **`docloaders/`**: Browser automation backends including `ChromiumLoader` [pyproject.toml:27]().
- **`models/`**: LLM provider integrations and model registry.

Sources: [pyproject.toml:12-36](), [tests/README_TESTING.md:25-46]()

### Core Extension Points

```mermaid
graph TB
    AbstractGraph["AbstractGraph"]
    BaseNode["BaseNode"]
    FetchNode["FetchNode"]
    
    CustomGraph["CustomGraph<br/>Your implementation"]
    CustomNode["CustomNode<br/>Your implementation"]
    
    AbstractGraph --> |"Define structure"| CustomGraph
    BaseNode --> |"Override execute()"| CustomNode
    FetchNode --> |"Extends for new sources"| CustomNode
    
    CustomGraph --> |"Composes"| CustomNode
```

**Primary Extension Points**:

| Base Class | Key Methods | Purpose |
|------------|-------------|---------|
| `AbstractGraph` | `_create_graph()` | Define new graph types with custom node arrangements |
| `BaseNode` | `execute()` | Implement custom processing logic |
| `FetchNode` | `load()` | Add support for new data sources or retrieval methods |

Sources: [tests/README_TESTING.md:43-45](), [pyproject.toml:6]()

## Development Toolchain

The project uses modern Python tooling managed through `pyproject.toml` with `uv` as the package manager.

### Development Tools Configuration

| Tool | Configuration Location | Key Settings |
|------|----------------------|--------------|
| `black` | [pyproject.toml:101-103]() | Line length: 88, Target: Python 3.10 |
| `isort` | [pyproject.toml:105-106]() | Profile: black |
| `ruff` | [pyproject.toml:108-113]() | Rules: F, E, W, C; Line length: 88 |
| `mypy` | [pyproject.toml:115-119]() | Strict mode enabled, Python 3.10 |
| `pytest` | [pyproject.toml:86-90]() | Coverage, async, and sugar plugins |
| `poe` | [pyproject.toml:121-123]() | Local and CI linting tasks |

Sources: [pyproject.toml:84-123]()

## Contribution Workflow

### Standard Contribution Process

1. **Fork and Branch**: Create a feature branch from the `pre/beta` branch [CONTRIBUTING.md:7]().
2. **Development**: Make changes following PEP 8 and Google Python Style [CONTRIBUTING.md:22]().
3. **Testing**: Run unit tests (`pytest -m unit`) and integration tests (`pytest --integration`) [tests/README_TESTING.md:56-65]().
4. **Commit**: Use conventional commit prefixes (e.g., `feat:`, `fix:`) [CONTRIBUTING.md:24-33]().
5. **Pull Request**: Submit PR to the `pre/beta` branch [CONTRIBUTING.md:17]().

See [Contributing Guidelines](#6.2) for detailed workflow.

Sources: [CONTRIBUTING.md:1-44](), [tests/README_TESTING.md:48-96]()

## Testing Overview

The project uses `pytest` for comprehensive testing across unit, integration, and benchmarking levels.

### Test Execution

**Run unit tests (no API calls)**:
```bash
uv run pytest -m "unit or not integration"
```

**Run integration tests (requires API keys)**:
```bash
export OPENAI_APIKEY="sk-..."
uv run pytest --integration
```

**Run performance benchmarks**:
```bash
uv run pytest --benchmark -m benchmark
```

See [Testing Framework](#6.3) for detailed testing practices and fixtures.

Sources: [tests/README_TESTING.md:48-84](), [tests/QUICKSTART.md:20-40]()

## Automated Release Process

The project uses GitHub Actions and `semantic-release` for automated versioning and publishing.

### Release Pipeline

1. **Build Stage**: 
   - Setup Python and Node.js [release.yml:18-29]().
   - Install dependencies with `uv` [release.yml:39-42]().
   - Build package and validate with `twine` [release.yml:44-46]().

2. **Release Stage**:
   - Run `semantic-release` [release.yml:88]().
   - Analyze commits to determine version bump (Major/Minor/Patch) [release.yml:94]().
   - Update `CHANGELOG.md` and publish to PyPI [release.yml:92-97]().

**Branch Strategy**:
- `main`: Production releases.
- `pre/*`: Prerelease branches (e.g., `pre/beta`) [release.yml:6]().

Current version: [pyproject.toml:4]()

See [CI/CD Pipeline](#6.4) for detailed configuration.

Sources: [.github/workflows/release.yml:1-101](), [pyproject.toml:4](), [CHANGELOG.md:1-56]()

---

