<!-- source: DeepWiki mcp.deepwiki.com · repo secrary/Andromeda · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Andromeda/APK.hpp](Andromeda/APK.hpp)
- [README.md](README.md)
- [third_party.md](third_party.md)

</details>



## Purpose and Scope

`Andromeda` is a fast C/C++ command-line interface (CLI) and interactive REPL designed to accelerate the initial reverse engineering workflow for Android Application Packages (APKs) [README.md:3-4]. By leveraging a native implementation with optimized parsers and third-party libraries, Andromeda provides a performance advantage over traditional Java-based tooling when performing rapid structural triage, parsing manifests, inspecting cryptographic certificates, disassembling Dalvik Executable (`.dex`) bytecode, and extracting embedded native libraries [README.md:3-4, Andromeda/APK.hpp:14-240].

This document serves as the high-level parent page for the Andromeda technical documentation. For deep dives into specific components, refer to the child pages:
- [Getting Started: Build and Run](#1.1) — Build prerequisites, compilation targets, and execution [README.md:12-20].
- [Project Layout and Licensing](#1.2) — Directory structure and vendored library licenses [third_party.md:1-13].

Sources: `README.md:3-4`, `README.md:12-20`, `Andromeda/APK.hpp:14-240`, `third_party.md:1-13`

---

## High-Level Architecture

The Andromeda architecture centers around the `andromeda::apk` facade class (`Andromeda/APK.hpp:14`), which orchestrates the parsing pipeline upon ingestion of an APK archive. The lifecycle flows from user input via the command line or interactive REPL down to individual specialized parsers and archive handlers.

```mermaid
graph TD
    CLI["CLI / Interactive REPL"] --> Facade["andromeda::apk\n(Andromeda/APK.hpp:14)"]
    Facade --> Unzip["utils::unzip_file\n(Andromeda/APK.hpp:31)"]
    Facade --> Cert["andromeda::certificate\n(Andromeda/APK.hpp:51)"]
    Facade --> Manifest["andromeda::manifest\n(Andromeda/APK.hpp:59)"]
    Facade --> Dex["andromeda::parsed_dex\n(Andromeda/APK.hpp:75)"]
    Facade --> Libs["get_libs()\n(Andromeda/APK.hpp:92)"]
```
Sources: `Andromeda/APK.hpp:14-92`

When an APK file is loaded, `andromeda::apk` performs the following core steps:
1. **Archive Extraction**: Unzips the APK package via `utils::unzip_file` to an internal working directory [Andromeda/APK.hpp:31].
2. **Certificate Parsing**: Locates and inspects signature files within the `META-INF/` directory via `andromeda::certificate` [Andromeda/APK.hpp:51-52].
3. **Manifest Decoding**: Locates and parses `AndroidManifest.xml` using `andromeda::manifest` to extract components, permissions, and entry points [Andromeda/APK.hpp:56-60].
4. **DEX Ingestion**: Iterates through the extracted contents to identify and parse all `.dex` files into `andromeda::parsed_dex` instances [Andromeda/APK.hpp:70-78].
5. **Native Library Handling**: Enumerates, extracts, and hashes embedded shared objects located under `lib/` via `get_libs()` and `digestpp` [Andromeda/APK.hpp:92-180].

Sources: `Andromeda/APK.hpp:31-180`

---

## Getting Started: Build and Run

Building and running Andromeda requires a standard POSIX environment with `clang`, `libz-dev`, and `libssl-dev` installed [README.md:13-17]. Compiling the project relies on the top-level `Makefile`, producing the binary under `./bin/andromeda` [README.md:18-19].

For detailed instructions covering dependency installation, Makefile compilation flags, running the binary against target APKs, and managing build artifacts with `.gitignore`, see [Getting Started: Build and Run](#1.1).

Sources: `README.md:12-20`

---

## Project Layout and Licensing

The Andromeda codebase is organized into core C++ application logic under the `Andromeda/` directory, vendored libraries under `libs/`, and Google's `slicer` DEX IR library under `slicer/`. These components integrate various permissive licenses (such as Apache 2.0 and MIT) to provide robust parsing of XML, ZIP archives, and DEX bytecode [third_party.md:1-13].

For a complete directory tree map and detailed third-party licensing information, see [Project Layout and Licensing](#1.2).

Sources: `third_party.md:1-13`

---

