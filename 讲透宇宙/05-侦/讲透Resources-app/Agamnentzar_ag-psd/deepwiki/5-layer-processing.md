<!-- source: DeepWiki mcp.deepwiki.com · repo Agamnentzar/ag-psd · page 5 Layer Processing · fetched 2026-11-16 -->

# Layer Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/additionalInfo.ts](src/additionalInfo.ts)
- [src/index.ts](src/index.ts)
- [src/psd.ts](src/psd.ts)

</details>



## Purpose and Scope

Layer Processing encompasses the systems responsible for reading, writing, and managing layer properties in PSD files. This includes the InfoHandler architecture that processes 60+ different layer property types such as text data, effects, vector content, masks, adjustments, smart objects, and metadata.

For information about document-level metadata (thumbnails, resolution, layer comps, animations), see [Image Resources](#6). For the underlying binary serialization format used by many handlers, see [Descriptor System](#7).

## InfoHandler Architecture

The layer processing system is built around an extensible handler architecture. Each layer property type (text, effects, masks, etc.) is managed by a registered `InfoHandler` that knows how to read and write that property.

**Handler Interface Structure**

```mermaid
graph TB
    InfoHandler["InfoHandler Interface"]
    
    InfoHandler --> key["key: string<br/>(e.g., 'TySh', 'lmfx', 'vmsk')"]
    InfoHandler --> has["has(target)<br/>Check if property exists"]
    InfoHandler --> read["read(reader, target, left, psd)<br/>Parse from binary"]
    InfoHandler --> write["write(writer, target, psd, options)<br/>Serialize to binary"]
    
    key --> examples["Examples:<br/>'TySh' = Text Layer<br/>'lmfx' = Multi Effects<br/>'vmsk' = Vector Mask<br/>'PlLd' = Placed Layer"]
    
    has --> check["Returns boolean<br/>target.text !== undefined"]
    read --> parse["Reads bytes using PsdReader<br/>Populates target properties"]
    write --> serialize["Writes bytes using PsdWriter<br/>From target properties"]
```

Sources: [src/additionalInfo.ts:22-27](), [src/additionalInfo.ts:33-37]()

**Handler Registry System**

The library maintains two parallel data structures for handler management:

| Structure | Type | Purpose |
|-----------|------|---------|
| `infoHandlers` | `InfoHandler[]` | Array for iteration during write operations |
| `infoHandlersMap` | `{ [key: string]: InfoHandler }` | Map for O(1) lookup during read operations |

Handlers are registered using `addHandler()` which populates both structures:

```mermaid
graph LR
    addHandler["addHandler(key, has, read, write)"]
    
    addHandler --> array["infoHandlers.push(handler)"]
    addHandler --> map["infoHandlersMap[key] = handler"]
    
    array --> writeLoop["Used during write:<br/>iterate all handlers"]
    map --> readLookup["Used during read:<br/>lookup by key signature"]
```

Sources: [src/additionalInfo.ts:30-31](), [src/additionalInfo.ts:33-41]()

## Handler Categories

The 60+ InfoHandlers are organized by the type of layer property they manage:

```mermaid
graph TB
    subgraph "Text & Typography"
        TySh["TySh<br/>Text Layer Data"]
    end
    
    subgraph "Vector Graphics"
        SoCo["SoCo<br/>Solid Color Fill"]
        GdFl["GdFl<br/>Gradient Fill"]
        PtFl["PtFl<br/>Pattern Fill"]
        vscg["vscg<br/>Vector Fill + Stroke"]
        vstk["vstk<br/>Vector Stroke"]
        vmsk["vmsk<br/>Vector Mask"]
        vogk["vogk<br/>Vector Origination"]
    end
    
    subgraph "Effects & Filters"
        lmfx["lmfx<br/>Multi-Effect Layer"]
        lrFX["lrFX<br/>Legacy Effects"]
        lfx2["lfx2<br/>Single Effect"]
    end
    
    subgraph "Adjustments"
        brit["brit<br/>Brightness/Contrast"]
        levl["levl<br/>Levels"]
        curv["curv<br/>Curves"]
        hue2["hue2<br/>Hue/Saturation"]
        more["...12 more adjustment types"]
    end
    
    subgraph "Smart Objects"
        PlLd["PlLd<br/>Placed Layer"]
        SoLd["SoLd<br/>Smart Object Layer"]
        lnk2["lnk2<br/>Linked Files"]
        lnkE["lnkE<br/>External Links"]
    end
    
    subgraph "Layer Metadata"
        luni["luni<br/>Unicode Name"]
        lyid["lyid<br/>Layer ID"]
        lsct["lsct<br/>Section Divider"]
        lclr["lclr<br/>Layer Color"]
        lspf["lspf<br/>Protection Flags"]
        shmd["shmd<br/>Timeline/Animation"]
    end
    
    subgraph "Masks & Compositing"
        mask["Layer Mask Handlers"]
        blend["Blend Mode Handlers"]
    end
    
    TySh -.-> Page52["See Text Layers (#5.2)"]
    SoCo -.-> Page53["See Vector Layers (#5.3)"]
    lmfx -.-> Page54["See Layer Effects (#5.4)"]
    brit -.-> Page55["See Adjustment Layers (#5.5)"]
    PlLd -.-> Page56["See Smart Objects (#5.6)"]
    vmsk -.-> Page57["See Layer Masks (#5.7)"]
```

Sources: [src/additionalInfo.ts:57-1322]()

## Read Flow for Layer Properties

During PSD file reading, layer properties are processed sequentially as they appear in the file:

```mermaid
graph TB
    Start["Layer Record in PSD File"]
    
    Start --> ReadSig["Read 4-byte signature<br/>(e.g., '8BIM')"]
    ReadSig --> ReadKey["Read 4-byte key<br/>(e.g., 'TySh', 'lmfx')"]
    ReadKey --> ReadLen["Read data length"]
    
    ReadLen --> Lookup["infoHandlersMap[key]"]
    
    Lookup -->|Found| HasHandler["Handler exists"]
    Lookup -->|Not Found| Skip["skipBytes(reader, length)"]
    
    HasHandler --> CallRead["handler.read(reader, layer, left, psd)"]
    
    CallRead --> TyShExample["Example: TySh handler<br/>Reads text transform matrix<br/>Reads TextDescriptor<br/>Reads WarpDescriptor<br/>Parses EngineData<br/>Populates layer.text"]
    
    CallRead --> lmfxExample["Example: lmfx handler<br/>Reads version<br/>Reads LmfxDescriptor<br/>Parses effects structure<br/>Populates layer.effects"]
    
    TyShExample --> PopulateLayer["layer.text = {...}"]
    lmfxExample --> PopulateEffects["layer.effects = {...}"]
    
    PopulateLayer --> NextProp["Next property"]
    PopulateEffects --> NextProp
    Skip --> NextProp
    
    NextProp --> More{More properties?}
    More -->|Yes| ReadSig
    More -->|No| Complete["Layer fully populated"]
```

Sources: [src/psdReader.ts]() (readLayerInfo function), [src/additionalInfo.ts:18-20]()

## Write Flow for Layer Properties

During PSD file writing, the system iterates through all registered handlers to determine which properties to write:

```mermaid
graph TB
    Start["Layer to write"]
    
    Start --> Iterate["for (const handler of infoHandlers)"]
    
    Iterate --> CheckHas["if (handler.has(layer))"]
    
    CheckHas -->|false| NextHandler["Continue to next handler"]
    CheckHas -->|true| WriteHeader["Write signature '8BIM'<br/>Write key (handler.key)<br/>Reserve space for length"]
    
    WriteHeader --> CallWrite["handler.write(writer, layer, psd, options)"]
    
    CallWrite --> TyShWrite["Example: TySh handler<br/>Write version (1)<br/>Write transform matrix<br/>Serialize TextDescriptor<br/>Serialize WarpDescriptor<br/>Write bounds"]
    
    CallWrite --> lmfxWrite["Example: lmfx handler<br/>Write version (0)<br/>Serialize effects to descriptor<br/>Write descriptor"]
    
    TyShWrite --> FillLength["Update length field<br/>with actual bytes written"]
    lmfxWrite --> FillLength
    
    FillLength --> NextHandler
    
    NextHandler --> More{More handlers?}
    More -->|Yes| Iterate
    More -->|No| Complete["All properties written"]
```

Sources: [src/psdWriter.ts]() (writeLayerInfo function), [src/additionalInfo.ts:20](), [src/additionalInfo.ts:33-37]()

## LayerAdditionalInfo Structure

The `LayerAdditionalInfo` interface serves as the base for both `Layer` and `Psd` interfaces, allowing shared properties:

```mermaid
graph TB
    LAI["LayerAdditionalInfo<br/>(Base Interface)"]
    
    LAI --> Basic["Basic Properties<br/>name, id, version<br/>nameSource"]
    LAI --> Effects["effects: LayerEffectsInfo<br/>Multi-effect support"]
    LAI --> Text["text: LayerTextData<br/>Typography & styling"]
    LAI --> Vector["vectorFill: VectorContent<br/>vectorStroke<br/>vectorMask: LayerVectorMask"]
    LAI --> Masks["mask: LayerMaskData<br/>realMask: LayerMaskData"]
    LAI --> Adjustment["adjustment: AdjustmentLayer<br/>16 adjustment types"]
    LAI --> Smart["placedLayer: PlacedLayer<br/>Smart object data"]
    LAI --> Meta["timestamp, timeline<br/>animationFrames, comps<br/>artboard, protected"]
    
    Layer["Layer Interface"]
    Psd["Psd Interface"]
    
    LAI -.-> Layer
    LAI -.-> Psd
    
    Layer --> LayerSpecific["Layer-specific:<br/>top, left, bottom, right<br/>blendMode, opacity<br/>canvas, imageData<br/>children: Layer[]"]
    
    Psd --> PsdSpecific["Document-specific:<br/>width, height<br/>colorMode, bitsPerChannel<br/>imageResources<br/>linkedFiles"]
```

Sources: [src/psd.ts:1359-1515](), [src/psd.ts:1760-1779](), [src/psd.ts:1781-1806]()

## Handler Registration Pattern

Handlers are registered at module load time using a consistent pattern:

```mermaid
graph LR
    Pattern["Handler Registration Pattern"]
    
    Pattern --> Step1["addHandler(<br/>  key,<br/>  hasMethod,<br/>  readMethod,<br/>  writeMethod<br/>)"]
    
    Step1 --> Key["key: '4-char code'<br/>e.g., 'TySh', 'lmfx'"]
    Step1 --> Has["has: (target) => boolean<br/>Usually: hasKey('propertyName')"]
    Step1 --> Read["read: (reader, target, left, psd) => void<br/>Parses binary data"]
    Step1 --> Write["write: (writer, target, psd, options) => void<br/>Serializes to binary"]
    
    Has --> Helper["hasKey helper:<br/>returns (target) =><br/>  target[key] !== undefined"]
```

**Example: Text Layer Handler Registration**

```
addHandler(
  'TySh',                    // key: Text layer signature
  hasKey('text'),           // has: checks if layer.text exists
  (reader, target, ...) => { // read: parses text data
    // Read transform matrix
    // Read TextDescriptor
    // Read WarpDescriptor  
    // Parse EngineData
    // Populate target.text
  },
  (writer, target) => {      // write: serializes text data
    // Write version
    // Write transform matrix
    // Serialize TextDescriptor
    // Serialize WarpDescriptor
    // Write bounds
  }
)
```

Sources: [src/additionalInfo.ts:33-37](), [src/additionalInfo.ts:43-45](), [src/additionalInfo.ts:57-150]()

## Handler Aliases

Some handlers share the same implementation but use different 4-byte keys:

```mermaid
graph LR
    Alias["addHandlerAlias(key, targetKey)"]
    
    Alias --> Example1["'vsms' -> 'vmsk'<br/>Both vector mask variants"]
    Alias --> Example2["'lsdk' -> 'lsct'<br/>Deep nesting section divider"]
    
    Example1 --> Impl["infoHandlersMap['vsms'] =<br/>infoHandlersMap['vmsk']"]
```

This allows multiple PSD format keys to use the same handler implementation.

Sources: [src/additionalInfo.ts:39-41](), [src/additionalInfo.ts:357-358](), [src/additionalInfo.ts:635]()

## Integration with Descriptor System

Many handlers use the descriptor serialization system for complex data structures:

| Handler | Descriptor Usage |
|---------|------------------|
| `TySh` | `TextDescriptor`, `WarpDescriptor` |
| `lmfx` | `LmfxDescriptor` (effects) |
| `SoCo/GdFl/PtFl` | Vector content descriptors |
| `vstk` | `StrokeDescriptor` |
| `vogk` | `VogkDescriptor` (vector origination) |
| `PlLd/SoLd` | Smart object descriptors |
| `shmd` | `TimelineDescriptor`, `FrameListDescriptor` |

The descriptor system provides bidirectional serialization between binary data and JavaScript objects. See [Descriptor System](#7) for details.

Sources: [src/additionalInfo.ts:7]() (descriptor imports), [src/additionalInfo.ts:67](), [src/additionalInfo.ts:159](), [src/additionalInfo.ts:528]()

## Summary

The layer processing subsystem provides:

1. **Extensibility**: New layer property types can be added by registering new handlers
2. **Separation of Concerns**: Each property type has its own isolated handler
3. **Bidirectional Processing**: Symmetric read/write operations for all properties
4. **Shared Infrastructure**: Common patterns (hasKey, descriptor serialization) reduce code duplication
5. **Type Safety**: TypeScript interfaces ensure correct property structure

The handler architecture allows ag-psd to support the full complexity of PSD files while maintaining clean, modular code organization.

---

