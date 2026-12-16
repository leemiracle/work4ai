<!-- source: DeepWiki mcp.deepwiki.com · repo BoringBoredom/UEFI-Editor · page 3 Technical Architecture · fetched 2026-11-16 -->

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

