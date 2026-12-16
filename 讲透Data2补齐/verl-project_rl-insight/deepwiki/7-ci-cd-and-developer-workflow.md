<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/rl-insight · page 7 CI/CD and Developer Workflow · fetched 2026-11-22 -->

# CI/CD and Developer Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check_pr_title.yml](.github/workflows/check_pr_title.yml)
- [.github/workflows/monitor_unit_test.yml](.github/workflows/monitor_unit_test.yml)
- [.github/workflows/pre_commit.yml](.github/workflows/pre_commit.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides an overview of the automation, quality assurance, and contribution processes governing the RL-Insight codebase. The project utilizes GitHub Actions for continuous integration, pre-commit hooks for local linting, and a structured Pull Request (PR) workflow to ensure consistency across the performance analysis pipeline and online monitoring stack [CONTRIBUTING.md:1-4]().

For detailed information on workflow triggers, concurrency groups, and job steps, see [GitHub Actions Workflows](#7.1). For details on setting up your local environment, contribution guidelines, PR templates, and taxonomy enforcement, see [Contribution Guidelines](#7.2).

Sources: [CONTRIBUTING.md:1-4]()

## System Overview: CI/CD Pipeline

The RL-Insight developer workflow is designed to catch errors early through a layered approach: local hooks, PR metadata validation, and automated integration testing.

### Workflow Integration Diagram
The following diagram illustrates how a developer's contribution moves from local development to the main branch, highlighting the specific scripts and tools involved at each stage, bridging natural language space to code entity space.

```mermaid
graph TD
    subgraph "LocalEnvironment"["Local Environment"]
        Dev["Developer"] -- "git commit" --> PreCommit["pre-commit hooks"]
        PreCommit --> Ruff["ruff / ruff-format"]
        PreCommit --> Mypy["mypy"]
        PreCommit --> CheckLicense["check_license.py"]
        PreCommit --> CompileAll["python -m compileall"]
    end

    Dev -- "git push & open PR" --> GHActions["GitHub Actions"]

    subgraph "GitHubActionsCI"["GitHub Actions CI"]
        GHActions --> TitleCheck["check_pr_title.yml"]
        TitleCheck --> TitleScript["tests/special_sanity/check_pr_title.py"]

        GHActions --> LintCheck["pre_commit.yml"]
        LintCheck --> PreCommitAction["pre-commit/action"]

        GHActions --> UnitTest["monitor_unit_test.yml"]
        UnitTest --> PytestUnit["pytest tests/monitor/ut"]

        GHActions --> E2ECheck["monitor_smoke_test.yml"]
        E2ECheck --> PytestE2E["pytest tests/monitor/special_e2e"]

        GHActions --> DocCheck["check_doc_url.yml"]
        DocCheck --> PytestDoc["pytest tests/doc/test_docs_urls.py"]

        GHActions --> DockerBuild["docker.yml"]
    end

    TitleScript -- "Success" --> Review["Maintainer Review"]
    PytestUnit -- "Success" --> Review
    PytestE2E -- "Success" --> Review
    PytestDoc -- "Success" --> Review
    DockerBuild -- "Success" --> Review
    Review -- "Merge" --> Main["main branch"]
```
Sources: [.github/workflows/check_pr_title.yml:30-57](), [.github/workflows/pre_commit.yml:21-41](), [.github/workflows/monitor_unit_test.yml:33-53](), [CONTRIBUTING.md:27-56]()

## GitHub Actions Workflows

The project maintains several automated workflows under `.github/workflows/` to validate contributions across different environments and Python versions [.github/workflows/check_pr_title.yml:30-57](), [.github/workflows/pre_commit.yml:21-41](), [.github/workflows/monitor_unit_test.yml:33-53](). These include PR metadata validation (`check_pr_title.yml`), static analysis (`pre_commit.yml`), unit tests (`monitor_unit_test.yml`), end-to-end integration tests, Docker image builds (`docker.yml`), and documentation checks.

For comprehensive details on workflow triggers, concurrency groups, and job steps, see [GitHub Actions Workflows](#7.1).

Sources: [.github/workflows/check_pr_title.yml:30-57](), [.github/workflows/pre_commit.yml:21-41](), [.github/workflows/monitor_unit_test.yml:33-53]()

## Contribution Process and Pre-Commit Configuration

Contributors follow a standardized process to maintain high standards for performance observability tools, spanning both the offline Recipe pipeline and online monitoring stack [CONTRIBUTING.md:1-4]().

### PR Metadata and Taxonomy
The project enforces a strict taxonomy for PR titles and descriptions using automated scripts located under `tests/special_sanity/` (such as `tests/special_sanity/check_pr_title.py` and `tests/special_sanity/check_pr_description.py`) invoked via `.github/workflows/check_pr_title.yml:48-57` to categorize changes across components.

```mermaid
graph TD
    subgraph "InputData"["Input Data Space"]
        PRTitle["Environment PR_TITLE"]
        GHPath["Environment GITHUB_EVENT_PATH"]
    end

    subgraph "ValidationLogic"["Code Entity Space"]
        Script["tests/special_sanity/check_pr_title.py"]
        ExtractPrefix["extract_prefix()"]
        MatchModules["match_modules()"]
        MatchTypes["match_types()"]
    end

    PRTitle --> Script
    GHPath --> Script
    Script --> ExtractPrefix
    ExtractPrefix --> MatchModules
    MatchModules --> MatchTypes
```
Sources: [.github/workflows/check_pr_title.yml:48-57](), [CONTRIBUTING.md:85-92]()

### Local Development Environment and Pre-Commit Hooks
Before submitting code, developers install the project in editable mode and initialize pre-commit hooks to execute static analysis via `.pre-commit-config.yaml` [CONTRIBUTING.md:29-56]().

*   **Base/Monitor installation**: `pip install -e ".[test]"` [CONTRIBUTING.md:33-34]()
*   **Recipe development installation**: `pip install -e ".[recipe,test]"` [CONTRIBUTING.md:38-39]()
*   **Pre-commit installation**: `pre-commit install` followed by `pre-commit run --all-files` [CONTRIBUTING.md:47-52]()

For complete details on contribution guidelines, issue templates, LICENSE conventions, and pre-commit hooks (`ruff`, `ruff-format`, `mypy`, `check-license`, and `compileall`), see [Contribution Guidelines](#7.2).

Sources: [CONTRIBUTING.md:27-56]()

## Documentation and Infrastructure

The project's documentation is maintained as Markdown files under `docs/` and verified through automated link and URL checks [CONTRIBUTING.md:75-84](). Documentation health is continuously validated on every push and pull request.

For details on documentation build pipelines and content structure, see [Documentation Infrastructure](#8).

Sources: [CONTRIBUTING.md:75-84]()

---

