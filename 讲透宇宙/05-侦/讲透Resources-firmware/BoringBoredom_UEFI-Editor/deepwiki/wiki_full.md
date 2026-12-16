# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yaml](.github/workflows/deploy.yaml)
- [README.md](README.md)
- [index.html](index.html)
- [src/components/scripts/hexWorker.ts](src/components/scripts/hexWorker.ts)

</details>



This document provides a comprehensive overview of the UEFI Editor project, explaining its purpose as an alternative to AMIBCP for modifying Aptio V UEFI firmware settings. It covers the system architecture, core components, and the two primary approaches for UEFI modification: the web-based GUI method and the command-line `setup_var_cv` method.

For detailed usage instructions, see [User Guide](#2). For technical implementation details, see [Technical Architecture](#3). For component-specific documentation, see [Component Reference](#4).

## Project Purpose

The UEFI Editor is a web-based alternative to AMIBCP (AMI BIOS Configuration Program) designed specifically for Aptio V UEFI systems. It provides users with two distinct approaches to modify hidden UEFI settings:

1. **GUI-based modification**: A comprehensive web interface for editing extracted UEFI files
2. **Command-line modification**: Direct UEFI variable manipulation using `setup_var_cv` commands

The primary goal is to make UEFI modification more accessible while providing safer alternatives to traditional BIOS flashing methods.

Sources: [README.md:1-13](), [index.html:9-12]()

## System Architecture Overview

The UEFI Editor consists of a React-based web application that processes binary UEFI files and provides modification capabilities through a modern browser interface.

### Core System Components

```mermaid
graph TD
    subgraph "Web Application Core"
        IndexHTML["index.html"]
        MainTSX["main.tsx"]
        AppTSX["App.tsx"]
    end
    
    subgraph "File Processing System"
        HexWorker["hexWorker.ts"]
        ParseData["parseData function"]
        DownloadFiles["downloadModifiedFiles function"]
    end
    
    subgraph "React Components"
        FileUploads["FileUploads Component"]
        FormUi["FormUi Component"]
        Navigation["Navigation Component"]
        Header["Header Component"]
    end
    
    subgraph "External Dependencies"
        UEFIToolNE["UEFITool NE"]
        IFRExtractor["IFRExtractor-RS"]
        ModdedGRUB["datasone's modded GRUB shell"]
    end
    
    subgraph "Deployment Infrastructure"
        GitHubActions["GitHub Actions (.github/workflows/deploy.yaml)"]
        GitHubPages["GitHub Pages"]
    end
    
    IndexHTML --> MainTSX
    MainTSX --> AppTSX
    AppTSX --> FileUploads
    AppTSX --> FormUi
    AppTSX --> Navigation
    AppTSX --> Header
    
    FileUploads --> HexWorker
    HexWorker --> ParseData
    FormUi --> DownloadFiles
    
    UEFIToolNE --> FileUploads
    IFRExtractor --> FileUploads
    
    GitHubActions --> GitHubPages
    AppTSX --> GitHubPages
```

Sources: [index.html:36-41](), [src/components/scripts/hexWorker.ts:1-7](), [README.md:10-13]()

## Two Modification Approaches

### GUI-Based Web Interface Method

The primary approach uses a React web application that processes four extracted UEFI files:

| File Type | Extraction Method | Purpose |
|-----------|------------------|---------|
| Setup PE32 Section | Extract as is | Main setup interface data |
| AMITSE PE32 Section | Extract as is | AMI Text Setup Environment |
| setupdata Body | Extract body | Variable store data |
| IFR Text Output | IFRExtractor-RS conversion | Human-readable form definitions |

The web interface provides:
- Form navigation and setting visibility
- Suppression condition management
- Access level modification
- Bulk modification tools
- Modified file generation with changelog

### Command-Line setup_var_cv Method

An alternative approach that directly modifies UEFI variables without requiring BIOS flashing:

```mermaid
sequenceDiagram
    participant User
    participant ModdedGRUB["datasone's modded GRUB shell"]
    participant UEFIVars["UEFI Variables"]
    participant IFRData["IFR Extraction Data"]
    
    User->>IFRData: "Extract IFR data with IFRExtractor-RS"
    IFRData->>User: "VarStore names, offsets, and values"
    User->>ModdedGRUB: "Boot from USB with BOOTX64.EFI"
    User->>ModdedGRUB: "setup_var_cv VarStoreName VarOffset Size Value"
    ModdedGRUB->>UEFIVars: "Direct variable modification"
    UEFIVars-->>User: "Settings changed without flashing"
```

Sources: [README.md:103-186](), [README.md:149-169]()

## Technology Stack

The UEFI Editor is built using modern web technologies optimized for client-side file processing:

```mermaid
graph LR
    subgraph "Frontend Framework"
        React19["React 19"]
        TypeScript["TypeScript 5.7.2"]
        Mantine["Mantine UI 7.17.2"]
    end
    
    subgraph "Build and Development"
        Vite["Vite 6.x"]
        ESLint["ESLint 9.x"]
        NodeJS["Node.js 20"]
    end
    
    subgraph "File Processing"
        WebWorkers["Web Workers (hexWorker.ts)"]
        CryptoJS["crypto-js"]
        FileSaver["file-saver"]
        Immer["use-immer state management"]
    end
    
    subgraph "Deployment"
        GitHubActions["GitHub Actions CI/CD"]
        GitHubPages["GitHub Pages Static Hosting"]
    end
    
    React19 --> Mantine
    TypeScript --> React19
    Vite --> React19
    WebWorkers --> CryptoJS
    FileSaver --> React19
    Immer --> React19
    GitHubActions --> GitHubPages
    Vite --> GitHubActions
```

Sources: [.github/workflows/deploy.yaml:30-51](), [src/components/scripts/hexWorker.ts:1-7](), [index.html:36-41]()

## Key System Features

### File Processing Pipeline

The application processes binary UEFI files through a multi-stage pipeline:

1. **File Upload**: Users upload four extracted UEFI files through the `FileUploads` component
2. **Binary Conversion**: The `hexWorker.ts` web worker converts binary data to hexadecimal strings
3. **Data Parsing**: The `parseData` function structures raw file data into typed objects
4. **Form Rendering**: The `FormUi` component displays editable UEFI settings
5. **Modification Generation**: The `downloadModifiedFiles` function creates modified files

### Setting Visibility Control

The editor provides two primary methods for controlling UEFI setting visibility:

- **Suppress If Conditions**: Remove conditional hiding of nested form items
- **Access Level Modification**: Change access permissions (typically to `0x05` for visibility)

### Alternative Command Generation

For users preferring command-line approaches, the system can generate `setup_var_cv` commands based on IFR extraction data, providing a safer alternative to BIOS flashing.

Sources: [README.md:47-96](), [README.md:61-75](), [src/components/scripts/hexWorker.ts:1-7]()

## Deployment and Accessibility

The UEFI Editor is deployed as a static web application on GitHub Pages, making it accessible at `https://boringboredom.github.io/UEFI-Editor/`. The deployment process is automated through GitHub Actions, ensuring consistent builds and updates.

The browser-based approach eliminates the need for local software installation while providing a secure, sandboxed environment for file processing through web workers and modern browser APIs.

Sources: [.github/workflows/deploy.yaml:1-52](), [index.html:1-41]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yaml](.github/workflows/deploy.yaml)
- [README.md](README.md)
- [src/components/FileUploads/FileUploads.tsx](src/components/FileUploads/FileUploads.tsx)
- [src/components/scripts/hexWorker.ts](src/components/scripts/hexWorker.ts)

</details>



This document provides comprehensive instructions for using the UEFI Editor to modify Aptio V UEFI firmware settings. It covers both the web-based GUI method for complete BIOS modification and the command-line `setup_var_cv` method for direct UEFI variable modification without flashing.

For technical architecture details, see [Technical Architecture](#3). For component-specific implementation details, see [Component Reference](#4).

## Overview of Methods

The UEFI Editor provides two distinct approaches for modifying UEFI firmware settings:

| Method | Risk Level | Requirements | Output |
|--------|------------|--------------|---------|
| Web Interface | High (BIOS flashing required) | 4 extracted files, UEFITool versions | Modified BIOS image |
| setup_var_cv | Low (runtime modification) | IFR output, modded GRUB shell | Direct variable changes |

### Method Selection Workflow

```mermaid
flowchart TD
    A["User wants to modify UEFI settings"] --> B{"Comfortable with BIOS flashing?"}
    B -->|Yes| C["Web Interface Method"]
    B -->|No| D["setup_var_cv Method"]
    
    C --> E["Extract 4 files from BIOS"]
    C --> F["Upload to UEFI Editor"]
    C --> G["Modify settings in GUI"]
    C --> H["Download modified files"]
    C --> I["Flash modified BIOS"]
    
    D --> J["Extract IFR data only"]
    D --> K["Boot modded GRUB shell"]
    D --> L["Execute setup_var_cv commands"]
    
    I --> M["Permanent modifications"]
    L --> N["Runtime modifications"]
    
    style C fill:#fff3e0
    style D fill:#e1f5fe
    style M fill:#ffebee
    style N fill:#e8f5e8
```

Sources: [README.md:1-186]()

## Prerequisites and Tools

### Required Tools

| Tool | Purpose | Version Notes |
|------|---------|---------------|
| UEFITool NE | File extraction and navigation | Latest release |
| UEFITool 0.28.0 | BIOS modification and insertion | Specific version required |
| IFRExtractor-RS | Converting PE32 sections to text | Latest release |
| UEFI Editor | Web-based modification interface | GitHub Pages hosted |

### Optional Tools

- **IFR-Formatter.js**: Formats IFRExtractor output for easier reading
- **Modded GRUB Shell**: Required only for setup_var_cv method
- **Node.js**: For running IFR-Formatter.js locally

Sources: [README.md:8-13](), [README.md:115-116]()

## File Processing Architecture

The web interface method processes four specific files through a structured pipeline:

```mermaid
flowchart LR
    subgraph "Input Files"
        A["Setup SCT<br/>(PE32 image section)"]
        B["IFR TXT<br/>(IFRExtractor output)"]
        C["AMITSE SCT<br/>(PE32 image section)"]
        D["Setupdata BIN<br/>(body extraction)"]
    end
    
    subgraph "FileUploads Component"
        E["FileInput validation"]
        F["hexWorker processing"]
        G["parseData function"]
    end
    
    subgraph "Application State"
        H["Data object"]
        I["FormUi rendering"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    F --> G
    G --> H
    H --> I
    
    style F fill:#fff3e0
    style G fill:#e1f5fe
```

The `FileUploads` component validates file types and processes binary files using `hexWorker` before parsing:

```mermaid
sequenceDiagram
    participant User
    participant FileUploads as "FileUploads.tsx"
    participant hexWorker as "hexWorker.ts"
    participant parseData as "scripts.ts"
    
    User->>FileUploads: "Upload 4 files"
    FileUploads->>FileUploads: "Validate file names and extensions"
    FileUploads->>hexWorker: "Process binary files (SCT/BIN)"
    hexWorker-->>FileUploads: "Return hex strings"
    FileUploads->>parseData: "Parse all file contents"
    parseData-->>FileUploads: "Return structured Data object"
```

Sources: [src/components/FileUploads/FileUploads.tsx:10-86](), [src/components/scripts/hexWorker.ts:1-7]()

## File Validation Process

The `FileUploads` component implements strict validation for each required file:

| File Type | Expected Pattern | Validation Logic |
|-----------|------------------|------------------|
| Setup SCT | `*setup*.sct` | `name.includes("setup") && name.endsWith(".sct")` |
| IFR TXT | `*ifr*.txt` | `name.includes("ifr") && name.endsWith(".txt")` |
| AMITSE SCT | `*amitse*.sct` | `name.includes("amitse") && name.endsWith(".sct")` |
| Setupdata BIN | `*setupdata*.bin` | `name.includes("setupdata") && name.endsWith(".bin")` |

The validation occurs in real-time as users select files, with error states displayed immediately for incorrect file types.

Sources: [src/components/FileUploads/FileUploads.tsx:120-122](), [src/components/FileUploads/FileUploads.tsx:143-144](), [src/components/FileUploads/FileUploads.tsx:164-166](), [src/components/FileUploads/FileUploads.tsx:187-189]()

## Web Interface Workflow Summary

The web interface method follows this high-level process:

1. **File Extraction**: Extract 4 files from BIOS using UEFITool NE and IFRExtractor-RS
2. **Upload and Processing**: Upload files to UEFI Editor for parsing and validation  
3. **Settings Modification**: Use GUI to modify suppressions and access levels
4. **File Generation**: Download modified files with changelog
5. **BIOS Integration**: Insert modified files back into BIOS using UEFITool 0.28.0

For detailed step-by-step instructions, see [Web Interface Method](#2.1).

## Command-Line Workflow Summary  

The setup_var_cv method provides a safer alternative:

1. **IFR Extraction**: Extract only IFR data from current BIOS version
2. **Shell Preparation**: Create bootable USB with modded GRUB shell
3. **Variable Modification**: Boot shell and execute `setup_var_cv` commands
4. **Runtime Changes**: Modifications take effect immediately without flashing

For detailed instructions and command syntax, see [Command-Line Method](#2.2).

## Deployment and Access

The UEFI Editor web application is deployed automatically via GitHub Actions to GitHub Pages:

```mermaid
graph LR
    A["Source Code"] --> B["GitHub Actions"]
    B --> C["npm ci"]
    B --> D["npm run build"]
    D --> E["dist/ folder"]
    E --> F["GitHub Pages"]
    F --> G["https://boringboredom.github.io/UEFI-Editor/"]
    
    style B fill:#fff3e0
    style F fill:#e1f5fe
```

Users access the tool directly through the web browser without installation requirements.

Sources: [.github/workflows/deploy.yaml:1-52](), [README.md:13]()

---

# Page: Web Interface Method

# Web Interface Method

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yaml](.github/workflows/deploy.yaml)
- [README.md](README.md)
- [src/components/FileUploads/FileUploads.tsx](src/components/FileUploads/FileUploads.tsx)
- [src/components/FormUi/FormUi.tsx](src/components/FormUi/FormUi.tsx)
- [src/components/scripts/hexWorker.ts](src/components/scripts/hexWorker.ts)

</details>



This document provides a comprehensive guide for using the UEFI Editor's web-based graphical interface to modify BIOS settings. This method involves extracting files from a BIOS image, uploading them to the web application, making modifications through the GUI, and then inserting the modified files back into the BIOS.

For information about the alternative command-line approach that doesn't require BIOS flashing, see [Command-Line Method (setup_var_cv)](#2.2). For detailed information about the file upload process and validation, see [File Upload and Validation](#2.3).

## Overview

The web interface method provides a complete workflow for UEFI modification that consists of five main phases:

```mermaid
flowchart TD
    A["BIOS Image File"] --> B["File Extraction<br/>(UEFITool NE + IFRExtractor-RS)"]
    B --> C["Web Interface Upload<br/>(FileUploads Component)"]
    C --> D["GUI Modification<br/>(FormUi Component)"]
    D --> E["Download Modified Files<br/>(downloadModifiedFiles)"]
    E --> F["BIOS Insertion<br/>(UEFITool 0.28.0)"]
    F --> G["Modified BIOS Image"]
```

**Web Interface Method Workflow**

This method requires external tools for file extraction and insertion, but provides a user-friendly interface for making the actual modifications. The web application handles binary file processing, data parsing, and modification generation entirely in the browser.

Sources: [README.md:1-96]()

## Prerequisites and Tools

The web interface method requires several external tools that work together with the web application:

| Tool | Purpose | File Operations |
|------|---------|----------------|
| UEFITool NE | BIOS analysis and file extraction | Extract PE32 sections as `.sct` files |
| IFRExtractor-RS | Convert Setup section to readable format | Generate `.txt` file from Setup `.sct` |
| UEFITool 0.28.0 | BIOS modification and file insertion | Replace extracted sections with modified versions |
| UEFI Editor Web App | GUI-based modification interface | Process uploaded files and generate modifications |

The web application itself runs entirely in the browser and requires no local installation.

Sources: [README.md:8-13]()

## File Extraction Process

The file extraction process creates four specific files that the web application requires:

```mermaid
sequenceDiagram
    participant User
    participant UEFIToolNE as "UEFITool NE"
    participant IFRExtractor as "IFRExtractor-RS"
    participant FileSystem as "File System"
    
    User->>UEFIToolNE: "Drag BIOS file"
    User->>UEFIToolNE: "Search for known setting (Ctrl+F)"
    UEFIToolNE-->>User: "Show Setup/PE32 reference"
    User->>UEFIToolNE: "Extract Setup PE32 as .sct"
    UEFIToolNE->>FileSystem: "Setup.sct file"
    
    User->>IFRExtractor: "Convert Setup.sct with verbose flag"
    IFRExtractor->>FileSystem: "IFR output .txt file"
    
    User->>UEFIToolNE: "Find AMITSE section"
    User->>UEFIToolNE: "Extract AMITSE PE32 as .sct"
    UEFIToolNE->>FileSystem: "AMITSE.sct file"
    
    User->>UEFIToolNE: "Find setupdata section"
    User->>UEFIToolNE: "Extract setupdata body as .bin"
    UEFIToolNE->>FileSystem: "setupdata.bin file"
```

**File Extraction Sequence**

The extraction process produces these four required files:

1. **Setup PE32 Section** (`.sct`) - Contains the main Setup form definitions
2. **IFR Extractor Output** (`.txt`) - Human-readable form structure from Setup section  
3. **AMITSE PE32 Section** (`.sct`) - Contains additional form components and access controls
4. **Setupdata Body** (`.bin`) - Contains the actual UEFI variable storage structure

Sources: [README.md:15-45]()

## Web Interface Upload and Processing

Once the files are extracted, the web application handles the upload and processing workflow:

```mermaid
flowchart TD
    A["User selects files in FileUploads"] --> B["File validation by name patterns"]
    B --> C{"All 4 files valid?"}
    C -->|No| D["Show error indicators"]
    C -->|Yes| E["hexWorker processes binary files"]
    E --> F["Text file read directly"]
    F --> G["parseData function called"]
    G --> H["Structured Data object created"]
    H --> I["FormUi component renders interface"]
    
    D --> A
```

**File Upload and Processing Flow**

The `FileUploads` component manages this process through several key mechanisms:

### File Validation
The component validates files based on naming patterns:
- Setup SCT: Must contain "setup" and end with ".sct"
- IFR TXT: Must contain "ifr" and end with ".txt"  
- AMITSE SCT: Must contain "amitse" and end with ".sct"
- Setupdata BIN: Must contain "setupdata" and end with ".bin"

### Binary File Processing
Binary files (`.sct` and `.bin`) are processed by the `hexWorker` web worker, which converts them to hexadecimal strings for parsing. The worker operates asynchronously to avoid blocking the UI.

### Data Parsing
Once all files are loaded, the `parseData` function processes the combined file contents into a structured `Data` object that contains forms, variables, suppressions, and menu information.

Sources: [src/components/FileUploads/FileUploads.tsx:36-86](), [src/components/scripts/hexWorker.ts:1-7]()

## Form Interface and Modification

The `FormUi` component provides the main interface for viewing and modifying UEFI settings:

```mermaid
graph TD
    A["FormUi Component"] --> B["Navigation between forms"]
    A --> C["TableRow components for each setting"]
    A --> D["SearchUi for finding settings"]
    
    C --> E["Access Level modification"]
    C --> F["Failsafe value modification"]  
    C --> G["Optimal value modification"]
    C --> H["Suppress If toggles"]
    
    E --> I["validateByteInput validation"]
    F --> I
    G --> I
    
    H --> J["SuppressionChip components"]
    J --> K["Toggle suppression.active state"]
```

**FormUi Component Structure**

### Key Interface Elements

| Element | Purpose | Data Binding |
|---------|---------|--------------|
| **Access Level** | Controls setting visibility (typically "05" for visible) | `child.accessLevel` |
| **Failsafe** | Default value used during BIOS reset | `child.failsafe` |
| **Optimal** | Recommended optimal value | `child.optimal` |
| **Suppress If** | Conditional visibility toggles | `suppression.active` |

### Navigation Features
- **Form References**: Clickable dotted underlined text that navigates between forms
- **Menu System**: Top-level form mapping that can be customized for different UEFI implementations
- **Search Interface**: Global search across all forms and settings

### Setting Types
The interface displays different setting types with appropriate information:
- **OneOf**: Multiple choice settings with option values
- **Numeric**: Numeric settings with min/max/step values  
- **CheckBox**: Boolean settings with enabled/disabled states
- **Ref**: Navigation links to other forms

Sources: [src/components/FormUi/FormUi.tsx:287-391](), [src/components/FormUi/FormUi.tsx:61-278]()

## Modification Workflow

The modification process uses React state management with immer for immutable updates:

```mermaid
sequenceDiagram
    participant User
    participant TableRow as "TableRow Component"
    participant State as "Data State (use-immer)"
    participant Validation as "validateByteInput"
    
    User->>TableRow: "Modify access level"
    TableRow->>Validation: "Validate hex input"
    Validation-->>TableRow: "Validation result"
    TableRow->>State: "setData draft update"
    State->>TableRow: "Re-render with new value"
    
    User->>TableRow: "Toggle suppression"
    TableRow->>State: "Update suppression.active"
    State->>TableRow: "Re-render suppression chip"
```

**Setting Modification Sequence**

### Visibility Control Methods

The interface provides two primary methods for making hidden settings visible:

1. **Access Level Modification**: Change the access level value (typically to "05") to make settings visible
2. **Suppression Removal**: Disable `Suppress If` conditions that hide settings when active

### Best Practices
- Ensure parent forms are visible before modifying child settings
- Use navigation to verify the form hierarchy  
- Try one visibility method at a time to avoid conflicts
- Validate that modifications take effect in the target UEFI

Sources: [src/components/FormUi/FormUi.tsx:142-156](), [src/components/FormUi/FormUi.tsx:24-50]()

## Download and BIOS Integration

After making modifications, the final step involves downloading the modified files and integrating them back into the BIOS:

```mermaid
flowchart TD
    A["User clicks Download UEFI Files"] --> B["downloadModifiedFiles function"]
    B --> C["Apply modifications to binary data"]
    C --> D["Generate changelog"]
    D --> E["Package modified files"]
    E --> F["Browser download"]
    
    F --> G["User opens UEFITool 0.28.0"]
    G --> H["Search for File GUIDs from UEFITool NE"]
    H --> I["Replace sections: as is → as is, body → body"]
    I --> J["Save modified BIOS"]
    J --> K["Flash to system"]
```

**Download and Integration Process**

### File Replacement Mapping
The modified files must be inserted back into the BIOS using the correct replacement method:

| Original Extraction | File Type | Replacement Method |
|-------------------|-----------|-------------------|
| PE32 image section as is | `.sct` → `.sct` | Replace as is |
| setupdata body | `.bin` → `.bin` | Replace body |

### Integration Steps
1. **Download**: Web app generates modified files with changelog
2. **GUID Lookup**: Use UEFITool NE to copy File GUIDs for locating sections
3. **Section Location**: Use GUIDs to find corresponding sections in UEFITool 0.28.0
4. **File Replacement**: Replace extracted sections with modified versions
5. **BIOS Save**: Save the modified BIOS image
6. **Flashing**: Flash the modified BIOS to the target system

### Safety Considerations
- Verify BIOS version matches the extracted files
- Test modifications on non-critical systems first
- Ensure BIOS recovery options are available
- Document changes for potential rollback

Sources: [README.md:76-96]()

---

# Page: Command-Line Method (setup_var_cv)

# Command-Line Method (setup_var_cv)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yaml](.github/workflows/deploy.yaml)
- [README.md](README.md)
- [src/components/scripts/hexWorker.ts](src/components/scripts/hexWorker.ts)

</details>



This document covers the alternative command-line approach to modifying UEFI settings using the `setup_var_cv` method with a modded GRUB shell. This method allows direct manipulation of UEFI variables without requiring BIOS flashing, making it safer than the comprehensive GUI modification approach.

For the web-based GUI method that requires BIOS modification and flashing, see [Web Interface Method](#2.1). For technical details about IFR data formatting, see [Tools and Utilities](#6.1).

## Method Overview

The `setup_var_cv` method provides a safer alternative to BIOS modification by directly accessing and modifying UEFI variables at runtime through a bootable modded GRUB shell environment.

### setup_var_cv vs Web Interface Comparison

```mermaid
graph TD
    Goal["Modify Hidden UEFI Settings"]
    
    Goal --> WebMethod["Web Interface Method"]
    Goal --> CLIMethod["setup_var_cv Method"]
    
    WebMethod --> ExtractFour["Extract 4 Files"]
    ExtractFour --> WebGUI["Upload to Web Interface"]
    WebGUI --> ModifyGUI["Modify via GUI"]
    ModifyGUI --> FlashBIOS["Flash Modified BIOS"]
    FlashBIOS --> Permanent["Permanent Changes"]
    
    CLIMethod --> ExtractIFR["Extract IFR Data Only"]
    ExtractIFR --> BootShell["Boot Modded GRUB Shell"]
    BootShell --> RunCommands["Execute setup_var_cv Commands"]
    RunCommands --> DirectMod["Direct Variable Modification"]
    DirectMod --> Temporary["Runtime Changes"]
    
    style CLIMethod fill:#f9f9f9
    style WebMethod fill:#f0f0f0
    style FlashBIOS fill:#ffe6e6
    style DirectMod fill:#e6ffe6
```

**Sources:** [README.md:103-186]()

## Prerequisites and Setup

### Required Tools

| Tool | Purpose | Notes |
|------|---------|-------|
| UEFITool NE | BIOS file analysis | For locating Setup sections |
| IFRExtractor-RS | IFR data extraction | Convert Setup section to readable format |
| datasone's modded shell | Runtime UEFI access | Renamed to `BOOTX64.EFI` |
| IFR-Formatter.js | Optional formatting | Simplifies IFR output parsing |

### USB Drive Preparation

The modded GRUB shell must be set up as a bootable UEFI environment:

```mermaid
graph LR
    USB["FAT32 USB Drive"] --> EFI["EFI/"]
    EFI --> BOOT["BOOT/"]
    BOOT --> BOOTX64["BOOTX64.EFI"]
    
    ModdedShell["datasone's modded shell"] --> RenameOp["Rename Operation"]
    RenameShell["grub-shell.efi → BOOTX64.EFI"]
    RenameOp --> BOOTX64
```

**Sources:** [README.md:107-109]()

### BIOS Version Compatibility

Critical requirement: Use the **exact same BIOS version** currently installed on the target system. UEFI structures change between versions, making cross-version modifications unreliable.

**Sources:** [README.md:111-113]()

## IFR Data Extraction Process

### Extraction Workflow

```mermaid
sequenceDiagram
    participant User
    participant UEFITool as "UEFITool NE"
    participant Setup as "Setup PE32 Section"
    participant IFRExtractor as "IFRExtractor-RS"
    participant Output as "IFR Text Output"
    
    User->>UEFITool: "Load BIOS file"
    User->>UEFITool: "Search for known setting"
    UEFITool-->>Setup: "Locate Setup/PE32 section"
    User->>Setup: "Extract as .sct file"
    User->>IFRExtractor: "ifrextractor.exe Setup.sct verbose"
    IFRExtractor-->>Output: "Generate readable IFR data"
```

**Sources:** [README.md:17-34]()

### IFR Data Structure Analysis

The extracted IFR data contains structured information about UEFI settings:

```mermaid
graph TD
    IFROutput["IFR Extractor Output"]
    
    IFROutput --> OneOf["OneOf Definition"]
    OneOf --> Prompt["Prompt: Setting Name"]
    OneOf --> VarStoreId["VarStoreId: 0x2"]
    OneOf --> VarOffset["VarOffset: 0x14"]
    OneOf --> Size["Size: 8 bits"]
    
    OneOf --> Options["OneOfOption Entries"]
    Options --> Auto["Auto: Value 2"]
    Options --> Enabled["Enabled: Value 1"] 
    Options --> Disabled["Disabled: Value 0"]
    
    IFROutput --> VarStore["VarStore Definition"]
    VarStore --> StoreName["Name: CpuSetup"]
    VarStore --> StoreId["VarStoreId: 0x2"]
```

**Sources:** [README.md:121-138]()

## Command Syntax and Operations

### setup_var_cv Command Structure

The `setup_var_cv` command follows a specific syntax pattern for reading and writing UEFI variables:

| Operation | Syntax | Example |
|-----------|--------|---------|
| **Read** | `setup_var_cv VarStoreName VarOffset Size` | `setup_var_cv CpuSetup 0x14 0x1` |
| **Write** | `setup_var_cv VarStoreName VarOffset Size Value` | `setup_var_cv CpuSetup 0x14 0x1 0x0` |

### Data Conversion Requirements

```mermaid
graph LR
    IFRRaw["IFR Raw Data"]
    
    IFRRaw --> SizeBits["Size: 8 bits decimal"]
    SizeBits --> SizeBytes["Size: 0x1 hex bytes"]
    
    IFRRaw --> ValueDec["Value: 2 decimal"]
    ValueDec --> ValueHex["Value: 0x2 hex"]
    
    IFRRaw --> OffsetHex["VarOffset: 0x14 hex"]
    OffsetHex --> DirectUse["Direct use in command"]
```

**Sources:** [README.md:131-132]()

### Command Execution Workflow

```mermaid
stateDiagram-v2
    [*] --> BootUSB: "Boot from USB drive"
    BootUSB --> GRUBShell: "Enter modded GRUB shell"
    GRUBShell --> ReadCurrent: "Read current values"
    ReadCurrent --> VerifyOperation: "Verify read operation"
    VerifyOperation --> WriteNew: "Write new values"
    WriteNew --> VerifyWrite: "Verify write operation"
    VerifyWrite --> Reboot: "Execute reboot command"
    Reboot --> [*]: "System restart with changes"
    
    VerifyOperation --> Emergency: "If unexpected values"
    Emergency --> ForceShutdown: "Force shutdown"
    ForceShutdown --> ResetCMOS: "Reset CMOS"
    ResetCMOS --> [*]: "Restore defaults"
```

**Sources:** [README.md:149-185]()

## Practical Example

### IFR-Formatter.js Integration

The optional `IFR-Formatter.js` tool simplifies the conversion process by automatically formatting IFR data into a more readable format:

```mermaid
graph TD
    RawIFR["Raw IFR Output"]
    Formatter["IFR-Formatter.js"]
    NodeJS["node.exe"]
    FormattedOutput["Formatted Output"]
    
    RawIFR --> Formatter
    NodeJS --> Formatter
    Formatter --> FormattedOutput
    
    FormattedOutput --> ReadableFormat["Intel C-State | VarStore: CpuSetup | VarOffset: 0x14 | Size: 0x1"]
    ReadableFormat --> OptionValues["Auto: 0x2, Enabled: 0x1, Disabled: 0x0"]
```

**Sources:** [README.md:115-147]()

### Complete Command Example

Based on the IFR data analysis, here's a complete example of disabling Intel C-State:

1. **Read current value:** `setup_var_cv CpuSetup 0x14 0x1`
2. **Write disabled value:** `setup_var_cv CpuSetup 0x14 0x1 0x0`
3. **Verify change:** `setup_var_cv CpuSetup 0x14 0x1`
4. **Exit and reboot:** `reboot`

**Sources:** [README.md:154-177]()

## Safety Considerations and Troubleshooting

### Boot Configuration Requirements

Before using the modded shell, specific UEFI settings must be configured:
- Disable `Secure Boot`
- Disable `CSM` (Compatibility Support Module)
- Boot in UEFI mode (not Legacy)

### Emergency Recovery Procedures

If unexpected behavior occurs during variable modification:
1. Force shutdown the system
2. Reset CMOS to restore default settings
3. Verify system stability before retrying

### Multiple Setup VarStores

For systems with multiple `Setup` VarStores, verification is required to ensure correct offset mapping. The [legacy commands](https://github.com/datasone/grub-mod-setup_var#legacy-commands) provide workarounds for complex scenarios.

**Sources:** [README.md:117-185]()

---

# Page: File Upload and Validation

# File Upload and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yaml](.github/workflows/deploy.yaml)
- [README.md](README.md)
- [src/components/FileUploads/FileUploads.tsx](src/components/FileUploads/FileUploads.tsx)
- [src/components/scripts/hexWorker.ts](src/components/scripts/hexWorker.ts)

</details>



This document explains the file upload system in the UEFI Editor web interface, including the four required files, validation mechanisms, and the processing pipeline that converts uploaded files into structured data for editing.

For information about the actual extraction process from BIOS images, see [Web Interface Method](#2.1). For details about the data processing after upload, see [Data Processing Pipeline](#3.1).

## Required Files Overview

The UEFI Editor requires exactly four files to function properly, each serving a specific purpose in the UEFI modification workflow:

| File Type | Purpose | Extraction Method | File Extension |
|-----------|---------|-------------------|----------------|
| Setup SCT | Contains UEFI form structure and binary data | Extract PE32 image section "as is" from Setup | `.sct` |
| IFR TXT | Human-readable form definitions and settings | Generated from Setup SCT using IFRExtractor-RS | `.txt` |
| AMITSE SCT | Contains AMITSE module binary data | Extract PE32 image section "as is" from AMITSE | `.sct` |
| Setupdata BIN | Contains current UEFI variable values | Extract setupdata "as body" | `.bin` |

### File Relationships

```mermaid
graph TD
    BIOS["BIOS Image File"] --> UEFITool["UEFITool NE"]
    UEFITool --> SetupSection["Setup/PE32 Section"]
    UEFITool --> AMITSESection["AMITSE/PE32 Section"] 
    UEFITool --> SetupdataSection["setupdata Section"]
    
    SetupSection --> SetupSCT["Setup SCT File"]
    AMITSESection --> AMITSESCT["AMITSE SCT File"]
    SetupdataSection --> SetupdataBIN["Setupdata BIN File"]
    
    SetupSCT --> IFRExtractor["IFRExtractor-RS"]
    IFRExtractor --> IFRTXT["IFR TXT File"]
    
    SetupSCT --> FileUploads["FileUploads Component"]
    IFRTXT --> FileUploads
    AMITSESCT --> FileUploads
    SetupdataBIN --> FileUploads
    
    FileUploads --> parseData["parseData Function"]
```

Sources: [README.md:15-46](), [src/components/FileUploads/FileUploads.tsx:10-28]()

## File Upload Interface

The upload interface is implemented in the `FileUploads` component and provides four distinct file input fields with specific validation rules.

### Component Structure

```mermaid
graph TB
    FileUploads["FileUploads Component"] --> FileInput1["Setup SCT Input"]
    FileUploads --> FileInput2["IFR TXT Input"]
    FileUploads --> FileInput3["AMITSE SCT Input"] 
    FileUploads --> FileInput4["Setupdata BIN Input"]
    
    FileInput1 --> Validation1["Filename contains 'setup' + '.sct' extension"]
    FileInput2 --> Validation2["Filename contains 'ifr' + '.txt' extension"]
    FileInput3 --> Validation3["Filename contains 'amitse' + '.sct' extension"]
    FileInput4 --> Validation4["Filename contains 'setupdata' + '.bin' extension"]
    
    Validation1 --> FileContainer1["setupSctContainer"]
    Validation2 --> FileContainer2["setupTxtContainer"]
    Validation3 --> FileContainer3["amitseSctContainer"]
    Validation4 --> FileContainer4["setupdataBinContainer"]
    
    FileContainer1 --> ProcessingCheck["All Files Valid Check"]
    FileContainer2 --> ProcessingCheck
    FileContainer3 --> ProcessingCheck
    FileContainer4 --> ProcessingCheck
    
    ProcessingCheck --> hexWorker["hexWorker Processing"]
    ProcessingCheck --> parseData["parseData Function"]
```

Sources: [src/components/FileUploads/FileUploads.tsx:105-195]()

### FileContainer Interface

Each uploaded file is wrapped in a `FileContainer` structure that tracks validation state:

```typescript
interface FileContainer {
  file?: File;
  textContent?: string;
  isWrongFile: boolean;
}
```

The `Files` interface aggregates all four containers, while `PopulatedFiles` ensures all containers have required fields populated before processing.

Sources: [src/components/FileUploads/FileUploads.tsx:24-28](), [src/components/FileUploads/FileUploads.tsx:17-22]()

## Validation Process

### Filename Validation

Each file input performs real-time validation based on filename patterns:

| File Type | Validation Rule | Error Condition |
|-----------|----------------|-----------------|
| Setup SCT | `name.includes("setup") && name.endsWith(".sct")` | Missing "setup" in filename or wrong extension |
| IFR TXT | `name.includes("ifr") && name.endsWith(".txt")` | Missing "ifr" in filename or wrong extension |
| AMITSE SCT | `name.includes("amitse") && name.endsWith(".sct")` | Missing "amitse" in filename or wrong extension |
| Setupdata BIN | `name.includes("setupdata") && name.endsWith(".bin")` | Missing "setupdata" in filename or wrong extension |

### Validation Flow

```mermaid
sequenceDiagram
    participant User
    participant FileInput
    participant FileUploads
    participant ValidationLogic
    participant FileContainer
    
    User->>FileInput: "Select file"
    FileInput->>FileUploads: "onChange(file)"
    FileUploads->>ValidationLogic: "Check filename pattern"
    
    alt Valid filename
        ValidationLogic->>FileContainer: "isWrongFile: false"
        FileContainer->>FileInput: "Display normal state"
    else Invalid filename
        ValidationLogic->>FileContainer: "isWrongFile: true"
        FileContainer->>FileInput: "Display error state"
    end
    
    FileUploads->>FileUploads: "Check all files valid"
    
    alt All files valid and uploaded
        FileUploads->>FileUploads: "Trigger processing"
    else Missing or invalid files
        FileUploads->>User: "Wait for more files"
    end
```

Sources: [src/components/FileUploads/FileUploads.tsx:113-147](), [src/components/FileUploads/FileUploads.tsx:156-193]()

## File Processing Pipeline

Once all four files pass validation, the system processes them through a two-stage pipeline:

### Stage 1: Binary File Conversion

Binary files (SCT and BIN) are processed using a Web Worker to convert them to hexadecimal strings:

```mermaid
graph LR
    SetupSCT["Setup SCT File"] --> hexWorker1["hexWorker Instance 1"]
    AMITSESCT["AMITSE SCT File"] --> hexWorker2["hexWorker Instance 2"] 
    SetupdataBIN["Setupdata BIN File"] --> hexWorker3["hexWorker Instance 3"]
    
    hexWorker1 --> HexString1["Hex String 1"]
    hexWorker2 --> HexString2["Hex String 2"]
    hexWorker3 --> HexString3["Hex String 3"]
    
    IFRTXT["IFR TXT File"] --> TextContent["Text Content"]
    
    HexString1 --> TextContentUpdate["Update textContent"]
    HexString2 --> TextContentUpdate
    HexString3 --> TextContentUpdate
    TextContent --> TextContentUpdate
```

The `hexWorker` converts binary data to uppercase hexadecimal strings without spaces using the formula:
```typescript
[...new Uint8Array(await e.data.arrayBuffer())]
  .map((x) => x.toString(16).toUpperCase().padStart(2, "0"))
  .join("")
```

Sources: [src/components/FileUploads/FileUploads.tsx:57-79](), [src/components/scripts/hexWorker.ts:1-7]()

### Stage 2: Data Parsing

After all files have their `textContent` populated, the system calls `parseData` to generate the structured `Data` object:

```mermaid
graph TB
    PopulatedFiles["PopulatedFiles Interface"] --> parseData["parseData Function"]
    
    parseData --> FormParsing["Parse IFR TXT for Forms"]
    parseData --> BinaryAnalysis["Analyze SCT/BIN hex data"]
    parseData --> VarStoreMapping["Map VarStores to data"]
    parseData --> SuppressionDetection["Detect Suppress If conditions"]
    
    FormParsing --> DataObject["Data Object"]
    BinaryAnalysis --> DataObject
    VarStoreMapping --> DataObject
    SuppressionDetection --> DataObject
    
    DataObject --> setData["setData(data)"]
    setData --> UIUpdate["Update React UI"]
```

Sources: [src/components/FileUploads/FileUploads.tsx:81-84](), [src/components/FileUploads/FileUploads.tsx:5]()

### Processing State Management

The component uses a `LoadingOverlay` to indicate processing status and prevents user interaction during file conversion and parsing:

```mermaid
stateDiagram-v2
    [*] --> WaitingForFiles: "Initial state"
    WaitingForFiles --> ValidatingFiles: "File uploaded"
    ValidatingFiles --> WaitingForFiles: "Invalid file"
    ValidatingFiles --> ProcessingFiles: "All 4 files valid"
    ProcessingFiles --> ConvertingBinary: "Start hexWorker"
    ConvertingBinary --> ParsingData: "All conversions complete"
    ParsingData --> Complete: "parseData returns"
    Complete --> [*]: "UI updated"
    
    note right of ProcessingFiles
        LoadingOverlay visible
        User input disabled
    end note
```

Sources: [src/components/FileUploads/FileUploads.tsx:90-104](), [src/components/FileUploads/FileUploads.tsx:41-86]()

## Error Handling and Troubleshooting

### Common Upload Issues

| Issue | Symptoms | Solution |
|-------|----------|----------|
| Wrong file extension | Red error state on input | Rename file to include required keywords and extension |
| Missing keyword in filename | Red error state on input | Ensure filename contains "setup", "ifr", "amitse", or "setupdata" |
| Incorrect extraction method | Processing completes but no data shown | Re-extract using correct method ("as is" vs "body") |
| Corrupted files | Processing hangs or fails | Re-extract files from BIOS image |

### Validation Error States

The component displays visual error indicators when files don't meet validation criteria:

```typescript
error={files.setupSctContainer.isWrongFile}
```

Each `FileInput` component shows an error state when `isWrongFile` is true, providing immediate feedback to users about filename requirements.

### Processing Timeouts

If file processing appears to hang, it may indicate:
- Very large files requiring extended processing time
- Corrupted binary data that cannot be properly parsed
- Browser limitations with Web Worker processing

Sources: [src/components/FileUploads/FileUploads.tsx:112](), [src/components/FileUploads/FileUploads.tsx:135]()

---

# Page: Technical Architecture

# Technical Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/App.tsx](src/App.tsx)
- [src/components/Footer/Footer.tsx](src/components/Footer/Footer.tsx)
- [src/components/scripts/scripts.ts](src/components/scripts/scripts.ts)
- [src/components/scripts/types.ts](src/components/scripts/types.ts)

</details>



This document provides a comprehensive overview of the UEFI Editor's technical architecture, covering the system's core components, data flow, and processing pipeline. It explains how the React-based web application processes UEFI binary files and provides an interface for modifying BIOS settings.

For detailed information about specific components and their implementation, see [Component Reference](#4). For data processing specifics, see [Data Processing Pipeline](#3.1). For type definitions and interfaces, see [Type System and Data Structures](#3.2).

## System Overview

The UEFI Editor is a single-page React application built with TypeScript that processes UEFI firmware files through a multi-stage pipeline. The architecture follows a clear separation between data processing, state management, and user interface components.

### High-Level Architecture

```mermaid
graph TB
    subgraph "React Application Layer"
        App["App.tsx"]
        AppShell["AppShell Layout"]
        FileUploads["FileUploads Component"]
        FormUi["FormUi Component"]
        Navigation["Navigation Component"]
        Header["Header Component"]
        Footer["Footer Component"]
    end
    
    subgraph "Data Processing Layer"
        parseData["parseData()"]
        downloadModifiedFiles["downloadModifiedFiles()"]
        hexWorker["hexWorker"]
        validateByteInput["validateByteInput()"]
        calculateJsonChecksum["calculateJsonChecksum()"]
    end
    
    subgraph "State Management"
        useImmer["use-immer"]
        DataState["Data State"]
        FilesState["Files State"]
    end
    
    subgraph "Type System"
        DataTypes["Data Interface"]
        FormTypes["Form Types"]
        SuppressionTypes["Suppression Types"]
        OffsetTypes["Offset Types"]
    end
    
    App --> AppShell
    AppShell --> FileUploads
    AppShell --> FormUi
    AppShell --> Navigation
    AppShell --> Header
    AppShell --> Footer
    
    FileUploads --> parseData
    Footer --> downloadModifiedFiles
    parseData --> hexWorker
    
    App --> useImmer
    useImmer --> DataState
    useImmer --> FilesState
    
    parseData --> DataTypes
    downloadModifiedFiles --> FormTypes
    DataState --> SuppressionTypes
    FilesState --> OffsetTypes
```

**Sources:** [src/App.tsx:1-92](), [src/components/scripts/scripts.ts:1-790](), [src/components/scripts/types.ts:1-117]()

## Data Flow Architecture

The application follows a unidirectional data flow where binary UEFI files are processed into structured data, modified through the UI, and then converted back to binary format for download.

### Core Data Flow Pipeline

```mermaid
flowchart TD
    BinaryFiles["Binary UEFI Files<br/>(4 files required)"]
    hexWorker["hexWorker<br/>(Web Worker)"]
    parseData["parseData()<br/>(scripts.ts)"]
    DataState["Data State<br/>(use-immer)"]
    FormUi["FormUi Component"]
    downloadModifiedFiles["downloadModifiedFiles()<br/>(scripts.ts)"]
    ModifiedFiles["Modified Binary Files<br/>+ Changelog"]
    
    BinaryFiles --> hexWorker
    hexWorker --> parseData
    parseData --> DataState
    DataState --> FormUi
    FormUi --> DataState
    DataState --> downloadModifiedFiles
    downloadModifiedFiles --> ModifiedFiles
    
    subgraph "File Validation"
        IFRVersionCheck["IFR Extractor Version Check"]
        UEFICheck["UEFI Mode Check"]
        VerboseCheck["Verbose Option Check"]
    end
    
    parseData --> IFRVersionCheck
    parseData --> UEFICheck
    parseData --> VerboseCheck
```

**Sources:** [src/components/scripts/scripts.ts:406-789](), [src/components/FileUploads/FileUploads.tsx]()

## State Management Architecture

The application uses React's `use-immer` hook for immutable state management, providing two primary state objects that control the entire application flow.

### State Structure and Flow

```mermaid
graph TD
    subgraph "Application State"
        FilesState["files: Files"]
        DataState["data: Data"]
        CurrentFormIndex["currentFormIndex: number"]
    end
    
    subgraph "Files State Properties"
        setupSctContainer["setupSctContainer"]
        setupTxtContainer["setupTxtContainer"]
        amitseSctContainer["amitseSctContainer"]
        setupdataBinContainer["setupdataBinContainer"]
    end
    
    subgraph "Data State Properties"
        menu["menu: Menu"]
        forms["forms: Forms"]
        varStores["varStores: VarStores"]
        suppressions["suppressions: Suppression[]"]
        version["version: string"]
        hashes["hashes: object"]
    end
    
    subgraph "State Updates"
        setFiles["setFiles (Updater)"]
        setData["setData (Updater)"]
        setCurrentFormIndex["setCurrentFormIndex"]
    end
    
    FilesState --> setupSctContainer
    FilesState --> setupTxtContainer
    FilesState --> amitseSctContainer
    FilesState --> setupdataBinContainer
    
    DataState --> menu
    DataState --> forms
    DataState --> varStores
    DataState --> suppressions
    DataState --> version
    DataState --> hashes
    
    setFiles --> FilesState
    setData --> DataState
    setCurrentFormIndex --> CurrentFormIndex
```

**Sources:** [src/App.tsx:17-26](), [src/components/scripts/types.ts:1-14]()

## Core Processing Functions

The system's data processing is centered around two primary functions that handle the complete lifecycle from raw binary data to modified files.

### Processing Function Architecture

```mermaid
graph TD
    subgraph "parseData Function Flow"
        validateInput["File Validation<br/>- IFR version check<br/>- UEFI mode check<br/>- Verbose option check"]
        parseIFR["IFR Text Parsing<br/>- Form extraction<br/>- VarStore identification<br/>- Suppression detection"]
        crossReference["Cross-Reference Resolution<br/>- Form references<br/>- Menu construction<br/>- Data linking"]
        generateHashes["Hash Generation<br/>- File content hashes<br/>- Offset checksums"]
    end
    
    subgraph "downloadModifiedFiles Function Flow"
        collectChanges["Change Collection<br/>- Access level changes<br/>- Suppression changes<br/>- Menu modifications"]
        applyModifications["Binary Modification<br/>- Setup SCT updates<br/>- AMITSE SCT updates<br/>- Setupdata BIN updates"]
        generateOutput["Output Generation<br/>- Modified binary files<br/>- Changelog creation"]
    end
    
    validateInput --> parseIFR
    parseIFR --> crossReference
    crossReference --> generateHashes
    
    collectChanges --> applyModifications
    applyModifications --> generateOutput
```

**Sources:** [src/components/scripts/scripts.ts:406-789](), [src/components/scripts/scripts.ts:159-376]()

## Type System and Data Structures

The application uses a comprehensive TypeScript type system that models UEFI firmware structures and application state.

### Primary Data Types Hierarchy

| Type | Purpose | Key Properties | Location |
|------|---------|----------------|----------|
| `Data` | Root data structure | `menu`, `forms`, `varStores`, `suppressions`, `hashes` | [types.ts:1-14]() |
| `Form` | UEFI form representation | `name`, `formId`, `children`, `referencedIn` | [types.ts:31-37]() |
| `FormChildren` | Union type for form elements | `RefPrompt`, `NumericPrompt`, `CheckBoxPrompt`, `OneOfPrompt`, `StringPrompt` | [types.ts:59-64]() |
| `Suppression` | Suppression control data | `offset`, `active`, `start`, `end` | [types.ts:16-21]() |
| `Offsets` | Binary offset locations | `accessLevel`, `failsafe`, `optimal`, `pageId` | [types.ts:39-44]() |

### Form Child Type Inheritance

```mermaid
graph TD
    FormChild["FormChild Interface<br/>- name: string<br/>- description: string<br/>- questionId: string<br/>- varStoreId: string<br/>- accessLevel: string | null<br/>- offsets: Offsets | null"]
    
    RefPrompt["RefPrompt<br/>- type: 'Ref'<br/>- formId: string<br/>- pageId: string | null"]
    
    NumericPrompt["NumericPrompt<br/>- type: 'Numeric'<br/>- varOffset: string<br/>- min/max/step: string<br/>- defaults?: Default[]"]
    
    CheckBoxPrompt["CheckBoxPrompt<br/>- type: 'CheckBox'<br/>- varOffset: string<br/>- flags: string<br/>- defaults?: Default[]"]
    
    OneOfPrompt["OneOfPrompt<br/>- type: 'OneOf'<br/>- varOffset: string<br/>- options: array<br/>- defaults?: Default[]"]
    
    StringPrompt["StringPrompt<br/>- type: 'String'"]
    
    FormChild --> RefPrompt
    FormChild --> NumericPrompt
    FormChild --> CheckBoxPrompt
    FormChild --> OneOfPrompt
    FormChild --> StringPrompt
```

**Sources:** [src/components/scripts/types.ts:46-117]()

## Component Architecture and Rendering Logic

The UI follows a conditional rendering pattern where the application displays either the file upload interface or the main editing interface based on the presence of parsed data.

### Component Hierarchy and State Dependencies

```mermaid
graph TD
    App["App Component<br/>- Manages global state<br/>- Conditional rendering"]
    
    subgraph "Data Upload Flow"
        FileUploads["FileUploads Component<br/>- File input handling<br/>- hexWorker integration<br/>- parseData invocation"]
        UsageButtons["Usage Guide Links<br/>- GitHub documentation<br/>- Bug reporting"]
    end
    
    subgraph "Main Application Flow"
        AppShell["AppShell Layout<br/>- Mantine shell component"]
        Navigation["Navigation Component<br/>- Form selection<br/>- Search interface"]
        Header["Header Component<br/>- Form information<br/>- Context display"]
        FormUi["FormUi Component<br/>- Main editing interface<br/>- Table rows for settings"]
        Footer["Footer Component<br/>- Import/export controls<br/>- Bulk operations"]
    end
    
    App --> FileUploads
    App --> UsageButtons
    App --> AppShell
    
    AppShell --> Navigation
    AppShell --> Header
    AppShell --> FormUi
    AppShell --> Footer
    
    FileUploads --> |"parseData() success"| AppShell
```

**Sources:** [src/App.tsx:28-91](), [src/components/Footer/Footer.tsx:16-164]()

## File Processing and Validation

The system implements comprehensive validation and processing for the four required UEFI files, ensuring data integrity and compatibility.

### File Processing Workflow

```mermaid
sequenceDiagram
    participant User
    participant FileUploads
    participant hexWorker
    participant parseData
    participant Validation
    participant StateUpdate
    
    User->>FileUploads: "Upload 4 UEFI files"
    FileUploads->>hexWorker: "Process binary files"
    hexWorker-->>FileUploads: "Return hex strings"
    FileUploads->>parseData: "Parse file contents"
    parseData->>Validation: "Check IFR version"
    parseData->>Validation: "Verify UEFI mode"
    parseData->>Validation: "Validate verbose output"
    Validation-->>parseData: "Validation results"
    parseData-->>StateUpdate: "Structured Data object"
    StateUpdate-->>FileUploads: "State updated"
    FileUploads-->>User: "UI renders main interface"
```

The validation process includes specific checks for IFR Extractor versions (`1.5.1`, `1.6.0`) and ensures the extraction was performed in UEFI mode with verbose output enabled.

**Sources:** [src/components/scripts/scripts.ts:411-435](), [src/components/scripts/scripts.ts:21-22]()

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/scripts/scripts.ts](src/components/scripts/scripts.ts)
- [src/components/scripts/types.ts](src/components/scripts/types.ts)

</details>



The Data Processing Pipeline is the core system responsible for converting raw UEFI firmware files into structured data objects, enabling user modifications, and generating modified firmware files. This pipeline consists of two primary functions: `parseData` for input processing and structure extraction, and `downloadModifiedFiles` for applying modifications and generating output files.

For information about the user interface components that interact with this pipeline, see [Form Interface Components](#4.1). For details about the type definitions used throughout the pipeline, see [Type System and Data Structures](#3.2).

## Pipeline Overview

The data processing pipeline transforms binary UEFI files through several distinct stages to enable structured editing of firmware settings:

```mermaid
flowchart TD
    A["PopulatedFiles Input"] --> B["parseData()"]
    B --> C["Data Structure"]
    C --> D["User Modifications"]
    D --> E["downloadModifiedFiles()"]
    E --> F["Modified Files + Changelog"]
    
    B --> G["File Validation"]
    B --> H["IFR Text Parsing"]
    B --> I["Binary Data Correlation"]
    B --> J["Menu Construction"]
    
    E --> K["Suppression Processing"]
    E --> L["Menu Modification"]
    E --> M["Settings Modification"]
    E --> N["File Generation"]
```

**Sources:** [src/components/scripts/scripts.ts:406-789](), [src/components/scripts/scripts.ts:159-376]()

## Input Processing and Validation

The pipeline begins with the `parseData` function which processes four required files contained in a `PopulatedFiles` object. The validation stage ensures compatibility and proper formatting before proceeding with data extraction.

### File Validation Process

| Validation Check | Purpose | Action on Failure |
|------------------|---------|-------------------|
| IFRExtractor Version | Ensures compatible parser versions (1.5.1, 1.6.0) | Alert and reload |
| Extraction Mode | Verifies UEFI mode extraction | Alert and reload |
| Verbose Format | Confirms detailed opcode information is present | Alert and reload |

```mermaid
graph TD
    A["setupTxt"] --> B["Version Check"]
    B --> C["Mode Check"]
    C --> D["Verbose Check"]
    D --> E["Text Preprocessing"]
    
    F["amitseSct"] --> G["Menu Data"]
    H["setupdataBin"] --> I["Binary Correlation"]
    J["setupSct"] --> K["Available for Modification"]
```

The preprocessing stage includes critical text normalization where line breaks are handled to maintain proper offset calculations:

```typescript
setupTxt = setupTxt.replace(/[\r\n|\n|\r](?!0x[0-9A-F]{3})/g, "<br>");
```

**Sources:** [src/components/scripts/scripts.ts:411-437](), [src/components/scripts/scripts.ts:22]()

## IFR Structure Extraction

The core parsing logic processes the IFR (Internal Forms Representation) text to extract form structures, variable stores, and UI elements. This stage uses regex pattern matching to identify and parse different UEFI opcodes.

### Form Element Processing

```mermaid
graph TD
    A["IFR Text Lines"] --> B["Regex Pattern Matching"]
    B --> C["FormSet Extraction"]
    B --> D["VarStore Extraction"]
    B --> E["Form Extraction"]
    B --> F["Question Element Extraction"]
    
    F --> G["RefPrompt"]
    F --> H["NumericPrompt"]
    F --> I["CheckBoxPrompt"]
    F --> J["OneOfPrompt"]
    F --> K["StringPrompt"]
    
    L["Scope Management"] --> M["SuppressIf Tracking"]
    L --> N["Element Nesting"]
```

The parser maintains a scope stack to track nested elements and properly associate suppressions with their target elements:

| Element Type | Scope Behavior | Additional Processing |
|--------------|----------------|----------------------|
| Form | Creates new scope if has children | Sets current form context |
| SuppressIf | Always creates scope | Tracks suppression boundaries |
| Questions | Creates scope if has defaults/options | Processes question-specific data |

**Sources:** [src/components/scripts/scripts.ts:456-741](), [src/components/scripts/scripts.ts:32-36](), [src/components/scripts/scripts.ts:79-87]()

## Binary Data Correlation

The `getAdditionalData` function correlates parsed IFR elements with their corresponding binary data in the `setupdataBin` file to extract access levels, failsafe values, and optimal values.

### Offset Calculation Process

```mermaid
sequenceDiagram
    participant Parser as "IFR Parser"
    participant Correlator as "getAdditionalData()"
    participant Binary as "setupdataBin"
    
    Parser->>Correlator: Question bytes pattern
    Correlator->>Binary: Execute regex search
    Binary-->>Correlator: Match with index
    Correlator->>Correlator: Calculate offsets
    Correlator-->>Parser: Return data + offsets
```

The correlation uses a complex regex pattern that matches specific byte sequences to locate the corresponding data in the binary file:

```typescript
const regex = new RegExp(
  byteArray[6] + byteArray[7] + ".{20}(....).{4}(..).{6}" +
  byteArray[4] + byteArray[5] + ".{52}" +
  byteArray[2] + byteArray[3] + ".{4}(..)(..)",
  "g"
);
```

**Sources:** [src/components/scripts/scripts.ts:89-148](), [src/components/scripts/scripts.ts:71-73]()

## Menu Construction and Assembly

The final parsing stage constructs the menu structure by correlating form IDs from the `amitseSct` binary with the parsed form definitions. This creates the navigational structure visible in the UI.

### Menu Assembly Process

```mermaid
graph TD
    A["formSetId from IFR"] --> B["amitseSct Binary Search"]
    B --> C["Extract Form References"]
    C --> D["Convert Endianness"]
    D --> E["Match with Form Definitions"]
    E --> F["Build Menu Array"]
    
    G["Reference Tracking"] --> H["Cross-Reference Forms"]
    H --> I["Populate referencedIn Arrays"]
```

The menu construction handles little-endian byte order conversion and filters out invalid references:

| Step | Operation | Purpose |
|------|-----------|---------|
| Pattern Search | `formSetId + "(.{4})"` | Find form references in binary |
| Endian Conversion | `match[1].slice(2) + match[1].slice(0, 2)` | Correct byte order |
| Offset Calculation | `(match.index + formSetId.length) / 2` | Determine modification position |

**Sources:** [src/components/scripts/scripts.ts:749-771](), [src/components/scripts/scripts.ts:75-77]()

## Modification Application Pipeline

The `downloadModifiedFiles` function applies user modifications by processing three types of changes: suppression modifications, menu rearrangements, and setting value changes.

### Modification Processing Flow

```mermaid
flowchart TD
    A["Data + PopulatedFiles"] --> B["Initialize Modification Tracking"]
    B --> C["Process Suppressions"]
    C --> D["Process Menu Changes"]
    D --> E["Process Setting Changes"]
    E --> F["Generate Modified Files"]
    F --> G["Create Changelog"]
    
    C --> H["Setup.sct Modifications"]
    D --> I["AMITSE.sct Modifications"]
    E --> J["setupdata.bin Modifications"]
    
    H --> K["Track wasSetupSctModified"]
    I --> L["Track wasAmitseSctModified"]
    J --> M["Track wasSetupdataBinModified"]
```

### Suppression Processing Logic

Suppression modifications involve moving opcode bytes to different positions within the binary file. The system tracks offset adjustments to maintain consistency across multiple suppressions:

```mermaid
graph TD
    A["Inactive Suppression"] --> B["Validate End Opcode"]
    B --> C["Remove End Opcode '2902'"]
    C --> D["Insert at Start Position"]
    D --> E["Update Other Suppressions"]
    E --> F["Adjust Offset References"]
```

**Sources:** [src/components/scripts/scripts.ts:159-229](), [src/components/scripts/scripts.ts:62-73]()

## File Generation and Output

The final stage generates modified binary files using the `getUint8Array` function to convert hex strings back to binary format, and creates a comprehensive changelog documenting all modifications.

### Output File Generation

| File Type | Modification Type | Change Tracking |
|-----------|-------------------|-----------------|
| Setup.sct | Suppression changes | Suppression offset and status |
| AMITSE.sct | Menu reordering | Form ID changes with names |
| setupdata.bin | Setting values | Access level, failsafe, optimal changes |

The changelog generation provides detailed modification tracking with before/after values and descriptive context for each change.

```mermaid
graph TD
    A["Modified Hex Strings"] --> B["getUint8Array()"]
    B --> C["Uint8Array Creation"]
    C --> D["Blob Generation"]
    D --> E["File Download via saveAs()"]
    
    F["Change Tracking"] --> G["Format Changelog"]
    G --> H["Save changelog.txt"]
```

**Sources:** [src/components/scripts/scripts.ts:331-375](), [src/components/scripts/scripts.ts:150-157]()

## Data Structure Assembly

The complete pipeline culminates in the creation of a `Data` object containing all parsed information, cross-references, and integrity hashes for validation purposes.

### Final Data Object Structure

```mermaid
graph TD
    A["Data Object"] --> B["menu: Menu[]"]
    A --> C["forms: Forms[]"]
    A --> D["varStores: VarStores[]"]
    A --> E["suppressions: Suppression[]"]
    A --> F["version: string"]
    A --> G["hashes: object"]
    
    G --> H["setupTxt hash"]
    G --> I["setupSct hash"]
    G --> J["amitseSct hash"]
    G --> K["setupdataBin hash"]
    G --> L["offsetChecksum"]
```

The integrity system uses SHA-256 hashing for each input file and creates an offset checksum using the `calculateJsonChecksum` function to detect structural changes that could invalidate the parsed data.

**Sources:** [src/components/scripts/scripts.ts:773-788](), [src/components/scripts/scripts.ts:38-60](), [src/components/scripts/types.ts:1-14]()

---

# Page: Type System and Data Structures

# Type System and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/scripts/scripts.ts](src/components/scripts/scripts.ts)
- [src/components/scripts/types.ts](src/components/scripts/types.ts)

</details>



This document describes the TypeScript type system and core data structures used throughout the UEFI Editor application. These types define how UEFI form data is represented, parsed, and manipulated within the system. For information about how these types are processed and transformed, see the Data Processing Pipeline ([3.1](#3.1)). For component-level usage of these types, see the Component Reference ([4](#4)).

## Core Data Structure

The UEFI Editor uses a strongly typed system centered around the `Data` interface, which serves as the root container for all parsed UEFI information.

### Data Interface Hierarchy

```mermaid
graph TB
    Data["Data"] --> Menu["Menu[]"]
    Data --> Forms["Forms[]"] 
    Data --> VarStores["VarStores[]"]
    Data --> Suppressions["Suppression[]"]
    Data --> Version["version: string"]
    Data --> Hashes["hashes"]
    
    Hashes --> SetupTxt["setupTxt: string"]
    Hashes --> SetupSct["setupSct: string"] 
    Hashes --> AmitseSct["amitseSct: string"]
    Hashes --> SetupdataBin["setupdataBin: string"]
    Hashes --> OffsetChecksum["offsetChecksum: string"]
    
    Menu --> MenuItem["{ name, formId, offset }"]
    Forms --> Form["Form"]
    VarStores --> VarStore["{ varStoreId, size, name }"]
    Suppressions --> Suppression["Suppression"]
```

Sources: [src/components/scripts/types.ts:1-14]()

The `Data` interface represents the complete parsed state of a UEFI configuration, containing all menus, forms, variable stores, and suppression information extracted from the uploaded files.

| Property | Type | Purpose |
|----------|------|---------|
| `menu` | `Menu` | Menu structure extracted from AMITSE PE32 section |
| `forms` | `Forms` | All forms containing configuration options |
| `varStores` | `VarStores` | Variable storage definitions |
| `suppressions` | `Suppression[]` | Conditional visibility rules |
| `version` | `string` | UEFI Editor version used for parsing |
| `hashes` | `object` | SHA256 checksums for file integrity |

Sources: [src/components/scripts/types.ts:1-14]()

## Form System Types

The form system uses a hierarchical type structure to represent different kinds of UEFI configuration elements.

### Form Structure

```mermaid
graph TB
    Form["Form"] --> Name["name: string"]
    Form --> Type["type: 'Form'"]
    Form --> FormId["formId: string"]
    Form --> ReferencedIn["referencedIn: string[]"]
    Form --> Children["children: FormChildren[]"]
    
    Children --> RefPrompt["RefPrompt"]
    Children --> NumericPrompt["NumericPrompt"]
    Children --> CheckBoxPrompt["CheckBoxPrompt"] 
    Children --> OneOfPrompt["OneOfPrompt"]
    Children --> StringPrompt["StringPrompt"]
    
    RefPrompt --> FormChild["extends FormChild"]
    NumericPrompt --> FormChild
    CheckBoxPrompt --> FormChild
    OneOfPrompt --> FormChild
    StringPrompt --> FormChild
```

Sources: [src/components/scripts/types.ts:29-37](), [src/components/scripts/types.ts:59-64]()

### FormChild Base Interface

All form elements inherit from the `FormChild` base interface, which provides common properties:

| Property | Type | Purpose |
|----------|------|---------|
| `name` | `string` | Display name of the form element |
| `description` | `string` | Help text or description |
| `questionId` | `string` | Unique identifier for the question |
| `varStoreId` | `string` | Reference to variable store |
| `varStoreName` | `string?` | Human-readable variable store name |
| `accessLevel` | `string \| null` | Access control level |
| `failsafe` | `string \| null` | Failsafe default value |
| `optimal` | `string \| null` | Optimal default value |
| `offsets` | `Offsets \| null` | Memory offset information |
| `suppressIf` | `string[]?` | Conditional suppression rules |

Sources: [src/components/scripts/types.ts:46-57]()

### Specialized Form Elements

#### RefPrompt
References to other forms within the UEFI interface.

```typescript
interface RefPrompt extends FormChild {
  type: "Ref";
  formId: string;
  pageId: string | null;
}
```

Sources: [src/components/scripts/types.ts:66-70]()

#### NumericPrompt  
Numeric input fields with validation constraints.

```typescript
interface NumericPrompt extends FormChild {
  type: "Numeric";
  varOffset: string;
  size: string;
  min: string;
  max: string;
  step: string;
  defaults?: Default[];
}
```

Sources: [src/components/scripts/types.ts:72-80]()

#### CheckBoxPrompt
Boolean toggle controls.

```typescript
interface CheckBoxPrompt extends FormChild {
  type: "CheckBox";
  varOffset: string;
  flags: string;
  defaults?: Default[];
}
```

Sources: [src/components/scripts/types.ts:82-87]()

#### OneOfPrompt
Single-selection dropdown controls with predefined options.

```typescript
interface OneOfPrompt extends FormChild {
  type: "OneOf";
  varOffset: string;
  size: string;
  options: { option: string; value: string }[];
  defaults?: Default[];
}
```

Sources: [src/components/scripts/types.ts:89-95]()

## Supporting Type Definitions

### Offsets Interface
Defines memory locations for data modification operations.

```mermaid
graph LR
    Offsets["Offsets"] --> AccessLevel["accessLevel: string"]
    Offsets --> Failsafe["failsafe: string"]
    Offsets --> Optimal["optimal: string"]
    Offsets --> PageId["pageId?: string"]
```

Sources: [src/components/scripts/types.ts:39-44]()

### Suppression Interface
Controls conditional visibility of form elements.

| Property | Type | Purpose |
|----------|------|---------|
| `offset` | `string` | Memory offset of suppression rule |
| `active` | `boolean` | Whether suppression is currently active |
| `start` | `string` | Start offset of suppressed content |
| `end` | `string` | End offset of suppressed content |

Sources: [src/components/scripts/types.ts:16-21]()

### VarStores Type
Array of variable store definitions that map to UEFI variable storage.

```typescript
type VarStores = {
  varStoreId: string;
  size: string;
  name: string;
}[];
```

Sources: [src/components/scripts/types.ts:101-105]()

## Type Usage in Data Processing

### Parsing Integration
The type system integrates directly with the parsing functions in `scripts.ts`. The `parseData` function constructs these types from raw UEFI data:

```mermaid
graph TB
    ParseData["parseData()"] --> DataCreation["Data object creation"]
    DataCreation --> MenuExtraction["Menu extraction from amitseSct"]
    DataCreation --> FormParsing["Form parsing from setupTxt"]
    DataCreation --> VarStoreExtraction["VarStore extraction"]
    DataCreation --> SuppressionDetection["Suppression detection"]
    
    MenuExtraction --> MenuType["Menu type"]
    FormParsing --> FormsType["Forms type"]
    VarStoreExtraction --> VarStoresType["VarStores type"]
    SuppressionDetection --> SuppressionType["Suppression[] type"]
```

Sources: [src/components/scripts/scripts.ts:406-789]()

### Runtime Type Guards
The system uses discriminated unions with the `type` field to enable type-safe operations:

```mermaid
graph TB
    FormChildren["FormChildren union"] --> TypeGuard["type field discrimination"]
    TypeGuard --> RefBranch["type: 'Ref'"]
    TypeGuard --> NumericBranch["type: 'Numeric'"]
    TypeGuard --> CheckBoxBranch["type: 'CheckBox'"]
    TypeGuard --> OneOfBranch["type: 'OneOf'"]
    TypeGuard --> StringBranch["type: 'String'"]
    
    RefBranch --> RefProcessing["RefPrompt processing"]
    NumericBranch --> NumericProcessing["NumericPrompt processing"]
    CheckBoxBranch --> CheckBoxProcessing["CheckBoxPrompt processing"]
    OneOfBranch --> OneOfProcessing["OneOfPrompt processing"]
    StringBranch --> StringProcessing["StringPrompt processing"]
```

Sources: [src/components/scripts/types.ts:59-64](), [src/components/scripts/scripts.ts:531-725]()

### Modification Operations
The `downloadModifiedFiles` function operates on these types to generate modified UEFI files, using the offset information to precisely target binary data locations.

Sources: [src/components/scripts/scripts.ts:159-376]()

## Type Safety and Validation

The TypeScript type system provides compile-time safety for UEFI data manipulation. The strongly typed interfaces ensure that:

- Form elements are processed according to their specific type
- Memory offsets are properly formatted as hexadecimal strings  
- Optional properties are handled safely with null checks
- Union types enable exhaustive pattern matching

The type system also supports the application's state management through integration with React components and the immer-based state updates.

Sources: [src/components/scripts/types.ts:1-117](), [src/components/scripts/scripts.ts:1-790]()

---

# Page: File Processing and Web Workers

# File Processing and Web Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yaml](.github/workflows/deploy.yaml)
- [README.md](README.md)
- [src/components/FileUploads/FileUploads.tsx](src/components/FileUploads/FileUploads.tsx)
- [src/components/scripts/hexWorker.ts](src/components/scripts/hexWorker.ts)

</details>



This document covers the binary file processing system in the UEFI Editor, specifically focusing on how uploaded files are converted from binary formats to hex strings using Web Workers, and how this integrates with the overall data processing pipeline. For information about the data parsing that occurs after file processing, see [Data Processing Pipeline](#3.1). For details about file upload validation and user interface, see [File Management Components](#4.3).

## File Processing Overview

The UEFI Editor processes four distinct file types that must be extracted from BIOS images using external tools. The system handles both text and binary files through different processing paths:

| File Type | Format | Processing Method | Purpose |
|-----------|--------|-------------------|---------|
| Setup SCT | Binary | `hexWorker` | PE32 image section from Setup |
| IFR Extractor TXT | Text | Direct text read | Parsed IFR data with form structure |
| AMITSE SCT | Binary | `hexWorker` | PE32 image section from AMITSE |
| Setupdata BIN | Binary | `hexWorker` | Raw setupdata body |

```mermaid
flowchart TD
    A["User Upload"] --> B["FileUploads Component"]
    B --> C{"File Validation"}
    C -->|Invalid| D["Error State"]
    C -->|Valid| E["File Processing Pipeline"]
    
    E --> F["TXT File"]
    E --> G["Binary Files (SCT/BIN)"]
    
    F --> H["file.text()"]
    G --> I["hexWorker Web Workers"]
    
    H --> J["Text Content"]
    I --> K["Hex String Content"]
    
    J --> L["parseData Function"]
    K --> L
    
    L --> M["Structured Data Object"]
    
    style I fill:#f9f9f9
    style B fill:#e1f5fe
    style L fill:#fff3e0
```

**File Processing Pipeline Diagram**

Sources: [src/components/FileUploads/FileUploads.tsx:57-84](), [src/components/scripts/hexWorker.ts:1-7]()

## Web Worker Architecture

The system uses Web Workers to handle binary file processing asynchronously, preventing the main UI thread from blocking during file conversion operations. The `hexWorker` is instantiated dynamically and communicates via message passing.

```mermaid
sequenceDiagram
    participant FC as "FileUploads Component"
    participant WF as "hexWorker Factory"
    participant W1 as "hexWorker Instance 1"
    participant W2 as "hexWorker Instance 2"
    participant W3 as "hexWorker Instance 3"
    
    FC->>WF: "new Worker(hexWorker.ts)"
    WF-->>W1: "Create Worker"
    FC->>WF: "new Worker(hexWorker.ts)"  
    WF-->>W2: "Create Worker"
    FC->>WF: "new Worker(hexWorker.ts)"
    WF-->>W3: "Create Worker"
    
    FC->>W1: "postMessage(setupSctFile)"
    FC->>W2: "postMessage(amitseSctFile)"
    FC->>W3: "postMessage(setupdataBinFile)"
    
    W1-->>FC: "onmessage(hexString1)"
    W2-->>FC: "onmessage(hexString2)"
    W3-->>FC: "onmessage(hexString3)"
    
    FC->>FC: "All hex conversions complete"
    FC->>FC: "Trigger parseData"
```

**Web Worker Communication Sequence**

The worker factory function creates new worker instances on demand:

```typescript
const hexWorker = () =>
  new Worker(new URL("../scripts/hexWorker.ts", import.meta.url));
```

Sources: [src/components/FileUploads/FileUploads.tsx:7-8](), [src/components/FileUploads/FileUploads.tsx:63-71]()

## Hex Conversion Process

The `hexWorker` implements a straightforward binary-to-hex conversion algorithm optimized for UEFI file processing:

```mermaid
flowchart LR
    A["File Object"] --> B["arrayBuffer()"]
    B --> C["Uint8Array"]
    C --> D["Byte Iteration"]
    D --> E["toString(16)"]
    E --> F["toUpperCase()"]
    F --> G["padStart(2, '0')"]
    G --> H["Array.join('')"]
    H --> I["Hex String"]
    
    style C fill:#f9f9f9
    style I fill:#e8f5e8
```

**Hex Conversion Algorithm Flow**

The worker processes each byte through a transformation pipeline:

1. **ArrayBuffer Conversion**: `await e.data.arrayBuffer()` extracts raw bytes
2. **Uint8Array Creation**: `new Uint8Array()` provides byte-level access  
3. **Hex Transformation**: `x.toString(16).toUpperCase().padStart(2, "0")`
4. **String Concatenation**: `join("")` creates final hex string

Sources: [src/components/scripts/hexWorker.ts:1-7]()

## File Container State Management

The `FileUploads` component manages file processing state through the `Files` interface, tracking both file objects and their processed content:

```mermaid
classDiagram
    class Files {
        +setupSctContainer: FileContainer
        +setupTxtContainer: FileContainer  
        +amitseSctContainer: FileContainer
        +setupdataBinContainer: FileContainer
    }
    
    class FileContainer {
        +file?: File
        +textContent?: string
        +isWrongFile: boolean
    }
    
    class PopulatedFiles {
        +setupSctContainer: Required~FileContainer~
        +setupTxtContainer: Required~FileContainer~
        +amitseSctContainer: Required~FileContainer~
        +setupdataBinContainer: Required~FileContainer~
    }
    
    Files --> FileContainer
    PopulatedFiles --> FileContainer
```

**File Container Type Relationships**

The processing logic uses React effects to coordinate file validation, hex conversion, and data parsing:

```mermaid
stateDiagram-v2
    [*] --> FileUpload
    FileUpload --> Validation
    Validation --> InvalidFile: File validation fails
    Validation --> ProcessingPending: All files valid
    
    ProcessingPending --> HexConversion: Binary files need processing
    ProcessingPending --> DataParsing: All textContent available
    
    HexConversion --> DataParsing: Hex conversion complete
    DataParsing --> Complete: parseData returns Data object
    
    InvalidFile --> FileUpload: User fixes file
    Complete --> [*]
```

**File Processing State Machine**

Sources: [src/components/FileUploads/FileUploads.tsx:10-28](), [src/components/FileUploads/FileUploads.tsx:41-86]()

## Parallel Processing Implementation

The system processes multiple binary files concurrently using `Promise.all()` to maximize throughput:

```typescript
void Promise.all([
  files.setupTxtContainer.file.text(),
  ...[
    files.setupSctContainer.file,
    files.amitseSctContainer.file, 
    files.setupdataBinContainer.file,
  ].map((file) => {
    return new Promise<string>((resolve) => {
      const worker = hexWorker();
      worker.onmessage = (e: MessageEvent<string>) => {
        resolve(e.data);
      };
      worker.postMessage(file);
    });
  }),
])
```

This approach ensures that:
- Text file reading and binary file processing occur simultaneously
- Each binary file gets its own worker instance to prevent blocking
- All processing completes before triggering the next pipeline stage

Sources: [src/components/FileUploads/FileUploads.tsx:57-79]()

## Error Handling and Validation

File validation occurs at upload time based on filename patterns, preventing invalid files from entering the processing pipeline:

| File Type | Validation Pattern | Error Condition |
|-----------|-------------------|-----------------|
| Setup SCT | `name.includes("setup") && name.endsWith(".sct")` | `!setupSctContainer.isWrongFile` |
| IFR TXT | `name.includes("ifr") && name.endsWith(".txt")` | `!setupTxtContainer.isWrongFile` |
| AMITSE SCT | `name.includes("amitse") && name.endsWith(".sct")` | `!amitseSctContainer.isWrongFile` |
| Setupdata BIN | `name.includes("setupdata") && name.endsWith(".bin")` | `!setupdataBinContainer.isWrongFile` |

The component displays a loading overlay during processing and shows error states for invalid files through the Mantine `FileInput` error prop.

Sources: [src/components/FileUploads/FileUploads.tsx:90-104](), [src/components/FileUploads/FileUploads.tsx:112-193]()

---

# Page: Component Reference

# Component Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/App.tsx](src/App.tsx)
- [src/components/Footer/Footer.tsx](src/components/Footer/Footer.tsx)
- [src/components/FormUi/FormUi.tsx](src/components/FormUi/FormUi.tsx)
- [src/components/Navigation/Navigation.tsx](src/components/Navigation/Navigation.tsx)

</details>



This document provides a comprehensive reference for all React components in the UEFI Editor interface. It covers component architecture, data flow patterns, and the relationships between different UI elements that make up the application.

The component system is built using React 19 with TypeScript and the Mantine UI framework. Components are organized into distinct functional areas: form interface components for displaying and editing UEFI settings, navigation and layout components for application structure, and file management components for upload/download operations.

For detailed implementation information about specific component categories, see [Form Interface Components](#4.1), [Navigation and Layout](#4.2), [File Management Components](#4.3), and [Styling and CSS Modules](#4.4). For information about the underlying data structures these components work with, see [Type System and Data Structures](#3.2).

## Component Architecture Overview

The UEFI Editor uses a hierarchical component structure with clear separation of concerns between data management, presentation, and user interaction.

```mermaid
graph TD
    App["App.tsx<br/>Root Component"] --> AppShell["AppShell Layout<br/>Mantine Component"]
    
    AppShell --> Navbar["AppShell.Navbar"]
    AppShell --> Header["AppShell.Header"] 
    AppShell --> Main["AppShell.Main"]
    AppShell --> Footer["AppShell.Footer"]
    
    Navbar --> Navigation["Navigation.tsx"]
    Header --> HeaderComp["Header.tsx"]
    Footer --> FooterComp["Footer.tsx"]
    
    Main --> ConditionalRender{{"data populated?"}}
    ConditionalRender -->|No| FileUploads["FileUploads.tsx"]
    ConditionalRender -->|Yes| FormUi["FormUi.tsx"]
    
    FormUi --> TableRow["TableRow Component"]
    FormUi --> SearchUi["SearchUi.tsx"]
    FormUi --> SuppressionChip["SuppressionChip Component"]
    
    Navigation --> NavLink["Mantine NavLink"]
    FooterComp --> FileButton["Mantine FileButton"]
    FooterComp --> Button["Mantine Button"]
    
    App --> StateManagement["useImmer State<br/>files, data, currentFormIndex"]
```

**Component Hierarchy and State Flow**

Sources: [src/App.tsx:1-92](), [src/components/FormUi/FormUi.tsx:1-392](), [src/components/Navigation/Navigation.tsx:1-65](), [src/components/Footer/Footer.tsx:1-165]()

## Data Flow and Component Communication

Components communicate through a combination of props drilling and shared state managed by the root `App` component using `useImmer`.

```mermaid
sequenceDiagram
    participant App as "App Component"
    participant FileUploads as "FileUploads"
    participant Navigation as "Navigation" 
    participant FormUi as "FormUi"
    participant TableRow as "TableRow"
    participant Footer as "Footer"
    
    App->>FileUploads: files, setFiles, setData
    FileUploads->>App: Updates data state via setData
    
    App->>Navigation: data, currentFormIndex, setCurrentFormIndex
    Navigation->>App: Updates currentFormIndex
    
    App->>FormUi: data, setData, currentFormIndex, setCurrentFormIndex
    FormUi->>TableRow: child, data, setData, handleRefClick
    TableRow->>App: Updates data via setData (immer draft)
    
    App->>Footer: files, data, setData, currentFormIndex
    Footer->>App: Updates data via setData
    
    Note over App: All state changes flow through<br/>App component's immer state
```

**Component Communication Pattern**

Sources: [src/App.tsx:16-61](), [src/components/FormUi/FormUi.tsx:280-292](), [src/components/Navigation/Navigation.tsx:6-17](), [src/components/Footer/Footer.tsx:16-28]()

## Core Component Interfaces and Props

The application defines several key TypeScript interfaces that govern component communication and data flow.

| Component | Key Props Interface | Purpose |
|-----------|-------------------|---------|
| `FormUi` | `FormUiProps` | Main form display with data editing capabilities |
| `TableRow` | `TableRowProps` | Individual UEFI setting row with memoization |
| `Navigation` | `NavigationProps` | Sidebar navigation with form selection |
| `Footer` | `FooterProps` | File operations and bulk modifications |
| `SuppressionChip` | `SuppressionChipProps` | Toggle suppression states |

```mermaid
classDiagram
    class FormUiProps {
        +Data data
        +Updater~Data~ setData
        +number currentFormIndex
        +React.Dispatch setCurrentFormIndex
    }
    
    class TableRowProps {
        +FormChildren child
        +number index
        +function handleRefClick
        +Data data
        +Updater~Data~ setData
        +number currentFormIndex
    }
    
    class NavigationProps {
        +Data data
        +number currentFormIndex
        +React.Dispatch setCurrentFormIndex
    }
    
    class FooterProps {
        +PopulatedFiles files
        +Data data
        +Updater~Data~ setData
        +number currentFormIndex
    }
    
    FormUiProps --> TableRowProps : "passes child data"
    FormUiProps --> NavigationProps : "shares form state"
    FormUiProps --> FooterProps : "shares data state"
```

**Component Props Architecture**

Sources: [src/components/FormUi/FormUi.tsx:52-59](), [src/components/FormUi/FormUi.tsx:280-285](), [src/components/Navigation/Navigation.tsx:6-10](), [src/components/Footer/Footer.tsx:16-21]()

## Component State Management Patterns

The application uses several React patterns for efficient rendering and state management.

### Memoization Strategy

Key components use `React.memo` with custom comparison functions to prevent unnecessary re-renders:

- `TableRow` component uses complex memoization logic to compare `accessLevel`, `failsafe`, `optimal`, and suppression states
- `Navigation` component memoizes based on `currentFormIndex` changes only

### State Update Patterns

The application uses `useImmer` for immutable state updates with draft mutations:

```typescript
// Example from TableRow component
setData((draft) => {
  draft.forms[currentFormIndex].children[index].accessLevel = value;
});

// Example from Footer bulk operations
setData((draft) => {
  for (const child of draft.forms[currentFormIndex].children) {
    if (child.accessLevel !== null) {
      child.accessLevel = input;
    }
  }
});
```

### Conditional Rendering Logic

The `FormUi` component implements a three-state rendering system:
- `currentFormIndex === -2`: Search interface via `SearchUi`
- `currentFormIndex === -1`: Menu overview table
- `currentFormIndex >= 0`: Form detail table with `TableRow` components

Sources: [src/components/FormUi/FormUi.tsx:250-277](), [src/components/FormUi/FormUi.tsx:307-361](), [src/components/Navigation/Navigation.tsx:60-62](), [src/components/Footer/Footer.tsx:111-142]()

## Component File Organization

The component system follows a modular file structure with co-located CSS modules for styling.

```mermaid
graph LR
    subgraph "Component Files"
        FormUiTsx["FormUi.tsx"]
        FormUiCss["FormUi.module.css"]
        NavigationTsx["Navigation.tsx"] 
        NavigationCss["Navigation.module.css"]
        FooterTsx["Footer.tsx"]
        FooterCss["Footer.module.css"]
        AppTsx["App.tsx"]
        AppCss["App.module.css"]
    end
    
    subgraph "Import Relationships"
        FormUiTsx --> FormUiCss
        NavigationTsx --> NavigationCss
        FooterTsx --> FooterCss
        AppTsx --> AppCss
        
        AppTsx --> FormUiTsx
        AppTsx --> NavigationTsx
        AppTsx --> FooterTsx
        
        FormUiTsx --> SearchUiTsx["SearchUi.tsx"]
    end
    
    subgraph "Type Dependencies"
        AllComponents["All Components"] --> TypesTsx["scripts/types.ts"]
        AllComponents --> ScriptsTsx["scripts/scripts.ts"]
    end
```

**Component File Structure and Dependencies**

Each component directory contains:
- Main TypeScript component file (`.tsx`)
- CSS module file (`.module.css`) 
- Type imports from shared `types.ts`
- Utility imports from `scripts.ts`

Sources: [src/components/FormUi/FormUi.tsx:1-16](), [src/components/Navigation/Navigation.tsx:1-4](), [src/components/Footer/Footer.tsx:1-14](), [src/App.tsx:1-14]()

---

# Page: Form Interface Components

# Form Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/FormUi/FormUi.tsx](src/components/FormUi/FormUi.tsx)
- [src/components/FormUi/SearchUi/SearchUi.tsx](src/components/FormUi/SearchUi/SearchUi.tsx)

</details>



This document covers the React components responsible for displaying and editing UEFI form settings. These components provide the main interactive interface where users can modify access levels, failsafe values, optimal values, and manage suppressions for UEFI settings.

For information about the overall data processing pipeline, see [Data Processing Pipeline](#3.1). For file upload and validation functionality, see [File Management Components](#4.3).

## Purpose and Scope

The form interface components handle the presentation and modification of parsed UEFI data. The primary component is `FormUi`, which provides different views depending on the current navigation state, including form browsing, search functionality, and detailed setting editing through interactive tables.

## Component Architecture

The form interface system consists of three main components that work together to provide a complete UEFI editing experience:

```mermaid
graph TD
    FormUi["FormUi"] --> SearchUi["SearchUi"]
    FormUi --> MenuTable["Menu Overview Table"]
    FormUi --> SettingsTable["Settings Detail Table"]
    
    SettingsTable --> TableRow["TableRow (memoized)"]
    TableRow --> SuppressionChip["SuppressionChip"]
    
    SearchUi --> SearchResults["Search Results Table"]
    
    FormUi --> handleRefClick["handleRefClick()"]
    TableRow --> validateByteInput["validateByteInput()"]
    
    Data["Data"] --> FormUi
    setData["setData (Updater)"] --> FormUi
    currentFormIndex["currentFormIndex"] --> FormUi
```

Sources: [src/components/FormUi/FormUi.tsx:280-391](), [src/components/FormUi/SearchUi/SearchUi.tsx:14-96]()

## FormUi Component States

The `FormUi` component renders different interfaces based on the `currentFormIndex` value:

| State | currentFormIndex | Interface Rendered | Purpose |
|-------|------------------|-------------------|---------|
| Search | -2 | `SearchUi` | Search across all forms and settings |
| Menu Overview | -1 | Menu table | Browse and reassign form references |
| Form Details | ≥ 0 | Settings table | Edit individual form settings |

```mermaid
stateDiagram-v2
    [*] --> FormUi
    FormUi --> SearchUi : currentFormIndex === -2
    FormUi --> MenuOverview : currentFormIndex === -1
    FormUi --> FormDetails : currentFormIndex >= 0
    
    SearchUi --> FormDetails : handleRefClick()
    MenuOverview --> FormDetails : handleRefClick()
    FormDetails --> FormDetails : handleRefClick()
    
    SearchUi : "Search forms and settings"
    MenuOverview : "Browse menu entries"
    FormDetails : "Edit form settings"
```

Sources: [src/components/FormUi/FormUi.tsx:307-316](), [src/components/FormUi/FormUi.tsx:318-360](), [src/components/FormUi/FormUi.tsx:363-390]()

## TableRow Component Structure

The `TableRow` component is the core editing interface for individual UEFI settings. It's memoized for performance and handles different setting types:

```mermaid
graph TD
    TableRow["TableRow (React.memo)"] --> SettingTypes["Setting Type Detection"]
    SettingTypes --> CheckBox["CheckBox"]
    SettingTypes --> OneOf["OneOf"]
    SettingTypes --> Numeric["Numeric"]
    SettingTypes --> Ref["Ref"]
    
    TableRow --> EditableFields["Editable Fields"]
    EditableFields --> AccessLevel["accessLevel TextInput"]
    EditableFields --> Failsafe["failsafe TextInput"]
    EditableFields --> Optimal["optimal TextInput"]
    
    TableRow --> SuppressionChips["Suppression Management"]
    SuppressionChips --> SuppressionChip["SuppressionChip[]"]
    
    TableRow --> InfoDisplay["Info Display"]
    InfoDisplay --> Spoiler["Spoiler Component"]
    InfoDisplay --> Description["Description"]
    InfoDisplay --> Metadata["Setting Metadata"]
    
    validateByteInput["validateByteInput()"] --> AccessLevel
    validateByteInput --> Failsafe
    validateByteInput --> Optimal
```

Sources: [src/components/FormUi/FormUi.tsx:61-278](), [src/components/FormUi/FormUi.tsx:143-157](), [src/components/FormUi/FormUi.tsx:194-203]()

## Setting Type Information Display

The `TableRow` component dynamically generates information based on the setting type:

| Setting Type | Information Displayed |
|--------------|----------------------|
| CheckBox | Default (Enabled/Disabled), MfgDefault, QuestionId, VarStoreId, VarStoreName, VarOffset |
| OneOf | Option values, Defaults per DefaultId, QuestionId, VarStoreId, VarStoreName, VarOffset, Size |
| Numeric | Min/Max/Step values, Defaults per DefaultId, QuestionId, VarStoreId, VarStoreName, VarOffset, Size |
| Ref | Name only (clickable for navigation) |

```mermaid
flowchart TD
    ChildType["child.type"] --> CheckBoxLogic{"type === 'CheckBox'"}
    ChildType --> OneOfLogic{"type === 'OneOf'"}
    ChildType --> NumericLogic{"type === 'Numeric'"}
    
    CheckBoxLogic -->|true| CheckBoxInfo["Extract Default/MfgDefault from flags"]
    OneOfLogic -->|true| OneOfInfo["Process child.options array"]
    NumericLogic -->|true| NumericInfo["Display min/max/step values"]
    
    CheckBoxInfo --> CommonInfo["Add QuestionId, VarStoreId, etc."]
    OneOfInfo --> CommonInfo
    NumericInfo --> CommonInfo
    
    CommonInfo --> InfoArray["info[] array"]
    InfoArray --> SpoilerDisplay["Spoiler component display"]
```

Sources: [src/components/FormUi/FormUi.tsx:73-127](), [src/components/FormUi/FormUi.tsx:225-243]()

## SuppressionChip Component

The `SuppressionChip` component manages the activation state of suppressions that control setting visibility:

```mermaid
graph LR
    SuppressionChip["SuppressionChip"] --> FindSuppression["data.suppressions.findIndex()"]
    FindSuppression --> ChipProps["Chip component"]
    
    ChipProps --> ChipState["checked: suppression.active"]
    ChipProps --> ChipClick["onClick handler"]
    
    ChipClick --> UpdateSuppression["setData draft update"]
    UpdateSuppression --> ToggleActive["toggle suppression.active"]
    
    suppressionOffset["suppressionOffset"] --> FindSuppression
    data["Data"] --> FindSuppression
    setData["setData (Updater)"] --> UpdateSuppression
```

Sources: [src/components/FormUi/FormUi.tsx:24-50](), [src/components/FormUi/FormUi.tsx:41-45]()

## SearchUi Component

The `SearchUi` component provides search functionality across all forms and settings:

```mermaid
graph TD
    SearchUi["SearchUi"] --> SearchInput["TextInput with IconSearch"]
    SearchUi --> SearchLogic["Search Logic"]
    
    SearchLogic --> MinLength{"search.length >= 2"}
    MinLength -->|true| FormSearch["Search form.name"]
    MinLength -->|true| SettingSearch["Search setting.name"]
    
    FormSearch --> FoundArray["found[] array"]
    SettingSearch --> FoundArray
    
    FoundArray --> ResultsTable["Search Results Table"]
    ResultsTable --> ClickableResults["Clickable form names"]
    ClickableResults --> handleRefClick["handleRefClick()"]
    
    useFocusTrap["useFocusTrap()"] --> SearchInput
    setSearch["setSearch()"] --> SearchInput
```

Sources: [src/components/FormUi/SearchUi/SearchUi.tsx:14-96](), [src/components/FormUi/SearchUi/SearchUi.tsx:29-51]()

## Menu Overview Table

When `currentFormIndex` is -1, the `FormUi` renders a menu overview table allowing reassignment of form references:

```mermaid
graph TD
    MenuOverview["Menu Overview Table"] --> MenuEntries["data.menu[]"]
    MenuEntries --> ClickableName["Clickable entry.name"]
    MenuEntries --> FormIdSelect["NativeSelect for formId"]
    
    ClickableName --> handleRefClick["handleRefClick(entry.formId)"]
    FormIdSelect --> UpdateMenu["Update draft.menu[index]"]
    
    UpdateMenu --> UpdateFormId["Update formId"]
    UpdateMenu --> UpdateName["Update name from forms array"]
    
    FormOptions["data.forms.map(form => form.formId)"] --> FormIdSelect
```

Sources: [src/components/FormUi/FormUi.tsx:318-360](), [src/components/FormUi/FormUi.tsx:343-353]()

## Performance Optimization

The `TableRow` component uses `React.memo` with a custom comparison function to optimize rendering:

```mermaid
graph TD
    TableRowMemo["React.memo(TableRow)"] --> ComparisonFunction["Custom comparison function"]
    
    ComparisonFunction --> CheckAccessLevel["oldChild.accessLevel === newChild.accessLevel"]
    ComparisonFunction --> CheckFailsafe["oldChild.failsafe === newChild.failsafe"]
    ComparisonFunction --> CheckOptimal["oldChild.optimal === newChild.optimal"]
    ComparisonFunction --> CheckSuppressions["Compare suppressIf active states"]
    
    CheckSuppressions --> MapSuppressions["Map suppressIf to active states"]
    MapSuppressions --> JSONStringify["JSON.stringify comparison"]
    
    AllChecks["All checks return true"] --> SkipRerender["Skip re-render"]
    AnyCheckFails["Any check fails"] --> Rerender["Re-render component"]
```

Sources: [src/components/FormUi/FormUi.tsx:250-277](), [src/components/FormUi/FormUi.tsx:261-275]()

## Data Flow and State Management

The form interface components use the `use-immer` library for immutable state updates:

| Component | State Updates | Data Flow |
|-----------|---------------|-----------|
| SuppressionChip | Toggles `suppression.active` | `setData(draft => {...})` |
| TableRow | Updates `accessLevel`, `failsafe`, `optimal` | `setData(draft => {...})` |
| Menu Overview | Updates `menu[].formId` and `name` | `setData(draft => {...})` |
| SearchUi | Read-only data access | No state updates |

Sources: [src/components/FormUi/FormUi.tsx:42-44](), [src/components/FormUi/FormUi.tsx:150-153](), [src/components/FormUi/FormUi.tsx:346-352]()

## Input Validation

Editable fields in the `TableRow` component use the `validateByteInput` function to ensure valid hexadecimal input:

```mermaid
flowchart LR
    UserInput["User Input"] --> ToUpperCase["value.toUpperCase()"]
    ToUpperCase --> validateByteInput["validateByteInput(value)"]
    validateByteInput --> ValidInput{"Valid?"}
    
    ValidInput -->|true| UpdateState["setData(draft => {...})"]
    ValidInput -->|false| RejectInput["Reject input"]
    
    UpdateState --> AccessLevel["Update accessLevel"]
    UpdateState --> Failsafe["Update failsafe"]
    UpdateState --> Optimal["Update optimal"]
```

Sources: [src/components/FormUi/FormUi.tsx:149-154](), [src/components/FormUi/FormUi.tsx:163-170](), [src/components/FormUi/FormUi.tsx:181-188]()

---

# Page: Navigation and Layout

# Navigation and Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/App.tsx](src/App.tsx)
- [src/components/Footer/Footer.tsx](src/components/Footer/Footer.tsx)
- [src/components/Header/Header.tsx](src/components/Header/Header.tsx)
- [src/components/Navigation/Navigation.tsx](src/components/Navigation/Navigation.tsx)

</details>



This document covers the navigation and layout components that provide the structural framework for the UEFI Editor interface. These components handle application-wide navigation, breadcrumb display, and bulk operation controls.

For information about form editing components, see [Form Interface Components](#4.1). For file upload functionality, see [File Management Components](#4.3).

## Application Shell Structure

The UEFI Editor uses Mantine's `AppShell` component to create a structured layout with distinct regions for navigation, header, footer, and main content areas.

### Layout Architecture

```mermaid
graph TB
    App["App.tsx"] --> DataCheck{"`Data Loaded?`"}
    
    DataCheck -->|No| FileUploadLayout["FileUploads + GitHub Links"]
    DataCheck -->|Yes| AppShellLayout["AppShell Layout Structure"]
    
    AppShellLayout --> Navbar["AppShell.Navbar<br/>Navigation Component"]
    AppShellLayout --> Header["AppShell.Header<br/>Header Component"] 
    AppShellLayout --> Footer["AppShell.Footer<br/>Footer Component"]
    AppShellLayout --> Main["AppShell.Main<br/>FormUi Component"]
    
    Navbar --> NavItems["Form List + Menu/Search"]
    Header --> Breadcrumbs["Form Hierarchy Breadcrumbs"]
    Footer --> BulkOps["Bulk Operations + File Management"]
    Main --> FormContent["Form Display or Menu/Search"]
```

The application renders different layouts based on data state. When no UEFI data is loaded, it displays the file upload interface. Once data is processed, it switches to the full AppShell layout.

**Sources:** [src/App.tsx:28-92]()

### State Management for Navigation

```mermaid
graph LR
    App["App Component"] --> currentFormIndex["currentFormIndex State"]
    currentFormIndex --> Navigation["Navigation Component"]
    currentFormIndex --> Header["Header Component"] 
    currentFormIndex --> Footer["Footer Component"]
    currentFormIndex --> FormUi["FormUi Component"]
    
    Navigation --> setCurrentFormIndex["setCurrentFormIndex"]
    Header --> setCurrentFormIndex
    setCurrentFormIndex --> currentFormIndex
    
    FormValues["`Form Index Values:<br/>-1: Menu<br/>-2: Search<br/>0+: Form Index`"]
```

The `currentFormIndex` state controls which view is displayed and which navigation item appears active. Special negative values represent the Menu and Search views.

**Sources:** [src/App.tsx:26](), [src/Navigation/Navigation.tsx:22-31](), [src/Navigation/Navigation.tsx:46-56]()

## Navigation Component

The `Navigation` component provides the primary navigation interface, displaying a scrollable list of available forms along with special menu and search options.

### Navigation Structure

```mermaid
graph TB
    Navigation["Navigation Component"] --> MenuSection["AppShell.Section<br/>Menu Button"]
    Navigation --> ScrollSection["AppShell.Section<br/>ScrollArea with Forms"]
    Navigation --> SearchSection["AppShell.Section<br/>Search Button"]
    
    ScrollSection --> FormList["NavLink Components"]
    FormList --> FormItem["`NavLink<br/>formId + name<br/>active state`"]
    
    MenuSection --> MenuClick["setCurrentFormIndex(-1)"]
    SearchSection --> SearchClick["setCurrentFormIndex(-2)"]
    FormItem --> FormClick["setCurrentFormIndex(index)"]
```

### Navigation Implementation Details

| Element | Purpose | State Value |
|---------|---------|-------------|
| Menu Section | Returns to main menu | `currentFormIndex = -1` |
| Form NavLinks | Navigate to specific form | `currentFormIndex = array index` |
| Search Section | Opens search interface | `currentFormIndex = -2` |

The component uses `React.memo` with a custom comparison function to optimize rendering, only re-rendering when `currentFormIndex` changes.

**Sources:** [src/Navigation/Navigation.tsx:12-64]()

### Form List Rendering

Each form in the navigation list displays both the `formId` and `name` properties. The active state is determined by comparing the form's array index with `currentFormIndex`.

```mermaid
graph LR
    FormsArray["data.forms[]"] --> MapFunction["forms.map()"]
    MapFunction --> NavLink["NavLink Component"]
    NavLink --> Display["`Label: formId + name<br/>Active: index === currentFormIndex<br/>ID: nav-{index}`"]
    NavLink --> ClickHandler["onClick: setCurrentFormIndex(index)"]
```

The `id` attribute on each `NavLink` enables programmatic scrolling from other components, particularly the Header breadcrumb navigation.

**Sources:** [src/Navigation/Navigation.tsx:33-43]()

## Header Component

The `Header` component displays breadcrumb navigation showing the hierarchical path to the current form, based on the `referencedIn` relationships between forms.

### Breadcrumb Navigation Flow

```mermaid
graph LR
    CurrentForm["data.forms[currentFormIndex]"] --> ReferencedIn["currentForm.referencedIn[]"]
    ReferencedIn --> BreadcrumbChain["Parent Form Names"]
    BreadcrumbChain --> Separator["`> Separator`"]
    Separator --> CurrentName["Current Form Name"]
    
    BreadcrumbClick["Breadcrumb Click"] --> FindFormIndex["findIndex by formId"]
    FindFormIndex --> SetIndex["setCurrentFormIndex(formIndex)"]
    SetIndex --> ScrollToNav["scrollIntoView nav-{index}"]
```

### Header Rendering Logic

The Header only renders when `currentFormIndex >= 0` (i.e., when viewing an actual form, not Menu or Search). It builds a clickable breadcrumb trail by:

1. Iterating through `currentForm.referencedIn` array
2. Finding the corresponding form names from `data.forms`
3. Creating clickable elements that navigate to parent forms
4. Automatically scrolling the navigation panel to the selected form

**Sources:** [src/Header/Header.tsx:21-58]()

### Navigation Integration

When a breadcrumb is clicked, the Header component:
- Updates `currentFormIndex` to the target form index
- Calls `scrollIntoView()` on the corresponding navigation element
- Uses the `nav-{index}` ID pattern to target the correct `NavLink`

**Sources:** [src/Header/Header.tsx:30-42]()

## Footer Component

The `Footer` component provides application-wide controls for file operations and bulk form modifications.

### Footer Control Groups

```mermaid
graph TB
    Footer["Footer Component"] --> LeftGroup["Left Control Group"]
    Footer --> RightGroup["Right Control Group<br/>(Form-Specific)"]
    
    LeftGroup --> ImportJSON["FileButton: Import data.json"]
    LeftGroup --> ExportJSON["Button: Export data.json"] 
    LeftGroup --> ExportUEFI["Button: Download UEFI files"]
    
    RightGroup --> UnsuppressAll["Button: Unsuppress all Items"]
    RightGroup --> ChangeAccess["Button: Change all Access Levels"]
    RightGroup --> AccessInput["TextInput: Access Level Value"]
    
    ConditionalRender["`Right Group only shows when<br/>currentFormIndex >= 0`"]
```

### File Operation Controls

| Control | Function | File Handler |
|---------|----------|-------------|
| Import data.json | Load saved modifications | `FileButton` with JSON validation |
| Export data.json | Save current modifications | `saveAs()` with JSON.stringify |
| Download UEFI files | Generate modified UEFI files | `downloadModifiedFiles()` |

The import functionality validates file hashes and version compatibility before applying changes to prevent data corruption.

**Sources:** [src/Footer/Footer.tsx:36-104]()

### Bulk Modification Controls

When viewing a specific form (`currentFormIndex >= 0`), the Footer displays bulk operation controls:

- **Unsuppress all Items**: Deactivates all suppressions for items in the current form
- **Change all Access Levels**: Sets access level for all items in current form to specified value
- **Access Level Input**: Hex input field with validation via `validateByteInput()`

These operations use the `setData` updater function with immer to modify the data structure immutably.

**Sources:** [src/Footer/Footer.tsx:106-161]()

## Layout Responsive Behavior

The AppShell layout provides responsive behavior through Mantine's built-in responsive design. The navigation panel can be collapsed on smaller screens, and the layout adapts to different viewport sizes.

### Component Integration Pattern

```mermaid
graph TB
    App["App Component"] --> StateManagement["State Management Layer"]
    StateManagement --> currentFormIndex["currentFormIndex"]
    StateManagement --> data["data (Data)"]
    StateManagement --> setData["setData (Updater)"]
    
    currentFormIndex --> Navigation["Navigation"]
    currentFormIndex --> Header["Header"]
    currentFormIndex --> Footer["Footer"]
    currentFormIndex --> FormUi["FormUi"]
    
    data --> Navigation
    data --> Header
    data --> Footer
    
    setData --> Footer
    setData --> FormUi
    
    PropsDrilling["`All components receive<br/>currentFormIndex and setCurrentFormIndex<br/>for coordinated navigation`"]
```

All navigation and layout components share the same state management pattern, receiving `currentFormIndex` and `setCurrentFormIndex` as props to maintain synchronized navigation state across the application.

**Sources:** [src/App.tsx:33-61]()

---

# Page: File Management Components

# File Management Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/App.tsx](src/App.tsx)
- [src/components/FileUploads/FileUploads.tsx](src/components/FileUploads/FileUploads.tsx)
- [src/components/Footer/Footer.tsx](src/components/Footer/Footer.tsx)

</details>



This document covers the file management system of the UEFI Editor, including the initial file upload interface, import/export functionality, and file processing pipeline. For information about the form interface components that display the parsed file data, see [Form Interface Components](#4.1). For details about the data processing pipeline that transforms uploaded files into structured data, see [Data Processing Pipeline](#3.1).

## Overview

The file management system handles three main responsibilities:

1. **Initial File Upload** - The `FileUploads` component manages uploading and validating the four required UEFI files
2. **Data Import/Export** - The `Footer` component provides JSON-based configuration import/export functionality  
3. **Modified File Download** - Generation and download of modified UEFI files with user changes applied

## FileUploads Component Architecture

The `FileUploads` component serves as the primary entry point for users to upload the four required UEFI files extracted from their BIOS image.

```mermaid
graph TD
    FileUploads["FileUploads Component"] --> FileInput1["Setup SCT FileInput"]
    FileUploads --> FileInput2["IFR TXT FileInput"]  
    FileUploads --> FileInput3["AMITSE SCT FileInput"]
    FileUploads --> FileInput4["Setupdata BIN FileInput"]
    
    FileInput1 --> FileContainer1["setupSctContainer"]
    FileInput2 --> FileContainer2["setupTxtContainer"]
    FileInput3 --> FileContainer3["amitseSctContainer"] 
    FileInput4 --> FileContainer4["setupdataBinContainer"]
    
    FileContainer1 --> Validation["File Validation"]
    FileContainer2 --> Validation
    FileContainer3 --> Validation
    FileContainer4 --> Validation
    
    Validation --> hexWorker["hexWorker Processing"]
    hexWorker --> parseData["parseData Function"]
    parseData --> DataState["Application Data State"]
```

Sources: [src/components/FileUploads/FileUploads.tsx:1-198]()

### File Container Structure

Each uploaded file is wrapped in a `FileContainer` interface that tracks both the file and its validation state:

| Property | Type | Purpose |
|----------|------|---------|
| `file` | `File?` | The uploaded browser File object |
| `textContent` | `string?` | Processed content (hex for binary, text for IFR) |
| `isWrongFile` | `boolean` | Validation flag for filename patterns |

The `Files` interface contains four `FileContainer` objects, while `PopulatedFiles` ensures all containers have required content for processing.

Sources: [src/components/FileUploads/FileUploads.tsx:10-28]()

### File Validation System

The component validates uploaded files using filename pattern matching:

```mermaid
flowchart TD
    Upload["File Upload"] --> NameCheck["Filename Validation"]
    
    NameCheck --> SetupSCT["name.includes('setup') && name.endsWith('.sct')"]
    NameCheck --> IfrTXT["name.includes('ifr') && name.endsWith('.txt')"]  
    NameCheck --> AmitseSCT["name.includes('amitse') && name.endsWith('.sct')"]
    NameCheck --> SetupdataBIN["name.includes('setupdata') && name.endsWith('.bin')"]
    
    SetupSCT --> Valid["isWrongFile = false"]
    IfrTXT --> Valid
    AmitseSCT --> Valid  
    SetupdataBIN --> Valid
    
    SetupSCT --> Invalid["isWrongFile = true"]
    IfrTXT --> Invalid
    AmitseSCT --> Invalid
    SetupdataBIN --> Invalid
```

Sources: [src/components/FileUploads/FileUploads.tsx:113-194]()

### Processing Pipeline Trigger

The component uses a `useEffect` hook that triggers processing when all four files are uploaded and validated. The pipeline follows this sequence:

1. **File Content Processing** - Binary files are processed through `hexWorker`, text files are read directly
2. **Content Storage** - Processed content is stored in each `FileContainer.textContent`  
3. **Data Parsing** - Once all content is available, `parseData` transforms the files into structured data

Sources: [src/components/FileUploads/FileUploads.tsx:41-86]()

## Import/Export System

The `Footer` component manages configuration persistence and file downloads through three main functions:

```mermaid
graph LR
    DataImport["JSON Import FileButton"] --> ValidationChain["Version & Hash Validation"]
    DataExport["JSON Export Button"] --> JSONBlob["data.json Blob Creation"]
    UEFIDownload["UEFI Files Button"] --> downloadModifiedFiles["downloadModifiedFiles Function"]
    
    ValidationChain --> setData["setData State Update"]
    JSONBlob --> saveAs["file-saver saveAs"]
    downloadModifiedFiles --> ModifiedFiles["Modified UEFI Files"]
```

Sources: [src/components/Footer/Footer.tsx:1-164]()

### JSON Data Import Validation

The import system validates uploaded JSON files against multiple criteria to ensure compatibility:

| Validation Check | Property | Purpose |
|------------------|----------|---------|
| Version Match | `jsonData.version === version` | Ensures JSON format compatibility |
| Setup TXT Hash | `jsonData.hashes.setupTxt === data.hashes.setupTxt` | Validates IFR text file match |
| Setup SCT Hash | `jsonData.hashes.setupSct === data.hashes.setupSct` | Validates Setup PE32 file match |
| AMITSE SCT Hash | `jsonData.hashes.amitseSct === data.hashes.amitseSct` | Validates AMITSE PE32 file match |
| Setupdata BIN Hash | `jsonData.hashes.setupdataBin === data.hashes.setupdataBin` | Validates setupdata body match |
| Offset Checksum | `calculateJsonChecksum()` validation | Ensures data integrity |

Sources: [src/components/Footer/Footer.tsx:44-60]()

### Bulk Modification Tools

The Footer component provides bulk operations for the currently selected form:

```mermaid
graph TD
    BulkOps["Bulk Operations"] --> UnsuppressAll["Unsuppress all Items"]
    BulkOps --> ChangeAccess["Change all Access Levels"]
    
    UnsuppressAll --> SuppressionLoop["Loop through form.children"]
    SuppressionLoop --> FindSuppressions["Find suppressIf offsets"]
    FindSuppressions --> DeactivateSuppressions["Set suppression.active = false"]
    
    ChangeAccess --> AccessLoop["Loop through form.children"] 
    AccessLoop --> UpdateAccess["Set child.accessLevel = input"]
    
    TextInput["validateByteInput TextInput"] --> ChangeAccess
```

Sources: [src/components/Footer/Footer.tsx:106-160]()

## File Processing Worker System

Binary files are processed asynchronously using Web Workers to prevent UI blocking during hex conversion:

```mermaid
sequenceDiagram
    participant FileUploads as "FileUploads Component"
    participant Worker as "hexWorker Instance"
    participant Promise as "Processing Promise"
    
    FileUploads->>Worker: "postMessage(file)"
    Worker->>Worker: "Convert to hex string"
    Worker->>Promise: "resolve(hexString)"
    Promise->>FileUploads: "Update textContent"
    
    Note over FileUploads,Promise: "Parallel processing for 3 binary files"
```

The `hexWorker` is instantiated using dynamic imports to enable Web Worker functionality in the Vite build system.

Sources: [src/components/FileUploads/FileUploads.tsx:7-8](), [src/components/FileUploads/FileUploads.tsx:57-79]()

## Integration with Application State

The file management components integrate with the main application through the immer-based state management system:

```mermaid
graph TD
    AppTsx["App.tsx"] --> useImmerFiles["useImmer<Files>"]
    AppTsx --> useImmerData["useImmer<Data>"]
    
    useImmerFiles --> FileUploads["FileUploads Component"]
    FileUploads --> setFiles["setFiles Updater"]
    FileUploads --> setData["setData Updater"]
    
    useImmerData --> Footer["Footer Component"]  
    Footer --> setDataFooter["setData Updater"]
    
    ConditionalRender["Conditional Rendering"] --> FileUploadsView["Upload Interface"]
    ConditionalRender --> MainAppView["Main Application"]
    
    DataCheck["Object.values(data).length !== 0"] --> ConditionalRender
```

The application conditionally renders either the file upload interface or the main form editing interface based on whether data has been successfully parsed from uploaded files.

Sources: [src/App.tsx:16-91]()

---

# Page: Styling and CSS Modules

# Styling and CSS Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [postcss.config.cjs](postcss.config.cjs)
- [src/components/Footer/Footer.module.css](src/components/Footer/Footer.module.css)
- [src/components/FormUi/FormUi.module.css](src/components/FormUi/FormUi.module.css)
- [src/components/Header/Header.module.css](src/components/Header/Header.module.css)
- [src/components/Navigation/Navigation.module.css](src/components/Navigation/Navigation.module.css)

</details>



This document covers the styling system used throughout the UEFI Editor application, including CSS Modules organization, Mantine UI integration, PostCSS configuration, and component-specific styling patterns. The styling system provides consistent theming, responsive design, and component isolation through CSS Modules.

For information about the component architecture that uses these styles, see [Component Reference](#4). For build system configuration that processes these styles, see [Build System and Configuration](#5.2).

## CSS Modules Architecture

The UEFI Editor uses CSS Modules to provide scoped styling for individual components. Each component has its own `.module.css` file that contains isolated styles, preventing global CSS conflicts and enabling component-specific styling.

### Component CSS Module Organization

```mermaid
graph TD
    A["CSS Modules System"] --> B["Navigation.module.css"]
    A --> C["FormUi.module.css"] 
    A --> D["Header.module.css"]
    A --> E["Footer.module.css"]
    
    B --> F["navElement class"]
    B --> G["selected class"]
    B --> H["menu class"]
    B --> I["search class"]
    
    C --> J["width class"]
    C --> K["pointer class"]
    C --> L["memoRow class"]
    C --> M["striped class"]
    
    D --> N["root class"]
    D --> O["pointer class"]
    
    E --> P["root class"]
    E --> Q["textInput class"]
    E --> R["maxWidth class"]
```

**Sources:** [src/components/Navigation/Navigation.module.css:1-18](), [src/components/FormUi/FormUi.module.css:1-35](), [src/components/Header/Header.module.css:1-13](), [src/components/Footer/Footer.module.css:1-14]()

### CSS Modules Class Naming Patterns

The application follows consistent naming conventions across CSS modules:

| Pattern | Usage | Examples |
|---------|-------|----------|
| Functional names | Descriptive class names based on purpose | `navElement`, `textInput`, `memoRow` |
| Layout names | Classes for positioning and layout | `root`, `width`, `maxWidth` |
| State names | Classes for interactive states | `selected`, `pointer`, `striped` |
| Structural names | Classes for component organization | `menu`, `search`, `infoRow` |

**Sources:** [src/components/Navigation/Navigation.module.css:1-18](), [src/components/FormUi/FormUi.module.css:1-35](), [src/components/Header/Header.module.css:1-13](), [src/components/Footer/Footer.module.css:1-14]()

## Mantine UI Integration and Theming

The application integrates with Mantine UI's theming system using CSS custom properties and PostCSS processing to maintain consistency with the design system.

### Mantine Variable Usage

```mermaid
graph LR
    A["Mantine Theme Variables"] --> B["--mantine-color-dark-6"]
    A --> C["--mantine-spacing-xs"]
    A --> D["--app-shell-border-color"]
    A --> E["--table-vertical-spacing"]
    A --> F["--table-horizontal-spacing"]
    
    B --> G["Navigation hover states"]
    C --> H["Table cell padding"]
    D --> I["Border styling"]
    E --> J["Table row spacing"]
    F --> K["Table column spacing"]
```

The CSS modules reference Mantine's CSS custom properties for consistent theming:

- **Color variables**: `--mantine-color-dark-6` used in [src/components/Navigation/Navigation.module.css:6]()
- **Spacing variables**: `--mantine-spacing-xs` used in [src/components/FormUi/FormUi.module.css:27]()
- **Border variables**: `--app-shell-border-color` used in [src/components/Navigation/Navigation.module.css:13,16]()

**Sources:** [src/components/Navigation/Navigation.module.css:6,13,16](), [src/components/FormUi/FormUi.module.css:27]()

## PostCSS Configuration and Processing

The styling system uses PostCSS for processing CSS with specialized plugins for Mantine integration and responsive design.

### PostCSS Plugin Pipeline

```mermaid
flowchart TD
    A["Raw CSS Files"] --> B["PostCSS Processing"]
    B --> C["postcss-preset-mantine"]
    B --> D["postcss-simple-vars"]
    
    C --> E["Mantine CSS integration"]
    C --> F["Component library styles"]
    
    D --> G["Breakpoint variables"]
    D --> H["Custom CSS variables"]
    
    G --> I["mantine-breakpoint-xs: 36em"]
    G --> J["mantine-breakpoint-sm: 48em"]
    G --> K["mantine-breakpoint-md: 62em"]
    G --> L["mantine-breakpoint-lg: 75em"]
    G --> M["mantine-breakpoint-xl: 88em"]
    
    E --> N["Processed CSS Output"]
    F --> N
    H --> N
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
```

The PostCSS configuration includes two main plugins:

1. **postcss-preset-mantine**: Integrates Mantine UI's styling system
2. **postcss-simple-vars**: Provides breakpoint variables for responsive design

**Sources:** [postcss.config.cjs:1-14]()

### Responsive Breakpoint System

The application defines standard breakpoint variables for responsive design:

| Breakpoint | Value | Usage |
|------------|-------|-------|
| `mantine-breakpoint-xs` | 36em | Extra small screens |
| `mantine-breakpoint-sm` | 48em | Small screens |
| `mantine-breakpoint-md` | 62em | Medium screens |
| `mantine-breakpoint-lg` | 75em | Large screens |
| `mantine-breakpoint-xl` | 88em | Extra large screens |

**Sources:** [postcss.config.cjs:6-11]()

## Component Styling Patterns

### Navigation Component Styling

The Navigation component uses several CSS classes for different interaction states and layout:

```css
.navElement {
  padding: 1rem;
  cursor: pointer;
}
.navElement:hover {
  background-color: var(--mantine-color-dark-6);
}
.selected {
  background-color: rgba(34, 139, 230, 0.15);
  color: #74c0fc;
}
```

- **navElement**: Base styling for navigation items with padding and pointer cursor
- **selected**: Active state styling with blue background and text color
- **menu/search**: Border styling using Mantine's border color variables

**Sources:** [src/components/Navigation/Navigation.module.css:1-17]()

### Form Interface Styling

The FormUi component implements table-based layouts with specialized classes:

```css
.memoRow:not(:last-of-type) {
  border-bottom: calc(0.0625rem * 1) solid #373a40;
}
.striped > tr:nth-child(odd) {
  background-color: #25262b;
}
```

Key styling patterns include:
- **Width control**: Fixed width classes (`width`, `formIdWidth`, `formIdChildWidth`)
- **Interactive elements**: `pointer` class for clickable elements with dotted underlines
- **Table styling**: `memoRow` and `striped` classes for table presentation
- **Layout control**: `infoRow` for flex-based layouts

**Sources:** [src/components/FormUi/FormUi.module.css:1-35]()

### Header and Footer Layout

Both Header and Footer components use similar root layout patterns:

```css
.root {
  padding: 0 1rem;
  display: flex;
  align-items: center;
  height: 100%;
}
```

- **Header**: Right-aligned content with large font size
- **Footer**: Left-aligned content with input controls and width management

**Sources:** [src/components/Header/Header.module.css:1-12](), [src/components/Footer/Footer.module.css:1-13]()

## Custom Variables and Utility Classes

### Reusable Utility Classes

Several utility classes are used across components for common styling needs:

| Class | Purpose | Components |
|-------|---------|------------|
| `pointer` | Clickable elements with dotted underlines | FormUi, Header |
| `root` | Base container layout with flexbox | Header, Footer |
| `width` | Fixed width controls | FormUi, Footer |
| `maxWidth` | Full width expansion | Footer |

### Color and Border System

The styling system uses a consistent approach to colors and borders:

- **Mantine color variables**: Integration with theme system
- **Custom color values**: Specific colors for selected states and table styling
- **Border calculations**: Consistent border width using `calc(0.0625rem * 1)`

**Sources:** [src/components/Navigation/Navigation.module.css:9-10](), [src/components/FormUi/FormUi.module.css:23,33]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eslint.config.js](eslint.config.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [vite.config.ts](vite.config.ts)

</details>



This document provides essential information for developers who want to contribute to or modify the UEFI Editor codebase. It covers the development environment setup, build system configuration, code quality tools, and development workflows.

For detailed information about specific technologies and dependencies, see [Dependencies and Technology Stack](#5.1). For build configuration details, see [Build System and Configuration](#5.2). For application bootstrapping, see [Application Entry Points](#5.3). For deployment processes, see [Deployment and CI/CD](#5.4).

## Technology Stack Overview

The UEFI Editor is built using modern web development technologies optimized for client-side UEFI file processing and manipulation.

### Core Framework Stack

```mermaid
graph TD
    React["React 19"] --> TypeScript["TypeScript 5.7.2"]
    TypeScript --> Vite["Vite 6.x"]
    React --> MantineCore["@mantine/core 7.17.2"]
    React --> MantineHooks["@mantine/hooks 7.17.2"]
    Vite --> ReactPlugin["@vitejs/plugin-react 4.2.1"]
    Vite --> CheckerPlugin["vite-plugin-checker 0.9"]
    
    subgraph "State Management"
        Immer["immer 10.0.3"]
        UseImmer["use-immer 0.11"]
    end
    
    subgraph "File Processing"
        CryptoJS["crypto-js 4.1.1"]
        FileSaver["file-saver 2.0.5"]
    end
    
    subgraph "UI Components"
        TablerIcons["@tabler/icons-react 3.0.0"]
    end
    
    React --> Immer
    React --> UseImmer
    React --> CryptoJS
    React --> FileSaver
    React --> TablerIcons
```

Sources: [package.json:1-44]()

### Development Tools Configuration

```mermaid
graph LR
    subgraph "Code Quality"
        ESLint["eslint 9.x"]
        TypeScriptESLint["typescript-eslint 8.24.1"]
        ReactHooks["eslint-plugin-react-hooks 5.x"]
        ReactRefresh["eslint-plugin-react-refresh 0.4.5"]
        ReactX["eslint-plugin-react-x 1.40.1"]
        ReactDom["eslint-plugin-react-dom 1.40.1"]
    end
    
    subgraph "CSS Processing"
        PostCSS["postcss 8.4.33"]
        MantinePreset["postcss-preset-mantine 1.12.3"]
        SimpleVars["postcss-simple-vars 7.0.1"]
    end
    
    subgraph "Type Definitions"
        ReactTypes["@types/react 19.x"]
        ReactDomTypes["@types/react-dom 19.x"]
        CryptoTypes["@types/crypto-js 4.2.1"]
        FileSaverTypes["@types/file-saver 2.0.5"]
    end
    
    ESLint --> TypeScriptESLint
    ESLint --> ReactHooks
    ESLint --> ReactRefresh
    ESLint --> ReactX
    ESLint --> ReactDom
```

Sources: [package.json:23-43](), [eslint.config.js:1-44]()

## Development Environment Setup

### Prerequisites

- Node.js 18.18.0 or higher (required by ESLint and build tools)
- npm (comes with Node.js)

### Installation Process

1. Clone the repository
2. Install dependencies using `npm install`
3. Start development server with `npm run dev`

The `package.json` scripts provide the following commands:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `dev` | Start development server | `vite` |
| `build` | Build for production | `tsc -b && vite build` |
| `lint` | Run ESLint checks | `eslint .` |
| `preview` | Preview production build | `vite preview` |

Sources: [package.json:6-11]()

## Build System Architecture

The build system uses Vite as the primary bundler with TypeScript compilation and development tooling integration.

### Vite Configuration Structure

```mermaid
graph TD
    ViteConfig["vite.config.ts"] --> Plugins["plugins array"]
    Plugins --> ReactPlugin["react()"]
    Plugins --> CheckerPlugin["checker()"]
    
    CheckerPlugin --> TypeScriptCheck["typescript: true"]
    CheckerPlugin --> ESLintCheck["eslint config"]
    
    ESLintCheck --> LintCommand["eslint ./src/**/*.{ts,tsx}"]
    ESLintCheck --> FlatConfig["useFlatConfig: true"]
    
    ViteConfig --> BaseConfig["base: /UEFI-Editor/"]
    
    subgraph "Plugin Functions"
        ReactPlugin --> JSXTransform["JSX transformation"]
        ReactPlugin --> HMR["Hot Module Replacement"]
        CheckerPlugin --> TypeCheck["Real-time type checking"]
        CheckerPlugin --> LintCheck["Real-time linting"]
    end
```

Sources: [vite.config.ts:1-19]()

### TypeScript Build Process

The build process follows a two-stage approach as defined in [package.json:8]():

1. **TypeScript Compilation**: `tsc -b` compiles TypeScript files with project references
2. **Vite Bundling**: `vite build` creates optimized production bundles

The TypeScript configuration uses project references with separate configs for app and Node.js code, as referenced in [eslint.config.js:22-23]().

## ESLint Configuration System

### Rule Set Architecture

```mermaid
graph TD
    ESLintConfig["eslint.config.js"] --> TSConfig["tseslint.config()"]
    TSConfig --> Ignores["ignores: ['dist']"]
    TSConfig --> MainConfig["main configuration object"]
    
    MainConfig --> Extends["extends array"]
    MainConfig --> Files["files: **/*.{ts,tsx}"]
    MainConfig --> LanguageOptions["languageOptions"]
    MainConfig --> Plugins["plugins object"]
    MainConfig --> Rules["rules object"]
    
    Extends --> JSRecommended["js.configs.recommended"]
    Extends --> TSStrictTypeChecked["tseslint.configs.strictTypeChecked"]
    Extends --> TSStyleistic["tseslint.configs.stylisticTypeChecked"]
    
    Plugins --> ReactHooksPlugin["react-hooks"]
    Plugins --> ReactRefreshPlugin["react-refresh"] 
    Plugins --> ReactXPlugin["react-x"]
    Plugins --> ReactDomPlugin["react-dom"]
    
    Rules --> ReactHooksRules["reactHooks.configs.recommended.rules"]
    Rules --> ReactRefreshRules["react-refresh/only-export-components"]
    Rules --> ReactXRules["reactX.configs.recommended-typescript.rules"]
    Rules --> ReactDomRules["reactDom.configs.recommended.rules"]
```

Sources: [eslint.config.js:1-44]()

### Language Options Configuration

The ESLint setup configures TypeScript parsing with project references:

- **ECMAScript Version**: 2020 [eslint.config.js:19]()
- **Globals**: Browser environment [eslint.config.js:20]()
- **TypeScript Projects**: References both `tsconfig.node.json` and `tsconfig.app.json` [eslint.config.js:22]()
- **React Version**: Auto-detected [eslint.config.js:26]()

## Development Workflow

### File Watching and Hot Reload

The development server provides real-time feedback through multiple watchers:

1. **Vite HMR**: Hot module replacement for React components
2. **TypeScript Checker**: Real-time type checking via `vite-plugin-checker`
3. **ESLint Integration**: Live linting with flat config support

### Code Quality Gates

Before committing changes, developers should run:

```bash
npm run lint    # Check ESLint rules
npm run build   # Verify TypeScript compilation
```

The build process enforces strict TypeScript checking with both type and stylistic rules from `typescript-eslint`.

### Plugin Integration Points

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Vite as "Vite Dev Server"
    participant React as "@vitejs/plugin-react"
    participant Checker as "vite-plugin-checker"
    participant TS as "TypeScript"
    participant ESLint as "ESLint"
    
    Dev->>Vite: "npm run dev"
    Vite->>React: "Initialize React plugin"
    Vite->>Checker: "Initialize checker plugin"
    
    Dev->>Vite: "Edit .tsx file"
    React->>Vite: "Transform JSX"
    Checker->>TS: "Type check file"
    Checker->>ESLint: "Lint file"
    
    TS-->>Checker: "Type errors (if any)"
    ESLint-->>Checker: "Lint errors (if any)"
    Checker-->>Vite: "Report issues"
    Vite-->>Dev: "Display in browser/console"
```

Sources: [vite.config.ts:7-16](), [eslint.config.js:9-43]()

## PostCSS and Styling Configuration

The project uses PostCSS for CSS processing with Mantine-specific presets:

- **postcss-preset-mantine**: Mantine component styling optimization
- **postcss-simple-vars**: CSS variable support

This configuration integrates with Vite's CSS processing pipeline to provide optimized styles for the Mantine UI component library used throughout the application.

Sources: [package.json:36-38]()

---

# Page: Dependencies and Technology Stack

# Dependencies and Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



## Purpose and Scope

This document covers the complete technology stack and dependency management for the UEFI Editor web application. It details the frontend framework, UI libraries, build tools, and specialized libraries used for UEFI file processing. For information about the build system configuration and setup, see [Build System and Configuration](#5.2). For details about application initialization and entry points, see [Application Entry Points](#5.3).

## Core Frontend Framework

The UEFI Editor is built on a modern React-based stack optimized for performance and developer experience.

### React and TypeScript Foundation

```mermaid
graph TB
    subgraph "Core Framework"
        React["react: ^19"]
        ReactDOM["react-dom: ^19"]
        TypeScript["typescript: ~5.7.2"]
    end
    
    subgraph "Application Components"
        MainTsx["main.tsx"]
        AppTsx["App.tsx"]
        FormUi["FormUi Component"]
        FileUploads["FileUploads Component"]
    end
    
    subgraph "Type Definitions"
        ReactTypes["@types/react: ^19"]
        ReactDOMTypes["@types/react-dom: ^19"]
        DataTypes["Data interfaces"]
    end
    
    React --> MainTsx
    ReactDOM --> MainTsx
    TypeScript --> AppTsx
    ReactTypes --> FormUi
    ReactDOMTypes --> FileUploads
    TypeScript --> DataTypes
```

The application uses React 19 as its core framework, providing the latest features including the new React Compiler and improved concurrent features. TypeScript 5.7.2 ensures type safety throughout the codebase.

**Sources:** [package.json:19-20](), [package.json:27-28](), [package.json:39]()

### State Management with Immer

```mermaid
graph LR
    subgraph "State Management Stack"
        Immer["immer: ^10.0.3"]
        UseImmer["use-immer: ^0.11"]
        ReactState["React useState"]
    end
    
    subgraph "Application State"
        DataState["Data state object"]
        FormState["Form modifications"]
        SuppressionState["Suppression changes"]
    end
    
    UseImmer --> DataState
    Immer --> UseImmer
    ReactState --> FormState
    DataState --> SuppressionState
```

The application uses `immer` and `use-immer` for immutable state updates, particularly important when modifying complex UEFI data structures without losing referential integrity.

**Sources:** [package.json:18](), [package.json:21]()

## UI Component Library and Styling

### Mantine UI Framework

```mermaid
graph TB
    subgraph "Mantine Ecosystem"
        MantineCore["@mantine/core: 7.17.2"]
        MantineHooks["@mantine/hooks: 7.17.2"]
        TablerIcons["@tabler/icons-react: ^3.0.0"]
    end
    
    subgraph "UI Components"
        AppShell["AppShell layout"]
        Forms["Form controls"]
        Tables["Table components"]
        Navigation["Navigation UI"]
    end
    
    subgraph "Styling System"
        PostCSS["postcss: ^8.4.33"]
        MantinePreset["postcss-preset-mantine: ^1.12.3"]
        SimpleVars["postcss-simple-vars: ^7.0.1"]
    end
    
    MantineCore --> AppShell
    MantineCore --> Forms
    MantineCore --> Tables
    MantineHooks --> Navigation
    TablerIcons --> Navigation
    
    PostCSS --> MantinePreset
    MantinePreset --> SimpleVars
```

Mantine 7.17.2 provides the complete UI component library, offering pre-built components for forms, tables, navigation, and layout. The framework includes built-in theming, responsive design utilities, and accessibility features.

**Sources:** [package.json:13-14](), [package.json:15](), [package.json:36-38]()

## File Processing Libraries

### Binary File Operations

```mermaid
graph LR
    subgraph "File Processing Stack"
        CryptoJS["crypto-js: ^4.1.1"]
        FileSaver["file-saver: ^2.0.5"]
        WebWorkers["Web Workers API"]
    end
    
    subgraph "UEFI Processing Functions"
        HexWorker["hexWorker"]
        ParseData["parseData function"]
        DownloadFiles["downloadModifiedFiles"]
        HashCalc["Hash calculations"]
    end
    
    subgraph "Type Definitions"
        CryptoTypes["@types/crypto-js: ^4.2.1"]
        FileSaverTypes["@types/file-saver: ^2.0.5"]
    end
    
    CryptoJS --> HexWorker
    CryptoJS --> HashCalc
    FileSaver --> DownloadFiles
    WebWorkers --> HexWorker
    CryptoTypes --> HashCalc
    FileSaverTypes --> DownloadFiles
    
    HexWorker --> ParseData
    ParseData --> DownloadFiles
```

The file processing stack handles binary UEFI files using `crypto-js` for SHA-256 hash calculations and `file-saver` for triggering downloads of modified files. Web Workers process large binary files asynchronously to maintain UI responsiveness.

**Sources:** [package.json:16-17](), [package.json:25-26]()

## Development and Build Tools

### Build System Architecture

```mermaid
graph TB
    subgraph "Build Tools"
        Vite["vite: ^6"]
        ViteReact["@vitejs/plugin-react: ^4.2.1"]
        ViteChecker["vite-plugin-checker: ^0.9"]
    end
    
    subgraph "Code Quality Tools"
        ESLint["eslint: ^9"]
        ESLintJS["@eslint/js: ^9.20.0"]
        TypeScriptESLint["typescript-eslint: ^8.24.1"]
    end
    
    subgraph "React-Specific Linting"
        ReactDOM["eslint-plugin-react-dom: ^1.40.1"]
        ReactHooks["eslint-plugin-react-hooks: ^5"]
        ReactRefresh["eslint-plugin-react-refresh: ^0.4.5"]
        ReactX["eslint-plugin-react-x: ^1.40.1"]
    end
    
    subgraph "Runtime Environment"
        Globals["globals: ^16"]
    end
    
    Vite --> ViteReact
    Vite --> ViteChecker
    ViteChecker --> TypeScriptESLint
    
    ESLint --> ESLintJS
    ESLint --> ReactDOM
    ESLint --> ReactHooks
    ESLint --> ReactRefresh
    ESLint --> ReactX
    
    TypeScriptESLint --> ESLint
    Globals --> ESLint
```

Vite 6 serves as the primary build tool, offering fast development server startup and optimized production builds. The extensive ESLint configuration ensures code quality with React-specific rules and TypeScript integration.

**Sources:** [package.json:29](), [package.json:30-34](), [package.json:40-42]()

### Package Scripts and Workflow

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `vite` | Development server with hot reload |
| `build` | `tsc -b && vite build` | Type checking followed by production build |
| `lint` | `eslint .` | Code quality and style checking |
| `preview` | `vite preview` | Preview production build locally |

**Sources:** [package.json:7-10]()

## Dependency Version Management

### Production Dependencies

```mermaid
graph LR
    subgraph "Core Runtime"
        React["React ^19"]
        Mantine["Mantine 7.17.2"]
        Immer["Immer ^10.0.3"]
    end
    
    subgraph "File Operations"
        CryptoJS["crypto-js ^4.1.1"]
        FileSaver["file-saver ^2.0.5"]
    end
    
    subgraph "UI Enhancement"
        TablerIcons["@tabler/icons ^3.0.0"]
        UseImmer["use-immer ^0.11"]
    end
    
    React --> Mantine
    Mantine --> TablerIcons
    Immer --> UseImmer
```

Production dependencies are kept minimal and focused on core functionality. Version pinning strategy uses exact versions for critical UI framework components (Mantine) while allowing patch updates for utility libraries.

**Sources:** [package.json:12-21]()

### Development Dependencies Overview

The development environment includes comprehensive tooling for:
- **Type Safety**: TypeScript compiler and type definitions
- **Code Quality**: ESLint with React-specific plugins
- **Build Optimization**: Vite with React plugin and type checking
- **Styling**: PostCSS with Mantine preset for CSS processing

**Sources:** [package.json:23-43]()

## Technology Integration Patterns

### Module System and Imports

The application uses ES modules throughout, leveraging Vite's native ESM support for faster development builds. The `"type": "module"` configuration in package.json enables this modern JavaScript module system.

**Sources:** [package.json:5]()

### Peer Dependency Management

Key libraries like Mantine have specific peer dependency requirements on React versions, ensuring compatibility across the component ecosystem. The package-lock.json maintains exact resolved versions for reproducible builds.

**Sources:** [package-lock.json:1256-1260](), [package-lock.json:1267-1269]()

---

# Page: Build System and Configuration

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [eslint.config.js](eslint.config.js)
- [tsconfig.json](tsconfig.json)
- [tsconfig.node.json](tsconfig.node.json)
- [vite.config.ts](vite.config.ts)

</details>



This document covers the build system configuration, TypeScript setup, ESLint rules, and build pipeline for the UEFI Editor web application. The build system is centered around Vite with TypeScript and comprehensive linting.

For information about dependencies and the technology stack, see [Dependencies and Technology Stack](#5.1). For deployment configuration, see [Deployment and CI/CD](#5.4).

## Vite Build Configuration

The primary build configuration is defined in `vite.config.ts` using Vite 6.x. The configuration includes React support, TypeScript checking, and ESLint integration during development.

### Core Vite Setup

The main configuration exports a `defineConfig` object with essential plugins and settings:

- **React Plugin**: `@vitejs/plugin-react` provides React support with Fast Refresh
- **Checker Plugin**: `vite-plugin-checker` enables real-time TypeScript and ESLint validation
- **Base Path**: Set to `"/UEFI-Editor/"` for GitHub Pages deployment

The checker plugin configuration in [vite.config.ts:9-15]() enables both TypeScript checking and ESLint with flat config support.

### Build Pipeline Configuration

```mermaid
graph TD
    viteConfig["vite.config.ts"] --> defineConfig["defineConfig()"]
    defineConfig --> reactPlugin["@vitejs/plugin-react"]
    defineConfig --> checkerPlugin["vite-plugin-checker"]
    defineConfig --> basePath["base: '/UEFI-Editor/'"]
    
    checkerPlugin --> typescript["typescript: true"]
    checkerPlugin --> eslintConfig["eslint config"]
    
    eslintConfig --> lintCommand["lintCommand: eslint ./src/**/*.{ts,tsx}"]
    eslintConfig --> useFlatConfig["useFlatConfig: true"]
    
    reactPlugin --> fastRefresh["Fast Refresh"]
    typescript --> typeChecking["Real-time Type Checking"]
    eslintConfig --> linting["Real-time Linting"]
    
    basePath --> githubPages["GitHub Pages Deployment"]
```

**Vite Build Pipeline Configuration**

Sources: [vite.config.ts:1-18]()

## TypeScript Configuration

The TypeScript setup uses a multi-configuration approach with separate configs for application code and build tools.

### Configuration Structure

The root `tsconfig.json` serves as a project references container, delegating to specialized configurations:

| Configuration File | Purpose | Target |
|-------------------|---------|---------|
| `tsconfig.json` | Project references root | References other configs |
| `tsconfig.app.json` | Application code compilation | Source code in `/src` |
| `tsconfig.node.json` | Build tools compilation | Vite config and build scripts |

### Build Tools TypeScript Config

The `tsconfig.node.json` configuration targets build tools with modern JavaScript features:

- **Target**: ES2022 with ES2023 library support
- **Module System**: ESNext with bundler resolution
- **Bundler Mode**: Enables `allowImportingTsExtensions` and `isolatedModules`
- **Strict Mode**: Full TypeScript strict checking enabled

The configuration in [tsconfig.node.json:2-23]() specifically includes only the Vite configuration file.

```mermaid
graph LR
    tsconfigRoot["tsconfig.json"] --> references["Project References"]
    references --> appConfig["tsconfig.app.json"]
    references --> nodeConfig["tsconfig.node.json"]
    
    nodeConfig --> target["target: ES2022"]
    nodeConfig --> lib["lib: ES2023"]
    nodeConfig --> module["module: ESNext"]
    nodeConfig --> bundler["moduleResolution: bundler"]
    nodeConfig --> strict["strict: true"]
    nodeConfig --> includes["include: vite.config.ts"]
    
    appConfig --> srcFiles["Source Code /src"]
    nodeConfig --> buildTools["Build Tools"]
    
    buildTools --> viteConfig["vite.config.ts"]
```

**TypeScript Configuration Architecture**

Sources: [tsconfig.json:1-7](), [tsconfig.node.json:1-24]()

## ESLint Configuration

The ESLint setup uses the modern flat configuration format with comprehensive React and TypeScript rules.

### ESLint Flat Config Structure

The `eslint.config.js` implements ESLint 9.x flat config with multiple plugin integrations:

```mermaid
graph TB
    eslintConfig["eslint.config.js"] --> tsconfigMethod["tseslint.config()"]
    tsconfigMethod --> ignores["ignores: ['dist']"]
    tsconfigMethod --> configObject["Configuration Object"]
    
    configObject --> extends["extends"]
    configObject --> files["files: **/*.{ts,tsx}"]
    configObject --> languageOptions["languageOptions"]
    configObject --> plugins["plugins"]
    configObject --> rules["rules"]
    
    extends --> jsRecommended["js.configs.recommended"]
    extends --> strictTypeChecked["tseslint.configs.strictTypeChecked"]
    extends --> stylisticTypeChecked["tseslint.configs.stylisticTypeChecked"]
    
    plugins --> reactHooks["react-hooks"]
    plugins --> reactRefresh["react-refresh"]
    plugins --> reactX["react-x"]
    plugins --> reactDom["react-dom"]
    
    languageOptions --> ecmaVersion["ecmaVersion: 2020"]
    languageOptions --> globalsBrowser["globals.browser"]
    languageOptions --> parserOptions["parserOptions"]
    
    parserOptions --> projectRefs["project: [tsconfig.node.json, tsconfig.app.json]"]
```

**ESLint Configuration Structure**

### Plugin and Rule Configuration

The ESLint configuration integrates multiple specialized plugins:

| Plugin | Purpose | Key Rules |
|--------|---------|-----------|
| `react-hooks` | React Hooks best practices | Hooks dependency validation |
| `react-refresh` | Fast Refresh compatibility | Component export validation |
| `react-x` | React patterns | TypeScript-specific React rules |
| `react-dom` | DOM-specific React rules | DOM interaction validation |

The parser options in [eslint.config.js:21-24]() reference both TypeScript configurations for comprehensive project coverage.

Sources: [eslint.config.js:1-43]()

## Build Process Workflow

The build process integrates all configuration files into a cohesive development and production workflow.

### Development vs Production

The build system supports both development and production modes with different optimization levels:

- **Development**: Real-time type checking, linting, and Fast Refresh via the checker plugin
- **Production**: Optimized bundle generation with tree-shaking and minification
- **GitHub Pages**: Base path configuration ensures proper asset loading

### File Processing Pipeline

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Vite as "Vite Dev Server"
    participant Checker as "vite-plugin-checker"
    participant TypeScript as "TypeScript Compiler"
    participant ESLint as "ESLint Engine"
    participant React as "React Plugin"
    
    Dev->>Vite: "File Change"
    Vite->>Checker: "Trigger Validation"
    
    par TypeScript Checking
        Checker->>TypeScript: "Check Types"
        TypeScript-->>Checker: "Type Errors/Success"
    and ESLint Checking  
        Checker->>ESLint: "Run Linting"
        ESLint-->>Checker: "Lint Results"
    end
    
    Checker-->>Vite: "Validation Results"
    Vite->>React: "Process React Components"
    React-->>Vite: "Transformed Code"
    Vite-->>Dev: "Hot Module Replacement"
```

**Development Build Process Flow**

### Build Output Structure

The build process generates optimized static files in the `dist` directory, which is excluded from version control via [.gitignore:11]() and ESLint processing via [eslint.config.js:10]().

Sources: [vite.config.ts:1-18](), [eslint.config.js:9-16](), [.gitignore:11]()

---

# Page: Application Entry Points

# Application Entry Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.html](index.html)
- [src/main.tsx](src/main.tsx)

</details>



This document covers the application entry points and initialization process for the UEFI Editor web application. It explains how the application is bootstrapped from the initial HTML document through React initialization and component mounting. For information about the build system configuration, see [Build System and Configuration](#5.2). For details about component structure after initialization, see [Component Reference](#4).

## HTML Entry Point

The application starts with `index.html`, which serves as the primary entry point for the web application. This file establishes the basic document structure and metadata required for the UEFI Editor.

### Document Structure

The HTML document follows a standard structure with comprehensive metadata configuration:

| Element | Purpose | Configuration |
|---------|---------|---------------|
| Document Type | HTML5 declaration | `<!DOCTYPE html>` |
| Language | Document language | `lang="en"` |
| Charset | Character encoding | `UTF-8` |
| Viewport | Mobile responsiveness | `width=device-width, initial-scale=1.0` |
| Favicon | Browser icon | `/bios.png` |

### SEO and Social Media Integration

The document includes extensive metadata for search engine optimization and social media sharing:

- **Title**: "UEFI Editor" [index.html:8]()
- **Description**: "Aptio V UEFI Editor: an alternative to AMIBCP" [index.html:10-12]()
- **Open Graph**: Facebook and LinkedIn sharing metadata [index.html:14-23]()
- **Twitter Cards**: Twitter-specific sharing metadata [index.html:25-34]()

### Application Mount Point

The body contains the minimal structure required for React application mounting:

- **Noscript Warning**: Displays message when JavaScript is disabled [index.html:37]()
- **Root Container**: `<div id="root"></div>` serves as the React mounting point [index.html:38]()
- **Module Script**: Loads the React application via `src/main.tsx` [index.html:39]()

Sources: [index.html:1-41]()

## React Application Bootstrap

The React application initialization occurs in `src/main.tsx`, which handles the mounting and configuration of the entire application.

### Core Dependencies

The bootstrap process imports essential dependencies:

```typescript
import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App.tsx";
import "@mantine/core/styles.css";
import { AppShell, MantineProvider, createTheme } from "@mantine/core";
```

### Theme Configuration

A custom theme is created to override Mantine's default styling, specifically targeting the dark color scheme:

The `theme` object defines a custom dark color palette with 10 shades ranging from light (`#C1C2C5`) to very dark (`#101113`) [src/main.tsx:8-23](). This provides consistent dark theming across all Mantine components.

### Application Mounting

The React application is mounted using the modern `createRoot` API:

- **Root Selection**: Targets the `#root` element from `index.html` [src/main.tsx:26]()
- **Strict Mode**: Enables additional development checks [src/main.tsx:27]()
- **Provider Hierarchy**: Wraps the app in configuration providers [src/main.tsx:28-44]()

Sources: [src/main.tsx:1-46]()

## Application Initialization Flow

The following diagram illustrates the complete initialization sequence from HTML document load to React component rendering:

```mermaid
sequenceDiagram
    participant Browser
    participant HTML as "index.html"
    participant Script as "main.tsx"
    participant ReactDOM as "ReactDOM.createRoot"
    participant Theme as "createTheme"
    participant Providers as "MantineProvider + AppShell"
    participant App as "App Component"

    Browser->>HTML: "Load document"
    HTML->>Script: "Load module /src/main.tsx"
    Script->>Theme: "Create custom dark theme"
    Script->>ReactDOM: "Get root element #root"
    ReactDOM->>Providers: "Mount MantineProvider"
    Providers->>App: "Mount App component"
    App->>Browser: "Render complete application"
```

Sources: [index.html:39](), [src/main.tsx:26-46]()

## Layout Configuration

The `AppShell` component provides the fundamental layout structure for the entire application, configured with responsive dimensions for different screen sizes.

### Layout Regions

The layout consists of three main regions with responsive sizing:

| Region | Configuration | Breakpoints |
|--------|---------------|-------------|
| Navbar | Width responsive | base: 100px, xs: 140px, sm: 180px, md: 220px, lg: 260px, xl: 300px |
| Header | Height responsive | base: 180px, xs: 120px, md: 60px |
| Footer | Height responsive | base: 120px, xs: 80px, md: 40px |

### Layout Behavior

- **Breakpoint**: Set to `0` for always-visible navbar [src/main.tsx:32]()
- **Transitions**: Disabled with `transitionDuration={0}` for immediate layout changes [src/main.tsx:40]()

Sources: [src/main.tsx:29-41]()

## Component Hierarchy and Providers

The following diagram shows the provider and component hierarchy established during application initialization:

```mermaid
graph TD
    ReactStrictMode["React.StrictMode"] --> MantineProvider["MantineProvider"]
    MantineProvider --> AppShell["AppShell"]
    AppShell --> App["App"]
    
    ThemeConfig["createTheme"] --> MantineProvider
    NavbarConfig["navbar: width + breakpoint"] --> AppShell
    HeaderConfig["header: height"] --> AppShell
    FooterConfig["footer: height"] --> AppShell
    
    RootElement["document.getElementById('root')"] --> ReactStrictMode
    MainTsx["main.tsx"] --> RootElement
    IndexHtml["index.html"] --> MainTsx
```

Sources: [src/main.tsx:27-42]()

## Development vs Production Behavior

The application entry points handle both development and production environments through the build system:

### Development Mode
- **Module Loading**: Direct TypeScript module imports via Vite [index.html:39]()
- **Hot Reloading**: Automatic reload on file changes
- **Strict Mode**: Enhanced debugging and warnings [src/main.tsx:27]()

### Production Mode
- **Bundle Loading**: Compiled JavaScript bundles replace module imports
- **Asset Optimization**: Minified CSS and JavaScript
- **Service Worker**: Potential PWA capabilities through build configuration

Sources: [index.html:39](), [src/main.tsx:27]()

---

# Page: Deployment and CI/CD

# Deployment and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yaml](.github/dependabot.yaml)
- [.github/workflows/deploy.yaml](.github/workflows/deploy.yaml)
- [README.md](README.md)
- [src/components/scripts/hexWorker.ts](src/components/scripts/hexWorker.ts)

</details>



This document covers the automated deployment pipeline and continuous integration/continuous deployment (CI/CD) setup for the UEFI Editor web application. The system uses GitHub Actions for automated builds and deployments to GitHub Pages, along with automated dependency management through Dependabot.

For information about the build system and local development setup, see [Build System and Configuration](#5.2). For details about the application structure and entry points, see [Application Entry Points](#5.3).

## Deployment Architecture

The UEFI Editor is deployed as a static web application hosted on GitHub Pages. The deployment process is fully automated through GitHub Actions, which builds the application using Vite and publishes the generated static files.

### GitHub Pages Deployment Pipeline

```mermaid
flowchart TD
    A["Manual Trigger"] --> B["GitHub Actions Runner"]
    B --> C["Checkout Repository"]
    C --> D["Setup Node.js 20"]
    D --> E["Install Dependencies (npm ci)"]
    E --> F["Build Application (npm run build)"]
    F --> G["Configure GitHub Pages"]
    G --> H["Upload dist/ Artifact"]
    H --> I["Deploy to GitHub Pages"]
    I --> J["Live Application at boringboredom.github.io/UEFI-Editor/"]
    
    K["Source Code Changes"] -.-> A
    L["Dependabot Updates"] -.-> A
```

**GitHub Actions Deployment Workflow**

Sources: [.github/workflows/deploy.yaml:1-52]()

The deployment workflow is defined in the `deploy.yaml` file and includes the following key components:

- **Trigger**: Manual workflow dispatch only (automatic push triggers are commented out)
- **Runtime**: Ubuntu latest with Node.js 20
- **Build Process**: Standard npm-based build using Vite
- **Artifact**: The `dist/` directory containing the built static files
- **Target**: GitHub Pages environment

### Deployment Configuration Details

The workflow uses specific GitHub Actions and configurations:

| Component | Action/Setting | Purpose |
|-----------|---------------|---------|
| Checkout | `actions/checkout@v4` | Retrieves source code |
| Node Setup | `actions/setup-node@v4` | Configures Node.js 20 with npm cache |
| Pages Setup | `actions/configure-pages@v5` | Configures GitHub Pages settings |
| Artifact Upload | `actions/upload-pages-artifact@v3` | Uploads built files from `dist/` |
| Deployment | `actions/deploy-pages@v4` | Deploys to GitHub Pages |

Sources: [.github/workflows/deploy.yaml:31-51]()

## CI/CD Pipeline Components

### Build Integration

The deployment pipeline integrates with the Vite build system to generate optimized static assets:

```mermaid
sequenceDiagram
    participant "GitHub Actions" as GA
    participant "npm" as NPM
    participant "Vite" as VITE
    participant "dist/" as DIST
    participant "GitHub Pages" as GP
    
    GA->>NPM: "npm ci (install dependencies)"
    GA->>NPM: "npm run build"
    NPM->>VITE: "Execute build script"
    VITE->>DIST: "Generate static files"
    GA->>DIST: "Upload as artifact"
    GA->>GP: "Deploy artifact"
    GP-->>GA: "Deployment URL"
```

**CI/CD Build Process**

Sources: [.github/workflows/deploy.yaml:38-41]()

The build step executes `npm run build`, which triggers the Vite build process configured in the project. This generates optimized static files in the `dist/` directory, including:

- Bundled and minified JavaScript
- Optimized CSS with PostCSS processing
- Static assets and HTML files
- Service worker and manifest files

### Permissions and Security

The workflow is configured with specific GitHub token permissions for secure deployment:

```yaml
permissions:
  contents: read      # Read repository contents
  pages: write       # Deploy to GitHub Pages
  id-token: write    # OIDC token for secure deployment
```

Sources: [.github/workflows/deploy.yaml:12-16]()

### Concurrency Control

The deployment includes concurrency control to prevent conflicts:

- **Group**: `pages` - Only one Pages deployment at a time
- **Cancel in Progress**: `true` - New deployments cancel running ones

Sources: [.github/workflows/deploy.yaml:18-21]()

## Automated Dependency Management

### Dependabot Configuration

The project uses GitHub Dependabot for automated dependency updates:

```mermaid
graph LR
    A["Dependabot Scanner"] --> B["GitHub Actions Dependencies"]
    B --> C["Weekly Schedule"]
    C --> D["Pull Request Creation"]
    D --> E["Dependency Updates"]
    E --> F["Manual Review & Merge"]
    F --> G["Trigger Deployment"]
```

**Dependabot Automation Flow**

Sources: [.github/dependabot.yaml:1-7]()

The Dependabot configuration targets:
- **Package Ecosystem**: `github-actions`
- **Directory**: Root directory (`/`)
- **Schedule**: Weekly updates
- **Scope**: GitHub Actions dependencies only

This ensures that the CI/CD pipeline dependencies (like `actions/checkout`, `actions/setup-node`, etc.) stay current with security updates and new features.

## Deployment Workflow Details

### Manual Deployment Process

The current configuration requires manual triggering of deployments:

1. Navigate to the GitHub Actions tab
2. Select "Deploy static content to Pages" workflow
3. Click "Run workflow" button
4. Monitor deployment progress in the Actions interface

Sources: [.github/workflows/deploy.yaml:9-10]()

### Deployment Environment

The deployment creates a GitHub Pages environment with the following characteristics:

- **Environment Name**: `github-pages`
- **URL**: Dynamically generated from deployment output
- **Access**: Public web access at `boringboredom.github.io/UEFI-Editor/`

Sources: [.github/workflows/deploy.yaml:26-28](), [README.md:1,13]()

### Artifact Management

The deployment process handles static files through GitHub's artifact system:

```mermaid
flowchart LR
    subgraph "Build Process"
        A["Source Files"] --> B["Vite Build"]
        B --> C["dist/ Directory"]
    end
    
    subgraph "Artifact System"
        C --> D["Upload Pages Artifact"]
        D --> E["GitHub Artifact Storage"]
    end
    
    subgraph "Deployment"
        E --> F["Deploy Pages Action"]
        F --> G["GitHub Pages Server"]
    end
```

**Artifact Processing Pipeline**

Sources: [.github/workflows/deploy.yaml:44-48]()

## Production Considerations

### Build Optimization

The deployment pipeline leverages several optimization strategies:

- **npm ci**: Uses exact versions from `package-lock.json` for reproducible builds
- **Node.js Cache**: Caches npm dependencies between runs for faster builds
- **Vite Production Build**: Generates optimized, minified assets

Sources: [.github/workflows/deploy.yaml:34-41]()

### Zero-Downtime Deployment

GitHub Pages provides zero-downtime deployments through:
- Atomic swaps of the site content
- CDN cache invalidation
- Automatic HTTPS certificate management

### Rollback Capabilities

The GitHub Pages deployment system supports rollbacks through:
- GitHub Actions re-run functionality
- Git-based version control for deployment triggers
- Artifact retention for previous builds

Sources: [.github/workflows/deploy.yaml:1-52]()

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [IFR-Formatter/IFR-Formatter.js](IFR-Formatter/IFR-Formatter.js)
- [images/usage/1.png](images/usage/1.png)
- [images/usage/2.jpg](images/usage/2.jpg)
- [images/usage/3.png](images/usage/3.png)
- [images/usage/4.png](images/usage/4.png)
- [tsconfig.app.json](tsconfig.app.json)

</details>



This document covers additional tools and utilities included in the UEFI Editor repository that support the main web application. These tools provide supplementary functionality for formatting IFR output and facilitating bug reports.

For information about the main web application components, see [Component Reference](#4). For details about the core data processing pipeline, see [Data Processing Pipeline](#3.1).

## IFR Formatter

The IFR Formatter is a standalone Node.js utility that processes and formats output from IFRExtractor-RS into a more readable format. This tool is located in the `IFR-Formatter` directory and operates independently of the main web application.

### Functionality and Features

The `IFR-Formatter.js` script provides several key capabilities:

**Version Management**: The tool includes automatic version checking and self-updating functionality. It compares its current version against the latest version available from the GitHub repository and automatically updates itself when a newer version is detected [IFR-Formatter/IFR-Formatter.js:8-50]().

**Input Validation**: The formatter validates that the input file was generated by a compatible version of IFRExtractor-RS. Currently supported versions are 1.5.1 and 1.6.0 [IFR-Formatter/IFR-Formatter.js:56-66](). It also ensures the extraction was performed in UEFI mode and with verbose output enabled [IFR-Formatter/IFR-Formatter.js:68-74]().

**Output Processing**: The tool parses IFR data structures and reformats them into a cleaner, more structured format suitable for analysis or integration with the main UEFI Editor application [IFR-Formatter/IFR-Formatter.js:76-150]().

### Data Processing Workflow

```mermaid
flowchart TD
    A["IFRExtractor-RS Output"] --> B["IFR-Formatter.js"]
    B --> C["Version Check"]
    C --> D{"Update Available?"}
    D -->|Yes| E["Auto-Update Script"]
    D -->|No| F["Validate Input"]
    E --> G["Restart Process"]
    F --> H{"Valid Format?"}
    H -->|No| I["Error Message"]
    H -->|Yes| J["Parse VarStores"]
    J --> K["Process Forms"]
    K --> L["Format Questions"]
    L --> M["Generate Output"]
    M --> N["formatted_filename.txt"]
    
    O["currentVersion"] --> C
    P["wantedIFRExtractorVersions"] --> F
    Q["varStores object"] --> J
    R["returnForm function"] --> K
```

Sources: [IFR-Formatter/IFR-Formatter.js:1-150]()

### Data Structure Processing

The formatter recognizes and processes several IFR data structures:

| Structure Type | Pattern Match | Output Format |
|---|---|---|
| VarStore | `VarStore Guid: (...), VarStoreId: (...), Size: (...), Name: "(...)"` | Stored in `varStores` object mapping |
| Form | `Form FormId: (...), Title: "(...)"` | Sets `currentForm` context |
| String | `String Prompt: "(...)", Help: "(...)", QuestionFlags: (...)`| Formatted prompt with form context |
| Numeric | `Numeric Prompt: "(...)", Help: "(...)", QuestionFlags: (...), VarStoreId: (...), VarOffset: (...)`| Prompt with VarStore, offset, size, min/max/step |
| CheckBox | `CheckBox Prompt: "(...)", Help: "(...)", QuestionFlags: (...), VarStoreId: (...), VarOffset: (...)`| Prompt with VarStore and offset |
| OneOf | `OneOf Prompt: "(...)", Help: "(...)", QuestionFlags: (...), VarStoreId: (...), VarOffset: (...)`| Prompt with VarStore, offset, and size |
| OneOfOption | `OneOfOption Option: "(...)" Value: (...)`| Option name with hex value |

Sources: [IFR-Formatter/IFR-Formatter.js:82-143]()

### Usage and Integration

The tool is designed to be used as a command-line utility:

```bash
node IFR-Formatter.js <input_file_path>
```

The formatter generates a new file with the prefix `formatted_` in the same directory as the input file. This formatted output can then be used as one of the four required files for the main UEFI Editor web application.

Sources: [IFR-Formatter/IFR-Formatter.js:52-149]()

## Bug Reporting System

The repository includes a structured bug reporting system using GitHub Issues with a comprehensive template that ensures all necessary information is collected for effective debugging.

### Issue Template Structure

The bug report template is implemented as a YAML configuration that creates a structured form for users to fill out. This template requires specific technical information needed to reproduce and diagnose UEFI modification issues.

```mermaid
flowchart TD
    A["Bug Report Submission"] --> B["UEFI Download URL"]
    B --> C["Modification Status"]
    C --> D["Flashing Method"]
    D --> E["Stock UEFI Test"]
    E --> F["File Hash Validation"]
    F --> G["Setup SCT SHA256"]
    G --> H["IFR TXT SHA256"]
    H --> I["AMITSE SCT SHA256"]
    I --> J["Setupdata BIN SHA256"]
    J --> K["Data JSON Upload"]
    K --> L["Final ROM SHA256"]
    L --> M["Expected Outcome"]
    M --> N["Actual Outcome"]
    N --> O["Issue Created"]
    
    P["Required Validation"] --> B
    P --> C
    P --> D
    P --> E
    P --> G
    P --> H
    P --> I
    P --> J
    P --> K
    P --> L
    P --> M
    P --> N
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:1-87]()

### Required Information Categories

The bug report template collects information in several categories:

**Source Verification**: Users must provide the official URL to the UEFI they attempted to modify, ensuring only official downloads from motherboard vendors are investigated [.github/ISSUE_TEMPLATE/bug_report.yaml:5-10]().

**Modification Context**: The template distinguishes between modifications of stock versus previously modified UEFI files [.github/ISSUE_TEMPLATE/bug_report.yaml:12-19]().

**Flashing Details**: Information about the flashing method used and whether stock UEFI was successfully flashed with the same method [.github/ISSUE_TEMPLATE/bug_report.yaml:21-35]().

**File Integrity**: SHA256 hashes for all four required input files:
- Setup SCT file [.github/ISSUE_TEMPLATE/bug_report.yaml:37-41]()
- IFR Extractor output TXT file [.github/ISSUE_TEMPLATE/bug_report.yaml:43-47]()
- AMITSE SCT file [.github/ISSUE_TEMPLATE/bug_report.yaml:49-53]()
- Setupdata BIN file [.github/ISSUE_TEMPLATE/bug_report.yaml:55-59]()

**Modification Data**: The template requires the `data.json` file containing the specific modifications attempted, with instructions to limit it to the problematic setting for easier debugging [.github/ISSUE_TEMPLATE/bug_report.yaml:61-66]().

**Result Verification**: SHA256 hash of the final modified UEFI file [.github/ISSUE_TEMPLATE/bug_report.yaml:68-72]().

**Outcome Documentation**: Detailed descriptions of both expected and actual outcomes, with support for image attachments [.github/ISSUE_TEMPLATE/bug_report.yaml:74-86]().

### Integration with Main Application

The bug reporting system is designed to work seamlessly with the main UEFI Editor application workflow:

```mermaid
graph LR
    A["UEFI Editor Web App"] --> B["User Modifies Settings"]
    B --> C["Downloads Modified Files"]
    C --> D["Flashes UEFI"]
    D --> E{"Issue Occurs?"}
    E -->|Yes| F["Gather Required Info"]
    E -->|No| G["Success"]
    F --> H["File Hashes"]
    F --> I["data.json Export"]
    F --> J["Flashing Details"]
    H --> K["Bug Report Template"]
    I --> K
    J --> K
    K --> L["GitHub Issue Created"]
    
    M["parseData function"] -.-> I
    N["downloadModifiedFiles function"] -.-> H
    O["FormUi component"] -.-> I
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:1-87]()

The structured nature of this bug reporting system ensures that developers have all the necessary technical details to reproduce issues and provide effective support for UEFI modification problems.

---

# Page: IFR Formatter

# IFR Formatter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IFR-Formatter/IFR-Formatter.js](IFR-Formatter/IFR-Formatter.js)
- [tsconfig.app.json](tsconfig.app.json)

</details>



## Purpose and Scope

The IFR Formatter is a standalone Node.js utility that processes verbose output from IFRExtractor-RS and converts it into a clean, readable format optimized for use with the setup_var_cv command-line method. This tool serves as a bridge between raw IFR (Internal Forms Representation) data and the formatted variable information needed for direct UEFI variable modification.

For information about the setup_var_cv method that uses this formatted output, see [Command-Line Method (setup_var_cv)](#2.2). For details about the web-based UEFI Editor that processes similar data differently, see [Web Interface Method](#2.1).

## System Overview

The IFR Formatter operates as a standalone script that transforms verbose IFRExtractor-RS output into a structured format containing variable stores, offsets, and option values needed for UEFI variable manipulation.

### IFR Formatter Workflow

```mermaid
flowchart TD
    A["IFRExtractor-RS Output"] --> B["IFR-Formatter.js"]
    B --> C["Version Check"]
    C --> D["Input Validation"]
    D --> E["IFR Parsing Engine"]
    E --> F["Formatted Output File"]
    
    G["Auto-Update Check"] --> H["GitHub Master Branch"]
    H --> I["Self-Update if Needed"]
    I --> B
    
    J["VarStore Mapping"] --> E
    K["Form Context Tracking"] --> E
    L["Element Extraction"] --> E
    
    E --> M["returnForm Function"]
    E --> N["Pattern Matching"]
    E --> O["Format Conversion"]
```

Sources: [IFR-Formatter/IFR-Formatter.js:1-151]()

## Input Requirements and Compatibility

The IFR Formatter has specific requirements for input data format and IFRExtractor-RS version compatibility.

### Compatibility Matrix

| Component | Supported Versions | Validation |
|-----------|-------------------|------------|
| IFRExtractor-RS | 1.5.1, 1.6.0 | Program version check |
| Extraction Mode | UEFI only | Mode validation |
| Output Format | Verbose | Regex pattern check |

### Input Validation Process

```mermaid
flowchart TD
    A["Input File"] --> B["Check IFRExtractor Version"]
    B --> C{"Version 1.5.1 or 1.6.0?"}
    C -->|No| D["Exit with Error"]
    C -->|Yes| E["Check Extraction Mode"]
    E --> F{"Mode = UEFI?"}
    F -->|No| G["Exit with Error"]
    F -->|Yes| H["Check Verbose Format"]
    H --> I{"Contains { .* } patterns?"}
    I -->|No| J["Exit with Error"]
    I -->|Yes| K["Begin Parsing"]
```

The validation logic is implemented in [IFR-Formatter/IFR-Formatter.js:56-74](), which checks for compatible IFRExtractor-RS versions, UEFI extraction mode, and verbose output format.

Sources: [IFR-Formatter/IFR-Formatter.js:10-74]()

## Parsing Logic and Supported Elements

The IFR Formatter uses regular expression pattern matching to extract and process different types of form elements from the IFR data.

### Supported IFR Elements

```mermaid
graph TB
    A["IFR Input Stream"] --> B["Line-by-Line Processing"]
    B --> C["VarStore Pattern"]
    B --> D["Form Pattern"]
    B --> E["String Pattern"]
    B --> F["Numeric Pattern"]
    B --> G["CheckBox Pattern"]
    B --> H["OneOf Pattern"]
    B --> I["OneOfOption Pattern"]
    
    C --> J["varStores Object"]
    D --> K["currentForm Variable"]
    E --> L["returnForm + Prompt"]
    F --> M["returnForm + VarStore + Offset + Size + Min/Max"]
    G --> N["returnForm + VarStore + Offset"]
    H --> O["returnForm + VarStore + Offset + Size"]
    I --> P["Option Name + Hex Value"]
```

### Pattern Matching Implementation

The parser uses specific regex patterns defined in [IFR-Formatter/IFR-Formatter.js:82-98]():

| Element Type | Key Extracted Data | Output Format |
|--------------|-------------------|---------------|
| VarStore | GUID, ID, Size, Name | Stored in `varStores` object |
| Form | FormId, Title | Sets `currentForm` context |
| String | Prompt, Help, Flags | Form context + Prompt |
| Numeric | Prompt, VarStore, Offset, Size, Min/Max | Detailed variable info |
| CheckBox | Prompt, VarStore, Offset | Boolean variable info |
| OneOf | Prompt, VarStore, Offset, Size | Enumeration variable info |
| OneOfOption | Option name, Value | Indented option with hex value |

Sources: [IFR-Formatter/IFR-Formatter.js:78-143]()

## Output Format Structure

The IFR Formatter generates a clean, structured output file with consistent formatting for different element types.

### Output Format Specifications

```mermaid
flowchart TD
    A["Formatted Output"] --> B["Form Context Padding"]
    A --> C["Variable Information"]
    A --> D["Option Values"]
    
    B --> E["120 spaces + Form Title"]
    C --> F["Prompt | VarStore | VarOffset | Size"]
    C --> G["Min/Max/Step for Numeric"]
    D --> H["4 spaces + Option: 0xValue"]
    
    I["returnForm Function"] --> B
    J["VarStore Lookup"] --> C
    K["Hex Conversion"] --> D
```

The `returnForm` function in [IFR-Formatter/IFR-Formatter.js:4-6]() provides consistent spacing (120 characters) before each form title to ensure proper alignment in the output.

### Sample Output Structure

```
                                                                                                                CPU Features
Advanced BIOS Features | VarStore: Setup | VarOffset: 0x123 | Size: 0x1
    Min: 0 | Max: 255 | Step: 1
                                                                                                                CPU Features  
CPU Core Enablement | VarStore: Setup | VarOffset: 0x124 | Size: 0x1
    Disabled: 0x0
    Enabled: 0x1
```

Sources: [IFR-Formatter/IFR-Formatter.js:4-6](), [IFR-Formatter/IFR-Formatter.js:108-143]()

## Auto-Update Mechanism

The IFR Formatter includes a self-updating capability that checks for newer versions from the GitHub repository and automatically updates itself if needed.

### Version Management System

```mermaid
sequenceDiagram
    participant Script as "IFR-Formatter.js"
    participant GitHub as "GitHub Master Branch"
    participant FileSystem as "Local File System"
    
    Script->>GitHub: Fetch latest script version
    GitHub-->>Script: Return script content
    Script->>Script: Extract version from content
    Script->>Script: Compare with current version
    alt Version is newer
        Script->>FileSystem: Overwrite current script
        Script->>Script: Exit with update message
    else Version is same or older
        Script->>Script: Continue with normal execution
    end
```

The version checking logic in [IFR-Formatter/IFR-Formatter.js:15-50]() implements semantic versioning comparison (major.minor.patch) and automatically updates the script file if a newer version is detected.

Sources: [IFR-Formatter/IFR-Formatter.js:8-50]()

## Usage Workflow

The IFR Formatter integrates into the broader UEFI modification workflow as a preprocessing step for the setup_var_cv method.

### Complete Usage Process

```mermaid
flowchart TD
    A["Extract BIOS Image"] --> B["Run IFRExtractor-RS with --verbose"]
    B --> C["Save IFR Output to File"]
    C --> D["node IFR-Formatter.js <ifr-file>"]
    D --> E["Auto-Update Check"]
    E --> F["Input Validation"]
    F --> G["Parse IFR Data"]
    G --> H["Generate formatted_<filename>"]
    H --> I["Use with setup_var_cv Commands"]
    
    J["Script Self-Update"] --> E
    K["Error Messages"] --> F
```

The formatter creates an output file with the prefix `formatted_` in the same directory as the input file, as implemented in [IFR-Formatter/IFR-Formatter.js:146-149]().

### Command Line Usage

```bash
node IFR-Formatter.js input_file.txt
# Generates: formatted_input_file.txt
```

Sources: [IFR-Formatter/IFR-Formatter.js:52-151]()

---

# Page: Bug Reporting and Issue Templates

# Bug Reporting and Issue Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [images/usage/1.png](images/usage/1.png)
- [images/usage/2.jpg](images/usage/2.jpg)
- [images/usage/3.png](images/usage/3.png)
- [images/usage/4.png](images/usage/4.png)

</details>



This document covers the bug reporting system for the UEFI Editor project, including the structured issue template, required information, and validation requirements. The bug reporting system is designed to collect comprehensive diagnostic information needed to reproduce and resolve UEFI modification issues.

For information about the actual file processing and modification functionality, see [Technical Architecture](#3). For user-facing troubleshooting guides, see [File Upload and Validation](#2.3).

## Bug Report Template Structure

The UEFI Editor project uses a structured GitHub issue template defined in [.github/ISSUE_TEMPLATE/bug_report.yaml:1-87](). This template enforces collection of essential diagnostic information through required fields and dropdown validations.

### Bug Report Workflow

```mermaid
flowchart TD
    A["User encounters issue"] --> B["Navigate to GitHub Issues"]
    B --> C["Select Bug Report template"]
    C --> D["Fill required fields"]
    
    D --> E["UEFI Download URL"]
    D --> F["Modification Status"]
    D --> G["Flashing Method"]
    D --> H["Stock Testing Status"]
    D --> I["File Hashes"]
    D --> J["data.json attachment"]
    D --> K["Expected vs Actual outcomes"]
    
    E --> L["Validation checks"]
    F --> L
    G --> L
    H --> L
    I --> L
    J --> L
    K --> L
    
    L --> M["Submit issue"]
    M --> N["Developer investigation"]
    
    style L fill:#f9f9f9
    style M fill:#e8f5e8
```

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yaml:1-87]()

### Template Field Categories

The bug report template organizes required information into several categories:

| Category | Fields | Purpose |
|----------|--------|---------|
| **UEFI Source** | Download URL, Stock vs Modified | Verify authenticity and baseline |
| **Flashing Process** | Method, Stock testing success | Validate flashing capability |
| **File Integrity** | SHA256 hashes of 4 files | Ensure file corruption isn't the cause |
| **Modification Data** | `data.json` attachment | Reproduce exact modification attempt |
| **Outcomes** | Expected vs Actual results | Understand the specific failure |

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yaml:4-86]()

## Required Information Fields

### UEFI Source Validation

```mermaid
graph TD
    A["bug_report.yaml"] --> B["uefi-download field"]
    B --> C["Official vendor URL required"]
    B --> D["is-modified dropdown"]
    
    D --> E["Previously modified"]
    D --> F["Stock"]
    
    C --> G["Validation: required=true"]
    E --> G
    F --> G
    
    style A fill:#f9f9f9
    style G fill:#e8f5e8
```

The template requires the official download URL from motherboard vendors and clarification of whether the UEFI was previously modified or stock. This helps developers focus on official firmware only.

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yaml:4-19]()

### Flashing Method Documentation

The template captures flashing methodology through two related fields:

- `flashing-method`: Free text describing the method used (e.g., "motherboard's flashback feature")
- `tested`: Dropdown requiring confirmation that stock UEFI flashing was tested successfully

This ensures the user has validated their flashing process before reporting modification issues.

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yaml:20-35]()

### File Hash Requirements

```mermaid
graph LR
    A["File Hash Validation"] --> B["setup-sct-sha256"]
    A --> C["setup-txt-sha256"]
    A --> D["amitse-sct-sha256"]
    A --> E["setupdata-bin-sha256"]
    A --> F["final-rom-sha256"]
    
    B --> G["Setup PE32 Section"]
    C --> H["IFRExtractor output"]
    D --> I["AMITSE PE32 Section"]
    E --> J["setupdata Body"]
    F --> K["Modified UEFI ROM"]
    
    style A fill:#f9f9f9
    style G fill:#e8f5e8
    style H fill:#e8f5e8
    style I fill:#e8f5e8
    style J fill:#e8f5e8
    style K fill:#e8f5e8
```

The template requires SHA256 hashes for all five critical files:
- Unmodified Setup SCT [.github/ISSUE_TEMPLATE/bug_report.yaml:37-41]()
- IFR Extractor output TXT [.github/ISSUE_TEMPLATE/bug_report.yaml:42-47]()
- Unmodified AMITSE SCT [.github/ISSUE_TEMPLATE/bug_report.yaml:48-53]()
- Unmodified Setupdata BIN [.github/ISSUE_TEMPLATE/bug_report.yaml:54-59]()
- Final modified UEFI ROM [.github/ISSUE_TEMPLATE/bug_report.yaml:67-72]()

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yaml:37-72]()

## Modification Data Requirements

### data.json Attachment

```mermaid
sequenceDiagram
    participant User
    participant Template as "bug_report.yaml"
    participant Field as "data-json textarea"
    participant Developer
    
    User->>Template: Fill bug report
    Template->>Field: Require data.json attachment
    Field-->>User: "Limit to problematic setting"
    User->>Field: Attach modification data
    Field->>Developer: Provide exact reproduction case
    
    Note over Field: Required field with guidance
    Note over Developer: Can reproduce issue exactly
```

The template requires attachment of the `data.json` file containing the modification attempt, with guidance to limit it to the problematic setting for easier debugging [.github/ISSUE_TEMPLATE/bug_report.yaml:60-66]().

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yaml:60-66]()

### Outcome Documentation

The template requires detailed descriptions of both expected and actual outcomes:

- `expected-outcome`: Detailed description with optional image attachments [.github/ISSUE_TEMPLATE/bug_report.yaml:73-79]()
- `actual-outcome`: Detailed description with optional image attachments [.github/ISSUE_TEMPLATE/bug_report.yaml:80-86]()

Both fields are required and support image attachments for visual documentation of the issue.

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yaml:73-86]()

## Template Validation System

### Field Validation Structure

```mermaid
graph TD
    A["YAML Template Structure"] --> B["Input Fields"]
    A --> C["Dropdown Fields"]
    A --> D["Textarea Fields"]
    
    B --> E["validations.required: true"]
    C --> F["validations.required: true"]
    D --> G["validations.required: true"]
    
    B --> H["7 input fields with hashes/URLs"]
    C --> I["2 dropdown fields with options"]
    D --> J["2 textarea fields for outcomes"]
    
    style A fill:#f9f9f9
    style E fill:#e8f5e8
    style F fill:#e8f5e8
    style G fill:#e8f5e8
```

All fields in the template include `validations.required: true`, ensuring no critical information can be omitted when submitting a bug report.

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yaml:10-86]()

### GitHub Integration

The template integrates with GitHub's issue system through:
- YAML schema validation for proper field structure
- Required field enforcement preventing submission of incomplete reports
- Dropdown options limiting choices to valid values
- Description text providing guidance for each field

This structured approach ensures consistent, actionable bug reports that contain all information needed for investigation and reproduction.

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yaml:1-3]()