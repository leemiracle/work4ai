<!-- source: DeepWiki mcp.deepwiki.com · repo mentebinaria/retoolkit · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_fr_FR.md](README_fr_FR.md)
- [README_tr_TR.md](README_tr_TR.md)
- [README_zh_CN.md](README_zh_CN.md)
- [assets/retoolkit.gif](assets/retoolkit.gif)

</details>



This document provides an introduction to retoolkit, a comprehensive collection of tools designed for reverse engineering and malware analysis on x86 and x64 Windows systems. The overview covers what retoolkit is, its purpose, architecture, and main components. For detailed installation instructions, see [Installation and Setup](#1.1), and for usage information, see [User Interface and Usage](#1.2).

## What is retoolkit?

retoolkit is an integrated toolkit that bundles popular reverse engineering and malware analysis tools into a single, pre-configured package. It provides a convenient environment for analysts without requiring them to individually download, install, and configure numerous specialized tools.

Sources: [README.md:3-10]()

## Purpose and Scope

The main purpose of retoolkit is to save time for reverse engineers and malware analysts by providing a ready-to-use environment with commonly needed tools. Instead of setting up each tool individually, users can deploy a complete analysis environment quickly.

Key benefits include:
- Pre-configured tools with optimal settings
- Command-line tools accessible from any directory
- Plugins for major tools like x64dbg pre-installed
- Windows shell integration for easier workflow

retoolkit is specifically designed for use in virtual machines and isolated environments, as many included tools come from various sources and may not all be open source.

Sources: [README.md:14-16](), [README.md:26-28]()

## System Architecture

retoolkit is built around an Inno Setup installer that packages and organizes tools by category, with Windows shell integration to make them easily accessible.

### High-Level Architecture

```mermaid
graph TD
    subgraph "User Interfaces"
        Desktop["Desktop Icon"]
        ContextMenu["Right-Click Context Menu"]
    end
    
    subgraph "Core Components"
        Installer["Inno Setup Installer"]
        SendTo["SendTo+ Utility"]
        Shell["Windows Shell Integration"]
    end
    
    subgraph "Tool Categories"
        Debuggers["Debuggers (x64dbg, HyperDbg)"]
        Decompilers["Decompilers (Ghidra, Cutter)"]
        HexEditors["Hex Editors (ImHex, FHex, ReHex)"]
        DotNetTools[".NET Tools (dnSpyEx, de4dot, ILSpy)"]
        JavaTools["Java Tools (JADX, JD-GUI, Recaf)"]
        AndroidTools["Android Tools"]
        PETools["PE Analysis Tools"]
        NetworkTools["Network Tools"]
        ProcessTools["Process Inspection"]
        Utilities["Utilities (Notepad++, CyberChef, 7-Zip)"]
    end
    
    Desktop --> SendTo
    ContextMenu --> SendTo
    SendTo --> Tool["Selected Tool"]
    Installer --> Shell
    Shell --> ContextMenu
    Installer --> Tool
```

Sources: [README.md:7-10]()

### User Interaction Flow

```mermaid
sequenceDiagram
    actor User
    participant Explorer as "File Explorer"
    participant ContextMenu as "Context Menu"
    participant SendTo as "SendTo+ Menu"
    participant Tool as "Selected Tool"
    
    User->>Explorer: Right-click on file
    Explorer->>ContextMenu: Display context menu
    User->>ContextMenu: Select "retoolkit"
    ContextMenu->>SendTo: Launch SendTo+ menu
    SendTo->>User: Display tool categories
    User->>SendTo: Select tool category
    SendTo->>User: Display tools in category
    User->>SendTo: Select specific tool
    SendTo->>Tool: Launch tool with file as argument
    
    alt Desktop Icon Path
        User->>Desktop: Click retoolkit icon
        Desktop->>SendTo: Launch SendTo+ menu
        SendTo->>User: Display tool categories
        User->>SendTo: Select tool category
        SendTo->>User: Display tools in category
        User->>SendTo: Select specific tool
        SendTo->>Tool: Launch tool
    end
```

Sources: [README.md:7-10](), [assets/retoolkit.gif]()

## Tool Categories

retoolkit organizes tools into logical categories based on their functionality:

| Category | Description | Notable Tools |
|----------|-------------|---------------|
| Debuggers | Tools for dynamic analysis and debugging | x64dbg (with plugins), HyperDbg |
| Decompilers | Tools for converting binaries to readable code | Ghidra, Cutter |
| .NET Tools | Tools for analyzing .NET applications | dnSpyEx, de4dot, ILSpy |
| Java Tools | Tools for analyzing Java applications | JADX, JD-GUI, Recaf |
| Hex Editors | Binary file editors | ImHex, FHex, ReHex |
| PE Tools | Tools for analyzing PE (Portable Executable) files | Resource Hacker, pev, WinAPI Search, capa |
| Process Inspection | Tools for analyzing running processes | XVolkolak, FileGrab |
| Network Tools | Tools for network traffic analysis | FakeNet-NG, Nmap |
| Utilities | General purpose utilities | Notepad++, CyberChef, 7-Zip |
| PDF Tools | Tools for analyzing PDF documents | pdfid.py, pdf-parser.py |
| Android Tools | Tools for Android app analysis | JADX, dex2jar |

Sources: [CHANGELOG.md:5-10](), [CHANGELOG.md:20-40](), [CHANGELOG.md:56-64](), [CHANGELOG.md:78-82](), [README.md:22-24]()

## Installation and Directory Structure

After installation, retoolkit organizes tools in a logical directory structure based on tool categories.

```mermaid
graph TD
    Root["{app} Root Directory"]
    
    Root --> bin["bin/"]
    Root --> android["android/"]
    Root --> debuggers["debuggers/"]
    Root --> decompilers["decompilers/"]
    Root --> dotnet["dotnet/"]
    Root --> hexeditors["hexeditors/"]
    Root --> java["java/"]
    Root --> network["network/"]
    Root --> pe["pe/"]
    Root --> pdf["pdf/"]
    Root --> processinspection["processinspection/"]
    Root --> utilities["utilities/"]
    Root --> sendto["sendto+/"]
    
    debuggers --> x64dbg["x64dbg/"]
    debuggers --> hyperdbg["hyperdbg/"]
    
    dotnet --> dnspyex["dnSpyEx/"]
    dotnet --> de4dot["de4dot/"]
    dotnet --> ilspy["ILSpy/"]
    
    java --> jadx["JADX/"]
    java --> jdgui["JD-GUI/"]
    java --> recaf["Recaf/"]
    
    hexeditors --> imhex["ImHex/"]
    hexeditors --> fhex["FHex/"]
    hexeditors --> rehex["ReHex/"]
    
    utilities --> npp["Notepad++/"]
    utilities --> cyberchef["CyberChef/"]
    utilities --> sevenzip["7-Zip/"]
    
    sendto --> categories["Category Folders"]
```

Sources: [README.md:14-16](), [CHANGELOG.md:56-64]()

## Modular Component Selection

The installer provides a modular approach allowing users to select which components they want to install:

```mermaid
flowchart TD
    Start([Start Installation]) --> Components[Component Selection Screen]
    
    Components --> Debuggers[Select Debuggers]
    Components --> Decompilers[Select Decompilers]
    Components --> DotNetTools[Select .NET Tools]
    Components --> JavaTools[Select Java Tools]
    Components --> HexEditors[Select Hex Editors]
    Components --> PETools[Select PE Tools]
    Components --> ProcessTools[Select Process Tools]
    Components --> NetworkTools[Select Network Tools]
    Components --> Utilities[Select Utilities]
    
    Debuggers --> x64dbgPlugins[Choose x64dbg Plugins]
    
    Debuggers --> Install
    Decompilers --> Install
    DotNetTools --> Install
    JavaTools --> Install
    HexEditors --> Install
    PETools --> Install
    ProcessTools --> Install
    NetworkTools --> Install
    Utilities --> Install
    x64dbgPlugins --> Install
    
    Install[Install Selected Components] --> Finish([Finish])
```

Sources: [CHANGELOG.md:70-74]()

## Version History

retoolkit has evolved significantly since its initial release, with regular updates adding new tools and features:

| Version | Release Date | Highlights |
|---------|--------------|------------|
| 2023.10 | October 2023 | Added AutoIt-Ripper, malduck, Simple Assembly Explorer, SpeakEasy, UWPSpy, XELFViewer |
| 2023.05 | May 2023 | Added 15+ new tools including GoReSym, FakeNet-NG, and WinObjEx64 |
| 2022.10 | October 2022 | Added Bazzar, HyperDbg, OpenHashTab; New documentation menu; User-selectable x64dbg plugins |
| 2022.04 | April 2022 | Added Echo Mirage, entropy, ForceToolkit, MiniDump; Removed dnSpy (replaced by dnSpyEx) |
| 2021.10 | October 2021 | New version numbering; Added Python, Java 8 Runtime, dnSpyEx; 15+ new tools |
| 2021d | 2021 | Added JADX; Improved organization by file type; New context menu |
| 2021c | 2021 | First public release |

Sources: [CHANGELOG.md:3-136]()

## Similar Projects

retoolkit has inspired other projects with similar goals:

- [indetectables-net/toolkit](https://github.com/indetectables-net/toolkit): Also focused on reverse engineering tools, includes an auto-updater
- [cristianzsh/forensictools](https://github.com/cristianzsh/forensictools): Focused on forensic tools

Sources: [README.md:38-43]()

---

