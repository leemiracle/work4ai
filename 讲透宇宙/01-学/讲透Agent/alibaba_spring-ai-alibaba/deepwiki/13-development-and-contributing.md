<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/spring-ai-alibaba · page 13 Development and Contributing · fetched 2026-11-13 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-test.yml](.github/workflows/build-and-test.yml)
- [.github/workflows/license-check.yml](.github/workflows/license-check.yml)
- [.github/workflows/linter.yml](.github/workflows/linter.yml)
- [COMMITTERS.md](COMMITTERS.md)
- [CONTRIBUTING-zh.md](CONTRIBUTING-zh.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [PMC_MEMBERS.md](PMC_MEMBERS.md)
- [docs/imgs/governance.png](docs/imgs/governance.png)
- [docs/imgs/graphworkflow.png](docs/imgs/graphworkflow.png)
- [docs/imgs/saa-architecture.png](docs/imgs/saa-architecture.png)
- [docs/imgs/spring-ai-alibaba-ecosystem.png](docs/imgs/spring-ai-alibaba-ecosystem.png)
- [docs/imgs/wechat-account.jpg](docs/imgs/wechat-account.jpg)
- [tools/linter/markdownlint/markdown_lint_config.yaml](tools/linter/markdownlint/markdown_lint_config.yaml)
- [tools/make/common.mk](tools/make/common.mk)
- [tools/make/java.mk](tools/make/java.mk)
- [tools/make/linter.mk](tools/make/linter.mk)
- [tools/make/tools.mk](tools/make/tools.mk)
- [tools/scripts/new-line-check.py](tools/scripts/new-line-check.py)

</details>



This document provides a comprehensive guide to the development workflow, contribution process, and project governance for Spring AI Alibaba. It covers how to set up a local development environment, ensure code quality through automated checks, navigate the CI/CD pipeline, and understand the contribution process from forking the repository to having your pull request merged.

## Purpose and Scope

This page serves as the entry point for developers who want to contribute to the Spring AI Alibaba project. It documents:

- Local development setup and build processes.
- Code quality standards and automated checks (formatting, linting, style).
- The CI/CD pipeline implemented through GitHub Actions.
- The fork-branch-PR contribution workflow.
- Project governance structure (PMC, Committers).
- Licensing requirements and legal considerations.

Detailed information for each topic area is provided in the sub-pages listed in the table of contents.

## Development Workflow Overview

The development workflow follows a standard open-source fork-and-pull-request model with automated quality gates enforced through GitHub Actions.

Title: Developer to Repository Workflow
```mermaid
graph TB
    subgraph "Developer_Environment"
        "Fork"["Fork Repository<br/>alibaba/spring-ai-alibaba"]
        "Clone"["git clone<br/>your-username/spring-ai-alibaba"]
        "LocalBuild"["./mvnw clean package<br/>[CONTRIBUTING.md:52-53]()"]
        "MakeTools"["make tools<br/>[tools/make/tools.mk:25]()"]
        "MakeChecks"["make format-check<br/>make checkstyle-check<br/>make lint<br/>make test"]
    end
    
    subgraph "Code_Quality_Checks"
        "SpringFormat"["spring-javaformat:validate<br/>[tools/make/java.mk:33-36]()"]
        "Checkstyle"["checkstyle:check<br/>[tools/make/java.mk:43-46]()"]
        "Spotless"["spotless:apply<br/>[tools/make/java.mk:38-41]()"]
        "Linters"["yamllint, codespell<br/>markdownlint, newline-check<br/>[tools/make/linter.mk:17-80]()"]
    end
    
    subgraph "CI_CD_Pipeline"
        "BuildWorkflow"[".github/workflows/build-and-test.yml"]
        "FormatJob"["format job<br/>(make format-check)"]
        "StyleJob"["check-style job<br/>(make checkstyle-check)"]
        "TestJob"["test job<br/>(make test)"]
        "BuildJob"["build job<br/>(make build)"]
    end
    
    subgraph "Contribution_Process"
        "CreateBranch"["Create feature branch"]
        "CommitCode"["git commit -m 'type(module): message'<br/>[CONTRIBUTING.md:74-78]()"]
        "RebaseMain"["git rebase upstream/main<br/>[CONTRIBUTING.md:38-44]()"]
        "SubmitPR"["Submit Pull Request"]
    end
    
    "Fork" --> "Clone"
    "Clone" --> "MakeTools"
    "MakeTools" --> "LocalBuild"
    "LocalBuild" --> "MakeChecks"
    
    "MakeChecks" --> "SpringFormat"
    "MakeChecks" --> "Checkstyle"
    "MakeChecks" --> "Spotless"
    "MakeChecks" --> "Linters"
    
    "SpringFormat" --> "CreateBranch"
    "Checkstyle" --> "CreateBranch"
    "Spotless" --> "CreateBranch"
    "Linters" --> "CreateBranch"
    
    "CreateBranch" --> "CommitCode"
    "CommitCode" --> "RebaseMain"
    "RebaseMain" --> "SubmitPR"
    
    "SubmitPR" --> "BuildWorkflow"
    "BuildWorkflow" --> "FormatJob"
    "FormatJob" --> "StyleJob"
    "StyleJob" --> "TestJob"
    "TestJob" --> "BuildJob"
```

Sources: [CONTRIBUTING.md:1-90](), [.github/workflows/build-and-test.yml:1-67](), [tools/make/java.mk:15-47](), [tools/make/linter.mk:15-80]()

## Make Command Reference

The project provides a comprehensive `Makefile` with targets for development tasks. The `make` system is organized into modules in `tools/make/`.

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `make help` | Display all available targets with descriptions | [tools/make/common.mk:30-34]() |
| `make tools` | Install CI/CD tools (markdownlint, license-eye, codespell, yamllint, gitleaks) | [tools/make/tools.mk:25-81]() |
| `make test` | Run the full test suite via `./mvnw test` | [tools/make/java.mk:17-20]() |
| `make build` | Build project without tests (`-DskipTests=true`) | [tools/make/java.mk:23-26]() |
| `make format-fix` | Auto-format code with `spring-javaformat:apply` | [tools/make/java.mk:28-31]() |
| `make format-check` | Validate code formatting with `spring-javaformat:validate` | [tools/make/java.mk:33-36]() |
| `make spotless-apply` | Remove unused imports and apply Spotless rules | [tools/make/java.mk:38-41]() |
| `make checkstyle-check` | Run Checkstyle validation | [tools/make/java.mk:43-46]() |
| `make lint` | Run all linters (yamllint, codespell, newline-check) | [tools/make/linter.mk:17-21]() |
| `make codespell` | Check for spelling errors using `.codespell.ignorewords` | [tools/make/linter.mk:23-28]() |
| `make yaml-lint` | Validate YAML file formatting | [tools/make/linter.mk:30-34]() |
| `make licenses-check` | Verify Apache 2.0 license headers using `license-eye` | [tools/make/linter.mk:48-52]() |
| `make newline-check` | Verify files end with newline using `new-line-check.py` | [tools/make/linter.mk:66-69]() |

Sources: [tools/make/java.mk:15-47](), [tools/make/linter.mk:15-80](), [tools/make/tools.mk:15-81](), [tools/make/common.mk:15-35]()

## CI/CD Pipeline Architecture

The project uses GitHub Actions to enforce code quality standards on all pull requests and commits to the `main` branch.

Title: GitHub Actions Workflow Dependency
```mermaid
graph TD
    subgraph "Workflows"
        "BT"[".github/workflows/build-and-test.yml"]
        "LT"[".github/workflows/linter.yml"]
        "LC"[".github/workflows/license-check.yml"]
    end

    subgraph "build-and-test_Jobs"
        "FormatJob"["format<br/>(make format-check)"]
        "StyleJob"["check-style<br/>(make checkstyle-check)"]
        "TestJob"["test<br/>(make test)"]
        "BuildJob"["build<br/>(make build)"]
    end

    "BT" --> "FormatJob"
    "BT" --> "StyleJob"
    "FormatJob" --> "TestJob"
    "StyleJob" --> "TestJob"
    "TestJob" --> "BuildJob"

    "LT" --> "LinterJob"["linter<br/>(make lint)"]
    "LC" --> "LicenseJob"["license-check<br/>(make licenses-check)"]
```

### Workflow Details

*   **build-and-test.yml** ([.github/workflows/build-and-test.yml:16-67]()):
    *   Triggered on push/PR to `main`.
    *   Enforces `ENABLE_TEST_CI: true` ([.github/workflows/build-and-test.yml:29]()).
    *   Sequential execution: `format` and `check-style` must pass before `test`, which must pass before `build`.
*   **linter.yml** ([.github/workflows/linter.yml:16-35]()):
    *   Executes `make lint`.
    *   Note: Markdown linting is currently disabled due to high error counts ([tools/make/linter.mk:19]()).
*   **license-check.yml** ([.github/workflows/license-check.yml:16-33]()):
    *   Validates Apache 2.0 license headers using `license-eye`.

Sources: [.github/workflows/build-and-test.yml:1-67](), [.github/workflows/linter.yml:1-35](), [.github/workflows/license-check.yml:1-33]()

## Code Quality Standards

The project enforces high code quality through several automated mechanisms:

*   **Spring Java Format**: Ensures code follows Spring conventions via `spring-javaformat:validate` ([tools/make/java.mk:33-36]()).
*   **Checkstyle**: Custom rules are validated, outputting to `checkstyle-report.xml` ([tools/make/java.mk:43-46]()).
*   **Spotless**: Specifically used to remove unused imports via `spotless:apply` ([CONTRIBUTING.md:68]()).
*   **Newline Check**: A Python script `tools/scripts/new-line-check.py` ensures all source files end with a blank line. It ignores binary and static assets like `.png`, `.jar`, and `.zip` ([tools/scripts/new-line-check.py:36-44]()).

For details, see [Code Quality Standards](#13.2).

## Contributing Guidelines

The contribution process is centered around a fork-and-pull model:

1.  **Fork and Clone**: Fork the repository and set up local git information ([CONTRIBUTING.md:25-35]()).
2.  **Rebase**: Regularly merge the latest code from `upstream/main` to avoid conflicts ([CONTRIBUTING.md:38-44]()).
3.  **PR Title Format**: PR titles and commit messages must follow the pattern `type(module): message`.
    *   Example: `feat(docs): update contribute-zh` ([CONTRIBUTING.md:80]()).
4.  **Local Validation**: Always run `mvn clean package` and `make` commands locally before submitting ([CONTRIBUTING.md:52-60]()).

For details, see [Contributing Guidelines](#13.4).

## Project Governance

The project is governed by a **Project Management Committee (PMC)** and **Committers**.

*   **PMC Members**: Responsible for technical direction, community management, and release approvals ([GOVERNANCE.md:13-15](), [PMC_MEMBERS.md:1-14]()).
*   **Committers**: Responsible for code maintenance, PR reviews, and updating the codebase ([GOVERNANCE.md:43-45](), [COMMITTERS.md:1-12]()).
*   **Promotions**: New committers and PMC members require at least 3 PMC approvals via a voting process ([GOVERNANCE.md:49-57]()).
*   **Emeritus Status**: Inactive members are transitioned to emeritus status after specified periods of inactivity (1 year for PMC, 6 months for Committers) ([GOVERNANCE.md:47-59]()).

For details, see [Project Governance](#13.5).

## License and Legal

*   **Primary License**: Apache License 2.0 ([.github/workflows/build-and-test.yml:4-14]()).
*   **Submodule Licenses**: Some modules contain code under different licenses, such as `spring-ai-alibaba-graph-core` (MIT code from langgraph4j) or `community/openmanus` (Apache 2.0 code from ali-langengine).
*   **License Headers**: All source files must contain the standard Apache 2.0 copyright notice, verified by `license-eye` ([tools/make/linter.mk:48-52]()).

For details, see [License and Legal](#13.6).

---

### Sub-Pages
- [Building and Testing Locally](#13.1)
- [Code Quality Standards](#13.2)
- [CI/CD Pipeline](#13.3)
- [Contributing Guidelines](#13.4)
- [Project Governance](#13.5)
- [License and Legal](#13.6)

---

