<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/ghidra-nanomips · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [Module.manifest](Module.manifest)
- [README.md](README.md)
- [data/README.txt](data/README.txt)
- [extension.properties](extension.properties)

</details>



`ghidra-nanomips` is a specialized processor module that extends the Ghidra reverse engineering suite to support the MIPS nanoMIPS Instruction Set Architecture (ISA) [README.md:1-3](). The repository contains the necessary SLEIGH language definitions, processor specifications, compiler specifications, and build configurations required to disassemble, analyze, and decompile nanoMIPS binaries.

## Repository Layout and Key Files

The project follows the standard layout of a Ghidra extension module, organizing build configurations, project metadata, and architecture definitions in distinct directories.

```mermaid
graph TD
    subgraph "Repository Root"
        RM["README.md"]
        EP["extension.properties"]
        MM["Module.manifest"]
        LIC["LICENSE"]
    end
    subgraph "Data Directory"
        DRM["data/README.txt"]
        BL["data/buildLanguage.xml"]
    end
    RM --> EP
    EP --> DRM
    DRM --> BL

    subgraph "Child Pages"
        CP1["1.1 Getting Started: Build & Install"]
        CP2["1.2 Development Environment"]
    end
    
    RM -.-> CP1
    RM -.-> CP2
```

Key files in the root and data directories include:
- `README.md`: Outlines building instructions, extension installation steps, and references to official MIPS architecture manuals [README.md:1-36]().
- `extension.properties`: Defines metadata for the extension, including its name (`nanoMIPS`), description, authors, and version tokens [extension.properties:1-5]().
- `data/README.txt`: Explains the layout of the `data` directory, which hosts language specifications, importer opinions, and the language build script `data/buildLanguage.xml` [data/README.txt:1-14]().
- `LICENSE`: Contains the GNU General Public License v3 terms governing the distribution and modification of the codebase [LICENSE:1-138]().

Sources: [README.md:1-36](), [extension.properties:1-5](), [data/README.txt:1-14](), [LICENSE:1-138]()

## Child Pages & Architecture Overview

This parent page serves as a high-level index for the `ghidra-nanomips` codebase. Detailed technical workflows and environment setups are documented in the following child pages:

- **Getting Started: Build & Install**: Covers building the extension using the Gradle wrapper with the `-PGHIDRA_INSTALL_DIR` parameter, packaging the distribution ZIP file, and installing it through the Ghidra extension manager [README.md:9-16](). For details, see [Getting Started: Build & Install](#1.1).
- **Development Environment**: Outlines the Eclipse and GhidraDev integration setup, utilizing configuration files such as `.project`, `.classpath`, `.antProperties.xml`, `.gitignore`, alongside placeholder directories like `lib/` and `os/`. For details, see [Development Environment](#1.2).

Sources: [README.md:9-16]()

---

