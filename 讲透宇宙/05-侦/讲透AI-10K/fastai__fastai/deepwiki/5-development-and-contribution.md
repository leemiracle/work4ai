<!-- source: DeepWiki mcp.deepwiki.com · repo fastai/fastai · page 5 Development and Contribution · fetched 2026-11-19 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/rsync-tst.yml](.github/workflows/rsync-tst.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [nbs/dev-setup.ipynb](nbs/dev-setup.ipynb)

</details>



This page provides an overview of the development and contribution workflow for the fastai codebase. fastai utilizes a notebook-driven development model powered by nbdev, where code, documentation, and tests are maintained in Jupyter notebooks and synchronized with Python modules [.github/workflows/main.yml:1-63](), [CONTRIBUTING.md:45-54](). 

As a parent page, this document summarizes the core contribution workflows and links to specialized child pages for deep technical details.

## Notebook-First Development and Workflow

fastai development revolves around writing literate code inside Jupyter notebooks located in the `nbs/` directory. Developers implement features, document them with Markdown, and write integrated unit tests within the same notebooks. The `nbdev` toolchain then exports these notebooks into Python modules under the `fastai/` package, synchronizes version numbers, and builds the documentation site [CONTRIBUTING.md:45-54](), [nbs/dev-setup.ipynb:83-117]().

To maintain cleanliness and prevent merge conflicts caused by execution counts and output states, developers install git hooks using `nbdev-install-hooks` [CONTRIBUTING.md:47-48](). Code changes made in notebooks are translated to the library via `nbdev-export`, while library changes can sync back via `nbdev-update` [CONTRIBUTING.md:49-50]().

Title: Notebook-First Development Workflow and Code Entities
```mermaid
flowchart TD
    Notebooks["nbs/dev-setup.ipynb"] -->|"nbdev_export"| PythonModules["fastai/"]
    Notebooks -->|"nbdev_test"| TestRunner["nbdev-test"]
    WorkflowFile[".github/workflows/main.yml"] -->|"triggers"| TestRunner
    DocsWorkflow[".github/workflows/docs.yml"] -->|"deploys"| DocsSite["docs.fast.ai"]
```
Sources: [.github/workflows/main.yml:19-63](), [.github/workflows/docs.yml:1-22](), [CONTRIBUTING.md:45-54](), [nbs/dev-setup.ipynb:1-169]()

For comprehensive details on environment setup, git workflows, coding style rules, and performance guidelines, see [Developer Guides and Style](#5.3).

## CI/CD and Testing

Continuous Integration (CI) for fastai is handled via GitHub Actions, validating pull requests and main branch pushes across multiple Python environments [/.github/workflows/main.yml:1-14](). The test suite executes parallelized notebook tests using `nbdev-test` configured with matrix dimensions across Python versions `3.11`, `3.12`, and `3.13` [.github/workflows/main.yml:25-28, 62](). 

Test data is automatically downloaded and cached using `fastai-test-data-v3` to optimize CI execution speed [.github/workflows/main.yml:46-60](). Documentation deployments are managed via dedicated workflows syncing generated HTML to production servers [.github/workflows/docs.yml:1-22]().

Title: CI Pipeline and Test Infrastructure
```mermaid
flowchart TD
    PR[".github/workflows/main.yml"] -->|"Matrix Py 3.11-3.13"| MatrixJob["test-notebooks"]
    MatrixJob -->|"Cache Check"| CacheSetup[".fastai/data"]
    MatrixJob -->|"Execute"| TestCmd["nbdev-test --n-workers 3"]
    PushTrigger[".github/workflows/docs.yml"] -->|"RSync Deployment"| DocServer["docs.fast.ai"]
```
Sources: [.github/workflows/main.yml:1-63](), [.github/workflows/docs.yml:1-22]()

For deep dives into the CI runner configuration, test utilities, and data caching mechanics, see [CI/CD and Testing](#5.1).

## Configuration and Version Management

Project metadata, package dependencies, development requirements, and build options are centrally managed in configuration settings [pyproject.toml:1-45](). Version numbers are tracked across configuration files and package initializers, while `_modidx` files maintain module-to-documentation mapping links for `nbdev` [pyproject.toml:1-45]().

Releases and package updates follow structured version increments alongside detailed entries in `CHANGELOG.md` [CONTRIBUTING.md:1-64]().

Title: Configuration and Settings Mapping
```mermaid
flowchart TD
    ConfigFile["pyproject.toml"] -->|"reads settings"| BuildTools["nbdev"]
    ConfigFile -->|"defines dependencies"| PipInstall["pip install .[dev]"]
    ConfigFile -->|"generates"| ModIdx["_modidx.py"]
```
Sources: [pyproject.toml:1-45](), [.github/workflows/main.yml:44]()

For complete documentation on configuration structures, `_modidx` generation, versioning policies, and Quarto documentation settings, see [Configuration and Version Management](#5.2).

## Developer Guides and Style

Contributing to fastai requires adherence to specific design patterns, naming conventions, and style guidelines tailored for numerical and interactive programming [CONTRIBUTING.md:1-84](). New contributors are encouraged to start by adding tests, improving documentation, or addressing open issues before proposing broad architectural changes [CONTRIBUTING.md:16-44]().

Development requires setting up a local clone, installing development extras (`.[dev]`), and configuring `gh` command-line tools for pull request management [.github/workflows/main.yml:44](), [nbs/dev-setup.ipynb:55-102]().

Title: Developer Environment Setup Flow
```mermaid
flowchart TD
    RepoClone["git clone fastai"] -->|"pip install -e .[dev]"| EnvReady["Development Environment"]
    EnvReady -->|"nbdev-install-hooks"| GitHooks["Git Clean Hooks"]
    EnvReady -->|"nbs/dev-setup.ipynb"| GitHubCLI["gh pr create"]
```
Sources: [CONTRIBUTING.md:1-84](), [nbs/dev-setup.ipynb:50-120]()

For step-by-step installation instructions, git workflow guides, abbreviations, and coding style policies, see [Developer Guides and Style](#5.3).

---

