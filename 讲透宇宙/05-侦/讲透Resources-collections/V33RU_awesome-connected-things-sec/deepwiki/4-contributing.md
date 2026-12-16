<!-- source: DeepWiki mcp.deepwiki.com · repo V33RU/awesome-connected-things-sec · page 4 Contributing · fetched 2026-11-16 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page documents the process for contributing to the `awesome-connected-things-sec` repository: the full fork-to-PR workflow, branch and commit naming conventions, the maintainer review process, the core team, and the MIT license terms under which the repository is published. For background on what the repository contains, see page [1](#1). For details on the resource categories you might be adding to, see page [2](#2).

---

## Contribution Workflow

All contributions follow a standard fork-based GitHub workflow. The authoritative source for these steps is [CONTRIBUTING.md:8-17]().

**Step-by-step:**

| Step | Action |
|------|--------|
| 1 | Fork the repository on GitHub |
| 2 | Clone your fork to your local environment |
| 3 | Create a descriptive branch (see naming conventions below) |
| 4 | Make changes to `README.md` or files under `docs/` |
| 5 | Write a clear commit message (see format below) |
| 6 | Push your branch and open a Pull Request |

**Contribution Workflow Diagram**

```mermaid
flowchart TD
    FORK["Fork repository\ngithub.com/V33RU/awesome-connected-things-sec"]
    CLONE["git clone <your-fork>"]
    BRANCH["git checkout -b <branch-name>"]
    EDIT["Edit files:\nREADME.md\ndocs/ICS/Industrial-Control-Systems.md\ndocs/Automotive/automotive-security.md\ndocs/awesome-collection.md"]
    COMMIT["git commit -m '<type>: <description>'"]
    PUSH["git push origin <branch-name>"]
    PR["Open Pull Request\nagainst master branch"]
    REVIEW["Maintainer Review\n(Mr-IoT / mdsaqeeb)"]
    MERGED["Merged into master"]

    FORK --> CLONE
    CLONE --> BRANCH
    BRANCH --> EDIT
    EDIT --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    PR --> REVIEW
    REVIEW -->|"Approved"| MERGED
    REVIEW -->|"Changes requested"| EDIT
```

Sources: [CONTRIBUTING.md:8-17]()

---

## Branch Naming Conventions

Branches should have a prefix describing the type of change, followed by a short slug describing what changed. Examples are given in [CONTRIBUTING.md:11-12]().

| Prefix | Purpose | Example |
|--------|---------|---------|
| `add/` | Add a new resource or section | `add/new-bluetooth-resource` |
| `fix/` | Fix a broken link or typo | `fix/broken-link` |
| `update/` | Update or improve an existing entry | `update/firmware-section` |

---

## Commit Message Format

Commit messages follow a `<type>: <description>` pattern. This is documented in [CONTRIBUTING.md:14-15]().

| Type | When to use | Example |
|------|------------|---------|
| `fix` | Correcting a broken or outdated link | `fix: update dead link in zigbee section` |
| `docs` | Adding or improving a resource entry | `docs: add BLE reversing resource` |

---

## Files That May Be Changed

The following diagram maps contribution categories to the specific files in the repository they affect.

**Contributor Change Targets**

```mermaid
flowchart LR
    CONTRIB["Contributor Change"]

    CONTRIB --> README["README.md\n(primary resource list,\n900+ entries across 13 sections)"]
    CONTRIB --> ICS["docs/ICS/Industrial-Control-Systems.md\n(ICS/SCADA guide)"]
    CONTRIB --> AUTO["docs/Automotive/automotive-security.md\n(Automotive security guide)"]
    CONTRIB --> AWESOME["docs/awesome-collection.md\n(Curated list index)"]
    CONTRIB --> CONTRIB_MD["CONTRIBUTING.md\n(contribution guidelines themselves)"]

    README --> SEC1["Hardware Attacks section"]
    README --> SEC2["Wireless Protocols section"]
    README --> SEC3["Firmware Security section"]
    README --> SEC4["13 total top-level sections"]
```

Sources: [README.md:241-242](), [CONTRIBUTING.md:1-17]()

---

## Review Process

Once a Pull Request is submitted, a maintainer reviews it before it is merged. The review criteria are described in [CONTRIBUTING.md:22-27]().

- A maintainer inspects the PR for formatting consistency, duplicate entries, link quality, and appropriate section placement.
- You may receive a request for small changes before approval.
- On approval, the PR is merged into the `master` branch.

All contributors are expected to be respectful, professional, and collaborative. The repository follows a Code of Conduct referenced in [CONTRIBUTING.md:27]().

---

## Core Team

The current maintainers responsible for reviewing and merging contributions are listed in [CONTRIBUTING.md:32-36]().

| GitHub Handle | Role | LinkedIn |
|---------------|------|----------|
| [Mr-IoT](https://github.com/v33ru) | Project Lead | linkedin.com/in/veeraiot |
| [Mohammed Saqeeb Shariff](https://github.com/mdsaqeeb) | Core Member | linkedin.com/in/mdsaqeeb |

**Maintainer and Contributor Relationship**

```mermaid
flowchart TD
    CONTRIBUTOR["Community Contributor"]
    GITHUB["GitHub Pull Request\nagainst master branch"]
    LEAD["Mr-IoT (v33ru)\nProject Lead"]
    CORE["mdsaqeeb\nCore Member"]
    MASTER["master branch\nREADME.md / docs/"]

    CONTRIBUTOR -->|"opens PR"| GITHUB
    GITHUB -->|"reviewed by"| LEAD
    GITHUB -->|"reviewed by"| CORE
    LEAD -->|"merges"| MASTER
    CORE -->|"merges"| MASTER
```

Sources: [CONTRIBUTING.md:32-36]()

---

## Contributor Acknowledgements

Contributors who have submitted accepted changes are listed in [CONTRIBUTING.md:44-56](). Current acknowledged contributors:

| # | Contributor |
|---|-------------|
| 1 | Besim ALTINOK ([besimaltnok](https://github.com/besimaltnok)) |
| 2 | David Sopas ([dsopas](https://github.com/dsopas)) |
| 3 | Josiah Bruner ([JosiahOne](https://github.com/JosiahOne)) |
| 4 | Thomas ([thom-s](https://github.com/thom-s)) |
| 5 | Ajmal Aboobacker ([B3EF](https://github.com/B3EF)) |
| 6 | RDxR10 ([RDxR10](https://github.com/RDxR10)) |
| 7 | 9lyph ([9lyph](https://github.com/9lyph)) |
| 8 | Naimul Islam ([NaimulIslam9m](https://github.com/NaimulIslam9m)) |
| 9 | beyefendi ([beyefendi](https://github.com/beyefendi)) |
| 10 | Kartheek Lade ([KartheekLade](https://github.com/KartheekLade)) |

Submitting an accepted contribution gets you added to this list. See [CONTRIBUTING.md:57]().

Sources: [CONTRIBUTING.md:42-57]()

---

## License

The repository is published under the MIT License. The full text is in [LICENSE:1-21]().

Key terms:

| Term | Detail |
|------|--------|
| License type | MIT |
| Copyright holder | Mr-IoT (2023) |
| Permissions | Use, copy, modify, merge, publish, distribute, sublicense, sell |
| Condition | Copyright notice and permission notice must be included in all copies |
| Warranty | None — provided "as is" without warranty of any kind |

The MIT License is a permissive open-source license. It imposes no restrictions on using the curated content or derivative works, provided the copyright notice in [LICENSE:3]() is preserved.

Sources: [LICENSE:1-21]()

---

