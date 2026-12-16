<!-- source: DeepWiki mcp.deepwiki.com · repo ranaroussi/yfinance · page 8 Contributing to yfinance · fetched 2026-11-12 -->

# Contributing to yfinance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/auto_close_default_issues.yml](.github/workflows/auto_close_default_issues.yml)
- [.github/workflows/deploy_doc.yml](.github/workflows/deploy_doc.yml)
- [.github/workflows/pyright.yml](.github/workflows/pyright.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [doc/source/development/code.rst](doc/source/development/code.rst)
- [doc/source/development/documentation.rst](doc/source/development/documentation.rst)
- [doc/source/development/index.rst](doc/source/development/index.rst)
- [doc/source/development/running.rst](doc/source/development/running.rst)
- [doc/source/development/testing.rst](doc/source/development/testing.rst)

</details>



This document provides a high-level guide for contributing to the yfinance project, covering the development workflow, branching model, and code quality standards. It serves as the entry point for all contribution-related information.

For detailed development environment setup instructions and local testing, see [Development Environment Setup](#8.1). For information about the automated CI/CD pipeline, linting, and deployment, see [CI/CD and Automation](#8.2).

## Contribution Workflow Overview

yfinance relies on the community to investigate bugs and contribute code [CONTRIBUTING.md:3-3](). The project follows a structured process that emphasizes community collaboration and thorough testing.

### Contribution Workflow Process

```mermaid
flowchart TD
    A["Community Contributor"] --> B["Fork yfinance Repository"]
    B --> C["Create Feature Branch"]
    C --> D["Implement Changes"]
    D --> E["Run unittest Locally"]
    E --> F["Update rst Documentation"]
    F --> G["Commit with Descriptive Messages"]
    G --> H["Push to Fork"]
    H --> I["Create Pull Request"]
    I --> J["GitHub Actions: Pyright/Linting"]
    J --> K{"Checks Pass?"}
    K -->|No| L["Fix Code Entities"]
    L --> D
    K -->|Yes| M["Merge to dev Branch"]
    M --> N["Collective Testing"]
    N --> O["Merge to main Branch"]
    O --> P["python-publish.yml Workflow"]
    P --> Q["PyPI Release"]
    
    style A fill:#e1f5fe
    style M fill:#e8f5e8
    style O fill:#fff3e0
    style P fill:#f3e5f5
```

**Key Workflow Components:**
- **Fork-based development**: Contributors work in their own forks and are encouraged to use `Sync fork` before starting [CONTRIBUTING.md:24-24]().
- **Feature branch workflow**: Each contribution uses dedicated branches created from the appropriate base (usually `dev`) [doc/source/development/code.rst:35-41]().
- **Automated Validation**: Pull requests trigger automated type checking via Pyright [/.github/workflows/pyright.yml:1-33]().
- **Automated Release**: Successful merges to `main` trigger automated PyPI publishing via `setup.py sdist bdist_wheel` [/.github/workflows/python-publish.yml:31-37]().

Sources: [CONTRIBUTING.md:1-61](), [doc/source/development/code.rst:1-51]()

## Branch Model and Git Workflow

yfinance uses a two-layer branch model to separate rapid development from stable releases [doc/source/development/code.rst:5-13]().

### Branch Architecture

```mermaid
gitgraph
    commit id: "Initial"
    branch dev
    checkout dev
    commit id: "Feature_A"
    commit id: "Bug_Fix_B"
    checkout main
    merge dev
    commit id: "Release_v1.x"
    checkout dev
    commit id: "Feature_C"
    checkout main
    merge dev
```

**Branch Responsibilities:**

| Branch | Purpose | Release Process |
|--------|---------|-----------------|
| `main` | Stable branch for PIP releases [CONTRIBUTING.md:12-12]() | Triggered by GitHub Release [/.github/workflows/python-publish.yml:7-8]() |
| `dev` | New features & most bug-fixes merged here for collective testing [CONTRIBUTING.md:11-11]() | Integration area for PRs [doc/source/development/code.rst:12-12]() |

**Git Best Practices:**
- **Commit Messages**: Use a short summary followed by a full message using `git commit -m "summary" -m "message"` [CONTRIBUTING.md:44-44]().
- **History Management**: Use `git squash` to combine successive related commits [doc/source/development/code.rst:85-85]() and `git rebase` to keep the network graph compact [CONTRIBUTING.md:48-48]().
- **Rebasing**: Contributors may be asked to rebase branches from `main` onto `dev` using `git rebase --onto dev main {branch}` [doc/source/development/code.rst:60-73]().

Sources: [CONTRIBUTING.md:7-50](), [doc/source/development/code.rst:5-23]()

## Automated Quality Assurance

The project maintains code health through several automated GitHub Actions. For a deep dive into these workflows, see [CI/CD and Automation](#8.2).

### Automation Components

| Tool | Workflow File | Purpose |
|------|---------------|---------|
| **Pyright** | `pyright.yml` | Static type checking at the `error` level [/.github/workflows/pyright.yml:33-33]() |
| **Sphinx Build** | `deploy_doc.yml` | Builds HTML docs and deploys to GitHub Pages [/.github/workflows/deploy_doc.yml:35-50]() |
| **Auto-Close** | `auto_close_default_issues.yml` | Closes bug reports that do not use the custom bug template [/.github/workflows/auto_close_default_issues.yml:31-45]() |
| **Dependabot** | `dependabot.yml` | Manages weekly `github-actions` dependency updates [/.github/dependabot.yml:1-8]() |

Sources: [/.github/workflows/pyright.yml:1-33](), [/.github/workflows/auto_close_default_issues.yml:1-46](), [/.github/dependabot.yml:1-8]()

## Documentation Requirements

Documentation is written in reStructuredText (`.rst`) and built using Sphinx [doc/source/development/documentation.rst:10-10]().

- **Source Location**: Primary files are in `doc/source/` [doc/source/development/documentation.rst:11-11]().
- **API References**: Autogenerated by Sphinx from class and method docstrings; these are not tracked in git [doc/source/development/documentation.rst:12-12]().
- **Deployment**: Merges into `main` trigger `deploy_doc.yml`, which publishes the generated HTML into the `documentation` branch [doc/source/development/documentation.rst:48-49]().

For instructions on building and viewing docs locally, see [Development Environment Setup](#8.1).

Sources: [doc/source/development/documentation.rst:1-54](), [/.github/workflows/deploy_doc.yml:1-52]()

## Testing Standards

yfinance uses the built-in Python `unittest` module for all validation [CONTRIBUTING.md:54-54]().

- **Discovery**: Run the full suite using `python -m unittest discover -s tests` [CONTRIBUTING.md:56-56]().
- **Local Execution**: Contributors should run tests locally, such as `python -m unittest tests.test_prices`, before submission [doc/source/development/testing.rst:10-10]().

For a detailed list of test files and how to run specific test suites, see [Development Environment Setup](#8.1).

Sources: [CONTRIBUTING.md:52-58](), [doc/source/development/testing.rst:1-35]()

---

