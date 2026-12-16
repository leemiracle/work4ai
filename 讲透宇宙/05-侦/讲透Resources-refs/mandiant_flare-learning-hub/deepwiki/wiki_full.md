# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/logo.png](.github/logo.png)
- [README.md](README.md)

</details>



The FLARE Learning Hub provides reverse-engineering and malware analysis educational content created by the FLARE team (`[README.md:1-4]()`). This wiki page introduces the repository structure, the Google-Docs-plus-artifacts instructional model, and links to supporting child pages for environment setup, repository conventions, and project governance (`[README.md:6-14]()`).

## Core Architecture: The Google-Docs-Plus-Artifacts Model

The FLARE Learning Hub decouples instructional text from practical execution assets. Comprehensive course materials are authored and hosted as web-published Google Docs, while the corresponding hands-on exercise binaries, disassembler databases, trace files, and automation scripts are distributed directly within this repository (`[README.md:6-6]()`).

```mermaid
graph TD
    sub:NatLang["Natural Language Space"]
    sub:Code["Code Entity Space"]

    sub:NatLang -->|References| sub:Code

    sub:NatLang --> DocMACC["Malware Analysis Crash Course Doc\n(Google Docs)"]
    sub:NatLang --> DocGo["Go RE Reference Doc\n(Google Docs)"]
    sub:NatLang --> DocTTD["Time Travel Debugging Doc\n(Google Docs)"]

    sub:Code --> MACC_Dir["/macc Directory\n(Binaries, Labs, Exercises)"]
    sub:Code --> TTD_Dir["/ttd Directory\n(Traces, Shellcode, Scripts)"]
    sub:Code --> Root["README.md\n(Repository Entrypoint)"]

    DocMACC ==>|"Artifact Mapping"| MACC_Dir
    DocTTD ==>|"Trace Mapping"| TTD_Dir
```
*Sources: [README.md:1-63]()*

## Available Training Modules

The repository houses three primary educational modules, each targeting distinct facets of Windows reverse engineering (`[README.md:10-14]()`):

| Module Name | Directory / Reference | Focus Area |
| :--- | :--- | :--- |
| **Malware Analysis Crash Course** | `/macc` | x86 assembly fundamentals, custom labs, assembly hacking workflows (`[README.md:23-37]()`) |
| **The Go Reverse Engineering Reference** | Documentation-only | Language specifications, runtime internals, and PE layout for Go `1.24.0` (`[README.md:38-50]()`) |
| **Time Travel Debugging (TTD)** | `/ttd` | WinDbg trace recording, LINQ queries, and JavaScript automation (`[README.md:51-63]().md`) |

```mermaid
graph TD
    Hub["README.md Root Entrypoint"] --> MACC["Malware Analysis Crash Course\n(/macc)"]
    Hub --> Go["Go RE Reference\n(Documentation)"]
    Hub --> TTD["Time Travel Debugging\n(/ttd)"]

    MACC --> MACC_Artifacts["Lab Binaries & IDA Databases\n(apple, bomb, encStrings, Exercises.zip)"]
    TTD --> TTD_Artifacts["Trace Files & JS Scripts\n(ttd_prochollow.zip, decryptString.js)"]
```
*Sources: [README.md:10-63]()*

## Child Pages Overview

For specific operational guidelines and repository standards, consult the designated child pages:

- **Getting Started and Lab Environment**: Covers FLARE-VM provisioning, snapshot management, Intel x86-64 execution requirements, malware bin safety warnings, and the `flare` ZIP archive password convention. For details, see [Getting Started and Lab Environment](#1.1).
- **Repository Layout and Conventions**: Details directory mappings (`/macc`, `/ttd`), archive packaging standards, `.gitignore` rules, and asset naming schemes. For details, see [Repository Layout and Conventions](#1.2).
- **Project Governance: License and Contributions**: Outlines repository licensing terms, contribution restrictions (closed pull requests), and feedback channels via `flare-learning-hub@google.com`. For details, see [Project Governance: License and Contributions](#1.3).

*Sources: [README.md:15-68]()*

---

# Page: Getting Started and Lab Environment

# Getting Started and Lab Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [macc/README.md](macc/README.md)
- [ttd/README.md](ttd/README.md)

</details>



## Purpose and Scope
This section outlines the baseline environmental prerequisites, hypervisor configurations, security considerations, and archive extraction conventions required to deploy and execute exercises, labs, and demonstrations across all FLARE Learning Hub modules. Because the modules involve analyzing potentially malicious or intentionally obfuscated code, strict adherence to these isolation and setup guidelines is mandatory.

Sources: [README.md:1-22](), [macc/README.md:1-9]()

---

## 1. System Architecture and FLARE-VM Prerequisites

All modules hosted in the FLARE Learning Hub target and require an **Intel x86-64** execution environment [README.md:15-16](). To safely interact with analysis artifacts, disassembler databases, and scripts, analysts must provision an isolated virtual machine. 

The recommended provisioning framework is **FLARE-VM** [README.md:15-16](), an automated Windows-based security distribution tailored for reverse engineering. Furthermore, hypervisors supporting **snapshots** should be utilized to capture a clean initial state, allowing analysts to revert modifications after completing a lab or debugging session [README.md:15-16]().

For specific modules such as the Malware Analysis Crash Course (`/macc`), workspace directories must be mapped directly into the VM user profile [macc/README.md:1-3]().

```mermaid
graph TD
    HostSystem["Host Hypervisor (Intel x86-64)"] -->|Snapshot| CleanState["Clean VM Snapshot State"]
    CleanState -->|Provision| FlareVM["FLARE-VM Environment"]
    FlareVM -->|Directory Path| TargetDir["C:\Users\flare\Desktop\MACC\"]
    TargetDir --> MACCModules["Module Assets (/Demos, /Labs, /Exercises)"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1.1: VM Provisioning and Directory Mapping Workflow.*

Sources: [README.md:15-17](), [macc/README.md:1-3]()

---

## 2. Safety Warnings and Distributed Binaries

The repository distributes raw binaries, shellcode, script files, and disassembler databases crafted explicitly for educational demonstrations and reverse engineering practice [README.md:18-20](). 

Because these artifacts exhibit characteristics common to real-world threats (e.g., process hollowing, custom decryption routines, network beaconing), automated host-based security solutions, Endpoint Detection and Response (EDR) agents, and cloud antivirus scanners frequently flag them as malicious [README.md:18-20](). 

| Component Category | Potential Behavior Profile | Operational Restriction |
| :--- | :--- | :--- |
| **Lab Binaries** | Custom PE files, unpacked droppers, packed executables | Execute strictly inside an isolated FLARE-VM instance [README.md:18-20]() |
| **Shellcode Files** | Raw binary payloads (`.raw32`) | Do not execute natively on host machines [README.md:18-20]() |
| **Automation Scripts** | WinDbg JavaScript (`.js`) and batch scripts | Restrict execution to designated debugging environments |

*Note: The project maintainers assume no liability for damage or data loss resulting from executing distributed artifacts outside of a secured, isolated virtual machine [README.md:18-20]().*

Sources: [README.md:18-20]()

---

## 3. Archive Conventions and Password Policies

To prevent automated scanners or web crawlers from prematurely stripping or quarantining repository assets, all distributed archives are encrypted and password-protected [README.md:21](), [ttd/README.md:1-2](), [macc/README.md:1-2](). 

Across every directory in the FLARE Learning Hub repository—including module-specific packages and compressed exercise files—the universal plaintext password convention is enforced [README.md:21](), [ttd/README.md:1-2](), [macc/README.md:2]().

```mermaid
graph TD
    Archive["Compressed Archive (.zip)"] -->|Input Password| AuthCheck{Is Password 'flare'?}
    AuthCheck -->|Yes| Extract["Unpack Assets (/solutions, /originals, /Demos)"]
    AuthCheck -->|No| Reject["Extraction Denied"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1.2: Archive Extraction Authorization Logic.*

### Key Parameters:
* **Password:** `flare` [README.md:21](), [ttd/README.md:2](), [macc/README.md:2]()
* **Target Archives:** `Exercises.zip` [macc/README.md:6](), `lab01_01.zip` [ttd/README.md:3](), `ttd_prochollow.zip` [ttd/README.md:4](), and all supporting module packages.

Sources: [README.md:21](), [ttd/README.md:1-2](), [macc/README.md:1-2]()

---

# Page: Repository Layout and Conventions

# Repository Layout and Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [macc/README.md](macc/README.md)

</details>



## Overview and Purpose
This page details the repository structure, directory layout conventions, archive packaging standards, ignore rules, and asset naming schemes used across the FLARE Learning Hub. The repository maps individual learning modules into dedicated root directories (`/macc` and `/ttd`), standardizes archive distribution conventions (including the mandatory `flare` password), and organizes demo, lab, and exercise assets for consumption within FLARE-VM environments.

## Module Directory Mapping and Architecture
The repository organizes educational content into top-level directories corresponding to each learning module. Specifically, the Malware Analysis Crash Course module resides in `/macc` [README.md:28] and the Time Travel Debugging module resides in `/ttd` [README.md:56]. The Go Reverse Engineering Reference module is documentation-only and contains no runtime code or archive assets in the repository.

```
+-------------------------------------------------------------------+
|                        Repository Root                            |
+-------------------------------------------------------------------+
         |                          |                  |
         v                          v                  v
+------------------+      +-------------------+      +-------------+
|    /macc         |      |    /ttd           |      |  .gitignore |
+------------------+      +-------------------+      +-------------+
| Demos/           |      | Demos/            |
| Labs/            |      | Labs/             |
| Exercises.zip    |      | Scripts/          |
+------------------+      +-------------------+
```

Sources: `README.md:10-14`, `README.md:28`, `README.md:56`

## Archive Packaging and Password Conventions
To prevent automated scanners from inadvertently triggering security alerts or quarantining distributed training artifacts during repository clones, binary assets, databases, and sensitive scripts are packaged inside password-protected ZIP archives.

* **Archive Password**: The standardized decryption password for all password-protected ZIP files across the entire repository is `flare` [README.md:21].
* **VM Staging Location**: When deploying the course materials inside an isolated FLARE-VM environment, modules such as MACC should be extracted to standardized paths such as `C:\Users\flare\Desktop\MACC\` [macc/README.md:2].

Sources: `README.md:21`, `macc/README.md:2`

## Repository Ignore Rules (`.gitignore`)
The repository uses a lean `.gitignore` configuration focused primarily on eliminating operating system-generated metadata and thumbnail files that can pollute commits [.gitignore:1-9]. 

```
+-------------------------------------------------------------------+
|                           .gitignore                              |
+-------------------------------------------------------------------+
|  OS-Generated Files:                                              |
|  - .DS_Store / .DS_Store?                                         |
|  - Resource forks (._*)                                           |
|  - Spotlight and Trash indexes (.Spotlight-V100, .Trashes)        |
|  - Thumbnail caches (ehthumbs.db, Thumbs.db)                      |
+-------------------------------------------------------------------+
```

Sources: `.gitignore:1-9`

## Naming and Structure of Demos, Labs, and Exercises
Assets within the module directories (`/macc`, `/ttd`) adhere to predictable structural conventions that separate instructional media, raw deliverables, and interactive exercises.

* **Demos**: Contain reference binaries, cheat sheets (e.g., `X86 Assembly Hacking Zine.pdf` [macc/README.md:3]), and trace files designed for guided walkthroughs.
* **Labs**: Contain standalone challenges or scenario binaries (such as `apple`, `bomb`, `encStrings`, `guesser`, `quizshow`, and shellcode/raw payloads like `popcalc.raw32`).
* **Exercises**: Packaged as composite archives (e.g., `Exercises.zip`) that bundle target executables alongside disassembler databases (such as IDA `.idb` or `.i64` files). 

The `Exercises` workflow incorporates a strict separation of states:
1. `solutions/`: Contains completed binaries and corresponding disassembler databases [macc/README.md:7].
2. `originals/`: Contains pristine baseline files used to restore the environment [macc/README.md:8].
3. `reset_to_originals.bat`: A batch utility script executed via command-line that overwrites modified working files in `Exercises/` with clean copies from `Exercises/originals/` [macc/README.md:9].

```
+-------------------------------------------------------------------+
|                 Exercises Directory Workflow                      |
+-------------------------------------------------------------------+
|                                                                   |
|  +--------------------+        overwrites       +--------------+  |
|  | Exercises/originals| ----------------------> | Exercises/   |  |
|  +--------------------+                         +--------------+  |
|           ^                                             |         |
|           |             run reset_to_originals.bat      |         |
|           +---------------------------------------------+         |
|                                                                   |
+-------------------------------------------------------------------+
```

Sources: `macc/README.md:3-9`

---

# Page: Project Governance: License and Contributions

# Project Governance: License and Contributions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope
This section details the governance framework, licensing terms, contribution policies, and communication channels for the FLARE Learning Hub repository. It establishes the legal terms of use under the Apache License Version 2.0, clarifies the closed-to-pull-requests contribution posture, and specifies the official contact mechanisms for user feedback and community announcements.

Sources: `README.md:1-68]`, `CONTRIBUTING.md:1-2]`, `LICENSE:1-126`

---

## Licensing Terms (Apache License 2.0)
The repository and its associated documentation, scripts, and non-binary assets are distributed under the terms of the **Apache License, Version 2.0** [LICENSE:2-4]. 

Key legal provisions defined in the license text include:
- **Copyright License**: Grants a perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable copyright license to reproduce, prepare derivative works of, publicly display, publicly perform, sublicense, and distribute the work [LICENSE:67-72].
- **Patent License**: Grants a perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable patent license to make, use, sell, import, and transfer the work, conditional upon compliance with license terms [LICENSE:74-88].
- **Redistribution Conditions**: Any redistribution of source or object forms must include a copy of the Apache License 2.0, prominent notices of modified files, preservation of copyright/patent/trademark attribution notices, and inclusion of the `NOTICE` file if present [LICENSE:90-123].

### Diagram: Governance Artifacts to Code Entity Mapping
```mermaid
graph TD
  ProjectGovernance["Project Governance"] --> LicenseTerms["License Terms"]
  ProjectGovernance --> ContributionPolicy["Contribution Policy"]
  ProjectGovernance --> CommunicationChannels["Communication Channels"]
  
  LicenseTerms --> LicenseFile["LICENSE"]
  ContributionPolicy --> ContributingDoc["CONTRIBUTING.md"]
  ContributionPolicy --> ReadmeDoc["README.md"]
  
  CommunicationChannels --> FeedbackEmail["flare-learning-hub@google.com"]
  CommunicationChannels --> MailingList["flare-external@google.com"]
```
Sources: `README.md:64-68]`, `CONTRIBUTING.md:1-2]`, `LICENSE:1-126`

---

## Contribution Policy
The project maintains a restrictive contribution posture regarding direct code submissions [README.md:64-65, CONTRIBUTING.md:1-2]. Specifically, the repository is **not currently accepting external pull requests (PRs)** [README.md:64-65, CONTRIBUTING.md:1-2]. 

This policy ensures that the educational curriculum, disassembler databases, and lab artifacts remain centrally curated and stable for structured training environments. Although direct code contributions via PRs are disabled, the project actively encourages community engagement through alternative feedback mechanisms.

Sources: `README.md:64-65]`, `CONTRIBUTING.md:1-2`

---

## Feedback and Mailing List Channels
To facilitate bug reporting, errata notification, and general user feedback without open pull requests, specific communication endpoints are established [README.md:64-68, CONTRIBUTING.md:1-2]:

- **Feedback & Errata Channel**: Users can submit errata, suggestions, and feedback directly to `flare-learning-hub@google.com` [README.md:65, CONTRIBUTING.md:2].
- **Community Mailing List**: Community announcements and updates are distributed via the FLARE external mailing list. Subscriptions can be initiated by sending an email with the subject and body `subscribe` to `flare-external@google.com` [README.md:67-68].

### Diagram: Communication and Feedback Data Flow
```mermaid
graph LR
  Analyst["User / Analyst"] -->| "Errata and Suggestions" | FeedbackInbox["flare-learning-hub@google.com"]
  Analyst -->| "Subscribe Request" | MailingListServer["flare-external@google.com"]
  
  FeedbackInbox --> FlareTeam["FLARE Team"]
  MailingListServer --> CommunityAnnouncements["Community Announcements"]
```
Sources: `README.md:64-68]`, `CONTRIBUTING.md:1-2`

---

# Page: Malware Analysis Crash Course (/macc)

# Malware Analysis Crash Course (/macc)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [macc/README.md](macc/README.md)

</details>



This page provides an overview of the Malware Analysis Crash Course (`/macc`) module. The module is designed to teach manual reverse engineering by focusing on reading, interpreting, and manipulating assembly code, which remains essential for analyzing typical Windows malware [README.md:23-37](). 

As a parent page, this section summarizes the curriculum goals, directory structure, and resources available in the module. For in-depth technical details, see the respective child pages:
- MACC Demos and Reference Material
- MACC Labs
- Assembly Hacking Exercises Workflow

## Curriculum Overview and Directory Contents

The Malware Analysis Crash Course (`/macc`) starts with the fundamentals of x86 assembly and progressively introduces higher-level programming constructs and essential Windows operating system concepts [README.md:34-36]. The course emphasizes a learn-by-doing methodology through repetitive assembly writing, debugging, flash quizzes, and hands-on labs with solutions [README.md:36].

The module files should be extracted to `C:\Users\flare\Desktop\MACC\` within a FLARE-VM environment [macc/README.md:2](). All password-protected ZIP archives use the standard repository password `flare` [macc/README.md:2]().

```
MACC Module Architecture
+-------------------------------------------------------+
| /macc directory                                       |
|  - "X86 Assembly Hacking Zine.pdf"                    |
|  - Demos/ (Demo binaries & StructExample.zip)         |
|  - Labs/ (apple, bomb, encStrings, guesser, quizshow) |
|  - Exercises.zip (originals/, solutions/, bat)        |
+-------------------------------------------------------+
```

| Asset / Path | Description |
| --- | --- |
| `X86 Assembly Hacking Zine.pdf` | x86 assembly and IDA assembler/debugger cheatsheet [macc/README.md:3]() |
| `Demos/` | Demo binaries and reference archives (e.g., `StructExample.zip`) [macc/README.md:4]() |
| `Labs/` | Practical lab archives (`apple`, `bomb`, `encStrings`, `guesser`, `quizshow`) [macc/README.md:5]() |
| `Exercises.zip` | Interactive hacking exercises containing original binaries, solutions, and reset scripts [macc/README.md:6-9]() |

Sources: [README.md:23-37](), [macc/README.md:1-9]()

## MACC Demos and Reference Material

The reference materials and demonstration binaries in the `/macc/Demos/` directory support the core instructional concepts. The primary reference document is the `X86 Assembly Hacking Zine.pdf`, which acts as a quick-reference cheatsheet for x86 assembly instructions and IDA Pro usage [macc/README.md:3](). 

Demo archives such as `StructExample.zip` provide concrete examples of how data structures and high-level programming constructs are represented at the assembly level.

For details, see [MACC Demos and Reference Material](#2.1).

Sources: [README.md:23-37](), [macc/README.md:1-4]()

## MACC Labs

The `/macc/Labs/` directory houses several guided lab archives that test specific analysis skills. These labs provide hands-on practice with unpacking, string decryption, control-flow analysis, and basic debugging workflows. The lab catalog includes:
- `apple`
- `bomb`
- `encStrings`
- `guesser`
- `quizshow`

Each lab is packaged to allow students to apply techniques learned in the curriculum text and verify their findings.

For details, see [MACC Labs](#2.2).

Sources: [README.md:23-37](), [macc/README.md:5]()

## Assembly Hacking Exercises Workflow

The assembly hacking exercises are distributed via `Exercises.zip`. When extracted, this directory contains working targets as well as pre-generated IDA database files (`.idb` / `.i64`) [macc/README.md:6](). 

To support an iterative trial-and-error learning workflow, the environment provides:
- `originals/`: Clean baseline binaries and databases used for resetting [macc/README.md:8]().
- `solutions/`: Completed solutions and their respective IDA databases [macc/README.md:7]().
- `reset_to_originals.bat`: A batch script that overwrites modified exercise files with pristine copies from `originals/` [macc/README.md:9]().

For details, see [Assembly Hacking Exercises Workflow](#2.3).

Sources: [README.md:23-37](), [macc/README.md:6-9]()

---

# Page: MACC Demos and Reference Material

# MACC Demos and Reference Material

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [macc/Demos/StructExample.zip](macc/Demos/StructExample.zip)
- [macc/X86 Assembly Hacking Zine.pdf](macc/X86 Assembly Hacking Zine.pdf)

</details>



## Purpose and Scope
This page provides technical documentation for the reference materials and demonstration binaries bundled within the Malware Analysis Crash Course (`/macc`) module of the FLARE Learning Hub. Specifically, it details the content, structural layout, and educational utility of the *X86 Assembly Hacking Zine* (`macc/X86 Assembly Hacking Zine.pdf`) and the `StructExample` binary package (`macc/Demos/StructExample.zip`). These assets establish foundational x86 proficiency and reverse-engineering capabilities required before tackling advanced labs and exercises.

---

## 1. The X86 Assembly Hacking Zine Reference
The *X86 Assembly Hacking Zine* (`macc/X86 Assembly Hacking Zine.pdf`) serves as a condensed, highly portable architectural and instruction-set reference cheatsheet for x86-32 and x86-64 assembly analysis. It is designed to bridge high-level programming constructs directly to low-level assembly representations.

### Core Architectural Coverage
The zine documents several critical low-level mechanics:
* **General-Purpose Registers**: EAX/RAX, EBX/RBX, ECX/RCX, EDX/RDX, ESI/RSI, EDI/RDI, EBP/RBP, ESP/RSP, and the extended 64-bit registers (R8–R15).
* **Stack Operations**: Mechanics of `PUSH`, `POP`, `CALL`, and `RET`, detailing how the stack pointer (`ESP`/`RSP`) and base pointer (`EBP`/`RBP`) manipulate local variable frames and function arguments.
* **Control Flow and Conditionals**: Flags register (`EFLAGS`) evaluation via comparison (`CMP`) and test (`TEST`) instructions preceding conditional jumps (`JZ`, `JNZ`, `JL`, `JG`, etc.).
* **Calling Conventions**: Explicit breakdowns of `cdecl`, `stdcall`, `fastcall`, and the Microsoft x64 calling convention (register-based argument passing via RCX, RDX, R8, R9).

```mermaid
graph TD
    sub5["AssemblyReferenceSpace"]
        Zine["X86 Assembly Hacking Zine pdf"] --> Regs["General-Purpose Registers EAX R AX"]
        Zine --> Stack["Stack Frame Management EBP ESP"]
        Zine --> Flow["Control Flow Instructions CMP JZ"]
        Zine --> Conv["Calling Conventions cdecl stdcall fastcall"]

    Sources: macc/X86 Assembly Hacking Zine.pdf:1-1455
```
> Sources: `macc/X86 Assembly Hacking Zine.pdf:1-1455`

---

## 2. StructExample Demo Binary
The `StructExample.zip` archive contains `StructExample.exe` (`macc/Demos/StructExample.zip:1-26`), a targeted compiled binary engineered to demonstrate how high-level C/C++ structures translate into raw memory layouts, padding bytes, and member offsets in compiled x86/x64 binaries.

### Structure Layout and Alignment Analysis
When reverse engineering compiled binaries, identifying structure boundaries is essential for unpacking objects, parsing network protocols, and analyzing malware configuration blocks. `StructExample.exe` provides a clean implementation reference for:
* **Member Alignment and Padding**: Illustrating how compilers insert alignment bytes to align data types on natural boundaries (e.g., 4-byte boundaries for 32-bit integers, 8-byte boundaries for pointers on 64-bit platforms).
* **Nested Structures**: Demonstrating offsets of embedded structures within parent objects.
* **Array of Structures**: Computing stride sizes and iterating through arrays via pointer arithmetic (`base_address + index * sizeof(struct)`).

```mermaid
graph TD
    sub6["BinaryAnalysisWorkflow"]
        Zip["StructExample zip"] --> Exe["StructExample exe"]
        Exe --> Padding["Compiler Member Alignment and Padding Bytes"]
        Exe --> Offsets["Struct Member Offset Calculation"]
        Exe --> Arrays["Array Stride and Pointer Arithmetic"]

    Sources: macc/Demos/StructExample.zip:1-26
```
> Sources: `macc/Demos/StructExample.zip:1-26`

---

## 3. Integration with the MACC Curriculum
Both the *X86 Assembly Hacking Zine* and `StructExample.exe` are utilized as primary reference artifacts during the initial phases of the MACC module. Students cross-reference the zine while stepping through disassembly views in IDA Pro or x64dbg, using `StructExample.exe` to practice type reconstruction and local variable identification.

| Artifact Path | Artifact Type | Core Learning Objective |
| :--- | :--- | :--- |
| `macc/X86 Assembly Hacking Zine.pdf` | PDF Document | Quick-lookup cheatsheet for instruction semantics, registers, and stack layouts |
| `macc/Demos/StructExample.zip` | ZIP Archive | Hands-on binary analysis of structure padding, alignment, and member offsets |

> Sources: `macc/X86 Assembly Hacking Zine.pdf:1-1455`, `macc/Demos/StructExample.zip:1-26`

---

# Page: MACC Labs

# MACC Labs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [macc/Labs/apple.zip](macc/Labs/apple.zip)
- [macc/Labs/bomb.zip](macc/Labs/bomb.zip)
- [macc/Labs/encStrings.zip](macc/Labs/encStrings.zip)
- [macc/Labs/guesser.zip](macc/Labs/guesser.zip)
- [macc/Labs/quizshow.zip](macc/Labs/quizshow.zip)

</details>



## Purpose and Scope
This page catalogs the lab archives provided under the Malware Analysis Crash Course (`/macc`) module (`[macc/Labs/apple.zip:1-5]()`, `[macc/Labs/bomb.zip:1-7]()`, `[macc/Labs/encStrings.zip:1-35]()`, `[macc/Labs/guesser.zip:1-26]()`, `[macc/Labs/quizshow.zip:1-21]()`). Each archive is designed to exercise specific reverse engineering and malware analysis competencies, ranging from basic Portable Executable (`PE`) structure inspection and string decryption to control flow graph (CFG) navigation and state machine recovery using disassemblers like IDA Pro.

---

## Lab Archives Catalog

The MACC labs consist of packaged ZIP archives containing compiled Windows PE executables (`.exe`) and, in advanced tracks, pre-generated disassembler databases (`.i64`). The table below outlines the core binaries and the analytical skills emphasized by each lab.

| Archive Name | Target Binary | Companion Artifacts | Primary Analysis Skills Exercised |
| :--- | :--- | :--- | :--- |
| `apple.zip` | `apple.exe` `[macc/Labs/apple.zip:1-5]()` | None | Basic PE header analysis, import table parsing, static string extraction. |
| `bomb.zip` | `bomb.exe` `[macc/Labs/bomb.zip:1-7]()` | None | Control Flow Graph (CFG) analysis, conditional branch patching/solving, function call hierarchies. |
| `encStrings.zip` | `encStrings.exe` `[macc/Labs/encStrings.zip:1-35]()` | None | Identification of decoding loops, stack string reconstruction, programmatic decryption. |
| `guesser.zip` | `guesser.exe` `[macc/Labs/guesser.zip:1-26]()` | None | Dynamic vs. static input validation analysis, comparison operations, loop iteration tracking. |
| `quizshow.zip` | `quizshow.exe` `[macc/Labs/quizshow.zip:1-21]()` | `quizshow.exe.i64` `[macc/Labs/quizshow.zip:15-15]()` | Complex state machines, multi-function data flow tracking, IDA Pro database utilization. |

Sources: `[macc/Labs/apple.zip:1-5](), [macc/Labs/bomb.zip:1-7](), [macc/Labs/encStrings.zip:1-35](), [macc/Labs/guesser.zip:1-26](), [macc/Labs/quizshow.zip:1-21]()`

---

## Technical Breakdown of Lab Binaries

### 1. `apple.exe` (`apple.zip`)
`apple.exe` serves as an introductory binary (`[macc/Labs/apple.zip:1-5]()`) intended for validating basic static analysis tooling setup. Analysts inspect the `IMAGE_DOS_HEADER`, `IMAGE_NT_HEADERS`, and section headers (`.text`, `.data`, `.rdata`) to understand segment permissions and compiler artifacts.

*   **Key Concepts:** Import Address Table (IAT) resolution, entry point identification, string reference scanning.
*   **Data Flow:** Execution begins at the compiler-generated `mainCRTStartup`, initializing runtime dependencies before calling the primary user-defined function.

Sources: `[macc/Labs/apple.zip:1-5]()`

### 2. `bomb.exe` (`bomb.zip`)
Modeled after classic binary exploitation training challenges, `bomb.exe` (`[macc/Labs/bomb.zip:1-7]()`) implements a series of sequential validation phases. Each phase requires specific input strings or numerical arguments to avoid triggering a failure condition.

*   **Key Concepts:** Basic block analysis, conditional jumps (`jz`, `jnz`, `cmp`), stack frame inspection, function argument passing conventions (`rcx`, `rdx`, `r8`, `r9` on x64 or `esp`-relative offsets on x86).
*   **Analysis Workflow:** Analysts map out the CFG to identify comparison functions and extract expected magic values or passwords without executing the binary directly.

Sources: `[macc/Labs/bomb.zip:1-7]()`

### 3. `encStrings.exe` (`encStrings.zip`)
`encStrings.exe` (`[macc/Labs/encStrings.zip:1-35]`) evaluates an analyst's ability to locate and reverse custom string obfuscation routines. Critical configuration data or success messages are encrypted statically within the binary and decoded into memory at runtime.

*   **Key Concepts:** XOR/ROR decoding loops, pointer arithmetic, heap/stack allocation tracking, dynamic instrumentation using debuggers.
*   **Implementation Pattern:**
    ```c
    // Conceptual decoding pattern found in encStrings.exe
    void decrypt_strings(char *encrypted_buf, size_t len, unsigned char key) {
        for(size_t i = 0; i < len; i++) {
            encrypted_buf[i] = encrypted_buf[i] ^ key;
        }
    }
    ```

Sources: `[macc/Labs/encStrings.zip:1-35]()`

### 4. `guesser.exe` (`guesser.zip`)
`guesser.exe` (`[macc/Labs/guesser.zip:1-26]()`) introduces interactive input processing routines. It reads user input via standard input (`stdin`) and evaluates it against an algorithmic transformation rather than a static string comparison.

*   **Key Concepts:** Mathematical validation constraints, loop counters, array indexing vulnerabilities or validation checks, debugging conditional break points.

Sources: `[macc/Labs/guesser.zip:1-26]()`

### 5. `quizshow.exe` (`quizshow.zip`)
The most comprehensive lab in the series, `quizshow.exe` (`[macc/Labs/quizshow.zip:1-21]()`) is bundled with a pre-analyzed IDA Pro database (`quizshow.exe.i64`) (`[macc/Labs/quizshow.zip:15-15]()`). It implements a stateful command dispatcher mimicking a quiz show interface.

*   **Key Concepts:** Switch-case jump tables, function pointer arrays, global state structures, cross-referencing cross-module function calls.
*   **Database Utilization:** The accompanying `.i64` file allows analysts to review complex function naming, type definitions (`TIL`), and structural offset recoveries.

Sources: `[macc/Labs/quizshow.zip:1-21]()`

---

## Lab Analysis Architecture Mapping

The following diagram bridges natural language analytical concepts to concrete code entities, files, and disassembler artifacts within the repository structure.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Analysis Concepts"]
        PE[Basic PE Inspection]
        CFG[Control Flow & Branching]
        Dec[String Decryption]
        State[State Machine & Jump Tables]
    end

    subgraph CodeEntitySpace ["Code Entity & Artifact Space"]
        AppleArchive["macc/Labs/apple.zip"]
        ApplePE["apple.exe"]
        BombArchive["macc/Labs/bomb.zip"]
        BombPE["bomb.exe"]
        EncArchive["macc/Labs/encStrings.zip"]
        EncPE["encStrings.exe"]
        QuizArchive["macc/Labs/quizshow.zip"]
        QuizDB["quizshow.exe.i64"]
    end

    PE --> AppleArchive
    AppleArchive --> ApplePE
    CFG --> BombArchive
    BombArchive --> BombPE
    Dec --> EncArchive
    EncArchive --> EncPE
    State --> QuizArchive
    QuizArchive --> QuizDB
```
Sources: `[macc/Labs/apple.zip:1-5](), [macc/Labs/bomb.zip:1-7](), [macc/Labs/encStrings.zip:1-35](), [macc/Labs/quizshow.zip:1-21]()`

---

## Lab Execution and Triage Workflow

To effectively tackle the MACC labs, analysts typically follow a structured pipeline moving from archive extraction to static disassembly and dynamic verification.

```mermaid
graph LR
    Zip[ArchiveExtraction] --> Static[StaticAnalysis]
    Static --> IDA[DisassemblerDatabase]
    Static --> Debug[DynamicDebugging]
    IDA --> Solution[VerifyLogic]
    Debug --> Solution

    subgraph FileTargets
        Zip -->|macc/Labs/apple.zip| PE1[apple.exe]
        Zip -->|macc/Labs/quizshow.zip| PE2[quizshow.exe]
        IDA -->|macc/Labs/quizshow.zip| DB[quizshow.exe.i64]
    end
```
Sources: `[macc/Labs/apple.zip:1-5](), [macc/Labs/quizshow.zip:1-21]()`

---

# Page: Assembly Hacking Exercises Workflow

# Assembly Hacking Exercises Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [macc/Exercises/Exercises.zip](macc/Exercises/Exercises.zip)
- [macc/README.md](macc/README.md)

</details>



This page details the structural organization, file artifacts, and automated reset workflow for the assembly hacking exercises provided in the Malware Analysis Crash Course (`/macc`) module. These exercises enable practitioners to practice x86/x64 assembly modification, patching, and analysis using IDA Pro alongside custom target binaries [macc/README.md:6-9]().

## Exercise Archive Structure and Layout

The hacking exercises are packaged within a distributed archive named `Exercises.zip`, which resides inside the `/macc/Exercises/` directory structure [macc/README.md:6-9](). When extracted on a FLARE-VM instance, the archive unpacks a structured workspace containing working binaries, corresponding IDA Pro database files, reference solutions, and reset utilities [macc/README.md:6-9]().

The directory layout adheres to the following organization:

| Directory / File Path | Role / Description |
|-----------------------|--------------------|
| `macc/Exercises/Exercises.zip` | Primary compressed archive containing the exercise workspace, binaries, and IDA databases [macc/README.md:6-9](). |
| `macc/Exercises/originals/` | Storage directory for pristine, unmodified exercise binaries and initial database files. This directory must not be modified by the user [macc/README.md:8-9](). |
| `macc/Exercises/solutions/` | Storage directory containing fully completed exercise binaries and their corresponding solved IDA database files [macc/README.md:7-7](). |
| `macc/Exercises/reset_to_originals.bat` | Automation batch script used to restore the working exercise environment to its pristine initial state [macc/README.md:9-9](). |

```mermaid
graph TD
    A["MACCModuleRoot"] --> B["macc/README.md"]
    A --> C["Exercises.zip"]
    C --> D["originals/"]
    C --> E["solutions/"]
    C --> F["reset_to_originals.bat"]
    C --> G["blank.exe"]
    C --> H["blank.i64"]
```
*Sources: [macc/README.md:1-9](), [macc/Exercises/Exercises.zip:1-1]() *

## IDA Pro Database Files and Binaries

Each hacking exercise associates a compiled executable (such as `blank.exe`) with a pre-analyzed IDA Pro database file (such as `blank.i64` for 64-bit exercises or `.idb` for 32-bit exercises) [macc/Exercises/Exercises.zip:1-1](). 

* **Binaries (`.exe`)**: The target programs containing specific assembly routines, control flow checks, or cryptographic puzzles that need to be patched or reversed.
* **Database Files (`.i64` / `.idb`)**: Pre-configured IDA databases storing function names, cross-references, type definitions, and analysis metadata to accelerate the reverse-engineering workflow.

When users interact with the exercises, they perform edits directly on these databases and binaries within the root of the extracted working directory.

```mermaid
graph TD
    A["ExercisesDirectory"] --> B["blank.exe"]
    A --> C["blank.i64"]
    B --> D["ExecutableCodeSpace"]
    C --> E["IDAProMetadataSpace"]
```
*Sources: [macc/README.md:6-9](), [macc/Exercises/Exercises.zip:1-1]() *

## The Reset Workflow

During assembly hacking practice, modifications to control flow (such as altering conditional jumps, NOPing instructions, or patching return values) can corrupt the execution state or damage the database structure. To recover from incorrect modifications, a reset workflow is implemented via the `reset_to_originals.bat` automation script [macc/README.md:9-9]().

### Workflow Execution

1. **Error State Identification**: The analyst realizes that the working exercise binary (`blank.exe`) or database (`blank.i64`) is in an unrecoverable or overly modified state [macc/README.md:9-9]().
2. **Script Invocation**: The analyst executes `reset_to_originals.bat` from the command line interface within the exercise directory [macc/README.md:9-9]().
3. **Asset Overwrite**: The batch script reads the pristine files from `Exercises/originals/` and overwrites all active exercise binaries and IDA databases in the working directory [macc/README.md:8-9]().

```mermaid
graph TD
    A["UserCommandInvocation"] -->|Runs| B["reset_to_originals.bat"]
    B -->|ReadsPristineFiles| C["macc/Exercises/originals/"]
    C -->|OverwritesWorkingFiles| D["macc/Exercises/"]
    D --> E["RestoredBlankExe"]
    D --> F["RestoredBlankI64"]
```
*Sources: [macc/README.md:6-9]() *

---

# Page: Time Travel Debugging Module (/ttd)

# Time Travel Debugging Module (/ttd)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ttd/README.md](ttd/README.md)

</details>



## Purpose and Scope

The Time Travel Debugging (TTD) module provides an introduction to Microsoft's Time Travel Debugging technology within the context of Windows malware analysis and reverse engineering [README.md:51-62](). Maintained by Josh Stroschein and Jae Young Kim [README.md:52](), this module is hosted via a web-published Google Doc [README.md:51-54]() accompanied by artifact packages, demonstration traces, lab binaries, and automation scripts located in the `/ttd` directory [README.md:56](), [ttd/README.md:1-5](). 

This parent page outlines the core architectural concepts of TTD trace recording and replay, summarizes the demo and lab tracks, and introduces the WinDbg JavaScript automation capabilities. For exhaustive implementation details, see the child pages:
- [TTD Demos and Trace Files](#3.1)
- [Practical TTD Triage Lab Artifacts](#3.2)
- [TTD JavaScript Automation Scripts](#3.3)

Sources: [README.md:51-62](), [ttd/README.md:1-5]()

---

## Core Concepts: WinDbg Trace Recording and Replay

Time Travel Debugging records the execution of a user-mode process to produce a trace file (`.run`), allowing an analyst to execute code both forwards and backwards [README.md:58-60](). Unlike live debugging, which is strictly unidirectional, TTD records memory states, register values, and OS interactions through a transparent virtualization layer [README.md:58-60](). 

Key capabilities emphasized in this module include:
* **Rewind Execution**: Step backwards to pinpoint the exact instruction that corrupted memory or unpacked a payload [README.md:58-60]().
* **Trace Sharing**: Distribute self-contained `.run` files to team members, eliminating environmental discrepancies between analysis setups [README.md:60]().
* **Debugger Data Model and LINQ Queries**: Query the execution history programmatically using WinDbg's data model objects (`TTD.Memory`, `TTD.Calls`) to instantly locate module loads, API resolutions, and injection events [README.md:60]().

```mermaid
graph TD
    sub5["UserModeProcess"] -->|Recording| sub6["TraceFileRun"]
    sub6 -->|ReplayAndAnalysis| sub7["WinDbgDataModel"]
    sub7 -->|Querying| sub8["LINQAndJavaScriptAutomation"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: High-level flow from process execution recording to WinDbg data model queries.*

Sources: [README.md:58-60]()

---

## Module Layout and Artifact Organization

The `/ttd` module directory houses all local demonstration binaries, trace archives, lab files, and triage scripts [ttd/README.md:1-5](). Password-protected archives across the repository use the standard password `flare` [README.md:21](), [ttd/README.md:2]().

```mermaid
graph TD
    Root["/ttd"] --> Demos["Demos/"]
    Root --> Labs["Labs/"]
    Demos --> Lab01["lab01_01.zip"]
    Demos --> ExtHost["ttd_prochollow.zip (Google Drive)"]
    Labs --> LabFiles["Practical TTD Triage Lab Artifacts"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Directory layout and artifact organization within the `/ttd` module.*

Sources: [README.md:21](), [ttd/README.md:1-5]()

---

## TTD Demos and Trace Files

The demo track introduces analysts to basic trace navigation and advanced multi-stage malware scenarios. Artifacts include local demonstration packages like `lab01_01.zip` and externally hosted traces such as `ttd_prochollow.zip`, which captures a .NET dropper performing process hollowing [ttd/README.md:3-4]().

For detailed walkthroughs, trace consumption methods, and analysis steps, see [TTD Demos and Trace Files](#3.1).

Sources: [ttd/README.md:3-4]()

---

## Practical TTD Triage Lab Artifacts

The practical lab track equips analysts to handle real-world triage scenarios using TTD. Supporting artifacts in the `Labs/` directory include packed binaries, raw shellcode payloads like `popcalc.raw32`, string obfuscation samples (`encStrings.zip`), and FakeNet-NG HTTP listener capture configurations [ttd/README.md:5]().

For comprehensive lab instructions, artifact breakdowns, and solutions, see [Practical TTD Triage Lab Artifacts](#3.2).

Sources: [ttd/README.md:5]()

---

## TTD JavaScript Automation Scripts

WinDbg supports JavaScript providers that enable automation of repetitive debugging tasks, state extraction, and trace parsing. Within the FLARE Learning Hub, JavaScript utilities leverage objects such as `TTD.Memory` and `TTD.Calls` to automate string decryption recovery and dynamic API resolution discovery.

```mermaid
graph TD
    sub1["WinDbgJavaScriptProvider"] --> sub2["decryptService.js"]
    sub1 --> sub3["getDynResolutions.js"]
    sub2 --> sub4["TTD.Memory"]
    sub3 --> sub5["TTD.Calls"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: WinDbg JavaScript provider integration with TTD automation scripts and data model APIs.*

For detailed implementation walkthroughs of individual automation scripts, see [TTD JavaScript Automation Scripts](#3.3), including:
- [decryptString.js — Recovering Decrypted Strings](#3.3.1)
- [getDynResolutions.js — Dynamic API Resolution Discovery](#3.3.2)

Sources: [README.md:60](), [ttd/README.md:2-5]()

---

# Page: TTD Demos and Trace Files

# TTD Demos and Trace Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ttd/Demos/lab01_01.zip](ttd/Demos/lab01_01.zip)
- [ttd/README.md](ttd/README.md)

</details>



## Purpose and Scope
This section details the demo assets and trace files provided within the Time Travel Debugging (`/ttd`) module of the FLARE Learning Hub. It covers the local packaging of `lab01_01.zip`, the externally hosted `ttd_prochollow.zip` trace file for the multi-stage .NET dropper and process hollowing demo, and the mechanical workflow of how Time Travel Debugging (TTD) trace files are consumed and replayed using WinDbg.

Sources: [ttd/README.md:1-5]()

---

## Local Demo Assets: `lab01_01.zip`
The `ttd/Demos/` directory houses the primary artifacts used during foundational TTD analysis tutorials. Specifically, `lab01_01.zip` contains the target binary `lab01_01.exe` utilized throughout the "Analyzing a TTD Trace" module [ttd/README.md:2-3]().

* **Archive Security**: All password-protected ZIP archives across the repository enforce a uniform extraction password: `flare` [ttd/README.md:2]().
* **Contained Binaries**: `lab01_01.zip` extracts to `lab01_01.exe`, a controlled binary designed to showcase execution tracing, memory queries, and point-in-time debugging via WinDbg.

```
+---------------------------------------------------------------+
|                    "Natural Language Space"                   |
|              (Foundational TTD Analysis Tutorial)             |
+---------------------------------------------------------------+
                               |
                               v
+---------------------------------------------------------------+
|                    "Code Entity Space"                        |
|                                                               |
|  [ttd/README.md] ------------> [ttd/Demos/lab01_01.zip]       |
|                                       |                       |
|                                       v                       |
|                               [lab01_01.exe]                  |
+---------------------------------------------------------------+
```
Sources: [ttd/README.md:1-3](), [ttd/Demos/lab01_01.zip:1-2]()

---

## Externally Hosted Trace: `ttd_prochollow.zip`
Due to repository size constraints inherent to large binary trace outputs, complex multi-stage execution traces are hosted externally. 

* **Hosting Provider**: Google Drive [ttd/README.md:4]()
* **Target Archive**: `ttd_prochollow.zip` [ttd/README.md:4]()
* **Scenario**: "A Multi-Stage .NET Dropper with Signs of Process Hollowing" [ttd/README.md:4]()
* **Extraction**: Requires the standard repository password `flare` to extract the underlying `.run` trace file and supporting artifacts.

```
+---------------------------------------------------------------+
|                    "Natural Language Space"                   |
|         (.NET Dropper & Process Hollowing Scenario)           |
+---------------------------------------------------------------+
                               |
                               v
+---------------------------------------------------------------+
|                    "Code Entity Space"                        |
|                                                               |
|  [ttd/README.md:4] ---------> [ExternalURL:GoogleDrive]       |
|                                       |                       |
|                                       v                       |
|                               [ttd_prochollow.zip]            |
|                                       |                       |
|                                       v                       |
|                             [.run Trace Artifacts]            |
+---------------------------------------------------------------+
```
Sources: [ttd/README.md:2-4]()

---

## Trace Consumption and Replay Workflow
Time Travel Debugging traces record the complete execution of a user-mode process, enabling analysts to execute code both forwards and backwards in time. When a trace file (`.run`) is opened in WinDbg, the debugging engine consumes the recorded execution stream rather than live operating system memory or active process threads.

```
+-----------------------------------------------------------------+
|                     "Trace Replay Pipeline"                     |
+-----------------------------------------------------------------+

[ttd_prochollow.zip] / [lab01_01.zip]
         |
         v (Extract with password: "flare")
  [Execution Trace (.run)]
         |
         v
  [WinDbg Engine Execution Consumer]
         |
         +---> [Forward/Backward Execution Stepping]
         +---> [TTD.Memory & TTD.Calls Queries]
         +---> [JavaScript Automation (e.g. .js Scripts)]
```

### Key Replay Mechanics
1. **Trace Loading**: WinDbg loads the `.run` file, indexing the CPU registers, memory states, and API call history recorded during the recording session.
2. **Time Navigation (`SeekTo`)**: Analysts can jump instantly to specific instruction execution positions, thread events, or memory access breakpoints using position identifiers (e.g., `123:45`).
3. **Deterministic Playback**: Because all inputs, thread contexts, and system call returns are serialized within the trace file, execution can be replayed identically across different analysis machines without needing the original sandbox environment.

Sources: [ttd/README.md:1-5](), [ttd/Demos/lab01_01.zip:1-2]()

---

# Page: Practical TTD Triage Lab Artifacts

# Practical TTD Triage Lab Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ttd/Labs/FakeNet.html](ttd/Labs/FakeNet.html)
- [ttd/Labs/encStrings.zip](ttd/Labs/encStrings.zip)
- [ttd/Labs/popcalc.raw32](ttd/Labs/popcalc.raw32)

</details>



The purpose of this page is to document the lab binaries, shellcode payloads, and supporting network artifacts used in the Time Travel Debugging (TTD) module. Specifically, this covers `encStrings.zip` (containing the encrypted strings binary), `popcalc.raw32` (a 32-bit raw shellcode payload), and `FakeNet.html` (the accompanying FakeNet-NG HTTP listener template/capture page). These artifacts provide hands-on targets for practicing trace-based debugging, script automation, and network interaction triage within WinDbg.

---

## 1. `encStrings.zip` and the Target Binary

The `encStrings.zip` archive contains `encStrings.exe`, a sample Windows Portable Executable (PE) binary designed to demonstrate string obfuscation and the utility of TTD JavaScript automation [ttd/Labs/encStrings.zip:1-1](). 

### Implementation and Triage Role
`encStrings.exe` typically implements custom string encoding or encryption routines (such as single-byte XOR or rolling key operations) to hide indicators of compromise or configuration data. During standard debugging, analysts must step through decryption loops or set complex conditional breakpoints. Within the TTD workflow, `encStrings.exe` serves as the primary target for testing script-based memory inspection, such as `decryptString.js`, allowing analysts to seek directly to post-decryption states without manual emulation.

```mermaid
graph TD
    A[""encStrings.zip""] -->|Unpack| B[""encStrings.exe""]
    B -->|Execute under WinDbg| C[""TTD Trace Recording""]
    C -->|Automated Analysis| D[""decryptString.js""]
    D -->|Extract Decrypted Data| E[""Memory / String Output""]

    classDef default stroke:#000,fill:#fff;
```
*Sources: `ttd/Labs/encStrings.zip:1-1`*

---

## 2. `popcalc.raw32` Shellcode Payload

The `popcalc.raw32` file contains a position-independent 32-bit raw shellcode payload [ttd/Labs/popcalc.raw32:1-4](). 

### Data Flow and Execution Characteristics
Unlike standard PE binaries, raw shellcode lacks headers and an entry point defined by the OS loader. `popcalc.raw32` starts with standard bootstrap instructions (visible in its initial byte sequence `j0Y...`) designed to resolve APIs dynamically or execute a system command (typically spawning `calc.exe` for demonstration purposes) [ttd/Labs/popcalc.raw32:1-4](). 

In TTD triage labs, analysts use this artifact to practice:
* Loading raw binary blobs into a harness or debugger context.
* Recording execution traces of unmanaged instruction streams.
* Tracking register state transitions (`EAX`, `EBX`, `ESP`) during API resolution stubs.

```mermaid
graph TD
    A[""popcalc.raw32""] -->|Load into Harness| B[""Raw Memory Execution""]
    B -->|Record Trace| C[""WinDbg TTD Engine""]
    C -->|Analyze API Resolution| D[""Kernel32 / NTDLL Calls""]

    classDef default stroke:#000,fill:#fff;
```
*Sources: `ttd/Labs/popcalc.raw32:1-5`*

---

## 3. FakeNet-NG HTTP Listener Artifact (`FakeNet.html`)

The `ttd/Labs/FakeNet.html` file represents a static HTML capture or default response page associated with FakeNet-NG, a next-generation dynamic network analysis tool [ttd/Labs/FakeNet.html:1-38]().

### Structure and Content
The file contains an ASCII art banner, descriptive metadata about FakeNet-NG's capabilities as an HTTP listener, and contact information for the FLARE team (`FakeNet@mandiant.com`) [ttd/Labs/FakeNet.html:8-36](). 

```html
     ______      _  ________ _   _ ______ _______     _   _  _____
    |  ____/\   | |/ /  ____| \ | |  ____|__   __|   | \ | |/ ____|
    | |__ /  \  | ' /| |__  |  \| | |__     | |______|  \| | |  __
    |  __/ /\ \ |  < |  __| | . ` |  __|    | |______| . ` | | |_ |
    | | / ____ \| . \| |____| |\  | |____   | |      | |\  | |__| |
    | |/_/    \_\_|\_\______|_| \_|______|  |_|      |_| \_|\_____|

                       H T T P   L I S T E N E R
```
*[ttd/Labs/FakeNet.html:8-17]()*

In sandbox and triage environments, this page is served by FakeNet-NG when malware samples initiate HTTP check-ins or beaconing activity, allowing analysts to observe network requests without exposing external infrastructure.

```mermaid
graph TD
    A[""Malware Sample""] -->|HTTP Request| B[""FakeNet-NG Listener""]
    B -->|Serve Default Page| C[""FakeNet.html""]
    C -->|Log Request Metadata| D[""Network Analysis Session""]

    classDef default stroke:#000,fill:#fff;
```
*Sources: `ttd/Labs/FakeNet.html:1-38`*

---

# Page: TTD JavaScript Automation Scripts

# TTD JavaScript Automation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ttd/Labs/decryptString.js](ttd/Labs/decryptString.js)
- [ttd/Labs/getDynResolutions.js](ttd/Labs/getDynResolutions.js)

</details>



## Purpose and Scope

This parent page provides a high-level overview of the WinDbg JavaScript provider automation scripts included in the Time Travel Debugging (TTD) module of the FLARE Learning Hub. These scripts leverage the WinDbg JavaScript API to automate complex analysis tasks across recorded execution traces, such as recovering decrypted strings and discovering dynamically resolved APIs. 

As a parent page, this section outlines the core scripts and their architectural roles. For deep technical walkthroughs, implementation details, and step-by-step execution guides, refer to the child pages linked below:
- For string decryption automation, see [decryptString.js — Recovering Decrypted Strings](#3.3.1).
- For dynamic API resolution tracking, see [getDynResolutions.js — Dynamic API Resolution Discovery](#3.3.2).

Sources: `ttd/Labs/decryptString.js:1-37`, `ttd/Labs/getDynResolutions.js:1-104`

---

## Script Architecture Overview

The TTD JavaScript scripts interact directly with the WinDbg session, utilizing native TTD query engines like `TTD.Memory` and `TTD.Calls` to inspect execution history, register states, and memory contents. 

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Memory Execution Query"] -->|Triggers| B["invokeScript"]
      C["Dynamic API Resolution"] -->|Registers| D["initializeScript"]
    end

    subgraph "Code Entity Space"
      B --> E["ttd/Labs/decryptString.js:19"]
      D --> F["ttd/Labs/getDynResolutions.js:22"]
      E --> G["TTD.Memory"]
      F --> H["TTD.Calls"]
      H --> I["getDynResolutions"]
    end
```
Sources: `ttd/Labs/decryptString.js:19-21`, `ttd/Labs/getDynResolutions.js:22-37`

---

## 3.3.1. decryptString.js — Recovering Decrypted Strings

The script `decryptString.js` automates the extraction of runtime-decrypted strings from a target function within a TTD trace. By defining an `invokeScript` function [ttd/Labs/decryptString.js:19-37], it queries memory execution events at a specific address, seeks to each call instance, reads argument buffers from the stack via the `esp` register, steps out of the decryption function to capture the resulting plaintext, and logs the output.

For a comprehensive walkthrough of `TTD.Memory` execution queries, `SeekTo` navigation, stack argument parsing, and `debugLog` batching, see [decryptString.js — Recovering Decrypted Strings](#3.3.1).

Sources: `ttd/Labs/decryptString.js:1-37`

---

## 3.3.2. getDynResolutions.js — Dynamic API Resolution Discovery

The script `getDynResolutions.js` automates the identification of dynamically resolved modules and functions by analyzing calls to `GetProcAddress` and `LoadLibrary*` within a specified address range [ttd/Labs/getDynResolutions.js:27-37]. Through `initializeScript` [ttd/Labs/getDynResolutions.js:22-24], it exposes a convenient command alias `!gdr` [ttd/Labs/getDynResolutions.js:20], filters calls using LINQ expressions on `TTD.Calls` [ttd/Labs/getDynResolutions.js:37], and handles architecture-specific argument retrieval for both x64 fastcall and x86 stdcall conventions [ttd/Labs/getDynResolutions.js:53-73].

For detailed documentation on LINQ trace filtering, calling convention handling, and output formatting, see [getDynResolutions.js — Dynamic API Resolution Discovery](#3.3.2).

Sources: `ttd/Labs/getDynResolutions.js:1-104`

---

# Page: decryptString.js — Recovering Decrypted Strings

# decryptString.js — Recovering Decrypted Strings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ttd/Labs/decryptString.js](ttd/Labs/decryptString.js)

</details>



This page provides a technical walkthrough of `ttd/Labs/decryptString.js`, a WinDbg JavaScript automation script designed to automate string decryption recovery using Time Travel Debugging (TTD) traces [ttd/Labs/decryptString.js:1-37](). It covers memory execution queries, timeline seeking, stack-based argument extraction, function step-out execution (`gu`), memory string reads, and result batching.

Sources: [ttd/Labs/decryptString.js:1-37]()

---

## 1. Script Architecture and Entry Point

The script runs inside the WinDbg JavaScript engine environment [ttd/Labs/decryptString.js:15-17](). The entry point is the `invokeScript()` function, which acts as the orchestrator for querying the TTD trace, extracting parameters from the stack, executing until function return, and retrieving decrypted strings [ttd/Labs/decryptString.js:19-37]().

```mermaid
graph TD
  A["Start invokeScript"] --> B["Query TTD Memory Execution: ttd/Labs/decryptString.js:21"]
  B --> C["Iterate Over Trace Calls: ttd/Labs/decryptString.js:25"]
  C --> D["Process Individual Call Stack"]

  subgraph Code Entities
    B
    C
  end
```

*Figure 1: Script initialization and iteration entry point mapping.*

Sources: [ttd/Labs/decryptString.js:15-37]()

---

## 2. TTD Memory Execution Queries and `SeekTo`

To locate where string decryption routines execute, `invokeScript()` invokes `host.currentSession.TTD.Memory()` [ttd/Labs/decryptString.js:21-21](). This queries the TTD trace for execution events (`'e'`) targeting the specific memory address range `0x401038` to `0x401039` [ttd/Labs/decryptString.js:21-21]().

For each execution instance returned in the resulting collection, the script retrieves the starting timestamp (`TimeStart`) and repositions the debugger timeline to that exact moment using `.SeekTo()` [ttd/Labs/decryptString.js:25-26]().

```mermaid
graph TD
  subgraph Natural Language Space
    NS1["Locate Decryption Function Calls"] --> NS2["Jump to Execution Timestamp"]
  end

  subgraph Code Entity Space
    CE1["host.currentSession.TTD.Memory(0x401038, 0x401039, 'e')"] --> CE2["call.TimeStart.SeekTo()"]
  end

  NS1 --- CE1
  NS2 --- CE2
```

*Figure 2: Bridging natural language trace queries to `TTD.Memory` and `SeekTo` code entities.*

Sources: [ttd/Labs/decryptString.js:21-26]()

---

## 3. Stack-Based Argument Parsing via `esp`

Once the debugger session is aligned to the exact call invocation via `SeekTo()`, the script reads arguments directly from the stack using CPU pseudo-registers [ttd/Labs/decryptString.js:26-28](). 

It accesses the current thread's stack pointer `esp`, adds an offset of `8` bytes to locate the target argument slot, and reads a 4-byte memory value representing the decryption buffer address (`secondArgAddress`) [ttd/Labs/decryptString.js:27-28]().

```javascript
const secondArgAddress = host.currentThread.Registers.User.esp.add(8)
const decryptBufAddress = host.memory.readMemoryValues(secondArgAddress, 1, 4)[0];
```
*(Source: [ttd/Labs/decryptString.js:27-28]())*

Sources: [ttd/Labs/decryptString.js:26-28]()

---

## 4. Function Step-Out (`gu`) and String Extraction

After capturing the target buffer address, the script executes the debugger control command `"gu"` (Go Up) to run until the current function returns [ttd/Labs/decryptString.js:29-29](). At this point, the decryption routine has completed its execution, populating the buffer with plaintext.

The script then reads the null-terminated string out of memory from `decryptBufAddress` using `host.memory.readString()` and pushes the formatted result to an array [ttd/Labs/decryptString.js:30-31]().

```mermaid
graph TD
  A["Execute gu Control Command: ttd/Labs/decryptString.js:29"] --> B["Run Until Function Returns"]
  B --> C["Read Decrypted String from Buffer: ttd/Labs/decryptString.js:30"]
  C --> D["Push Formatted Result to Array: ttd/Labs/decryptString.js:31"]
```

*Figure 3: Function return execution and string extraction workflow.*

Sources: [ttd/Labs/decryptString.js:29-32]()

---

## 5. Debug Log Batching

Rather than writing to the diagnostics console inside the main loop iteration, `invokeScript()` collects all formatted strings in a `lines` array [ttd/Labs/decryptString.js:23-32](). 

After processing all instances returned by the `TTD.Memory` query, a secondary loop iterates over the collected lines and dispatches them to the WinDbg output window in batch using `host.diagnostics.debugLog()` [ttd/Labs/decryptString.js:34-36]().

Sources: [ttd/Labs/decryptString.js:23-37]()

---

# Page: getDynResolutions.js — Dynamic API Resolution Discovery

# getDynResolutions.js — Dynamic API Resolution Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ttd/Labs/getDynResolutions.js](ttd/Labs/getDynResolutions.js)

</details>



## Purpose and Scope

The `getDynResolutions.js` script automates the discovery of dynamically resolved API functions and loaded modules within a Time Travel Debugging (TTD) trace. It targets common dynamic resolution mechanisms (`kernel32!GetProcAddress`, `kernel32!LoadLibraryA`, `kernel32!LoadLibraryW`) by querying recorded execution traces, extracting architecture-specific arguments (handling x86 stdcall vs x64 fastcall conventions), and outputting resolved module and function names along with their return addresses.

Sources: [ttd/Labs/getDynResolutions.js:1-104]()

---

## Script Initialization and Alias Registration

The script exposes an initialization hook recognized by the WinDbg JavaScript provider. `initializeScript()` registers a function alias `gdr` that maps directly to the core analysis routine `getDynResolutions` [ttd/Labs/getDynResolutions.js:19-24].

```javascript
function initializeScript() {
	return [new host.functionAlias(getDynResolutions, 'gdr')];
}
```

This allows analysts to invoke the script inside WinDbg using the shortcut command:
```windbg
!gdr @$startAddr @$endAddr
```

```mermaid
graph TD
    A["UserCommand(!gdr)"] --> B["initializeScript()"]
    B --> C["host.functionAlias(getDynResolutions,gdr)"]
    C --> D["getDynResolutions(startAddr,endAddr)"]
```
*Figure 1: Initialization and command registration flow linking the user alias to `getDynResolutions` [ttd/Labs/getDynResolutions.js:19-24].*

Sources: [ttd/Labs/getDynResolutions.js:19-24]()

---

## TTD Call Querying and LINQ Filtering

The core logic resides in `getDynResolutions(startAddr, endAddr)`, which queries the current debugging session's TTD trace [ttd/Labs/getDynResolutions.js:32-37]. It retrieves all historical calls to `kernel32!GetProcAddress` and any variation of `kernel32!LoadLibrary*` [ttd/Labs/getDynResolutions.js:37].

The raw call set is refined using a LINQ method chain [ttd/Labs/getDynResolutions.js:37]:
1. `.Where(c => c.ReturnAddress > startAddr && c.ReturnAddress < endAddr)`: Filters calls occurring within the user-specified instruction address boundary.
2. `.GroupBy(m => m.ReturnAddress)`: Groups duplicate invocation records by their return address.
3. `.Select(n => n.First())`: Selects the first occurrence from each group to deduplicate entries.
4. `.OrderBy(p => p.TimeStart)`: Sorts the resulting calls chronologically based on execution timestamp.

Sources: [ttd/Labs/getDynResolutions.js:32-37]()

---

## Architecture-Dependent Argument Extraction

Because calling conventions differ between 32-bit (x86) and 64-bit (x64) Windows binaries, the script queries the debugger's pseudo-registers to determine pointer size (`ptrsize`) and branches accordingly [ttd/Labs/getDynResolutions.js:38-73].

```javascript
const is64Bit = host.namespace.Debugger.State.PseudoRegisters.General.ptrsize == 8;
```

### x64 Fastcall Convention
On x64 architectures, arguments are passed via registers [ttd/Labs/getDynResolutions.js:53-59]:
* For `GetProcAddress`, the second argument (the API name string pointer) resides in `rdx` [ttd/Labs/getDynResolutions.js:55-56].
* For `LoadLibraryA` or `LoadLibraryW`, the first argument (the module name string pointer) resides in `rcx` [ttd/Labs/getDynResolutions.js:57-59].

### x86 Stdcall Convention
On x86 architectures, arguments are passed on the stack referenced by `esp` [ttd/Labs/getDynResolutions.js:60-73]:
* For `GetProcAddress`, the second argument is located at `[esp + 8]` [ttd/Labs/getDynResolutions.js:64-66].
* For `LoadLibraryA` or `LoadLibraryW`, the first argument is located at `[esp + 4]` [ttd/Labs/getDynResolutions.js:67-70].
* The 4-byte pointer value is read explicitly using `host.memory.readMemoryValues` [ttd/Labs/getDynResolutions.js:71-73].

```mermaid
graph TD
    A["getDynResolutions(startAddr,endAddr)"] --> B{"is64Bit?"}
    B -- "True (ptrsize == 8)" --> C["X64FastcallEvaluation"]
    B -- "False (ptrsize == 4)" --> D["X86StdcallEvaluation"]
    C --> E{"functionName.includes(GetProcAddress)"}
    E -- "True" --> F["namePointer = regs.rdx"]
    E -- "False" --> G["namePointer = regs.rcx"]
    D --> H{"functionName.includes(GetProcAddress)"}
    H -- "True" --> I["namePointerAddress = esp.add(8)"]
    H -- "False" --> J["namePointerAddress = esp.add(4)"]
    I --> K["host.memory.readMemoryValues(namePointerAddress, 1, 4)"]
    J --> K
```
*Figure 2: Architecture branch resolution and register/stack extraction mapping inside `getDynResolutions` [ttd/Labs/getDynResolutions.js:38-73].*

Sources: [ttd/Labs/getDynResolutions.js:38-73]()

---

## Memory Reading and Output Formatting

Once the valid `namePointer` is isolated, the script moves the debugger execution context to the precise timestamp of the call using `call.TimeStart.SeekTo()` [ttd/Labs/getDynResolutions.js:46]. 

It inspects the API name to determine string type and category [ttd/Labs/getDynResolutions.js:80-89]:
* If `functionName.includes('LoadLibraryW')`, it reads a wide character string via `host.memory.readWideString(namePointer)` [ttd/Labs/getDynResolutions.js:82-83].
* Otherwise, it reads an ANSI string via `host.memory.readString(namePointer)` [ttd/Labs/getDynResolutions.js:84-85].
* If `functionName.includes('GetProcAddress')`, the resolution type is marked as `'function'`; otherwise, it defaults to `'module'` [ttd/Labs/getDynResolutions.js:86-88].

Finally, the results are formatted and logged to the debugger console using `host.diagnostics.debugLog` [ttd/Labs/getDynResolutions.js:91-103]:

```javascript
const returnAddress = call.ReturnAddress.toString(16);
lines.push(`${i}. Resolved ${resolutionType}: ${resolvedName} at address 0x${returnAddress}\r\n`);
```

Sources: [ttd/Labs/getDynResolutions.js:43-104]()

---

# Page: The Go Reverse Engineering Reference

# The Go Reverse Engineering Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The Go Reverse Engineering Reference module provides a comprehensive technical guide for analyzing Go executables [README.md:38-43](). Authored by Jae Young Kim [README.md:39](), the module is hosted as an external, web-published Google Document linked from the FLARE Learning Hub [README.md:6, README.md:38](). 

The reference scope is strictly constrained to **Windows AMD64 executables compiled with Go version 1.24.0** [README.md:49](). Unlike the Malware Analysis Crash Course (`/macc`) and Time Travel Debugging (`/ttd`) modules, this module contains **no repository artifacts** (such as lab binaries, disassembler databases, or automation scripts) because it functions entirely as a documentation-only reference guide [README.md:6, README.md:28, README.md:56].

Sources: `README.md:1-50`

---

## 1. Language Reference

The Language Reference section breaks down individual Go language constructs and details how the Go compiler (`cmd/compile`) implements them at the assembly level [README.md:45](). Key areas covered include:
* **Composite Types**: Implementation of slices, maps, and interface tables (`itab`).
* **Concurrency Primitives**: Internal structures governing channels (`hchan`) and goroutines (`g`, `m`, `p` scheduling model).
* **Control Flow & Error Handling**: Mechanics of `defer`, `panic`, and `recover` execution wrappers.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Language Concepts"]
        A["SliceManipulation"]
        B["InterfaceDispatch"]
        C["GoroutineScheduling"]
    end
    subgraph CodeEntitySpace ["Go Compiler & Runtime Entities"]
        D["cmd/compile.(*SliceType)"]
        E["runtime.itab"]
        F["runtime.g"]
    end
    A --> D
    B --> E
    C --> F
```
*Figure 1: Mapping Natural Language Go language constructs to compiler and runtime code entities.*

Sources: `README.md:38-50`

---

## 2. Runtime Reference

The Runtime Reference section examines the core subsystems of the Go runtime (`pkg/runtime`) required to execute compiled binaries [README.md:46](). 

### Key Topics
* **Program Initialization**: The sequence of execution leading from the entry point to `runtime.main`, including package initialization order [README.md:46]().
* **Runtime Type Descriptors**: How reflection and type assertions locate metadata structures like `runtime._type` [README.md:46]().
* **Write Barriers**: Garbage collection synchronization mechanisms implemented via `runtime.writebarrier` [README.md:46]().
* **Compiler-Emitted Functions**: Comprehensive listing and contextual explanation of helper routines injected by the compiler (e.g., memory allocators, channel operations) [README.md:46]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Runtime Topics"]
        G["ProgramInitialization"]
        H["TypeDescriptors"]
        I["WriteBarriers"]
    end
    subgraph CodeEntitySpace ["Go Runtime Symbols"]
        J["runtime.main"]
        K["runtime._type"]
        L["runtime.writebarrier"]
    end
    G --> J
    H --> K
    I --> L
```
*Figure 2: Mapping runtime topics to core runtime functions and structures.*

Sources: `README.md:38-50`

---

## 3. Executable Reference

The Executable Reference section details the binary layout of Windows Go executables (PE format) [README.md:47](). The goal of this section is to enable analysts to identify, parse, and contextualize specialized data sections and metadata embedded by the Go toolchain [README.md:47]().

### Covered Elements
* **Go Build ID**: Binary identification headers.
* **pclntab**: Program counter line table (`runtime.pcHeader`), used for function name recovery and stack trace generation.
* **moduledata**: The `runtime.moduledata` structure linking all loaded modules, symbols, types, and GC pointers.

Sources: `README.md:38-50`

---

## 4. Absence of Repository Artifacts

Unlike other modules in the FLARE Learning Hub, the Go Reverse Engineering Reference contains no local assets under a module directory (`/go` or similar) [README.md:6, README.md:28, README.md:56]. 

* **Documentation-Only Model**: The reference is fully expressed through its external Google Doc (`https://docs.google.com/document/d/1AG76FBur7aagm36o-hNbny1X1Q3_IGHEjbP-JDsrJH4`) [README.md:38-41].
* **No Hands-On Binaries**: Because version 1.24.0 introduced specific compiler and runtime layout changes, the reference relies on conceptual code patterns and standard library disassembly rather than static lab exercises [README.md:43-49].

Sources: `README.md:6, README.md:38-50`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [macc/README.md](macc/README.md)
- [ttd/Labs/decryptString.js](ttd/Labs/decryptString.js)
- [ttd/Labs/getDynResolutions.js](ttd/Labs/getDynResolutions.js)
- [ttd/README.md](ttd/README.md)

</details>



## Purpose and Scope
This page defines domain-specific terms, reverse engineering concepts, curriculum modules, and codebase artifacts utilized across the FLARE Learning Hub. Each term is cross-referenced with code snippets, scripting logic, and file locations within the repository.

---

## 1. Core Environment and Curriculum Terms

### FLARE
The **Firewall, Labs, and Research Enhancement** (FLARE) team at Mandiant/Google, responsible for creating the educational content, tooling, and malware analysis resources distributed in this repository.
* **Sources:** `[README.md:1-4]()`

### FLARE-VM
A fully customizable, Windows-based security distribution and virtual machine provisioning framework recommended for hosting lab exercises, malware samples, and analysis tooling.
* **Sources:** `[README.md:16-16](), [macc/README.md:2-2]()`

### MACC (Malware Analysis Crash Course)
The curriculum module (`/macc`) focused on reading, interpreting, and manipulating x86 assembly code and Windows internals for malware analysis.
* **Sources:** `[README.md:23-28](), [macc/README.md:1-2]()`

### TTD (Time Travel Debugging)
A WinDbg feature that records process execution into a replayable trace file, enabling both forward and backward step analysis.
* **Sources:** `[README.md:51-60](), [ttd/README.md:1-3]()`

### `flare` password
The universal password required to extract any password-protected ZIP archives distributed across the repository modules.
* **Sources:** `[README.md:21-21](), [ttd/README.md:2-2](), [macc/README.md:2-2]()`

---

## 2. Time Travel Debugging & WinDbg Concepts

### trace file
An execution recording (`.run`) generated by TTD that preserves application state, thread execution paths, and memory contents for bi-directional debugging and sharing.
* **Sources:** `[README.md:58-60](), [ttd/README.md:3-4]()`

### SeekTo
A WinDbg JavaScript automation method invoked on execution timeline objects (`TimeStart`) to reposition the debugger context to an exact point in a TTD trace.
* **Code Implementation:** `[ttd/Labs/decryptString.js:26-26](), [ttd/Labs/getDynResolutions.js:46-46]()`
* **Sources:** `[ttd/Labs/decryptString.js:26-26](), [ttd/Labs/getDynResolutions.js:46-46]()`

### TTD.Calls
A debugger data model query method used to filter and extract all function invocation records matching specified signatures (e.g., `kernel32!GetProcAddress`) from a trace.
* **Code Implementation:** `[ttd/Labs/getDynResolutions.js:37-37]()`
* **Sources:** `[ttd/Labs/getDynResolutions.js:37-37]()`

### pseudo-registers
Diagnostic environment variables exposed by the WinDbg data model (e.g., `host.namespace.Debugger.State.PseudoRegisters`) to inspect execution context, thread state, and architecture properties.
* **Code Implementation:** `[ttd/Labs/getDynResolutions.js:38-38]()`
* **Sources:** `[ttd/Labs/getDynResolutions.js:38-38]()`

### ptrsize
A pseudo-register property indicating the target process pointer size in bytes (evaluating to `8` for 64-bit processes and `4` for 32-bit processes).
* **Code Implementation:** `[ttd/Labs/getDynResolutions.js:38-38]()`
* **Sources:** `[ttd/Labs/getDynResolutions.js:38-38]()`

```mermaid
graph TD
    A["host.currentSession.TTD.Calls"] --> B["LINQ Filter .Where() & .GroupBy()"]
    B --> C["host.namespace.Debugger.State.PseudoRegisters.General.ptrsize"]
    C -->| "ptrsize == 8 (x64)" | D["Extract from RCX/RDX Registers"]
    C -->| "ptrsize == 4 (x86)" | E["Extract from Stack esp Offsets"]
    D --> F["call.TimeStart.SeekTo()"]
    E --> F
```
* **Sources:** `[ttd/Labs/getDynResolutions.js:37-73]()`

---

## 3. Windows Architecture & API Resolution

### fastcall / stdcall
Calling conventions dictating how function arguments are passed:
* **`fastcall` (x64):** Passes initial parameters through registers such as `rcx` (1st argument) and `rdx` (2nd argument).
* **`stdcall` (x86):** Passes parameters sequentially on the stack relative to the stack pointer (`esp`).
* **Code Implementation:** `[ttd/Labs/getDynResolutions.js:52-73]()`
* **Sources:** `[ttd/Labs/getDynResolutions.js:52-73]()`

### GetProcAddress
A Windows API function used to dynamically retrieve the memory address of an exported function from a loaded DLL. Filtered and analyzed via TTD automation scripts.
* **Code Implementation:** `[ttd/Labs/getDynResolutions.js:37-37](), [ttd/Labs/getDynResolutions.js:55-55](), [ttd/Labs/getDynResolutions.js:64-64](), [ttd/Labs/getDynResolutions.js:86-86]()`
* **Sources:** `[ttd/Labs/getDynResolutions.js:37-86]()`

### LoadLibraryA / LoadLibraryW
Windows API functions (ASCII and Wide string variants, respectively) used to load DLL modules into a process address space dynamically during runtime.
* **Code Implementation:** `[ttd/Labs/getDynResolutions.js:37-37](), [ttd/Labs/getDynResolutions.js:57-57](), [ttd/Labs/getDynResolutions.js:67-67](), [ttd/Labs/getDynResolutions.js:82-82]()`
* **Sources:** `[ttd/Labs/getDynResolutions.js:37-82]()`

---

## 4. Malware Analysis Artifacts & Tools

### process hollowing
A malicious injection technique where a legitimate parent process is created in a suspended state, its memory contents unmapped/replaced, and payloads injected before resuming execution.
* **Sources:** `[README.md:60-60](), [ttd/README.md:4-4]()`

### .NET dropper
A compiled managed-code wrapper designed to evade static detection, unpack secondary shellcode or binaries, and execute them in memory.
* **Sources:** `[README.md:60-60](), [ttd/README.md:4-4]()`

### shellcode & raw32
Independent, position-insensitive blocks of machine code (`.raw32`) designed to be injected and executed directly in memory without standard PE header loading.
* **Sources:** `[README.md:60-60]()`

### IDA database (.idb / .i64)
Disassembler project database files generated by IDA Pro representing analyzed binaries (32-bit `.idb` or 64-bit `.i64`) containing functions, cross-references, and comments.
* **Sources:** `[README.md:6-6](), [macc/README.md:6-8]()`

### FakeNet-NG
A dynamic network analysis tool simulating common network services (HTTP, DNS, TCP/UDP) to capture and inspect malware network traffic in an isolated environment.
* **Sources:** `[README.md:16-16]()`

### Exercises originals / solutions
Structured subdirectories under `/macc/Exercises/`:
* `originals/`: Pristine backup copies used to reset lab states.
* `solutions/`: Completed binaries and matching IDA databases demonstrating correct exercise outcomes.
* **Sources:** `[macc/README.md:7-8]()`

### reset_to_originals.bat
A batch utility script that overwrites modified exercise binaries and IDA databases in `/macc/Exercises/` using clean assets stored in `originals/`.
* **Sources:** `[macc/README.md:8-8]()`

### LINQ data model queries
Functional querying syntax applied over TTD trace collections using query operators such as `.Where()`, `.GroupBy()`, `.Select()`, and `.OrderBy()` to isolate specific behavioral events.
* **Code Implementation:** `[ttd/Labs/getDynResolutions.js:37-37]()`
* **Sources:** `[README.md:60-60](), [ttd/Labs/getDynResolutions.js:37-37]()`

```mermaid
graph TD
    A["host.currentSession.TTD.Calls('kernel32!GetProcAddress', 'kernel32!LoadLibrary*')"] --> B[".Where(c => c.ReturnAddress > startAddr)"]
    B --> C[".GroupBy(m => m.ReturnAddress)"]
    C --> D[".Select(n => n.First())"]
    D --> E[".OrderBy(p => p.TimeStart)"]
    E --> F["Iterate & Extract Arguments via SeekTo()"]
```
* **Sources:** `[ttd/Labs/getDynResolutions.js:37-46]()`