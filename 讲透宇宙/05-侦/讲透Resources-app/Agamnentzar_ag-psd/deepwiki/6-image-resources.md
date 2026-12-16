<!-- source: DeepWiki mcp.deepwiki.com · repo Agamnentzar/ag-psd · page 6 Image Resources · fetched 2026-11-16 -->

# Image Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/descriptor.ts](src/descriptor.ts)
- [src/imageResources.ts](src/imageResources.ts)
- [src/index.ts](src/index.ts)
- [src/psd.ts](src/psd.ts)

</details>



Image resources store document-level metadata in PSD files, including resolution settings, thumbnails, layer compositions, timeline data, print information, and guides. This system uses a handler architecture with 30+ resource types, each identified by a numeric resource ID.

For layer-level properties (text, effects, masks, adjustments, etc.), see [Additional Layer Information](#5.1).

## ResourceHandler Architecture

The image resources system uses a handler registry pattern where each resource type is registered with a unique numeric ID. Handlers implement read/write operations for their specific resource type.

```mermaid
graph TB
    subgraph "Handler Registration"
        addHandler["addHandler(key, has, read, write)"]
        Interface["ResourceHandler Interface"]
    end
    
    subgraph "Handler Storage"
        Array["resourceHandlers: ResourceHandler[]"]
        Map["resourceHandlersMap: {[key: number]: ResourceHandler}"]
    end
    
    subgraph "Handler Interface"
        Key["key: number<br/>(Resource ID)"]
        Has["has(target): boolean | number"]
        Read["read(reader, target, left)"]
        Write["write(writer, target, index)"]
    end
    
    addHandler --> Array
    addHandler --> Map
    Interface --> Key
    Interface --> Has
    Interface --> Read
    Interface --> Write
    
    style Array fill:#f9f9f9
    style Map fill:#f9f9f9
```

**Sources:** [src/imageResources.ts:14-33]()

### ResourceHandler Interface

The `ResourceHandler` interface defines the contract for all resource handlers:

| Method | Type | Purpose |
|--------|------|---------|
| `key` | `number` | Unique resource ID (e.g., 1005, 1060, 1065) |
| `has` | `(target) => boolean \| number` | Checks if resource exists; returns count for multi-instance resources |
| `read` | `(reader, target, left) => void` | Parses resource from binary stream |
| `write` | `(writer, target, index) => void` | Serializes resource to binary stream |

**Sources:** [src/imageResources.ts:14-19]()

### Handler Registration

Handlers are registered using the `addHandler` function, which adds them to both an array (for iteration during write) and a map (for O(1) lookup during read):

```mermaid
graph LR
    Register["addHandler(1005, has, read, write)"]
    Handler["ResourceHandler object"]
    Push["resourceHandlers.push(handler)"]
    Index["resourceHandlersMap[1005] = handler"]
    
    Register --> Handler
    Handler --> Push
    Handler --> Index
    
    style Handler fill:#f9f9f9
```

**Sources:** [src/imageResources.ts:24-33]()

## Resource Type Catalog

The following table lists the primary resource types supported by ag-psd:

| Resource ID | Name | Interface Field | Purpose |
|-------------|------|-----------------|---------|
| 1005 | Resolution Info | `resolutionInfo` | Horizontal/vertical resolution, units |
| 1010 | Background Color | `backgroundColor` | Document background color |
| 1011 | Print Flags | `printFlags` | Labels, crop marks, color bars, etc. |
| 1024 | Layer State | `layerState` | Active layer index |
| 1026 | Layers Group | `layersGroup` | Layer grouping IDs |
| 1032 | Grid & Guides | `gridAndGuidesInformation` | Grid spacing and guide positions |
| 1034 | Copyright Flag | `copyrighted` | Copyright status |
| 1035 | URL | `url` | Document URL |
| 1036 | Thumbnail | `thumbnail` / `thumbnailRaw` | JPEG-encoded preview image |
| 1037 | Global Angle | `globalAngle` | Global lighting angle for effects |
| 1041 | ICC Untagged | `iccUntaggedProfile` | ICC profile status |
| 1044 | IDs Seed | `idsSeedNumber` | Seed for layer ID generation |
| 1045 | Unicode Alpha Names | `alphaChannelNames` | Unicode alpha channel names |
| 1049 | Global Altitude | `globalAltitude` | Global lighting altitude |
| 1050 | Slices | `slices` | Web slices definition |
| 1053 | Alpha Identifiers | `alphaIdentifiers` | Alpha channel IDs |
| 1054 | URL List | `urlsList` | List of URLs for slices |
| 1057 | Version Info | `versionInfo` | Writer/reader names, file version |
| 1060 | XMP Metadata | `xmpMetadata` | XMP metadata string |
| 1061 | Caption Digest | `captionDigest` | MD5 digest of caption |
| 1062 | Print Scale | `printScale` | Print scaling settings |
| 1064 | Pixel Aspect Ratio | `pixelAspectRatio` | Non-square pixel ratio |
| 1065 | Layer Comps | `layerComps` | Saved layer compositions |
| 1069 | Layer Selection IDs | `layerSelectionIds` | Selected layer IDs |
| 1072 | Layer Groups Enabled | `layerGroupsEnabledId` | Enabled layer group IDs |
| 1075 | Timeline Information | `timelineInformation` | Animation timeline data |
| 1076 | Sheet Disclosure | `sheetDisclosure` | 3D timeline disclosure state |
| 1078 | Onion Skins | `onionSkins` | Onion skinning settings |
| 1080 | Count Information | `countInformation` | Count tool data |
| 1082 | Print Information | `printInformation` | Printer settings, color management |
| 1088 | Path Selection State | `pathSelectionState` | Selected paths |
| 4000 | Animations | `animations` | Frame-based animations |
| 7000 | Image Ready Variables | `imageReadyVariables` | ImageReady variables |
| 7001 | Image Ready Data Sets | `imageReadyDataSets` | ImageReady data sets |

**Sources:** [src/imageResources.ts:90-1523](), [src/psd.ts:1524-1706]()

## Common Resource Types

### Resolution Information (1005)

Stores document resolution and measurement units. The resource contains separate horizontal and vertical resolution values with their respective units.

```mermaid
graph TB
    Resource["Resource 1005"]
    
    subgraph "ResolutionInfo Structure"
        HRes["horizontalResolution: number"]
        HResUnit["horizontalResolutionUnit: 'PPI' | 'PPCM'"]
        WidthUnit["widthUnit: 'Inches' | 'Centimeters' | 'Points' | 'Picas' | 'Columns'"]
        VRes["verticalResolution: number"]
        VResUnit["verticalResolutionUnit: 'PPI' | 'PPCM'"]
        HeightUnit["heightUnit: 'Inches' | 'Centimeters' | 'Points' | 'Picas' | 'Columns'"]
    end
    
    Resource --> HRes
    Resource --> HResUnit
    Resource --> WidthUnit
    Resource --> VRes
    Resource --> VResUnit
    Resource --> HeightUnit
```

**Sources:** [src/imageResources.ts:254-284](), [src/psd.ts:1555-1562]()

### Thumbnail Image (1036)

Contains a JPEG-encoded preview of the composite image. The thumbnail is stored in JPEG format with metadata about dimensions and compression.

The handler supports two modes:
- `useRawThumbnail: false` - Decodes JPEG to canvas (default)
- `useRawThumbnail: true` - Keeps raw JPEG bytes in `thumbnailRaw`

**Sources:** [src/imageResources.ts:1244-1309](), [src/psd.ts:1563-1564]()

### XMP Metadata (1060)

Stores XMP metadata as a UTF-8 encoded string. XMP (Extensible Metadata Platform) contains embedded metadata in XML format.

**Sources:** [src/imageResources.ts:123-132]()

### Layer Compositions (1065)

Layer comps save snapshots of layer visibility, position, and appearance states. Each comp has an ID, name, captured info flags, and optional comment.

```mermaid
graph TB
    Resource["Resource 1065"]
    
    subgraph "Layer Comps Structure"
        List["list: LayerComp[]"]
        LastApplied["lastApplied?: number"]
    end
    
    subgraph "LayerComp Item"
        ID["id: number"]
        Name["name: string"]
        Comment["comment?: string"]
        CapturedInfo["capturedInfo: LayerCompCapturedInfo<br/>Flags: Visibility | Position | Appearance"]
    end
    
    Resource --> List
    Resource --> LastApplied
    List --> ID
    List --> Name
    List --> Comment
    List --> CapturedInfo
```

The `capturedInfo` field uses bit flags:
- `1` - Visibility
- `2` - Position  
- `4` - Appearance (effects, styles)

**Sources:** [src/imageResources.ts:648-688](), [src/psd.ts:1695-1703](), [src/psd.ts:1517-1522]()

### Timeline Information (1075)

Stores animation timeline data including frame rate, duration, global tracks, and audio clips. This resource uses the descriptor system for complex nested structures.

```mermaid
graph TB
    Resource["Resource 1075"]
    
    subgraph "Timeline Structure"
        Enabled["enabled: boolean"]
        FrameStep["frameStep: Fraction"]
        FrameRate["frameRate: number"]
        Time["time: Fraction"]
        Duration["duration: Fraction"]
        WorkInTime["workInTime: Fraction"]
        WorkOutTime["workOutTime: Fraction"]
        Repeats["repeats: number"]
        HasMotion["hasMotion: boolean"]
        GlobalTracks["globalTracks: TimelineTrack[]"]
        AudioClipGroups["audioClipGroups?: AudioClipGroup[]"]
    end
    
    Resource --> Enabled
    Resource --> FrameStep
    Resource --> FrameRate
    Resource --> Time
    Resource --> Duration
    Resource --> WorkInTime
    Resource --> WorkOutTime
    Resource --> Repeats
    Resource --> HasMotion
    Resource --> GlobalTracks
    Resource --> AudioClipGroups
```

**Sources:** [src/imageResources.ts:796-887](), [src/psd.ts:1617-1650]()

### Animations (4000)

Frame-based animations with frame delays and disposal methods. Unlike timeline information (1075), this stores simpler frame sequences for GIF-like animations.

```mermaid
graph TB
    Resource["Resource 4000"]
    
    subgraph "Animations Structure"
        Frames["frames: AnimationFrame[]"]
        Animations["animations: Animation[]"]
    end
    
    subgraph "AnimationFrame"
        ID["id: number"]
        Delay["delay: number (seconds)"]
        Dispose["dispose: 'auto' | 'none' | 'dispose'"]
    end
    
    subgraph "Animation"
        AnimID["id: number"]
        FrameRefs["frames: number[] (frame IDs)"]
        Repeats["repeats?: number"]
        ActiveFrame["activeFrame?: number"]
    end
    
    Resource --> Frames
    Resource --> Animations
    Frames --> ID
    Frames --> Delay
    Frames --> Dispose
    Animations --> AnimID
    Animations --> FrameRefs
    Animations --> Repeats
    Animations --> ActiveFrame
```

**Sources:** [src/imageResources.ts:1426-1523](), [src/psd.ts:290-302]()

### Print Information (1082)

Contains printer settings, color management, and proof setup configuration. This resource uses descriptors for flexible configuration storage.

**Sources:** [src/imageResources.ts:171-236](), [src/psd.ts:1573-1589]()

### Guides and Grid (1032)

Stores document guides (ruler lines) and grid spacing. Guides have positions and directions (horizontal/vertical), while the grid has spacing values.

**Sources:** [src/imageResources.ts:597-635](), [src/psd.ts:1545-1554]()

## Integration with Descriptor System

Complex resources use Photoshop's descriptor serialization format via `readVersionAndDescriptor` and `writeVersionAndDescriptor`. These functions are defined in the descriptor module and provide type-safe serialization of nested objects.

```mermaid
graph LR
    subgraph "Resource Handler"
        Read["read(reader, target)"]
        Write["write(writer, target)"]
    end
    
    subgraph "Descriptor System"
        ReadDesc["readVersionAndDescriptor(reader)"]
        WriteDesc["writeVersionAndDescriptor(writer, name, classID, desc)"]
    end
    
    subgraph "Descriptor Object"
        Vrsn["Vrsn: number"]
        Fields["...resource-specific fields"]
    end
    
    Read --> ReadDesc
    ReadDesc --> Vrsn
    ReadDesc --> Fields
    Fields --> Read
    
    Write --> WriteDesc
    Vrsn --> WriteDesc
    Fields --> WriteDesc
```

**Sources:** [src/imageResources.ts:7](), [src/descriptor.ts:788-799]()

### Descriptor-Based Resources

The following resources use the descriptor system:

| Resource ID | Name | Descriptor Class ID |
|-------------|------|-------------------|
| 1065 | Layer Comps | `'CompList'` |
| 1075 | Timeline Information | `'null'` (root: `'anim'`) |
| 1076 | Sheet Disclosure | `'null'` |
| 1078 | Onion Skins | `'null'` |
| 1080 | Count Information | `'Cnt '` |
| 1082 | Print Information | `'printOutput'` |
| 1088 | Path Selection State | `'null'` |
| 4000 | Animations | `'null'` |

**Sources:** [src/imageResources.ts:652-686](), [src/imageResources.ts:800-886](), [src/imageResources.ts:905-935]()

## Read/Write Pipeline Integration

Image resources are processed in the PSD file's Image Resources section, which appears after the Color Mode Data section and before the Layer and Mask Information section.

```mermaid
graph TB
    subgraph "Reading Resources"
        ReadStart["readImageResources(reader, psd)"]
        ReadLoop["for each resource"]
        ReadSig["Read '8BIM' signature"]
        ReadID["Read resource ID (uint16)"]
        ReadName["Read Pascal string name"]
        ReadSize["Read data size (uint32)"]
        ReadLookup["handler = resourceHandlersMap[id]"]
        ReadHandler["handler.read(reader, psd.imageResources, left)"]
        ReadSkip["Skip if handler not found"]
    end
    
    ReadStart --> ReadLoop
    ReadLoop --> ReadSig
    ReadSig --> ReadID
    ReadID --> ReadName
    ReadName --> ReadSize
    ReadSize --> ReadLookup
    ReadLookup -->|Found| ReadHandler
    ReadLookup -->|Not Found| ReadSkip
    
    subgraph "Writing Resources"
        WriteStart["writeImageResources(writer, psd)"]
        WriteLoop["for each handler in resourceHandlers"]
        WriteCheck["count = handler.has(psd.imageResources)"]
        WriteIterate["for i in 0..count"]
        WriteSig["Write '8BIM' signature"]
        WriteID["Write handler.key"]
        WriteName["Write empty Pascal string"]
        WriteSection["writeSection: handler.write(writer, psd.imageResources, i)"]
    end
    
    WriteStart --> WriteLoop
    WriteLoop --> WriteCheck
    WriteCheck -->|count > 0| WriteIterate
    WriteIterate --> WriteSig
    WriteSig --> WriteID
    WriteID --> WriteName
    WriteName --> WriteSection
```

**Sources:** [src/psdReader.ts]() (readImageResources), [src/psdWriter.ts]() (writeImageResources)

### Handler Execution Flow

During reading:
1. PSD reader encounters the Image Resources section
2. For each resource block, reader extracts the resource ID
3. Handler is looked up in `resourceHandlersMap` using the ID
4. If found, `handler.read()` is called with the reader and target object
5. Handler populates fields in `psd.imageResources`

During writing:
1. PSD writer iterates through all registered handlers in `resourceHandlers`
2. Calls `handler.has()` to check if resource exists and get instance count
3. For each instance, writes the resource header (signature, ID, name)
4. Calls `handler.write()` to serialize the resource data
5. Section is automatically padded to even byte boundary

**Sources:** [src/imageResources.ts:21-33]()

## ImageResources Interface

The `ImageResources` interface in the Psd data model contains optional fields for each resource type. The interface is defined as a TypeScript type with all fields optional:

```typescript
interface ImageResources {
    resolutionInfo?: { ... };
    thumbnail?: HTMLCanvasElement;
    thumbnailRaw?: { width, height, data };
    xmpMetadata?: string;
    layerComps?: { ... };
    timelineInformation?: { ... };
    animations?: { ... };
    // ... 30+ more optional fields
}
```

This design allows documents to include any subset of resources. Missing fields indicate the resource is not present in the file.

**Sources:** [src/psd.ts:1524-1706]()

## Writing Custom Handlers

To add support for a new resource type:

1. Define the resource ID (4-digit hex number)
2. Extend the `ImageResources` interface with the new field
3. Implement the `has` function to check for field existence
4. Implement the `read` function to parse binary data
5. Implement the `write` function to serialize data
6. Register the handler using `addHandler()`

For resources with complex nested structures, use `readVersionAndDescriptor` and `writeVersionAndDescriptor` from the descriptor module. See [Descriptor System](#7) for details on descriptor serialization.

**Sources:** [src/imageResources.ts:24-33]()

---

