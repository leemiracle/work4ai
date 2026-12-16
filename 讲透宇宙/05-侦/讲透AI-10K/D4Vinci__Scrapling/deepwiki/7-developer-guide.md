<!-- source: DeepWiki mcp.deepwiki.com · repo D4Vinci/Scrapling · page 7 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/01-bug_report.yml](.github/ISSUE_TEMPLATE/01-bug_report.yml)
- [.github/ISSUE_TEMPLATE/02-feature_request.yml](.github/ISSUE_TEMPLATE/02-feature_request.yml)
- [.github/ISSUE_TEMPLATE/03-other.yml](.github/ISSUE_TEMPLATE/03-other.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/code-quality.yml](.github/workflows/code-quality.yml)
- [.github/workflows/release-and-publish.yml](.github/workflows/release-and-publish.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [AI_POLICY.md](AI_POLICY.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [pytest.ini](pytest.ini)
- [tests/requirements.txt](tests/requirements.txt)
- [tox.ini](tox.ini)

</details>



This page provides a high-level map of Scrapling’s development workflow: setting up a local environment, validating changes, and contributing through the project’s review process. It links to child pages for detailed guidance on testing, project configuration, CI/CD, documentation, and governance.

For details, see:
- [Testing](#7.1)
- [Project Configuration and Build](#7.2)
- [CI/CD and Release Process](#7.3)
- [Documentation System](#7.4)
- [Contributing and Project Governance](#7.5)

Sources: [CONTRIBUTING.md:16-29]()

## Testing

The test workflow uses `tox` to run test environments for Python 3.10–3.13. Within each environment, `tox` runs browser-marked tests, then asyncio tests, and then the remaining tests with parallelization; the workflow also installs browser dependencies and caches browser and tox environments. [tox.ini:6-23]() [ .github/workflows/tests.yml:36-60]() [ .github/workflows/tests.yml:73-124]() [ .github/workflows/tests.yml:126-141]()

### Test infrastructure overview

**Diagram: From test configuration to CI execution**

```mermaid
graph TD
    Tox["tox.ini"] --> Browser["pytest browser stage"]
    Tox --> Async["pytest asyncio stage"]
    Tox --> Parallel["pytest parallel stage"]
    Requirements["tests/requirements.txt"] --> Pytest["pytest dependencies"]
    Workflow[".github/workflows/tests.yml"] --> Matrix["Python 3.10 to 3.13"]
    Matrix --> Tox
    Workflow --> BrowserCache["Playwright browser cache"]
    Workflow --> ToxCache[".tox cache"]
```

Sources: [tox.ini:6-23]() [tests/requirements.txt:1-9]() [.github/workflows/tests.yml:36-60]() [.github/workflows/tests.yml:73-124]() [.github/workflows/tests.yml:126-141]()

For details on test configuration, categories, layout, and CI caching, see [Testing](#7.1).

## Project Configuration and Build

Contributor setup is documented in `CONTRIBUTING.md`: it recommends a separate virtual environment, installing the project and test requirements, installing browser dependencies with `scrapling install`, and enabling pre-commit hooks. [CONTRIBUTING.md:69-97]() The code-quality workflow runs checks including Bandit, Ruff, Vermin, Mypy, and Pyright. [.github/workflows/code-quality.yml:56-109]()

**Diagram: Contributor setup and quality-check entities**

```mermaid
graph TD
    Guide["CONTRIBUTING.md"] --> Venv[".venv"]
    Guide --> Install["pip install -e .[all]"]
    Guide --> BrowserSetup["scrapling install"]
    Guide --> Hooks["pre-commit install"]
    Hooks --> PreCommit["pre-commit run --all-files"]
    Workflow[".github/workflows/code-quality.yml"] --> Bandit["bandit"]
    Workflow --> Ruff["ruff check and format"]
    Workflow --> Vermin["vermin"]
    Workflow --> Mypy["mypy"]
    Workflow --> Pyright["pyright"]
```

Sources: [CONTRIBUTING.md:69-97]() [CONTRIBUTING.md:41-44]() [.github/workflows/code-quality.yml:56-109]()

For details on package metadata, dependency extras, build configuration, linting settings, and Docker, see [Project Configuration and Build](#7.2).

## CI/CD and Release Process

GitHub Actions provides separate workflows for tests, code-quality checks, and release publishing. The test and quality workflows target pushes and pull requests involving `main` and `dev`; the release workflow runs when an eligible pull request is merged to `main`, creates a GitHub release, builds distributions, and publishes them to PyPI. [.github/workflows/tests.yml:1-30]() [.github/workflows/code-quality.yml:1-30]() [.github/workflows/release-and-publish.yml:1-19]() [.github/workflows/release-and-publish.yml:48-74]()

**Diagram: Validation and release workflow entities**

```mermaid
graph TD
    PushPR["Push or pull request to main or dev"] --> Tests[".github/workflows/tests.yml"]
    PushPR --> Quality[".github/workflows/code-quality.yml"]
    Tests --> Tox["tox"]
    Quality --> Checks["Bandit Ruff Vermin Mypy Pyright"]
    Merge["Eligible pull request merged to main"] --> Release[".github/workflows/release-and-publish.yml"]
    Release --> GitHubRelease["GitHub release"]
    Release --> Build["python -m build"]
    Build --> PyPI["PyPI publish"]
```

Sources: [.github/workflows/tests.yml:1-30]() [.github/workflows/tests.yml:122-124]() [.github/workflows/code-quality.yml:1-30]() [.github/workflows/code-quality.yml:56-109]() [.github/workflows/release-and-publish.yml:4-19]() [.github/workflows/release-and-publish.yml:48-74]()

For workflow-specific triggers, checks, publishing, and distribution details, see [CI/CD and Release Process](#7.3).

## Documentation System

Documentation build configuration, localization, API reference generation, and hosting are covered in the child page. For those details, see [Documentation System](#7.4).

Sources: [CONTRIBUTING.md:9-14]()

## Contributing and Project Governance

`CONTRIBUTING.md` describes contribution expectations, including basing pull requests on `dev`, adding tests for new features, and following the project’s AI contribution policy. [CONTRIBUTING.md:16-29]() The pull request template asks contributors to categorize their changes and complete a checklist, while issue templates collect bug-report and general-issue details. [.github/PULL_REQUEST_TEMPLATE.md:6-51]() [.github/ISSUE_TEMPLATE/01-bug_report.yml:1-39]() [.github/ISSUE_TEMPLATE/03-other.yml:1-11]()

For details on contribution policies, templates, and other governance materials, see [Contributing and Project Governance](#7.5).

Sources: [CONTRIBUTING.md:16-29]() [.github/PULL_REQUEST_TEMPLATE.md:6-51]() [.github/ISSUE_TEMPLATE/01-bug_report.yml:1-39]() [.github/ISSUE_TEMPLATE/03-other.yml:1-11]()

---

