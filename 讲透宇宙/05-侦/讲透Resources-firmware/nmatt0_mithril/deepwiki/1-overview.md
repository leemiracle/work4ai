<!-- source: DeepWiki mcp.deepwiki.com · repo nmatt0/mithril · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main.cpp](src/main.cpp)

</details>



## Purpose and Scope

`mithril` is a static analysis scanner designed for IoT firmware and software packages [`README.md:1-5`](). It analyzes the contents of raw firmware images or unpacked root filesystems (`rootfs`) without executing code or making network requests [`README.md:5-7`](). 

`mithril` acts as the semantic counterpart to [`moria`](https://github.com/nmatt0/moria), an extraction utility [`README.md:9-10`](). While `moria` identifies firmware formats and unpacks container structures into filesystems, `mithril` inspects those extracted contents for security-relevant findings [`README.md:9-10`]().

```
+----------------+      moria -e       +-------------------------+      mithril      +------------------------+
| Firmware Image | ------------------> | Unpacked Rootfs Directory | --------------> | Structured JSON/Human  |
+----------------+  [README.md:11-14]  +-------------------------+  [README.md:13]   | Report & SBOM Outputs  |
                                                                                     +------------------------+
```
Sources: [`README.md:1-16`](), [`src/main.cpp:3-6`]()

---

## Analysis Passes

The scanner executes six discrete analysis passes over target files and directories [``src/main.cpp:52-58`](). By default, omitting explicit pass flags causes `mithril` to run all available passes [`src/main.cpp:61`]().

1. **Secrets Detection (`--secrets`)**: Scans file contents for API keys, cloud credentials, tokens, and cryptographic keys using a deterministic confidence ladder [`README.md:22`].
2. **SBOM Generation (`--sbom`)**: Inventories software components, package manager databases, ELF banners, and versioned library filenames, emitting data in CycloneDX and SPDX formats [`README.md:20`].
3. **CVE Matching (`--cve`)**: Matches identified software components against a local, memory-mapped vulnerability index enriched with CISA KEV and EPSS data [`README.md:21`].
4. **License Identification (`--licenses`)**: Identifies open-source software licenses across file contents [`README.md:49-50`].
5. **Boot Security Analysis (`--boot`)**: Analyzes U-Boot environment variables, Device Trees (FDT/FIT), Android Verified Boot (`avb`), and UEFI Secure Boot stores [`README.md:51-52`].
6. **Public-Key Weakness Analysis (`--keys`)**: Parses public keys (DER/PEM, SSH authorized keys) and evaluates them against known-bad key corpora, ROCA vulnerabilities, and mathematical factoring techniques [`README.md:23`].

```
+-------------------------------------------------------------------------------------------------+
|                                    mithril Entry Point                                          |
|                                     [src/main.cpp:88]                                           |
+-------------------------------------------------------------------------------------------------+
                                                 |
         +---------------------------------------+---------------------------------------+
         |                       |               |               |               |       |
         v                       v               v               v               v       v
 +---------------+       +---------------+   +-------+       +-------+       +-------+ +-------+
 | SecretsPass   |       | SbomPass      |   | CvePass       | LicensePass   | Boot  | | Keys  |
 | [src/main.cpp:|       | [src/main.cpp:|   | [src/main.cpp:|       | [src/main.cpp:| | [src/ | | [src/ |
 | 127-128]      |       | 129-130]      |   | 131-132]      |       | 133-134]      | | 135]  | | 136]  |
 +---------------+       +---------------+   +-------+       +-------+       +-------+ +-------+
```
Sources: [`README.md:18-26`](), [`src/main.cpp:52-59`](), [`src/main.cpp:127-138`]()

---

## Child Pages and Documentation Structure

This wiki is organized into several child pages covering specific subsystems:

- **Getting Started and CLI Usage**: For details, see [Getting Started and CLI Usage](#1.1) (covers building with CMake or Nix, environment variables such as `MITHRIL_DB` and `NVD_API_KEY`, and CLI flags) [`README.md:27-75`]().
- **Architecture and Execution Flow**: For details, see [Architecture and Execution Flow](#1.2) (covers orchestration in `src/main.cpp`, tree traversal, multi-threading, and report generation) [`src/main.cpp:88-151`]().

Sources: [`README.md:27-75`](), [`src/main.cpp:88-151`]()

---

