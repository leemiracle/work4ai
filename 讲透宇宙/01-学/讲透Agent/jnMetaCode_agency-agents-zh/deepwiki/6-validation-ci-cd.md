<!-- source: DeepWiki mcp.deepwiki.com · repo jnMetaCode/agency-agents-zh · page 6 Validation & CI/CD · fetched 2026-11-13 -->

# Validation & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/lint-agents.yml](.github/workflows/lint-agents.yml)
- [AGENT-LIST.md](AGENT-LIST.md)
- [CATALOG.md](CATALOG.md)
- [package.json](package.json)
- [scripts/lint-agents.sh](scripts/lint-agents.sh)
- [support/support-supply-chain-strategist.md](support/support-supply-chain-strategist.md)

</details>



The `agency-agents-zh` repository employs a multi-layered quality assurance infrastructure to ensure that all 191+ AI agents maintain structural integrity and content quality. This infrastructure consists of local linting scripts and automated GitHub Actions workflows that validate Markdown frontmatter, section presence, and internal link consistency.

### System Overview: Quality Gate Architecture

The validation pipeline bridges the gap between raw Markdown files (Natural Language Space) and the structured data required by the conversion pipeline (Code Entity Space).

**Validation Flow: From File to CI Status**

```mermaid
graph TD
    subgraph "Natural Language Space (Markdown Files)"
        A["Agent Markdown File"] --> B["YAML Frontmatter"]
        A --> C["Markdown Body"]
    end

    subgraph "Validation Logic (Code Entity Space)"
        D["scripts/lint-agents.sh"]
        E["ci.yml (Global Check)"]
        F["lint-agents.yml (Incremental)"]
    end

    B -- "REQUIRED_FRONTMATTER Check" --> D
    C -- "RECOMMENDED_SECTIONS_PATTERNS Check" --> D
    
    D -- "Local Execution" --> G["Developer Feedback"]
    
    A -- "push/PR to main" --> E
    A -- "git diff --diff-filter=ACMR" --> F
    
    E -- "Check Broken Links" --> H["GitHub Actions Status"]
    F -- "Run lint-agents.sh" --> H
```

**Sources:**
- [.github/workflows/ci.yml:1-63]()
- [.github/workflows/lint-agents.yml:1-62]()
- [scripts/lint-agents.sh:1-129]()

---

## 6.1 Agent Linter (lint-agents.sh)

The primary tool for ensuring agent quality is the `scripts/lint-agents.sh` script. This script performs a two-pass validation on agent files:

1.  **Structural Frontmatter Check**: Validates that the YAML frontmatter contains the mandatory `name`, `description`, and `color` fields [[scripts/lint-agents.sh:33-33]](). Missing fields result in an `ERROR` and a non-zero exit code.
2.  **Content Analysis**: Scans the Markdown body for recommended sections such as "Identity/身份", "Core Mission/核心使命", and "Critical Rules/关键规则" [[scripts/lint-agents.sh:36-40]](). It also checks if the body contains at least 50 words [[scripts/lint-agents.sh:87-90]](). These checks trigger `WARN` messages but do not fail the build locally.

For details on running the linter locally and the specific regex patterns used for section matching, see **[Agent Linter (lint-agents.sh)](#6.1)**.

**Sources:**
- [scripts/lint-agents.sh:33-40]()
- [scripts/lint-agents.sh:87-90]()
- [scripts/lint-agents.sh:122-128]()

---

## 6.2 GitHub Actions Workflows

The repository uses GitHub Actions to automate validation across three distinct workflows, ensuring that no broken agents or links are merged into the `main` branch.

### CI Workflow (`ci.yml`)
The `ci.yml` workflow performs global validation on every push or pull request to the `main` branch. It calculates the total agent count [[.github/workflows/ci.yml:17-19]]() and performs a fast frontmatter check across all 17 departmental directories [[.github/workflows/ci.yml:21-49]](). Additionally, it includes a broken link checker that validates all internal Markdown references within the `README.md` [[.github/workflows/ci.yml:52-62]]().

### Lint Agents Workflow (`lint-agents.yml`)
This workflow provides incremental linting. Instead of scanning the entire library, it uses `git diff --name-only --diff-filter=ACMR` to identify only the agent files that have been Added, Copied, Modified, or Renamed in the current PR [[.github/workflows/lint-agents.yml:37-42]](). It then passes these specific files to `scripts/lint-agents.sh` for deep validation [[.github/workflows/lint-agents.yml:61-61]]().

### Validation Entity Mapping

```mermaid
graph LR
    subgraph "GitHub Actions Workflows"
        CI[".github/workflows/ci.yml"]
        LINT[".github/workflows/lint-agents.yml"]
    end

    subgraph "Validation Functions/Logic"
        FM_CHECK["head -1 | grep '^---'"]
        LINK_CHECK["grep -oP '(?<=\]\()(?!http)[^)]+\.md'"]
        INC_LINT["git diff --diff-filter=ACMR"]
    end

    CI --> FM_CHECK
    CI --> LINK_CHECK
    LINT --> INC_LINT
    INC_LINT -->|Passes files to| LINT_SCRIPT["scripts/lint-agents.sh"]
```

For details on workflow triggers, the exclusion list for non-agent files, and the `ERRORS` counter logic, see **[GitHub Actions Workflows](#6.2)**.

**Sources:**
- [.github/workflows/ci.yml:17-62]()
- [.github/workflows/lint-agents.yml:37-61]()
- [scripts/lint-agents.sh:13-31]()

---

## Agent Schema Summary

All agents must adhere to the following structural rules validated by the CI/CD pipeline:

| Requirement | Type | Source Code Reference |
| :--- | :--- | :--- |
| **Opening Delimiter** | `ERROR` | `[[scripts/lint-agents.sh:51-55]]()` |
| **Required Fields** | `name`, `description`, `color` | `[[scripts/lint-agents.sh:33-33]]()` |
| **Section Patterns** | Identity, Mission, Rules | `[[scripts/lint-agents.sh:36-40]]()` |
| **Minimum Length** | 50 words | `[[scripts/lint-agents.sh:87-90]]()` |
| **Internal Links** | Must resolve to valid `.md` file | `[[.github/workflows/ci.yml:56-61]]()` |

**Sources:**
- [scripts/lint-agents.sh:33-90]()
- [.github/workflows/ci.yml:56-61]()

---

