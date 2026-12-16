<!-- source: DeepWiki mcp.deepwiki.com · repo Werni2A/OpenAllegroParser · page 3 Binary Parsing System · fetched 2026-11-16 -->

# Binary Parsing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/include/DataStream.hpp](lib/include/DataStream.hpp)
- [lib/include/Parser.hpp](lib/include/Parser.hpp)
- [lib/src/DataStream.cpp](lib/src/DataStream.cpp)
- [lib/src/Parser.cpp](lib/src/Parser.cpp)

</details>



## Purpose and Scope

The Binary Parsing System is the core subsystem responsible for reading and interpreting proprietary Cadence Allegro binary file formats. This system provides sequential binary I/O operations, file format detection, ZIP archive extraction, and orchestration of the parsing process to convert raw binary data into structured data models.

This page covers the high-level architecture and workflow of the binary parsing system. For detailed information about specific components, see:
- [Parser Class](#3.1) - Detailed Parser methods and parsing logic
- [DataStream Binary I/O](#3.2) - Low-level binary reading operations
- [ZIP Archive Extraction](#3.3) - Embedded ZIP file handling
- [PAD File Parsing](#3.4) - Specific PAD file format details and unknownParam configuration

## System Architecture

The binary parsing system consists of two primary classes that work together to transform binary files into structured data:

**Binary Parsing System Architecture**

```mermaid
graph TB
    subgraph "Input Layer"
        BinaryFile["Binary File<br/>(*.pad, *.brd, *.mdd, etc.)"]
    end
    
    subgraph "Binary Parsing System"
        Parser["Parser<br/>lib/include/Parser.hpp<br/>lib/src/Parser.cpp"]
        DataStream["DataStream<br/>lib/include/DataStream.hpp<br/>lib/src/DataStream.cpp"]
        FileTypeDetection["getFileTypeByExtension()<br/>File Format Detection"]
        ZipExtraction["gotoNextZip()<br/>exportZip()<br/>ZIP Extraction"]
        ValidationLayer["assumeData()<br/>assumeZero()<br/>Validation Methods"]
    end
    
    subgraph "Configuration"
        UnknownParam["unknownParam<br/>struct in Parser.hpp"]
    end
    
    subgraph "Output Layer"
        PadFile["PadFile<br/>Data Model"]
        Symbol["Symbol<br/>Data Model"]
        ExtractedZIP["Extracted ZIP Files"]
    end
    
    BinaryFile --> Parser
    Parser --> FileTypeDetection
    Parser --> DataStream
    DataStream --> ValidationLayer
    Parser --> ZipExtraction
    UnknownParam -.->|"configures"| Parser
    
    Parser -->|"readPadFile()"| PadFile
    Parser -->|"readSymbol()"| Symbol
    Parser -->|"exportZipFiles()"| ExtractedZIP
    
    DataStream -->|"readUint8/16/32()<br/>readInt8/16/32()<br/>readStringZeroTerm()"| Parser
```

**Sources:** [lib/include/Parser.hpp:1-119](), [lib/include/DataStream.hpp:1-202](), [lib/src/Parser.cpp:1-939]()

## Core Components

### Parser Class

The `Parser` class is the main orchestrator of the binary parsing system. It manages file I/O, delegates binary reading to `DataStream`, and constructs high-level data models.

**Key Responsibilities:**
- File opening and closing via `openFile()` and `closeFile()`
- File type detection via `getFileTypeByExtension()`
- Reading structured data via `readPadFile()` and `readSymbol()`
- ZIP file detection and extraction via `gotoNextZip()` and `exportZip()`

**Member Variables:**
| Variable | Type | Purpose |
|----------|------|---------|
| `mFileType` | `FileType` | Detected file type based on extension |
| `mFileFormatVersion` | `FileFormatVersion` | Format version (currently always Unknown) |
| `mInputFile` | `fs::path` | Path to the input binary file |
| `mInputFileSize` | `size_t` | Total file size in bytes |
| `mDs` | `DataStream` | Binary stream for sequential reading |
| `uparam` | `unknownParam` | Configuration for dynamic structure handling |

**Sources:** [lib/include/Parser.hpp:38-116](), [lib/src/Parser.cpp:27-41]()

### DataStream Class

The `DataStream` class extends `std::ifstream` to provide specialized methods for sequential binary data reading. It abstracts low-level I/O operations and provides validation capabilities.

**Key Capabilities:**
- **Primitive Type Reading:** `readUint8()`, `readUint16()`, `readUint32()`, `readInt8()`, `readInt16()`, `readInt32()`
- **String Reading:** `readStringZeroTerm()`, `readStrZeroTerm4BytePad()`, `readStrZeroTermBlock()`
- **Offset Management:** `getCurrentOffset()`, `setCurrentOffset()`
- **Validation:** `assumeData()`, `assumeZero()`
- **Padding:** `padTo4ByteBoundary()`, `padRest()`

**Sources:** [lib/include/DataStream.hpp:15-199](), [lib/src/DataStream.cpp:1-313]()

## File Format Detection

The Parser identifies file types based on file extension using a mapping defined in `getFileTypeByExtension()`:

**Supported File Extensions**

```mermaid
graph LR
    subgraph "File Extension Mapping"
        ExtMap["extensionFileTypeMap<br/>std::map<std::string, FileType>"]
    end
    
    subgraph "Supported Extensions"
        BRD[".brd → FileType::brd"]
        MDD[".mdd → FileType::mdd"]
        DRA[".dra → FileType::dra"]
        PSM[".psm → FileType::psm"]
        SSM[".ssm → FileType::ssm"]
        FSM[".fsm → FileType::fsm"]
        OSM[".osm → FileType::osm"]
        BSM[".bsm → FileType::bsm"]
        PAD[".pad → FileType::pad"]
    end
    
    ExtMap --> BRD
    ExtMap --> MDD
    ExtMap --> DRA
    ExtMap --> PSM
    ExtMap --> SSM
    ExtMap --> FSM
    ExtMap --> OSM
    ExtMap --> BSM
    ExtMap --> PAD
```

The file extension is converted to lowercase for case-insensitive matching. If an unknown extension is encountered, a `std::runtime_error` is thrown.

**Sources:** [lib/src/Parser.cpp:44-76]()

## Parsing Workflow

The binary parsing system follows a well-defined workflow from file opening to data model construction:

**End-to-End Parsing Process**

```mermaid
graph TD
    Start["Constructor<br/>Parser(fs::path)"]
    DetectType["getFileTypeByExtension()<br/>Detect FileType from extension"]
    OpenFile["openFile()<br/>Initialize DataStream"]
    CheckZIP{"Contains<br/>embedded ZIP?"}
    ScanZIP["getFilesInBinary()<br/>gotoNextZip()<br/>Scan for ZIP magic bytes"]
    ExtractZIP["exportZip()<br/>Extract ZIP to temp directory"]
    ParseData["readPadFile(unknownParam)<br/>Parse binary structures"]
    ReadPrimitives["DataStream methods:<br/>readUint32(), readInt32(),<br/>readStringZeroTerm()"]
    ValidateData["assumeData(), assumeZero()<br/>Validate expected patterns"]
    ReadPad["readPad(idx, isUsrLayer)<br/>Parse layer definitions"]
    ReadSymbol["readSymbol()<br/>Parse drill symbols"]
    BuildModel["Construct PadFile object<br/>with parsed data"]
    CloseFile["Destructor ~Parser()<br/>closeFile()"]
    
    Start --> DetectType
    DetectType --> OpenFile
    OpenFile --> CheckZIP
    CheckZIP -->|"Yes"| ScanZIP
    CheckZIP -->|"No"| ParseData
    ScanZIP --> ExtractZIP
    ExtractZIP --> ParseData
    ParseData --> ReadPrimitives
    ReadPrimitives --> ValidateData
    ParseData --> ReadPad
    ParseData --> ReadSymbol
    ReadPad --> BuildModel
    ReadSymbol --> BuildModel
    BuildModel --> CloseFile
```

**Key Workflow Stages:**

1. **Initialization** ([Parser.cpp:27-35]()): Constructor detects file type and opens the file
2. **ZIP Detection** ([Parser.cpp:162-179]()): Scans for ZIP magic bytes `0x50 0x4b 0x03 0x04`
3. **ZIP Extraction** ([Parser.cpp:182-265]()): Extracts embedded ZIP archives using libzippp
4. **Sequential Parsing** ([Parser.cpp:364-939]()): Reads data structures sequentially using DataStream
5. **Validation** ([DataStream.cpp:276-313]()): Validates expected byte patterns during parsing
6. **Model Construction**: Builds `PadFile`, `Pad`, and `Symbol` objects from parsed data
7. **Cleanup** ([Parser.cpp:38-41]()): Destructor closes file stream

**Sources:** [lib/src/Parser.cpp:27-939](), [lib/src/DataStream.cpp:1-313]()

## Data Validation and Error Handling

The binary parsing system implements defensive programming through extensive validation to catch format mismatches and ensure data integrity:

### Validation Methods

**DataStream Validation Functions**

| Method | Purpose | Behavior on Failure |
|--------|---------|---------------------|
| `assumeData(vector<uint8_t>, string)` | Verify expected byte sequence | Throws `runtime_error` with hex dump |
| `assumeZero(size_t, string)` | Verify sequence of zero bytes | Throws `runtime_error` with hex dump |
| `padTo4ByteBoundary()` | Verify padding to 4-byte alignment | Throws if padding bytes are not zero |
| `padRest(offset, blockSize, bool)` | Verify block size alignment | Throws if already exceeded block size |

**Sources:** [lib/src/DataStream.cpp:276-313](), [lib/include/DataStream.hpp:184-198]()

### Validation Examples in Parser

Throughout the parsing process, the Parser validates assumptions about the binary format:

**Fixed Byte Patterns:**
```
mDs.assumeData({0x00, 0x05, 0x14, 0x00, 0x03, 0x00, 0x00, 0x00}, "Start Sequence - 0")
```
Source: [lib/src/Parser.cpp:374]()

**Zero-filled Regions:**
```
mDs.assumeZero(8, "unknown - 1")
```
Source: [lib/src/Parser.cpp:426]()

**Calculated Values:**
```cpp
if(fileSize != mInputFileSize) {
    throw std::runtime_error{fmt::format("File size is {} but got {} Byte!", mInputFileSize, fileSize)};
}
```
Source: [lib/src/Parser.cpp:389-392]()

### Error Reporting

When validation fails, the system provides detailed error information:
- **Hex dumps** of expected vs. actual data via `getStrFromData()`
- **File offsets** via `getCurrentOffset()` and `printCurrentOffset()`
- **Contextual messages** via spdlog logging
- **Formatted output** via fmt library

**Sources:** [lib/src/DataStream.cpp:222-273](), [lib/src/DataStream.cpp:276-303]()

## ZIP Archive Handling

The binary parsing system can detect and extract ZIP archives embedded within binary files:

**ZIP Detection and Extraction Flow**

```mermaid
graph TD
    Start["getFilesInBinary()"]
    SaveOffset["Save current offset"]
    ResetStream["setCurrentOffset(0)"]
    ScanLoop{"End of file?"}
    CheckMagic["peek(4)<br/>Check for magic bytes"]
    IsMagic{"Matches<br/>0x50 0x4b 0x03 0x04?"}
    RecordZIP["Record ZIP offset"]
    Continue["Advance 1 byte"]
    RestoreOffset["Restore original offset"]
    
    ExportStart["exportZip(outputPath, size)"]
    ReadBuffer["Read ZIP data into buffer"]
    CreateArchive["ZipArchive::fromBuffer()"]
    OpenArchive["ZipArchive::open(ReadOnly)"]
    ExportContainer["Write ZIP file to disk"]
    ExtractEntries["Extract each entry from ZIP"]
    WriteFiles["Write extracted files to disk"]
    CloseArchive["ZipArchive::close()"]
    
    Start --> SaveOffset
    SaveOffset --> ResetStream
    ResetStream --> ScanLoop
    ScanLoop -->|"No"| CheckMagic
    ScanLoop -->|"Yes"| RestoreOffset
    CheckMagic --> IsMagic
    IsMagic -->|"Yes"| RecordZIP
    IsMagic -->|"No"| Continue
    RecordZIP --> RestoreOffset
    Continue --> ScanLoop
    
    RestoreOffset -.->|"For each ZIP"| ExportStart
    ExportStart --> ReadBuffer
    ReadBuffer --> CreateArchive
    CreateArchive --> OpenArchive
    OpenArchive --> ExportContainer
    ExportContainer --> ExtractEntries
    ExtractEntries --> WriteFiles
    WriteFiles --> CloseArchive
```

**ZIP Magic Bytes:** The system searches for the ZIP local file header signature `0x50 0x4b 0x03 0x04` to identify embedded ZIP archives.

**Known Issue:** The magic bytes appear multiple times within a single ZIP file (once per entry), which can cause false positives. Currently, the system stops after finding the first match as documented in the comment at [Parser.cpp:97-101]().

**Sources:** [lib/src/Parser.cpp:79-109](), [lib/src/Parser.cpp:162-179](), [lib/src/Parser.cpp:182-265]()

## Configuration via unknownParam

The `unknownParam` structure provides runtime configuration for handling dynamic file format variations that cannot be determined from file metadata alone:

**unknownParam Structure**

```mermaid
graph TD
    UP["unknownParam struct"]
    
    Bool0["bool0<br/>Purpose: Unknown"]
    Bool1["bool1<br/>Affects drill parsing<br/>Additional 8 bytes at offset"]
    Bool2["bool2<br/>Layer list selection<br/>layerLst1 vs layerLst2"]
    Int0["int0<br/>Possibly drill-related"]
    NumUser["numUserLayers<br/>Count of user-defined layers"]
    AddStr2["additionalStr2<br/>String count adjustment"]
    
    UP --> Bool0
    UP --> Bool1
    UP --> Bool2
    UP --> Int0
    UP --> NumUser
    UP --> AddStr2
    
    Bool1 -.->|"if true"| DrillBytes["Read 8 bytes at line 604"]
    Bool2 -.->|"selects"| LayerList["layerLst1 or layerLst2"]
    AddStr2 -.->|"affects"| StringCount["7 + additionalStr + additionalStr2"]
```

**Usage in Parser:**
- **Layer list selection:** `const std::vector<PadTypeLayer>& layerLst = (uparam.bool2 ? layerLst2 : layerLst1);` ([Parser.cpp:273](), [Parser.cpp:775]())
- **String count calculation:** `for(size_t i = 0u; i < 7u + additionalStr + uparam.additionalStr2; ++i)` ([Parser.cpp:556]())
- **Conditional parsing:** `if(uparam.bool1)` ([Parser.cpp:602]())

This configuration structure is necessary because PAD files have dynamic structure sizes that cannot be determined from the file itself. See [Parameter Discovery System](#6) for details on how valid parameters are discovered.

**Sources:** [lib/include/Parser.hpp:23-36](), [lib/src/Parser.cpp:273](), [lib/src/Parser.cpp:556](), [lib/src/Parser.cpp:602](), [lib/src/Parser.cpp:775]()

---

