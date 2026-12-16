<!-- source: DeepWiki mcp.deepwiki.com · repo mentebinaria/retoolkit · page 3 Technical Details · fetched 2026-11-16 -->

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

