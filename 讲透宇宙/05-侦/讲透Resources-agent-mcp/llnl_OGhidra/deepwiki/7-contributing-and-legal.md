<!-- source: DeepWiki mcp.deepwiki.com · repo llnl/OGhidra · page 7 Contributing and Legal · fetched 2026-11-16 -->

# Contributing and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [NOTICE.md](NOTICE.md)
- [docs/enabled_tools.md](docs/enabled_tools.md)
- [docs/llm-logging.md](docs/llm-logging.md)
- [src/__init__.py](src/__init__.py)
- [src/cag/workplans/knowledge_capture.md](src/cag/workplans/knowledge_capture.md)

</details>



This page covers the legal terms, organizational context, and community standards that govern participation in the OGhidra project. It applies to anyone using, modifying, distributing, or contributing to either the Python application or the OGhidraMCP Ghidra plugin.

- For full license terms, see [License](#7.1).
- For community standards and enforcement procedures, see [Code of Conduct](#7.2).

---

## Organizational Context

OGhidra was produced at **Lawrence Livermore National Laboratory (LLNL)** under the auspices of the **U.S. Department of Energy**, under Contract `DE-AC52-07NA27344` [NOTICE.md:1-2](). The copyright is held by **Lawrence Livermore National Security, LLC (LLNS)** [LICENSE:3]().

This has several practical implications for contributors and users:

- The software is government-sponsored work. Views and opinions of authors do not reflect those of the U.S. Government or LLNS [NOTICE.md:13-16]().
- References to commercial products in documentation or output do not imply endorsement by the U.S. Government or LLNS [NOTICE.md:10-13]().
- LLNS holds the authority to issue commercial licenses [LICENSE:24-26]().

Sources: [NOTICE.md:1-17](), [LICENSE:1-4]()

---

## Governance Document Map

The following diagram maps the governance concerns to the actual files in the repository.

**Governance File Structure**

```mermaid
graph TD
    repo["OGhidra Repository"]

    repo --> LICENSE["LICENSE\n(BSD 3-Clause + Commercial Alt)"]
    repo --> NOTICE["NOTICE.md\n(DOE / LLNL sponsorship context)"]
    repo --> COC["CODE_OF_CONDUCT.md\n(Community standards)"]

    LICENSE --> terms_nc["Non-Commercial Use\n(permitted with conditions)"]
    LICENSE --> terms_c["Commercial Use\n(requires separate written license)"]
    LICENSE --> contact["Contact: softwarelicensing@llnl.gov"]

    NOTICE --> sponsor["Sponsor: U.S. DOE"]
    NOTICE --> copyright["Copyright holder: LLNS"]
    NOTICE --> disclaimer["Liability Disclaimer"]

    COC --> standards["Acceptable / Unacceptable Behaviors"]
    COC --> enforcement["Enforcement via enochsurge@gmail.com"]
    COC --> attribution["Based on Contributor Covenant v1.4"]
```

Sources: [LICENSE:1-48](), [NOTICE.md:1-17](), [CODE_OF_CONDUCT.md:1-47]()

---

## License Summary

OGhidra is released under a **BSD 3-Clause license with a Commercial License alternative**. The key distinction is between non-commercial and commercial use [LICENSE:1-4]().

| Use Case | Permitted? | Conditions |
|---|---|---|
| Educational / academic research | Yes | Retain copyright notice and disclaimer [LICENSE:7-9]() |
| Personal / hobby use | Yes | Retain copyright notice and disclaimer [LICENSE:7-9]() |
| Non-profit internal use (employees/students) | Yes | No fee charged for access to the software [LICENSE:33-36]() |
| Governmental organization internal use | Yes | No fee charged for access to the software [LICENSE:33-36]() |
| Integration into a product for sale | **No** | Requires commercial license [LICENSE:28-31]() |
| Paid consulting or support services | **No** | Requires commercial license [LICENSE:28-31]() |
| Distributing monetized derivative works | **No** | Requires commercial license [LICENSE:28-31]() |

Redistribution in source or binary form requires:
1. Retention of the copyright notice, conditions list, and disclaimer [LICENSE:11-12]().
2. Reproduction of the copyright notice and disclaimer in accompanying documentation [LICENSE:14-16]().
3. No use of the LLNS name or contributor names to endorse derived products without written permission [LICENSE:18-20]().

The software is provided **"AS IS"** with no warranty of any kind. See the full disclaimer at [LICENSE:38-48]().

For full details, see [License](#7.1).

---

## License Decision Flow

**Use-Case Licensing Decision Tree**

```mermaid
flowchart TD
    Start["Intended use of OGhidra?"]

    Start --> Q1{"Is the use for\ncommercial advantage\nor monetary compensation?"}

    Q1 -->|"No"| NC["Non-Commercial Use\n(Permitted under BSD 3-Clause)"]
    Q1 -->|"Yes"| C["Commercial Use\n(Requires separate written license)"]

    NC --> R1["Retain copyright notice\nin source redistributions"]
    NC --> R2["Reproduce copyright notice\nin binary redistributions"]
    NC --> R3["Do not use LLNS name\nfor endorsement"]

    C --> Contact["Contact LLNS:\nsoftwarelicensing@llnl.gov"]

    subgraph Examples ["Commercial Use Examples (LICENSE lines 28-31)"]
        E1["Product or service for sale/subscription"]
        E2["Paid consulting or support using the software"]
        E3["Monetized derivative or larger works"]
    end

    C --> Examples
```

Sources: [LICENSE:4-36]()

---

## Code of Conduct Summary

The project community is governed by the standards in `CODE_OF_CONDUCT.md`, adapted from the **Contributor Covenant v1.4** [CODE_OF_CONDUCT.md:41-43]().

### Expected Behaviors

- Using welcoming and inclusive language [CODE_OF_CONDUCT.md:11]()
- Respecting differing viewpoints and experiences [CODE_OF_CONDUCT.md:12]()
- Accepting constructive criticism gracefully [CODE_OF_CONDUCT.md:13]()
- Focusing on what is best for the community [CODE_OF_CONDUCT.md:14]()
- Showing empathy toward other community members [CODE_OF_CONDUCT.md:15]()

### Unacceptable Behaviors

- Sexualized language or imagery; unwelcome sexual attention or advances [CODE_OF_CONDUCT.md:19]()
- Trolling, insulting or derogatory comments, personal or political attacks [CODE_OF_CONDUCT.md:20]()
- Public or private harassment [CODE_OF_CONDUCT.md:21]()
- Publishing others' private information without explicit permission [CODE_OF_CONDUCT.md:22]()
- Other conduct reasonably considered inappropriate in a professional setting [CODE_OF_CONDUCT.md:23]()

### Maintainer Responsibilities

Project maintainers are responsible for clarifying acceptable behavior standards and taking corrective action in response to violations [CODE_OF_CONDUCT.md:26-27](). Maintainers have the right to remove, edit, or reject contributions — including comments, commits, code, and issues — that violate this Code of Conduct [CODE_OF_CONDUCT.md:29-30]().

### Reporting

Incidents may be reported by contacting the project team at `enochsurge@gmail.com`. All reports are handled with confidentiality [CODE_OF_CONDUCT.md:36-37]().

For full details, see [Code of Conduct](#7.2).

---

## Scope of the Code of Conduct

The Code of Conduct applies in two contexts:

| Context | Applies? |
|---|---|
| Project spaces (issues, PRs, code review, wiki) | Yes [CODE_OF_CONDUCT.md:32]() |
| Public spaces when representing OGhidra | Yes [CODE_OF_CONDUCT.md:32-33]() |
| Personal spaces unrelated to the project | No |

Representation includes actions such as using an official project email address, posting via an official social media account, or acting as an appointed representative at an event [CODE_OF_CONDUCT.md:33-34]().

Sources: [CODE_OF_CONDUCT.md:31-34]()

---

