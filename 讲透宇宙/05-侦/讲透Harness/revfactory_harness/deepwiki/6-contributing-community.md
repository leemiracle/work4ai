<!-- source: DeepWiki mcp.deepwiki.com · repo revfactory/harness · page 6 Contributing & Community · fetched 2026-11-13 -->

# Contributing & Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page outlines the standards and processes for contributing to the **Harness** project. As a meta-skill factory for Claude Code, Harness relies on a structured contribution model to ensure that generated agent teams and skills remain high-quality, maintainable, and aligned with the latest experimental features of the Claude ecosystem.

The Harness project maintains a strict commitment to transparency through defined Service Level Agreements (SLAs) for issue triage, pull request reviews, and security disclosures [CONTRIBUTING.md:9-21]().

## High-Level Overview

Contributing to Harness involves more than just code; it encompasses architectural patterns, skill templates, and documentation. The project follows a biweekly release cadence, with tags following the `vMAJOR.MINOR.PATCH` format [CONTRIBUTING.md:173-178]().

### Development & Workflow Links
*   **[Development Setup & Local Testing](#6.1)**: Covers prerequisites like Node.js ≥18, Claude Code v2.x, and the `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` flag. It also details how to use `claude plugin link` for local iteration [CONTRIBUTING.md:61-91]().
*   **[PR & Issue Workflow](#6.2)**: Detailed guide on branch naming (e.g., `feat/`, `fix/`), Conventional Commits, and the four GitHub issue templates (Bug, Feature, Question, Discussion) [CONTRIBUTING.md:111-168]().

## Response SLAs

The maintainers commit to the following response targets to ensure a predictable feedback loop for the community [CONTRIBUTING.md:13-19]().

| Surface | Target | Notes |
| :--- | :--- | :--- |
| **PR — 1st response** | < 72h | Business days; includes a label and acknowledgement. |
| **Issue Triage** | < 48h | Labeling as `bug`, `enhancement`, `question`, or `discussion`. |
| **Bug Resolve (P0/P1)** | < 14d | P0 covers data loss, security, or broken installation. |
| **Security Report** | < 7d | Initial acknowledgement; 30-day patch target. |
| **Release Cadence** | Biweekly | Every 2 weeks unless no shippable changes exist. |

Sources: [CONTRIBUTING.md:9-21]()

## Community Entry Points

Harness utilizes GitHub's native features to categorize community interactions. Users are encouraged to select the template that best fits their needs to ensure the correct triage SLA is applied.

### GitHub Issue Templates
The project provides structured forms for different types of feedback:
*   **Bug Report**: Requires Claude Code version, OS, and experimental flag state [.github/ISSUE_TEMPLATE/bug_report.yml:17-37]().
*   **Feature Request**: Asks for the "why" before the "what" and requires association with one of the 6 team-architecture patterns [.github/ISSUE_TEMPLATE/feature_request.yml:13-54]().
*   **Question**: For clarifications; users are encouraged to check existing docs first [.github/ISSUE_TEMPLATE/question.yml:13-35]().
*   **Discussions**: Hosted on GitHub Discussions for open-ended RFCs and design ideas [.github/ISSUE_TEMPLATE/config.yml:3-5]().

### Security Disclosures
Security vulnerabilities should **never** be reported via public issues. Instead, contributors should email `robin.hwang@kakaocorp.com` with the subject prefix `[harness-security]` [CONTRIBUTING.md:53-58]().

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-87](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-63](), [CONTRIBUTING.md:25-58]()

## Code Entity Mapping

The following diagrams illustrate how community-facing templates and contribution rules map to specific files and enforcement mechanisms within the repository.

### Contribution Pipeline: Issue to Release
This diagram shows how a user's input through GitHub templates flows through the repository's configuration files into the release process.

```mermaid
graph TD
    subgraph "Natural Language Space (GitHub UI)"
        A["Bug Report Form"]
        B["Feature Request Form"]
        C["PR Description"]
    end

    subgraph "Code Entity Space (Repository)"
        A1[".github/ISSUE_TEMPLATE/bug_report.yml"]
        B1[".github/ISSUE_TEMPLATE/feature_request.yml"]
        C1[".github/PULL_REQUEST_TEMPLATE.md"]
        D1["CONTRIBUTING.md"]
        E1["CHANGELOG.md"]
    end

    subgraph "Enforcement & Logic"
        F1["scripts/validate_skills.py"]
        G1["markdownlint"]
    end

    A --> A1
    B --> B1
    C --> C1
    D1 -- "Defines SLAs & Rules" --> A1
    D1 -- "Defines Commit Rules" --> C1
    C1 -- "Requires Update" --> E1
    E1 -- "Drives" --> Release["vMAJOR.MINOR.PATCH Tag"]
    C1 -- "Checklist item" --> F1
    C1 -- "Checklist item" --> G1
```
Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-7](), [.github/PULL_REQUEST_TEMPLATE.md:40-54](), [CONTRIBUTING.md:101-107](), [CONTRIBUTING.md:173-178]()

### Local Development Entity Mapping
This diagram maps the development setup commands to the underlying entities they interact with.

```mermaid
graph LR
    subgraph "CLI Commands"
        LC["claude plugin link ./harness"]
        EX["export CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1"]
        MS["claude 'build a harness for...'"]
    end

    subgraph "Internal Logic & Files"
        PM["plugin.json"]
        AS[".claude/agents/*.md"]
        SK[".claude/skills/*/skill.md"]
        ED["docs/experimental-dependency.md"]
    end

    LC -- "Registers" --> PM
    EX -- "Satisfies" --> ED
    MS -- "Generates" --> AS
    MS -- "Generates" --> SK
```
Sources: [CONTRIBUTING.md:71-77](), [CONTRIBUTING.md:81-89](), [CONTRIBUTING.md:95-99]()

## Maintainers & Conduct

Harness adheres to the **Contributor Covenant v1.4**. Maintainers are expected to be welcoming and inclusive, critiquing ideas rather than individuals [CONTRIBUTING.md:181-188]().

For the current list of maintainers and their specific areas of expertise, please refer to the bottom of the `CONTRIBUTING.md` file.

Sources: [CONTRIBUTING.md:181-188]()

---

