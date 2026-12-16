<!-- source: DeepWiki mcp.deepwiki.com · repo ollama/ollama-python · page 6 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [pyproject.toml](pyproject.toml)

</details>



This guide provides technical instructions for contributors who want to develop or modify the Ollama Python client library. It covers environment setup, codebase structure, testing protocols, and the release process.

For information about using the library in your applications, see [Usage Examples](#4).

## Environment Setup

The Ollama Python client library uses Poetry for dependency management and development workflow.

### Prerequisites

- Python 3.8 or higher
- Poetry for dependency management

### Installation Steps

1. Clone the repository:
   ```bash
   git clone https://github.com/ollama/ollama-python.git
   cd ollama-python
   ```

2. Install dependencies with Poetry:
   ```bash
   poetry install
   ```

3. Activate the virtual environment:
   ```bash
   poetry shell
   ```

This will install all required dependencies, including development tools like pytest and ruff.

Sources: [pyproject.toml:1-25]()

## Project Structure

The codebase is organized around several core components that work together to provide a flexible interface to the Ollama API.

### Component Architecture

```mermaid
graph TD
    subgraph "Client Interfaces"
        DirectAPI["Direct API Functions\n(ollama.chat, ollama.generate)"]
        Client["Client Class"]
        AsyncClient["AsyncClient Class"]
    end
    
    subgraph "Core Implementation"
        BaseClient["BaseClient Class"]
        subgraph "Type System"
            RequestTypes["Request Types\n(ChatRequest, GenerateRequest)"]
            ResponseTypes["Response Types\n(ChatResponse, GenerateResponse)"]
            DataModels["Data Models\n(Message, Tool, Image, Options)"]
        end
        Utils["Utility Functions"]
    end

    DirectAPI --> BaseClient
    Client --> BaseClient
    AsyncClient --> BaseClient
    BaseClient --> RequestTypes
    BaseClient --> ResponseTypes
    BaseClient --> DataModels
    BaseClient --> Utils
```

The codebase follows a layered architecture:
1. User-facing interfaces (direct functions, `Client`, and `AsyncClient`)
2. Core implementation (`BaseClient`)
3. Type system (Pydantic models for requests, responses, and data models)
4. Utility functions

Sources: Based on system architecture diagram provided

## Development Workflow

The recommended workflow for contributing to the Ollama Python client:

```mermaid
flowchart LR
    Clone["Clone Repository"] --> Install["poetry install"]
    Install --> Branch["Create Branch"]
    Branch --> Code["Make Code Changes"]
    Code --> Format["ruff format ."]
    Format --> Lint["ruff check ."]
    Lint --> Test["pytest"]
    Test --> Commit["Commit Changes"]
    Commit --> Push["Create Pull Request"]
```

### Code Formatting and Linting

The project uses ruff for both formatting and linting:

Format code:
```bash
poetry run ruff format .
```

Lint code:
```bash
poetry run ruff check .
```

Sources: [pyproject.toml:30-49]()

## Testing

The project uses pytest and several pytest plugins for comprehensive testing.

### Running Tests

Run all tests:
```bash
poetry run pytest
```

Run tests with coverage reporting:
```bash
poetry run pytest --cov=ollama
```

Run a specific test file:
```bash
poetry run pytest tests/test_specific_file.py
```

### Test Architecture

```mermaid
graph TD
    subgraph "Test Framework Components"
        PyTest["pytest"]
        PyTestAsync["pytest-asyncio"]
        PyTestCov["pytest-cov"]
        PyTestHttp["pytest-httpserver"]
    end
    
    subgraph "Test Categories"
        ClientTests["Client Tests"]
        AsyncClientTests["AsyncClient Tests"]
        DirectAPITests["Direct API Tests"]
        TypeTests["Type System Tests"]
        UtilTests["Utility Function Tests"]
    end
    
    subgraph "Mock Infrastructure"
        MockOllamaServer["Mock Ollama Server\n(pytest-httpserver)"]
        RequestHandlers["HTTP Request Handlers"]
        ResponseMocks["Response Mocks"]
    end

    ClientTests --> PyTest
    ClientTests --> MockOllamaServer
    AsyncClientTests --> PyTest
    AsyncClientTests --> PyTestAsync
    AsyncClientTests --> MockOllamaServer
    DirectAPITests --> PyTest
    DirectAPITests --> MockOllamaServer
    TypeTests --> PyTest
    UtilTests --> PyTest
    
    MockOllamaServer --> PyTestHttp
    MockOllamaServer --> RequestHandlers
    MockOllamaServer --> ResponseMocks
```

### Writing Tests

When writing tests:

1. Use pytest fixtures for test setup and teardown
2. Mock the Ollama API server using pytest-httpserver
3. Test both synchronous and asynchronous interfaces
4. Verify request formats and response handling
5. Test both streaming and non-streaming responses
6. Include edge cases and error handling tests

Sources: [pyproject.toml:20-24](), [pyproject.toml:50-51]()

## Release Process

The release process is automated via GitHub Actions and triggered when a new GitHub release is created.

### Release Workflow

```mermaid
flowchart LR
    CreateTag["Create Git Tag\n(v1.2.3)"] --> CreateRelease["Create GitHub Release"]
    CreateRelease --> WorkflowTrigger["Trigger publish.yaml\nworkflow"]
    WorkflowTrigger --> SetVersion["Set Version\npoetry version ${GITHUB_REF_NAME#v}"]
    SetVersion --> Build["Build Package\npoetry build"]
    Build --> Publish["Publish to PyPI\npypa/gh-action-pypi-publish"]
    Publish --> Upload["Upload Artifacts\ngh release upload"]
```

### Creating a Release

1. Ensure all tests pass on the main branch
2. Create a new tag following semantic versioning (e.g., `v0.1.0`)
3. Create a GitHub release using that tag
4. The GitHub Actions workflow will automatically:
   - Set package version from tag (removing 'v' prefix)
   - Build the package with Poetry
   - Publish to PyPI
   - Upload artifacts to the GitHub release

Sources: [.github/workflows/publish.yaml:1-29]()

## Dependencies

### Core Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| Python | ≥3.8 | Language runtime |
| httpx | ≥0.27,<0.29 | HTTP client for API communication |
| pydantic | ≥2.9.0 | Data validation and serialization |

### Development Dependencies

| Dependency | Purpose |
|------------|---------|
| pytest | Testing framework |
| pytest-asyncio | Testing asynchronous code |
| pytest-cov | Code coverage measurement |
| pytest-httpserver | Mock HTTP server for testing |
| ruff | Code linting and formatting |

Sources: [pyproject.toml:11-24](), [poetry.lock:1-680]()

## Code Style Guidelines

The project uses ruff for enforcing code style and quality standards.

### Style Configuration

| Setting | Value |
|---------|-------|
| Line length | 999 (effectively unlimited) |
| Indentation | 2 spaces |
| Quote style | Single quotes |
| Import sorting | Enabled |

### Enabled Linting Rules

- E: pycodestyle errors
- F: pyflakes (Python syntax errors)
- B: bugbear (likely bugs)
- I: sort imports
- RUF022: sort `__all__`

Sources: [pyproject.toml:30-49]()

## Contributing Best Practices

1. **Single Responsibility**: Keep changes focused on a single issue or feature
2. **Test Coverage**: Add tests for new functionality and bug fixes
3. **Documentation**: Update docstrings and examples when changing behavior
4. **Backward Compatibility**: Maintain compatibility when possible, or clearly document breaking changes
5. **Type Hints**: Use proper type annotations throughout the codebase
6. **Commit Messages**: Write clear and descriptive commit messages

Following these guidelines will help maintain the quality and reliability of the Ollama Python client library.

---

