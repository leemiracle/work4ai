<!-- source: DeepWiki mcp.deepwiki.com · repo SourMesen/Mesen · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Core/Console.cpp](Core/Console.cpp)
- [Core/Console.h](Core/Console.h)
- [Core/EmulationSettings.h](Core/EmulationSettings.h)
- [Core/PgoUtilities.cpp](Core/PgoUtilities.cpp)
- [Core/PgoUtilities.h](Core/PgoUtilities.h)
- [GUI.NET/Dependencies/Font.64.spritefont](GUI.NET/Dependencies/Font.64.spritefont)
- [GUI.NET/Dependencies/resources.ca.xml](GUI.NET/Dependencies/resources.ca.xml)
- [GUI.NET/Dependencies/resources.en.xml](GUI.NET/Dependencies/resources.en.xml)
- [GUI.NET/Dependencies/resources.es.xml](GUI.NET/Dependencies/resources.es.xml)
- [GUI.NET/Dependencies/resources.fr.xml](GUI.NET/Dependencies/resources.fr.xml)
- [GUI.NET/Dependencies/resources.ja.xml](GUI.NET/Dependencies/resources.ja.xml)
- [GUI.NET/Dependencies/resources.pt.xml](GUI.NET/Dependencies/resources.pt.xml)
- [GUI.NET/Dependencies/resources.ru.xml](GUI.NET/Dependencies/resources.ru.xml)
- [GUI.NET/Dependencies/resources.uk.xml](GUI.NET/Dependencies/resources.uk.xml)
- [GUI.NET/Forms/frmMain.Designer.cs](GUI.NET/Forms/frmMain.Designer.cs)
- [GUI.NET/Forms/frmMain.cs](GUI.NET/Forms/frmMain.cs)
- [GUI.NET/InteropEmu.cs](GUI.NET/InteropEmu.cs)
- [InteropDLL/ConsoleWrapper.cpp](InteropDLL/ConsoleWrapper.cpp)
- [Libretro/.gitignore](Libretro/.gitignore)
- [PGOHelper/PGOGames/readme.md](PGOHelper/PGOGames/readme.md)
- [README.md](README.md)
- [build.sh](build.sh)
- [buildPGO.sh](buildPGO.sh)
- [makefile](makefile)

</details>



Mesen is a high-accuracy, feature-rich NES, Famicom, and Famicom Disk System (FDS) emulator written in C++ for its core emulation logic and C# (.NET) for its graphical user interface. This page provides a high-level overview of the repository structure, architecture, and module organization. For detailed technical specifications, consult the linked child pages.

Sources: `README.md:1-1`

---

## Repository Layout and Architecture

The codebase separates concerns between hardware emulation, user interface rendering, operating system integration, and shared utilities. The C++ backend (`Core`) handles cycle-accurate CPU, PPU, APU, and mapper execution, while the C# frontend (`GUI.NET`) provides debugging tools, configuration windows, and menus. Interoperation between the managed frontend and native core occurs via `InteropDLL`.

### Module Architecture and Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Emulation Core"]
        B["Windows GUI Frontend"]
        C["Interop Layer"]
        D["Platform Abstraction"]
    end
    subgraph "Code Entity Space"
        E["Core/Console.cpp"]
        F["GUI.NET/Forms/frmMain.cs"]
        G["InteropDLL/ConsoleWrapper.cpp"]
        H["InteropDLL/ConsoleWrapper.cpp:37-45"]
    end
    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: `Core/Console.cpp:53-76`, `GUI.NET/Forms/frmMain.cs:26-30`, `InteropDLL/ConsoleWrapper.cpp:1-51`

### Frontend and Backend Execution Boundary

```mermaid
graph TD
    subgraph "Natural Language Space"
        I["Application Startup"]
        J["P/Invoke Declarations"]
        K["Console Initialization"]
    end
    subgraph "Code Entity Space"
        L["GUI.NET/Forms/frmMain.cs:194-210"]
        M["GUI.NET/InteropEmu.cs:16-30"]
        N["Core/Console.cpp:78-96"]
    end
    I --> L
    J --> M
    K --> N
```
Sources: `GUI.NET/Forms/frmMain.cs:194-210`, `GUI.NET/InteropEmu.cs:16-30`, `Core/Console.cpp:78-96`

---

## 1.1. Building and Project Layout

The build and project layout subsystem governs project compilation across Windows and Linux environments. It includes Visual Studio solution files and individual C++ project definitions (`.vcxproj`), Unix makefiles and shell scripts (`build.sh`), profile-guided optimization pipelines (`buildPGO.sh`), and dependency packing tools for packaging required third-party binaries and resources.

For details, see [Building and Project Layout](#1.1).

Sources: `build.sh:1-1`, `buildPGO.sh:1-1`, `makefile:1-1`

---

## 1.2. Documentation Site and User Docs

The documentation subsystem comprises Markdown-based user guides, developer documentation, and a Hugo-powered documentation site. It contains API references, configuration instructions, keyboard shortcut explanations, and debugging documentation intended for both end-users and contributors.

For details, see [Documentation Site and User Docs](#1.2).

Sources: `README.md:1-1`

---

