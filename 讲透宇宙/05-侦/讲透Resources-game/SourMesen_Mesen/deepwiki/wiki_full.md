# Page: Overview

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

# Page: Building and Project Layout

# Building and Project Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Core/BarcodeBattlerReader.h](Core/BarcodeBattlerReader.h)
- [Core/BaseControlDevice.cpp](Core/BaseControlDevice.cpp)
- [Core/BaseControlDevice.h](Core/BaseControlDevice.h)
- [Core/BaseMapper.cpp](Core/BaseMapper.cpp)
- [Core/BaseMapper.h](Core/BaseMapper.h)
- [Core/Core.vcxproj](Core/Core.vcxproj)
- [Core/Core.vcxproj.filters](Core/Core.vcxproj.filters)
- [Core/DatachBarcodeReader.h](Core/DatachBarcodeReader.h)
- [Core/FamilyBasicDataRecorder.h](Core/FamilyBasicDataRecorder.h)
- [Core/MapperFactory.cpp](Core/MapperFactory.cpp)
- [Core/MapperFactory.h](Core/MapperFactory.h)
- [Core/PgoUtilities.cpp](Core/PgoUtilities.cpp)
- [Core/PgoUtilities.h](Core/PgoUtilities.h)
- [Core/UnifBoards.h](Core/UnifBoards.h)
- [Core/UnifLoader.cpp](Core/UnifLoader.cpp)
- [Core/UnifLoader.h](Core/UnifLoader.h)
- [GUI.NET/Dependencies/Font.64.spritefont](GUI.NET/Dependencies/Font.64.spritefont)
- [InteropDLL/InteropDLL.vcxproj](InteropDLL/InteropDLL.vcxproj)
- [InteropDLL/stdafx.h](InteropDLL/stdafx.h)
- [Libretro/.gitignore](Libretro/.gitignore)
- [Libretro/Libretro.vcxproj](Libretro/Libretro.vcxproj)
- [Libretro/Makefile.common](Libretro/Makefile.common)
- [PGOHelper/PGOGames/readme.md](PGOHelper/PGOGames/readme.md)
- [PGOHelper/PGOHelper.cpp](PGOHelper/PGOHelper.cpp)
- [PGOHelper/PGOHelper.vcxproj](PGOHelper/PGOHelper.vcxproj)
- [README.md](README.md)
- [SevenZip/SevenZip.vcxproj](SevenZip/SevenZip.vcxproj)
- [TestHelper/TestHelper.cpp](TestHelper/TestHelper.cpp)
- [TestHelper/TestHelper.vcxproj](TestHelper/TestHelper.vcxproj)
- [Utilities/Utilities.vcxproj](Utilities/Utilities.vcxproj)
- [Utilities/Utilities.vcxproj.filters](Utilities/Utilities.vcxproj.filters)
- [Windows/Windows.vcxproj](Windows/Windows.vcxproj)
- [build.sh](build.sh)
- [buildPGO.sh](buildPGO.sh)
- [makefile](makefile)

</details>



## Purpose and Scope
This page details the build system, project configuration files, compilation pipelines, Profile-Guided Optimization (PGO) workflows, and dependency packaging mechanisms used across the Mesen codebase. Mesen is organized as a core C++ static library (`Core`) accompanied by utility libraries (`Utilities`, `SevenZip`, `Lua`), a C# Windows frontend (`GUI.NET`), platform layers (`Linux`, `Libretro`), and helper executables. Compilation is handled via Microsoft Visual Studio project files (`.vcxproj`) on Windows and a custom GNU makefile (`makefile`) alongside shell scripts (`build.sh`, `buildPGO.sh`) on Unix-like environments.

---

## Visual Studio Solutions and `.vcxproj` Files
The C++ core and helper modules are structured as modular Visual Studio C++ projects. These files define multiple configurations targeting both `Win32` (x86) and `x64` architectures.

The primary project configurations defined in `Core/Core.vcxproj` include:
- `Debug`: Compiles with debugging symbols enabled and optimizations disabled [Core/Core.vcxproj:4-11, 53-64].
- `Release`: Compiles with full optimizations and Whole Program Optimization (`/GL`, `/LTCG`) enabled [Core/Core.vcxproj:36-43, 65-71].
- `Libretro`: Builds the core specifically for the Libretro frontend interface with the `-D LIBRETRO` preprocessor definition [Core/Core.vcxproj:12-19, 72-78].
- `PGO Profile`: Instruments the binaries to record execution profiles for performance optimization [Core/Core.vcxproj:28-35, 79-85].
- `PGO Optimize`: Re-compiles the binaries utilizing the generated profile data for optimal runtime instruction layout [Core/Core.vcxproj:20-27, 86-92].

Similarly, utility components such as `Utilities/Utilities.vcxproj` mirror these configuration matrices to ensure consistency across the static library dependency graph [Utilities/Utilities.vcxproj:3-44].

```mermaid
graph TD
    Solution["Visual Studio Solution / MSBuild"] --> CoreProj["Core/Core.vcxproj"]
    Solution --> UtilProj["Utilities/Utilities.vcxproj"]
    Solution --> InteropProj["InteropDLL/InteropDLL.vcxproj"]
    Solution --> WinProj["Windows/Windows.vcxproj"]
    
    CoreProj --> CFG1["Debug / Release / Libretro"]
    CoreProj --> CFG2["PGO Profile / PGO Optimize"]
    UtilProj --> CFG1
    InteropProj --> CFG1
    
    CFG1 --> TargetLib["Static Library (.lib) / Shared Library (.dll)"]
    CFG2 --> TargetPGO["Instrumented / Optimized Binary"]
```
*Sources: [Core/Core.vcxproj:3-120](), [Utilities/Utilities.vcxproj:3-44]()*

---

## Makefiles and Build Scripts (`makefile`, `build.sh`)
For Linux and Unix-like environments, a custom `makefile` provides targets for building the core shared library (`libMesenCore`), Libretro core (`mesen_libretro`), test harnesses (`testhelper`), and the Windows UI integration packages [makefile:69-70, 108, 143].

The `makefile` automatically detects the toolchain (`gcc` or `clang`) and configures appropriate flags [makefile:23-33]:
- **Compiler Flags**: `-fPIC -Wall --std=c++17 -O3` (with architecture flags `-m32` or `-m64`) [makefile:35-47].
- **Link-Time Optimization (LTO)**: Enabled via `LTO=true`, appending `-flto` to pass optimization flags to the compiler [makefile:16-18, 49-52].
- **Build Targets**:
  - `ui`: Builds the interop shared library, compiles `MesenUpdater.exe` via `xbuild`, gathers dependencies, and compresses them into `Dependencies.zip` [makefile:92-100].
  - `libretro`: Compiles `mesen_libretro.$(MESENPLATFORM).so` [makefile:102-104].
  - `testhelper`: Compiles automated test runners linking `TestHelper/*.cpp` against the core and utilities [makefile:114-117].

```mermaid
graph TD
    MakeCmd["make / make.sh"] --> CheckEnv{"Toolchain Check"}
    CheckEnv -->|Clang| ClangCfg["clang++ / clang with -O3"]
    CheckEnv -->|GCC| GccCfg["g++ / gcc with -O3"]
    
    ClangCfg --> TargetSelect{Target Selector}
    GccCfg --> TargetSelect
    
    TargetSelect -->|make ui| InteropBuild["InteropDLL/$(OBJFOLDER)/$(SHAREDLIB)"]
    TargetSelect -->|make libretro| LibretroBuild["Libretro/$(OBJFOLDER)/$(LIBRETROLIB)"]
    TargetSelect -->|make testhelper| TestBuild["TestHelper/testhelper"]
    
    InteropBuild --> ZipPackage["Dependencies.zip Packager"]
```
*Sources: [makefile:23-117], [build.sh]()*

---

## Profile-Guided Optimization (PGO) Builds
Mesen supports Profile-Guided Optimization to maximize emulation performance by profiling hot execution paths (such as the 6502 CPU emulation loop and PPU rendering pipeline). The PGO workflow is managed via `PGOHelper` and conditional flags in the `makefile` [makefile:31-32, 54-62, 119-120].

The PGO lifecycle operates in three distinct phases:
1. **Instrument (Profile Generation)**: The source is compiled with profiling flags enabled (`PGO=profile`). For Clang, this injects `-fprofile-instr-generate=$(CURDIR)/PGOHelper/pgo.profraw` [makefile:31, 54-57].
2. **Execution**: Running the instrumented binary (`pgohelper` or automated ROM tests) executes representative workloads, writing execution metrics into `.profraw` files [makefile:119-120].
3. **Optimize**: The raw profile data is indexed (e.g., via `llvm-profdata`), and the source is re-compiled with `PGO=optimize` using `-fprofile-instr-use` to layout code blocks based on actual branch probabilities [makefile:32, 59-62].

```mermaid
graph TD
    PGOStart["Start PGO Build"] --> Step1["1. Compile with PGO=profile (-fprofile-instr-generate)"]
    Step1 --> Step2["2. Run PGOHelper / Emulation Workloads"]
    Step2 --> Step3["3. Generate raw profile data (pgo.profraw)"]
    Step3 --> Step4["4. Index profile data (pgo.profdata)"]
    Step4 --> Step5["5. Compile with PGO=optimize (-fprofile-instr-use)"]
    Step5 --> PGOEnd["Optimized High-Performance Binary"]
```
*Sources: [makefile:31-33, 54-62, 119-120]*

---

## Dependency Packing and Release Scripting
To distribute the Windows desktop application (`GUI.NET`), the build system packs required external binaries, update utilities, and native interop libraries into a structured release directory.

As defined in the `ui` target of the `makefile` [makefile:92-100]:
1. The update utility is compiled via `xbuild` from `UpdateHelper` [makefile:95].
2. `MesenUpdater.exe` is copied into the release dependencies folder [makefile:96].
3. Native runtime DLLs (`libMesenCore`) and embedded assets from `GUI.NET/Dependencies/*` are bundled [makefile:97-98].
4. The entire contents are compressed into `Dependencies.zip` for automated distribution and deployment [makefile:99].

```mermaid
graph TD
    BuildUI["make ui Target"] --> CompileUpdater["Build UpdateHelper -> MesenUpdater.exe"]
    CompileUpdater --> CopyFiles["Gather GUI.NET/Dependencies/* & Interop DLL"]
    CopyFiles --> StageFolder["Stage in bin/x64/Release/Dependencies"]
    StageFolder --> ZipArchive["Create Dependencies.zip"]
```
*Sources: [makefile:90-100]*

---

# Page: Documentation Site and User Docs

# Documentation Site and User Docs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/README.md](Docs/README.md)
- [Docs/build.cmd](Docs/build.cmd)
- [Docs/config.toml](Docs/config.toml)
- [Docs/content/apireference/Callbacks.md](Docs/content/apireference/Callbacks.md)
- [Docs/content/apireference/Changelog.md](Docs/content/apireference/Changelog.md)
- [Docs/content/apireference/Drawing.md](Docs/content/apireference/Drawing.md)
- [Docs/content/apireference/Emulation.md](Docs/content/apireference/Emulation.md)
- [Docs/content/apireference/Enums.md](Docs/content/apireference/Enums.md)
- [Docs/content/apireference/MemoryAccess.md](Docs/content/apireference/MemoryAccess.md)
- [Docs/content/apireference/Misc.md](Docs/content/apireference/Misc.md)
- [Docs/content/apireference/_index.md](Docs/content/apireference/_index.md)
- [Docs/content/configuration/Emulation.md](Docs/content/configuration/Emulation.md)
- [Docs/content/configuration/Preferences.md](Docs/content/configuration/Preferences.md)
- [Docs/content/configuration/Video.md](Docs/content/configuration/Video.md)
- [Docs/content/debugging/Debugger.md](Docs/content/debugging/Debugger.md)
- [Docs/content/debugging/EventViewer.md](Docs/content/debugging/EventViewer.md)
- [Docs/content/debugging/MemoryTools.md](Docs/content/debugging/MemoryTools.md)
- [Docs/content/debugging/PpuViewer.md](Docs/content/debugging/PpuViewer.md)
- [Docs/content/debugging/ScriptWindow.md](Docs/content/debugging/ScriptWindow.md)
- [Docs/content/debugging/TraceLogger.md](Docs/content/debugging/TraceLogger.md)
- [Docs/content/gettingstarted/_index.md](Docs/content/gettingstarted/_index.md)
- [Docs/static/css/custom.css](Docs/static/css/custom.css)
- [Docs/static/images/BMC-btn-logo.svg](Docs/static/images/BMC-btn-logo.svg)
- [Docs/static/images/EmulationSettings_Advanced.png](Docs/static/images/EmulationSettings_Advanced.png)
- [Docs/static/images/EmulationSettings_General.png](Docs/static/images/EmulationSettings_General.png)
- [Docs/static/images/EmulationSettings_Overclocking.png](Docs/static/images/EmulationSettings_Overclocking.png)
- [Docs/static/images/EventViewer.png](Docs/static/images/EventViewer.png)
- [Docs/static/images/NametableViewer.png](Docs/static/images/NametableViewer.png)
- [Docs/static/images/Preferences_Advanced.png](Docs/static/images/Preferences_Advanced.png)
- [Docs/static/images/Preferences_General.png](Docs/static/images/Preferences_General.png)
- [Docs/static/images/TraceLogger.png](Docs/static/images/TraceLogger.png)
- [Docs/static/images/VideoOptions_General.png](Docs/static/images/VideoOptions_General.png)
- [Docs/themes/learn/layouts/_default/single.html](Docs/themes/learn/layouts/_default/single.html)
- [Docs/themes/learn/layouts/partials/logo.html](Docs/themes/learn/layouts/partials/logo.html)
- [Docs/themes/learn/layouts/partials/menu-footer.html](Docs/themes/learn/layouts/partials/menu-footer.html)
- [Docs/themes/learn/layouts/partials/menu.html](Docs/themes/learn/layouts/partials/menu.html)
- [Docs/themes/learn/static/js/learn.js](Docs/themes/learn/static/js/learn.js)

</details>



## Purpose and Scope

The `Docs/` directory contains the source code and configuration for Mesen's official documentation site [Docs/README.md](). Built using the **Hugo** static site generator with a customized **Learn** theme [Docs/config.toml:6](), the documentation site provides comprehensive user manuals, configuration guides, debugging documentation, and complete Lua API references. This page details the site structure, configuration parameters, and the organization of user-facing, API reference, and debugging documentation content.

Sources: [Docs/README.md](), [Docs/config.toml:1-7]()

---

## Hugo Site Structure and Configuration

The documentation site is structured as a Hugo project rooted in the `Docs/` directory. Configuration and metadata are centralized in `Docs/config.toml`, which defines parameters such as the site title, theme variant (`green`), and global parameters including the emulator version [Docs/config.toml:1-15]().

The site layout relies on custom partials and stylesheets located under `Docs/themes/learn/` and `Docs/static/css/custom.css`. For instance, the sidebar footer dynamically injects the build version and update timestamp using Hugo templates [Docs/themes/learn/layouts/partials/menu-footer.html:1-6](), while `custom.css` defines specialized styling for image boxes, syntax highlighting, and custom color classes (`.blue`, `.red`, `.green`) [Docs/static/css/custom.css:1-15]().

```mermaid
graph TD
    subgraph "Configuration & Templates"
        CFG["Docs/config.toml"]
        FTL["Docs/themes/learn/layouts/partials/menu-footer.html"]
        CSS["Docs/static/css/custom.css"]
    end

    subgraph "Markdown Content Space"
        DBG["Docs/content/debugging/Debugger.md"]
        CFG_EMU["Docs/content/configuration/Emulation.md"]
        API_DRW["Docs/content/apireference/Drawing.md"]
    end

    subgraph "Hugo Static Site Generator"
        HUGO["Hugo Engine"]
    end

    CFG --> HUGO
    FTL --> HUGO
    CSS --> HUGO
    DBG --> HUGO
    CFG_EMU --> HUGO
    API_DRW --> HUGO
    
    HUGO --> OUT["Static HTML Documentation Output"]

    classDef default stroke:#333,fill:#fff;
```
*Diagram 1: Hugo Documentation Pipeline mapping configuration and content files to the generated static documentation.*

Sources: [Docs/config.toml:1-26](), [Docs/themes/learn/layouts/partials/menu-footer.html:1-6](), [Docs/static/css/custom.css:1-16](), [Docs/content/debugging/Debugger.md:1-6]()

---

## User Documentation and Configuration Guides

User documentation files in `Docs/content/configuration/` and `Docs/content/gettingstarted/` outline system requirements, installation steps, and configuration options exposed by the frontend GUI [Docs/content/gettingstarted/_index.md:1-20]().

### Preferences and Shortcut Management
`Preferences.md` documents general GUI settings, display languages, background pause rules, auto-patching behavior (IPS/BPS), and user-customizable keyboard and gamepad shortcuts (`FastForward`, `Rewind`, save state slots, and quick launch keys) [Docs/content/configuration/Preferences.md:7-120]().

### Emulation and Advanced Options
`Emulation.md` details core emulation settings, including:
* **Emulation Speed & Rewind**: Configures regular speed, fast-forward multipliers, and real-time rewind buffers [Docs/content/configuration/Emulation.md:18-23]().
* **Run Ahead**: Reduces input lag by executing ahead frames, though incompatible with netplay and movies [Docs/content/configuration/Emulation.md:24-28]().
* **Advanced Developer Options**: Simulates OAM RAM decay, random mapper power-on states, CPU/PPU alignment jitter, and PPU scroll glitches ($2005/$2006) for rigorous homebrew testing [Docs/content/configuration/Emulation.md:36-73]().
* **Overclocking**: Controls additional scanlines before or after NMI generation [Docs/content/configuration/Emulation.md:75-89]().

```mermaid
graph TD
    subgraph "User Configuration Space"
        PREF["Docs/content/configuration/Preferences.md"]
        EMU["Docs/content/configuration/Emulation.md"]
        VID["Docs/content/configuration/Video.md"]
    end

    subgraph "Frontend / GUI Entity Space"
        CM["ConfigManager (C#)"]
        ES["EmulationSettings (C#)"]
        VS["VideoSettings (C#)"]
    end

    PREF -->|"Documents UI preferences"| CM
    EMU -->|"Documents emulation parameters"| ES
    VID -->|"Documents video/filter options"| VS

    classDef default stroke:#333,fill:#fff;
```
*Diagram 2: Association between user documentation content files and backend C# configuration management entities.*

Sources: [Docs/content/gettingstarted/_index.md:1-21](), [Docs/content/configuration/Preferences.md:7-120](), [Docs/content/configuration/Emulation.md:7-89]()

---

## API Reference and Scripting Documentation

The `Docs/content/apireference/` section documents the Lua scripting API, enumerations, memory access hooks, and drawing routines provided to scripts [Docs/content/apireference/Drawing.md:1-10]().

### Drawing and Screen Buffer API
`Drawing.md` details script-driven graphics functions executed within the emulation loop:
* **Primitive Drawing**: `emu.drawPixel(x, y, color [, duration, delay])`, `emu.drawLine(...)`, and `emu.drawRectangle(...)` accept ARGB color integers and frame durations [Docs/content/apireference/Drawing.md:26-88]().
* **Text Rendering**: `emu.drawString(x, y, text, textColor, backgroundColor [, duration, delay])` [Docs/content/apireference/Drawing.md:89-108]().
* **Buffer Manipulation**: `emu.getScreenBuffer()` and `emu.setScreenBuffer(screenBuffer)` permit direct manipulation of the 32-bit ARGB frame buffer arrays [Docs/content/apireference/Drawing.md:141-168]().

### API Changelog and Versioning
`Changelog.md` tracks breaking changes, new event callbacks (such as `scriptEnded` or `inputPolled`), and added memory access helpers across minor versions [Docs/content/apireference/Changelog.md:1-74]().

Sources: [Docs/content/apireference/Drawing.md:1-168](), [Docs/content/apireference/Changelog.md:1-74]()

---

## Debugging Suite Documentation

Debugging documentation under `Docs/content/debugging/` covers the integrated debugging toolset, including the disassembly window, search tools, watch expressions, trace loggers, and graphical PPU viewers [Docs/content/debugging/Debugger.md:1-35]().

### Debugger Features
* **Navigation & Search**: Documents *Go To All* (`Ctrl+,`), incremental search (`Ctrl+F`), and jump-to-handler shortcuts (`Ctrl+G` for NMI/IRQ/Reset) [Docs/content/debugging/Debugger.md:22-35]().
* **Code Window Options**: Details disassembly configurations (Verified Code, Effective Address display in blue, memory values, byte code, and PRG address displays) [Docs/content/debugging/Debugger.md:46-87]().
* **Watch Expressions**: Explains standalone and embedded watch window syntax, supporting C/C++ operators (`&&`, `||`) and hex/binary prefixes (`$` and `%`) [Docs/content/debugging/Debugger.md:108-138]().

### PPU Viewer and Graphical Debugging
`PpuViewer.md` documents tools for inspecting and editing PPU memory state across four tabs:
* **Nametable Viewer**: Displays nametables ($2000–$2FFF), attribute grids, tile update highlighting, and scroll position overlays [Docs/content/debugging/PpuViewer.md:17-52]().
* **CHR Viewer/Editor**: Renders 4KB CHR banks, supports live tile drawing with color pickers, and exports modifications to IPS patches [Docs/content/debugging/PpuViewer.md:53-84]().
* **Sprite and Palette Viewers**: Inspects OAM RAM contents, screen preview bounding boxes, and 512-color palette entries [Docs/content/debugging/PpuViewer.md:86-109]().

Sources: [Docs/content/debugging/Debugger.md:1-138](), [Docs/content/debugging/PpuViewer.md:1-109]()

---

# Page: Emulation Core

# Emulation Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/CPU.cpp](Core/CPU.cpp)
- [Core/CPU.h](Core/CPU.h)
- [Core/Console.cpp](Core/Console.cpp)
- [Core/Console.h](Core/Console.h)
- [Core/MemoryManager.cpp](Core/MemoryManager.cpp)
- [Core/MemoryManager.h](Core/MemoryManager.h)
- [Core/PPU.cpp](Core/PPU.cpp)
- [Core/PPU.h](Core/PPU.h)
- [InteropDLL/ConsoleWrapper.cpp](InteropDLL/ConsoleWrapper.cpp)

</details>



The emulation core of Mesen is implemented in standard C++ and serves as the hardware-agnostic foundation for all platforms and frontends. It handles console orchestration, cycle-accurate simulation of the 6502 CPU, PPU rendering, APU sound generation, memory bus routing, and cartridge mapper logic. 

Interop boundaries (such as `InteropDLL/ConsoleWrapper.cpp`) expose these core components to the C# frontend (`GUI.NET`) and other clients like Libretro.

---

## Core Architecture Overview

At the heart of the core lies the `Console` class (`[Core/Console.h:45-246]()`), which owns and synchronizes instances of the primary hardware subsystems: the processor (`CPU`), picture processing unit (`PPU`), audio processing unit (`APU`), memory management (`MemoryManager`), active cartridge mapper (`BaseMapper`), and input handling (`ControlManager`).

### Diagram 1: Emulation Core Component Architecture
```mermaid
graph TD
    Console["Console (Core/Console.h)"] --> CPU["CPU (Core/CPU.h)"]
    Console --> PPU["PPU (Core/PPU.h)"]
    Console --> APU["APU (Core/APU.h)"]
    Console --> MemoryManager["MemoryManager (Core/MemoryManager.h)"]
    Console --> BaseMapper["BaseMapper (Core/BaseMapper.h)"]
    Console --> ControlManager["ControlManager (Core/ControlManager.h)"]
```
Sources: `[Core/Console.h:45-85](), [Core/CPU.h:17-30](), [Core/PPU.h:29-55](), [Core/MemoryManager.h:12-25]()`

---

## 2.1 Console Lifecycle and Emulation Loop

The lifecycle of an emulation session begins with console instantiation and ROM loading via `RomLoader` inside `Console::Initialize` (`[Core/Console.cpp:245-254]()`). The main execution loop orchestrates frame rendering, input polling, audio sample generation, and state saving or rewinding.

For detailed information on thread management, frame loops, run-ahead execution, pause/resume mechanisms, and save state serialization, see [Console Lifecycle and Emulation Loop](#2.1).

Sources: `[Core/Console.cpp:53-141]()`

---

## 2.2 CPU, PPU and Memory Bus

The execution cycle is driven primarily by the 6502 `CPU` (`[Core/CPU.h:17-30]()`), whose clock ticks coordinate the cycle-exact execution of instructions, interrupt processing, and sprite DMA transfers. The `PPU` (`[Core/PPU.h:29-52]`) operates concurrently, managing scanline rendering, sprite evaluation, and VBLANK flags. All memory reads and writes pass through `MemoryManager` (`[Core/MemoryManager.h:12-58]()`), which acts as an address decoder dispatching operations to internal RAM, IO registers, or cartridge mappers via the `IMemoryHandler` interface.

### Diagram 2: Execution and Memory Routing Flow
```mermaid
sequenceDiagram
    participant Console as "Console (Core/Console.cpp)"
    participant CPU as "CPU (Core/CPU.cpp)"
    participant PPU as "PPU (Core/PPU.cpp)"
    participant Mem as "MemoryManager (Core/MemoryManager.cpp)"
    Console->>CPU: "Run(cycles)"
    CPU->>Mem: "Read/Write(addr)"
    Mem->>PPU: "ReadRAM/WriteRAM(addr)"
```
Sources: `[Core/Console.cpp:53-141](), [Core/CPU.cpp:12-78](), [Core/PPU.cpp:15-40](), [Core/MemoryManager.cpp:8-23]()`

For detailed technical specifications on 6502 opcodes, PPU timing, DMA, and memory bus routing, see [CPU, PPU and Memory Bus](#2.2).

Sources: `[Core/CPU.h:17-58](), [Core/PPU.h:29-252](), [Core/MemoryManager.h:12-58]()`

---

## 2.3 Audio Subsystem (APU and Sound Mixer)

The audio subsystem emulates the NES APU channels (pulse, triangle, noise, DMC), frame counters, and various expansion audio chips (such as VRC6, MMC5, FDS, and Sunsoft 5B) found on specific cartridges. The `SoundMixer` aggregates these audio streams and interfaces with the platform sound manager.

For details on APU channel implementations, sound mixing, HD audio, and OGG playback, see [Audio Subsystem (APU and Sound Mixer)](#2.3).

Sources: `[Core/Console.cpp:90-92]()`

---

## 2.4 Cartridges, Mappers and ROM Loading

Cartridge emulation is built around the `BaseMapper` abstraction and `MapperFactory`, which instantiate specific board behaviors (e.g., MMC1, MMC3, VRC chips) based on the detected ROM format (iNES, NES 2.0, UNIF, NSF, FDS). The subsystem also utilizes the MesenDB game database for header corrections and CRC matching.

For concrete mapper implementations, ROM format loaders, and special system hardware (FDS, VS System, NSF), see [Cartridges, Mappers and ROM Loading](#2.4).

Sources: `[Core/Console.cpp:170-183]()`

---

## 2.5 Input Devices and Control Manager

The `ControlManager` handles input device polling and abstraction across standard controllers, Zapper light guns, hyper shots, keyboards, mice, and custom expansion port devices.

For details on device polling and key manager abstractions, see [Input Devices and Control Manager](#2.5).

Sources: `[Core/Console.cpp:11-12]()`

---

## 2.6 Video Pipeline and Filters

The video pipeline processes raw PPU output buffers through `VideoDecoder` and `VideoRenderer` pipelines. It supports scaling filters (HQX, xBRZ, Scale2x), NTSC color filters, and HD pack replacements.

For details on video decoding, filtering algorithms, and HD pack integration, see [Video Pipeline and Filters](#2.6).

Sources: `[Core/Console.cpp:83-84]()`

---

## 2.7 Movies, Netplay and Cheats

The core includes integrated support for recording and playing back input movies, a netplay client/server protocol for remote multiplayer sessions, a robust cheat manager supporting Game Genie and Pro Action Rocky codes, and history viewers.

For details on movie formats, netplay networking, and cheat management, see [Movies, Netplay and Cheats](#2.7).

Sources: `[Core/Console.cpp:87-87]()`

---

# Page: Console Lifecycle and Emulation Loop

# Console Lifecycle and Emulation Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/Console.cpp](Core/Console.cpp)
- [Core/Console.h](Core/Console.h)
- [Core/MessageManager.cpp](Core/MessageManager.cpp)
- [Core/MessageManager.h](Core/MessageManager.h)
- [Core/RewindManager.cpp](Core/RewindManager.cpp)
- [Core/RewindManager.h](Core/RewindManager.h)
- [Core/SaveStateManager.cpp](Core/SaveStateManager.cpp)
- [Core/SaveStateManager.h](Core/SaveStateManager.h)
- [Core/stdafx.h](Core/stdafx.h)
- [GUI.NET/Forms/ResourceHelper.cs](GUI.NET/Forms/ResourceHelper.cs)
- [InteropDLL/ConsoleWrapper.cpp](InteropDLL/ConsoleWrapper.cpp)

</details>



## Purpose and Scope
This document covers the technical details of the core emulation orchestration in Mesen, spanning the lifecycle management of the `Console` class, the primary CPU/PPU frame execution loops, low-latency run-ahead implementation, pause/resume synchronization mechanisms, the notification dispatch system, and state persistence via `SaveStateManager` and `RewindManager`.

Sources: `[Core/Console.h](), [Core/Console.cpp]()`

---

## Console Initialization and Teardown
The `Console` class acts as the central coordinator for all hardware components (CPU, PPU, APU, Mappers, and Memory Manager). Its lifecycle is managed through explicit initialization and teardown sequences exposed to both the C++ core and frontend bindings via `InteropDLL/ConsoleWrapper.cpp`.

```mermaid
graph TD
    subcode ["Code Entity Space"]
        A["InteropEmu::InitDll"] --> B["Console::Console"]
        B --> C["Console::Init"]
        C --> D["Console::Initialize"]
        D --> E["RomLoader::Load"]
        E --> F["Console::Release"]
    end
```
Sources: `[Core/Console.cpp:53-141](), [InteropDLL/ConsoleWrapper.cpp:128-170]()`

### Initialization Phases
1. **Construction (`Console::Console`)**: Instantiates or attaches to an `EmulationSettings` instance, initializes thread synchronization objects (`SimpleLock`), and sets initial NesModel configurations (NTSC/PAL) `[Core/Console.cpp:53-71]()`.
2. **Component Allocation (`Console::Init`)**: Allocates core sub-managers and renderers including `NotificationManager`, `BatteryManager`, `VideoRenderer`, `VideoDecoder`, `SaveStateManager`, `CheatManager`, `DebugHud`, and `SoundMixer` `[Core/Console.cpp:78-96]()`.
3. **ROM Loading & Configuration (`Console::Initialize`)**: Parses ROM formats via `RomLoader`, configures the mapper (`BaseMapper`), initializes memory maps through `MemoryManager`, and resets hardware states `[Core/Console.cpp:245]()`.
4. **Teardown (`Console::Release`)**: Safely stops background rendering/decoding threads, releases hardware component smart pointers (`_cpu`, `_ppu`, `_apu`, `_mapper`), and flushes battery-backed RAM `[Core/Console.cpp:98-141]()`.

Sources: `[Core/Console.cpp:53-141]()`

---

## The Emulation and Frame Loop
The core execution model runs on a dedicated emulation thread. The primary frame loop invokes frame-level steps, coordinates PPU/CPU timing, and pushes output buffers to audio and video subsystems.

```mermaid
graph TD
    subcode ["Code Entity Space"]
        A["Console::Run"] --> B["Console::RunFrame"]
        B --> C["PPU::RunFrame"]
        C --> D["CPU::Run"]
        D --> E["BaseMapper::Update"]
        E --> F["RewindManager::ProcessEndOfFrame"]
    end
```
Sources: `[Core/Console.h:153-161](), [Core/Console.cpp]()`

### Execution Loop Characteristics
- **Frame Synchronization**: `Console::RunFrame()` synchronizes the execution pace to match the target frame rate of the active NES model (`NesModel::NTSC` or `PAL`).
- **Run-Ahead Support**: If run-ahead frames are enabled in `EmulationSettings`, `Console::RunFrameWithRunAhead()` executes shadow console snapshots to mask input latency `[Core/Console.h:103]()`.
- **Thread Safety**: Access to execution state variables (`_running`, `_paused`, `_stop`) is guarded by `SimpleLock` instances (`_runLock`, `_stopLock`) `[Core/Console.h:48-50]()`.

Sources: `[Core/Console.h:45-104](), [Core/Console.cpp]()`

---

## Run-Ahead Execution
Run-ahead execution runs the emulation one or more frames ahead of the presentation layer, saving state before processing input, then loading the state back when the actual frame input arrives.

- **Trigger**: Controlled by `EmulationSettings::IsRunAheadFrame()` `[Core/RewindManager.cpp:51-53]()`.
- **Implementation**: Utilizes a secondary console or fast state buffer to advance the simulation state before user input for the current frame is polled, effectively eliminating input lag on supported systems.

Sources: `[Core/Console.h:103](), [Core/RewindManager.cpp:51-53]()`

---

## Pause, Resume, and Synchronization
Console execution can be suspended asynchronously (e.g., when opening menus, debugging, or snapshotting).

- **Pause Counter**: `_pauseCounter` (an atomic integer) allows nested pausing operations `[Core/Console.h:51]()`.
- **`Console::Pause()`**: Increments the pause counter, blocks execution threads at synchronization boundaries, and stops audio output `[Core/Console.h:190]()`.
- **`Console::Resume()`**: Decrements the pause counter and resumes the emulation thread when the counter reaches zero `[Core/Console.h:193]()`.

Sources: `[Core/Console.h:48-52, 189-194]()`

---

## Notification Subsystem (`NotificationManager`)
The `NotificationManager` handles decoupling between core emulation events and frontend or debugging observers via the `INotificationListener` interface.

- **Notification Types**: Defined via the `ConsoleNotificationType` enum (e.g., `PpuFrameDone`, `StateLoaded`, `VsDualSystemStopped`) `[Core/Console.cpp:121]()`.
- **Interop Dispatches**: The C# frontend and interop layer register `InteropNotificationListener` instances to forward core events across the P/Invoke boundary `[InteropDLL/ConsoleWrapper.cpp:88-105]()`.

Sources: `[Core/Console.cpp:80, 121](), [InteropDLL/ConsoleWrapper.cpp:88-105]()`

---

## Save States and Rewind Subsystems
State serialization and history tracking are managed by `SaveStateManager` and `RewindManager`.

```mermaid
graph TD
    subcode ["Code Entity Space"]
        A["SaveStateManager::SaveState"] --> B["Console::SaveState"]
        B --> C["SaveStateManager::GetSaveStateHeader"]
        C --> D["SaveStateManager::SaveScreenshotData"]
        E["RewindManager::ProcessNotification"] --> F["RewindManager::AddHistoryBlock"]
        F --> G["RewindData::SaveState"]
    end
```
Sources: `[Core/SaveStateManager.cpp:49-88](), [Core/RewindManager.cpp:49-112]()`

### Save State Format (`SaveStateManager`)
- States are serialized into an `MST` binary stream format (`FileFormatVersion = 13`) `[Core/SaveStateManager.h:19]()`.
- **Header Structure**: Contains the magic bytes `"MST"`, emulator version (`EmulationSettings::GetMesenVersion()`), format version, mapper/submapper IDs, and SHA-1 ROM hashes `[Core/SaveStateManager.cpp:59-82]()`.
- **Screenshots**: Compressed screen buffer thumbnails (`PPU::PixelCount * 2`) are embedded using `miniz` compression for UI preview rendering `[Core/SaveStateManager.cpp:120-129]()`.
- **Mismatch Safety**: If a save state header hash does not match the currently loaded ROM, `SaveStateManager` attempts to locate and load the matching ROM via `Console::LoadMatchingRom()` `[Core/SaveStateManager.cpp:197-210]()`.

### Rewind Architecture (`RewindManager`)
- Maintains a rolling history deque of `RewindData` blocks corresponding to periodic full state snapshots combined with input logs `[Core/RewindManager.h:31]()`.
- **Buffer Management**: `RewindManager::ProcessNotification()` listens to `PpuFrameDone` events, appending state checkpoints based on the user-configured buffer size `[Core/RewindManager.cpp:49-112]()`.
- **Rollback Operation**: Invoking `RewindManager::StartRewinding()` pauses audio, sets maximum emulation speed flags, and pops previous history states to step backward in time `[Core/RewindManager.cpp:133-162]()`.

Sources: `[Core/SaveStateManager.cpp:1-352](), [Core/SaveStateManager.h:1-43](), [Core/RewindManager.cpp:1-383](), [Core/RewindManager.h:1-78]()`

---

# Page: CPU, PPU and Memory Bus

# CPU, PPU and Memory Bus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/CPU.cpp](Core/CPU.cpp)
- [Core/CPU.h](Core/CPU.h)
- [Core/MemoryManager.cpp](Core/MemoryManager.cpp)
- [Core/MemoryManager.h](Core/MemoryManager.h)
- [Core/NESHeader.cpp](Core/NESHeader.cpp)
- [Core/NESHeader.h](Core/NESHeader.h)
- [Core/PPU.cpp](Core/PPU.cpp)
- [Core/PPU.h](Core/PPU.h)
- [Core/PlayerListMessage.h](Core/PlayerListMessage.h)
- [Core/ResetTxrom.h](Core/ResetTxrom.h)
- [Core/Types.h](Core/Types.h)
- [GUI.NET/Debugger/Controls/ctrlMemoryMapping.cs](GUI.NET/Debugger/Controls/ctrlMemoryMapping.cs)
- [Utilities/miniz.cpp](Utilities/miniz.cpp)

</details>



## Purpose and Scope
This page documents the core hardware emulation layer of Mesen, focusing on the 6502 CPU (`CPU`), the Picture Processing Unit (`PPU`), and the central memory routing infrastructure (`MemoryManager`). It details cycle-accurate instruction execution, PPU scanline/dot rendering pipelines, memory bus dispatching via `IMemoryHandler`, Direct Memory Access (DMA) operations, and interrupt management (NMI/IRQ).

---

## 1. 6502 CPU Architecture and Instruction Execution

The 6502 CPU core is implemented in `Core/CPU.cpp` and `Core/CPU.h`. It maintains standard 6502 architectural registers (`A`, `X`, `Y`, `SP`, `PC`, and `PS`) encapsulated within the `State` struct [Core/Types.h:54-69](). 

Instruction execution relies on a pre-initialized opcode dispatch table (`_opTable`) and an addressing mode lookup table (`_addrMode`) containing 256 entries [Core/CPU.cpp:17-56](). Each CPU cycle coordinates with memory access types (`MemoryOperationType`), executing dummy reads or operand fetches as required by specific addressing modes (e.g., `GetAbsXAddr`, `GetIndXAddr`) [Core/CPU.h:200-262]().

### Diagram: CPU Instruction Execution and Dispatch Flow
```mermaid
graph TD
    subgraph "Execution Pipeline"
        PC["CPU::_state.PC"] -->|GetOPCode| Fetch["CPU::GetOPCode"]
        Fetch --> OpTable["CPU::_opTable[opCode]"]
        OpTable --> AddrMode["CPU::_addrMode[opCode]"]
        AddrMode --> ReadOp["CPU::GetOperandValue()"]
        ReadOp --> Exec["Instruction Handler (e.g. CPU::ADC, CPU::LDA)"]
        Exec --> MemAccess["CPU::MemoryWrite / CPU::MemoryRead"]
    end

    Sources: [Core/CPU.cpp:17-56](), [Core/CPU.h:80-110]()
```

Sources: [Core/CPU.cpp:17-56](), [Core/CPU.h:80-110](), [Core/Types.h:54-69]()

---

## 2. PPU Timing, Scanlines, and Video Pipeline

The Picture Processing Unit (`PPU`), implemented in `Core/PPU.cpp` and `Core/PPU.h`, is responsible for generating video output frames at a resolution of $256 \times 240$ pixels [PPU.h:175-176](). 

### Timing and NesModel
The PPU operates on a master clock divider relative to the selected TV system (`NesModel::NTSC`, `NesModel::PAL`, or `NesModel::Dendy`) [Core/PPU.cpp:111-147](). 
* **NTSC**: Divider = 4, VBlank starts at scanline 241, total scanlines = 262 [Core/PPU.cpp:121-125]().
* **PAL/Dendy**: Divider = 5, varying VBlank end points (e.g., scanline 310 for PAL) [Core/PPU.cpp:127-140]().

### VRAM and Scroll Management
Memory reads and writes to the PPU bus ($0x2000–0x3FFF$) are handled via `ReadVram()` and `WriteVram()` [Core/PPU.h:169-170](). Scrolling and video memory addressing are managed dynamically during rendering through `UpdateVideoRamAddr()`, which increments coarse X and Y scroll counters [Core/PPU.cpp:197-215]().

Sources: [Core/PPU.cpp:1-147](), [Core/PPU.h:1-58]()

---

## 3. MemoryManager and Address Bus Routing

The `MemoryManager` class (`Core/MemoryManager.cpp`, `Core/MemoryManager.h`) acts as the central bus router for the $64\text{KB}$ CPU address space ($0x0000–0xFFFF$). It maintains two parallel handler pointer arrays: `_ramReadHandlers` and `_ramWriteHandlers`, each sized to $0x10000$ entries [Core/MemoryManager.cpp:14-20]().

### IMemoryHandler Integration
Hardware components and mappers implement the `IMemoryHandler` interface (`Core/IMemoryHandler.h`). During initialization or bank-switching, devices register their memory ranges using `RegisterIODevice()`, binding specific address blocks to their respective read/write handlers [Core/MemoryManager.cpp:57-64](). Unmapped regions fall back to `OpenBusHandler` [Core/MemoryManager.cpp:18-19]().

### Diagram: Memory Routing and Dispatch Architecture
```mermaid
graph TD
    subgraph "Address Bus Routing"
        CPUReq["CPU Request (Read/Write)"] --> MemMgr["MemoryManager::Read / MemoryManager::Write"]
        MemMgr --> Lookup{"Address Range Check"}
        
        Lookup -->|0x0000 - 0x1FFF| InternalRAM["InternalRamHandler::_internalRAM"]
        Lookup -->|0x2000 - 0x3FFF| PPUHandler["PPU::ReadRAM / PPU::WriteRAM"]
        Lookup -->|0x4000 - 0x401F| APUHandler["APU / I/O Registers"]
        Lookup -->|0x4020 - 0xFFFF| Mapper["BaseMapper (PRG ROM/RAM via MemoryManager::_mapper)"]
    end

    Sources: [Core/MemoryManager.cpp:8-71](), [Core/MemoryManager.h:12-28]()
```

Sources: [Core/MemoryManager.cpp:8-137](), [Core/MemoryManager.h:12-58]()

---

## 4. DMA Transfers and Interrupt Handling

### Sprite DMA ($4014$)
Sprite DMA is triggered when a write occurs to the $0x4014$ register (`PPURegisters::SpriteDMA`) [Core/PPU.h:26](). The CPU pauses execution while $256$ bytes of CPU memory (typically from page $0x00–0x03$) are transferred directly into the PPU's internal secondary sprite RAM (`_spriteRAM`) [Core/PPU.h:45]() via `CPU::ProcessPendingDma()` [Core/CPU.h:81]().

### Interrupts (NMI and IRQ)
* **NMI (Non-Maskable Interrupt)**: Triggered automatically by the PPU at the start of VBlank (`PPU::BeginVBlank()`) if VBlank NMI generation is enabled in control flags [Core/PPU.h:133-134]().
* **IRQ (Interrupt Request)**: Maskable interrupts driven by multiple sources defined in `IRQSource` (External mapper IRQs, APU Frame Counter, DMC, and FDS disk controller) [Core/Types.h:27-33](). The CPU checks pending IRQ flags during `CPU::IRQ()` before fetching the next opcode [Core/CPU.h:84]().

Sources: [Core/PPU.cpp:1-135](), [Core/CPU.cpp:80-106](), [Core/Types.h:27-33]()

---

# Page: Audio Subsystem (APU and Sound Mixer)

# Audio Subsystem (APU and Sound Mixer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/APU.cpp](Core/APU.cpp)
- [Core/APU.h](Core/APU.h)
- [Core/ApuEnvelope.h](Core/ApuEnvelope.h)
- [Core/ApuFrameCounter.h](Core/ApuFrameCounter.h)
- [Core/ApuLengthCounter.h](Core/ApuLengthCounter.h)
- [Core/BaseApuChannel.h](Core/BaseApuChannel.h)
- [Core/BaseFdsChannel.h](Core/BaseFdsChannel.h)
- [Core/DeltaModulationChannel.cpp](Core/DeltaModulationChannel.cpp)
- [Core/DeltaModulationChannel.h](Core/DeltaModulationChannel.h)
- [Core/FdsAudio.h](Core/FdsAudio.h)
- [Core/HdAudioDevice.cpp](Core/HdAudioDevice.cpp)
- [Core/HdAudioDevice.h](Core/HdAudioDevice.h)
- [Core/MMC5.h](Core/MMC5.h)
- [Core/MMC5Audio.h](Core/MMC5Audio.h)
- [Core/ModChannel.h](Core/ModChannel.h)
- [Core/NoiseChannel.h](Core/NoiseChannel.h)
- [Core/OggMixer.cpp](Core/OggMixer.cpp)
- [Core/OggMixer.h](Core/OggMixer.h)
- [Core/OggReader.cpp](Core/OggReader.cpp)
- [Core/OggReader.h](Core/OggReader.h)
- [Core/SoundMixer.cpp](Core/SoundMixer.cpp)
- [Core/SoundMixer.h](Core/SoundMixer.h)
- [Core/SquareChannel.h](Core/SquareChannel.h)
- [Core/TriangleChannel.h](Core/TriangleChannel.h)
- [GUI.NET/Config/AudioInfo.cs](GUI.NET/Config/AudioInfo.cs)
- [GUI.NET/Forms/Config/frmAudioConfig.Designer.cs](GUI.NET/Forms/Config/frmAudioConfig.Designer.cs)
- [GUI.NET/Forms/Config/frmAudioConfig.cs](GUI.NET/Forms/Config/frmAudioConfig.cs)

</details>



The audio subsystem in Mesen is responsible for emulating the Ricoh 2A03/2A07 Audio Processing Unit (APU), managing standard and expansion audio channels, timing the APU frame sequencer, mixing audio via band-limited synthesis (`blip_buf`), applying digital signal processing (DSP) filters, equalizers, and handling background OGG playback and HD audio tracks.

---

## 1. APU Architecture and Standard Channels

The `APU` class acts as the primary orchestrator for the NES sound hardware [Core/APU.cpp:13](). It manages five built-in channels derived from `BaseApuChannel` [Core/BaseApuChannel.h:9]():
- **Square 1 & 2** (`SquareChannel`): Pulse wave generators featuring programmable duty cycles (12.5%, 25%, 50%, 75%), volume envelopes, length counters, and frequency sweep units [Core/SquareChannel.h:9]().
- **Triangle** (`TriangleChannel`): Fixed-volume triangle wave generator with a linear counter for length control.
- **Noise** (`NoiseChannel`): Pseudo-random noise generator using a 15-bit shift register with a mode flag for short/long loop periods.
- **Delta Modulation Channel (DMC)** (`DeltaModulationChannel`): Plays 1-bit delta-encoded PCM samples by reading from the CPU memory bus, directly interacting with CPU DMA cycles [Core/DeltaModulationChannel.cpp:54]().

Registers mapped to CPU addresses `$4000`–`$4017` are intercepted by the APU and its constituent channel handlers via `IMemoryHandler` [Core/APU.h:20]().

### APU Execution Flow

```mermaid
graph TD
  subcode["APU Execution and Clocking"]
  CPU["CPU::ProcessCpuClock"] -->|"Calls"| APU_Exec["APU::Exec"]
  APU_Exec -->|"Checks"| APU_NeedToRun["APU::NeedToRun"]
  APU_NeedToRun -->|"If needed"| APU_Run["APU::Run"]
  APU_Run -->|"Advances"| FrameCounter["ApuFrameCounter::Run"]
  FrameCounter -->|"Triggers"| ChannelTick["APU::FrameCounterTick"]
  APU_Run -->|"Clocks"| Channels["SquareChannel / TriangleChannel / NoiseChannel / DeltaModulationChannel"]
  Channels -->|"Emits Deltas"| Mixer["SoundMixer::AddDelta"]
```
*Sources: `Core/APU.cpp:140-165`, `Core/APU.h:20-21`, `Core/ApuFrameCounter.h:95-159`*

---

## 2. APU Frame Counter

The `ApuFrameCounter` class sequences envelope updates, linear counter ticks, length counter clocks, and sweep units [Core/ApuFrameCounter.h:13](). It supports both **4-step mode** (normal NES frame sequence) and **5-step mode** (Famicom/alternative frame timing) [Core/ApuFrameCounter.h:28]().

Writes to `$4017` configure the sequencer mode and whether frame-counter IRQs are inhibited [Core/ApuFrameCounter.h:180]().

```mermaid
graph TD
  subcode["ApuFrameCounter Sequence Logic"]
  Write4017["ApuFrameCounter::WriteRAM"] -->|"Sets pending value"| UpdateValue["_newValue = value"]
  UpdateValue -->|"Delays 3-4 cycles"| ApplyMode["_stepMode = value & 0x80"]
  RunCounter["ApuFrameCounter::Run"] -->|"Compares cycle count"| CheckStep["_stepCycles[_stepMode][_currentStep]"]
  CheckStep -->|"Fires"| TriggerTick["APU::FrameCounterTick"]
  TriggerTick -->|"Clocks Envelopes/Counters"| ChannelEnvelopes["SquareChannel::TickEnvelope"]
```
*Sources: `Core/ApuFrameCounter.h:95-159`, `Core/APU.cpp:62-80`*

---

## 3. Sound Mixer and Audio Pipeline

The `SoundMixer` class integrates channel outputs, manages master/individual channel volumes and panning [Core/SoundMixer.h:67](), and interfaces with the underlying platform audio output via `IAudioDevice` [Core/IAudioDevice.h]().

### Band-Limited Synthesis (`blip_buf`)
Mesen uses `blip_buf` [Core/SoundMixer.h:5] (`_blipBufLeft` and `_blipBufRight`) to convert discrete audio channel delta changes into high-quality band-limited PCM audio samples without aliasing artifacts [Core/SoundMixer.h:22-23]().

### DSP and Filters
Once samples are read from the blip buffers, `SoundMixer::PlayAudioBuffer` applies a series of configurable audio filters in sequence [Core/SoundMixer.cpp:102-168]`:
1. **Equalizer**: Multi-band Orfanidis equalizer (`orfanidis_eq::eq1`) [Core/SoundMixer.cpp:108]().
2. **Low-Pass Filter**: Applied during fast-forwarding, rewinding, or background idling [Core/SoundMixer.cpp:128-146]().
3. **Reverb Filter**: `ReverbFilter` adds simulated acoustic reverberation [Core/SoundMixer.cpp:153]().
4. **Stereo Filters**: `StereoDelayFilter`, `StereoPanningFilter`, or `StereoCombFilter` create spatial separation [Core/SoundMixer.cpp:159-164]().
5. **Cross-Feed Filter**: `CrossFeedFilter` blends left and right channels to emulate headphone listening [Core/SoundMixer.cpp:166]().

```mermaid
graph TD
  subcode["SoundMixer Audio Pipeline"]
  BlipRead["blip_read_samples"] -->|"Raw PCM"| Equalizer["SoundMixer::ApplyEqualizer"]
  Equalizer -->|"Filtered PCM"| LowPass["LowPassFilter::ApplyFilter"]
  LowPass -->|"Processed"| Reverb["ReverbFilter::ApplyFilter"]
  Reverb -->|"Spatial"| Stereo["StereoDelayFilter / StereoPanningFilter"]
  Stereo -->|"Output"| AudioDevice["IAudioDevice::PlayBuffer"]
```
*Sources: `Core/SoundMixer.cpp:102-185`, `Core/SoundMixer.h:24-75`*

---

## 4. Expansion Audio Chips

Certain NES cartridges and the Famicom Disk System include built-in expansion audio hardware. Mesen routes these through respective mapper audio classes which feed into the `SoundMixer`:
- **MMC5 (`MMC5Audio`)**: Adds two extra square wave channels and a PCM DAC channel [Core/MMC5.h:5]().
- **FDS (`FdsAudio`)**: Implements a wavetable synthesis channel paired with a modulation channel [Core/BaseFdsChannel.h]().
- **VRC6 / VRC7**: Adds sawtooth/pulse channels or FM synthesis (Yamaha YM2413 core).
- **Namco 163**: Wavechannel synthesis supporting up to 8 independent channels.
- **Sunsoft 5B**: PSG-based audio utilizing the YM2214 core.

Channel volumes and panning for all expansion chips are fully configurable via the GUI [GUI.NET/Forms/Config/frmAudioConfig.Designer.cs:33-45] and mapped in `AudioInfo` [GUI.NET/Config/AudioInfo.cs:20-25]().

---

## 5. HD Audio and OGG Playback

Mesen supports modern enhancements including HD audio packs and background music streaming:
- **`OggMixer` & `OggReader`**: Powered by `stb_vorbis.h` [Core/SoundMixer.h:3], these classes decode and mix external OGG audio files directly into the audio pipeline, replacing or augmenting native game soundtracks.
- **`HdAudioDevice`**: Coordinates synchronized playback of custom audio tracks mapped to specific game events or background loops.

```mermaid
graph TD
  subcode["HD Audio and Ogg Integration"]
  OggFile["OggReader::OpenFile"] -->|"Decodes Vorbis"| OggMixer["OggMixer::ApplySamples"]
  OggMixer -->|"Mixed Stream"| MixerBuffer["SoundMixer::_outputBuffer"]
  HdAudio["HdAudioDevice"] -->|"Trigger Events"| MixerBuffer
  MixerBuffer -->|"Final Output"| Device["IAudioDevice::PlayBuffer"]
```
*Sources: `Core/SoundMixer.cpp:122-124`, `Core/SoundMixer.h:40`*

---

# Page: Cartridges, Mappers and ROM Loading

# Cartridges, Mappers and ROM Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/BaseMapper.cpp](Core/BaseMapper.cpp)
- [Core/BaseMapper.h](Core/BaseMapper.h)
- [Core/Core.vcxproj](Core/Core.vcxproj)
- [Core/Core.vcxproj.filters](Core/Core.vcxproj.filters)
- [Core/MapperFactory.cpp](Core/MapperFactory.cpp)
- [Core/MapperFactory.h](Core/MapperFactory.h)
- [Core/NsfLoader.h](Core/NsfLoader.h)
- [Core/RomLoader.cpp](Core/RomLoader.cpp)
- [Core/RomLoader.h](Core/RomLoader.h)
- [Core/UnifBoards.h](Core/UnifBoards.h)
- [Core/UnifLoader.cpp](Core/UnifLoader.cpp)
- [Core/UnifLoader.h](Core/UnifLoader.h)
- [Utilities/ZipReader.cpp](Utilities/ZipReader.cpp)
- [Utilities/ZipReader.h](Utilities/ZipReader.h)

</details>



## 1. Purpose and Scope

This page provides a high-level overview of Mesen's cartridge emulation, mapper architecture, and ROM loading infrastructure. The emulation core abstracts NES cartridge hardware through `BaseMapper` [Core/BaseMapper.h]() and instantiates specific board implementations using `MapperFactory` [Core/MapperFactory.h](). ROM files spanning various formats (such as iNES, NES 2.0, UNIF, FDS, and NSF) are parsed via specialized loaders before being passed to the core emulation pipeline.

For detailed technical descriptions of individual mappers, file formats, and specialized hardware, refer to the following child pages:
- [Mapper Implementations](#2.4.1) — Concrete mappers: MMC1/2/3/5, VRC, Namco, Taito, discrete boards, IRQ watchers.
- [ROM Formats and Game Database](#2.4.2) — iNES/NES2.0/UNIF/NSF/StudyBox loaders, VirtualFile/archives, MesenDB CRC matching.
- [Special Hardware: FDS, VS System, NSF](#2.4.3) — Famicom Disk System, VS System control manager, NSF player mapper, system action managers.

---

## 2. Core Architecture Overview

The subsystem coordinates between raw file inputs, header validation, database queries, and the creation of concrete mapper instances that map CPU and PPU address spaces.

```mermaid
title "ROM Loading and Mapper Instantiation Flow"
graph TD
    A["VirtualFile"] -->|Raw Data| B["RomLoader"]
    B -->|Format Check| C{"Format?"}
    C -->|iNES / NES 2.0| D["iNesLoader"]
    C -->|UNIF| E["UnifLoader"]
    C -->|FDS / NSF / StudyBox| F["FdsLoader / NsfLoader / StudyBoxLoader"]
    D --> G["RomData Struct"]
    E --> G
    F --> G
    G --> H["MapperFactory::InitializeFromFile"]
    H -->|Query ID| I["BaseMapper Subclass"]
    I -->|Configures Memory Map| J["MemoryManager / Console"]
```
Sources: [Core/RomLoader.cpp](), [Core/MapperFactory.cpp](), [Core/BaseMapper.cpp]()

---

## 3. BaseMapper and Memory Management

`BaseMapper` [Core/BaseMapper.h]() serves as the abstract base class for all NES cartridge boards and expansion mappers. It implements `IMemoryHandler` [Core/IMemoryHandler.h](), `Snapshotable` [Core/Snapshotable.h](), and `IBattery` [Core/IBattery.h]().

Key responsibilities of `BaseMapper` include:
- **CPU/PPU Address Mapping**: Provides methods like `SetCpuMemoryMapping` and `SetPpuMemoryMapping` [Core/BaseMapper.cpp]() to bank PRG ROM, CHR ROM, Work RAM, and Save RAM into the emulated address space.
- **Register Interception**: Handles register reads and writes via `WriteRegister` and `ReadRegister` [Core/BaseMapper.cpp]().
- **Battery-Backed Save State**: Manages NVRAM persistence via `LoadBattery` and `SaveBattery` [Core/BaseMapper.h]().

```mermaid
title "BaseMapper Class Relationships"
classDiagram
    class IMemoryHandler {
        <<interface>>
        +ReadRAM(addr)
        +WriteRAM(addr, value)
    }
    class Snapshotable {
        <<interface>>
        +StreamState(saving)
    }
    class IBattery {
        <<interface>>
        +SaveBattery()
    }
    class BaseMapper {
        #RomInfo _romInfo
        #Console _console
        +Initialize(RomData romData)
        +SetCpuMemoryMapping()
        +SetPpuMemoryMapping()
        +WriteRegister()
        +ReadRegister()
    }
    IMemoryHandler <|-- BaseMapper
    Snapshotable <|-- BaseMapper
    IBattery <|-- BaseMapper
```
Sources: [Core/BaseMapper.h](), [Core/BaseMapper.cpp]()

---

## 4. ROM Loading and Mapper Factory

The ROM loading subsystem normalizes raw byte streams from archives or disk images into a uniform `RomData` structure [Core/RomData.h](). `MapperFactory` [Core/MapperFactory.h]() inspects the parsed header and mapper identifier to instantiate the corresponding hardware implementation.

- **Loaders**: `RomLoader` [Core/RomLoader.cpp]() identifies file magic bytes (`NES\x1a`, `UNIF`, `NESM\x1a`, etc.) and dispatches to specific loaders such as `iNesLoader`, `UnifLoader` [Core/UnifLoader.h](), and `NsfLoader` [Core/NsfLoader.h]().
- **Game Database Integration**: Loaders compute CRCs and MD5 hashes (e.g., `RomData::Info::Hash`) to query the internal game database for header overrides, database flags, or correct mapper IDs when loading headerless ROMs [Core/RomLoader.cpp:63-67](), [Core/UnifLoader.h:186-211]().

Sources: [Core/RomLoader.cpp](), [Core/UnifLoader.h](), [Core/MapperFactory.cpp]()

---

## 5. Child Page Links

For exhaustive technical references on these components, proceed to the child pages:
- **Mapper Implementation Details**: See [Mapper Implementations](#2.4.1) for specific board logic, IRQ counters, and MMC/VRC chips.
- **ROM Formats & Parsing**: See [ROM Formats and Game Database](#2.4.2) for file parser structures and MesenDB matching.
- **Specialized Systems**: See [Special Hardware: FDS, VS System, NSF](#2.4.3) for Famicom Disk System disk swapping, VS coin/dipswitch systems, and audio player mappers.

---

# Page: Mapper Implementations

# Mapper Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/A12Watcher.h](Core/A12Watcher.h)
- [Core/AXROM.h](Core/AXROM.h)
- [Core/BF9096.h](Core/BF9096.h)
- [Core/BF909x.h](Core/BF909x.h)
- [Core/BaseFdsChannel.h](Core/BaseFdsChannel.h)
- [Core/ColorDreams.h](Core/ColorDreams.h)
- [Core/FdsAudio.h](Core/FdsAudio.h)
- [Core/IremG101.h](Core/IremG101.h)
- [Core/JalecoSs88006.h](Core/JalecoSs88006.h)
- [Core/MMC2.h](Core/MMC2.h)
- [Core/MMC3.h](Core/MMC3.h)
- [Core/MMC5.h](Core/MMC5.h)
- [Core/MMC5Audio.h](Core/MMC5Audio.h)
- [Core/Mapper117.h](Core/Mapper117.h)
- [Core/Mapper218.h](Core/Mapper218.h)
- [Core/Mapper222.h](Core/Mapper222.h)
- [Core/Mapper35.h](Core/Mapper35.h)
- [Core/ModChannel.h](Core/ModChannel.h)
- [Core/Namco108_95.h](Core/Namco108_95.h)
- [Core/Namco163.h](Core/Namco163.h)
- [Core/Namco163Audio.h](Core/Namco163Audio.h)
- [Core/Rambo1.h](Core/Rambo1.h)
- [Core/Rambo1_158.h](Core/Rambo1_158.h)
- [Core/Snapshotable.cpp](Core/Snapshotable.cpp)
- [Core/Snapshotable.h](Core/Snapshotable.h)
- [Core/TaitoX1005.h](Core/TaitoX1005.h)
- [Core/TaitoX1017.h](Core/TaitoX1017.h)
- [Core/TxSRom.h](Core/TxSRom.h)
- [Core/UNROM.h](Core/UNROM.h)
- [Core/VRC2_4.h](Core/VRC2_4.h)
- [Core/VRC6.h](Core/VRC6.h)
- [Core/VRC7.h](Core/VRC7.h)
- [Core/Vrc6Pulse.h](Core/Vrc6Pulse.h)
- [Core/Vrc6Saw.h](Core/Vrc6Saw.h)
- [Core/Vrc7Audio.h](Core/Vrc7Audio.h)
- [Core/VrcIrq.h](Core/VrcIrq.h)

</details>



## Purpose and Scope

The `Core` component of Mesen implements concrete cartridge mappers by extending base banking and memory routing architectures. Mappers handle custom address translation for PRG ROM/RAM and CHR ROM/RAM, control screen mirroring configurations, process bus conflicts, and manage specialized hardware features such as scanline IRQ counters and expansion audio chips. All concrete mapper instances inherit serialization capabilities through `Snapshotable` (`[Core/Snapshotable.h:38-237]()`) to support rewind and save states.

```mermaid
graph TD
    BaseMapper["BaseMapper"] --> MMC3["MMC3 (Core/MMC3.h)"]
    BaseMapper --> MMC5["MMC5 (Core/MMC5.h)"]
    BaseMapper --> VRC2_4["VRC2_4 (Core/VRC2_4.h)"]
    BaseMapper --> Namco163["Namco163 (Core/Namco163.h)"]
    BaseMapper --> AXROM["AXROM (Core/AXROM.h)"]
    BaseMapper --> ColorDreams["ColorDreams (Core/ColorDreams.h)"]
    MMC3 --> A12Watcher["A12Watcher (Core/A12Watcher.h)"]
    MMC5 --> MMC5Audio["MMC5Audio (Core/MMC5.h)"]
    Namco163 --> NamcoAudio["Namco163Audio (Core/Namco163.h)"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Concrete Mapper Class Hierarchy and Code Entity Map.*

Sources: `[Core/Snapshotable.h:38-237]`, `[Core/MMC3.h:9-228]`, `[Core/MMC5.h:8-209]`, `[Core/VRC2_4.h:21-316]`, `[Core/Namco163.h:16-277]`, `[Core/AXROM.h:5-24]`, `[Core/ColorDreams.h:5-28]`, `[Core/A12Watcher.h:14-54]()`

---

## Advanced Memory Mappers: MMC3 and MMC5

The Nintendo Memory Management Controller 3 (`MMC3`) and Controller 5 (`MMC5`) represent complex, highly configurable cartridge architectures used by many licensed titles.

### MMC3 Implementation

`MMC3` (defined in `[Core/MMC3.h:9-228]()`) handles bank switching via register selections controlled by `_currentRegister` (`[Core/MMC3.h:24-24]()`). It manages PRG banking modes (`_prgMode`, `[Core/MMC3.h:44-44]`) and CHR banking modes (`_chrMode`, `[Core/MMC3.h:45-45]()`), supporting both 8KB PRG chunks and 1KB/2KB CHR segments. 
* **WRAM Management**: Evaluates work RAM protection bits and status flags through `CanWorkRamWrite()` (`[Core/MMC3.h:141-144]()`) and `UpdateState()` (`[Core/MMC3.h:146-184]()`).
* **IRQ Counter**: Employs an internal scanline counter driven by PPU address line 12 transitions via `A12Watcher` (`[Core/MMC3.h:29-29]()`).

### MMC5 Implementation

`MMC5` (`[Core/MMC5.h:8-209]`) is a multi-purpose architecture providing extended RAM (`ExRamSize`, `[Core/MMC3.h:11-11]()`), split-screen video rendering (`_verticalSplitEnabled`, `[Core/MMC5.h:25-25]()`), and an integrated expansion audio core (`MMC5Audio`, `[Core/MMC5.h:16-16]()`). 
* **PRG Bank Resolution**: `GetCpuBankInfo()` (`[Core/MMC5.h:75-127]()`) and `UpdatePrgBanks()` (`[Core/MMC5.h:129-175]()`) map up to 5 independent PRG segments across memory windows based on `_prgMode` (`[Core/MMC5.h:47-47]()`).
* **CHR Bank Selection**: Handles complex 8x8 and 8x16 sprite fetches by evaluating `UpdateChrBanks()` (`[Core/MMC5.h:187-209]()`) depending on whether the PPU is inside an active frame.

Sources: `[Core/MMC3.h:9-228]`, `[Core/MMC5.h:8-209]()`

---

## Konami VRC Family (VRC2 and VRC4)

Konami's VRC (Virtual Rom Controller) chips are handled via the unified `VRC2_4` class (`[Core/VRC2_4.h:21-316]()`). 

### Variant Detection and Translation

`DetectVariant()` (`[Core/VRC2_4.h:37-78]`) inspects the mapper ID and submapper ID to configure behavior for variants including `VRC2a`, `VRC2b`, `VRC2c`, `VRC4a`, `VRC4b`, `VRC4c`, `VRC4d`, `VRC4e`, and `VRC4_27` (`[Core/VRC2_4.h:6-19]()`).
* **Address Translation**: `TranslateAddress()` (`[Core/VRC2_4.h:201-236]()`) resolves complex bus line routing variations where different hardware board revisions scramble address lines A0 through A3 (or higher).
* **IRQ Integration**: VRC4 variants instantiate a `VrcIrq` controller (`[Core/VRC2_4.h:24-24]`, `[Core/VRC2_4.h:87-87]()`) that clocks per CPU cycle (`[Core/VRC2_4.h:110-116]()`).

Sources: `[Core/VRC2_4.h:21-316]()`

---

## Namco Expansion Mappers

Namco mappers, primarily Namco 163 (`NamcoVariant::Namco163`), Namco 175, and Namco 340 (`[Core/Namco163.h:8-14]()`), are implemented in `Namco163` (`[Core/Namco163.h:16-277]()`).

### Namco 163 Architecture

* **Variant Auto-Detection**: `SetVariant()` (`[Core/Namco163.h:29-36]`) dynamically switches chip logic if board heuristics or database overrides (`[Core/Namco163.h:67-76]()`) confirm hardware types.
* **Save RAM and Audio RAM Mapping**: `UpdateSaveRamAccess()` (`[Core/Namco163.h:38-52]`) configures battery-backed RAM permissions alongside internal audio wavetable RAM (`Namco163Audio::AudioRamSize`).
* **Audio Processing**: `ProcessCpuClock()` (`[Core/Namco163.h:136-148]`) ticks both the internal 15-bit external IRQ counter (`[Core/Namco163.h:138-143]()`) and the multi-channel wavetable sound generator (`_audio->Clock()`, `[Core/Namco163.h:146-146]()`).

Sources: `[Core/Namco163.h:16-277]()`

---

## Discrete and Simple Mappers

Simpler discrete logic boards such as `AXROM` (`[Core/AXROM.h:5-24]()`) and `ColorDreams` (`[Core/ColorDreams.h:5-28]()`) manage fixed bank configurations.

* **AXROM (`Mapper 7`)**: Manages 32KB PRG bank switching via `WriteRegister()` (`[Core/AXROM.h:19-24]`) alongside single-screen mirroring selection (`MirroringType::ScreenAOnly` or `ScreenBOnly`), and respects bus conflicts when submapper 2 is specified (`[Core/AXROM.h:17-17]()`).
* **ColorDreams (`Mapper 11` / `144`)**: Maps 32KB PRG blocks and 8KB CHR blocks using bits 0–3 and 4–7 respectively (`[Core/ColorDreams.h:26-27]()`), implementing bus conflict resolution where low-order ROM bits take precedence (`[Core/ColorDreams.h:20-23]()`).

Sources: `[Core/AXROM.h:5-24]`, `[Core/ColorDreams.h:5-28]()`

---

## Interrupt Watchers and Synchronization (`A12Watcher`)

Advanced mappers like `MMC3` and `Rambo1` rely on PPU address line monitoring to trigger scanline-based IRQs reliably without software polling overhead.

```mermaid
sequenceDiagram
    participant PPU as PPU Rendering Loop
    participant Mapper as Rambo1 / MMC3 Mapper
    participant A12 as A12Watcher
    participant CPU as CPU & IRQ Line

    PPU->>Mapper: NotifyVRAMAddressChange(addr)
    Mapper->>A12: UpdateVramAddress<30>(addr, frameCycle)
    alt A12 Rising Edge detected after delay
        A12-->>Mapper: A12StateChange::Rise
        Mapper->>Mapper: ClockIrqCounter()
        alt Counter reaches zero & IRQ enabled
            Mapper->>CPU: SetIrqSource(IRQSource::External)
        end
    end
```
*Figure 2: A12 Watcher IRQ Generation Data Flow.*

### A12Watcher Implementation

`A12Watcher` (`[Core/A12Watcher.h:14-54]()`) tracks transitions on PPU address bit 12 (`addr & 0x1000`) to detect CHR ROM/RAM fetches corresponding to background and sprite tile line rendering. 
* `UpdateVramAddress()` (`[Core/A12Watcher.h:27-54]`) filters out rapid toggles using configurable delay thresholds (`minDelay`) to prevent spurious clock triggers.
* Mappers such as `Rambo1` (`[Core/Rambo1.h:7-164]()`) consume these state changes (`[Core/Rambo1.h:157-164]()`) to decrement their internal counters (`ClockIrqCounter()`, `[Core/Rambo1.h:62-81]()`) and assert external interrupts (`[Core/Rambo1.h:49-50]()`).

Sources: `[Core/A12Watcher.h:14-54]`, `[Core/Rambo1.h:7-164]()`

---

# Page: ROM Formats and Game Database

# ROM Formats and Game Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/CNROM.h](Core/CNROM.h)
- [Core/GameDatabase.cpp](Core/GameDatabase.cpp)
- [Core/GameDatabase.h](Core/GameDatabase.h)
- [Core/NsfLoader.h](Core/NsfLoader.h)
- [Core/RomData.h](Core/RomData.h)
- [Core/RomLoader.cpp](Core/RomLoader.cpp)
- [Core/RomLoader.h](Core/RomLoader.h)
- [Core/StudyBox.h](Core/StudyBox.h)
- [Core/VirtualFile.cpp](Core/VirtualFile.cpp)
- [Core/VirtualFile.h](Core/VirtualFile.h)
- [Core/iNesLoader.cpp](Core/iNesLoader.cpp)
- [GUI.NET/Debugger/frmEditHeader.Designer.cs](GUI.NET/Debugger/frmEditHeader.Designer.cs)
- [GUI.NET/Debugger/frmEditHeader.cs](GUI.NET/Debugger/frmEditHeader.cs)
- [GUI.NET/Dependencies/MesenDB.txt](GUI.NET/Dependencies/MesenDB.txt)
- [Libretro/MesenDB.inc](Libretro/MesenDB.inc)
- [Utilities/WavReader.cpp](Utilities/WavReader.cpp)
- [Utilities/WavReader.h](Utilities/WavReader.h)
- [Utilities/ZipReader.cpp](Utilities/ZipReader.cpp)
- [Utilities/ZipReader.h](Utilities/ZipReader.h)

</details>



## Purpose and Scope
This page details the implementation of ROM loading, parsing routines for various NES and Famicom file formats (iNES, NES 2.0, UNIF, NSF/NSFE, FDS, and StudyBox), archive extraction via `VirtualFile`, and game database (`MesenDB`) CRC matching. It covers how raw file buffers are transformed into structured `RomData` objects consumed by the emulation core.

---

## VirtualFile and Archive Handling
The `VirtualFile` class abstracts file access, enabling the core to read ROM images transparently whether they reside loose on disk or compressed inside ZIP, 7z, or other archive formats [Core/VirtualFile.cpp:13-100](). 

### Supported Extensions and Stream Management
`VirtualFile` maintains a static initializer list of recognized ROM extensions:
* `.nes`, `.fds`, `.nsf`, `.nsfe`, `.unf`, `.unif`, `.studybox` [Core/VirtualFile.cpp:13-13]()

When an archive path is provided, `VirtualFile` uses `ArchiveReader` to inspect the archive directory and extract the target entry into a local `std::vector<uint8_t>` buffer [Core/VirtualFile.cpp:78-100](). It also supports patch application (IPS, UPS, and BPS formats) directly on the loaded buffer via `VirtualFile::ApplyPatch` [Core/VirtualFile.cpp:171-196]().

```mermaid
graph TD
  VF["VirtualFile::VirtualFile"] --> CheckArchive{"Is Archive?"}
  CheckArchive -->|Yes| AR["ArchiveReader::GetReader"]
  AR --> Ext["ArchiveReader::ExtractFile"]
  Ext --> Buf["vector uint8_t _data"]
  CheckArchive -->|No| FS["std::ifstream"]
  FS --> Buf
  Buf --> Patch["VirtualFile::ApplyPatch"]
  Patch --> Out["Ready Buffer"]
```
Sources: `Core/VirtualFile.cpp:13-196`, `Core/VirtualFile.h`

---

## ROM Loading and Format Dispatchers
`RomLoader::LoadFile` serves as the master entry point for loading game images into the emulator [Core/RomLoader.cpp:17-96](). It reads the raw file data from a `VirtualFile`, computes the file-level CRC32 hash, and inspects the leading magic bytes to dispatch to the appropriate loader [Core/RomLoader.cpp:32-60]().

### Magic Byte Dispatches
* **`NES\x1a`**: Dispatched to `iNesLoader` [Core/RomLoader.cpp:42-44]()
* **`FDS\x1a` or `\x1*NINTENDO-HVC*`**: Dispatched to `FdsLoader` [Core/RomLoader.cpp:45-47]()
* **`NESM\x1a`**: Dispatched to `NsfLoader` [Core/RomLoader.cpp:48-50]()
* **`NSFE`**: Dispatched to `NsfeLauncher` (`NsfeLoader`) [Core/RomLoader.cpp:51-53]()
* **`UNIF`**: Dispatched to `UnifLoader` [Core/RomLoader.cpp:54-56]()
* **`STBX`**: Dispatched to `StudyBoxLoader` [Core/RomLoader.cpp:57-60]()
* **Headerless ROMs**: If no magic header matches, `RomLoader` queries `GameDatabase::GetiNesHeader` using the file CRC32. If found, it synthesizes an `NESHeader` and invokes `iNesLoader` with the preloaded header [Core/RomLoader.cpp:62-67]().

```mermaid
graph TD
  SF["RomLoader::LoadFile"] --> RD["Read Raw Data & CRC32"]
  RD --> MB{Inspect Magic Bytes}
  MB -->|"NES\x1a"| IN["iNesLoader::LoadRom"]
  MB -->|"FDS\x1a"| FD["FdsLoader::LoadRom"]
  MB -->|"NESM\x1a"| NS["NsfLoader::LoadRom"]
  MB -->|"NSFE"| NSF["NsfeLoader::LoadRom"]
  MB -->|"UNIF"| UN["UnifLoader::LoadRom"]
  MB -->|"STBX"| SB["StudyBoxLoader::LoadRom"]
  MB -->|Unknown| DB["GameDatabase::GetiNesHeader"]
  DB -->|Found| INH["iNesLoader with Preloaded Header"]
  DB -->|NotFound| ERR["RomData.Error = true"]
```
Sources: `Core/RomLoader.cpp:17-97`, `Core/RomLoader.h`

---

## iNES and NES 2.0 Parsers
`iNesLoader::LoadRom` parses the 16-byte `NESHeader` (or accepts a preloaded one) and extracts PRG ROM, CHR ROM, and trainer data into the `RomData` structure [Core/iNesLoader.cpp:9-132]().

### Header Parsing and Hash Calculation
1. **Header Extraction**: Populates `RomInfo` fields including mapper ID, submapper ID, mirroring, battery presence, system type, VS system attributes, and input type [Core/iNesLoader.cpp:27-37]().
2. **Trainer Handling**: If the header specifies a trainer (`HasTrainer`), a 512-byte block is extracted into `RomData::TrainerData` [Core/iNesLoader.cpp:44-55]().
3. **PRG/CHR Hash Calculation**: Computes the CRC32 (`Hash.PrgChrCrc32`) and MD5 (`Hash.PrgChrMd5`) of the PRG/CHR payload [Core/iNesLoader.cpp:59-62]().
4. **Database Verification**: Checks if the PRG+CHR CRC32 exists in `GameDatabase`. If found, database-defined ROM sizes override or verify header specifications [Core/iNesLoader.cpp:66-70]().
5. **Database Application**: Invokes `GameDatabase::SetGameInfo` to inject verified hardware configs (RAM sizes, mirroring, bus conflicts) into `RomData` [Core/iNesLoader.cpp:130-130]().

Sources: `Core/iNesLoader.cpp:1-132`, `Core/RomData.h`

---

## Specialized Formats: StudyBox and WAV Audio
The Famicom StudyBox (`STBX`) format combines a ROM image with a cassette tape audio track (`.wav`) used for educational data synchronization.

### Implementation Details
* **`StudyBoxData` Struct**: Holds tape metadata, audio stream buffers (`StudyBoxData::AudioFile`), and seek page offsets (`StudyBoxData::Pages`) [Core/RomData.h:102-107]().
* **`WavReader` Integration**: `StudyBox::InitMapper` instantiates a `WavReader` using the embedded audio buffer [Core/StudyBox.h:67-77](), parsing RIFF/WAVE chunks to stream mono 16-bit PCM samples [Utilities/WavReader.cpp:4-52]().
* **Cassette Emulation Loop**: `StudyBox::ProcessCpuClock` tracks tape motor status, seek delays, lead-in tracks, and byte-read intervals, signaling external IRQs to the 6502 CPU when data bytes are ready at register `$4200` [Core/StudyBox.h:104-166]().

Sources: `Core/StudyBox.h:1-339`, `Core/RomData.h:95-107`, `Utilities/WavReader.cpp:1-150`

---

## MesenDB Game Database and CRC Matching
`GameDatabase` manages an in-memory hash map (`_gameDatabase`) linking ROM CRCs to authoritative hardware configurations (`GameInfo`) [Core/GameDatabase.cpp:12-12]().

### Database Format and Parsing
The database is loaded from `MesenDB.txt` (or compiled as an embedded byte array `MesenDatabase` in `Libretro/MesenDB.inc`) [GUI.NET/Dependencies/MesenDB.txt:1-132](), [Libretro/MesenDB.inc:1-3](). Each CSV row contains:
`CRC, System, Board, PCB, Chip, Mapper, PrgRomSize, ChrRomSize, ChrRamSize, WorkRamSize, SaveRamSize, Battery, Mirroring, ControllerType, BusConflicts, SubMapper, VsSystemType, PpuModel` [GUI.NET/Dependencies/MesenDB.txt:12-12]()

### Key Functions
* `GameDatabase::LoadGameDb(std::istream &db)`: Parses CSV lines, stripping carriage returns and comments (`#`), populating `GameInfo` records [Core/GameDatabase.cpp:61-76]().
* `GameDatabase::GetiNesHeader(...)`: Dynamically constructs an `NESHeader` struct from database fields for headerless ROMs [Core/GameDatabase.cpp:146-212]().
* `GameDatabase::SetGameInfo(...)`: Updates `RomData` with precise mapper mapping, RAM constraints, and mirroring rules [Core/GameDatabase.cpp:214-230]().

```mermaid
graph TD
  FL["iNesLoader::LoadRom"] --> CRC["CRC32::GetCRC"]
  CRC --> DBInit["GameDatabase::InitDatabase"]
  DBInit --> MapLookup["GameDatabase::_gameDatabase.find(romCrc)"]
  MapLookup -->|Found| GI["GameInfo struct"]
  GI --> SetInfo["GameDatabase::SetGameInfo"]
  SetInfo --> RD["RomData.Info.DatabaseInfo"]
```
Sources: `Core/GameDatabase.cpp:1-345`, `Core/GameDatabase.h:1-31`

---

# Page: Special Hardware: FDS, VS System, NSF

# Special Hardware: FDS, VS System, NSF

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/ControlManager.cpp](Core/ControlManager.cpp)
- [Core/ControlManager.h](Core/ControlManager.h)
- [Core/FDS.cpp](Core/FDS.cpp)
- [Core/FDS.h](Core/FDS.h)
- [Core/FdsSystemActionManager.h](Core/FdsSystemActionManager.h)
- [Core/NsfMapper.cpp](Core/NsfMapper.cpp)
- [Core/NsfMapper.h](Core/NsfMapper.h)
- [Core/SystemActionManager.h](Core/SystemActionManager.h)
- [Core/VsControlManager.cpp](Core/VsControlManager.cpp)
- [Core/VsControlManager.h](Core/VsControlManager.h)
- [Core/VsSystem.h](Core/VsSystem.h)
- [Core/VsSystemActionManager.h](Core/VsSystemActionManager.h)
- [GUI.NET/Config/GameDipswitchDefinition.cs](GUI.NET/Config/GameDipswitchDefinition.cs)
- [GUI.NET/Controls/ctrlNsfPlayer.Designer.cs](GUI.NET/Controls/ctrlNsfPlayer.Designer.cs)
- [GUI.NET/Controls/ctrlNsfPlayer.cs](GUI.NET/Controls/ctrlNsfPlayer.cs)
- [GUI.NET/Controls/ctrlNsfPlayer.resx](GUI.NET/Controls/ctrlNsfPlayer.resx)
- [GUI.NET/Dependencies/DipswitchDefinitions.xml](GUI.NET/Dependencies/DipswitchDefinitions.xml)
- [GUI.NET/Forms/Config/frmGameConfig.cs](GUI.NET/Forms/Config/frmGameConfig.cs)
- [Libretro/LibretroMessageManager.h](Libretro/LibretroMessageManager.h)

</details>



## Purpose and Scope
This document details the internal architecture and implementation of special hardware emulation subsystems within Mesen, specifically covering the Famicom Disk System (FDS), the Nintendo VS System arcade architecture (mappers and control managers), and the NSF (NES Sound Format) music player mapper alongside its C# frontend controller.

---

## 1. Famicom Disk System (FDS) Implementation
The Famicom Disk System is implemented via the `FDS` class [Core/FDS.h:12-126] inheriting from `BaseMapper`. It simulates the FDS BIOS ROM, Work RAM, disk drive mechanics, and custom disk-side storage formatting.

### Memory Mapping and Initialization
Upon initialization (`FDS::InitMapper`) [Core/FDS.cpp:11-23], the mapper configures the memory layout:
- **BIOS ROM**: Mapped to `0xE000-0xFFFF` (`PrgMemoryType::PrgRom`) [Core/FDS.cpp:16].
- **Work RAM**: Mapped to `0x6000-0xDFFF` (`PrgMemoryType::WorkRam`, read-write) [Core/FDS.cpp:19].
- **CHR RAM**: 8KB of CHR RAM is allocated (`SelectCHRPage(0, 0)`) [Core/FDS.cpp:21-22].

### Disk Loading, IPS Patching, and Battery Save
Disk images are loaded via `FdsLoader` (`Core/FdsLoader.h`) and managed inside `FDS::InitMapper(RomData &romData)` [Core/FDS.cpp:25-39]. Save data (modified disk sectors) is serialized as an IPS patch through `FDS::CreateIpsPatch()` [Core/FDS.cpp:55-61] and persisted via `BatteryManager` (`Core/FDS.cpp:63-70`).

```mermaid
graph TD
    A["RomData"] -->|"_fdsRawData"| B[FdsLoader]
    B -->|LoadDiskData| C["_fdsDiskSides / _fdsDiskHeaders"]
    D["BatteryManager"] -->|LoadBattery .ips| E[IpsPatcher::PatchBuffer]
    E -->|Patched Data| B
    F["FDS::SaveBattery"] -->|CreateIpsPatch| G[IpsPatcher::CreatePatch]
    G -->|IPS Buffer| D
```
*Sources: [Core/FDS.cpp:11-70]*, [Core/FDS.h:12-126]*

### Auto-Insert and System Action Management
The FDS subsystem includes automated disk-side detection at specific BIOS entry points (`FDS::ReadRAM` intercepting `0xE445`) [Core/FDS.cpp:125-178] and frame-based fast-forwarding during disk loading (`FDS::ProcessAutoDiskInsert`) [Core/FDS.cpp:183-213]. 

User actions such as disk ejection, side insertion, and side switching are orchestrated by `FdsSystemActionManager` [Core/FdsSystemActionManager.h:7-145], which extends `SystemActionManager` [Core/FdsSystemActionManager.h:3-34].

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
      FDS_Mapper["FDS (Core/FDS.cpp)"]
      ActionMgr["FdsSystemActionManager (Core/FdsSystemActionManager.h)"]
      DiskLoader["FdsLoader"]
      Battery["BatteryManager"]
    end
    ActionMgr -->|"InsertDisk(diskNumber)"| FDS_Mapper
    FDS_Mapper -->|"LoadDiskData"| DiskLoader
    FDS_Mapper -->|"SaveBattery"| Battery
```
*Sources: [Core/FDS.cpp:125-213]*, [Core/FdsSystemActionManager.h:7-145]*

---

## 2. Nintendo VS System Control Manager and Mapper
The Nintendo VS System runs arcade hardware variants that feature dual CPUs, custom protection chips, coin insertion counters, and configurable DIP switches.

### VsSystem Mapper Architecture
The `VsSystem` class [Core/VsSystem.h:6-113] manages mapper 99 and dual-system memory routing. It differentiates between Master and Slave CPUs, dynamically assigning PRG and CHR banks (`VsSystem::InitMapper`) [Core/VsSystem.h:16-63]. 

For dual-system configurations (`VsSystem::UpdateMemoryAccess`), shared RAM regions at `0x6000-0x7FFF` are toggled between read-write and no-access based on the `slaveMasterBit` state [Core/VsSystem.h:95-112].

### VsControlManager and Protection Handling
`VsControlManager` [Core/VsControlManager.h:14-70] extends `ControlManager` to handle arcade-specific inputs, coin inputs, and hardware protection algorithms [Core/VsControlManager.cpp:109-156]:
- **DIP Switches**: Read through `0x4016` and `0x4017` bit fields depending on the console master/slave state [Core/VsControlManager.cpp:110-137].
- **Protection Chips**: Implements lookup tables and auto-incrementing protection counters for games such as *TKO Boxing*, *RBI Baseball*, and *Super Xevious* (`VsControlManager::ReadRAM`) [Core/VsControlManager.h:24-44, Core/VsControlManager.cpp:139-155].
- **Controller Remapping**: Swaps controllers or A/B buttons according to `GameInputType` definitions (`VsControlManager::RemapControllerButtons`) [Core/VsControlManager.cpp:55-90].

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
      VS_Mapper["VsSystem (Core/VsSystem.h)"]
      VS_Ctrl["VsControlManager (Core/VsControlManager.cpp)"]
      Base_Ctrl["ControlManager (Core/ControlManager.h)"]
    end
    VS_Ctrl -->|"Inherits"| Base_Ctrl
    VS_Mapper -->|"Updates Memory Access"| VS_Ctrl
    VS_Ctrl -->|"Reads DIP Switches & Protection Data"| VS_Mapper
```
*Sources: [Core/VsSystem.h:6-113]*, [Core/VsControlManager.h:14-70]*, [Core/VsControlManager.cpp:109-196]*

---

## 3. NSF (NES Sound Format) Player and Mapper
The NSF subsystem allows Mesen to function as an NSF music player, combining a specialized execution mapper with a dedicated WinForms user interface frontend.

### NsfMapper Implementation
`NsfMapper` [Core/NsfMapper.h:18-128] inherits from `BaseMapper` and embeds a custom Quietust NSF BIOS (`_nsfBios`) mapped at `0x3F00` [Core/NsfMapper.h:70-87, Core/NsfMapper.cpp:31-33]. 
- **Sound Expansion Chips**: Dynamically instantiates and routes expansion audio modules based on the NSF header (`NsfSoundChips`), including `MMC5Audio`, `Vrc6Audio`, `Vrc7Audio`, `FdsAudio`, `Namco163Audio`, and `Sunsoft5bAudio` [Core/NsfMapper.cpp:24-29, 81-110].
- **IRQ & Play Timers**: Clocks frame counters and triggers initialization or play routines using `NsfIrqType` states (`NsfMapper::TriggerIrq`, `NsfMapper::ClockLengthAndFadeCounters`) [Core/NsfMapper.cpp:155-203].
- **Silence Detection & Fade**: Automatically detects track completion after a configurable silence delay and manages fade-out transitions (`SoundMixer::SetFadeRatio`) [Core/NsfMapper.cpp:180-203].

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
      NSF_Map["NsfMapper (Core/NsfMapper.cpp)"]
      Sound_Mixer["SoundMixer"]
      Chips["Expansion Audio: MMC5Audio, Vrc6Audio, Vrc7Audio, etc."]
    end
    NSF_Map -->|"Routes Audio"| Chips
    Chips -->|"Mixes Output"| Sound_Mixer
    NSF_Map -->|"Silence Detection & Fade Ratio"| Sound_Mixer
```
*Sources: [Core/NsfMapper.h:18-128]*, [Core/NsfMapper.cpp:18-110, 172-203]*

### ctrlNsfPlayer Frontend Controller
The C# graphical interface `ctrlNsfPlayer` [GUI.NET/Controls/ctrlNsfPlayer.cs:15-50] communicates with the emulation core via `InteropEmu` and `NotificationListener` [GUI.NET/Controls/ctrlNsfPlayer.cs:33-50]. 
- Listens to `PpuFrameDone` notifications to update elapsed time, track lengths, active sound chips, and playback states (`ctrlNsfPlayer::UpdateTimeDisplay`) [GUI.NET/Controls/ctrlNsfPlayer.cs:40-47, 154-196].
- Manages user controls for track selection, shuffle/repeat preferences, and volume adjustments [GUI.NET/Controls/ctrlNsfPlayer.cs:108-140, 149-196].

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
      GUI_Player["ctrlNsfPlayer (GUI.NET/Controls/ctrlNsfPlayer.cs)"]
      Notif["InteropEmu::NotificationListener"]
      Interop["InteropEmu DLL Bridge"]
      Core_NSF["NsfMapper (Core/NsfMapper.cpp)"]
    end
    GUI_Player -->|"Listens To"| Notif
    Notif -->|"PpuFrameDone Events"| Interop
    Interop -->|"NsfGetFrameCount / NsfGetHeader"| Core_NSF
```
*Sources: [GUI.NET/Controls/ctrlNsfPlayer.cs:15-50, 154-196]*

---

# Page: Input Devices and Control Manager

# Input Devices and Control Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/BandaiHyperShot.h](Core/BandaiHyperShot.h)
- [Core/BarcodeBattlerReader.h](Core/BarcodeBattlerReader.h)
- [Core/BaseControlDevice.cpp](Core/BaseControlDevice.cpp)
- [Core/BaseControlDevice.h](Core/BaseControlDevice.h)
- [Core/ControlManager.cpp](Core/ControlManager.cpp)
- [Core/ControlManager.h](Core/ControlManager.h)
- [Core/DatachBarcodeReader.h](Core/DatachBarcodeReader.h)
- [Core/FamilyBasicDataRecorder.h](Core/FamilyBasicDataRecorder.h)
- [Core/FourScore.h](Core/FourScore.h)
- [Core/HoriTrack.h](Core/HoriTrack.h)
- [Core/JissenMahjongController.h](Core/JissenMahjongController.h)
- [Core/PachinkoController.h](Core/PachinkoController.h)
- [Core/PartyTap.h](Core/PartyTap.h)
- [Core/PowerPad.h](Core/PowerPad.h)
- [Core/SnesController.h](Core/SnesController.h)
- [Core/SnesMouse.h](Core/SnesMouse.h)
- [Core/StandardController.h](Core/StandardController.h)
- [Core/SuborMouse.h](Core/SuborMouse.h)
- [Core/VsControlManager.cpp](Core/VsControlManager.cpp)
- [Core/VsControlManager.h](Core/VsControlManager.h)
- [Core/VsSystem.h](Core/VsSystem.h)
- [Core/VsZapper.h](Core/VsZapper.h)
- [Core/Zapper.h](Core/Zapper.h)
- [GUI.NET/Config/GameDipswitchDefinition.cs](GUI.NET/Config/GameDipswitchDefinition.cs)
- [GUI.NET/Controls/ctrlRenderer.Designer.cs](GUI.NET/Controls/ctrlRenderer.Designer.cs)
- [GUI.NET/Controls/ctrlRenderer.cs](GUI.NET/Controls/ctrlRenderer.cs)
- [GUI.NET/Controls/ctrlRenderer.resx](GUI.NET/Controls/ctrlRenderer.resx)
- [GUI.NET/Dependencies/DipswitchDefinitions.xml](GUI.NET/Dependencies/DipswitchDefinitions.xml)
- [GUI.NET/Forms/Config/frmGameConfig.cs](GUI.NET/Forms/Config/frmGameConfig.cs)
- [PGOHelper/PGOHelper.cpp](PGOHelper/PGOHelper.cpp)
- [TestHelper/TestHelper.cpp](TestHelper/TestHelper.cpp)

</details>



## Purpose and Scope
This page details the input subsystem of Mesen, which manages NES and Famicom controller polling, expansion port devices, specialized controllers (such as the Zapper, Arkanoid controller, and data recorders), and the bridge between frontend user input and core emulation loops. The control architecture centers around `ControlManager` [Core/ControlManager.h:18-83] and the `BaseControlDevice` class hierarchy [Core/BaseControlDevice.h](), handling memory-mapped I/O registers (`0x4016` and `0x4017`) and serializing input state for emulation accuracy and movie recording.

Sources: `[Core/ControlManager.h:18-83]`, `[Core/ControlManager.cpp:1-166]()`

---

## Control Manager Architecture & Polling
The `ControlManager` class orchestrates up to four controller ports (supporting accessories like the Four Score adapter) and expansion devices. It implements `IMemoryHandler` to intercept CPU reads and writes to memory addresses `0x4016` and `0x4017`, which correspond to the standard NES input polling registers.

### Memory-Mapped I/O Routing
- **`0x4016` (Read)**: Polls Controller 1 state (and provides microphone or extended data depending on system type).
- **`0x4017` (Read)**: Polls Controller 2 state (and Controller 3/4 when Four Score is enabled).
- **`0x4016` (Write)**: Controls the strobe signal (`_strobe`), latching the current button states into the shift registers of all connected devices.

```mermaid
graph TD
    CPUCpu["CPU Execution Loop"] -->|Read/Write 0x4016-0x4017| CMManager["ControlManager"]
    CMManager -->|ReadRAM / WriteRAM| BCDDevice["BaseControlDevice"]
    BCDDevice -->|StrobeProcessRead / Write| STController["StandardController"]
    CMManager -->|GetControllerType| CESettings["EmulationSettings"]
    
    subgraph "Code Entity Space"
        CPUCpu
        CMManager
        BCDDevice
        STController
        CESettings
    end
```
*Diagram 1: Natural Language to Code Entity Space mapping for the CPU input polling cycle.*

Sources: `[Core/ControlManager.h:18-83]`, `[Core/ControlManager.cpp:76-116]()`

---

## Control Device Abstraction Hierarchy
All input devices derive from `BaseControlDevice` [Core/BaseControlDevice.h](). This abstract base class manages synchronization locks (`_stateLock`), strobe behavior (`StrobeProcessRead`, `StrobeProcessWrite`), and string/raw state conversions used by netplay, movies, and debugging scripts.

### Concrete Device Types
`ControlManager::CreateControllerDevice` and `ControlManager::CreateExpansionDevice` instantiate concrete control devices based on emulation configurations [Core/ControlManager.cpp:118-165]():
* **`StandardController`**: Standard NES/Famicom gamepad supporting D-Pad, Select, Start, B, A, Turbo speeds, and microphone bits [Core/StandardController.h:82-88].
* **`Zapper` / `VsZapper`**: Light gun devices tracking screen coordinates and trigger state.
* **`PowerPad` / `FamilyMatTrainer`**: Floor mat input devices mapping a grid of touch sensors.
* **`FamilyBasicKeyboard` / `SuborKeyboard`**: Full keyboard expansion devices for Famicom educational software.
* **`FamilyBasicDataRecorder`**: Emulates the Famicom Data Recorder cassette interface, streaming binary data over audio input channels (`0x4016`) [Core/FamilyBasicDataRecorder.h:115-129].

```mermaid
graph TD
    Snapshotable["Snapshotable"] --> ControlManager
    IMemoryHandler["IMemoryHandler"] --> ControlManager
    ControlManager -->|Manages| BaseControlDevice
    BaseControlDevice --> StandardController
    BaseControlDevice --> Zapper
    BaseControlDevice --> PowerPad
    BaseControlDevice --> FamilyBasicKeyboard
    BaseControlDevice --> FamilyBasicDataRecorder
    
    subgraph "Control Device Code Entities"
        ControlManager
        BaseControlDevice
        StandardController
        Zapper
        PowerPad
        FamilyBasicKeyboard
        FamilyBasicDataRecorder
    end
```
*Diagram 2: Class inheritance and composition hierarchy for input management.*

Sources: `[Core/ControlManager.cpp:118-165]`, `[Core/StandardController.h:6-138]`, `[Core/FamilyBasicDataRecorder.h:8-142]()`

---

## Frontend Input Bridge and Key Manager
The frontend passes user interactions down to the core via platform-independent interop methods and the `KeyManager` abstraction.

### Frontend Mouse & Keyboard Handling
In the Windows .NET frontend, `ctrlRenderer` translates WinForms mouse events (such as clicks and movements over the rendering surface) into emulated key codes and coordinates using `InteropEmu` [GUI.NET/Controls/ctrlRenderer.cs:38-66]():
* Left, right, and middle mouse buttons are mapped to internal button codes (`0x200`, `0x201`, `0x202`) [GUI.NET/Controls/ctrlRenderer.cs:16-18].
* Mouse coordinates are normalized and sent via `InteropEmu.SetMousePosition` [GUI.NET/Controls/ctrlRenderer.cs:53-59].

```mermaid
graph LR
    WinFormsUI["ctrlRenderer.cs"] -->|SetKeyState / SetMousePosition| InteropLayer["InteropEmu"]
    InteropLayer -->|Query KeyState| KeyManager["KeyManager"]
    KeyManager -->|IsKeyPressed| BaseDev["BaseControlDevice.SetPressedState"]
    BaseDev -->|SetBit / ClearBit| ControlState["ControlDeviceState"]

    subgraph "Bridge and Core Flow"
        WinFormsUI
        InteropLayer
        KeyManager
        BaseDev
        ControlState
    end
```
*Diagram 3: Data flow from frontend user interactions down to core control device state updates.*

Sources: `[GUI.NET/Controls/ctrlRenderer.cs:16-67]`, `[Core/BaseControlDevice.cpp:216-226]()`

---

## Special System Input Managers (`VsControlManager`)
For arcade conversion systems (VS System), `VsControlManager` overrides standard input behavior to handle coin insertion, service buttons, and dip switch configurations [Core/VsControlManager.cpp:7-14](). It also manages dual-console synchronization for `VsDualSystem` cabinets, forwarding control states and IRQ signals between master and slave instances [Core/VsControlManager.cpp:101-106, 178-196].

Sources: `[Core/VsControlManager.cpp:7-202]()`

---

# Page: Video Pipeline and Filters

# Video Pipeline and Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/BaseVideoFilter.cpp](Core/BaseVideoFilter.cpp)
- [Core/BaseVideoFilter.h](Core/BaseVideoFilter.h)
- [Core/BisqwitNtscFilter.cpp](Core/BisqwitNtscFilter.cpp)
- [Core/BisqwitNtscFilter.h](Core/BisqwitNtscFilter.h)
- [Core/HdBuilderPpu.h](Core/HdBuilderPpu.h)
- [Core/HdData.h](Core/HdData.h)
- [Core/HdNesPack.cpp](Core/HdNesPack.cpp)
- [Core/HdNesPack.h](Core/HdNesPack.h)
- [Core/HdPackBuilder.cpp](Core/HdPackBuilder.cpp)
- [Core/HdPackBuilder.h](Core/HdPackBuilder.h)
- [Core/HdPackConditions.h](Core/HdPackConditions.h)
- [Core/HdPackLoader.cpp](Core/HdPackLoader.cpp)
- [Core/HdPackLoader.h](Core/HdPackLoader.h)
- [Core/HdPpu.cpp](Core/HdPpu.cpp)
- [Core/HdPpu.h](Core/HdPpu.h)
- [Core/HdVideoFilter.cpp](Core/HdVideoFilter.cpp)
- [Core/NtscFilter.cpp](Core/NtscFilter.cpp)
- [Core/NtscFilter.h](Core/NtscFilter.h)
- [Core/ScaleFilter.cpp](Core/ScaleFilter.cpp)
- [Core/ScaleFilter.h](Core/ScaleFilter.h)
- [Core/VideoDecoder.cpp](Core/VideoDecoder.cpp)
- [Core/VideoDecoder.h](Core/VideoDecoder.h)
- [Docs/content/hdpacks/_index.md](Docs/content/hdpacks/_index.md)
- [GUI.NET/Debugger/Controls/ctrlColorPicker.cs](GUI.NET/Debugger/Controls/ctrlColorPicker.cs)
- [GUI.NET/Debugger/Controls/ctrlEventViewerListView.cs](GUI.NET/Debugger/Controls/ctrlEventViewerListView.cs)
- [GUI.NET/Debugger/HdPackCopyHelper.cs](GUI.NET/Debugger/HdPackCopyHelper.cs)
- [Utilities/PNGHelper.cpp](Utilities/PNGHelper.cpp)
- [Utilities/PNGHelper.h](Utilities/PNGHelper.h)
- [Utilities/nes_ntsc.h](Utilities/nes_ntsc.h)

</details>



## Purpose and Scope
This page documents Mesen's video processing pipeline, filter architecture, scaling algorithms, and high-definition (HD) pack subsystem. It covers how raw PPU color data is transformed, filtered, scaled, and dispatched to rendering output devices or platform frontends.

---

## 1. Video Pipeline Architecture and VideoDecoder

The `VideoDecoder` class manages the asynchronous decoding of PPU output buffers into full ARGB frames. It handles multithreaded rendering execution via a dedicated decode thread, coordinates screen sizing, rotation, and aspect ratio calculations, and passes processed frames to the rewind manager or video renderer (`[Core/VideoDecoder.cpp:21-33]`, `[Core/VideoDecoder.cpp:96-137]`, `[Core/VideoDecoder.cpp:139-153]`).

```mermaid
graph TD
    subgraph "Core Execution Space"
        A["PPU::SendFrame"] --> B["VideoDecoder::UpdateFrame"]
        B --> C["AutoResetEvent::_waitForFrame.Signal"]
    end

    subgraph "Video Decoder Thread"
        C --> D["VideoDecoder::DecodeThread"]
        D --> E["VideoDecoder::DecodeFrame"]
        E --> F["VideoDecoder::UpdateVideoFilter"]
        F --> G["BaseVideoFilter::SendFrame"]
    end

    subgraph "Post-Processing and Output"
        G --> H["RotateFilter::ApplyFilter"]
        H --> I["ScaleFilter::ApplyFilter"]
        I --> J["RewindManager::SendFrame"]
    end

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Sources: [Core/VideoDecoder.cpp:21-202](), [Core/VideoDecoder.h:26-76]()*

`BaseVideoFilter` serves as the abstract base class for all video filters (`[Core/BaseVideoFilter.cpp:11-24]`). It manages buffer allocation, overscan dimensions, and thread synchronization via `SimpleLock`. The core pipeline calls `SendFrame` on the active filter, which updates internal buffers, executes `OnBeforeApplyFilter()`, and delegates to concrete filter implementations (`[Core/BaseVideoFilter.cpp:55-65]`).

---

## 2. Standard and NTSC Video Filters

Mesen provides several concrete implementations of `BaseVideoFilter`:

* **`DefaultVideoFilter`**: Performs direct color lookup from the internal PPU palette to RGB without temporal artifacts.
* **`RawVideoFilter`**: Exposes raw PPU color indices for debugging and analysis.
* **`NtscFilter`**: Integrates the `nes_ntsc` library to simulate composite/S-Video signal artifacts, color bleeding, artifacts, and scanlines (`[Core/NtscFilter.cpp:7-13]`). It initializes an `nes_ntsc_setup_t` structure based on user-configured picture settings (hue, saturation, brightness, contrast, sharpness, resolution, gamma) and blits raw PPU rows (`[Core/NtscFilter.cpp:40-89]`, `[Core/NtscFilter.cpp:91-95]`).
* **`BisqwitNtscFilter`**: Implements Bisqwit's NTSC filter algorithm with configurable resolution scaling factors (full, half, or quarter resolution) (`[Core/VideoDecoder.cpp:73-75]`).

```mermaid
graph TD
    subgraph "Filter Selection"
        VD["VideoDecoder::UpdateVideoFilter"] -->|VideoFilterType::NTSC| NF["NtscFilter"]
        VD -->|VideoFilterType::BisqwitNtsc| BF["BisqwitNtscFilter"]
        VD -->|Default / Scaler| DF["DefaultVideoFilter"]
    end

    subgraph "Execution Pipeline"
        NF -->|nes_ntsc_blit| NB["_ntscBuffer"]
        NB --> NFA["NtscFilter::GenerateArgbFrame"]
        DF --> AB["BaseVideoFilter::_outputBuffer"]
    end

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Sources: [Core/VideoDecoder.cpp:61-94](), [Core/NtscFilter.cpp:40-96]()*

---

## 3. Scalers and Post-Processing Filters

When a scaling filter or post-processing filter is selected, `ScaleFilter` (`[Core/ScaleFilter.cpp]`) and `RotateFilter` (`[Core/RotateFilter.cpp]`) operate on the output buffer downstream of the primary video filter.

Supported scaling algorithms include:
* **HQX** (`hqx`): High-quality magnification engine preserving sharp edges.
* **xBRZ** (`xbrz::scale`) (`[Core/HdPackBuilder.cpp:181-183]`): High-quality rule-based scaling designed for pixel art.
* **Scale2x / Scale3x / Scale4x** (`scale`) (`[Core/HdPackBuilder.cpp:165-167]`): Fast pixel-art scaling algorithms.
* **2xSaI, Super2xSaI, SuperEagle** (`[Core/HdPackBuilder.cpp:169-180]`): Smooth scaling algorithms interpolating sub-pixel colors.
* **Prescale**: Direct nearest-neighbor expansion.

---

## 4. HD Packs Subsystem

The HD Packs subsystem allows games to replace original PPU graphics and audio with high-resolution PNG assets and custom tile replacement rules defined in a `hires.txt` file (`[Docs/content/hdpacks/_index.md:7-39]`).

### Key Components

* **`HdPackLoader`**: Parses `hires.txt` definition files, loads ZIP/HDN package archives or loose folder structures, and extracts assets (`[Core/HdPackLoader.cpp:20-63]`, `[Core/HdPackLoader.cpp:125-204]`).
* **`HdNesPack`**: Evaluates conditions during PPU rendering, manages tile caching, applies brightness adjustments, blends alpha channels, and renders high-definition background and sprite layers (`[Core/HdNesPack.cpp:22-51]`, `[Core/HdNesPack.cpp:84-141]`, `[Core/HdNesPack.h:7-64]`).
* **`HdData.h`**: Defines core data structures like `HdTileKey`, `HdPpuTileInfo`, `HdPpuPixelInfo`, and `HdScreenInfo` that track PPU state per pixel for conditional matching (`[Core/HdData.h:7-142]`).
* **`HdPackBuilder`**: Records gameplay, categorizes tiles by CHR bank and palette, applies scaling filters, and outputs PNG tile sheets and `hires.txt` files (`[Core/HdPackBuilder.cpp:20-46]`, `[Core/HdPackBuilder.cpp:98-142]`, `[Core/HdPackBuilder.cpp:144-187]`).

```mermaid
graph TD
    subgraph "HD Pack Initialization"
        ROM["VirtualFile (ROM)"] --> HPL["HdPackLoader::InitializeLoader"]
        HPL --> LDEF["HdPackLoader::LoadPack (hires.txt)"]
        LDEF --> HPD["HdPackData"]
    end

    subgraph "Runtime Rendering"
        HPPU["HdPpu::SendFrame"] --> HNP["HdNesPack::Process"]
        HNP --> GT["HdNesPack::GetMatchingTile"]
        GT --> DT["HdNesPack::DrawTile"]
        DT --> OUT["Output Buffer (ARGB)"]
    end

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Sources: [Core/HdPackLoader.cpp:20-204](), [Core/HdNesPack.cpp:84-141](), [Core/HdData.h:114-142]()*

---

# Page: Movies, Netplay and Cheats

# Movies, Netplay and Cheats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/BizhawkMovie.cpp](Core/BizhawkMovie.cpp)
- [Core/BizhawkMovie.h](Core/BizhawkMovie.h)
- [Core/CheatManager.cpp](Core/CheatManager.cpp)
- [Core/CheatManager.h](Core/CheatManager.h)
- [Core/ClientConnectionData.h](Core/ClientConnectionData.h)
- [Core/FceuxMovie.cpp](Core/FceuxMovie.cpp)
- [Core/GameClient.cpp](Core/GameClient.cpp)
- [Core/GameClient.h](Core/GameClient.h)
- [Core/GameClientConnection.cpp](Core/GameClientConnection.cpp)
- [Core/GameClientConnection.h](Core/GameClientConnection.h)
- [Core/GameConnection.cpp](Core/GameConnection.cpp)
- [Core/GameConnection.h](Core/GameConnection.h)
- [Core/GameServer.cpp](Core/GameServer.cpp)
- [Core/GameServer.h](Core/GameServer.h)
- [Core/GameServerConnection.cpp](Core/GameServerConnection.cpp)
- [Core/GameServerConnection.h](Core/GameServerConnection.h)
- [Core/HandShakeMessage.h](Core/HandShakeMessage.h)
- [Core/HistoryViewer.cpp](Core/HistoryViewer.cpp)
- [Core/HistoryViewer.h](Core/HistoryViewer.h)
- [Core/IMessageManager.h](Core/IMessageManager.h)
- [Core/INotificationListener.h](Core/INotificationListener.h)
- [Core/MesenMovie.cpp](Core/MesenMovie.cpp)
- [Core/MesenMovie.h](Core/MesenMovie.h)
- [Core/MessageType.h](Core/MessageType.h)
- [Core/MovieRecorder.cpp](Core/MovieRecorder.cpp)
- [Core/MovieRecorder.h](Core/MovieRecorder.h)
- [Core/NetMessage.h](Core/NetMessage.h)
- [Core/SaveStateMessage.h](Core/SaveStateMessage.h)
- [GUI.NET/Config/CheatInfo.cs](GUI.NET/Config/CheatInfo.cs)
- [GUI.NET/Controls/ctrlTrackbar.Designer.cs](GUI.NET/Controls/ctrlTrackbar.Designer.cs)
- [GUI.NET/Forms/BaseConfigForm.cs](GUI.NET/Forms/BaseConfigForm.cs)
- [GUI.NET/Forms/BaseForm.cs](GUI.NET/Forms/BaseForm.cs)
- [GUI.NET/Forms/BaseInputForm.cs](GUI.NET/Forms/BaseInputForm.cs)
- [GUI.NET/Forms/Cheats/frmCheat.Designer.cs](GUI.NET/Forms/Cheats/frmCheat.Designer.cs)
- [GUI.NET/Forms/Cheats/frmCheat.cs](GUI.NET/Forms/Cheats/frmCheat.cs)
- [GUI.NET/Forms/Cheats/frmCheat.resx](GUI.NET/Forms/Cheats/frmCheat.resx)
- [GUI.NET/Forms/Cheats/frmCheatList.Designer.cs](GUI.NET/Forms/Cheats/frmCheatList.Designer.cs)
- [GUI.NET/Forms/Cheats/frmCheatList.cs](GUI.NET/Forms/Cheats/frmCheatList.cs)
- [GUI.NET/Forms/Cheats/frmCheatList.resx](GUI.NET/Forms/Cheats/frmCheatList.resx)
- [GUI.NET/Forms/EntityBinder.cs](GUI.NET/Forms/EntityBinder.cs)
- [GUI.NET/Forms/frmHistoryViewer.Designer.cs](GUI.NET/Forms/frmHistoryViewer.Designer.cs)
- [GUI.NET/Forms/frmHistoryViewer.cs](GUI.NET/Forms/frmHistoryViewer.cs)
- [Utilities/Socket.cpp](Utilities/Socket.cpp)

</details>



## Purpose and Scope
This document details the technical implementation of Mesen's auxiliary gameplay subsystems: movie recording and playback across multiple formats (`.mmo`, `.fm2`, `.bk2`), the TCP/IP-based Netplay client and server protocol for synchronized multiplayer, the Cheat Manager supporting Game Genie, Pro Action Replay, and custom memory patch operations, and the History Viewer for session tracking.

Sources:
- `Core/MovieRecorder.cpp:1-67`
- `Core/GameServerConnection.cpp:1-30`
- `Core/CheatManager.cpp:1-16`

---

## 1. Movie Recording and Playback Subsystem
Mesen supports recording and playback of game inputs and state data using a modular design. Movies are stored as ZIP archives containing configuration details (`GameSettings.txt`), input logs (`Input.txt`), optional initial save states (`SaveState.mst`), and patch data (`PatchData.dat`).

### Core Classes and Data Flow
- **`MovieRecorder`**: Implements `IInputRecorder` to capture controller states during emulation loops. It packages the ROM metadata, initial RAM power-on state, DIP switches, cheats, and compressed input buffers into a structured ZIP file via `ZipWriter` [Core/MovieRecorder.cpp:27-67]().
- **`MesenMovie`**: Implements `IInputProvider` to feed playback data back into the `ControlManager` frame by frame [Core/MesenMovie.cpp:44-60](). It parses `GameSettings.txt` to align emulation parameters (region, console type, controller types) [Core/MesenMovie.cpp:165-185]() and loads internal save states (`SaveState.mst`) [Core/MesenMovie.cpp:137-145]().
- **`BizhawkMovie` / `FceuxMovie`**: Compatibility layers designed to interpret foreign movie formats (`.bk2` and `.fm2` respectively), mapping external input frame logs and system action triggers (such as power/reset buttons or FDS disk flipping) to Mesen's internal device framework [Core/BizhawkMovie.cpp:39-99]().

```mermaid
graph TD
    User["frmMain / UI"] -->|RecordMovieOptions| MovieRecorder["MovieRecorder::Record"]
    MovieRecorder -->|ZipWriter| ZipArchive["Movie Archive (.mmo)"]
    ZipArchive -->|ZipReader| MesenMovie["MesenMovie::Play"]
    MesenMovie -->|IInputProvider| ControlManager["ControlManager"]
    ControlManager -->|SetInput| Console["Console Emulation Loop"]

    subgraph "Movie Archive Components"
        GS["GameSettings.txt"]
        INP["Input.txt"]
        SS["SaveState.mst"]
    end
    MesenMovie -.-> GS
    MesenMovie -.-> INP
    MesenMovie -.-> SS
```
Sources:
- `Core/MovieRecorder.cpp:27-67`
- `Core/MesenMovie.cpp:44-152`
- `Core/BizhawkMovie.cpp:39-99`

---

## 2. Netplay Client/Server Protocol
Mesen's netplay architecture uses a TCP socket server-client topology to synchronize inputs across multiple emulator instances. The host acts as the definitive state arbiter, while clients stream raw controller states and buffer incoming frames.

### Protocol and Synchronization Architecture
- **`GameServer` / `GameServerConnection`**: Manages incoming client connections, validates SHA-1/CRC32 rom hashes, issues challenge salts for password authentication (`HandShakeMessage`), and serializes game information and save states to newly connected clients [Core/GameServerConnection.cpp:24-67]().
- **`GameClient` / `GameClientConnection`**: Connects to the host, processes incoming `GameInformationMessage` and `SaveStateMessage` payloads, pauses the local `Console` to unpack remote states, and manages an input queue (`_inputData`) with dynamic queue resizing (`_minimumQueueSize`) to prevent desynchronization while minimizing lag [Core/GameClientConnection.cpp:74-137]().
- **`IInputProvider` Integration**: During Netplay, `GameClientConnection` acts as an input provider, blocking execution via `AutoResetEvent` (`_waitForInput`) until the expected frame input data arrives from the server [Core/GameClientConnection.cpp:175-208](). If buffers grow excessively large, emulation speed is temporarily forced to maximum (`EmulationFlags::ForceMaxSpeed`) to catch up [Core/GameClientConnection.cpp:197-203]().

```mermaid
graph TD
    Client["GameClientConnection"] -->|HandShakeMessage| Server["GameServerConnection"]
    Server -->|ServerInformationMessage| Client
    Server -->|GameInformationMessage + SaveStateMessage| Client
    Client -->|InputDataMessage| Server
    Server -->|MovieDataMessage| Client
    
    subgraph "Execution Synchronization"
        ClientInput["GameClientConnection::SetInput"] --> WaitEvent["AutoResetEvent::_waitForInput"]
        WaitEvent -->|Buffer Ready| Emulate["Console::RunFrame"]
    end
```
Sources:
- `Core/GameClientConnection.cpp:22-208`
- `Core/GameServerConnection.cpp:24-164`
- `Core/GameClientConnection.h:14-35`

---

## 3. Cheat Manager and UI
The Cheat Manager intercepts memory reads/writes during core execution to inject modified values, supporting Game Genie, Pro Action Replay (PAR), and custom direct memory patches.

### Core Implementation
- **`CheatManager`**: Maintains two lookup structures: `_relativeCheatCodes` (an array indexed by 16-bit address for fast lookup) and `_absoluteCheatCodes` (vector mapping cartridge ROM offsets via `BaseMapper::ToAbsoluteAddress`) [Core/CheatManager.cpp:13-16](), [Core/CheatManager.cpp:149-174]().
- **Code Decoders**: 
  - `GetGGCodeInfo`: Decodes variable-length (6 or 8 character) Game Genie alphanumeric strings into address, override value, and optional compare value fields using bit permutation arrays [Core/CheatManager.cpp:28-53]().
  - `GetPARCodeInfo`: Decodes 8-digit Pro Action Replay hexadecimal codes using XOR masking keys and bit shift vectors [Core/CheatManager.cpp:55-85]().
- **`frmCheat` / `EntityBinder`**: The WinForms frontend utilizes `EntityBinder` to bind properties from `CheatInfo` directly to UI components (`txtGameGenie`, `txtAddress`, `txtValue`), validating inputs dynamically through `BaseConfigForm` event loops [GUI.NET/Forms/Cheats/frmCheat.cs:24-49](), [GUI.NET/Forms/EntityBinder.cs:31-60]().

```mermaid
graph TD
    CheatUI["frmCheat"] -->|CheatInfo Binding| EntityBinder["EntityBinder"]
    EntityBinder -->|SetCheats| CheatManager["CheatManager::SetCheats"]
    CheatManager -->|AddCode| Storage["_relativeCheatCodes / _absoluteCheatCodes"]
    
    CpuRead["MemoryManager / CPU Read"] -->|ApplyCodes| CheatManager
    CheatManager -->|Override Value| EmulationCore["NES Bus"]
```
Sources:
- `Core/CheatManager.cpp:9-174`
- `GUI.NET/Forms/Cheats/frmCheat.cs:24-50`
- `GUI.NET/Forms/EntityBinder.cs:31-60`

---

## 4. History Viewer
The History Viewer subsystem records temporal states, rewinds, and execution markers to allow users to navigate through past emulation states.

### Implementation Details
- **`HistoryViewer` (Core)**: Coordinates state capture intervals, managing memory snapshots and delta compressions to support interactive rewind and timeline traversal.
- **`frmHistoryViewer` (GUI.NET)**: Provides a visual timeline interface interacting with the underlying core via the interop layer to preview and restore historical execution nodes.

Sources:
- `GUI.NET/Forms/frmHistoryViewer.cs:1-20`
- `Core/HistoryViewer.cpp:1-30`

---

# Page: Windows GUI Frontend (GUI.NET)

# Windows GUI Frontend (GUI.NET)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/EmulationSettings.h](Core/EmulationSettings.h)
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
- [GUI.NET/GUI.NET.csproj](GUI.NET/GUI.NET.csproj)
- [GUI.NET/InteropEmu.cs](GUI.NET/InteropEmu.cs)
- [GUI.NET/Properties/Resources.Designer.cs](GUI.NET/Properties/Resources.Designer.cs)
- [GUI.NET/Properties/Resources.resx](GUI.NET/Properties/Resources.resx)

</details>



## Purpose and Scope
The `GUI.NET` project (`[GUI.NET/GUI.NET.csproj]()`) is a C# Windows Forms application that serves as the primary graphical user interface and frontend for the Mesen emulator on Windows. It manages application lifecycle, window orchestration, configuration dialogs, input binding, localization, and bridges user interactions to the native C++ emulation core via an explicit P/Invoke boundary.

This page provides a high-level overview of the WinForms frontend architecture. For detailed technical information, refer to the child pages linked throughout this document.

---

## Architecture Overview

The frontend architecture separates window management, P/Invoke interop, configuration state, and localization resources into distinct layers.

```mermaid
graph TD
    frmMain["frmMainClass"/.GUI.NET/Forms/frmMain.cs./] --> InteropEmu["InteropEmuClass"/.GUI.NET/InteropEmu.cs./]
    InteropEmu --> MesenCore["MesenCoreDLL"/.GUI.NET/InteropEmu.cs./]
    ConfigForms["ConfigFormsNamespace"/.GUI.NET/Forms/Config./] --> ConfigManager["ConfigManagerClass"/.GUI.NET/Config/./]
    ConfigManager --> EmulationSettings["EmulationSettingsHeader"/.Core/EmulationSettings.h./]
    ResourceFiles["ResourceXmlFiles"/.GUI.NET/Dependencies/resources.en.xml./] --> ResourceHelper["ResourceHelperClass"/.GUI.NET/ResourceHelper.cs./]
```
*Sources: `[GUI.NET/GUI.NET.csproj](), [GUI.NET/Forms/frmMain.cs:1-110](), [GUI.NET/InteropEmu.cs:1-25](), [Core/EmulationSettings.h:1-20]()`*

---

## 3.1 Main Window and Startup
The entry point initializes the application environment, processes command-line switches (`/novideo`, `/noaudio`, `/debugger`, etc.), and launches `frmMain` (`[GUI.NET/Forms/frmMain.cs:72-107]()`). `frmMain` acts as the core container, housing the rendering surface control (`ctrlRenderer`), the NSF audio player (`ctrlNsfPlayer`), and recent game history (`ctrlRecentGames`) (`[GUI.NET/Forms/frmMain.Designer.cs:35-44]()`). Menu actions are structured across partial classes handling File, Game options, emulation speed, video filters, tools, and debugging integration.

For details, see [Main Window and Startup](#3.1).
*Sources: `[GUI.NET/Forms/frmMain.cs:72-210](), [GUI.NET/Forms/frmMain.Designer.cs:30-122]()`*

---

## 3.2 Interop Layer (InteropEmu and InteropDLL)
Managed-to-unmanaged communication occurs via `InteropEmu.cs` (`[GUI.NET/InteropEmu.cs:1-25]()`), which defines the P/Invoke signatures targeting `MesenCore.dll`. It exposes unmanaged console lifecycle functions (`InitializeEmu`, `LoadROM`, `Run`, `Pause`), input routing (`SetControllerType`, `SetControllerKeys`), and debugging primitives to the C# frontend.

For details, see [Interop Layer (InteropEmu and InteropDLL)](#3.2).
*Sources: `[GUI.NET/InteropEmu.cs:1-93]()`*

---

## 3.3 Configuration Dialogs and Settings
Configuration management centers around `ConfigManager` and associated settings classes that map user preferences to the core's `EmulationSettings` flags and structures (`[Core/EmulationSettings.h:12-105]()`). Dedicated modal dialogs provide interfaces for configuring video filters, audio effects, input mappings, emulation accuracy flags, and general preferences.

For details, see [Configuration Dialogs and Settings](#3.3).
*Sources: `[Core/EmulationSettings.h:12-105]()`*

---

## 3.4 Localization and Resources
Localization is driven by XML language files (`resources.*.xml`) located in the dependencies structure (`[GUI.NET/Dependencies/resources.en.xml:1-15]`, `[GUI.NET/Dependencies/resources.ja.xml:1-15]`). `ResourceHelper` and `ResourceManager` parse these files at runtime to populate form controls, menus, and status strings according to the selected display language.

```mermaid
graph TD
    LangEn["EnglishXml"/.GUI.NET/Dependencies/resources.en.xml./] --> ResHelper["ResourceHelper"/.GUI.NET/ResourceHelper.cs./]
    LangJa["JapaneseXml"/.GUI.NET/Dependencies/resources.ja.xml./] --> ResHelper
    ResHelper --> WinForms["frmMainInstance"/.GUI.NET/Forms/frmMain.cs./]
```
*Sources: `[GUI.NET/Dependencies/resources.en.xml:1-20](), [GUI.NET/Dependencies/resources.ja.xml:1-20](), [GUI.NET/Forms/frmMain.cs:194-200]()`*

For details, see [Localization and Resources](#3.4).
*Sources: `[GUI.NET/Dependencies/resources.en.xml:1-20](), [GUI.NET/Dependencies/resources.ja.xml:1-20]()`*

---

# Page: Main Window and Startup

# Main Window and Startup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/EmulationSettings.h](Core/EmulationSettings.h)
- [GUI.NET/Config/ConfigManager.cs](GUI.NET/Config/ConfigManager.cs)
- [GUI.NET/Controls/BaseControl.cs](GUI.NET/Controls/BaseControl.cs)
- [GUI.NET/Controls/ctrlRecentGame.Designer.cs](GUI.NET/Controls/ctrlRecentGame.Designer.cs)
- [GUI.NET/Controls/ctrlRecentGame.cs](GUI.NET/Controls/ctrlRecentGame.cs)
- [GUI.NET/Controls/ctrlRecentGame.resx](GUI.NET/Controls/ctrlRecentGame.resx)
- [GUI.NET/Controls/ctrlRecentGames.Designer.cs](GUI.NET/Controls/ctrlRecentGames.Designer.cs)
- [GUI.NET/Controls/ctrlRecentGames.cs](GUI.NET/Controls/ctrlRecentGames.cs)
- [GUI.NET/Controls/ctrlRecentGames.resx](GUI.NET/Controls/ctrlRecentGames.resx)
- [GUI.NET/CursorManager.cs](GUI.NET/CursorManager.cs)
- [GUI.NET/Dependencies/resources.ca.xml](GUI.NET/Dependencies/resources.ca.xml)
- [GUI.NET/Dependencies/resources.en.xml](GUI.NET/Dependencies/resources.en.xml)
- [GUI.NET/Dependencies/resources.es.xml](GUI.NET/Dependencies/resources.es.xml)
- [GUI.NET/Dependencies/resources.fr.xml](GUI.NET/Dependencies/resources.fr.xml)
- [GUI.NET/Dependencies/resources.ja.xml](GUI.NET/Dependencies/resources.ja.xml)
- [GUI.NET/Dependencies/resources.pt.xml](GUI.NET/Dependencies/resources.pt.xml)
- [GUI.NET/Dependencies/resources.ru.xml](GUI.NET/Dependencies/resources.ru.xml)
- [GUI.NET/Dependencies/resources.uk.xml](GUI.NET/Dependencies/resources.uk.xml)
- [GUI.NET/Forms/frmConfigWizard.cs](GUI.NET/Forms/frmConfigWizard.cs)
- [GUI.NET/Forms/frmMain.Designer.cs](GUI.NET/Forms/frmMain.Designer.cs)
- [GUI.NET/Forms/frmMain.File.cs](GUI.NET/Forms/frmMain.File.cs)
- [GUI.NET/Forms/frmMain.Help.cs](GUI.NET/Forms/frmMain.Help.cs)
- [GUI.NET/Forms/frmMain.Options.cs](GUI.NET/Forms/frmMain.Options.cs)
- [GUI.NET/Forms/frmMain.Tools.cs](GUI.NET/Forms/frmMain.Tools.cs)
- [GUI.NET/Forms/frmMain.cs](GUI.NET/Forms/frmMain.cs)
- [GUI.NET/Forms/frmUpdatePrompt.Designer.cs](GUI.NET/Forms/frmUpdatePrompt.Designer.cs)
- [GUI.NET/Forms/frmUpdatePrompt.cs](GUI.NET/Forms/frmUpdatePrompt.cs)
- [GUI.NET/InteropEmu.cs](GUI.NET/InteropEmu.cs)
- [GUI.NET/Program.cs](GUI.NET/Program.cs)
- [GUI.NET/ResourceManager.cs](GUI.NET/ResourceManager.cs)
- [GUI.NET/RuntimeChecker.cs](GUI.NET/RuntimeChecker.cs)
- [UpdateHelper/Program.cs](UpdateHelper/Program.cs)
- [Utilities/FolderUtilities.cpp](Utilities/FolderUtilities.cpp)
- [Utilities/FolderUtilities.h](Utilities/FolderUtilities.h)

</details>



## Purpose and Scope

This page covers section **3.1** of the Mesen documentation, detailing the C# WinForms frontend startup sequence, entry point management, single-instance enforcement, and the architecture of `frmMain` along with its partial class breakdown (`File`, `Options`, `Tools`, `Help`). It also examines components such as recent games tracking, the embedded video renderer control (`ctrlRenderer`), and keyboard/shortcut management.

---

## Program Entry Point and Single Instance (`Program.cs`)

The application entry point is managed by `Program.cs` within the `GUI.NET` project. It initializes runtime configurations, verifies environmental prerequisites (such as Mono or .NET Framework support via `RuntimeChecker.cs`), handles single-instance synchronization primitives, and parses incoming command-line switches before instantiating the main application window.

```mermaid
graph TD
    A["Main(string[] args)"] --> B["RuntimeChecker.CheckRuntime()"]
    B --> C["Mutex Single Instance Check"]
    C -->|Already Running| D["Activate Existing Instance & Exit"]
    C -->|First Instance| E["Application.EnableVisualStyles()"]
    E --> F["ConfigManager.Load()"]
    F --> G["new frmMain(args)"]
    G --> H["Application.Run(frmMain)"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `GUI.NET/Program.cs`

---

## Main Window Architecture (`frmMain`)

The primary user interface window, `frmMain` (`GUI.NET/Forms/frmMain.cs` and `GUI.NET/Forms/frmMain.Designer.cs`), inherits from `BaseInputForm` and coordinates user interaction, emulation thread execution state, and window layout. To maintain modularity, its functionality is partitioned across several partial class files:

*   `frmMain.cs`: Core window initialization, command-line parameter handling (`ProcessCommandLineArguments`, `LoadGameFromCommandLine`), and event listeners (`_notifListener`) [GUI.NET/Forms/frmMain.cs:28-210]().
*   `frmMain.File.cs`: ROM loading, save state management, recent file handling, and session restoration.
*   `frmMain.Options.cs`: Video scaling, speed configuration, filter selection, audio settings, and regional options.
*   `frmMain.Tools.cs`: Debugger invocation, netplay client/server control, cheat lists, movie recording, and snapshot features.
*   `frmMain.Help.cs`: Update checks, bug report routing, and help windows.

```mermaid
graph TD
    subclass1["frmMain (BaseInputForm)"] --> A["frmMain.cs (Core & Startup)"]
    subclass1 --> B["frmMain.File.cs (ROM & States)"]
    subclass1 --> C["frmMain.Options.cs (Video/Audio/Speed)"]
    subclass1 --> D["frmMain.Tools.cs (Debugger/Netplay/Cheats)"]
    subclass1 --> E["frmMain.Help.cs (Updates & Help)"]

    style subclass1 fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `GUI.NET/Forms/frmMain.cs`, `GUI.NET/Forms/frmMain.Designer.cs`

---

## Renderer Control and Display (`ctrlRenderer`)

Video output from the emulation core is rendered directly inside the GUI using custom control elements placed within `panelRenderer` (`GUI.NET/Forms/frmMain.Designer.cs`):

*   `ctrlRenderer`: The primary window container hosting the Direct3D/SDL graphics pipeline context window handle passed to the core via `InteropEmu.InitializeEmu` [GUI.NET/InteropEmu.cs:24]().
*   `ctrlRendererDualSystem`: Handles multi-console display configurations (such as VS System dual-arcade setups) when initialized through `InteropEmu.InitializeDualSystem` [GUI.NET/InteropEmu.cs:27]().
*   `ctrlLoadingRom`: Overlay indicator displayed during archive extraction or ROM loading stages.
*   `ctrlNsfPlayer`: Specialized widget exposed when loading music-only NSF files (`EmulationFlags.NsfPlayerEnabled`) [Core/EmulationSettings.h:67]().

```mermaid
graph TD
    A["frmMain"] --> B["panelRenderer"]
    B --> C["ctrlRenderer (Master Video Surface)"]
    B --> D["ctrlRendererDualSystem (VS System)"]
    B --> E["ctrlLoadingRom (Load Overlay)"]
    B --> F["ctrlNsfPlayer (NSF Controller HUD)"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `GUI.NET/Forms/frmMain.Designer.cs`, `GUI.NET/InteropEmu.cs`, `Core/EmulationSettings.h`

---

## Recent Games Management (`ctrlRecentGames`)

Recent game history is tracked and displayed through the `ctrlRecentGames` component. This control coordinates with `ConfigManager` to maintain lists of recently accessed paths, persisting items across application sessions and resizing dynamically based on `frmMain` layout constraints via `ResizeRecentGames` [GUI.NET/Forms/frmMain.cs:105]().

Sources: `GUI.NET/Controls/ctrlRecentGames.cs`, `GUI.NET/Forms/frmMain.cs`

---

## Shortcuts and Input Mapping

Keyboard shortcuts and user action bindings are processed via `InteropEmu` shortcut hooks. Actions are validated through mapping dictionaries (`_actionEnabledFuncs`) defined in `frmMain.cs` [GUI.NET/Forms/frmMain.cs:65]().

```mermaid
graph TD
    A["Windows Message Filter / Input Event"] --> B["InteropEmu.UpdateInputDevices()"]
    B --> C["KeyManager / Shortcut Evaluation"]
    C -->|Matched Shortcut| D["frmMain Action Execution"]
    C -->|Emulation Input| E["Core Input Polling"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `GUI.NET/Forms/frmMain.cs`, `GUI.NET/InteropEmu.cs`, `Core/EmulationSettings.h`

---

# Page: Interop Layer (InteropEmu and InteropDLL)

# Interop Layer (InteropEmu and InteropDLL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/Console.cpp](Core/Console.cpp)
- [Core/Console.h](Core/Console.h)
- [Core/Debugger.cpp](Core/Debugger.cpp)
- [Core/Debugger.h](Core/Debugger.h)
- [Core/DebuggerTypes.h](Core/DebuggerTypes.h)
- [Core/EmulationSettings.h](Core/EmulationSettings.h)
- [Core/MemoryDumper.cpp](Core/MemoryDumper.cpp)
- [Core/MemoryDumper.h](Core/MemoryDumper.h)
- [GUI.NET/Config/DebugInfo.cs](GUI.NET/Config/DebugInfo.cs)
- [GUI.NET/Debugger/frmDebugger.Designer.cs](GUI.NET/Debugger/frmDebugger.Designer.cs)
- [GUI.NET/Debugger/frmDebugger.cs](GUI.NET/Debugger/frmDebugger.cs)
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
- [InteropDLL/DebugWrapper.cpp](InteropDLL/DebugWrapper.cpp)

</details>



The interop layer bridges the C# Windows Forms frontend (`GUI.NET`) and the native C++ emulation core (`MesenCore.dll`). It consists of the C# Platform Invoke (P/Invoke) declarations and helper methods in `InteropEmu.cs`, and the corresponding native DLL export wrappers (`ConsoleWrapper.cpp` and `DebugWrapper.cpp`) located in the `InteropDLL/` project. This layer handles initialization, ROM loading, execution control, input polling, audio/video data transfer, and debugger synchronization.

Sources: [`GUI.NET/InteropEmu.cs:1-93`](), [`GUI.NET/Forms/frmMain.cs:30-107`]()

---

## Architecture and Data Flow

The C# frontend operates on a separate thread structure from the emulation core, communicating via P/Invoke function calls and native callback delegates. When UI actions occur (such as loading a ROM, changing an input mapping, or opening the debugger), `InteropEmu` marshals arguments into unmanaged formats and calls native functions exported by `MesenCore.dll`.

```mermaid
graph TD
    subgraph "GUI.NET (C# Frontend)"
        A["frmMain.cs"] -->|Calls P/Invoke| B["InteropEmu.cs"]
        C["frmDebugger.cs"] -->|Calls Debug API| B
    end

    subgraph "InteropDLL (Native C++ Export Layer)"
        B -->|DllImport| D["ConsoleWrapper.cpp"]
        B -->|DllImport| E["DebugWrapper.cpp"]
    end

    subgraph "Core (C++ Emulation Engine)"
        D -->|Manages| F["Console.cpp"]
        E -->|Manages| G["Debugger.cpp"]
        F -->|Emulates| H["CPU / PPU / APU / Mappers"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 3.2.1: Interop Architecture bridging Natural Language GUI controls to C++ Core entities.*

Sources: [`GUI.NET/InteropEmu.cs:18-55`](), [`Core/Console.cpp:53-96`](), [`Core/Debugger.cpp:38-65`]()

---

## C# P/Invoke Surface (`InteropEmu.cs`)

`InteropEmu.cs` defines the managed definitions for unmanaged exports from `MesenCore.dll`. It utilizes custom marshalers—such as `UTF8Marshaler`—to pass strings correctly across the managed/unmanaged boundary.

### Key P/Invoke Categories
1. **Lifecycle & Version Control**: `InitDll()`, `InitializeEmu()`, `Release()`, and `GetMesenVersionWrapper()` [GUI.NET/InteropEmu.cs:18-25]().
2. **ROM Management**: `LoadROM()`, `LoadRecentGame()`, and `GetArchiveRomListWrapper()` [GUI.NET/InteropEmu.cs:51-56]().
3. **Emulation Control**: `Run()`, `Resume()`, `Pause()`, `IsPaused()`, and `GetStopCode()` [GUI.NET/InteropEmu.cs:48-50, 90-93]().
4. **Input Configuration**: `SetControllerType()`, `SetControllerKeys()`, `SetExpansionDevice()`, and `UpdateInputDevices()` [GUI.NET/InteropEmu.cs:64-78]().

```mermaid
graph LR
    subgraph "Managed Interop"
        IE["InteropEmu.cs"] -->|Marshal UTF8 & Structs| PI["DllImport(\"MesenCore.dll\")"]
    end

    subgraph "Unmanaged Exports"
        PI --> CW["ConsoleWrapper.cpp"]
        PI --> DW["DebugWrapper.cpp"]
    end

    subgraph "Core Subsystems"
        CW --> C["Console.h"]
        DW --> DBG["Debugger.h"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 3.2.2: Data marshaling pipeline between `InteropEmu` and native wrappers.*

Sources: [`GUI.NET/InteropEmu.cs:1-93`](), [`Core/Console.h:1-75`]()

---

## Native DLL Exports (`ConsoleWrapper` and `DebugWrapper`)

The `InteropDLL` project exposes a C-compatible interface (`extern "C"`) to prevent name mangling and ensure stable binary interop with .NET P/Invoke.

* **`ConsoleWrapper.cpp`**: Exposes core state functions such as console reset, power cycle, save state creation, movie recording triggers, and configuration parameters. It interacts directly with `Console` (`Core/Console.cpp`) and `EmulationSettings` (`Core/EmulationSettings.h`).
* **`DebugWrapper.cpp`**: Exposes debugging hooks, including breakpoint management, memory inspection, disassembler output generation, Code-Data Logger (CDL) manipulation, and symbol loading. It bridges requests to `Debugger` (`Core/Debugger.cpp`).

Sources: [`Core/Console.cpp:53-141`](), [`Core/Debugger.cpp:38-128`]()

---

## Event Notifications and Callbacks

To notify the C# frontend of core events (such as emulation stopping, debugger breaks, or Dual System notifications), the interop layer implements a `NotificationListener` pattern backed by C++'s `NotificationManager`.

```mermaid
sequenceDiagram
    participant C as Core (Console.cpp)
    participant NM as NotificationManager
    participant NL as NotificationListener (C#)
    participant UI as frmMain.cs

    C->>NM: SendNotification(ConsoleNotificationType)
    NM->>NL: Fire OnNotification Event
    NL->>UI: Invoke UI Thread Update
    UI->>UI: Refresh Status / Renderers
```
*Figure 3.2.3: Notification flow from native core to managed UI components.*

Sources: [`GUI.NET/Forms/frmMain.cs:206-207`](), [`Core/Console.cpp:115-122`]()

---

## Sources
- [`GUI.NET/InteropEmu.cs`](../../GUI.NET/InteropEmu.cs)
- [`GUI.NET/Forms/frmMain.cs`](../../GUI.NET/Forms/frmMain.cs)
- [`Core/Console.cpp`](../../Core/Console.cpp)
- [`Core/Debugger.cpp`](../../Core/Debugger.cpp)
- [`Core/EmulationSettings.h`](../../Core/EmulationSettings.h)

---

# Page: Configuration Dialogs and Settings

# Configuration Dialogs and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/EmulationSettings.cpp](Core/EmulationSettings.cpp)
- [Core/FamilyBasicKeyboard.h](Core/FamilyBasicKeyboard.h)
- [Core/SuborKeyboard.h](Core/SuborKeyboard.h)
- [GUI.NET/Config/Configuration.cs](GUI.NET/Config/Configuration.cs)
- [GUI.NET/Config/EmulationInfo.cs](GUI.NET/Config/EmulationInfo.cs)
- [GUI.NET/Config/FileAssociationHelper.cs](GUI.NET/Config/FileAssociationHelper.cs)
- [GUI.NET/Config/InputInfo.cs](GUI.NET/Config/InputInfo.cs)
- [GUI.NET/Config/KeyPresets.cs](GUI.NET/Config/KeyPresets.cs)
- [GUI.NET/Config/PreferenceInfo.cs](GUI.NET/Config/PreferenceInfo.cs)
- [GUI.NET/Config/VideoInfo.cs](GUI.NET/Config/VideoInfo.cs)
- [GUI.NET/Forms/Config/ctrlEmulatorShortcuts.cs](GUI.NET/Forms/Config/ctrlEmulatorShortcuts.cs)
- [GUI.NET/Forms/Config/frmCopyFiles.cs](GUI.NET/Forms/Config/frmCopyFiles.cs)
- [GUI.NET/Forms/Config/frmEmulationConfig.Designer.cs](GUI.NET/Forms/Config/frmEmulationConfig.Designer.cs)
- [GUI.NET/Forms/Config/frmEmulationConfig.cs](GUI.NET/Forms/Config/frmEmulationConfig.cs)
- [GUI.NET/Forms/Config/frmInputConfig.Designer.cs](GUI.NET/Forms/Config/frmInputConfig.Designer.cs)
- [GUI.NET/Forms/Config/frmInputConfig.cs](GUI.NET/Forms/Config/frmInputConfig.cs)
- [GUI.NET/Forms/Config/frmPreferences.Designer.cs](GUI.NET/Forms/Config/frmPreferences.Designer.cs)
- [GUI.NET/Forms/Config/frmPreferences.cs](GUI.NET/Forms/Config/frmPreferences.cs)
- [GUI.NET/Forms/Config/frmVideoConfig.Designer.cs](GUI.NET/Forms/Config/frmVideoConfig.Designer.cs)
- [GUI.NET/Forms/Config/frmVideoConfig.cs](GUI.NET/Forms/Config/frmVideoConfig.cs)
- [GUI.NET/Forms/frmAbout.Designer.cs](GUI.NET/Forms/frmAbout.Designer.cs)
- [GUI.NET/Forms/frmConfigWizard.Designer.cs](GUI.NET/Forms/frmConfigWizard.Designer.cs)
- [GUI.NET/Forms/frmConfigWizard.resx](GUI.NET/Forms/frmConfigWizard.resx)
- [GUI.NET/Properties/AssemblyInfo.cs](GUI.NET/Properties/AssemblyInfo.cs)
- [GUI.NET/Resources/PsIcon.png](GUI.NET/Resources/PsIcon.png)
- [GUI.NET/Resources/XbIcon.png](GUI.NET/Resources/XbIcon.png)

</details>



The configuration subsystem bridges user preferences selected within the C# Windows Forms frontend (`GUI.NET/Forms/Config/`) and the low-level execution parameters enforced by the C++ emulation core (`Core/EmulationSettings.cpp`). This layer manages serialization, runtime UI-to-model data binding, path overrides, video/audio filters, input mappings, and game-specific settings.

---

## 1. Configuration Architecture and Data Model

The global configuration state is aggregated inside the `Configuration` class, which serves as the root object for serialization and persistence via `XmlSerializer` [GUI.NET/Config/Configuration.cs:13-24](). It contains modular info containers for specific subsystems (video, audio, input, emulation, preferences, debugging, and file recording) [GUI.NET/Config/Configuration.cs:19-35]().

```mermaid
graph TD
    subgraph "C# GUI Configuration Space"
        Configuration[Configuration.cs] --> VideoInfo[VideoInfo.cs]
        Configuration --> PreferenceInfo[PreferenceInfo.cs]
        Configuration --> InputInfo[InputInfo.cs]
        Configuration --> EmulationInfo[EmulationInfo.cs]
        Configuration --> AudioInfo[AudioInfo.cs]
    end
    subgraph "Interop & C++ Core Space"
        VideoInfo --> InteropEmu[InteropEmu.cs]
        PreferenceInfo --> InteropEmu
        InputInfo --> InteropEmu
        InteropEmu --> EmulationSettings[EmulationSettings.cpp]
    end

    classDef default stroke:#333,fill:#fff;
```
*Diagram 1: Configuration Data Flow and Interop Boundary mapping C# configuration classes to the C++ core via `InteropEmu`.*

Sources: `[GUI.NET/Config/Configuration.cs:13-91]()`, `[GUI.NET/Config/VideoInfo.cs:12-120]()`, `[GUI.NET/Config/PreferenceInfo.cs:7-100]()`, `[Core/EmulationSettings.cpp:1-55]()`

### Key Configuration Classes
* **`Configuration`**: Manages recent files, global window states, game-specific settings lists, and orchestrates serialization (`Serialize`/`Deserialize`) [GUI.NET/Config/Configuration.cs:13-164]().
* **`VideoInfo`**: Tracks video scaling, aspect ratios, scanline intensity, color correction parameters, NTSC filter profiles (`NtscArtifacts`, `NtscBleed`), overscan boundaries, and custom palette data [GUI.NET/Config/VideoInfo.cs:12-65]().
* **`PreferenceInfo`**: Stores general behaviors (pause on background, single instance rules, automatic updates), default hotkey mappings (`ShortcutKeys1`), cloud synchronization state, and folder override paths [GUI.NET/Config/PreferenceInfo.cs:7-100]().

Sources: `[GUI.NET/Config/Configuration.cs:13-164]`, `[GUI.NET/Config/VideoInfo.cs:12-65]`, `[GUI.NET/Config/PreferenceInfo.cs:7-100]()`

---

## 2. Configuration Dialog Forms and Binding Engine

Configuration dialog forms inherit from `BaseConfigForm`, which supplies a reflection-like binding engine via `AddBinding(...)`. This links WinForms controls (such as `CheckBox`, `ComboBox`, `MesenNumericUpDown`, and `ctrlHorizontalTrackbar`) directly to properties on configuration info objects.

```mermaid
classDiagram
    class BaseConfigForm {
        #AddBinding(string propertyName, Control control)
        #UpdateObject()
        #ValidateInput()
    }
    class frmVideoConfig {
        -Int32[] _paletteData
        #ValidateInput()
        -InitializeGameSpecificOverscanTab()
    }
    class frmPreferences {
        +bool NeedRestart
        #UpdateConfig()
    }
    class frmInputConfig {
        -UpdateCartridgeInputUi()
        -UpdateAvailableControllerTypes()
    }
    class frmEmulationConfig {
        -InitializeComponent()
    }

    BaseConfigForm <|-- frmVideoConfig
    BaseConfigForm <|-- frmPreferences
    BaseConfigForm <|-- frmInputConfig
    BaseConfigForm <|-- frmEmulationConfig
```
*Diagram 2: Configuration Dialog Form Class Hierarchy and Binding Structure.*

### Form Implementations
* **`frmVideoConfig`**: Manages picture settings, color adjustments, NTSC artifact parameters, and custom palette loading [GUI.NET/Forms/Config/frmVideoConfig.cs:18-111](). It serializes custom palettes into Base64 strings for storage within `VideoInfo` [GUI.NET/Forms/Config/frmVideoConfig.cs:149-154]().
* **`frmPreferences`**: Handles general application options, file associations, directory path overrides, cloud save integration, and hosts the shortcut configuration control (`ctrlEmulatorShortcuts`) [GUI.NET/Forms/Config/frmPreferences.cs:16-120]().
* **`frmInputConfig`**: Configures input ports, console type (`ConsoleType`), Four Score adapters, deadzones, and dynamic cartridge-level inputs (such as the Bandai Microphone or Datach Barcode Reader) [GUI.NET/Forms/Config/frmInputConfig.cs:14-94]().
* **`frmEmulationConfig`**: Controls emulation speed modifiers, turbo settings, run-ahead frames, overclocking configurations, and risky accuracy toggles (`ctrlRiskyOption`) [GUI.NET/Forms/Config/frmEmulationConfig.Designer.cs:34-115]().

Sources: `[GUI.NET/Forms/Config/frmVideoConfig.cs:18-189]()`, `[GUI.NET/Forms/Config/frmPreferences.cs:16-126]()`, `[GUI.NET/Forms/Config/frmInputConfig.cs:14-123]()`, `[GUI.NET/Forms/Config/frmEmulationConfig.Designer.cs:34-115]()`

---

## 3. C++ Emulation Settings Mapping and Interop

When configuration options are committed in the GUI layer, `Configuration.ApplyConfig()` and subclass-specific `ApplyConfig()` methods push the updated values down to the unmanaged C++ core via `InteropEmu` wrapper calls [GUI.NET/Config/Configuration.cs:81-91]().

```csharp
// Example pattern inside VideoInfo.ApplyConfig()
InteropEmu.SetFlag(EmulationFlags.ShowFPS, videoInfo.ShowFPS);
InteropEmu.SetVideoFilter(videoInfo.VideoFilter);
InteropEmu.SetPictureSettings(videoInfo.Brightness / 100.0, ...);
```

On the C++ side, `EmulationSettings` aggregates these runtime states, evaluates aspect ratios, manages speed multipliers, and handles specialized input device trees [Core/EmulationSettings.cpp:19-165]().

### Key EmulationSettings Functions
* `EmulationSettings::GetEmulationSpeed(bool ignoreTurbo)`: Evaluates current emulation speed modifiers, factoring in turbo, rewind, or forced maximum speed flags [Core/EmulationSettings.cpp:19-32]().
* `EmulationSettings::GetAspectRatio(shared_ptr<Console> console)`: Computes the precise output pixel aspect ratio based on video configuration settings (NTSC, PAL, Widescreen, or custom ratios) [Core/EmulationSettings.cpp:34-55]().
* `EmulationSettings::InitializeInputDevices(GameInputType inputType, GameSystem system, bool silent)`: Configures port controller assignments, expansion adapters (Four Score, Zapper, Arkanoid, Famicom keyboards, and tablet devices), and logs state transitions [Core/EmulationSettings.cpp:57-165]().

Sources: `[Core/EmulationSettings.cpp:19-165]()`, `[GUI.NET/Config/VideoInfo.cs:81-120]()`

---

# Page: Localization and Resources

# Localization and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/MessageManager.cpp](Core/MessageManager.cpp)
- [Core/MessageManager.h](Core/MessageManager.h)
- [GUI.NET/Dependencies/Font.24.spritefont](GUI.NET/Dependencies/Font.24.spritefont)
- [GUI.NET/Dependencies/resources.it.xml](GUI.NET/Dependencies/resources.it.xml)
- [GUI.NET/Dependencies/resources.zh.xml](GUI.NET/Dependencies/resources.zh.xml)
- [GUI.NET/Forms/ResourceHelper.cs](GUI.NET/Forms/ResourceHelper.cs)
- [GUI.NET/GUI.NET.csproj](GUI.NET/GUI.NET.csproj)
- [GUI.NET/Properties/Resources.Designer.cs](GUI.NET/Properties/Resources.Designer.cs)
- [GUI.NET/Properties/Resources.resx](GUI.NET/Properties/Resources.resx)

</details>



## Purpose and Scope
This page details the localization framework and resource management architecture of Mesen. It covers the XML-based language files (`resources.*.xml`), the C# `ResourceHelper` and `ResourceManager` utility classes, C++ core message handling (`MessageManager`), and embedded binary assets such as fonts and UI icons.

---

## 1. Localization Data Files (`resources.*.xml`)
Mesen externalizes its user interface text, menu strings, dialog controls, and error messages into a set of language-specific XML files located under the `GUI.NET/Dependencies/` directory. Each file follows a standardized schema representing forms, user controls, messages, and enum values.

### XML File Layout
Language files (e.g., `resources.zh.xml`, `resources.it.xml`) structure their contents hierarchically under a root `<Resources>` tag:
- `<Forms>`: Contains definitions per window form (`ID="frmMain"`, `ID="frmAudioConfig"`, etc.) and maps control IDs (`<Control ID="mnuOpen">`) to localized strings.
- `<Messages>`: Stores parameterized text strings used for notifications, error dialogues, and status messages.
- `<Enums>`: Maps C# enumeration types and their respective values to localized display names.

```xml
<Resources>
	<Forms>
		<Form ID="frmMain" Title="Mesen">
			<Control ID="mnuFile">文件</Control>
			<Control ID="mnuOpen">打开</Control>
		</Form>
	</Forms>
</Resources>
```

Sources: `[GUI.NET/Dependencies/resources.zh.xml:1-152](), [GUI.NET/Dependencies/resources.it.xml:1-133]()`

### C++ Core Message Management
While the frontend GUI handles window localization via XML, the C++ emulation core uses `MessageManager` to localize system messages, OSD notifications, and log events. `MessageManager` contains internal lookup tables (`_enResources`, `_frResources`, etc.) mapping message identifiers to UTF-8 strings.

```cpp
class MessageManager
{
private:
	static IMessageManager* _messageManager;
	static std::unordered_map<string, string> _enResources;
	static std::unordered_map<string, string> _frResources;
	// ...
public:
	static string Localize(string key);
	static void DisplayMessage(string title, string message, string param1, string param2);
};
```

Sources: `[Core/MessageManager.h:9-40](), [Core/MessageManager.cpp:5-78]()`

---

## 2. C# Resource Helper and Language Detection
The frontend relies on `ResourceHelper` (`[GUI.NET/Forms/ResourceHelper.cs:32-300]()`) to parse XML resources, detect system locale preferences, and dynamically inject localized text into WinForms controls at runtime.

### Key Classes and Enums
- `Language`: An enumeration defining all supported UI languages (SystemDefault, English, French, Japanese, Russian, Spanish, Ukrainian, Portuguese, Catalan, Chinese, Italian).
- `ResourceHelper`: Manages loaded XML document nodes for the current language and a fallback English document (`_enResources`).

```mermaid
graph TD
    SystemLocale["SystemCultureDetected"] -->|DetectLanguage| ResHelper["ResourceHelper.LoadLanguage"]
    ResHelper -->|LoadZippedResource| XMLFiles["resources.en.xml / resources.*.xml"]
    XMLFiles -->|ApplyResources| WinForms["WinForms Controls & Menus"]

    subclassDef default stroke:#000,fill:#fff;
```
*Diagram 1: Language Detection and Application Flow*

Sources: `[GUI.NET/Forms/ResourceHelper.cs:17-101]()`

### Resource Application Methods
`ResourceHelper` provides overloaded `ApplyResources` methods to traverse windows, context menus, toolstrips, and data grids, assigning localized strings based on control names:

```csharp
public static void ApplyResources(Form form, string formName)
{
    XmlNode baseNode = _resources.SelectSingleNode("/Resources/Forms/Form[@ID='" + formName + "']");
    if(baseNode != null) {
        if(baseNode.Attributes["Title"] != null) {
            form.Text = baseNode.Attributes["Title"].Value;
        }
        ApplyResources(baseNode, form.Controls);
    }
}
```

Sources: `[GUI.NET/Forms/ResourceHelper.cs:150-215]()`

---

## 3. Embedded Assets, Icons, and Fonts
Static assets such as button icons, toolbar bitmaps, cursors, and DirectX sprite fonts are compiled directly into the .NET assembly via Visual Studio resource files (`Resources.resx`) or stored as packaged assets.

### Strongly-Typed Resource Access (`Resources.Designer.cs`)
The auto-generated `Resources` class provides strongly-typed static properties backed by a cached `ResourceManager` instance, allowing direct access to embedded binaries.

```csharp
internal class Resources {
    private static global::System.Resources.ResourceManager resourceMan;
    
    internal static System.Drawing.Bitmap Accept {
        get {
            object obj = ResourceManager.GetObject("Accept", resourceCulture);
            return ((System.Drawing.Bitmap)(obj));
        }
    }
}
```

Sources: `[GUI.NET/Properties/Resources.Designer.cs:11-71]()`

### Font and Sprite Resources
Binary font definitions, such as DirectXTK sprite font containers (`Font.24.spritefont`), are embedded to render text overlay directly onto the video output pipeline during hardware-accelerated rendering or on-screen display (OSD) rendering.

```mermaid
graph TD
    ResX["Resources.resx"] -->|Compiled by MSBuild| ResGen["Resources.Designer.cs"]
    ResGen -->|GetBitmap/GetObject| WinFormsUI["GUI Frontend Controls"]
    SpriteFont["Font.24.spritefont"] -->|DirectXTK Renderer| OSD["On-Screen Display Pipeline"]

    subclassDef default stroke:#000,fill:#fff;
```
*Diagram 2: Embedded Resource Architecture and Rendering Pipeline*

Sources: `[GUI.NET/Properties/Resources.resx:1-133](), [GUI.NET/Properties/Resources.Designer.cs:62-120](), [GUI.NET/Dependencies/Font.24.spritefont:1-2]()`

---

# Page: Debugger Suite

# Debugger Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/Debugger.cpp](Core/Debugger.cpp)
- [Core/Debugger.h](Core/Debugger.h)
- [Core/DebuggerTypes.h](Core/DebuggerTypes.h)
- [Core/MemoryDumper.cpp](Core/MemoryDumper.cpp)
- [Core/MemoryDumper.h](Core/MemoryDumper.h)
- [GUI.NET/Config/DebugInfo.cs](GUI.NET/Config/DebugInfo.cs)
- [GUI.NET/Debugger/frmDebugger.Designer.cs](GUI.NET/Debugger/frmDebugger.Designer.cs)
- [GUI.NET/Debugger/frmDebugger.cs](GUI.NET/Debugger/frmDebugger.cs)
- [InteropDLL/DebugWrapper.cpp](InteropDLL/DebugWrapper.cpp)

</details>



## Purpose and Scope

Mesen's Debugger Suite provides a comprehensive debugging and analysis framework for NES/Famicom emulation. It bridges the C++ emulation core—managed by `Debugger` in [Core/Debugger.h:40-160]()—and the C# WinForms graphical frontend, hosted primarily within `frmDebugger` in [GUI.NET/Debugger/frmDebugger.cs:20-141](). The debugging subsystem supports real-time execution interception, conditional breakpoints, memory dumping and modification, graphics and event inspection, symbol/label management, and low-level trace logging.

As a parent overview page, this document outlines the architecture of the debugging subsystem and links to its specialized child pages for deep technical details.

```mermaid
graph TD
    UI["frmDebugger.cs"] --> Interop["InteropEmu / DebugWrapper.cpp"]
    Interop --> CoreDbg["Debugger.cpp"]
    CoreDbg --> MemDump["MemoryDumper.cpp"]
    CoreDbg --> Disasm["Disassembler.cpp"]
    CoreDbg --> CDL["CodeDataLogger.cpp"]
    CoreDbg --> Evaluator["ExpressionEvaluator.cpp"]

    subgraph "GUI Layer"
        UI
    end
    subgraph "Interop Layer"
        Interop
    end
    subgraph "Core Debugger Layer"
        CoreDbg
        MemDump
        Disasm
        CDL
        Evaluator
    end
```
*Sources: [Core/Debugger.cpp:38-65](), [GUI.NET/Debugger/frmDebugger.cs:20-74](), [InteropDLL/DebugWrapper.cpp:22-55]()*

---

## 4.1 Debugger Core and Breakpoints

The debugger core initializes state monitoring, CPU/PPU step controls, call stack tracking, and condition evaluators. Execution interception is handled through `Debugger::ProcessBreakpoints` in [Core/Debugger.h:146](), evaluating triggers such as memory access operations, CPU cycles, and custom expression rules via `ExpressionEvaluator`. 

For complete details on execution hooks, breakpoint types, expression parsing, code/data logging (CDL), and memory access counters, see [Debugger Core and Breakpoints](#4.1).

*Sources: [Core/Debugger.cpp:38-128](), [Core/Debugger.h:40-160]()*

---

## 4.2 Disassembly and Code Viewers

Disassembly is driven by `Disassembler` [Core/Debugger.cpp:52]() working alongside `DisassemblyInfo`, translating raw PRG ROM bytes into structured 6502 assembly instructions. In the GUI layer, the `ctrlTextbox` rendering engine and code viewers (`ctrlDebuggerCode`, `ctrlSourceViewer`) render instructions, handle zoom levels, display effective addresses, and support inline tooltips and go-to-all searches.

For detailed information on the disassembler engine, code rendering, and viewers, see [Disassembly and Code Viewers](#4.2).

*Sources: [Core/Debugger.cpp:52](), [GUI.NET/Debugger/frmDebugger.Designer.cs:30-41]()*

---

## 4.3 Memory and Watch Tools

Memory inspection and manipulation are centralized in `MemoryDumper` [Core/MemoryDumper.cpp:13](), which handles state reading and writing across CPU memory, PPU memory, VRAM, OAM, palette RAM, and mapper-controlled banks. The frontend interfaces with these through hex views, watch windows, and byte color providers configured in `DebugInfo` [GUI.NET/Config/DebugInfo.cs:117]().

For detailed documentation on memory viewing, `HexBox`, workspaces, and profiling tools, see [Memory and Watch Tools](#4.3).

*Sources: [Core/MemoryDumper.cpp:13-54](), [GUI.NET/Config/DebugInfo.cs:117-155]()*

---

## 4.4 Graphics and Event Debugging

Graphics debugging inspects PPU state, including nametables, pattern tables (CHR ROM/RAM), OAM sprites, and palettes via methods exported in `DebugWrapper.cpp` [InteropDLL/DebugWrapper.cpp:78-83](). Concurrently, the event viewer tracks PPU register writes, mapper register accesses, IRQ/NMI events, and sprite zero hits across frames.

For comprehensive coverage of the PPU viewer, event viewer, APU viewer, and console status, see [Graphics and Event Debugging](#4.4).

*Sources: [InteropDLL/DebugWrapper.cpp:78-83](), [GUI.NET/Config/DebugInfo.cs:155-200]()*

---

## 4.5 Symbols, Labels and Assembler

Symbol management is handled by `LabelManager` [Core/Debugger.cpp:50]() and `Assembler` [Core/Debugger.cpp:51](), enabling the import and export of debugging symbols (such as DBG and NESASM formats), custom Mesen label files, and inline assembly edits that automatically update PRG ROM caches.

For details on symbol importers, label managers, and the built-in assembler, see [Symbols, Labels and Assembler](#4.5).

*Sources: [Core/Debugger.cpp:50-51](), [InteropDLL/DebugWrapper.cpp:58-60]()*

---

## 4.6 Trace Logger and Text Hooker

The `TraceLogger` class [Core/Debugger.cpp:61]() formats instruction traces, register states, CPU/PPU cycles, and memory values into log files or real-time viewing windows. This subsystem also integrates text hookers and character mapping utilities for translating game text output.

For further details on trace formatting, trace log windows, and text hookers, see [Trace Logger and Text Hooker](#4.6).

*Sources: [Core/Debugger.cpp:61](), [GUI.NET/Config/DebugInfo.cs:95-116]()*

---

```mermaid
graph TD
    Dbg["Debugger (Core/Debugger.cpp)"] --> Mem["MemoryDumper (Core/MemoryDumper.cpp)"]
    Dbg --> Dis["Disassembler (Core/Disassembler.cpp)"]
    Dbg --> Lab["LabelManager (Core/LabelManager.cpp)"]
    Dbg --> Asm["Assembler (Core/Assembler.cpp)"]
    Dbg --> Trc["TraceLogger (Core/TraceLogger.cpp)"]
    
    Mem --> MemMgr["MemoryManager"]
    Mem --> Map["BaseMapper"]
    Dis --> MemMgr
    Asm --> Lab

    subgraph "Core Emulation and Debugging Entities"
        Dbg
        Mem
        Dis
        Lab
        Asm
        Trc
        MemMgr
        Map
    end
```
*Sources: [Core/Debugger.cpp:38-65](), [Core/MemoryDumper.cpp:13-21]()*

---

# Page: Debugger Core and Breakpoints

# Debugger Core and Breakpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/Breakpoint.cpp](Core/Breakpoint.cpp)
- [Core/Breakpoint.h](Core/Breakpoint.h)
- [Core/CodeDataLogger.cpp](Core/CodeDataLogger.cpp)
- [Core/CodeDataLogger.h](Core/CodeDataLogger.h)
- [Core/Debugger.cpp](Core/Debugger.cpp)
- [Core/Debugger.h](Core/Debugger.h)
- [Core/DebuggerTypes.h](Core/DebuggerTypes.h)
- [Core/ExpressionEvaluator.cpp](Core/ExpressionEvaluator.cpp)
- [Core/ExpressionEvaluator.h](Core/ExpressionEvaluator.h)
- [Core/LabelManager.cpp](Core/LabelManager.cpp)
- [Core/LabelManager.h](Core/LabelManager.h)
- [Core/MemoryAccessCounter.cpp](Core/MemoryAccessCounter.cpp)
- [Core/MemoryAccessCounter.h](Core/MemoryAccessCounter.h)
- [Core/MemoryDumper.cpp](Core/MemoryDumper.cpp)
- [Core/MemoryDumper.h](Core/MemoryDumper.h)
- [GUI.NET/Config/DebugInfo.cs](GUI.NET/Config/DebugInfo.cs)
- [GUI.NET/Debugger/Controls/ctrlCallstack.Designer.cs](GUI.NET/Debugger/Controls/ctrlCallstack.Designer.cs)
- [GUI.NET/Debugger/Controls/ctrlCallstack.cs](GUI.NET/Debugger/Controls/ctrlCallstack.cs)
- [GUI.NET/Debugger/frmBreakpoint.Designer.cs](GUI.NET/Debugger/frmBreakpoint.Designer.cs)
- [GUI.NET/Debugger/frmBreakpoint.cs](GUI.NET/Debugger/frmBreakpoint.cs)
- [GUI.NET/Debugger/frmDebugger.Designer.cs](GUI.NET/Debugger/frmDebugger.Designer.cs)
- [GUI.NET/Debugger/frmDebugger.cs](GUI.NET/Debugger/frmDebugger.cs)
- [InteropDLL/DebugWrapper.cpp](InteropDLL/DebugWrapper.cpp)

</details>



This page details the core architecture of the Mesen debugging subsystem located in the C++ emulation core (`Core/`) and its integration with the C# WinForms frontend (`GUI.NET/Debugger/`). It covers execution interception, the breakpoint processing engine, the expression evaluator, label management, the call stack tracking system, Code Data Logger (CDL), and memory access counters.

---

## 1. Execution Interception and Thread Control

The debugging core acts as an intermediary between the running emulation threads and the frontend. Execution control is managed by the `Debugger` class (`[Core/Debugger.h:40-160]()`), which monitors CPU and PPU states, evaluates breakpoint triggers, and suspends execution when a break condition is met.

When a break condition occurs (e.g., hitting a breakpoint, stepping, or manual pause), the emulation thread enters `Debugger::SleepUntilResume()` (`[Core/Debugger.h:153-153]()`). This function halts the emulation thread using thread synchronization locks (`_breakLock`) while notifying the frontend via the notification listener (`InteropEmu.NotificationListener`).

```mermaid
graph TD
    subcode["Emulation Core Space"]
        CPU["CPU::Exec()"] --> DI["Debugger::ProcessBreakpoints()"]
        DI -->|Break Condition Met| SU["Debugger::SleepUntilResume()"]
        SU --> BL["SimpleLock _breakLock.Acquire()"]
    end
    subcodeGUI["GUI and Interop Space"]
        BL -->|Notification| NT["InteropEmu.NotificationListener"]
        NT --> FDB["frmDebugger.cs"]
    end

    style CPU fill:none,stroke:#000,stroke-width:2px
    style SU fill:none,stroke:#000,stroke-width:2px
    style BL fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Execution interception flow bridging the emulation thread to the GUI via `Debugger` and `InteropEmu`.*

Sources: `[Core/Debugger.h:146-160]()`, `[Core/Debugger.cpp:137-171]()`, `[GUI.NET/Debugger/frmDebugger.cs:28-65]()`

---

## 2. Breakpoint Engine and Types

Breakpoints are categorized by `BreakpointType` (`[Core/DebuggerTypes.h:5-15]()`), supporting global breaks, CPU execution, RAM read/write, VRAM read/write, and dummy read/write operations. 

The `Debugger` maintains arrays of active breakpoints and precompiled RPN expression queues for fast evaluation during memory accesses and instruction fetches (`[Core/Debugger.h:80-82]()`).

```cpp
enum BreakpointType
{
	Global = 0,
	Execute = 1,
	ReadRam = 2,
	WriteRam = 3,
	ReadVram = 4,
	WriteVram = 5,
	DummyReadRam = 6,
	DummyWriteRam = 7
};
```
`[Core/DebuggerTypes.h:5-15]()`

When an operation occurs, `Debugger::ProcessBreakpoints()` checks the registered breakpoints for the corresponding memory type and address range. If address and type match, any attached conditional expression is evaluated using the `ExpressionEvaluator`.

Sources: `[Core/Debugger.h:146-147]()`, `[Core/DebuggerTypes.h:5-65]()`, `[GUI.NET/Debugger/frmBreakpoint.cs:17-40]()`

---

## 3. Expression Evaluator and RPN Parser

Conditional breakpoints, watch expressions, and assertions rely on the `ExpressionEvaluator` (`[Core/ExpressionEvaluator.h:108-144]`). The evaluator parses raw text expressions, converts them into Reverse Polish Notation (RPN) via `ExpressionEvaluator::ToRpn()` (`[Core/ExpressionEvaluator.cpp:128-128]()`), and caches the resulting `ExpressionData` structure.

```mermaid
graph TD
    subcodeEval["Expression Evaluation Pipeline"]
        EX["Expression Text (e.g. a == 10 && [150])"] --> TR["ExpressionEvaluator::ToRpn()"]
        TR --> RQ["ExpressionData::RpnQueue"]
        RQ --> PE["ExpressionEvaluator::PrivateEvaluate()"]
        PE --> ST["Operand Stack & State Lookup"]
    end

    style EX fill:none,stroke:#000,stroke-width:2px
    style TR fill:none,stroke:#000,stroke-width:2px
    style PE fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Expression parsing and evaluation architecture in `ExpressionEvaluator`.*

### Supported Special Tokens and Registers
The evaluator recognizes NES-specific architecture tokens and registers mapped in `EvalValues` (`[Core/ExpressionEvaluator.h:49-81]()`):
* **Registers**: `a`, `x`, `y`, `sp`, `pc`, `oppc`, `previousoppc`, `ps`
* **Processor Flags**: `pscarry`, `pszero`, `psinterrupt`, `psdecimal`, `psoverflow`, `psnegative`
* **PPU State**: `frame`, `cycle`, `scanline`, `sprite0hit`, `spriteoverflow`, `verticalblank`
* **Memory Dereference**: 
  * `[address]` — Reads a single byte from CPU memory (`[Core/ExpressionEvaluator.h:42-42]()`).
  * `{address}` — Reads a 16-bit word from CPU memory (`[Core/ExpressionEvaluator.h:43-43]()`).

Sources: `[Core/ExpressionEvaluator.cpp:56-144]()`, `[Core/ExpressionEvaluator.h:49-90]()`, `[GUI.NET/Debugger/frmBreakpoint.cs:111-148]()`

---

## 4. Call Stack and Function Tracking

The `Debugger` tracks function call hierarchies by observing JSR/RTS instructions, branch targets, and interrupt vectors (NMI/IRQ). 

### Call Stack Data Structures
* `StackFrameInfo` (`[Core/DebuggerTypes.h:214-221]()`) stores source addresses, target addresses, and flags indicating whether a frame was entered via NMI or IRQ.
* `Debugger::AddCallstackFrame()` (`[Core/Debugger.h:149-149]()`) pushes new activation records onto the internal `_callstack` deque (`[Core/Debugger.h:89-89]()`).
* `ctrlCallstack` (`[GUI.NET/Debugger/Controls/ctrlCallstack.cs]()`) queries the call stack via interop (`InteropEmu.DebugGetCallstack`) to render the active subroutine hierarchy in the debugger UI.

Sources: `[Core/Debugger.h:89-90, 149-150]()`, `[Core/DebuggerTypes.h:207-221]()`, `[InteropDLL/DebugWrapper.cpp:85-85]()`

---

## 5. Code Data Logger (CDL) and Memory Access Counters

### Code Data Logger (`CodeDataLogger`)
The `CodeDataLogger` (`[Core/CodeDataLogger.cpp]()`) tracks which bytes in PRG ROM, CHR ROM, and RAM have been executed as code, read as data, or written as data. This data is serialized to `.cdl` files (`[Core/Debugger.cpp:118-121]()`) and used by the disassembler to differentiate executable instructions from embedded graphics or lookup tables.

### Memory Access Counters (`MemoryAccessCounter`)
The `MemoryAccessCounter` (`[Core/MemoryAccessCounter.cpp:11-42]()`) maintains read, write, and execution counters and timestamps for every address in internal RAM, PRG ROM, WRAM, save RAM, and VRAM. 
* It powers the uninitialized memory read detection feature (`MemoryAccessCounter::IsAddressUninitialized`, `[Core/MemoryAccessCounter.cpp:44-50]()`).
* It tracks write timestamps to highlight recently modified memory cells in the hex viewer and nametable visualizer (`MemoryAccessCounter::GetNametableChangedData`, `[Core/MemoryAccessCounter.cpp:128-145]()`).

Sources: `[Core/Debugger.cpp:53-57]()`, `[Core/CodeDataLogger.cpp:1-40]()`, `[Core/MemoryAccessCounter.cpp:11-113]()`

---

# Page: Disassembly and Code Viewers

# Disassembly and Code Viewers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/Disassembler.cpp](Core/Disassembler.cpp)
- [Core/Disassembler.h](Core/Disassembler.h)
- [Core/DisassemblyInfo.cpp](Core/DisassemblyInfo.cpp)
- [Core/DisassemblyInfo.h](Core/DisassemblyInfo.h)
- [GUI.NET/Controls/MesenNumericUpDown.cs](GUI.NET/Controls/MesenNumericUpDown.cs)
- [GUI.NET/Debugger/CodeTooltipManager.cs](GUI.NET/Debugger/CodeTooltipManager.cs)
- [GUI.NET/Debugger/Controls/BaseScrollableTextboxUserControl.cs](GUI.NET/Debugger/Controls/BaseScrollableTextboxUserControl.cs)
- [GUI.NET/Debugger/Controls/CodeViewerActions.Designer.cs](GUI.NET/Debugger/Controls/CodeViewerActions.Designer.cs)
- [GUI.NET/Debugger/Controls/CodeViewerActions.cs](GUI.NET/Debugger/Controls/CodeViewerActions.cs)
- [GUI.NET/Debugger/Controls/ICodeViewer.cs](GUI.NET/Debugger/Controls/ICodeViewer.cs)
- [GUI.NET/Debugger/Controls/ctrlCodeScrollbar.cs](GUI.NET/Debugger/Controls/ctrlCodeScrollbar.cs)
- [GUI.NET/Debugger/Controls/ctrlDebuggerCode.Designer.cs](GUI.NET/Debugger/Controls/ctrlDebuggerCode.Designer.cs)
- [GUI.NET/Debugger/Controls/ctrlDebuggerCode.cs](GUI.NET/Debugger/Controls/ctrlDebuggerCode.cs)
- [GUI.NET/Debugger/Controls/ctrlFindOccurrences.cs](GUI.NET/Debugger/Controls/ctrlFindOccurrences.cs)
- [GUI.NET/Debugger/Controls/ctrlMemoryAccessCounters.Designer.cs](GUI.NET/Debugger/Controls/ctrlMemoryAccessCounters.Designer.cs)
- [GUI.NET/Debugger/Controls/ctrlMemoryAccessCounters.cs](GUI.NET/Debugger/Controls/ctrlMemoryAccessCounters.cs)
- [GUI.NET/Debugger/Controls/ctrlMemoryAccessCounters.resx](GUI.NET/Debugger/Controls/ctrlMemoryAccessCounters.resx)
- [GUI.NET/Debugger/Controls/ctrlScrollableTextbox.cs](GUI.NET/Debugger/Controls/ctrlScrollableTextbox.cs)
- [GUI.NET/Debugger/Controls/ctrlScrollableTextbox.designer.cs](GUI.NET/Debugger/Controls/ctrlScrollableTextbox.designer.cs)
- [GUI.NET/Debugger/Controls/ctrlSourceViewer.Designer.cs](GUI.NET/Debugger/Controls/ctrlSourceViewer.Designer.cs)
- [GUI.NET/Debugger/Controls/ctrlSourceViewer.cs](GUI.NET/Debugger/Controls/ctrlSourceViewer.cs)
- [GUI.NET/Debugger/Controls/ctrlTextbox.cs](GUI.NET/Debugger/Controls/ctrlTextbox.cs)
- [GUI.NET/Debugger/TooltipForm.cs](GUI.NET/Debugger/TooltipForm.cs)
- [GUI.NET/Debugger/frmCodePreviewTooltip.cs](GUI.NET/Debugger/frmCodePreviewTooltip.cs)
- [GUI.NET/Debugger/frmCodeTooltip.cs](GUI.NET/Debugger/frmCodeTooltip.cs)
- [GUI.NET/Debugger/frmGoToAll.Designer.cs](GUI.NET/Debugger/frmGoToAll.Designer.cs)
- [GUI.NET/Debugger/frmGoToAll.cs](GUI.NET/Debugger/frmGoToAll.cs)
- [GUI.NET/Debugger/frmGoToAll.resx](GUI.NET/Debugger/frmGoToAll.resx)
- [GUI.NET/Debugger/frmOpCodeTooltip.cs](GUI.NET/Debugger/frmOpCodeTooltip.cs)
- [GUI.NET/ImageExtensions.cs](GUI.NET/ImageExtensions.cs)

</details>



## Purpose and Scope
This page covers the architecture and implementation of Mesen's disassembly subsystem and code viewing tools. The architecture spans both the C++ emulation core (responsible for parsing 6502/65C02/unofficial opcodes, maintaining disassembly caches, and resolving labels) and the C# WinForms frontend (`GUI.NET`), which provides high-performance custom text rendering (`ctrlTextbox`), interactive code/source viewers (`ctrlDebuggerCode`, `ctrlSourceViewer`), context actions (`CodeViewerActions`), and advanced hover tooltips (`frmCodeTooltip`, `CodeTooltipManager`).

Sources: `Core/Disassembler.h`, `GUI.NET/Debugger/Controls/ctrlDebuggerCode.cs`, `GUI.NET/Debugger/Controls/ctrlTextbox.cs`

---

## 1. Disassembler and DisassemblyInfo (Core C++)

The C++ core implements the low-level decoding logic for NES CPU instructions. This subsystem converts raw memory bytes into structured disassembly records.

### The `Disassembler` Class
The `Disassembler` class (`[Core/Disassembler.h:19-56]()`) orchestrates opcode table generation, cache building, and disassembly retrieval. 
* **Opcode Tables:** `BuildOpCodeTables` (`[Core/Disassembler.cpp:40-160]`) populates static arrays mapping byte values to instruction names, addressing modes (`AddrMode`), operand sizes, and whether an opcode is unofficial.
* **Caching Mechanism:** To avoid re-decoding memory on every frame or redraw, `Disassembler` maintains dedicated vectors of shared pointers to `DisassemblyInfo` for PRG ROM (`_disassembleCache`), Work RAM (`_disassembleWorkRamCache`), Save RAM (`_disassembleSaveRamCache`), and internal memory (`_disassembleMemoryCache`) (`[Core/Disassembler.h:26-29]`).
* **Cache Management:** `Reset()` (`[Core/Disassembler.cpp:27-38]`) clears and initializes these caches based on mapper memory sizes.

### The `DisassemblyInfo` Class
Each decoded instruction is encapsulated by a `DisassemblyInfo` instance (`[Core/DisassemblyInfo.h:9-46]()`).
* **Initialization:** `Initialize` (`[Core/DisassemblyInfo.cpp:151-179]()`) reads opcode bytes using `MemoryManager::DebugRead`, determining instruction size (`_opSize`) and addressing mode (`_opMode`).
* **String Formatting:** `ToString` (`[Core/DisassemblyInfo.cpp:41-133]()`) formats the instruction into assembly text, evaluating operands, handling zero-page extension options, and querying `LabelManager` to replace numeric addresses with human-readable labels.
* **Effective Address & Jump Resolution:** Methods like `GetEffectiveAddress` (`[Core/DisassemblyInfo.h:33]()`), `GetMemoryValue` (`[Core/DisassemblyInfo.cpp:186-202]()`), and `GetJumpDestination` (`[Core/DisassemblyInfo.cpp:204-208]()`) calculate target addresses and read live memory values during debugging sessions.

```mermaid
graph TD
    MM[MemoryManager] -->|DebugRead| DA[Disassembler]
    DA -->|BuildCache| DI[DisassemblyInfo]
    LM[LabelManager] -->|GetLabel| DI
    DI -->|ToString| OUT[Formatted Assembly Line]

    sub_title["Data Flow: Core Disassembly Generation"]
```
Sources: `Core/Disassembler.h`, `Core/Disassembler.cpp`, `Core/DisassemblyInfo.h`, `Core/DisassemblyInfo.cpp`

---

## 2. Text Rendering Engine (`ctrlTextbox` and `ctrlScrollableTextbox`)

To achieve high-performance rendering of thousands of lines of code without standard WinForms text control overhead, Mesen implements a custom GDI+ rendering engine in `GUI.NET`.

### `ctrlTextbox` Implementation
`ctrlTextbox` (`[GUI.NET/Debugger/Controls/ctrlTextbox.cs:17-1459]()`) inherits directly from `Control` and manages rendering, selection, and layout for text grids.
* **Virtualization & Buffering:** It operates on arrays of strings (`TextLines`, `TextLineNotes`, `Comments`, `Addressing`, `LineIndentations`) rather than a single monolithic string buffer.
* **Regex Parsing & Styling:** It uses a compiled regex (`_codeRegex`) (`[GUI.NET/Debugger/Controls/ctrlTextbox.cs:19]()`) to parse assembly components (labels, opcodes, operands, comments) and applies custom fonts and zoom ratios (`TextZoom`, `UpdateFont`) (`[GUI.NET/Debugger/Controls/ctrlTextbox.cs:125-146]()`).
* **Double Buffering:** `ResizeRedraw = true` and `DoubleBuffered = true` are enabled in the constructor (`[GUI.NET/Debugger/Controls/ctrlTextbox.cs:55-61]()`) to eliminate flicker during scrolling and resizing.

### `ctrlScrollableTextbox` and `ctrlCodeScrollbar`
* **`ctrlScrollableTextbox`** (`[GUI.NET/Debugger/Controls/ctrlScrollableTextbox.cs:17-592]()`) wraps `ctrlTextbox` with custom horizontal/vertical scrollbars and integrates an inline search panel (with `F3` / `Shift-F3` navigation).
* **`ctrlCodeScrollbar`** (`[GUI.NET/Debugger/Controls/ctrlCodeScrollbar.cs:12-285]()`) extends standard scrolling behavior by rendering code annotations directly onto the scrollbar track (e.g., background color providers, active line indicators, execution markers, and breakpoint highlights via `IScrollbarColorProvider`) (`[GUI.NET/Debugger/Controls/ctrlCodeScrollbar.cs:99-125]()`).

```mermaid
graph TD
    SB[ctrlScrollableTextbox] -->|Contains| TB[ctrlTextbox]
    SB -->|Tracks Position| CS[ctrlCodeScrollbar]
    CS -->|IScrollbarColorProvider| SCP[LineStyleProvider]
    TB -->|GDI+ Paint| WIN[WinForms Display Surface]

    sub_title["Code Entity Space: Text Rendering Architecture"]
```
Sources: `GUI.NET/Debugger/Controls/ctrlTextbox.cs`, `GUI.NET/Debugger/Controls/ctrlScrollableTextbox.cs`, `GUI.NET/Debugger/Controls/ctrlCodeScrollbar.cs`

---

## 3. Code Viewers and User Actions

The debugger provides specialized views for assembly instructions and high-level source files.

### `ctrlDebuggerCode` (Assembly Viewer)
`ctrlDebuggerCode` (`[GUI.NET/Debugger/Controls/ctrlDebuggerCode.cs:17-629]()`) implements `ICodeViewer` and manages disassembly presentation.
* **Active Address Tracking:** Tracks the program counter via `SetActiveAddress` and `SelectActiveAddress` (`[GUI.NET/Debugger/Controls/ctrlDebuggerCode.cs:106-120]()`).
* **Code Subroutines:** `GetCode` (`[GUI.NET/Debugger/Controls/ctrlDebuggerCode.cs:138-204]()`) extracts contiguous subroutine blocks starting from sub entry points up to `RTS`/`RTI` instructions for export or analysis.

### `ctrlSourceViewer` (High-Level Source Viewer)
`ctrlSourceViewer` (`[GUI.NET/Debugger/Controls/ctrlSourceViewer.cs:19-615]()`) implements `ICodeViewer` to display high-level source files (such as C or assembly files parsed via `Ld65DbgImporter`).
* **Symbol Mapping:** Maps PRG ROM addresses back to source file lines using `_symbolProvider.GetPrgAddress(...)` (`[GUI.NET/Debugger/Controls/ctrlSourceViewer.cs:101]`) and displays corresponding machine code bytes as inline or side notes (`[GUI.NET/Debugger/Controls/ctrlSourceViewer.cs:104-112]()`).

### `CodeViewerActions`
`CodeViewerActions` (`[GUI.NET/Debugger/Controls/CodeViewerActions.cs:16-666]()`) handles context menus, keyboard shortcuts, and configuration options.
* **Shortcut Binding:** Maps debugger shortcuts (e.g., `CodeWindow_ToggleBreakpoint`, `CodeWindow_SetNextStatement`, `CodeWindow_SwitchView`) through `InitShortcuts()` (`[GUI.NET/Debugger/Controls/CodeViewerActions.cs:47-74]()`).
* **Display Configuration:** `InitMenu` (`[GUI.NET/Debugger/Controls/CodeViewerActions.cs:76-139]()`) synchronizes UI settings like bytecode positioning (`ByteCodePosition`) and PRG address formatting (`PrgAddressPosition`).

```mermaid
graph TD
    CV[ICodeViewer Interface] --> CD[ctrlDebuggerCode]
    CV --> SV[ctrlSourceViewer]
    CD --> CA[CodeViewerActions]
    SV --> CA
    CA --> ST[ctrlScrollableTextbox]
    CD --> TM[CodeTooltipManager]
    SV --> TM

    sub_title["Code Entity Space: Code Viewer Hierarchy"]
```
Sources: `GUI.NET/Debugger/Controls/ctrlDebuggerCode.cs`, `GUI.NET/Debugger/Controls/ctrlSourceViewer.cs`, `GUI.NET/Debugger/Controls/CodeViewerActions.cs`

---

## 4. Tooltips and Global Navigation

To aid code inspection, Mesen includes hover tooltip managers and a global search utility.

### Tooltip Management (`CodeTooltipManager` and `frmCodeTooltip`)
* **Hover Detection:** `CodeTooltipManager` monitors mouse movement over code viewers to detect symbols, labels, or memory addresses under the cursor.
* **Preview Tooltips:** `frmCodeTooltip` (`[GUI.NET/Debugger/frmCodeTooltip.cs:16-120]()`) constructs a floating tooltip window containing key-value metadata and an embedded `ICodeViewer` instance (`ctrlDebuggerCode` or `ctrlSourceViewer`) providing a live preview of target subroutines or jump destinations (`[GUI.NET/Debugger/frmCodeTooltip.cs:77-98]()`).

### Global Navigation (`frmGoToAll`)
`frmGoToAll` (`[GUI.NET/Debugger/frmGoToAll.cs]()`) provides a unified search dialog (similar to IDE "Go to All" features) allowing users to instantly jump to any label, symbol, source line, or memory address across the entire emulation project workspace.

Sources: `GUI.NET/Debugger/frmCodeTooltip.cs`, `GUI.NET/Debugger/CodeTooltipManager.cs`, `GUI.NET/Debugger/frmGoToAll.cs`

---

# Page: Memory and Watch Tools

# Memory and Watch Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/Profiler.cpp](Core/Profiler.cpp)
- [Core/Profiler.h](Core/Profiler.h)
- [GUI.NET/Config/DebuggerShortcutsConfig.cs](GUI.NET/Config/DebuggerShortcutsConfig.cs)
- [GUI.NET/Controls/MyListView.cs](GUI.NET/Controls/MyListView.cs)
- [GUI.NET/Debugger/Breakpoint.cs](GUI.NET/Debugger/Breakpoint.cs)
- [GUI.NET/Debugger/BreakpointManager.cs](GUI.NET/Debugger/BreakpointManager.cs)
- [GUI.NET/Debugger/ByteColorProvider.cs](GUI.NET/Debugger/ByteColorProvider.cs)
- [GUI.NET/Debugger/ChrByteColorProvider.cs](GUI.NET/Debugger/ChrByteColorProvider.cs)
- [GUI.NET/Debugger/Controls/ctrlAddressList.cs](GUI.NET/Debugger/Controls/ctrlAddressList.cs)
- [GUI.NET/Debugger/Controls/ctrlBreakpoints.Designer.cs](GUI.NET/Debugger/Controls/ctrlBreakpoints.Designer.cs)
- [GUI.NET/Debugger/Controls/ctrlBreakpoints.cs](GUI.NET/Debugger/Controls/ctrlBreakpoints.cs)
- [GUI.NET/Debugger/Controls/ctrlHexViewer.Designer.cs](GUI.NET/Debugger/Controls/ctrlHexViewer.Designer.cs)
- [GUI.NET/Debugger/Controls/ctrlHexViewer.cs](GUI.NET/Debugger/Controls/ctrlHexViewer.cs)
- [GUI.NET/Debugger/Controls/ctrlHexViewer.resx](GUI.NET/Debugger/Controls/ctrlHexViewer.resx)
- [GUI.NET/Debugger/Controls/ctrlProfiler.Designer.cs](GUI.NET/Debugger/Controls/ctrlProfiler.Designer.cs)
- [GUI.NET/Debugger/Controls/ctrlProfiler.cs](GUI.NET/Debugger/Controls/ctrlProfiler.cs)
- [GUI.NET/Debugger/Controls/ctrlWatch.Designer.cs](GUI.NET/Debugger/Controls/ctrlWatch.Designer.cs)
- [GUI.NET/Debugger/Controls/ctrlWatch.cs](GUI.NET/Debugger/Controls/ctrlWatch.cs)
- [GUI.NET/Debugger/DebugWorkspaceManager.cs](GUI.NET/Debugger/DebugWorkspaceManager.cs)
- [GUI.NET/Debugger/HexBox/HexBox.cs](GUI.NET/Debugger/HexBox/HexBox.cs)
- [GUI.NET/Debugger/HexBox/IByteColorProvider.cs](GUI.NET/Debugger/HexBox/IByteColorProvider.cs)
- [GUI.NET/Debugger/WatchManager.cs](GUI.NET/Debugger/WatchManager.cs)
- [GUI.NET/Debugger/frmDbgPreferences.cs](GUI.NET/Debugger/frmDbgPreferences.cs)
- [GUI.NET/Debugger/frmMemoryViewer.Designer.cs](GUI.NET/Debugger/frmMemoryViewer.Designer.cs)
- [GUI.NET/Debugger/frmMemoryViewer.cs](GUI.NET/Debugger/frmMemoryViewer.cs)
- [GUI.NET/Debugger/frmProfiler.cs](GUI.NET/Debugger/frmProfiler.cs)
- [GUI.NET/Debugger/frmWatchWindow.cs](GUI.NET/Debugger/frmWatchWindow.cs)
- [GUI.NET/Forms/Cheats/ctrlCheatFinder.Designer.cs](GUI.NET/Forms/Cheats/ctrlCheatFinder.Designer.cs)
- [GUI.NET/Forms/Cheats/ctrlCheatFinder.cs](GUI.NET/Forms/Cheats/ctrlCheatFinder.cs)
- [GUI.NET/Forms/Config/BaseInputConfigForm.cs](GUI.NET/Forms/Config/BaseInputConfigForm.cs)
- [GUI.NET/Forms/Config/Controllers/frmMouseConfig.cs](GUI.NET/Forms/Config/Controllers/frmMouseConfig.cs)
- [GUI.NET/Forms/Config/Controllers/frmZapperConfig.cs](GUI.NET/Forms/Config/Controllers/frmZapperConfig.cs)

</details>



## Purpose and Scope
This section covers the technical implementation of Mesen's memory exploration, tracking, and profiling tools. This subsystem spans the Windows GUI frontend (`GUI.NET/Debugger/`) and the underlying emulation core (`Core/`), providing high-performance memory viewing via customized hex-editing components, dynamic watch evaluation, breakpoint administration, workspace persistence, and execution profiling.

---

## 1. Memory Viewer and HexBox Engine

The memory inspection subsystem centers around `frmMemoryViewer`, which hosts a `ctrlHexViewer` control wrapper wrapping the custom `HexBox` rendering engine (`Be.Windows.Forms`). 

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["frmMemoryViewer"] -->|Hosts| B["ctrlHexViewer"]
        B -->|Instantiates| C["StaticByteProvider"]
        C -->|P/Invoke Interop| D["InteropEmu.DebugGetMemoryState"]
        B -->|Renders UI| E["HexBox"]
        E -->|Processes Input| F["KeyInterpreter"]
    end
```
*Sources: `[GUI.NET/Debugger/frmMemoryViewer.cs:19-81]`, `[GUI.NET/Debugger/HexBox/HexBox.cs:19-100]`, `[GUI.NET/Debugger/Controls/ctrlHexViewer.cs:21-118]()`*

### Key Components & Data Flow
- **`frmMemoryViewer`**: Manages top-level configurations, auto-refresh intervals, memory type selection dropdowns (`DebugMemoryType`), and notification listeners (`InteropEmu.NotificationListener`) to update views when emulation state changes `[GUI.NET/Debugger/frmMemoryViewer.cs:21-87]()`.
- **`ctrlHexViewer`**: Acts as a container for the hex view, managing text zooming, column layouts, search options (`FindOptions`), and byte-level providers `[GUI.NET/Debugger/Controls/ctrlHexViewer.cs:21-118]()`.
- **`StaticByteProvider`**: Implements byte storage arrays retrieved from the core via `InteropEmu.DebugGetMemoryState()`. It exposes change events (`ByteChanged`, `BytesChanged`) that trigger core writes using `InteropEmu.DebugSetMemoryValue()` `[GUI.NET/Debugger/Controls/ctrlHexViewer.cs:81-118]()`.
- **`HexBox` & `KeyInterpreter`**: Renders raw memory bytes, column/row indicators, and text string columns. The nested `KeyInterpreter` class handles complex selection regions, mouse drag-select operations, and keyboard navigation `[GUI.NET/Debugger/HexBox/HexBox.cs:100-218]()`.
- **Byte Color Providers**: Classes implementing `IByteColorProvider` (such as `ByteColorProvider` and `ChrByteColorProvider`) supply dynamic background and text colors to the hex grid based on execution state flags (reads, writes, execution, code, data, breakpoints, and CHR tile draw metrics).

*Sources: `[GUI.NET/Debugger/frmMemoryViewer.cs:19-112]`, `[GUI.NET/Debugger/HexBox/HexBox.cs:1-230]`, `[GUI.NET/Debugger/Controls/ctrlHexViewer.cs:1-118]()`*

---

## 2. Watch Window System

The watch window evaluates custom expressions, memory addresses, or labels in real-time during execution pauses.

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["ctrlWatch"] -->|Requests Values| B["WatchManager"]
        B -->|Evaluates Expressions| C["InteropEmu / Expression Evaluator"]
        A -->|Handles Key Cmds| D["ProcessCmdKey"]
        A -->|Renders Grid| E["WatchListView"]
    end
```
*Sources: `[GUI.NET/Debugger/Controls/ctrlWatch.cs:30-141]()`*

### Implementation Details
- **`ctrlWatch`**: A user control built over a specialized `WatchListView` that manages rows of expressions and their calculated outputs `[GUI.NET/Debugger/Controls/ctrlWatch.cs:18-48]()`.
- **Expression Syntax**: Supports scalar addresses, labels, and memory slice notation (e.g., `[$10, 16]` or `[MyLabel, 4]`) parsed via regular expressions (`_watchAddressOrLabel`) to display multi-byte arrays `[GUI.NET/Debugger/Controls/ctrlWatch.cs:20-58]()`.
- **Change Tracking**: `WatchManager.GetWatchContent()` tracks previous values (`_previousValues`) to flag modified memory locations with error-text coloring (`ThemeHelper.Theme.ErrorTextColor`) when values update between pause states `[GUI.NET/Debugger/Controls/ctrlWatch.cs:100-141]()`.

*Sources: `[GUI.NET/Debugger/Controls/ctrlWatch.cs:1-190]()`*

---

## 3. Breakpoint Management and List

Breakpoints allow conditional or unconditional interruption of the CPU/PPU emulation loops upon read, write, or execution events.

### Architecture & Classes
- **`ctrlBreakpoints`**: A list-view interface displaying active breakpoints, toggle checkboxes, marked event markers (`☑`/`☐`), and type codes (`R/W/X`) `[GUI.NET/Debugger/Controls/ctrlBreakpoints.cs:61-96]()`.
- **`BreakpointManager`**: Central registry coordinating synchronization between the C# frontend GUI and the C++ execution core breakpoints `[GUI.NET/Debugger/BreakpointManager.cs]()`.
- **`Breakpoint`**: Data model representing individual rules:
  - `MemoryType`: Target space (`CpuMemory`, `PpuMemory`, `PrgRom`, `WorkRam`, `SaveRam`, etc.) `[GUI.NET/Debugger/Breakpoint.cs:13-28]()`.
  - `BreakOnRead`, `BreakOnWrite`, `BreakOnExec`: Trigger flags mapped to `BreakpointTypeFlags` `[GUI.NET/Debugger/Breakpoint.cs:29-35, 103-119]()`.
  - `AddressType`: Single address vs. address range specifications `[GUI.NET/Debugger/Breakpoint.cs:36-39]()`.
  - `Condition`: Custom conditional expression evaluation strings `[GUI.NET/Debugger/Breakpoint.cs:40]()`.

*Sources: `[GUI.NET/Debugger/Controls/ctrlBreakpoints.cs:61-96]`, `[GUI.NET/Debugger/Breakpoint.cs:11-75]()`*

---

## 4. Debug Workspaces and Symbol Management

Debug state persistence is handled by workspace managers that tie labels, breakpoints, and watch entries to specific ROM images.

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["DebugWorkspaceManager"] -->|Triggers Save| B["DebugWorkspace"]
        B -->|Collects Entries| C["WatchManager.WatchEntries"]
        B -->|Collects Labels| D["LabelManager.GetLabels"]
        B -->|Collects Breakpoints| E["BreakpointManager.Breakpoints"]
        A -->|Imports Symbols| F["Ld65DbgImporter / MesenLabelFile"]
    end
```
*Sources: `[GUI.NET/Debugger/DebugWorkspaceManager.cs:33-187]()`*

### Key Functions
- **`DebugWorkspaceManager.GetWorkspace()`**: Determines the active ROM name via `InteropEmu.GetRomInfo()`, loads associated workspace configuration files, applies default label sets if unpopulated, and pushes state arrays down into the core emulation engine `[GUI.NET/Debugger/DebugWorkspaceManager.cs:74-104]()`.
- **`DebugWorkspaceManager.SaveWorkspace()`**: Thread-safely serializes active watch lists, label mappings, and breakpoint collections to disk `[GUI.NET/Debugger/DebugWorkspaceManager.cs:33-45]()`.
- **Symbol Importers**: Supports automatic loading of CA65 `.dbg` files (`Ld65DbgImporter`), Mesen `.mlb` label files (`MesenLabelFile`), and NESASM `.fns` files `[GUI.NET/Debugger/DebugWorkspaceManager.cs:133-187]()`.

*Sources: `[GUI.NET/Debugger/DebugWorkspaceManager.cs:33-188]()`*

---

## 5. Performance Profiler

The profiler tool measures CPU time spent inside functions and subroutines to help identify performance bottlenecks.

### Architecture & Flow
- **`ctrlProfiler`**: Virtual-mode `ListView` front-end that periodically fetches profiling samples via `InteropEmu.DebugGetProfilerData()` `[GUI.NET/Debugger/Controls/ctrlProfiler.cs:43-62]()`.
- **`ListComparer`**: Implements custom sorting across columns including call counts, inclusive/exclusive cycle counts, percentage shares, average cycles per call, and min/max execution extremes `[GUI.NET/Debugger/Controls/ctrlProfiler.cs:160-191]()`.
- **C++ Core Backend**: Implemented in `Core/Profiler.cpp` and `Core/Profiler.h`, tracking call stacks, entry timestamps, and nested execution durations `[Core/Profiler.cpp]`, `[Core/Profiler.h]()`. Double-clicking an entry in `ctrlProfiler` invokes `OnFunctionSelected`, mapping relative addresses back to the disassembly view `[GUI.NET/Debugger/Controls/ctrlProfiler.cs:83-92]()`.

*Sources: `[GUI.NET/Debugger/Controls/ctrlProfiler.cs:43-193]`, `[Core/Profiler.cpp]`, `[Core/Profiler.h]()`*

---

# Page: Graphics and Event Debugging

# Graphics and Event Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/EventManager.cpp](Core/EventManager.cpp)
- [Core/EventManager.h](Core/EventManager.h)
- [GUI.NET/Debugger/Controls/ApuViewer/ctrlDmcInfo.Designer.cs](GUI.NET/Debugger/Controls/ApuViewer/ctrlDmcInfo.Designer.cs)
- [GUI.NET/Debugger/Controls/ApuViewer/ctrlEnvelopeInfo.Designer.cs](GUI.NET/Debugger/Controls/ApuViewer/ctrlEnvelopeInfo.Designer.cs)
- [GUI.NET/Debugger/Controls/ApuViewer/ctrlFrameCounterInfo.Designer.cs](GUI.NET/Debugger/Controls/ApuViewer/ctrlFrameCounterInfo.Designer.cs)
- [GUI.NET/Debugger/Controls/ApuViewer/ctrlSquareInfo.Designer.cs](GUI.NET/Debugger/Controls/ApuViewer/ctrlSquareInfo.Designer.cs)
- [GUI.NET/Debugger/Controls/ApuViewer/ctrlTriangleInfo.Designer.cs](GUI.NET/Debugger/Controls/ApuViewer/ctrlTriangleInfo.Designer.cs)
- [GUI.NET/Debugger/Controls/ctrlChrViewer.Designer.cs](GUI.NET/Debugger/Controls/ctrlChrViewer.Designer.cs)
- [GUI.NET/Debugger/Controls/ctrlChrViewer.cs](GUI.NET/Debugger/Controls/ctrlChrViewer.cs)
- [GUI.NET/Debugger/Controls/ctrlConsoleStatus.Designer.cs](GUI.NET/Debugger/Controls/ctrlConsoleStatus.Designer.cs)
- [GUI.NET/Debugger/Controls/ctrlConsoleStatus.cs](GUI.NET/Debugger/Controls/ctrlConsoleStatus.cs)
- [GUI.NET/Debugger/Controls/ctrlConsoleStatus.resx](GUI.NET/Debugger/Controls/ctrlConsoleStatus.resx)
- [GUI.NET/Debugger/Controls/ctrlControllerInput.cs](GUI.NET/Debugger/Controls/ctrlControllerInput.cs)
- [GUI.NET/Debugger/Controls/ctrlEventViewerPpuView.Designer.cs](GUI.NET/Debugger/Controls/ctrlEventViewerPpuView.Designer.cs)
- [GUI.NET/Debugger/Controls/ctrlEventViewerPpuView.cs](GUI.NET/Debugger/Controls/ctrlEventViewerPpuView.cs)
- [GUI.NET/Debugger/Controls/ctrlEventViewerPpuView.resx](GUI.NET/Debugger/Controls/ctrlEventViewerPpuView.resx)
- [GUI.NET/Debugger/Controls/ctrlNametableViewer.Designer.cs](GUI.NET/Debugger/Controls/ctrlNametableViewer.Designer.cs)
- [GUI.NET/Debugger/Controls/ctrlNametableViewer.cs](GUI.NET/Debugger/Controls/ctrlNametableViewer.cs)
- [GUI.NET/Debugger/Controls/ctrlPaletteViewer.Designer.cs](GUI.NET/Debugger/Controls/ctrlPaletteViewer.Designer.cs)
- [GUI.NET/Debugger/Controls/ctrlPaletteViewer.cs](GUI.NET/Debugger/Controls/ctrlPaletteViewer.cs)
- [GUI.NET/Debugger/Controls/ctrlSpriteViewer.Designer.cs](GUI.NET/Debugger/Controls/ctrlSpriteViewer.Designer.cs)
- [GUI.NET/Debugger/Controls/ctrlSpriteViewer.cs](GUI.NET/Debugger/Controls/ctrlSpriteViewer.cs)
- [GUI.NET/Debugger/ctrlPaletteDisplay.Designer.cs](GUI.NET/Debugger/ctrlPaletteDisplay.Designer.cs)
- [GUI.NET/Debugger/ctrlPaletteDisplay.cs](GUI.NET/Debugger/ctrlPaletteDisplay.cs)
- [GUI.NET/Debugger/ctrlPaletteDisplay.resx](GUI.NET/Debugger/ctrlPaletteDisplay.resx)
- [GUI.NET/Debugger/frmApuViewer.Designer.cs](GUI.NET/Debugger/frmApuViewer.Designer.cs)
- [GUI.NET/Debugger/frmApuViewer.cs](GUI.NET/Debugger/frmApuViewer.cs)
- [GUI.NET/Debugger/frmEventViewer.Designer.cs](GUI.NET/Debugger/frmEventViewer.Designer.cs)
- [GUI.NET/Debugger/frmEventViewer.cs](GUI.NET/Debugger/frmEventViewer.cs)
- [GUI.NET/Debugger/frmPpuViewer.Designer.cs](GUI.NET/Debugger/frmPpuViewer.Designer.cs)
- [GUI.NET/Debugger/frmPpuViewer.cs](GUI.NET/Debugger/frmPpuViewer.cs)
- [GUI.NET/Debugger/frmSelectColor.Designer.cs](GUI.NET/Debugger/frmSelectColor.Designer.cs)
- [GUI.NET/Debugger/frmSelectColor.cs](GUI.NET/Debugger/frmSelectColor.cs)
- [GUI.NET/Debugger/frmSelectColor.resx](GUI.NET/Debugger/frmSelectColor.resx)
- [GUI.NET/Forms/GraphicsExtensions.cs](GUI.NET/Forms/GraphicsExtensions.cs)

</details>



## Purpose and Scope
This section details Mesen's graphical inspection, event tracing, audio debugging, and live console state tools. These utilities bridge the emulation core and the C# WinForms frontend (`GUI.NET`), allowing developers to inspect VRAM state, analyze cycle-accurate PPU execution timelines, monitor APU channel registers, and manipulate live CPU/PPU states.

Sources: `[GUI.NET/Debugger/frmPpuViewer.cs:10-52](), [GUI.NET/Debugger/frmEventViewer.cs:16-30]()`

---

## 1. PPU Viewer Subsystem and Components

The PPU Viewer is unified under `frmPpuViewer`, which orchestrates four specialized sub-controls inside a tabbed interface (`[GUI.NET/Debugger/frmPpuViewer.cs:49-57]()`). It listens for emulation break or auto-refresh events through `InteropEmu.NotificationListener` to fetch updated VRAM frames asynchronously `[GUI.Test/Debugger/frmPpuViewer.cs:69-158]()`.

### Architectural Data Flow

```mermaid
graph TD
  A["frmPpuViewer"] -->|Polls / Notifies| B["InteropEmu"]
  B -->|DebugGetNametable| C["ctrlNametableViewer"]
  B -->|DebugGetChrBank| D["ctrlChrViewer"]
  B -->|DebugGetSprites| E["ctrlSpriteViewer"]
  B -->|DebugGetPalette| F["ctrlPaletteViewer"]
```
Sources: `[GUI.NET/Debugger/frmPpuViewer.cs:36-57](), [GUI.NET/Debugger/Controls/ctrlNametableViewer.cs:107-134]()`

### Nametable Viewer (`ctrlNametableViewer`)
`ctrlNametableViewer` renders all four nametables ($2\times2$ grid) combined with attribute table data, scrolling vectors, and pattern table base addresses `[GUI.NET/Debugger/Controls/ctrlNametableViewer.cs:19-134]()`. 
* **Data Retrieval**: `InteropEmu.DebugGetNametable()` fetches individual nametable tile indices, pixel data, and attribute mappings `[GUI.NET/Debugger/Controls/ctrlNametableViewer.cs:129-131]()`.
* **Tile Overlays**: Supports live PPU scroll position overlays, attribute grid lines, and tile modification highlighting by maintaining a cached clone of previous frame buffers `[GUI.NET/Debugger/Controls/ctrlNametableViewer.cs:55-63](), [GUI.NET/Debugger/Controls/ctrlNametableViewer.cs:114-118]()`.

Sources: `[GUI.NET/Debugger/Controls/ctrlNametableViewer.cs:19-134]()`

### CHR ROM/RAM Viewer (`ctrlChrViewer`)
`ctrlChrViewer` displays the two pattern table banks (Bank 0 and Bank 1) mapped in CHR memory `[GUI.NET/Debugger/Controls/ctrlChrViewer.cs:19-36]()`.
* **Interactivity**: Allows users to interactively edit tile data using a pencil tool, pick active palettes, and highlight CHR usage via Code Data Logger (CDL) data `[GUI.NET/Debugger/Controls/ctrlChrViewer.cs:51-67]()`.
* **Bank Rendering**: Calls `InteropEmu.DebugGetChrBank()` across banks with palette indexing and large sprite formatting flags `[GUI.NET/Debugger/Controls/ctrlChrViewer.cs:133-146]()`.

Sources: `[GUI.NET/Debugger/Controls/ctrlChrViewer.cs:19-147]()`

### Sprite Viewer (`ctrlSpriteViewer`)
`ctrlSpriteViewer` parses OAM (Object Attribute Memory) or CPU-mapped sprite pages to display active sprites `[GUI.NET/Debugger/Controls/ctrlSpriteViewer.cs:19-45]()`.
* **OAM Inspection**: Retrieves OAM byte arrays via `InteropEmu.DebugGetMemoryState(DebugMemoryType.SpriteMemory)` or a specified CPU page `[GUI.NET/Debugger/Controls/ctrlSpriteViewer.cs:107-116]()`.
* **Screen Preview**: Generates an overlay preview showing exact sprite bounding boxes and priorities relative to a virtual 256x240 NES screen canvas `[GUI.NET/Debugger/Controls/ctrlSpriteViewer.cs:164-165]()`.

Sources: `[GUI.NET/Debugger/Controls/ctrlSpriteViewer.cs:19-121]()`

### Palette Viewer (`ctrlPaletteViewer`)
`ctrlPaletteViewer` maps palette RAM ($0x3F00–$0x3F1F) into background and sprite palette blocks `[GUI.NET/Debugger/Controls/ctrlPaletteViewer.cs:18-47]()`.
* **Color Inspection**: Retrieves raw palette bytes using `InteropEmu.DebugGetMemoryState(DebugMemoryType.PaletteMemory)` and decoded RGBA values via `InteropEmu.DebugGetPalette()` `[GUI.NET/Debugger/Controls/ctrlPaletteViewer.cs:43-47]()`.
* **Editing**: Supports direct hex/RGB color code copying and modal color substitution via `frmSelectColor` `[GUI.NET/Debugger/Controls/ctrlPaletteViewer.cs:119-135](), [GUI.NET/Debugger/Controls/ctrlPaletteViewer.cs:150-162]()`.

Sources: `[GUI.NET/Debugger/Controls/ctrlPaletteViewer.cs:18-47]()`

---

## 2. Event Viewer and Timeline Analysis

The Event Viewer (`frmEventViewer`) visualizes PPU register writes, mapper operations, interrupts (NMI/IRQ), and sprite zero hits across individual scanlines and PPU cycles `[GUI.NET/Debugger/frmEventViewer.cs:16-88]()`.

### Scanline/Cycle Mapping Pipeline

```mermaid
graph TD
  A["frmEventViewer"] -->|Triggers Snapshot| B["ctrlEventViewerPpuView"]
  B -->|InteropEmu.TakeEventSnapshot| C["InteropEmu"]
  C -->|Core Snapshot Call| D["EventManager.cpp"]
  D -->|Buffers Events| E["InteropEmu.GetEventViewerOutput"]
  E -->|Returns Pixel Array| B
  B -->|Renders Timeline Bitmap| A
```
Sources: `[GUI.NET/Debugger/Controls/ctrlEventViewerPpuView.cs:47-95](), [GUI.NET/Debugger/frmEventViewer.cs:16-112]()`

* **Event Filtering**: `ctrlEventViewerPpuView.ShowEvent(DebugEventInfo evt)` evaluates filter configuration rules for PPU registers ($2000–$2007), mapper register accesses, and DMA reads `[GUI.NET/Debugger/Controls/ctrlEventViewerPpuView.cs:53-90]()`.
* **Snapshot Processing**: `InteropEmu.TakeEventSnapshot()` collects execution events from `EventManager`, which are rendered into an interactive pixel buffer complete with hover coordinates and scanline-cycle overlay indicators `[GUI.NET/Debugger/Controls/ctrlEventViewerPpuView.cs:47-51](), [GUI.NET/Debugger/Controls/ctrlEventViewerPpuView.cs:160-178]()`.

Sources: `[GUI.NET/Debugger/Controls/ctrlEventViewerPpuView.cs:19-95]()`

---

## 3. APU Viewer Subsystem

The APU Viewer (`frmApuViewer`) provides real-time channel inspection for the RP2A03 sound generation unit.
* **Channels**: Groups register states and output waveforms into specialized controls for Square 1, Square 2, Triangle, Noise, DMC, and the Frame Counter.
* **Data Flow**: Interfaces with core APU state structures to display envelope volumes, sweep units, frequency timers, linear counter states, and active sample buffer lengths.

Sources: `[GUI.NET/Debugger/frmApuViewer.cs:1-20]()`

---

## 4. Console Status and Live Register Inspection

`ctrlConsoleStatus` provides a live-updating dashboard for CPU registers, flags, PPU control/mask states, stack memory, and controller input devices `[GUI.NET/Debugger/Controls/ctrlConsoleStatus.cs:16-118]()`.

* **Entity Binding**: Uses `EntityBinder` to map `CPUState`, `PPUControlFlags`, and `PPUStatusFlags` directly to form textboxes and checkboxes `[GUI.NET/Debugger/Controls/ctrlConsoleStatus.cs:24-77]()`.
* **State Modification**: When values are edited in the UI, `ApplyChanges()` parses modifications, reconstructs packed PPU control/mask registers (`state.PPU.State.Mask`, `state.PPU.State.Control`), and commits the updated state back to the emulator core via `InteropEmu.DebugSetState(state)` `[GUI.NET/Debugger/Controls/ctrlConsoleStatus.cs:138-190]()`.
* **Stack Inspection**: Reads the top of the stack dynamically from CPU stack pointer ($0x100 + SP$) down to $0x1FF$ using `InteropEmu.DebugGetMemoryValue()` `[GUI.NET/Debugger/Controls/ctrlConsoleStatus.cs:110-123]()`.

Sources: `[GUI.NET/Debugger/Controls/ctrlConsoleStatus.cs:16-136]()`

---

# Page: Symbols, Labels and Assembler

# Symbols, Labels and Assembler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/Assembler.cpp](Core/Assembler.cpp)
- [Core/Assembler.h](Core/Assembler.h)
- [GUI.NET/Debugger/Controls/ctrlFunctionList.Designer.cs](GUI.NET/Debugger/Controls/ctrlFunctionList.Designer.cs)
- [GUI.NET/Debugger/Controls/ctrlFunctionList.cs](GUI.NET/Debugger/Controls/ctrlFunctionList.cs)
- [GUI.NET/Debugger/Controls/ctrlLabelList.Designer.cs](GUI.NET/Debugger/Controls/ctrlLabelList.Designer.cs)
- [GUI.NET/Debugger/Controls/ctrlLabelList.cs](GUI.NET/Debugger/Controls/ctrlLabelList.cs)
- [GUI.NET/Debugger/DbgImporter.cs](GUI.NET/Debugger/DbgImporter.cs)
- [GUI.NET/Debugger/DebugWindowManager.cs](GUI.NET/Debugger/DebugWindowManager.cs)
- [GUI.NET/Debugger/LabelManager.cs](GUI.NET/Debugger/LabelManager.cs)
- [GUI.NET/Debugger/MesenLabelFile.cs](GUI.NET/Debugger/MesenLabelFile.cs)
- [GUI.NET/Debugger/NesasmFnsImporter.cs](GUI.NET/Debugger/NesasmFnsImporter.cs)
- [GUI.NET/Debugger/frmAssembler.Designer.cs](GUI.NET/Debugger/frmAssembler.Designer.cs)
- [GUI.NET/Debugger/frmAssembler.cs](GUI.NET/Debugger/frmAssembler.cs)
- [GUI.NET/Debugger/frmAssembler.resx](GUI.NET/Debugger/frmAssembler.resx)
- [GUI.NET/Debugger/frmEditLabel.Designer.cs](GUI.NET/Debugger/frmEditLabel.Designer.cs)
- [GUI.NET/Debugger/frmEditLabel.cs](GUI.NET/Debugger/frmEditLabel.cs)
- [GUI.NET/Debugger/frmScript.Designer.cs](GUI.NET/Debugger/frmScript.Designer.cs)
- [GUI.NET/Debugger/frmScript.cs](GUI.NET/Debugger/frmScript.cs)

</details>



## Purpose and Scope
This section details the subsystems responsible for managing memory labels, importing external symbol formats (`.dbg`, `.mlb`, `.fns`), and providing an in-emulator 6502 assembly engine. The architecture spans the C# frontend (`GUI.NET/Debugger/`) and the C++ emulation core (`Core/Assembler.cpp`).

---

## 1. Label Manager and Code Labels

The label subsystem tracks user-defined and imported symbols across various address spaces in the NES architecture (Internal RAM, PRG ROM, Work RAM, Save RAM, and Registers). 

### Data Structures and Key Management
The `CodeLabel` class defined in `[GUI.NET/Debugger/LabelManager.cs:12-53]()` represents a single label entry. It stores the absolute `Address`, its `AddressType`, the `Label` string, an optional `Comment`, and a multi-byte `Length`. 

`LabelManager` (`[GUI.NET/Debugger/LabelManager.cs:55-219]`) acts as the static controller for all memory labels, maintaining internal maps such as `_labelsByKey` and `_reverseLookup`. Absolute addresses are mapped to internal composite keys via `GetKey`:

```csharp
private static UInt32 GetKey(UInt32 address, AddressType addressType)
{
    switch(addressType) {
        case AddressType.InternalRam: return address | 0x80000000;
        case AddressType.PrgRom: return address | 0E0000000;
        case AddressType.WorkRam: return address | 0xC0000000;
        case AddressType.SaveRam: return address | 0xA0000000;
        case AddressType.Register: return address | 0x60000000;
    }
    throw new Exception("Invalid type");
}
```
*Sources: `[GUI.NET/Debugger/LabelManager.cs:138-148]()`*

### Assert Evaluation Integration
`LabelManager` parses multi-line comments for assert assertions using `AssertRegex` (`[GUI.NET/Debugger/LabelManager.cs:58]`). When labels update, `UpdateAssertBreakpoints()` (`[GUI.NET/Debugger/LabelManager.cs:113-131]()`) compiles these assertions into execution breakpoints managed by `BreakpointManager`.

```mermaid
title "LabelManager and UI Integration"
graph TD
    subcode ["CodeEntitySpace"]
    LM["LabelManager (GUI.NET/Debugger/LabelManager.cs)"]
    CL["CodeLabel (GUI.NET/Debugger/LabelManager.cs)"]
    LL["ctrlLabelList (GUI.NET/Debugger/Controls/ctrlLabelList.cs)"]
    FL["frmEditLabel (GUI.NET/Debugger/frmEditLabel.cs)"]
    BM["BreakpointManager"]

    LL -->|"Edits via"| FL
    FL -->|"Creates/Updates"| CL
    CL -->|"Stored in"| LM
    LM -->|"OnLabelUpdated event"| LL
    LM -->|"UpdateAssertBreakpoints()"| BM
```
*Sources: `[GUI.NET/Debugger/LabelManager.cs:12-219]`, `[GUI.NET/Debugger/Controls/ctrlLabelList.cs:55-76]`, `[GUI.NET/Debugger/frmEditLabel.cs:24-41]()`*

Sources: `[GUI.NET/Debugger/LabelManager.cs:1-219]`, `[GUI.NET/Debugger/Controls/ctrlLabelList.cs:17-76]`, `[GUI.NET/Debugger/frmEditLabel.cs:15-131]()`

---

## 2. Mesen Label Files (.mlb)

Mesen uses a custom plain-text format (`.mlb`) for exporting and importing debugger labels. `MesenLabelFile` handles parsing and serialization.

### Import/Export Mechanics
The `MesenLabelFile.Import` method (`[GUI.NET/Debugger/MesenLabelFile.cs:15-118]()`) processes text lines split by colons (`:`). Each line follows a strict format based on memory type prefixes (`G`, `R`, `P`, `S`, `W`):
1. **Type Prefix**: Determines `AddressType` (`[GUI.NET/Debugger/MesenLabelFile.cs:37-44]()`).
2. **Address / Range**: Parses single hex addresses or ranges (e.g., `8000-800F`) (`[GUI.NET/Debugger/MesenLabelFile.cs:47-74]()`).
3. **Label Name**: Validated against `LabelManager.LabelRegex` (`[GUI.NET/Debugger/MesenLabelFile.cs:77-81]()`).
4. **Comment**: Optional trailing comment with newline translation (`[GUI.NET/Debugger/MesenLabelFile.cs:93-95]()`).

Exporting via `MesenLabelFile.Export` serializes all active labels from `LabelManager` sorted by type and address (`[GUI.NET/Debugger/MesenLabelFile.cs:120-137]()`).

Sources: `[GUI.NET/Debugger/MesenLabelFile.cs:13-138]()`

---

## 3. Symbol Importers (LD65 DBG and NESASM)

To support cross-compilation workflows, Mesen integrates third-party symbol file parsers.

### LD65 DBG Importer
`Ld65DbgImporter` (`[GUI.NET/Debugger/DbgImporter.cs:15-16]`) parses cc65/ld65 debug information files (`.dbg`). It extracts structured metadata through compiled regular expressions (`_segmentRegex`, `_fileRegex`, `_lineRegex`, `_spanRegex`, `_scopeRegex`, `_symbolRegex`) (`[GUI.NET/Debugger/DbgImporter.cs:41-48]()`):
- Maps PRG Rom addresses to source code line info (`GetSourceCodeLineInfo`) (`[GUI.NET/Debugger/DbgImporter.cs:86-93]()`).
- Resolves symbol definitions and cross-references (`GetSymbolDefinition`, `GetSymbolReferences`) (`[GUI.NET/Debugger/DbgImporter.cs:135-158]()`).

### NESASM Symbol Importer
`NesasmFnsImporter` (`[GUI.NET/Debugger/NesasmFnsImporter.cs]`) parses `.fns` symbol output generated by NESASM, mapping label names directly to absolute PRG or RAM addresses.

```mermaid
title "External Symbol Importer Pipeline"
graph TD
    subcode ["CodeEntitySpace"]
    DBG["Ld65DbgImporter (GUI.NET/Debugger/DbgImporter.cs)"]
    FNS["NesasmFnsImporter (GUI.NET/Debugger/NesasmFnsImporter.cs)"]
    MLB["MesenLabelFile (GUI.NET/Debugger/MesenLabelFile.cs)"]
    LM["LabelManager (GUI.NET/Debugger/LabelManager.cs)"]
    IE["InteropEmu / Core Debugger"]

    DBG -->|"Imports segments & symbols"| LM
    FNS -->|"Imports symbol map"| LM
    MLB -->|"Imports .mlb files"| LM
    LM -->|"DebugSetLabel()"| IE
```
*Sources: `[GUI.NET/Debugger/DbgImporter.cs:15-49]`, `[GUI.NET/Debugger/NesasmFnsImporter.cs]`, `[GUI.NET/Debugger/MesenLabelFile.cs:15-118]`, `[GUI.NET/Debugger/LabelManager.cs:150-177]()`*

Sources: `[GUI.NET/Debugger/DbgImporter.cs:15-160]`, `[GUI.NET/Debugger/NesasmFnsImporter.cs]`, `[GUI.NET/Debugger/MesenLabelFile.cs:15-118]()`

---

## 4. Built-in Assembler

The built-in assembler permits live inline assembly and modification of 6502 code inside the emulator.

### Frontend Window (`frmAssembler`)
`frmAssembler` (`[GUI.NET/Debugger/frmAssembler.cs:19-22]`) provides a text-editing interface backed by `FastColoredTextBox` (`[GUI.NET/Debugger/frmAssembler.cs:34]`) with syntax highlighting configured via `SyntaxDescriptor` (`[GUI.NET/Debugger/frmAssembler.cs:98-123]()`). As the user modifies instructions, `UpdateWindow` asynchronously invokes `InteropEmu.DebugAssembleCode` (`[GUI.NET/Debugger/frmAssembler.cs:176]`) and reflects the resulting bytecode in a hexadecimal view (`ctrlHexBox`) (`[GUI.NET/Debugger/frmAssembler.cs:52-58]()`).

### Core Assembler Backend (`Assembler.cpp`)
The C++ assembly engine (`[Core/Assembler.cpp:36-82]`) executes multi-pass parsing over raw source strings:
- **Instruction Regex Matching**: Uses `instRegex`, `byteRegex`, and `labelRegex` (`[Core/Assembler.cpp:11-14]()`) to capture mnemonics, addressing modes, operands, and inline comments.
- **`ProcessLine`**: Strips whitespace, evaluates `.byte` directives, assigns label tokens to `currentPassLabels`, and calls `AssembleInstruction` (`[Core/Assembler.cpp:36-82]()`).
- **Error Codes**: Returns specific `AssemblerSpecialCodes` (such as `ParsingError`, `InvalidHex`, `MissingOperand`, or `OperandOutOfRange`) when encountering malformed syntax (`[Core/Assembler.cpp:76-80]`, `[Core/Assembler.cpp:103-131]()`).

Sources: `[GUI.NET/Debugger/frmAssembler.cs:19-183]`, `[Core/Assembler.cpp:1-142]`, `[Core/Assembler.h]()`

---

# Page: Trace Logger and Text Hooker

# Trace Logger and Text Hooker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/TraceLogger.cpp](Core/TraceLogger.cpp)
- [Core/TraceLogger.h](Core/TraceLogger.h)
- [GUI.NET/Debugger/Controls/ctrlCharacterMappings.cs](GUI.NET/Debugger/Controls/ctrlCharacterMappings.cs)
- [GUI.NET/Debugger/Controls/ctrlTextHooker.Designer.cs](GUI.NET/Debugger/Controls/ctrlTextHooker.Designer.cs)
- [GUI.NET/Debugger/Controls/ctrlTextHooker.cs](GUI.NET/Debugger/Controls/ctrlTextHooker.cs)
- [GUI.NET/Debugger/frmTraceLogger.Designer.cs](GUI.NET/Debugger/frmTraceLogger.Designer.cs)
- [GUI.NET/Debugger/frmTraceLogger.cs](GUI.NET/Debugger/frmTraceLogger.cs)
- [GUI.NET/Debugger/frmTraceLogger.resx](GUI.NET/Debugger/frmTraceLogger.resx)

</details>



## Purpose and Scope
This page details the implementation of Mesen's Trace Logger and Text Hooker debugging subsystems. The **Trace Logger** captures instruction execution, CPU/PPU states, and custom expression-based filtering on the C++ core side (`Core/TraceLogger.cpp`), while providing a user configuration and viewing interface on the C# frontend (`GUI.NET/Debugger/frmTraceLogger.cs`). The **Text Hooker** (`GUI.NET/Debugger/Controls/ctrlTextHooker.cs`) extracts background nametable layouts and CHR graphics from PPU memory, rendering readable text via customizable tile-to-character mapping dictionaries (`GUI.NET/Debugger/Controls/ctrlCharacterMappings.cs`).

---

## 1. Trace Logger Backend Architecture (`Core/TraceLogger`)

The C++ `TraceLogger` class coordinates execution logging, tokenizes custom formatting strings into structured row parts, and evaluates conditional logging expressions before writing logs to disk or memory buffers.

### Format Parsing and Options
When settings are modified via `TraceLogger::SetOptions`, the format string is parsed using regular expressions into a collection of `RowPart` structures (`Core/TraceLogger.cpp:52-132`). Supported row data types include instruction bytes (`ByteCode`), disassembly strings (`Disassembly`), effective addresses, memory values, and CPU/PPU registers (`PC`, `A`, `X`, `Y`, `PS`, `SP`, `Cycle`, `Scanline`, `FrameCount`, `CycleCount`).

```cpp
enum class RowDataType
{
	Text = 0, ByteCode, Disassembly, EffectiveAddress, MemoryValue,
	Align, PC, A, X, Y, SP, PS, Cycle, Scanline, FrameCount, CycleCount
};
```
*[Core/TraceLogger.h:12-30]()*

If an execution condition is provided, it is parsed into Reverse Polish Notation (RPN) using `ExpressionEvaluator` to allow rapid evaluation per CPU instruction cycle (`Core/TraceLogger.cpp:58-66`).

```mermaid
graph TD
    A["TraceLoggerOptions"] -->|SetOptions| B["ExpressionEvaluator::GetRpnList"]
    A -->|Regex Match| C["std::sregex_iterator"]
    C -->|Constructs| D["vector<RowPart> _rowParts"]
    D -->|GetTraceRow| E["Formatted Log String"]

    sub-graph "Code Entity Space"
    B
    C
    D
    E
    end
```
**Sources:** `Core/TraceLogger.h:40-50`, `Core/TraceLogger.cpp:52-132`

---

## 2. Trace Logger Frontend (`frmTraceLogger`)

The WinForms user interface (`GUI.NET/Debugger/frmTraceLogger.cs`) maintains the trace log window, user preferences, font sizing, and log line counts. It uses an `EntityBinder` to bind form controls directly to the underlying `TraceLoggerOptions` struct (`GUI.NET/Debugger/frmTraceLogger.cs:45-61`).

```mermaid
graph TD
    A["frmTraceLogger"] -->|EntityBinder| B["TraceLoggerOptions"]
    A -->|tmrUpdateLog Timer| C["InteropEmu.DebugGetExecutionTrace"]
    C -->|Renders via| D["ctrlScrollableTextbox txtTraceLog"]
    A -->|OnFormClosing| E["InteropEmu.DebugStopTraceLogger"]

    sub-graph "Code Entity Space"
    A
    B
    C
    D
    E
    end
```
**Sources:** `GUI.NET/Debugger/frmTraceLogger.cs:22-62`, `GUI.NET/Debugger/frmTraceLogger.Designer.cs:69`

---

## 3. Text Hooker and Character Mappings

The Text Hooker (`GUI.NET/Debugger/Controls/ctrlTextHooker.cs`) extracts PPU nametable data, tile patterns, and scrolling offsets to reconstruct game script text in real-time.

### Data Extraction and Rendering Flow
1. **State Sampling**: `ctrlTextHooker::GetData()` retrieves scroll registers (`InteropEmu.DebugGetPpuScroll`), the current debug state, all four nametables (`InteropEmu.DebugGetNametable`), and PPU memory state (`InteropEmu.DebugGetMemoryState`) (`GUI.NET/Debugger/Controls/ctrlTextHooker.cs:64-77`).
2. **Tile Key Generation**: For each tile in the nametable, a color-independent tile pattern hash key is generated via `ctrlCharacterMapping::GetColorIndependentKey` (`GUI.NET/Debugger/Controls/ctrlTextHooker.cs:199-207`).
3. **Character Translation**: The key is looked up in `_charMappings` to yield the mapped character string (`GUI.NET/Debugger/Controls/ctrlTextHooker.cs:178-186`).
4. **Dakuten/Handakuten Resolution**: Japanese diacritics (Dakuten/Handakuten) are automatically detected and combined with preceding Kana characters (`GUI.NET/Debugger/Controls/ctrlTextHooker.cs:118-153`).

```mermaid
graph TD
    A["ctrlTextHooker::GetData"] -->|InteropEmu| B["PPU Nametables & Memory"]
    B -->|GetCharacter| C["ctrlTextHooker::GetTileKey"]
    C -->|GetMappedCharacter| D["ConcurrentDictionary _charMappings"]
    D -->|Result| E["txtSelectedText Textbox"]

    sub-graph "Code Entity Space"
    A
    B
    C
    D
    E
    end
```
**Sources:** `GUI.NET/Debugger/Controls/ctrlTextHooker.cs:64-186`, `GUI.NET/Debugger/Controls/ctrlCharacterMappings.cs:44-64`

### Character Mappings Management
The `ctrlCharacterMappings` class (`GUI.NET/Debugger/Controls/ctrlCharacterMappings.cs`) provides a visual tile editor interface. It manages CHR ROM/RAM banks, queries PPU memory blocks, and renders a 16x16 tile grid (`ctrlCharacterMappings.cs:20-64`) linked to individual `ctrlCharacterMapping` control slots (`ctrlCharacterMappings.cs:33-40`).

**Sources:** `GUI.NET/Debugger/Controls/ctrlCharacterMappings.cs:18-140`

---

# Page: Scripting (Lua API)

# Scripting (Lua API)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/LuaApi.cpp](Core/LuaApi.cpp)
- [Core/LuaApi.h](Core/LuaApi.h)
- [Core/LuaScriptingContext.cpp](Core/LuaScriptingContext.cpp)
- [Core/LuaScriptingContext.h](Core/LuaScriptingContext.h)
- [Core/ScriptHost.cpp](Core/ScriptHost.cpp)
- [Core/ScriptHost.h](Core/ScriptHost.h)
- [Core/ScriptingContext.cpp](Core/ScriptingContext.cpp)
- [Core/ScriptingContext.h](Core/ScriptingContext.h)

</details>



Mesen provides an integrated Lua scripting environment that allows users to interact with the emulation core in real time. Scripts can read and write memory, intercept CPU and PPU operations via callbacks, respond to system events (such as frame start, resets, NMI, and IRQ), draw custom debug graphics to the screen, and manipulate savestates or inputs. 

The scripting subsystem is structured around a multi-tier architecture spanning host management, abstract context handling, concrete Lua state bindings, and frontend editor integration. 

- For details on the runtime engine, API surface, callbacks, and bundled Lua libraries, see [Scripting Runtime and API Surface](#5.1).
- For details on the script editor interface (`frmScript`), text highlighting (`FastColoredTextBox`), and built-in example scripts, see [Script Window and Example Scripts](#5.2).

Sources: `Core/ScriptHost.cpp:1-83`(), `Core/ScriptingContext.cpp:1-216`(), `Core/LuaScriptingContext.cpp:1-157`()

---

## Architecture and Execution Flow

The scripting architecture decouples emulation event notification from the specific scripting language implementation through `ScriptHost` and `ScriptingContext`. When a script is loaded, `ScriptHost` [Core/ScriptHost.cpp:25-36]() instantiates a `LuaScriptingContext` [Core/LuaScriptingContext.cpp:13-96]() which manages the underlying `lua_State` instance [Core/LuaScriptingContext.cpp:62]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        SH["ScriptHost.cpp:ScriptHost"]
        SC["ScriptingContext.cpp:ScriptingContext"]
        LSC["LuaScriptingContext.cpp:LuaScriptingContext"]
        LA["LuaApi.cpp:LuaApi"]
    end

    subnl["Natural Language Space"]
        Host["Script Host Manager"] -->|Instantiates| AbstractCtx["Abstract Scripting Context"]
        AbstractCtx -->|Implemented by| LuaCtx["Lua Scripting Context"]
        LuaCtx -->|Exposes Bindings via| ApiLib["Lua API Table"]
    end

    SH --> SC
    SC --> LSC
    LSC --> LA
```
*Figure 1: Component mapping between natural language concepts and scripting code entities.*

Sources: `Core/ScriptHost.cpp:1-36`(), `Core/ScriptingContext.cpp:11-15`(), `Core/LuaScriptingContext.cpp:13-68`(), `Core/LuaApi.cpp:62-114`()

---

## Runtime Integration and Callbacks

Emulation events and memory operations are intercepted by the core and forwarded to active script instances via `ScriptHost`. The `LuaScriptingContext` translates these notifications into Lua callback invocations, supporting memory read/write/execute hooks as well as lifecycle events.

```mermaid
graph TD
    subcode["Code Entity Space"]
        ProcCPU["ScriptHost.cpp:ProcessCpuOperation"]
        CallMem["ScriptingContext.cpp:CallMemoryCallback"]
        IntCall["LuaScriptingContext.cpp:InternalCallMemoryCallback"]
        Hook["LuaScriptingContext.cpp:ExecutionCountHook"]
    end

    subnl["Natural Language Space"]
        CPUOp["CPU Memory Operation"] -->|Fires| ProcCPU
        ProcCPU -->|Routes to| CallMem
        CallMem -->|Invokes Lua Hook| IntCall
        IntCall -->|Guarded by Timer| Hook
    end

    ProcCPU --> CallMem
    CallMem --> IntCall
    IntCall --> Hook
```
*Figure 2: Execution path of memory operations and safety hooks.*

To prevent infinite loops in user scripts, execution counts are monitored via `LuaScriptingContext::ExecutionCountHook` [Core/LuaScriptingContext.cpp:50-55]() using a configurable timeout threshold (`_timeout`) [Core/LuaScriptingContext.cpp:11](). 

For full details on registering callbacks, custom draw commands, and memory operations, see [Scripting Runtime and API Surface](#5.1).

Sources: `Core/ScriptHost.cpp:38-66`(), `Core/ScriptingContext.cpp:46-60`(), `Core/LuaScriptingContext.cpp:50-136`()

---

# Page: Scripting Runtime and API Surface

# Scripting Runtime and API Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/DrawCommand.h](Core/DrawCommand.h)
- [Core/DrawLineCommand.h](Core/DrawLineCommand.h)
- [Core/DrawPixelCommand.h](Core/DrawPixelCommand.h)
- [Core/DrawRectangleCommand.h](Core/DrawRectangleCommand.h)
- [Core/DrawStringCommand.h](Core/DrawStringCommand.h)
- [Core/LuaApi.cpp](Core/LuaApi.cpp)
- [Core/LuaApi.h](Core/LuaApi.h)
- [Core/LuaScriptingContext.cpp](Core/LuaScriptingContext.cpp)
- [Core/LuaScriptingContext.h](Core/LuaScriptingContext.h)
- [Core/ScriptHost.cpp](Core/ScriptHost.cpp)
- [Core/ScriptHost.h](Core/ScriptHost.h)
- [Core/ScriptingContext.cpp](Core/ScriptingContext.cpp)
- [Core/ScriptingContext.h](Core/ScriptingContext.h)

</details>



## Purpose and Scope
This page details the scripting subsystem of Mesen, which provides real-time extensibility, debugging hooks, and On-Screen Display (OSD) rendering through a Lua integration layer. The runtime architecture is structured around host management classes (`ScriptHost`), abstract execution contexts (`ScriptingContext`), concrete Lua environments (`LuaScriptingContext`), and a comprehensive API binding layer (`LuaApi`).

---

## Scripting Architecture and Core Classes

The scripting architecture separates emulation core hooks from the underlying scripting language interpreter. 

* `ScriptHost`: Acts as the primary interface between the emulation `Debugger` and the scripting context, routing CPU operations, PPU operations, events, and savestate operations [Core/ScriptHost.h:8-27](), [Core/ScriptHost.cpp:9-82]().
* `ScriptingContext`: An abstract base class maintaining log history, callback routing data structures for memory ranges and events, and savestate buffering mechanisms [Core/ScriptingContext.h:18-78](), [Core/ScriptingContext.cpp:11-216]().
* `LuaScriptingContext`: A concrete subclass implementing Lua 5.x state management, safety hooks (`ExecutionCountHook`), embedded `LuaSocket` support, and script loading routines [Core/LuaScriptingContext.h:10-34](), [Core/LuaScriptingContext.cpp:13-156]().
* `LuaApi`: Exposes the `emu` library namespace to Lua scripts, translating script API calls into core operations [Core/LuaApi.h:13-90](), [Core/LuaApi.cpp:62-163]().

### Component Architecture

```mermaid
graph TD
    SH["ScriptHost"] --> SC["ScriptingContext (Abstract)"]
    SC --> LSC["LuaScriptingContext"]
    LSC --> LA["LuaApi"]
    LSC --> LS["lua_State / Lua Runtime"]
    LA --> DBG["Debugger"]
    LA --> CON["Console"]
    
    subPair1["Core/ScriptHost.h"] -.-> SH
    subPair2["Core/ScriptingContext.h"] -.-> SC
    subPair3["Core/LuaScriptingContext.h"] -.-> LSC
    subPair4["Core/LuaApi.h"] -.-> LA
```
Sources: [Core/ScriptHost.h:8-27](), [Core/ScriptingContext.h:18-78](), [Core/LuaScriptingContext.h:10-34](), [Core/LuaApi.h:13-90]()

---

## Script Lifecycle and Execution Flow

When a script is loaded via `ScriptHost::LoadScript`, a new `LuaScriptingContext` instance is created. The execution environment is initialized with standard libraries, `LuaSocket`/`mime`, and the `emu` API library [Core/LuaScriptingContext.cpp:57-96]().

```mermaid
sequenceDiagram
    participant SH as ScriptHost
    participant LSC as LuaScriptingContext
    participant LA as LuaApi
    participant Emu as Emulation Core
    
    SH->>LSC: LoadScript(scriptName, scriptContent, debugger)
    LSC->>LSC: luaL_newstate() & openlibs()
    LSC->>LA: SetContext(this)
    LSC->>LSC: luaL_loadbufferx() & lua_pcall()
    Note over LSC: Script Initialized (initDone = true)
    
    Emu->>SH: ProcessEvent(EventType::StartFrame)
    SH->>LSC: CallEventCallback(EventType::StartFrame)
    LSC->>LSC: InternalCallEventCallback()
    LSC->>LA: Execute Lua script callback
```
Sources: [Core/ScriptHost.cpp:25-36](), [Core/LuaScriptingContext.cpp:57-96](), [Core/LuaScriptingContext.cpp:138-156]()

### Execution Safety and Timeouts
To prevent infinite loops in user scripts, `LuaScriptingContext` registers a debug hook (`ExecutionCountHook`) using `lua_sethook` with a count mask of `1000` instructions [Core/LuaScriptingContext.cpp:50-55](), [Core/LuaScriptingContext.cpp:82](). If the execution time exceeds `_timeout` (default 1000 ms), an error is thrown:
```cpp
if(_context->_timer.GetElapsedMS() > _timeout) {
    luaL_error(lua, (std::string("Maximum execution time (") + std::to_string(_timeout) + " ms) exceeded.").c_str());
}
```
Sources: [Core/LuaScriptingContext.cpp:10-12](), [Core/LuaScriptingContext.cpp:50-55]()

---

## Callbacks and Interception

Scripts can register callbacks for memory access and emulation events.

### Memory Callbacks
Callbacks can be attached to specific address ranges for reads, writes, or execution. The `CallbackType` enum defines:
* `CpuRead` (0)
* `CpuWrite` (1)
* `CpuExec` (2)
* `PpuRead` (3)
* `PpuWrite` (4)

[Core/ScriptingContext.h:9-16](), [Core/LuaApi.h:90]()

When a memory operation occurs, `ScriptHost::ProcessCpuOperation` or `ProcessPpuOperation` invokes `ScriptingContext::CallMemoryCallback`, which triggers the Lua function reference stored in the registry [Core/ScriptHost.cpp:38-59](), [Core/ScriptingContext.cpp:46-51](), [Core/LuaScriptingContext.cpp:110-136](). Memory write/read callbacks can optionally return a modified integer value to alter memory contents dynamically [Core/LuaScriptingContext.cpp:128-132]().

### Event Callbacks
Events (`EventType`) include resets, NMI, IRQ, frame boundaries (`StartFrame`), and state loads [Core/LuaApi.h:90](), [Core/ScriptingContext.h:42](). Event callbacks execute without return parameters [Core/LuaScriptingContext.cpp:138-156]().

Sources: [Core/ScriptHost.cpp:38-66](), [Core/ScriptingContext.h:9-16](), [Core/LuaScriptingContext.cpp:110-156]()

---

## Drawing Commands and On-Screen Display (OSD)

Scripts can draw primitives directly onto the video output buffer using drawing commands. These commands inherit from `DrawCommand` [Core/DrawCommand.h:6-98]().

### Drawing Command Hierarchy

```mermaid
graph TD
    DC["DrawCommand (Abstract)"] --> DSC["DrawStringCommand"]
    DC --> DLC["DrawLineCommand"]
    DC --> DRC["DrawRectangleCommand"]
    DC --> DPC["DrawPixelCommand"]
    
    subPair1["Core/DrawCommand.h"] -.-> DC
    subPair2["Core/DrawStringCommand.h"] -.-> DSC
    subPair3["Core/DrawLineCommand.h"] -.-> DLC
    subPair4["Core/DrawRectangleCommand.h"] -.-> DRC
```
Sources: [Core/DrawCommand.h:6-98](), [Core/DrawStringCommand.h:5-161](), [Core/DrawLineCommand.h:5-42](), [Core/DrawRectangleCommand.h:5-47]()

### Pixel Blending and Overscan Handling
The base `DrawCommand` class implements clipping against overscan dimensions and handles alpha blending when drawing pixels [Core/DrawCommand.h:21-55]():
```cpp
__forceinline void BlendColors(uint8_t output[4], uint8_t input[4])
{
    uint8_t alpha = input[3] + 1;
    uint8_t invertedAlpha = 256 - input[3];
    output[0] = (uint8_t)((alpha * input[0] + invertedAlpha * output[0]) >> 8);
    output[1] = (uint8_t)((alpha * input[1] + invertedAlpha * output[1]) >> 8);
    output[2] = (uint8_t)((alpha * input[2] + invertedAlpha * output[2]) >> 8);
    output[3] = 0xFF;
}
```
Sources: [Core/DrawCommand.h:21-65]()

---

## Bundled Lua Library (`emu`)

The `emu` table exposes methods categorized into memory access, debugging control, drawing, input/output, and savestates [Core/LuaApi.cpp:62-113]().

| Category | Key Functions | Description |
| :--- | :--- | :--- |
| **Memory** | `emu.read`, `emu.write`, `emu.readWord`, `emu.writeWord` | Read/write CPU, PPU, or RAM memory spaces. |
| **Callbacks** | `emu.addMemoryCallback`, `emu.addEventCallback` | Register hooks for memory access or system events. |
| **Drawing** | `emu.drawString`, `emu.drawLine`, `emu.drawRectangle`, `emu.clearScreen` | Draw OSD graphics on the emulation frame buffer. |
| **Control** | `emu.reset`, `emu.stop`, `emu.breakExecution`, `emu.resume`, `emu.rewind` | Control emulation flow and debugger states. |
| **Savestates** | `emu.saveSavestate`, `emu.loadSavestate`, `emu.getSavestateData` | Manage and manipulate serialization states. |
| **Input** | `emu.isKeyPressed`, `emu.getInput`, `emu.setInput` | Query or override controller and keyboard inputs. |

Sources: [Core/LuaApi.cpp:62-113]()

---

# Page: Script Window and Example Scripts

# Script Window and Example Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/Assembler.cpp](Core/Assembler.cpp)
- [Core/Assembler.h](Core/Assembler.h)
- [Docs/content/apireference/Changelog.md](Docs/content/apireference/Changelog.md)
- [Docs/content/apireference/Drawing.md](Docs/content/apireference/Drawing.md)
- [Docs/content/apireference/Enums.md](Docs/content/apireference/Enums.md)
- [Docs/content/apireference/Misc.md](Docs/content/apireference/Misc.md)
- [GUI.NET/Debugger/DebugWindowManager.cs](GUI.NET/Debugger/DebugWindowManager.cs)
- [GUI.NET/Debugger/frmAssembler.Designer.cs](GUI.NET/Debugger/frmAssembler.Designer.cs)
- [GUI.NET/Debugger/frmAssembler.cs](GUI.NET/Debugger/frmAssembler.cs)
- [GUI.NET/Debugger/frmAssembler.resx](GUI.NET/Debugger/frmAssembler.resx)
- [GUI.NET/Debugger/frmScript.Designer.cs](GUI.NET/Debugger/frmScript.Designer.cs)
- [GUI.NET/Debugger/frmScript.cs](GUI.NET/Debugger/frmScript.cs)
- [GUI.NET/Dependencies/LuaScripts/DmcCapture.lua](GUI.NET/Dependencies/LuaScripts/DmcCapture.lua)
- [GUI.NET/Dependencies/LuaScripts/DrawMode.lua](GUI.NET/Dependencies/LuaScripts/DrawMode.lua)
- [GUI.NET/Dependencies/LuaScripts/Example.lua](GUI.NET/Dependencies/LuaScripts/Example.lua)
- [GUI.NET/Dependencies/LuaScripts/GameBoyMode.lua](GUI.NET/Dependencies/LuaScripts/GameBoyMode.lua)
- [GUI.NET/Dependencies/LuaScripts/Grid.lua](GUI.NET/Dependencies/LuaScripts/Grid.lua)
- [GUI.NET/Dependencies/LuaScripts/LogParallax.lua](GUI.NET/Dependencies/LuaScripts/LogParallax.lua)
- [GUI.NET/Dependencies/LuaScripts/ModifyScreen.lua](GUI.NET/Dependencies/LuaScripts/ModifyScreen.lua)
- [GUI.NET/Dependencies/LuaScripts/NtscSafeArea.lua](GUI.NET/Dependencies/LuaScripts/NtscSafeArea.lua)
- [GUI.NET/Dependencies/LuaScripts/ReverseMode.lua](GUI.NET/Dependencies/LuaScripts/ReverseMode.lua)
- [GUI.NET/Dependencies/LuaScripts/SpriteBox.lua](GUI.NET/Dependencies/LuaScripts/SpriteBox.lua)

</details>



### Purpose and Scope
This section details the implementation of the Lua script editing and management interface within the Mesen C# GUI frontend (`frmScript`), its underlying text rendering and autocomplete engines, its synchronization with the emulation core via interop listeners, and the bundled example scripts demonstrating the Lua API.

---

## 1. Script Editor Form Architecture (`frmScript`)

The script window is implemented as a WinForms form (`frmScript`) that extends `BaseForm` [GUI.NET/Debugger/frmScript.cs:21](). It provides an integrated development environment (IDE)-like workspace specifically tailored for writing, debugging, and executing Lua scripts against the running Mesen core.

Window creation and lifecycle management are coordinated centrally through `DebugWindowManager` [GUI.NET/Debugger/DebugWindowManager.cs:11-21](), which tracks opened debugger panes and ensures singleton or managed window instances.

### Code-to-System Mapping Diagram

```mermaid
graph TD
    A["User Opens Script Window"] --> B["DebugWindowManager.OpenScriptWindow"]
    B --> C["frmScript Constructor frmScript.cs"]
    C --> D["FastColoredTextBox txtScriptContent"]
    C --> E["AutocompleteMenu _popupMenu"]
    C --> F["InteropEmu.NotificationListener _notifListener"]
    F --> G["InteropEmu Console Events"]
```
Sources: `GUI.NET/Debugger/frmScript.cs:21-131`, `GUI.NET/Debugger/DebugWindowManager.cs:111-119`

---

## 2. Text Editing, Syntax Highlighting, and Autocomplete

The core text editing surface relies on the `FastColoredTextBox` component (`FastColoredTextBoxNS.FastColoredTextBox`) [GUI.NET/Debugger/frmScript.Designer.cs:70](). 

### Key Editing Subsystems:
* **Font and Styling Configuration**: The font family, style, size, and zoom level are loaded directly from user preferences (`ConfigManager.Config.DebugInfo`) [GUI.NET/Debugger/frmScript.cs:119-120]().
* **Autocomplete Engine**: An `AutocompleteMenu` is bound to `txtScriptContent` [GUI.NET/Debugger/frmScript.cs:55](). Available Lua API functions, enums, parameters, return values, and tooltips are dynamically populated from `_availableFunctions`, wrapping them into `MethodAutocompleteItem` instances with appropriate image indices (functions vs. enums) [GUI.NET/Debugger/frmScript.cs:63-88]().

```csharp
_popupMenu = new AutocompleteMenu(txtScriptContent, this);
_popupMenu.ImageList = new ImageList();
_popupMenu.ImageList.Images.Add(Resources.Enum);
_popupMenu.ImageList.Images.Add(Resources.Function);
```
Sources: `GUI.NET/Debugger/frmScript.cs:55-88`, `GUI.NET/Debugger/frmScript.Designer.cs:70`

---

## 3. Emulation Synchronization and Notifications

`frmScript` instantiates an `InteropEmu.NotificationListener` during its `OnLoad` lifecycle hook to listen for core state changes, such as game initialization, stopping, or pausing [GUI.NET/Debugger/frmScript.cs:123-130]().

### Notification Event Handling
The listener maps internal core events to GUI actions, such as resetting the active script identifier (`_scriptId`) or automatically restarting the script when a new game initialization completes if `mnuAutoRestart` is enabled:

```csharp
private void _notifListener_OnNotification(InteropEmu.NotificationEventArgs e)
{
    switch(e.NotificationType) {
        case InteropEmu.ConsoleNotificationType.EmulationStopped:
            this._scriptId = -1;
            break;
        case InteropEmu.ConsoleNotificationType.GameInitCompleted:
            bool wasRunning = this._scriptId >= 0;
            this._scriptId = -1;
            this.BeginInvoke((Action)(() => {
                lblScriptActive.Visible = false;
                if(e.NotificationType == InteropEmu.ConsoleNotificationType.GameInitCompleted && wasRunning && mnuAutoRestart.Checked) {
                    RunScript();
                }
            }));
            break;
    }
}
```
Sources: `GUI.NET/Debugger/frmScript.cs:123-174`

---

## 4. Bundled Lua Scripts and Example Walkthrough

Mesen includes a suite of built-in Lua scripts loaded during `frmScript` initialization [GUI.NET/Debugger/frmScript.cs:39-45](). These include:
* `Example.lua`
* `DmcCapture.lua`
* `DrawMode.lua`
* `GameBoyMode.lua`
* `Grid.lua`
* `LogParallax.lua`
* `ModifyScreen.lua`
* `NtscSafeArea.lua`
* `ReverseMode.lua`
* `SpriteBox.lua`

### Example: `LogParallax.lua`
The `LogParallax.lua` script demonstrates registering a memory callback on CPU writes to the PPU scroll register (`$2005`), reading emulation states, and rendering diagnostic drawing primitives directly onto the screen buffer [GUI.NET/Dependencies/LuaScripts/LogParallax.lua:1-19]().

```lua
PPUSCROLL = 0x2005
colorCode = 0x4000FF00

function onScroll(address, value)
  local state = emu.getState()
  emu.log("Scrolling change. Scanline: "..state.ppu.scanline.." Value:"..value)
  local color = colorCode + state.ppu.scanline
  emu.drawLine(0, state.ppu.scanline, 256, state.ppu.scanline, color, 1)
end

emu.addMemoryCallback(onScroll, emu.memCallbackType.cpuWrite, PPUSCROLL)
emu.displayMessage("Script", "Log Parallax")
```
Sources: `GUI.NET/Debugger/frmScript.cs:39-45`, `GUI.NET/Dependencies/LuaScripts/LogParallax.lua:1-20`

---

# Page: Platform Layers and Ports

# Platform Layers and Ports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/BaseSoundManager.cpp](Core/BaseSoundManager.cpp)
- [Core/BaseSoundManager.h](Core/BaseSoundManager.h)
- [Core/KeyManager.cpp](Core/KeyManager.cpp)
- [Core/KeyManager.h](Core/KeyManager.h)
- [Core/MMC1.h](Core/MMC1.h)
- [Core/MMC1_105.h](Core/MMC1_105.h)
- [Core/Sunsoft4.h](Core/Sunsoft4.h)
- [Libretro/LibretroKeyManager.h](Libretro/LibretroKeyManager.h)
- [Libretro/LibretroRenderer.h](Libretro/LibretroRenderer.h)
- [Libretro/LibretroSoundManager.h](Libretro/LibretroSoundManager.h)
- [Libretro/libretro.cpp](Libretro/libretro.cpp)
- [Libretro/stdafx.cpp](Libretro/stdafx.cpp)
- [Libretro/stdafx.h](Libretro/stdafx.h)
- [Linux/LinuxKeyManager.cpp](Linux/LinuxKeyManager.cpp)
- [Linux/LinuxKeyManager.h](Linux/LinuxKeyManager.h)
- [Linux/SdlRenderer.cpp](Linux/SdlRenderer.cpp)
- [Linux/SdlRenderer.h](Linux/SdlRenderer.h)
- [Linux/SdlSoundManager.cpp](Linux/SdlSoundManager.cpp)
- [Linux/SdlSoundManager.h](Linux/SdlSoundManager.h)
- [Mesen.sln](Mesen.sln)
- [Windows/Renderer.cpp](Windows/Renderer.cpp)
- [Windows/Renderer.h](Windows/Renderer.h)

</details>



This page provides an overview of Mesen's platform abstraction layers and alternate frontends. Mesen separates its core emulation logic from platform-specific APIs, allowing it to target Windows natively, Linux via SDL2, and cross-platform generic environments via a Libretro core.

---

## 6.1 Windows Platform Layer

The Windows platform layer provides native integration with Windows APIs, utilizing Direct3D 11 for hardware-accelerated video rendering via the `Renderer` class [Windows/Renderer.h:21-25](), DirectSound for low-latency audio mixing, and DirectInput/XInput for keyboard, mouse, and gamepad management. It also integrates DirectXTK for rendering UI overlays and fonts [Windows/Renderer.cpp:3-4]().

For deep technical details, see [Windows Platform Layer](#6.1).

Sources: `Windows/Renderer.h`, `Windows/Renderer.cpp`

---

## 6.2 Linux/SDL Platform Layer

The Linux and cross-platform SDL layer relies on SDL2 to provide windowing, input, and audio services without depending on Windows-specific libraries. The `SdlRenderer` handles SDL texture updates and rendering [Linux/SdlRenderer.h:26-27](), `SdlSoundManager` manages audio callbacks [Linux/SdlSoundManager.cpp:7-14](), and `LinuxKeyManager` processes keyboard events alongside `libevdev` integration for gamepads [Linux/LinuxKeyManager.h:18-19]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    SDLApp[""SdlRenderer""] -->|Implements| IRend[""IRenderingDevice""]
    SDLSnd[""SdlSoundManager""] -->|Implements| IAud[""IAudioDevice""]
    LinuxKey[""LinuxKeyManager""] -->|Implements| IKey[""IKeyManager""]
    
    IRend --> CoreConsole[""Console""]
    IAud --> CoreConsole
    IKey --> CoreConsole
```
*Diagram: Linux/SDL platform subsystem interacting with the emulation core.*

For deep technical details, see [Linux/SDL Platform Layer](#6.2).

Sources: `Linux/SdlRenderer.h`, `Linux/SdlRenderer.cpp`, `Linux/SdlSoundManager.cpp`, `Linux/LinuxKeyManager.h`

---

## 6.3 Libretro Core

The Libretro port exposes Mesen as a dynamic library compliant with the Libretro API (`libretro.h`), allowing it to run inside frontends like RetroArch. The entry point is defined in `libretro.cpp`, which manages the core lifetime, configuration variables, and embedded game database (`MesenDB.inc`) [Libretro/libretro.cpp:9-54](). It coordinates specialized managers such as `LibretroRenderer`, `LibretroSoundManager`, and `LibretroKeyManager` to bridge Libretro callbacks with Mesen's core `Console` instance [Libretro/libretro.cpp:56-60]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    LibretroAPI[""libretro.cpp""] -->|Initializes| Cons[""std::shared_ptr<Console>""]
    LibretroAPI -->|Owns| Rend[""std::unique_ptr<LibretroRenderer>""]
    LibretroAPI -->|Owns| Snd[""std::unique_ptr<LibretroSoundManager>""]
    LibretroAPI -->|Owns| Key[""std::unique_ptr<LibretroKeyManager>""]
    
    Rend -->|Updates Frame| VidRend[""VideoRenderer""]
    Snd -->|Plays Buffer| SndMix[""SoundMixer""]
    Key -->|Polls Inputs| CtrlMan[""ControlManager""]
```
*Diagram: Libretro integration mapping Libretro entry points to core subsystems.*

For deep technical details, see [Libretro Core](#6.3).

Sources: `Libretro/libretro.cpp`, `Libretro/LibretroRenderer.h`, `Libretro/LibretroSoundManager.h`

---

# Page: Windows Platform Layer

# Windows Platform Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/IAudioDevice.h](Core/IAudioDevice.h)
- [Core/IKeyManager.h](Core/IKeyManager.h)
- [GUI.NET/Forms/Config/frmGetKey.cs](GUI.NET/Forms/Config/frmGetKey.cs)
- [Windows/DirectInputManager.cpp](Windows/DirectInputManager.cpp)
- [Windows/DirectInputManager.h](Windows/DirectInputManager.h)
- [Windows/Renderer.cpp](Windows/Renderer.cpp)
- [Windows/Renderer.h](Windows/Renderer.h)
- [Windows/SoundManager.cpp](Windows/SoundManager.cpp)
- [Windows/SoundManager.h](Windows/SoundManager.h)
- [Windows/WindowsKeyManager.cpp](Windows/WindowsKeyManager.cpp)
- [Windows/WindowsKeyManager.h](Windows/WindowsKeyManager.h)
- [Windows/XInputManager.cpp](Windows/XInputManager.cpp)
- [Windows/XInputManager.h](Windows/XInputManager.h)

</details>



## Purpose and Scope
The Windows Platform Layer bridges Mesen's platform-agnostic emulation core and GUI frontend with native Windows APIs. It implements concrete subsystems for video rendering via **Direct3D 11** and **DirectXTK**, audio output via **DirectSound 8**, and user input capture via **DirectInput 8**, **XInput**, and standard Win32 window message handlers.

---

## 1. Direct3D Video Renderer (`Renderer`)
The video rendering pipeline is managed by the `Renderer` class, which inherits from `BaseRenderer` and implements the core interface `IRenderingDevice` [Windows/Renderer.h:21](). It interfaces directly with Direct3D 11 (`ID3D11Device`, `ID3D11DeviceContext`, `IDXGISwapChain`) to present scaled NES frame buffers onto a Win32 HWND target [Windows/Renderer.h:24-29]().

### Key Architecture and Initialization
- **Device Creation & Cleanup**: `Renderer::InitDevice` and `Renderer::CleanupDevice` handle the lifecycle of the D3D11 rendering context, render target views, and texture buffers [Windows/Renderer.cpp:123-152]().
- **Texture Management**: Frames produced by the core's `VideoDecoder` are uploaded to GPU-side textures (`_pTexture`) via `Renderer::UpdateFrame` and rendered using custom scaling filters (`VideoResizeFilter`) [Windows/Renderer.h:46,104]().
- **DirectXTK Integration**: Text rendering, overlay stats, and HUD elements utilize DirectXTK's `SpriteBatch` and `SpriteFont` classes (`_font`, `_largeFont`, `_spriteBatch`) [Windows/Renderer.h:48-51]() to draw strings directly onto the swap chain back buffer [Windows/Renderer.cpp:3]().
- **Fullscreen Handling**: Fullscreen toggling and monitor resolution matching are governed by `Renderer::SetFullscreenMode`, which reconfigures swap chain states and window bounds dynamically [Windows/Renderer.cpp:32-40]().

### Video Rendering Data Flow
```mermaid
graph TD
    subcode["Core Space"]
    CoreConsole["Console::GetVideoDecoder()"] --> VideoDec["VideoDecoder::GetScreenSize()"]
    
    subrenderer["Windows Platform Layer"]
    VideoDec -->|FrameBuffer| RendererUpdate["Renderer::UpdateFrame()"]
    RendererUpdate --> TexLock["SimpleLock _textureLock"]
    TexLock --> D3D11Tex["ID3D11Texture2D _pTexture"]
    D3D11Tex --> D3DContext["ID3D11DeviceContext::UpdateSubresource()"]
    D3DContext --> DrawScreen["Renderer::DrawNESScreen()"]
    DrawScreen --> SpriteTK["DirectXTK SpriteBatch / SpriteFont"]
    SpriteTK --> SwapChain["IDXGISwapChain::Present()"]
```
*Sources: [Windows/Renderer.cpp:1-122](), [Windows/Renderer.h:21-105]()*

---

## 2. DirectSound Audio Subsystem (`SoundManager`)
Audio output on Windows is handled by the `SoundManager` class, inheriting from `BaseSoundManager` and implementing `IAudioDevice` [Windows/SoundManager.h:14](). It interfaces with **DirectSound 8** to achieve low-latency sound mixing synchronized with the core's APU.

### Audio Initialization and Buffering
- **Device Enumeration**: `SoundManager::GetAvailableDeviceInfo()` enumerates active audio playback hardware using `DirectSoundEnumerateW` and `SoundManager::DirectSoundEnumProc` [Windows/SoundManager.cpp:29-50]().
- **Primary and Secondary Buffers**: `SoundManager::InitializeDirectSound` creates an `ID3D11` or `IDirectSound8` instance, sets cooperative priority levels (`DSSCL_PRIORITY`), configures a primary sound buffer with `WAVEFORMATEX` parameters (defaulting to 48kHz stereo), and initializes a circular secondary sound buffer (`ID3D11` / `ID3D10` or `IDirectSoundBuffer8`) [Windows/SoundManager.cpp:74-167]().
- **Buffer Synchronization**: Samples generated by `SoundMixer` are copied into the secondary buffer using thread-safe locking mechanisms (`SoundManager::CopyToSecondaryBuffer`), tracking write cursors to prevent underruns [Windows/SoundManager.cpp:203-214]().

### Audio Subsystem Data Flow
```mermaid
graph TD
    subcode["Core Space"]
    CoreAPU["Console::GetSoundMixer()"] --> AudioGen["SoundMixer::RegisterAudioDevice()"]

    subaudio["Windows Platform Layer"]
    AudioGen --> SoundMgr["SoundManager::PlayBuffer()"]
    SoundMgr --> DS8["IDirectSound8 DirectSoundCreate8"]
    DS8 --> PrimaryBuf["ID3D11/DirectSoundBuffer PrimaryBuffer"]
    PrimaryBuf --> SecBuf["ID3D11/IDirectSoundBuffer8 SecondaryBuffer"]
    SecBuf --> HWOutput["DirectSound Audio Hardware Output"]
```
*Sources: [Windows/SoundManager.cpp:1-167](), [Windows/SoundManager.h:14-53]()*

---

## 3. Input Managers (`WindowsKeyManager`, `DirectInputManager`, `XInputManager`)
Input handling on the Windows platform is split across three primary classes that feed into Mesen's core `ControlManager`:

### `WindowsKeyManager`
Implements `IKeyManager` [Windows/WindowsKeyManager.h:20]() and acts as the central aggregator for keyboard scan codes, mouse states [Windows/WindowsKeyManager.h:26-27](), and connected gamepads. It maintains internal maps for key names and codes (`_keyNames`, `_keyCodes`) [Windows/WindowsKeyManager.h:30-32]() and spawns a dedicated device polling thread (`WindowsKeyManager::StartUpdateDeviceThread`) [Windows/WindowsKeyManager.h:36,40]().

### `DirectInputManager`
Manages DirectInput 8 joystick enumeration and state polling [Windows/DirectInputManager.cpp:23-45]().
- **WMI XInput Filtering**: Because DirectInput enumerates XInput controllers as generic DirectInput devices, `DirectInputManager::IsXInputDevice` queries Windows Management Instrumentation (`Win32_PNPEntity`) looking for `"IG_"` device ID tokens to prevent duplicate gamepad handling [Windows/DirectInputManager.cpp:47-191]().

### `XInputManager`
Polls modern XBox and XInput-compatible controllers via `XInputGetState` [Windows/XInputManager.cpp:15-29]() across up to `XUSER_MAX_COUNT` ports [Windows/XInputManager.cpp:9](). It computes trigger thresholds and stick deadzones dynamically using user settings (`GetControllerDeadzoneRatio`) [Windows/XInputManager.cpp:60-73]().

### Input Processing Architecture
```mermaid
graph TD
    subinput["Windows Platform Layer"]
    WinMsg["Win32 Window Message / Hook"] --> WinKeyMgr["WindowsKeyManager::SetKeyState()"]
    WinKeyMgr --> CoreCtrl["IKeyManager / ControlManager"]

    subpoll["Polling Thread"]
    PollThread["WindowsKeyManager::UpdateDevices()"] --> DInput["DirectInputManager::RefreshState()"]
    PollThread --> XInput["XInputManager::RefreshState()"]
    
    DInput --> DIEnum["DirectInput8EnumDevices"]
    XInput --> XIState["XInputGetState"]
    
    DIEnum --> CoreCtrl
    XIState --> CoreCtrl
```
*Sources: [Windows/WindowsKeyManager.cpp:1-58](), [Windows/DirectInputManager.cpp:23-208](), [Windows/XInputManager.cpp:15-77]()*

---

## Summary of Platform Components
| Class Name | Primary API / Framework | Core Interface Implemented | Role |
| :--- | :--- | :--- | :--- |
| `Renderer` | Direct3D 11, DirectXTK | `IRenderingDevice`, `BaseRenderer` | Video frame upload, hardware scaling, OSD text rendering, full-screen display. |
| `SoundManager` | DirectSound 8 | `BaseSoundManager`, `IAudioDevice` | Audio device enumeration, primary/secondary buffer mixing, low-latency sync. |
| `WindowsKeyManager` | Win32, DirectInput, XInput | `IKeyManager` | Aggregates keyboard, mouse, and gamepad polling into core input states. |
| `DirectInputManager` | DirectInput 8, WMI | *Internal helper* | Legacy/generic gamepad enumeration with WMI-based XInput deduplication. |
| `XInputManager` | XInput | *Internal helper* | Modern Xbox controller state polling, trigger threshold checks, and deadzone mapping. |

*Sources: [Windows/Renderer.h:21](), [Windows/SoundManager.h:14](), [Windows/WindowsKeyManager.h:20](), [Windows/DirectInputManager.h:39](), [Windows/XInputManager.h:16]()*

---

# Page: Linux/SDL Platform Layer

# Linux/SDL Platform Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/BaseSoundManager.cpp](Core/BaseSoundManager.cpp)
- [Core/BaseSoundManager.h](Core/BaseSoundManager.h)
- [Linux/LinuxGameController.cpp](Linux/LinuxGameController.cpp)
- [Linux/LinuxGameController.h](Linux/LinuxGameController.h)
- [Linux/LinuxKeyManager.cpp](Linux/LinuxKeyManager.cpp)
- [Linux/LinuxKeyManager.h](Linux/LinuxKeyManager.h)
- [Linux/SdlRenderer.cpp](Linux/SdlRenderer.cpp)
- [Linux/SdlRenderer.h](Linux/SdlRenderer.h)
- [Linux/SdlSoundManager.cpp](Linux/SdlSoundManager.cpp)
- [Linux/SdlSoundManager.h](Linux/SdlSoundManager.h)
- [Linux/libevdev/event-names.h](Linux/libevdev/event-names.h)
- [Linux/libevdev/libevdev-int.h](Linux/libevdev/libevdev-int.h)
- [Linux/libevdev/libevdev-util.h](Linux/libevdev/libevdev-util.h)
- [Linux/libevdev/libevdev.c](Linux/libevdev/libevdev.c)
- [Linux/libevdev/libevdev.h](Linux/libevdev/libevdev.h)

</details>



## Purpose and Scope

The Linux/SDL platform layer serves as the native OS integration tier for Mesen on Linux distributions. It bridges the platform-agnostic emulation core—such as `Console`, `VideoRenderer`, `SoundMixer`, and `ControlManager`—with system-level multimedia and input libraries. Specifically, the subsystem relies on **SDL2** for window management, 2D hardware-accelerated rendering, and audio output, alongside **libevdev** for low-level Linux event device (`evdev`) gamepad polling.

Sources: `Linux/SdlRenderer.h:1-7`, `Linux/SdlSoundManager.h:1-4`, `Linux/LinuxKeyManager.h:1-5`, `Linux/LinuxGameController.h:1-6`

---

## 1. Video Rendering Subsystem (`SdlRenderer`)

The `SdlRenderer` class inherits from `IRenderingDevice` and `BaseRenderer` to manage frame presentation on Linux (`[Linux/SdlRenderer.h:26]()`). It interfaces with the core's `VideoRenderer` by registering itself as a rendering consumer (`[Linux/SdlRenderer.cpp:16-20]`).

### Initialization and Window Creation
During initialization (`Init()`), `SdlRenderer` activates the SDL video subsystem, creates an SDL window wrapper from a native window handle using `SDL_CreateWindowFrom()`, configures an OpenGL context hint, and instantiates an accelerated or software `SDL_Renderer` (`[Linux/SdlRenderer.cpp:39-76]`). A streaming texture (`SDL_PIXELFORMAT_ARGB8888`) is subsequently created to hold the NES frame buffer (`[Linux/SdlRenderer.cpp:78-83]`).

```mermaid
graph TD
    subgraph Core
        A["VideoRenderer"]
    end
    subgraph Linux/SDL Platform Layer
        B["SdlRenderer"] -->|Init()| C["SDL_CreateWindowFrom"]
        C --> D["SDL_CreateRenderer"]
        D --> E["SDL_CreateTexture"]
    end
    A -->|"RegisterRenderingDevice()"| B
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `Linux/SdlRenderer.cpp:39-91`, `Linux/SdlRenderer.h:26-32`*

### Frame Updating and Rendering Flow
* **`UpdateFrame()`**: Acquires a thread-safe lock (`_frameLock`) and copies incoming PPU frame data into the internal rendering buffer (`[Linux/SdlRenderer.cpp:139-154]`).
* **`Render()`**: Handles screen resizing via `SetScreenSize()`, locks the `SDL_Texture`, streams the pixel rows via `memcpy()`, handles pause screen overlays or performance counters, and triggers `SDL_RenderPresent()` (`[Linux/SdlRenderer.cpp:156-212]`).

Sources: `Linux/SdlRenderer.cpp:139-212`, `Linux/SdlRenderer.h:38-41`

---

## 2. Audio Subsystem (`SdlSoundManager`)

The `SdlSoundManager` class inherits from `BaseSoundManager` to manage audio streaming through the SDL audio backend (`[Linux/SdlSoundManager.h:3-7]`). 

### Audio Buffer Architecture and Callbacks
`SdlSoundManager` configures a 16-bit system audio spec (`AUDIO_S16SYS`) with a configurable sample rate and latency, routing playback through a circular ring buffer (`[Linux/SdlSoundManager.cpp:42-84]`). 

* **`FillAudioBuffer()`**: Static SDL audio callback that reads raw PCM data from the internal buffer and streams it to the audio device (`[Linux/SdlSoundManager.cpp:21-26]`).
* **`WriteToBuffer()` / `ReadFromBuffer()`**: Manage concurrent access and wrap-around offsets within the allocated audio buffer (`[Linux/SdlSoundManager.cpp:120-148]`).
* **`ProcessEndOfFrame()`**: Evaluates buffer latencies and triggers automatic recovery resets if buffer drift exceeds defined thresholds (`[Linux/SdlSoundManager.cpp:193-202]`).

```mermaid
graph TD
    subgraph Core
        A["SoundMixer"]
    end
    subgraph Linux/SDL Platform Layer
        B["SdlSoundManager"] -->|WriteToBuffer()| C["Circular Ring Buffer"]
        C -->|FillAudioBuffer()| D["SDL_AudioDevice"]
    end
    A -->|"PlayBuffer()"| B

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `Linux/SdlSoundManager.cpp:21-148`, `Linux/SdlSoundManager.h:7-29`*

Sources: `Linux/SdlSoundManager.cpp:1-202`, `Linux/SdlSoundManager.h:1-44`

---

## 3. Keyboard Input Management (`LinuxKeyManager`)

`LinuxKeyManager` implements the `IKeyManager` interface to track keyboard and mouse button states (`[Linux/SdlKeyManager.h:18]()`). It maintains comprehensive scan code definitions and lookup tables mapping keyboard strings and hardware key codes (`[Linux/LinuxKeyManager.cpp:8-221]`).

* **`RefreshState()` / `SetKeyState()`**: Updates internal boolean lookup arrays (`_keyState` and `_mouseState`) representing active hardware inputs (`[Linux/LinuxKeyManager.h:40-48]`).
* **`GetPressedKeys()`**: Enumerates currently asserted keys for emulation polling or UI shortcut processing (`[Linux/LinuxKeyManager.h:43]`).

Sources: `Linux/LinuxKeyManager.cpp:1-221`, `Linux/LinuxKeyManager.h:18-52`

---

## 4. Gamepad Support (`LinuxGameController` & `libevdev`)

Linux gamepad integration is implemented via `LinuxGameController`, which interfaces directly with the Linux kernel input subsystem using `libevdev` (`[Linux/LinuxGameController.cpp:1-14]`).

### Device Discovery and Event Thread
* **`GetController()`**: Scans `/dev/input/event*` nodes, opens matching file descriptors in non-blocking read-only mode, and instantiates a `libevdev` parser to verify whether the connected device supports gamepads or absolute axes (`[Linux/LinuxGameController.cpp:15-48]`).
* **Background Thread (`_eventThread`)**: Operates a polling loop via `select()` with a 0.1-second timeout to fetch raw input events (`input_event`) through `libevdev_next_event()`, handling synchronization states (`LIBEVDEV_READ_STATUS_SYNC`) when event buffers overflow (`[Linux/LinuxGameController.cpp:50-103]`).

```mermaid
graph TD
    subgraph OS Kernel
        A["/dev/input/event*"]
    end
    subgraph Linux/SDL Platform Layer
        B["LinuxGameController"] -->|open()| A
        B -->|libevdev_new_from_fd()| C["libevdev Parser"]
        B -->|select() / poll| D["_eventThread"]
    end
    D -->|"libevdev_next_event()"| E["Input State Evaluator"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `Linux/LinuxGameController.cpp:15-103`, `Linux/LinuxGameController.h:8-32`*

### Axis Calibration and Deadzone Calculations
Upon initialization, `LinuxGameController` reads default center values for directional pads and joysticks via `Calibrate()` (`[Linux/LinuxGameController.cpp:114-121]`). 

* **`CheckAxis()`**: Computes dynamic negative and positive deadzones based on user settings (`GetControllerDeadzoneRatio()`), comparing current axis events against calibrated center positions (`[Linux/LinuxGameController.cpp:123-134]`).
* **`IsButtonPressed()`**: Maps abstract button indices to specific `libevdev` button codes (`BTN_A`, `BTN_B`, `BTN_START`, etc.) or evaluated axes (`[Linux/LinuxGameController.cpp:136-175]`).

Sources: `Linux/LinuxGameController.cpp:114-175`, `Linux/LinuxGameController.h:18-32`

---

# Page: Libretro Core

# Libretro Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/DefaultVideoFilter.cpp](Core/DefaultVideoFilter.cpp)
- [Core/DefaultVideoFilter.h](Core/DefaultVideoFilter.h)
- [Core/GameInformationMessage.h](Core/GameInformationMessage.h)
- [Core/KeyManager.cpp](Core/KeyManager.cpp)
- [Core/KeyManager.h](Core/KeyManager.h)
- [Core/MMC1.h](Core/MMC1.h)
- [Core/MMC1_105.h](Core/MMC1_105.h)
- [Core/Sunsoft4.h](Core/Sunsoft4.h)
- [Core/UnRom512.h](Core/UnRom512.h)
- [Libretro/LibretroKeyManager.h](Libretro/LibretroKeyManager.h)
- [Libretro/LibretroRenderer.h](Libretro/LibretroRenderer.h)
- [Libretro/LibretroSoundManager.h](Libretro/LibretroSoundManager.h)
- [Libretro/Makefile](Libretro/Makefile)
- [Libretro/libretro.cpp](Libretro/libretro.cpp)
- [Libretro/stdafx.cpp](Libretro/stdafx.cpp)
- [Libretro/stdafx.h](Libretro/stdafx.h)
- [Mesen.sln](Mesen.sln)
- [Utilities/CRC32.cpp](Utilities/CRC32.cpp)
- [Utilities/CRC32.h](Utilities/CRC32.h)
- [Utilities/stb_vorbis.cpp](Utilities/stb_vorbis.cpp)

</details>



## Purpose and Scope

Section 6.3 details the Libretro frontend port of Mesen. This implementation wraps the C++ emulation core inside the standardized Libretro API [Libretro/libretro.cpp:9](), enabling cross-platform integration with frontends like RetroArch. It manages the emulation lifecycle, interfaces the video and audio systems via `LibretroRenderer` and `LibretroSoundManager`, processes inputs through `LibretroKeyManager`, builds via a modular `Makefile`, and embeds the game database (`MesenDB.inc`) for standalone ROM verification.

Sources: [Libretro/libretro.cpp:1-23](), [Libretro/Makefile:1-45]()

---

## 1. `libretro.cpp` Implementation and Lifecycle

The `libretro.cpp` file acts as the primary translation layer between the Libretro host environment and Mesen's core C++ objects. It manages global state instances including the master `Console` instance, renderer, sound manager, key manager, and message manager [Libretro/libretro.cpp:56-60]().

```mermaid
graph TD
    subgraph "Libretro Host"
        A["retro_run"] --> B["libretro.cpp"]
    end
    subgraph "Mesen Core Integration"
        B --> C["_console (Console)"]
        B --> D["_renderer (LibretroRenderer)"]
        B --> E["_soundManager (LibretroSoundManager)"]
        B --> F["_keyManager (LibretroKeyManager)"]
    end
    C --> G["Console::RunFrame"]
    D --> H["IRenderingDevice"]
    E --> I["IAudioDevice"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Libretro API to Core Data Flow Architecture.*

Sources: [Libretro/libretro.cpp:56-60](), [Libretro/libretro.cpp:10-21]()

The module exposes core configuration parameters as Libretro environment variables (`MesenNtscFilter`, `MesenRegion`, `MesenOverclock`, etc.) [Libretro/libretro.cpp:62-85]() and embeds the game database array directly into the binary compilation unit [Libretro/libretro.cpp:53-54]().

Sources: [Libretro/libretro.cpp:53-85]()

---

## 2. Renderer, Sound, and Key Managers

Mesen's Libretro subsystem decouples platform-specific I/O into dedicated manager classes that inherit from Mesen core abstract interfaces.

### `LibretroRenderer`
`LibretroRenderer` implements `IRenderingDevice` [Libretro/LibretroRenderer.h:10]() to route decoded video frames back to the Libretro frontend callback `_sendFrame` [Libretro/LibretroRenderer.h:14](). It monitors resolution and aspect ratio alterations, dynamically dispatching `RETRO_ENVIRONMENT_SET_SYSTEM_AV_INFO` when frame dimensions shift [Libretro/LibretroRenderer.h:40-48]().

### `LibretroSoundManager`
`LibretroSoundManager` implements `IAudioDevice` [Libretro/LibretroSoundManager.h:7]() and registers itself directly with the core's `SoundMixer` [Libretro/LibretroSoundManager.h:18](). Audio sample buffers generated by the APU and expansion chips are pushed in batches via the `_sendAudioSample` function pointer [Libretro/LibretroSoundManager.h:10]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        S1["SoundMixer"] --> S2["LibretroSoundManager::PlayBuffer"]
        S2 --> S3["_sendAudioSample (retro_audio_sample_batch_t)"]
        V1["VideoRenderer"] --> V2["LibretroRenderer::UpdateFrame"]
        V2 --> V3["_sendFrame (retro_video_refresh_t)"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Audio and Video Dispatch Pipeline using Code Symbols.*

Sources: [Libretro/LibretroSoundManager.h:7-34](), [Libretro/LibretroRenderer.h:10-52]()

---

## 3. Makefile Build System and Platform Targets

The build configuration located in `Libretro/Makefile` supports diverse target architectures including Unix, Linux portable wrappers, macOS, iOS, Android, embedded classic platforms (`classic_armv7_a7`), the PlayStation Vita, Nintendo Switch (`libnx`), and Windows MSVC environments [Makefile:1-190]().

```mermaid
graph TD
    subgraph "Build Targets"
        M["Makefile"] --> U["unix / linux"]
        M --> O["osx / ios"]
        M --> C["classic_armv7_a7"]
        M --> N["libnx (Switch)"]
        M --> W["windows_msvc2017"]
    end
    U --> T1["mesen_libretro.so"]
    O --> T2["mesen_libretro.dylib"]
    C --> T3["mesen_libretro.so"]
    N --> T4["mesen_libretro_libnx.a"]
    W --> T5["mesen_libretro.dll"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Makefile Cross-Compilation Targets.*

Sources: [Libretro/Makefile:1-190]()

---

## 4. Embedded MesenDB

To avoid requiring external files for ROM verification and automatic header patching inside restricted Libretro environments, Mesen embeds its game database directly into the build [Libretro/libretro.cpp:53-54](). 

Sources: [Libretro/libretro.cpp:53-54]()

---

# Page: Shared Utilities and Tooling

# Shared Utilities and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [InteropDLL/InteropDLL.vcxproj](InteropDLL/InteropDLL.vcxproj)
- [InteropDLL/stdafx.h](InteropDLL/stdafx.h)
- [Libretro/Libretro.vcxproj](Libretro/Libretro.vcxproj)
- [Libretro/Makefile.common](Libretro/Makefile.common)
- [Libretro/link.T](Libretro/link.T)
- [PGOHelper/PGOHelper.vcxproj](PGOHelper/PGOHelper.vcxproj)
- [SevenZip/SevenZip.vcxproj](SevenZip/SevenZip.vcxproj)
- [TestHelper/TestHelper.vcxproj](TestHelper/TestHelper.vcxproj)
- [Utilities/PlatformUtilities.cpp](Utilities/PlatformUtilities.cpp)
- [Utilities/PlatformUtilities.h](Utilities/PlatformUtilities.h)
- [Utilities/SZReader.cpp](Utilities/SZReader.cpp)
- [Utilities/Socket.h](Utilities/Socket.h)
- [Utilities/Timer.cpp](Utilities/Timer.cpp)
- [Utilities/Timer.h](Utilities/Timer.h)
- [Utilities/UPnPPortMapper.cpp](Utilities/UPnPPortMapper.cpp)
- [Utilities/UPnPPortMapper.h](Utilities/UPnPPortMapper.h)
- [Utilities/UTF8Util.cpp](Utilities/UTF8Util.cpp)
- [Utilities/UTF8Util.h](Utilities/UTF8Util.h)
- [Utilities/Utilities.vcxproj](Utilities/Utilities.vcxproj)
- [Utilities/Utilities.vcxproj.filters](Utilities/Utilities.vcxproj.filters)
- [Windows/Windows.vcxproj](Windows/Windows.vcxproj)

</details>



This page provides a high-level overview of Mesen's shared utility library (`Utilities/`), its 7-Zip decompression integration (`SevenZip/`), and automated testing/profiling helper executables (`TestHelper/`, `PGOHelper/`). These components support the emulation core, GUI frontends, and build pipelines with common data structures, compression routines, cryptographic hash functions, networking capabilities, and video scalers.

As this is a parent page, technical details are kept high-level. For in-depth code references, see the child pages:
- [Utilities Library](#7.1)
- [Testing, PGO and Helper Executables](#7.2)

---

## Architecture and Overview

The shared utilities and tooling layer sits beneath the emulation core (`Core/`) and frontends (`Windows/`, `Libretro/`), supplying platform-agnostic helper classes, decompression routines, and standalone helper binaries used during testing and Profile-Guided Optimization (PGO) builds.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Shared Utilities"] --> B["Utilities Library"]
      A --> C["7-Zip SDK Integration"]
      A --> D["Testing & PGO Tooling"]
    end

    subgraph "Code Entity Space"
      B --> E["Utilities/Utilities.vcxproj"]
      B --> F["Utilities/Timer.h"]
      B --> G["Utilities/Socket.h"]
      C --> H["SevenZip/SevenZip.vcxproj"]
      D --> I["TestHelper/TestHelper.vcxproj"]
      D --> J["PGOHelper/PGOHelper.vcxproj"]
    end
```
*Diagram 1: Overview of shared utilities and tooling components.*

Sources: [`Utilities/Utilities.vcxproj:1-120`](), [`SevenZip/SevenZip.vcxproj:1-92`](), [`TestHelper/TestHelper.vcxproj:1-50`](), [`PGOHelper/PGOHelper.vcxproj:1-50`]()

---

## 7.1 Utilities Library

The `Utilities` project (`[Utilities/Utilities.vcxproj:46-48]()`) compiles a static library containing helper routines, compression modules, audio/video filters, and OS abstraction primitives. Key functional areas include:

- **Compression & Archives**: Integrates `miniz` for ZIP handling alongside a dedicated `SevenZip` module (`[Libretro/Makefile.common:1-21](), [SevenZip/SevenZip.vcxproj:86-90]`) to unpack complex ROM archives (7z, zip, rar).
- **Cryptography & Hashing**: CRC32 (`[Utilities/Utilities.vcxproj:49-51]()`), MD5 (`[Utilities/Utilities.vcxproj:64-66]()`), and SHA-1 (`[Utilities/Utilities.vcxproj:151-153]()`) calculators used for ROM database matching and integrity checks.
- **Networking**: Cross-platform socket wrapper (`[Utilities/Socket.h:5-40]()`) and UPnP port mapping (`[Utilities/Utilities.vcxproj:46-48]()`) supporting netplay features.
- **Timing & Concurrency**: High-resolution timer (`[Utilities/Timer.h:6-16]()`) and synchronization primitives (`[Utilities/Timer.cpp:14-34]()`).
- **Video Scalers**: Built-in implementations of `xBRZ`, `HQX`, `Scale2x`, and Kreed's `SaiEagle` (`[Utilities/Utilities.vcxproj:4-15]()`).

For detailed implementation specifics, see [Utilities Library](#7.1).

Sources: [`Utilities/Utilities.vcxproj:1-120`](), [`Utilities/Timer.h:1-16`](), [`Utilities/Timer.cpp:1-35`](), [`Utilities/Socket.h:1-40`](), [`SevenZip/SevenZip.vcxproj:1-92`]()

---

## 7.2 Testing, PGO and Helper Executables

Mesen includes several auxiliary applications and build helpers to automate validation, optimize runtime performance through Profile-Guided Optimization (PGO), and package dependencies:

- **TestHelper & RecordedRomTest**: Automated ROM testing utilities (`[TestHelper/TestHelper.vcxproj:46-50]()`) that execute recorded sessions and regression tests against the emulation core.
- **PGOHelper**: Automates profiling workflows (`[PGOHelper/PGOHelper.vcxproj:45-50]()`) for Visual Studio PGO compiler optimizations.
- **UpdateHelper & DependencyPacker**: Additional helper executables aiding deployment and packaging.

```mermaid
graph TD
    subgraph "Natural Language Space"
      K["Auxiliary Tooling"] --> L["Automated ROM Testing"]
      K --> M["PGO Profiling Helper"]
    end

    subgraph "Code Entity Space"
      L --> N["TestHelper/TestHelper.vcxproj"]
      M --> O["PGOHelper/PGOHelper.vcxproj"]
    end
```
*Diagram 2: Relationship between helper applications and build tooling.*

For detailed implementation specifics, see [Testing, PGO and Helper Executables](#7.2).

Sources: [`TestHelper/TestHelper.vcxproj:1-50`](), [`PGOHelper/PGOHelper.vcxproj:1-50`]()

---

# Page: Utilities Library

# Utilities Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/NsfeLoader.h](Core/NsfeLoader.h)
- [Core/StudyBox.h](Core/StudyBox.h)
- [GUI.NET/Controls/ctrlRecentGame.Designer.cs](GUI.NET/Controls/ctrlRecentGame.Designer.cs)
- [GUI.NET/Controls/ctrlRecentGame.cs](GUI.NET/Controls/ctrlRecentGame.cs)
- [GUI.NET/Controls/ctrlRecentGame.resx](GUI.NET/Controls/ctrlRecentGame.resx)
- [GUI.NET/Controls/ctrlRecentGames.Designer.cs](GUI.NET/Controls/ctrlRecentGames.Designer.cs)
- [GUI.NET/Controls/ctrlRecentGames.cs](GUI.NET/Controls/ctrlRecentGames.cs)
- [GUI.NET/Controls/ctrlRecentGames.resx](GUI.NET/Controls/ctrlRecentGames.resx)
- [GUI.NET/Forms/Config/frmPreferences.resx](GUI.NET/Forms/Config/frmPreferences.resx)
- [GUI.NET/SingleInstance.cs](GUI.NET/SingleInstance.cs)
- [InteropDLL/InteropDLL.vcxproj](InteropDLL/InteropDLL.vcxproj)
- [InteropDLL/stdafx.h](InteropDLL/stdafx.h)
- [Libretro/Libretro.vcxproj](Libretro/Libretro.vcxproj)
- [Libretro/Makefile.common](Libretro/Makefile.common)
- [Libretro/link.T](Libretro/link.T)
- [PGOHelper/PGOHelper.vcxproj](PGOHelper/PGOHelper.vcxproj)
- [SevenZip/SevenZip.vcxproj](SevenZip/SevenZip.vcxproj)
- [TestHelper/TestHelper.vcxproj](TestHelper/TestHelper.vcxproj)
- [Utilities/FolderUtilities.cpp](Utilities/FolderUtilities.cpp)
- [Utilities/FolderUtilities.h](Utilities/FolderUtilities.h)
- [Utilities/PlatformUtilities.cpp](Utilities/PlatformUtilities.cpp)
- [Utilities/PlatformUtilities.h](Utilities/PlatformUtilities.h)
- [Utilities/SZReader.cpp](Utilities/SZReader.cpp)
- [Utilities/Scale2x/scale2x.cpp](Utilities/Scale2x/scale2x.cpp)
- [Utilities/Scale2x/scale3x.cpp](Utilities/Scale2x/scale3x.cpp)
- [Utilities/Socket.h](Utilities/Socket.h)
- [Utilities/Timer.cpp](Utilities/Timer.cpp)
- [Utilities/Timer.h](Utilities/Timer.h)
- [Utilities/UPnPPortMapper.cpp](Utilities/UPnPPortMapper.cpp)
- [Utilities/UPnPPortMapper.h](Utilities/UPnPPortMapper.h)
- [Utilities/UTF8Util.cpp](Utilities/UTF8Util.cpp)
- [Utilities/UTF8Util.h](Utilities/UTF8Util.h)
- [Utilities/Utilities.vcxproj](Utilities/Utilities.vcxproj)
- [Utilities/Utilities.vcxproj.filters](Utilities/Utilities.vcxproj.filters)
- [Utilities/WavReader.cpp](Utilities/WavReader.cpp)
- [Utilities/WavReader.h](Utilities/WavReader.h)
- [Utilities/xBRZ/xbrz.cpp](Utilities/xBRZ/xbrz.cpp)
- [Windows/Windows.vcxproj](Windows/Windows.vcxproj)

</details>



## Purpose and Scope

The `Utilities` library (`Utilities/`) serves as a foundational C++ support library for the Mesen codebase. It encapsulates platform-independent routines, archive extraction engines, cryptographic hash algorithms, media decoders, networking helpers, and image scaling algorithms. It is consumed by both the core emulation library [Libretro/Makefile.common:1-154]() and auxiliary helper tools via static linkage [Utilities/Utilities.vcxproj:1-53]().

---

## Compression and Archive Libraries

Mesen supports loading compressed ROM images and archives (ZIP, 7z, and custom formats) directly through wrapper modules implemented in the utilities directory.

* **`miniz` (`miniz.cpp`, `miniz.h`)**: Provides zlib-compatible compression and decompression routines for lightweight deflate/inflate tasks [Libretro/Makefile.common:131]().
* **`ZipReader` / `ZipWriter` (`ZipReader.cpp`, `ZipWriter.h`)**: Implements reading and writing of standard ZIP archives to locate and extract ROM files or save states [Libretro/Makefile.common:145-146]().
* **SevenZip Integration (`SevenZip/`, `SZReader.cpp`)**: Utilizes the LZMA SDK (`7zDec.c`, `7zArcIn.c`, `7zCrc.c`, etc.) wrapped by `SZReader.cpp` to support high-compression 7z and multi-format archive extraction [Libretro/Makefile.common:1-21, 140]().

```mermaid
graph TD
    subcode ["Archive & Compression Code Space"]
    RomLoader["RomLoader.cpp"] --> SZReader["SZReader.cpp"]
    RomLoader --> ZipReader["ZipReader.cpp"]
    SZReader --> SevenZipLib["7zDec.c / 7zArcIn.c"]
    ZipReader --> Miniz["miniz.cpp"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources:* [Libretro/Makefile.common:1-21](), [Libretro/Makefile.common:131](), [Libretro/Makefile.common:140](), [Libretro/Makefile.common:145-146]()

---

## Hashing and Checksums

To identify ROMs against the game database [Core/GameDatabase.cpp:59](), verify integrity, and track states, the utility library implements standard cryptographic and non-cryptographic checksum algorithms:

* **`CRC32` (`CRC32.cpp`, `CRC32.h`)**: Fast 32-bit Cyclic Redundancy Check calculator used for quick database matching [Libretro/Makefile.common:125]().
* **`md5` (`md5.cpp`, `md5.h`)**: Message-Digest algorithm 5 implementation for unique ROM identification [Libretro/Makefile.common:130]().
* **`sha1` (`sha1.cpp`, `sha1.h`)**: Secure Hash Algorithm 1 implementation [Libretro/Makefile.common:135]().

*Sources:* [Libretro/Makefile.common:125](), [Libretro/Makefile.common:130](), [Libretro/Makefile.common:135]()

---

## Media and File Decoders

Mesen includes lightweight media decoders to handle specialized hardware (such as the Famicom StudyBox tape interface [Core/StudyBox.h:7-15]()), image conversions, and audio playback:

* **`WavReader` (`WavReader.cpp`, `WavReader.h`)**: Parses RIFF WAVE audio headers, extracts mono 16-bit PCM samples [Utilities/WavReader.cpp:7-42](), and integrates with `blip_buf` for band-limited resampling during emulation [Utilities/WavReader.cpp:59](). It is used by `StudyBox` to stream cassette tape audio synchronized with CPU execution [Core/StudyBox.h:15](), [Utilities/WavReader.cpp:69-114]().
* **`PNGHelper` (`PNGHelper.cpp`, `PNGHelper.h`)**: Encodes and decodes PNG images for screenshots and HD pack assets [Libretro/Makefile.common:134]().
* **`OggReader` / `OggMixer` (`stb_vorbis.cpp`, `OggReader.cpp`)**: Handles Ogg Vorbis audio decoding for custom background music and sound tracks [Libretro/Makefile.common:86-87, 138]().

*Sources:* [Core/StudyBox.h:7-15](), [Utilities/WavReader.cpp:1-149](), [Libretro/Makefile.common:86-87, 134, 138]()

---

## Networking and Connectivity

* **`Socket` (`Socket.cpp`, `Socket.h`)**: Abstracts TCP/IP socket operations, supporting client/server connections used in netplay (`GameClient.cpp`, `GameServer.cpp`) [Libretro/Makefile.common:56-61, 137]().
* **`UPnPPortMapper` (`UPnPPortMapper.cpp`, `UPnPPortMapper.h`)**: Handles automatic port forwarding via Universal Plug and Play to simplify hosting netplay sessions [Utilities/Utilities.vcxproj.filters:46]().

*Sources:* [Libretro/Makefile.common:56-61, 137](), [Utilities/Utilities.vcxproj.filters:46]()

---

## Platform and File System Utilities

Platform abstractions isolate OS-specific file system interactions, path manipulation, and high-resolution timing:

* **`FolderUtilities` (`FolderUtilities.cpp`, `FolderUtilities.h`)**: Manages standard directory resolution (home folder, save folder, save states, screenshot folder, HD packs, and recent games) [Utilities/FolderUtilities.cpp:24-124](). It utilizes `std::filesystem` (when not compiling for Libretro) to create directories, search for files by extension, and combine paths safely [Utilities/FolderUtilities.cpp:4-11, 127-215]().
* **`PlatformUtilities` (`PlatformUtilities.cpp`, `PlatformUtilities.h`)**: Provides miscellaneous platform-specific routines [Libretro/Makefile.common:133]().
* **`Timer` (`Timer.cpp`, `Timer.h`)**: Implements high-resolution performance timers for profiling and frame timing [Utilities/Utilities.vcxproj.filters:34]().

```mermaid
graph TD
    subcode ["Folder Resolution Code Space"]
    FolderUtilities["FolderUtilities.cpp"] --> GetHomeFolder["FolderUtilities::GetHomeFolder()"]
    FolderUtilities --> GetSaveFolder["FolderUtilities::GetSaveFolder()"]
    FolderUtilities --> GetSaveStateFolder["FolderUtilities::GetSaveStateFolder()"]
    FolderUtilities --> GetFilesInFolder["FolderUtilities::GetFilesInFolder()"]
    GetSaveFolder --> CreateFolder["FolderUtilities::CreateFolder()"]
    CreateFolder --> FileSystem["std::filesystem::create_directory()"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources:* [Utilities/FolderUtilities.cpp:1-251](), [Libretro/Makefile.common:133](), [Utilities/Utilities.vcxproj.filters:34]()

---

## Video Scalers and Filters

The utility library houses a comprehensive suite of software image scaling and pixel-art filtering algorithms located in subdirectories:

* **`xBRZ` (`xbrz.cpp`, `xbrz.h`)**: High-quality pixel art scaling algorithm by Zenju [Libretro/Makefile.common:148-154](), [Utilities/Utilities.vcxproj.filters:4]().
* **`HQX` (`hq2x.cpp`, `hq3x.cpp`, `hq4x.cpp`)**: High-quality magnification filters [Libretro/Makefile.common:148-151](), [Utilities/Utilities.vcxproj.filters:7]().
* **`Scale2x` (`scale2x.cpp`, `scale3x.cpp`)**: Fast pixel scaling algorithms [Libretro/Makefile.common:118-147](), [Utilities/Utilities.vcxproj.filters:10]().
* **`KreedSaiEagle` (`2xSai.cpp`, `SuperEagle.cpp`, `Super2xSai.cpp`)**: Classic enhancement filters [Libretro/Makefile.common:152-154](), [Utilities/Utilities.vcxproj.filters:13]().

*Sources:* [Libretro/Makefile.common:118-154](), [Utilities/Utilities.vcxproj.filters:4-15]()

---

# Page: Testing, PGO and Helper Executables

# Testing, PGO and Helper Executables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/AutomaticRomTest.cpp](Core/AutomaticRomTest.cpp)
- [Core/AutomaticRomTest.h](Core/AutomaticRomTest.h)
- [Core/BarcodeBattlerReader.h](Core/BarcodeBattlerReader.h)
- [Core/BaseControlDevice.cpp](Core/BaseControlDevice.cpp)
- [Core/BaseControlDevice.h](Core/BaseControlDevice.h)
- [Core/DatachBarcodeReader.h](Core/DatachBarcodeReader.h)
- [Core/FamilyBasicDataRecorder.h](Core/FamilyBasicDataRecorder.h)
- [Core/NotificationManager.cpp](Core/NotificationManager.cpp)
- [Core/RecordedRomTest.cpp](Core/RecordedRomTest.cpp)
- [GUI.NET/Config/ConfigManager.cs](GUI.NET/Config/ConfigManager.cs)
- [GUI.NET/Controls/BaseControl.cs](GUI.NET/Controls/BaseControl.cs)
- [GUI.NET/Forms/frmConfigWizard.cs](GUI.NET/Forms/frmConfigWizard.cs)
- [GUI.NET/Forms/frmUpdatePrompt.Designer.cs](GUI.NET/Forms/frmUpdatePrompt.Designer.cs)
- [GUI.NET/Forms/frmUpdatePrompt.cs](GUI.NET/Forms/frmUpdatePrompt.cs)
- [GUI.NET/Program.cs](GUI.NET/Program.cs)
- [GUI.NET/ResourceManager.cs](GUI.NET/ResourceManager.cs)
- [GUI.NET/RuntimeChecker.cs](GUI.NET/RuntimeChecker.cs)
- [PGOHelper/PGOHelper.cpp](PGOHelper/PGOHelper.cpp)
- [SevenZip/7zMemBuffer.c](SevenZip/7zMemBuffer.c)
- [SevenZip/7zMemBuffer.h](SevenZip/7zMemBuffer.h)
- [TestHelper/TestHelper.cpp](TestHelper/TestHelper.cpp)
- [UpdateHelper/Program.cs](UpdateHelper/Program.cs)
- [Utilities/ArchiveReader.cpp](Utilities/ArchiveReader.cpp)
- [Utilities/ArchiveReader.h](Utilities/ArchiveReader.h)

</details>



This page details the testing infrastructure, Profile-Guided Optimization (PGO) helpers, and auxiliary executable tools utilized within the Mesen repository. These components facilitate automated regression testing using recorded movie states and ROM execution checks, compiler optimizations via PGO, and self-updating mechanisms.

---

## 1. Automated ROM Testing Infrastructure (`TestHelper` & `RecordedRomTest`)

Mesen includes a dedicated testing helper executable (`TestHelper`) and core emulation test classes (`RecordedRomTest`, `AutomaticRomTest`) designed to execute large batches of ROMs in parallel, validating behavior through frame-by-frame screenshot hashing or automated assertions.

### Execution Architecture of `TestHelper`
The `TestHelper` application (`TestHelper/TestHelper.cpp`) acts as a harness that loads the Mesen core DLL, initializes emulation settings, registers notification listeners, and spawns multiple worker threads (`RunTest`) to execute tests concurrently [TestHelper/TestHelper.cpp:134-214](). 

Depending on the command-line arguments supplied (`/auto` or default test mode), it searches for `.nes` files for automatic execution or `.mtp` (Mesen Test Package) archives containing recorded movies and companion ROMs [TestHelper/TestHelper.cpp:145-158](). Each test runs in an isolated subprocess call (`std::system`), returning the count of failed frames as the process exit code [TestHelper/TestHelper.cpp:104-107]().

### Frame Validation via `RecordedRomTest`
The `RecordedRomTest` class (`Core/RecordedRomTest.cpp`) monitors emulation frames via notification callbacks (`ConsoleNotificationType::PpuFrameDone`) [Core/RecordedRomTest.cpp:73-82]() and computes MD5 hashes of PPU frame buffers (`PPU::PixelCount`) [Core/RecordedRomTest.cpp:30-31](). 
* **Recording Mode**: Consecutive identical frames are compressed using run-length encoding alongside their MD5 hashes into a `.mrt` test data file [Core/RecordedRomTest.cpp:33-47]().
* **Validation Mode**: During automated test execution, incoming rendered frames are hashed and compared against expected hashes stored in the test archive [Core/RecordedRomTest.cpp:50-71](). Mismatches increment `_badFrameCount`, which is returned as the test failure metric [Core/RecordedRomTest.cpp:62-64]().

Diagram: Automated ROM Test Execution Flow
```mermaid
graph TD
    A["main() [TestHelper/TestHelper.cpp]"] -->|Spawns Threads| B["RunTest() [TestHelper/TestHelper.cpp]"]
    B -->|Invokes Subprocess| C["RunRecordedTest() / RunAutomaticTest()"]
    C -->|Calls DLL Export| D["InitializeEmu() [TestHelper/TestHelper.cpp]"]
    D -->|Fires Notification| E["OnNotificationReceived() [TestHelper/TestHelper.cpp]"]
    E -->|Triggers RunThread| F["Run() [TestHelper/TestHelper.cpp]"]
    F -->|PpuFrameDone Callback| G["RecordedRomTest::ValidateFrame() [Core/RecordedRomTest.cpp]"]
    G -->|Computes MD5 Hash| H["GetMd5Sum() [Core/RecordedRomTest.cpp]"]
    H -->|Compares Hashes| I{Match?}
    I -- No --> J["Increment _badFrameCount [Core/RecordedRomTest.cpp]"]
    I -- Yes --> K["Continue Frame Loop [Core/RecordedRomTest.cpp]"]
```
Sources: `TestHelper/TestHelper.cpp:32-214`, `Core/RecordedRomTest.cpp:17-82`

---

## 2. Profile-Guided Optimization (`PGOHelper`)

To maximize execution performance of the C++ emulation core, Mesen uses Profile-Guided Optimization (PGO). The `PGOHelper` executable (`PGOHelper/PGOHelper.cpp`) drives the profiling data collection phase.

### Implementation and Data Flow
`PGOHelper` scans a designated ROM directory (defaulting to `../PGOGames`) for valid `.nes` files using recursive directory iterators [PGOHelper/PGOHelper.cpp:16-46](). It then invokes `PgoRunTest()`, passing the collected vector of test ROM paths [PGOHelper/PGOHelper.cpp:46-47](). This function executes each ROM under instrumentation, logging hot code paths and branch probabilities to feed the compiler's optimization pass.

Sources: `PGOHelper/PGOHelper.cpp:1-50`

---

## 3. Update Management (`UpdateHelper` & `ResourceManager`)

Mesen features a built-in update checking and installation mechanism managed via `frmUpdatePrompt`, `ResourceManager`, and the external helper utility (`MesenUpdater.exe`).

### Update Pipeline
When an update is detected, `frmUpdatePrompt` manages the user interaction and initiates the download of the latest release package [GUI.NET/Forms/frmUpdatePrompt.cs:23-87](). 
1. **Verification**: After downloading the target executable, its SHA-1 hash is computed via `ResourceManager::GetSha1Hash()` and verified against the expected hash provided by the update server [GUI.NET/Forms/frmUpdatePrompt.cs:75]().
2. **Execution**: If validation succeeds, `MesenUpdater.exe` is launched with arguments specifying the source file, destination path, and backup file path, allowing the frontend to close safely while the updater replaces binaries [GUI.NET/Forms/frmUpdatePrompt.cs:76-80]().

### Resource Extraction
The `ResourceManager` class (`GUI.NET/ResourceManager.cs`) handles extraction of embedded dependencies (such as core DLLs, font assets, and updater executables) from a compressed resource manifest (`Dependencies.zip`) into the user's home or portable configuration directory [GUI.NET/ResourceManager.cs:58-144]().

Diagram: Update and Resource Management Pipeline
```mermaid
graph TD
    A["frmUpdatePrompt::btnUpdate_Click [GUI.NET/Forms/frmUpdatePrompt.cs]"] -->|Downloads Binary| B["frmDownloadProgress [GUI.NET/Forms/frmUpdatePrompt.cs]"]
    B -->|Computes Hash| C["ResourceManager::GetSha1Hash [GUI.NET/ResourceManager.cs]"]
    C -->|Validates Hash| D{Hash Valid?}
    D -- Yes --> E["Launch MesenUpdater.exe [GUI.NET/Forms/frmUpdatePrompt.cs]"]
    D -- No --> F["Show UpdateDownloadFailed Error [GUI.NET/Forms/frmUpdatePrompt.cs]"]
    G["ResourceManager::ExtractResources [GUI.NET/ResourceManager.cs]"] -->|Opens Manifest| H["GetZippedResource [GUI.NET/ResourceManager.cs]"]
    H -->|Extracts Files| I["ExtractFile [GUI.NET/ResourceManager.cs]"]
```
Sources: `GUI.NET/Forms/frmUpdatePrompt.cs:56-89`, `GUI.NET/ResourceManager.cs:16-144`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/BaseMapper.cpp](Core/BaseMapper.cpp)
- [Core/BaseMapper.h](Core/BaseMapper.h)
- [Core/CNROM.h](Core/CNROM.h)
- [Core/CPU.cpp](Core/CPU.cpp)
- [Core/CPU.h](Core/CPU.h)
- [Core/Core.vcxproj](Core/Core.vcxproj)
- [Core/Core.vcxproj.filters](Core/Core.vcxproj.filters)
- [Core/Debugger.cpp](Core/Debugger.cpp)
- [Core/Debugger.h](Core/Debugger.h)
- [Core/DebuggerTypes.h](Core/DebuggerTypes.h)
- [Core/GameDatabase.cpp](Core/GameDatabase.cpp)
- [Core/GameDatabase.h](Core/GameDatabase.h)
- [Core/MapperFactory.cpp](Core/MapperFactory.cpp)
- [Core/MapperFactory.h](Core/MapperFactory.h)
- [Core/MemoryDumper.cpp](Core/MemoryDumper.cpp)
- [Core/MemoryDumper.h](Core/MemoryDumper.h)
- [Core/MemoryManager.cpp](Core/MemoryManager.cpp)
- [Core/MemoryManager.h](Core/MemoryManager.h)
- [Core/PPU.cpp](Core/PPU.cpp)
- [Core/PPU.h](Core/PPU.h)
- [Core/RomData.h](Core/RomData.h)
- [Core/UnifBoards.h](Core/UnifBoards.h)
- [Core/UnifLoader.cpp](Core/UnifLoader.cpp)
- [Core/UnifLoader.h](Core/UnifLoader.h)
- [Core/iNesLoader.cpp](Core/iNesLoader.cpp)
- [GUI.NET/Config/DebugInfo.cs](GUI.NET/Config/DebugInfo.cs)
- [GUI.NET/Debugger/frmDebugger.Designer.cs](GUI.NET/Debugger/frmDebugger.Designer.cs)
- [GUI.NET/Debugger/frmDebugger.cs](GUI.NET/Debugger/frmDebugger.cs)
- [GUI.NET/Dependencies/MesenDB.txt](GUI.NET/Dependencies/MesenDB.txt)
- [InteropDLL/DebugWrapper.cpp](InteropDLL/DebugWrapper.cpp)
- [Libretro/MesenDB.inc](Libretro/MesenDB.inc)

</details>



This page provides definitions and technical code pointers for NES hardware terminology and Mesen-specific architectural concepts used across the emulation core and frontends.

---

## NES Hardware Terms

### PRG ROM & CHR ROM
- **PRG ROM (Program ROM):** The memory area containing the game's 6502 machine code and fixed data tables. Mapped into the CPU address space (typically `$8000–$FFFF`) via the cartridge mapper.
- **CHR ROM (Character ROM):** The graphics pattern table memory containing 2bpp tile graphics used by the Picture Processing Unit (PPU). Accessed through the PPU bus (`$0000–$1FFF`). If a cartridge uses **CHR RAM** instead, it is writable RAM backed by battery or volatile memory.
- **Code Pointers:** `BaseMapper` manages PRG/CHR bank switching and memory mappings [Core/BaseMapper.h:15](); `iNesLoader.cpp` and `UnifLoader.cpp` parse these regions from ROM files.

### Mapper
- **Definition:** The hardware chip or circuit on an NES cartridge PCB responsible for bank-switching PRG and CHR data, controlling nametable mirroring, and generating scanline/cycle interrupts (IRQs).
- **Code Pointers:** `BaseMapper` serves as the abstract base class for all mappers [Core/BaseMapper.h:15](); `MapperFactory.cpp` instantiates concrete mappers based on iNES/UNIF board IDs [Core/MapperFactory.cpp:3]().

### Nametable & Attribute Table
- **Nametable:** A $1024$-byte region in PPU memory ($2000–$2FFF$) holding a $32 \times 32$ grid of tile indices that form the background screen.
- **Attribute Table:** The last 64 bytes of each nametable defining color palette assignments for $4 \times 4$ tile blocks.
- **Code Pointers:** `BaseMapper` manages nametable RAM pointers and mirroring configurations [Core/BaseMapper.h:28](); `PPU.cpp` renders pixels using nametable lookups [Core/PPU.cpp:127]().

### OAM (Object Attribute Memory)
- **Definition:** Internal PPU memory ($256$ bytes) that stores coordinates, tile indices, attributes, and palette selections for up to 64 hardware sprites. Secondary OAM ($32$ bytes) stores sprites evaluated for the current scanline.
- **Code Pointers:** `PPU` handles sprite evaluation, OAM decay simulation, and DMA transfers via `$4014` [Core/PPU.h:45]().

---

## Mesen-Specific Architectural Terms

### CDL (Code Data Logger)
- **Definition:** A diagnostic tracking format used to record which bytes in PRG ROM and CHR ROM have been executed as CPU instructions, read as data, or accessed as graphics. Essential for ROM hacking and disassembly.
- **Code Pointers:** `CodeDataLogger` manages CDL state and logging; `Debugger.cpp` loads and saves `.cdl` files corresponding to ROM names [Core/Debugger.cpp:118]().

### UNIF (Universal NES Image Format)
- **Definition:** An extensible ROM image format designed to replace iNES by explicitly naming physical board types and hardware components rather than relying on numeric mapper numbers.
- **Code Pointers:** `UnifLoader.cpp` parses UNIF chunks and instantiates corresponding board handlers.

### FDS (Famicom Disk System)
- **Definition:** An official Nintendo disk drive add-on for the Famicom, emulated in Mesen with disk side switching, BIOS execution, and custom audio hardware (RP2C33 sound chip).
- **Code Pointers:** `FDS.cpp` implements disk controller registers and media operations [Core/MapperFactory.cpp:62]().

### NSF (NES Sound Format)
- **Definition:** A music rip format containing 6502 code and data for playing soundtrack tracks from NES games, utilizing a built-in player interface.
- **Code Pointers:** `NsfMapper.h` implements the special playback mapper and player routines [Core/MapperFactory.cpp:209]().

### HD Pack
- **Definition:** A Mesen feature allowing replacement of original NES graphics, audio samples, and music tracks with high-definition custom assets, widescreen rendering enhancements, and OGG audio streams.
- **Code Pointers:** Managed via the `HdPacks` subsystem filter [Core/Core.vcxproj.filters:89]().

### Run-Ahead
- **Definition:** An emulation latency-reduction technique where the core runs one or more frames ahead of input processing and rolls back or predicts states to eliminate input lag.
- **Code Pointers:** Implemented in console orchestration loops to manage frame-advance timing.

### Interop Wrapper / InteropDLL
- **Definition:** The C++-to-C# interoperability layer that exposes unmanaged DLL exports (`ConsoleWrapper`, `DebugWrapper`) via P/Invoke to the WinForms frontend (`GUI.NET`).
- **Code Pointers:** `InteropEmu.cs` defines the managed P/Invoke signature bindings.

---

## Terminology Mapping Diagrams

### Natural Language Space to Code Entity Space: Hardware and Mappers

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["PRG/CHR ROM"]
        B["Cartridge Mapper"]
        C["PPU Nametable & OAM"]
        D["FDS / NSF Audio"]
    end

    subgraph CodeSpace["Code Entity Space"]
        E["BaseMapper.cpp / BaseMapper.h"]
        F["MapperFactory.cpp"]
        G["PPU.cpp / PPU.h"]
        H["FDS.cpp / NsfMapper.h"]
    end

    A -->|"Mapped via"| E
    B -->|"Instantiated by"| F
    C -->|"Rendered in"| G
    D -->|"Managed by"| H

    classDef default stroke:#000,fill:#fff;
```
*Sources: [Core/BaseMapper.h:15](), [Core/MapperFactory.cpp:3](), [Core/PPU.cpp:1](), [Core/MapperFactory.cpp:62]()*

### Natural Language Space to Code Entity Space: Debugger and Utilities

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        I["Code Data Logger (CDL)"]
        J["Debug Breakpoints & Watch"]
        K["Interop Wrapper (DLL)"]
        L["Trace Logger"]
    end

    subgraph CodeSpace["Code Entity Space"]
        M["CodeDataLogger.h"]
        N["Debugger.cpp / frmDebugger.cs"]
        O["InteropEmu.cs / DebugWrapper.cpp"]
        P["TraceLogger.cpp"]
    end

    I -->|"Tracked in"| M
    J -->|"Evaluated in"| N
    K -->|"Exported via"| O
    L -->|"Formatted by"| P

    classDef default stroke:#000,fill:#fff;
```
*Sources: [Core/Debugger.cpp:12](), [Core/Debugger.cpp:38](), [GUI.NET/Debugger/frmDebugger.cs:20](), [Core/TraceLogger.cpp:1]()*, [GUI.NET/Config/DebugInfo.cs:40]()

---
Sources: [Core/BaseMapper.h:15](), [Core/MapperFactory.cpp:3](), [Core/PPU.cpp:1](), [Core/Debugger.cpp:38](), [GUI.NET/Debugger/frmDebugger.cs:20]()