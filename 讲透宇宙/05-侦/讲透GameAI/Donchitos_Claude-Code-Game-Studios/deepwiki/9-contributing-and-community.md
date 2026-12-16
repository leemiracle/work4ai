<!-- source: DeepWiki mcp.deepwiki.com · repo Donchitos/Claude-Code-Game-Studios · page 9 Contributing and Community · fetched 2026-11-12 -->

# Contributing and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/FUNDING.yml
- .github/ISSUE_TEMPLATE/bug_report.md
- .github/ISSUE_TEMPLATE/feature_request.md
- .github/PULL_REQUEST_TEMPLATE.md

</details>



The **Claude Code Game Studios** template is a community-driven framework designed to evolve alongside the capabilities of Claude Code and the needs of game developers. Contributing to this project involves maintaining the rigorous standards of the agent hierarchy, the collaborative protocol, and the automation hooks that ensure project integrity.

This section outlines how developers and designers can contribute to the template itself, report issues, propose new features, and support the ongoing development of the studio.

### Community Contribution Overview

The following diagram illustrates the workflow for contributing to the template, from identifying an improvement to the final integration via the pull request pipeline.

**Template Contribution Pipeline**
```mermaid
graph TD
    "User" -- "Identifies Bug/Need" --> "GitHub_Issues"
    "GitHub_Issues" -- "bug_report.md" --> "Fix_Implementation"
    "GitHub_Issues" -- "feature_request.md" --> "IMPROVEMENTS_PROPOSAL"
    "IMPROVEMENTS_PROPOSAL" -- "Community Feedback" --> "Fix_Implementation"
    "Fix_Implementation" -- "PULL_REQUEST_TEMPLATE.md" --> "Validation_Checks"
    "Validation_Checks" -- "Approval" --> "Main_Template"

    subgraph "Validation_Checks"
        "Collaborative_Protocol_Check"["Collaborative Protocol Check"]
        "POSIX_Compliance"["POSIX grep -E Compliance"]
        "Documentation_Sync"["Documentation Sync"]
    end
```
Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-50](), [.github/ISSUE_TEMPLATE/feature_request.md:1-41](), [.github/PULL_REQUEST_TEMPLATE.md:1-28]()

---

## Issue and PR Templates

Standardized communication ensures that every bug report and feature request contains the technical context necessary for the maintainers to act. The repository utilizes specific GitHub templates to categorize and triage community input.

*   **Bug Reports**: Used when a skill, agent, or hook fails to perform as expected. Requires environment details (OS, Shell, Node.js version) and specific steps to reproduce the failure within a Claude Code session [[.github/ISSUE_TEMPLATE/bug_report.md:9-35]]().
*   **Feature Requests**: Used for proposing new agents, slash commands, or automation hooks. Proposals are evaluated based on their alignment with the 3-tier agent model and the collaborative protocol [[.github/ISSUE_TEMPLATE/feature_request.md:13-33]]().
*   **Pull Requests**: Every PR must satisfy a technical checklist, including POSIX compliance for shell scripts (using `grep -E`) and ensuring no hardcoded paths are introduced [[.github/PULL_REQUEST_TEMPLATE.md:20-28]]().

For details, see [Issue and PR Templates](#9.1).

**Sources:**
- [.github/ISSUE_TEMPLATE/bug_report.md:1-50]()
- [.github/ISSUE_TEMPLATE/feature_request.md:1-41]()
- [.github/PULL_REQUEST_TEMPLATE.md:1-28]()

---

## Funding and Improvements

The evolution of the template is guided by a formal improvement process and supported by community contributions.

*   **Improvements Proposal**: Major changes to the core architecture or the introduction of complex new subsystems follow the process outlined in `docs/IMPROVEMENTS-PROPOSAL.md`. This ensures that new features do not break the "Question → Options → Decision" loop fundamental to the studio's design.
*   **Sponsorship**: The project accepts funding via GitHub Sponsors and Buy Me a Coffee to support the maintenance of the 49-agent roster and the engine-specific reference documentation [[.github/FUNDING.yml:1-2]]().

For details, see [Funding and Improvements](#9.2).

**Sources:**
- [.github/FUNDING.yml:1-3]()
- [docs/IMPROVEMENTS-PROPOSAL.md]() *(referenced)*

---

## Contribution Standards Table

When contributing code or configuration to the template, the following standards must be adhered to:

| Category | Requirement | Code Reference |
| :--- | :--- | :--- |
| **Scripts** | Must use `grep -E` (POSIX) and fail gracefully if `jq` is missing | [.github/PULL_REQUEST_TEMPLATE.md:26-26]() |
| **Agents** | Must include a "Collaboration Protocol" section in their prompt | [.github/PULL_REQUEST_TEMPLATE.md:23-23]() |
| **Skills** | Must follow the `.claude/skills/<name>/SKILL.md` structure | [.github/PULL_REQUEST_TEMPLATE.md:24-24]() |
| **Portability** | No platform-specific assumptions (Windows/macOS/Linux) | [.github/PULL_REQUEST_TEMPLATE.md:27-27]() |
| **Documentation** | Roster and reference docs must be updated with every change | [.github/PULL_REQUEST_TEMPLATE.md:25-25]() |

**Sources:**
- [.github/PULL_REQUEST_TEMPLATE.md:20-28]()

---

