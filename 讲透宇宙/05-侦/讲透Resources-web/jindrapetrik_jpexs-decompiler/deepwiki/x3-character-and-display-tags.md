<!-- source: DeepWiki mcp.deepwiki.com · repo jindrapetrik/jpexs-decompiler · extra page Character and Display Tags · fetched 2026-11-16 -->

# Character and Display Tags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsJPEG2Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsJPEG2Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsJPEG3Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsJPEG3Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsJPEG4Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsJPEG4Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsLossless2Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsLossless2Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsLosslessTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsLosslessTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButton2Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButton2Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButtonTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButtonTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineMorphShape2Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineMorphShape2Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineMorphShapeTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineMorphShapeTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineSceneAndFrameLabelDataTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineSceneAndFrameLabelDataTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineVideoStreamTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineVideoStreamTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DoActionTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DoActionTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DoInitActionTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DoInitActionTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/ExportAssetsTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/ExportAssetsTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/ImportAssets2Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/ImportAssets2Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/ImportAssetsTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/ImportAssetsTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/SymbolClassTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/SymbolClassTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/ASMSource.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/ASMSource.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/ButtonAction.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/base/ButtonAction.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/AbstractGfxImageTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/AbstractGfxImageTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalGradient.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalGradient.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalImage.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalImage.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalImage2.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalImage2.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineGradientMap.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineGradientMap.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineSubImage.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineSubImage.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/ExporterInfo.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/ExporterInfo.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/FontTextureInfo.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/FontTextureInfo.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/BUTTONCONDACTION.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/BUTTONCONDACTION.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/CLIPACTIONRECORD.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/CLIPACTIONRECORD.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/annotations/DottedIdentifier.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/annotations/DottedIdentifier.java)
- [src/com/jpexs/decompiler/flash/gui/PathResolvingDialog.java](src/com/jpexs/decompiler/flash/gui/PathResolvingDialog.java)
- [src/com/jpexs/decompiler/flash/gui/locales/PathResolvingDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/PathResolvingDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/PathResolvingDialog_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/PathResolvingDialog_cs.properties)

</details>



The purpose and scope of this section cover the detailed reference and technical implementation of **Character Tags** (reusable asset definitions such as shapes, morph shapes, sprites, buttons, bitmaps, video streams, and sounds), **Display/Timeline Tags** (display list manipulations via place and remove object tags), and **Scaleform (GFX) Extension Tags** within the `ffdec_lib` core architecture.

---

## 1. Character Tag Hierarchy and Asset Definitions

SWF files organize reusable assets as "characters," each identified by a unique 16-bit integer (`characterID`). In `ffdec_lib`, these asset definitions extend base classes like `CharacterTag`, `DrawableTag`, `ImageTag`, and `ButtonTag`.

### Button Tags
Buttons support state records (`BUTTONRECORD`) and conditional actions (`BUTTONCONDACTION` or action bytes). 
- `DefineButtonTag`: Defines basic button characters (`ID = 7`), reading shape records and simple action blocks [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButtonTag.java:55-121]().
- `DefineButton2Tag`: Extends button capabilities (`ID = 34`) to support menu tracking (`trackAsMenu`) and multi-state event action transitions (`BUTTONCONDACTION`) [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButton2Tag.java:53-143]().

```mermaid
Title: "Character Tag Hierarchy"
graph TD
  Tag["Tag"] --> CharacterTag["CharacterTag"]
  CharacterTag --> ImageTag["ImageTag"]
  CharacterTag --> ButtonTag["ButtonTag"]
  CharacterTag --> DrawableTag["DrawableTag"]
  ImageTag --> DefineBitsJPEG3Tag["DefineBitsJPEG3Tag"]
  ImageTag --> DefineBitsJPEG4Tag["DefineBitsJPEG4Tag"]
  ImageTag --> DefineBitsLossless2Tag["DefineBitsLossless2Tag"]
  ButtonTag --> DefineButtonTag["DefineButtonTag"]
  ButtonTag --> DefineButton2Tag["DefineButton2Tag"]
  DrawableTag --> DefineVideoStreamTag["DefineVideoStreamTag"]
```
*Sources: `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButtonTag.java`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButton2Tag.java`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineVideoStreamTag.java`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsJPEG3Tag.java`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsLossless2Tag.java`*

### Video Streams
- `DefineVideoStreamTag`: Defines a video stream character (`ID = 60`) supporting codecs such as Sorenson H.263, Screen Video, On2 VP6, and AVC. It implements `DrawableTag`, `BoundedTag`, and `Timelined`, managing frame extraction through `SimpleMediaPlayer` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineVideoStreamTag.java:80-124]().

### Image Tags
Bitmap assets are handled via a hierarchy extending `ImageTag`:
- `DefineBitsJPEG3Tag`: Contains JPEG image data with a separate zlib-compressed alpha channel (`ID = 35`) [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsJPEG3Tag.java:52-122]().
- `DefineBitsJPEG4Tag`: Adds a deblocking filter parameter to JPEG images with alpha (`ID = 90`) [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsJPEG4Tag.java:52-122]().
- `DefineBitsLossless2Tag`: Stores 8-bit colormapped or 32-bit ARGB lossless compressed image data with opacity (`ID = 36`) [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsLossless2Tag.java:52-141]().

Sources:
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButtonTag.java`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButton2Tag.java`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineVideoStreamTag.java`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsJPEG3Tag.java`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsJPEG4Tag`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineBitsLossless2Tag.java`

---

## 2. Parsing Data Flow for Complex Tags

When SWF streams are parsed, `SWFInputStream` delegates record parsing to specific tag constructors and auxiliary structures like `BUTTONCONDACTION` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/BUTTONCONDACTION.java:98-114]() and `CLIPACTIONRECORD` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/CLIPACTIONRECORD.java:223-235]().

```mermaid
Title: "Parsing Data Flow for Complex Tags"
graph TD
  SWFInputStream["SWFInputStream"] -->|reads tag header and ID| TagFactory["Tag Parser"]
  TagFactory -->|instantiates| DefineButton2Tag["DefineButton2Tag"]
  TagFactory -->|instantiates| DefineVideoStreamTag["DefineVideoStreamTag"]
  DefineButton2Tag -->|reads BUTTONRECORD list| BUTTONRECORD["BUTTONRECORD"]
  DefineButton2Tag -->|reads BUTTONCONDACTION list| BUTTONCONDACTION["BUTTONCONDACTION"]
  BUTTONCONDACTION -->|reads action bytes| ByteArrayRange["ByteArrayRange"]
```
*Sources: `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFInputStream.java`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButton2Tag.java`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/BUTTONCONDACTION.java`, `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/CLIPACTIONRECORD.java`*

Sources:
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFInputStream.java`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/BUTTONCONDACTION.java`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/CLIPACTIONRECORD.java`

---

## 3. Scaleform (GFX) Extension Tags

Scaleform-specific extensions introduce external asset references, textures, and UI rendering hints for game development integration:
- `DefineExternalImage`: Links an external image file format (`ID = 1001`) with export names and target dimensions [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalImage.java:43-85]().
- `DefineExternalImage2`: Extends external image definition (`ID = 1009`) with ID type specification and bitmap formatting options [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalImage2.java:45-91]().

Sources:
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalImage.java`
- `libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineExternalImage2.java`

---

