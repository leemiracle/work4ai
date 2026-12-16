<!-- source: DeepWiki mcp.deepwiki.com · repo Agamnentzar/ag-psd · page 7 Descriptor System · fetched 2026-11-16 -->

# Descriptor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/additionalInfo.ts](src/additionalInfo.ts)
- [src/descriptor.ts](src/descriptor.ts)
- [src/imageResources.ts](src/imageResources.ts)

</details>



## Purpose and Scope

The Descriptor System is Photoshop's proprietary serialization format for complex data structures embedded within PSD files. This page documents ag-psd's implementation for reading and writing descriptor structures, including type mapping, serialization, and specialized parsers for gradients, effects, and vector content.

For layer-level property handlers that use descriptors, see [Additional Layer Information](#5.1). For document-level resource handlers, see [Image Resources](#6).

**Sources:** [src/descriptor.ts:1-2904]()

## Overview

Descriptors are self-describing binary structures containing typed key-value pairs. They are the primary serialization mechanism for:

- Layer effects (shadows, glows, strokes, bevels)
- Text layer properties and styling
- Vector fills and strokes
- Smart object transformations and warps
- Timeline and animation data
- Gradient and pattern definitions

The descriptor format uses a type system with 4-character codes (OSTypes) and supports nesting, allowing complex hierarchical data to be serialized.

**Sources:** [src/descriptor.ts:1-100](), [src/additionalInfo.ts:1-50]()

## Entry Points

```mermaid
graph TB
    subgraph "Public API"
        RVD["readVersionAndDescriptor()"]
        WVD["writeVersionAndDescriptor()"]
    end
    
    subgraph "Core Functions"
        RDS["readDescriptorStructure()"]
        WDS["writeDescriptorStructure()"]
        ROST["readOSType()"]
        WOST["writeOSType()"]
    end
    
    subgraph "Callers"
        INFO["InfoHandlers<br/>(additionalInfo.ts)"]
        RES["ResourceHandlers<br/>(imageResources.ts)"]
    end
    
    INFO --> RVD
    INFO --> WVD
    RES --> RVD
    RES --> WVD
    
    RVD --> RDS
    WVD --> WDS
    RDS --> ROST
    WDS --> WOST
    
    style RVD fill:#e1f5ff
    style WVD fill:#e1f5ff
    style RDS fill:#fff4e1
    style WDS fill:#fff4e1
```

**Sources:** [src/descriptor.ts:788-799](), [src/additionalInfo.ts:57-150]()

### readVersionAndDescriptor

Reads a versioned descriptor from a PsdReader:

```typescript
function readVersionAndDescriptor(reader: PsdReader, includeClass = false)
```

- Validates version (must be 16)
- Delegates to `readDescriptorStructure`
- Returns a plain JavaScript object with descriptor contents

**Sources:** [src/descriptor.ts:788-794]()

### writeVersionAndDescriptor

Writes a versioned descriptor to a PsdWriter:

```typescript
function writeVersionAndDescriptor(
    writer: PsdWriter, 
    name: string, 
    classID: string, 
    descriptor: any, 
    root = ''
)
```

- Writes version (16)
- Delegates to `writeDescriptorStructure`
- `root` parameter provides context for type inference

**Sources:** [src/descriptor.ts:796-799]()

## Descriptor Structure Format

```mermaid
graph LR
    DESC["Descriptor"] --> HEADER["Class Structure"]
    DESC --> ITEMS["Item Count"]
    DESC --> KVPAIRS["Key-Value Pairs"]
    
    HEADER --> NAME["Unicode Name"]
    HEADER --> CLASSID["Class ID<br/>(ASCII or 4-char)"]
    
    KVPAIRS --> KEY1["Key"]
    KVPAIRS --> TYPE1["OSType"]
    KVPAIRS --> VAL1["Value"]
    
    KEY1 --> KEYSTR["ASCII String or<br/>4-char signature"]
    TYPE1 --> TYPESIG["4-char type code<br/>(doub, TEXT, enum, etc)"]
    VAL1 --> VALDATA["Type-specific data"]
```

**Sources:** [src/descriptor.ts:364-380](), [src/descriptor.ts:382-479]()

### Class Structure

Every descriptor has a class structure containing:

| Field | Type | Description |
|-------|------|-------------|
| name | Unicode String | Human-readable name (often empty) |
| classID | ASCII String or 4-char | Type identifier for the descriptor |

**Sources:** [src/descriptor.ts:777-786]()

### Key Format

Keys are stored as either:
- **4-character signature** (length = 0, then 4 bytes)
- **ASCII string** (length > 0, then length bytes)

```typescript
function readAsciiStringOrClassId(reader: PsdReader) {
    const length = readInt32(reader);
    return readAsciiString(reader, length || 4);
}
```

**Sources:** [src/descriptor.ts:344-347](), [src/descriptor.ts:349-362]()

## Type System (OSTypes)

The descriptor system supports 16 fundamental types identified by 4-character codes:

```mermaid
graph TB
    subgraph "Primitive Types"
        DOUB["doub<br/>Double (8 bytes)"]
        LONG["long<br/>Integer (4 bytes)"]
        BOOL["bool<br/>Boolean (1 byte)"]
        TEXT["TEXT<br/>Unicode String"]
        ENUM["enum<br/>Enumerated Value"]
    end
    
    subgraph "Unit Types"
        UNTF["UntF<br/>Unit Double<br/>(units + value)"]
        UNFL["UnFl<br/>Unit Float<br/>(units + value)"]
    end
    
    subgraph "Complex Types"
        OBJC["Objc/GlbO<br/>Nested Descriptor"]
        VLLS["VlLs<br/>List/Array"]
        TDTA["tdta<br/>Raw Binary Data"]
        OBAR["ObAr<br/>Object Array"]
        PTH["Pth<br/>File Path"]
    end
    
    subgraph "Reference Types"
        OBJ["obj<br/>Reference Structure"]
        TYPE["type/GlbC<br/>Class"]
        ALIS["alis<br/>Alias"]
    end
    
    subgraph "Uncommon"
        COMP["comp<br/>Large Integer<br/>(64-bit)"]
    end
```

**Sources:** [src/descriptor.ts:481-575]()

### Type Reading Logic

The `readOSType` function switches on the type signature:

| OSType | Byte Size | Description |
|--------|-----------|-------------|
| `doub` | 8 | IEEE 754 double-precision float |
| `long` | 4 | Signed 32-bit integer |
| `bool` | 1 | Boolean (0 or 1) |
| `TEXT` | Variable | Unicode string with 4-byte length prefix |
| `enum` | Variable | Two ASCII strings: type.value |
| `UntF` | 12 | 4-byte unit signature + 8-byte double |
| `UnFl` | 8 | 4-byte unit signature + 4-byte float |
| `Objc` | Variable | Nested descriptor structure |
| `VlLs` | Variable | List with count + typed items |
| `tdta` | Variable | Raw bytes with 4-byte length prefix |
| `ObAr` | Variable | Object array (for mesh points, etc.) |
| `Pth ` | Variable | File path structure |
| `obj ` | Variable | Reference structure |

**Sources:** [src/descriptor.ts:481-575]()

### Units Map

Unit values use 4-character signatures mapped to readable names:

```typescript
const unitsMap: Dict = {
    '#Ang': 'Angle',
    '#Rsl': 'Density',
    '#Rlt': 'Distance',
    '#Nne': 'None',
    '#Prc': 'Percent',
    '#Pxl': 'Pixels',
    '#Mlm': 'Millimeters',
    '#Pnt': 'Points',
    'RrPi': 'Picas',
    'RrIn': 'Inches',
    'RrCm': 'Centimeters',
};
```

**Sources:** [src/descriptor.ts:32-44]()

## Type Inference System

Since descriptors don't store explicit schema information, the system infers types from field names using static mappings.

```mermaid
graph TB
    FIELD["Field Name<br/>(e.g., 'Opct', 'Txt', 'enab')"]
    
    FIELD --> CHECK1{"In typeToField?"}
    CHECK1 -->|Yes| TYPE1["Direct Type<br/>(TEXT, long, bool, etc.)"]
    
    CHECK1 -->|No| CHECK2{"In fieldToExtType?"}
    CHECK2 -->|Yes| TYPE2["Objc<br/>+ ExtType for nested"]
    
    CHECK2 -->|No| CHECK3{"Array field?"}
    CHECK3 -->|Yes| TYPE3["VlLs<br/>+ Array element type"]
    
    CHECK3 -->|No| RUNTIME{"Runtime Context Check"}
    RUNTIME --> SPECIAL["Special case logic<br/>(Hrzn/Vrtc, Sz, etc.)"]
    
    style TYPE1 fill:#e1ffe1
    style TYPE2 fill:#fff4e1
    style TYPE3 fill:#ffe1f5
```

**Sources:** [src/descriptor.ts:179-342]()

### typeToField Mappings

Fields are categorized by their OSType:

```typescript
const typeToField: { [key: string]: string[]; } = {
    'TEXT': ['Txt ', 'printerName', 'Nm  ', 'Idnt', ...],
    'tdta': ['EngineData', 'LUT3DFileData', ...],
    'long': ['TextIndex', 'RndS', 'Mdpn', 'Vrsn', ...],
    'enum': ['textGridding', 'Ornt', 'warpStyle', ...],
    'bool': ['PstS', 'enab', 'uglg', 'Vsbl', ...],
    'doub': ['warpValue', 'Intr', 'Wdth', 'xx', ...],
    'UntF': ['sdwO', 'hglO', 'Opct', 'blur', ...],
    'VlLs': ['Crv ', 'Clrs', 'Trns', 'pathList', ...],
    // ...
};
```

**Sources:** [src/descriptor.ts:179-252]()

### Extended Type System

For nested objects (`Objc` type), the `fieldToExtType` map provides class information:

```typescript
const fieldToExtType: ExtTypeDict = {
    strokeStyleContent: makeType('', 'solidColorLayer'),
    Grad: makeType('Gradient', 'Grdn'),
    patternFill: makeType('', 'patternFill'),
    'Clr ': makeType('', 'RGBC'),
    DrSh: makeType('', 'DrSh'),  // Drop Shadow
    IrSh: makeType('', 'IrSh'),  // Inner Shadow
    // ... 140+ mappings
};
```

**Sources:** [src/descriptor.ts:61-143]()

### Runtime Type Resolution

The `getTypeByKey` function handles special cases that can't be statically determined:

```typescript
function getTypeByKey(key: string, value: any, root: string, parent: any) {
    if (key === 'Hrzn' || key === 'Vrtc') {
        // Context-dependent: could be 'long', 'doub', or 'UntF'
        if (root === 'slices') return 'long';
        return typeof value === 'number' ? 'doub' : 'UntF';
    }
    // ... more context-sensitive logic
}
```

**Sources:** [src/descriptor.ts:315-342]()

## Specialized Descriptor Types

### Color Descriptors

```mermaid
graph LR
    COLOR["DescriptorColor"] --> RGBC["RGBC<br/>RGB Color"]
    COLOR --> HSBC["HSBC<br/>HSB Color"]
    COLOR --> CMYC["CMYC<br/>CMYK Color"]
    COLOR --> GRYC["GRYC<br/>Grayscale"]
    COLOR --> LABC["LABC<br/>Lab Color"]
    
    RGBC --> RD["Rd (0-255)<br/>Grn (0-255)<br/>Bl (0-255)"]
    RGBC --> RF["redFloat (0-1)<br/>greenFloat (0-1)<br/>blueFloat (0-1)"]
    
    HSBC --> HV["H (angle)<br/>Strt (0-100)<br/>Brgh (0-100)"]
    
    CMYC --> CM["Cyn (0-100)<br/>Mgnt (0-100)<br/>Ylw (0-100)<br/>Blck (0-100)"]
```

**Sources:** [src/descriptor.ts:809-844]()

Color descriptors are identified by their `_classID` field:

| Class ID | Color Space | Fields |
|----------|-------------|--------|
| `RGBC` | RGB | `'Rd  '`, `'Grn '`, `'Bl  '` (0-255) or `redFloat`, `greenFloat`, `blueFloat` (0-1) |
| `HSBC` | HSB | `'H   '` (angle), `Strt`, `Brgh` |
| `CMYC` | CMYK | `'Cyn '`, `Mgnt`, `'Ylw '`, `Blck` |
| `GRYC` | Grayscale | `'Gry '` |
| `LABC` | Lab | `Lmnc`, `'A   '`, `'B   '` |

**Sources:** [src/descriptor.ts:809-844](), [src/descriptor.ts:1685-1707]()

### Gradient Descriptors

Gradients come in two types: solid (color stops) and noise (procedural).

```typescript
export type DesciptorGradient = {
    'Nm  ': string;
    GrdF: 'GrdF.CstS';  // Custom Stops
    Intr: number;        // Smoothness (0-4096)
    Clrs: {              // Color stops
        'Clr ': DescriptorColor;
        Type: 'Clry.UsrS';
        Lctn: number;    // Location (0-4096)
        Mdpn: number;    // Midpoint (0-100)
    }[];
    Trns: {              // Transparency stops
        Opct: DescriptorUnitsValue;
        Lctn: number;
        Mdpn: number;
    }[];
} | {
    GrdF: 'GrdF.ClNs';  // Color Noise
    Smth: number;        // Roughness (0-4096)
    'Nm  ': string;
    ClrS: string;        // Color space
    RndS: number;        // Random seed
    // ... min/max arrays
};
```

**Sources:** [src/descriptor.ts:851-876](), [src/descriptor.ts:1587-1653]()

### Vector Content Descriptors

Vector fills and strokes serialize as specialized descriptor types:

```typescript
export type DescriptorVectorContent = 
    DescriptorColorContent | 
    DescriptorGradientContent | 
    DescriptorPatternContent;

interface DescriptorGradientContent {
    Dthr?: boolean;                    // Dither
    Angl?: DescriptorUnitsValue;       // Angle
    Type: string;                       // Gradient style
    Grad: DesciptorGradient;
    Rvrs?: boolean;                    // Reverse
    'Scl '?: DescriptorUnitsValue;    // Scale
    Algn?: boolean;                    // Align with layer
    Ofst?: { Hrzn: ...; Vrtc: ...; }; // Offset
}
```

**Sources:** [src/descriptor.ts:878-900](), [src/descriptor.ts:1684-1709]()

### Effect Descriptors

Layer effects are serialized using two descriptor formats:

**Lfx2Descriptor** (single effect instances):

```typescript
interface Lfx2Descriptor {
    'Scl '?: DescriptorUnitsValue;     // Scale
    masterFXSwitch?: boolean;
    DrSh?: EffectDescriptor;           // Drop Shadow
    IrSh?: EffectDescriptor;           // Inner Shadow
    OrGl?: EffectDescriptor;           // Outer Glow
    IrGl?: EffectDescriptor;           // Inner Glow
    ebbl?: EffectDescriptor;           // Bevel
    SoFi?: EffectDescriptor;           // Solid Fill
    patternFill?: EffectDescriptor;
    GrFl?: EffectDescriptor;           // Gradient Fill
    ChFX?: EffectDescriptor;           // Satin
    FrFX?: EffectDescriptor;           // Stroke
}
```

**LmfxDescriptor** (multi-effect arrays):

```typescript
interface LmfxDescriptor {
    'Scl '?: DescriptorUnitsValue;
    masterFXSwitch?: boolean;
    dropShadowMulti?: EffectDescriptor[];
    innerShadowMulti?: EffectDescriptor[];
    solidFillMulti?: EffectDescriptor[];
    gradientFillMulti?: EffectDescriptor[];
    frameFXMulti?: EffectDescriptor[];  // Multiple strokes
    numModifyingFX?: number;
}
```

**Sources:** [src/descriptor.ts:1155-1184](), [src/descriptor.ts:1223-1272]()

### Timeline Descriptors

Animation timeline data uses nested descriptor structures:

```mermaid
graph TB
    TIMELINE["TimelineDescriptor"]
    
    TIMELINE --> SCOPE["timeScope<br/>TimeScopeDescriptor"]
    TIMELINE --> TRACKS["trackList<br/>TimelineTrackDescriptor[]"]
    
    SCOPE --> TIMING["Strt, duration<br/>inTime, outTime<br/>(FractionDescriptor)"]
    
    TRACKS --> TRACK["TimelineTrackDescriptor"]
    TRACK --> TRACKID["trackID<br/>(enum)"]
    TRACK --> KEYS["keyList<br/>TimelineKeyDescriptor[]"]
    
    KEYS --> KEY["TimelineKeyDescriptor"]
    KEY --> TIME["time<br/>(FractionDescriptor)"]
    KEY --> ANIMKEY["animKey<br/>TimelineAnimKeyDescriptor"]
    
    ANIMKEY --> TYPES["Type: keyType.Opct<br/>keyType.Pstn<br/>keyType.Trnf<br/>keyType.sheetStyle<br/>keyType.globalLighting"]
```

**Sources:** [src/descriptor.ts:1131-1138](), [src/descriptor.ts:1110-1122](), [src/descriptor.ts:1076-1100]()

## Parsing and Serialization Helpers

### parseEffects / serializeEffects

Converts between `LayerEffectsInfo` and descriptor formats:

```typescript
function parseEffects(
    info: Lfx2Descriptor & LmfxDescriptor, 
    log: boolean
): LayerEffectsInfo

function serializeEffects(
    e: LayerEffectsInfo, 
    log: boolean, 
    multi: boolean
): Lfx2Descriptor & LmfxDescriptor
```

The `multi` parameter determines whether to use single-effect or multi-effect format.

**Sources:** [src/descriptor.ts:1223-1296]()

### parseVectorContent / serializeVectorContent

Handles vector fill and stroke descriptors:

```typescript
function parseVectorContent(
    descriptor: DescriptorVectorContent
): VectorContent

function serializeVectorContent(
    content: VectorContent
): { descriptor: DescriptorVectorContent; key?: string }
```

**Sources:** [src/descriptor.ts:1684-1783]()

### parseTrackList / serializeTrackList

Converts timeline track arrays:

```typescript
function parseTrackList(
    trackList: TimelineTrackDescriptor[], 
    logMissingFeatures: boolean
): TimelineTrack[]

function serializeTrackList(
    tracks: TimelineTrack[]
): TimelineTrackDescriptor[]
```

**Sources:** [src/descriptor.ts:1376-1423]()

### parseColor / serializeColor

Color conversion utilities:

```typescript
function parseColor(color: DescriptorColor): Color

function serializeColor(color: Color): DescriptorColor
```

These handle the various color space formats and normalize to/from the library's unified `Color` type.

**Sources:** [src/descriptor.ts:1685-1707]()

## Usage Pattern in Handlers

### Reading Pattern

```typescript
// In an InfoHandler read method:
const desc = readVersionAndDescriptor(reader);

// Parse specific fields
target.vectorFill = parseVectorContent(desc);
```

**Sources:** [src/additionalInfo.ts:159-161]()

### Writing Pattern

```typescript
// In an InfoHandler write method:
const { descriptor } = serializeVectorContent(target.vectorFill!);
writeVersionAndDescriptor(writer, '', 'null', descriptor);
```

**Sources:** [src/additionalInfo.ts:162-165]()

### Complex Example: Text Layer (TySh)

```typescript
// Reading
const text: TextDescriptor = readVersionAndDescriptor(reader);
target.text = {
    text: text['Txt '].replace(/\r/g, '\n'),
    index: text.TextIndex || 0,
    gridding: textGridding.decode(text.textGridding),
    antiAlias: Annt.decode(text.AntA),
    orientation: Ornt.decode(text.Ornt),
    // ... more fields
};

// Writing
const textDescriptor: TextDescriptor = {
    'Txt ': (text.text || '').replace(/\r?\n/g, '\r'),
    textGridding: textGridding.encode(text.gridding),
    Ornt: Ornt.encode(text.orientation),
    AntA: Annt.encode(text.antiAlias),
    TextIndex: text.index || 0,
    EngineData: serializeEngineData(encodeEngineData(text)),
};
writeVersionAndDescriptor(writer, '', 'TxLr', textDescriptor, 'text');
```

**Sources:** [src/additionalInfo.ts:57-150]()

## Units and Values

### DescriptorUnitsValue

Unit-annotated values combine a numeric value with a unit:

```typescript
interface DescriptorUnitsValue {
    units: DescriptorUnits;  // 'Pixels', 'Percent', 'Angle', etc.
    value: number;
}
```

**Sources:** [src/descriptor.ts:804-807]()

### Conversion Utilities

Helper functions convert between descriptors and internal types:

```typescript
// Parse units (throws if undefined)
function parseUnits(value: DescriptorUnitsValue | number): UnitsValue

// Parse with fallback to number
function parseUnitsOrNumber(value: DescriptorUnitsValue | number): UnitsValue | number

// Parse percentage (0-100 → 0-1)
function parsePercent(value: DescriptorUnitsValue): number

// Parse angle
function parseAngle(value: DescriptorUnitsValue): number

// Create unit value
function unitsValue(value: UnitsValue | undefined, field: string): DescriptorUnitsValue

// Create percent value (0-1 → 0-100)
function unitsPercent(value: number | undefined): DescriptorUnitsValue

// Create angle value
function unitsAngle(value: number | undefined): DescriptorUnitsValue
```

**Sources:** [src/descriptor.ts:1709-1783]()

## Reference Tables

### Common Field Name Conventions

| Prefix | Meaning | Example |
|--------|---------|---------|
| `Nm  ` | Name | Gradient name, pattern name |
| `Clr ` | Color | Fill color, shadow color |
| `Opct` | Opacity | Layer opacity, effect opacity |
| `Md  ` | Mode | Blend mode |
| `enab` | Enabled | Effect enabled flag |
| `Vrsn` | Version | Descriptor version |
| `Hrzn` / `Vrtc` | Horizontal / Vertical | Offsets, positions |
| `Top ` / `Left` / `Btom` / `Rght` | Bounds | Rectangle bounds |

**Sources:** [src/descriptor.ts:179-252]()

### Enumeration Decoders

The system uses bidirectional enum mappings created with `createEnum`:

```typescript
export const Annt = createEnum<AntiAlias>('Annt', 'sharp', {
    none: 'Anno',
    sharp: 'antiAliasSharp',
    crisp: 'AnCr',
    strong: 'AnSt',
    smooth: 'AnSm',
    platform: 'antiAliasPlatformGray',
    platformLCD: 'antiAliasPlatformLCD',
});

export const BlnM = createEnum<BlendMode>('BlnM', 'normal', {
    'pass through': 'pass',
    'normal': 'Nrml',
    'multiply': 'Mltp',
    // ... 40+ blend modes
});
```

**Sources:** [src/descriptor.ts:1785-2904]()

### Object Array Types

The `ObAr` type is used for specific array structures:

| Field Name | Type | Description |
|------------|------|-------------|
| `meshPoints` | `rationalPoint` | Warp mesh point coordinates |
| `quiltSliceX` | `UntF` | Quilt warp X divisions |
| `quiltSliceY` | `UntF` | Quilt warp Y divisions |

**Sources:** [src/descriptor.ts:577-581](), [src/descriptor.ts:651-669]()

## Error Handling

The descriptor system uses several error handling strategies:

1. **Version Validation**: Requires descriptor version 16
2. **Type Validation**: Throws on unknown OSTypes
3. **Units Validation**: Throws on invalid unit signatures
4. **Logging**: Optional logging for missing features via `logErrors` flag

```typescript
if (version !== 16) {
    throw new Error(`Invalid descriptor version: ${version}`);
}

if (!unitsMap[units]) {
    throw new Error(`Invalid units: ${units}`);
}
```

**Sources:** [src/descriptor.ts:788-794](), [src/descriptor.ts:481-575]()

---

