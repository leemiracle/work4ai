<!-- source: DeepWiki mcp.deepwiki.com · repo giacomoferretti/paranoid-deobfuscator · page 5 Project Infrastructure · fetched 2026-11-16 -->

# Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page provides a high-level overview of the project infrastructure supporting `paranoid-deobfuscator`, encompassing packaging configuration, dependency management, linting rules, automated testing pipelines, and repository governance assets. The project relies on modern Python packaging standards via Poetry, static analysis through Ruff, and automated validation via GitHub Actions.

For detailed documentation on specific infrastructural sub-topics, consult the child pages linked below:
- Build, Packaging & Tooling: See [Build, Packaging & Tooling](#5.1)
- Testing & CI: See [Testing & CI](#5.2)
- Repository Governance: See [Repository Governance](#5.3)

---

## 5.1 Build, Packaging & Tooling

The project packaging and environment management are defined in `pyproject.toml` [pyproject.toml:1-53](). Poetry is used to manage dependencies, specifying a minimum Python version of `^3.10` [pyproject.toml:22](), core runtime requirements such as `click` and `numpy` [pyproject.toml:23-24](), and distinct dependency groups for testing (`pytest`, `pytest-cov`) [pyproject.toml:26-29]() and development (`ruff`) [pyproject.toml:30-32](). 

Console script entrypoints are configured to expose the main CLI interface, mapping the `paranoid-deobfuscator` command directly to `paranoid_deobfuscator.__main__:cli` [pyproject.toml:33-35](). Code formatting and lint rule selections (including pycodestyle errors/warnings, pyflakes, and isort) are governed by the `[tool.ruff]` and `[tool.ruff.lint]` blocks [pyproject.toml:36-46]().

```mermaid
graph TD
    A["pyproject.toml"] --> B["PoetryDependencies"]
    A --> C["RuffLinting"]
    A --> D["PytestConfig"]
    A --> E["ConsoleScriptEntrypoint"]
    
    B --> B1["click: ^8.1.7"]
    B --> B2["numpy: ^2.1.3"]
    
    C --> C1["tool.ruff.lint"]
    
    D --> D1["tool.pytest.ini_options"]
    
    E --> E1["paranoid-deobfuscator = paranoid_deobfuscator.__main__:cli"]

    subpair1["Sources: pyproject.toml:21-35, pyproject.toml:36-50"]
```
*Figure 5.1: High-level mapping of configuration targets defined within pyproject.toml.*

Sources: `pyproject.toml:1-54`

For full details, see [Build, Packaging & Tooling](#5.1).

---

## 5.2 Testing & CI

Automated testing and quality assurance are anchored by `pytest` and configured directly within `pyproject.toml` [pyproject.toml:48-50](). Test runs automatically measure code coverage via `pytest-cov`, targeting the `paranoid_deobfuscator` package and generating HTML coverage reports [pyproject.toml:49]().

Continuous Integration workflows handle execution of the test suite across multiple target environments, validate code style compliance via Ruff, and ensure regression safety against known obfuscation samples (such as issue regression tests).

```mermaid
graph TD
    A["GitHubActionsWorkflow"] --> B["RuffLintCheck"]
    A --> C["PytestExecution"]
    
    C --> D["CoverageMeasurement"]
    D --> E["HTMLReportGeneration"]

    subpair2["Sources: pyproject.toml:48-50"]
```
*Figure 5.2: CI verification and execution pipeline structure.*

Sources: `pyproject.toml:48-50`

For full details, see [Testing & CI](#5.2).

---

## 5.3 Repository Governance

Repository governance files establish community standards, ownership boundaries, and contribution workflows. The project includes funding profiles to support maintenance [.github/FUNDING.yml:1-3](), specifying platform integrations for financial contributions such as PayPal, Ko-fi, and Liberapay [.github/FUNDING.yml:1-3]().

Additionally, repository templates, licensing documentation (Apache-2.0) [pyproject.toml:7](), maintainer mapping (`CODEOWNERS`), and automated stale-issue management work together to sustain open-source health.

```mermaid
graph TD
    A["RepositoryGovernance"] --> B["FUNDING.yml"]
    A --> C["LicenseApache2"]
    A --> D["IssueTemplatesAndStaleBot"]
    
    B --> B1["paypal.me/hexile0"]
    B --> B2["ko_fi: giacomoferretti"]
    B --> B3["liberapay: giacomoferretti"]

    subpair3["Sources: pyproject.toml:7, .github/FUNDING.yml:1-3"]
```
*Figure 5.3: Overview of repository governance assets and funding channels.*

Sources: `.github/FUNDING.yml:1-3`, `pyproject.toml:7`

For full details, see [Repository Governance](#5.3).

---

