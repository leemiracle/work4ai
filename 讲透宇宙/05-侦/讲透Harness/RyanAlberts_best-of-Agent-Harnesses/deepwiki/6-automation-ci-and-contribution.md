<!-- source: DeepWiki mcp.deepwiki.com · repo RyanAlberts/best-of-Agent-Harnesses · page 6 Automation, CI, and Contribution · fetched 2026-11-13 -->

# Automation, CI, and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)

</details>



This section provides a high-level overview of the automation, continuous integration (CI), and contribution workflows within the `best-of-Agent-Harnesses` repository. It covers the GitHub Actions used for various automated tasks, the comprehensive test suite that ensures data integrity and functionality, and the guidelines for contributing to the project.

The repository leverages GitHub Actions to automate tasks such as running tests, generating artifacts, building the static site, and publishing the MCP server. This ensures that changes are validated and that the various components of the project remain consistent and up-to-date. The test suite is critical for maintaining the quality and reliability of the catalog data and the generated outputs. Finally, clear contribution guidelines facilitate community involvement and maintain code quality.

## GitHub Actions Workflows

The `best-of-Agent-Harnesses` repository utilizes several GitHub Actions workflows to automate various aspects of its operation, from continuous integration to scheduled data updates and site deployment. These workflows are defined in the `.github/workflows/` directory and are triggered by specific events such as pushes to `main`, pull requests, or scheduled intervals. They orchestrate the execution of scripts that generate data, build the static site, run tests, and publish the MCP server.

For details on the specific workflows, their triggers, jobs, and the artifacts they regenerate, see [GitHub Actions Workflows](#6.1).

Title: GitHub Actions Workflow Overview
```mermaid
graph TD
    A[Push to main / Pull Request] --> B{ci.yml};
    B -- "Runs pytest suite" --> C[Test Results];
    D[Scheduled Weekly] --> E{weekly-rescore.yml};
    E -- "Updates project scores" --> F[Updated Data];
    G[Push to main] --> H{pages.yml};
    H -- "Builds & Deploys Static Site" --> I[GitHub Pages Site];
    J[Manual Trigger / Push to main] --> K{update/setup-best-of-list.yml};
    K -- "Updates best-of list" --> L[Updated List];
    M[Release / Tag Push] --> N{publish-mcp.yml};
    N -- "Publishes MCP Server" --> O[PyPI / MCP Registry];
```
Sources: [.github/workflows/ci.yml:1-10]()

## Test Suite

The repository includes a comprehensive test suite located in the `tests/` directory. This suite is crucial for maintaining the integrity and correctness of the catalog data, the generation pipeline, and the various outputs. Tests cover aspects such as attribute validation, correct rendering of graveyard projects, radar functionality, queue management, data integrity, the MCP server's functionality and version pinning, and the successful build of the static site. The `ci.yml` GitHub Actions workflow automatically runs these tests on every push to `main` and on every pull request [ci.yml:6-10](), ensuring that any regressions or data inconsistencies are caught early.

For a detailed breakdown of the `tests/` layout and what each test guards, see [Test Suite](#6.2).

Title: Test Suite Execution Flow
```mermaid
graph TD
    A[Code Change / PR] --> B{ci.yml};
    B -- "Trigger" --> C[pytest job];
    C -- "Setup Python 3.12" --> D[Install pytest, markdown];
    D -- "Run: python -m pytest tests/ -q" --> E[Execute Tests];
    E -- "Tests Pass" --> F[Green Check];
    E -- "Tests Fail" --> G[Red X];
```
Sources: [.github/workflows/ci.yml:1-23]()

## Contributing and Repo Conventions

Contributions to the `best-of-Agent-Harnesses` project are welcome and encouraged. To ensure a consistent and high-quality codebase, several conventions and guidelines are in place. These include a `CONTRIBUTING.md` file that outlines the contribution process, issue and pull request templates to standardize submissions, and specific rules for AI agent interactions documented in `CLAUDE.md`. The repository also enforces a commit identity policy and uses `CITATION.cff` for proper attribution. A `template/` directory provides scaffolds for new projects, ensuring consistency in data structure.

For detailed information on how to contribute, repository conventions, and specific guidelines, see [Contributing and Repo Conventions](#6.3).

---

