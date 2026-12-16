<!-- source: DeepWiki mcp.deepwiki.com · repo UnderminersTeam/UndertaleModTool · extra page Asset Models Reference · fetched 2026-11-16 -->

# Asset Models Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UndertaleModLib/Models/UndertaleAnimationCurve.cs](UndertaleModLib/Models/UndertaleAnimationCurve.cs)
- [UndertaleModLib/Models/UndertaleBackground.cs](UndertaleModLib/Models/UndertaleBackground.cs)
- [UndertaleModLib/Models/UndertaleEmbeddedAudio.cs](UndertaleModLib/Models/UndertaleEmbeddedAudio.cs)
- [UndertaleModLib/Models/UndertaleEmbeddedImage.cs](UndertaleModLib/Models/UndertaleEmbeddedImage.cs)
- [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs](UndertaleModLib/Models/UndertaleEmbeddedTexture.cs)
- [UndertaleModLib/Models/UndertaleExtension.cs](UndertaleModLib/Models/UndertaleExtension.cs)
- [UndertaleModLib/Models/UndertaleFeatureFlags.cs](UndertaleModLib/Models/UndertaleFeatureFlags.cs)
- [UndertaleModLib/Models/UndertaleFilterEffect.cs](UndertaleModLib/Models/UndertaleFilterEffect.cs)
- [UndertaleModLib/Models/UndertaleFont.cs](UndertaleModLib/Models/UndertaleFont.cs)
- [UndertaleModLib/Models/UndertaleFunction.cs](UndertaleModLib/Models/UndertaleFunction.cs)
- [UndertaleModLib/Models/UndertaleGameObject.cs](UndertaleModLib/Models/UndertaleGameObject.cs)
- [UndertaleModLib/Models/UndertaleGeneralInfo.cs](UndertaleModLib/Models/UndertaleGeneralInfo.cs)
- [UndertaleModLib/Models/UndertaleGlobalInit.cs](UndertaleModLib/Models/UndertaleGlobalInit.cs)
- [UndertaleModLib/Models/UndertaleParticleSystem.cs](UndertaleModLib/Models/UndertaleParticleSystem.cs)
- [UndertaleModLib/Models/UndertalePath.cs](UndertaleModLib/Models/UndertalePath.cs)
- [UndertaleModLib/Models/UndertaleRoom.cs](UndertaleModLib/Models/UndertaleRoom.cs)
- [UndertaleModLib/Models/UndertaleScript.cs](UndertaleModLib/Models/UndertaleScript.cs)
- [UndertaleModLib/Models/UndertaleShader.cs](UndertaleModLib/Models/UndertaleShader.cs)
- [UndertaleModLib/Models/UndertaleSound.cs](UndertaleModLib/Models/UndertaleSound.cs)
- [UndertaleModLib/Models/UndertaleSprite.cs](UndertaleModLib/Models/UndertaleSprite.cs)
- [UndertaleModLib/Models/UndertaleTextureGroupInfo.cs](UndertaleModLib/Models/UndertaleTextureGroupInfo.cs)
- [UndertaleModLib/Models/UndertaleTexturePageItem.cs](UndertaleModLib/Models/UndertaleTexturePageItem.cs)
- [UndertaleModLib/Models/UndertaleTimeline.cs](UndertaleModLib/Models/UndertaleTimeline.cs)
- [UndertaleModLib/Models/UndertaleVariable.cs](UndertaleModLib/Models/UndertaleVariable.cs)
- [UndertaleModLib/Util/GMImage.cs](UndertaleModLib/Util/GMImage.cs)
- [UndertaleModLib/Util/TextureWorker.cs](UndertaleModLib/Util/TextureWorker.cs)
- [UndertaleModTool/App.xaml](UndertaleModTool/App.xaml)
- [UndertaleModTool/Controls/TransparencyGridBrush.xaml](UndertaleModTool/Controls/TransparencyGridBrush.xaml)
- [UndertaleModTool/Editors/UndertaleBackgroundEditor.xaml](UndertaleModTool/Editors/UndertaleBackgroundEditor.xaml)
- [UndertaleModTool/Editors/UndertaleEmbeddedImageEditor.xaml](UndertaleModTool/Editors/UndertaleEmbeddedImageEditor.xaml)
- [UndertaleModTool/Editors/UndertaleEmbeddedImageEditor.xaml.cs](UndertaleModTool/Editors/UndertaleEmbeddedImageEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml](UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml)
- [UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml.cs](UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleExtensionEditor.xaml](UndertaleModTool/Editors/UndertaleExtensionEditor.xaml)
- [UndertaleModTool/Editors/UndertaleExtensionEditor.xaml.cs](UndertaleModTool/Editors/UndertaleExtensionEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleParticleSystemEditor.xaml](UndertaleModTool/Editors/UndertaleParticleSystemEditor.xaml)
- [UndertaleModTool/Editors/UndertaleParticleSystemEditor.xaml.cs](UndertaleModTool/Editors/UndertaleParticleSystemEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleParticleSystemEmitterEditor.xaml](UndertaleModTool/Editors/UndertaleParticleSystemEmitterEditor.xaml)
- [UndertaleModTool/Editors/UndertaleParticleSystemEmitterEditor.xaml.cs](UndertaleModTool/Editors/UndertaleParticleSystemEmitterEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleShaderEditor.xaml](UndertaleModTool/Editors/UndertaleShaderEditor.xaml)
- [UndertaleModTool/Editors/UndertaleShaderEditor.xaml.cs](UndertaleModTool/Editors/UndertaleShaderEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleTextureGroupInfoEditor.xaml](UndertaleModTool/Editors/UndertaleTextureGroupInfoEditor.xaml)
- [UndertaleModTool/Editors/UndertaleTextureGroupInfoEditor.xaml.cs](UndertaleModTool/Editors/UndertaleTextureGroupInfoEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleTimelineEditor.xaml](UndertaleModTool/Editors/UndertaleTimelineEditor.xaml)
- [UndertaleModTool/Editors/UndertaleTimelineEditor.xaml.cs](UndertaleModTool/Editors/UndertaleTimelineEditor.xaml.cs)
- [UndertaleModTool/Scripts/Technical Scripts/CopySpriteBgFont.csx](UndertaleModTool/Scripts/Technical Scripts/CopySpriteBgFont.csx)
- [UndertaleModTool/Scripts/Technical Scripts/CopySpriteBgFontInternal.csx](UndertaleModTool/Scripts/Technical Scripts/CopySpriteBgFontInternal.csx)

</details>



This page documents the C# model classes within `UndertaleModLib` that represent GameMaker Studio asset types. These models facilitate the serialization and deserialization of the GameMaker `FORM` chunk architecture into strongly-typed objects.

## Core Resource Interfaces

Most asset models inherit from a hierarchy of base classes that provide common functionality like naming and project integration.

*   **`UndertaleObject`**: The base interface for any serializable data structure in the library.
*   **`UndertaleResource`**: A resource that exists within a specific chunk of the data file.
*   **`UndertaleNamedResource`**: A resource that possesses an `UndertaleString Name` property [UndertaleModLib/Models/UndertaleRoom.cs:19-62]().
*   **`IProjectAsset`**: An interface allowing the resource to be exported/imported as part of a `ProjectContext` [UndertaleModLib/Models/UndertaleSprite.cs:23-217]().

### Asset Hierarchy Diagram

"Asset Hierarchy and Interface Implementation"
```mermaid
classDiagram
    class UndertaleObject {
        <<interface>>
        +Serialize(writer)
        +Unserialize(reader)
    }
    class UndertaleResource {
        <<interface>>
    }
    class UndertaleNamedResource {
        +UndertaleString Name
    }
    class IProjectAsset {
        <<interface>>
        +GenerateSerializableProjectAsset()
    }

    UndertaleObject <|-- UndertaleResource
    UndertaleResource <|-- UndertaleNamedResource
    UndertaleNamedResource <|-- UndertaleRoom
    UndertaleNamedResource <|-- UndertaleSprite
    UndertaleNamedResource <|-- UndertaleGameObject
    
    IProjectAsset <.. UndertaleRoom
    IProjectAsset <.. UndertaleSprite
    IProjectAsset <.. UndertaleGameObject
```
Sources: [UndertaleModLib/Models/UndertaleRoom.cs:19-20](), [UndertaleModLib/Models/UndertaleSprite.cs:23-23](), [UndertaleModLib/Models/UndertaleGameObject.cs:34-34]()

---

## Primary Asset Models

### Rooms (`UndertaleRoom`)
Rooms contain the layout of a game level, including instances, tiles, and backgrounds.
*   **Key Fields**: `Width`, `Height`, `Persistence`, and `CreationCodeId` [UndertaleModLib/Models/UndertaleRoom.cs:72-105]().
*   **Version Specifics**: GMS2+ uses `Layers` for organization, whereas GMS1 uses separate `Backgrounds` and `Tiles` lists [UndertaleModLib/Models/UndertaleRoom.cs:164-191]().
*   **Flags**: `RoomEntryFlags` handle features like `EnableViews` and version detection (`IsGMS2`, `IsGMS2_3`, `IsGM2024_13`) [UndertaleModLib/Models/UndertaleRoom.cs:25-57]().

### Sprites (`UndertaleSprite`)
Sprites represent visual assets and their collision properties.
*   **Frames**: Stored in `UndertaleSimpleList<TextureEntry> Textures` [UndertaleModLib/Models/UndertaleSprite.cs:135-135]().
*   **Collision**: Handled via `CollisionMasks` [UndertaleModLib/Models/UndertaleSprite.cs:140-140]().
*   **Special Types**: Supports Spine (skeletal animation) and YYSWF (vector) sprites [UndertaleModLib/Models/UndertaleSprite.cs:149-163]().
*   **Modern Features**: Includes `V2Sequence` (GMS 2.3+) and `V3NineSlice` [UndertaleModLib/Models/UndertaleSprite.cs:172-174]().

### Game Objects (`UndertaleGameObject`)
The logic entities of a GameMaker game.
*   **Hierarchy**: Uses `ParentId` for object inheritance [UndertaleModLib/Models/UndertaleGameObject.cs:78-78]().
*   **Events**: A nested list structure `Events` where the top-level index corresponds to `EventType` [UndertaleModLib/Models/UndertaleGameObject.cs:151-172]().
*   **Physics**: Extensive properties for the Box2D integration, including `Friction`, `Density`, and `PhysicsVertices` [UndertaleModLib/Models/UndertaleGameObject.cs:102-144]().

### Embedded Textures (`UndertaleEmbeddedTexture`)
Represents the raw texture pages (atlases) stored in the `TXTR` chunk.
*   **Serialization**: In GM 2022.3+, the `_textureBlockSize` is recorded to allow the runner to skip texture data [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs:102-108]().
*   **Data Flow**: The `TextureData` property contains the `GMImage`, which is processed by `TextureWorker` for UI display or export [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs:53-58](), [UndertaleModLib/Util/TextureWorker.cs:25-41]().

"Texture Data Lifecycle"
```mermaid
flowchart TD
    subgraph "Disk / Data File"
        A["TXTR Chunk Blob"]
    end
    
    subgraph "UndertaleModLib Model"
        B["UndertaleEmbeddedTexture"]
        C["TexData (_textureData)"]
        D["GMImage"]
    end
    
    subgraph "Utility Space"
        E["TextureWorker.GetEmbeddedTexture()"]
        F["MagickImage (Cached)"]
    end

    A -- "UnserializeBlob()" --> C
    B -- "contains" --> C
    C -- "contains" --> D
    D -- "GetMagickImage()" --> E
    E -- "returns" --> F
```
Sources: [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs:178-191](), [UndertaleModLib/Util/TextureWorker.cs:30-40]()

---

## Specialized Asset Types

### Fonts (`UndertaleFont`)
Fonts map character codes to specific regions on a texture page.
*   **Glyphs**: The `Glyph` class defines `SourceX`, `SourceY`, `SourceWidth`, and `SourceHeight` for each character [UndertaleModLib/Models/UndertaleFont.cs:120-146]().
*   **SDF Support**: Modern GameMaker versions include `SDFSpread` for Signed Distance Field rendering [UndertaleModLib/Models/UndertaleFont.cs:89-95]().

### Shaders (`UndertaleShader`)
Contains source code or compiled binaries for various graphics APIs.
*   **Language Support**: Includes fields for `GLSL_ES`, `GLSL`, `HLSL9`, and raw data for `HLSL11`, `PSSL` (PlayStation), and `Cg` (PSVita/PS3) [UndertaleModLib/Models/UndertaleShader.cs:64-136]().
*   **Attributes**: `VertexShaderAttributes` defines the inputs for the vertex shader stage [UndertaleModLib/Models/UndertaleShader.cs:139-141]().

### Animation Curves (`UndertaleAnimationCurve`)
Introduced in GMS 2.3, these define values changing over time.
*   **Channels**: A curve consists of multiple `Channels`, each with its own `CurveType` (Linear, Smooth, Bezier) [UndertaleModLib/Models/UndertaleAnimationCurve.cs:41-41](), [UndertaleModLib/Models/UndertaleAnimationCurve.cs:129-143]().
*   **Points**: Data points within a channel that define the curve's shape [UndertaleModLib/Models/UndertaleAnimationCurve.cs:161-161]().

### Extensions (`UndertaleExtension`)
External code integration (DLLs, JS, GML).
*   **Files**: An extension contains multiple `UndertaleExtensionFile` objects [UndertaleModLib/Models/UndertaleExtension.cs:203-203]().
*   **Functions**: Each file defines functions with specific `Arguments` and `RetType` (String or Double) [UndertaleModLib/Models/UndertaleExtension.cs:115-125]().

---

## Serialization Patterns

Asset models typically implement `Serialize` and `Unserialize` methods. A common pattern is version-gated reading:

```csharp
// Example from UndertaleFont.Glyph
public void Unserialize(UndertaleReader reader)
{
    Character = reader.ReadUInt16();
    // ... basic fields ...
    if (reader.undertaleData.IsVersionAtLeast(2024, 11))
        UnknownAlwaysZero = reader.ReadInt16();
    Kerning = reader.ReadUndertaleObject<UndertaleSimpleListShort<GlyphKerning>>();
}
```
Sources: [UndertaleModLib/Models/UndertaleFont.cs:187-199]()

### General Information (`UndertaleGeneralInfo`)
The `GEN8` chunk contains global metadata for the game.
*   **Flags**: `InfoFlags` control features like `Fullscreen`, `Interpolate`, and `SteamEnabled` [UndertaleModLib/Models/UndertaleGeneralInfo.cs:20-112]().
*   **Function Classifications**: A bitmask (`FunctionClassification`) defining which API categories the game uses (e.g., `Math`, `File`, `Networking`) [UndertaleModLib/Models/UndertaleGeneralInfo.cs:118-186]().

Sources:
- [UndertaleModLib/Models/UndertaleRoom.cs:19-191]()
- [UndertaleModLib/Models/UndertaleSprite.cs:23-174]()
- [UndertaleModLib/Models/UndertaleGameObject.cs:34-213]()
- [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs:53-191]()
- [UndertaleModLib/Util/TextureWorker.cs:25-41]()
- [UndertaleModLib/Models/UndertaleFont.cs:89-199]()
- [UndertaleModLib/Models/UndertaleShader.cs:64-141]()
- [UndertaleModLib/Models/UndertaleAnimationCurve.cs:41-161]()
- [UndertaleModLib/Models/UndertaleExtension.cs:115-203]()
- [UndertaleModLib/Models/UndertaleGeneralInfo.cs:20-186]()

---

