<!-- source: DeepWiki mcp.deepwiki.com · repo Agamnentzar/ag-psd · page 10 Additional File Formats · fetched 2026-11-16 -->

# Additional File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/abr.ts](src/abr.ts)
- [src/test/psdWriter.spec.ts](src/test/psdWriter.spec.ts)
- [test/abr-read/sample-and-pattern/data.json](test/abr-read/sample-and-pattern/data.json)
- [test/abr-read/special/data.json](test/abr-read/special/data.json)
- [test/abr-read/special/pattern-c02fddff-f05a-1172-9a0f-f7bad69dd4b0.png](test/abr-read/special/pattern-c02fddff-f05a-1172-9a0f-f7bad69dd4b0.png)

</details>



This document covers support for file formats beyond the core PSD format in the ag-psd library. Currently, the library supports Adobe Photoshop Brush (.abr) files, which contain definitions for custom brushes, brush dynamics, and related texture patterns.

For information about the core PSD file processing, see [Core Concepts](#3). For details about descriptor parsing used by these formats, see [Descriptor System](#7).

## ABR File Format Support

The ag-psd library provides comprehensive support for reading Adobe Photoshop Brush (.abr) files through the `readAbr` function. ABR files contain brush definitions, sample data, patterns, and hierarchical information used by Photoshop's brush engine.

### Supported ABR Versions

The library supports ABR file versions 6, 7, 9, and 10 with minor versions 1 and 2. Earlier versions (1 and 2) are not supported due to format differences.

```mermaid
graph TD
    ABRFile["ABR Binary File"] --> VersionCheck["Version Check<br/>(6, 7, 9, 10)"]
    VersionCheck --> MinorVersion["Minor Version<br/>(1, 2)"]
    MinorVersion --> SectionParser["Section Parser"]
    
    SectionParser --> SampSection["'samp' Section<br/>Sample Data"]
    SectionParser --> DescSection["'desc' Section<br/>Brush Descriptors"]
    SectionParser --> PattSection["'patt' Section<br/>Pattern Data"]
    SectionParser --> PhrySection["'phry' Section<br/>Hierarchy Info"]
    
    SampSection --> SampleArray["SampleInfo[]"]
    DescSection --> BrushArray["Brush[]"]
    PattSection --> PatternArray["PatternInfo[]"]
    PhrySection --> HierarchyData["Hierarchy Data"]
    
    SampleArray --> AbrObject["Abr Object"]
    BrushArray --> AbrObject
    PatternArray --> AbrObject
```

**Sources:** [src/abr.ts:325-574]()

## Data Structures

### Core ABR Interface

The `Abr` interface represents the complete contents of an ABR file, containing three main collections of data:

| Property | Type | Description |
|----------|------|-------------|
| `brushes` | `Brush[]` | Array of brush definitions with all parameters |
| `samples` | `SampleInfo[]` | Binary sample data for brush tips |
| `patterns` | `PatternInfo[]` | Texture patterns used by brushes |

**Sources:** [src/abr.ts:8-12]()

### Brush Definition Structure

The `Brush` interface defines a complete brush with all its properties and dynamics:

```mermaid
graph TB
    Brush["Brush Interface"] --> BasicProps["Basic Properties<br/>name, shape, spacing"]
    Brush --> ShapeDynamics["shapeDynamics<br/>BrushDynamics"]
    Brush --> Scatter["scatter<br/>Scatter Settings"]
    Brush --> Texture["texture<br/>Texture Settings"]
    Brush --> DualBrush["dualBrush<br/>Dual Brush Settings"]
    Brush --> ColorDynamics["colorDynamics<br/>Color Variation"]
    Brush --> Transfer["transfer<br/>Transfer Settings"]
    Brush --> BrushPose["brushPose<br/>Pose Override"]
    Brush --> ToolOptions["toolOptions<br/>Tool-specific Settings"]
    
    ShapeDynamics --> SizeDyn["sizeDynamics"]
    ShapeDynamics --> AngleDyn["angleDynamics"]
    ShapeDynamics --> RoundDyn["roundnessDynamics"]
    
    ToolOptions --> BrushType["type: brush | mixer brush | smudge brush"]
    ToolOptions --> FlowDyn["flowDynamics"]
    ToolOptions --> OpacityDyn["opacityDynamics"]
```

**Sources:** [src/abr.ts:42-149]()

### Brush Dynamics System

The `BrushDynamics` interface controls how brush properties vary during painting:

| Property | Type | Description |
|----------|------|-------------|
| `control` | `string` | Input source: 'pen pressure', 'pen tilt', 'fade', etc. |
| `steps` | `number` | Number of steps for fade control |
| `jitter` | `number` | Randomization amount (0-1) |
| `minimum` | `number` | Minimum value threshold (0-1) |

**Sources:** [src/abr.ts:20-25]()

## Reading Process

### Section-Based Parsing

ABR files use a section-based format with 8BIM signatures. The `readAbr` function processes each section according to its type:

```mermaid
graph LR
    BinaryData["Binary ABR Data"] --> CreateReader["createReader()"]
    CreateReader --> ReadVersion["readInt16()<br/>Version Check"]
    ReadVersion --> ReadMinor["readInt16()<br/>Minor Version"]
    ReadMinor --> SectionLoop["Section Processing Loop"]
    
    SectionLoop --> CheckSig["checkSignature()<br/>'8BIM'"]
    CheckSig --> ReadType["readSignature()<br/>Section Type"]
    ReadType --> ReadSize["readUint32()<br/>Section Size"]
    ReadSize --> ProcessSection["Process Section"]
    
    ProcessSection --> SampProcessor["'samp' Processor<br/>parseSampleData()"]
    ProcessSection --> DescProcessor["'desc' Processor<br/>parseDescriptor()"]
    ProcessSection --> PattProcessor["'patt' Processor<br/>readPattern()"]
    ProcessSection --> PhryProcessor["'phry' Processor<br/>parseHierarchy()"]
```

**Sources:** [src/abr.ts:325-574]()

### Sample Data Processing

Sample sections contain binary brush tip data with RLE compression support:

```mermaid
graph TD
    SampSection["'samp' Section"] --> BrushLoop["Brush Sample Loop"]
    BrushLoop --> ReadLength["readUint32()<br/>Brush Length"]
    ReadLength --> ReadID["readPascalString()<br/>Sample ID"]
    ReadID --> SkipBytes["skipBytes()<br/>Version-specific Skip"]
    SkipBytes --> ReadBounds["Read Bounds<br/>x, y, w, h"]
    ReadBounds --> ReadDepth["readInt16()<br/>Bit Depth"]
    ReadDepth --> ReadCompression["readUint8()<br/>Compression Type"]
    ReadCompression --> ProcessAlpha["Process Alpha Data"]
    
    ProcessAlpha --> RawData["compression = 0<br/>readBytes()"]
    ProcessAlpha --> RLEData["compression = 1<br/>readDataRLE()"]
    
    RawData --> AlphaArray["Uint8Array Alpha"]
    RLEData --> AlphaArray
    AlphaArray --> SampleInfo["SampleInfo Object"]
```

**Sources:** [src/abr.ts:345-392]()

### Descriptor Processing Integration

The 'desc' section uses the library's descriptor system to parse complex brush parameters:

```mermaid
graph LR
    DescSection["'desc' Section"] --> ReadVersionDesc["readVersionAndDescriptor()"]
    ReadVersionDesc --> DescDescriptor["DescDescriptor Object"]
    DescDescriptor --> BrushArray["desc.Brsh[]"]
    
    BrushArray --> ParseBasic["Parse Basic Properties<br/>parseBrushShape()"]
    BrushArray --> ParseDynamics["Parse Dynamics<br/>parseDynamics()"]
    BrushArray --> ParseTexture["Parse Texture Settings"]
    BrushArray --> ParseToolOpts["Parse Tool Options"]
    
    ParseDynamics --> SizeDyn["sizeDynamics"]
    ParseDynamics --> AngleDyn["angleDynamics"]
    ParseDynamics --> RoundDyn["roundnessDynamics"]
    ParseDynamics --> ScatterDyn["scatterDynamics"]
    
    ParseToolOpts --> BrushTool["Brush Tool"]
    ParseToolOpts --> MixerTool["Mixer Brush Tool"]
    ParseToolOpts --> SmudgeTool["Smudge Tool"]
```

**Sources:** [src/abr.ts:394-540]()

## Integration with PSD System

### Shared Components

ABR processing leverages several components from the main PSD system:

| Component | Usage | Source |
|-----------|-------|---------|
| `createReader` | Binary data reading | [src/abr.ts:1-6]() |
| `readVersionAndDescriptor` | Descriptor parsing | [src/abr.ts:1-6]() |
| `readPattern` | Pattern data parsing | [src/abr.ts:1-6]() |
| `BlendMode` | Blend mode definitions | [src/abr.ts:1-6]() |
| `PatternInfo` | Pattern structure | [src/abr.ts:1-6]() |

### Utility Functions

The ABR module includes specialized parsing functions that convert descriptor data to brush-specific formats:

```mermaid
graph TB
    UtilityFuncs["Utility Functions"] --> ParseDynamics["parseDynamics()<br/>DynamicsDescriptor → BrushDynamics"]
    UtilityFuncs --> ParseBrushShape["parseBrushShape()<br/>BrushShapeDescriptor → BrushShape"]
    UtilityFuncs --> ParseUnits["parseUnitsToNumber()<br/>DescriptorUnitsValue → number"]
    UtilityFuncs --> ParsePercent["parsePercent()<br/>DescriptorUnitsValue → 0-1"]
    UtilityFuncs --> ParseAngle["parseAngle()<br/>DescriptorUnitsValue → degrees"]
    
    ParseDynamics --> BrushDynamics["BrushDynamics Interface"]
    ParseBrushShape --> BrushShape["BrushShape Interface"]
    ParseUnits --> NumberValue["Numeric Values"]
    ParsePercent --> PercentValue["Percentage Values (0-1)"]
    ParseAngle --> AngleValue["Angle Values (degrees)"]
```

**Sources:** [src/abr.ts:298-323]()

### Error Handling

The ABR reader includes comprehensive error handling for unsupported versions and invalid data:

- **Version validation**: Rejects unsupported ABR versions with descriptive errors
- **Compression validation**: Handles both raw and RLE compressed sample data
- **Bounds validation**: Ensures sample dimensions are valid
- **Section alignment**: Maintains 4-byte alignment for section boundaries

**Sources:** [src/abr.ts:333-387]()

---

