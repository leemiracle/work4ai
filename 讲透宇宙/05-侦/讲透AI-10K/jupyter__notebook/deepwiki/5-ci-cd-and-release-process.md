<!-- source: DeepWiki mcp.deepwiki.com · repo jupyter/notebook · page 5 CI/CD and Release Process · fetched 2026-11-19 -->

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build-dist/action.yml](.github/actions/build-dist/action.yml)
- [.github/workflows/auto_author_assign.yml](.github/workflows/auto_author_assign.yml)
- [.github/workflows/binder.yml](.github/workflows/binder.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/check-release.yml](.github/workflows/check-release.yml)
- [.github/workflows/enforce-label.yml](.github/workflows/enforce-label.yml)
- [.github/workflows/lock.yml](.github/workflows/lock.yml)
- [.github/workflows/playwright-update.yml](.github/workflows/playwright-update.yml)
- [.github/workflows/prep-release.yml](.github/workflows/prep-release.yml)
- [.github/workflows/publish-changelog.yml](.github/workflows/publish-changelog.yml)
- [.github/workflows/publish-release.yml](.github/workflows/publish-release.yml)
- [.github/workflows/ui-tests.yml](.github/workflows/ui-tests.yml)
- [.github/workflows/upgrade-jupyterlab-dependencies.yml](.github/workflows/upgrade-jupyterlab-dependencies.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [RELEASE.md](RELEASE.md)
- [buildutils/src/get-latest-lab-version.ts](buildutils/src/get-latest-lab-version.ts)
- [buildutils/src/upgrade-lab-dependencies.ts](buildutils/src/upgrade-lab-dependencies.ts)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/examples/Notebook/examples_index.rst](docs/source/examples/Notebook/examples_index.rst)
- [jupyter_config.json](jupyter_config.json)
- [notebook/__init__.py](notebook/__init__.py)
- [notebook/__main__.py](notebook/__main__.py)
- [notebook/app.py](notebook/app.py)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_app.py](tests/test_app.py)
- [ui-tests/playwright.config.ts](ui-tests/playwright.config.ts)
- [ui-tests/test/jupyter_server_config.py](ui-tests/test/jupyter_server_config.py)

</details>



This document describes the continuous integration, continuous delivery, and release management processes used in the Jupyter Notebook repository. It covers how code changes are tested, validated, and ultimately released to users through automated pipelines.

## Overview

The Jupyter Notebook project uses GitHub Actions as its primary CI/CD platform, with specialized workflows for testing, building, and releasing the software. The project employs `jupyter_releaser` to manage the release process and uses Hatch as its build system.

```mermaid
flowchart TD
    subgraph "CI Process"
        PR["Pull Request"] --> CI["CI Checks"]
        CI --> Tests["Unit & Integration Tests"]
        CI --> Lint["Linting & Type Checking"]
        CI --> UITests["UI Tests"]
        CI --> MinVersion["Minimum Version Tests"]
        CI --> PreRelease["Pre-release Tests"]
        Tests --> Coverage["Code Coverage"]
    end

    subgraph "CD Process"
        Merge["Merge to main"] --> Build["Build Artifacts"]
        Build --> CheckRelease["Check Release Readiness"]
        CheckRelease --> PrepRelease["Prepare Release"]
        PrepRelease --> PublishRelease["Publish Release"]
        PublishRelease --> PublishChangelog["Publish Changelog"]
    end
    
    PR --> |"Passes all checks"| Merge
```

Sources:
- [.github/workflows/build.yml]()
- [.github/workflows/check-release.yml]()
- [.github/workflows/prep-release.yml]()
- [.github/workflows/publish-release.yml]()
- [pyproject.toml:172-188]()

## Continuous Integration

The CI system automatically runs whenever code changes are pushed to the repository or a pull request is opened. It ensures that changes meet quality standards before being merged.

### Main Build and Test Workflow

The primary CI workflow is defined in `build.yml` and includes:

1. **Building the package**: Creates both Python (`wheel` and `sdist`) and npm distributions
2. **Running tests on multiple Python versions**: Tests from 3.9 to 3.13
3. **JavaScript tests**: Validates the frontend components
4. **Documentation tests**: Ensures documentation builds correctly
5. **Minimum version testing**: Verifies compatibility with minimum dependency versions
6. **Pre-release testing**: Tests with pre-release versions of dependencies
7. **Installation tests**: Checks package installation on multiple platforms (Linux, macOS, Windows)

```mermaid
flowchart LR
    subgraph "Build Workflow"
        direction TB
        Trigger["Code Push/PR"] --> Build["Build Package"]
        Build --> PythonTests["Python Tests (3.9-3.13)"]
        Build --> JSTests["JavaScript Tests"]
        Build --> Install["Test Installation"]
        PythonTests --> Coverage["Coverage Report"]
        
        Build --> MinVersion["Minimum Version Test"]
        Build --> PreRelease["Pre-release Test"] 
        Build --> DocTests["Documentation Test"]
        Build --> LinkCheck["Check Links"]
        Build --> LintTest["Lint Test"]
    end
```

Sources:
- [.github/workflows/build.yml:24-214]()
- [.github/actions/build-dist/action.yml]()

### UI Testing Pipeline

The UI testing workflow uses Playwright to run browser-based tests that validate the user interface works correctly:

1. Builds the package from source
2. Installs the built package
3. Runs tests on both Firefox and Chromium browsers
4. Captures and compares screenshots to reference images
5. Provides a mechanism to update snapshots when UI changes are intentional

```mermaid
flowchart TD
    subgraph "UI Test Workflow"
        Build["Build Package"] --> InstallPkg["Install Package"]
        InstallPkg --> RunTests["Run Browser Tests"]
        RunTests --> |"Tests Fail"| UpdateSnapshots["Update Snapshots"]
        RunTests --> |"Tests Pass"| Success["Tests Successful"]
    end
```

Sources:
- [.github/workflows/ui-tests.yml]()
- [.github/workflows/playwright-update.yml]()
- [ui-tests/playwright.config.ts]()

### Dependency Management

The repository includes automated workflows to check for and update dependencies, particularly for JupyterLab:

1. The `upgrade-jupyterlab-dependencies.yml` workflow can be triggered manually or on a schedule
2. It checks for new JupyterLab releases and updates the package.json and pyproject.toml files
3. It creates a pull request with the updated dependencies

Sources:
- [.github/workflows/upgrade-jupyterlab-dependencies.yml]()
- [buildutils/src/upgrade-lab-dependencies.ts]()
- [buildutils/src/get-latest-lab-version.ts]()

## Release Process

The Jupyter Notebook project uses a structured release process based on `jupyter_releaser`, which automates many aspects of creating and publishing releases.

### Release Workflow Components

The release process consists of three main workflows:

1. **Prepare Release (`prep-release.yml`)**:
   - Updates version numbers
   - Creates changelog entries
   - Creates a release branch
   - Builds distribution artifacts
   - Creates a draft GitHub release

2. **Publish Release (`publish-release.yml`)**:
   - Validates the release artifacts
   - Publishes the release to PyPI
   - Publishes npm packages if applicable
   - Finalizes the GitHub release

3. **Publish Changelog (`publish-changelog.yml`)**:
   - Updates the changelog in the main branch
   - Creates a PR to merge these changes back

```mermaid
sequenceDiagram
    participant D as "Developer"
    participant PR as "prep-release workflow"
    participant PB as "publish-release workflow"
    participant PC as "publish-changelog workflow"
    participant GH as "GitHub"
    participant PyPI as "PyPI"
    
    D->>PR: Trigger with version
    PR->>GH: Create release branch
    PR->>GH: Update version
    PR->>GH: Generate changelog
    PR->>GH: Build distribution
    PR->>GH: Create draft release
    PR-->>D: Provide release URL
    
    D->>PB: Trigger with release URL
    PB->>GH: Validate release
    PB->>PyPI: Publish to PyPI
    PB->>GH: Publish GitHub release
    PB-->>D: Provide published release URL
    
    Note over D,PC: After release is published
    PC->>GH: Update changelog on main branch
    PC->>GH: Create PR for changelog
```

Sources:
- [.github/workflows/prep-release.yml]()
- [.github/workflows/publish-release.yml]()
- [.github/workflows/publish-changelog.yml]()
- [pyproject.toml:172-188]()

### Jupyter Releaser Configuration

The `jupyter_releaser` tool is configured in the `pyproject.toml` file:

```toml
[tool.jupyter-releaser.options]
version-cmd = "jlpm run release:bump --force --skip-commit"

[tool.jupyter-releaser.hooks]
before-bump-version = [
    "python -m pip install -U \"jupyterlab>=4.4.0rc0,<4.5\"",
    "jlpm",
    "jlpm run build:utils",
    "python -m pip install hatch"
]
before-build-npm = [
    "jlpm clean",
    "jlpm build:prod"
]
before-build-python = [
    "jlpm clean"
]
```

The configuration specifies:
- The command to use for version bumping
- Hooks that run before version bumping (installing dependencies)
- Hooks that run before building npm packages
- Hooks that run before building Python packages

Sources:
- [pyproject.toml:172-188]()

### Manual Release Process

While the automated process is preferred, there's also documentation for performing a manual release:

1. Set up the environment with necessary tools
2. Update the version and create a git tag
3. Build the artifacts
4. Publish the artifacts to PyPI

Sources:
- [RELEASE.md]()

## Build System

The Jupyter Notebook project uses Hatch as its build system, with custom configurations for both Python and JavaScript components.

### Python Package Building

The build system is configured in `pyproject.toml`:

1. Uses `hatchling` as the build backend
2. Defines static files to include in the package
3. Configures Jupyter extension points
4. Sets up build hooks for JavaScript/TypeScript components

```mermaid
flowchart TD
    subgraph "Python Build Process"
        Hatchling["Hatchling Build Backend"] --> BuildHooks["Build Hooks"]
        BuildHooks --> JupyterBuilder["jupyter-builder Hook"]
        JupyterBuilder --> NPM["npm/yarn Build"]
        NPM --> StaticFiles["Generate Static Files"]
        StaticFiles --> Package["Package Files"]
        Package --> Wheel["Create Wheel"]
        Package --> SDist["Create Source Distribution"]
    end
```

Sources:
- [pyproject.toml:1-115]()
- [.github/actions/build-dist/action.yml]()

### JavaScript Component Building

The JavaScript components are built as part of the Python package build process:

1. The build hooks defined in `pyproject.toml` call out to npm/yarn
2. The frontend code is compiled using webpack
3. The compiled static files are included in the Python package

Sources:
- [pyproject.toml:152-170]()
- [.github/actions/build-dist/action.yml]()

## Testing Infrastructure

The CI system runs various types of tests to ensure code quality:

### Python Tests

- Uses pytest as the test framework
- Runs tests with coverage reporting
- Tests against multiple Python versions
- Includes minimum version compatibility tests

### JavaScript Tests

- Runs unit tests for JavaScript components
- Uses npm/yarn for running tests

### UI Tests

- Uses Playwright for browser-based testing
- Tests on multiple browsers (Firefox, Chromium)
- Includes screenshot-based visual regression testing

### Integration Tests

- Verifies that the built package works correctly
- Checks that extensions are properly registered
- Tests basic functionality with jupyter_server

Sources:
- [pyproject.toml:190-227]()
- [.github/workflows/build.yml:34-65]()
- [.github/workflows/ui-tests.yml]()
- [tests/conftest.py]()

## Code Quality Tools

Several tools are used to maintain code quality:

### Linting and Static Analysis

- Ruff for Python linting
- ESLint for JavaScript linting
- Prettier for code formatting
- MyPy for Python type checking

### Pre-commit Hooks

The project uses pre-commit hooks to ensure consistent code quality before changes are committed:

```mermaid
flowchart LR
    subgraph "Pre-commit Process"
        GitCommit["Git Commit"] --> PreCommitHooks["Pre-commit Hooks"]
        PreCommitHooks --> CheckAST["Check AST"]
        PreCommitHooks --> CheckJSON["Check JSON/YAML/TOML"]
        PreCommitHooks --> Ruff["Ruff (Python Linting)"]
        PreCommitHooks --> Prettier["Prettier (JS Formatting)"]
        PreCommitHooks --> MyPy["MyPy (Type Checking)"]
        PreCommitHooks --> CodeSpell["Spelling Check"]
    end
```

Sources:
- [.pre-commit-config.yaml]()
- [pyproject.toml:229-291]()

## Deployment Targets

The built packages are published to multiple package repositories:

1. **PyPI**: The Python package is published to PyPI
2. **npm**: JavaScript packages may be published to npm
3. **conda-forge**: While not directly published by the CI/CD process, the package is made available through conda-forge

Sources:
- [.github/workflows/publish-release.yml]()
- [pyproject.toml:42-49]()

## Conclusion

The Jupyter Notebook project has a comprehensive CI/CD and release process that ensures code quality and consistent releases. The automated workflows handle testing, building, and releasing the software, while also providing mechanisms for handling special cases like UI testing and dependency updates.

The use of `jupyter_releaser` streamlines the release process, making it more consistent and less error-prone. The combination of GitHub Actions, Hatch, and pre-commit hooks provides a robust infrastructure for maintaining and evolving the project.

---

