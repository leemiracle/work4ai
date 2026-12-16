<!-- source: DeepWiki mcp.deepwiki.com · repo acheong08/ChatGPT · page 10 Development and Contribution · fetched 2026-11-19 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [.gitignore](.gitignore)
- [.vscode/settings.json](.vscode/settings.json)
- [Makefile](Makefile)
- [docs/view.gif](docs/view.gif)
- [docs/wiki/Home.md](docs/wiki/Home.md)
- [docs/wiki/V3.md](docs/wiki/V3.md)

</details>



This document provides a comprehensive guide for developers who want to contribute to the revChatGPT project. It covers the development environment setup, coding guidelines, testing procedures, pull request workflow, and the CI/CD pipeline.

## Environment Setup

To contribute to revChatGPT, you'll need to set up a proper development environment:

1. Clone the repository:
   ```bash
   git clone https://github.com/acheong08/ChatGPT.git
   cd ChatGPT
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies using the Makefile:
   ```bash
   make init
   ```

This command installs all necessary dependencies, including development tools like flake8 and black.

Sources: [Makefile:1-6]()

## Code Style Guidelines

The project follows PEP 8 style guidelines with some customizations:

- Maximum line length: 127 characters
- Uses Black for code formatting
- Uses Flake8 for linting

You can run the linting checks with:

```bash
make ci
```

VS Code is the recommended IDE with appropriate settings already configured in the repository.

Sources: [.vscode/settings.json:1-37](), [Makefile:7-11]()

## Development Workflow

The diagram below illustrates the recommended development workflow:

```mermaid
flowchart TD
    Start["Start Development"] --> Fork["Fork Repository"]
    Fork --> Clone["Clone Fork Locally"]
    Clone --> Branch["Create Feature Branch"]
    Branch --> Develop["Make Changes"]
    Develop --> Test["Run Tests"]
    Test --> Lint["Run Linting Checks"]
    Lint --> Build["Build Package"]
    Build --> Commit["Commit Changes"]
    Commit --> Push["Push to Fork"]
    Push --> PR["Create Pull Request"]
    PR --> Review["Code Review"]
    Review --> Merge["Merge to Main"]
```

Sources: [.github/workflows/python-publish.yml:13-19]()

## Testing and Building

Before submitting a pull request, verify your changes:

1. Build the package:
   ```bash
   make build
   ```

2. Run linting checks:
   ```bash
   make ci
   ```

These steps help ensure your contribution will pass the automated CI checks.

Sources: [Makefile:7-11]()

## CI/CD Pipeline

The project uses GitHub Actions for continuous integration and deployment:

### CI/CD Process Overview

```mermaid
flowchart TD
    subgraph "Triggers"
        PR["Pull Request"] 
        Push["Push to Main"]
        Release["Release Published"]
    end
    
    subgraph "Workflows"
        CI["CI Workflow"]
        Deploy["Deployment Workflow"]
        CodeQL["CodeQL Security Analysis"]
    end
    
    PR --> CI
    Push --> CI
    Push --> CodeQL
    Release --> Deploy
    
    CI --> CIOutcome["Pass/Fail Status"]
    Deploy --> PyPI["Package on PyPI"]
    CodeQL --> Security["Security Report"]
```

Sources: [.github/workflows/python-publish.yml:1-64](), [.github/workflows/codeql.yml:1-26]()

## GitHub Actions Workflow Details

The project uses two main GitHub Action workflows:

```mermaid
flowchart TD
    subgraph "CI_Workflow" ["CI Workflow (python-publish.yml)"]
        CI_matrix["Matrix: Python 3.9/3.11 on Ubuntu/Windows"] --> CI_checkout["Checkout Code"]
        CI_checkout --> CI_setup["Setup Python"]
        CI_setup --> CI_deps["Install Dependencies (make)"]
        CI_deps --> CI_build["Build Package (make build)"]
        CI_build --> CI_syntax["Syntax Check (make ci)"]
    end
    
    subgraph "Deploy_Workflow" ["Deploy Workflow (python-publish.yml)"]
        Deploy_start["Triggered by Release"] --> Deploy_checkout["Checkout Code"]
        Deploy_checkout --> Deploy_setup["Setup Python 3.11"]
        Deploy_setup --> Deploy_deps["Install Dependencies"]
        Deploy_deps --> Deploy_build["Build Package"]
        Deploy_build --> Deploy_publish["Publish to PyPI"]
    end
```

Sources: [.github/workflows/python-publish.yml:25-63]()

### CI Workflow

The CI workflow runs on pull requests and pushes to the main branch that modify Python files, tests, or workflows. It:

1. Runs on a matrix of environments (Ubuntu/Windows with Python 3.9/3.11)
2. Installs dependencies using `make`
3. Builds the package using `make build`
4. Runs syntax checks using `make ci`

### Deployment Workflow

The deployment workflow is triggered when a new release is published:

1. Sets up Python 3.11 on Ubuntu
2. Installs dependencies
3. Builds the package
4. Publishes to PyPI using the PyPI API token

Sources: [.github/workflows/python-publish.yml:46-63]()

## Release Process

To release a new version:

1. Update version information in the codebase
2. Create a new release on GitHub with a tag matching the version number
3. The GitHub Actions workflow will automatically publish the package to PyPI

The project follows semantic versioning (MAJOR.MINOR.PATCH).

Sources: [.github/workflows/python-publish.yml:3-5]()

## Code Organization

The following diagram shows how development concepts relate to code files:

```mermaid
flowchart TD
    subgraph "Development_Concept" ["Development Concepts"]
        Environment["Development Environment"]
        Style["Code Style"]
        Build["Build Process"]
        CI_CD["CI/CD Pipeline"]
    end
    
    subgraph "Code_Entity" ["Code Entities"]
        Makefile["Makefile"]
        VSCode[".vscode/settings.json"]
        Gitignore[".gitignore"]
        PythonPublish[".github/workflows/python-publish.yml"]
        CodeQL[".github/workflows/codeql.yml"]
    end
    
    Environment --> Makefile
    Environment --> Gitignore
    Style --> VSCode
    Build --> Makefile
    CI_CD --> PythonPublish
    CI_CD --> CodeQL
```

Sources: [.github/workflows/python-publish.yml:1-64](), [Makefile:1-11](), [.vscode/settings.json:1-37](), [.github/workflows/codeql.yml:1-26](), [.gitignore:1-145]()

## Makefile Targets

The project uses a Makefile to standardize common development tasks:

| Target | Description | Usage |
|--------|-------------|-------|
| `init` | Installs dependencies | `make init` |
| `build` | Builds the package | `make build` |
| `ci` | Runs linting checks | `make ci` |

Sources: [Makefile:1-11]()

## Security Practices

The project uses GitHub's CodeQL for security scanning. This automated workflow runs daily to identify potential security vulnerabilities in the codebase.

Sources: [.github/workflows/codeql.yml:1-26]()

## Pull Request Guidelines

When creating a pull request:

1. Ensure the PR title clearly describes the change
2. Provide a detailed description of changes in the PR body
3. Make sure all CI checks pass
4. Keep changes focused on a single goal
5. Follow the code style guidelines

Pull requests are triggered on paths including:
- `src/**`
- `*.py`
- `test/**`
- `.github/workflows/**`

Sources: [.github/workflows/python-publish.yml:13-19]()

## Contribution Tips

1. Check existing issues before starting work
2. For significant changes, open an issue first to discuss the approach
3. Write clear, descriptive commit messages
4. Document new features or API changes
5. Add tests for new functionality