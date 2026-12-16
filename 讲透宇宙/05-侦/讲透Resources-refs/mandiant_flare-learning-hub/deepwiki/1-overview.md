<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-learning-hub · page 1 Overview · fetched 2026-11-16 -->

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

