<!-- source: DeepWiki mcp.deepwiki.com · repo niklashigi/apk-mitm · page 3 Core System · fetched 2026-11-16 -->

# Core System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli.ts](src/cli.ts)
- [src/index.ts](src/index.ts)

</details>



The Core System of APK-MITM is the central orchestration layer that coordinates the various patching operations, handles task execution, and provides the main control flow for the application. This page covers the fundamental components and processes that make APK-MITM function as a coherent system for patching Android applications.

For information about specific patching operations, see [Patching Tasks](#4), and for details about the command-line interface specifically, see [Command-Line Interface](#3.1).

## Core Components

The Core System consists of several key components that work together to provide the main functionality of APK-MITM:

```mermaid
flowchart TB
    User(["User"]) -- "invokes" --> CLI["CLI (cli.ts)"]
    CLI -- "determines task" --> TaskDetermination["Task Determination"]
    TaskDetermination -- "APK file" --> PatchAPK["patchApk()"]
    TaskDetermination -- "App Bundle (.xapk/.apks)" --> AppBundlePatching["patchXapkBundle()/patchApksBundle()"]
    
    PatchAPK -- "uses" --> ApplyPatches["applyPatches()"]
    AppBundlePatching -- "extracts and uses" --> PatchAPK
    
    subgraph "Core System"
        TaskDetermination
        PatchAPK
        AppBundlePatching
        TaskOptions["TaskOptions interface"]
    end
    
    PatchAPK -- "configured via" --> TaskOptions
    AppBundlePatching -- "configured via" --> TaskOptions
    
    CLI -- "initializes" --> Tools["External Tools"]
    Tools -- "used by" --> PatchAPK
    
    subgraph "External Tools"
        Apktool["Apktool"]
        UberApkSigner["UberApkSigner"]
    end
    
    Tools --- Apktool
    Tools --- UberApkSigner
```

Sources: [src/cli.ts:8-12](), [src/cli.ts:157-204]()

### Main Components

1. **CLI Interface**: The entry point that parses command-line arguments and initiates the patching process
2. **Task Determination**: Logic that identifies the type of input file and selects the appropriate patching strategy
3. **APK Patching**: Core functionality for patching individual APK files
4. **App Bundle Handling**: Specialized processing for Android App Bundles (XAPK and APKS formats)
5. **Task Options**: Configuration structure that controls how patching is performed

Sources: [src/cli.ts:16-29](), [src/cli.ts:41-152]()

## Core System Workflow

The Core System follows a distinct workflow from initialization to completion:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "CLI"
    participant TaskDet as "Task Determination"
    participant Tools as "External Tools"
    participant Task as "Patching Task"
    participant FS as "File System"
    
    User->>CLI: Execute with arguments
    CLI->>CLI: Parse arguments
    CLI->>TaskDet: Determine task type
    
    alt Is directory
        TaskDet-->>CLI: patchApk with skipDecode=true
    else Is .apk file
        TaskDet-->>CLI: patchApk
    else Is .xapk file
        TaskDet-->>CLI: patchXapkBundle
    else Is .apks/.zip file
        TaskDet-->>CLI: patchApksBundle
    end
    
    CLI->>FS: Create temporary directory
    CLI->>Tools: Initialize Apktool
    CLI->>Tools: Initialize UberApkSigner
    
    CLI->>Task: Create task with options
    CLI->>Task: Run task
    
    Task-->>CLI: Task completed
    
    CLI->>User: Display success message
    CLI->>FS: Clean up temporary files
```

Sources: [src/cli.ts:41-151](), [src/cli.ts:157-204]()

## Task Options Configuration

The Core System uses a standardized `TaskOptions` interface to configure the patching operations. This provides a consistent way to pass settings and dependencies to the various patching tasks.

| Option | Type | Description |
|--------|------|-------------|
| `inputPath` | string | Path to the input APK or bundle file |
| `outputPath` | string | Path where the patched file will be saved |
| `skipPatches` | boolean | Whether to skip applying the actual patches |
| `certificatePath` | string? | Optional path to a certificate file |
| `mapsApiKey` | string? | Optional Google Maps API key |
| `apktool` | Apktool | Initialized Apktool instance |
| `uberApkSigner` | UberApkSigner | Initialized UberApkSigner instance |
| `tmpDir` | string | Path to the temporary directory |
| `wait` | boolean | Whether to pause for manual modifications |
| `isAppBundle` | boolean | Whether the input is an app bundle |
| `debuggable` | boolean | Whether to make the app debuggable |
| `skipDecode` | boolean | Whether to skip the decoding step |

Sources: [src/cli.ts:16-29]()

## Task Determination Process

A key responsibility of the Core System is determining which task to run based on the input file:

```mermaid
flowchart TD
    Start["determineTask()"] --> CheckFileType["Check if input is file or directory"]
    
    CheckFileType -- "Directory" --> CheckYAML["Check for apktool.yml"]
    CheckYAML -- "Not found" --> Error["Throw UserError"]
    CheckYAML -- "Found" --> SetupDir["Setup for decoded directory:\n- skipDecode = true\n- taskFunction = patchApk"]
    
    CheckFileType -- "File" --> CheckExtension["Check file extension"]
    
    CheckExtension -- ".apk" --> SetupAPK["Setup for APK:\n- taskFunction = patchApk"]
    CheckExtension -- ".xapk" --> SetupXAPK["Setup for XAPK:\n- isAppBundle = true\n- taskFunction = patchXapkBundle"]
    CheckExtension -- ".apks/.zip" --> SetupAPKS["Setup for APKS:\n- isAppBundle = true\n- taskFunction = patchApksBundle"]
    CheckExtension -- "Other" --> ShowError["Show unsupported extension error"]
    
    SetupDir --> ReturnResult["Return task configuration"]
    SetupAPK --> ReturnResult
    SetupXAPK --> ReturnResult
    SetupAPKS --> ReturnResult
```

Sources: [src/cli.ts:157-204]()

## Error Handling

The Core System includes comprehensive error handling to provide clear feedback when issues occur during the patching process.

1. **User Errors**: Custom errors that indicate user-related issues (like invalid input)
2. **Command Errors**: Issues encountered when executing external tools like Apktool
3. **System Errors**: Other errors that might occur during processing

When an error occurs, the system:
1. Formats the error message for readability
2. Displays the location of log files
3. Exits with the appropriate status code

Sources: [src/cli.ts:132-150](), [src/cli.ts:206-231]()

## Temporary File Management

The Core System manages temporary files and directories throughout the patching process:

1. Creates a temporary directory for processing files
2. Stores log outputs in a subdirectory for troubleshooting
3. Cleans up temporary files after completion (unless `--keep-tmp-dir` is specified)

On Windows systems, the Core System includes special handling for the `EBUSY` error that can occur when attempting to delete temporary files.

Sources: [src/cli.ts:74-77](), [src/cli.ts:118-130]()

## Integration with Other Components

The Core System integrates with other major components of APK-MITM:

1. **External Tools**: Initializes and manages the Apktool and UberApkSigner tools
2. **Patching Tasks**: Executes the appropriate patching tasks based on input
3. **File System Utilities**: Manages file operations throughout the process

This integration layer ensures that all components work together seamlessly to provide the core functionality of APK-MITM.

Sources: [src/cli.ts:79-83](), [src/index.ts:1-3]()

---

