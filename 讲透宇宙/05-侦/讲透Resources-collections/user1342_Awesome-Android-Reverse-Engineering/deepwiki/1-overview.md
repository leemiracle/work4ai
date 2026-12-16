<!-- source: DeepWiki mcp.deepwiki.com · repo user1342/Awesome-Android-Reverse-Engineering · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/cover.gif](assets/cover.gif)
- [assets/cover.png](assets/cover.png)

</details>



This page describes the purpose, structure, and content organization of the **Awesome Android Reverse Engineering** repository. It is intended as an entry point for new visitors and contributors. For practical navigation tips, see [How to Use This List](#1.1). For a full index of resource categories, see [Resource Categories](#2). For contributing guidelines, see [Contributing](#3).

---

## Purpose

**Awesome Android Reverse Engineering** is a community-maintained, curated reference list targeting practitioners who analyze Android applications, systems, and components. Its primary artifact is [`README.md`](README.md:1-184)(), which aggregates training material, tools, documentation, CTF challenges, and defensive techniques into a single navigable document.

The repository follows the "awesome list" convention: content is organized by category, notable entries are marked with a `☆` quality marker, and the list is maintained via pull requests from the community.

> **License:** MIT — Copyright (c) 2023 James Stevenson. See [`LICENSE`](LICENSE:1-21)().

---

## Repository Structure

The repository consists of two logical layers: the **curated content** (the list itself) and the **automation tooling** that maintains it.

**Repository layout summary:**

| Path | Role |
|---|---|
| `README.md` | Primary artifact — the curated list |
| `assets/cover.gif`, `assets/cover.png` | Visual branding displayed at the top of the README |
| `LICENSE` | MIT license |
| `.github/CONTRIBUTING.md` | Contribution guidelines |
| `.github/CODE_OF_CONDUCT.md` | Community standards |
| `.github/SECURITY.md` | Vulnerability disclosure policy |
| `.github/workflows/Repo-Generator.yaml` | Manually triggered maintenance workflow |
| `.github/py_repo_tools/` | Python and shell maintenance scripts |
| `.github/py_repo_tools/repo_config.json` | Configuration driving text-replacement scripts |
| `.github/ISSUE_TEMPLATE/` | Bug report and feature request templates |
| `.github/pull_request_template.md` | PR checklist template |

Sources: [`README.md:1-10`](README.md:1-10)(), [`LICENSE:1-5`](LICENSE:1-5)()

---

**Diagram: Top-Level Repository Structure**

```mermaid
graph TD
    subgraph "Core Content"
        README["README.md\n(curated list)"]
        COVER["assets/cover.gif\nassets/cover.png"]
    end

    subgraph "Governance"
        COC[".github/CODE_OF_CONDUCT.md"]
        CONTRIB[".github/CONTRIBUTING.md"]
        SEC[".github/SECURITY.md"]
        LICENSE["LICENSE (MIT)"]
    end

    subgraph "Automation"
        WF[".github/workflows/Repo-Generator.yaml"]
        SCRIPTS[".github/py_repo_tools/"]
        CFG[".github/py_repo_tools/repo_config.json"]
    end

    subgraph "Issue & PR Templates"
        BUG[".github/ISSUE_TEMPLATE/bug_report.yaml"]
        FEAT[".github/ISSUE_TEMPLATE/feature_request.yaml"]
        PR[".github/pull_request_template.md"]
    end

    README --> COVER
    WF --> SCRIPTS
    SCRIPTS --> CFG
    SCRIPTS -->|"modifies"| README
    SCRIPTS -->|"modifies"| COC
    SCRIPTS -->|"modifies"| SEC
```

Sources: [`README.md:1-6`](README.md:1-6)(), [`LICENSE:1-3`](LICENSE:1-3)()

---

## Content Organization

The `README.md` is divided into eight top-level categories. Each category may have sub-categories. The `☆` symbol in the list flags entries that are considered particularly current and high-quality.

**Diagram: README.md Category Hierarchy**

```mermaid
graph TD
    ROOT["README.md\nAwesome Android Reverse Engineering"]

    ROOT --> TRAINING["Training"]
    ROOT --> TOOLS["Tools"]
    ROOT --> RESOURCES["Resources"]
    ROOT --> CTFS["CTFs and CrackMes"]
    ROOT --> MISC["Misc"]
    ROOT --> OBFUSC["Obfuscation and Anti-Reversing"]
    ROOT --> FIRMWARE["Firmware and Kernel Analysis"]
    ROOT --> CLOUD["Cloud API and Web Services Reversing"]

    TRAINING --> COURSES["Courses and Material"]
    TRAINING --> VIDEOS["Videos"]
    TRAINING --> BOOKS["Books"]

    TOOLS --> STATIC["Static Analysis Tools"]
    TOOLS --> DYNAMIC["Dynamic Analysis Tools"]
    TOOLS --> DECOMPILERS["Decompilers"]
    TOOLS --> MALWARE["Malware Analysis"]

    STATIC --> DEOBFUSC["De-Obfuscation"]

    DYNAMIC --> NETWORKING["Networking"]
    DYNAMIC --> INSTRUMENTATION["Dynamic Instrumentation"]

    RESOURCES --> DOCS["Documentation"]
    RESOURCES --> CASES["Case Studies"]

    OBFUSC --> OBFTOOLS["Obfuscation Tools"]
    OBFUSC --> ANTIRE["Anti-Reversing Techniques"]
```

Sources: [`README.md:27-44`](README.md:27-44)()

---

**Category reference table:**

| Category | Sub-categories | Wiki Page |
|---|---|---|
| Training | Courses and Material, Videos, Books | [Training](#2.1) |
| Tools — Static Analysis | De-Obfuscation | [Static Analysis Tools](#2.2.1) |
| Tools — Dynamic Analysis | Networking, Dynamic Instrumentation | [Dynamic Analysis Tools](#2.2.2) |
| Tools — Decompilers | — | [Decompilers](#2.2.3) |
| Tools — Malware Analysis | — | [Malware Analysis Tools](#2.2.4) |
| Resources | Documentation, Case Studies | [Reference Resources](#2.3) |
| CTFs and CrackMes | — | [CTFs and CrackMes](#2.4) |
| Obfuscation & Anti-Reversing | Obfuscation Tools, Anti-Reversing Techniques | [Obfuscation and Anti-Reversing](#2.5) |
| Firmware & Kernel Analysis | — | [Firmware and Kernel Analysis](#2.6) |
| Misc / Cloud API & Web Services Reversing | — | [Miscellaneous and Cloud API Reversing](#2.7) |

Sources: [`README.md:27-184`](README.md:27-184)()

---

## Automation Layer

A thin automation layer, separate from the list content, performs periodic housekeeping. It is driven by a manually triggered GitHub Actions workflow and a set of Python/shell scripts. The shared configuration for text substitution is stored in `.github/py_repo_tools/repo_config.json`.

For a full description of each script and workflow step, see [Repository Automation](#4).

**Diagram: Automation Data Flow (script-to-file)**

```mermaid
flowchart LR
    CFG["repo_config.json"]

    CFG --> RL["replace_repo_links.py"]
    CFG --> RC["replace_code_of_conduct_info.py"]
    CFG --> RS["replace_security_policy_email.py"]

    RL -->|"reads + writes"| README["README.md"]
    RC -->|"reads + writes"| COC["CODE_OF_CONDUCT.md"]
    RS -->|"reads + writes"| SEC["SECURITY.md"]

    GHAPI["GitHub Repository API"] --> GI["generate_index_file.py"]
    README -->|"reads"| GI
    GI -->|"writes"| INDEX["index.html"]

    WF["Repo-Generator.yaml\n(workflow_dispatch)"] --> RL
    WF --> RC
    WF --> RS
    WF --> GI
    WF --> TOC["npx markdown-toc-gen\n(updates README.md ToC)"]
    WF --> IMG["optimize-images\n(compresses assets/)"]
    WF --> DL["github_downloader.sh"]
```

Sources: [`README.md:178-183`](README.md:178-183)()

---

## Branding

The README header displays an animated cover image via [`assets/cover.gif`](README.md:3)(). A static version is stored in `assets/cover.png`. Both were created by James Stevenson using Canva (see PNG metadata in `assets/cover.png`).

---

## License

The repository is released under the **MIT License**. The full text is in [`LICENSE`](LICENSE:1-21)(). In summary: the software and content may be used, copied, modified, and distributed freely, provided the copyright notice is retained. There is no warranty of any kind.

Sources: [`LICENSE:1-21`](LICENSE:1-21)(), [`README.md:181-183`](README.md:181-183)()

---

