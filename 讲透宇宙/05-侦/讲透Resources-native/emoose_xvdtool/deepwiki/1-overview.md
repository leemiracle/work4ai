<!-- source: DeepWiki mcp.deepwiki.com · repo emoose/xvdtool · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [XVDTool.sln](XVDTool.sln)
- [xvd_info.md](xvd_info.md)

</details>



## Purpose and Scope

`xvdtool` is a C# command-line utility and library designed for inspecting, manipulating, decrypting, and extracting Xbox One `XVD` (Xbox Virtual Disk) and `XVC` container packages, as well as `XBFS` (Xbox Boot File System) NAND images [README.md:8-15](). It provides developers and researchers with tooling to analyze package header structures, verify cryptographic signatures and data integrity hash trees, perform AES-XTS decryption, convert decrypted packages to standard VHD files, and extract embedded filesystems [README.md:8-15]().

Sources: [README.md:8-15](), [xvd_info.md:1-16]()

---

## Repository Layout & Architecture

The solution is structured around a central core library (`LibXboxOne`) that implements the binary serialization, cryptographic engines, hash tree verification, and filesystem wrappers, accompanied by three specialized command-line interface (CLI) applications and a test suite [XVDTool.sln:6-15]().

```mermaid
graph TD
    subgraph "CLI Front-Ends"
        XVD["XVDTool CLI\n(XVDTool/Program.cs)"]
        XBFS["XBFSTool CLI\n(XBFSTool/Program.cs)"]
        Ext["DurangoKeyExtractor\n(DurangoKeyExtractor/Program.cs)"]
    end

    subgraph "Core Library Space"
        Lib["LibXboxOne\n(LibXboxOne/)"]
        Tests["LibXboxOne.Tests\n(LibXboxOne.Tests/)"]
    end

    XVD --> Lib
    XBFS --> Lib
    Ext --> Lib
    Tests --> Lib
```
*Figure 1: High-level architectural mapping between front-end CLIs and the core `LibXboxOne` codebase.*

Sources: [XVDTool.sln:6-15]()

The core components of the repository layout include:
- **`LibXboxOne`**: The core library containing all binary layout definitions, encryption/decryption routines (`AES-XTS`), hash tree validation (`HashUtils`), key stores (`DurangoKeys`), and filesystem mounting wrappers (`XvdFilesystem`) [XVDTool.sln:10]().
- **`XVDTool`**: The primary CLI front-end for XVD/XVC file inspection, metadata writing, mounting, hashing, signing, and file extraction [README.md:20-69](), [XVDTool.sln:6]().
- **`XBFSTool`**: A dedicated utility for parsing, extracting, and rehashing Xbox Boot File System (`XBFS`) images from console NAND dumps [README.md:15](), [XVDTool.sln:8]().
- **`DurangoKeyExtractor`**: A utility tool designed to scan binaries (such as `GamingServices`) to automatically locate and extract known cryptographic keys [README.md:13](), [XVDTool.sln:14]().
- **`LibXboxOne.Tests`**: An xUnit test suite validating core parsing, cryptographic, and hashing operations [XVDTool.sln:12]().

Sources: [README.md:13-15](), [XVDTool.sln:6-15]()

---

## Child Pages & Detailed Documentation

For deeper technical specifications, refer to the following child pages:

- **[Getting Started & Configuration](#1.1)** — Covers building the solution with .NET 8, running the tools, global versus local configuration directories, and key autoloading layouts [README.md:116-133]().
- **[Project Structure & Dependencies](#1.2)** — Details project configurations, NuGet dependencies (`DiscUtils`, `BouncyCastle`, `NDesk.Options`), and third-party helper utilities.

Sources: [README.md:116-133](), [XVDTool.sln:6-15]()

---

