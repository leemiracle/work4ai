<!-- source: DeepWiki mcp.deepwiki.com · repo mentebinaria/retoolkit · page 2 Tool Categories · fetched 2026-11-16 -->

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

