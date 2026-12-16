<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-recipes · page 4 CI/CD and Repository Automation · fetched 2026-11-13 -->

# CI/CD and Repository Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dependabot-housekeeping.yml](.github/workflows/dependabot-housekeeping.yml)
- [.github/workflows/global-checks.yml](.github/workflows/global-checks.yml)
- [.github/workflows/java-tests.yml](.github/workflows/java-tests.yml)
- [.github/workflows/kotlin-format.yml](.github/workflows/kotlin-format.yml)
- [.github/workflows/kotlin-tests.yml](.github/workflows/kotlin-tests.yml)
- [.github/workflows/python-dependency-policy.yml](.github/workflows/python-dependency-policy.yml)
- [.github/workflows/python-format.yml](.github/workflows/python-format.yml)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [.github/workflows/python-validate-recipe.yml](.github/workflows/python-validate-recipe.yml)
- [.github/workflows/typescript-tests.yml](.github/workflows/typescript-tests.yml)

</details>



This page provides an overview of the GitHub Actions estate and repository automation tooling within `google/adk-recipes`. The automation architecture is structured around rigorous quality gates, AI-assisted code review and issue triage, deterministic dependency management, and container image builds. 

Because this is a parent page, the sections below offer high-level summaries of each automation domain. For detailed specifications, hardening mechanics, and script implementations, refer to the respective child pages.

---

### CI/CD Pipeline Architecture

The following diagram maps high-level automation domains (Natural Language Space) to their corresponding GitHub Actions workflow files and core automation scripts (Code Entity Space).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" [Natural Language Space]
        QC["Language Quality Gates"]
        AI_REV["AI PR Review"]
        AI_TRI["AI Issue Triage"]
        DEP["Dependency Hygiene"]
        INFRA["Container Images & Cloud"]
    end

    subgraph "CodeEntitySpace" [Code Entity Space]
        WF_TEST[".github/workflows/python-tests.yml"]
        WF_FMT[".github/workflows/python-format.yml"]
        WF_TS[".github/workflows/typescript-tests.yml"]
        WF_KT[".github/workflows/kotlin-tests.yml"]
        WF_POL[".github/workflows/python-dependency-policy.yml"]
        WF_HOUSE[".github/workflows/dependabot-housekeeping.yml"]
        WF_VAL[".github/workflows/python-validate-recipe.yml"]
    end

    QC --> WF_TEST
    QC --> WF_FMT
    QC --> WF_TS
    QC --> WF_KT
    QC --> WF_VAL
    DEP --> WF_POL
    DEP --> WF_HOUSE
```
Sources: [.github/workflows/python-tests.yml:1-40](), [.github/workflows/python-format.yml:1-33](), [.github/workflows/typescript-tests.yml:1-40](), [.github/workflows/kotlin-tests.yml:1-40](), [.github/workflows/python-dependency-policy.yml:1-45](), [.github/workflows/dependabot-housekeeping.yml:1-40](), [.github/workflows/python-validate-recipe.yml:1-30]()

---

## 4.1 Language Quality Gates

Language quality gates enforce formatting, static analysis, type checking, unit tests, and validation checks across Python, Java, Kotlin, Go, and TypeScript recipes. Workflows utilize affected recipe detection to avoid redundant matrix test executions [.github/workflows/python-tests.yml:3-6]().

Key mechanisms include:
* **Matrix Detection**: Analyzing git diffs to target only modified recipes or infrastructure files [.github/workflows/python-tests.yml:43-50](), [.github/workflows/typescript-tests.yml:78-86](), [.github/workflows/kotlin-tests.yml:54-62]().
* **Formatting and Linting**: Running linters and formatters such as Ruff for Python [.github/workflows/python-format.yml:3-5]() and ktlint for Kotlin [.github/workflows/kotlin-format.yml:3-16]().
* **Recipe Validation**: Validating schema, manifest constraints, and language-specific rules [.github/workflows/python-validate-recipe.yml:1-7]().

For details, see [Language Quality Gates](#4.1).

Sources: [.github/workflows/python-tests.yml:1-40](), [.github/workflows/python-format.yml:1-33](), [.github/workflows/typescript-tests.yml:1-40](), [.github/workflows/kotlin-format.yml:1-30](), [.github/workflows/kotlin-tests.yml:1-40](), [.github/workflows/java-tests.yml:1-40](), [.github/workflows/python-validate-recipe.yml:1-30]()

---

## 4.2 AI PR Review Pipeline

The AI PR review pipeline orchestrates automated pull request reviews using core workflows like `_ai-pr-review-core.yml`. It handles diff preparation, finding parsing, and inline comment posting while enforcing strict security boundaries for fork contributions.

Key mechanisms include:
* **Security Boundaries**: Separating unprivileged fork execution from privileged review submission via dedicated runner lanes.
* **House Rules Lane**: Enforcing style guides, voice profiles, and repository-specific code patterns.

For details, see [AI PR Review Pipeline](#4.2).

Sources: [.github/workflows/global-checks.yml:1-25]()

---

## 4.3 AI Issue Triage and Response

The AI issue triage system automatically classifies new issues, applies labels, and routes inquiries using automated triggers and scheduled sweeps. 

Key mechanisms include:
* **Event Routing**: Immediate triage on open/reopen events via automated workflows.
* **Scheduled Safety Net**: Periodic execution to catch unlabelled or missed backlog items.
* **Exclusions**: Bypassing recipe proposals from automated AI labeling to ensure they receive human review.

For details, see [AI Issue Triage and Response](#4.3).

Sources: [.github/workflows/global-checks.yml:1-25]()

---

## 4.4 Dependency Hygiene and Housekeeping

Dependency management balances security advisories against review overhead by suppressing version-update noise while enforcing strict lockfile integrity.

Key mechanisms include:
* **Lockfile Policy**: Running validation checks on lockfiles and pyproject configurations to ensure sync and hash integrity [.github/workflows/python-dependency-policy.yml:1-15]().
* **Orphan Cleanup**: Closing PRs left stranded by recipe renames or removals via house-keeping workflows [.github/workflows/dependabot-housekeeping.yml:1-12]().

For details, see [Dependency Hygiene and Housekeeping](#4.4).

Sources: [.github/workflows/python-dependency-policy.yml:1-45](), [.github/workflows/dependabot-housekeeping.yml:1-40]()

---

## 4.5 Container Images and Cloud Infrastructure

Container and cloud automation handles multi-recipe container image builds, vulnerability scanning, and cloud deployment pipelines.

Key mechanisms include:
* **Matrix Building**: Automatically generating build matrices for recipes requiring containerization.
* **Vulnerability Scanning**: Integrating security scanners against container registry artifacts.
* **Workload Identity Federation**: Authenticating securely with cloud providers without storing long-lived service account keys.

For details, see [Container Images and Cloud Infrastructure](#4.5).

Sources: [.github/workflows/global-checks.yml:1-25]()

---

