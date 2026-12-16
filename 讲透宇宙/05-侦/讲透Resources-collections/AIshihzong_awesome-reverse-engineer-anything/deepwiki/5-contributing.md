<!-- source: DeepWiki mcp.deepwiki.com · repo AIshihzong/awesome-reverse-engineer-anything · page 5 Contributing · fetched 2026-11-16 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/case.yml](.github/ISSUE_TEMPLATE/case.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This page provides a high-level overview of how contributors propose new entries, what maintainers expect from submissions, and how repo hygiene is maintained. For detailed procedures, see [Submission Workflow](#5.1) and [Agent Instructions and Repo Hygiene](#5.2).

The contribution pipeline enforces strict open-source criteria, evidence verification for reverse-engineering claims (`REA`), license declarations, and automated quality control checks (`CONTRIBUTING.md:5-48`).

Sources:
- `CONTRIBUTING.md:1-48`

---

## Submission Overview

Contributions are accepted via pull requests or structured issues using the case template (`.github/ISSUE_TEMPLATE/case.yml:1-55`). Maintainers look for open-source projects with verified evidence supporting tags such as `REA`, `AI-RE`, `Rebuild`, `Claim?`, or `Manual RE` (`CONTRIBUTING.md:7-20`).

```mermaid
graph TD
    User["Community User"] -->|Opens Issue| CaseTmpl[".github/ISSUE_TEMPLATE/case.yml"]
    User -->|Submits PR| ContribGuide["CONTRIBUTING.md"]
    CaseTmpl -->|Validates Fields| ValScript["scripts/validate_list.py"]
    ContribGuide -->|Enforces Rules| ValScript
    ValScript -->|Checks Alignment| AlignScript["scripts/align_tables.py"]
```
*Figure 1: Contribution ingestion pipeline mapping user submissions through templates and validation scripts.*

Sources:
- `CONTRIBUTING.md:1-48`
- `.github/ISSUE_TEMPLATE/case.yml:1-55`

---

## Child Pages

For specific rules, templates, and automated checks, refer to the child pages:
- **[Submission Workflow](#5.1)**: Detailed breakdown of `CONTRIBUTING.md` rules, `.github/ISSUE_TEMPLATE/case.yml` parameters, pull request workflows, and acceptance criteria.
- **[Agent Instructions and Repo Hygiene](#5.2)**: Guidance from `AGENTS.md` for AI maintainers, `.gitignore` exclusions, `LICENSE` conventions, and asset handling.

```mermaid
graph TD
    Parent["Contributing (Parent)"] --> SubWork["5.1 Submission Workflow"]
    Parent --> AgentHygiene["5.2 Agent Instructions and Repo Hygiene"]
    SubWork --> ValCode["scripts/validate_list.py"]
    SubWork --> AlignCode["scripts/align_tables.py"]
    AgentCode["AGENTS.md"] --> AgentHygiene
```
*Figure 2: Architectural hierarchy bridging contribution documentation to validation scripts and agent maintenance guides.*

Sources:
- `CONTRIBUTING.md:33-48`
- `.github/ISSUE_TEMPLATE/case.yml:1-55`

---

