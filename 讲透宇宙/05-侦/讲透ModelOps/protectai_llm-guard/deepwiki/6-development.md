<!-- source: DeepWiki mcp.deepwiki.com · repo protectai/llm-guard · page 6 Development · fetched 2026-11-28 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)

</details>



This page provides technical guidance for contributors to the LLM Guard project. It covers environment setup, development workflow, testing, CI/CD, dependency management, and contribution guidelines. For usage instructions, see page 5 (Integration & Usage).

## Development Workflow

LLM Guard uses a standard GitHub-based workflow with pre-commit validation, multi-version testing, and automated quality gates. The process is as follows:

**Development Workflow Diagram**

```mermaid
flowchart TD
    subgraph "DevelopmentWorkflow"
        A["git clone protectai/llm-guard"] --> B["make install-dev"]
        B --> C["Create feature branch"]
        C --> D["Implement code changes"]
        D --> E["make test"]
        E --> F["make lint"]
        F --> G["Push branch & open PR"]
        G --> H["GitHub Actions: Lint/Test/CodeQL/Docs"]
        H --> I["Code review"]
        I --> J["Merge to main"]
    end
```

Sources: [.github/workflows/lint.yml](), [.github/workflows/test.yml](), [Makefile](), [pyproject.toml]()

## Setting Up Development Environment

### Prerequisites

- Python 3.10, 3.11, or 3.12 (see [pyproject.toml:19]())
- Git
- pip

### Installation Steps

1. Clone the repository:
   ```bash
   git clone https://github.com/protectai/llm-guard.git
   cd llm-guard
   ```

2. Install development dependencies and pre-commit hooks:
   ```bash
   make install-dev
   ```
   This command installs all required dependencies (including ONNX and docs tools) and sets up pre-commit.

**Environment Setup Diagram**

```mermaid
flowchart TD
    subgraph "DevEnvSetup"
        A["git clone"] --> B["make install-dev"]
        B --> C["pre-commit install"]
        C --> D["Ready for development"]
    end
```

Sources: [Makefile:3-8](), [.github/workflows/lint.yml:25-32](), [pyproject.toml:52-60]()

## Development Tools

The Makefile provides common development commands:

| Command             | Description                                      |
|---------------------|--------------------------------------------------|
| `make install-dev`  | Install dev dependencies and pre-commit hooks    |
| `make lint`         | Run all linters via pre-commit                   |
| `make test`         | Run tests with pytest and coverage               |
| `make build`        | Build PyPI distribution packages                 |
| `make publish`      | Publish package to PyPI (requires credentials)   |
| `make docs-serve`   | Serve documentation locally (localhost:8085)     |
| `make clean`        | Remove build/test artifacts                      |
| `make help`         | List all Makefile commands                       |

Sources: [Makefile]()

## Running Tests

LLM Guard uses pytest for all testing. Tests are run locally and in CI across Python 3.10, 3.11, and 3.12.

- To run all tests with coverage:
  ```bash
  make test
  ```
- To run a specific test file:
  ```bash
  python -m pytest tests/path/to/test_file.py -v
  ```

**Testing Workflow Diagram**

```mermaid
flowchart TD
    subgraph "TestingWorkflow"
        A["Write/Update tests in tests/"] --> B["make test"]
        B --> C{"All tests pass?"}
        C -- "No" --> B
        C -- "Yes" --> D["Push branch"]
        D --> E["GitHub Actions: test.yml"]
        E --> F{"CI tests pass?"}
        F -- "No" --> D
        F -- "Yes" --> G["Ready for review"]
    end
```

Sources: [.github/workflows/test.yml:25-69](), [Makefile:14-17](), [pyproject.toml:73-82]()

## CI/CD Pipeline

LLM Guard uses GitHub Actions for continuous integration and deployment. The main workflows are:

| Workflow | Purpose                | Trigger                                 |
|----------|------------------------|-----------------------------------------|
| Lint     | Code quality checks    | Push/PR to main                         |
| Test     | Unit/integration tests | Push/PR to main                         |
| CodeQL   | Security analysis      | Push/PR to main, scheduled weekly, manual|
| Docs     | Build/deploy docs      | Push to main (docs/ path only)          |

**CI/CD Pipeline Diagram**

```mermaid
flowchart TD
    subgraph "CICDPipeline"
        PR["Pull Request"] --> Lint[".github/workflows/lint.yml"]
        PR --> Test[".github/workflows/test.yml"]
        PR --> CodeQL[".github/workflows/codeql.yml"]
        Lint --> Gate["All checks pass?"]
        Test --> Gate
        CodeQL --> Gate
        Gate -- "Yes" --> Merge["Merge to main"]
        Gate -- "No" --> Fix["Fix and re-push"]
        Fix --> PR
        Merge --> Docs[".github/workflows/docs.yml"]
    end
```

Sources: [.github/workflows/lint.yml](), [.github/workflows/test.yml](), [.github/workflows/codeql.yml](), [.github/workflows/docs.yml]()

## Documentation Development

LLM Guard uses MkDocs for documentation.

- To install documentation dependencies:
  ```bash
  python -m pip install ".[docs-dev]"
  ```
- To serve documentation locally:
  ```bash
  make docs-serve
  ```
  Then visit http://localhost:8085

Documentation is auto-built and deployed to GitHub Pages when changes are pushed to `main` and affect `docs/`.

Sources: [.github/workflows/docs.yml](), [Makefile:32-35](), [pyproject.toml:43-51]()

## Dependency Management

LLM Guard uses Dependabot for automated dependency updates:

- Checks for updates weekly for both GitHub Actions and Python dependencies.
- Limits open PRs to 2 for pip dependencies.
- Enforces version caps for compatibility:
  - `transformers` ≤ 4.35.0
  - `protobuf` ≤ 3.20.3

If updating beyond these caps, ensure thorough testing.

Sources: [.github/dependabot.yml](), [pyproject.toml:21-34]()

## Contributing Guidelines

When contributing to LLM Guard:

- Ensure code passes all linters (`make lint`) and tests (`make test`).
- Add or update tests for new features or bug fixes.
- Update documentation for user-facing changes.
- Keep pull requests focused and well-described.
- Follow semantic versioning for API changes.
- Maintain compatibility with Python 3.10–3.12.

**Contribution Process Diagram**

```mermaid
flowchart TD
    subgraph "ContributionProcess"
        A["Open/Find GitHub Issue"] --> B["Fork repository"]
        B --> C["Create feature branch"]
        C --> D["Implement code/tests/docs"]
        D --> E["make lint & make test"]
        E --> F["Update docs if needed"]
        F --> G["Open pull request"]
        G --> H["Code review & feedback"]
        H --> I["Merge to main"]
    end
```

Sources: [.github/workflows/lint.yml](), [.github/workflows/test.yml](), [Makefile]()

## Project Structure

LLM Guard is organized as a modular Python package. Scanners are the primary extension point.

**Code Structure Diagram (Bridging System to Code Entities)**

```mermaid
flowchart TD
    subgraph "RepoRoot"
        A["llm_guard/"] --> B["input_scanners/"]
        A --> C["output_scanners/"]
        A --> D["vault/"]
        A --> E["util/"]
        A --> F["transformers_helpers/"]
        A --> G["__init__.py"]
        H["llm_guard_api/"] --> I["routes/"]
        J["tests/"]
        K["docs/"]
        L["Makefile"]
        M["pyproject.toml"]
    end
```

When adding new scanners or features, follow the established patterns and directory structure.

Sources: [Makefile](), [pyproject.toml](), [.github/workflows/lint.yml](), [.github/workflows/test.yml]()

## Building and Publishing

To build the LLM Guard package:

```bash
make build
```

This creates distribution packages in the `dist/` directory.

To publish to PyPI (requires appropriate credentials):

```bash
make publish
```

Note that publishing should typically be handled through the release process rather than manually.

Sources: [Makefile:19-29]()

---

