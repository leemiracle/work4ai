<!-- source: DeepWiki mcp.deepwiki.com · repo Agamnentzar/ag-psd · page 13 File Format Reference · fetched 2026-11-16 -->

# File Format Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/additionalInfo.ts](src/additionalInfo.ts)
- [src/psdReader.ts](src/psdReader.ts)
- [src/psdWriter.ts](src/psdWriter.ts)

</details>



This document describes the binary structure and layout of Adobe Photoshop Document (PSD) files as processed by the ag-psd library. It covers the low-level file format details, binary encoding, and how different sections map to the codebase components.

For information about the JavaScript object structure returned by `readPsd()`, see [Data Structures](#4.3). For details about reading and writing PSD files, see [Reading PSD Files](#4.1) and [Writing PSD Files](#4.2).

## PSD File Structure Overview

PSD files follow a structured binary format with five main sections that are processed sequentially by the library's reading and writing systems.

```mermaid
graph TD
    PSDFile["PSD Binary File"] --> Header["File Header<br/>26 bytes"]
    Header --> ColorMode["Color Mode Data Section<br/>Variable length"]
    ColorMode --> Resources["Image Resources Section<br/>Variable length"] 
    Resources --> LayerInfo["Layer and Mask Information<br/>Variable length"]
    LayerInfo --> ImageData["Image Data Section<br/>Variable length"]
    
    Header --> PsdReader["PsdReader.readPsd()"]
    ColorMode --> PsdReader
    Resources --> ResourceHandlers["Image Resource Handlers"]
    LayerInfo --> InfoHandlers["Additional Info Handlers"]
    ImageData --> CanvasCreation["Canvas/ImageData Creation"]
    
    PsdReader --> PsdObject["Psd Object Structure"]
    ResourceHandlers --> PsdObject
    InfoHandlers --> PsdObject
    CanvasCreation --> PsdObject
```

Sources: [src/psd-reader.ts](), [src/psd-writer.ts](), [README_PSD.md:7-21]()

## File Header Structure

The PSD file header is exactly 26 bytes and contains essential file metadata. This header is processed first by the reader to determine how to parse the rest of the file.

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0 | 4 | Signature | Always "8BPS" |
| 4 | 2 | Version | 1 for PSD, 2 for PSB |
| 6 | 6 | Reserved | Must be zero |
| 12 | 2 | Channels | Number of color channels (1-56) |
| 14 | 4 | Height | Image height in pixels |
| 18 | 4 | Width | Image width in pixels |
| 22 | 2 | Depth | Bits per channel (1, 8, 16, 32) |
| 24 | 2 | Color Mode | Color mode enumeration |

### File Header Processing

```mermaid
graph LR
    BinaryHeader["Binary Header<br/>26 bytes"] --> readPsdHeader["readPsdHeader()"]
    readPsdHeader --> HeaderValidation["Signature Validation<br/>'8BPS' check"]
    HeaderValidation --> VersionCheck["Version Check<br/>PSD vs PSB"]
    VersionCheck --> PsdInfo["Psd Object<br/>width, height, channels<br/>bitsPerChannel, colorMode"]
    
    HeaderValidation --> Error1["Throw 'Invalid signature'"]
    VersionCheck --> Error2["Throw 'Unsupported version'"]
```

The color mode field uses these enumerated values:
- 0: Bitmap
- 1: Grayscale  
- 2: Indexed
- 3: RGB
- 4: CMYK
- 7: Multichannel
- 8: Duotone
- 9: Lab

Sources: [src/psd-reader.ts](), [src/psd.ts](), [README_PSD.md:34-48]()

## Color Mode Data Section

This section contains color palette data for indexed color images. For most RGB documents, this section is empty (length = 0).

```mermaid
graph TD
    ColorModeSection["Color Mode Data"] --> LengthField["Length Field<br/>4 bytes"]
    LengthField --> ColorData["Color Data<br/>Variable length"]
    
    ColorData --> IndexedColors["Indexed Color Palette<br/>768 bytes (256×3)"]
    ColorData --> DuotoneData["Duotone Specification<br/>Variable length"]
    ColorData --> EmptyData["Empty<br/>(RGB/CMYK/Lab)"]
    
    LengthField --> SkipSection["Skip if length = 0"]
```

Sources: [src/psd-reader.ts](), [src/psd-writer.ts]()

## Image Resources Section

The Image Resources section contains document-wide metadata and settings. Each resource has a standardized structure with type-specific data.

### Resource Structure

```mermaid
graph TD
    ResourceSection["Image Resources"] --> ResourceCount["Multiple Resources"]
    ResourceCount --> Resource["Individual Resource"]
    
    Resource --> Signature["Signature<br/>'8BIM' (4 bytes)"]
    Signature --> ResourceID["Resource ID<br/>2 bytes"]
    ResourceID --> ResourceName["Pascal String Name<br/>Variable length"]
    ResourceName --> DataLength["Data Length<br/>4 bytes"]
    DataLength --> ResourceData["Resource Data<br/>Variable length"]
    
    ResourceData --> Thumbnail["1036: Thumbnail"]
    ResourceData --> VersionInfo["1057: Version Info"]
    ResourceData --> XMP["1060: XMP Metadata"]
    ResourceData --> Resolution["1005: Resolution Info"]
    ResourceData --> PrintInfo["1082: Print Information"]
```

### Key Resource Types

| ID | Name | Handler Function | Description |
|----|------|------------------|-------------|
| 1005 | ResolutionInfo | `readResolutionInfo` | Print resolution settings |
| 1036 | Thumbnail | `readThumbnail` | Document thumbnail image |
| 1057 | VersionInfo | `readVersionInfo` | Photoshop version information |
| 1060 | XmpMetadata | `readXmpMetadata` | XMP metadata as XML |
| 1069 | LayerSelectionIds | `readLayerSelectionIds` | Selected layer IDs |
| 1082 | PrintInformation | `readPrintInformation` | Print settings |

Sources: [src/image-resources.ts](), [src/image-resource-handlers.ts](), [README_PSD.md:529-613]()

## Layer and Mask Information Section

This section contains all layer data, including image data, effects, text, and other layer-specific information. It's the most complex part of the PSD format.

### Layer Info Structure

```mermaid
graph TD
    LayerSection["Layer & Mask Info"] --> SectionLength["Section Length<br/>4 bytes"]
    SectionLength --> LayerInfo["Layer Info"]
    LayerInfo --> MaskInfo["Global Layer Mask Info"]
    MaskInfo --> AdditionalInfo["Additional Layer Information"]
    
    LayerInfo --> LayerCount["Layer Count<br/>2 bytes"]
    LayerCount --> LayerRecords["Layer Records<br/>Variable length each"]
    LayerRecords --> LayerImageData["Layer Image Data<br/>Variable length each"]
    
    LayerRecords --> LayerRecord["Individual Layer Record"]
    LayerRecord --> Bounds["Layer Bounds<br/>16 bytes (top,left,bottom,right)"]
    Bounds --> ChannelInfo["Channel Information<br/>6 bytes per channel"]
    ChannelInfo --> BlendMode["Blend Mode Signature<br/>'8BIM' + 4 byte mode"]
    BlendMode --> LayerFlags["Layer Flags<br/>1 byte"]
    LayerFlags --> LayerName["Layer Name<br/>Pascal string"]
    LayerName --> AdditionalData["Additional Layer Data<br/>Variable length"]
```

### Additional Layer Information

Each layer can contain multiple additional information blocks that define effects, text, vector data, and other features.

```mermaid
graph TD
    AdditionalData["Additional Layer Data"] --> InfoBlock["Info Block"]
    InfoBlock --> InfoSignature["Signature<br/>'8BIM' or '8B64'"]
    InfoSignature --> InfoKey["4-byte Key"]
    InfoKey --> InfoLength["Data Length<br/>4 bytes"]
    InfoLength --> InfoData["Block Data<br/>Variable length"]
    
    InfoData --> TextLayer["'TySh': Text Layer Data"]
    InfoData --> Effects["'lrFX': Layer Effects"]
    InfoData --> VectorMask["'vmsk': Vector Mask"]
    InfoData --> SmartObject["'SoLd': Smart Object"]
    InfoData --> Unicode["'luni': Unicode Name"]
    InfoData --> Adjustment["'brit'/'levl'/etc: Adjustments"]
    
    TextLayer --> EngineData["Engine Data Parser"]
    Effects --> DescriptorParser["Descriptor Parser"]
    VectorMask --> VectorParser["Vector Content Parser"]
```

The additional info system uses over 50 different handler types to process layer-specific data. Each handler is responsible for parsing and writing a specific type of layer information.

Sources: [src/additional-info.ts](), [src/additional-info-handlers.ts](), [README_PSD.md:126-528]()

## Binary Encoding Details

### Data Types and Encoding

PSD files use big-endian byte ordering for all multi-byte values. The library handles this conversion automatically.

| Type | Size | Description | Read Function |
|------|------|-------------|---------------|
| uint8 | 1 byte | Unsigned 8-bit integer | `readUint8` |
| uint16 | 2 bytes | Unsigned 16-bit integer | `readUint16` |
| uint32 | 4 bytes | Unsigned 32-bit integer | `readUint32` |
| int16 | 2 bytes | Signed 16-bit integer | `readInt16` |
| int32 | 4 bytes | Signed 32-bit integer | `readInt32` |
| float64 | 8 bytes | 64-bit floating point | `readFloat64` |
| Pascal String | Variable | Length byte + string data | `readPascalString` |
| Unicode String | Variable | Length + UTF-16 data | `readUnicodeString` |

### Descriptor System

Complex data structures in PSD files (like layer effects and text formatting) are encoded using Adobe's descriptor format. This is a binary serialization format that can represent nested objects, arrays, and various data types.

```mermaid
graph TD
    DescriptorData["Binary Descriptor Data"] --> DescriptorReader["readVersionAndDescriptor()"]
    DescriptorReader --> DescriptorObject["Structured Object"]
    
    DescriptorObject --> ObjectType["Object Type<br/>'Objc'"]
    DescriptorObject --> ReferenceType["Reference Type<br/>'obj '"]
    DescriptorObject --> ListType["List Type<br/>'VlLs'"]
    DescriptorObject --> ValueTypes["Value Types<br/>'long', 'doub', 'TEXT', etc."]
    
    DescriptorObject --> EffectsParser["parseEffects()"]
    DescriptorObject --> ColorParser["parseColor()"]
    DescriptorObject --> UnitsParser["parseUnitsValue()"]
    DescriptorObject --> GradientParser["parseGradient()"]
```

Sources: [src/descriptor.ts](), [src/descriptor-reader.ts](), [src/descriptor-writer.ts]()

## Image Data Compression

PSD files support several compression methods for image data:

| Method | Value | Description |
|--------|-------|-------------|
| Raw | 0 | Uncompressed data |
| RLE | 1 | Run-length encoding |
| ZIP | 2 | ZIP compression (deflate) |
| ZIP Prediction | 3 | ZIP with prediction |

```mermaid
graph TD
    ImageData["Layer Image Data"] --> CompressionType["Compression Method<br/>2 bytes"]
    CompressionType --> RawData["Raw Data<br/>Direct pixel values"]
    CompressionType --> RLEData["RLE Compressed<br/>Run-length encoded"]
    CompressionType --> ZipData["ZIP Compressed<br/>Deflate algorithm"]
    
    RawData --> PixelDecoding["Direct pixel reading"]
    RLEData --> RLEDecoder["RLE decompression"]
    ZipData --> ZipDecoder["ZIP decompression"]
    
    PixelDecoding --> CanvasCreation["Canvas/ImageData creation"]
    RLEDecoder --> CanvasCreation
    ZipDecoder --> CanvasCreation
```

Sources: [src/psd-reader.ts](), [src/compression.ts](), [src/image-data.ts]()

## PSB (Large Document) Format

PSB files use the same structure as PSD but with 64-bit length fields instead of 32-bit fields for sections that can exceed 2GB.

```mermaid
graph TD
    FormatDetection["File Header Version"] --> PSDFormat["Version 1: PSD"]
    FormatDetection --> PSBFormat["Version 2: PSB"]
    
    PSDFormat --> PSD32Bit["32-bit length fields<br/>2GB file limit"]
    PSBFormat --> PSB64Bit["64-bit length fields<br/>No practical limit"]
    
    PSD32Bit --> ReadFunction["readUint32()"]
    PSB64Bit --> ReadFunction64["readUint64()"]
```

The library automatically detects the format based on the version field in the header and uses the appropriate field sizes throughout the parsing process.

Sources: [src/psd-reader.ts](), [src/psd-writer.ts](), [README_PSD.md]()

---

