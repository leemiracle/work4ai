<!-- source: DeepWiki mcp.deepwiki.com · repo hylang/hy · page 6 Developer Guide · fetched 2026-11-17 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [CONTRIBUTING.rst](CONTRIBUTING.rst)
- [conftest.py](conftest.py)
- [docs/.gitignore](docs/.gitignore)
- [docs/api.rst](docs/api.rst)
- [docs/conf.py](docs/conf.py)
- [docs/env_var.rst](docs/env_var.rst)
- [docs/hacking.rst](docs/hacking.rst)
- [docs/model_patterns.rst](docs/model_patterns.rst)
- [hy/model_patterns.py](hy/model_patterns.py)
- [requirements-dev.txt](requirements-dev.txt)
- [setup.cfg](setup.cfg)

</details>



This guide provides essential information for developers who want to contribute to the Hy programming language. It covers the development environment setup, testing framework, documentation system, and contribution guidelines. For information about the language architecture and how Hy integrates with Python, see [Language Architecture](#2).

## Development Environment Setup

To begin developing Hy, you'll need to set up your development environment with the necessary dependencies.

### Requirements

The following packages are required for development:

```
pytest >= 7
Pygments >= 2.18.0
Sphinx == 5.0.2
standard-imghdr  # For old Sphinxes on new Pythons
git+https://github.com/hylang/sphinxcontrib-hydomain.git
```

Sources: [requirements-dev.txt:1-9]()

### Setting Up Your Environment

1. Clone the repository from GitHub
2. Install development dependencies:
   ```
   pip install -r requirements-dev.txt
   ```
3. Run tests to ensure everything is working correctly:
   ```
   pytest
   ```

### Environment Variables

Hy uses several environment variables that can help during development:

| Variable | Default | Purpose |
|----------|---------|---------|
| `HYSTARTUP` | none | Path to a Hy source file to execute when starting the REPL |
| `HY_SHOW_INTERNAL_ERRORS` | false | Whether to show internal Hy code in tracebacks |
| `HY_HISTORY` | ~/.hy-history | Path for REPL input history |
| `HY_MESSAGE_WHEN_COMPILING` | false | Whether to print compilation messages |

Sources: [docs/env_var.rst:1-28]()

## Development Workflow

Here's the overall development workflow for contributing to Hy:

```mermaid
flowchart TD
    subgraph "Setup"
        Clone["Clone Repository"] --> InstallDeps["Install Dependencies"]
        InstallDeps --> RunTests["Verify Setup with Tests"]
    end

    subgraph "Development Cycle"
        Issue["Identify Issue/Feature"] --> Branch["Create Branch"]
        Branch --> Changes["Make Changes"]
        Changes --> LocalTest["Run Tests"]
        LocalTest -- "Tests Fail" --> Changes
        LocalTest -- "Tests Pass" --> DocChanges["Update Documentation"]
        DocChanges --> AddAuthors["Add Self to AUTHORS"]
        AddAuthors --> UpdateNews["Update NEWS"]
    end

    subgraph "Contribution"
        UpdateNews --> PR["Create Pull Request"]
        PR --> Review["Code Review"]
        Review -- "Changes Requested" --> Changes
        Review -- "Approved" --> Merge["Merge to Master"]
    end

    RunTests --> Issue
```

Sources: [CONTRIBUTING.rst:36-115]()

## Testing Framework

Hy uses pytest for testing. Tests can be found in the `tests/` directory, including native Hy tests written in Hy itself.

### Test Organization

Tests are organized into Python test files and native Hy test files. The configuration in `conftest.py` allows pytest to collect and run Hy files as tests:

```mermaid
graph TD
    subgraph "Test Files"
        direction LR
        PythonTests["Python Test Files\n(.py)"]
        HyTests["Native Hy Test Files\n(.hy)"]
    end

    subgraph "Test Configuration"
        direction LR
        Conftest["conftest.py\nConfigures Collection"]
        SetupCfg["setup.cfg\nConfigures Test Naming"]
    end

    subgraph "Test Execution"
        direction LR
        Pytest["pytest\nTest Runner"]
        TestResults["Test Results"]
    end

    PythonTests --> Pytest
    HyTests --> Conftest
    Conftest --> Pytest
    SetupCfg --> Pytest
    Pytest --> TestResults
```

Sources: [conftest.py:1-18](), [setup.cfg:1-9]()

### Running Tests

You can run tests with various commands:

- Run all tests: `pytest`
- Skip slow tests: `pytest --ignore=tests/test_bin.py`
- Run specific tests: `pytest tests/test_specific.py`

Before running tests, you may want to clean up compiled files:
```
git clean -dfx tests/
```

### Writing Tests

Tests should follow these guidelines:

1. New features and bug fixes should be tested
2. If you fix a bug that was previously marked with `xfail`, remove the mark
3. If testing a bug with a GitHub issue, include a comment with the URL

Sources: [CONTRIBUTING.rst:72-84]()

## Documentation System

Hy's documentation is built using Sphinx with some custom extensions.

### Documentation Structure

```mermaid
graph TD
    subgraph "Documentation Source"
        direction LR
        ApiRst["docs/api.rst\nAPI Reference"]
        OtherRst["Other .rst Files"]
        ConfPy["docs/conf.py\nSphinx Configuration"]
    end

    subgraph "Build Process"
        direction LR
        SphinxBuild["sphinx-build\nHTML Generator"]
        HyDomain["sphinxcontrib-hydomain\nHy Language Support"]
    end

    subgraph "Output"
        direction LR
        HtmlDocs["HTML Documentation"]
    end

    ApiRst --> SphinxBuild
    OtherRst --> SphinxBuild
    ConfPy --> SphinxBuild
    HyDomain --> SphinxBuild
    SphinxBuild --> HtmlDocs
```

Sources: [docs/conf.py:1-52](), [requirements-dev.txt:3-9]()

### Building Documentation

To build the documentation:

1. Install documentation dependencies:
   ```
   pip install -r requirements-dev.txt
   ```
2. Build HTML documentation:
   ```
   cd docs
   sphinx-build . _build -b html
   ```

### Writing Documentation

When adding new features, you should:

1. Update docstrings that get included in the manual
2. Update relevant manual files directly
3. Include examples of usage

Sources: [CONTRIBUTING.rst:86-90](), [docs/api.rst:1-20]()

## Contributing Guidelines

### Pull Request Process

Pull requests should follow these guidelines:

1. Create a new branch for your changes
2. Ensure tests pass
3. Update documentation as needed
4. Add yourself to the AUTHORS file
5. Update the NEWS file for user-visible changes
6. Submit the PR to the `master` branch

Pull requests can be merged when:
- Approved by two core team members (one for documentation/trivial changes)
- OR when the PR is at least three days old with no disapproval from the core team

```mermaid
stateDiagram-v2
    [*] --> FeatureBranch: Create feature branch
    FeatureBranch --> Testing: Make changes
    Testing --> Documentation: Tests pass
    Documentation --> AuthorsUpdate: Update docs
    AuthorsUpdate --> NewsUpdate: Add self to AUTHORS
    NewsUpdate --> PRSubmitted: Create PR
    
    PRSubmitted --> TwoApprovals: Review process
    PRSubmitted --> ThreeDayWait: Review process
    
    TwoApprovals --> Merged: Two core team approvals
    ThreeDayWait --> Merged: Three days with no disapproval
    
    Merged --> [*]
```

Sources: [CONTRIBUTING.rst:36-140]()

### Code Formatting

Commit messages should:
- Describe the change in 50 characters or less
- Have a blank line after the first line if more information is needed
- Not contain "TODO", "FIXME", or "XXX" comments

PRs should:
- Be free of merge commits and commits that fix other commits in the same PR
- Not have spurious whitespace changes
- Each commit should represent a logical unit of change

Sources: [CONTRIBUTING.rst:54-70]()

### Code of Conduct

The Hy project follows a code of conduct that ensures a harassment-free experience for everyone. Key points:

- Respect all contributors
- No harassment or derogatory comments
- Unacceptable behavior may result in removal from the project
- Applies to project spaces and public spaces when representing the project

Sources: [CONTRIBUTING.rst:141-176]()

## Development Tools and Libraries

Hy provides several tools for developers, including model patterns for writing macros.

### Model Patterns

The `hy.model_patterns` module provides parser combinators for parsing complex Hy model trees, which are especially useful for macro development:

```mermaid
graph TD
    subgraph "Model Pattern Components"
        direction LR
        CorePatterns["Core Patterns\n(FORM, SYM, KEYWORD, etc.)"]
        Functions["Helper Functions\n(sym, brackets, pexpr, etc.)"]
        Combinators["Parser Combinators\n(whole, tag, times, etc.)"]
    end

    subgraph "Application"
        direction LR
        MacroWriting["Macro Development"]
        CompilerImplementation["Compiler Implementation"]
    end

    CorePatterns --> MacroWriting
    Functions --> MacroWriting
    Combinators --> MacroWriting
    
    CorePatterns --> CompilerImplementation
    Functions --> CompilerImplementation
    Combinators --> CompilerImplementation
```

Sources: [hy/model_patterns.py:1-183](), [docs/model_patterns.rst:1-115]()

## Core Team

Hy's development is guided by a core team that makes decisions about the language and reviews contributions.

The current list of core team members can be found in the AUTHORS file, which includes all contributors to the project. When contributing to Hy, you'll add yourself to this file.

Sources: [docs/hacking.rst:10-17](), [AUTHORS:1-113]()

---

