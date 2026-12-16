<!-- source: DeepWiki mcp.deepwiki.com · repo mete0r/pyhwp · extra page Record and Model Commands · fetched 2026-11-16 -->

# Record and Model Commands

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
- [samples/match-field-start-end.dat](samples/match-field-start-end.dat)

</details>



## Purpose and Scope

This page documents the `hwp5proc` subcommands for deep structural analysis of HWP files: `records`, `models`, and `find`. These commands operate at Layer 3 (Record Parsing) and Layer 4 (Model Parsing) of the HWP document processing pipeline, providing low-level inspection capabilities for analyzing document structure, debugging parsing issues, and extracting specific content.

For metadata extraction commands (`version`, `header`, `summaryinfo`), see [4.1.1](#4.1.1). For stream manipulation commands (`ls`, `cat`, `unpack`), see [4.1.2](#4.1.2). For XML transformation commands (`xml`, `rawunz`, `diststream`), see [4.1.4](#4.1.4).

**Sources:** [docs/hwp5proc.rst](), [README]()

---

## Architecture: Records and Models

### Record Structure

HWP files store document content as a sequence of **records**. Each record is a self-contained binary structure with three components:

| Component | Size | Description |
|-----------|------|-------------|
| Tag ID | 4 bytes | Record type identifier (e.g., `HWPTAG_PARA_TEXT`, `HWPTAG_PARA_HEADER`) |
| Size | 4 bytes | Payload size in bytes |
| Payload | Variable | Binary data specific to the record type |

The `records` command exposes this raw record structure without interpreting the payload content.

### Model Parsing

**Models** are Python objects that represent the parsed payload of records. The binary model system interprets record payloads according to type-specific schemas defined in the `binmodel` and `bintype` modules. The `models` command performs this parsing and displays structured data.

**Sources:** [docs/hwp5proc.rst:119-185]()

### Processing Pipeline

```mermaid
graph LR
    subgraph "Stream Layer"
        STREAM["Compressed Stream<br/>(e.g., DocInfo, BodyText/Section0)"]
    end
    
    subgraph "Layer 3: Record Parsing"
        DECOMPRESS["Decompression<br/>(zlib wbits=-15)"]
        RECORDS["Record Stream<br/>tag + size + payload"]
        RECORDS_CMD["hwp5proc records<br/>--raw output"]
    end
    
    subgraph "Layer 4: Model Parsing"
        PARSE["Binary Model Parser<br/>(binmodel/bintype)"]
        MODELS["Parsed Models<br/>(Python objects)"]
        MODELS_CMD["hwp5proc models<br/>structured output"]
        FIND_CMD["hwp5proc find<br/>search/filter"]
    end
    
    subgraph "Output"
        JSON_OUT["JSON representation"]
        FILTERED["Matched models"]
    end
    
    STREAM --> DECOMPRESS
    DECOMPRESS --> RECORDS
    RECORDS --> RECORDS_CMD
    RECORDS --> PARSE
    PARSE --> MODELS
    MODELS --> MODELS_CMD
    MODELS --> FIND_CMD
    MODELS_CMD --> JSON_OUT
    FIND_CMD --> FILTERED
    
    RECORDS_CMD -.pipeline.-> MODELS_CMD
```

**Pipeline Composability:** The `records` command can output raw record streams (with `--raw` flag) that can be piped into the `models` command for two-stage processing. This enables advanced workflows like extracting specific record ranges for focused analysis.

**Sources:** [docs/hwp5proc.rst:119-207]()

---

## Command: `records`

### Purpose

The `records` command prints the record structure of HWP file streams, displaying each record's tag ID, size, sequence number, level, and optionally the raw payload bytes. This command is essential for:

- Debugging HWP file structure issues
- Understanding document organization
- Extracting raw records for further processing
- Verifying record integrity

### Usage

```
hwp5proc records [options] [<hwp5file>] [<record-stream>]
```

### Key Options

| Option | Description |
|--------|-------------|
| `--range=START-END` | Process only records in the specified sequence number range |
| `--raw` | Output raw binary record stream (pipeable to `models` command) |
| `-V VERSION` | Specify format version when reading from stdin (e.g., `5.0.1.7`) |

### Input Modes

The `records` command supports three input modes:

1. **HWP file + stream name**: `hwp5proc records file.hwp DocInfo`
2. **HWP file only** (processes all record streams): `hwp5proc records file.hwp`
3. **Standard input** (requires `-V` option): `cat stream.bin | hwp5proc records -V 5.0.1.7`

**Sources:** [docs/hwp5proc.rst:119-146]()

### Output Format

The default output displays one record per line with the following fields:

```
<level> <seqno> <tagid> <tagname> <size>
```

**Example output:**
```
0 0 16 HWPTAG_DOCUMENT_PROPERTIES 40
1 1 256 HWPTAG_ID_MAPPINGS 123
1 2 72 HWPTAG_BIN_DATA 89
2 3 66 HWPTAG_PARA_HEADER 22
3 4 67 HWPTAG_PARA_TEXT 56
```

Field descriptions:

| Field | Description |
|-------|-------------|
| `level` | Nesting depth in the record tree structure |
| `seqno` | Sequential record number (0-based) |
| `tagid` | Numeric tag identifier |
| `tagname` | Human-readable tag name (e.g., `HWPTAG_PARA_TEXT`) |
| `size` | Payload size in bytes |

**Sources:** [docs/hwp5proc.rst:119-146](), [samples/match-field-start-end.dat:1-83]()

### Examples

#### Basic Usage: Display All Records

```bash
hwp5proc records sample.hwp DocInfo
```

Outputs the complete record structure of the `DocInfo` stream.

#### Range Filtering

```bash
hwp5proc records sample.hwp DocInfo --range=0-2
```

Displays only the first three records (sequence numbers 0, 1, and 2).

#### Raw Output for Pipelining

```bash
hwp5proc records --raw sample.hwp DocInfo --range=0-2 > subset.rec
hwp5proc records < subset.rec
```

Extracts records 0-2 as raw binary data, then displays them by reading from stdin. This demonstrates the pipeline capability for advanced processing workflows.

#### Stream Name Shortcuts

```bash
# Full stream name
hwp5proc records sample.hwp DocInfo

# Lowercase shortcut
hwp5proc records sample.hwp docinfo

# Section shortcut
hwp5proc records sample.hwp BodyText/Section0
hwp5proc records sample.hwp bodytext/0
```

**Sources:** [docs/hwp5proc.rst:130-146]()

---

## Command: `models`

### Purpose

The `models` command parses record payloads into structured Python objects and displays their contents. Unlike `records`, which only shows record metadata, `models` interprets the binary payload according to type-specific schemas, revealing the actual document content and structure.

### Usage

```
hwp5proc models [options] [<hwp5file>] [<record-stream>]
```

### Key Options

| Option | Description |
|--------|-------------|
| `--simple` | Use simplified output format (more readable) |
| `--format=FORMAT` | Custom output format string (Python `%` formatting) |
| `--treegroup=N` | Limit output to specific tree group number |
| `--seqno=N` | Limit output to specific record sequence number |
| `-V VERSION` | Specify format version when reading from stdin |

### Output Formats

The `models` command supports two primary output modes:

#### Default Format (JSON-like)

Each model is output as a JSON structure with metadata and parsed fields:

```json
{
  "type": "Record",
  "tagid": 67,
  "tagname": "HWPTAG_PARA_TEXT",
  "level": 3,
  "seqno": 197,
  "size": 56,
  "content": {
    "charshape": [0, 19],
    "text": "sample text content..."
  }
}
```

#### Simple Format (`--simple`)

Outputs one line per model with tab-separated fields:

```
<level> <tagid> <tagname> [field1=value1] [field2=value2] ...
```

Example:
```
3   67  HWPTAG_PARA_TEXT    charshape=[0, 19]   text="sample text..."
2   66  HWPTAG_PARA_HEADER  nchars=56  controlmask=0x8000
```

**Sources:** [docs/hwp5proc.rst:147-185]()

### Custom Format Strings

The `--format` option accepts Python-style format strings with placeholders:

| Placeholder | Description |
|-------------|-------------|
| `%(level)s` | Nesting level |
| `%(seqno)s` | Sequence number |
| `%(tagid)s` | Tag ID (numeric) |
| `%(tagname)s` | Tag name (string) |
| `%(size)s` | Payload size |

Example:
```bash
hwp5proc models --format='%(level)s %(tagname)s\n' sample.hwp bodytext/0
```

Output:
```
0 HWPTAG_DOCUMENT_PROPERTIES
1 HWPTAG_PARA_HEADER
2 HWPTAG_PARA_TEXT
```

**Sources:** [docs/hwp5proc.rst:166-171]()

### Filtering Options

#### Tree Group Filtering

The `--treegroup` option limits output to a specific structural group within the record tree. HWP documents contain nested record structures; tree groups are logical subdivisions.

```bash
hwp5proc models --simple --treegroup=1 sample.hwp bodytext/0
```

#### Sequence Number Filtering

The `--seqno` option displays only the model at a specific sequence number:

```bash
hwp5proc models --simple --seqno=4 sample.hwp bodytext/0
```

**Sources:** [docs/hwp5proc.rst:173-176]()

### Examples

#### Basic Model Display

```bash
hwp5proc models sample.hwp DocInfo
hwp5proc models sample.hwp BodyText/Section0
```

#### Readable Format for Paragraph Analysis

```bash
hwp5proc models --simple sample.hwp bodytext/0
```

Output shows paragraph headers, text content, and formatting information in a compact format.

#### Pipeline from Extracted Stream

```bash
# Extract stream to file
hwp5proc cat sample.hwp BodyText/Section0 > Section0.bin

# Parse models from file
hwp5proc models -V 5.0.1.7 < Section0.bin
```

This demonstrates offline analysis: extract once, parse multiple times with different options.

#### Custom Format for Specific Fields

```bash
hwp5proc models --format='%(level)s %(tagname)s\n' sample.hwp bodytext/0
```

Displays only nesting level and tag names, useful for understanding document structure hierarchy.

**Sources:** [docs/hwp5proc.rst:158-185]()

---

## Command: `find`

### Purpose

The `find` command searches across one or more HWP files for record models matching specified predicates. It is designed for:

- Locating specific content types across multiple documents
- Finding parsing errors (incompletely parsed models)
- Bulk analysis and content extraction
- Quality assurance and testing

### Usage

```
hwp5proc find [options] <hwp5file> [<hwp5file> ...]
```

**Note:** Unlike `records` and `models`, the `find` command requires at least one HWP file and does not support stdin input, as it is designed for multi-file searching.

### Key Options

| Option | Description |
|--------|-------------|
| `--model=NAME` | Find models with the specified model name (e.g., `Paragraph`) |
| `--tag=TAG` | Find models with the specified tag name or numeric ID |
| `--incomplete` | Find models that were incompletely parsed (parsing errors) |
| `--dump` | Dump the raw record bytes of matched models |

**Sources:** [docs/hwp5proc.rst:186-207]()

### Predicate Types

#### Model Name Predicate

Searches by Python model class name. Model names are derived from tag names but are CamelCase and shortened.

```bash
hwp5proc find --model=Paragraph samples/*.hwp
```

Common model names:
- `Paragraph` (from `HWPTAG_PARA_TEXT`)
- `ParaHeader` (from `HWPTAG_PARA_HEADER`)
- `CharShape` (from `HWPTAG_PARA_CHAR_SHAPE`)
- `Table` (from `HWPTAG_TABLE`)

#### Tag Predicate

Searches by tag name (string) or tag ID (numeric).

By tag name:
```bash
hwp5proc find --tag=HWPTAG_PARA_TEXT samples/*.hwp
```

By numeric tag ID:
```bash
hwp5proc find --tag=66 samples/*.hwp
```

Tag IDs and names are defined in the `tagids` module. Common tags include:
- `66`: `HWPTAG_PARA_HEADER`
- `67`: `HWPTAG_PARA_TEXT`
- `68`: `HWPTAG_PARA_CHAR_SHAPE`
- `72`: `HWPTAG_BIN_DATA`

**Sources:** [docs/hwp5proc.rst:197-202]()

#### Incomplete Parse Predicate

The `--incomplete` flag finds records that the model parser could not fully interpret. This indicates:
- Unknown or undocumented record types
- Schema mismatches (parser expects different structure than actual payload)
- Potential parser bugs
- New or experimental features in HWP files

```bash
hwp5proc find --incomplete samples/*.hwp
```

Incomplete models often appear as generic `UnknownModel` objects or models with unparsed payload remainder.

**Sources:** [docs/hwp5proc.rst:203-207]()

### Output Format

The `find` command outputs one line per match in the format:

```
<hwp5file>:<stream>:<seqno> <tagid> <tagname>
```

Example:
```
sample-5017.hwp:BodyText/Section0:4 67 HWPTAG_PARA_TEXT
sample-5017.hwp:BodyText/Section0:12 67 HWPTAG_PARA_TEXT
sample-5017.hwp:BodyText/Section1:3 67 HWPTAG_PARA_TEXT
```

Each line identifies:
- The HWP file containing the match
- The stream name within the file
- The sequence number within the stream
- The tag ID and tag name

This format enables scripting workflows: each line can be parsed to extract the match location and processed further.

**Sources:** [docs/hwp5proc.rst:186-207]()

### Examples

#### Find All Paragraphs

```bash
hwp5proc find --model=Paragraph samples/*.hwp
```

Or equivalently by tag:
```bash
hwp5proc find --tag=HWPTAG_PARA_TEXT samples/*.hwp
hwp5proc find --tag=66 samples/*.hwp
```

#### Find Incompletely Parsed Records

```bash
hwp5proc find --tag=HWPTAG_LIST_HEADER --incomplete samples/*.hwp
```

This searches for `HWPTAG_LIST_HEADER` records that were not fully parsed, useful for identifying parser limitations or undocumented features.

#### Dump Raw Bytes of Matches

```bash
hwp5proc find --tag=HWPTAG_LIST_HEADER --incomplete --dump samples/*.hwp
```

The `--dump` option outputs the raw record bytes in hexadecimal format, enabling manual analysis or debugging of parsing issues. Output includes:
- The match identification line
- A hex dump of the record's tag, size, and payload

**Sources:** [docs/hwp5proc.rst:197-207]()

---

## Command Relationships and Workflows

### Record-to-Model Pipeline

```mermaid
graph TD
    INPUT["HWP File<br/>sample.hwp"]
    
    subgraph "Extract & Filter"
        RECORDS["hwp5proc records<br/>--raw --range=10-20"]
        RAWFILE["subset.rec<br/>(binary file)"]
    end
    
    subgraph "Parse & Analyze"
        MODELS["hwp5proc models<br/>-V 5.0.1.7"]
        JSON["Parsed models<br/>(JSON output)"]
    end
    
    INPUT --> RECORDS
    RECORDS --> RAWFILE
    RAWFILE --> MODELS
    MODELS --> JSON
```

**Workflow:** Extract specific record ranges as raw binary, then parse them separately. This is useful for:
- Isolating problematic records for debugging
- Reducing memory usage on large files
- Repeated analysis with different parsing options

**Sources:** [docs/hwp5proc.rst:138-146](), [docs/hwp5proc.rst:181-185]()

### Multi-File Search to Detailed Analysis

```mermaid
graph LR
    CORPUS["Document Corpus<br/>samples/*.hwp"]
    
    subgraph "Search Phase"
        FIND["hwp5proc find<br/>--model=Paragraph"]
        MATCHES["Match list<br/>file:stream:seqno"]
    end
    
    subgraph "Extract Phase"
        SCRIPT["Parse script"]
        CAT["hwp5proc cat<br/>extract stream"]
        STREAM["stream.bin"]
    end
    
    subgraph "Analysis Phase"
        MODELS["hwp5proc models<br/>--seqno=N"]
        DETAIL["Detailed model<br/>inspection"]
    end
    
    CORPUS --> FIND
    FIND --> MATCHES
    MATCHES --> SCRIPT
    SCRIPT --> CAT
    CAT --> STREAM
    STREAM --> MODELS
    MODELS --> DETAIL
```

**Workflow:** 
1. Use `find` to locate specific content across many files
2. Parse match locations from output
3. Use `cat` to extract relevant streams
4. Use `models` with `--seqno` to examine specific matches in detail

**Sources:** [docs/hwp5proc.rst:186-207]()

---

## Tag Identifiers

### Common Tag IDs

The following table lists frequently encountered tag identifiers in HWP files:

| Tag ID | Tag Name | Description |
|--------|----------|-------------|
| 16 | `HWPTAG_DOCUMENT_PROPERTIES` | Document-level properties and settings |
| 66 | `HWPTAG_PARA_HEADER` | Paragraph metadata (styling, layout) |
| 67 | `HWPTAG_PARA_TEXT` | Paragraph text content |
| 68 | `HWPTAG_PARA_CHAR_SHAPE` | Character shape (font, size, style) |
| 69 | `HWPTAG_PARA_LINE_SEG` | Line segmentation within paragraph |
| 71 | `HWPTAG_CTRL_HEADER` | Control element header (field, etc.) |
| 72 | `HWPTAG_BIN_DATA` | Binary data reference (images, etc.) |
| 256 | `HWPTAG_ID_MAPPINGS` | ID mapping tables |

### Tag Name Format

Tag names follow the pattern `HWPTAG_<CATEGORY>_<ELEMENT>`:
- `HWPTAG_PARA_*`: Paragraph-related records
- `HWPTAG_CTRL_*`: Control element records  
- `HWPTAG_LIST_*`: List structure records
- `HWPTAG_TABLE_*`: Table records

All tag identifiers are defined in the `tagids` module of the core library (see [8.1](#8.1) for API details).

**Sources:** [samples/match-field-start-end.dat:1-83]()

---

## Standard Input Processing

### Version Specification

When reading from stdin, both `records` and `models` require the `-V` option to specify the HWP format version:

```bash
cat stream.bin | hwp5proc records -V 5.0.1.7
cat stream.bin | hwp5proc models -V 5.0.1.7
```

Common version values:
- `5.0.0.1`
- `5.0.1.7`
- `5.0.2.4`
- `5.0.3.0`

The version string must match the HWP file's format version for correct parsing. You can determine a file's version with:

```bash
hwp5proc version file.hwp
```

### Pipeline Example

```bash
# Extract raw record stream
hwp5proc records --raw sample.hwp DocInfo > docinfo.rec

# Parse with different options
hwp5proc models -V 5.0.1.7 < docinfo.rec --simple
hwp5proc models -V 5.0.1.7 < docinfo.rec --format='%(tagname)s\n'
```

**Sources:** [docs/hwp5proc.rst:138-146](), [docs/hwp5proc.rst:177-185]()

---

## Performance Considerations

### Large File Handling

For very large HWP files, consider:

1. **Stream-level processing**: Process one stream at a time instead of the entire file
   ```bash
   hwp5proc models sample.hwp BodyText/Section0
   ```

2. **Range filtering**: Use `--range` with `records` to limit processing
   ```bash
   hwp5proc records sample.hwp DocInfo --range=0-100
   ```

3. **Simple format**: Use `--simple` flag with `models` for lower memory usage
   ```bash
   hwp5proc models --simple sample.hwp bodytext/0
   ```

### Batch Processing

For processing multiple files, use `find` for initial filtering, then process matches individually:

```bash
# Find all files with incomplete parses
hwp5proc find --incomplete samples/*.hwp > incomplete.txt

# Process each match location individually
# (Parse incomplete.txt and use cat/models on specific streams)
```

**Sources:** [docs/hwp5proc.rst:119-207]()

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| "Unknown record tag" | File contains undocumented tag IDs | Use `--incomplete` with `find` to locate, then `--dump` to inspect raw bytes |
| "Version mismatch" error on stdin | `-V` option not specified or incorrect | Always specify `-V` when using stdin; verify with `hwp5proc version` |
| Incomplete model parsing | Parser schema mismatch or unknown structure | Report as issue; use `records` command to inspect raw structure |
| Empty output | Wrong stream name or file corrupted | Use `hwp5proc ls` to verify stream names |

### Debugging Workflow

For investigating parsing issues:

1. **Identify the problem record**:
   ```bash
   hwp5proc find --incomplete --tag=TAGNAME file.hwp
   ```

2. **Extract raw record**:
   ```bash
   hwp5proc records --raw file.hwp StreamName --range=N-N > record.bin
   ```

3. **Inspect hex dump**:
   ```bash
   hexdump -C record.bin
   ```

4. **Compare with HWP specification**: Refer to "HWP Binary Specification 1.1" from Hancom Inc.

**Sources:** [docs/hwp5proc.rst:203-207](), [README:72-74]()

---

