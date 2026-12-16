<!-- source: DeepWiki mcp.deepwiki.com · repo aseprite/aseprite · page 6 File I/O System · fetched 2026-11-12 -->

# File I/O System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/widgets/export_file.xml
- data/widgets/webp_options.xml
- src/app/commands/cmd_save_file.cpp
- src/app/commands/cmd_save_file.h
- src/app/file/bmp_format.cpp
- src/app/file/file.cpp
- src/app/file/file.h
- src/app/file/file_format.cpp
- src/app/file/file_format.h
- src/app/file/fli_format.cpp
- src/app/file/gif_format.cpp
- src/app/file/ico_format.cpp
- src/app/file/jpeg_format.cpp
- src/app/file/pcx_format.cpp
- src/app/file/png_format.cpp
- src/app/file/tga_format.cpp
- src/app/file/webp_format.cpp
- src/app/file/webp_options.h
- src/app/ui/export_file_window.cpp
- src/app/ui/export_file_window.h
- src/app/ui/layer_frame_comboboxes.cpp
- src/app/ui/layer_frame_comboboxes.h
- src/doc/frames_sequence.cpp
- src/doc/frames_sequence_tests.cpp

</details>



The File I/O System handles loading and saving documents in various file formats. It provides a pluggable architecture where format implementations register with a central manager, and file operations are orchestrated through a unified interface that supports background execution and progress reporting.

## System Architecture

The File I/O system consists of four major subsystems working together to provide file operations:

**System Architecture Diagram**
```mermaid
graph TB
    subgraph "UI Layer"
        SaveCmd["SaveFileCommand<br/>SaveFileCopyAsCommand"]
        ExportWin["ExportFileWindow"]
        FileDialog["File Selection Dialog"]
    end
    
    subgraph "File Operation Core"
        FileOp["FileOp<br/>Operation orchestration"]
        FileOpROI["FileOpROI<br/>Region of interest"]
        AbstractImage["FileAbstractImage<br/>On-the-fly transforms"]
        SaveJob["SaveFileJob<br/>Background thread"]
    end
    
    subgraph "Format System"
        FFManager["FileFormatsManager<br/>Registry"]
        FileFormat["FileFormat<br/>Base interface"]
        
        GifFormat["GifFormat"]
        PngFormat["PngFormat"]
        WebPFormat["WebPFormat"]
        JpegFormat["JpegFormat"]
        BmpFormat["BmpFormat"]
        AseFormat["AseFormat"]
        
        FileFormat <|-- GifFormat
        FileFormat <|-- PngFormat
        FileFormat <|-- WebPFormat
        FileFormat <|-- JpegFormat
        FileFormat <|-- BmpFormat
        FileFormat <|-- AseFormat
    end
    
    subgraph "Document Model"
        Doc["Doc"]
        Sprite["Sprite"]
    end
    
    SaveCmd --> ExportWin
    SaveCmd --> FileDialog
    ExportWin --> FileOpROI
    SaveCmd --> FileOp
    
    FileOp --> FileOpROI
    FileOp --> SaveJob
    FileOp --> FFManager
    FileOp --> AbstractImage
    
    FFManager --> FileFormat
    FileFormat --> Doc
    Doc --> Sprite
    
    style FileOp fill:#f9f9f9
    style FileFormat fill:#f9f9f9
    style FFManager fill:#f9f9f9
```

The subsystems are documented in detail on the following pages:
- **[File Operations](#6.1)**: `FileOp`, `FileOpROI`, `FileAbstractImage`, background job execution
- **[File Format System](#6.2)**: `FileFormat` interface, `FileFormatsManager`, format registration
- **[Export System and Options](#6.3)**: `ExportFileWindow`, export configuration UI
- **[Format Implementations](#6.4)**: Specific format details (GIF, PNG, WebP, JPEG, etc.)
- **[Sprite Sheet Export](#6.5)**: Sprite sheet generation and packing

Sources: [src/app/file/file.h:69-344](), [src/app/file/file_format.h:45-91](), [src/app/commands/cmd_save_file.cpp:47-88](), [src/app/ui/export_file_window.cpp:32-98]()
</old_str>

<old_str>
## Load and Save Workflows

### Loading Workflow

**File Loading Process Diagram**
```mermaid
flowchart TD
    Start["load_document() called"] --> CreateOp["FileOp::createLoadDocumentOperation()"]
    CreateOp --> DetectFmt["Format detection<br/>via FileFormatsManager"]
    DetectFmt --> SeqCheck{"Sequence<br/>support?"}
    SeqCheck -- "Yes" --> SeqDialog["Show sequence dialog<br/>if multiple files found"]
    SeqCheck -- "No" --> SingleFile["Single file operation"]
    SeqDialog --> PrepSeq["Prepare sequence<br/>m_seq.filename_list"]
    SingleFile --> Operate["FileOp::operate()"]
    PrepSeq --> Operate
    Operate --> FormatLoad["FileFormat::onLoad()"]
    FormatLoad --> CreateDoc["FileOp::createDocument()"]
    CreateDoc --> Done["FileOp::done()"]
    Done --> PostLoad["FileOp::postLoad()<br/>Color profile, grid"]
    PostLoad --> Return["Return Doc*"]
```

The loading process handles:
- **Format detection**: Via file extension or content inspection
- **Sequence handling**: Multiple numbered files (e.g., `frame001.png`, `frame002.png`)
- **Progress reporting**: Through `IFileOpProgress` interface
- **Error handling**: Detailed error messages via `setError()`
- **Post-processing**: Color profile handling, grid setup

Sources: [src/app/file/file.cpp:210-235](), [src/app/file/file.cpp:349-509](), [src/app/file/file.cpp:782-906]()
</old_str>
<new_str>
## Core Components

### FileOp - Operation Orchestration

`FileOp` coordinates file operations from start to finish. It manages format detection, progress reporting, error handling, and threading. Factory methods create operations for loading or saving:

```cpp
// Factory methods in FileOp class
static FileOp* createLoadDocumentOperation(
    Context* context,
    const std::string& filename,
    const int flags,
    const FileOpConfig* config = nullptr);

static FileOp* createSaveDocumentOperation(
    const Context* context,
    const FileOpROI& roi,
    const std::string& filename,
    const std::string& filenameFormat,
    const bool ignoreEmptyFrames);
```

The operation workflow:
1. **Creation**: Static factory method creates `FileOp` instance
2. **Execution**: `operate()` method delegates to format-specific implementation
3. **Completion**: `done()` method marks operation complete
4. **Post-processing**: `postLoad()` handles color profiles, user prompts

For detailed information about `FileOp` and its components, see [File Operations](#6.1).

Sources: [src/app/file/file.h:149-186](), [src/app/file/file.cpp:349-509](), [src/app/file/file.cpp:511-761]()

### FileFormat - Format Interface

`FileFormat` is the abstract base class for all format implementations. Each format registers capabilities through flags and implements load/save methods:

| Flag | Description |
|------|-------------|
| `FILE_SUPPORT_LOAD` | Format can load files |
| `FILE_SUPPORT_SAVE` | Format can save files |
| `FILE_SUPPORT_RGB` / `RGBA` | RGB/RGBA color modes |
| `FILE_SUPPORT_INDEXED` | Indexed color mode |
| `FILE_SUPPORT_FRAMES` | Multiple frames/animation |
| `FILE_SUPPORT_LAYERS` | Layer support |
| `FILE_SUPPORT_SEQUENCES` | File sequences (e.g., frame001.png, frame002.png) |
| `FILE_ENCODE_ABSTRACT_IMAGE` | Supports on-the-fly transformations |

Format implementations override virtual methods to provide format-specific behavior. See [File Format System](#6.2) for details.

Sources: [src/app/file/file_format.h:18-89](), [src/app/file/png_format.cpp:34-54](), [src/app/file/gif_format.cpp:71-84]()

### FileOpROI - Region of Interest

`FileOpROI` defines what portion of a document to export:
- Frame range (via `FramesSequence`)
- Specific bounds rectangle
- Slice selection
- Tag-based frame ranges
- Adjust by tag (relative frame numbering)

This allows exporting subsets of a document without modifying the original. See [Export System and Options](#6.3) for how users configure these options.

Sources: [src/app/file/file.h:69-103](), [src/app/file/file.cpp:278-346]()

### FileAbstractImage - On-the-Fly Transformations

`FileAbstractImage` provides an abstraction layer that allows formats to encode images with transformations applied dynamically (e.g., scaling) without creating intermediate images. Formats opt-in by setting the `FILE_ENCODE_ABSTRACT_IMAGE` flag.

Key methods:
- `getScaledImage()`: Returns the full transformed image
- `getScanline(int y)`: Returns individual scanlines for streaming encoders
- `renderFrame()`: Renders a specific frame with transformations

Sources: [src/app/file/file.h:108-141](), [src/app/file/file.cpp:58-187]()

## Key Components

### FileFormat

`FileFormat` is the base class that all file format handlers must extend. Each derived class implements format-specific loading and saving functionality.

```mermaid
classDiagram
    class FileFormat {
        <<abstract>>
        +onGetName() const* : const char*
        +onGetExtensions()* : void
        +onGetDioFormat()* : dio::FileFormat
        +onGetFlags()* : int
        +onLoad()* : bool
        +onSave()* : bool
        +onPostLoad() : bool
        +onAskUserForFormatOptions() : FormatOptionsPtr
    }
    FileFormat <|-- AseFormat
    FileFormat <|-- PngFormat
    FileFormat <|-- GifFormat
    FileFormat <|-- WebPFormat
    FileFormat <|-- BmpFormat
    FileFormat <|-- JpegFormat
    FileFormat <|-- TgaFormat
    FileFormat <|-- FliFormat
```

Sources: [src/app/file/ase_format.cpp:258-294](), [src/app/file/png_format.cpp:34-54](), [src/app/file/gif_format.cpp:71-91]()

### FileOp

The `FileOp` class manages all file operations. It coordinates between the document, the selected file format, and progress reporting. It's responsible for both loading and saving operations.

```mermaid
graph TD
    subgraph "FileOp Components"
        FileOp["FileOp"]
        createLoad["createLoadDocumentOperation()"]
        createSave["createSaveDocumentOperation()"]
        operate["operate()"]
        postLoad["postLoad()"]
        done["done()"]
    end
    
    FileOp --> createLoad
    FileOp --> createSave
    FileOp --> operate
    FileOp --> postLoad
    FileOp --> done
    
    createLoad --> Format["File Format Detection"]
    createLoad --> FileType["File Type Configuration"]
    createSave --> ROI["Region of Interest"]
    createSave --> FormatOptions["Format Options"]
    
    operate --> FormatLoad["Format::onLoad()"]
    operate --> FormatSave["Format::onSave()"]
```

Sources: [src/app/file/file.cpp:349-507](), [src/app/file/file.cpp:511-760](), [src/app/file/file.cpp:782-1041]()

### FileOpROI

`FileOpROI` (Region of Interest) defines which parts of a document should be processed during save operations. This includes:

- Frame range
- Layer selection 
- Area boundaries
- Tag information
- Slice selection

Sources: [src/app/file/file.cpp:278-315](), [src/app/file/file.h:69-103]()

### Saving Workflow

**File Saving Process Diagram**
```mermaid
flowchart TD
    Start["SaveFileCommand::onExecute()"] --> CreateOp["FileOp::createSaveDocumentOperation()"]
    CreateOp --> CheckRO["Check read-only attribute"]
    CheckRO --> DetectFmt["Format detection from extension"]
    DetectFmt --> Validate["Validate format capabilities<br/>vs sprite properties"]
    Validate --> Warnings{"Compatibility<br/>warnings?"}
    Warnings -- "Yes" --> ShowWarning["Show warning dialog<br/>to user"]
    Warnings -- "No" --> CheckOptions
    ShowWarning --> UserCancel{"User<br/>cancels?"}
    UserCancel -- "Yes" --> End["Return nullptr"]
    UserCancel -- "No" --> CheckOptions
    CheckOptions{"Format<br/>has options?"}
    CheckOptions -- "Yes" --> AskOptions["onAskUserForFormatOptions()"]
    CheckOptions -- "No" --> PrepSeq
    AskOptions --> PrepSeq{"Sequence<br/>output?"}
    PrepSeq -- "Yes" --> GenFilenames["Generate filename_list<br/>with frame numbers"]
    PrepSeq -- "No" --> CreateJob
    GenFilenames --> CreateJob["Create SaveFileJob"]
    CreateJob --> BgThread["Background thread"]
    BgThread --> Operate["FileOp::operate()"]
    Operate --> FormatSave["FileFormat::onSave()"]
    FormatSave --> Done["FileOp::done()"]
    Done --> MarkSaved["Mark document as saved<br/>if MarkAsSaved::On"]
    MarkSaved --> Return["Return to UI thread"]
```

The saving process handles:
- **Format validation**: Warns about unsupported features (e.g., layers, transparency)
- **Format options**: User-configurable settings per format (quality, compression)
- **Sequence generation**: Multiple files with formatted filenames
- **Background execution**: Via `SaveFileJob` to keep UI responsive
- **On-the-fly transformations**: Scaling/cropping via `FileAbstractImage`

Sources: [src/app/file/file.cpp:511-761](), [src/app/file/file.cpp:924-1036](), [src/app/commands/cmd_save_file.cpp:182-257]()

## Supported Formats Overview

Aseprite supports multiple image formats through pluggable `FileFormat` implementations:

| Format | Extensions | Color Modes | Animation | Layers | Special Features |
|--------|-----------|-------------|-----------|--------|------------------|
| **Aseprite** | .ase, .aseprite | All | ✓ | ✓ | Full native support: tags, slices, tilesets, user data |
| **PNG** | .png | RGB/RGBA, Gray/GrayA, Indexed | - | - | ICC color profiles, scanline encoding |
| **GIF** | .gif | RGB/RGBA, Indexed | ✓ | - | Palette optimization, disposal methods |
| **WebP** | .webp | RGB/RGBA | ✓ | - | Lossy/lossless encoding, quality settings |
| **JPEG** | .jpg, .jpeg | RGB, Gray | - | - | Quality setting, EXIF data |
| **BMP** | .bmp | RGB/RGBA, Gray, Indexed | - | - | Multiple BMP header versions |
| **TGA** | .tga | RGB/RGBA, Gray, Indexed | - | - | RLE compression, bit depths |
| **FLI/FLC** | .fli, .flc | Indexed | ✓ | - | Legacy animation format |
| **PCX** | .pcx, .pcc | RGB, Gray, Indexed | - | - | RLE compression |
| **ICO** | .ico | RGB, Indexed | - | - | Multiple icon sizes |

For detailed information about each format's capabilities and options, see [Format Implementations](#6.4).

Sources: [src/app/file/file.cpp:189-208](), [src/app/file/png_format.cpp:34-46](), [src/app/file/gif_format.cpp:71-84](), [src/app/file/webp_format.cpp:42-53]()

## Format-Specific Features

Different formats have different capabilities. When saving, `FileOp::createSaveDocumentOperation()` validates the document against the chosen format's capabilities and displays warnings if features will be lost:

**Format Capability Validation**
```mermaid
graph TD
    Start["createSaveDocumentOperation()"] --> CheckMode["Check sprite color mode<br/>vs format support"]
    CheckMode --> CheckAlpha{"Need alpha<br/>channel?"}
    CheckAlpha -- "Yes" --> SupportsAlpha{"Format supports<br/>alpha?"}
    SupportsAlpha -- "No" --> WarnAlpha["Warning: alpha channel<br/>will be lost"]
    SupportsAlpha -- "Yes" --> CheckFrames
    CheckAlpha -- "No" --> CheckFrames
    WarnAlpha --> CheckFrames
    CheckFrames{"Multiple<br/>frames?"}
    CheckFrames -- "Yes" --> SupportsFrames{"Format supports<br/>frames/sequences?"}
    SupportsFrames -- "No" --> WarnFrames["Warning: only first frame<br/>will be saved"]
    SupportsFrames -- "Yes" --> CheckLayers
    CheckFrames -- "No" --> CheckLayers
    WarnFrames --> CheckLayers
    CheckLayers{"Multiple<br/>layers?"}
    CheckLayers -- "Yes" --> SupportsLayers{"Format supports<br/>layers?"}
    SupportsLayers -- "No" --> WarnLayers["Warning: layers will<br/>be flattened"]
    SupportsLayers -- "Yes" --> ShowDialog
    CheckLayers -- "No" --> ShowDialog
    WarnLayers --> ShowDialog
    ShowDialog{"Show warnings<br/>dialog?"}
    ShowDialog -- "Fatal error" --> ShowFatal["Show error dialog"]
    ShowDialog -- "Warnings" --> ShowOptional["Show optional alert"]
    ShowDialog -- "No warnings" --> Continue["Continue with save"]
    ShowFatal --> Cancel["Return nullptr"]
    ShowOptional --> UserChoice{"User choice?"}
    UserChoice -- "Cancel" --> Cancel
    UserChoice -- "Continue" --> Continue
    Continue --> PrepareOp["Prepare FileOp"]
```

Common validation checks:
- **Color mode support**: RGB, RGBA, Indexed, Grayscale
- **Transparency**: Alpha channel support
- **Animation**: Frame support or sequence generation
- **Layers**: Layer preservation or flattening
- **Palettes**: Multiple palettes, palette animation
- **Tags**: Animation tag metadata
- **Special formats**: GIF duration limitations (≥20ms, 10ms multiples)

Sources: [src/app/file/file.cpp:545-689](), [src/app/file/gif_format.cpp:641-656]()

### On-the-Fly Transformations

Formats with `FILE_ENCODE_ABSTRACT_IMAGE` support can encode images with transformations applied dynamically:

```cpp
// Check if format supports on-the-fly scaling
bool supportsResize = FileOp::checkIfFormatSupportResizeOnTheFly(filename);

// If supported, set scale factor
if (supportsResize) {
  fop->setOnTheFlyScale(gfx::PointF(2.0, 2.0)); // 2x scale
}
```

When encoding, the format accesses transformed data through `FileAbstractImage`:
- `getScaledImage()`: Full transformed image (for formats that need all pixels)
- `getScanline(y)`: Individual scanlines (for streaming encoders like PNG)
- `renderFrame()`: Rendered frame with transformations

This avoids creating intermediate scaled images, saving memory and time.

Sources: [src/app/file/file.h:108-141](), [src/app/file/file.cpp:764-771](), [src/app/file/file.cpp:58-187](), [src/app/commands/cmd_save_file.cpp:444-470]()

## Export Configuration

The export system provides extensive configuration options through `ExportFileWindow`. Users can configure:

**Export Configuration Options**
```mermaid
graph TD
    ExportWin["ExportFileWindow"] --> Output["Output filename"]
    ExportWin --> Resize["Resize scale<br/>25% to 1000%"]
    ExportWin --> Area["Area selection"]
    ExportWin --> Layers["Layer selection"]
    ExportWin --> Frames["Frame selection"]
    ExportWin --> AniDir["Animation direction"]
    ExportWin --> Options["Format-specific options"]
    
    Area --> Canvas["Whole canvas"]
    Area --> Selection["Selection bounds"]
    Area --> Slice["Specific slice"]
    
    Layers --> AllLayers["Visible layers"]
    Layers --> SelectedLayers["Selected layers"]
    Layers --> SingleLayer["Single layer"]
    
    Frames --> AllFrames["All frames"]
    Frames --> SelectedFrames["Selected frames"]
    Frames --> Tag["Specific tag"]
    
    AniDir --> Forward["Forward"]
    AniDir --> Reverse["Reverse"]
    AniDir --> PingPong["Ping-pong"]
    
    Options --> PixelRatio["Apply pixel ratio"]
    Options --> Twitter["Twitter optimization"]
    Options --> PlaySubtags["Play subtags"]
    Options --> IgnoreEmpty["Ignore empty frames"]
```

The window stores preferences per-document so export settings persist across sessions. See [Export System and Options](#6.3) for implementation details.

Sources: [src/app/ui/export_file_window.cpp:32-98](), [src/app/ui/export_file_window.cpp:106-243](), [data/widgets/export_file.xml]()

## Background Job Execution

File operations execute in background threads to keep the UI responsive. `SaveFileJob` extends the `Job` class to provide progress reporting and cancellation:

**Background Job Execution Flow**
```mermaid
sequenceDiagram
    participant UI as UI Thread
    participant Cmd as SaveFileCommand
    participant Job as SaveFileJob
    participant BG as Background Thread
    participant FOP as FileOp
    participant Fmt as FileFormat
    
    UI->>Cmd: User saves file
    Cmd->>FOP: createSaveDocumentOperation()
    Cmd->>Job: Create SaveFileJob(fop)
    Cmd->>Job: showProgressWindow()
    Job->>BG: startJob()
    BG->>FOP: operate(this)
    FOP->>Fmt: onSave()
    
    loop During save
        Fmt->>FOP: setProgress(0.0-1.0)
        FOP->>Job: ackFileOpProgress()
        Job->>UI: Update progress bar
        UI->>Job: Check if canceled
        Job->>FOP: isStop()?
    end
    
    Fmt->>FOP: Return success/failure
    FOP->>FOP: done()
    BG->>Job: onJob() returns
    Job->>UI: waitJob()
    UI->>Cmd: Job complete
    Cmd->>UI: Update status bar
```

Key classes:
- **`SaveFileJob`**: Wraps `FileOp` in a background job with progress reporting
- **`IFileOpProgress`**: Interface for progress callbacks
- **`Job`**: Base class providing threading and UI integration

User can cancel operations, which sets a stop flag that formats check periodically.

Sources: [src/app/commands/cmd_save_file.cpp:47-83](), [src/app/commands/cmd_save_file.cpp:225-226](), [src/app/file/file.h:63-67]()

## Utility Functions

The file system provides high-level utility functions for common operations:

```cpp
// Load document from file
Doc* load_document(Context* context, const std::string& filename);

// Save document to its associated file
int save_document(Context* context, Doc* document);

// Get list of readable/writable extensions
base::paths get_readable_extensions();
base::paths get_writable_extensions(const int requiredFormatFlag = 0);

// Check format capabilities
bool is_static_image_format(const std::string& filename);
bool format_supports_palette(const std::string& filename);
```

These functions handle common operations and provide simplified interfaces for loading and saving.

Sources: [src/app/file/file.cpp:210-235](), [src/app/file/file.cpp:237-258](), [src/app/file/file.cpp:189-208](), [src/app/file/file.cpp:260-276]()

## Related Documentation

For detailed information about specific subsystems, see:
- **[File Operations](#6.1)**: Deep dive into `FileOp`, `FileOpROI`, background jobs
- **[File Format System](#6.2)**: Format interface, registration, capability flags
- **[Export System and Options](#6.3)**: Export dialog, configuration, user preferences
- **[Format Implementations](#6.4)**: Detailed format-specific information (GIF, PNG, etc.)
- **[Sprite Sheet Export](#6.5)**: Sprite sheet generation and packing algorithms

Sources: [src/app/file/file.h](), [src/app/file/file.cpp](), [src/app/file/file_format.h]()

## File Operations Implementation

### Loading Implementation

1. **Format Detection**: Determine file format from extension or file header
2. **Data Reading**: Read file data according to format specifications
3. **Document Creation**: Create Sprite, Layers, Cels, and other objects
4. **Post-processing**: Handle color profiles, grid settings, undo state

Sources: [src/app/file/file.cpp:210-235](), [src/app/file/file.cpp:782-923](), [src/app/file/ase_format.cpp:300-340]()

### Saving Implementation

1. **Format Selection**: Determine output format based on extension
2. **Options Configuration**: Apply user-selected format options
3. **ROI Determination**: Calculate what will be saved (frames, layers, area)
4. **Data Writing**: Write data according to format specifications
5. **Error Handling**: Handle write errors, permissions issues

Sources: [src/app/file/file.cpp:511-760](), [src/app/file/file.cpp:924-1036](), [src/app/file/ase_format.cpp:373-500]()

## Adding a New Format

To add support for a new file format:

1. Create a new class that extends `FileFormat`
2. Implement required methods:
   - `onGetName()`: Return the format name
   - `onGetExtensions()`: Add supported extensions
   - `onGetFlags()`: Specify format capabilities
   - `onLoad()`: Implement loading logic
   - `onSave()`: Implement saving logic
3. Create a factory function that returns a new instance
4. Register the format in the initialization code

Sources: [src/app/file/png_format.cpp:34-54](), [src/app/file/png_format.cpp:56-59](), [src/app/file/gif_format.cpp:71-91](), [src/app/file/gif_format.cpp:93-96]()

## File I/O Threading

File operations can be computationally intensive, so Aseprite uses background threading to keep the UI responsive:

```mermaid
graph TD
    App["UI Thread"] --> CreateOp["Create FileOp"]
    CreateOp --> BGThread["Background Thread\n(SaveFileJob)"]
    BGThread --> Operate["FileOp::operate()"]
    BGThread --> ProgressUpdate["Progress Updates"]
    ProgressUpdate --> ProgressBar["Update UI Progress Bar"]
    Operate --> FormatIO["Format-specific I/O"]
    FormatIO --> Done["FileOp::done()"]
    Done --> Notify["Notify UI Thread"]
    Notify --> UIUpdate["Update UI"]
```

Sources: [src/app/commands/cmd_save_file.cpp:49-85](), [src/app/commands/cmd_save_file.cpp:185-259]()

## Error Handling

The file I/O system provides several error handling mechanisms:

1. **Error Messages**: Detailed format-specific error messages
2. **Compatibility Warnings**: Warnings about format limitations
3. **User Confirmation**: Prompts for user confirmation when issues may arise
4. **Recovery**: Document recovery support for crashed operations

Sources: [src/app/file/file.cpp:255-267](), [src/app/file/file.cpp:545-682](), [src/app/crash/read_document.cpp:132-185](), [src/app/crash/write_document.cpp:64-124]()

---

