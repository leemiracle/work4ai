<!-- source: DeepWiki mcp.deepwiki.com · repo d3v1l401/FindCrypt-Ghidra · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTORS](CONTRIBUTORS)
- [FindCrypt.java](FindCrypt.java)
- [LICENSE](LICENSE)
- [Misc/demo.gif](Misc/demo.gif)
- [README.md](README.md)

</details>



FindCrypt Ghidra Edition is a port of Ilfak Guilfanov's signature IDA Pro plugin designed for Ghidra [README.md:6-10](). Written entirely in Java as `FindCrypt.java` [README.md:10](), the tool provides reverse engineers with automated detection of cryptographic constants, hash functions, block and stream ciphers, elliptic curves, and compression algorithms [README.md:45-60]() directly within Ghidra's disassembler [README.md:34](). 

This parent page outlines the repository structure, core components, and governance. For detailed setup instructions, configuration flags (`__FORCE_NO_DBUPDATE`, `__FORCE_NO_SCRIPTUPDATE`), and execution guides, refer to [Installation and Usage](#1.1). For a complete catalog of supported algorithms and constant counts, refer to [Supported Algorithms](#1.2).

```mermaid
graph TD
    Repo["FindCrypt-Ghidra Repository"] --> Script["FindCrypt.java"]
    Repo --> DB["findcrypt_ghidra Directory"]
    Repo --> Exporter["FCExporter C++ Utility"]
    Repo --> Assets["Misc Assets"]

    Script --> |"Loads database.d3v"| DB
    Exporter --> |"Generates database.d3v"| DB
    Assets --> |"Provides resDemo.png / demo.gif"| Doc["Documentation"]
```
Sources: [README.md:1-98]()

## Repository Layout and Components

The codebase is organized into script automation, signature databases, compilation tooling, and media assets. The primary components include:

* **`FindCrypt.java`**: The core Ghidra script containing the memory scanning engine, UI table integration (`TableChooserDialog`), transaction managers, and update checking routines [README.md:21]().
* **`findcrypt_ghidra/`**: The local runtime database directory housing the serialized binary signature file (`database.d3v`) alongside update state tracker files [README.md:22]().
* **`FCExporter/`**: A C++ helper application utilized by developers to compile and serialize constant definitions into the custom `.d3v` format [README.md:62]().
* **`Misc/`**: Contains demonstration GIFs (`demo.gif`) and interface screenshots (`resDemo.png`, `updDemo.png`) used across documentation [README.md:12,37,83].

```mermaid
graph LR
    NL_Project["FindCrypt Ghidra Project"] --> NL_Script["Main Scanner Script"]
    NL_Project --> NL_Storage["Signature Database"]
    NL_Project --> NL_Builder["Exporter Tool"]

    NL_Script ==>|implemented by| CE_Script["FindCrypt.java"]
    NL_Storage ==>|serialized as| CE_DB["findcrypt_ghidra/database.d3v"]
    NL_Builder ==>|compiled via| CE_Exp["FCExporter/"]
```
Sources: [README.md:1-98]()

## Licensing and Contributors

FindCrypt Ghidra Edition is open-source software licensed under the GNU General Public License v3 (GPLv3) [README.md:96, LICENSE:1-134]. Additionally, portions of the project reference cryptographic definitions from Crypto++ (see `Licenses\Crypto++.txt`) [README.md:98]. 

The project was originally created and maintained by `d3vil401`, with significant signature contributions from community developers [README.md:86, CONTRIBUTORS:1-4]:
* Luca Massimiliano Francioni (`d3vil401`) [CONTRIBUTORS:1-1]()
* Pawlos (`pawlos`) [CONTRIBUTORS:2-2]()
* Learath2 (`Learath2`) [CONTRIBUTORS:3-3]()

Sources: [README.md:85-98](), [CONTRIBUTORS:1-3](), [LICENSE:1-134]()

---

