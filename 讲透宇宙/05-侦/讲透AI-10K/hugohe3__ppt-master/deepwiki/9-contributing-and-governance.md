<!-- source: DeepWiki mcp.deepwiki.com · repo hugohe3/ppt-master · page 9 Contributing and Governance · fetched 2026-11-19 -->

# Contributing and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [SPONSORING.md](SPONSORING.md)
- [SPONSORING_CN.md](SPONSORING_CN.md)
- [docs/rules/README.md](docs/rules/README.md)

</details>



This page documents the formal processes, governance rules, and community standards for contributing to the **PPT Master** ecosystem [CONTRIBUTING.md:1](). As a solo-maintained open-source project driven by Python automation and LLM prompt engineering, PPT Master enforces strict contribution guidelines, rule ownership policies, and security procedures.

For deep technical details, see the child pages:
- [Code and Prompt Style Rules](#9.1) — Detailed technical standards for Python scripts, prompt layering, and language constraints.
- [PR and Issue Triage Process](#9.2) — The step-by-step maintainer triage gates, templates, and review policies.
- [Documentation Set and Roadmap](#9.3) — Mapping of the `docs/` tree, bilingual parity, and project roadmap.

---

## 1. Governance Framework and Core Policies
The project relies on clear boundaries to protect review bandwidth and maintain technical independence [CONTRIBUTING.md:32](). Core governance files define conduct, contributions, security, and project funding:

*   **[CONTRIBUTING.md]()**: Outlines contribution paths, prerequisites, and what kinds of PRs are accepted or rejected [CONTRIBUTING.md:1-81]().
*   **[CODE_OF_CONDUCT.md]()**: Establishes a welcoming, professional, harassment-free environment based on Contributor Covenant 2.1 [CODE_OF_CONDUCT.md:3-90]().
*   **[SECURITY.md]()**: Specifies private vulnerability reporting guidelines and response SLAs [SECURITY.md:1-51]().
*   **[SPONSORING.md]()** (and `SPONSORING_CN.md`): Governs corporate partnerships, individual support via PayPal/Alipay, and project boundaries [SPONSORING.md:1-108]().

**Sources:** [CONTRIBUTING.md:1-81](), [CODE_OF_CONDUCT.md:3-90](), [SECURITY.md:1-51](), [SPONSORING.md:1-108]()

---

## 2. Rule Ownership and Style Standards
Rule definitions are strictly compartmentalized under `docs/rules/` to prevent rule drift and token bloat in agent instruction contexts [docs/rules/README.md:1-19](). Every cross-file rule has a single designated owner section defined in `docs/rules/rule-owners.md`, ensuring that other files only reference it rather than restating it.

For detailed documentation on dependency constraints, inline smoke conventions, token budgets, and language isolation, see [Code and Prompt Style Rules](#9.1).

**Policy to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        RULES["docs/rules/README.md"]
        PROMPTS["SKILL.md & references/"]
    end

    subgraph "Code Entity Space"
        REQ["requirements.txt"]
        SCRIPTS["skills/ppt-master/scripts/"]
        CHECKER["svg_quality_checker.py"]
    end

    RULES -->|"Code Style"| SCRIPTS
    RULES -->|"Prompt Rules"| PROMPTS
    PROMPTS -->|"Objective Predicates"| CHECKER
    RULES -->|"Pip-only Constraint"| REQ
```
**Sources:** [docs/rules/README.md:1-19](), [CONTRIBUTING.md:64]()

---

## 3. Maintainer Triage and PR Workflow
Maintainers evaluate all contributions against five sequential triage gates (foundational requirements, capability boundaries, duplication checks, root-cause validity, and evidence completeness) to safeguard project stability [.github/MAINTAINER_PLAYBOOK.md:8-20](). 

For full details on issue templates, confirmation checklists, and AI-assisted review policies, see [PR and Issue Triage Process](#9.2).

**PR Triage Lifecycle**
```mermaid
sequenceDiagram
    participant C as "Contributor"
    participant I as "IssueTracker"
    participant PR as "PullRequest"
    participant M as "Maintainer"

    C->>I: "ProposePromptOrRefactor"
    I->>M: "ReviewCapabilityBoundary"
    M-->>C: "ApprovalToProceed"
    C->>PR: "SubmitPRWithChecklist"
    PR->>M: "GateE_Verification"
    Note over M: "If any checklist box is empty, close immediately."
    M->>M: "GateA_FoundationalCheck"
    M->>PR: "MergeToMain"
```
**Sources:** [.github/MAINTAINER_PLAYBOOK.md:8-17](), [.github/PULL_REQUEST_TEMPLATE.md:14-20]()

---

## 4. Documentation and Bilingual Policy
Documentation spans technical design guides, tutorials, and bilingual mirrors (`docs/` and `docs/zh/`). Governance documents intentionally remain English-only to prevent synchronization drift across translation files [CONTRIBUTING.md:35]().

For a complete map of the documentation tree and roadmap expectations, see [Documentation Set and Roadmap](#9.3).

**Sources:** [CONTRIBUTING.md:35](), [docs/rules/README.md:1-19]()

---

## 5. Security, Licensing, and Sponsoring
- **Security Policy**: Vulnerabilities must be reported privately to `heyug3@gmail.com` rather than via public issues, with an acknowledgment SLA of 72 hours [SECURITY.md:12-27]().
- **Licensing**: Distributed under the standard **MIT License**, permitting free use, modification, and distribution under copyright terms [LICENSE:1-21]().
- **Sponsorship**: Structured sponsorships (Lead, Service, Integration, Supporting) fund ongoing maintenance without compromising technical independence or introducing ads into exported presentations [SPONSORING.md:5-84]().

**Sources:** [SECURITY.md:12-27](), [LICENSE:1-21](), [SPONSORING.md:5-84]()

---

## Child Pages
*   [Code and Prompt Style Rules](#9.1) — Detail docs/rules/: code-style.md, prompt-style.md, language.md, ownership.md, and rule-owners.md.
*   [PR and Issue Triage Process](#9.2) — Explain the PR template confirmations, MAINTAINER_PLAYBOOK triage gates, and issue templates.
*   [Documentation Set and Roadmap](#9.3) — Map the docs/ tree, bilingual parity expectations, and project roadmap.

---

