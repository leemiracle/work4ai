# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_fr_FR.md](README_fr_FR.md)
- [README_tr_TR.md](README_tr_TR.md)
- [README_zh_CN.md](README_zh_CN.md)
- [assets/retoolkit.ico](assets/retoolkit.ico)
- [src/installer/retoolkit.iss](src/installer/retoolkit.iss)
- [src/installer/signature/yara.iss](src/installer/signature/yara.iss)

</details>



This page provides detailed instructions for downloading, installing, and configuring retoolkit, a comprehensive collection of reverse engineering and malware analysis tools for Windows x86 and x64 systems. For information about using the installed tools, see [User Interface and Usage](#1.2).

## System Requirements

- Windows 7/8/10/11 (x86 or x64)
- Administrator privileges for installation
- Approximately 2-5GB of free disk space (depending on selected components)
- **Important**: It is strongly recommended to install retoolkit in a virtual machine for security isolation

Sources: [README.md:25-28]()

## Download Process

The retoolkit installer is distributed as an executable setup file built with Inno Setup.

1. Navigate to the [Releases](https://github.com/mentebinaria/retoolkit/releases) section of the retoolkit GitHub repository
2. Download the latest setup program (e.g., `retoolkit_2023.10_setup.exe`)
3. For versions 2022.10 and newer, you can verify file integrity using the included CHECKSUMS.txt file

```mermaid
flowchart LR
    A["User"] --> B["GitHub Releases Page"]
    B --> C["Download Latest Setup File"]
    C --> D["Verify Checksums (Optional)"]
    D --> E["Run Installer"]
```

Sources: [README.md:18-20](), [CHANGELOG.md:71]()

## Installation Process

### Running the Installer

1. Double-click the downloaded setup file to begin installation
2. If prompted by User Account Control, click "Yes" to allow the installer to make changes to your device
3. The setup wizard will guide you through the installation process

### Component Selection

retoolkit uses a modular installation approach where you can select which tool categories to install based on your needs.

```mermaid
flowchart TD
    A["Setup Wizard"] --> B["License Agreement"]
    B --> C["Component Selection"]
    C --> D["Installation Location"]
    D --> E["Additional Tasks"]
    E --> F["Installation"]
    F --> G["Completion"]
    
    C --> C1["Categories"]
    
    subgraph "Tool Categories"
        C1 --> D1["Android Tools"]
        C1 --> D2["AutoIt Decompilers"]
        C1 --> D3["Calculators"]
        C1 --> D4["Cobalt Strike Analysis"]
        C1 --> D5["Debuggers"]
        C1 --> D6["Decompilers"]
        C1 --> D7["Delphi Tools"]
        C1 --> D8[".NET Tools"]
        C1 --> D9["ELF Tools"]
        C1 --> D10["Go Tools"]
        C1 --> D11["Hex Editors"]
        C1 --> D12["Java Tools"]
        C1 --> D13["OLE/Compound File Tools"]
        C1 --> D14["Network Tools"]
        C1 --> D15["PDF Tools"]
        C1 --> D16["PE Tools"]
        C1 --> D17["Process Inspection"]
        C1 --> D18["Programming"]
        C1 --> D19["Signature Tools"]
        C1 --> D20["Utilities"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

The installer includes over 20 tool categories, each containing specialized tools for different aspects of reverse engineering and malware analysis. You can view the detailed list of included tools in the [Tool Categories](#2) wiki section.

Sources: [src/installer/retoolkit.iss:28-178]()

### Custom x64dbg Plugin Selection

Since version 2022.10, you can choose which x64dbg plugins to install:

```mermaid
flowchart TD
    A["x64dbg Installation"] --> B["Plugin Selection"]
    B --> C["checksec"]
    B --> D["MapoAnalyzer"]
    B --> E["Multiline Ultimate Assembler"]
    B --> F["OllyDumpEx"]
    B --> G["ScyllaHide"]
    B --> H["SlothBP"]
    B --> I["SwissArmyKnife"]
    B --> J["xAnalyzer"]
    B --> K["xSelectBlock"]
    B --> L["YaraGen"]
```

Sources: [CHANGELOG.md:74]()

### Installation Options

During installation, you have several optional tasks you can enable:

| Option | Description | Effect |
|--------|-------------|--------|
| Add to PATH | Add programs to PATH environment variable | Makes command-line tools accessible from any directory |
| Create cmd.exe shortcut | Add command prompt shortcut to desktop | Provides quick access to command line |
| Delete MS Store Python | Remove Microsoft Store Python shortcuts | Prevents conflicts with installed Python |
| Disable Windows Update | Block Windows Update service | Reduces network noise during malware analysis |

Sources: [src/installer/retoolkit.iss:211-215]()

## Post-Installation Configuration

### Desktop Integration

After installation, retoolkit creates a desktop shortcut that opens the tool selection interface. The shortcut uses SendTo+ to provide a categorized menu of the installed tools.

```mermaid
flowchart LR
    A["Desktop Icon"] --> B["SendTo+ Interface"]
    B --> C["Tool Category Selection"]
    C --> D["Specific Tool Selection"]
    D --> E["Tool Launches"]
```

Sources: [src/installer/retoolkit.iss:189-194]()

### Context Menu Integration

retoolkit integrates with the Windows Explorer context menu, allowing you to right-click on any file and select appropriate tools for analysis.

```mermaid
flowchart TD
    A["Right-click on File"] --> B["Select 'retoolkit' from Menu"]
    B --> C["SendTo+ Interface"]
    C --> D["Select Tool Category"]
    D --> E["Choose Specific Tool"]
    E --> F["Tool Opens with File as Argument"]
```

The context menu entry appears at the top of the right-click menu for quick access and uses the retoolkit icon for easy identification.

Sources: [src/installer/retoolkit.iss:197-202](), [README.md:9-10]()

### Environment Variables

If you selected the "Add to PATH" option during installation, retoolkit automatically adds several tool directories to your user PATH environment variable, making command-line tools accessible from any directory.

The following directories may be added to PATH depending on your component selections:

- `{app}\bin`
- `{app}\android\dex2jar`
- `{app}\debuggers\hyperdbg`
- `{app}\dotnet\de4dot`
- `{app}\ole\lessmsi`
- `{app}\ole\officemalscanner`
- `{app}\processinspection\hollowshunter`
- `{app}\processinspection\observer`
- `{app}\processinspection\pesieve`
- `{app}\programming\winpython\python-3.11.3.amd64`
- `{app}\utilities\winapiexec`

Where `{app}` is your installation directory (by default, this is `C:\Users\<username>\retoolkit`).

Sources: [src/installer/retoolkit.iss:217-277]()

## Directory Structure

After installation, retoolkit creates a directory structure that organizes tools by category:

```mermaid
flowchart TD
    A["Installation Directory"] --> B["bin/"]
    A --> C["android/"]
    A --> D["autoit/"]
    A --> E["debuggers/"]
    A --> F["decompilers/"]
    A --> G["dotnet/"]
    A --> H["hexeditors/"]
    A --> I["java/"]
    A --> J["network/"]
    A --> K["ole/"]
    A --> L["pdf/"]
    A --> M["pe/"]
    A --> N["processinspection/"]
    A --> O["programming/"]
    A --> P["sendto+/"]
    A --> Q["utilities/"]
    
    E --> E1["x64dbg/"]
    E --> E2["hyperdbg/"]
    
    G --> G1["dnspyex/"]
    G --> G2["de4dot/"]
    
    I --> I1["jadx/"]
    I --> I2["jd-gui/"]
    
    P --> P1["sendto/"]
    P1 --> P2["Category folders"]
```

The `sendto+` directory contains the context menu handler and configuration for the tool selection interface.

Sources: [src/installer/retoolkit.iss:180-186]()

## Verifying Your Installation

After installation, you can verify that retoolkit is working correctly by:

1. Checking for the desktop shortcut with the retoolkit icon
2. Right-clicking on a file to confirm the "retoolkit" option appears in the context menu
3. Running command-line tools that were added to PATH (if you selected that option)

## Updating retoolkit

To update retoolkit to a newer version:

1. Download the latest installer from the GitHub Releases page
2. Run the installer - it will detect and update your existing installation
3. Select any new components you want to install

Note that some settings and custom configurations may be preserved between updates.

## Uninstallation

To uninstall retoolkit:

1. Open the Windows Control Panel
2. Navigate to "Programs and Features" or "Apps & features"
3. Find retoolkit in the list and select "Uninstall"
4. Follow the uninstallation wizard

The uninstaller will remove all installed components and restore environment variables to their previous state.

Sources: [src/installer/retoolkit.iss:278-296]()

## Troubleshooting

### Common Installation Issues

| Issue | Possible Solution |
|-------|-------------------|
| "Access denied" during installation | Run the installer with administrator privileges |
| Tools not appearing in PATH | Log out and log back in to refresh environment variables |
| Context menu not appearing | Try restarting Windows Explorer |
| "File already exists" errors | Close any running tools and try again |

### Security Warnings

If you receive Windows SmartScreen or antivirus warnings during installation, this is normal as some reverse engineering tools may be flagged as potentially unwanted programs. If installing in a VM as recommended, you can safely proceed with the installation.

Sources: [README.md:25-28]()

---

# Page: User Interface and Usage

# User Interface and Usage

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



This document provides detailed information about how to interact with and use the retoolkit interface. It focuses on the different ways to access tools within the toolkit and the basic workflows for analyzing files. For information about specific tools included in retoolkit, see [Tool Categories](#2).

## Access Methods

retoolkit provides three primary methods to access its comprehensive set of reverse engineering tools:

1. Desktop icon
2. Context menu (right-click menu)
3. Keyboard shortcut (Ctrl+`)

Each method provides access to the same set of tools but serves different workflows and use cases.

```mermaid
flowchart TD
    User(("User"))
    Desktop["Desktop Icon"]
    ContextMenu["Context Menu\n(Right-click)"]
    Keyboard["Keyboard Shortcut\n(Ctrl+`)"]
    ToolCategories["Tool Categories"]
    SpecificTool["Specific Tool"]
    Analysis["File Analysis"]
    
    User --> Desktop
    User --> ContextMenu
    User --> Keyboard
    
    Desktop --> ToolCategories
    ContextMenu --> ToolCategories
    Keyboard --> ToolCategories
    
    ToolCategories --> SpecificTool
    SpecificTool --> Analysis
```

Sources: [README.md:7-10](), [CHANGELOG.md:44-45](), [CHANGELOG.md:70-71]()

## Desktop Icon Interface

After installing retoolkit, a desktop icon is created that provides access to all included tools without requiring a specific file to analyze.

### Using the Desktop Icon

1. Double-click the `retoolkit` icon on your desktop
2. A menu appears showing available tool categories
3. Navigate through categories to find your desired tool
4. Click on a tool to launch it

This access method is ideal when you want to:
- Browse available tools before selecting files to analyze
- Launch tools that don't require a specific input file
- Set up your analysis environment before loading files

```mermaid
sequenceDiagram
    actor User
    participant Desktop as "Desktop Icon"
    participant Menu as "Tool Categories Menu"
    participant Tool as "Selected Tool"
    
    User->>Desktop: Double-click
    Desktop->>Menu: Launch menu
    User->>Menu: Browse categories
    User->>Menu: Select tool
    Menu->>Tool: Launch
    Tool->>User: Ready for use
```

Sources: [README.md:9](), [CHANGELOG.md:129]()

## Context Menu Interface

The context menu interface is particularly useful when you already have a specific file you want to analyze.

### Accessing via Right-Click

1. Right-click on a file you want to analyze
2. Select `retoolkit` from the context menu
3. Choose a tool category
4. Select a specific tool
5. The selected tool will launch with your file automatically loaded

In versions prior to 2023.10, retoolkit was accessed through the "Send to" submenu. In current versions, it appears directly in the root of the right-click menu for easier access.

```mermaid
flowchart TD
    File["Target File"]
    RightClick["Right-click"]
    ContextMenu["Context Menu"]
    retoolkit["retoolkit"]
    Categories["Tool Categories"]
    Tool["Selected Tool"]
    
    File --> RightClick
    RightClick --> ContextMenu
    ContextMenu --> retoolkit
    retoolkit --> Categories
    Categories --> Tool
    File -- "Passed as argument" --> Tool
```

Sources: [README.md:10](), [CHANGELOG.md:14-15](), [CHANGELOG.md:127-128]()

### Tool Category Structure

The context menu organizes tools into logical categories based on their function:

| Category | Description | Examples |
|----------|-------------|----------|
| Debuggers | Tools for dynamic analysis | x64dbg, HyperDbg |
| Decompilers | Tools to convert binaries to readable code | Ghidra, Cutter |
| .NET Tools | Tools for .NET application analysis | dnSpyEx, ILSpy |
| Java Tools | Tools for Java application analysis | JADX, JD-GUI |
| Hex Editors | Low-level binary file editors | ImHex, FHex |
| PE Tools | Tools for PE file analysis | Resource Hacker, pev |
| Process Inspection | Tools to analyze running processes | XVolkolak, FileGrab |
| Utilities | General-purpose tools | Notepad++, CyberChef |

Sources: [CHANGELOG.md:123](), [README.md:24]()

## Keyboard Shortcut

Since version 2022.10, retoolkit can be accessed using the keyboard shortcut `Ctrl+``. This shortcut opens the retoolkit context menu, providing quick access to tools without using the mouse.

```mermaid
sequenceDiagram
    actor User
    participant Keyboard as "Keyboard (Ctrl+`)"
    participant Menu as "retoolkit Menu"
    participant Category as "Tool Category"
    participant Tool as "Selected Tool"
    
    User->>Keyboard: Press Ctrl+`
    Keyboard->>Menu: Open retoolkit menu
    User->>Menu: Select category
    Menu->>Category: Show tools in category
    User->>Category: Select tool
    Category->>Tool: Launch tool
```

Sources: [CHANGELOG.md:70-71]()

## Workflow Examples

### Analyzing a Suspicious Binary

```mermaid
flowchart LR
    Binary["Suspicious Binary"]
    rightClick["Right-click"]
    retoolkit["retoolkit"]
    Static["Static Analysis"]
    Dynamic["Dynamic Analysis"]
    PETools["PE Tools"]
    Debuggers["Debuggers"]
    ResourceHacker["Resource Hacker"]
    x64dbg["x64dbg"]
    
    Binary --> rightClick
    rightClick --> retoolkit
    retoolkit --> Static
    retoolkit --> Dynamic
    Static --> PETools
    Dynamic --> Debuggers
    PETools --> ResourceHacker
    Debuggers --> x64dbg
    ResourceHacker -- "Extract resources" --> Binary
    x64dbg -- "Debug execution" --> Binary
```

### Examining a .NET Application

```mermaid
flowchart TD
    DotNetApp[".NET Application"]
    rightClick["Right-click"]
    retoolkit["retoolkit"]
    DotNetTools[".NET Tools"]
    dnSpyEx["dnSpyEx"]
    de4dot["de4dot"]
    
    DotNetApp --> rightClick
    rightClick --> retoolkit
    retoolkit --> DotNetTools
    DotNetTools --> dnSpyEx
    DotNetTools --> de4dot
    de4dot -- "If obfuscated,\ndeobfuscate first" --> DotNetApp
    dnSpyEx -- "Decompile and analyze" --> DotNetApp
```

Sources: [README.md:7-10](), [CHANGELOG.md:56-64](), [CHANGELOG.md:108-109]()

## File Type Association

retoolkit organizes tools based on the target file type, ensuring that the most relevant tools are easily accessible for different file types.

For example:
- When right-clicking on a .NET assembly, .NET analysis tools will be prominently available
- When right-clicking on a Java .jar or .class file, Java analysis tools will be highlighted
- When right-clicking on an executable, debuggers and PE analysis tools will be suggested

This organization helps users quickly find the most appropriate tools for the specific file they're analyzing.

```mermaid
flowchart TD
    File["Target File"]
    FileType{"File Type?"}
    DotNet[".NET Assembly"]
    Java["Java JAR/Class"]
    PE["PE Executable"]
    PDF["PDF Document"]
    
    DotNetTools[".NET Tools\n(dnSpyEx, ILSpy)"]
    JavaTools["Java Tools\n(JADX, JD-GUI)"]
    PETools["PE Tools\n(Resource Hacker)"]
    DebugTools["Debuggers\n(x64dbg)"]
    PDFTools["PDF Tools\n(pdfid, pdf-parser)"]
    
    File --> FileType
    FileType -- ".NET" --> DotNet
    FileType -- "Java" --> Java
    FileType -- "PE" --> PE
    FileType -- "PDF" --> PDF
    
    DotNet --> DotNetTools
    Java --> JavaTools
    PE --> PETools
    PE --> DebugTools
    PDF --> PDFTools
```

Sources: [CHANGELOG.md:123-127](), [README.md:24]()

## Evolution of the Interface

The retoolkit interface has evolved significantly over its versions:

- **Pre-2021d**: Used Start Menu shortcuts and basic organization
- **2021d**: Introduced context menu organization by file type, removed Start Menu shortcuts
- **2022.10**: Added Ctrl+R shortcut (later changed to Ctrl+`)
- **2023.10**: Moved retoolkit from "Send to" submenu to root of right-click menu

These changes have focused on improving usability and making tools more accessible based on the context of the file being analyzed.

Sources: [CHANGELOG.md:123-130](), [CHANGELOG.md:14-15](), [CHANGELOG.md:70-71]()

## Tips for Efficient Usage

- Use the desktop icon when you want to explore available tools
- Use the context menu when you already have a file to analyze
- Use the keyboard shortcut for quick access without using the mouse
- For frequent operations, learn which tools are in which categories to speed up navigation
- When analyzing multiple files of the same type, keep the appropriate analysis tool open and use it to open additional files

Sources: [README.md:7-10](), [CHANGELOG.md:70-71]()

---

# Page: Tool Categories

# Tool Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_fr_FR.md](README_fr_FR.md)
- [README_tr_TR.md](README_tr_TR.md)
- [README_zh_CN.md](README_zh_CN.md)
- [assets/retoolkit.ico](assets/retoolkit.ico)
- [src/installer/retoolkit.iss](src/installer/retoolkit.iss)
- [src/installer/signature/yara.iss](src/installer/signature/yara.iss)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the diverse tool categories included in retoolkit, a collection of software designed for reverse engineering and malware analysis on Windows systems. Each category serves a specific purpose in the reverse engineering workflow, containing carefully selected tools that complement each other. For information about installing these tools, see [Installation and Setup](#1.1). For details on how to access and use these tools through the retoolkit interface, see [User Interface and Usage](#1.2).

Sources: [README.md:5-10](), [retoolkit.iss:27-177]()

## Category Organization

The retoolkit installer organizes tools into logical categories, allowing users to select which components they want to install. These categories are reflected in both the installation process and the directory structure after installation.

```mermaid
graph TD
    retoolkit["retoolkit"] --> Categories["Tool Categories"]
    
    Categories --> Debuggers["Debuggers"]
    Categories --> Decompilers["Decompilers"]
    Categories --> DotNetTools["Dotnet Tools"]
    Categories --> PETools["PE Tools"]
    Categories --> JavaTools["Java"]
    Categories --> HexEditors["Hex Editors"]
    Categories --> ProcessInspection["Process Inspection"]
    Categories --> Network["Network"]
    Categories --> Android["Android Tools"]
    Categories --> PDF["PDF Tools"]
    Categories --> OLE["OLE/Compound File Analysis"]
    Categories --> Programming["Programming"]
    Categories --> Utilities["Utilities"]
    Categories --> AutoIt["AutoIt Decompilers"]
    Categories --> ELF["ELF Tools"]
    Categories --> Go["Go Tools"]
    Categories --> Delphi["Delphi Tools"]
    Categories --> Unpacking["Unpacking"]
    Categories --> Signature["Signature"]
    Categories --> SystemInfo["System Information"]
    Categories --> CobaltStrike["Cobalt Strike Beacon Analysis"]
    Categories --> Calculators["Calculators"]
```

Sources: [retoolkit.iss:28-177](), [CHANGELOG.md:5-13](), [CHANGELOG.md:19-39]()

## Directory Structure

After installation, tools are organized in a logical directory structure that mirrors the categories. Each category has its own directory containing the associated tools.

```mermaid
graph TD
    AppDir["retoolkit Root Directory"] --> Folders
    
    subgraph "Folders"
        android["android/"]
        autoit["autoit/"]
        bin["bin/"]
        debuggers["debuggers/"]
        decompilers["decompilers/"]
        dotnet["dotnet/"]
        hexeditors["hexeditors/"]
        java["java/"]
        network["network/"]
        ole["ole/"]
        pdf["pdf/"]
        pe["pe/"]
        processinspection["processinspection/"]
        programming["programming/"]
        sendto["sendto+/"]
        utilities["utilities/"]
        signature["signature/"]
        systeminformation["systeminformation/"]
        unpacking["unpacking/"]
        calculators["calculators/"]
        go["go/"]
        elf["elf/"]
        delphi["delphi/"]
    end
    
    sendto --> ToolCategories["Category-based subfolders"]
```

Sources: [retoolkit.iss:180-187](), [retoolkit.iss:179-187]()

## Category Descriptions and Key Tools

### Debuggers

Debuggers allow dynamic analysis of programs during execution, letting analysts inspect memory, set breakpoints, and analyze program flow.

**Key Tools:**
- **x64dbg**: A powerful open-source debugger for Windows with a comprehensive plugin system
- **HyperDbg**: A kernel-mode debugger with advanced features

Sources: [retoolkit.iss:47-49](), [CHANGELOG.md:60-62]()

### Decompilers

Decompilers convert executable files back into higher-level representations that are more readable for humans.

**Key Tools:**
- **Ghidra**: NSA's software reverse engineering framework
- **Cutter**: A GUI for Radare2 reverse engineering framework

Sources: [retoolkit.iss:52-54](), [CHANGELOG.md:45-46]()

### Dotnet Tools

Specialized tools for analyzing .NET applications and assemblies.

**Key Tools:**
- **dnSpyEx**: .NET debugger and assembly editor (maintained dnSpy fork)
- **de4dot**: .NET deobfuscator and unpacker
- **ILSpy**: .NET assembly browser and decompiler
- **DotDumper**: .NET assembly dumper
- **SAE (Simple Assembly Explorer)**: Tool for exploring and modifying .NET assemblies

Sources: [retoolkit.iss:61-68](), [CHANGELOG.md:108](), [CHANGELOG.md:8](), [CHANGELOG.md:22-24]()

### PE Tools

Tools for analyzing and manipulating Portable Executable (PE) files, the standard format for Windows executables.

**Key Tools:**
- **DIE (Detect It Easy)**: File identification tool
- **Resource Hacker**: Resource editor for Windows executable files
- **PEBear**: PE file analysis tool
- **capa**: Tool to identify capabilities in executable files
- **pev**: PE analysis toolkit
- **WinAPI Search**: Tool to search for Windows API calls in binaries

Sources: [retoolkit.iss:113-128](), [CHANGELOG.md:61-62]()

### Java Tools

Tools for analyzing and decompiling Java applications.

**Key Tools:**
- **JADX**: Java decompiler for Android APK files
- **JD-GUI**: Java decompiler with graphical interface
- **Recaf**: Java bytecode editor

Sources: [retoolkit.iss:89-92](), [CHANGELOG.md:123-125]()

### Hex Editors

Editors that allow viewing and editing of file contents at the byte level.

**Key Tools:**
- **ImHex**: Advanced hex editor with pattern language and data analysis
- **FHex**: Fast hex editor
- **ReHex**: Reverse engineers' hex editor
- **HxD**: Popular general-purpose hex editor

Sources: [retoolkit.iss:82-86](), [CHANGELOG.md:60-61]()

### Process Inspection

Tools for analyzing running processes, inspecting memory, and detecting code injection.

**Key Tools:**
- **ProcessHacker/System Informer**: Advanced process monitoring tool
- **API Monitor**: Tool for monitoring API calls
- **pe-sieve**: Memory scanner detecting malicious implants
- **hollows_hunter**: Process hollowing detection tool
- **XVolkolak**: Memory dumping and code extraction tool
- **Observer**: Process monitoring utility

Sources: [retoolkit.iss:131-138](), [CHANGELOG.md:51-52](), [CHANGELOG.md:28-32]()

### Network Tools

Tools for network traffic analysis and simulation.

**Key Tools:**
- **FakeNet-NG**: Network simulation tool
- **Echo Mirage**: Network traffic interception tool
- **Nmap**: Network scanning utility

Sources: [retoolkit.iss:102-105](), [CHANGELOG.md:26](), [CHANGELOG.md:30]()

### Android Tools

Tools specifically for analyzing Android applications.

**Key Tools:**
- **dex2jar**: Tool to convert Android DEX files to Java JAR files

Sources: [retoolkit.iss:29-30](), [CHANGELOG.md:62]()

### PDF Tools

Tools for analyzing PDF documents, which can contain malicious content.

**Key Tools:**
- **pdf-parser**: PDF parsing tool
- **pdfid**: PDF identification and analysis tool

Sources: [retoolkit.iss:108-110](), [CHANGELOG.md:112-113]()

### OLE/Compound File Analysis

Tools for analyzing Office documents and other OLE compound files.

**Key Tools:**
- **oledump**: OLE file analyzer
- **oletools**: Set of tools for analyzing OLE files
- **lessmsi**: Tool to extract MSI files

Sources: [retoolkit.iss:95-99](), [CHANGELOG.md:109-110]()

### Programming Tools

Development tools useful for reverse engineers to create scripts or compile code.

**Key Tools:**
- **Dev-C++**: C/C++ IDE
- **FASM**: Fast Assembly language compiler
- **WinPython**: Python distribution for Windows

Sources: [retoolkit.iss:141-144](), [CHANGELOG.md:104-106]()

### Utilities

General-purpose tools that support reverse engineering tasks.

**Key Tools:**
- **7-Zip**: File archiver
- **CyberChef**: Data encoding/decoding and transformation tool
- **Notepad++**: Text editor with syntax highlighting
- **ErrorLookup**: Windows error code lookup tool
- **Windows Update Blocker**: Tool to disable Windows Updates for cleaner network captures

Sources: [retoolkit.iss:163-177](), [CHANGELOG.md:14](), [CHANGELOG.md:85]()

### Additional Categories

retoolkit includes several other specialized categories:

- **AutoIt Decompilers**: Tools for decompiling AutoIt scripts
- **ELF Tools**: Tools for analyzing ELF format executables (common in Linux)
- **Go Tools**: Tools for analyzing Golang executables
- **Delphi Tools**: Tools specialized for Delphi applications
- **Unpacking Tools**: Tools for unpacking or deobfuscating packed executables
- **Signature Tools**: Tools for creating and using signature-based detection
- **System Information**: Tools for gathering system information
- **Cobalt Strike Beacon Analysis**: Tools for detecting and analyzing Cobalt Strike beacons
- **Calculators**: Various calculation tools useful for reverse engineers

Sources: [retoolkit.iss:33-34](), [retoolkit.iss:71-72](), [retoolkit.iss:76-79](), [retoolkit.iss:58-59](), [retoolkit.iss:154-160](), [retoolkit.iss:147-148](), [retoolkit.iss:151-152](), [retoolkit.iss:42-44](), [retoolkit.iss:38-39]()

## Category Access and Integration

retoolkit provides multiple ways to access tools within categories:

1. **Desktop Icon**: The main retoolkit icon opens the tool selection interface
2. **Context Menu**: Right-clicking on files provides category-based access to tools
3. **SendTo+ Integration**: Tools are organized in the SendTo+ menu by category

```mermaid
sequenceDiagram
    actor User
    participant Desktop as "Desktop Icon"
    participant Explorer as "File Explorer"
    participant Context as "Context Menu"
    participant SendTo as "SendTo+ Menu"
    participant Category as "Tool Category"
    participant Tool as "Selected Tool"
    
    User->>Desktop: Double-click retoolkit icon
    Desktop->>SendTo: Open SendTo+ utility
    SendTo->>Category: Show tool categories
    Category->>Tool: Show tools in category
    User->>Tool: Select tool to launch
    
    User->>Explorer: Right-click on file
    Explorer->>Context: Show context menu
    User->>Context: Select "retoolkit"
    Context->>SendTo: Open SendTo+ utility
    SendTo->>Category: Show tool categories
    Category->>Tool: Show tools in category
    User->>Tool: Select tool to launch
    Tool->>Tool: Open file for analysis
```

Sources: [README.md:7-10](), [retoolkit.iss:198-202](), [retoolkit.iss:179-202]()

## Environment Integration

Many tools are added to the system PATH during installation, allowing them to be used from the command line in any directory.

| Category | Tools Added to PATH |
|----------|---------------------|
| Android Tools | dex2jar |
| Debuggers | hyperdbg |
| Dotnet Tools | de4dot |
| OLE Tools | lessmsi, officemalscanner |
| Process Inspection | hollows_hunter, observer, pe-sieve |
| Programming | WinPython |
| Utilities | winapiexec |
| General | Tools in \bin directory |

Sources: [retoolkit.iss:260-275](), [retoolkit.iss:212-214]()

## Component Selection during Installation

During installation, users can select which tool categories and specific tools they want to install, allowing for a customized setup that meets their specific needs.

```mermaid
flowchart TD
    Start["Installation Start"] --> ComponentSelection["Component Selection"]
    ComponentSelection --> Categories["Tool Categories"]
    
    Categories --> Debug["Debuggers"]
    Categories --> Decompile["Decompilers"]
    Categories --> DotNet["Dotnet Tools"]
    Categories --> PE["PE Tools"]
    Categories --> Java["Java Tools"]
    Categories --> Hex["Hex Editors"]
    Categories --> ProcInsp["Process Inspection"]
    Categories --> Net["Network Tools"]
    Categories --> Utils["Utilities"]
    Categories --> Other["Other Categories"]
    
    Debug --> x64dbg["x64dbg"]
    Debug --> HyperDbg["HyperDbg"]
    
    x64dbg --> Plugins["Plugin Selection"]
    Plugins --> PluginSelect["Choose Individual Plugins"]
    
    ComponentSelection --> Installation["Installation Process"]
    Installation --> Finish["Finished Setup"]
```

Sources: [retoolkit.iss:28-177](), [CHANGELOG.md:73-74]()

## Evolution of Tool Categories

The tool categories in retoolkit have evolved over time, with new categories being added and existing ones being expanded with new tools. The changelog shows this evolution:

| Version | New Categories/Notable Changes |
|---------|--------------------------------|
| 2023.10 | Added tools: AutoIt-Ripper, UWPSpy, XELFViewer, SAE, SpeakEasy |
| 2023.05 | Added Go category, Calculators category, System Information improvements |
| 2022.10 | Added HyperDbg, WinAPI Search |
| 2022.04 | Added Echo Mirage, ForceToolkit |
| 2021.10 | Reorganized MSI analysis tools under OLE tools, added Python, Java Runtime, and many specialized tools |
| 2021d | Better organization based on file type, new context menu |
| 2021c | First public release |

Sources: [CHANGELOG.md:3-135]()

---

# Page: Debugging Tools

# Debugging Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/installer/cobaltstrike/1768.iss](src/installer/cobaltstrike/1768.iss)
- [src/installer/cobaltstrike/cobaltstrikescan.iss](src/installer/cobaltstrike/cobaltstrikescan.iss)
- [src/installer/debuggers/hyperdbg.iss](src/installer/debuggers/hyperdbg.iss)
- [src/installer/debuggers/x64dbg.iss](src/installer/debuggers/x64dbg.iss)
- [src/installer/pdf/pdf-parser.iss](src/installer/pdf/pdf-parser.iss)
- [src/installer/pdf/pdfid.iss](src/installer/pdf/pdfid.iss)
- [src/installer/unpacking/upx.iss](src/installer/unpacking/upx.iss)

</details>



## Purpose and Scope

This document provides detailed information about the debugging tools included in retoolkit. It focuses primarily on x64dbg and its plugins, as well as HyperDbg. For information about decompilers, which are often used alongside debuggers, see [Decompilers](#2.2).

## Overview of Debugging Tools

Retoolkit includes powerful debugging tools designed specifically for reverse engineering and malware analysis. These tools allow analysts to examine program execution at runtime, set breakpoints, analyze memory, and understand program behavior.

### Available Debuggers

The following debuggers are included in retoolkit:

| Debugger | Description | Architecture Support |
|----------|-------------|----------------------|
| x64dbg   | A feature-rich open-source debugger with extensive plugin support | x86 and x64 |
| HyperDbg | A hypervisor-level debugger that operates at a lower level | x64 only |

```mermaid
graph TD
    subgraph "retoolkit Debugging Tools"
        debuggers["Debuggers"]
        debuggers --> x64dbg["x64dbg"]
        debuggers --> hyperdbg["HyperDbg (64-bit only)"]
        
        x64dbg --> x32["x32 Version"]
        x64dbg --> x64["x64 Version"]
        x64dbg --> plugins["Plugins"]
        
        plugins --> checksec["checksec"]
        plugins --> mapo["MapoAnalyzer"]
        plugins --> multiasm["Multiline Ultimate Assembler"]
        plugins --> ollydump["OllyDumpEx"]
        plugins --> scylla["ScyllaHide"]
        plugins --> slothbp["SlothBP"]
        plugins --> swiss["SwissArmyKnife"]
        plugins --> xAnalyzer["xAnalyzer"]
        plugins --> xSelect["xSelectBlock"]
        plugins --> yaragen["YaraGen"]
    end
```

Sources: [src/installer/debuggers/x64dbg.iss:4-111](), [src/installer/debuggers/hyperdbg.iss:4-8]()

## Installation Structure

Debugging tools are installed as optional components during the retoolkit setup process. Users can select which debuggers and specific plugins they want to install.

```mermaid
flowchart TD
    subgraph "Installation Components"
        installer["retoolkit Installer"]
        components["Component Selection"]
        
        installer --> components
        
        components --> debuggerComp["Debuggers"]
        
        debuggerComp --> x64dbgComp["x64dbg"]
        debuggerComp --> hyperdbgComp["HyperDbg (64-bit only)"]
        
        x64dbgComp --> scripts["Scripts"]
        x64dbgComp --> pluginsComp["Plugins"]
        
        pluginsComp --> checksecComp["checksec"]
        pluginsComp --> mapoComp["MapoAnalyzer"]
        pluginsComp --> multiasmComp["Multiline Ultimate Assembler"]
        pluginsComp --> ollydumpComp["OllyDumpEx"]
        pluginsComp --> scyllaComp["ScyllaHide"]
        pluginsComp --> slothbpComp["SlothBP"]
        pluginsComp --> swissComp["SwissArmyKnife"]
        pluginsComp --> xAnalyzerComp["xAnalyzer"]
        pluginsComp --> xSelectComp["xSelectBlock"]
        pluginsComp --> yaragenComp["YaraGen"]
    end
```

Sources: [src/installer/debuggers/x64dbg.iss:4-5](), [src/installer/debuggers/x64dbg.iss:25-108](), [src/installer/debuggers/hyperdbg.iss:4-5]()

## x64dbg Debugger

### Overview

x64dbg is a powerful open-source debugger for Windows designed specifically for reverse engineering and malware analysis. It includes both 32-bit and 64-bit versions, allowing analysts to debug applications of either architecture.

### Key Features

- User-friendly interface with customizable appearance
- Memory map viewing and editing
- CPU and register manipulation
- Script support for automation
- Comprehensive breakpoint system
- Integrated help documentation
- Extensive plugin architecture

### Directory Structure

x64dbg is installed in the following location:

```
{app}\debuggers\x64dbg\
```

With x32 and x64 releases located at:

```
{app}\debuggers\x64dbg\release\x32\
{app}\debuggers\x64dbg\release\x64\
```

Sources: [src/installer/debuggers/x64dbg.iss:7-8]()

### Integration with retoolkit

x64dbg is accessible through:

1. Start menu shortcut
2. Right-click context menu via the "Send to" functionality
3. Documentation can be accessed through "Send to > Documentation > x64dbg"

Sources: [src/installer/debuggers/x64dbg.iss:10-14]()

## x64dbg Plugins

x64dbg's functionality is extended through various plugins. The following plugins are included in retoolkit:

```mermaid
graph TD
    subgraph "x64dbg Plugin Architecture"
        x64dbg["x64dbg Core"]
        x32plugins["x32 Plugins Directory"]
        x64plugins["x64 Plugins Directory"]
        
        x64dbg --> x32plugins
        x64dbg --> x64plugins
        
        x32plugins --> p32["32-bit Plugins"]
        x64plugins --> p64["64-bit Plugins"]
        
        p32 --> checksec32["checksec"]
        p32 --> mapo32["MapoAnalyzer"]
        p32 --> multiasm32["Multiline Ultimate Assembler"]
        p32 --> ollydump32["OllyDumpEx"]
        p32 --> scylla32["ScyllaHide"]
        p32 --> slothbp32["SlothBP"]
        p32 --> swiss32["SwissArmyKnife"]
        p32 --> xAnalyzer32["xAnalyzer"]
        p32 --> xSelect32["xSelectBlock"]
        p32 --> yaragen32["YaraGen"]
        
        p64 --> checksec64["checksec"]
        p64 --> mapo64["MapoAnalyzer"]
        p64 --> multiasm64["Multiline Ultimate Assembler"]
        p64 --> ollydump64["OllyDumpEx"]
        p64 --> scylla64["ScyllaHide"]
        p64 --> slothbp64["SlothBP"]
        p64 --> swiss64["SwissArmyKnife"]
        p64 --> xAnalyzer64["xAnalyzer"]
        p64 --> xSelect64["xSelectBlock"]
        p64 --> yaragen64["YaraGen"]
    end
```

Sources: [src/installer/debuggers/x64dbg.iss:25-111]()

### Plugin Details

Each plugin serves a specific purpose in the reverse engineering workflow:

#### 1. checksec (v0.1)

A security feature checker that analyzes PE files for security mitigations such as ASLR, DEP, SafeSEH, etc.

Sources: [src/installer/debuggers/x64dbg.iss:28-34]()

#### 2. MapoAnalyzer (v1.3)

Helps analyze code to identify patterns and algorithmic structures.

Sources: [src/installer/debuggers/x64dbg.iss:36-42]()

#### 3. Multiline Ultimate Assembler (v2.3.6)

Allows writing and assembling multiple lines of assembly code directly within the debugger.

Sources: [src/installer/debuggers/x64dbg.iss:44-53]()

#### 4. OllyDumpEx (v1.84)

A memory dumping tool that can extract and reconstruct executables from memory.

Sources: [src/installer/debuggers/x64dbg.iss:55-61]()

#### 5. ScyllaHide (v2023-03-24_13-03)

An anti-anti-debugging plugin that helps hide the debugger from detection mechanisms employed by protected applications.

Sources: [src/installer/debuggers/x64dbg.iss:63-71]()

#### 6. SlothBP (v1.0.21)

Manages advanced breakpoints for complex debugging scenarios.

Sources: [src/installer/debuggers/x64dbg.iss:73-79]()

#### 7. SwissArmyKnife (v9-26-2020)

A multi-feature utility plugin offering various debugging and analysis tools.

Sources: [src/installer/debuggers/x64dbg.iss:81-87]()

#### 8. xAnalyzer (v2.5.6)

Analyzes and annotates assembly code to provide more context about function calls and APIs.

Sources: [src/installer/debuggers/x64dbg.iss:89-95]()

#### 9. xSelectBlock (v0.1)

Enhances code selection capabilities within the debugger.

Sources: [src/installer/debuggers/x64dbg.iss:97-103]()

#### 10. YaraGen (v0.1)

Creates YARA signatures from the binary being analyzed.

Sources: [src/installer/debuggers/x64dbg.iss:105-111]()

## HyperDbg Debugger

### Overview

HyperDbg is a hypervisor-level debugger that operates at a lower level than traditional user-mode or kernel-mode debuggers. It is only available for 64-bit systems.

### Key Features

- Hypervisor-level debugging
- Transparent debugging that's harder for malware to detect
- Advanced hardware and virtual machine monitoring capabilities
- Low-level system analysis features

### Installation Structure

HyperDbg is installed in:

```
{app}\debuggers\hyperdbg\
```

Sources: [src/installer/debuggers/hyperdbg.iss:4-8]()

## Debugging Workflow

When using debuggers in retoolkit, the typical workflow involves:

```mermaid
sequenceDiagram
    participant User
    participant Explorer as "File Explorer"
    participant SendTo as "SendTo+ Menu"
    participant Debugger as "Selected Debugger"
    participant Target as "Target Program"
    
    User->>Explorer: Right-click on executable
    Explorer->>SendTo: Display SendTo+ menu
    User->>SendTo: Select "Debuggers"
    SendTo->>User: Show available debuggers
    User->>SendTo: Select debugger (e.g., x64dbg)
    SendTo->>Debugger: Launch debugger with target
    Debugger->>Target: Load and prepare for debugging
    Debugger->>User: Display debugging interface
    User->>Debugger: Set breakpoints, analyze code
    User->>Debugger: Step through execution
    User->>Debugger: Examine memory, registers
    User->>Debugger: Use plugins for specific analysis
```

Sources: [src/installer/debuggers/x64dbg.iss:10-14]()

## Related Tools

While not strictly debuggers, retoolkit also includes unpacking tools like UPX which are often used alongside debuggers during the reverse engineering process.

Sources: [src/installer/unpacking/upx.iss:4-9]()

---

# Page: Decompilers

# Decompilers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/installer/decompilers/cutter.iss](src/installer/decompilers/cutter.iss)
- [src/installer/decompilers/ghidra.iss](src/installer/decompilers/ghidra.iss)
- [src/installer/pe/capa.iss](src/installer/pe/capa.iss)

</details>



## Purpose and Scope

This document provides detailed information about the decompiler tools included in retoolkit. Decompilers are essential reverse engineering tools that transform compiled binaries back into a higher-level representation, making the analysis of executable files significantly easier. For information about debugging tools, see [Debugging Tools](#2.1), and for .NET-specific analysis tools, see [.NET Analysis Tools](#2.3).

## Overview of Included Decompilers

Retoolkit includes powerful decompilation tools designed specifically for reverse engineering binary applications. These tools are installed in the `decompilers` directory and can be accessed through desktop icons or the context menu integration.

```mermaid
graph TD
    subgraph "Decompilers in retoolkit"
        decompilers["decompilers/"]
        decompilers --> ghidra["ghidra/"]
        decompilers --> cutter["cutter/"]
        
        ghidra --> ghidraRun["ghidraRun.bat"]
        ghidra --> ghidraDocs["docs/"]
        ghidra --> ghidraSupport["support/"]
        
        cutter --> cutterExe["cutter.exe"]
    end
```

Sources: [src/installer/decompilers/ghidra.iss:7-8](), [src/installer/decompilers/cutter.iss:7-8]()

## Included Decompilers

### Ghidra

Ghidra is a powerful software reverse engineering (SRE) framework developed by the National Security Agency (NSA). It includes a suite of analysis tools that help analyze compiled code on various platforms including Windows, macOS, and Linux.

#### Key Features

- Disassembly and decompilation capabilities
- Support for multiple architectures and file formats
- Scriptable through Python and Java
- Collaborative features for team-based reverse engineering
- Advanced data flow analysis

#### Installation Details

Ghidra is installed as a 64-bit application only and requires a 64-bit system to run.

```mermaid
flowchart LR
    subgraph "Ghidra Integration"
        Installation["Installation Component: decompilers\\ghidra"] --> Directory["Destination: {app}\\decompilers\\ghidra"]
        Directory --> StartMenu["Start Menu Shortcut"]
        Directory --> ContextMenu["Context Menu Integration"]
        Directory --> Documentation["Documentation Access"]
    end
```

Sources: [src/installer/decompilers/ghidra.iss:4-14]()

#### Launching Ghidra

Ghidra can be launched in several ways:

1. Through the Start Menu shortcut
2. Via the retoolkit context menu (right-click on a file and select Ghidra)
3. Directly running the `ghidraRun.bat` file in the installation directory

When launched through the context menu, Ghidra will automatically open the selected file for analysis.

### Cutter

Cutter is a free and open-source reverse engineering platform powered by Rizin. It provides a modern interface for analyzing binaries with features focusing on ease of use and visual representation of data.

#### Key Features

- User-friendly graphical interface
- Built-in disassembler and decompiler
- Graph visualization
- Integrated debugger
- Python and native plugin support
- Cross-platform compatibility

#### Installation Details

Cutter is installed as a 64-bit application only and requires a 64-bit system to run.

```mermaid
flowchart LR
    subgraph "Cutter Integration"
        Installation["Installation Component: decompilers\\cutter"] --> Directory["Destination: {app}\\decompilers\\cutter"]
        Directory --> StartMenu["Start Menu Shortcut"]
        Directory --> ContextMenu["Context Menu Integration"]
    end
```

Sources: [src/installer/decompilers/cutter.iss:4-12]()

#### Launching Cutter

Cutter can be launched in several ways:

1. Through the Start Menu shortcut
2. Via the retoolkit context menu (right-click on a file and select Cutter)
3. Directly running the `cutter.exe` file in the installation directory

## Usage Workflow

Below is a typical workflow for using decompilers in retoolkit:

```mermaid
sequenceDiagram
    participant User
    participant Explorer as "File Explorer"
    participant Menu as "Context Menu"
    participant Decompiler as "Decompiler Tool"
    
    User->>Explorer: Right-click on binary file
    Explorer->>Menu: Display context menu
    User->>Menu: Select "retoolkit"
    Menu->>User: Show tool categories
    User->>Menu: Select "Decompilers"
    Menu->>User: Show available decompilers
    User->>Menu: Select specific decompiler (Ghidra or Cutter)
    Menu->>Decompiler: Launch with file as argument
    Decompiler->>User: Display decompiled code/analysis
```

## Decompiler Selection Guide

The following table provides guidance on which decompiler to use for different scenarios:

| Decompiler | Best For                                           | Strengths                                               | Limitations                                 |
|------------|----------------------------------------------------|----------------------------------------------------------|---------------------------------------------|
| Ghidra     | Complex reverse engineering tasks, large binaries  | Advanced analysis features, scripting, collaboration     | Steeper learning curve, more resource-heavy |
| Cutter     | Quick analysis, visual representations             | User-friendly interface, faster startup, visualization   | Less extensive analysis capabilities        |

## Integration with Other Tools

Decompilers in retoolkit work seamlessly with other included tools. For example:

1. Files can be moved from debuggers like x64dbg to decompilers for static analysis
2. Results from PE analysis tools can help guide decompilation efforts
3. Decompiled code can be exported and further analyzed with utilities like Notepad++

```mermaid
graph TD
    subgraph "Decompiler Workflow Integration"
        PE["PE Analysis Tools"] -->|"Binary Information"| Decompilers
        Debuggers -->|"Runtime Data"| Decompilers
        Decompilers -->|"Decompiled Code"| Utilities["Utilities (e.g., Notepad++)"]
        Decompilers -->|"Further Analysis"| DotNetTools[".NET Tools"]
        Decompilers -->|"Further Analysis"| JavaTools["Java Tools"]
    end
```

Sources: [src/installer/decompilers/ghidra.iss](), [src/installer/decompilers/cutter.iss]()

## Selecting the Right Decompiler

When deciding which decompiler to use for your reverse engineering task:

- For complex, large-scale projects with deep analysis requirements, **Ghidra** offers comprehensive capabilities
- For quick analysis with visual representation, **Cutter** provides a more streamlined experience
- For specific file types, consider specialized tools (e.g., dnSpyEx for .NET files)

Both decompilers support common executable formats but may have different levels of support for specific architectures or file formats.

---

# Page: .NET Analysis Tools

# .NET Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/installer/autoit/exe2aut.iss](src/installer/autoit/exe2aut.iss)
- [src/installer/delphi/idr.iss](src/installer/delphi/idr.iss)
- [src/installer/dotnet/de4dot.iss](src/installer/dotnet/de4dot.iss)
- [src/installer/dotnet/dnspyex.iss](src/installer/dotnet/dnspyex.iss)
- [src/installer/dotnet/ilspy.iss](src/installer/dotnet/ilspy.iss)

</details>



This document provides technical documentation for the .NET Analysis Tools included in retoolkit. These tools enable reverse engineers to analyze, decompile, debug, and deobfuscate .NET applications. For information about Java analysis tools, see [Java Analysis Tools](#2.4).

## Included Tools

Retoolkit includes three specialized tools for .NET analysis:

| Tool | Version | Primary Purpose |
|------|---------|-----------------|
| dnSpyEx | v6.4.1 | .NET assembly debugger and editor |
| de4dot | v3.1.41592.3405 | .NET deobfuscator and unpacker |
| ILSpy | v8.1.1 | .NET assembly browser and decompiler |

Sources: [src/installer/dotnet/dnspyex.iss:1](src/installer/dotnet/dnspyex.iss:1), [src/installer/dotnet/de4dot.iss:1](src/installer/dotnet/de4dot.iss:1), [src/installer/dotnet/ilspy.iss:1](src/installer/dotnet/ilspy.iss:1)

## Installation Structure

The .NET Analysis Tools are installed in specific directories within the retoolkit installation path:

```mermaid
graph TD
    appDir["app_directory"] --> dotnetDir["dotnet/"]
    dotnetDir --> dnspyexDir["dnSpyEx/"]
    dotnetDir --> de4dotDir["de4dot/"]
    dotnetDir --> ilspyDir["ilspy/"]
    
    dnspyexDir --> win32Dir["dnSpy-net-win32/"]
    dnspyexDir --> win64Dir["dnSpy-net-win64/"]
    
    win32Dir --> dnspyExe32["dnSpy.exe (x86)"]
    win64Dir --> dnspyExe64["dnSpy.exe (x64)"]
    
    de4dotDir --> de4dotExe["de4dot_gui.exe"]
    ilspyDir --> ilspyExe["ILSpy.exe"]
```

Sources: [src/installer/dotnet/dnspyex.iss:8-9](src/installer/dotnet/dnspyex.iss:8-9), [src/installer/dotnet/de4dot.iss:8](src/installer/dotnet/de4dot.iss:8), [src/installer/dotnet/ilspy.iss:8](src/installer/dotnet/ilspy.iss:8)

## Tool Access Methods

The .NET Analysis Tools can be accessed through both the Start Menu and the context menu:

### Start Menu Integration

* dnSpyEx (x86): `retoolkit > dnSpyEx (x86)`
* dnSpyEx (x64): `retoolkit > dnSpyEx (x64)`
* de4dot GUI: `retoolkit > de4dot GUI`
* ILSpy: `retoolkit > ILSpy`

### Context Menu Integration

When right-clicking on a file, the tools are accessible through:

* `Dotnet > dnSpyEx (x86)`
* `Dotnet > dnSpyEx (x64)`
* `Dotnet > de4dot GUI`
* `Dotnet > ILSpy`

```mermaid
graph TD
    subgraph "Menu System Integration"
        rightClick["Right-click on .NET file"] --> contextMenu["Context Menu"]
        contextMenu --> dotnetSubmenu["Dotnet submenu"]
        
        dotnetSubmenu --> dnspyEx86["dnSpyEx (x86)"]
        dotnetSubmenu --> dnspyEx64["dnSpyEx (x64)"]
        dotnetSubmenu --> de4dotGUI["de4dot GUI"]
        dotnetSubmenu --> ilspyOption["ILSpy"]
        
        dnspyEx86 --> dnspyExe32["dnSpy.exe (x86)"]
        dnspyEx64 --> dnspyExe64["dnSpy.exe (x64)"]
        de4dotGUI --> de4dotExe["de4dot_gui.exe"]
        ilspyOption --> ilspyExe["ILSpy.exe"]
    end
```

Sources: [src/installer/dotnet/dnspyex.iss:12-15](src/installer/dotnet/dnspyex.iss:12-15), [src/installer/dotnet/de4dot.iss:11-12](src/installer/dotnet/de4dot.iss:11-12), [src/installer/dotnet/ilspy.iss:11-12](src/installer/dotnet/ilspy.iss:11-12)

## Tool Features and Capabilities

### Feature Comparison

| Feature | dnSpyEx | de4dot | ILSpy |
|---------|:-------:|:------:|:-----:|
| Decompilation (C#) | ✓ | ✗ | ✓ |
| Debugging | ✓ | ✗ | ✗ |
| Assembly Editing | ✓ | ✗ | ✗ |
| Deobfuscation | ✗ | ✓ | ✗ |
| IL Viewing/Editing | ✓ | ✗ | ✓ |
| Assembly Browsing | ✓ | ✗ | ✓ |
| Resource Viewing | ✓ | ✗ | ✓ |
| Search Functionality | ✓ | ✗ | ✓ |
| Export Source Code | ✓ | ✗ | ✓ |

Sources: [src/installer/dotnet/dnspyex.iss](src/installer/dotnet/dnspyex.iss), [src/installer/dotnet/de4dot.iss](src/installer/dotnet/de4dot.iss), [src/installer/dotnet/ilspy.iss](src/installer/dotnet/ilspy.iss)

### Analysis Workflow

```mermaid
graph TD
    dotnetApp[".NET Application"] --> analysis["Analysis Decision"]
    
    analysis --> isObfuscated{"Is Obfuscated?"}
    
    isObfuscated -->|"Yes"| de4dotProcess["de4dot_gui.exe"]
    isObfuscated -->|"No"| directAnalysis["Direct Analysis"]
    
    de4dotProcess --> deobfuscated[".NET Application (Deobfuscated)"]
    deobfuscated --> directAnalysis
    
    directAnalysis --> analysisTool{"Select Tool"}
    
    analysisTool -->|"Debug/Edit"| dnspyex["dnSpy.exe"]
    analysisTool -->|"Quick Browse"| ilspy["ILSpy.exe"]
    
    subgraph "dnSpyEx Capabilities"
        dnspyex --> debug["Debug Application"]
        dnspyex --> decompileDnspy["Decompile to C#"]
        dnspyex --> editAssembly["Edit Assembly"]
        dnspyex --> viewILDnspy["View/Edit IL"]
    end
    
    subgraph "ILSpy Capabilities"
        ilspy --> browseAssembly["Browse Assembly"]
        ilspy --> decompileIlspy["Decompile to C#"]
        ilspy --> searchAssembly["Search Assembly"]
        ilspy --> viewILIlspy["View IL"]
    end
    
    subgraph "de4dot Capabilities"
        de4dotProcess --> detectObfuscator["Detect Obfuscator"]
        de4dotProcess --> removeObfuscation["Remove Obfuscation"]
        de4dotProcess --> restoreMetadata["Restore Metadata"]
    end
```

Sources: [src/installer/dotnet/dnspyex.iss](src/installer/dotnet/dnspyex.iss), [src/installer/dotnet/de4dot.iss](src/installer/dotnet/de4dot.iss), [src/installer/dotnet/ilspy.iss](src/installer/dotnet/ilspy.iss)

## Common Workflows

### Analyzing Obfuscated .NET Applications

1. Deobfuscate with de4dot:
   - Right-click on the .NET executable
   - Select `Dotnet > de4dot GUI`
   - Process the file to remove obfuscation

2. Analyze with dnSpyEx:
   - Right-click on the deobfuscated executable
   - Select `Dotnet > dnSpyEx (x64)` (or x86)
   - Debug, edit, or decompile as needed

### Debugging .NET Applications

1. Open the application in dnSpyEx:
   - Right-click on the .NET executable
   - Select `Dotnet > dnSpyEx (x64)` (or x86)
   - Set breakpoints in the decompiled code
   - Use the Debug menu to start debugging

### Quick Assembly Analysis

1. Open the application in ILSpy:
   - Right-click on the .NET executable
   - Select `Dotnet > ILSpy`
   - Browse the assembly structure or search for specific functions
   - Decompile code sections as needed

Sources: [src/installer/dotnet/dnspyex.iss](src/installer/dotnet/dnspyex.iss), [src/installer/dotnet/de4dot.iss](src/installer/dotnet/de4dot.iss), [src/installer/dotnet/ilspy.iss](src/installer/dotnet/ilspy.iss)

---

# Page: Java Analysis Tools

# Java Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/installer/java/jadx.iss](src/installer/java/jadx.iss)
- [src/installer/java/jdgui.iss](src/installer/java/jdgui.iss)
- [src/installer/java/recaf.iss](src/installer/java/recaf.iss)

</details>



This document provides a technical overview of the Java analysis tools included in retoolkit. These specialized utilities enable reverse engineers to analyze, decompile, and inspect Java bytecode, class files, and Android APK packages.

For information about .NET application analysis, see [.NET Analysis Tools](#2.3).

## Included Tools Overview

retoolkit includes three specialized Java analysis tools:

| Tool | Version | Primary Purpose |
|------|---------|---------|
| JADX | 1.4.7 | Dex to Java decompiler, primarily for Android APK analysis |
| JD-GUI | 1.6.6 | Java decompiler for viewing source code from class files |
| Recaf | 2.21.13 | Modern Java bytecode editor with advanced modification capabilities |

Sources: [src/installer/java/jadx.iss:1-2](), [src/installer/java/jdgui.iss:1-2](), [src/installer/java/recaf.iss:1-2]()

## System Architecture

The diagram below shows how Java tools are organized in the retoolkit installer and their relationship to the rest of the system:

```mermaid
graph TD
    subgraph "Installer Structure"
        Components["Component Selection"] --> JavaTools["java\jadx, java\jdgui, java\recaf"]
        JavaTools --> JADX["JADX v1.4.7"]
        JavaTools --> JDGUI["JD-GUI v1.6.6"]
        JavaTools --> Recaf["Recaf v2.21.13"]
    end
    
    subgraph "File System Structure"
        AppDir["{app} Root Directory"] --> JavaDir["java/"]
        JavaDir --> JADXDir["jadx/"]
        JavaDir --> JDGUIDir["jd-gui/"]
        JavaDir --> RecafDir["recaf/"]
    end
    
    subgraph "Context Menu Integration"
        SendTo["sendto+/sendto/"] --> JavaMenu["Java/"]
        JavaMenu --> JADXShortcut["JADX"]
        JavaMenu --> JDGUIShortcut["JD-GUI"]
        JavaMenu --> RecafShortcut["Recaf"]
    end
    
    JADXShortcut -.-> JADXDir
    JDGUIShortcut -.-> JDGUIDir
    RecafShortcut -.-> RecafDir
```

Sources: [src/installer/java/jadx.iss:4-12](), [src/installer/java/jdgui.iss:4-12](), [src/installer/java/recaf.iss:4-12]()

## Analysis Workflow

This diagram illustrates the typical workflow when using Java Analysis Tools in retoolkit:

```mermaid
flowchart LR
    Start["Java Binary File"] --> FileType{"File Type?"}
    
    FileType -->|"APK/DEX"| JADX["jadx-gui.bat"]
    FileType -->|"JAR/CLASS"| Tool{"Select Tool"}
    
    Tool -->|"Basic Decompilation"| JDGUI["jd-gui.exe"]
    Tool -->|"Advanced Analysis"| Recaf["recaf-2.21.13-J8-jar-with-dependencies.jar"]
    
    JADX --> DecompiledCode["Decompiled Java Source"]
    JDGUI --> DecompiledCode
    Recaf --> BytecodeAnalysis["Bytecode Analysis"]
    Recaf --> CodeModification["Code Modification"]
    
    DecompiledCode --> Analysis["Static Analysis"]
    BytecodeAnalysis --> Analysis
    CodeModification --> Testing["Testing Modified Application"]
```

Sources: [src/installer/java/jadx.iss](), [src/installer/java/jdgui.iss](), [src/installer/java/recaf.iss]()

## JADX (Dex to Java Decompiler)

JADX is a command-line and GUI tool for producing Java source code from Android DEX and APK files. It's a critical tool for Android application reverse engineering.

### Key Features

- Decompiles Android DEX and APK files to Java source
- GUI interface for navigation through decompiled code
- Resource decoding for Android applications
- Export capabilities to gradle project format
- Search functionality across the codebase

### Technical Implementation

JADX is implemented in retoolkit as follows:

- Component name: `java\jadx`
- Installation directory: `{app}\java\jadx`
- Executable path: `{app}\java\jadx\bin\jadx-gui.bat`
- Context menu integration: `{app}\sendto+\sendto\Java\JADX`
- This component is only installed in 64-bit mode

Sources: [src/installer/java/jadx.iss:4-12]()

## JD-GUI (Java Decompiler)

JD-GUI provides a graphical interface for viewing Java source code of `.class` files. It's useful for quickly inspecting compiled Java applications.

### Key Features

- Displays Java source from CLASS files
- Supports JAR archive browsing
- Search functionality
- Source saving capability

### Technical Implementation

JD-GUI is implemented in retoolkit as follows:

- Component name: `java\jdgui`
- Installation directory: `{app}\java\jd-gui`
- Executable path: `{app}\java\jd-gui\jd-gui.exe`
- Context menu integration: `{app}\sendto+\sendto\Java\JD-GUI`

Sources: [src/installer/java/jdgui.iss:4-12]()

## Recaf (Java Bytecode Editor)

Recaf is an advanced Java bytecode editor that provides more capabilities than just decompilation. It allows for direct modification of Java bytecode.

### Key Features

- Multiple decompiler backends
- Bytecode viewing and editing
- Assembly and compilation support
- Advanced search capabilities
- Support for Java 8 through 17

### Technical Implementation

Recaf is implemented in retoolkit as follows:

- Component name: `java\recaf`
- Installation directory: `{app}\java\recaf`
- Executable path: `{app}\recaf\recaf-2.21.13-J8-jar-with-dependencies.jar`
- Icon file: `{app}\java\recaf\recaf.ico`
- Context menu integration: `{app}\sendto+\sendto\Java\Recaf`

Sources: [src/installer/java/recaf.iss:4-12]()

## Directory Structure

The Java analysis tools are organized in a logical directory structure within the retoolkit installation:

```mermaid
graph TD
    AppDir["retoolkit-root"] --> JavaDir["java/"]
    
    JavaDir --> JADXDir["jadx/"]
    JavaDir --> JDGUIDir["jd-gui/"]
    JavaDir --> RecafDir["recaf/"]
    
    JADXDir --> JADXBin["bin/"]
    JADXBin --> JADXExe["jadx-gui.bat"]
    
    JDGUIDir --> JDGUIExe["jd-gui.exe"]
    
    RecafDir --> RecafJar["recaf-2.21.13-J8-jar-with-dependencies.jar"]
    RecafDir --> RecafIcon["recaf.ico"]
```

Sources: [src/installer/java/jadx.iss:7-8](), [src/installer/java/jdgui.iss:7-8](), [src/installer/java/recaf.iss:7-8]()

## Context Menu Integration

All Java Analysis Tools are integrated into the Windows Explorer context menu through retoolkit's `sendto+` mechanism:

```mermaid
sequenceDiagram
    actor User
    participant Explorer as "Windows Explorer"
    participant ContextMenu as "Context Menu"
    participant SendTo as "sendto+"
    participant JavaTool as "Selected Java Tool"
    
    User->>Explorer: Right-click on .jar, .class, or .apk file
    Explorer->>ContextMenu: Display context menu
    User->>ContextMenu: Select "retoolkit"
    ContextMenu->>SendTo: Launch sendto+ utility
    SendTo->>User: Display tool categories
    User->>SendTo: Select "Java" category
    SendTo->>User: Display Java tools
    User->>SendTo: Select specific Java tool
    SendTo->>JavaTool: Launch tool with file as argument
    JavaTool->>User: Open file in selected tool
```

Sources: [src/installer/java/jadx.iss:10-12](), [src/installer/java/jdgui.iss:10-12](), [src/installer/java/recaf.iss:10-12]()

## Common Use Cases

### Android APK Analysis
```
1. Right-click on an APK file
2. Select "retoolkit > Java > JADX"
3. Browse decompiled Java code in the JADX GUI
```

### Java Class and JAR Inspection
```
1. Right-click on a JAR or CLASS file
2. Select "retoolkit > Java > JD-GUI" (for basic viewing)
   or "retoolkit > Java > Recaf" (for advanced analysis)
3. Examine the decompiled code
```

### Bytecode Modification with Recaf
```
1. Open JAR file in Recaf
2. Navigate to target class
3. Switch to bytecode view
4. Make necessary modifications
5. Save modified JAR file
```

Sources: [src/installer/java/jadx.iss](), [src/installer/java/jdgui.iss](), [src/installer/java/recaf.iss]()

## Tool Launch Methods

Each Java Analysis Tool can be launched in multiple ways:

| Tool | Start Menu | Context Menu | Direct Execution |
|------|------------|--------------|------------------|
| JADX | Start > retoolkit > JADX | Right-click > retoolkit > Java > JADX | Run `{app}\java\jadx\bin\jadx-gui.bat` |
| JD-GUI | Start > retoolkit > JD-GUI | Right-click > retoolkit > Java > JD-GUI | Run `{app}\java\jd-gui\jd-gui.exe` |
| Recaf | Start > retoolkit > Recaf | Right-click > retoolkit > Java > Recaf | Run `{app}\java\recaf\recaf-2.21.13-J8-jar-with-dependencies.jar` |

Sources: [src/installer/java/jadx.iss:10-11](), [src/installer/java/jdgui.iss:10-11](), [src/installer/java/recaf.iss:10-11]()

---

# Page: Hex Editors

# Hex Editors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/installer/autoit/myauttoexe.iss](src/installer/autoit/myauttoexe.iss)
- [src/installer/hexeditors/fhex.iss](src/installer/hexeditors/fhex.iss)
- [src/installer/hexeditors/imhex.iss](src/installer/hexeditors/imhex.iss)

</details>



## Purpose and Scope

This document provides technical details about the hex editor tools included in retoolkit. These specialized utilities allow users to view and edit binary files at the byte level, which is essential for reverse engineering tasks such as analyzing file formats, exploring memory structures, and modifying compiled code. Hex editors serve as a foundational tool for any reverse engineer, providing direct access to the raw data of files.

## Included Hex Editors

Retoolkit includes multiple hex editors with varying capabilities and interfaces to accommodate different analysis needs.

```mermaid
graph TD
    subgraph "Hex Editors in retoolkit"
        ImHex["ImHex (v1.31.0)"]
        Fhex["Fhex (v3.0.4)"]
        ReHex["ReHex"]
    end

    ImHex --> ImHexFeatures["Features:
    - Pattern language
    - Data inspector
    - 64-bit only"]
    
    Fhex --> FhexFeatures["Features:
    - Lightweight
    - Fast file loading
    - 32/64-bit compatible"]
    
    ReHex --> ReHexFeatures["Features:
    - Large file support
    - Cross-platform"]
```

Sources: [src/installer/hexeditors/imhex.iss:1-2](), [src/installer/hexeditors/fhex.iss:1-2]()

## Installation Details

The hex editors are installed as part of the component selection process during retoolkit installation. Users can choose which hex editors they want to include.

### Installation Options

Each hex editor is installed as a separate component, allowing users to select only the ones they need:

- ImHex: 64-bit only component
- Fhex: Available for both 32-bit and 64-bit systems
- ReHex: Included in the full installation

### Directory Structure

After installation, hex editors are organized in the following directory structure:

```mermaid
graph TD
    HexEditorsDir["hexeditors/"] --> ImHexDir["imhex/"]
    HexEditorsDir --> FhexDir["fhex/"]
    HexEditorsDir --> ReHexDir["rehex/"]
    
    ImHexDir --> ImHexExe["imhex.exe"]
    FhexDir --> FhexExe["fhex.exe"]
    ReHexDir --> ReHexExe["rehex.exe"]
```

Sources: [src/installer/hexeditors/imhex.iss:8](), [src/installer/hexeditors/fhex.iss:8]()

## Access Methods

Retoolkit provides multiple ways to access the hex editors:

1. **Start Menu Shortcuts**: Each hex editor has a dedicated shortcut in the retoolkit program group
2. **Context Menu Integration**: Right-click on a file to send it to any of the hex editors
3. **SendTo+ Menu**: Access hex editors through the categorized SendTo+ menu

The following diagram illustrates the context menu integration workflow:

```mermaid
sequenceDiagram
    actor User
    participant FileExplorer as "File Explorer"
    participant ContextMenu as "Context Menu"
    participant SendTo as "SendTo+ Menu"
    participant HexEditor as "Hex Editor"
    
    User->>FileExplorer: Right-click on file
    FileExplorer->>ContextMenu: Display context menu
    User->>ContextMenu: Select "retoolkit"
    ContextMenu->>SendTo: Launch SendTo+ utility
    SendTo->>User: Show tool categories
    User->>SendTo: Select "Hex Editors"
    SendTo->>User: Show available hex editors
    User->>SendTo: Select specific hex editor
    SendTo->>HexEditor: Launch with file as argument
    HexEditor->>User: Open file for binary analysis
```

Sources: [src/installer/hexeditors/imhex.iss:10-12](), [src/installer/hexeditors/fhex.iss:10-12]()

## Detailed Tool Information

### ImHex

ImHex is a powerful, modern hex editor designed specifically for reverse engineers and security researchers.

**Key Specifications:**
- Version: 1.31.0
- GitHub: https://github.com/WerWolv/ImHex
- Availability: 64-bit installations only
- Executable: `hexeditors\imhex\imhex.exe`

**Notable Features:**
- Pattern language for describing and parsing binary structures
- Comprehensive data inspector for various data types
- Visual data representations and analyzers
- Built-in disassembler capabilities
- Extensible plugin system

Sources: [src/installer/hexeditors/imhex.iss:1-12]()

### Fhex

Fhex is a lightweight and fast hex editor with essential functionality.

**Key Specifications:**
- Version: 3.0.4
- GitHub: https://github.com/echo-devim/fhex/
- Availability: Both 32-bit and 64-bit installations
- Executable: `hexeditors\fhex\fhex.exe`

**Notable Features:**
- Efficient handling of large files
- Streamlined interface
- Search and replace functionality
- Basic data type inspection

Sources: [src/installer/hexeditors/fhex.iss:1-12]()

### ReHex

ReHex is included as an alternative hex editor option in retoolkit's full installation.

**Notable Features:**
- Cross-platform compatibility
- Support for very large files
- Customizable data views
- Bookmark and annotation support

## Feature Comparison

The following table compares the key features of the hex editors included in retoolkit:

| Feature | ImHex | Fhex | ReHex |
|---------|-------|------|-------|
| 64-bit Support | Yes | Yes | Yes |
| 32-bit Support | No | Yes | Yes |
| Pattern Language | Yes | No | Limited |
| Data Inspector | Advanced | Basic | Intermediate |
| Visualization Tools | Extensive | Minimal | Moderate |
| Plugin System | Yes | No | No |
| Large File Handling | Good | Excellent | Excellent |
| Resource Usage | High | Low | Medium |

## Integration with Context Menu

Retoolkit integrates hex editors into the Windows shell through the SendTo+ utility. This integration is configured during installation and creates the necessary shortcuts in the SendTo+ directory structure.

```mermaid
graph TD
    SendToDir["sendto+/sendto/"] --> Categories["Categories"]
    Categories --> HexEditorsDir["Hex Editors/"]
    
    HexEditorsDir --> ImHexShortcut["ImHex - imhex.exe"]
    HexEditorsDir --> FhexShortcut["Fhex - fhex.exe"]
    HexEditorsDir --> ReHexShortcut["ReHex - rehex.exe"]
```

Sources: [src/installer/hexeditors/imhex.iss:12](), [src/installer/hexeditors/fhex.iss:12]()

## Common Use Cases

Hex editors in retoolkit are particularly useful for:

1. **Binary File Analysis**: Examining file formats and structures at the byte level
2. **Memory Dump Inspection**: Analyzing memory dumps to identify patterns or structures
3. **File Modification**: Making precise changes to binary files
4. **Firmware Analysis**: Examining firmware files for embedded systems
5. **Malware Analysis**: Identifying suspicious patterns or hidden data in malicious files
6. **File Format Research**: Understanding undocumented file formats through direct inspection

## Additional Notes

- ImHex is 64-bit only, making it unavailable for 32-bit installations of retoolkit
- Fhex is available for both 32-bit and 64-bit installations
- Each hex editor has unique strengths, so it's recommended to familiarize yourself with all of them for different reverse engineering scenarios

For information about other binary analysis tools in retoolkit, see [PE Analysis Tools](#2.6) which complement the functionality provided by hex editors.

---

# Page: PE Analysis Tools

# PE Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/installer/go/redress.iss](src/installer/go/redress.iss)
- [src/installer/pe/pev.iss](src/installer/pe/pev.iss)
- [src/installer/pe/reshack.iss](src/installer/pe/reshack.iss)
- [src/installer/pe/winapisearch.iss](src/installer/pe/winapisearch.iss)

</details>



This page documents the PE (Portable Executable) analysis tools included in retoolkit. These tools enable reverse engineers to analyze, examine, and modify Windows executable files (EXE, DLL, etc.) by inspecting their headers, resources, imports, exports, and other PE-specific structures. For general file analysis using hex editors, see [Hex Editors](#2.5).

## Overview

PE analysis tools provide specialized functionality for working with the Windows Portable Executable format, which is used for executables, DLLs, and other executable content on Windows systems. retoolkit includes several utilities specifically designed for PE analysis tasks.

```mermaid
graph TD
    subgraph "PE Analysis Tools Overview"
        PE["PE File"] --- RT["retoolkit PE Tools"]
        RT --- RH["Resource Hacker<br>View/edit resources"]
        RT --- PEV["pev<br>PE file analysis toolkit"]
        RT --- WAS["WinAPI Search<br>Find Windows API functions"]
        RT --- RD["redress<br>Go binary analysis"]
    end
```

Sources: [src/installer/pe/reshack.iss](), [src/installer/pe/pev.iss](), [src/installer/pe/winapisearch.iss](), [src/installer/go/redress.iss]()

## Included Tools

### Resource Hacker

Resource Hacker is a utility for viewing, modifying, adding, deleting, and extracting resources in Windows executables and resource files (*.res). It can be used to modify application icons, dialog boxes, string tables, and other resources.

**Version**: 5.2.3  
**Location**: `{app}\pe\reshack\ResourceHacker.exe`  
**Access Methods**:
- Start menu shortcut: `Resource Hacker`
- Context menu: Right-click on PE file → retoolkit → PE → Resource Hacker

Sources: [src/installer/pe/reshack.iss:1-12]()

### pev

pev is a multiplatform toolkit to work with PE (Portable Executable) binaries. It provides command-line tools to analyze file structure, headers, sections, imports, exports, and other PE components.

**Version**: 0.82  
**Location**: `{app}\pe\pev\run.bat`  
**Access Methods**:
- Start menu shortcut: `pev`
- Context menu: Right-click on PE file → retoolkit → PE → pev

Sources: [src/installer/pe/pev.iss:1-12]()

### WinAPI Search

WinAPI Search is a tool for identifying and analyzing Windows API functions within binary files. It helps reverse engineers identify which Windows APIs are used by an executable, which can provide insights into the program's functionality.

**Version**: 1.0.5.0  
**Location**: 
- 32-bit: `{app}\pe\winapisearch\WinApiSearch32.exe`
- 64-bit: `{app}\pe\winapisearch\WinApiSearch64.exe`

**Access Methods**:
- Start menu shortcuts: `WinAPI Search x32` and `WinAPI Search x64`
- Context menu: Right-click on PE file → retoolkit → PE → WinAPI Search x32/x64

Sources: [src/installer/pe/winapisearch.iss:1-14]()

### redress

redress is a tool for analyzing Go binaries. It extracts information from Go executables including package details, functions, types, and more, which is particularly useful for reverse engineering Go applications.

**Version**: 1.1.1  
**Location**: `{app}\bin\redress.exe`  
**Availability**: 64-bit installations only

Sources: [src/installer/go/redress.iss:1-8]()

## PE Analysis Workflow

Below is a typical workflow for analyzing PE files using the tools included in retoolkit:

```mermaid
flowchart TD
    subgraph "PE Analysis Process"
        Start["Begin PE Analysis"] --> Basic["Basic PE Information<br>(pev)"]
        Basic --> Resources["Resource Examination<br>(Resource Hacker)"]
        Basic --> APIs["API Function Analysis<br>(WinAPI Search)"]
        Basic --> GoBinary{"Is it a Go Binary?"}
        GoBinary -->|"Yes"| GoAnalysis["Go-specific Analysis<br>(redress)"]
        GoBinary -->|"No"| OtherAnalysis["Further Analysis with<br>Debuggers/Decompilers"]
    end
```

Sources: [src/installer/pe/pev.iss](), [src/installer/pe/reshack.iss](), [src/installer/pe/winapisearch.iss](), [src/installer/go/redress.iss]()

## Integration with retoolkit

The PE analysis tools in retoolkit are organized in dedicated directories and integrated into the context menu system, allowing for seamless analysis workflows when examining suspicious or unknown executables.

```mermaid
graph TD
    subgraph "retoolkit PE Tools Integration"
        User["User"] -->|"Right-click PE file"| CM["Context Menu"]
        CM -->|"Select tool"| PE["PE Analysis Tools"]
        PE --> RH["Resource Hacker<br>({app}/pe/reshack)"]
        PE --> PEV["pev<br>({app}/pe/pev)"]
        PE --> WAS["WinAPI Search<br>({app}/pe/winapisearch)"]
        PE --> RD["redress<br>({app}/bin)"]
        
        RH -->|"View/Edit"| Resources["Resources<br>(Icons, Dialogs, Strings)"]
        PEV -->|"Examine"| PEStructure["PE Structure<br>(Headers, Sections, etc.)"]
        WAS -->|"Identify"| WinAPIs["Windows API Calls"]
        RD -->|"Analyze"| GoBinaries["Go Binary Components"]
    end
```

Sources: [src/installer/pe/reshack.iss:10-12](), [src/installer/pe/pev.iss:10-12](), [src/installer/pe/winapisearch.iss:10-14](), [src/installer/go/redress.iss:7-8]()

## Tool Comparison

Each PE analysis tool in retoolkit serves a distinct purpose in the reverse engineering workflow:

| Tool | Primary Function | Use Case | UI Type | File Types |
|------|-----------------|----------|---------|------------|
| Resource Hacker | Resource viewing and editing | Examining and modifying application resources | GUI | PE files, resource files |
| pev | Comprehensive PE analysis | Detailed examination of PE structure | Command-line | PE files |
| WinAPI Search | Windows API identification | Finding which Windows APIs are used | GUI | PE files |
| redress | Go binary analysis | Extracting information from Go executables | Command-line | Go binaries |

Sources: [src/installer/pe/reshack.iss](), [src/installer/pe/pev.iss](), [src/installer/pe/winapisearch.iss](), [src/installer/go/redress.iss]()

## Conclusion

The PE analysis tools included in retoolkit provide comprehensive capabilities for examining Windows executable files. These tools complement other components in the toolkit such as debuggers and hex editors, allowing for in-depth reverse engineering of Windows software. For more complex analysis scenarios, these tools can be used in conjunction with decompilers and debuggers described in [Debugging Tools](#2.1) and [Decompilers](#2.2).

---

# Page: Process Inspection Tools

# Process Inspection Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/installer/processinspection/filegrab.iss](src/installer/processinspection/filegrab.iss)
- [src/installer/unpacking/xvolkolak.iss](src/installer/unpacking/xvolkolak.iss)

</details>



## Purpose and Scope

This document describes the process inspection tools included in retoolkit that are designed to analyze, monitor, and extract information from running processes on Windows systems. These tools facilitate memory analysis, process file extraction, and other runtime inspection tasks critical for reverse engineering and malware analysis. For information about unpacking tools, which are related but have a different focus, see [Unpacking Tools](#3.2).

## Included Tools

retoolkit includes specialized process inspection tools that can be accessed either through desktop icons or via the right-click context menu integration.

```mermaid
graph TD
    subgraph "Process Inspection Tools"
        FileGrab["FileGrab - Process File Extraction Tool"]
        XVolkolak["XVolkolak - Process Memory Analysis Tool"]
    end

    User(("User")) --> DesktopIcon["Desktop Icon"]
    User --> ContextMenu["Context Menu"]
    
    DesktopIcon --> FileGrab
    ContextMenu --> FileGrab
    
    DesktopIcon --> XVolkolak
    ContextMenu --> XVolkolak
    
    FileGrab --> Extract["Extract Files from Running Processes"]
    XVolkolak --> Memory["Memory and PE Analysis"]
```

Sources: [src/installer/processinspection/filegrab.iss:1-12](), [src/installer/unpacking/xvolkolak.iss:1-12]()

## FileGrab

FileGrab is a specialized tool for extracting files from running processes on Windows systems. This utility allows analysts to recover files that are loaded in memory but may not be easily accessible on disk, such as encrypted or packed files that have been decrypted or unpacked during execution.

### Key Features

- Process enumeration and selection
- Extraction of files loaded in memory
- Simple and straightforward interface
- Integration with other retoolkit components

### Installation and Access

FileGrab is installed as part of the "Process Inspection" component category in retoolkit. It can be accessed through:

- Start Menu shortcuts
- The "Process Inspection" section of the retoolkit context menu

```mermaid
graph TD
    subgraph "FileGrab Integration"
        Installation["Installation"] --> Component["processinspection\\filegrab Component"]
        Component --> Files["Files in {app}\\filegrab"]
        Component --> Shortcuts["Shortcuts Creation"]
        
        Shortcuts --> StartMenu["Start Menu: {group}\\{#MyAppName}\\FileGrab"]
        Shortcuts --> ContextMenu["Context Menu: {app}\\sendto+\\sendto\\Process Inspection\\FileGrab"]
        
        StartMenu --> Execution["Execution: FileGrab.exe"]
        ContextMenu --> Execution
        
        Execution --> WorkingDir["Working Directory: {app}\\filegrab"]
    end
```

Sources: [src/installer/processinspection/filegrab.iss:4-12]()

## XVolkolak

XVolkolak is a powerful process memory analysis tool included in retoolkit. While categorized under the "unpacking" section in the file structure, it serves as a valuable process inspection tool due to its memory analysis capabilities.

### Key Features

- Process memory scanning and analysis
- Identification of packed or obfuscated code segments
- Memory dumping functionality
- PE (Portable Executable) file analysis

### Installation and Access

XVolkolak is installed as part of the "Unpacking" component category in retoolkit. It can be accessed through:

- Start Menu shortcuts
- The "Unpacking" section of the retoolkit context menu

```mermaid
graph TD
    subgraph "XVolkolak Integration"
        Installation["Installation"] --> Component["unpacking\\xvolkolak Component"]
        Component --> Files["Files in {app}\\xvolkolak"]
        Component --> Shortcuts["Shortcuts Creation"]
        
        Shortcuts --> StartMenu["Start Menu: {group}\\{#MyAppName}\\XVolkolak"]
        Shortcuts --> ContextMenu["Context Menu: {app}\\sendto+\\sendto\\Unpacking\\XVolkolak"]
        
        StartMenu --> Execution["Execution: xvlk.exe"]
        ContextMenu --> Execution
        
        Execution --> WorkingDir["Working Directory: {app}\\xvolkolak"]
    end
```

Sources: [src/installer/unpacking/xvolkolak.iss:4-12]()

## Common Use Cases and Workflows

Process inspection tools in retoolkit address several important reverse engineering scenarios:

| Use Case | Tool | Description |
|----------|------|-------------|
| Extracting loaded DLLs | FileGrab | Extract libraries loaded by a process that may not be easily accessible on disk |
| Analyzing malware in memory | XVolkolak | Inspect decrypted/unpacked malware code in memory |
| Recovering encrypted resources | FileGrab | Extract resources that are only decrypted in memory |
| Examining process memory | XVolkolak | Analyze memory regions for patterns or indicators of compromise |

## Integration with retoolkit Environment

Process inspection tools are integrated into the overall retoolkit environment, providing complementary functionality to other tool categories.

```mermaid
flowchart TD
    subgraph "Typical Process Analysis Workflow"
        Start(["Start Analysis"]) --> RunSample["Run Sample in Controlled Environment"]
        RunSample --> Inspect["Inspect Running Process"]
        
        Inspect --> Memory["Memory Analysis with XVolkolak"]
        Inspect --> Extract["Extract Files with FileGrab"]
        
        Memory --> Indicators["Identify Interesting Memory Regions"]
        Extract --> Files["Obtain In-Memory Files"]
        
        Indicators --> StaticAnalysis["Static Analysis"]
        Files --> StaticAnalysis
        
        StaticAnalysis --> Debuggers["Use Debuggers from retoolkit"]
        StaticAnalysis --> Decompilers["Use Decompilers from retoolkit"]
        StaticAnalysis --> PETools["Use PE Tools from retoolkit"]
    end
```

## Technical Details

### FileGrab

FileGrab (version 0.4) is a lightweight utility developed by the mentebinaria team that focuses specifically on extracting files from running processes. It installs to the `{app}\filegrab` directory.

| Property | Value |
|----------|-------|
| Version | 0.4 |
| Main Executable | FileGrab.exe |
| Source Repository | https://github.com/mentebinaria/filegrab |
| Installation Directory | {app}\filegrab |
| Component Name | processinspection\filegrab |

Sources: [src/installer/processinspection/filegrab.iss:1-12]()

### XVolkolak

XVolkolak (version 0.22) is a comprehensive memory analysis tool that can detect and analyze packed executables in memory. It installs to the `{app}\xvolkolak` directory.

| Property | Value |
|----------|-------|
| Version | 0.22 |
| Main Executable | xvlk.exe |
| Project Website | https://horsicq.github.io/#xvolkolak |
| Installation Directory | {app}\xvolkolak |
| Component Name | unpacking\xvolkolak |

Sources: [src/installer/unpacking/xvolkolak.iss:1-12]()

## Usage Instructions

### Using FileGrab

1. Launch FileGrab from the Start Menu or right-click context menu
2. The tool will display a list of running processes
3. Select the target process from which you want to extract files
4. FileGrab will analyze the process and display loadable files
5. Select files to extract and specify the output location

### Using XVolkolak

1. Launch XVolkolak (xvlk.exe) from the Start Menu or context menu
2. Select a running process to analyze or load a PE file
3. Analyze memory regions and detect potential packed sections
4. Use the memory dumping features to extract interesting regions
5. Further analyze the dumped memory with other retoolkit components

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/installer/hexeditors/rehex.iss](src/installer/hexeditors/rehex.iss)
- [src/installer/programming/winpython.iss](src/installer/programming/winpython.iss)
- [src/installer/unpacking/novmp.iss](src/installer/unpacking/novmp.iss)
- [src/installer/unpacking/qunpack.iss](src/installer/unpacking/qunpack.iss)
- [src/installer/utilities/7zip.iss](src/installer/utilities/7zip.iss)
- [src/installer/utilities/cyberchef.iss](src/installer/utilities/cyberchef.iss)
- [src/installer/utilities/errorlookup.iss](src/installer/utilities/errorlookup.iss)
- [src/installer/utilities/jdk.iss](src/installer/utilities/jdk.iss)
- [src/installer/utilities/npp.iss](src/installer/utilities/npp.iss)
- [src/installer/utilities/winapiexec.iss](src/installer/utilities/winapiexec.iss)

</details>



## Introduction

This page documents the general-purpose utility tools included in retoolkit. These utilities provide supporting functionality for reverse engineering tasks, such as text editing, file compression/extraction, data analysis, and error code lookup. While not specifically focused on reverse engineering, these tools complement the specialized tools in the toolkit and enhance the overall workflow.

For information about specialized tools for specific reverse engineering tasks, see the respective pages for [Debugging Tools](#2.1), [Decompilers](#2.2), or [PE Analysis Tools](#2.6).

Sources: [src/installer/utilities/7zip.iss](), [src/installer/utilities/npp.iss](), [src/installer/utilities/cyberchef.iss](), [src/installer/utilities/errorlookup.iss](), [src/installer/utilities/winapiexec.iss]()

## Included Utilities

The retoolkit includes the following general utility tools:

1. **Notepad++** - Enhanced text editor
2. **7-Zip** - File archiving and extraction
3. **CyberChef** - Data analysis and conversion tool
4. **Error Lookup** - Windows error code reference
5. **WinApiExec** - Windows API execution tool
6. **JDK** - Java Development Kit (supporting component)

### Utility Components Organization

```mermaid
graph TD
    subgraph "retoolkit"
        utilities["Utilities Category"]
        
        utilities --> npp["Notepad++\n(Text Editor)"]
        utilities --> sevenzip["7-Zip\n(File Compression)"]
        utilities --> cyberchef["CyberChef\n(Data Analysis)"]
        utilities --> errorlookup["Error Lookup\n(Error Code Reference)"]
        utilities --> winapiexec["WinApiExec\n(API Testing)"]
        utilities --> jdk["JDK\n(Java Support)"]
    end
```

Sources: [src/installer/utilities/7zip.iss](), [src/installer/utilities/npp.iss](), [src/installer/utilities/cyberchef.iss](), [src/installer/utilities/errorlookup.iss](), [src/installer/utilities/winapiexec.iss](), [src/installer/utilities/jdk.iss]()

## Installation Structure

The utilities are installed into dedicated subdirectories within the retoolkit installation directory. Each utility has its own component in the installer, allowing users to select which utilities they want to install.

```mermaid
graph TD
    app["{app} Root Directory"] --> util["utilities/"]
    
    util --> npp_dir["npp/\n(Notepad++)"]
    util --> sevenzip_dir["7zip/\n(7-Zip)"]
    app --> cyberchef_dir["cyberchef/\n(CyberChef)"]
    app --> errorlookup_dir["errorlookup/\n(Error Lookup)"]
    util --> winapiexec_dir["winapiexec/\n(WinApiExec)"]
    app --> jdk_dir["jdk/\n(Java Development Kit)"]
    
    classDef directory stroke:#333,stroke-width:1px;
    class app,util,npp_dir,sevenzip_dir,cyberchef_dir,errorlookup_dir,winapiexec_dir,jdk_dir directory;
```

Sources: [src/installer/utilities/7zip.iss:11](), [src/installer/utilities/npp.iss:8](), [src/installer/utilities/cyberchef.iss:8](), [src/installer/utilities/errorlookup.iss:8-9](), [src/installer/utilities/winapiexec.iss:8](), [src/installer/utilities/jdk.iss:8]()

## Detailed Utility Components

### Notepad++

Notepad++ is an advanced text editor with features particularly useful for code analysis, including syntax highlighting, code folding, and multi-document interface.

**Version**: 8.5.8  
**Integration**: Installed with full installer component selection and accessible via the SendTo+ context menu.

Sources: [src/installer/utilities/npp.iss:1-2](), [src/installer/utilities/npp.iss:15]()

### 7-Zip

7-Zip is a file archiving utility with support for multiple archive formats (ZIP, RAR, 7z, etc.) and high compression ratio. This tool is valuable for extracting packed malware samples or archived files for analysis.

**Version**: 23.01  
**Integration**: Installs as a standard 7-Zip installation, including shell extensions for right-click archive handling, accessible via the SendTo+ context menu.

Sources: [src/installer/utilities/7zip.iss:1-2](), [src/installer/utilities/7zip.iss:18]()

### CyberChef

CyberChef is a web-based application for data analysis, encoding, decoding, encryption, and other data operations. It provides a graphical interface for chaining multiple operations together, which is useful for analyzing obfuscated data in malware.

**Version**: 10.5.2  
**Integration**: Accessible through the start menu and the SendTo+ context menu.

Sources: [src/installer/utilities/cyberchef.iss:1-2](), [src/installer/utilities/cyberchef.iss:11-12]()

### Error Lookup

Error Lookup provides quick reference for Windows system error codes, which is useful when analyzing application crashes or error messages during dynamic analysis.

**Version**: 2.4.2  
**Integration**: Available in both 32-bit and 64-bit versions depending on the installation architecture, accessible via the start menu and the SendTo+ context menu.

Sources: [src/installer/utilities/errorlookup.iss:1-2](), [src/installer/utilities/errorlookup.iss:12-13]()

### WinApiExec

WinApiExec is a tool for executing Windows API functions directly, which is useful for testing and understanding API behavior during malware analysis.

**Version**: 1.2  
**Integration**: Documentation accessible via the SendTo+ context menu under the Documentation category.

Sources: [src/installer/utilities/winapiexec.iss:1-2](), [src/installer/utilities/winapiexec.iss:11-12]()

### Java Development Kit (JDK)

The Java Development Kit is included primarily as a supporting component for other tools like Ghidra that require Java runtime support.

**Version**: 21  
**Integration**: Installed as a dependency for Java-based tools.

Sources: [src/installer/utilities/jdk.iss:1-2](), [src/installer/utilities/jdk.iss:8]()

## Integration with SendTo+ Context Menu

The utility tools are integrated into the Windows shell via the SendTo+ context menu system, allowing users to quickly access these tools by right-clicking on files. The utilities are grouped in the "Utilities" category of the context menu.

```mermaid
graph TD
    rightclick["Right-Click on File"] --> sendto["SendTo+ Menu"]
    sendto --> utilities["Utilities Category"]
    
    utilities --> npp_menu["Notepad++"]
    utilities --> sevenzip_menu["7-Zip"]
    utilities --> cyberchef_menu["CyberChef"]
    utilities --> errorlookup_menu["Error Lookup"]
    
    documentation["Documentation Category"] --> winapiexec_menu["winapiexec"]
    
    sendto --> documentation
    
    npp_menu --> npp_exe["notepad++.exe"]
    sevenzip_menu --> sevenzip_exe["7zFM.exe"]
    cyberchef_menu --> cyberchef_html["CyberChef_v10.5.2.html"]
    errorlookup_menu --> errorlookup_exe["ErrorLookup.exe"]
    winapiexec_menu --> winapiexec_txt["readme.txt"]
```

Sources: [src/installer/utilities/npp.iss:15](), [src/installer/utilities/7zip.iss:18](), [src/installer/utilities/cyberchef.iss:12](), [src/installer/utilities/errorlookup.iss:13](), [src/installer/utilities/winapiexec.iss:12]()

## Installation Process

The utilities are installed through the Inno Setup installer as components that can be individually selected. The installer handles both 32-bit and 64-bit variants where applicable, and some utilities (like 7-Zip and Notepad++) are installed by running their own installers with silent parameters.

```mermaid
flowchart TD
    setup["retoolkit Installer"] --> component_selection["Component Selection"]
    component_selection --> utility_components["Utilities Components"]
    
    utility_components --> npp_install["Install Notepad++"]
    utility_components --> sevenzip_install["Install 7-Zip"]
    utility_components --> cyberchef_install["Install CyberChef"]
    utility_components --> errorlookup_install["Install Error Lookup"]
    utility_components --> winapiexec_install["Install WinApiExec"]
    utility_components --> jdk_install["Install JDK"]
    
    npp_install --> arch_check_npp{"Is 64-bit?"}
    arch_check_npp -->|"Yes"| npp_x64["Run npp.8.5.8.Installer.x64.exe"]
    arch_check_npp -->|"No"| npp_x86["Run npp.8.5.8.Installer.exe"]
    
    sevenzip_install --> arch_check_7z{"Is 64-bit?"}
    arch_check_7z -->|"Yes"| sevenzip_x64["Run 7z2301-x64.exe"]
    arch_check_7z -->|"No"| sevenzip_x86["Run 7z2301.exe"]
    
    errorlookup_install --> arch_check_el{"Is 64-bit?"}
    arch_check_el -->|"Yes"| el_x64["Copy 64-bit files"]
    arch_check_el -->|"No"| el_x86["Copy 32-bit files"]
    
    jdk_install --> arch_check_jdk{"Is 64-bit?"}
    arch_check_jdk -->|"Yes"| jdk_x64["Run jdk-21_windows-x64_bin.exe"]
    arch_check_jdk -->|"No"| skip_jdk["Skip JDK installation"]
```

Sources: [src/installer/utilities/npp.iss:11-12](), [src/installer/utilities/7zip.iss:14-15](), [src/installer/utilities/errorlookup.iss:8-9](), [src/installer/utilities/jdk.iss:10-11]()

## Usage Scenarios

The utilities in retoolkit support various reverse engineering tasks:

1. **Text Editing (Notepad++)**:
   - Viewing and editing extracted scripts
   - Analyzing configuration files
   - Taking notes during analysis

2. **File Extraction (7-Zip)**:
   - Unpacking compressed malware samples
   - Extracting embedded files from archives
   - Creating archives of findings

3. **Data Analysis (CyberChef)**:
   - Decoding obfuscated strings
   - Converting between data formats
   - Analyzing encoded network traffic

4. **Error Code Reference (Error Lookup)**:
   - Looking up Windows error codes encountered during dynamic analysis
   - Understanding system errors in crash reports

5. **API Testing (WinApiExec)**:
   - Testing specific Windows API functionality
   - Understanding API behavior for malware analysis

These utilities complement the specialized reverse engineering tools in the toolkit by providing general-purpose functionality that supports the overall analysis workflow.

Sources: [src/installer/utilities/npp.iss](), [src/installer/utilities/7zip.iss](), [src/installer/utilities/cyberchef.iss](), [src/installer/utilities/errorlookup.iss](), [src/installer/utilities/winapiexec.iss]()

---

# Page: PDF and Document Analysis Tools

# PDF and Document Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/installer/cobaltstrike/cobaltstrikescan.iss](src/installer/cobaltstrike/cobaltstrikescan.iss)
- [src/installer/pdf/pdf-parser.iss](src/installer/pdf/pdf-parser.iss)
- [src/installer/pdf/pdfid.iss](src/installer/pdf/pdfid.iss)

</details>



This section documents the specialized tools included in retoolkit for analyzing PDF documents and identifying potentially malicious content within them. For general file analysis capabilities, see the [Hex Editors](#2.5) section.

## Overview

PDF files are common vectors for malware distribution and can contain obfuscated code, exploits, or other malicious elements. The tools in this category help security researchers and reverse engineers examine PDF internal structures and identify suspicious components.

retoolkit integrates Python-based utilities from security researcher Didier Stevens that are specifically designed for PDF security analysis.

## Included Tools

### PDF Analysis Tool Architecture

```mermaid
graph TD
    subgraph "retoolkit PDF Analysis Tools"
        PDFFile["PDF File"] --> RetoolkitMenu["retoolkit Context Menu"]
        RetoolkitMenu --> PDFTools["PDF Analysis Options"]
        
        PDFTools --> pdfid["pdfid"]
        PDFTools --> pdfparser["pdf-parser"]
        
        pdfid --> WinPython["WinPython Environment"]
        pdfparser --> WinPython
    end
    
    subgraph "Installation Locations"
        pdfid_loc["{app}/programming/winpython/scripts/pdfid/"]
        parser_loc["{app}/programming/winpython/scripts/pdf-parser.py"]
    end
    
    pdfid --- pdfid_loc
    pdfparser --- parser_loc
```

Sources: [src/installer/pdf/pdfid.iss:1-8](), [src/installer/pdf/pdf-parser.iss:1-8]()

### pdf-parser

**Version:** 0.7.8  
**Source:** Didier Stevens' PDF Tools  
**Installation Path:** `{app}\programming\winpython\scripts\pdf-parser.py`

pdf-parser is a tool for parsing and analyzing PDF document structures at a low level. It enables detailed examination of the internal components of PDF files and extraction of potentially malicious content.

**Key Capabilities:**
- Parse and display the PDF document object structure
- Extract and decode object streams
- Identify and analyze embedded JavaScript
- Reveal hidden or obfuscated content
- Reference objects by ID, type, or content

Sources: [src/installer/pdf/pdf-parser.iss:1-8]()

### pdfid

**Version:** 0.2.8  
**Source:** Didier Stevens' PDF Tools  
**Installation Path:** `{app}\programming\winpython\scripts\pdfid`

pdfid performs keyword scanning of PDF documents to identify potentially suspicious elements and features that are commonly associated with malicious PDFs. It serves as a rapid triage tool to determine if further analysis is warranted.

**Key Capabilities:**
- Detect potentially malicious PDF features:
  - JavaScript (`/JS`, `/JavaScript`)
  - Auto-opening actions (`/OpenAction`, `/AA`)
  - Embedded files (`/EmbeddedFile`, `/EmbeddedFiles`)
  - Form elements (`/AcroForm`, `/XFA`)
  - Encryption (`/Encrypt`)
- Count instances of key elements
- Support for plugins to extend functionality

Sources: [src/installer/pdf/pdfid.iss:1-8]()

## PDF Analysis Workflow

The following diagram illustrates a typical workflow when analyzing suspicious PDF documents with the included tools:

```mermaid
sequenceDiagram
    participant PDF as "Suspicious PDF"
    participant CLI as "Command Line"
    participant pdfid as "pdfid.py"
    participant parser as "pdf-parser.py"
    participant Python as "WinPython"
    
    CLI->>pdfid: "pdfid.py suspicious.pdf"
    pdfid->>Python: "Import required modules"
    Python->>PDF: "Open and scan file"
    PDF->>Python: "Return document data"
    Python->>pdfid: "Process pdf structure"
    pdfid->>CLI: "Output feature counts and warnings"
    
    Note over CLI,PDF: "If suspicious elements detected"
    
    CLI->>parser: "pdf-parser.py -s JavaScript suspicious.pdf"
    parser->>Python: "Execute search function"
    Python->>PDF: "Parse document structure"
    PDF->>Python: "Return matching objects"
    Python->>parser: "Process objects"
    parser->>CLI: "Display JavaScript objects"
    
    CLI->>parser: "pdf-parser.py -o 12 -f suspicious.pdf"
    parser->>Python: "Request object extraction"
    Python->>PDF: "Extract object #12"
    PDF->>Python: "Return object data"
    Python->>parser: "Decode content"
    parser->>CLI: "Output decoded content"
```

Sources: [src/installer/pdf/pdf-parser.iss:1-8](), [src/installer/pdf/pdfid.iss:1-8]()

## Usage Examples

### Initial Triage with pdfid

```
# Basic scan of a PDF file
pdfid.py suspicious.pdf

# Using a plugin to enhance detection
pdfid.py -p plugin_name.py suspicious.pdf

# Scan a directory of PDF files
pdfid.py -n pdf_directory
```

### Detailed Analysis with pdf-parser

```
# Display general information about the PDF
pdf-parser.py suspicious.pdf

# List all objects in the document
pdf-parser.py -a suspicious.pdf

# Extract a specific object
pdf-parser.py -o 12 suspicious.pdf

# Find objects containing JavaScript
pdf-parser.py -s JavaScript suspicious.pdf

# Extract and decode a stream
pdf-parser.py -o 15 -f suspicious.pdf

# Analyze document structure
pdf-parser.py -O suspicious.pdf
```

## Common Analysis Scenarios

| Scenario | Tools & Approach | What to Look For |
|----------|------------------|------------------|
| **Malicious JavaScript Detection** | 1. Use pdfid to identify JavaScript presence<br>2. Use pdf-parser to extract JavaScript content | • Obfuscated code<br>• String encoding/decoding functions<br>• Suspicious API calls (e.g., `eval`) |
| **Hidden Payload Extraction** | 1. Identify embedded files with pdfid<br>2. Extract content with pdf-parser | • Embedded executables<br>• Encoded shellcode<br>• Suspicious file formats |
| **Exploit Identification** | 1. Look for vulnerable feature usage<br>2. Extract and examine potential exploit code | • Heap spray techniques<br>• Buffer overflow attempts<br>• Use of known vulnerable functions |

Sources: [src/installer/pdf/pdf-parser.iss:1-8](), [src/installer/pdf/pdfid.iss:1-8]()

## Integration with retoolkit

These PDF analysis tools are integrated within the retoolkit WinPython environment, allowing them to be:

1. Accessible from the retoolkit context menu when right-clicking on PDF files
2. Available from the command line within the retoolkit environment
3. Usable in combination with other retoolkit components for comprehensive analysis

When suspicious elements are found in PDFs, users can leverage other retoolkit components for further analysis, such as hex editors for examining extracted content or network analysis tools for investigating URLs embedded in malicious PDFs.

Sources: [src/installer/pdf/pdf-parser.iss:1-8](), [src/installer/pdf/pdfid.iss:1-8]()

---

# Page: Programming and Development Tools

# Programming and Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/installer/android/dex2jar.iss](src/installer/android/dex2jar.iss)
- [src/installer/programming/fasm.iss](src/installer/programming/fasm.iss)

</details>



This document provides detailed information about programming and development tools included in retoolkit. These tools aid reverse engineers in tasks requiring code creation, assembly language writing, and handling specific programming-related artifacts. For tools related to analyzing Android applications, see [Java Analysis Tools](#2.4).

## Overview

The Programming and Development Tools category in retoolkit includes specialized utilities for developers and reverse engineers who need to write or modify code during their analysis workflow. These tools complement the debugging, decompilation, and analysis tools found in other categories.

```mermaid
graph TD
    subgraph "Programming Tools in retoolkit"
        programmingGroup["Programming Tools Category"]
        programmingGroup --> fasm["FASM (Flat Assembler)"]
        programmingGroup -.-> androidTools["Android Developer Tools"]
        
        fasm --> asmEdit["Assembly Editing"]
        fasm --> asmCompilation["Assembly Compilation"]
        
        androidTools --> dex2jar["dex2jar"]
        dex2jar --> classConversion["DEX to JAR Conversion"]
    end
```

Sources: [src/installer/programming/fasm.iss:1-21](), [src/installer/android/dex2jar.iss:1-8]()

## Tool Details

### FASM (Flat Assembler)

FASM is a fast, efficient assembly language compiler that supports multiple output formats. In retoolkit, FASM is included as version 1.73.31.

**Key Features:**
- Assembly language editing and compilation
- Support for x86 and x64 architectures
- Integration with retoolkit's context menu system
- Lightweight IDE (fasmw.exe) for assembly code development

**Usage in Reverse Engineering:**
- Creating custom assembly code for patching binaries
- Writing shellcode for exploitation or analysis
- Testing assembly language constructs observed in reverse-engineered code
- Compiling small assembly programs to understand architecture-specific behavior

```mermaid
flowchart LR
    subgraph "FASM Integration"
        start["User"] --> methods["Access Methods"]
        methods --> startMenu["Start Menu\n{group}\{#MyAppName}\fasm"]
        methods --> sendTo["SendTo+ Menu\nsendto\Programming\fasm"]
        
        startMenu --> fasmw["fasmw.exe\n{app}\programming\fasm\fasmw.exe"]
        sendTo --> fasmw
        
        fasmw --> editing["Assembly Editing"]
        fasmw --> compilation["Assembly Compilation"]
        compilation --> output["Executable Output"]
    end
```

Sources: [src/installer/programming/fasm.iss:1-21]()

### Android Development Tools

While primarily categorized under Android tools, dex2jar is relevant for programming and development tasks, especially when working with Android applications.

**dex2jar (v2.4)**
- Converts Android DEX files to Java JAR files
- Enables further analysis using Java decompilers (like JD-GUI or Recaf)
- Installed in the `android\dex2jar` directory 

```mermaid
graph TD
    subgraph "dex2jar Workflow"
        apk["Android APK File"] --> extract["Extract DEX File"]
        extract --> dex["classes.dex"]
        dex --> dex2jar["dex2jar Tool"]
        dex2jar --> jar["JAR File"]
        jar --> javaDecompiler["Java Decompiler\n(See Java Analysis Tools)"]
        javaDecompiler --> javaCode["Java Source Code"]
    end
```

Sources: [src/installer/android/dex2jar.iss:1-8]()

## Installation and Configuration

Programming tools are organized in a dedicated directory structure within the retoolkit installation.

```mermaid
graph TD
    rootDir["retoolkit Root Directory"] --> progDir["programming/"]
    rootDir --> androidDir["android/"]
    
    progDir --> fasmDir["fasm/"]
    fasmDir --> fasmw["fasmw.exe"]
    fasmDir --> fasmDocs["Documentation"]
    
    androidDir --> dex2jarDir["dex2jar/"]
    dex2jarDir --> d2jBat["d2j-dex2jar.bat"]
    dex2jarDir --> otherTools["Other dex2jar tools"]
```

Sources: [src/installer/programming/fasm.iss:7-8](), [src/installer/android/dex2jar.iss:7-8]()

## Integration with retoolkit

The programming tools are integrated into retoolkit's interface in several ways:

1. **Component Selection**: During installation, users can choose to install programming tools like FASM through the component selection interface.

2. **Start Menu**: FASM has a dedicated shortcut in the start menu under the retoolkit folder.

3. **SendTo+ Integration**: FASM is integrated into the SendTo+ menu system, making it accessible via the "Programming" submenu.

4. **File Association**: While the registry entries are commented out in the current version, FASM was previously configured to open .asm files through the context menu.

```mermaid
graph TD
    subgraph "Programming Tools Access Methods"
        user["User"] --> startMenu["Start Menu"]
        user --> sendToMenu["SendTo+ Menu"]
        
        startMenu --> fasmStart["FASM\n{group}\{#MyAppName}\fasm"]
        sendToMenu --> progCategory["Programming Category"]
        progCategory --> fasmSendTo["FASM\n{app}\sendto+\sendto\Programming\fasm"]
        
        fasmStart --> fasmExe["fasmw.exe"]
        fasmSendTo --> fasmExe
    end
```

Sources: [src/installer/programming/fasm.iss:10-21]()

## Table of Available Programming Tools

| Tool | Version | Purpose | Location | Access Methods |
|------|---------|---------|----------|----------------|
| FASM (Flat Assembler) | 1.73.31 | Assembly editing and compilation | `programming\fasm\` | Start Menu, SendTo+ |
| dex2jar | 2.4 | DEX to JAR conversion | `android\dex2jar\` | Command-line tools |

Sources: [src/installer/programming/fasm.iss:1-2](), [src/installer/android/dex2jar.iss:1-2]()

## Usage Examples

### Using FASM for Assembly Development

1. Access FASM through the Start Menu or SendTo+ menu
2. Write or load an assembly file in FASM's editor
3. Press F9 to compile the code
4. Debug or use the resulting binary in your reverse engineering workflow

### Using dex2jar for Android APK Analysis

1. Extract the DEX file from an APK
2. Use the dex2jar command-line tools to convert it to a JAR file
3. Analyze the JAR file using Java analysis tools

## Related Pages

- For analyzing Java applications, including those converted with dex2jar, see [Java Analysis Tools](#2.4)
- For debugging code, see [Debugging Tools](#2.1)
- For analyzing compiled executables, see [PE Analysis Tools](#2.6)

---

# Page: Technical Details

# Technical Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/retoolkit.ico](assets/retoolkit.ico)
- [src/installer/retoolkit.iss](src/installer/retoolkit.iss)
- [src/installer/signature/yara.iss](src/installer/signature/yara.iss)

</details>



This page provides technical information about how retoolkit functions at a system level. This includes details about the installer architecture, component management, Windows integration mechanisms, and file structure. For information about specific tools included in retoolkit, see [Tool Categories](#2).

## Installer Architecture

retoolkit utilizes Inno Setup as its installer framework. The installation system is defined by a main script with modular component definitions that enable customized installation options.

**Inno Setup Structure**

```mermaid
flowchart TD
    MainScript["retoolkit.iss
    Main Installer Script"] --> Defines["Application Definitions
    (Name, Version, Publisher)"]
    MainScript --> SetupConfig["Setup Configuration
    (Default paths, privileges)"]
    MainScript --> Components["Component Definitions
    (Tool categories)"]
    MainScript --> FileIncludes["Include Files
    (Tool-specific .iss files)"]
    MainScript --> FileOps["File Operations
    (Copy files)"]
    MainScript --> Icons["Icon/Shortcut Creation"]
    MainScript --> Registry["Registry Entries
    (Context menu)"]
    MainScript --> Code["Pascal Script
    (Custom functions)"]
    
    FileIncludes --> ToolScripts["Individual Tool Scripts
    (One per tool)"]
```

The installer is composed of a primary script that includes numerous smaller scripts for each tool, allowing for a modular design that's easily maintainable.

Sources: [src/installer/retoolkit.iss:1-27]()

## Component System

The component system allows users to select which tools they want to install. Each tool or category is defined as a component that can be individually selected during installation.

**Component Organization**

```mermaid
flowchart TD
    Components["Component Definitions"] --> Categories["Tool Categories"]
    
    Categories --> Android["Android Tools"]
    Categories --> Debuggers["Debuggers"]
    Categories --> Decompilers["Decompilers"]
    Categories --> DotNet["Dotnet Tools"]
    Categories --> HexEditors["Hex Editors"]
    Categories --> PE["PE Tools"]
    Categories --> ProcessInspection["Process Inspection"]
    Categories --> Utilities["Utilities"]
    
    Android --> Dex2Jar["dex2jar.iss"]
    Debuggers --> X64dbg["x64dbg.iss"]
    Debuggers --> HyperDbg["hyperdbg.iss"]
    DotNet --> DnSpyEx["dnspyex.iss"]
    DotNet --> De4dot["de4dot.iss"]
    DotNet --> ILSpy["ilspy.iss"]
```

Each component has its own `.iss` file that defines which files to install and any specific configuration needed. The modular approach makes it easy to add, remove, or update tools without modifying the core installer code.

Sources: [src/installer/retoolkit.iss:28-177]()

## Component Categories

The following table shows the main component categories included in retoolkit:

| Component Category | Description | Example Tools |
|-------------------|-------------|---------------|
| android | Tools for Android app analysis | dex2jar |
| autoit | AutoIt decompilers | exe2aut, myauttoexe |
| calculators | Binary/hex calculators | xopcodecalc |
| cobaltstrike | Cobalt Strike analysis | 1768, cobaltstrikescan |
| debuggers | Software debuggers | x64dbg, hyperdbg |
| decompilers | Binary decompilers | cutter, ghidra |
| delphi | Delphi application tools | idr |
| dotnet | .NET framework tools | dnspyex, de4dot, ilspy |
| elf | ELF file format tools | elfparserng, xelfviewer |
| go | Go binary analysis | gftrace, goresym, redress |
| hexeditors | Hex/binary editors | fhex, hxd, imhex, rehex |
| java | Java application tools | jadx, jdgui, recaf |
| ole | OLE/Compound file tools | lessmsi, officemalscanner |
| network | Network traffic tools | fakenet, echomirage, nmap |
| pdf | PDF file analysis | pdf-parser, pdfid |
| pe | PE file format tools | pev, reshack, die |
| processinspection | Process analysis tools | apimonitor, pesieve |
| programming | Development tools | devcpp, fasm, winpython |
| signature | Signature tools | yara |
| utilities | General utilities | 7zip, cyberchef, npp |

Sources: [src/installer/retoolkit.iss:28-177]()

## Windows Integration

retoolkit integrates with Windows in several ways to provide a seamless user experience.

### Context Menu Integration

A key feature is the right-click context menu integration that allows users to quickly access tools for analyzing files:

```mermaid
sequenceDiagram
    actor User
    participant Explorer as "Windows Explorer"
    participant Registry as "Windows Registry"
    participant SendToPlus as "SendTo+ Utility"
    participant Tool as "Selected Tool"
    
    User->>Explorer: Right-click on file
    Explorer->>Registry: Query context menu entries
    Registry-->>Explorer: Return "retoolkit" menu item
    Explorer-->>User: Display context menu with retoolkit
    User->>Explorer: Select "retoolkit"
    Explorer->>SendToPlus: Launch SendTo+ with file path
    SendToPlus-->>User: Display tool categories
    User->>SendToPlus: Select tool category
    SendToPlus-->>User: Display specific tools
    User->>SendToPlus: Select tool
    SendToPlus->>Tool: Launch tool with file as argument
```

The context menu integration is implemented by adding registry entries under `HKCR\*\shell\retoolkit` which points to the SendTo+ utility:

Sources: [src/installer/retoolkit.iss:197-202]()

### Desktop Shortcuts

The installer creates desktop shortcuts for easy access:

```mermaid
flowchart TD
    Installation["Installation Process"] --> Shortcuts["Create Shortcuts"]
    
    Shortcuts --> DesktopIcon["Desktop Icon 
    (retoolkit)"]
    Shortcuts --> OptionalCMD["Optional cmd.exe
    Desktop Shortcut"]
    
    DesktopIcon --> SendToPlus["Launch SendTo+
    Utility"]
    SendToPlus --> ToolMenu["Tool Selection
    Menu"]
```

Sources: [src/installer/retoolkit.iss:189-195]()

## Environment Variable Management

retoolkit adds tool directories to the PATH environment variable to make them accessible from the command line. This is handled by custom Pascal functions in the installer:

```mermaid
flowchart TD
    Install["Installation"] --> EnvVars["Environment Variable
    Management"]
    
    EnvVars --> AddPath["EnvAddPath Function"]
    EnvVars --> RemovePath["EnvRemovePath Function"]
    
    AddPath --> MainBin["Add main bin/ directory"]
    AddPath --> ToolDirs["Add tool-specific directories"]
    
    ToolDirs --> CheckComponents["Check which components
    are selected"]
    
    CheckComponents --> PathRegistry["Update PATH in
    HKEY_CURRENT_USER\\Environment"]
    
    Uninstall["Uninstallation"] --> CleanupVars["Environment Variable
    Cleanup"]
    CleanupVars --> RemovePath
    RemovePath --> RevertRegistry["Remove paths from
    registry"]
```

The `EnvAddPath` function is called during installation to add necessary directories to PATH, and `EnvRemovePath` is called during uninstallation to clean up.

Sources: [src/installer/retoolkit.iss:218-296]()

## SendTo+ Integration

retoolkit uses SendTo+, a third-party utility, to implement its context menu functionality. This provides a hierarchical menu system for selecting tools:

```mermaid
flowchart TD
    SendToPlus["SendTo+ Utility 
    (sendto+_x64.exe)"] --> FileArg["Receives File Path
    as Argument"]
    
    FileArg --> CategoryMenu["Shows Tool Category
    Menu"]
    
    CategoryMenu --> Debuggers["Debuggers"]
    CategoryMenu --> Decompilers["Decompilers"]
    CategoryMenu --> HexEditors["Hex Editors"]
    CategoryMenu --> OtherCategories["Other Categories..."]
    
    Debuggers --> DebuggerTools["x64dbg, HyperDbg, etc."]
    Decompilers --> DecompilerTools["Ghidra, Cutter, etc."]
    
    DebuggerTools --> LaunchTool["Launch Selected Tool
    with File Path"]
```

The SendTo+ files are installed in the `{app}\sendto+\` directory, with the appropriate version (x86 or x64) selected based on the system architecture.

Sources: [src/installer/retoolkit.iss:181-186]()

## Directory Structure

After installation, retoolkit organizes tools in a structured directory hierarchy:

```mermaid
flowchart TD
    RootDir["Installation Directory"] --> Directories
    
    subgraph "Directories"
        bin["bin/ (Common binaries)"]
        android["android/ (Android tools)"]
        autoit["autoit/ (AutoIt tools)"]
        debuggers["debuggers/ (Debugging tools)"]
        decompilers["decompilers/ (Decompilation tools)"]
        dotnet["dotnet/ (.NET tools)"]
        hexeditors["hexeditors/ (Hex editors)"]
        java["java/ (Java tools)"]
        network["network/ (Network tools)"]
        ole["ole/ (OLE/Compound file tools)"]
        pe["pe/ (PE analysis tools)"]
        pdf["pdf/ (PDF analysis tools)"]
        processinspection["processinspection/ (Process tools)"]
        programming["programming/ (Development tools)"]
        sendto["sendto+/ (SendTo+ utility)"]
        utilities["utilities/ (General utilities)"]
    end
    
    sendto --> SendToMenu["sendto/ (Tool shortcuts)"]
    SendToMenu --> Categories["Category folders"]
```

This structured organization makes it easy to locate specific tools and understand their purpose based on their location.

Sources: [src/installer/retoolkit.iss:28-177]()

## Installation Tasks

The installer provides several optional tasks that users can select:

| Task | Description |
|------|-------------|
| addtopath | Add programs to PATH environment variable |
| cmddesktop | Create a cmd.exe shortcut on desktop |
| msstorepython | Delete Microsoft Store Python redirectors |
| wub | Disable Windows Update for cleaner network captures |

These tasks allow customization of the installation to suit specific user needs.

Sources: [src/installer/retoolkit.iss:211-215]()

## Code Implementation

The installer includes custom Pascal script code to handle environment variables and other operations. The key functions are:

- `EnvAddPath`: Adds a directory to the PATH environment variable
- `EnvRemovePath`: Removes a directory from the PATH environment variable
- `CurStepChanged`: Event handler that adds directories to PATH after installation
- `CurUninstallStepChanged`: Event handler that removes directories from PATH during uninstallation

Sources: [src/installer/retoolkit.iss:218-296]()

## Tool Specific Configuration

Each tool has its own `.iss` file that defines:

1. What files to install
2. Where to install them
3. Any special configuration needed

For example, the YARA tool configuration:

Sources: [src/installer/signature/yara.iss:1-8]()

This modular approach makes it easy to add new tools or update existing ones without modifying the main installer script.

---

# Page: Installer Architecture

# Installer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/retoolkit.ico](assets/retoolkit.ico)
- [src/installer/retoolkit.iss](src/installer/retoolkit.iss)
- [src/installer/signature/yara.iss](src/installer/signature/yara.iss)

</details>



## Purpose and Scope

This document describes the architecture of the retoolkit installer, which is built using Inno Setup. It covers the modular component structure, file organization, installation process, and integration mechanisms used to deploy the retoolkit reverse engineering environment on Windows systems. For information about how retoolkit integrates with Windows after installation, see [Windows Integration](#3.2).

## Inno Setup Foundation

retoolkit uses Inno Setup, a professional free installer builder for Windows applications. The primary installer script is defined in `retoolkit.iss`, which serves as the main configuration file that coordinates the installation process.

```mermaid
graph TD
    script["retoolkit.iss"] -->|"defines"| setup["Setup Configuration"]
    script -->|"includes"| components["Component Definitions"]
    script -->|"defines"| tasks["Installation Tasks"]
    script -->|"contains"| code["Pascal Scripting Code"]
    
    setup -->|"configures"| installer["Installer Behavior"]
    components -->|"organizes"| tools["Tools by Category"]
    tasks -->|"offers"| options["User Options"]
    code -->|"manages"| env["Environment Variables"]
```

Sources: [src/installer/retoolkit.iss:1-27](), [src/installer/retoolkit.iss:217-296]()

## Modular Component Structure

The installer is designed with a highly modular structure where tools are organized into logical categories. Each component is defined in its own `.iss` file and included in the main script, allowing for separation of concerns and easier maintenance.

```mermaid
graph TD
    mainScript["retoolkit.iss"] -->|"#include"| debuggers["debuggers/*.iss"]
    mainScript -->|"#include"| decompilers["decompilers/*.iss"]
    mainScript -->|"#include"| dotnet["dotnet/*.iss"]
    mainScript -->|"#include"| pe["pe/*.iss"]
    mainScript -->|"#include"| java["java/*.iss"]
    mainScript -->|"#include"| hexeditors["hexeditors/*.iss"]
    mainScript -->|"#include"| utilities["utilities/*.iss"]
    mainScript -->|"#include"| other["...other categories"]
    
    debuggers -->|"contains"| x64dbg["x64dbg.iss"]
    debuggers -->|"contains"| hyperdbg["hyperdbg.iss"]
    
    dotnet -->|"contains"| dnSpyEx["dnspyex.iss"]
    dotnet -->|"contains"| de4dot["de4dot.iss"]
    dotnet -->|"contains"| ilspy["ilspy.iss"]
    
    pe -->|"contains"| capa["capa.iss"]
    pe -->|"contains"| reshack["reshack.iss"]
```

Sources: [src/installer/retoolkit.iss:28-178](), [src/installer/signature/yara.iss:1-8]()

Each component file follows a standard structure that defines:
1. A component name and description 
2. The files to be included
3. The destination directory where files should be installed

Example of a component definition file:

```
[Components]
Name: "signature\yara"; Description: "YARA"; Types: full;

[Files]
Source: "{#MySrcDir}\signature\yara\yara*"; DestDir: "{app}\bin"; Components: "signature\yara"; Flags: ignoreversion recursesubdirs createallsubdirs
```

Sources: [src/installer/signature/yara.iss:4-8]()

## Installation Process Flow

The installation process follows a structured workflow from user interaction to system configuration:

```mermaid
flowchart TD
    start([Start Installer]) --> detectArch{"Detect Architecture"}
    detectArch -->|"64-bit"| componentsPage["Component Selection Page"]
    detectArch -->|"32-bit"| componentsPage
    
    componentsPage --> taskPage["Task Selection Page"]
    taskPage --> install["Install Selected Components"]
    
    install --> createShortcuts["Create Desktop Shortcuts"]
    install --> registerContext["Register Context Menu"]
    install --> configEnv["Configure Environment Variables"]
    
    createShortcuts --> desktopIcon["retoolkit Icon"]
    createShortcuts --> cmdIcon["Optional CMD Icon"]
    
    registerContext --> setupRegistry["Create Registry Entries"]
    setupRegistry --> setupSendToPlus["Configure SendTo+"]
    
    configEnv --> callEnvAddPath["Call EnvAddPath Function"]
    callEnvAddPath --> addToolsToPath["Add Selected Tools to PATH"]
    
    desktopIcon --> finish([Finish Installation])
    cmdIcon --> finish
    setupSendToPlus --> finish
    addToolsToPath --> finish
```

Sources: [src/installer/retoolkit.iss:7-27](), [src/installer/retoolkit.iss:180-215](), [src/installer/retoolkit.iss:260-277]()

## Component Selection System

retoolkit implements a component selection system that allows users to choose which tools to install. The installer uses Inno Setup's built-in component selection page.

```mermaid
graph TD
    componentsNode["Components"] --> androidTools["Android Tools"]
    componentsNode --> autoitTools["AutoIt Decompilers"]
    componentsNode --> calculators["Calculators"]
    componentsNode --> debuggers["Debuggers"]
    componentsNode --> decompilers["Decompilers"]
    componentsNode --> dotnetTools["Dotnet Tools"]
    componentsNode --> hexEditors["Hex Editors"]
    componentsNode --> javaTools["Java"]
    componentsNode --> peTools["PE Tools"]
    componentsNode --> processTools["Process Inspection"]
    componentsNode --> utilities["Utilities"]
    componentsNode --> otherCategories["...other categories"]
    
    debuggers --> x64dbg["x64dbg"]
    debuggers --> hyperdbg["HyperDBG"]
    
    dotnetTools --> dnSpyEx["dnSpyEx"]
    dotnetTools --> de4dot["de4dot"]
    dotnetTools --> ilspy["ILSpy"]
    dotnetTools --> otherDotNet["...other tools"]
    
    peTools --> capa["capa"]
    peTools --> dieTools["DIE"]
    peTools --> reshack["Resource Hacker"]
    peTools --> otherPE["...other tools"]
```

Sources: [src/installer/retoolkit.iss:28-178]()

## Context Menu Integration

A key feature of retoolkit is the Windows Explorer context menu integration, which allows users to right-click on a file and select tools to analyze it:

```mermaid
sequenceDiagram
    participant User
    participant Explorer as "Windows Explorer"
    participant Registry as "Windows Registry"
    participant SendToPlus as "SendTo+ Utility"
    participant Tool as "Selected Tool"
    
    User->>Explorer: Right-click on file
    Explorer->>Registry: Query context menu entries
    Registry-->>Explorer: Return "retoolkit" entry
    Explorer->>User: Display context menu with retoolkit
    User->>Explorer: Select retoolkit option
    Explorer->>SendToPlus: Launch SendTo+ utility
    Note over SendToPlus: SendTo+ displays tool categories
    User->>SendToPlus: Select tool category
    SendToPlus->>User: Display tools in selected category
    User->>SendToPlus: Select specific tool
    SendToPlus->>Tool: Launch tool with file as argument
    Tool->>User: Open file in selected tool
```

Sources: [src/installer/retoolkit.iss:180-202]()

The integration is achieved through:
1. Registry keys that add "retoolkit" to the context menu
2. SendTo+ utility that manages the tool categories and selection
3. Command execution that passes the selected file to the chosen tool

## Directory Structure

The installer places files in a hierarchical directory structure that organizes tools by category:

```mermaid
graph TD
    appDir["Installation Directory (app)"] --> binDir["bin/"]
    appDir --> androidDir["android/"]
    appDir --> autoitDir["autoit/"]
    appDir --> debuggersDir["debuggers/"]
    appDir --> decompilersDir["decompilers/"]
    appDir --> dotnetDir["dotnet/"]
    appDir --> hexeditorsDir["hexeditors/"]
    appDir --> javaDir["java/"]
    appDir --> networkDir["network/"]
    appDir --> peDir["pe/"]
    appDir --> processinspectionDir["processinspection/"]
    appDir --> programmingDir["programming/"]
    appDir --> sendtoplusDir["sendto+/"]
    appDir --> utilitiesDir["utilities/"]
    appDir --> otherDirs["...other directories"]
    
    debuggersDir --> x64dbgDir["x64dbg/"]
    debuggersDir --> hyperdbgDir["hyperdbg/"]
    
    dotnetDir --> dnspyexDir["dnSpyEx/"]
    dotnetDir --> de4dotDir["de4dot/"]
    dotnetDir --> ilspyDir["ilspy/"]
    
    sendtoplusDir --> sendtoCategories["Categorized shortcuts"]
```

Sources: [src/installer/retoolkit.iss:180-186](), [src/installer/signature/yara.iss:7-8]()

## Environment Variable Management

The installer includes Pascal code to manage PATH environment variables, ensuring tools can be run from the command line without specifying full paths:

```mermaid
flowchart TD
    installation["Installation Process"] -->|"Calls"| envAddPath["EnvAddPath Function"]
    uninstallation["Uninstallation Process"] -->|"Calls"| envRemovePath["EnvRemovePath Function"]
    
    envAddPath -->|"Modifies"| userPath["User PATH Variable"]
    envAddPath -->|"Checks for"| duplicates["Duplicate Entries"]
    envAddPath -->|"Writes to"| registry["Registry: HKCU\Environment\Path"]
    
    envRemovePath -->|"Modifies"| userPath
    envRemovePath -->|"Removes"| toolPaths["Tool Paths"]
    envRemovePath -->|"Updates"| registry
    
    condChecks["Component Selection Checks"] -->|"Determines"| pathsToAdd["Paths to Add"]
    pathsToAdd -->|"Input for"| envAddPath
```

Sources: [src/installer/retoolkit.iss:217-296]()

The key functions are:
- `EnvAddPath`: Adds a directory to the PATH environment variable
- `EnvRemovePath`: Removes a directory from the PATH environment variable

These functions are called during the installation and uninstallation processes, respectively, based on which components were selected.

## Desktop Shortcuts

The installer creates desktop shortcuts to provide easy access to retoolkit:

| Shortcut | Target | Condition |
|----------|--------|-----------|
| retoolkit | sendto+_x64.exe or sendto+_x86.exe | Always created |
| cmd | cmd.exe | Created if user selects the "cmddesktop" task |

Sources: [src/installer/retoolkit.iss:189-195](), [src/installer/retoolkit.iss:212-214]()

## Installation Tasks

The installer offers several optional tasks that users can select during installation:

| Task | Description | Effect |
|------|-------------|--------|
| addtopath | Add programs to PATH | Adds tool directories to the PATH environment variable |
| cmddesktop | Create cmd.exe shortcut | Creates a cmd.exe shortcut on the desktop |
| msstorepython | Delete Microsoft Store Python | Removes Python executables from Windows Apps directory |
| wub | Disable Windows Update | Disables Windows Update to reduce noise in network captures |

Sources: [src/installer/retoolkit.iss:211-215](), [src/installer/retoolkit.iss:207-209]()

## Conclusion

The retoolkit installer architecture demonstrates a modular, extensible approach to packaging and deploying a complex collection of reverse engineering tools. By leveraging Inno Setup and incorporating the SendTo+ utility, it provides both easy installation and intuitive access to tools through context menu integration.

---

# Page: Windows Integration

# Windows Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_fr_FR.md](README_fr_FR.md)
- [README_tr_TR.md](README_tr_TR.md)
- [README_zh_CN.md](README_zh_CN.md)
- [assets/retoolkit.ico](assets/retoolkit.ico)
- [src/installer/retoolkit.iss](src/installer/retoolkit.iss)
- [src/installer/signature/yara.iss](src/installer/signature/yara.iss)

</details>



This page documents how retoolkit integrates with the Windows operating system to provide seamless access to reverse engineering tools. The integration focuses on creating desktop shortcuts, adding context menu entries, configuring environment variables, and making necessary registry modifications. For information about the installer architecture itself, see [Installer Architecture](#3.1).

## 1. Integration Overview

Retoolkit provides two primary interfaces for accessing its collection of tools:

1. A desktop shortcut that opens a tool selection interface
2. A context menu entry (right-click menu) that allows passing files directly to tools

These interfaces are implemented through strategic integrations with the Windows shell and registry.

### Integration Points Diagram

```mermaid
flowchart TD
    subgraph "Windows System"
        Registry["Windows Registry"]
        Shell["Windows Shell"]
        EnvVars["Environment Variables"]
        SendTo["SendTo Folder"]
    end
    
    subgraph "retoolkit Components"
        Installer["Inno Setup Installer"]
        SendToPlus["SendTo+ Utility"]
        Tools["Tool Collection"]
    end
    
    Installer -- "Adds registry key" --> Registry
    Installer -- "Creates shortcut" --> Shell
    Installer -- "Modifies PATH" --> EnvVars
    
    Registry -- "Context menu entry" --> Shell
    Shell -- "Launches" --> SendToPlus
    SendToPlus -- "Displays tool menu" --> Tools
    
    User((User)) -- "Right-click" --> Shell
    User -- "Desktop icon" --> Shell
```

Sources: [src/installer/retoolkit.iss:189-202](), [README.md:5-12]()

## 2. Desktop Integration

The installer creates a desktop shortcut that provides quick access to the retoolkit tool selection interface.

### Desktop Shortcut Creation

The installer creates a desktop shortcut that points to the SendTo+ utility, which displays a menu of available tools. The shortcut is created with the following parameters:

- **Icon**: `retoolkit.ico`
- **Working Directory**: `{app}\sendto+\`
- **Target**: 
  - 64-bit systems: `{app}\sendto+\sendto+_x64.exe`
  - 32-bit systems: `{app}\sendto+\sendto+_x86.exe`
- **Hotkey**: CTRL+] (on 64-bit systems)

Optionally, if selected during installation, a shortcut to the Windows Command Prompt (`cmd.exe`) is also created on the desktop.

Sources: [src/installer/retoolkit.iss:189-193]()

### Desktop Integration Diagram

```mermaid
sequenceDiagram
    actor User
    participant Desktop as "Windows Desktop"
    participant Shortcut as "retoolkit Shortcut"
    participant SendTo as "SendTo+ Utility"
    participant Tools as "Tool Categories"
    
    User->>Desktop: Double-click retoolkit icon
    Desktop->>Shortcut: Launch
    Shortcut->>SendTo: Execute SendTo+ utility
    SendTo->>Tools: Display tool categories
    User->>Tools: Select tool category
    Tools->>User: Display tools in category
    User->>Tools: Select specific tool
    Tools->>User: Launch selected tool
```

Sources: [src/installer/retoolkit.iss:189-193](), [README.md:9-10]()

## 3. Context Menu Integration

One of the key features of retoolkit is its integration with the Windows context menu, which allows users to right-click on files and analyze them with the included tools.

### Context Menu Implementation

The context menu integration is implemented through registry modifications. The installer adds registry entries that create a "retoolkit" option in the context menu for all file types. When selected, this option launches the SendTo+ utility, which displays a categorized menu of available tools.

The registry modifications are as follows:

1. Create a new registry key for the retoolkit shell extension
2. Set the icon for the context menu entry
3. Position the entry at the top of the context menu
4. Define the command to execute when the entry is selected

Sources: [src/installer/retoolkit.iss:198-202]()

### Context Menu Architecture

```mermaid
flowchart TD
    subgraph "Windows Shell"
        ContextMenu["File Context Menu"]
        Registry["Registry:\nHKCR\\*\\shell\\retoolkit"]
        Command["Registry:\nHKCR\\*\\shell\\retoolkit\\command"]
    end
    
    subgraph "retoolkit Components"
        SendToPlus["SendTo+ Utility"]
        ToolCategories["Tool Categories"]
        Tools["Individual Tools"]
    end
    
    User((User)) -- "Right-click file" --> ContextMenu
    ContextMenu -- "Select retoolkit" --> Registry
    Registry -- "Execute command" --> Command
    Command -- "Launch CMD /c start" --> SendToPlus
    SendToPlus -- "Display" --> ToolCategories
    ToolCategories -- "Contain" --> Tools
    
    File((Selected File)) -- "Passed as argument" --> Tools
```

Sources: [src/installer/retoolkit.iss:198-202](), [README.md:10-11]()

### Context Menu User Flow

```mermaid
sequenceDiagram
    actor User
    participant Explorer as "File Explorer"
    participant Menu as "Context Menu"
    participant SendTo as "SendTo+ Utility"
    participant Categories as "Tool Categories"
    participant Tool as "Selected Tool"
    
    User->>Explorer: Right-click on file
    Explorer->>Menu: Display context menu
    User->>Menu: Select "retoolkit"
    Menu->>SendTo: Launch SendTo+ with file path
    SendTo->>Categories: Display tool categories
    User->>Categories: Select category
    Categories->>User: Display tools in category
    User->>Tool: Select specific tool
    Tool->>User: Open file in selected tool
```

Sources: [src/installer/retoolkit.iss:198-202](), [README.md:10-11]()

## 4. Environment Variables Configuration

Retoolkit modifies the Windows PATH environment variable to allow command-line tools to be executed from any directory without specifying the full path.

### PATH Modification

The installer adds various directories to the PATH environment variable based on the components selected for installation:

- Base directory: `{app}\bin`
- Component-specific directories, such as:
  - `{app}\android\dex2jar`
  - `{app}\debuggers\hyperdbg`
  - `{app}\dotnet\de4dot`
  - `{app}\programming\winpython\python-3.11.3.amd64`
  - And others based on selected components

This is implemented using the `EnvAddPath` function, which:
1. Retrieves the current PATH value from the registry
2. Checks if the path is already in the PATH to avoid duplication
3. Appends the new path if it doesn't exist
4. Updates the PATH environment variable in the registry

During uninstallation, the `EnvRemovePath` function removes these directories from the PATH.

Sources: [src/installer/retoolkit.iss:212-296]()

### Environment Variable Integration Flow

```mermaid
flowchart TD
    Install["Installation Process"]
    Task["Task: Add to PATH?"]
    Add["EnvAddPath Function"]
    Registry["Registry:\nHKCU\\Environment\\Path"]
    Execute["Command-Line Execution"]
    Uninstall["Uninstallation Process"]
    Remove["EnvRemovePath Function"]
    
    Install --> Task
    Task -- "Yes" --> Add
    Add -- "Modify" --> Registry
    Registry -- "Enables" --> Execute
    
    Uninstall --> Remove
    Remove -- "Restore" --> Registry
```

Sources: [src/installer/retoolkit.iss:212-296]()

### Components Added to PATH

The following table shows the main components that can be added to the PATH environment variable:

| Component | PATH Addition | Condition |
|-----------|---------------|-----------|
| Base tools | `{app}\bin` | Always added |
| dex2jar | `{app}\android\dex2jar` | If selected |
| HyperDbg | `{app}\debuggers\hyperdbg` | If selected |
| de4dot | `{app}\dotnet\de4dot` | If selected |
| lessmsi | `{app}\ole\lessmsi` | If selected |
| Office Malware Scanner | `{app}\ole\officemalscanner` | If selected |
| hollows_hunter | `{app}\processinspection\hollowshunter` | If selected |
| pe-sieve | `{app}\processinspection\pesieve` | If selected |
| Python | `{app}\programming\winpython\python-3.11.3.amd64` | If selected |
| WinAPI Exec | `{app}\utilities\winapiexec` | If selected |

Sources: [src/installer/retoolkit.iss:260-277](), [src/installer/retoolkit.iss:279-296]()

## 5. Registry Modifications

In addition to the context menu integration and environment variable modifications, retoolkit makes other registry changes to integrate with Windows.

### Registry Keys Created

The main registry modifications involve:

1. **Context Menu Integration**:
   - Key: `HKCR\*\shell\retoolkit`
   - Purpose: Creates the right-click menu option for all files
   - Values:
     - Default: (default value)
     - Icon: `{app}\sendto+\retoolkit.ico`
     - Position: `top`

2. **Command Execution**:
   - Key: `HKCR\*\shell\retoolkit\command`
   - Purpose: Defines the command to execute when the retoolkit option is selected
   - Value: `cmd /c "start /d {app}\sendto+ {app}\sendto+\sendto+_x64.exe "%1"""` 

This command uses `cmd /c` to execute the `start` command, which launches the SendTo+ utility with the selected file as an argument.

Sources: [src/installer/retoolkit.iss:198-202]()

### Registry Modification Flow

```mermaid
flowchart LR
    Install["Installation Process"]
    
    subgraph "Registry Modifications"
        Context["HKCR\\*\\shell\\retoolkit"]
        Command["HKCR\\*\\shell\\retoolkit\\command"]
        EnvPath["HKCU\\Environment\\Path"]
    end
    
    Install -- "Creates" --> Context
    Install -- "Creates" --> Command
    Install -- "Modifies" --> EnvPath
    
    Context -- "Displays in" --> RightClick["Right-Click Menu"]
    Command -- "Executes" --> SendToPlus["SendTo+ Utility"]
    EnvPath -- "Enables" --> CmdExec["Command-Line Execution"]
```

Sources: [src/installer/retoolkit.iss:198-202](), [src/installer/retoolkit.iss:212-296]()

## 6. Uninstallation Cleanup

Retoolkit includes proper cleanup procedures to remove its Windows integration components during uninstallation.

### Cleanup Operations

During uninstallation, retoolkit:

1. Removes all added PATH entries using the `EnvRemovePath` function
2. Deletes the registry keys created for context menu integration (handled automatically by Inno Setup's `Flags: uninsdeletekey`)
3. Removes desktop shortcuts and installed files

This ensures that the system is returned to its original state without remnants of the toolkit lingering in the registry or environment variables.

Sources: [src/installer/retoolkit.iss:279-296](), [src/installer/retoolkit.iss:198-202]()

### Uninstallation Diagram

```mermaid
flowchart TD
    Uninstall["Uninstallation Process"]
    
    subgraph "Cleanup Actions"
        RemovePath["Remove PATH Entries"]
        DeleteReg["Delete Registry Keys"]
        RemoveFiles["Remove Files"]
        RemoveShortcuts["Remove Shortcuts"]
    end
    
    Uninstall -- "Executes" --> RemovePath
    Uninstall -- "Executes" --> DeleteReg
    Uninstall -- "Executes" --> RemoveFiles
    Uninstall -- "Executes" --> RemoveShortcuts
    
    RemovePath -- "Restores" --> EnvVars["Environment Variables"]
    DeleteReg -- "Removes" --> RegKeys["Registry Entries:\n- Context Menu\n- Command Execution"]
    RemoveShortcuts -- "Deletes" --> Desktop["Desktop Icons"]
```

Sources: [src/installer/retoolkit.iss:279-296]()

## 7. Common User Workflows

With the Windows integration components in place, retoolkit enables several common workflows for reverse engineers and malware analysts.

### File Analysis Workflow

```mermaid
sequenceDiagram
    actor User
    participant Explorer as "File Explorer"
    participant Menu as "Context Menu"
    participant Tools as "Tool Selection Menu"
    participant Analysis as "Analysis Tool"
    
    User->>Explorer: Find suspicious file
    User->>Explorer: Right-click on file
    Explorer->>Menu: Display context menu
    User->>Menu: Select "retoolkit"
    Menu->>Tools: Display tool categories
    User->>Tools: Select appropriate tool category
    Tools->>User: Display tools in category
    User->>Tools: Select specific analysis tool
    Tools->>Analysis: Open file in selected tool
    Analysis->>User: Display file for analysis
```

Sources: [README.md:7-12]()

### Command-Line Workflow

```mermaid
sequenceDiagram
    actor User
    participant CMD as "Command Prompt"
    participant Tool as "Command-Line Tool"
    participant Output as "Analysis Output"
    
    User->>CMD: Open command prompt
    User->>CMD: Navigate to file location
    User->>CMD: Execute command-line tool (e.g., pev, capa)
    CMD->>Tool: Launch tool with file as argument
    Tool->>Output: Generate analysis
    Output->>User: Display results
```

Sources: [src/installer/retoolkit.iss:212-296]()

## Summary

Retoolkit seamlessly integrates with Windows through several mechanisms:

1. **Desktop Integration**: Creates shortcuts for easy access to the toolkit
2. **Context Menu Integration**: Adds a right-click option to analyze files with available tools
3. **Environment Variables**: Modifies PATH to enable command-line tool execution from any directory
4. **Registry Modifications**: Makes necessary changes to support context menu integration
5. **Uninstallation Cleanup**: Ensures all integration points are properly removed during uninstallation

This integration provides a smooth user experience for reverse engineers and malware analysts, allowing them to quickly access the appropriate tools for their work without manual configuration.

Sources: [src/installer/retoolkit.iss](), [README.md]()

---

# Page: Version History

# Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_fr_FR.md](README_fr_FR.md)
- [README_tr_TR.md](README_tr_TR.md)
- [README_zh_CN.md](README_zh_CN.md)

</details>



This document provides a comprehensive record of retoolkit's development timeline, detailing the changes, additions, and improvements made in each release. For information about how to install the toolkit, see [Installation and Setup](#1.1).

## Overview of Version Evolution

retoolkit has undergone significant development since its first public release. The project started with version v2021c and has evolved through multiple releases, each expanding the toolkit's capabilities and refining its features. In late 2021, the project adopted a new versioning scheme based on year and month (similar to Ubuntu releases).

```mermaid
timeline
    title retoolkit Version Timeline
    2021c : First public release
    2021d : Added JADX
          : Improved context menu
          : Better file type organization
    2021.10 : New version numbering scheme
            : Added Python & Java support
            : Expanded PDF & OLE tools
            : Many new x64dbg plugins
    2022.04 : Added Notepad++
            : Removed legacy tools
            : Added new debugger plugins
    2022.10 : Added HyperDbg
            : Added WinAPI Search
            : Improved keyboard shortcuts
            : Plugin selection options
    2023.05 : Added 15+ new tools
            : Expanded Go tooling
            : Added Python libraries
            : Better environment integration
    2023.10 : Added AutoIt-Ripper
            : Added Windows Update Blocker
            : Improved right-click menu
```

Sources: [CHANGELOG.md:1-136](), [README.md:34-36]()

## Version Numbering Scheme

retoolkit has used two distinct versioning schemes:

1. **Initial Schema (2021)**: Versions v2021c and v2021d used a year followed by a letter
2. **Current Schema (2021.10+)**: Starting with 2021.10, the project adopted a year.month format

This change was explicitly noted in the 2021.10 release notes as being "borrowed from Ubuntu releases."

Sources: [CHANGELOG.md:96-97]()

## Detailed Version History

### 2023.10 (Latest Release)

Key additions:
- **AutoIt-Ripper**: Tool for analyzing AutoIt scripts
- **malduck**: Library for malware analysis
- **Simple Assembly Explorer (SAE)**: .NET assembly inspection tool
- **SpeakEasy**: Emulation tool for Windows libraries
- **UWPSpy**: For analyzing UWP applications
- **XELFViewer**: Tool for ELF file analysis

Significant changes:
- Windows Update Blocker added as an explicit tool with user control
- retoolkit shortcut moved from "Send to" folder to the root of right-click menu
- Added uninstall icon

Sources: [CHANGELOG.md:3-17]()

### 2023.05

This version saw a major expansion with over 15 new tools, including:

- Network tools: **FakeNet-NG**, **Nmap** (with Zenmap, Ndiff, Ncat, and Nping)
- Malware analysis: **dumpulator**, **mal_unpack**, **pe_unmapper**
- System tools: **WinObjEx64**, **XNTSV**, **XOpcodeCalc**
- .NET tools: **de4dot GUI**, **DotDumper**
- Go tools: **GoReSym**

Important changes:
- Added Python to `PATH`
- Reorganized tools into new categories (Calculators, Go)
- ProcessHacker renamed to System Informer

Sources: [CHANGELOG.md:18-52]()

### 2022.10

Notable additions:
- **HyperDbg**: Advanced debugging tool
- **WinAPI Search**: Tool for Windows API reference
- **OpenHashTab**: File hash verification tool
- **HxD**: Hex editor

Key improvements:
- `CTRL+R` shortcut added to open retoolkit context menu
- User-selectable x64dbg plugins during installation
- Added documentation menu with resources for reversers
- Generation of SHA-1 hashes file for verifying installation integrity

Sources: [CHANGELOG.md:54-75]()

### 2022.04

Major additions:
- **Notepad++**: Enhanced text editor
- **Echo Mirage**: Network traffic interception tool
- **OllyDumpEx x64dbg plugin**: Memory dumping plugin

Notable removals:
- **dnSpy**: Replaced by dnSpyEx
- **Bewareircd**: Removed due to declining relevance of IRC-based communications
- **HyperDBG**: Temporarily removed due to binary availability issues
- **Threadtear**: Compatibility issues with required JDK

Sources: [CHANGELOG.md:76-93]()

### 2021.10

This version marked the transition to the new numbering scheme and included significant additions:

- Programming environments:
  - **Dev-C++**: C/C++ compiler
  - **Python 3** (via WinPython): Support for Python-based tools
  - **Java 8 Runtime Environment**: Foundation for Java tools

- Analysis tools:
  - **XLMMacroDeobfuscator**: Excel macro analysis
  - **oletools** and **oledump**: OLE and MSI analysis
  - **pdf-parser.py** and **pdfid.py**: PDF analysis
  - Various x64dbg plugins including **MapoAnalyzer** and **xSelectBlock**

- Malware analysis:
  - **hollows_hunter**, **CobaltStrikeScan**, and **1768.py**

Sources: [CHANGELOG.md:94-122]()

### v2021d

This release focused on improving organization and usability:

- Added **JADX** for Android application analysis
- Reorganized tools based on target file type
- Introduced the new context menu system (right-click → Send to → retoolkit)
- Removed Start Menu shortcuts for cleaner integration
- Updated Error Lookup tool with enhanced capabilities
- Added file association for .asm files with fasm

Sources: [CHANGELOG.md:123-132]()

### v2021c

The first public release of retoolkit, establishing the foundation for the toolkit.

Sources: [CHANGELOG.md:133-135]()

## Tool Category Evolution

The toolkit has expanded its scope significantly over time, with new categories of tools being added to address different aspects of reverse engineering and malware analysis.

```mermaid
graph TD
    subgraph "Initial Categories (v2021c)"
        IC1["Debuggers"]
        IC2["Decompilers"]
        IC3["PE Tools"]
        IC4["Utilities"]
    end
    
    subgraph "2021.10 Additions"
        A1["OLE/MSI Tools"]
        A2["PDF Analysis"]
        A3["Java Tools"]
    end
    
    subgraph "2022+ Additions"
        A4["AutoIt Tools"]
        A5["Network Tools"]
        A6["Go Tools"]
        A7["Calculator Tools"]
    end
    
    IC1 --> x64dbg["x64dbg + Plugins"]
    IC2 --> dnSpy["dnSpy (→ dnSpyEx)"]
    IC3 --> pev["pev"]
    
    A1 --> oletools["oletools suite"]
    A2 --> pdfparser["pdf-parser.py"]
    A3 --> jadx["JADX"]
    
    A4 --> autoitripper["AutoIt-Ripper"]
    A5 --> fakenet["FakeNet-NG"]
    A5 --> nmap["Nmap suite"]
    A6 --> goresym["GoReSym"]
```

Sources: [CHANGELOG.md:3-135]()

## Key Feature Improvements

Beyond just adding new tools, retoolkit has improved its integration with Windows and enhanced user experience across versions:

| Version | Feature Improvement | Description |
|---------|---------------------|-------------|
| 2021d | Context Menu | Added right-click "Send to" integration |
| 2021.10 | Environment | Added Python and Java runtime environments |
| 2022.04 | Core Tools | Added Notepad++ as central text editor |
| 2022.10 | User Choice | User-selectable x64dbg plugins during installation |
| 2022.10 | Keyboard Shortcuts | Added CTRL+R for quick access to retoolkit menu |
| 2023.05 | PATH Integration | Added Python and various tools to system PATH |
| 2023.10 | Menu Accessibility | Moved retoolkit shortcut to root of right-click menu |

Sources: [CHANGELOG.md:15-130](), [README.md:9-10]()

## Removed Tools and Replacements

Throughout its evolution, retoolkit has occasionally removed tools that became outdated or were replaced by better alternatives:

```mermaid
graph LR
    subgraph "Removed"
        R1["dnSpy"]
        R2["Bewareircd"]
        R3["JRE"]
        R4["Threadtear"]
        R5["MiniDump plugin"]
    end
    
    subgraph "Replacements"
        N1["dnSpyEx"]
        N2["(No replacement)"]
        N3["JDK"]
        N4["(Compatibility issue)"]
        N5["OllyDumpEx plugin"]
    end
    
    R1 -->|"Replaced by"| N1
    R2 -->|"Obsolete"| N2
    R3 -->|"Upgraded to"| N3
    R4 -->|"Removed due to"| N4
    R5 -->|"Replaced by"| N5
```

Sources: [CHANGELOG.md:67-93]()

## Compatibility and Distribution

While the version history focuses primarily on feature changes, it's worth noting that retoolkit has maintained its core distribution method (Inno Setup installer) and Windows compatibility focus throughout all versions. The project has consistently emphasized its purpose as a collection of pre-configured tools for reverse engineering and malware analysis on x86 and x64 Windows systems.

Sources: [README.md:5-10](), [README.md:18-20]()