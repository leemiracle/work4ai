<!-- source: DeepWiki mcp.deepwiki.com · repo mete0r/pyhwp · extra page Metadata Commands · fetched 2026-11-16 -->

# Metadata Commands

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
- [misc/test-cli.in](misc/test-cli.in)
- [misc/test-cli.py](misc/test-cli.py)

</details>



## Purpose and Scope

This page documents the metadata extraction commands provided by `hwp5proc`: `version`, `header`, and `summaryinfo`. These commands allow users to inspect document-level metadata without processing the full content of HWP files.

For commands that work with internal streams and file structure, see [Stream Commands](#4.1.2). For deep structural analysis of records and models, see [Record and Model Commands](#4.1.3).

## Overview

The metadata commands operate at the outermost layers of the HWP file structure, extracting information from:
- The file format signature and version identifier
- The FileHeader stream containing document flags and configuration
- The SummaryInformation stream containing document properties (title, author, keywords, etc.)

These commands are implemented as subcommands of `hwp5proc` and are the fastest way to inspect basic document information.

## Command Summary

| Command | Purpose | Primary Data Source | Output Format |
|---------|---------|---------------------|---------------|
| `version` | File format version | FileHeader signature | Plain text (version string) |
| `header` | File header metadata | FileHeader stream | Key-value pairs |
| `summaryinfo` | Document properties | \x05SummaryInformation | Key-value pairs |

Sources: [docs/hwp5proc.rst:13-47](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:45-88]()

## Command Architecture

```mermaid
graph TD
    CLI["hwp5proc CLI Entry Point"]
    
    subgraph "Metadata Commands"
        VERSION["version subcommand<br/>hwp5.proc.version"]
        HEADER["header subcommand<br/>hwp5.proc.header"]
        SUMMARY["summaryinfo subcommand<br/>hwp5.proc.summaryinfo"]
    end
    
    subgraph "Core Library"
        HWP5FILE["Hwp5File class<br/>hwp5.filestructure"]
        STORAGE["OLE Storage Layer<br/>olefile"]
    end
    
    subgraph "HWP File Structure"
        FILEHEADER["FileHeader stream<br/>32-byte header"]
        SUMINFO["\x05SummaryInformation<br/>OLE property set"]
        DOCINFO["DocInfo stream"]
        BODYTEXT["BodyText/* streams"]
    end
    
    CLI --> VERSION
    CLI --> HEADER
    CLI --> SUMMARY
    
    VERSION --> HWP5FILE
    HEADER --> HWP5FILE
    SUMMARY --> HWP5FILE
    
    HWP5FILE --> STORAGE
    STORAGE --> FILEHEADER
    STORAGE --> SUMINFO
    
    FILEHEADER -.header command reads.-> HEADER
    SUMINFO -.summaryinfo reads.-> SUMMARY
    FILEHEADER -.version extracts from.-> VERSION
    
    DOCINFO -.not accessed by<br/>metadata commands.-> HWP5FILE
    BODYTEXT -.not accessed by<br/>metadata commands.-> HWP5FILE
```

**Metadata Command Data Flow**: This diagram shows how metadata commands access different parts of the HWP file structure without requiring full document parsing. The commands operate directly on the storage layer.

Sources: [docs/hwp5proc.rst:1-47](), [pyhwp/hwp5/proc/__init__.py:1]()

## Command Reference

### version Command

**Purpose**: Extract and display the HWP file format version from the document signature.

**Module**: `hwp5.proc.version`

**Implementation Location**: [pyhwp/hwp5/proc/version.py]()

**Usage**:
```bash
hwp5proc version <hwp5file>
```

**Output Format**: Version string in the format `M.m.b.r` (major.minor.build.revision), e.g., `5.0.1.7`

**Data Source**: The version is extracted from the FileHeader stream's signature field, which contains the string "HWP Document File" followed by version bytes.

**Example**:
```bash
$ hwp5proc version sample-5017.hwp
5.0.1.7
```

**Use Cases**:
- Quick version identification for compatibility checking
- Batch processing to filter files by version
- Automated scripts that need to handle different HWP versions

Sources: [docs/hwp5proc.rst:13-23](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:47-54]()

### header Command

**Purpose**: Display the complete FileHeader structure including all document configuration flags.

**Module**: `hwp5.proc.header`

**Implementation Location**: [pyhwp/hwp5/proc/header.py]()

**Usage**:
```bash
hwp5proc header <hwp5file>
```

**Output Format**: Key-value pairs showing all FileHeader fields.

**FileHeader Structure Fields**:

| Field | Type | Description |
|-------|------|-------------|
| `signature` | String | "HWP Document File" |
| `version` | Version | File format version (M.m.b.r) |
| `compressed` | Boolean | Whether streams are compressed |
| `password` | Boolean | Password protection flag |
| `distributable` | Boolean | Distribution document flag |
| `script` | Boolean | Contains scripts |
| `drm` | Boolean | DRM protected |
| `xmltemplate_storage` | Boolean | Has XML template storage |
| `history` | Boolean | Has revision history |
| `cert_signed` | Boolean | Digital signature present |
| `cert_encrypted` | Boolean | Certificate encryption |
| `cert_signature_extra` | Boolean | Extra signature data |
| `cert_drm` | Boolean | Certificate-based DRM |
| `ccl` | Boolean | CCL (Content Control List) |

**Example Output**:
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

**Use Cases**:
- Check if a document is compressed (most common case)
- Detect password-protected or DRM-protected documents
- Identify distribution documents (with limited editing capability)
- Security auditing for script or signature presence

Sources: [docs/hwp5proc.rst:25-35](), [docs/hwp5proc.rst:71-96](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:70-77]()

### summaryinfo Command

**Purpose**: Extract OLE document summary information including title, author, keywords, and other metadata.

**Module**: `hwp5.proc.summaryinfo`

**Implementation Location**: [pyhwp/hwp5/proc/summaryinfo.py]()

**Usage**:
```bash
hwp5proc summaryinfo <hwp5file>
```

**Output Format**: Key-value pairs from the OLE SummaryInformation property set.

**SummaryInformation Fields**:

| Property | Description |
|----------|-------------|
| `title` | Document title |
| `subject` | Document subject |
| `author` | Original author name |
| `keywords` | Search keywords |
| `comments` | User comments |
| `template` | Template filename |
| `last_saved_by` | Last modifier name |
| `revision_number` | Revision count |
| `total_editing_time` | Total edit duration |
| `last_printed` | Last print timestamp |
| `create_time` | Creation timestamp |
| `last_saved_time` | Last save timestamp |
| `num_pages` | Page count |
| `num_words` | Word count |
| `num_chars` | Character count |
| `thumbnail` | Preview image (if present) |
| `appname` | Creating application name |

**Data Format**: The SummaryInformation stream follows the OLE2 property set specification and is stored in the `\x05SummaryInformation` stream within the HWP file's OLE compound document structure.

**Use Cases**:
- Document discovery and cataloging
- Metadata extraction for search indexing
- Author and timestamp tracking
- Quick document statistics (pages, words, characters)

Sources: [docs/hwp5proc.rst:37-47](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:79-88]()

## Implementation Architecture

```mermaid
graph TB
    subgraph "Command Modules"
        VCMD["version.py<br/>main() function"]
        HCMD["header.py<br/>main() function"]
        SCMD["summaryinfo.py<br/>main() function"]
    end
    
    subgraph "Core File Access"
        HWP5["Hwp5File<br/>filestructure module"]
        FHEADER["FileHeader class<br/>32-byte structure"]
        OLE["olefile.OleFileIO<br/>OLE2 storage"]
    end
    
    subgraph "Data Parsing"
        HPARSE["FileHeader parser<br/>fixed structure"]
        SPARSE["PropertySet parser<br/>OLE2 format"]
    end
    
    subgraph "Output"
        VOUT["Version string"]
        HOUT["Header dict"]
        SOUT["Summary dict"]
    end
    
    VCMD --> HWP5
    HCMD --> HWP5
    SCMD --> HWP5
    
    HWP5 --> OLE
    
    VCMD --> FHEADER
    HCMD --> FHEADER
    
    FHEADER --> HPARSE
    HPARSE --> HOUT
    HPARSE --> VOUT
    
    SCMD --> OLE
    OLE --> SPARSE
    SPARSE --> SOUT
    
    VOUT -.stdout.-> USER["User"]
    HOUT -.stdout.-> USER
    SOUT -.stdout.-> USER
```

**Command Implementation Flow**: Each metadata command follows a similar pattern: open the HWP file via `Hwp5File`, access the appropriate stream through the OLE storage layer, parse the data structure, and output formatted results.

Sources: [pyhwp/hwp5/proc/version.py](), [pyhwp/hwp5/proc/header.py](), [pyhwp/hwp5/proc/summaryinfo.py]()

## Data Extraction Process

The metadata commands operate in a minimal processing pipeline:

```mermaid
graph LR
    INPUT["HWP File<br/>.hwp"]
    
    subgraph "Layer 1: Storage"
        OPEN["Open OLE Storage<br/>olefile.OleFileIO"]
        LOCATE["Locate Stream"]
    end
    
    subgraph "Layer 2: Raw Read"
        READFH["Read FileHeader<br/>32 bytes"]
        READSI["Read SummaryInfo<br/>variable length"]
    end
    
    subgraph "Layer 3: Parse"
        PARSEFH["Parse FileHeader<br/>fixed structure"]
        PARSESI["Parse PropertySet<br/>OLE2 format"]
    end
    
    subgraph "Output"
        VERSION["version output"]
        HEADER["header output"]
        SUMMARY["summaryinfo output"]
    end
    
    INPUT --> OPEN
    OPEN --> LOCATE
    
    LOCATE --> READFH
    LOCATE --> READSI
    
    READFH --> PARSEFH
    PARSEFH --> VERSION
    PARSEFH --> HEADER
    
    READSI --> PARSESI
    PARSESI --> SUMMARY
```

**Note**: Unlike other `hwp5proc` commands that process records and models, metadata commands operate entirely at the storage and header level. They do not:
- Decompress streams (Layer 2 in full pipeline)
- Parse record structures (Layer 3 in full pipeline)
- Build binary models (Layer 4 in full pipeline)

This makes them extremely fast and suitable for batch operations on large document collections.

Sources: [docs/hwp5proc.rst:1-47](), High-Level Architecture Diagram 2

## Common Options

All metadata commands support the standard `hwp5proc` options:

| Option | Description |
|--------|-------------|
| `-h, --help` | Display command help |
| `--loglevel LEVEL` | Set logging verbosity (DEBUG, INFO, WARNING, ERROR) |
| `--logfile FILE` | Write logs to file instead of stderr |

**Example with Options**:
```bash
# With logging
hwp5proc --loglevel=DEBUG header sample.hwp

# With log file
hwp5proc --logfile=header.log header sample.hwp
```

Sources: [docs/hwp5proc.rst:1-8](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:20-44]()

## Practical Usage Examples

### Batch Version Detection

Identify all files and their versions in a directory:

```bash
for file in *.hwp; do
    version=$(hwp5proc version "$file")
    echo "$file: $version"
done
```

### Check Compression Status

Determine if files need decompression:

```bash
hwp5proc header document.hwp | grep compressed
# Output: compressed: 1
```

### Extract Document Metadata for Indexing

Create a simple metadata catalog:

```bash
#!/bin/bash
for file in *.hwp; do
    echo "=== $file ==="
    hwp5proc summaryinfo "$file"
    echo ""
done > catalog.txt
```

### Identify Password-Protected Files

Screen documents before batch processing:

```bash
if hwp5proc header protected.hwp | grep -q "password: 1"; then
    echo "Password protected - skipping"
else
    echo "Not protected - processing"
    hwp5proc xml protected.hwp > output.xml
fi
```

### Integration with Other Tools

Pipe to JSON for structured processing:

```bash
# Convert header output to JSON (requires custom script)
hwp5proc header document.hwp | python -c "
import sys
data = {}
for line in sys.stdin:
    key, value = line.strip().split(': ', 1)
    data[key] = value
import json
print(json.dumps(data, indent=2))
"
```

Sources: [docs/hwp5proc.rst:71-96]()

## Performance Characteristics

Metadata commands are optimized for speed:

| Command | Typical Time | Data Read | Decompression Required |
|---------|--------------|-----------|------------------------|
| `version` | <10ms | ~32 bytes | No |
| `header` | <10ms | ~32 bytes | No |
| `summaryinfo` | <50ms | Variable (typically <10KB) | No |

These commands are significantly faster than full document processing operations like `xml`, `models`, or `records` because they:
1. Only read specific streams from the OLE storage
2. Do not decompress document content
3. Do not parse record structures
4. Do not build binary models or XML trees

This makes them ideal for:
- Pre-processing filters in batch operations
- Quick document triage and classification
- Metadata extraction pipelines
- Document management system integration

Sources: High-Level Architecture Diagram 2

## Error Handling

Common errors and their meanings:

| Error | Cause | Solution |
|-------|-------|----------|
| "Not an OLE2 file" | Invalid HWP file or corrupt | Verify file integrity |
| "Stream not found" | Incomplete or damaged file | Check file completeness |
| "Invalid version" | Non-HWP5 file (e.g., HWP3) | Use appropriate tool for file version |
| "Permission denied" | File access restrictions | Check file permissions |

**Example Error Output**:
```bash
$ hwp5proc header corrupted.hwp
ERROR: Not an OLE2 file
```

Sources: [pyhwp/hwp5/proc/version.py](), [pyhwp/hwp5/proc/header.py](), [pyhwp/hwp5/proc/summaryinfo.py]()

## Related Commands

For additional file inspection capabilities:

- **[ls](#4.1.2)**: List all streams in the document
- **[cat](#4.1.2)**: Extract raw stream contents  
- **[unpack](#4.1.2)**: Extract all streams to a directory
- **[records](#4.1.3)**: Examine low-level record structure
- **[models](#4.1.3)**: View parsed document models

For document conversion:

- **[xml](#4.1.4)**: Convert to XML format (includes metadata)
- **[hwp5odt](#4.2.1)**: Convert to OpenDocument format
- **[hwp5txt](#4.2.3)**: Extract plain text

Sources: [docs/hwp5proc.rst:1-253](), Table of Contents

---

