<!-- source: DeepWiki mcp.deepwiki.com · repo horsicq/Detect-It-Easy · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/db-release.yml](.github/workflows/db-release.yml)
- [.github/workflows/update_db.yml](.github/workflows/update_db.yml)
- [CODE-FORMATTING.md](CODE-FORMATTING.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [autotools/dbupdater/task.py](autotools/dbupdater/task.py)
- [changelog.txt](changelog.txt)
- [db/_metadata/PE.txt](db/_metadata/PE.txt)
- [db/info.ini](db/info.ini)
- [db_extra/info.ini](db_extra/info.ini)
- [detectiteasy.cmake](detectiteasy.cmake)
- [die_version.txt](die_version.txt)
- [docker/diec.sh](docker/diec.sh)
- [docs/1.png](docs/1.png)
- [docs/2.png](docs/2.png)
- [docs/3.png](docs/3.png)
- [docs/4.png](docs/4.png)
- [docs/5.png](docs/5.png)
- [docs/BUILD.md](docs/BUILD.md)
- [docs/RUN.md](docs/RUN.md)

</details>



Detect It Easy (DiE) is a cross-platform file identification and static inspection framework used by malware analysts, cybersecurity experts, and reverse engineers [README.md:8](). It combines native format parsers with an extensible DiE-JS analysis layer (`db/`, `db_extra/`), supporting compact signatures and multi-stage static analysis across Windows, Linux, and macOS [README.md:8](). 

DiE is structured around a modular core detection engine and multiple interfaces (`die`, `diec`, `diel`) [changelog.txt:103](), allowing users to identify file types, compilers, packers, protectors, and deep heuristic anomalies [README.md:38-45]().

Sources: [README.md:8](), [README.md:38-45](), [changelog.txt:103]()

## System Architecture Overview

The system architecture bridges the user-facing interfaces with the underlying C++/Qt core and script-based detection engines.

```mermaid
graph TD
    User["User"] --> |"Interacts with"| Interfaces["Interfaces: die / diec / diel"]
    Interfaces --> Core["Core Detection Engine"]
    Core --> BinaryParser["Native Format Parsers (PE/ELF/MACH)"]
    Core --> ScriptEngine["DiE-JS Execution Layer (.sg)"]
    ScriptEngine --> MainDB["Main Database (db/)"]
    ScriptEngine --> ExtraDB["Extra Database (db_extra/)"]
    Core --> HeuristicModule["Generic Heuristic Engine (__GenericHeuristicAnalysis_By_DosX.7.sg)"]
    
    Core --> Results["Detection Results (bDetected, sName, sVersion, sOptions)"]
```
Sources: [README.md:8](), [README.md:38-43](), [changelog.txt:103]()

---

## 1.1. Installation

Detect It Easy provides multiple installation methods across different operating systems, pre-built binaries, package manager bundles, and containerized deployments [README.md:62-96](), [docs/BUILD.md:1-288](). On Linux distributions such as Ubuntu, Fedora, openSUSE, and Arch Linux, DiE can be built from source using Qt 5 or Qt6 dependencies and CMake or autotools build configurations [docs/BUILD.md:16-173](). For containerized usage, a formal `Dockerfile` and automated scripts are provided [Dockerfile:1-13](), [docs/RUN.md:30]().

For detailed instructions on compiling from source, platform-specific packages, and Docker deployment, see [Installation](#1.1).

Sources: [README.md:62-96](), [docs/BUILD.md:1-288](), [Dockerfile:1-13](), [docs/RUN.md:30]()

---

## 1.2. Usage

DiE supports multiple operational workflows ranging from interactive graphical analysis to headless batch automation [README.md:99-103](). Users can launch the full graphical interface (`die`), execute high-throughput command-line batch scans (`diec`), or use the lightweight GUI variant (`diel`) [README.md:99-103](), [docs/RUN.md:6](). The command-line scanner supports various output formats including JSON, CSV, and TSV for automated parsing and integration into forensic pipelines [changelog.txt:119,164]().

For detailed command-line options, scan modes, GUI operations, and automated workflows, see [Usage](#1.2).

Sources: [README.md:99-103](), [changelog.txt:119,164](), [docs/RUN.md:6]()

---

