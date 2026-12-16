<!-- source: DeepWiki mcp.deepwiki.com · repo openbq-org/OpenBB · page 6 Developer Workflow & Infrastructure · fetched 2026-11-19 -->

# Developer Workflow & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [cli/README.md](cli/README.md)
- [images/dmg_volume.icns](images/dmg_volume.icns)
- [images/openbb_dmg_background.png](images/openbb_dmg_background.png)
- [images/openbb_dmg_background@2x.png](images/openbb_dmg_background@2x.png)
- [images/openbb_folder_icon.icns](images/openbb_folder_icon.icns)
- [openbb_platform/CONTRIBUTING.md](openbb_platform/CONTRIBUTING.md)
- [openbb_platform/README.md](openbb_platform/README.md)
- [openbb_platform/core/README.md](openbb_platform/core/README.md)
- [openbb_platform/core/openbb_core/app/deprecation.py](openbb_platform/core/openbb_core/app/deprecation.py)
- [openbb_platform/core/tests/app/test_deprecation.py](openbb_platform/core/tests/app/test_deprecation.py)
- [openbb_platform/extensions/README.md](openbb_platform/extensions/README.md)
- [openbb_platform/obbject_extensions/charting/examples.md](openbb_platform/obbject_extensions/charting/examples.md)

</details>



This section outlines the essential workflows and infrastructure supporting development, testing, extension building, and continuous integration for the OpenBB Platform. It provides a high-level overview of how developers and contributors work with the codebase—from writing new features and extensions to ensuring quality and automating deployment. Detailed technical discussions for each topic are available in the linked child pages.

---

## Contributing to OpenBB Platform

The OpenBB Platform distinguishes between **Developers**, who build new features or extensions, and **Contributors**, who improve the existing platform by submitting pull requests. Developers typically create domain routers, data providers, or OBBject accessor extensions, while Contributors focus on quality assurance, tests, and maintenance.

Extensions are modular packages dynamically discovered at runtime through setuptools entry points under three categories:

- `openbb_core_extension` – routers exposing API commands and Python namespaces.
- `openbb_provider_extension` – providers implementing standardized data models via fetchers.
- `openbb_obbject_extension` – result accessors that add callable attributes or post-processing hooks to command outputs.

For local development, the `dev_install.py` utility installs all tracked packages (core, routers, providers, OBBject extensions and CLI) in editable mode with developer dependencies and optional extras (like router sets). After installation, `openbb-build` regenerates the static `openbb` Python package and reference metadata, ensuring the import surface matches installed extensions.

Pre-commit git hooks enforce consistent code quality by running linters, type checks, spell checkers, and markdown linters before commits finalize. These hooks match the checks performed in the CI pipeline and serve as a first line of defense against regressions.

For full contribution guidelines, architectural rationale, and best practices, see the [CONTRIBUTING.md](openbb_platform/CONTRIBUTING.md#introduction) document.

---

## Testing Strategy

Testing underpins platform stability and robustness. The OpenBB Platform incorporates:

- **Unit tests** to validate individual classes and functions.
- **Integration tests** that cover router command dispatch, provider fetchers, and the REST API layer.
- **Router testers** that simulate command execution flows.
- **Integration test generators** for building full-stack test scenarios programmatically.
- **HTTP cassette recording** in provider fetchers to replay recorded API responses, avoiding live external calls during CI runs.

Test coverage reports identify untested code and help maintain growth confidence. Testing also integrates tightly with Continuous Integration workflows, automatically running tests on each PR or push.

For implementation details, usage, and test categories, see the [Testing Strategy](#6.1) page.

---

## Building New Extensions (Cookiecutter)

Rapid development of new extensions is enabled by `openbb-cookiecutter` templates. These automated project scaffolds generate boilerplate for:

- Provider extensions including credential setup and fetcher class stubs.
- Router extensions defining command groups and namespaces.
- OBBject accessor extensions for result enrichment.

The generated layout conforms to OpenBB packaging and setuptools entry point standards, ensuring immediate compatibility with the runtime’s dynamic extension loader and static package builder. This accelerates development and standardizes contributions.

Step-by-step instructions, generated layouts, and guidelines for publishing extensions are available on the [Building New Extensions (Cookiecutter)](#6.2) page.

---

## Code Quality & Pre-commit

Code quality is maintained through an automated pre-commit infrastructure comprising:

- **Pre-commit hooks** that verify code standards before commits.
- **ruff** for fast Python linting and style enforcement.
- **ty** for static typing checks.
- **codespell** to catch common spelling mistakes.
- **markdownlint** ensuring documentation consistency.
- **Secrets scanning** to prevent accidental credential leaks.
- A **generated-file guard** to prohibit edits on auto-generated code sections.

This ensures that all contributions meet the project's quality bar early and continuously, preventing common pitfalls and enforcing best practices.

Details on setup, configuration, supported checks, and running pre-commit locally are in [Code Quality & Pre-commit](#6.3).

---

## CI/CD & GitHub Automation

The OpenBB Platform uses GitHub Actions to automate its continuous integration and deployment:

- Runs unit and integration test suites across supported Python versions.
- Performs static analysis: linting, type checking, and CodeQL for security scans.
- Builds desktop application artifacts and manages releases.
- Auto-generates release notes via Release Drafter.
- Enforces pull request and issue templates for consistent collaboration.
- Orchestrates complex workflows and environment management using `nox` scripts.

This automation ensures rapid feedback cycles, smooth release processes, and consistent quality across all consumption surfaces including CLI, REST API, and Desktop App.

For workflow definitions, job breakdowns, and troubleshooting, see [CI/CD & GitHub Automation](#6.4).

---

# Relationship Overview: Natural Language to Code Entities

```mermaid
flowchart TB
  subgraph "Natural Language Space"
    N1["Developer Workflow"]
    N2["Testing Strategy"]
    N3["Extension Scaffolding"]
    N4["Code Quality Enforcement"]
    N5["CI/CD Automation"]
  end

  subgraph "Code Entity Space"
    C1["dev_install.py (dev-install workflow)"]
    C2["tests/ (unit & integration) + HTTP cassette fixtures"]
    C3["openbb-cookiecutter templates"]
    C4["pre-commit config + ruff/ty/codespell"]
    C5[".github/workflows/*.yml + noxfile.py"]
  end

  N1 --> C1
  N2 --> C2
  N3 --> C3
  N4 --> C4
  N5 --> C5
```

---

# Core Extension Discovery and Build Lifecycle

```mermaid
flowchart TD
  A["Installed Python Environment"] --> B["Setuptools Entry Points"]
  B --> C["ExtensionLoader in openbb_core/app/extension_loader.py"]
  C --> D["Runtime: Compose API client and FastAPI endpoints"]
  D --> E["openbb-build: Static package generation in openbb_core/build.py"]
  E --> F["Regenerated openbb/package/ + reference.json"]
  F --> G["`openbb` Python package ready for import"]
  G --> H["CLI / REST API server / MCP server consumption"]
```

- Extensions register themselves as `openbb_core_extension`, `openbb_provider_extension`, or `openbb_obbject_extension` via `pyproject.toml` entry points.
- The `ExtensionLoader` enumerates these at runtime to build the complete platform interface.
- The `openbb-build` console tool generates a static, typed Python package and a `reference.json` metadata file for IDE auto-completion and runtime introspection.
- The rebuilt `openbb` package powers the CLI, REST API server, MCP server, and other consumption layers.

---

# Summary

This "Developer Workflow & Infrastructure" page presents the foundational processes and tools empowering OpenBB’s ecosystem:

- Smooth contribution via clear roles, standards, and the `dev_install.py` workflow.
- Rigorous testing with unit, integration, and cassette-based provider tests.
- Rapid extension bootstrapping using cookiecutter templates.
- Enforced code quality through pre-commit and linters.
- Continuous integration and deployment workflows automated on GitHub.

For detailed technical guidance and examples, explore the following child pages:

- [Testing Strategy](#6.1)  
- [Building New Extensions (Cookiecutter)](#6.2)  
- [Code Quality & Pre-commit](#6.3)  
- [CI/CD & GitHub Automation](#6.4)  

Together, these components create a robust and developer-friendly platform framework that supports growth, extension, and reliability.

---

# References

- [openbb_platform/CONTRIBUTING.md:1-126]()
- [openbb_platform/README.md:1-181]()
- [openbb_platform/core/README.md:1-168]()
- [.gitignore:1-65]()

---

