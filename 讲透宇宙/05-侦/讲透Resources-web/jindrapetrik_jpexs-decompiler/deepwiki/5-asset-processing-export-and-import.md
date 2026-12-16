<!-- source: DeepWiki mcp.deepwiki.com · repo jindrapetrik/jpexs-decompiler · page 5 Asset Processing, Export and Import · fetched 2026-11-16 -->

# Asset Processing, Export and Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/BinaryDataExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/BinaryDataExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/Font4Exporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/Font4Exporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FontExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FontExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FrameExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FrameExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ImageExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ImageExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/MorphShapeExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/MorphShapeExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/MovieExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/MovieExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ShapeExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ShapeExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/SoundExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/SoundExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/TextExporter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/TextExporter.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBinaryDataTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBinaryDataTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/CharacterTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/CharacterTag.java)

</details>



This section provides an overview of the asset processing, export, and import subsystem in JPEXS Free Flash Decompiler. The architecture bridges raw SWF tag data and external file formats, enabling round-trip editing, media extraction, and project conversion.

```mermaid
graph TB
    subgraph "SWF File Core"
        SWF["SWF Container & Tags"]
    end
    
    subgraph "Export Subsystem"
        MediaExport["Media Export System (5.1)<br/>Frame, Shape, Image, Sound, Font, Text"]
        FLAExport["FLA/XFL & IDE Export (5.2)<br/>XFLConverter, FlashDevelop/IntelliJ"]
        ScriptExport["Script Export & Import (5.3)<br/>AS2/AS3 Exporters, Replacers"]
    end
    
    subgraph "Import Subsystem"
        AssetImports["Asset Importers (5.4)<br/>SVG, Shape, Image, Sound, Morph"]
        OtherFormats["XML, AMF & Other Formats (5.5)<br/>SWF<->XML, SOL, Iggy"]
    end
    
    SWF --> MediaExport
    SWF --> FLAExport
    SWF --> ScriptExport
    
    AssetImports --> SWF
    OtherFormats --> SWF
```
Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FrameExporter.java:117-156](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ShapeExporter.java:74-110]()

## 5.1 Media Export System

The media export subsystem converts individual timeline frames, vector shapes, morph shapes, raster images, audio streams, fonts, text blocks, and binary data into standard formats such as PNG, JPEG, BMP, WEBP, SVG, PDF, TTF, WOFF, WAV, MP3, and FLV. Exporters like `FrameExporter`, `ShapeExporter`, `ImageExporter`, `SoundExporter`, and `TextExporter` manage rendering, scale transformations, and batch output through robust retry tasks and event listeners.

For detailed information, see [Media Export System](#5.1).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/FrameExporter.java:117-156](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ShapeExporter.java:74-110](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ImageExporter.java:58-94](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/SoundExporter.java:65-86](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/TextExporter.java:49-108]()

## 5.2 FLA/XFL Export and IDE Project Export

Flash movies can be exported into rich authoring structures such as Adobe Flash FLA/XFL project formats via `XFLConverter`, which handles shape fixing and asset referencing pipelines. Additionally, complete SWF contents can be exported into external IDE build configurations including FlashDevelop, IntelliJ IDEA, and VSCode projects, as well as standalone SWC libraries and executable project files.

For detailed information, see [FLA/XFL Export and IDE Project Export](#5.2).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/CharacterTag.java:48-126]()

## 5.3 Script Export and Import

ActionScript 2 and ActionScript 3 scripts can be extracted, parsed for dependencies, and exported into readable `.as` source text files. Conversely, the script import and replacement framework allows developers to modify source code, compile it using embedded parsers or external compilers like Flex/mxmlc, and re-inject modified ABC blocks or AVM1 action records back into the SWF container.

For detailed information, see [Script Export and Import](#5.3).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBinaryDataTag.java:54-126]()

## 5.4 Asset Importers

External assets can be imported back into SWF containers using specialized importer utilities. The SVG importer handles path parsing and style mapping to generate vector shapes (`ShapeTag`), while image, sprite, and sound importers convert external bitmap files, audio tracks, and morph shapes into valid SWF character tags with proper geometry and matrix transformations.

For detailed information, see [Asset Importers](#5.4).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ShapeExporter.java:74-110](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/exporters/ImageExporter.java:58-94]()

## 5.5 XML, AMF and Other Formats

Beyond standard media and scripts, the decompiler supports round-trip translation between SWF files and structured XML representations. It also includes support for parsing AMF0/AMF3 data streams, editing local shared objects (`.sol` files), and converting proprietary binary structures such as the Scaleform Iggy file format.

For detailed information, see [XML, AMF and Other Formats](#5.5).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBinaryDataTag.java:54-159]()

---

