<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/OpenClaw-RL · page 6 Contributing · fetched 2026-11-13 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/pull_request_template.md](Megatron-LM/.github/pull_request_template.md)
- [Megatron-LM/CONTRIBUTING.md](Megatron-LM/CONTRIBUTING.md)

</details>



This page provides an overview of the contribution process for the OpenClaw-RL repository and its integrated Megatron-LM sub-project. Contributors interact with the repository through two primary paths: reporting issues and submitting pull requests. The repository enforces structured contribution workflows through automated validation, code ownership rules, and multi-stage review processes.

---

## Contribution Entry Points

The repository supports two contribution mechanisms for both the core RL frameworks and the Megatron-LM backend:

| Entry Point | Purpose | Configuration File |
|-------------|---------|-------------------|
| **Issue Submission** | Report bugs, request features, ask questions, report regressions | [Megatron-LM/.github/ISSUE_TEMPLATE/config.yml]() |
| **Pull Request** | Submit code changes for review and merge | [Megatron-LM/.github/pull_request_template.md]() |

Blank issues are disabled repository-wide to ensure high-quality reports. The configuration file [Megatron-LM/.github/ISSUE_TEMPLATE/config.yml:1]() sets `blank_issues_enabled: false`, requiring all issues to use one of the provided templates.

**Contribution Path Decision Tree**

```mermaid
flowchart TD
    START["Contributor Intent"]
    ISSUE_PATH["Issue Submission"]
    PR_PATH["Pull Request"]
    
    BUG["Bug Report Template"]
    FEATURE["Feature Request Template"]
    REGRESSION["Regression Template"]
    QUESTION["Question Template"]
    
    PRECHECKS["Pre-checks Checklist"]
    EXPERT["Expert Review"]
    FINAL["Final Review"]
    MERGE["Merge"]
    
    START -->|"Found bug, have question,\nrequest feature"| ISSUE_PATH
    START -->|"Have code changes"| PR_PATH
    
    ISSUE_PATH --> BUG
    ISSUE_PATH --> FEATURE
    ISSUE_PATH --> REGRESSION
    ISSUE_PATH --> QUESTION
    
    PR_PATH --> PRECHECKS
    PRECHECKS --> EXPERT
    EXPERT --> FINAL
    FINAL --> MERGE
```

Sources: [Megatron-LM/.github/ISSUE_TEMPLATE/config.yml:1-2](), [Megatron-LM/.github/pull_request_template.md:1-65](), [Megatron-LM/CONTRIBUTING.md:9-21]()

---

## Issue Reporting Overview

The repository provides four structured issue templates. Each template is designed for a specific type of contribution to maintain a technical and authoritative tone [Megatron-LM/CONTRIBUTING.md:20-21]():

| Template Type | Use Case | Policy Requirement |
|---------------|----------|--------------------|
| **Bug Report** | Unexpected behavior or errors | One issue per bug [Megatron-LM/CONTRIBUTING.md:17]() |
| **Feature Request** | New capability or enhancement | Discuss large changes first [Megatron-LM/CONTRIBUTING.md:5]() |
| **Regression** | Performance or accuracy drops | Provide reproduction steps [Megatron-LM/CONTRIBUTING.md:18]() |
| **Question** | Usage or behavior clarification | Be clear and concise [Megatron-LM/CONTRIBUTING.md:16]() |

Maintainers endeavor to acknowledge all new issues within one week [Megatron-LM/CONTRIBUTING.md:47](). For details on using these templates effectively, see [Reporting Issues](#6.1).

Sources: [Megatron-LM/CONTRIBUTING.md:9-21](), [Megatron-LM/CONTRIBUTING.md:45-50]()

---

## Pull Request Workflow Overview

Pull requests undergo a structured two-stage review process. The workflow template is defined in [Megatron-LM/.github/pull_request_template.md]().

### Pre-checks and Code Standards
Before requesting review, authors must complete the pre-checks checklist [Megatron-LM/.github/pull_request_template.md:19-26]():
- **Testing**: Add relevant unit and functional tests [Megatron-LM/.github/pull_request_template.md:21-22]().
- **Typing**: Add proper typing to code following Python guidelines [Megatron-LM/.github/pull_request_template.md:23]().
- **Formatting**: Run the `tools/autoformat.sh` script [Megatron-LM/.github/pull_request_template.md:25]().
- **Licensing**: Ensure code is compatible with the project license [Megatron-LM/CONTRIBUTING.md:37]().

### Review Stage Labels
The review process uses GitHub labels to trigger automatic reviewer assignment based on the `CODEOWNERS` file [Megatron-LM/.github/pull_request_template.md:29]():

1.  **Expert Review**: Attach the `Expert Review` label when the PR is ready. GitHub auto-assigns reviewers based on file changes [Megatron-LM/.github/pull_request_template.md:38-39]().
2.  **Final Review**: Attach the `Final Review` label only after all expert reviewers have approved and CI is passing [Megatron-LM/.github/pull_request_template.md:41-46]().

### Branch-Specific Rules
- **Main Branch**: Requires the full two-stage review process [Megatron-LM/.github/pull_request_template.md:32]().
- **Dev Branch**: PRs are mergeable after a single approval by designated maintainers (e.g., `eharper@nvidia.com` or `zijiey@nvidia.com`) [Megatron-LM/.github/pull_request_template.md:59]().

For detailed documentation of the full PR lifecycle and automated label management, see [Pull Request Process](#6.2).

Sources: [Megatron-LM/.github/pull_request_template.md:1-65](), [Megatron-LM/CONTRIBUTING.md:22-42]()

---

## CODEOWNERS and Auto-Assignment

The [Megatron-LM/.github/CODEOWNERS]() file maps file paths to specific teams for automatic review requests.

**CODEOWNERS Ownership Map**

```mermaid
graph TD
    subgraph "File Patterns"
        F_ALL["* (Default)"]
        F_CI[".github/, .gitlab/, docker/"]
        F_TEST["tests/functional_tests/"]
        F_DEP["pyproject.toml, uv.lock"]
    end

    subgraph "Reviewer Teams"
        T_CORE["@NVIDIA/core-nemo, @NVIDIA/core-devtech"]
        T_CI["@NVIDIA/ci"]
    end

    F_ALL --> T_CORE
    F_CI --> T_CI
    F_TEST --> T_CI
    F_DEP --> T_CI
```

Sources: [Megatron-LM/.github/CODEOWNERS:1-13]()

Any PR touching infrastructure files (CI/CD, Docker, dependencies) requires a reviewer from the `@NVIDIA/ci` team. General core changes default to the core Nemo and DevTech teams [Megatron-LM/.github/CODEOWNERS:1-13]().

---

## Full PR Lifecycle: Process Mapping

**Pull Request Process and Automation Integration**

```mermaid
flowchart TD
    subgraph "Author Actions"
        PR_OPEN["Open PR"]
        CHECKLIST["Complete Checklist\n(Tests, Typing, Formatting)"]
        LABEL_EXPERT["Add 'Expert Review' Label"]
        LABEL_FINAL["Add 'Final Review' Label"]
    end

    subgraph "Automated Systems"
        CI_PASS["CI Pipeline\n(cicd-main.yml)"]
        AUTO_ASSIGN["CODEOWNERS\nAssignment"]
        STALE_BOT["Stale Bot\n(60 days inactivity)"]
    end

    subgraph "Maintainer Actions"
        MERGE["Merge to Main"]
        CHERRY["Optional: Cherry-pick\nto release branch"]
    end

    PR_OPEN --> CHECKLIST
    CHECKLIST --> LABEL_EXPERT
    LABEL_EXPERT --> AUTO_ASSIGN
    LABEL_EXPERT --> CI_PASS
    CI_PASS --> LABEL_FINAL
    LABEL_FINAL --> MERGE
    MERGE --> CHERRY
    PR_OPEN -.-> STALE_BOT
```

Sources: [Megatron-LM/.github/pull_request_template.md:1-65](), [Megatron-LM/CONTRIBUTING.md:62-64]()

---

For further detail on each contribution sub-topic:

- Issue templates and required fields → [Reporting Issues](#6.1)
- Full PR lifecycle with CI integration → [Pull Request Process](#6.2)
- Code formatting and linting requirements → [Code Quality Standards](#1.2)
- Licensing and Team Ownership → [Licensing and Team Ownership](#1.1)

---

