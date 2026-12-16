# Page: Overview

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

# Page: How to Use This List

# How to Use This List

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/cover.png](assets/cover.png)

</details>



This page describes the practical mechanics of navigating the curated resource list in `README.md`. It covers search techniques, the quality marker convention, the category hierarchy, and how entries are formatted. For an overview of what topics the list covers and the repository's purpose, see [Overview](#1). For detailed descriptions of each category's contents, see [Resource Categories](#2).

---

## Purpose and Scope

The list is a single-file, human-navigable document (`README.md`) containing categorized links to Android reverse engineering resources. There is no database, search index, or application layer — navigation is performed directly within the rendered Markdown file using browser or editor search and the embedded table of contents.

---

## Navigation Methods

There are two primary ways to locate entries in the list.

### 1. Keyword Search

Press `Ctrl+F` (or `Cmd+F` on macOS) in your browser or editor to open an in-page search. This works against the full rendered text of `README.md`, including tool names, descriptions, and category headings.

Effective search terms include:
- Tool or framework names (e.g., `Frida`, `JADX`, `Apktool`)
- Technology terms (e.g., `DEX`, `Smali`, `JNI`, `SELinux`)
- Task-oriented keywords (e.g., `decompile`, `intercept`, `obfuscat`, `malware`)

### 2. Table of Contents

The list contains an anchor-linked table of contents at the top of `README.md`. Each entry is a hyperlink that jumps directly to the corresponding section heading.

[README.md:27-44]()

**Table of contents structure:**

```mermaid
graph TD
    TOC["README.md Table of Contents"]

    TOC --> Training["Training"]
    TOC --> Tools["Tools"]
    TOC --> Resources["Resources"]
    TOC --> CTFs["CTFs and CrackMes"]
    TOC --> Misc["Misc"]
    TOC --> Obfusc["Obfuscation and Anti-Reversing"]
    TOC --> Firmware["Firmware and Kernel Analysis"]
    TOC --> Cloud["Cloud API and Web Services Reversing"]

    Training --> Courses["Courses and Material"]
    Training --> Videos["Videos"]
    Training --> Books["Books"]

    Tools --> Static["Static Analysis Tools"]
    Tools --> Dynamic["Dynamic Analysis Tools"]
    Tools --> Decompilers["Decompilers"]
    Tools --> Malware["Malware Analysis"]

    Static --> DeObfusc["De-Obfuscation"]
    Dynamic --> Networking["Networking"]
    Dynamic --> Instrumentation["Dynamic Instrumentation"]

    Resources --> Docs["Documentation"]
    Resources --> Cases["Case Studies"]
```

Sources: [README.md:27-44]()

---

## The ☆ Quality Marker

Some entries in the list are prefixed with a `☆` symbol. This marker indicates resources that are considered both **high quality** and **up-to-date** by the maintainers.

[README.md:24-25]()

The marker appears inline in the entry's link text, for example:

```
- [☆ JADX](https://github.com/skylot/jadx) - Decompiles APKs into Java source code.
```

The following table lists all ☆-marked entries and their categories:

| Entry | Category |
|---|---|
| Maddie Stone's Android RE Training | Training → Courses and Material |
| Android Internals: A Confectioner's Cookbook | Training → Books |
| Mobile Offensive Security Pocket Guide | Training → Books |
| imjtool | Tools → Static Analysis |
| APK Dependency Graph | Tools → Static Analysis |
| Obfu[DE]scate | Tools → Static Analysis → De-Obfuscation |
| Burp Suite | Tools → Dynamic Analysis → Networking |
| Frida | Tools → Dynamic Analysis → Dynamic Instrumentation |
| Objection | Tools → Dynamic Analysis → Dynamic Instrumentation |
| FriDump | Tools → Dynamic Analysis → Dynamic Instrumentation |
| Binder Trace | Tools → Dynamic Analysis → Dynamic Instrumentation |
| JADX | Tools → Decompilers |
| Apktool | Tools → Decompilers |
| Ghidra | Tools → Decompilers |
| APKLab | Tools → Decompilers → Additional Decompilers |
| UnCrackable Mobile Apps | CTFs and CrackMes |

Sources: [README.md:49-127](), [README.md:149]()

---

## Entry Format

Each entry in the list follows a consistent Markdown list-item format:

```
- [☆] [Tool or Resource Name](URL) - One-sentence description.
```

- The `☆` prefix is optional and appears only on highlighted entries.
- The link text is the canonical name of the tool or resource.
- The description is a single sentence summarising the primary function or scope.

Some sub-categories use bold headings (e.g., `**Networking:**`, `**Dynamic Instrumentation:**`) to group related entries within a parent category, rather than promoting them to full `###` heading level. These groupings are navigable via `Ctrl+F` but do not appear as individual anchors in the table of contents.

Sources: [README.md:89-108]()

---

## Category-to-Audience Mapping

The categories are organised to match common Android RE workflows. The diagram below maps reader intent to the relevant `README.md` section.

```mermaid
flowchart LR
    Learner["New to Android RE"] --> Training["## Training\n(Courses, Videos, Books)"]
    Learner --> CTFs["## CTFs and CrackMes"]

    Analyst["Analysing an APK"] --> Static["### Static Analysis Tools"]
    Analyst --> Decompilers["### Decompilers"]
    Analyst --> Dynamic["### Dynamic Analysis Tools"]

    MalwareRE["Malware researcher"] --> MalwareTools["### Malware Analysis"]
    MalwareRE --> Cases["### Case Studies"]

    NetworkRE["Network traffic analysis"] --> Networking["#### Networking"]
    NetworkRE --> Cloud["## Cloud API and Web Services Reversing"]

    AppDev["App developer / defender"] --> Obfusc["## Obfuscation and Anti-Reversing"]

    FirmwareRE["Firmware / kernel analyst"] --> Firmware["## Firmware and Kernel Analysis"]

    Reference["Looking for reference material"] --> Docs["### Documentation"]
    Reference --> Misc["## Misc"]
```

Sources: [README.md:46-183]()

---

## File Structure Reference

The list lives entirely in `README.md`. The diagram below maps the navigational constructs described on this page to their precise locations in the file.

```mermaid
flowchart TD
    subgraph READMEmd["README.md"]
        HowToUse["Lines 24-25\n# How to Use\n(search + star description)"]
        TOCBlock["Lines 27-44\n# Contents\n(anchor links)"]
        TrainingSection["Lines 46-66\n## Training"]
        ToolsSection["Lines 68-132\n## Tools"]
        ResourcesSection["Lines 134-146\n## Resources"]
        CTFsSection["Lines 148-153\n## CTFs and CrackMes"]
        MiscSection["Lines 155-159\n## Misc"]
        ObfuscSection["Lines 161-169\n## Obfuscation and Anti-Reversing"]
        FirmwareSection["Lines 171-175\n## Firmware and Kernel Analysis"]
    end

    HowToUse --> TOCBlock
    TOCBlock --> TrainingSection
    TOCBlock --> ToolsSection
    TOCBlock --> ResourcesSection
    TOCBlock --> CTFsSection
    TOCBlock --> MiscSection
    TOCBlock --> ObfuscSection
    TOCBlock --> FirmwareSection
```

Sources: [README.md:1-183]()

---

# Page: Resource Categories

# Resource Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/cover.png](assets/cover.png)

</details>



This page is a concise index of every top-level category and sub-category present in `README.md`. Each entry includes a one-sentence description and a link to its detailed sub-page. For information on how to navigate the list effectively (search shortcuts, the ☆ quality marker), see [How to Use This List](#1.1). For repository automation and tooling that maintains the list, see [Repository Automation](#4).

---

## Category Map

The entire content taxonomy of `README.md` is structured as follows:

**Category Hierarchy in README.md**

```mermaid
graph TD
    ROOT["README.md\n(Awesome Android Reverse Engineering)"]

    ROOT --> TRAINING["## Training\n(page 2.1)"]
    ROOT --> TOOLS["## Tools\n(page 2.2)"]
    ROOT --> RESOURCES["## Resources\n(page 2.3)"]
    ROOT --> CTFS["## CTFs and CrackMes\n(page 2.4)"]
    ROOT --> OBFUSC["## Obfuscation & Anti-Reversing\n(page 2.5)"]
    ROOT --> FIRMWARE["## Firmware & Kernel Analysis\n(page 2.6)"]
    ROOT --> MISC["## Misc\n(page 2.7)"]
    ROOT --> CLOUD["## Cloud API & Web Services Reversing\n(page 2.7)"]

    TRAINING --> COURSES["### Courses and Material"]
    TRAINING --> VIDEOS["### Videos"]
    TRAINING --> BOOKS["### Books"]

    TOOLS --> STATIC["### Static Analysis Tools"]
    TOOLS --> DYNAMIC["### Dynamic Analysis Tools"]
    TOOLS --> DECOMPILERS["### Decompilers"]
    TOOLS --> MALWARE["### Malware Analysis"]

    STATIC --> DEOBFUSC["#### De-Obfuscation"]
    DYNAMIC --> NETWORKING["**Networking**"]
    DYNAMIC --> INSTRUMENTATION["**Dynamic Instrumentation**"]

    RESOURCES --> DOCS["### Documentation"]
    RESOURCES --> CASES["### Case Studies"]

    OBFUSC --> OBFTOOLS["**Obfuscation Tools**"]
    OBFUSC --> ANTIRE["**Anti-Reversing Techniques**"]
```

Sources: [README.md:27-44]()

---

## Top-Level Category Index

| Category | Sub-categories | One-sentence description | Detail page |
|---|---|---|---|
| **Training** | Courses and Material, Videos, Books | Learning resources for Android RE, from structured courses to reference books. | [2.1](#2.1) |
| **Tools → Static Analysis** | De-Obfuscation | Tools that inspect APKs, DEX files, and binaries without executing them. | [2.2.1](#2.2.1) |
| **Tools → Dynamic Analysis** | Networking, Dynamic Instrumentation | Tools that interact with running apps, intercept traffic, and instrument at runtime. | [2.2.2](#2.2.2) |
| **Tools → Decompilers** | Additional Decompilers | Tools that translate DEX/APK/binary artifacts back to human-readable source or pseudo-code. | [2.2.3](#2.2.3) |
| **Tools → Malware Analysis** | — | Tools focused on automated detection and behavioral analysis of malicious APKs. | [2.2.4](#2.2.4) |
| **Resources → Documentation** | — | Official docs, open APK repositories, and Android source search tools. | [2.3](#2.3) |
| **Resources → Case Studies** | — | Published write-ups of real-world Android RE investigations. | [2.3](#2.3) |
| **CTFs and CrackMes** | — | Challenge apps and competitions designed to exercise RE skills. | [2.4](#2.4) |
| **Obfuscation & Anti-Reversing** | Obfuscation Tools, Anti-Reversing Techniques | Tools and techniques that protect apps from analysis; relevant for both offense and defense. | [2.5](#2.5) |
| **Firmware & Kernel Analysis** | — | Tools for unpacking firmware images and analyzing Android kernel components. | [2.6](#2.6) |
| **Misc** | — | Utility tools that support an Android RE workflow but do not fit other categories. | [2.7](#2.7) |
| **Cloud API & Web Services Reversing** | — | Resources for reversing the network-facing APIs that Android apps communicate with. | [2.7](#2.7) |

Sources: [README.md:27-44](), [README.md:46-184]()

---

## Mapping README Sections to File Anchors

The table below maps each human-readable category name to its Markdown anchor in `README.md`, as generated by the table of contents at [README.md:27-44]().

**README.md Section Anchors**

```mermaid
graph LR
    subgraph "README.md ToC (lines 27-44)"
        A["#training"]
        B["#courses-and-material"]
        C["#videos"]
        D["#books"]
        E["#tools"]
        F["#static-analysis-tools"]
        G["#dynamic-analysis-tools"]
        H["#decompilers"]
        I["#malware-analysis"]
        J["#resources"]
        K["#documentation"]
        L["#case-studies"]
        M["#ctfs-and-crackmes"]
        N["#misc"]
        O["#obfuscation--anti-reversing"]
        P["#firmware--kernel-analysis"]
        Q["#cloud-api--web-services-reversing"]
    end

    A --> B
    A --> C
    A --> D
    E --> F
    F --> F1["#### De-Obfuscation\n(inline sub-section, line 83)"]
    E --> G
    G --> G1["**Networking**\n(inline, line 94)"]
    G --> G2["**Dynamic Instrumentation**\n(inline, line 100)"]
    E --> H
    H --> H1["**Additional Decompilers**\n(inline, line 119)"]
    E --> I
    J --> K
    J --> L
    O --> O1["**Obfuscation Tools**\n(inline, line 162)"]
    O --> O2["**Anti-Reversing Techniques**\n(inline, line 166)"]
```

Sources: [README.md:27-44](), [README.md:83](), [README.md:94](), [README.md:100](), [README.md:119](), [README.md:162](), [README.md:166]()

---

## Sub-category Descriptions

### Training — [2.1](#2.1)

Three sub-categories covering structured learning material.

| Sub-category | Description | Lines in README |
|---|---|---|
| Courses and Material | Online courses and ARM assembly tutorials | [README.md:48-51]() |
| Videos | YouTube channels and video walkthroughs | [README.md:52-56]() |
| Books | Printed and digital references on Android internals, ARM, and security | [README.md:57-67]() |

---

### Tools — [2.2](#2.2)

Four primary tool sub-categories, two of which contain inline sub-groups.

| Sub-category | Inline groups | Lines in README |
|---|---|---|
| Static Analysis Tools | De-Obfuscation | [README.md:70-88]() |
| Dynamic Analysis Tools | Networking; Dynamic Instrumentation | [README.md:89-108]() |
| Decompilers | Additional Decompilers | [README.md:109-128]() |
| Malware Analysis | — | [README.md:129-133]() |

---

### Resources — [2.3](#2.3)

| Sub-category | Description | Lines in README |
|---|---|---|
| Documentation | Official Android security docs, APK repositories, open source search | [README.md:136-141]() |
| Case Studies | Published reverse-engineering post-mortems and vulnerability reports | [README.md:143-147]() |

---

### CTFs and CrackMes — [2.4](#2.4)

A flat list of challenge apps and competition resources. [README.md:148-154]()

---

### Misc — [2.7](#2.7)

Utility tools (ADB shell, APK signing, tamper detection demos) that support an RE workflow without fitting narrower categories. [README.md:155-160]()

---

### Obfuscation & Anti-Reversing — [2.5](#2.5)

Two inline groups: tools that apply obfuscation (ProGuard, R8, DexGuard) and techniques/libraries that detect or resist analysis at runtime. [README.md:161-170]()

---

### Firmware & Kernel Analysis — [2.6](#2.6)

Tools for binary-level analysis of firmware images and Android kernel exploit research. [README.md:171-176]()

---

### Cloud API & Web Services Reversing — [2.7](#2.7)

Resources for analyzing the server-side APIs consumed by Android applications. This category appears in `README.md` but does not yet have its own heading entry in the file's table of contents at [README.md:27-44]().

---

## Resource Count by Category

The diagram below summarises how many distinct entries appear in each top-level category, derived directly from `README.md`.

**Entry Counts per README.md Category**

```mermaid
graph LR
    subgraph "README.md resource counts"
        T["Training\n14 entries"]
        ST["Static Analysis\n11 entries\n(incl. 4 De-Obfuscation)"]
        DY["Dynamic Analysis\n11 entries\n(incl. 5 Networking,\n7 Instrumentation)"]
        DC["Decompilers\n17 entries\n(incl. 8 Additional)"]
        MA["Malware Analysis\n3 entries"]
        RE["Resources\n8 entries\n(5 Docs, 3 Case Studies)"]
        CT["CTFs & CrackMes\n5 entries"]
        OB["Obfuscation & Anti-Reversing\n6 entries\n(3 Tools, 3 Techniques)"]
        FW["Firmware & Kernel\n4 entries"]
        MI["Misc\n4 entries"]
    end
```

Sources: [README.md:46-184]()

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/cover.png](assets/cover.png)

</details>



This page documents all training resources listed in the `## Training` section of [README.md:46-66](). It covers three sub-categories: Courses and Study Material, Videos, and Books. These resources are aimed at practitioners learning Android reverse engineering, from beginners studying assembly up to experienced analysts examining malware. For tools used in practice rather than learning, see [Tools](#2.2). For challenge-based practice environments, see [CTFs and CrackMes](#2.4).

---

## Position in the README

The `Training` section is the first major category in the README's content taxonomy.

**Diagram: Training section location in README.md**

```mermaid
graph TD
    README["README.md"]
    README --> TRAINING["## Training\n[README.md:46]"]
    README --> TOOLS["## Tools\n[README.md:68]"]
    README --> RESOURCES["## Resources\n[README.md:134]"]
    README --> CTFS["## CTFs and CrackMes\n[README.md:148]"]

    TRAINING --> COURSES["### Courses and Material\n[README.md:48-50]"]
    TRAINING --> VIDEOS["### Videos\n[README.md:52-55]"]
    TRAINING --> BOOKS["### Books\n[README.md:57-66]"]
```

Sources: [README.md:27-45]()

---

## Sub-Category Overview

| Sub-Category | README anchor | Entry count | Primary audience |
|---|---|---|---|
| Courses and Material | `#courses-and-material` | 2 | Beginners to intermediate |
| Videos | `#videos` | 3 | Beginners to intermediate |
| Books | `#books` | 9 | Beginner through advanced |

Sources: [README.md:28-31](), [README.md:48-66]()

---

## Courses and Study Material

Listed at [README.md:48-50]().

| Resource | ☆ | Description |
|---|---|---|
| Maddie Stone's Android Reverse Engineering Training | ☆ | Comprehensive online training on Android RE by Maddie Stone; covers static and dynamic analysis of Android applications end-to-end |
| Introduction to Assembly from Azeria Labs | | ARM assembly fundamentals: data types, registers, the ARM instruction set, and memory instructions |

The `☆` marker is the repository's quality indicator, applied throughout the README to signal especially current and well-regarded entries. See [How to Use This List](#1.1) for its full meaning.

Sources: [README.md:49-50]()

---

## Videos

Listed at [README.md:52-55]().

| Resource | Description |
|---|---|
| Kristina Balaam Android Reverse Engineering (`@chmodxx`) | Video series covering reverse engineering basics and Android malware analysis |
| LaurieWired Android Reverse Engineering videos (`@lauriewired`) | YouTube channel focused on Android reverse engineering concepts and walkthroughs |
| Using Frida To Modify Android Games — Mobile Dynamic Instrumentation | Hands-on coverage of Frida for dynamic modification of Android games; bridges static understanding and runtime analysis |

The Frida video entry directly complements the Frida tool documented in [Dynamic Analysis Tools](#2.2.2).

Sources: [README.md:53-55]()

---

## Books

Listed at [README.md:57-66]().

**Diagram: Book entries mapped to README lines and topic areas**

```mermaid
graph LR
    BOOKS["### Books\n[README.md:57]"]

    BOOKS --> AI["Android Internals:\nA Confectioner's Cookbook\n[README.md:58] ☆"]
    BOOKS --> BF["Blue Fox: ARM Assembly\nInternals and RE\n[README.md:59]"]
    BOOKS --> ASIQR["Android Software Internals\nQuick Reference\n[README.md:60]"]
    BOOKS --> MOSPG["Mobile Offensive Security\nPocket Guide\n[README.md:61] ☆"]
    BOOKS --> ASI["Android Security Internals\n[README.md:62]"]
    BOOKS --> AMDML["Android Malware Detection\nwith Machine Learning\n[README.md:63]"]
    BOOKS --> AHH["Android Hacker's Handbook\n[README.md:64]"]
    BOOKS --> PRE["Practical Reverse Engineering\n[README.md:65]"]
    BOOKS --> IDAB["The IDA Pro Book\n[README.md:66]"]

    AI --> TOPIC_INTERNALS["Topic: Android Internals"]
    BF --> TOPIC_ARM["Topic: ARM Assembly"]
    ASIQR --> TOPIC_INTERNALS
    MOSPG --> TOPIC_PENTEST["Topic: Mobile Pentesting"]
    ASI --> TOPIC_SECURITY["Topic: Security Architecture"]
    AMDML --> TOPIC_MALWARE["Topic: Malware / ML"]
    AHH --> TOPIC_EXPLOIT["Topic: Exploitation / Forensics"]
    PRE --> TOPIC_ARM
    IDAB --> TOPIC_TOOLS["Topic: IDA Pro Tooling"]
```

Sources: [README.md:57-66]()

| Title | ☆ | Topic Area | Notes |
|---|---|---|---|
| Android Internals: A Confectioner's Cookbook | ☆ | Android OS internals | In-depth exploration of Android's internal architecture |
| Blue Fox: ARM Assembly Internals and Reverse Engineering | | ARM assembly | Foundation for low-level RE on ARM-based Android devices |
| Android Software Internals Quick Reference | | Java & Android system internals | Quick-reference format; useful alongside practical work |
| Mobile Offensive Security Pocket Guide | ☆ | Mobile pentesting | Covers key approaches and tooling for mobile penetration testers |
| Android Security Internals | | Security architecture | Detailed look at Android's security model |
| Android Malware Detection with Machine Learning | | Malware / ML | Covers ML techniques for detecting malicious Android apps |
| Android Hacker's Handbook | | Exploitation & forensics | Deep dive into Android exploitation techniques |
| Practical Reverse Engineering | | ARM assembly / low-level RE | Covers low-level concepts including ARM; not Android-exclusive |
| The IDA Pro Book | | IDA Pro usage | Reference for advanced usage of IDA Pro; relevant to [Decompilers](#2.2.3) |

Sources: [README.md:58-66]()

---

## Topic Coverage Map

This diagram maps each training entry to the skill domains it covers, using the sub-category structure as defined in the README.

**Diagram: Training entries grouped by skill domain**

```mermaid
graph TD
    subgraph "Skill Domain: ARM Assembly"
        BF2["Blue Fox [README.md:59]"]
        PRE2["Practical Reverse Engineering [README.md:65]"]
        AZ["Azeria Labs Assembly [README.md:50]"]
    end

    subgraph "Skill Domain: Android Internals"
        AI2["Android Internals Cookbook [README.md:58] ☆"]
        ASIQR2["Android Software Internals QR [README.md:60]"]
    end

    subgraph "Skill Domain: Security and Pentesting"
        ASI2["Android Security Internals [README.md:62]"]
        MOSPG2["Mobile Offensive Security PG [README.md:61] ☆"]
        AHH2["Android Hacker's Handbook [README.md:64]"]
    end

    subgraph "Skill Domain: Malware Analysis"
        AMDML2["Android Malware Detection with ML [README.md:63]"]
        KB["Kristina Balaam Videos [README.md:53]"]
    end

    subgraph "Skill Domain: Dynamic Instrumentation"
        FRIDA_VID["Frida Game Modification Video [README.md:55]"]
        LW["LaurieWired Videos [README.md:54]"]
    end

    subgraph "Skill Domain: Structured RE Training"
        MS["Maddie Stone Training [README.md:49] ☆"]
    end

    subgraph "Skill Domain: Tooling"
        IDAB2["The IDA Pro Book [README.md:66]"]
    end
```

Sources: [README.md:48-66]()

---

## Quality Markers

The `☆` symbol is applied in [README.md:49](), [README.md:58](), and [README.md:61]() to denote entries the maintainers consider particularly high-quality or up-to-date. Within the Training section, three entries carry this marker:

- **Maddie Stone's Android Reverse Engineering Training** — the primary recommended structured course
- **Android Internals: A Confectioner's Cookbook** — the primary recommended book for OS internals
- **Mobile Offensive Security Pocket Guide** — the primary recommended book for pentesting context

Sources: [README.md:25](), [README.md:49](), [README.md:58](), [README.md:61]()

---

# Page: Tools

# Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/cover.png](assets/cover.png)

</details>



This page introduces the **Tools** section of the Awesome Android Reverse Engineering list. It explains the four-category taxonomy used to organize tools, the reasoning behind that structure, and provides a summary of what each category contains. For detailed per-tool documentation, follow the links to the sub-pages listed under each category below.

This page covers only the **Tools** section of `README.md` [README.md:68-132](). For reference resources, see [Reference Resources](#2.3). For obfuscation and anti-reversing tools (ProGuard, R8, DexGuard), see [Obfuscation and Anti-Reversing](#2.5).

---

## Taxonomy Overview

The Tools section partitions Android reverse engineering tooling along the axis of **when** and **how** analysis is performed:

| Category | Analysis Phase | Primary Artifact Input | Sub-page |
|---|---|---|---|
| Static Analysis | Pre-execution | APK, DEX, ARM binary | [2.2.1](#2.2.1) |
| Dynamic Analysis | Runtime | Running process / network | [2.2.2](#2.2.2) |
| Decompilers | Pre-execution (output-focused) | APK, DEX, class, ELF | [2.2.3](#2.2.3) |
| Malware Analysis | Pre/post-execution (detection-focused) | APK | [2.2.4](#2.2.4) |

**Static Analysis** tools examine an application without executing it, scanning bytecode, binaries, or package structure for vulnerabilities, dependencies, or suspicious patterns.

**Dynamic Analysis** tools operate on a running app or its live network traffic, enabling runtime manipulation, traffic interception, and system-call tracing. This category is further split into *Networking* and *Dynamic Instrumentation* sub-groups.

**Decompilers** are a specialised kind of static tool whose primary output is human-readable source code or disassembly — Java, Smali, pseudo-C, or assembly — rather than a vulnerability report.

**Malware Analysis** tools apply detection-oriented techniques (machine learning, sandboxing, static code pattern matching) specifically to identify malicious behaviour.

Sources: [README.md:68-132]()

---

## Category Structure Diagram

**Tools section hierarchy as defined in README.md**

```mermaid
graph TD
    T["Tools\n(README.md:68)"]

    T --> SA["Static Analysis Tools\n(README.md:70-88)"]
    T --> DA["Dynamic Analysis Tools\n(README.md:89-107)"]
    T --> DC["Decompilers\n(README.md:109-127)"]
    T --> MA["Malware Analysis\n(README.md:129-132)"]

    SA --> DEOBF["De-Obfuscation\n(sub-category, README.md:83-87)"]

    DA --> NET["Networking\n(README.md:94-99)"]
    DA --> INSTR["Dynamic Instrumentation\n(README.md:100-107)"]
```

Sources: [README.md:27-36](), [README.md:68-132]()

---

## Tool Inventory by Category

The following tables list every tool in the section as it appears in the README, along with its primary function. The ☆ marker denotes tools flagged in the list as especially high quality or well-maintained.

### Static Analysis Tools

Detailed documentation: [Static Analysis Tools](#2.2.1)

| Tool | ☆ | Primary Function |
|---|---|---|
| QARK | | Automatic APK vulnerability scanning |
| Quark Engine | | Script API platform for mobile security research |
| MobSF | | Static and dynamic APK security testing framework |
| AndroBugs Framework | | APK security issue scanner |
| imjtool | ☆ | Firmware unpacking (vendor-specific formats) |
| Android Studio | | IDE for browsing decompiled app sources |
| APK Dependency Graph | ☆ | Visualises APK class dependency graphs |
| disarm | | CLI ARM-64 instruction parser |
| COVA | | Path constraint computation from user-defined APIs |
| DIS{integrity} | | Root, integrity, and tamper-detection analysis |
| Dexcalibur | | Automated APK analysis and instrumentation |
| **De-Obfuscation** | | |
| Obfu[DE]scate | ☆ | Fuzzy-comparison-based de-obfuscation |
| TinySmaliEmulator | | Minimalist Smali emulator for string decryption |
| simplify | | Android VM and deobfuscator |
| deoptfuscator | | Control-flow de-obfuscation |

Sources: [README.md:70-88]()

### Dynamic Analysis Tools

Detailed documentation: [Dynamic Analysis Tools](#2.2.2)

| Tool | ☆ | Sub-group | Primary Function |
|---|---|---|---|
| Drozer | | Base | Android security testing framework |
| jtrace | | Base | Android system-call tracer (strace-like) |
| sesearch | | Base | SELinux policy query tool |
| AutoDroid | | Base | Mass APK gathering and analysis |
| Burp Suite | ☆ | Networking | Network traffic interception (commercial) |
| Wireshark | | Networking | Network protocol analysis |
| SSLsplit | | Networking | SSL/TLS traffic interception |
| MITMProxy | | Networking | Man-in-the-middle HTTP/S proxy |
| apk-mitm | | Networking | Patches APKs for HTTPS inspection |
| Frida | ☆ | Dynamic Instrumentation | Runtime manipulation toolkit |
| Xposed Framework | | Dynamic Instrumentation | Runtime hooking framework |
| Objection | ☆ | Dynamic Instrumentation | Runtime security control bypass |
| RMS Runtime Mobile Security | | Dynamic Instrumentation | Frida web interface |
| FriDump | ☆ | Dynamic Instrumentation | Frida-based process memory dumper |
| jnitrace | | Dynamic Instrumentation | Frida-based JNI API tracer |
| Binder Trace | ☆ | Dynamic Instrumentation | Android Binder message interceptor/parser |

Sources: [README.md:89-107]()

### Decompilers

Detailed documentation: [Decompilers](#2.2.3)

| Tool | ☆ | Output Format | Notes |
|---|---|---|---|
| JADX | ☆ | Java source | Decompiles APK/DEX directly |
| Procyon | | Java source | Suite of Java decompilation tools |
| Cfr | | Java source | Supports APK input |
| FernFlower | | Java source | Analytical decompiler; basis for IntelliJ |
| Apktool | ☆ | Smali + resources | Decompile/recompile APKs |
| DEX2JAR | | JAR | Converts DEX to JAR for further analysis |
| JDGui | | Java source | GUI viewer for class files |
| IDA Pro | | Disassembly/pseudo-C | Commercial; debugger + disassembler |
| Ghidra | ☆ | Disassembly/pseudo-C | NSA SRE framework; free and open source |
| JEB Decompiler | | Java/DEX | Commercial Android decompiler |
| Radare2 | | Disassembly | RE framework with debugging |
| Androguard | | Python API | Analysis and RE library |
| apk2gold | | Java source | May be outdated |
| AndroidProjectCreator | | Android Studio project | APK to project conversion |
| APK Studio | | Smali + resources | Qt-based APK RE IDE |
| show-java | | Java source | APK/JAR/DEX decompiler |
| APKLab | ☆ | Smali + resources | VS Code extension integrating multiple tools |

Sources: [README.md:109-127]()

### Malware Analysis Tools

Detailed documentation: [Malware Analysis Tools](#2.2.4)

| Tool | Primary Function | Approach |
|---|---|---|
| DroidDetective | ML-based malware classification | Machine learning |
| Cuckoo Droid | Automated malware analysis sandbox | Dynamic sandbox (Cuckoo) |
| androwarn | Static malicious behaviour detection | Static code analysis |

Sources: [README.md:129-132]()

---

## Tool-to-File Mapping Diagram

The following diagram maps high-level tool categories to the exact line ranges in `README.md` where each is defined, so editors can locate and update entries precisely.

**README.md structure for the Tools section**

```mermaid
graph LR
    README["README.md"]

    README --> ToolsH2["## Tools\nline 68"]
    ToolsH2 --> StaticH3["### Static Analysis Tools\nlines 70-82"]
    ToolsH2 --> DeobfH4["#### De-Obfuscation\nlines 83-87"]
    ToolsH2 --> DynamicH3["### Dynamic Analysis Tools\nlines 89-93"]
    ToolsH2 --> NetBold["**Networking**\nlines 94-99"]
    ToolsH2 --> InstrBold["**Dynamic Instrumentation**\nlines 100-107"]
    ToolsH2 --> DecompH3["### Decompilers\nlines 109-118"]
    ToolsH2 --> AddlDecomp["**Additional Decompilers**\nlines 119-127"]
    ToolsH2 --> MalwareH3["### Malware Analysis\nlines 129-132"]
```

Sources: [README.md:68-132]()

---

## Relationship Between Tool Categories and Analysis Workflow

**How the four tool categories fit into a typical Android RE workflow**

```mermaid
flowchart TD
    APK["APK / Binary target"]

    APK --> SA["Static Analysis Tools\n(QARK, MobSF, AndroBugs,\nAPK Dependency Graph, COVA)"]
    APK --> DC["Decompilers\n(JADX, Apktool, Ghidra,\nIDA Pro, DEX2JAR)"]
    APK --> MA["Malware Analysis\n(DroidDetective, androwarn,\nCuckoo Droid)"]

    DC -->|"Smali / Java source"| SA
    DC -->|"readable source"| ANALYST["Analyst"]

    SA -->|"vulnerability report\n/ dependency graph"| ANALYST

    DEVICE["Running device / emulator"]
    APK -->|"install"| DEVICE
    DEVICE --> DA_BASE["Dynamic Analysis - Base\n(Drozer, jtrace, AutoDroid)"]
    DEVICE --> NET["Dynamic Analysis - Networking\n(Burp Suite, Wireshark,\nMITMProxy, SSLsplit, apk-mitm)"]
    DEVICE --> INSTR["Dynamic Analysis - Instrumentation\n(Frida, Objection, Xposed,\nFriDump, jnitrace, Binder Trace)"]

    DA_BASE --> ANALYST
    NET --> ANALYST
    INSTR --> ANALYST
    MA --> ANALYST
```

Sources: [README.md:68-132]()

---

## Notes on Sub-category Placement

Two sub-categories within Tools deserve special mention because their placement may not be immediately obvious:

- **De-Obfuscation** ([README.md:83-87]()) is nested under *Static Analysis Tools* as a fourth-level heading (`####`). This reflects the fact that de-obfuscation is a pre-execution activity that operates on bytecode or Smali, not on a running process. See [Static Analysis Tools](#2.2.1) for full details.

- **Networking** and **Dynamic Instrumentation** ([README.md:94-107]()) are bold-text sub-groups within *Dynamic Analysis Tools*, not separate headings. Both require a running device or emulator and interact with live execution state. See [Dynamic Analysis Tools](#2.2.2) for full details.

Sources: [README.md:83-88](), [README.md:94-107]()

---

# Page: Static Analysis Tools

# Static Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/cover.png](assets/cover.png)

</details>



## Purpose and Scope

This page documents all tools listed under the **Static Analysis Tools** sub-section of the Tools category in the Awesome Android Reverse Engineering README. Static analysis tools examine Android artifacts — APK files, DEX bytecode, Smali code, ARM binaries, and firmware images — without executing them.

For tools that operate on a running process at runtime, see Dynamic Analysis Tools ([2.2.2](#2.2.2)). For tools that reconstruct Java or Smali source from compiled artifacts, see Decompilers ([2.2.3](#2.2.3)). For tools focused specifically on malware detection and classification, see Malware Analysis Tools ([2.2.4](#2.2.4)).

---

## Tool Overview

The static analysis section in the README ([README.md:70-87]()) is split into two groups:

- **General Static Analysis** — 11 tools covering vulnerability scanning, dependency visualization, ARM disassembly, firmware unpacking, path constraint analysis, and tamper-detection inspection.
- **De-Obfuscation** — a named sub-category with 4 tools for reversing code obfuscation in DEX/Smali artifacts.

---

## General Static Analysis Tools

| Tool | ☆ | Primary Function | Artifact Input |
|---|---|---|---|
| QARK (`linkedin/qark`) | | Automated vulnerability scanning | APK / source project |
| Quark Engine (`quark-engine/quark-engine`) | | Script-driven mobile security research APIs | APK / DEX |
| MobSF (`MobSF/Mobile-Security-Framework-MobSF`) | | Static + dynamic app security testing | APK |
| AndroBugs Framework (`AndroBugs/AndroBugs_Framework`) | | Security issue scanning | APK |
| imjtool (`newandroidbook.com/tools/imjtool.html`) | ☆ | Firmware image unpacking | Vendor firmware image |
| Android Studio (`developer.android.com/studio`) | | IDE-based code navigation of decompiled apps | Decompiled source |
| APK Dependency Graph (`alexzaitsev/apk-dependency-graph`) | ☆ | Class dependency graph visualization | APK |
| disarm (`newandroidbook.com/tools/disarm.html`) | | ARM-64 instruction parsing | Native binary |
| COVA (`secure-software-engineering/COVA`) | | Path constraint computation via API tracking | APK / source |
| DIS\{integrity\} (`user1342/DISintegrity`) | | Root, integrity, and tamper detection analysis | APK |
| Dexcalibur (`FrenchYeti/dexcalibur`) | | Automated analysis and hook generation | APK |

Sources: [README.md:71-81]()

---

## Functional Taxonomy

**Diagram: Static Analysis Tools — Functional Groups and Repository Identifiers**

```mermaid
graph TD
  root["README.md §Static Analysis Tools"]

  root --> VulnScan["Vulnerability Scanning"]
  root --> BinaryAnalysis["Binary / Disassembly"]
  root --> DependencyViz["Dependency Visualization"]
  root --> PathAnalysis["Path Constraint Analysis"]
  root --> TamperDetect["Tamper / Integrity Detection"]
  root --> FirmwareUnpack["Firmware Unpacking"]
  root --> IDEAnalysis["IDE-assisted Analysis"]
  root --> DeObfusc["De-Obfuscation\n(sub-category)"]

  VulnScan --> QARK["QARK\nlinkedin/qark"]
  VulnScan --> QuarkEngine["Quark Engine\nquark-engine/quark-engine"]
  VulnScan --> MobSF["MobSF\nMobSF/Mobile-Security-Framework-MobSF"]
  VulnScan --> AndroBugs["AndroBugs Framework\nAndroBugs/AndroBugs_Framework"]

  BinaryAnalysis --> disarm["disarm\nnewandroidbook.com/tools/disarm.html"]

  DependencyViz --> APKDepGraph["APK Dependency Graph\nalexzaitsev/apk-dependency-graph"]
  DependencyViz --> Dexcalibur["Dexcalibur\nFrenchYeti/dexcalibur"]

  PathAnalysis --> COVA["COVA\nsecure-software-engineering/COVA"]

  TamperDetect --> DISintegrity["DIS{integrity}\nuser1342/DISintegrity"]

  FirmwareUnpack --> imjtool["imjtool\nnewandroidbook.com/tools/imjtool.html"]

  IDEAnalysis --> AndroidStudio["Android Studio\ndeveloper.android.com/studio"]

  DeObfusc --> ObfuDEScate["Obfu[DE]scate\nuser1342/Obfu-DE-Scate"]
  DeObfusc --> TinySmali["TinySmaliEmulator\namoulu/TinySmaliEmulator"]
  DeObfusc --> simplify["simplify\nCalebFenton/simplify"]
  DeObfusc --> deoptfuscator["deoptfuscator\nGyoonus/deoptfuscator"]
```

Sources: [README.md:70-87]()

---

## Artifact Input Map

**Diagram: Tools Mapped to Primary Input Artifact**

```mermaid
graph LR
  subgraph "APK"
    QARK["QARK\nlinkedin/qark"]
    MobSF["MobSF\nMobSF/Mobile-Security-Framework-MobSF"]
    AndroBugs["AndroBugs Framework\nAndroBugs/AndroBugs_Framework"]
    APKDepGraph["APK Dependency Graph\nalexzaitsev/apk-dependency-graph"]
    DISintegrity["DIS{integrity}\nuser1342/DISintegrity"]
    Dexcalibur["Dexcalibur\nFrenchYeti/dexcalibur"]
  end

  subgraph "APK or DEX"
    QuarkEngine["Quark Engine\nquark-engine/quark-engine"]
    COVA["COVA\nsecure-software-engineering/COVA"]
    ObfuDEScate["Obfu[DE]scate\nuser1342/Obfu-DE-Scate"]
    deoptfuscator["deoptfuscator\nGyoonus/deoptfuscator"]
  end

  subgraph "Smali or DEX"
    TinySmali["TinySmaliEmulator\namoulu/TinySmaliEmulator"]
    simplify["simplify\nCalebFenton/simplify"]
  end

  subgraph "Native Binary or Firmware"
    imjtool["imjtool\nnewandroidbook.com"]
    disarm["disarm\nnewandroidbook.com"]
  end

  subgraph "Decompiled Source"
    AndroidStudio["Android Studio\ndeveloper.android.com"]
  end
```

Sources: [README.md:70-87]()

---

## Per-Tool Details

### QARK

QARK (Quick Android Review Kit) performs automated static analysis of Android APKs or source projects, scanning for common Android security issues such as insecure `Intent` handling, exposed components in `AndroidManifest.xml`, weak cryptography, and insecure data storage.

- **Input:** APK or Android source project directory
- **Output:** HTML/text vulnerability report
- **Repository:** `linkedin/qark`

Sources: [README.md:71]()

---

### Quark Engine

Quark Engine exposes its analysis primitives as **Quark Script APIs**, enabling researchers to chain together operations such as method call detection, data-flow tracing, and behavior labeling into custom scripts. This makes it more of a programmable analysis platform than a fixed-rule scanner.

- **Input:** APK / DEX
- **Output:** Script-driven JSON or console results
- **Repository:** `quark-engine/quark-engine`

Sources: [README.md:72]()

---

### MobSF (Mobile Security Framework)

MobSF provides a web-based UI for both static and dynamic analysis of Android (and iOS) apps. In its static mode it decompiles the APK, inspects the manifest, analyzes code for security patterns, and produces a scored report. Its dynamic analysis capabilities are covered under page [2.2.2](#2.2.2).

- **Input:** APK (static mode)
- **Output:** Scored security report via web UI
- **Repository:** `MobSF/Mobile-Security-Framework-MobSF`

Sources: [README.md:73]()

---

### AndroBugs Framework

AndroBugs statically scans an APK against a predefined rule set of known Android security weaknesses. Findings are categorized by severity and written to a structured text report. It requires no runtime environment on a device.

- **Input:** APK
- **Output:** Structured severity-ranked vulnerability report
- **Repository:** `AndroBugs/AndroBugs_Framework`

Sources: [README.md:74]()

---

### imjtool ☆

`imjtool` is a command-line firmware unpacking utility from *newandroidbook.com*. It handles images from a range of Android device vendors and container formats. Because it enables inspection of firmware contents without running them, it is categorized here as a static analysis tool.

- **Input:** Vendor firmware image (various formats)
- **Output:** Extracted filesystem or partition contents
- **Source:** `newandroidbook.com/tools/imjtool.html`

Sources: [README.md:75]()

---

### Android Studio

Android Studio, Google's official IDE, is listed here as a static analysis aid: once an APK has been decompiled (e.g., with JADX or Apktool — see page [2.2.3](#2.2.3)), Android Studio can be used to browse, search, and cross-reference the recovered source code.

- **Input:** Decompiled Java / Kotlin source
- **Output:** Interactive IDE-based code navigation
- **Source:** `developer.android.com/studio`

Sources: [README.md:76]()

---

### APK Dependency Graph ☆

APK Dependency Graph generates a visual class-level dependency graph from an APK. This is useful for quickly mapping application architecture, identifying central classes, and finding entry points before performing deeper manual analysis.

- **Input:** APK
- **Output:** Interactive dependency graph visualization
- **Repository:** `alexzaitsev/apk-dependency-graph`

Sources: [README.md:77]()

---

### disarm

`disarm` is a command-line tool from *newandroidbook.com* for parsing and annotating ARM-64 instructions. It can be applied directly to extracted native `.so` libraries from APKs, providing a lightweight alternative to a full disassembler for quick inspection.

- **Input:** ARM-64 binary / raw instruction stream
- **Output:** Annotated instruction listing
- **Source:** `newandroidbook.com/tools/disarm.html`

Sources: [README.md:78]()

---

### COVA

COVA (COndition-Value Analysis) computes logical path constraints in an Android app based on user-specified APIs. It answers questions such as "under what conditions is this API called?" — useful for understanding how security gates (e.g., certificate pinning checks, root detection) are enforced.

- **Input:** APK / annotated source
- **Output:** Path constraint formulas (SMT-style)
- **Repository:** `secure-software-engineering/COVA`

Sources: [README.md:79]()

---

### DIS\{integrity\}

`user1342/DISintegrity` inspects APKs to surface the root detection, integrity verification, and tamper detection mechanisms embedded in the app. It identifies where and how an app protects itself against analysis environments, making it a useful reconnaissance tool before attempting a bypass.

- **Input:** APK
- **Output:** Report of detected integrity/tamper-detection code patterns
- **Repository:** `user1342/DISintegrity`

Sources: [README.md:80]()

---

### Dexcalibur

Dexcalibur scans an APK's DEX content to automatically generate Frida hook scripts for methods of interest. While it produces hooks for use in dynamic analysis (see page [2.2.2](#2.2.2)), the scanning and script-generation phase is a static process applied to the APK before any execution.

- **Input:** APK
- **Output:** Auto-generated Frida hook scripts; call-graph visualization
- **Repository:** `FrenchYeti/dexcalibur`

Sources: [README.md:81]()

---

## De-Obfuscation Sub-Category

The README defines De-Obfuscation as an explicit sub-section under Static Analysis ([README.md:83-87]()). These four tools each target a different class of obfuscation technique applied to Android DEX/Smali code.

| Tool | Obfuscation Type Targeted | Core Technique |
|---|---|---|
| Obfu[DE]scate (`user1342/Obfu-DE-Scate`) | Name obfuscation (ProGuard / R8 / DexGuard) | Fuzzy comparison of signatures and string constants across APK versions |
| TinySmaliEmulator (`amoulu/TinySmaliEmulator`) | String encryption | Smali bytecode emulation to execute decryption routines and recover plaintext |
| simplify (`CalebFenton/simplify`) | General DEX obfuscation | Android virtual machine execution reduces DEX to a simplified, canonical form |
| deoptfuscator (`Gyoonus/deoptfuscator`) | Control-flow obfuscation (opaque predicates) | Control-flow graph normalization to remove artificial branch structures |

The obfuscation tools that *produce* this type of obfuscation (ProGuard, R8, DexGuard) are documented at page [2.5](#2.5).

Sources: [README.md:83-87]()

---

## De-Obfuscation Artifact Flow

**Diagram: De-Obfuscation Tool Chain — Inputs, Tools, and Outputs**

```mermaid
flowchart TD
  APK["APK file\n(obfuscated)"]
  DEX["DEX / Smali bytecode"]

  APK -->|"unpack"| DEX

  DEX -->|"name obfuscation\ne.g. ProGuard output"| ObfuDEScate["Obfu[DE]scate\nuser1342/Obfu-DE-Scate"]
  DEX -->|"encrypted strings\nin Smali methods"| TinySmali["TinySmaliEmulator\namoulu/TinySmaliEmulator"]
  DEX -->|"general obfuscation\ndead code / junk"| simplify["simplify\nCalebFenton/simplify"]
  DEX -->|"control-flow obfuscation\nopaque predicates"| deoptfuscator["deoptfuscator\nGyoonus/deoptfuscator"]

  ObfuDEScate --> IdentMap["Identifier name mapping\n(readable class/method names)"]
  TinySmali --> PlainStrings["Decrypted string constants"]
  simplify --> SimplifiedDEX["Simplified canonical DEX"]
  deoptfuscator --> NormalizedDEX["Normalized control-flow DEX"]
```

Sources: [README.md:83-87]()

---

## Relationship to Adjacent Tool Categories

Static analysis tools are most useful when combined with tools from the sections listed below.

| Adjacent Category | Relationship |
|---|---|
| Decompilers ([2.2.3](#2.2.3)) | JADX, Apktool, etc. convert APK/DEX to readable source that static analysis tools then inspect |
| Dynamic Analysis ([2.2.2](#2.2.2)) | MobSF has a dynamic mode; Dexcalibur generates hooks consumed by Frida at runtime |
| Malware Analysis ([2.2.4](#2.2.4)) | AndroBugs and Quark Engine overlap in capability; dedicated ML-based malware tools are listed there |
| Obfuscation & Anti-Reversing ([2.5](#2.5)) | De-obfuscation tools here directly counteract ProGuard, R8, and DexGuard output documented in 2.5 |

Sources: [README.md:68-132]()

---

# Page: Dynamic Analysis Tools

# Dynamic Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/cover.png](assets/cover.png)

</details>



## Purpose and Scope

This page documents the **Dynamic Analysis Tools** sub-category of the curated list. These tools operate on a running Android system or application — attaching to processes, intercepting traffic, or probing system state at runtime. This is distinct from static analysis (examining artifacts without execution); for static analysis tools, see [2.2.1](#2.2.1). For decompilers, which produce human-readable representations from binary artifacts without executing them, see [2.2.3](#2.2.3).

The dynamic analysis tools in this list are organized into three groups as they appear in [README.md:89-107]():

- **Base tools** — general-purpose dynamic analysis utilities
- **Networking** — traffic capture, proxying, and TLS interception
- **Dynamic Instrumentation** — runtime hooking, tracing, and memory inspection

---

## Tool Taxonomy

**Diagram: Dynamic Analysis Tool Categories**

```mermaid
graph TD
    DA["Dynamic Analysis Tools\n(README.md lines 89-107)"]

    DA --> BASE["Base Tools"]
    DA --> NET["Networking"]
    DA --> INSTR["Dynamic Instrumentation"]

    BASE --> Drozer["Drozer"]
    BASE --> jtrace["jtrace"]
    BASE --> sesearch["sesearch"]
    BASE --> AutoDroid["AutoDroid"]

    NET --> BurpSuite["☆ Burp Suite"]
    NET --> Wireshark["Wireshark"]
    NET --> SSLsplit["SSLsplit"]
    NET --> MITMProxy["MITMProxy"]
    NET --> apkmitm["apk-mitm"]

    INSTR --> Frida["☆ Frida"]
    INSTR --> Xposed["Xposed Framework"]
    INSTR --> Objection["☆ Objection"]
    INSTR --> RMS["RMS Runtime Mobile Security"]
    INSTR --> FriDump["☆ FriDump"]
    INSTR --> jnitrace["jnitrace"]
    INSTR --> BinderTrace["☆ Binder Trace"]
```

Sources: [README.md:89-107]()

---

## Base Dynamic Analysis Tools

These tools provide foundational dynamic analysis capabilities that do not fall exclusively into the networking or instrumentation categories.

| Tool | License | Primary Function | Input / Target |
|------|---------|-----------------|----------------|
| `Drozer` | Open source | Android security testing framework with dynamic analysis features | Running Android device or emulator |
| `jtrace` | Freeware | System call tracer for Android, analogous to `strace` | Running Android processes |
| `sesearch` | Open source (Linux) | Command-line query tool for SELinux policies | SELinux policy files on device |
| `AutoDroid` | Open source | Mass APK gathering and automated analysis | APK files / Google Play |

Sources: [README.md:90-93]()

### Tool Notes

- **`Drozer`** ([README.md:90]()) — Maintained by WithSecure Labs. Operates via an agent installed on the device, allowing testers to interact with IPC interfaces, exported components, and content providers dynamically.
- **`jtrace`** ([README.md:91]()) — Part of the `newandroidbook.com` tool suite. Especially useful for tracing native-level system calls where standard `strace` may not integrate cleanly with Android's runtime environment.
- **`sesearch`** ([README.md:92]()) — A standard Linux tool applicable to Android security work when auditing SELinux policy enforcement on rooted devices.
- **`AutoDroid`** ([README.md:93]()) — Automates the process of gathering and running analysis on APKs at scale. Useful in workflows that feed into other dynamic or static tools.

---

## Networking

These tools intercept, inspect, and manipulate network traffic produced by Android applications.

**Diagram: Networking Tool Positioning by Role**

```mermaid
flowchart LR
    App["Android App\n(target process)"]

    App -->|"HTTPS/TLS"| SSL["SSLsplit\napk-mitm\n(TLS interception / cert patching)"]
    SSL -->|"decrypted HTTP"| Proxy["☆ Burp Suite\nMITMProxy\n(proxy / inspection)"]
    App -->|"raw packets"| Capture["Wireshark\n(packet capture)"]
    Proxy -->|"upstream"| Internet["Remote Server"]
```

Sources: [README.md:94-99]()

| Tool | Type | Key Capability |
|------|------|---------------|
| `Burp Suite` ☆ | Commercial | Full HTTP/S proxy with intercept, replay, scanner |
| `Wireshark` | Open source | Low-level packet capture and protocol dissection |
| `SSLsplit` | Open source | Transparent SSL/TLS man-in-the-middle proxy |
| `MITMProxy` | Open source | Python-based HTTP/S proxy with scripting support |
| `apk-mitm` | Open source | Patches APK to disable certificate pinning for HTTPS inspection |

Sources: [README.md:95-99]()

### Tool Notes

- **`Burp Suite`** ([README.md:95]()) — The ☆ marker in the list indicates this is considered a particularly great and up-to-date resource. Acts as an intercepting proxy; Android must be configured to route traffic through it and trust its CA certificate.
- **`apk-mitm`** ([README.md:99]()) — Automates patching of an APK's `network_security_config.xml` and manifest to allow user-installed CA certificates, removing the need to manually decompile and repackage the APK to perform HTTPS inspection.
- **`SSLsplit`** ([README.md:97]()) — Operates at the transport layer; suitable for non-HTTP protocols using TLS.
- **`MITMProxy`** ([README.md:98]()) — Supports scripting interception logic in Python, making it useful for automated traffic manipulation.

---

## Dynamic Instrumentation

These tools attach to or modify the behavior of a running Android process without requiring source code access.

**Diagram: Frida Ecosystem and Tool Relationships**

```mermaid
graph TD
    Frida["☆ Frida\n(core engine: frida-server on device,\nfrida-tools on host)"]

    Frida --> Objection["☆ Objection\n(sensepost/objection)\nBuilt on Frida;\nruntime security bypass CLI"]
    Frida --> RMS["RMS Runtime Mobile Security\n(m0bilesecurity/RMS-Runtime-Mobile-Security)\nFrida web UI"]
    Frida --> FriDump["☆ FriDump\n(Nightbringer21/fridump)\nMemory dump via Frida API"]
    Frida --> jnitrace["jnitrace\n(chame1eon/jnitrace)\nJNI API call tracer"]

    Xposed["Xposed Framework\n(runtime hook via ART)"] --> Hooking["App behavior modification\nat runtime"]

    BinderTrace["☆ Binder Trace\n(foundryzero/binder-trace)\nIndependent: intercepts\nBinder IPC messages"]
```

Sources: [README.md:100-107]()

| Tool | ☆ | Depends On | Primary Function |
|------|---|-----------|-----------------|
| `Frida` | ☆ | `frida-server` (device) | Runtime code injection and hooking via JavaScript API |
| `Xposed Framework` | — | Rooted device + ART | Module-based hooking of app and framework methods |
| `Objection` | ☆ | Frida | CLI tool for bypassing SSL pinning, root detection, and app security controls |
| `RMS Runtime Mobile Security` | — | Frida | Web-based GUI frontend for Frida scripts |
| `FriDump` | ☆ | Frida | Dumps memory regions of a running process to disk |
| `jnitrace` | — | Frida | Traces calls to JNI functions (`FindClass`, `GetMethodID`, native bridges) |
| `Binder Trace` | ☆ | Independent | Intercepts and parses Android Binder IPC messages |

Sources: [README.md:100-107]()

### Tool Notes

- **`Frida`** ([README.md:101]()) — The foundation for several other tools in this sub-category. Requires `frida-server` running on the Android device (typically root access needed) and `frida` Python package or CLI on the host.
- **`Objection`** ([README.md:103]()) — Abstracts common reverse engineering tasks into a single CLI. Common operations include bypassing SSL certificate pinning, dumping class information, and listing loaded modules.
- **`FriDump`** ([README.md:105]()) — Iterates through memory maps of a running process via Frida and writes readable segments to files. Useful for recovering decrypted data or packed code from memory.
- **`jnitrace`** ([README.md:106]()) — Specifically targets the JNI boundary, tracing calls between Dalvik/ART bytecode and native `.so` libraries. Useful when analyzing apps with significant native components.
- **`Binder Trace`** ([README.md:107]()) — Targets Android's Binder IPC mechanism. Intercepts and decodes messages between system services and applications, which is useful for understanding inter-process behavior without modifying the app itself.
- **`Xposed Framework`** ([README.md:102]()) — Hooks at the ART (Android Runtime) level by modifying method dispatch. Requires a rooted device with the Xposed framework installed.

---

## Summary: Tool Selection by Analysis Goal

**Diagram: Goal-to-Tool Mapping**

```mermaid
flowchart TD
    Goal["Analysis Goal"]

    Goal --> G1["Intercept HTTPS traffic"]
    Goal --> G2["Trace system calls"]
    Goal --> G3["Hook app methods at runtime"]
    Goal --> G4["Inspect Binder IPC"]
    Goal --> G5["Dump process memory"]
    Goal --> G6["Trace JNI calls"]
    Goal --> G7["Bypass security controls"]
    Goal --> G8["Probe Android components\n(Activities, Content Providers)"]

    G1 --> T1["Burp Suite + apk-mitm\nor MITMProxy + SSLsplit"]
    G2 --> T2["jtrace"]
    G3 --> T3["Frida or Xposed Framework"]
    G4 --> T4["Binder Trace"]
    G5 --> T5["FriDump (via Frida)"]
    G6 --> T6["jnitrace (via Frida)"]
    G7 --> T7["Objection (via Frida)"]
    G8 --> T8["Drozer"]
```

Sources: [README.md:89-107]()

---

## Relationship to Other Tool Categories

- Tools in the **Malware Analysis** category (see [2.2.4](#2.2.4)) such as `Cuckoo Droid` combine dynamic execution with automated reporting.
- **`MobSF`** (listed under Static Analysis, [2.2.1](#2.2.1)) also supports dynamic analysis, making it a cross-category tool.
- Anti-reversing countermeasures such as those listed in [2.5](#2.5) (e.g., `libhooker`, which detects Frida and Xposed) directly oppose the dynamic instrumentation tools documented here.

Sources: [README.md:73](), [README.md:89-107](), [README.md:169]()

---

# Page: Decompilers

# Decompilers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/cover.png](assets/cover.png)

</details>



## Purpose and Scope

This page documents all decompiler tools listed in the `Decompilers` section of the curated list ([README.md:109-128]()). It covers the input formats each tool accepts, the type of output it produces (Java source, Smali, pseudo-C, etc.), and whether it is particularly well-regarded.

Decompilation is a step in a broader static analysis workflow. For tools that perform vulnerability scanning or structural analysis without decompiling to source (e.g., QARK, MobSF, AndroBugs), see [Static Analysis Tools](#2.2.1). For runtime instrumentation tools that hook into running processes, see [Dynamic Analysis Tools](#2.2.2).

---

## Android Artifact Chain

Android apps are distributed as APK files — ZIP archives containing compiled Dalvik bytecode (`.dex`), resources, and a manifest. Decompilers operate at various levels of this artifact chain. The diagram below maps the major file formats to the tools that transform them.

**Diagram: Decompiler Entry Points in the Android Artifact Chain**

```mermaid
flowchart LR
    apk["APK (.apk)"]
    dex["DEX (.dex)"]
    jar["JAR (.jar)"]
    elf[".so (ELF native library)"]

    java_src["Java Source (.java)"]
    smali["Smali bytecode (.smali)"]
    pseudo_c["Pseudo-C / Assembly"]
    analysis_obj["Analysis Objects\n(Python / programmatic)"]
    studio_proj["Android Studio Project"]

    apk -->|"JADX, Cfr,\napk2gold, show-java"| java_src
    apk -->|"Apktool, APK Studio,\nAPKLab"| smali
    apk -->|"Ghidra, Radare2,\nJEB Decompiler"| pseudo_c
    apk -->|"Androguard"| analysis_obj
    apk -->|"AndroidProjectCreator"| studio_proj
    dex -->|"d2j-dex2jar\n(DEX2JAR)"| jar
    jar -->|"JD-GUI, Procyon,\nCfr, FernFlower"| java_src
    elf -->|"IDA Pro, Ghidra,\nRadare2, JEB"| pseudo_c
```

Sources: [README.md:109-128]()

---

## Primary Decompilers

The following tools appear in the main `### Decompilers` listing ([README.md:109-118]()). Tools marked ☆ are flagged as well-regarded and up-to-date by the list maintainers.

| Tool | ☆ | Primary Input | Output Type | License | Notes |
|---|---|---|---|---|---|
| JADX | ☆ | APK, DEX, JAR, AAR | Java source | Open-source | GUI (`jadx-gui`) and CLI; most widely referenced Java decompiler in this list |
| Apktool | ☆ | APK | Smali, decoded XML resources | Open-source | Round-trip capable: decodes and recompiles; essential for patching |
| Ghidra | ☆ | DEX, APK (plugin), ELF, PE | Pseudo-C, assembly | Open-source (NSA) | Full SRE framework; scriptable; supports native `.so` analysis |
| Procyon | | JAR, `.class` | Java source | Open-source | Handles modern Java language features |
| Cfr | | APK, JAR, `.class` | Java source | Open-source | Explicit Android APK support noted in README |
| FernFlower | | JAR, `.class` | Java source | Open-source | Analytical decompiler; engine embedded in IntelliJ IDEA / Android Studio |
| DEX2JAR | | DEX | JAR (`.jar`) | Open-source | Conversion step only; typically followed by JD-GUI or another JAR decompiler |
| JD-GUI | | JAR, `.class` | Java source (display) | Open-source | Read-only graphical viewer; no file export of editable source |
| IDA Pro | | ELF, DEX, APK | Pseudo-C, assembly | Commercial | Industry-standard disassembler and debugger; Hex-Rays plugin for pseudo-C |

Sources: [README.md:109-118]()

---

## Additional Decompilers

These tools are listed under the `Additional Decompilers` sub-group in the README ([README.md:119-128]()).

| Tool | ☆ | Primary Input | Output Type | Notes |
|---|---|---|---|---|
| APKLab | ☆ | APK | Smali, Java source | VS Code extension; wraps JADX and Apktool; workflow integration layer |
| JEB Decompiler | | APK, DEX, ELF | Java source, Smali, pseudo-C | Commercial; strong native code and obfuscation handling |
| Radare2 | | APK, DEX, ELF | Assembly, pseudo-C | Open-source; CLI-focused; scripting via `r2pipe` |
| Androguard | | APK, DEX | Python analysis objects | Open-source; primarily a scripting/analysis library |
| AndroidProjectCreator | | APK | Android Studio project | Open-source; wraps other decompilers for IDE import |
| APK Studio | | APK | Smali, decoded resources | Open-source Qt-based IDE wrapping Apktool |
| show-java | | APK, JAR, DEX | Java source | Open-source Android app; multiple decompiler backends |
| apk2gold | | APK | Java source | Open-source; README notes it may be outdated |

Sources: [README.md:119-128]()

---

## Tool Taxonomy

**Diagram: Decompiler Classification by Output Type and Interface**

```mermaid
graph TD
    subgraph Java_Source["Output: Java Source (.java)"]
        JADX["JADX\n(jadx / jadx-gui)"]
        Procyon["Procyon\n(procyon-decompiler)"]
        Cfr["Cfr"]
        FernFlower["FernFlower\n(fernflower.jar)"]
        JDGUI["JD-GUI"]
        JEB_java["JEB Decompiler"]
        apk2gold["apk2gold"]
        showjava["show-java"]
        APC["AndroidProjectCreator"]
    end

    subgraph Smali_Resources["Output: Smali / Decoded Resources (.smali, res/)"]
        Apktool["Apktool\n(apktool)"]
        APKStudio["APK Studio"]
        APKLab["APKLab\n(VS Code Extension)"]
    end

    subgraph Assembly_PseudoC["Output: Assembly / Pseudo-C"]
        Ghidra["Ghidra\n(ghidraRun)"]
        IDAPro["IDA Pro\n(ida / idat)"]
        Radare2["Radare2\n(r2)"]
        JEB_native["JEB Decompiler\n(native mode)"]
    end

    subgraph Intermediate["Output: JAR or Programmatic Objects"]
        DEX2JAR["DEX2JAR\n(d2j-dex2jar)"]
        Androguard["Androguard\n(Python library)"]
    end
```

Sources: [README.md:109-128]()

---

## Input Format Coverage

The table below maps input artifact types to supported tools based on the README descriptions. A ✓ indicates direct support; a `(+)` indicates support via a conversion step or plugin.

| Tool | APK | DEX | JAR / `.class` | ELF `.so` |
|---|---|---|---|---|
| JADX | ✓ | ✓ | ✓ | |
| Apktool | ✓ | | | |
| Ghidra | ✓ `(+plugin)` | ✓ | ✓ | ✓ |
| DEX2JAR (`d2j-dex2jar`) | | ✓ | | |
| JD-GUI | | | ✓ | |
| Procyon | | | ✓ | |
| Cfr | ✓ | | ✓ | |
| FernFlower | | | ✓ | |
| IDA Pro | | ✓ | | ✓ |
| Radare2 | ✓ | ✓ | | ✓ |
| Androguard | ✓ | ✓ | | |
| APKLab | ✓ | | | |
| APK Studio | ✓ | | | |
| show-java | ✓ | ✓ | ✓ | |
| apk2gold | ✓ | | | |
| JEB Decompiler | ✓ | ✓ | ✓ | ✓ |
| AndroidProjectCreator | ✓ | | | |

Sources: [README.md:109-128]()

---

## Common Tool Combinations

Several tools are routinely used in sequence because they cover different parts of the artifact chain:

| Workflow | Tools Involved | Purpose |
|---|---|---|
| APK → Java source (fast) | `jadx-gui` | Single-tool, GUI-based inspection |
| APK → Smali → repackage | `apktool` | Patching, re-signing modified APK |
| DEX → JAR → Java source | `d2j-dex2jar` → `JD-GUI` or `cfr` | Two-step decompilation for class-level viewing |
| APK → all-in-one IDE | `APKLab` (wraps JADX + Apktool) | VS Code integrated workflow |
| APK → native `.so` analysis | `Ghidra` or `IDA Pro` | Reverse engineering JNI or embedded native libraries |
| APK → scriptable analysis | `androguard` (Python) | Automated or bulk analysis pipelines |

Sources: [README.md:109-128]()

---

## Notes on Well-Regarded Tools

The list uses the ☆ symbol to flag resources that are particularly useful and up-to-date. In this section:

- **JADX** ([README.md:110]()) — The most direct path from APK to readable Java source. Active development, supports modern APK formats.
- **Apktool** ([README.md:114]()) — The standard tool for Smali-level inspection and APK patching.
- **Ghidra** ([README.md:118]()) — The recommended open-source option for native library analysis and full binary reversing.
- **APKLab** ([README.md:127]()) — Recommended for those who prefer an IDE-integrated workflow in VS Code.

Sources: [README.md:109-128]()

---

# Page: Malware Analysis Tools

# Malware Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/cover.png](assets/cover.png)

</details>



## Purpose and Scope

This page documents the three tools listed under the **Malware Analysis** sub-category of the Awesome Android Reverse Engineering curated list ([README.md:129-132]()). These tools are purpose-built for detecting or analyzing malicious behavior in Android applications, and are distinct from general-purpose static and dynamic analysis tools.

- For vulnerability scanners and code analysis tools not specific to malware, see [Static Analysis Tools](#2.2.1).
- For runtime sandboxing, instrumentation, and network interception tools, see [Dynamic Analysis Tools](#2.2.2).
- For an overview of the full tool taxonomy and how these sub-categories relate, see [Tools](#2.2).

---

## Tool Summary

Three tools appear in the Malware Analysis sub-category. They differ significantly in how they approach detection:

| Tool | Primary Technique | Analysis Mode | Input Artifact | Output |
|---|---|---|---|---|
| `DroidDetective` | Machine learning classification | Static | APK | Malware / benign classification |
| `Cuckoo Droid` | Behavioral sandbox execution | Dynamic | APK | Behavioral analysis report |
| `androwarn` | Rule-based static code scanning | Static | APK | Structured warning report |

Sources: [README.md:129-132]()

---

## Tool Taxonomy Placement

The diagram below shows exactly how the Malware Analysis sub-category fits within the Tools section of the README, and maps sub-category names to the three listed tool identifiers.

**Diagram: Malware Analysis Tools in the README Taxonomy**

```mermaid
graph TD
    README["README.md — Tools Section"]

    README --> SA["### Static Analysis Tools"]
    README --> DA["### Dynamic Analysis Tools"]
    README --> DC["### Decompilers"]
    README --> MA["### Malware Analysis"]

    MA --> DD["DroidDetective\n(user1342/DroidDetective)"]
    MA --> CD["Cuckoo Droid\n(idanr1986/cuckoodroid-2.0)"]
    MA --> AW["androwarn\n(maaaaz/androwarn)"]
```

Sources: [README.md:33-36](), [README.md:129-132]()

---

## Analysis Approach Overview

The three tools span two modes of analysis. The diagram below maps each tool to its detection pipeline, using the names and identifiers as they appear in the README.

**Diagram: Detection Pipelines by Tool**

```mermaid
flowchart LR
    APK["APK File (input)"]

    APK --> DD["DroidDetective"]
    APK --> CD["Cuckoo Droid"]
    APK --> AW["androwarn"]

    subgraph StaticAnalysis["Static Analysis (no execution)"]
        DD --> DDstep["Feature extraction\nvia ML model"]
        DDstep --> DDout["Malware / benign\nclassification label"]

        AW --> AWstep["Pattern matching\nagainst known-bad code constructs"]
        AWstep --> AWout["Structured warning report\n(malicious behavior categories)"]
    end

    subgraph DynamicAnalysis["Dynamic Analysis (sandbox execution)"]
        CD --> CDstep["APK run inside\nCuckoo Sandbox (Android)"]
        CDstep --> CDout["Behavioral report\n(syscalls, network, file I/O, API calls)"]
    end
```

Sources: [README.md:130-132]()

---

## Individual Tool Reference

### DroidDetective

- **Repository:** `user1342/DroidDetective`
- **Detection approach:** Machine learning. The tool extracts features from an APK (without executing it) and feeds them into a trained classifier to determine whether the app is malicious.
- **Analysis mode:** Static — the APK is never run.
- **Output:** A binary classification result (malware or benign).
- **Notable characteristic:** This tool is authored by the same maintainer as the Awesome Android Reverse Engineering repository itself (`user1342`), alongside other tools in the list such as `DIS{integrity}`, `Obfu[DE]scate`, `AutoDroid`, and `Broken Droid Factory`.

Sources: [README.md:130]()

---

### Cuckoo Droid

- **Repository:** `idanr1986/cuckoodroid-2.0`
- **Detection approach:** Behavioral sandbox execution. The APK is installed and executed inside an instrumented Android emulator derived from the Cuckoo Sandbox platform. System behavior is observed during runtime.
- **Analysis mode:** Dynamic — the APK runs in a controlled environment.
- **Observed behaviors:** Typically includes system call traces, network connections, file system activity, and Android API invocations.
- **Output:** A structured behavioral analysis report generated by the Cuckoo framework.
- **Notable characteristic:** Cuckoo Droid extends the general-purpose Cuckoo Sandbox (originally designed for desktop malware) with Android-specific modules.

Sources: [README.md:131]()

---

### androwarn

- **Repository:** `maaaaz/androwarn`
- **Detection approach:** Rule-based static code analysis. The tool scans the decompiled bytecode of an APK for patterns that match known categories of malicious or suspicious behavior.
- **Analysis mode:** Static — the APK is not executed.
- **Detection categories:** Includes patterns such as telephony abuse, SMS fraud, audio/video interception, device data exfiltration, and suspicious network activity.
- **Output:** A report (in multiple formats) organized by warning category, listing detected suspicious patterns and their locations in the code.
- **Notable characteristic:** Unlike `DroidDetective`, which gives a single binary classification, `androwarn` provides granular, explainable warnings tied to specific behavioral categories, which can be useful for manual triage.

Sources: [README.md:132]()

---

## Comparison: Static vs. Dynamic Detection

```mermaid
graph LR
    subgraph StaticTools["Static Analysis Tools"]
        DD2["DroidDetective\n— ML feature extraction"]
        AW2["androwarn\n— rule-based pattern matching"]
    end

    subgraph DynamicTools["Dynamic Analysis Tools"]
        CD2["Cuckoo Droid\n— sandbox behavioral monitoring"]
    end

    StaticTools -->|"no code execution\nfast, scalable"| Tradeoffs["Tradeoffs"]
    DynamicTools -->|"requires execution environment\nhigher fidelity for evasive samples"| Tradeoffs
```

Sources: [README.md:129-132]()

---

## Relationship to Other Resources

The repository also lists training material directly relevant to malware analysis:

| Resource | Category | Focus |
|---|---|---|
| *Android Malware Detection with Machine Learning* | Books ([README.md:63]()) | ML techniques for malicious app detection — directly relevant to `DroidDetective` |
| Kristina Balaam Android Reverse Engineering (video series) | Videos ([README.md:53]()) | Includes Android malware reverse engineering walkthroughs |
| SharkBot case study | Case Studies ([README.md:145]()) | Real-world Android banking trojan analysis example |

For training resources in full, see [Training](#2.1). For case studies, see [Reference Resources](#2.3).

Sources: [README.md:53](), [README.md:63](), [README.md:145]()

---

# Page: Reference Resources

# Reference Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/cover.png](assets/cover.png)

</details>



This page documents the **Resources** section of the curated list ([README.md:134-146]()), which is divided into two sub-categories: **Documentation** and **Case Studies**. These entries are reference materials and real-world analyses intended to support active reverse engineering work rather than structured learning. For training-oriented content (courses, videos, books), see [Training](#2.1). For hands-on challenge applications, see [CTFs and CrackMes](#2.4).

---

## Position in the Repository

The `Resources` section is a top-level category in `README.md`, sitting between `Tools` and `CTFs and CrackMes` in the table of contents.

**Diagram: Resources section within README.md taxonomy**

```mermaid
graph TD
    README["README.md"]
    README --> TRAINING["## Training"]
    README --> TOOLS["## Tools"]
    README --> RESOURCES["## Resources\n(lines 134-146)"]
    README --> CTFS["## CTFs and CrackMes"]
    README --> MISC["## Misc"]

    RESOURCES --> DOCS["### Documentation\n(lines 136-141)"]
    RESOURCES --> CASES["### Case Studies\n(lines 143-146)"]

    DOCS --> D1["Android Security Documentation"]
    DOCS --> D2["Android RE Challenges"]
    DOCS --> D3["AndroidXref"]
    DOCS --> D4["APKMirror"]
    DOCS --> D5["APKPure"]

    CASES --> C1["Houseparty Post-mortem"]
    CASES --> C2["SharkBot Analysis"]
    CASES --> C3["Project Zero: Android Exploits"]
```

Sources: [README.md:27-44](), [README.md:134-146]()

---

## Documentation

Defined at [README.md:136-141](), this sub-category groups five reference resources. They fall into three functional roles: **official platform documentation**, **APK source repositories**, and a **challenge index**.

**Diagram: Documentation entries by role in the RE workflow**

```mermaid
flowchart LR
    subgraph PlatformReference["Platform Reference"]
        ASDoc["Android Security\nDocumentation\nsource.android.com"]
        AndroidXref["AndroidXref\nandroidxref.com"]
    end

    subgraph APKSources["APK Acquisition"]
        APKMirror["APKMirror\napkmirror.com"]
        APKPure["APKPure\nm.apkpure.com"]
    end

    subgraph ChallengeIndex["Challenge Index"]
        AREChallenges["Android RE Challenges\ngithub.com/apsdehal/awesome-ctf"]
    end

    PlatformReference -->|"understand platform behaviour"| Analyst["Reverse Engineer"]
    APKSources -->|"obtain APK samples"| Analyst
    ChallengeIndex -->|"find practice targets"| Analyst
```

Sources: [README.md:136-141]()

### Documentation Entries

| Resource | Source | Description |
|---|---|---|
| **Android Security Documentation** | Google / `source.android.com/docs/security` | Official platform security documentation covering the Android security model, sandboxing, permission system, and verified boot. The authoritative reference for understanding platform-level security decisions. |
| **Android Reverse Engineering Challenges** | GitHub — `apsdehal/awesome-ctf#reverse-engineering` | A curated index of RE challenges and CTF resources, not Android-specific but includes Android targets. Useful as a challenge discovery page. |
| **AndroidXref** | `androidxref.com` | Cross-reference search tool for Android Open Source Project (AOSP) source code. Useful for looking up system API implementations, framework classes, or native library behavior without cloning the full source tree. |
| **APKMirror** | `apkmirror.com` | Repository of APKs sourced from the Google Play Store and user uploads, including historical versions. Used to obtain specific app versions for analysis or regression testing. |
| **APKPure** | `m.apkpure.com` | Alternative APK repository. Useful for acquiring apps unavailable in specific regions or for obtaining older versions. |

Sources: [README.md:137-141]()

---

## Case Studies

Defined at [README.md:143-146](), this sub-category lists three published reverse engineering analyses. Each is a concrete example of applying RE techniques to a real Android application or exploit.

| Resource | Publisher | Year | Subject |
|---|---|---|---|
| **A Reverse Engineer's Post-mortem Of The Houseparty Video Chat App** | jamesstevenson.me | — | Full teardown of the Houseparty video chat app: network traffic, API behavior, and data handling. Demonstrates a complete app-level RE workflow. |
| **SharkBot: a "new" generation Android banking Trojan being distributed on Google Play Store** | NCC Group | 2022 | Analysis of the SharkBot banking trojan, covering its distribution via the Play Store, command-and-control mechanisms, and evasion techniques. |
| **In-the-Wild Series: Android Exploits** | Google Project Zero | 2021 | Multi-part blog series documenting Android exploits observed in active use in the wild, including exploit chain analysis and vulnerability descriptions. |

Sources: [README.md:143-146]()

**Diagram: Case study subject domains**

```mermaid
flowchart TD
    subgraph AppAnalysis["Application-Level Analysis"]
        HP["Houseparty Post-mortem\n(jamesstevenson.me)"]
    end

    subgraph MalwareAnalysis["Malware Analysis"]
        SB["SharkBot\n(NCC Group, 2022)"]
    end

    subgraph ExploitAnalysis["Exploit Chain Analysis"]
        PZ["In-the-Wild Android Exploits\n(Project Zero, 2021)"]
    end

    AppAnalysis -->|"techniques covered"| T1["Traffic interception\nAPI reversing\nData flow tracing"]
    MalwareAnalysis -->|"techniques covered"| T2["Play Store distribution\nC2 analysis\nEvasion detection"]
    ExploitAnalysis -->|"techniques covered"| T3["Kernel / system exploits\nIn-the-wild CVE analysis"]
```

Sources: [README.md:143-146]()

---

## Summary

The `Resources` section in [README.md:134-146]() is compact — five documentation links and three case studies — but covers distinct needs:

- **AndroidXref** and **Android Security Documentation** are ongoing reference tools used alongside active analysis.
- **APKMirror** and **APKPure** are practical acquisition sources for obtaining APK samples.
- The **case studies** serve as worked examples showing how tooling and methodology are applied end-to-end on real targets, at three different levels of scope: app behavior, malware analysis, and OS-level exploit chains.

For tools that perform the analysis described in these case studies, see [Static Analysis Tools](#2.2.1), [Dynamic Analysis Tools](#2.2.2), and [Malware Analysis Tools](#2.2.4).

---

# Page: CTFs and CrackMes

# CTFs and CrackMes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/cover.png](assets/cover.png)

</details>



## Purpose and Scope

This page documents the **CTFs and CrackMes** section of the curated list, covering practice challenges and competition resources relevant to Android reverse engineering. Entries range from purpose-built CrackMe applications targeting Android-specific skills to broader reverse engineering competitions that include Android components.

This section focuses exclusively on interactive, challenge-based learning. For passive learning resources (courses, books, videos), see [Training](#2.1). For reference documentation and real-world case studies, see [Reference Resources](#2.3).

---

## Challenge Types

The list distinguishes between two formats of challenge:

| Format | Description | Typical Artifact |
|---|---|---|
| **CrackMe** | A standalone app designed to be reversed or bypassed, with a defined success condition (e.g., unlock a flag or bypass a check) | Android APK |
| **CTF (Capture the Flag)** | A timed or event-based competition presenting multiple reversing/exploitation challenges; may or may not be Android-specific | Binary, APK, or web endpoint |

The entries in this section span both formats. Some resources (e.g., OverTheWire Narnia) are not Android-specific but are included for foundational binary exploitation practice.

Sources: [README.md:148-153]()

---

## Entries

The following table summarises all five entries listed under the `CTFs and CrackMes` heading in the README.

| Name | Quality Mark | Type | Android-Specific | Primary Skill Focus |
|---|---|---|---|---|
| UnCrackable Mobile Apps | ☆ | CrackMe | Yes | Reverse engineering, anti-tampering bypass, root detection bypass |
| CyberTruckChallenge19 | — | CTF / Workshop | Yes | Automotive/mobile security, Android RE |
| KGB Messenger | — | CrackMe / CTF | Yes | Android RE fundamentals, code analysis |
| Flare-On Challenge | — | CTF | Partial | Advanced reverse engineering, includes Android challenges |
| OverTheWire Narnia | — | Wargame | No | Binary exploitation, C-level vulnerabilities |

Sources: [README.md:148-153]()

---

## Entry Details

### UnCrackable Mobile Apps ☆

Maintained by OWASP as part of the Mobile Application Security Testing Guide (MASTG) project. The collection provides a series of progressively difficult Android APK challenges (`owasp-mastg/tree/master/Crackmes`). Each app implements anti-reversing protections — root detection, integrity checks, string obfuscation, native code — that the analyst must bypass to extract a secret string.

Skill areas exercised:
- Static analysis with decompilers (see [Decompilers](#2.2.3))
- Dynamic instrumentation to bypass checks at runtime (see [Dynamic Analysis Tools](#2.2.2))
- Anti-reversing awareness (see [Obfuscation and Anti-Reversing](#2.5))

This entry carries the ☆ quality marker, indicating it is considered both high quality and actively maintained.

### CyberTruckChallenge19

Workshop material from the CyberTruck Challenge 2019 security event, published by NowSecure. Focuses on mobile and automotive security topics, with hands-on Android reversing exercises drawn from real-world scenarios.

### KGB Messenger

A self-contained Android CTF challenge designed explicitly for learners new to Android reverse engineering. The application simulates an obfuscated messaging app; the goal is to extract hidden flags by analysing the APK statically and dynamically.

### Flare-On Challenge

An annual high-difficulty reverse engineering competition run by FireEye / Mandiant. The challenge set is not exclusively Android, but has historically included Android APK challenges. Suitable for practitioners with prior RE experience looking to benchmark advanced skills.

### OverTheWire Narnia

A Linux-based binary exploitation wargame. It is not Android-specific and does not involve APKs. It is included in the list for foundational practice in low-level exploitation (stack overflows, format strings) that underpins native code analysis in Android contexts.

Sources: [README.md:148-153]()

---

## Skill Coverage Map

The following diagram maps each challenge entry to the skill domains it exercises, using the section names from the README taxonomy.

**Diagram: Challenge-to-Skill Mapping**

```mermaid
graph LR
    subgraph "Challenges (README.md:149-153)"
        UC["UnCrackable Mobile Apps"]
        CT["CyberTruckChallenge19"]
        KGB["KGB Messenger"]
        FO["Flare-On Challenge"]
        OTW["OverTheWire Narnia"]
    end

    subgraph "Skill Domains"
        SA["Static Analysis"]
        DA["Dynamic Analysis / Instrumentation"]
        AR["Anti-Reversing Bypass"]
        NI["Native / Binary Analysis"]
        FND["Foundational Exploitation"]
        MOB["Mobile Security Concepts"]
    end

    UC --> SA
    UC --> DA
    UC --> AR
    CT --> SA
    CT --> MOB
    KGB --> SA
    KGB --> DA
    FO --> SA
    FO --> NI
    OTW --> FND
    OTW --> NI
```

Sources: [README.md:148-153]()

---

## Position in the README Content Taxonomy

The CTFs and CrackMes section is a top-level category in the README, at the same level as Training and Tools. The diagram below shows where it sits within the README structure and how it relates to adjacent categories.

**Diagram: CTFs and CrackMes in the README Taxonomy**

```mermaid
graph TD
    ROOT["README.md\nAwesome Android Reverse Engineering"]

    ROOT --> TRAINING["Training\n(README.md:46-66)"]
    ROOT --> TOOLS["Tools\n(README.md:68-133)"]
    ROOT --> RESOURCES["Resources\n(README.md:134-146)"]
    ROOT --> CTFS["CTFs and CrackMes\n(README.md:148-153)"]
    ROOT --> MISC["Misc\n(README.md:155-159)"]
    ROOT --> OBFUSC["Obfuscation & Anti-Reversing\n(README.md:161-170)"]

    CTFS --> UC["UnCrackable Mobile Apps\n(README.md:149)"]
    CTFS --> CT["CyberTruckChallenge19\n(README.md:150)"]
    CTFS --> KGB["KGB Messenger\n(README.md:151)"]
    CTFS --> FO["Flare-On Challenge\n(README.md:152)"]
    CTFS --> OTW["OverTheWire Narnia\n(README.md:153)"]
```

Sources: [README.md:27-44](), [README.md:148-153]()

---

## Relationship to Other Tool Categories

Practising with the challenges in this section typically draws on tools documented elsewhere in the list. The table below cross-references common tool needs against the relevant wiki pages.

| Task During a Challenge | Relevant Tool Category | Wiki Page |
|---|---|---|
| Decompile APK to inspect Java/Smali | Decompilers (JADX, Apktool) | [Decompilers](#2.2.3) |
| Bypass root/integrity checks at runtime | Dynamic Instrumentation (Frida, Objection) | [Dynamic Analysis Tools](#2.2.2) |
| Analyse obfuscated code | De-Obfuscation tools | [Static Analysis Tools](#2.2.1) |
| Intercept network traffic | Networking tools (Burp Suite, MITMProxy) | [Dynamic Analysis Tools](#2.2.2) |
| Understand anti-reversing protections in place | Anti-Reversing Techniques | [Obfuscation and Anti-Reversing](#2.5) |

Sources: [README.md:68-133](), [README.md:161-170]()

---

# Page: Obfuscation and Anti-Reversing

# Obfuscation and Anti-Reversing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/cover.png](assets/cover.png)

</details>



## Purpose and Scope

This page documents the **Obfuscation & Anti-Reversing** category of the curated list, covering two sub-categories: **Obfuscation Tools** (applied at build time to harden APKs against analysis) and **Anti-Reversing Techniques** (runtime defenses that detect analysis, hooking, or tampering).

This page is strictly about defensive tools and techniques applied to Android applications. For tools used to *undo* obfuscation during analysis, see the De-Obfuscation sub-category documented in [Static Analysis Tools](#2.2.1). For tools that detect tamper-detection mechanisms from the analyst's perspective, also see [Static Analysis Tools](#2.2.1), specifically `DIS{integrity}`. The training and CTF resources involving obfuscated challenges are covered in [Training](#2.1) and [CTFs and CrackMes](#2.4).

---

## Category Structure

The section appears at [README.md:161-169]() and is organized into two groups:

**Category map: Obfuscation & Anti-Reversing**

```mermaid
graph TD
    ROOT["Obfuscation & Anti-Reversing\n(README.md:161)"]

    ROOT --> OT["Obfuscation Tools"]
    ROOT --> AR["Anti-Reversing Techniques"]

    OT --> PG["ProGuard\n(Guardsquare)"]
    OT --> R8["R8\n(Google / Android Studio)"]
    OT --> DG["DexGuard\n(Guardsquare, commercial)"]

    AR --> ATDF["Android Tamper Detection Framework\n(ATDF)"]
    AR --> PA["Paranoid"]
    AR --> LH["libhooker"]
```

Sources: [README.md:161-169]()

---

## Obfuscation Tools

Obfuscation tools are applied during the APK build pipeline. Their primary effects are name mangling (renaming classes, methods, and fields to meaningless identifiers), dead-code removal (shrinking), and bytecode optimization. The net result is a smaller, harder-to-read APK.

### ProGuard

- **Source:** Guardsquare (`guardsquare.com/manual/configuration/usage`)
- **Type:** Open-source; included in Android build toolchain
- **Primary functions:** Code shrinking, optimization, obfuscation, and pre-verification
- **Operates on:** Java bytecode (`.class` files), before DEX conversion
- **Integration point:** Invoked via `build.gradle` using `minifyEnabled true`

ProGuard renames identifiers to short, ambiguous names (e.g., `a`, `b`, `c`), removes unused code paths, and merges classes where possible. It produces a `mapping.txt` file that maps original names to obfuscated names, which is required for de-obfuscating stack traces post-release.

### R8

- **Source:** Google (`developer.android.com/studio/build/shrink-code`)
- **Type:** Open-source; bundled with Android Gradle Plugin
- **Primary functions:** Code shrinking, obfuscation, and DEX optimization in a single pass
- **Operates on:** Java/Kotlin bytecode, outputs DEX directly
- **Integration point:** Replaces ProGuard as the default shrinker in AGP 3.4+; activated via `minifyEnabled true`

R8 combines shrinking, obfuscation, and DEX compilation into one step, making it faster than ProGuard. It accepts the same ProGuard configuration rules (keep rules, `-dontwarn`, etc.) and also produces a `mapping.txt` file. R8 additionally performs more aggressive inlining and class merging than ProGuard.

### DexGuard

- **Source:** Guardsquare (`guardsquare.com/dexguard`)
- **Type:** Commercial
- **Primary functions:** Advanced obfuscation beyond name mangling, including string encryption, class encryption, reflection obfuscation, resource encryption, and anti-tampering integration
- **Operates on:** DEX bytecode and Android resources
- **Integration point:** Drop-in replacement for ProGuard/R8 in the Gradle build pipeline

DexGuard is the commercial counterpart to ProGuard/R8. It adds layers not available in open-source tools: encrypting literal strings so they cannot be read directly from decompiled output, obfuscating reflection calls, and obfuscating the `AndroidManifest.xml` and resource files.

### Obfuscation Tools Comparison

| Tool | License | Build Stage | Name Mangling | String Encryption | Resource Obfuscation | DEX Output |
|---|---|---|---|---|---|---|
| ProGuard | Open-source | Pre-DEX (bytecode) | ✓ | ✗ | ✗ | ✗ |
| R8 | Open-source | Pre-DEX + DEX | ✓ | ✗ | ✗ | ✓ |
| DexGuard | Commercial | Post-DEX | ✓ | ✓ | ✓ | ✓ |

Sources: [README.md:162-165]()

---

## Anti-Reversing Techniques

Anti-reversing tools operate at **runtime** inside the deployed application. Rather than obscuring code structure, they actively check the runtime environment for conditions that indicate analysis or tampering.

### Detection target overview

**Anti-reversing detection targets**

```mermaid
graph LR
    subgraph "Runtime Environment"
        ROOT["Root access\n(su binary, Magisk)"]
        HOOK["Hook frameworks\n(Frida, Xposed)"]
        TAMPER["APK tampering\n(signature mismatch,\ncert change)"]
        EMULATOR["Emulator / analysis env"]
    end

    subgraph "Anti-Reversing Tools (README.md:166-169)"
        ATDF["ATDF\n(AndroidTamperDetection)"]
        PA["Paranoid\n(sundaysec/Paranoid)"]
        LH["libhooker\n(hluwa/libhooker)"]
    end

    ATDF -->|"detects"| TAMPER
    PA -->|"detects"| ROOT
    PA -->|"detects"| TAMPER
    LH -->|"detects"| HOOK
```

Sources: [README.md:166-169]()

---

### Android Tamper Detection Framework (ATDF)

- **Repository:** `github.com/Fuzion24/AndroidTamperDetection`
- **Primary function:** Implements tamper detection checks inside an Android application
- **Detection scope:** APK signature verification, certificate pinning checks, integrity validation of the APK's own contents
- **Usage context:** Embedded into an app at development time to detect if the APK has been repacked, re-signed, or modified

ATDF provides a framework-level approach to tamper detection, giving developers pre-built checks they can incorporate rather than writing detection logic from scratch.

---

### Paranoid

- **Repository:** `github.com/sundaysec/Paranoid`
- **Primary function:** Detects root access and tampering at runtime
- **Detection scope:** Presence of `su` binary, known root management apps (e.g., Magisk, SuperSU), write access to system partitions, and APK signature inconsistencies
- **Usage context:** Embedded as a library dependency; the application calls its detection API and responds (e.g., by refusing to run or logging the event)

---

### libhooker

- **Repository:** `github.com/hluwa/libhooker`
- **Primary function:** Detects the presence of hooking frameworks
- **Detection scope:** Frida (checks for `frida-server` process, injected Frida gadget, open ports used by Frida), Xposed Framework (checks for the presence of Xposed bridge modules in the process)
- **Usage context:** Embedded in the app to prevent dynamic instrumentation-based analysis

`libhooker` is specifically aimed at countering the dynamic instrumentation tools documented in [Dynamic Analysis Tools](#2.2.2), particularly Frida and the Xposed Framework.

---

### Anti-Reversing Tools Comparison

| Tool | Detection Target | Detection Method | Typical Response |
|---|---|---|---|
| ATDF | APK tampering / re-signing | Signature and certificate checks | App exits or alerts backend |
| Paranoid | Root access, APK tampering | File system checks, process enumeration | App refuses to run |
| libhooker | Frida, Xposed hooking frameworks | Process inspection, port scanning, module checks | App exits or alerts backend |

Sources: [README.md:166-169]()

---

## Relationship to the Broader RE Workflow

Obfuscation and anti-reversing tools represent the **defensive side** of Android reverse engineering. The curated list includes corresponding **offensive/analysis tools** that are used to overcome each defensive layer.

**Defensive tools vs. their analysis counterparts**

```mermaid
graph LR
    subgraph "Defensive Layer"
        PG["ProGuard / R8\n(name mangling, shrinking)"]
        DG["DexGuard\n(string encryption,\nresource obfuscation)"]
        ATDF["ATDF / Paranoid\n(tamper detection)"]
        LH["libhooker\n(hook detection)"]
    end

    subgraph "Analysis Counterparts"
        ODS["Obfu-DE-Scate\n(github.com/user1342/Obfu-DE-Scate)"]
        TSE["TinySmaliEmulator\n(string decryption)"]
        SIMP["simplify\n(deobfuscator)"]
        DEOPT["deoptfuscator\n(control-flow deobfuscation)"]
        DIS["DIS-integrity\n(github.com/user1342/DISintegrity)"]
        RUNIC["RUNIC\n(github.com/user1342/RUNIC)"]
        FRIDA["Frida\n(dynamic instrumentation)"]
        OBJ["Objection\n(runtime bypass)"]
    end

    PG -->|"countered by"| ODS
    PG -->|"countered by"| SIMP
    DG -->|"countered by"| TSE
    DG -->|"countered by"| DEOPT
    ATDF -->|"analyzed by"| DIS
    ATDF -->|"demo'd by"| RUNIC
    LH -->|"bypassed by"| FRIDA
    LH -->|"bypassed by"| OBJ
```

Sources: [README.md:83-87](), [README.md:101-107](), [README.md:155-169]()

> **De-obfuscation tools** (`Obfu-DE-Scate`, `TinySmaliEmulator`, `simplify`, `deoptfuscator`) are covered in depth in [Static Analysis Tools](#2.2.1).
> **Frida**, **Objection**, and other dynamic instrumentation tools are covered in [Dynamic Analysis Tools](#2.2.2).
> **DIS{integrity}** and **RUNIC** are listed in the Static Analysis and Misc categories respectively; they help analysts *understand* tamper-detection logic rather than bypass it.

---

## Related Entries in the List

Two entries elsewhere in the list are closely related to this category even though they appear in different sections:

| Entry | Section in README | Relation |
|---|---|---|
| `DIS{integrity}` ([README.md:80]()) | Static Analysis Tools | Analyzes APKs to map out which root, integrity, and tamper-detection mechanisms are present |
| `RUNIC` ([README.md:159]()) | Misc | Demo application for learning how Android tamper detection and integrity systems work in practice |

Sources: [README.md:80](), [README.md:159](), [README.md:161-169]()

---

# Page: Firmware and Kernel Analysis

# Firmware and Kernel Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/cover.png](assets/cover.png)

</details>



## Purpose and Scope

This page documents the **Firmware & Kernel Analysis** category of the curated list [README.md:171-176](). It covers tools for extracting, fuzzing, and dynamically analyzing Android firmware images, baseband firmware, and kernel components.

This page does not cover general APK static or dynamic analysis — for those, see [2.2.1](#2.2.1) and [2.2.2](#2.2.2). Several tools in other README sections (`imjtool`, `disarm`, `jtrace`, `sesearch`) are directly applicable to firmware and kernel work; those are noted in cross-references below where relevant.

---

## Listed Tools

The Firmware & Kernel Analysis section [README.md:171-176]() contains four entries.

| Tool | Analysis Type | Primary Target |
|---|---|---|
| `Binwalk` | Static / Extraction | Firmware images (OTA packages, flash images) |
| `AFLSmart` | Fuzzing | Structured binary firmware inputs |
| `Android Kernel Exploits` | Reference | Linux kernel on Android (CVEs, PoCs) |
| `FirmWire` | Dynamic | Baseband / modem firmware blobs |

### Related Tools Listed in Adjacent Sections

| Tool | README Section | Relevance to Firmware/Kernel |
|---|---|---|
| `imjtool` | Static Analysis Tools [README.md:75]() | Vendor-specific firmware unpacking |
| `disarm` | Static Analysis Tools [README.md:78]() | ARM-64 instruction parsing |
| `jtrace` | Dynamic Analysis Tools [README.md:91]() | `strace`-style syscall tracing on Android |
| `sesearch` | Dynamic Analysis Tools [README.md:92]() | SELinux policy querying |

---

## Tool Details

### Binwalk

[README.md:172]()

Binwalk scans binary files for embedded signatures, compressed data regions, and executable blobs. It can extract identified regions automatically. In an Android firmware context this means unpacking OTA packages or raw flash images to isolate individual partitions (`boot.img`, `system.img`, `vendor.img`) or file systems (ext4, SquashFS, YAFFS2).

**Common operations:**
- Entropy analysis to identify encrypted or compressed sections
- Signature scanning against a built-in database of file formats
- Automated extraction of identified segments

---

### AFLSmart

[README.md:173]()

AFLSmart is a structure-aware extension of AFL (American Fuzzy Lop). Rather than mutating inputs at the byte level, it uses a grammar model (e.g., a Peach Pit) to mutate inputs at a structural level. This allows the fuzzer to reach deeper code paths in parsers that validate format structure before processing content.

**Distinction from vanilla AFL:**
- Mutations respect the binary format grammar
- Requires an input model for the specific firmware format being fuzzed
- Designed for firmware image parsers and protocol handlers

---

### Android Kernel Exploits

[README.md:174]()

This is a reference repository rather than an executable tool. It contains write-ups, proof-of-concept exploit code, and technique documentation for Linux kernel vulnerabilities as they apply to Android devices. Topics covered include:

- Privilege escalation via kernel bugs
- Bypassing SELinux policy enforcement
- Exploiting Binder IPC and driver vulnerabilities

It is used as a study resource when researching the kernel attack surface.

---

### FirmWire

[README.md:175]()

FirmWire is a QEMU-based full-system emulation platform specifically for baseband firmware (e.g., Shannon modem, MediaTek modem). It provides:

- An emulation harness that boots baseband firmware in a controlled environment
- A Python API for patching memory, hooking functions, and intercepting inter-processor communication at runtime
- An interface for attaching fuzzers to the baseband attack surface from the host

Baseband firmware runs on a separate processor from the Android OS and handles radio protocols (LTE, 5G, GSM). This makes it a distinct analysis target from the Android userspace or kernel.

---

## Analysis Workflows

### Firmware and Kernel Analysis Workflow

This diagram maps analysis stages to the specific tools named in the README.

```mermaid
flowchart TD
    DEVICE["Android Device / Firmware Artifact"]

    DEVICE --> FW_IMG["Firmware Image\n(OTA package, factory image)"]
    DEVICE --> KERNEL_TGT["Android Kernel\n(boot.img, kernel binary)"]
    DEVICE --> BASEBAND_TGT["Baseband Firmware\n(Shannon, MediaTek modem blob)"]

    FW_IMG --> BINWALK["Binwalk\n(signature scan, recursive extract)"]
    FW_IMG --> IMJTOOL["imjtool\n(vendor-format unpacking)"]
    FW_IMG --> AFLSMART["AFLSmart\n(structure-aware fuzzing)"]

    BINWALK --> PARTITIONS["Extracted Partitions\nsystem.img, boot.img, vendor.img"]
    IMJTOOL --> PARTITIONS

    PARTITIONS --> DISASM["Disassembly\n(Ghidra, IDA Pro, disarm)"]

    KERNEL_TGT --> KERNEL_EXPLOITS["Android Kernel Exploits\n(reference: CVEs, PoC exploits)"]
    KERNEL_TGT --> JTRACE["jtrace\n(syscall tracing)"]
    KERNEL_TGT --> SESEARCH["sesearch\n(SELinux policy query)"]

    BASEBAND_TGT --> FIRMWIRE["FirmWire\n(QEMU emulation, Python hook API)"]
    FIRMWIRE --> DYNAMIC_BB["Dynamic Analysis\nof Baseband Attack Surface"]
    FIRMWIRE --> FUZZING_BB["Fuzzing\nBaseband Protocol Handlers"]
```

Sources: [README.md:171-176](), [README.md:75](), [README.md:78](), [README.md:91-92]()

---

### Tool-to-Artifact Mapping

This diagram associates each tool identifier from the README with the artifact types it operates on.

```mermaid
graph LR
    subgraph Artifacts ["Target Artifacts"]
        OTA["OTA / Factory Image"]
        BOOT_IMG["boot.img"]
        MODEM_BLOB["Modem / Baseband Blob"]
        KERNEL_BIN["Kernel Binary"]
        SELINUX_POL["SELinux Policy File"]
        ARM_CODE["ARM-64 Executable"]
    end

    subgraph Tools ["Tools (README identifiers)"]
        BINWALK_T["Binwalk"]
        IMJTOOL_T["imjtool"]
        AFLSMART_T["AFLSmart"]
        FIRMWIRE_T["FirmWire"]
        DISARM_T["disarm"]
        ANDROID_KE["Android Kernel Exploits"]
        JTRACE_T["jtrace"]
        SESEARCH_T["sesearch"]
    end

    OTA --> BINWALK_T
    OTA --> IMJTOOL_T
    OTA --> AFLSMART_T
    BOOT_IMG --> BINWALK_T
    BOOT_IMG --> DISARM_T
    ARM_CODE --> DISARM_T
    MODEM_BLOB --> FIRMWIRE_T
    MODEM_BLOB --> BINWALK_T
    KERNEL_BIN --> ANDROID_KE
    KERNEL_BIN --> JTRACE_T
    SELINUX_POL --> SESEARCH_T
```

Sources: [README.md:171-176](), [README.md:75](), [README.md:78](), [README.md:91-92]()

---

## Relationship to Other Categories

Firmware and kernel analysis draws on tooling spread across several other categories in the list.

| Related Category | Connection |
|---|---|
| Static Analysis Tools ([2.2.1](#2.2.1)) | `imjtool` (vendor firmware unpacking) and `disarm` (ARM-64 instruction parsing) live here but directly support firmware work |
| Dynamic Analysis Tools ([2.2.2](#2.2.2)) | `jtrace` (kernel syscall tracing) and `sesearch` (SELinux policy querying) live here |
| Decompilers ([2.2.3](#2.2.3)) | Ghidra and IDA Pro are used to disassemble ARM code extracted from firmware images |
| Training ([2.1](#2.1)) | "Blue Fox: Arm Assembly Internals and Reverse Engineering" and the Azeria Labs ARM assembly course provide the foundational knowledge for reading firmware disassembly |

Sources: [README.md:46-184]()

---

# Page: Miscellaneous and Cloud API Reversing

# Miscellaneous and Cloud API Reversing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/cover.png](assets/cover.png)

</details>



This page documents two top-level sections of the curated list: **Misc** and **Cloud API & Web Services Reversing**. Both appear in the README table of contents at [README.md:41-44]() and serve as catch-all or emerging categories that do not fit neatly into the training, tooling, or analysis resource categories described elsewhere.

For tools focused on static analysis, dynamic instrumentation, or decompilation, see pages [2.2.1](#2.2.1), [2.2.2](#2.2.2), and [2.2.3](#2.2.3). For anti-reversing tools such as ProGuard and tamper detection frameworks in a defensive context, see [2.5](#2.5).

---

## Misc

The `## Misc` section ([README.md:155-159]()) collects utility tools that support common Android reverse engineering workflows without belonging to a single specialized category. Each tool addresses a practical gap — device-local shell access, APK signing, training app generation, or tamper-detection study.

### Tool Reference

| Tool | Type | Primary Use |
|---|---|---|
| `LADB` | Device Utility | Local ADB shell on Android, no PC required |
| `Broken Droid Factory` | Training / Lab | Generates pseudo-random vulnerable APKs for training exercises |
| `uber-apk-signer` | CLI Utility | Signs and zip-aligns APKs from the command line |
| `RUNIC` | Demo / Education | Demonstrates Android tamper detection and integrity system behavior |

Sources: [README.md:155-159]()

---

### Tool Details

#### LADB

`LADB` is a local ADB (Android Debug Bridge) shell application that runs directly on the Android device. It eliminates the need for a connected workstation to issue ADB commands, which is useful when inspecting a device in the field or when a USB-connected workstation is unavailable.

In a reverse engineering workflow, `LADB` enables package listing, logcat access, file inspection, and activity launching without leaving the device.

#### Broken Droid Factory

`Broken Droid Factory` is a code-generation tool that programmatically produces pseudo-random vulnerable Android applications. These APKs serve as controlled lab targets for practising reverse engineering skills on apps that exhibit realistic vulnerability patterns (e.g. insecure data storage, exported components, weak cryptography).

This tool is closely related to the training material described in [2.1](#2.1) and the CTF resources in [2.4](#2.4), but is distinct in that it generates novel, disposable targets rather than providing fixed challenge apps.

#### uber-apk-signer

`uber-apk-signer` is a CLI tool that wraps the Android signing and zip-align pipeline into a single command. This is a workflow utility rather than an analysis tool — reverse engineers use it after modifying or repackaging an APK (e.g. after patching with `Apktool` or injecting Frida gadgets) to produce a properly signed artifact that can be installed on a test device.

#### RUNIC

`RUNIC` is a demonstration project that models how Android tamper detection and integrity verification mechanisms work. It is educational in nature: understanding how these defences are implemented helps reverse engineers recognize and bypass them in target applications.

`RUNIC` complements the static analysis tool `DIS{integrity}` ([README.md:80]()) which analyses APKs for existing integrity checks. Where `DIS{integrity}` identifies checks in a target, `RUNIC` illustrates how those checks are constructed.

Sources: [README.md:80](), [README.md:155-159]()

---

### Misc Tools in Workflow Context

The diagram below places each Misc tool into the step of the Android RE workflow where it is most applicable.

**Diagram: Misc Tools Mapped to RE Workflow Stages**

```mermaid
flowchart LR
    subgraph "Setup / Access"
        LADB["LADB\n(local ADB shell)"]
    end

    subgraph "Target Acquisition"
        BDF["Broken-Droid-Factory\n(vulnerable APK generator)"]
    end

    subgraph "Modification & Repackaging"
        UAS["uber-apk-signer\n(sign + zip-align APK)"]
        Apktool["Apktool\n(decompile/recompile)"]
        Apktool --> UAS
    end

    subgraph "Analysis / Study"
        RUNIC["RUNIC\n(tamper detection demo)"]
        DISintegrity["DIS-integrity\n(static APK scanner)"]
    end

    BDF -->|"produces training APK"| Apktool
    LADB -->|"shell access for inspection"| RUNIC
    RUNIC -->|"informs understanding of"| DISintegrity
```

Sources: [README.md:80](), [README.md:155-159]()

---

### Misc Tool Relationships

**Diagram: Misc Tools, Related Entries, and Output Artifacts**

```mermaid
graph TD
    subgraph "Misc Section (README.md:155-159)"
        LADB["LADB"]
        BDF["Broken-Droid-Factory"]
        UAS["uber-apk-signer"]
        RUNIC["RUNIC"]
    end

    subgraph "Related Tools (other sections)"
        Apktool["Apktool\n(Decompilers)"]
        DISintegrity["DIS-integrity\n(Static Analysis)"]
        Objection["Objection\n(Dynamic Instrumentation)"]
        Frida["Frida\n(Dynamic Instrumentation)"]
    end

    subgraph "Output Artifacts"
        SignedAPK["Signed APK"]
        VulnAPK["Vulnerable Training APK"]
        ADBOutput["ADB Shell Output"]
        TamperKnowledge["Tamper Detection Model"]
    end

    LADB --> ADBOutput
    BDF --> VulnAPK
    VulnAPK --> Apktool
    Apktool --> UAS
    UAS --> SignedAPK
    SignedAPK --> Frida
    SignedAPK --> Objection
    RUNIC --> TamperKnowledge
    TamperKnowledge --> DISintegrity
```

Sources: [README.md:80-107](), [README.md:155-159]()

---

## Cloud API & Web Services Reversing

The `## Cloud API & Web Services Reversing` section is listed in the table of contents at [README.md:44]() but does not currently contain any resource entries in the README body ([README.md:178]()). The section heading signals planned content for tools and techniques relating to:

- Reversing the cloud-side APIs that Android applications communicate with.
- Intercepting, replaying, and analysing REST, gRPC, or WebSocket traffic from Android clients.
- Reconstructing undocumented API schemas from captured traffic.

### Relationship to Existing Networking Tools

Although no dedicated Cloud API entries exist yet, the networking sub-category within Dynamic Analysis Tools ([README.md:94-99]()) already contains several tools that are directly applicable to cloud API reversing workflows.

| Tool | Relevance to Cloud API Reversing |
|---|---|
| `Burp Suite` | Intercepts HTTPS traffic, enables manual API inspection and replay |
| `MITMProxy` | Scriptable interception proxy; supports request/response modification |
| `SSLsplit` | Terminates TLS to expose plaintext API traffic |
| `apk-mitm` | Patches APKs to trust user-installed CA certificates, enabling HTTPS inspection |
| `Wireshark` | Low-level packet capture for non-HTTP protocols |

Sources: [README.md:94-99]()

---

**Diagram: Cloud API Reversing — Tool Flow from Android Client to API Inspection**

```mermaid
flowchart TD
    AndroidApp["Android Application\n(target APK)"]

    subgraph "Certificate Pinning Bypass"
        apk_mitm["apk-mitm\n(patch APK to trust user CA)"]
        Objection["Objection\n(runtime pin bypass)"]
        Frida["Frida\n(hook SSL methods)"]
    end

    subgraph "Traffic Interception"
        BurpSuite["Burp Suite\n(HTTPS proxy)"]
        MITMProxy["MITMProxy\n(scriptable proxy)"]
        SSLsplit["SSLsplit\n(TLS termination)"]
        Wireshark["Wireshark\n(packet capture)"]
    end

    subgraph "API Analysis Output"
        Endpoints["Discovered API Endpoints"]
        Schema["Reconstructed Request/Response Schema"]
        AuthTokens["Authentication Tokens / Session Data"]
    end

    AndroidApp --> apk_mitm
    AndroidApp --> Objection
    AndroidApp --> Frida

    apk_mitm --> BurpSuite
    Objection --> BurpSuite
    Frida --> MITMProxy

    BurpSuite --> Endpoints
    MITMProxy --> Schema
    SSLsplit --> AuthTokens
    Wireshark --> Endpoints
```

Sources: [README.md:94-107]()

---

### Current State of the Section

The `Cloud API & Web Services Reversing` section is intentionally present in the TOC as a placeholder for future contributions. The `CONTRIBUTING.md` workflow (see [3](#3)) describes how resources can be added via pull request. Relevant additions might include:

- Tools for API schema recovery (e.g. protobuf definition extraction).
- Guides on bypassing certificate pinning in specific frameworks (OkHttp, Retrofit, gRPC-Java).
- Resources on replaying and fuzzing captured API traffic.

For contributing such entries, refer to the contribution guidelines in [3](#3) and the pull request template.

Sources: [README.md:41-44](), [README.md:178-183]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.yaml](.github/ISSUE_TEMPLATE/feature_request.yaml)
- [.github/pull_request_template.md](.github/pull_request_template.md)

</details>



This page describes how to contribute to the Awesome Android Reverse Engineering repository — covering the pull request workflow, issue submission process, and the governance files that structure community participation. For the full text of the Code of Conduct and its enforcement tiers, see [Code of Conduct](#3.1). For the security vulnerability disclosure process, see [Security Policy](#3.2).

---

## Overview

All forms of contribution are accepted and governed by the same rules: participation is subject to the [Code of Conduct](.github/CODE_OF_CONDUCT.md) regardless of the contribution type.

There are two primary contribution paths:

| Contribution Type | Mechanism |
|---|---|
| Add/fix content or documentation | Fork → change → pull request |
| Report a bug or suggest a feature | GitHub issue tracker |

Sources: [.github/CONTRIBUTING.md:1-20]()

---

## Fork-and-Pull-Request Workflow

**Contribution flow diagram:**

```mermaid
flowchart TD
    F["Fork repository on GitHub"]
    C["Make changes locally\n(e.g. add resource to README.md)"]
    PR["Open Pull Request\nagainst upstream repository"]
    T["Fill out pull_request_template.md\nchecklist"]
    R["Maintainer review"]
    M["Merge"]
    CL["Close with feedback"]

    F --> C
    C --> PR
    PR --> T
    T --> R
    R -->|"approved"| M
    R -->|"changes requested"| CL
```

Sources: [.github/CONTRIBUTING.md:9-14](), [.github/pull_request_template.md:1-26]()

### Pull Request Template

When opening a PR, GitHub automatically populates the body with the contents of [.github/pull_request_template.md:1-26](). The template requires three sections:

**1. Proposed Changes** — A free-text description explaining the rationale for the change and a link to any related issue.

**2. Type of Change** — One or more of the following must be checked:

| Checkbox Label | Meaning |
|---|---|
| `Bugfix` | Non-breaking fix for an existing issue |
| `New feature` | Non-breaking addition of functionality |
| `Breaking change` | Fix or feature that alters existing behavior |
| `Documentation Update` | Changes not covered by the above |

**3. Checklist** — Pre-merge verification items:

| Item | Description |
|---|---|
| Read `CONTRIBUTING.md` | Confirms contributor has read contribution guidelines |
| Added tests | Proof that the fix or feature is effective |
| Added documentation | Any documentation required for the change |

Sources: [.github/pull_request_template.md:1-26]()

---

## Issue Tracker

Bugs and feature requests are submitted via the GitHub issue tracker. Two structured templates are provided.

### File Map: Governance and Contribution Files

```mermaid
graph TD
    CONTRIB[".github/CONTRIBUTING.md\n(entry point for contributors)"]
    PR[".github/pull_request_template.md\n(PR body template)"]
    BUG[".github/ISSUE_TEMPLATE/bug_report.yaml\n(bug report form)"]
    FEAT[".github/ISSUE_TEMPLATE/feature_request.yaml\n(feature request form)"]
    COC[".github/CODE_OF_CONDUCT.md\n(community standards)"]

    CONTRIB -->|"references"| PR
    CONTRIB -->|"references"| COC
    CONTRIB -->|"links to"| BUG
    CONTRIB -->|"links to"| FEAT
```

Sources: [.github/CONTRIBUTING.md:1-20](), [.github/ISSUE_TEMPLATE/bug_report.yaml:1-62](), [.github/ISSUE_TEMPLATE/feature_request.yaml:1-20]()

### Bug Report (`bug_report.yaml`)

The bug report form [.github/ISSUE_TEMPLATE/bug_report.yaml:1-62]() is structured as follows:

| Field | Required | Description |
|---|---|---|
| `contact` | No | Contact email for follow-up |
| `what-happened` | Yes | Free-text description of the bug |
| `browsers` | Yes | Dropdown: Firefox, Chrome, Safari, Edge |
| `operating-systems` | Yes | Dropdown: Linux, Windows, Mac, Other |
| `logs` | No | Shell-rendered code block for reproduction steps |

Issues created from this template are auto-labeled with `bug` and `triage`.

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:1-62]()

### Feature Request (`feature_request.yaml`)

The feature request form [.github/ISSUE_TEMPLATE/feature_request.yaml:1-20]() is simpler:

| Field | Required | Description |
|---|---|---|
| `Suggestion` | Yes | Free-text description of the requested feature or new resource |

Issues created from this template are auto-labeled with `enhancement`.

Sources: [.github/ISSUE_TEMPLATE/feature_request.yaml:1-20]()

---

## Code of Conduct

All contributors — regardless of the contribution type — are bound by the [Contributor Covenant Code of Conduct](.github/CODE_OF_CONDUCT.md). This applies in all community spaces and when officially representing the project in public.

The key behavioral standards are:

**Acceptable behavior includes:**
- Demonstrating empathy and kindness
- Respectful treatment of differing opinions
- Giving and accepting constructive feedback
- Accepting responsibility for mistakes

**Unacceptable behavior includes:**
- Sexualized language or imagery
- Trolling, insults, or personal attacks
- Public or private harassment
- Publishing others' private information without permission

Enforcement follows a four-tier ladder. For the full text and tier descriptions, see [Code of Conduct](#3.1).

Sources: [.github/CODE_OF_CONDUCT.md:1-128](), [.github/CONTRIBUTING.md:6-6]()

---

# Page: Code of Conduct

# Code of Conduct

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)

</details>



This page documents the community standards, behavioral expectations, and enforcement procedures that apply to all participants in the Awesome Android Reverse Engineering project. The source document is [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)(). Note that the contact email address in that file is managed programmatically — for details on how it is patched by automation, see [Repository Automation](#4). For information on the contribution workflow itself, see [Contributing](#3).

---

## Source File and Automation

The Code of Conduct is stored at [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)(). The file is a standard Contributor Covenant v2.0 document, with one field — the enforcement contact email — treated as a replaceable placeholder.

The placeholder value `example@hello.com` [.github/CODE_OF_CONDUCT.md:63]() is not a static value; it is replaced at workflow runtime by the `replace_code_of_conduct_info.py` script, which reads the `EMAIL` key from `repo_config.json`.

**File relationship diagram:**

```mermaid
flowchart LR
    CFG[".github/py_repo_tools/repo_config.json\n(EMAIL field)"]
    SCRIPT[".github/py_repo_tools/replace_code_of_conduct_info.py"]
    COC[".github/CODE_OF_CONDUCT.md\n(enforcement contact email)"]

    CFG -->|"provides EMAIL value"| SCRIPT
    SCRIPT -->|"reads + patches"| COC
```

Sources: [.github/CODE_OF_CONDUCT.md:59-67](), [.github/CODE_OF_CONDUCT.md:1-5]()

---

## Our Pledge

All members, contributors, and leaders pledge to make participation in the community a harassment-free experience for everyone. The pledge is explicitly unconditional with respect to personal attributes [.github/CODE_OF_CONDUCT.md:5-13]().

| Attribute Category | Examples Covered |
|--------------------|-----------------|
| Physical | Age, body size, visible or invisible disability |
| Identity | Ethnicity, gender identity and expression, sex characteristics, sexual identity and orientation |
| Background | Level of experience, education, socio-economic status, nationality |
| Appearance | Personal appearance, race, religion |

Sources: [.github/CODE_OF_CONDUCT.md:3-13]()

---

## Community Standards

### Acceptable Behavior

[.github/CODE_OF_CONDUCT.md:19-27]()

- Demonstrating empathy and kindness
- Respecting differing opinions, viewpoints, and experiences
- Giving and gracefully accepting constructive feedback
- Accepting responsibility and apologizing for mistakes
- Prioritizing the overall community's well-being over individual interests

### Unacceptable Behavior

[.github/CODE_OF_CONDUCT.md:29-37]()

- Sexualized language, imagery, or unwanted advances
- Trolling, insulting or derogatory comments, personal or political attacks
- Public or private harassment
- Publishing others' private information (physical or email address) without explicit permission
- Any conduct reasonably considered inappropriate in a professional setting

Sources: [.github/CODE_OF_CONDUCT.md:16-37]()

---

## Scope of Application

The Code of Conduct applies in two contexts [.github/CODE_OF_CONDUCT.md:51-57]():

| Context | Examples |
|---------|----------|
| **Community spaces** | GitHub issues, pull requests, commits, wiki edits, discussions |
| **Official representation in public spaces** | Using an official project email address, posting via an official social media account, acting as an appointed representative at events |

Sources: [.github/CODE_OF_CONDUCT.md:51-57]()

---

## Enforcement Responsibilities

Community leaders are responsible for [.github/CODE_OF_CONDUCT.md:39-49]():

- Clarifying what constitutes acceptable behavior
- Taking appropriate and fair corrective action
- Removing, editing, or rejecting contributions (comments, commits, code, wiki edits, issues) that violate these standards
- Communicating reasons for moderation decisions when appropriate

Sources: [.github/CODE_OF_CONDUCT.md:39-49]()

---

## Reporting Violations

Violations may be reported to community leaders via the enforcement contact email found in [.github/CODE_OF_CONDUCT.md:62-63](). This value is patched by the automation workflow; see [Repository Automation](#4) for how the email is managed.

All complaints are:
- Reviewed and investigated promptly and fairly
- Handled with respect for the privacy and security of the reporter [.github/CODE_OF_CONDUCT.md:64-67]()

Sources: [.github/CODE_OF_CONDUCT.md:59-67]()

---

## Enforcement Guidelines: The Four-Tier Ladder

Community leaders apply a tiered response system. Each tier is triggered by increasing severity of community impact.

**Enforcement ladder diagram:**

```mermaid
flowchart TD
    T1["1. Correction\n[CODE_OF_CONDUCT.md:74-81]"]
    T2["2. Warning\n[CODE_OF_CONDUCT.md:83-93]"]
    T3["3. Temporary Ban\n[CODE_OF_CONDUCT.md:95-104]"]
    T4["4. Permanent Ban\n[CODE_OF_CONDUCT.md:106-113]"]

    T1 -->|"Repeat or escalated violation"| T2
    T2 -->|"Serious violation or terms breach"| T3
    T3 -->|"Pattern of violation or harassment"| T4
```

Sources: [.github/CODE_OF_CONDUCT.md:69-113]()

### Tier Details

| Tier | Trigger (Community Impact) | Consequence |
|------|---------------------------|-------------|
| **1 — Correction** | Use of inappropriate language or unprofessional behavior | Private written warning; public apology may be requested |
| **2 — Warning** | A single incident or series of actions | Formal warning; no interaction with involved parties for a specified period, including in community spaces and external channels (e.g., social media); violation may escalate to ban |
| **3 — Temporary Ban** | Serious violation, including sustained inappropriate behavior | Temporary ban from all community interaction and public communication for a specified period; no public or private contact with involved parties allowed; violation may escalate to permanent ban |
| **4 — Permanent Ban** | Pattern of violations, harassment of an individual, or aggression/disparagement toward groups of individuals | Permanent ban from all public community interaction |

Sources: [.github/CODE_OF_CONDUCT.md:74-113]()

---

## Attribution

The Code of Conduct is adapted from the **Contributor Covenant, version 2.0**. Community Impact Guidelines are modeled on Mozilla's code of conduct enforcement ladder. The attribution section is at [.github/CODE_OF_CONDUCT.md:115-128]().

Sources: [.github/CODE_OF_CONDUCT.md:115-128]()

---

# Page: Security Policy

# Security Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/SECURITY.md](.github/SECURITY.md)

</details>



This page documents the security policy for the Awesome Android Reverse Engineering repository, as defined in [.github/SECURITY.md:1-32](). It covers the supported version matrix, how to report a vulnerability, the maintainer response process, and the confidentiality obligations of both parties.

> For general contribution guidelines (pull requests, bug reports, feature requests), see [3](#3). For community conduct standards, see [3.1](#3.1). For information on how the contact email in this file is kept up to date via automation, see [4](#4).

---

## Supported Versions

Not all versions of the repository receive security fixes. The table below reflects the current support status as defined in [.github/SECURITY.md:3-10]().

| Version | Supported |
|---------|-----------|
| 5.1.x   | ✅ Yes     |
| 5.0.x   | ❌ No      |
| 4.0.x   | ✅ Yes     |
| < 4.0   | ❌ No      |

Only versions marked as supported will receive patches in response to a confirmed vulnerability.

Sources: [.github/SECURITY.md:3-10]()

---

## Reporting a Vulnerability

Vulnerability reports should be submitted via **email** to the address listed in [.github/SECURITY.md:14](). The email address is managed programmatically — it is sourced from `repo_config.json` and patched into `SECURITY.md` by the `replace_security_policy_email.py` script (see [4](#4)).

Reporters are strongly encouraged to encrypt their submission using the repository's **PGP key** to prevent sensitive details from being disclosed in transit [.github/SECURITY.md:14]().

**Do** and **Do Not** guidance for reporters, as stated in [.github/SECURITY.md:28-32]():

| Action | Guidance |
|--------|----------|
| Provide detailed information | **Do** — include as much context as possible |
| Exploit the vulnerability | **Do not** — do not use the issue for unauthorized access |
| Disclose publicly before resolution | **Do not** — maintain confidentiality until a fix is released |

Sources: [.github/SECURITY.md:12-32]()

---

## Disclosure Process

The following diagram maps the lifecycle of a security report from initial submission through resolution, using the steps defined in [.github/SECURITY.md:18-26]().

**Diagram: Vulnerability Disclosure Lifecycle**

```mermaid
flowchart TD
    R["Reporter submits encrypted email"]
    A["Maintainer acknowledges report\n(within 48 hours)"]
    U["Maintainer provides detailed update\n(within 48 hours of acknowledgement)"]
    C["Confirm vulnerability and\ndetermine affected versions"]
    AU["Audit code for similar issues"]
    FIX["Prepare fixes for all\nsupported versions"]
    REL["Release fixes as soon as possible"]
    NOTIFY["Notify reporter of resolution"]

    R --> A
    A --> U
    U --> C
    C --> AU
    AU --> FIX
    FIX --> REL
    REL --> NOTIFY
```

Sources: [.github/SECURITY.md:18-26]()

---

## Response Timeline

| Milestone | Expected Timeframe |
|-----------|--------------------|
| Initial acknowledgement | Within 48 hours of receipt |
| Detailed status update | Within 48 hours of acknowledgement |
| Ongoing progress updates | As they become available |
| Fix released | As fast as possible for all supported versions |

Sources: [.github/SECURITY.md:20-24]()

---

## Confidentiality

The maintainer commits to the following confidentiality obligations [.github/SECURITY.md:25]():

- The report is handled with **strict confidentiality**.
- The reporter's **personal details will not be passed to third parties** without explicit permission.

---

## How the Contact Email Is Managed

The contact email address in `SECURITY.md` is not hardcoded manually. It is injected by the automation tooling at maintainer discretion.

**Diagram: Email Patching Data Flow (`replace_security_policy_email.py` → `SECURITY.md`)**

```mermaid
flowchart LR
    CFG[".github/py_repo_tools/repo_config.json\n(EMAIL field)"]
    SCRIPT[".github/py_repo_tools/replace_security_policy_email.py"]
    SEC[".github/SECURITY.md\n(contact email placeholder)"]
    WF[".github/workflows/Repo-Generator.yaml\n(Update_Security_Policy_EMAIL input)"]

    WF -->|"triggers"| SCRIPT
    CFG -->|"reads EMAIL"| SCRIPT
    SCRIPT -->|"reads + writes"| SEC
```

This means the email address visible in `SECURITY.md` may differ from `example@hello.com` (the placeholder) after the workflow has been run. For the canonical current contact address, refer to the live `SECURITY.md` file in the repository.

Sources: [.github/SECURITY.md:14](), `.github/py_repo_tools/replace_security_policy_email.py`, `.github/workflows/Repo-Generator.yaml`, `.github/py_repo_tools/repo_config.json`

---

# Page: Repository Automation

# Repository Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/py_repo_tools/generate_index_file.py](.github/py_repo_tools/generate_index_file.py)
- [.github/py_repo_tools/replace_code_of_conduct_info.py](.github/py_repo_tools/replace_code_of_conduct_info.py)
- [.github/py_repo_tools/replace_repo_links.py](.github/py_repo_tools/replace_repo_links.py)
- [.github/py_repo_tools/replace_security_policy_email.py](.github/py_repo_tools/replace_security_policy_email.py)
- [.github/py_repo_tools/repo_config.json](.github/py_repo_tools/repo_config.json)
- [.github/py_repo_tools/shell_scripts/github_downloader.sh](.github/py_repo_tools/shell_scripts/github_downloader.sh)
- [.github/workflows/Repo-Generator.yaml](.github/workflows/Repo-Generator.yaml)

</details>



This page covers the GitHub Actions workflow and the Python/shell maintenance scripts that automate repository upkeep tasks for this project. These components live entirely under `.github/` and operate on repository content files such as `README.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, and `assets/`. For information about the content of those files themselves, see [Overview](#1) and [Contributing](#3).

---

## Overview

The automation layer consists of one GitHub Actions workflow (`Repo-Generator.yaml`) that acts as a dispatcher, and a small collection of independent scripts under `.github/py_repo_tools/`. Each task is opt-in: a maintainer manually triggers the workflow from the GitHub UI and selects which tasks to run via boolean inputs. No task runs automatically on push or schedule.

All committed changes produced by the workflow are pushed back to the repository under the `github-actions[bot]` identity.

---

## Workflow Entry Point

**File:** [.github/workflows/Repo-Generator.yaml:1-137]()

The workflow is named `Repo Generator` and is triggered exclusively by `workflow_dispatch` — meaning it must be started manually from the GitHub Actions UI. It defines a single job, `Repo_Builder` (display name: `Repo Template Builder`), running on `ubuntu-20.04`.

### Inputs

All inputs are declared at [.github/workflows/Repo-Generator.yaml:5-38]().

| Input name | Type | Default | Purpose |
|---|---|---|---|
| `Replace_Links_In_Markdown` | boolean | false | Run `replace_repo_links.py` on `README.md` |
| `Update_Code_Of_Conduct_EMAIL` | boolean | false | Run `replace_code_of_conduct_info.py` on `CODE_OF_CONDUCT.md` |
| `Update_Security_Policy_EMAIL` | boolean | false | Run `replace_security_policy_email.py` on `SECURITY.md` |
| `Compress_Images` | boolean | false | Run `optimize-images` on `assets/` |
| `Generate_Table_Of_Contents` | boolean | false | Run `npx markdown-toc-gen` on `README.md` |
| `Generate_Metrics_File` | boolean | false | Run `lowlighter/metrics@v3.24` action |
| `Generate_Index_File` | boolean | false | Run `generate_index_file.py` to produce `index.html` |
| `Download_Files_Or_Folder` | string | `''` | Run `github_downloader.sh` with the given GitHub URL |

### Final Step: Commit and Push

Regardless of which tasks ran, the final step [.github/workflows/Repo-Generator.yaml:130-136]() always runs:

```
git config --global user.name "github-actions[bot]"
git add -A
git commit -m "Updated Content"
git push
```

This means triggering the workflow with no tasks selected will produce an empty commit.

---

## Workflow Dispatch and Task Flow

**Workflow dispatch and task routing diagram:**

```mermaid
flowchart TD
    MAINTAINER["Maintainer\n(GitHub Actions UI)"]
    MAINTAINER -->|"workflow_dispatch"| WF["Repo_Builder job\n(ubuntu-20.04)"]

    WF --> C1{"Replace_Links_In_Markdown?"}
    WF --> C2{"Generate_Metrics_File?"}
    WF --> C3{"Generate_Table_Of_Contents?"}
    WF --> C4{"Generate_Index_File?"}
    WF --> C5{"Compress_Images?"}
    WF --> C6{"Update_Code_Of_Conduct_EMAIL?"}
    WF --> C7{"Update_Security_Policy_EMAIL?"}
    WF --> C8{"Download_Files_Or_Folder != ''?"}

    C1 -->|"yes"| S1["replace_repo_links.py"]
    C2 -->|"yes"| S2["lowlighter/metrics@v3.24"]
    C3 -->|"yes"| S3["npx markdown-toc-gen update README.md"]
    C4 -->|"yes"| S4["generate_index_file.py"]
    C5 -->|"yes"| S5["optimize-images ./"]
    C6 -->|"yes"| S6["replace_code_of_conduct_info.py"]
    C7 -->|"yes"| S7["replace_security_policy_email.py"]
    C8 -->|"yes"| S8["github_downloader.sh"]

    S1 & S2 & S3 & S4 & S5 & S6 & S7 & S8 --> COMMIT["git add -A\ngit commit\ngit push"]
```

Sources: [.github/workflows/Repo-Generator.yaml:1-137]()

---

## Configuration: `repo_config.json`

**File:** [.github/py_repo_tools/repo_config.json:1-1]()

This JSON file is the shared configuration source for the three text-replacement scripts. Its current content is:

```json
{"Text_To_Replace": "MarketingPipeline/Awesome-Repo-Template", "Text_To_Replace_With": "YOUR_GITHUB_USERNAME/Your-Repo-Name", "EMAIL" : "test@example.com"}
```

| Key | Used by |
|---|---|
| `Text_To_Replace` | `replace_repo_links.py` |
| `Text_To_Replace_With` | `replace_repo_links.py` |
| `EMAIL` | `replace_code_of_conduct_info.py`, `replace_security_policy_email.py` |

To customize the automation for a fork, a maintainer updates these values before triggering the relevant workflow tasks.

---

## Script Reference

### `replace_repo_links.py`

**File:** [.github/py_repo_tools/replace_repo_links.py:1-36]()

Opens `repo_config.json` and reads `Text_To_Replace` and `Text_To_Replace_With`. Performs a plain-string `str.replace()` on the full contents of `README.md` and writes the result back in place.

- **Reads:** `.github/py_repo_tools/repo_config.json`, `README.md`
- **Writes:** `README.md`

---

### `replace_code_of_conduct_info.py`

**File:** [.github/py_repo_tools/replace_code_of_conduct_info.py:1-35]()

Opens `repo_config.json` and reads `EMAIL`. Replaces the hardcoded placeholder string `"example@hello.com"` with the configured email address in `.github/CODE_OF_CONDUCT.md`.

- **Reads:** `.github/py_repo_tools/repo_config.json`, `.github/CODE_OF_CONDUCT.md`
- **Writes:** `.github/CODE_OF_CONDUCT.md`

---

### `replace_security_policy_email.py`

**File:** [.github/py_repo_tools/replace_security_policy_email.py:1-35]()

Identical logic to `replace_code_of_conduct_info.py`, but targets `.github/SECURITY.md`. Replaces `"example@hello.com"` with `config['EMAIL']`.

- **Reads:** `.github/py_repo_tools/repo_config.json`, `.github/SECURITY.md`
- **Writes:** `.github/SECURITY.md`

---

### `generate_index_file.py`

**File:** [.github/py_repo_tools/generate_index_file.py:1-79]()

Produces a GitHub Pages–compatible `index.html` by combining:

1. **GitHub Repository API call** — reads the `INPUT_STORE` environment variable (set by the workflow to `${{ github.event.repository.url }}`), fetches JSON from that URL, and extracts `description`, `name`, and `owner.login` [.github/py_repo_tools/generate_index_file.py:14-21]().
2. **README.md contents** — read verbatim from `README.md` [.github/py_repo_tools/generate_index_file.py:27-36]().

The script writes `index.html` with a full HTML `<head>` containing Open Graph, Twitter Card, and primary meta tags built from the API data, followed by a `<body>` that renders the README using the `markdown-tag-GitHub.js` library via a `<github-md>` element [.github/py_repo_tools/generate_index_file.py:43-77]().

- **Reads:** GitHub API (via `INPUT_STORE` env var), `README.md`
- **Writes:** `index.html`
- **Env var required:** `INPUT_STORE` (the repository API URL)

---

### `github_downloader.sh`

**File:** [.github/py_repo_tools/shell_scripts/github_downloader.sh:1-27]()

A shell script that uses `svn export` to download a specific file or folder from any public GitHub repository. It accepts a GitHub URL as its first argument (`$1`), parses the user, project, branch, and subdirectory path from the URL, and runs:

```
svn --force export <constructed-svn-url> ./
```

The branch segment defaults to `trunk` (SVN's equivalent of `master`) unless a different branch name is detected at position `SECT[3]` of the parsed URL [.github/py_repo_tools/shell_scripts/github_downloader.sh:16-18]().

- **Input:** A GitHub URL passed as a workflow input string
- **Writes:** Downloaded files/folders to the current working directory

---

## Data Flow Diagram

**Script-to-file data flow, keyed to source files:**

```mermaid
flowchart LR
    CFG[".github/py_repo_tools/repo_config.json"]

    CFG -->|"Text_To_Replace\nText_To_Replace_With"| RRL[".github/py_repo_tools/replace_repo_links.py"]
    CFG -->|"EMAIL"| RCC[".github/py_repo_tools/replace_code_of_conduct_info.py"]
    CFG -->|"EMAIL"| RSP[".github/py_repo_tools/replace_security_policy_email.py"]

    RRL -->|"reads + writes"| README["README.md"]
    RCC -->|"reads + writes"| COC[".github/CODE_OF_CONDUCT.md"]
    RSP -->|"reads + writes"| SEC[".github/SECURITY.md"]

    GHAPI["GitHub Repository API\n(INPUT_STORE env var)"] --> GIF[".github/py_repo_tools/generate_index_file.py"]
    README -->|"reads"| GIF
    GIF -->|"writes"| IDX["index.html"]

    GHURL["Download_Files_Or_Folder\n(workflow input string)"] --> DL[".github/py_repo_tools/shell_scripts/github_downloader.sh"]
    DL -->|"svn export"| CWD["Working directory\n(arbitrary files)"]
```

Sources: [.github/py_repo_tools/repo_config.json:1-1](), [.github/py_repo_tools/replace_repo_links.py:1-36](), [.github/py_repo_tools/replace_code_of_conduct_info.py:1-35](), [.github/py_repo_tools/replace_security_policy_email.py:1-35](), [.github/py_repo_tools/generate_index_file.py:1-79](), [.github/py_repo_tools/shell_scripts/github_downloader.sh:1-27]()

---

## External Actions and Tools

| Step | Tool / Action | Version | Purpose |
|---|---|---|---|
| Generate Metrics | `lowlighter/metrics` | `v3.24` | Produces `stargazers-metrics.svg` using `plugin_stargazers` and `plugin_contributors` |
| Generate ToC | `npx markdown-toc-gen` | latest | Updates the table of contents section in `README.md` |
| Compress Images | `optimize-images` (pip) | latest | Losslessly compresses all images under `./` |
| Checkout | `actions/checkout` | `v2` | Checks out repository before all steps |

The metrics step requires a repository secret named `METRICS_TOKEN` to authenticate with the GitHub API [.github/workflows/Repo-Generator.yaml:57-70]().

Sources: [.github/workflows/Repo-Generator.yaml:55-104]()