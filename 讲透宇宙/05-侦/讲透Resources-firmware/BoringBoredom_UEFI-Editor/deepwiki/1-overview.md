<!-- source: DeepWiki mcp.deepwiki.com · repo BoringBoredom/UEFI-Editor · page 1 Overview · fetched 2026-11-16 -->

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

