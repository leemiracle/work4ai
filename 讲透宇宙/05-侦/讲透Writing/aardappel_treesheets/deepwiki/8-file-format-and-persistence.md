<!-- source: DeepWiki mcp.deepwiki.com · repo aardappel/treesheets · page 8 File Format and Persistence · fetched 2026-11-12 -->

# File Format and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitattributes
- TS/docs/file_format_spec.txt
- TS/docs/history.txt
- TS/docs/screenshots.html
- TS/docs/tutorial.html
- TS/readme-zh_CN.html
- ZLIB_LICENSE.txt
- src/document.h
- src/main.cpp
- src/system.h

</details>



This document describes TreeSheets' native `.cts` file format, the serialization/deserialization process for the hierarchical cell-grid data model, and the import/export capabilities for interoperating with other formats. For information about the in-memory data structures being persisted, see [Grid and Cell Architecture](#3.1). For details about the document lifecycle and file operations, see [Document Management](#2.2).

---

## Native .cts File Format

TreeSheets uses a custom binary format with the `.cts` extension. The format is designed for efficient storage of hierarchical spreadsheet data with embedded images, compression, and version compatibility.

### File Header Structure

The `.cts` file begins with a fixed header that identifies the file type and version:

```mermaid
graph LR
    FileStart["File Start"] --> Magic["Magic: 'TSFF'<br/>(4 bytes)"]
    Magic --> Version["Version byte<br/>(1 byte)"]
    Version --> SelInfo["Selection Info<br/>(xs, ys, zoom)"]
    SelInfo --> ImageSection["Image Section<br/>(variable)"]
    ImageSection --> DataMarker["Data Marker: 'D'<br/>(1 byte)"]
    DataMarker --> CompressedData["Zlib Compressed<br/>Cell Tree Data"]
```

**Sources:** [src/document.h:168-187](), [TS/docs/file_format_spec.txt:3-17]()

### Version Management

TreeSheets tracks format versions using the `TS_VERSION` constant, which is currently defined as 25 [src/main.cpp:3](). Version compatibility is enforced during file loading:

| Version Check | Behavior |
|---------------|----------|
| File version > `TS_VERSION` | Load rejected with error |
| File version ≤ `TS_VERSION` | Load successful with backward compatibility |
| `sys->versionlastloaded` | Stores loaded file version for conditional parsing [src/system.h:20]() |

The version byte enables progressive enhancement of the format while maintaining backward compatibility. Different code paths handle features introduced in specific versions, such as the addition of tags or image scaling.

**Sources:** [src/main.cpp:3](), [src/document.h:169](), [src/system.h:20](), [TS/docs/file_format_spec.txt:6]()

### Binary Layout

The complete file structure follows this sequence:

```mermaid
graph TD
    Header["TSFF Header Block"]
    Header --> Version["Version: 1 byte"]
    Version --> Selection["Selection Data<br/>xs: 1 byte<br/>ys: 1 byte<br/>zoom: 1 byte"]
    Selection --> ImageLoop{"More Images?"}
    
    ImageLoop -->|Yes| ImageType["Image Type<br/>'I' = PNG<br/>'J' = JPEG"]
    ImageType --> ImageScale["Display Scale<br/>(8 bytes double)"]
    ImageScale --> ImageLen["Image Length<br/>(8 bytes int64)"]
    ImageLen --> ImageData["Image Data<br/>(raw bytes)"]
    ImageData --> ImageLoop
    
    ImageLoop -->|No| DataMarker["'D' marker"]
    DataMarker --> Zlib["Zlib Compression Stream"]
    Zlib --> CellTree["Recursive Cell Tree<br/>(Grid → Cell → Text)"]
    CellTree --> Tags["Tag Definitions<br/>(name → color)"]
    Tags --> EOF["End of File"]
```

**Sources:** [src/document.h:168-197](), [TS/docs/file_format_spec.txt:3-23]()

For details on the header and zlib structure, see [Native Format (.cts)](#8.1).

---

## Serialization Process

The save operation traverses the document's cell-grid tree recursively, writing each component's state to a `wxDataOutputStream` wrapped in zlib compression.

### Save Pipeline

```mermaid
sequenceDiagram
    participant User
    participant Document
    participant wxDataOutputStream
    participant ZlibStream
    participant Cell
    participant Grid
    participant Text
    participant FileSystem
    
    User->>Document: SaveDB()
    Document->>Document: Write header: "TSFF" + version
    Document->>wxDataOutputStream: Write selection (xs, ys, zoom)
    Document->>Document: RefreshImageRefCount(true)
    
    loop For each referenced image
        Document->>wxDataOutputStream: Write image type
        Document->>wxDataOutputStream: Write display_scale
        Document->>wxDataOutputStream: Write image data length
        Document->>wxDataOutputStream: Write raw image data
    end
    
    Document->>wxDataOutputStream: Write 'D' marker
    Document->>ZlibStream: Initialize (compression level 9)
    Document->>Cell: root->Save(dos, ocs)
    Cell->>wxDataOutputStream: Write celltype, colors, drawstyle
    Cell->>Text: text.Save(dos)
    Text->>wxDataOutputStream: Write text, relsize, image index, stylebits
    Cell->>Grid: grid->Save(dos, ocs)
    Grid->>wxDataOutputStream: Write xs, ys, bordercolor, spacing
    
    loop For each cell in grid
        Grid->>Cell: Recursive Save()
    end
    
    loop For each tag
        Document->>wxDataOutputStream: Write tag name and color
    end
    
    Document->>wxDataOutputStream: Write empty string (terminator)
    ZlibStream->>FileSystem: Flush compressed data
    Document->>Document: Mark as unmodified
```

**Key save methods:**
- `Document::SaveDB()` - orchestrates the entire save process [src/document.h:136-198]()
- `Cell::Save()` - writes cell metadata and delegates to text/grid [src/document.h:191](), [TS/docs/file_format_spec.txt:34-49]()
- `Grid::Save()` - writes grid dimensions and recursively saves cells [TS/docs/file_format_spec.txt:50-59]()

**Sources:** [src/document.h:136-198](), [TS/docs/file_format_spec.txt:34-60]()

### Data Type Encoding

TreeSheets uses `wxDataOutputStream` for platform-independent binary serialization:

| Data Type | Method | Size |
|-----------|--------|------|
| Strings | `WriteString()` | Length-prefixed UTF-8 [src/document.h:193, 196](), [TS/docs/file_format_spec.txt:62]() |
| 8-bit integers | `Write8()` | 1 byte [src/document.h:171-173]() |
| 32-bit integers | `Write32()` | 4 bytes [src/document.h:194]() |
| 64-bit integers | `Write64()` | 8 bytes [src/document.h:181]() |
| Doubles | `WriteDouble()` | 8 bytes [src/document.h:179]() |

Cell flags use bitmasking to encode multiple states efficiently, specifically combining content types and selection status [TS/docs/file_format_spec.txt:40-41]().

**Sources:** [src/document.h:171-196](), [TS/docs/file_format_spec.txt:40-41, 62]()

For details on recursive serialization and compatibility, see [Serialization and Deserialization](#8.2).

---

## Deserialization Process

Loading reverses the save process, reconstructing the document tree from the binary format with version-specific parsing.

### Load Pipeline

```mermaid
sequenceDiagram
    participant User
    participant System
    participant wxDataInputStream
    participant ZlibStream
    participant Cell
    participant Grid
    participant Text
    participant Document
    
    User->>System: LoadDB(filename)
    System->>wxDataInputStream: Open file stream
    wxDataInputStream->>System: Read 4 bytes
    System->>System: Verify "TSFF" magic
    System->>System: Read versionlastloaded
    System->>System: Check version ≤ TS_VERSION
    System->>System: Read selection (xs, ys, zoom)
    
    loop Until 'D' marker
        System->>wxDataInputStream: Read image type ('I' or 'J')
        System->>wxDataInputStream: Read display_scale
        System->>wxDataInputStream: Read image length
        System->>wxDataInputStream: Read image data
        System->>System: AddImageToList()
    end
    
    System->>ZlibStream: Initialize decompression
    System->>Cell: LoadWhich(dis, nullptr, ...)
    Cell->>wxDataInputStream: Read celltype, colors, drawstyle
    Cell->>wxDataInputStream: Read cell flags
    
    alt Flags & TS_TEXT or TS_BOTH
        Cell->>Text: text.Load(dis)
        Text->>wxDataInputStream: Read text, relsize, image index
    end
    
    alt Flags & TS_GRID or TS_BOTH
        Cell->>Grid: LoadGrid(dis, ...)
        Grid->>wxDataInputStream: Read xs, ys, bordercolor
        loop For each cell in grid
            Grid->>Cell: LoadWhich() recursively
        end
    end
    
    loop Until empty string
        System->>wxDataInputStream: Read tag name
        System->>wxDataInputStream: Read tag color
    end
    
    System->>Document: InitWith(root, filename, ics, xs, ys)
```

**Key load methods:**
- `System::LoadDB()` - coordinates file reading and document creation [src/system.h:124-148]()
- `Cell::LoadWhich()` - static factory method that reads cell type and constructs appropriate cell [TS/docs/file_format_spec.txt:34-36]()
- `Text::Load()` - restores text content and references image list [TS/docs/file_format_spec.txt:42-49]()

**Sources:** [src/system.h:124-148](), [TS/docs/file_format_spec.txt:34-60]()

---

## Image Management and Persistence

TreeSheets handles embedded images with deduplication, reference counting, and efficient storage. The application supports PNG ('I') and JPEG ('J') formats [src/main.cpp:32-33]().

### Image Storage Architecture

```mermaid
graph TB
    subgraph "Document_Cells"
        C1["Cell_1<br/>text.image_index"]
        C2["Cell_2<br/>text.image_index"]
        C3["Cell_3<br/>text.image_index"]
    end
    
    subgraph "System_Image_List"
        IL["System::imagelist"]
        Img1["Image_Object<br/>type: 'I'<br/>trefc: 3<br/>data: [bytes]"]
        Img2["Image_Object<br/>type: 'J'<br/>trefc: 0"]
    end
    
    C1 --> Img1
    C2 --> Img1
    C3 --> Img1
    IL --> Img1
    IL --> Img2
    
    Img1 -.Only_saved_if.-> SaveCondition["trefc > 0"]
    Img2 -.Not_saved.-> SaveCondition
```

**Image properties:**
- `type` - 'I' for PNG, 'J' for JPEG [src/document.h:178](), [TS/docs/file_format_spec.txt:28]()
- `trefc` - temporary reference count (recalculated on save) [src/document.h:177]()
- `display_scale` - scaling factor for display [src/document.h:179](), [TS/docs/file_format_spec.txt:29]()

**Sources:** [src/main.cpp:32-33](), [src/document.h:174-185](), [src/system.h:18](), [TS/docs/file_format_spec.txt:25-32]()

---

## Import and Export

TreeSheets supports multiple file formats for interoperability, including XML, HTML, CSV, and plain text.

### Export Capabilities

The application provides a variety of export options mapped to internal actions:
- **XML/HTML**: Preserves structural hierarchy (e.g., `A_EXPXML`, `A_EXPHTMLT`) [src/main.cpp:54-59](), [TS/docs/tutorial.html:90]().
- **CSV/Text**: Flattens data for spreadsheets or simple text editors (e.g., `A_EXPCSV`, `A_EXPTEXT`) [src/main.cpp:60, 191](), [TS/docs/history.txt:47]().
- **Images**: Renders the document or selection to PNG/JPEG (e.g., `A_SAVE_AS_PNG`, `A_SAVE_AS_JPEG`) [src/main.cpp:234-235](), [TS/docs/history.txt:69]().

For implementation details, see [Import and Export](#8.3).

**Sources:** [src/main.cpp:54-60, 191, 234-235](), [TS/docs/tutorial.html:90](), [TS/docs/history.txt:47, 69]()

---

## Autosave and Backup System

### Autosave Mechanism

The `every_second_timer` triggers periodic checks for modified documents [src/system.h:52-57]().

```mermaid
graph TD
    Timer["System::every_second_timer<br/>(1 second interval)"] --> SaveCheck["System::SaveCheck()"]
    SaveCheck --> LoopDocs["Loop through all open documents"]
    LoopDocs --> AutoSave["Document::AutoSave()"]
    
    AutoSave --> Conditions{"Autosave enabled?<br/>File has name?<br/>Has modifications?"}
    Conditions -->|Yes| TempSave["Document::SaveDB(istempfile=true)"]
```

**Sources:** [src/system.h:31, 52-57](), [src/document.h:37-41, 136-147]()

### Backup File Management

When saving a file, TreeSheets can create a backup of the previous version if configured via `System::makebaks` [src/system.h:29]().

```mermaid
graph TD
    SaveStart["Document::SaveDB(istempfile=false)"] --> CheckBak{"System::makebaks<br/>enabled?"}
    CheckBak -->|Yes| Rename["Rename original to<br/>System::BakName(filename)"]
    Rename --> SaveOriginal["Save to original filename"]
```

**Sources:** [src/system.h:29, 78](), [src/document.h:147-152, 199]()

---

