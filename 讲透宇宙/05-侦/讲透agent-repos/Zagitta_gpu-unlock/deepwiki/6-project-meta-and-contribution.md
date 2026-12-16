<!-- source: DeepWiki mcp.deepwiki.com · repo Zagitta/gpu-unlock · page 6 Project Meta and Contribution · fetched 2026-11-19 -->

# Project Meta and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [AGENTS.md](AGENTS.md)
- [kernel/gpu_unlock/payload.c](kernel/gpu_unlock/payload.c)

</details>



This page provides a high-level overview of the repository conventions, community infrastructure, contribution workflows, and funding configuration for `gpu-unlock`. 

As a PARENT page, this section introduces repository-wide policies and community interfaces, routing detailed developer rules and issue templates to their respective child pages:
- For contributor guidelines and workflow rules, see [Contributor Conventions (AGENTS.md)](#6.1).
- For issue tracking configurations and sponsorship, see [Issue Templates and Funding](#6.2).

## Community Infrastructure and Meta Architecture

The project metadata spans developer guidelines, sponsor links, and issue report templates. The structure connects community interactions directly back to code standards and debugging requirements.

```mermaid
graph TD
    Root["gpu-unlock Repository"] --> Agents["AGENTS.md"]
    Root --> Funding[".github/FUNDING.yml"]
    Root --> Templates[".github/ISSUE_TEMPLATE/"]
    
    Agents --> Conv["Coding Rules & Success Reports"]
    Funding --> Sponsors["Sponsorship Config"]
    Templates --> Failure["Unlock Failure Forms"]

    classDef default stroke:#333,fill:#fff;
```
Sources: [AGENTS.md:1-8](), [.github/FUNDING.yml:1-2]()

---

## 6.1 Contributor Conventions (`AGENTS.md`)

The `AGENTS.md` file establishes rigid development rules for contributors and automated agents. It outlines instructions on documentation restrictions, code style choices, and community reporting standards.

- **Documentation Boundaries**: Contributors are instructed not to touch documentation or `README` files unless explicitly asked [AGENTS.md:1-1]().
- **Code Philosophy**: Prefers simple, straightforward, and KISS-compliant code abstractions over over-engineered designs [AGENTS.md:2-3]().
- **Upstream Reporting**: Successful unlocks with benchmark numbers should not open new GitHub issues; instead, they are posted as comments on the success reports discussion [AGENTS.md:5-7](). Issues are reserved exclusively for failures, lack of speedup, or regressions, requiring detailed diagnostics [AGENTS.md:8-8]().

For complete details, see [Contributor Conventions (AGENTS.md)](#6.1).

Sources: [AGENTS.md:1-8]()

---

## 6.2 Issue Templates and Funding

The repository provides structured templates to streamline bug reporting and unlock failure diagnostics, alongside sponsorship configurations.

- **Issue Templates**: Specialised forms under `.github/ISSUE_TEMPLATE/` capture vital diagnostic information when an unlock fails or yields no speedup, ensuring maintainers receive necessary kernel logs, hardware IDs, and register states [AGENTS.md:8-8]().
- **Funding**: Financial support and sponsorship channels are configured via `.github/FUNDING.yml`, linking the primary author (`Zagitta`) and support platforms like Buy Me a Coffee [.github/FUNDING.yml:1-2]().

For complete details, see [Issue Templates and Funding](#6.2).

Sources: [.github/FUNDING.yml:1-2](), [AGENTS.md:8-8]()

---

