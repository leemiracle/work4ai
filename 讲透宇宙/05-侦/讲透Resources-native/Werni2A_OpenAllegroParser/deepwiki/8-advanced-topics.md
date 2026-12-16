<!-- source: DeepWiki mcp.deepwiki.com · repo Werni2A/OpenAllegroParser · page 8 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/include/DataStream.hpp](lib/include/DataStream.hpp)
- [lib/include/XmlGenerator.hpp](lib/include/XmlGenerator.hpp)
- [lib/src/DataStream.cpp](lib/src/DataStream.cpp)
- [lib/src/Parser.cpp](lib/src/Parser.cpp)
- [lib/src/XmlGenerator.cpp](lib/src/XmlGenerator.cpp)

</details>



## Purpose and Scope

This page covers advanced usage patterns, extension points, and integration strategies for developers working with OpenAllegroParser. Topics include extending the parser for new file formats, implementing custom validation logic, integrating with Cadence tools, and working with the dynamic binary structure system.

For basic usage and command-line operations, see [Command Line Usage](#2.2). For details on the parameter discovery system for `.pad` files, see [Parameter Discovery System](#6). For testing and quality assurance practices, see [Testing and Quality Assurance](#7).

---

## System Extension Architecture

The OpenAllegroParser architecture provides several well-defined extension points for developers who need to add support for new file formats, customize validation behavior, or integrate with external tools.

```mermaid
graph TB
    subgraph "Core Extension Points"
        Parser["Parser Class<br/>[lib/src/Parser.cpp]"]
        DataStream["DataStream Class<br/>[lib/include/DataStream.hpp]"]
        XmlGen["XmlGenerator Class<br/>[lib/src/XmlGenerator.cpp]"]
    end
    
    subgraph "File Format Extension"
        GetFileType["getFileTypeByExtension()<br/>[Parser.cpp:44-76]"]
        ExtMap["extensionFileTypeMap<br/>Line 51-62"]
        OpenFile["openFile()<br/>[Parser.cpp:133-148]"]
    end
    
    subgraph "Validation Extension"
        AssumeData["assumeData()<br/>[DataStream.cpp:276-303]"]
        AssumeZero["assumeZero()<br/>[DataStream.cpp:306-313]"]
        PrintUnknown["printUnknownData()<br/>[DataStream.cpp:173-181]"]
    end
    
    subgraph "Export Extension"
        GenerateXml["generateXml()<br/>[XmlGenerator.cpp:213-506]"]
        ExportToXml["exportToXml()<br/>[XmlGenerator.cpp:509-518]"]
        ExportVersion["mExportVersion<br/>[XmlGenerator.hpp:48]"]
    end
    
    Parser --> GetFileType
    Parser --> OpenFile
    GetFileType --> ExtMap
    
    DataStream --> AssumeData
    DataStream --> AssumeZero
    DataStream --> PrintUnknown
    
    XmlGen --> GenerateXml
    XmlGen --> ExportToXml
    GenerateXml --> ExportVersion
    
    style Parser fill:#e6f3ff
    style DataStream fill:#e6f3ff
    style XmlGen fill:#e6f3ff
```

**Extension Points Overview**

| Extension Point | Location | Purpose | Key Methods/Properties |
|----------------|----------|---------|----------------------|
| File Format Handler | `Parser::getFileTypeByExtension()` | Add new file extensions | `extensionFileTypeMap` |
| Parsing Logic | `Parser::readPadFile()` | Implement format-specific parsing | `readPad()`, `readSymbol()` |
| Validation Rules | `DataStream` methods | Custom validation patterns | `assumeData()`, `assumeZero()` |
| XML Export | `XmlGenerator::generateXml()` | Customize XML output structure | `appendPad()`, `appendSymbol()` |
| Version Compatibility | `XmlGenerator::mExportVersion` | Handle different tool versions | Format version flags |

Sources: [lib/src/Parser.cpp:44-76](), [lib/include/DataStream.hpp:184-199](), [lib/src/XmlGenerator.cpp:213-506](), [lib/include/XmlGenerator.hpp:46-48]()

---

## Data Validation Framework

The `DataStream` class provides a comprehensive validation framework that serves dual purposes: ensuring parsing correctness and aiding reverse engineering efforts. This framework is critical for detecting format deviations and debugging parsing issues.

```mermaid
graph LR
    subgraph "Validation Methods"
        AssumeData["assumeData()<br/>Compare against<br/>expected byte sequence"]
        AssumeZero["assumeZero()<br/>Verify zero padding"]
        PrintUnknown["printUnknownData()<br/>Debug unknown regions"]
    end
    
    subgraph "Usage Pattern in Parser"
        StartSeq["Parse known structure<br/>[Parser.cpp:374-379]"]
        UnknownRegion["Encounter unknown bytes<br/>[Parser.cpp:485]"]
        ValidateKnown["Validate assumptions<br/>[Parser.cpp:443-449]"]
    end
    
    subgraph "Error Handling"
        CheckFail["Assumption Failed"]
        LogError["spdlog::error()<br/>Log mismatch details"]
        ThrowException["throw runtime_error<br/>Halt parsing"]
    end
    
    StartSeq --> ValidateKnown
    UnknownRegion --> PrintUnknown
    ValidateKnown --> AssumeData
    ValidateKnown --> AssumeZero
    
    AssumeData --> CheckFail
    AssumeZero --> CheckFail
    CheckFail --> LogError
    LogError --> ThrowException
    
    style CheckFail fill:#ffe6e6
    style LogError fill:#fff4e6
    style ThrowException fill:#ffe6e6
```

### Validation Method Details

#### `assumeData()`

Validates that the next bytes in the stream exactly match an expected sequence. Throws `runtime_error` with detailed diagnostic information on mismatch.

```
Usage Example from Parser.cpp:
Line 374: mDs.assumeData({0x00, 0x05, 0x14, 0x00, 0x03, 0x00, 0x00, 0x00}, "Start Sequence - 0");
Line 525: mDs.assumeData({0x15, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00}, "unknown - 7a");
```

**Implementation Strategy**: The method reads the specified number of bytes and compares them element-by-element. On failure, it generates a formatted hex dump showing both expected and actual data at the current file offset.

Sources: [lib/src/DataStream.cpp:276-303](), [lib/src/Parser.cpp:374-379]()

#### `assumeZero()`

Specialized validation for zero-padded regions. Commonly used for alignment padding or reserved fields.

```
Usage Examples:
Line 426: mDs.assumeZero(8, "unknown - 1");
Line 449: mDs.assumeZero(57, "unknown - 3b");
Line 683: mDs.assumeZero(6, "unknown - 15");
```

**Design Rationale**: Many binary formats use zero padding for 4-byte or 8-byte alignment. This method provides a concise way to validate these regions while documenting their purpose.

Sources: [lib/src/DataStream.cpp:306-313](), [lib/src/Parser.cpp:426-450]()

#### `printUnknownData()`

Non-failing diagnostic method that reads and logs unknown byte sequences using `spdlog::warn()`. Essential for reverse engineering when the purpose of data is not yet understood.

```
Debug Pattern:
Line 485: mDs.printUnknownData(46, "unknown - 4");
Line 608: mDs.printUnknownData(4, "unknown - 12");
Line 770: mDs.printUnknownData(8, "Something with counterdepth");
```

**Output Format**: Generates hexadecimal and ASCII representation with file offset markers, making it easy to correlate with hex editor views.

Sources: [lib/src/DataStream.cpp:173-181](), [lib/src/Parser.cpp:485-608]()

### Implementing Custom Validation

To add custom validation logic:

1. **Extend DataStream**: Add new validation methods to `DataStream` class for domain-specific checks
2. **Use Existing Patterns**: Combine `assumeData()`, `assumeZero()`, and `printUnknownData()` to incrementally understand format regions
3. **Error Context**: Always provide descriptive comments to `assumeData()` calls explaining what structure is being validated

Sources: [lib/include/DataStream.hpp:184-199]()

---

## XML Export and Cadence Integration

The `XmlGenerator` class bridges between the internal `PadFile` data model and the XML format used by Cadence Padstack Editor. This integration is critical for round-trip workflows where files are parsed, modified, and re-imported into Cadence tools.

```mermaid
graph TB
    subgraph "Workflow: Binary to XML to Cadence"
        BinPad["Binary .pad File"]
        Parser["Parser::readPadFile()<br/>[Parser.cpp:364-939]"]
        PadFile["PadFile Data Structure<br/>[lib/include/Parser.hpp]"]
        XmlGen["XmlGenerator Constructor<br/>[XmlGenerator.hpp:25-27]"]
        GenerateXml["generateXml()<br/>[XmlGenerator.cpp:213-506]"]
        ExportXml["exportToXml()<br/>[XmlGenerator.cpp:509-518]"]
        PxmlFile[".pxml XML File"]
        CadenceTool["padstack_editor.exe<br/>Cadence Padstack Editor"]
    end
    
    BinPad --> Parser
    Parser --> PadFile
    PadFile --> XmlGen
    XmlGen --> GenerateXml
    GenerateXml --> ExportXml
    ExportXml --> PxmlFile
    PxmlFile --> CadenceTool
    CadenceTool -.->|"Edit & Export"| PxmlFile
    
    style PadFile fill:#e6f3ff
    style PxmlFile fill:#e6ffe6
    style CadenceTool fill:#fff4e6
```

### Version-Dependent Export

The `XmlGenerator` supports multiple export versions to maintain compatibility with different Cadence tool versions. This is controlled via the `mExportVersion` member.

| Export Version | Behavior | Compatibility |
|---------------|----------|---------------|
| `0` | Fixed floating-point accuracy | Older Cadence versions |
| `1` | Adjusted floating-point format | Newer Cadence versions |

**Format Differences**:

```
Version 0 (Fixed Accuracy):
- Uses precision from PadFile.accuracy field
- Format: "%.{accuracy}f"

Version 1 (Adjusted):  
- Uses "%g" format (auto-adjusts precision)
- Omits zero-valued optional elements
```

Implementation locations:
- [lib/src/XmlGenerator.cpp:165-210]() - Format string methods
- [lib/src/XmlGenerator.cpp:395-441]() - Version-conditional export logic

Sources: [lib/include/XmlGenerator.hpp:46-48](), [lib/src/XmlGenerator.cpp:165-210]()

### Fixed-Point to Floating-Point Conversion

Cadence binary formats store coordinates as fixed-point integers. The XML export must convert these to floating-point values.

```mermaid
graph LR
    FixedPt["Fixed-Point Integer<br/>In Binary Format"]
    Accuracy["PadFile.accuracy<br/>Scaling Factor"]
    Convert["FixedPtToFloatPt()<br/>Division Operation"]
    FloatPt["Floating-Point Value<br/>In XML Output"]
    FmtStr["getFloatFmtForScalar()<br/>Version-dependent format"]
    XmlText["XML Text Representation"]
    
    FixedPt --> Convert
    Accuracy --> Convert
    Convert --> FloatPt
    FloatPt --> FmtStr
    FmtStr --> XmlText
    
    style Accuracy fill:#fff4e6
```

**Example from XmlGenerator**:
```
Line 58: mPadFile.FixedPtToFloatPt(aObj.width)
Line 92: mPadFile.FixedPtToFloatPt(aObj.getOffsetX())
Line 269: mPadFile.FixedPtToFloatPt(mPadFile.finished_size)
```

The `accuracy` field (typically 2-4) determines the fixed-point scale factor: `actual_value = integer_value / (10000 * 10^accuracy)`

Sources: [lib/src/XmlGenerator.cpp:58-67](), [lib/src/XmlGenerator.cpp:269-279]()

### Extending XML Export

To customize XML generation:

1. **Add XML Elements**: Modify `generateXml()` to include new elements from `PadFile`
2. **Custom Formatting**: Override `getFloatFmtForScalar()` or `getFloatFmtForTuple()` for custom number formats
3. **Conditional Export**: Use version flags to conditionally include/exclude elements based on Cadence tool version
4. **Pad/Symbol Appendix**: Extend `appendPad()` or `appendSymbol()` for additional geometric properties

Sources: [lib/src/XmlGenerator.cpp:213-506](), [lib/src/XmlGenerator.cpp:70-162]()

---

## Working with unknownParam Configuration

The `unknownParam` structure is a critical component for handling dynamic binary structures in `.pad` files. This system enables parsing of files where structure sizes cannot be determined from file metadata alone.

```mermaid
graph TB
    subgraph "unknownParam Structure"
        UP["unknownParam<br/>Configuration Object"]
        Bool1["bool1<br/>Drill-related flag"]
        Bool2["bool2<br/>Layer list selection"]
        Int0["int0<br/>Unknown drill parameter"]
        NumUser["numUserLayers<br/>User layer count"]
        AddStr2["additionalStr2<br/>String table size"]
    end
    
    subgraph "Parser Decision Points"
        ReadPadFile["readPadFile(unknownParam)<br/>[Parser.cpp:364]"]
        StringCalc["String count calculation<br/>[Parser.cpp:556]"]
        LayerSelect["Layer list selection<br/>[Parser.cpp:273-775]"]
        DrillLogic["Drill parsing logic<br/>[Parser.cpp:602-606]"]
    end
    
    subgraph "Usage in Parsing"
        StrLoop["for i in range(7 + additionalStr<br/>+ uparam.additionalStr2)"]
        LayerChoice["layerLst = uparam.bool2 ?<br/>layerLst2 : layerLst1"]
        DrillCheck["if uparam.bool1:<br/>Parse drill section"]
    end
    
    UP --> Bool1
    UP --> Bool2
    UP --> Int0
    UP --> NumUser
    UP --> AddStr2
    
    ReadPadFile --> UP
    UP --> StringCalc
    UP --> LayerSelect
    UP --> DrillLogic
    
    StringCalc --> StrLoop
    LayerSelect --> LayerChoice
    DrillLogic --> DrillCheck
    
    style UP fill:#fff4e6
    style Bool1 fill:#ffe6e6
    style Bool2 fill:#ffe6e6
```

### Parameter Effects on Parsing

#### `bool2` - Layer List Selection

Controls which predefined layer mapping to use when parsing pad definitions.

```
Line 273: const std::vector<PadTypeLayer>& layerLst = (uparam.bool2 ? layerLst2 : layerLst1);
Line 775: const std::vector<PadTypeLayer>& layerLst = (uparam.bool2 ? layerLst2 : layerLst1);
```

**Impact**: Different Cadence file versions use different layer ordering. This flag selects the appropriate mapping table.

Sources: [lib/src/Parser.cpp:273](), [lib/src/Parser.cpp:775]()

#### `additionalStr2` - String Table Size

Adjusts the number of strings parsed from the index/string pair list.

```
Line 556: for(size_t i = 0u; i < 7u + additionalStr + uparam.additionalStr2; ++i)
```

**Impact**: The string table size varies between files. This parameter extends the base count (7 predefined strings + `additionalStr` user layer names) with additional entries discovered through brute-force parameter search.

Sources: [lib/src/Parser.cpp:556-564]()

#### `bool1` - Drill Information Flag

Controls whether additional drill-related data structures are present.

```
Line 602: if(uparam.bool1)
Line 603: {
Line 604:     mDs.assumeData({0x1c, 0x00}, "unknown - 11.0");
Line 605:     mDs.printUnknownData(6, "unknown - 11.5");
Line 606: }
```

**Impact**: Some pad files contain extended drill configuration data. This flag indicates its presence.

Sources: [lib/src/Parser.cpp:602-606]()

### Parameter Discovery Integration

The `unknownParam` values are typically discovered using `find_parameter_set.py`, which performs brute-force testing of parameter combinations. See [Parameter Discovery System](#6) for the complete workflow.

**Valid Parameter Space**:
- `bool1`: `{true, false}` (2 values)
- `bool2`: `{true, false}` (2 values)
- `int0`: `[0..16]` (17 values)
- `additionalStr2`: `[0..44]` (45 values)
- **Total combinations**: 2 × 2 × 17 × 45 = 3,060 permutations

Sources: [lib/src/Parser.cpp:364-366]()

---

## Advanced Binary Parsing Techniques

### ZIP Archive Handling

Many Cadence binary files embed ZIP archives containing auxiliary data. The parser provides methods to detect and extract these embedded archives.

```mermaid
graph TB
    BinFile["Binary File<br/>with Embedded ZIP"]
    ScanMagic["gotoNextZip()<br/>[Parser.cpp:162-179]<br/>Scan for 0x504B0304"]
    FoundZip{"ZIP Magic<br/>Number Found?"}
    GetFiles["getFilesInBinary()<br/>[Parser.cpp:79-109]<br/>List ZIP offsets"]
    ExportZip["exportZip()<br/>[Parser.cpp:182-265]<br/>Extract using libzippp"]
    OutputDir["Output Directory<br/>fs::temp_directory_path()"]
    
    BinFile --> ScanMagic
    ScanMagic --> FoundZip
    FoundZip -->|Yes| GetFiles
    FoundZip -->|No| ScanMagic
    GetFiles --> ExportZip
    ExportZip --> OutputDir
    
    style FoundZip fill:#fff4e6
    style OutputDir fill:#e6ffe6
```

**ZIP Detection Strategy**:

The parser scans for the ZIP magic number `{0x50, 0x4b, 0x03, 0x04}` to locate embedded archives.

```
Line 168: const std::vector<uint8_t> magicNumberZip{0x50, 0x4b, 0x03, 0x04};
Line 169: if(magicNumberZip == mDs.peek(magicNumberZip.size()))
```

**Known Limitation**: The magic bytes appear multiple times within a single ZIP (once per file entry), causing false positives. Current implementation extracts only the first detected ZIP.

Sources: [lib/src/Parser.cpp:162-179](), [lib/src/Parser.cpp:182-265]()

### String Parsing Variants

The `DataStream` class provides multiple string parsing methods to handle different encoding schemes in the binary format.

| Method | Encoding Scheme | Use Case |
|--------|----------------|----------|
| `readStringZeroTerm()` | Null-terminated | Variable-length strings |
| `readStrZeroTerm4BytePad()` | Null-terminated + 4-byte padding | Aligned string storage |
| `readStrZeroTermBlock(size)` | Null-terminated + fixed block size | Fixed-size fields |
| `readStringLenTerm()` | Length-prefixed (uint16) | Pascal-style strings |
| `readStringLenZeroTerm()` | Length-prefixed + null-terminated | Redundant encoding |

**Usage Patterns in Parser**:

```
Line 445: padFile.swVersion = mDs.readStrZeroTermBlock(60u);
Line 559: const std::string str = mDs.readStrZeroTerm4BytePad();
Line 812: padFile.username = mDs.readStrZeroTerm4BytePad();
Line 826: const std::string quickViewText = mDs.readStrZeroTermBlock(128);
```

Sources: [lib/include/DataStream.hpp:122-167](), [lib/src/DataStream.cpp:40-170]()

### Offset Management and Stream Navigation

The `DataStream` class provides methods for precise offset control, essential for handling non-sequential data structures and implementing lookahead parsing.

```mermaid
graph LR
    GetOffset["getCurrentOffset()<br/>Query position"]
    SetOffset["setCurrentOffset(offset)<br/>Jump to position"]
    Peek["peek(len)<br/>Lookahead without advancing"]
    DiscardBytes["discardBytes(len)<br/>Skip forward"]
    
    GetOffset --> SetOffset
    Peek --> GetOffset
    SetOffset --> GetOffset
    
    style Peek fill:#fff4e6
    style SetOffset fill:#ffe6e6
```

**Pattern: Save/Restore Offset**

```
Usage Example from Parser.cpp:
Line 84-85:  const size_t oldOffset = mDs.setCurrentOffset(0u);
Line 106:    mDs.setCurrentOffset(oldOffset);

Line 123:    const size_t oldOffset = mDs.setCurrentOffset(fileOffset);
Line 127:    mDs.setCurrentOffset(oldOffset);
```

This pattern enables non-destructive file scanning and multi-pass parsing strategies.

Sources: [lib/include/DataStream.hpp:47-72](), [lib/src/Parser.cpp:84-106]()

---

## Error Handling and Diagnostic Infrastructure

### Exception-Based Error Handling

The parser uses `std::runtime_error` exceptions for all error conditions, ensuring that parsing failures are immediately caught and reported with context.

**Common Error Patterns**:

```
Type Mismatch:
Line 72: throw std::runtime_error("Unknown file extension `" + extension + "`");

Size Validation:
Line 390-392: if(fileSize != mInputFileSize)
              throw std::runtime_error{fmt::format("File size is {} but got {} Byte!", ...)};

Unexpected Values:
Line 423: throw std::runtime_error("Unexpected value for some_val, got " + std::to_string(some_val));

EOF Detection:
Line 933-936: if(!mDs.isEoF())
              throw std::runtime_error("Expected EoF!");
```

Sources: [lib/src/Parser.cpp:72](), [lib/src/Parser.cpp:390-392](), [lib/src/Parser.cpp:933-936]()

### Diagnostic Logging with spdlog

The parser uses structured logging at multiple severity levels to provide debugging context without halting execution.

**Logging Levels Used**:

```
INFO Level (Informational):
Line 438: spdlog::info("[{:>2}]: some_idx = {:>2}; some_val = {:>3}", i, some_idx, some_val);
Line 505: spdlog::info("userLayerStrIdxLst[{:>2}]: {:>2} = {}", i, userStrCtr, user_layer_idx);

DEBUG Level (Detailed):
Line 636: spdlog::debug("drillmethod = {}", to_string(padFile.drillmethod));
Line 688: spdlog::debug("drill_rows    = {}", padFile.drill_rows);

WARN Level (Unexpected but recoverable):
Line 767: spdlog::warn("counterangle = {}", padFile.counterangle / 10000u);

CRITICAL Level (Significant findings):
Line 696: spdlog::critical("numUserDesignLayers = {}", numUserDesignLayers);
```

Sources: [lib/src/Parser.cpp:438-696]()

### Hex Dump Formatting

The `DataStream::getStrFromData()` method provides formatted hex dumps for diagnostic output, mimicking standard hex editor layouts.

**Output Format**:
```
0x00001234: 50 4b 03 04 14 00 00 00 08 00 5e 7a 3c 4d | PK........^z<M
0x00001242: a1 b2 c3 d4 e5 f6 00 11 22 33 44 55 66 77 | ........"3DUfw
```

Implementation: [lib/src/DataStream.cpp:222-273]()

Sources: [lib/src/DataStream.cpp:222-273]()

---

## Best Practices for Extension Development

### 1. Incremental Reverse Engineering

When adding support for unknown data structures:

1. Use `printUnknownData()` to log byte sequences
2. Create test cases with minimal variations
3. Replace `printUnknownData()` with `assumeData()` once patterns are confirmed
4. Document assumptions with descriptive comments

**Example Progression**:
```
Initial: mDs.printUnknownData(8, "unknown - 1");
After analysis: mDs.assumeZero(8, "Padding after layer count");
```

### 2. Validation Strategy

Implement defensive parsing with multiple validation layers:

- **Structural**: Use `assumeData()` for magic numbers and fixed sequences
- **Semantic**: Validate cross-field constraints (e.g., string length matches stored value)
- **Boundary**: Check EOF conditions and size limits
- **Temporal**: Validate timestamp sequences (see sanity check at line 835-844)

Sources: [lib/src/Parser.cpp:374-450](), [lib/src/Parser.cpp:835-844]()

### 3. Version Compatibility

When supporting multiple file format versions:

1. Detect version through header inspection or file metadata
2. Use conditional logic with clear version markers
3. Maintain separate test cases for each version
4. Document version-specific behaviors in code comments

Example from XmlGenerator: [lib/src/XmlGenerator.cpp:395-441]()

### 4. Testing Integration

For any extension:

1. Add corresponding test cases to `test/src/` directory
2. Include both positive (valid) and negative (invalid) test cases
3. Use Catch2 framework for automated testing
4. Ensure CI/CD pipeline executes new tests

See [Testing and Quality Assurance](#7) for complete testing guidelines.

---

## Performance Considerations

### Memory Management

**Stream Processing**: The `DataStream` class reads sequentially without buffering entire files, enabling processing of large binary files with constant memory overhead.

**String Handling**: Strings are read incrementally with length limits to prevent unbounded memory allocation on malformed files.

```
Safety Check from DataStream.cpp:
Line 63-67: if(str.length() == max_chars)
            throw std::runtime_error("Loop cancelled because the string is unexpectedly large...");
```

Sources: [lib/src/DataStream.cpp:63-67]()

### ZIP Archive Extraction

The parser uses memory buffering for ZIP extraction. For very large embedded archives, this may require significant memory:

```
Line 184-185: const size_t zipBufferLen = (aComprZipSize == 0u) ? 
                  (mInputFileSize - mDs.getCurrentOffset()) : aComprZipSize;
Line 185:     std::unique_ptr<char[]> zipBuffer = std::make_unique<char[]>(zipBufferLen);
```

**Optimization Opportunity**: Implement streaming ZIP extraction for large archives.

Sources: [lib/src/Parser.cpp:184-187]()

---

## Integration with Python Automation

The Python scripts in the repository (`pad_to_pxml.py`, `find_parameter_set.py`) demonstrate integration patterns for automated workflows. See [Python Automation Tools](#2.3) for complete documentation.

**Subprocess Integration Pattern**:
```python
# Execute CLI with specific parameters
subprocess.run([cli_path, input_file, "--export-xml", output_file], 
               check=True, capture_output=True)
```

This enables batch processing, parameter discovery, and integration with external toolchains.

Sources: Referenced in Python scripts outside of provided files, see [Python Automation Tools](#2.3)

---

