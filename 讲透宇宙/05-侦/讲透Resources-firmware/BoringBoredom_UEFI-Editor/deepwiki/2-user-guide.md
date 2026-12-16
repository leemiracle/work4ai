<!-- source: DeepWiki mcp.deepwiki.com · repo BoringBoredom/UEFI-Editor · page 2 User Guide · fetched 2026-11-16 -->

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

