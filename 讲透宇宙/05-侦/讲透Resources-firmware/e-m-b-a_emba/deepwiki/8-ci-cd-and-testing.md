<!-- source: DeepWiki mcp.deepwiki.com · repo e-m-b-a/emba · page 8 CI/CD and Testing · fetched 2026-11-16 -->

# CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bash_syntax.yml](.github/workflows/bash_syntax.yml)
- [.github/workflows/check_project.yml](.github/workflows/check_project.yml)
- [.github/workflows/codacy.yml](.github/workflows/codacy.yml)
- [.github/workflows/default_install.yml](.github/workflows/default_install.yml)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [.github/workflows/link_checker.yml](.github/workflows/link_checker.yml)
- [.github/workflows/semgrep.yml](.github/workflows/semgrep.yml)
- [.github/workflows/shellcheck.yml](.github/workflows/shellcheck.yml)
- [.github/workflows/shfmt_checker.yml](.github/workflows/shfmt_checker.yml)
- [.github/workflows/trivy.yml](.github/workflows/trivy.yml)
- [.gitignore](.gitignore)
- [.lycheeignore](.lycheeignore)
- [AGENTS.md](AGENTS.md)
- [helpers/bash_syntax_checker.sh](helpers/bash_syntax_checker.sh)
- [tests/fixtures/test_config.cfg](tests/fixtures/test_config.cfg)
- [tests/helpers/defaults_helpers.bats](tests/helpers/defaults_helpers.bats)
- [tests/helpers/dependency_helpers.bats](tests/helpers/dependency_helpers.bats)
- [tests/helpers/helpers_helpers.bats](tests/helpers/helpers_helpers.bats)
- [tests/helpers/html_helpers.bats](tests/helpers/html_helpers.bats)
- [tests/helpers/path_helpers.bats](tests/helpers/path_helpers.bats)
- [tests/helpers/prepare_helpers.bats](tests/helpers/prepare_helpers.bats)
- [tests/helpers/print_helpers.bats](tests/helpers/print_helpers.bats)
- [tests/helpers/sbom_helpers.bats](tests/helpers/sbom_helpers.bats)
- [tests/helpers/status_bar_helpers.bats](tests/helpers/status_bar_helpers.bats)
- [tests/helpers/strict_settings_helpers.bats](tests/helpers/strict_settings_helpers.bats)
- [tests/mocks/mock_firmware.sh](tests/mocks/mock_firmware.sh)
- [tests/modules/module_logging.bats](tests/modules/module_logging.bats)
- [tests/run.sh](tests/run.sh)
- [tests/setup.bash](tests/setup.bash)

</details>



The EMBA project maintains high code quality and security standards through an extensive automated testing and continuous integration infrastructure. This system ensures that the complex Bash-based pipeline remains stable, modules interact correctly, and the codebase adheres to strict security and formatting guidelines.

The testing ecosystem is divided into three primary layers:
1.  **Local Linting**: Tools like `check_project.sh` for developer-side validation.
2.  **Unit Testing**: A `bats`-based framework for verifying helper functions and module logic.
3.  **GitHub Actions**: A comprehensive CI pipeline covering container builds, security scanning, and automated database updates.

### System Integration Overview

The following diagram illustrates how the different testing and CI components interact with the EMBA codebase and external environments.

**EMBA CI/CD Pipeline Flow**

```mermaid
graph TD
    subgraph "Developer Environment"
        DEV["Developer Code"]
        CP["check_project.sh"]
        RUN["tests/run.sh"]
        DEV --> CP
        DEV --> RUN
    end

    subgraph "GitHub Actions CI"
        direction TB
        SC["shellcheck.yml"]
        SF["shfmt_checker.yml"]
        SG["semgrep.yml"]
        BT["bash_syntax.yml"]
        TR["trivy.yml"]
        CD["codacy.yml"]
    end

    subgraph "Build & Integration"
        DI["docker-image.yml"]
        DI_BUILD["docker-compose build"]
        INST["default_install.yml"]
        EMBA_BIN["emba entrypoint"]
    end

    DEV -- "Push/PR" --> SC
    DEV -- "Push/PR" --> SF
    DEV -- "Push/PR" --> SG
    SC --> DI
    SF --> DI
    SG --> DI
    DI --> DI_BUILD
    DI_BUILD --> INST
    INST --> EMBA_BIN
```

**Sources:**
- `check_project.sh`
- `tests/run.sh`
- `.github/workflows/docker-image.yml` [1-49]()
- `.github/workflows/default_install.yml` [1-56]()

---

## Unit Testing with Bats

EMBA uses the **Bash Automated Testing System (bats)** to perform unit tests on its extensive library of helper functions and core logic. The framework is designed to mock firmware environments and verify that functions like path manipulation, version parsing, and SBOM generation behave as expected.

Key components of the unit test suite include:
*   **Test Runner**: `tests/run.sh` discovers and executes all `.bats` files [tests/run.sh:36-45]().
*   **Environment Setup**: `tests/setup.bash` provides `setup_emba_test_env` and `teardown_emba_test_env` to prepare the execution context [tests/helpers/dependency_helpers.bats:17-25]().
*   **Mocking**: `tests/mocks/mock_firmware.sh` contains the `create_mock_firmware` function to generate a safe, temporary filesystem structure for testing [tests/mocks/mock_firmware.sh:15-29]().

For details on writing and running unit tests, see [Unit Testing with Bats](#8.1).

**Sources:**
- `tests/run.sh` [1-52]()
- `tests/setup.bash`
- `tests/mocks/mock_firmware.sh` [1-30]()
- `tests/helpers/dependency_helpers.bats` [1-91]()

---

## GitHub Actions Workflows

EMBA leverages GitHub Actions for a wide array of automated tasks, ranging from code quality enforcement to daily security data updates.

### Code Quality and Linting
The CI pipeline enforces strict coding standards:
*   **ShellCheck**: Validates shell script best practices and identifies common bugs.
*   **shfmt**: Enforces a consistent 2-space indentation and formatting style [AGENTS.md:25-26]().
*   **Semgrep**: Performs Static Analysis Security Testing (SAST) to find potential vulnerabilities in the code [AGENTS.md:21-22]().
*   **Codacy**: Provides an additional layer of security analysis and integrates results into the GitHub Security tab [.github/workflows/codacy.yml:43-52]().

### Container and Security Scanning
*   **Docker Build**: Automatically builds the EMBA container image to ensure the `Dockerfile` and `docker-compose.yml` remain functional [.github/workflows/docker-image.yml:35-46]().
*   **Trivy**: Scans the resulting Docker image for container vulnerabilities every Monday [.github/workflows/trivy.yml:6-17]().

### Automated Updates
EMBA maintains several workflows that keep its internal vulnerability databases current, including updates for **Snyk**, **Metasploit**, **CISA KEV**, and **RouterSploit**.

For details on specific workflows, see [GitHub Actions Workflows](#8.2).

**Sources:**
- `.github/workflows/shfmt_checker.yml`
- `.github/workflows/semgrep.yml` [1-54]()
- `.github/workflows/trivy.yml` [1-57]()
- `.github/workflows/codacy.yml` [1-65]()
- `AGENTS.md` [16-33]()

---

## Developer Tools

To streamline the development process and ensure PRs pass CI, EMBA provides local validation tools.

### check_project.sh
This is the primary linting tool for developers. It runs **ShellCheck** and **Semgrep** across all `.sh` files in the repository. It supports a `--fast` flag for quicker iterations during active development [AGENTS.md:21-23]().

### strict_settings_helpers.sh
EMBA implements a "strict mode" that can be toggled via the `-S` flag. This ensures that modules fail early if they encounter unset variables or unhandled command failures, facilitating more robust testing during development [AGENTS.md:31-33]().

**Sources:**
- `check_project.sh`
- `AGENTS.md` [4-15]()
- `helpers/helpers_emba_strict_settings.sh`

---

## Mapping Testing Entities to Code

The following diagram maps high-level testing concepts to the specific scripts and files that implement them.

**Testing Entity Mapping**

```mermaid
classDiagram
    class UnitTestFramework {
        +tests/run.sh
        +tests/setup.bash
        +tests/mocks/mock_firmware.sh
    }
    class LintingTools {
        +check_project.sh
        +helpers/bash_syntax_checker.sh
        +shfmt
    }
    class GitHubWorkflows {
        +.github/workflows/shellcheck.yml
        +.github/workflows/semgrep.yml
        +.github/workflows/trivy.yml
        +.github/workflows/docker-image.yml
    }
    class CodeConventions {
        +AGENTS.md
        +installer/wickStrictModeFail.sh
    }

    UnitTestFramework --|> CodeConventions : enforces
    LintingTools --|> CodeConventions : enforces
    GitHubWorkflows ..> UnitTestFramework : triggers
    GitHubWorkflows ..> LintingTools : triggers
```

**Sources:**
- `tests/run.sh` [1-52]()
- `check_project.sh`
- `.github/workflows/semgrep.yml` [11-24]()
- `AGENTS.md` [49-57]()

---

