<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/paper-orchestra · page 7 Contributing & Governance · fetched 2026-11-24 -->

# Contributing & Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page outlines the requirements and processes for participating in the PaperOrchestra project. It covers the legal framework (Apache 2.0), community standards, and the technical workflow for submitting improvements to the multi-agent paper-writing pipeline.

## Contribution Overview

PaperOrchestra welcomes external contributions ranging from bug fixes in the `llm_backend_utils.py` [utils/llm_backend_utils.py:1-20]() to new agent implementations or improvements to the automated evaluation suites. Before submitting code, all contributors must adhere to Google's legal and community standards.

### Contributor Requirements
1.  **Contributor License Agreement (CLA):** All submissions must be accompanied by a signed CLA to grant the project permission to redistribute the work [CONTRIBUTING.md:7-13]().
2.  **Community Guidelines:** The project follows Google's Open Source Community Guidelines to ensure a productive environment [CONTRIBUTING.md:21-25]().
3.  **Code Review:** Every pull request, including those from internal project members, requires a formal review via GitHub [CONTRIBUTING.md:28-33]().

For a step-by-step guide on the PR process, see **[Contribution Workflow](#7.1)**.

**Sources:** [CONTRIBUTING.md:1-33]()

---

## Governance & Code of Conduct

The project is governed by a set of standards designed to foster an inclusive and harassment-free experience. The **Project Steward**, Yiwen Song, is responsible for addressing reported violations and maintaining these standards [CODE_OF_CONDUCT.md:72-78]().

### Project Standards
*   **Positive Behavior:** Using inclusive language, respecting differing viewpoints, and focusing on community benefits [CODE_OF_CONDUCT.md:14-22]().
*   **Unacceptable Behavior:** Harassment, derogatory comments, or publishing private information [CODE_OF_CONDUCT.md:23-32]().

### Legal Terms
PaperOrchestra is released under the **Apache License, Version 2.0**. This provides users with a perpetual, worldwide, non-exclusive license to use, modify, and distribute the work, subject to specific conditions such as retaining copyright notices [LICENSE:2-106]().

For details on reporting issues or specific license clauses, see **[Code of Conduct & License](#7.2)**.

**Sources:** [CODE_OF_CONDUCT.md:1-93](), [LICENSE:1-131]()

---

## Entity Mapping: Community to Code

The following diagrams illustrate how the governance and contribution entities interact with the codebase and the project's administrative structure.

### Contribution Flow & Validation
This diagram shows how a `Contribution` (as defined in the License) moves through the validation requirements before reaching the core library.

```mermaid
graph TD
    subgraph "Contributor Space"
        ["Contributor"] -- "submits" --> ["Contribution (PR)"]
    end

    subgraph "Validation Layer"
        ["Contribution (PR)"] -- "check" --> ["Google CLA"]
        ["Contribution (PR)"] -- "verify" --> ["Community Guidelines"]
    end

    subgraph "Codebase Integration"
        ["Google CLA"] -- "pass" --> ["Code Review"]
        ["Code Review"] -- "merge" --> ["paper-orchestra/core"]
    end

    ["paper-orchestra/core"] --> ["utils/"]
    ["paper-orchestra/core"] --> ["autoraters/"]
```
**Sources:** [CONTRIBUTING.md:7-33](), [LICENSE:49-65]()

### Governance & Conflict Resolution Structure
This diagram maps the roles defined in the `CODE_OF_CONDUCT.md` to the escalation path for project governance.

```mermaid
graph TD
    subgraph "Project Leadership"
        ["Project Steward (Yiwen Song)"]
    end

    subgraph "Support Committees"
        ["Open Source Programs Office"]
        ["Google Open Source Strategy Team"]
    end

    subgraph "Reporting Path"
        ["Participant"] -- "Report Violation" --> ["Project Steward (Yiwen Song)"]
        ["Project Steward (Yiwen Song)"] -- "Consults" --> ["Open Source Programs Office"]
        ["Project Steward (Yiwen Song)"] -- "Consults" --> ["Google Open Source Strategy Team"]
        ["Participant"] -- "Alternative Contact" --> ["opensource@google.com"]
    end
```
**Sources:** [CODE_OF_CONDUCT.md:72-79]()

---

## Sub-Pages
*   **[Contribution Workflow](#7.1)** — Detailed guide for external contributors: signing the Google CLA, submitting pull requests, code review requirements, and community guidelines.
*   **[Code of Conduct & License](#7.2)** — PaperOrchestra's Code of Conduct (Contributor Covenant 1.4), the Project Steward contact information, escalation paths, and the Apache 2.0 license terms.

---

