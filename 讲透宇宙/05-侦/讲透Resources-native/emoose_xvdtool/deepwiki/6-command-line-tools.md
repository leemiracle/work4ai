<!-- source: DeepWiki mcp.deepwiki.com · repo emoose/xvdtool · page 6 Command-Line Tools · fetched 2026-11-16 -->

# Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [XBFSTool/Program.cs](XBFSTool/Program.cs)
- [XVDTool/Program.cs](XVDTool/Program.cs)

</details>



## Purpose and Scope

The `xvdtool` repository provides three command-line interface (CLI) front-ends built on top of the `LibXboxOne` core library. These tools handle package manipulation, extraction, formatting, decryption, encryption, and cryptographic key extraction for Xbox One file containers and firmware images. 

This page serves as a high-level overview of the CLI utilities. For deep technical implementation details, option sets, and execution pipelines, refer to the child pages:
- [XVDTool CLI](#6.1)
- [XBFSTool CLI](#6.2)
- [DurangoKeyExtractor](#6.3)

Sources:
- `XVDTool/Program.cs:1-121` [XVDTool/Program.cs:1-121]()
- `XBFSTool/Program.cs:1-82` [XBFSTool/Program.cs:1-82]()

---

## Architecture Overview

The command-line tools act as thin entry points that parse command-line arguments using `NDesk.Options` and delegate heavy lifting to `LibXboxOne` subsystems such as `XvdFile`, `XbfsFile`, and key management stores.

```mermaid
graph TD
    subgraph "CLI Front-Ends (Natural Language / Command Space)"
        A["XVDTool CLI"] -->|Program.Main| B["LibXboxOne.XvdFile"]
        C["XBFSTool CLI"] -->|Program.Main| D["LibXboxOne.Nand.XbfsFile"]
        E["DurangoKeyExtractor"] -->|Program.Main| F["LibXboxOne.Keys.DurangoKeys"]
    end

    subgraph "Code Entity Space"
        B:::code
        D:::code
        F:::code
    end

    classDef code font-family:monospace;
```
*Figure 1: CLI Front-Ends and Core Library Mapping.*

Sources:
- `XVDTool/Program.cs:73-121` [XVDTool/Program.cs:73-121]()
- `XBFSTool/Program.cs:19-24` [XBFSTool/Program.cs:19-24]()

---

## 6.1 XVDTool CLI

`XVDTool` is the primary utility for inspecting, modifying, mounting, decrypting, and encrypting Xbox Virtual Disk (`.xvd` / `.xvc`) packages. It supports batch processing via file lists or directories, key initialization, and a comprehensive action pipeline (`PerformActions`).

For detailed information on option definitions, key resolution logic, routing pipelines, and mounting behavior, see [XVDTool CLI](#6.1).

Sources:
- `XVDTool/Program.cs:28-121` [XVDTool/Program.cs:28-121]()

---

## 6.2 XBFSTool CLI

`XBFSTool` is a dedicated utility for parsing Xbox Boot File System (`XBFS`) NAND container dumps. It supports printing container metadata (`XbfsFile`), extracting boot components, and inspecting `PspConsoleCertificate` and `BootCapabilityCertificate` structures.

For detailed parsing steps, extraction mechanisms, and certificate formatting, see [XBFSTool CLI](#6.2).

Sources:
- `XBFSTool/Program.cs:12-80` [XBFSTool/Program.cs:12-80]()

---

## 6.3 DurangoKeyExtractor

`DurangoKeyExtractor` scans binary files (such as system updates, hypervisor binaries, or executables) to locate and extract known Xbox One (Durango) cryptographic keys, such as Offline Distribution Keys (ODKs) and Content Instance Keys (CIKs).

For details on the scanning heuristic, signature matching, and key recovery logic, see [DurangoKeyExtractor](#6.3).

Sources:
- `XVDTool/Program.cs:1-160` [XVDTool/Program.cs:1-160]()

---

