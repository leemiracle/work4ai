<!-- source: DeepWiki mcp.deepwiki.com · repo pmorissette/ffn · page 5 Developer Guide · fetched 2026-11-12 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/regression.yml](.github/workflows/regression.yml)
- [Makefile](Makefile)

</details>



This guide provides essential information for developers who want to contribute to the FFN (Financial Functions for Python) library. It covers setting up a development environment, making changes, testing, building, and deploying the library. For user-focused documentation, see [Overview](#1) or [Core Financial Analysis](#2).

## Setting Up Development Environment

### Requirements

To contribute to FFN, you need:

- Python 3.9 or later
- Git
- Make (for running development commands)

### Installation for Development

Clone the repository and install the package in development mode:

```bash
git clone https://github.com/pmorissette/ffn.git
cd ffn
make develop
```

This executes `python -m pip install -e .[dev]` which installs FFN in development mode with all required development dependencies.

Sources: [Makefile:5-6]()

### Development Workflow

The diagram below illustrates the typical development workflow for contributing to FFN:

```mermaid
graph TD
    Clone["Fork/Clone Repository"] --> Setup["Set Up Development Environment"]
    Setup --> FeatureBranch["Create Feature Branch"]
    FeatureBranch --> CodeChanges["Make Code Changes"]
    CodeChanges --> RunTests["Run Tests (make test)"]
    RunTests -->|"Tests Pass"| RunLint["Run Linting (make lint)"]
    RunTests -->|"Tests Fail"| CodeChanges
    RunLint -->|"Linting Passes"| PR["Submit Pull Request"]
    RunLint -->|"Linting Fails"| FixLint["Fix Linting Issues (make fix)"]
    FixLint --> RunLint
    PR --> CI["GitHub Actions Workflows Run"]
    CI -->|"CI Passes"| Review["Maintainer Review"]
    CI -->|"CI Fails"| CodeChanges
    Review -->|"Approved"| Merge["Merge to master"]
    Review -->|"Changes Requested"| CodeChanges
```

Sources: [Makefile:8-17](), [.github/workflows/build.yml:3-9]()

## Development Commands

FFN provides a comprehensive set of Makefile commands to streamline the development process:

```mermaid
graph TD
    subgraph "Makefile_Commands"
    Develop["make develop"] --> InstallDev["python -m pip install -e .[dev]"]
    Test["make test"] --> RunTests["pytest with coverage"]
    Lint["make lint"] --> CheckCode["ruff check & format --check"]
    Fix["make fix"] --> FixCode["ruff check --fix & format"]
    Dist["make dist"] --> BuildDist["build -s -w & twine check"]
    Docs["make docs"] --> BuildDocs["Sphinx HTML build"]
    Serve["make serve"] --> ServeDocs["HTTP server on port 9087"]
    Notebooks["make notebooks"] --> RunJupyter["Jupyter notebook server"]
    end
```

Sources: [Makefile:3-51]()

### Testing

Run the test suite with coverage reporting:

```bash
make test
```

This executes pytest with options to generate coverage reports in both terminal output and XML format.

Sources: [Makefile:8-9]()

### Code Style and Linting

FFN uses Ruff for code linting and formatting. To check your code style:

```bash
make lint
```

To automatically fix linting issues:

```bash
make fix
```

Sources: [Makefile:11-17]()

### Building the Package

Build distribution packages (source and wheel):

```bash
make dist
```

This creates packages in the `dist/` directory and validates them using twine.

Sources: [Makefile:23-25]()

## Project Structure

The following diagram shows the high-level structure of the FFN project:

```mermaid
graph TD
    FFN["ffn Package"] --> CoreModules["Core Modules"]
    FFN --> BuildSystem["Build System"]
    FFN --> Documentation["Documentation"]
    FFN --> CI_CD["CI/CD"]
    
    subgraph "Core_Modules"
    CoreModules --> Init["__init__.py: Package Interface"]
    CoreModules --> Core["core.py: Financial Analysis"]
    CoreModules --> Data["data.py: Data Retrieval"]
    CoreModules --> Utils["utils.py: Utility Functions"]
    end
    
    subgraph "Build_System"
    BuildSystem --> Pyproject["pyproject.toml: Package Metadata"]
    BuildSystem --> Makefile["Makefile: Development Commands"]
    end
    
    subgraph "Documentation"
    Documentation --> Sphinx["Sphinx Configuration"]
    Documentation --> RST["reStructuredText Files"]
    Documentation --> Notebooks["Jupyter Notebooks"]
    end
    
    subgraph "CI_CD"
    CI_CD --> BuildYML["build.yml: CI Workflow"]
    CI_CD --> DeployYML["deploy.yml: Deployment Workflow"]
    CI_CD --> RegressionYML["regression.yml: Dependency Testing"]
    end
```

Sources: Files listed in the system overview diagram

## CI/CD Pipeline

FFN employs GitHub Actions for Continuous Integration and Deployment. The following diagram illustrates the CI/CD pipeline:

```mermaid
graph TD
    CodeChange["Code Change"] --> PushEvent["Push Event Type"]
    PushEvent -->|"Push to master/PR"| BuildWorkflow["build.yml Workflow"]
    PushEvent -->|"Tag (v*)"| DeployWorkflow["deploy.yml Workflow"]
    
    subgraph "build_yml_Workflow"
    BuildWorkflow --> SetupPython1["Setup Python"]
    SetupPython1 --> InstallDeps1["make develop"]
    InstallDeps1 --> RunLint1["make lint"]
    RunLint1 --> RunTests1["make test"]
    RunTests1 --> BuildPkg1["make dist"]
    end
    
    subgraph "deploy_yml_Workflow"
    DeployWorkflow --> SetupPython2["Setup Python"]
    SetupPython2 --> InstallDeps2["make develop"]
    InstallDeps2 --> RunLint2["make lint"]
    RunLint2 --> RunTests2["make test"]
    RunTests2 --> BuildPkg2["make dist"]
    BuildPkg2 --> Upload["Upload Distribution"]
    end
    
    subgraph "regression_yml_Workflow"
    CodeChange --> RegressionTests["Test different dependency versions"]
    end
```

Sources: [.github/workflows/build.yml:1-45](), [.github/workflows/deploy.yml:1-51](), [.github/workflows/regression.yml:1-50]()

### CI Workflow (build.yml)

The CI workflow runs on:
- Pushes to the master branch
- Pull requests
- Manual triggers (workflow_dispatch)

It performs the following steps:
1. Checkout the code
2. Set up Python
3. Install dependencies (`make develop`)
4. Run linting (`make lint`)
5. Run tests (`make test`)
6. Build the package (`make dist`)

The workflow runs on multiple operating systems (Ubuntu, macOS, Windows) with Python 3.9.

Sources: [.github/workflows/build.yml:1-45]()

### Deployment Workflow (deploy.yml)

The deployment workflow runs when:
- A tag starting with 'v' is pushed (e.g., v0.1.0)
- It's manually triggered (workflow_dispatch)

It performs similar steps to the CI workflow but additionally uploads the distribution packages as an artifact.

Sources: [.github/workflows/deploy.yml:1-51]()

### Regression Testing (regression.yml)

FFN includes a regression testing workflow that tests against different combinations of pandas and numpy versions to ensure compatibility. The workflow matrix excludes incompatible combinations (numpy >=2 with pandas <2).

Sources: [.github/workflows/regression.yml:1-50]()

## Documentation

### Building Documentation

To build the Sphinx documentation locally:

```bash
make docs
```

This generates HTML documentation in `docs/build/html/`.

To serve the documentation locally on port 9087:

```bash
make serve
```

Sources: [Makefile:30-46]()

### Working with Jupyter Notebooks

Documentation includes Jupyter notebooks. To work on these:

```bash
make notebooks
```

This starts a Jupyter notebook server in the `docs/source` directory.

Sources: [Makefile:48-50]()

### Publishing Documentation

To publish the documentation to GitHub Pages:

```bash
make pages
```

This copies the built documentation to the gh-pages branch and pushes it to GitHub.

Sources: [Makefile:34-43]()

## Release Process

The diagram below illustrates the release process for FFN:

```mermaid
graph TD
    UpdateVersion["Update Version in pyproject.toml"] --> UpdateChangelog["Update Changelog"]
    UpdateChangelog --> CommitChanges["Commit Changes"]
    CommitChanges --> CreateTag["Create Git Tag (v*)"]
    CreateTag --> PushTag["Push Tag to GitHub"]
    PushTag --> DeployWorkflow["deploy.yml Workflow Triggers"]
    DeployWorkflow --> RunChecks["Run Tests and Checks"]
    RunChecks --> BuildDist["Build Distribution"]
    BuildDist --> UploadPyPI["Upload to PyPI"]
```

Sources: [.github/workflows/deploy.yml:3-7]()

### Creating a Release

1. Update version number in `pyproject.toml`
2. Update the changelog if applicable
3. Commit changes
4. Create and push a tag:
   ```bash
   git tag v0.x.x
   git push origin v0.x.x
   ```
5. The deployment workflow will automatically run tests and build the package
6. To manually upload the package to PyPI:
   ```bash
   make upload
   ```

Sources: [Makefile:27-28](), [.github/workflows/deploy.yml:1-51]()

## Conclusion

This Developer Guide provides a comprehensive overview of contributing to the FFN library. By following the provided instructions and using the available development commands, contributors can efficiently make changes, run tests, and build the package.

For more detailed information on specific subsystems, refer to:
- [Building and Testing](#5.1)
- [CI/CD Pipeline](#5.2)
- [Documentation System](#5.3)
- [Package Configuration](#5.4)

---

