<!-- source: DeepWiki mcp.deepwiki.com · repo Agamnentzar/ag-psd · page 12 Testing and Development · fetched 2026-11-16 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/test/common.ts](src/test/common.ts)
- [src/test/psdReader.spec.ts](src/test/psdReader.spec.ts)
- [src/test/psdWriter.spec.ts](src/test/psdWriter.spec.ts)
- [test/read-write/effects/expected.psd](test/read-write/effects/expected.psd)
- [test/read-write/float-color/expected.psd](test/read-write/float-color/expected.psd)
- [test/read-write/gradient-mode/expected.psd](test/read-write/gradient-mode/expected.psd)
- [test/read-write/strokes/expected.psd](test/read-write/strokes/expected.psd)
- [test/write/effects/expected.psd](test/write/effects/expected.psd)

</details>



The ag-psd library uses a comprehensive file-based testing infrastructure to validate PSD reading, writing, and round-trip fidelity. Tests verify structural accuracy through JSON comparison and visual fidelity through pixel-level canvas comparison.

The test suite validates compatibility across Photoshop versions CS6 through 24.1 and ensures that files can be read, modified, and written back without data loss.

## Test Organization

### Directory Structure

```mermaid
graph TB
    subgraph "Test Code"
        TestDir["src/test/"]
        PsdReaderSpec["psdReader.spec.ts<br/>Reading validation"]
        PsdWriterSpec["psdWriter.spec.ts<br/>Writing validation"]
        CommonUtils["common.ts<br/>Test utilities"]
    end
    
    subgraph "Test Data: test/"
        ReadTests["read/<br/>Feature-specific tests"]
        ReadWriteTests["read-write/<br/>Round-trip tests"]
        WriteTests["write/<br/>Generation tests"]
        AbrTests["abr-read/<br/>Brush file tests"]
    end
    
    subgraph "Test Case Structure"
        SrcFile["src.psd / src.psb<br/>Input file"]
        DataJson["data.json<br/>Expected structure"]
        ExpectedPng["*.png<br/>Expected images"]
        ExpectedPsd["expected.psd<br/>Expected binary"]
    end
    
    subgraph "Test Outputs: results/"
        ResultsRead["read/<br/>Generated data.json & PNG"]
        ResultsWrite["read-write/<br/>Generated PSD"]
        ResultsFailures["failures/<br/>Failed image diffs"]
    end
    
    TestDir --> PsdReaderSpec
    TestDir --> PsdWriterSpec
    TestDir --> CommonUtils
    
    ReadTests --> SrcFile
    ReadTests --> DataJson
    ReadTests --> ExpectedPng
    
    ReadWriteTests --> SrcFile
    ReadWriteTests --> ExpectedPsd
    
    PsdReaderSpec --> ReadTests
    PsdReaderSpec --> ReadWriteTests
    PsdWriterSpec --> WriteTests
    
    PsdReaderSpec --> ResultsRead
    PsdWriterSpec --> ResultsWrite
    PsdReaderSpec --> ResultsFailures
```

The test suite is organized into three main categories stored in `test/`:

| Directory | Purpose | Test Files |
|-----------|---------|------------|
| `test/read/` | Feature validation for PSD reading | `psdReader.spec.ts` |
| `test/read-write/` | Round-trip fidelity testing | `psdReader.spec.ts` |
| `test/write/` | PSD generation from scratch | `psdWriter.spec.ts` |
| `test/abr-read/` | Adobe Brush file parsing | Not shown |

Sources: [src/test/psdReader.spec.ts:10-13](), [src/test/psdWriter.spec.ts:10-12](), [src/test/common.ts:1-10]()

### Test Framework

The library uses Mocha as the test runner with Chai for assertions. The `node-canvas` library provides platform-independent canvas implementation for Node.js environments.

```mermaid
graph LR
    subgraph "Test Execution"
        Mocha["Mocha Test Runner"]
        ChaiAssert["Chai expect()"]
        SourceMaps["source-map-support"]
    end
    
    subgraph "Test Utilities: common.ts"
        ReadPsdFromFile["readPsdFromFile()"]
        CompareCanvases["compareCanvases()"]
        CompareBuffers["compareBuffers()"]
        ImportPSD["importPSD()"]
        LoadImages["loadImagesFromDirectory()"]
    end
    
    subgraph "Canvas Support"
        NodeCanvas["node-canvas library"]
        InitCanvas["initializeCanvas"]
        CreateCanvas["createCanvas()"]
    end
    
    Mocha --> ChaiAssert
    Mocha --> SourceMaps
    
    ChaiAssert --> ReadPsdFromFile
    ChaiAssert --> CompareCanvases
    ChaiAssert --> CompareBuffers
    
    ReadPsdFromFile --> NodeCanvas
    CompareCanvases --> CreateCanvas
    InitCanvas --> NodeCanvas
```

Sources: [src/test/common.ts:1-16](), [src/test/psdReader.spec.ts:1-8]()

## Reading Tests

### Test Case Structure

Each test case in `test/read/` follows a standard structure:

```
test/read/feature-name/
  ├── src.psd          # Input PSD file
  ├── data.json        # Expected Psd object structure
  ├── canvas.png       # Expected composite image
  ├── layer-0.png      # Expected layer 0 image
  ├── layer-1.png      # Expected layer 1 image
  └── layer-0-mask.png # Expected layer 0 mask (if present)
```

### Test Execution Flow

Test Execution Flow for Reading Tests

```mermaid
graph TB
    subgraph "Discovery: psdReader.spec.ts"
        ScanDirs["fs.readdirSync(readFilesPath)"]
        FilterTests["filter(f => !/pattern|cmyk/.test(f))"]
        IterateTests["forEach(f => it('reads PSD file'))"]
    end
    
    subgraph "Load Test Data"
        ReadPSD["readPsdFromFile(src.psd)"]
        LoadExpected["importPSD(basePath)<br/>Parse data.json"]
        LoadImages["loadImagesFromDirectory()<br/>Load *.png files"]
    end
    
    subgraph "Extract Actual Data"
        PushCanvases["pushLayerCanvases(psd.children)"]
        SaveCanvasArray["compare[] = [{canvas, name}]"]
        SaveFiles["compareFiles[] = [{data, name}]"]
    end
    
    subgraph "Validation"
        CompareJSON["expect(psd).eql(expected)"]
        CompareImages["compareCanvases(expected, actual)"]
        CompareFileData["compareTwoFiles(expected, actual)"]
    end
    
    subgraph "Results Output"
        WriteJSON["fs.writeFileSync(results/data.json)"]
        WritePNG["saveCanvas(results/layer-N.png)"]
        WriteFailures["saveCanvas(results/failures/)"]
    end
    
    ScanDirs --> FilterTests
    FilterTests --> IterateTests
    IterateTests --> ReadPSD
    
    ReadPSD --> LoadExpected
    ReadPSD --> LoadImages
    ReadPSD --> PushCanvases
    
    PushCanvases --> SaveCanvasArray
    PushCanvases --> SaveFiles
    
    SaveCanvasArray --> CompareJSON
    SaveCanvasArray --> CompareImages
    SaveFiles --> CompareFileData
    
    CompareJSON --> WriteJSON
    CompareImages --> WritePNG
    CompareImages --> WriteFailures
```

Sources: [src/test/psdReader.spec.ts:83-231](), [src/test/common.ts:57-74]()

### Validation Methods

Test Validation Methods

```mermaid
graph LR
    subgraph "Structural Validation"
        ClearCanvas["psd.canvas = undefined"]
        ClearImageData["delete psd.imageData"]
        ClearMetadata["delete psd.imageResources.xmpMetadata"]
        ChaiExpect["expect(psd).eql(expected)"]
    end
    
    subgraph "Visual Validation: compareCanvases()"
        SizeCheck["width/height match"]
        GetImageData["getImageData(0,0,w,h)"]
        PixelLoop["for(i=0; i<length; i++)"]
        ComparePixel["expectedData[i] !== actualData[i]"]
        SaveFailure["fs.writeFileSync(failures/)"]
    end
    
    subgraph "Binary Validation: compareBuffers()"
        LengthCheck["actual.length === expected.length"]
        ByteLoop["for(i=start; i<length; i++)"]
        CompareByte["expected[i] !== actual[i+offset]"]
        ThrowError["throw Error(Buffers differ)"]
    end
    
    ClearCanvas --> ClearImageData
    ClearImageData --> ClearMetadata
    ClearMetadata --> ChaiExpect
    
    SizeCheck --> GetImageData
    GetImageData --> PixelLoop
    PixelLoop --> ComparePixel
    ComparePixel --> SaveFailure
    
    LengthCheck --> ByteLoop
    ByteLoop --> CompareByte
    CompareByte --> ThrowError
```

Sources: [src/test/psdReader.spec.ts:98-227](), [src/test/common.ts:136-188]()

### Read Test Options

The test suite validates various reading options:

| Option | Purpose | Test File |
|--------|---------|-----------|
| `skipCompositeImageData` | Skip reading composite image | `layers/src.psd` |
| `skipLayerImageData` | Skip reading layer images | `layers/src.psd` |
| `throwForMissingFeatures` | Throw on unimplemented features | All tests |
| `logMissingFeatures` | Log unimplemented features | All tests |
| `useImageData` | Use ImageData instead of Canvas | Round-trip tests |

Sources: [src/test/psdReader.spec.ts:14-19](), [src/test/psdReader.spec.ts:28-36]()

## Round-Trip Tests

Round-trip tests validate that a PSD file can be read and written back with perfect binary fidelity. These tests are critical for ensuring no data loss during file manipulation.

### Round-Trip Test Structure

```
test/read-write/feature-name/
  ├── src.psd          # Input PSD file
  └── expected.psd     # Expected binary output after write
```

### Round-Trip Flow

Round-Trip Validation Flow

```mermaid
graph TB
    subgraph "Test Discovery"
        ScanRW["fs.readdirSync(readWriteFilesPath)"]
        IterateRW["forEach(f => it('reads-writes PSD'))"]
    end
    
    subgraph "Read Phase"
        ReadSource["readPsdFromFile(src.psd)"]
        ParseOptions["useImageData: true<br/>useRawThumbnail: true"]
    end
    
    subgraph "Write Phase"
        WriteBuffer["writePsdBuffer(psd, opts)"]
        WriteOpts["logMissingFeatures: true<br/>psb: ext === 'psb'"]
        SaveToResults["fs.writeFileSync(results/expected.psd)"]
    end
    
    subgraph "Binary Comparison: compareBuffers()"
        LoadExpected["fs.readFileSync(expected.psd)"]
        ByteCompare["for(i=0; i<length; i++)<br/>expected[i] !== actual[i]"]
        ThrowOnDiff["throw Error(offset 0xNN)"]
    end
    
    ScanRW --> IterateRW
    IterateRW --> ReadSource
    ReadSource --> ParseOptions
    ParseOptions --> WriteBuffer
    
    WriteBuffer --> WriteOpts
    WriteOpts --> SaveToResults
    SaveToResults --> LoadExpected
    
    LoadExpected --> ByteCompare
    ByteCompare --> ThrowOnDiff
```

Sources: [src/test/psdReader.spec.ts:234-262]()

### Round-Trip Options

The round-trip tests use specific options to ensure complete data preservation:

| Option | Value | Purpose |
|--------|-------|---------|
| `useImageData` | `true` | Preserve raw pixel data format |
| `useRawThumbnail` | `true` | Preserve compressed thumbnail data |
| `throwForMissingFeatures` | `true` | Fail if unimplemented features found |
| `logMissingFeatures` | `true` | Log any missing feature handlers |
| `psb` | `ext === 'psb'` | Write PSB format for large documents |

Sources: [src/test/psdReader.spec.ts:238-249]()

## Writing Tests

### Write Test Structure

Writing tests validate PSD generation from JSON data structures and canvas images:

```
test/write/feature-name/
  ├── data.json        # Psd object structure to write
  ├── canvas.png       # Composite image data
  ├── layer-0.png      # Layer image data
  └── expected.psd     # Expected binary output
```

### Write Test Flow

Write Test Validation Flow

```mermaid
graph TB
    subgraph "Load Test Data: psdWriter.spec.ts"
        LoadJSON["JSON.parse(data.json)"]
        LoadCanvas["loadCanvasFromFile(canvas.png)"]
        LoadLayers["loadCanvasFromFile(layer-N.png)"]
        LoadMasks["loadCanvasFromFile(layer-N-mask.png)"]
    end
    
    subgraph "Construct Psd Object"
        BuildPsd["psd: Psd = {...}"]
        AttachCanvas["psd.canvas = canvas"]
        AttachChildren["psd.children[i].canvas = layer"]
        AttachMasks["psd.children[i].mask.canvas = mask"]
    end
    
    subgraph "Write Phase"
        CreateWriter["createWriter()"]
        WritePsd["writePsd(writer, psd, opts)"]
        GetBuffer["getWriterBuffer(writer)"]
    end
    
    subgraph "Validation"
        LoadExpected["fs.readFileSync(expected.psd)"]
        CompareBuffers["compareBuffers(buffer, expected)"]
        SaveResult["fs.writeFileSync(results/expected.psd)"]
    end
    
    LoadJSON --> BuildPsd
    LoadCanvas --> AttachCanvas
    LoadLayers --> AttachChildren
    LoadMasks --> AttachMasks
    
    BuildPsd --> CreateWriter
    AttachCanvas --> WritePsd
    AttachChildren --> WritePsd
    AttachMasks --> WritePsd
    
    WritePsd --> GetBuffer
    GetBuffer --> LoadExpected
    LoadExpected --> CompareBuffers
    CompareBuffers --> SaveResult
```

Sources: [src/test/psdWriter.spec.ts:30-454]()

### Layer Bounds Handling Tests

The writer tests extensively validate layer positioning and bounds calculation:

| Test Scenario | Input | Expected Behavior |
|---------------|-------|-------------------|
| Undefined bounds | No `left`/`top`/`right`/`bottom` | Align to 0,0 |
| Larger than document | Canvas > document size | Use full canvas size |
| Smaller than document | Canvas < document size | Align to top-left |
| With trim option | `trimImageData: true` | Trim transparent pixels |
| With left/top offsets | `left`, `top` specified | Position at offset |

Sources: [src/test/psdWriter.spec.ts:107-340]()

## Test Utilities

### Core Utility Functions

Core Test Utilities from common.ts

```mermaid
graph TB
    subgraph "File Loading: common.ts"
        ReadPsdFromFile["readPsdFromFile(fileName, opts)<br/>→ Psd"]
        ImportPSD["importPSD(dirName)<br/>Parse data.json → Psd"]
        LoadImages["loadImagesFromDirectory(dirName)<br/>→ ImageMap"]
    end
    
    subgraph "Canvas Operations"
        LoadCanvasFromFile["loadCanvasFromFile(path)<br/>→ Canvas"]
        SaveCanvas["saveCanvas(fileName, canvas)<br/>→ void"]
        CreateCanvas["createCanvas(width, height)<br/>from node-canvas"]
    end
    
    subgraph "Comparison Functions"
        CompareCanvases["compareCanvases(expected, actual, name)<br/>Pixel-level validation"]
        CompareBuffers["compareBuffers(actual, expected, test)<br/>Byte-level validation"]
        CompareTwoFiles["compareTwoFiles(expectedPath, actual, name)<br/>File comparison"]
    end
    
    subgraph "Buffer Utilities"
        CreateReaderFromBuffer["createReaderFromBuffer(buffer)<br/>→ PsdReader"]
        ToArrayBuffer["toArrayBuffer(buffer)<br/>Buffer → ArrayBuffer"]
        ExpectBuffersEqual["expectBuffersEqual(actual, expected, name)"]
    end
    
    ReadPsdFromFile --> CreateReaderFromBuffer
    LoadImages --> LoadCanvasFromFile
    LoadCanvasFromFile --> CreateCanvas
    
    CompareCanvases --> SaveCanvas
    CompareBuffers --> ExpectBuffersEqual
    CompareTwoFiles --> CompareBuffers
```

Sources: [src/test/common.ts:1-200]()

### Function Reference

| Function | Location | Purpose |
|----------|----------|---------|
| `readPsdFromFile(fileName, options?)` | [src/test/common.ts:80-84]() | Load PSD file and parse to `Psd` object |
| `importPSD(dirName)` | [src/test/common.ts:57-64]() | Load expected `data.json` structure |
| `loadImagesFromDirectory(dirName)` | [src/test/common.ts:66-74]() | Load all PNG files as canvases |
| `compareCanvases(expected, actual, name)` | [src/test/common.ts:136-170]() | Pixel-by-pixel canvas comparison |
| `compareBuffers(actual, expected, test, start?, offset?)` | [src/test/common.ts:172-188]() | Byte-by-byte buffer comparison |
| `saveCanvas(fileName, canvas)` | [src/test/common.ts:107-111]() | Save canvas as PNG file |
| `createReaderFromBuffer(buffer)` | [src/test/common.ts:76-78]() | Create `PsdReader` from Node Buffer |

### Comparison Logic

The comparison functions provide detailed error reporting:

**`compareCanvases()` behavior:**
- Validates canvas dimensions match
- Compares pixel data using `getImageData()`
- Saves failing images to `results/failures/` directory
- Reports exact pixel index and values on mismatch

**`compareBuffers()` behavior:**
- Validates buffer lengths match
- Compares byte-by-byte with optional offset
- Reports hex offset and values on mismatch
- Supports partial buffer comparison with `start` parameter

Sources: [src/test/common.ts:136-188]()

## Running Tests

### Test Execution

Standard Mocha test commands:

```bash
# Run all tests
npm test

# Run specific test file
npm test -- src/test/psdReader.spec.ts

# Run tests matching pattern
npm test -- --grep "reads PSD file"

# Run tests with debug output
npm test -- --grep "specific-feature"
```

### Test Configuration

Key test options configured in `psdReader.spec.ts`:

| Option | Value | Purpose |
|--------|-------|---------|
| `throwForMissingFeatures` | `true` | Fail on unimplemented handlers |
| `logMissingFeatures` | `true` | Log missing feature warnings |
| `strict` | `false` | Allow minor deviations |
| `debug` | `true` | Enable debug logging |

Sources: [src/test/psdReader.spec.ts:14-19]()

### Debugging Failed Tests

When tests fail, the framework generates diagnostic outputs:

**Results Directory Structure:**
```
results/
  ├── read/
  │   └── feature-name/
  │       ├── data.json         # Actual parsed structure
  │       ├── canvas.png         # Actual composite image
  │       └── layer-*.png        # Actual layer images
  ├── read-write/
  │   └── feature-name/
  │       └── expected.psd       # Actual written binary
  └── failures/
      └── feature-name-*.png     # Failed canvas comparisons
```

**Failure Analysis:**
1. Check `results/failures/` for visual diffs
2. Compare `results/*/data.json` with expected structure
3. Use binary diff tools on `results/*/expected.psd` vs `test/*/expected.psd`
4. Enable `logMissingFeatures` to identify unsupported handlers

Sources: [src/test/psdReader.spec.ts:209-222]()

## Development Workflow

### File Organization

```mermaid
graph TB
    subgraph "Source Structure"
        SrcTest["src/test/"]
        PsdReaderSpec["psdReader.spec.ts"]
        CommonUtils["common.ts"]
    end
    
    subgraph "Test Data"
        TestDir["test/"]
        ReadDir["read/"]
        ReadWriteDir["read-write/"]
        ABRDir["abr-read/"]
    end
    
    subgraph "Output Structure"  
        ResultsDir["results/"]
        ReadResults["read/"]
        ReadWriteResults["read-write/"]
        Failures["failures/"]
    end
    
    subgraph "Excluded Files"
        NodeModules["node_modules/"]
        DistDir["dist/"]
        Coverage["coverage/"]
        VSCode[".vscode/"]
    end
    
    SrcTest --> PsdReaderSpec
    SrcTest --> CommonUtils
    
    TestDir --> ReadDir
    TestDir --> ReadWriteDir
    TestDir --> ABRDir
    
    ResultsDir --> ReadResults
    ResultsDir --> ReadWriteResults
    ResultsDir --> Failures
```

Sources: [.gitignore:1-17](), [.npmignore:1-18]()

### Test File Patterns

The test suite follows consistent naming patterns:

| Directory | Purpose | File Format | Content |
|-----------|---------|-------------|---------|
| `test/read/*/` | Reading validation | `src.psd`, `src.psb`, `data.json`, `*.png` | Input files and expected outputs |
| `test/read-write/*/` | Round-trip validation | `src.psd`, `expected.psd` | Input and expected binary output |
| `results/read/*/` | Test outputs | `data.json`, `*.png` | Generated test results |
| `results/failures/` | Failed comparisons | `*.png` | Images that failed validation |

### Debugging and Development Features

The test suite includes extensive debugging capabilities:

```mermaid
graph LR
    subgraph "Debug Options"
        ThrowMissing["throwForMissingFeatures"]
        LogMissing["logMissingFeatures"]
        LogDev["logDevFeatures"]
        StrictMode["strict: false"]
        DebugMode["debug: true"]
    end
    
    subgraph "Skip Options"
        SkipComposite["skipCompositeImageData"]
        SkipLayers["skipLayerImageData"]
        SkipThumbnail["skipThumbnail"]
        UseImageData["useImageData"]
        UseRawThumb["useRawThumbnail"]
    end
    
    subgraph "Output Control"
        InvalidateText["invalidateTextLayers"]
        TrimImageData["trimImageData"]
        GenerateThumb["generateThumbnail"]
        NoBackground["noBackground"]
    end
    
    ThrowMissing --> SkipComposite
    LogMissing --> SkipLayers
    LogDev --> SkipThumbnail
    
    UseImageData --> InvalidateText
    UseRawThumb --> TrimImageData
    InvalidateText --> GenerateThumb
```

Sources: [src/test/psdReader.spec.ts:14-19](), [src/test/psdReader.spec.ts:234-245]()

## Contributing Guidelines

### Running Tests

Standard test execution follows Mocha patterns:

```bash
# Run all tests
npm test

# Run specific test file
npm test -- --grep "reads PSD file"

# Run with debug output
npm test -- --grep "specific-test-name"
```

### Adding New Test Cases

To add new PSD test cases:

1. Create directory in `test/read/` or `test/read-write/`
2. Add `src.psd` or `src.psb` file
3. For read tests: Add `data.json` with expected structure and `*.png` reference images
4. For round-trip tests: Add `expected.psd` with expected binary output
5. Run tests to generate `results/` directory with actual outputs

### Special Test Considerations

| Test Type | Exclusions | Reason |
|-----------|------------|---------|
| Pattern Tests | `/pattern/` filter | Requires ZIP compression |
| CMYK Tests | `/cmyk/` filter | Cannot convert CMYK to RGB |
| Smart Object Tests | Special handling | Complex embedded data |
| Text Layer Tests | Font validation | System font dependencies |

Sources: [src/test/psdReader.spec.ts:81-83](), [src/test/psdReader.spec.ts:233]()

---

