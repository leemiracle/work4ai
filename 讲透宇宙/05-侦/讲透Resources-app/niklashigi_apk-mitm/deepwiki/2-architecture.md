<!-- source: DeepWiki mcp.deepwiki.com · repo niklashigi/apk-mitm · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/cli.ts](src/cli.ts)
- [src/index.ts](src/index.ts)

</details>



This document provides a comprehensive overview of the APK-MITM system architecture and component organization. It explains how the different parts of the system work together to achieve the goal of patching Android APK files for HTTPS traffic inspection. For information about specific patching tasks, see [Patching Tasks](#4).

## System Overview

APK-MITM follows a modular architecture designed around a central CLI interface that orchestrates various patching operations. The system handles both individual APK files and app bundles (XAPK, APKS) through specialized patching processes.

```mermaid
graph TD
    User(("User")) -->|"invokes"| CLI["CLI Interface"]
    CLI -->|"orchestrates"| PatchAPK["APK Patching"]
    CLI -->|"orchestrates"| PatchAppBundle["App Bundle Patching"]
    
    PatchAPK -->|"applies"| Tasks["Task Orchestration"]
    PatchAppBundle -->|"uses"| PatchAPK
    
    Tasks --> ModifyManifest["Modify Manifest"]
    Tasks --> DisableCertPinning["Disable Certificate Pinning"]
    Tasks --> CreateNetSecConfig["Create Network Security Config"]
    Tasks --> CopyCertificate["Copy Certificate File"]
    
    PatchAPK -->|"uses"| Tools["External Tools"]
    
    subgraph "External Tools"
        Tools --> Apktool["Apktool"]
        Tools --> UberApkSigner["UberApkSigner"]
    end
    
    subgraph "Utilities"
        Utilities["Utility Functions"]
        Utilities --> ObserveProcess["Process Observation"]
        Utilities --> FileSystem["FS Operations"]
        Utilities --> DownloadTools["Tool Download"]
    end
    
    CLI -->|"uses"| Utilities
    Tasks -->|"uses"| Utilities
    Tools -->|"uses"| Utilities
```

Sources: [src/cli.ts](), [src/index.ts]()

## Core Components

The APK-MITM system consists of several core components that work together:

1. **CLI Interface**: Entry point that processes user arguments, sets up the environment, and initiates the appropriate patching task.

2. **Patching Tasks**:
   - **APK Patching**: Handles patching of individual APK files
   - **App Bundle Patching**: Manages extraction, patching, and repackaging of app bundles (XAPK, APKS)

3. **Patch Operations**:
   - Manifest modification
   - Certificate pinning disablement
   - Network security configuration creation
   - Certificate file integration

4. **External Tool Integration**:
   - Apktool: For APK decoding/encoding
   - UberApkSigner: For signing patched APKs

5. **Utility Functions**:
   - File system operations
   - Process observation
   - Tool downloading and caching

Sources: [src/cli.ts:16-29](), [src/cli.ts:41-151]()

## Processing Flow

The following diagram illustrates the end-to-end flow of APK-MITM's patching process:

```mermaid
flowchart TB
    Start(["CLI Invocation"]) --> ParseArgs["Parse Arguments"]
    ParseArgs --> DetermineTask["Determine Task Type"]
    
    DetermineTask -->|"APK"| DecodeAPK["Decode APK with Apktool"]
    DetermineTask -->|"XAPK/APKS Bundle"| ExtractBundle["Extract Bundle"]
    
    ExtractBundle --> IdentifyBaseAPK["Identify Base APK"]
    IdentifyBaseAPK --> DecodeAPK
    
    DecodeAPK --> ApplyPatches["Apply Patches"]
    
    ApplyPatches --> ModManifest["Modify AndroidManifest.xml"]
    ApplyPatches --> CreateNSC["Create Network Security Config"]
    ApplyPatches --> DisablePinning["Disable Certificate Pinning"]
    ApplyPatches -->|"If provided"| AddCert["Add Certificate"]
    
    ModManifest --> WaitFlag{"Wait Flag?"}
    CreateNSC --> WaitFlag
    DisablePinning --> WaitFlag
    AddCert --> WaitFlag
    
    WaitFlag -->|"Yes"| UserMod["Wait for User Modifications"]
    WaitFlag -->|"No"| BuildAPK
    UserMod --> BuildAPK["Encode APK with Apktool"]
    
    BuildAPK --> SignAPK["Sign APK with UberApkSigner"]
    
    SignAPK -->|"Single APK"| OutputAPK["Output Patched APK"]
    SignAPK -->|"Bundle"| RepackBundle["Repackage Bundle"]
    RepackBundle --> OutputBundle["Output Patched Bundle"]
    
    OutputAPK --> End(["Completed"])
    OutputBundle --> End
```

Sources: [src/cli.ts:157-204](), [package.json:31-43]()

## TaskOptions Structure

The `TaskOptions` interface serves as a configuration container for patching operations, encapsulating all necessary parameters:

```mermaid
classDiagram
    class TaskOptions {
      +string inputPath
      +string outputPath
      +boolean skipDecode
      +boolean skipPatches
      +boolean debuggable
      +string certificatePath
      +string mapsApiKey
      +Apktool apktool
      +UberApkSigner uberApkSigner
      +string tmpDir
      +boolean wait
      +boolean isAppBundle
    }
    
    class Tool {
      <<abstract>>
      +string name
      +object version
    }
    
    class Apktool {
      +decode(inputPath, outputPath)
      +encode(inputPath, outputPath, useAapt2)
    }
    
    class UberApkSigner {
      +sign(inputPaths, options)
    }
    
    TaskOptions --> Apktool : contains
    TaskOptions --> UberApkSigner : contains
    Tool <|-- Apktool : extends
    Tool <|-- UberApkSigner : extends
```

Sources: [src/cli.ts:16-29](), [src/cli.ts:79-83]()

## Component Interaction

The following diagram shows how different components interact during the patching process:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Interface"
    participant TaskDeterminer as "Task Determiner"
    participant PatchAPK as "APK Patcher"
    participant PatchBundle as "App Bundle Patcher"
    participant Tools as "External Tools"
    participant Patches as "Patching Tasks"
    
    User->>CLI: Invoke with arguments
    CLI->>TaskDeterminer: Determine task type
    
    alt APK File
        TaskDeterminer->>PatchAPK: Create APK patching task
    else App Bundle
        TaskDeterminer->>PatchBundle: Create bundle patching task
        PatchBundle->>PatchAPK: Use for patching extracted APK
    end
    
    PatchAPK->>Tools: Decode APK
    PatchAPK->>Patches: Apply patches
    
    Patches->>Patches: Modify manifest
    Patches->>Patches: Disable certificate pinning
    Patches->>Patches: Create network security config
    Patches->>Patches: Add certificate (if provided)
    
    PatchAPK->>Tools: Encode APK
    PatchAPK->>Tools: Sign APK
    
    alt App Bundle
        PatchAPK->>PatchBundle: Return patched APK
        PatchBundle->>PatchBundle: Repackage bundle
    end
    
    CLI->>User: Return patched output
```

Sources: [src/cli.ts:94-146]()

## External Dependencies

APK-MITM relies on several external tools and libraries:

1. **Core External Tools**:
   - **Apktool**: Used for decoding and encoding APK files
   - **UberApkSigner**: Used for signing patched APK files

2. **Node.js Dependencies**:
   - Process execution: `execa`
   - File system operations: Node.js built-in, enhanced with custom utilities
   - Command-line interface: `yargs-parser`
   - Task visualization: `listr`, `rxjs`
   - XML manipulation: `xml-js`
   - Temporary file management: `tempy`
   - Archive handling: `@tybys/cross-zip`

```mermaid
graph TD
    APK_MITM["APK-MITM System"] -->|"uses"| Apktool["Apktool (Java)"]
    APK_MITM -->|"uses"| UberApkSigner["UberApkSigner (Java)"]
    
    APK_MITM -->|"depends on"| NodeLibs["Node.js Libraries"]
    
    subgraph "Node.js Dependencies"
        NodeLibs --> Execa["execa"]
        NodeLibs --> YargsParser["yargs-parser"]
        NodeLibs --> Listr["listr"]
        NodeLibs --> RxJS["rxjs"]
        NodeLibs --> XMLJS["xml-js"]
        NodeLibs --> Tempy["tempy"]
        NodeLibs --> CrossZip["@tybys/cross-zip"]
        NodeLibs --> FSUtils["fs utilities"]
    end
    
    APK_MITM -->|"outputs"| PatchedAPK["Patched APK/Bundle"]
    APK_MITM -->|"requires input"| OriginalAPK["Original APK/Bundle"]
```

Sources: [package.json:31-43]()

## Error Handling Architecture

APK-MITM implements a structured error handling system to provide meaningful feedback to users:

```mermaid
graph TD
    Error["Error Occurs"] --> ErrorType{"Error Type?"}
    
    ErrorType -->|"UserError"| SimpleMessage["Display Simple Message"]
    ErrorType -->|"Command Error"| FormatCommand["Format Command Error"]
    ErrorType -->|"Other Error"| ShowStack["Show Stack Trace"]
    
    FormatCommand --> Highlight["Highlight Important Messages"]
    FormatCommand --> DeEmphasize["De-emphasize Less Relevant Info"]
    
    Highlight --> Display["Display to User"]
    DeEmphasize --> Display
    SimpleMessage --> Display
    ShowStack --> Display
    
    Display --> ShowLogs["Show Path to Full Logs"]
    ShowLogs --> CheckArch{"ARM Architecture?"}
    
    CheckArch -->|"Yes"| ShowWarning["Show ARM Warning"]
    CheckArch -->|"No"| Exit["Exit Process"]
    
    ShowWarning --> Exit
```

Sources: [src/cli.ts:206-300]()

## Development Considerations

The architecture of APK-MITM is designed to be:

1. **Modular**: Different components have specific responsibilities
2. **Extensible**: New patching methods can be added
3. **User-friendly**: Detailed error messages and progress reporting
4. **Cross-platform**: Works on various operating systems

The system has special handling for ARM-based systems, which are not officially supported, and includes detailed logging to help with troubleshooting.

Sources: [src/cli.ts:291-300](), [package.json:28-30]()

---

