<!-- source: DeepWiki mcp.deepwiki.com · repo upscayl/upscayl · page 3 Core Functionality · fetched 2026-11-19 -->

# Core Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [README.md](README.md)
- [common/types/types.d.ts](common/types/types.d.ts)
- [electron/commands/batch-upscayl.ts](electron/commands/batch-upscayl.ts)
- [electron/commands/double-upscayl.ts](electron/commands/double-upscayl.ts)
- [electron/commands/image-upscayl.ts](electron/commands/image-upscayl.ts)
- [electron/utils/get-arguments.ts](electron/utils/get-arguments.ts)
- [electron/utils/show-notification.ts](electron/utils/show-notification.ts)
- [upscayl.mp4](upscayl.mp4)

</details>



This document covers the main image upscaling capabilities that Upscayl provides to users, including the three primary upscaling modes, the underlying processing architecture, and how these features integrate with the application's technical components. 

For detailed information about the user interface components that expose these features, see [User Interface](#4). For platform-specific implementation details, see [Platform Support](#5).

## Overview

Upscayl provides three primary upscaling modes, each designed for different use cases:

| Mode | Purpose | Implementation |
|------|---------|----------------|
| **Single Image** | Upscale individual images with full control | `imageUpscayl` command |
| **Batch Processing** | Upscale entire folders of images | `batchUpscayl` command |
| **Double Upscaling** | Two-pass upscaling for maximum quality | `doubleUpscayl` command |

All modes utilize the same underlying `upscayl-ncnn` binary but with different argument configurations and processing workflows.

## Upscaling Modes Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        SingleBtn["Single Image Button"]
        BatchBtn["Batch Folder Button"]
        DoubleBtn["Double Upscale Button"]
    end
    
    subgraph "IPC Command Layer"
        SingleCmd["ELECTRON_COMMANDS.UPSCAYL"]
        BatchCmd["ELECTRON_COMMANDS.FOLDER_UPSCAYL"]
        DoubleCmd["ELECTRON_COMMANDS.DOUBLE_UPSCAYL"]
    end
    
    subgraph "Command Handlers"
        ImageUpscayl["imageUpscayl()"]
        BatchUpscayl["batchUpscayl()"]
        DoubleUpscayl["doubleUpscayl()"]
    end
    
    subgraph "Argument Builders"
        GetSingleArgs["getSingleImageArguments()"]
        GetBatchArgs["getBatchArguments()"]
        GetDoubleArgs["getDoubleUpscaleArguments()"]
        GetSecondPass["getDoubleUpscaleSecondPassArguments()"]
    end
    
    subgraph "Process Management"
        SpawnUpscayl["spawnUpscayl()"]
        UpscaylBin["upscayl-ncnn binary"]
    end
    
    SingleBtn --> SingleCmd
    BatchBtn --> BatchCmd
    DoubleBtn --> DoubleCmd
    
    SingleCmd --> ImageUpscayl
    BatchCmd --> BatchUpscayl
    DoubleCmd --> DoubleUpscayl
    
    ImageUpscayl --> GetSingleArgs
    BatchUpscayl --> GetBatchArgs
    DoubleUpscayl --> GetDoubleArgs
    DoubleUpscayl --> GetSecondPass
    
    GetSingleArgs --> SpawnUpscayl
    GetBatchArgs --> SpawnUpscayl
    GetDoubleArgs --> SpawnUpscayl
    GetSecondPass --> SpawnUpscayl
    
    SpawnUpscayl --> UpscaylBin
```

Sources: [electron/commands/image-upscayl.ts:26](), [electron/commands/batch-upscayl.ts:20](), [electron/commands/double-upscayl.ts:27](), [electron/utils/get-arguments.ts:6-247]()

## Core Processing Pipeline

All upscaling operations follow a common processing pipeline with mode-specific variations:

```mermaid
sequenceDiagram
    participant UI as "React UI"
    participant Main as "Electron Main"
    participant Args as "get-arguments.ts"
    participant Spawn as "spawn-upscayl.ts"
    participant Binary as "upscayl-ncnn"
    participant FS as "File System"
    
    UI->>Main: "UPSCAYL command with payload"
    Main->>Main: "Validate payload parameters"
    Main->>Args: "Build CLI arguments"
    Args-->>Main: "Argument array"
    Main->>Spawn: "spawnUpscayl(arguments)"
    Spawn->>Binary: "Execute with arguments"
    
    loop "Processing Loop"
        Binary-->>Main: "Progress data via stderr"
        Main-->>UI: "UPSCAYL_PROGRESS event"
        UI->>UI: "Update progress bar"
    end
    
    Binary-->>Main: "Process completion"
    Main->>FS: "Verify output file"
    Main->>Main: "Optional metadata copy"
    Main-->>UI: "UPSCAYL_DONE event"
    UI->>UI: "Display result"
```

Sources: [electron/commands/image-upscayl.ts:103-182](), [electron/utils/spawn-upscayl.ts](), [common/types/types.d.ts:3-53]()

## Payload Type System

Each upscaling mode uses a specific payload type that defines the required parameters:

```mermaid
classDiagram
    class ImageUpscaylPayload {
        +string imagePath
        +string outputPath
        +string scale
        +string model
        +string gpuId
        +ImageFormat saveImageAs
        +boolean overwrite
        +string compression
        +string customWidth
        +boolean useCustomWidth
        +number tileSize
        +boolean ttaMode
        +boolean copyMetadata
    }
    
    class BatchUpscaylPayload {
        +string batchFolderPath
        +string outputPath
        +string model
        +string gpuId
        +ImageFormat saveImageAs
        +string scale
        +string compression
        +string customWidth
        +boolean useCustomWidth
        +number tileSize
        +boolean ttaMode
        +boolean copyMetadata
    }
    
    class DoubleUpscaylPayload {
        +string imagePath
        +string outputPath
        +string scale
        +string model
        +string gpuId
        +ImageFormat saveImageAs
        +string compression
        +string customWidth
        +boolean useCustomWidth
        +number tileSize
        +boolean ttaMode
        +boolean copyMetadata
    }
    
    ImageUpscaylPayload --> imageUpscayl
    BatchUpscaylPayload --> batchUpscayl
    DoubleUpscaylPayload --> doubleUpscayl
```

Sources: [common/types/types.d.ts:3-53]()

## Common Processing Features

### Argument Construction
All modes use consistent argument building patterns through the `get-arguments.ts` module, which constructs CLI arguments for the `upscayl-ncnn` binary:

- **Model Selection**: `-m` for models path, `-n` for model name
- **Input/Output**: `-i` for input, `-o` for output
- **Scaling**: `-s` for scale factor, `-w` for custom width
- **Hardware**: `-g` for GPU ID selection
- **Format**: `-f` for output format, `-c` for compression
- **Advanced**: `-t` for tile size, `-x` for TTA mode

Sources: [electron/utils/get-arguments.ts:6-69]()

### Progress Monitoring
Each command handler implements consistent progress monitoring through stderr parsing:

- **Data Events**: Parse progress percentages and status messages
- **Error Detection**: Identify "Error" or "failed" keywords in output
- **Progress Bar**: Update Electron's progress bar via `mainWindow.setProgressBar()`
- **IPC Communication**: Send progress updates to renderer via specific event channels

Sources: [electron/commands/image-upscayl.ts:128-143](), [electron/commands/batch-upscayl.ts:74-91]()

### Error Handling
All processing modes implement standardized error handling:

- **Process Termination**: Kill child processes on error detection
- **User Notification**: Send error messages via IPC to renderer
- **System Notifications**: Show desktop notifications via `showNotification()`
- **Cleanup**: Reset progress bars and process states

Sources: [electron/commands/image-upscayl.ts:144-154](), [electron/utils/show-notification.ts:5-31]()

### File Management
Common file operations across all modes include:

- **Path Validation**: Check file existence before processing
- **Output Directory Creation**: Ensure output paths exist
- **Filename Generation**: Construct output names with model and scale suffixes
- **Metadata Preservation**: Optional EXIF data copying via `copyMetadata()`

Sources: [electron/commands/image-upscayl.ts:51-77](), [electron/commands/batch-upscayl.ts:37-44]()

This core functionality provides the foundation for all image upscaling operations in Upscayl, with each mode building upon these common patterns while implementing mode-specific logic for single images, batch processing, or multi-pass upscaling.

---

