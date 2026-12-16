<!-- source: DeepWiki mcp.deepwiki.com · repo xuanyustudio/LocalMiniDrama · page 8 Contributing and Community · fetched 2026-11-12 -->

# Contributing and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/bug_report.md
- .github/PULL_REQUEST_TEMPLATE.md
- AGENTS.md
- CODE_OF_CONDUCT.md
- CONTRIBUTING.md
- LICENSE
- SECURITY.md

</details>



The **LocalMiniDrama** community is built around an open-source, AI-powered local short drama creation tool. This page outlines the standards for participation, the structured workflow for contributing code or reporting issues, and the safety policies governing the project. As a three-tier application (Electron, Node.js, and Vue 3), the project relies on a standardized contribution process to maintain its unified repository structure.

For technical details on the local development environment and test suites, see [Development Workflow and Testing](#8.1).

## Community Standards and Conduct

The project adheres to a strict code of conduct to ensure a welcoming environment for all participants.

*   **Pledge**: The community commits to a harassment-free experience regardless of age, disability, ethnicity, gender identity, or experience level [CODE_OF_CONDUCT.md:3-8]().
*   **Standards**: Positive behaviors include using inclusive language and gracefully accepting constructive criticism [CODE_OF_CONDUCT.md:11-20](). Unacceptable behaviors, such as trolling or personal attacks, are subject to enforcement by project maintainers [CODE_OF_CONDUCT.md:21-34]().
*   **Reporting**: Violations should be reported privately via the contact information provided in the project README [CODE_OF_CONDUCT.md:38-42]().

**Sources:** [CODE_OF_CONDUCT.md:1-49]()

## Reporting Issues and Feedback

Feedback is managed through GitHub Issues using specific templates to ensure all necessary technical context is captured.

### Bug Reports
Users reporting bugs are encouraged to provide:
*   Clear reproduction steps [ .github/ISSUE_TEMPLATE/bug_report.md:13-16]().
*   Environment details (Software version, OS, and whether running via EXE or dev mode) [ .github/ISSUE_TEMPLATE/bug_report.md:30-37]().
*   Error logs, which can be copied directly from the application interface [ .github/ISSUE_TEMPLATE/bug_report.md:38-42]().

### Feature Requests
Feature suggestions should describe the specific use case to help maintainers evaluate priority [CONTRIBUTING.md:36-41]().

**Sources:** [CONTRIBUTING.md:28-41](), [.github/ISSUE_TEMPLATE/bug_report.md:1-47]()

## Contribution Workflow

The project follows a standard Fork-and-Pull Request (PR) model. Because the codebase uses a single repository for three sub-projects (`desktop/`, `backend-node/`, and `frontweb/`), specific conventions apply.

### Development Process
1.  **Fork and Branch**: Create a feature or bugfix branch from `main` [CONTRIBUTING.md:49-56]().
2.  **Implementation**: Follow the established code style (Vanilla JavaScript, Vue 3 Composition API) [CONTRIBUTING.md:118-124]().
3.  **Testing**: Verify changes in both dev mode and, if possible, as a packaged EXE [ .github/PULL_REQUEST_TEMPLATE.md:24-31]().
4.  **Submission**: Open a PR using the provided template, linking any related issues [ .github/PULL_REQUEST_TEMPLATE.md:1-23]().

### Commit Convention
The project follows [Conventional Commits](https://www.conventionalcommits.org/):
| Type | Description |
| :--- | :--- |
| `feat` | New features (e.g., batch storyboard generation) |
| `fix` | Bug fixes (e.g., ZIP export issues) |
| `docs` | Documentation updates |
| `refactor` | Code changes that neither fix a bug nor add a feature |
| `chore` | Build process or auxiliary tool changes |

**Sources:** [CONTRIBUTING.md:44-73](), [CONTRIBUTING.md:128-156](), [.github/PULL_REQUEST_TEMPLATE.md:1-43]()

## Security Policy

LocalMiniDrama is a **local-first** application. User data and AI API keys are stored locally and are not transmitted to third-party servers except for the direct AI provider requests [SECURITY.md:35-41]().

*   **Vulnerability Reporting**: Do **not** report security vulnerabilities via public issues. Use the GitHub Security Advisory tool or private contact methods [SECURITY.md:15-24]().
*   **Supported Versions**: Security fixes are provided only for the latest release [SECURITY.md:8-12]().

**Sources:** [SECURITY.md:1-42]()

## Code Entity Mapping

The following diagrams illustrate how community-facing contribution guidelines relate to the underlying codebase structure and development scripts.

### Contribution Pipeline to Code Structure
This diagram maps the contribution types to the specific directories they impact within the three-tier architecture.

```mermaid
graph TD
    subgraph "Natural Language Space (Contribution)"
        A["Feature Request / Bug Fix"]
        B["UI/UX Improvement"]
        C["System Packaging"]
    end

    subgraph "Code Entity Space"
        A --> D["backend-node/"]
        B --> E["frontweb/"]
        C --> F["desktop/"]
        
        D --> D1["backend-node/routes/"]
        D --> D2["backend-node/services/"]
        E --> E1["frontweb/src/components/"]
        E --> E2["frontweb/src/views/"]
        F --> F1["desktop/main.js"]
    end

    subgraph "Automation & Config"
        G["run_dev.bat"]
        H["config.yaml"]
    end

    D -.-> G
    E -.-> G
    D2 -.-> H
```
**Sources:** [AGENTS.md:7-17](), [CONTRIBUTING.md:80-111](), [CONTRIBUTING.md:118-125]()

### Development Lifecycle Mapping
This diagram shows how the contribution guidelines for testing and setup map to the actual scripts and test runners.

```mermaid
graph LR
    subgraph "Contribution Guideline"
        STEP1["Environment Setup"]
        STEP2["Run Dev Mode"]
        STEP3["Execute Tests"]
    end

    subgraph "Code Entity (Scripts & Files)"
        STEP1 --> S1["npm install"]
        STEP2 --> S2["run_dev.bat"]
        STEP3 --> S3["node --test test/*.test.js"]
    end

    subgraph "Target Entities"
        S2 --> T1["backend-node/ (Port 5679)"]
        S2 --> T2["frontweb/ (Port 3013)"]
        S3 --> T3["backend-node/test/"]
        S3 --> T4["frontweb/test/"]
    end
```
**Sources:** [AGENTS.md:11-26](), [CONTRIBUTING.md:80-103]()

---

## Child Pages
- [Development Workflow and Testing](#8.1) — Detailed guide on setting up the Node.js environment, using the `run_dev` scripts, managing SQLite migrations, and running the built-in test suites.

---

