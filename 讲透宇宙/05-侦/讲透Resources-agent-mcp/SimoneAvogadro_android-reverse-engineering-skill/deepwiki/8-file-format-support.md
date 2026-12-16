<!-- source: DeepWiki mcp.deepwiki.com · repo SimoneAvogadro/android-reverse-engineering-skill · page 8 File Format Support · fetched 2026-11-16 -->

# File Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh](plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh)

</details>



This document describes the input file formats supported by the android-reverse-engineering-skill decompilation system, how formats are detected and validated, and how different formats route to different processing pipelines. The system supports five primary input formats: APK, XAPK, JAR, AAR, and DEX files, each with distinct characteristics and processing requirements.

For detailed information about the processing logic for specific formats, see:
- APK file processing: [APK Files](#8.1)
- XAPK bundle handling: [XAPK Bundles](#8.2)
- Java and Android library archives: [JAR and AAR Files](#8.3)

For the decompilation script implementation that handles format routing, see [decompile.sh: Decompilation Engine](#5.3).

---

## Supported File Formats

The decompilation system accepts five file format categories as input, validated by file extension during the argument parsing phase. All format handling logic is centralized in `decompile.sh`.

| Format | Extension | Type | Description | Primary Use Case |
|--------|-----------|------|-------------|------------------|
| APK | `.apk` | Android Package | Standard Android application package containing DEX bytecode, resources, manifest, and assets | Decompiling installed apps or downloaded APK files |
| XAPK | `.xapk` | Bundle Archive | ZIP archive containing multiple APKs (base + splits), OBB files, and manifest.json | Decompiling app bundles from third-party stores |
| JAR | `.jar` | Java Archive | Standard Java archive containing compiled .class files | Decompiling Java libraries or server-side components |
| AAR | `.aar` | Android Library | Android library archive containing compiled classes and Android resources | Analyzing Android SDK libraries and dependencies |
| DEX | `.dex` | Dalvik Bytecode | Raw Dalvik Executable bytecode without packaging | Direct bytecode analysis (less common) |

**Format Detection**: The system performs case-insensitive extension matching at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:71-79]() during input validation. Unsupported extensions result in immediate rejection with an error message.

**Sources**: [README.md:1-154](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:1-376]()

---

## Format Classification and Processing Requirements

The supported formats fall into two architectural categories based on their internal structure, which determines their processing requirements and engine compatibility.

### Format Classification Diagram

```mermaid
graph TB
    subgraph InputFormats["Input File Formats"]
        APK["APK<br/>.apk extension"]
        XAPK["XAPK<br/>.xapk extension"]
        JAR["JAR<br/>.jar extension"]
        AAR["AAR<br/>.aar extension"]
        DEX["DEX<br/>.dex extension"]
    end
    
    subgraph Categories["Format Categories"]
        AndroidFmt["Android Formats<br/>Contains DEX bytecode"]
        JavaFmt["Java Formats<br/>Contains .class bytecode"]
    end
    
    subgraph Characteristics["Internal Structure"]
        DEXContent["DEX bytecode<br/>classes.dex"]
        ClassContent[".class files<br/>Java bytecode"]
        Resources["Android resources<br/>XML, drawables, assets"]
        Manifest["AndroidManifest.xml"]
    end
    
    APK --> AndroidFmt
    AAR --> AndroidFmt
    DEX --> AndroidFmt
    JAR --> JavaFmt
    XAPK -->|"extracts to"| APK
    
    AndroidFmt --> DEXContent
    AndroidFmt --> Resources
    AndroidFmt --> Manifest
    JavaFmt --> ClassContent
    
    style AndroidFmt fill:#f9f9f9
    style JavaFmt fill:#f9f9f9
```

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:71-79]()

### Android Formats (DEX-based)

**Formats**: APK, AAR, DEX (and extracted XAPK components)

**Characteristics**:
- Contain Dalvik bytecode (`.dex` files)
- May include Android-specific resources (XML layouts, drawables, strings)
- Include `AndroidManifest.xml` defining app structure
- Optimized for Android Runtime (ART) execution

**Processing Requirements**:
- **jadx**: Native support, no conversion needed
- **fernflower**: Requires intermediate JAR conversion via dex2jar at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:204-223]()

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:204-223]()

### Java Formats (Class-based)

**Formats**: JAR

**Characteristics**:
- Contain Java bytecode (`.class` files)
- Standard Java archive structure
- No Android-specific metadata or resources

**Processing Requirements**:
- **jadx**: Native support
- **fernflower**: Native support, direct input at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:221-223]()

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:221-223]()

---

## Format Detection and Validation Flow

The decompilation script implements a strict validation pipeline before processing begins. This prevents unsupported files from entering the decompilation pipeline and provides clear error messages for invalid inputs.

### Format Validation Sequence

```mermaid
sequenceDiagram
    participant User
    participant ArgParser as "Argument Parser<br/>decompile.sh:48-58"
    participant Validator as "Input Validator<br/>decompile.sh:60-79"
    participant ExtCheck as "Extension Checker<br/>decompile.sh:71-79"
    participant Pipeline as "Decompilation Pipeline"
    
    User->>ArgParser: "decompile.sh app.apk"
    ArgParser->>ArgParser: "Parse INPUT_FILE variable"
    ArgParser->>Validator: "INPUT_FILE='app.apk'"
    
    Validator->>Validator: "Check file exists"
    alt File not found
        Validator->>User: "Error: File not found"
    end
    
    Validator->>ExtCheck: "Extract extension"
    ExtCheck->>ExtCheck: "ext = 'apk'"
    ExtCheck->>ExtCheck: "ext_lower = tr [:upper:] [:lower:]"
    ExtCheck->>ExtCheck: "case ext_lower in apk|xapk|jar|aar"
    
    alt Invalid extension
        ExtCheck->>User: "Error: Unsupported file type"
        ExtCheck->>User: "Expected .apk, .xapk, .jar, or .aar"
    end
    
    ExtCheck->>Pipeline: "ext_lower='apk', VALID"
    Pipeline->>Pipeline: "Route to processing"
```

**Validation Steps**:

1. **File Existence Check** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:66-69](): Verifies the input file path resolves to an existing file
2. **Extension Extraction** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:71-72](): Extracts extension using shell parameter expansion `${INPUT_FILE##*.}`
3. **Case Normalization** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:72](): Converts extension to lowercase for case-insensitive matching
4. **Whitelist Validation** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:73-79](): Matches against supported extensions using `case` statement
5. **Error Reporting**: Provides specific error messages identifying the rejected extension and listing valid options

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:60-79]()

---

## Format Routing and Processing Paths

Once validated, each format routes through a specific processing path determined by both the format type and the selected decompilation engine. The routing logic implements engine-specific compatibility requirements.

### Format-to-Engine Routing Matrix

```mermaid
graph LR
    subgraph Input["Input Formats"]
        APK["APK/AAR/DEX"]
        JAR["JAR"]
        XAPK["XAPK"]
    end
    
    subgraph Routes["Processing Routes"]
        DirectJADX["Direct jadx<br/>decompile.sh:164-188"]
        DirectFern["Direct Fernflower<br/>decompile.sh:221-223"]
        Dex2JarRoute["dex2jar conversion<br/>decompile.sh:204-220"]
        XAPKExtract["XAPK extraction<br/>decompile.sh:96-130"]
    end
    
    subgraph Engines["Decompilation Engines"]
        JADX["jadx<br/>run_jadx()"]
        Fernflower["Fernflower<br/>run_fernflower()"]
    end
    
    APK -->|"jadx engine"| DirectJADX
    APK -->|"fernflower engine"| Dex2JarRoute
    JAR -->|"jadx engine"| DirectJADX
    JAR -->|"fernflower engine"| DirectFern
    XAPK --> XAPKExtract
    XAPKExtract -->|"per APK"| APK
    
    DirectJADX --> JADX
    DirectFern --> Fernflower
    Dex2JarRoute -->|"produces JAR"| Fernflower
    
    style Dex2JarRoute fill:#f9f9f9
    style XAPKExtract fill:#f9f9f9
```

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:164-223]()

### Engine Compatibility Requirements

The system enforces different processing paths based on decompilation engine capabilities:

| Engine | APK/AAR Native Support | JAR Native Support | Requires Conversion |
|--------|----------------------|-------------------|---------------------|
| jadx | ✓ Yes | ✓ Yes | None |
| fernflower | ✗ No | ✓ Yes | APK/AAR → dex2jar → JAR |

**jadx Path** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:164-188]():
- Accepts all format types directly
- No intermediate conversion required
- Handles both DEX bytecode and class files natively
- Decodes Android resources automatically

**fernflower Path** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:190-255]():
- Requires JAR input format
- Android formats trigger dex2jar conversion at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:204-220]()
- Conversion produces intermediate `${BASENAME}-dex2jar.jar` file
- Intermediate JAR cleaned up after decompilation at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:252-254]()

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:164-255]()

---

## Decompilation Mode Processing

The system supports three decompilation modes that affect how formats are processed and where outputs are stored. Mode selection via `--engine` flag determines the processing strategy.

### Decompilation Mode Pipeline

```mermaid
stateDiagram-v2
    [*] --> ModeSelection: "INPUT_FILE validated"
    
    state ModeSelection {
        [*] --> CheckEngine: "--engine flag"
        CheckEngine --> SingleJADX: "engine=jadx"
        CheckEngine --> SingleFern: "engine=fernflower"
        CheckEngine --> BothEngines: "engine=both"
    }
    
    state SingleJADX {
        [*] --> FormatCheck1
        FormatCheck1 --> RunJADX: "All formats"
        RunJADX --> Output1: "output/sources/"
    }
    
    state SingleFern {
        [*] --> FormatCheck2
        FormatCheck2 --> DexConvert: "APK/AAR"
        FormatCheck2 --> RunFern: "JAR"
        DexConvert --> RunFern: "JAR produced"
        RunFern --> Output2: "output/sources/"
    }
    
    state BothEngines {
        [*] --> RunBoth
        RunBoth --> JADXPass: "Pass 1"
        RunBoth --> FernPass: "Pass 2"
        JADXPass --> JADXOut: "output/jadx/"
        FernPass --> FernOut: "output/fernflower/"
    }
    
    SingleJADX --> Complete
    SingleFern --> Complete
    BothEngines --> Complete
    Complete --> [*]
```

**Single Engine Mode** (default: jadx):
- Output location: `<output-dir>/sources/` at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:182]()
- Single processing pass
- Resources decoded (jadx only) to `<output-dir>/resources/`
- Deobfuscation mappings (if `--deobf`) written to `deobf-mapping.txt`

**Comparison Mode** (`--engine both`):
- Separate output directories: `<output-dir>/jadx/` and `<output-dir>/fernflower/` at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:296-299]()
- Both engines run sequentially at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:294-324]()
- File count comparison printed to stdout at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:305-323]()
- Enables side-by-side quality evaluation

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:285-324]()

---

## Format-Specific Processing Details

Each format type requires specialized handling during the decompilation pipeline. The system implements format-specific logic to handle structural differences and extract all relevant artifacts.

### Format Processing Characteristics Table

| Format | Archive Type | Extraction Required | Resource Handling | Multi-File Support |
|--------|-------------|-------------------|-------------------|-------------------|
| APK | ZIP | Auto (jadx) | XML decoding, drawables | Single package |
| XAPK | ZIP | Explicit unzip | Per-APK resources | Multiple APKs + OBBs |
| JAR | ZIP | Auto (jadx/fernflower) | None (Java archive) | Single archive |
| AAR | ZIP | Auto (jadx) | XML decoding, resources | Single library |
| DEX | Binary | None | None (bytecode only) | Single file |

### XAPK Special Processing

XAPK files receive unique treatment due to their bundle nature. The system implements a two-phase approach: extraction followed by per-APK decompilation.

**XAPK Processing Flow**:

1. **Archive Extraction** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:102-105](): Unzip to temporary directory using `mktemp`
2. **Manifest Inspection** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:107-112](): Display `manifest.json` if present for package metadata
3. **APK Discovery** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:114-129](): Find all `.apk` files recursively using `find`
4. **OBB Enumeration** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:345-355](): List `.obb` data files (not decompiled)
5. **Per-APK Decompilation** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:357-362](): Each APK decompiled to separate subdirectory
6. **Cleanup** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:365](): Remove temporary extraction directory

**Output Structure for XAPK**:
```
<output-dir>/
├── xapk-manifest.json          # Bundle metadata
├── base/                       # Base APK decompilation
│   └── sources/
├── config.arm64_v8a/          # Architecture split
│   └── sources/
└── config.xxhdpi/             # Density split
    └── sources/
```

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:96-376]()

### APK and AAR Processing

Standard Android packages undergo identical processing with minor variations in resource availability.

**Processing Steps**:
1. **Direct jadx Input**: APK/AAR passed as-is to `jadx` command at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:177]()
2. **DEX Decompilation**: Internal `classes.dex` converted to Java source
3. **Resource Decoding**: XML resources, manifests, and assets decoded to `resources/` subdirectory
4. **Manifest Extraction**: `AndroidManifest.xml` parsed for structural analysis in Phase 3

**For fernflower Engine**:
1. **dex2jar Conversion** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:213-219](): Convert APK to JAR using `d2j-dex2jar`
2. **Intermediate JAR**: Created at `<output-dir>/${BASENAME}-dex2jar.jar`
3. **fernflower Decompilation**: Process converted JAR
4. **Cleanup**: Remove intermediate JAR at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:252-254]()

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:164-255]()

### JAR Processing

Java archives follow the simplest processing path with no format conversions required.

**Processing Steps**:
1. **Engine Selection**: Both jadx and fernflower accept JAR natively
2. **Direct Decompilation**: Pass JAR file directly to selected engine
3. **Class Extraction**: Decompile all `.class` files to `.java` sources
4. **No Resource Processing**: Java archives contain no Android resources

**Output**: Standard `sources/` directory containing package hierarchy of `.java` files.

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:164-255]()

---

## Format-Specific Output Artifacts

Different input formats produce varying output artifacts based on their internal structure. The system preserves all extractable information for subsequent analysis phases.

### Output Artifacts by Format

```mermaid
graph TB
    subgraph Formats["Input Formats"]
        APK["APK"]
        XAPK["XAPK"]
        JAR["JAR"]
        AAR["AAR"]
    end
    
    subgraph CommonArtifacts["Common Artifacts"]
        JavaSrc["Java Source Files<br/>sources/**/*.java"]
    end
    
    subgraph AndroidArtifacts["Android-Specific Artifacts"]
        Manifest["AndroidManifest.xml<br/>resources/AndroidManifest.xml"]
        Resources["Decoded Resources<br/>resources/res/"]
        Assets["Assets<br/>resources/assets/"]
        DeobfMap["Deobfuscation Map<br/>deobf-mapping.txt"]
    end
    
    subgraph XAPKArtifacts["XAPK-Specific Artifacts"]
        XManifest["xapk-manifest.json<br/>Bundle metadata"]
        PerAPK["Per-APK subdirectories<br/>base/, config.arm64_v8a/, ..."]
    end
    
    APK --> JavaSrc
    APK --> Manifest
    APK --> Resources
    APK --> Assets
    APK --> DeobfMap
    
    AAR --> JavaSrc
    AAR --> Manifest
    AAR --> Resources
    
    JAR --> JavaSrc
    
    XAPK --> XManifest
    XAPK --> PerAPK
    PerAPK --> JavaSrc
    PerAPK --> Manifest
    PerAPK --> Resources
    
    style CommonArtifacts fill:#f9f9f9
    style AndroidArtifacts fill:#f9f9f9
    style XAPKArtifacts fill:#f9f9f9
```

**Common Artifacts (All Formats)**:
- **Java Source Files**: Decompiled source code in package hierarchy at `sources/`
- **Package Structure**: Preserved directory tree matching package declarations

**Android Format Artifacts (APK, AAR)**:
- **AndroidManifest.xml**: Application/library manifest with components, permissions, intents
- **Decoded Resources**: XML layouts, strings, drawables, colors in `resources/res/`
- **Assets**: Raw asset files in `resources/assets/`
- **Deobfuscation Map** (with `--deobf`): Mapping of obfuscated names to readable identifiers

**XAPK-Only Artifacts**:
- **xapk-manifest.json**: Bundle-level metadata copied to output root at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:340-342]()
- **Subdirectories**: One per APK split (base, config splits) at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:357-362]()
- **OBB Reference**: List printed to stdout (OBBs not decompiled, data-only) at [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:350-354]()

**Sources**: [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:96-376]()

---

## Format Selection Guidelines

Choosing the appropriate input format depends on the source and analysis goals. Different formats provide different levels of information.

### Format Selection Decision Tree

```mermaid
graph TD
    Start["Source Material"] --> Q1{"Source Type?"}
    
    Q1 -->|"Installed app"| Device["Device/Emulator"]
    Q1 -->|"Downloaded package"| Download["Downloaded File"]
    Q1 -->|"Library dependency"| Library["Library/SDK"]
    Q1 -->|"Server component"| Server["Server JAR"]
    
    Device --> CheckInstall{"Can pull APK?"}
    CheckInstall -->|"Yes"| UseAPK["Use APK<br/>adb pull /data/app/..."]
    CheckInstall -->|"No"| UseXAPK["Find XAPK bundle<br/>from app store"]
    
    Download --> CheckExt{"File extension?"}
    CheckExt -->|".apk"| UseAPK
    CheckExt -->|".xapk"| UseXAPK2["Use XAPK<br/>Full bundle analysis"]
    CheckExt -->|".apks"| ConvertAPKS["Convert to XAPK<br/>or extract individual APKs"]
    
    Library --> LibType{"Library type?"}
    LibType -->|"Android library"| UseAAR["Use AAR<br/>Full resources + code"]
    LibType -->|"Java library"| UseJAR["Use JAR<br/>Code only"]
    
    Server --> UseJAR2["Use JAR<br/>Fernflower preferred"]
    
    UseAPK --> Decompile["decompile.sh"]
    UseXAPK --> Decompile
    UseXAPK2 --> Decompile
    UseAAR --> Decompile
    UseJAR --> Decompile
    UseJAR2 --> Decompile
```

**Recommendations**:

1. **APK**: Use for single applications with all splits bundled, or when resources are critical for analysis
2. **XAPK**: Preferred for apps using Android App Bundles with configuration splits (architecture, density, language)
3. **JAR**: Use for pure Java libraries, server-side code, or when resources are unnecessary
4. **AAR**: Required for Android libraries to access both code and Android-specific resources
5. **DEX**: Rarely used directly; extract from APK when analyzing specific DEX files in isolation

**Format Information Completeness**:
- **Most Complete**: XAPK (all splits + OBBs + manifest metadata)
- **Complete**: APK (app code + resources + manifest)
- **Code + Resources**: AAR (library code + Android resources)
- **Code Only**: JAR (pure Java bytecode)
- **Bytecode Only**: DEX (minimal metadata)

**Sources**: [README.md:1-154](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh:1-376]()

---

