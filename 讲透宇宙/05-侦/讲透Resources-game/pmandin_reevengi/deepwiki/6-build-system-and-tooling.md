<!-- source: DeepWiki mcp.deepwiki.com · repo pmandin/reevengi · page 6 Build System and Tooling · fetched 2026-11-16 -->

# Build System and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [ChangeLog](ChangeLog)
- [NEWS](NEWS)
- [README](README)
- [autotools/compile](autotools/compile)
- [autotools/config.guess](autotools/config.guess)
- [autotools/config.sub](autotools/config.sub)
- [autotools/depcomp](autotools/depcomp)
- [autotools/install-sh](autotools/install-sh)
- [autotools/missing](autotools/missing)
- [configure.ac](configure.ac)
- [vs2005/config.h](vs2005/config.h)

</details>



This page provides an overview of the build tooling, IDE projects, code generators, and auxiliary scripts used to compile and interact with the `reevengi` codebase. The project supports cross-platform compilation via GNU Autotools for Unix-like environments and MinGW, as well as a native project configuration for Microsoft Visual Studio 2005.

```mermaid
graph TD
    BuildRoot["Build System Architecture"] --> AutotoolsNode["Autotools Build"]
    BuildRoot --> MSVCNode["Visual Studio Build"]
    AutotoolsNode --> ConfigAc["configure.ac"]
    AutotoolsNode --> MakeAm["Makefile.am Layout"]
    MSVCNode --> VsConfig["vs2005/config.h"]
    MSVCNode --> SlnFile["VS2005 Solution"]
```
Sources: `configure.ac` [configure.ac:1-239], `vs2005/config.h` [vs2005/config.h:1-21]

---

## 6.1 Autotools Build

The primary build system for Unix, Linux, and cross-compilation targets is based on GNU Autotools. The root configuration is driven by `configure.ac`, which checks for mandatory libraries such as SDL, PhysicsFS, and Zlib, while optionally detecting SDL_image, FFmpeg, and Libxml2 [configure.ac:1-239]. Helper scripts such as `autotools/compile`, `autotools/depcomp`, and `autotools/install-sh` manage dependency tracking and target installation across diverse POSIX shells.

For detailed information on Autoconf options, `m4` macros, directory-specific `Makefile.am` configurations, and cross-compilation workflows, see [Autotools Build](#6.1).

Sources: `configure.ac` [configure.ac:1-239], `autotools/compile` [autotools/compile:1-295]

---

## 6.2 Visual Studio Build

For Windows development using Microsoft Visual Studio, `reevengi` provides a dedicated IDE solution structure. Because MSVC does not dynamically generate configuration headers through Autotools, a hardcoded configuration file (`vs2005/config.h`) defines package metadata, OpenGL enablement, and compiler-specific workarounds (such as mapping `inline` to `_inline`) [vs2005/config.h:1-21]. 

For details on the `vs2005` solution configuration, project files (`.vcproj`), and integration rules for bytecode generators, see [Visual Studio Build](#6.2).

Sources: `vs2005/config.h` [vs2005/config.h:1-21], `ChangeLog` [ChangeLog:18-19]

---

## 6.3 Extra Tools and Blender Importers

```mermaid
graph TD
    ToolingRoot["Extra Tooling & Importers"] --> PythonImporters["Blender Python Importers"]
    ToolingRoot --> StandaloneUtils["Standalone Dumpers"]
    PythonImporters --> EmdImport["emd_import.py"]
    PythonImporters --> TmdImport["tmd_import.py"]
    StandaloneUtils --> RdtDump["rdt_dump"]
    StandaloneUtils --> BytecodeNotes["Bytecode Data Files"]
```
Sources: `README` [README:1-162], `AUTHORS` [AUTHORS:1-43]

Auxiliary utilities and asset exchange scripts are located outside the primary core engine directories. These include Python-based importers designed for Blender to load model and mesh formats (such as EMD, TMD, and PLD), as well as standalone diagnostic dumpers for inspecting raw room and texture containers.

For comprehensive documentation regarding the `extra/` python scripts, asset dumpers, and bytecode definitions, see [Extra Tools and Blender Importers](#6.3).

Sources: `README` [README:1-162], `AUTHORS` [AUTHORS:1-43]

---

