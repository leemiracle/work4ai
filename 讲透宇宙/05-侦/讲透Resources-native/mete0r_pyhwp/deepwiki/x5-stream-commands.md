<!-- source: DeepWiki mcp.deepwiki.com · repo mete0r/pyhwp · extra page Stream Commands · fetched 2026-11-16 -->

# Stream Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README](README)
- [docs/hwp5proc.rst](docs/hwp5proc.rst)
- [docs/translated/en/LC_MESSAGES/converters.po](docs/translated/en/LC_MESSAGES/converters.po)
- [docs/translated/en/LC_MESSAGES/hwp5proc.po](docs/translated/en/LC_MESSAGES/hwp5proc.po)
- [docs/translated/en/LC_MESSAGES/index.po](docs/translated/en/LC_MESSAGES/index.po)
- [docs/translated/en/LC_MESSAGES/intro.po](docs/translated/en/LC_MESSAGES/intro.po)
- [docs/translated/ko/LC_MESSAGES/converters.po](docs/translated/ko/LC_MESSAGES/converters.po)
- [docs/translated/ko/LC_MESSAGES/hwp5proc.po](docs/translated/ko/LC_MESSAGES/hwp5proc.po)
- [docs/translated/ko/LC_MESSAGES/index.po](docs/translated/ko/LC_MESSAGES/index.po)
- [docs/translated/ko/LC_MESSAGES/intro.po](docs/translated/ko/LC_MESSAGES/intro.po)
- [requirements.in](requirements.in)

</details>



## Purpose and Scope

This page documents the stream manipulation commands in `hwp5proc`: `ls`, `cat`, and `unpack`. These commands provide direct access to the internal stream structure of HWP v5 files, which are stored as OLE compound documents. These commands operate at the storage layer, before any parsing or model construction occurs.

For metadata extraction commands (`version`, `header`, `summaryinfo`), see [Metadata Commands](#4.1.1). For parsed record and model access, see [Record and Model Commands](#4.1.3). For information on the underlying HWP file format structure, see [HWP File Format](#3.1).

## Overview of Stream Operations

HWP v5 files use the OLE compound file format, organizing content into multiple named streams. Stream commands provide Unix-like utilities to inspect and extract these streams without requiring knowledge of the HWP binary format.

```mermaid
graph LR
    subgraph "HWP Document File"
        OLE["OLE Compound<br/>Storage"]
        FS["FileHeader"]
        DI["DocInfo"]
        BT["BodyText/Section*"]
        BD["BinData/*"]
        SI["SummaryInformation"]
        PT["PrvText"]
    end
    
    subgraph "Stream Commands"
        LS["ls command<br/>List streams"]
        CAT["cat command<br/>Extract single stream"]
        UNPACK["unpack command<br/>Extract all streams"]
    end
    
    subgraph "Output"
        STDOUT["Standard Output"]
        DIR["Directory Structure"]
    end
    
    OLE --> FS
    OLE --> DI
    OLE --> BT
    OLE --> BD
    OLE --> SI
    OLE --> PT
    
    FS --> LS
    DI --> LS
    BT --> LS
    BD --> LS
    
    FS --> CAT
    DI --> CAT
    BT --> CAT
    BD --> CAT
    
    FS --> UNPACK
    DI --> UNPACK
    BT --> UNPACK
    BD --> UNPACK
    
    CAT --> STDOUT
    UNPACK --> DIR
```

**Sources:** [docs/hwp5proc.rst:49-118](), [README:9]()

## Stream Structure

HWP v5 documents contain multiple stream types organized hierarchically:

| Stream Type | Path Pattern | Content | Compression |
|------------|--------------|---------|-------------|
| File Header | `FileHeader` | Document metadata and version | Compressed |
| Document Info | `DocInfo` | Document-level structures and styles | Compressed |
| Body Text | `BodyText/Section0`, `BodyText/Section1`, ... | Paragraph content and formatting | Compressed |
| Binary Data | `BinData/BIN0001.*`, `BinData/BIN0002.*`, ... | Embedded images and objects | Usually uncompressed |
| Preview Text | `PrvText` | Plain text preview in UTF-16LE | Uncompressed |
| Summary | `SummaryInformation` | OLE summary properties | Uncompressed |

**Sources:** [docs/hwp5proc.rst:71-96]()

## The `ls` Command

The `ls` command lists all streams present in an HWP file, similar to the Unix `ls` utility.

### Basic Usage

```
hwp5proc ls <hwp5file>
```

### Options

| Option | Description |
|--------|-------------|
| `--vstreams` | Include virtual streams (computed views of data) |

### Stream Types

The command differentiates between:

- **Physical streams**: Actual streams stored in the OLE file
- **Virtual streams**: Computed representations (e.g., decompressed views, text encodings)

### Examples

List physical streams only:
```bash
hwp5proc ls samples/sample-5017.hwp
```

List including virtual streams:
```bash
hwp5proc ls --vstreams samples/sample-5017.hwp
```

Virtual streams include:
- `*.records` - Parsed record structure
- `PrvText.utf8` - UTF-8 encoded preview text
- `FileHeader.txt` - Human-readable file header

**Sources:** [docs/hwp5proc.rst:49-57](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:93-108](), [pyhwp/hwp5/proc/ls.py:1]()

## The `cat` Command

The `cat` command extracts a specific stream from an HWP file to standard output, similar to the Unix `cat` utility.

### Basic Usage

```
hwp5proc cat <hwp5file> <stream-path>
```

### Options

| Option | Description |
|--------|-------------|
| `--vstreams` | Enable access to virtual streams |

### Working with Binary Streams

Binary streams (especially `BinData/*`) can be piped to other utilities:

```bash
# Identify image type
hwp5proc cat sample.hwp BinData/BIN0002.jpg | file -

# Extract image to file
hwp5proc cat sample.hwp BinData/BIN0002.jpg > BIN0002.jpg
```

### Working with Text Streams

Preview text is stored in UTF-16LE encoding:

```bash
# Convert preview text to UTF-8
hwp5proc cat sample.hwp PrvText | iconv -f utf-16le -t utf-8
```

Or use virtual streams for automatic conversion:

```bash
# Access UTF-8 encoded preview text directly
hwp5proc cat --vstreams sample.hwp PrvText.utf8
```

### Virtual Stream Access

Virtual streams provide convenient access to processed views:

```bash
# Human-readable file header
hwp5proc cat --vstreams sample.hwp FileHeader.txt
```

Output example:
```
ccl: 0
cert_drm: 0
cert_encrypted: 0
cert_signature_extra: 0
cert_signed: 0
compressed: 1
distributable: 0
drm: 0
history: 0
password: 0
script: 0
signature: HWP Document File
version: 5.0.1.7
xmltemplate_storage: 0
```

**Sources:** [docs/hwp5proc.rst:60-97](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:111-142]()

## The `unpack` Command

The `unpack` command extracts all streams from an HWP file into a directory structure, similar to extracting an archive.

### Basic Usage

```
hwp5proc unpack <hwp5file> [output-directory]
```

If no output directory is specified, a directory is created based on the input filename (e.g., `sample.hwp` creates directory `sample/`).

### Options

| Option | Description |
|--------|-------------|
| `--vstreams` | Also extract virtual streams |

### Output Directory Structure

The command preserves the HWP file's internal hierarchy:

```
sample-5017/
├── FileHeader
├── DocInfo
├── BodyText/
│   ├── Section0
│   ├── Section1
│   └── ...
├── BinData/
│   ├── BIN0001.jpg
│   ├── BIN0002.png
│   └── ...
├── PrvText
└── SummaryInformation
```

With `--vstreams`:

```
sample-5017/
├── FileHeader
├── FileHeader.txt          # Virtual stream
├── DocInfo
├── DocInfo.records         # Virtual stream
├── BodyText/
│   ├── Section0
│   ├── Section0.records    # Virtual stream
│   └── ...
├── PrvText
└── PrvText.utf8            # Virtual stream
```

### Examples

Basic extraction:
```bash
hwp5proc unpack samples/sample-5017.hwp
ls sample-5017
```

Extract with virtual streams:
```bash
hwp5proc unpack --vstreams samples/sample-5017.hwp
cat sample-5017/PrvText.utf8
```

**Sources:** [docs/hwp5proc.rst:98-118](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:144-151]()

## Command Workflow

```mermaid
graph TD
    HWP["HWP File<br/>OLE Storage"]
    
    subgraph "ls Command"
        LS_OPEN["Open OLE file"]
        LS_ENUM["Enumerate streams"]
        LS_FILTER["Apply filters<br/>(--vstreams)"]
        LS_OUT["Output stream list"]
    end
    
    subgraph "cat Command"
        CAT_OPEN["Open OLE file"]
        CAT_FIND["Locate stream"]
        CAT_READ["Read stream data"]
        CAT_DECOMP["Decompress if needed"]
        CAT_STDOUT["Write to stdout"]
    end
    
    subgraph "unpack Command"
        UP_OPEN["Open OLE file"]
        UP_ENUM["Enumerate streams"]
        UP_MKDIR["Create directories"]
        UP_EXTRACT["Extract each stream"]
        UP_WRITE["Write to files"]
    end
    
    HWP --> LS_OPEN
    LS_OPEN --> LS_ENUM
    LS_ENUM --> LS_FILTER
    LS_FILTER --> LS_OUT
    
    HWP --> CAT_OPEN
    CAT_OPEN --> CAT_FIND
    CAT_FIND --> CAT_READ
    CAT_READ --> CAT_DECOMP
    CAT_DECOMP --> CAT_STDOUT
    
    HWP --> UP_OPEN
    UP_OPEN --> UP_ENUM
    UP_ENUM --> UP_MKDIR
    UP_MKDIR --> UP_EXTRACT
    UP_EXTRACT --> UP_WRITE
```

**Sources:** [docs/hwp5proc.rst:49-118]()

## Stream Access Implementation

The stream commands rely on the storage layer abstraction:

```mermaid
graph TB
    subgraph "Command Layer"
        LS["ls.py"]
        CAT["cat.py"]
        UNPACK["unpack.py"]
    end
    
    subgraph "Storage Layer"
        STORAGE["Storage abstraction"]
        OLEFILE["olefile library"]
        STREAMS["Stream interface"]
    end
    
    subgraph "Virtual Stream Layer"
        VSTREAMS["Virtual streams"]
        DECOMP["Decompression"]
        RECORDS["Record parsing"]
        CONV["Encoding conversion"]
    end
    
    LS --> STORAGE
    CAT --> STORAGE
    UNPACK --> STORAGE
    
    STORAGE --> OLEFILE
    STORAGE --> STREAMS
    
    CAT --> VSTREAMS
    UNPACK --> VSTREAMS
    
    VSTREAMS --> DECOMP
    VSTREAMS --> RECORDS
    VSTREAMS --> CONV
```

**Sources:** [docs/hwp5proc.rst:49-118](), [README:9]()

## Common Use Cases

### Inspecting File Structure

```bash
# List all streams
hwp5proc ls document.hwp

# Check if specific stream exists
hwp5proc ls document.hwp | grep "BinData"
```

### Extracting Embedded Images

```bash
# List all binary data
hwp5proc ls document.hwp | grep BinData

# Extract specific image
hwp5proc cat document.hwp BinData/BIN0001.jpg > image.jpg

# Extract all images
hwp5proc unpack document.hwp
ls document/BinData/
```

### Working with Preview Text

```bash
# Extract raw UTF-16LE preview text
hwp5proc cat document.hwp PrvText > preview.txt

# Convert to UTF-8
hwp5proc cat document.hwp PrvText | iconv -f utf-16le -t utf-8

# Use virtual stream for automatic conversion
hwp5proc cat --vstreams document.hwp PrvText.utf8
```

### Analyzing Document Structure

```bash
# Extract all streams for manual inspection
hwp5proc unpack --vstreams document.hwp

# Examine file header
cat document/FileHeader.txt

# View record structure
less document/DocInfo.records
```

### Batch Processing

```bash
# Extract streams from multiple files
for file in *.hwp; do
    hwp5proc unpack "$file"
done

# Extract preview text from all files
for file in *.hwp; do
    hwp5proc cat --vstreams "$file" PrvText.utf8 > "${file%.hwp}.txt"
done
```

**Sources:** [docs/hwp5proc.rst:71-118]()

## Stream Naming Conventions

| Pattern | Examples | Content Type |
|---------|----------|--------------|
| `FileHeader` | `FileHeader` | Single file header stream |
| `DocInfo` | `DocInfo` | Single document info stream |
| `BodyText/Section*` | `BodyText/Section0`, `BodyText/Section1` | Section content streams |
| `BinData/BIN####.*` | `BinData/BIN0001.jpg`, `BinData/BIN0002.png` | Binary data with extension |
| `PrvText` | `PrvText` | Preview text (UTF-16LE) |
| `*.utf8` | `PrvText.utf8` | Virtual stream (UTF-8 encoding) |
| `*.txt` | `FileHeader.txt` | Virtual stream (human-readable) |
| `*.records` | `DocInfo.records`, `BodyText/Section0.records` | Virtual stream (record structure) |

**Sources:** [docs/hwp5proc.rst:71-96]()

## Virtual Streams

Virtual streams are computed views of data that do not exist as physical streams in the OLE file but are generated on-demand:

| Virtual Stream | Based On | Transformation |
|----------------|----------|----------------|
| `PrvText.utf8` | `PrvText` | UTF-16LE → UTF-8 conversion |
| `FileHeader.txt` | `FileHeader` | Binary → key-value text format |
| `*.records` | Compressed streams | Decompression + record parsing |

Virtual streams are only accessible when the `--vstreams` option is specified.

**Sources:** [docs/hwp5proc.rst:79-82](), [docs/hwp5proc.rst:115-117]()

## Integration with Processing Pipeline

Stream commands form the foundation for higher-level operations:

```mermaid
graph LR
    subgraph "Stream Layer (4.1.2)"
        LS["ls"]
        CAT["cat"]
        UNPACK["unpack"]
    end
    
    subgraph "Record Layer (4.1.3)"
        RECORDS["records"]
        MODELS["models"]
    end
    
    subgraph "XML Layer (4.1.4)"
        XML["xml"]
    end
    
    subgraph "Conversion Layer (4.2)"
        ODT["hwp5odt"]
        HTML["hwp5html"]
    end
    
    CAT --> RECORDS
    RECORDS --> MODELS
    MODELS --> XML
    XML --> ODT
    XML --> HTML
```

Stream commands provide raw access to the underlying data, which is then consumed by higher-level parsing and conversion commands.

**Sources:** [docs/hwp5proc.rst:1-253]()

## Error Handling

### Stream Not Found

If the specified stream does not exist:
```bash
$ hwp5proc cat document.hwp NonexistentStream
# Error: stream not found
```

### Virtual Stream Without Flag

Attempting to access virtual streams without `--vstreams`:
```bash
$ hwp5proc cat document.hwp PrvText.utf8
# Error: stream not found (need --vstreams)

$ hwp5proc cat --vstreams document.hwp PrvText.utf8
# Success
```

### Binary Data to Terminal

Piping binary data directly to terminal may produce garbage output. Redirect to file or pipe to appropriate utility.

**Sources:** [docs/hwp5proc.rst:60-97]()

---

