<!-- source: DeepWiki mcp.deepwiki.com · repo Perfare/AssetStudio · page 4 Asset Classes · fetched 2026-11-16 -->

# Asset Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudio/Classes/AnimationClip.cs](AssetStudio/Classes/AnimationClip.cs)
- [AssetStudio/Classes/AudioClip.cs](AssetStudio/Classes/AudioClip.cs)
- [AssetStudio/Classes/Avatar.cs](AssetStudio/Classes/Avatar.cs)
- [AssetStudio/Classes/GameObject.cs](AssetStudio/Classes/GameObject.cs)
- [AssetStudio/Classes/Material.cs](AssetStudio/Classes/Material.cs)
- [AssetStudio/Classes/Mesh.cs](AssetStudio/Classes/Mesh.cs)
- [AssetStudio/Classes/MovieTexture.cs](AssetStudio/Classes/MovieTexture.cs)
- [AssetStudio/Classes/Renderer.cs](AssetStudio/Classes/Renderer.cs)
- [AssetStudio/Classes/Shader.cs](AssetStudio/Classes/Shader.cs)
- [AssetStudio/Classes/Sprite.cs](AssetStudio/Classes/Sprite.cs)
- [AssetStudio/Classes/SpriteAtlas.cs](AssetStudio/Classes/SpriteAtlas.cs)
- [AssetStudio/Classes/TextAsset.cs](AssetStudio/Classes/TextAsset.cs)
- [AssetStudio/Classes/Texture.cs](AssetStudio/Classes/Texture.cs)
- [AssetStudio/Classes/Texture2D.cs](AssetStudio/Classes/Texture2D.cs)
- [AssetStudio/Classes/Transform.cs](AssetStudio/Classes/Transform.cs)
- [AssetStudio/Classes/VideoClip.cs](AssetStudio/Classes/VideoClip.cs)
- [AssetStudio/Extensions/BinaryReaderExtensions.cs](AssetStudio/Extensions/BinaryReaderExtensions.cs)
- [AssetStudio/ResourceReader.cs](AssetStudio/ResourceReader.cs)
- [AssetStudioUtility/AudioClipConverter.cs](AssetStudioUtility/AudioClipConverter.cs)
- [AssetStudioUtility/ShaderConverter.cs](AssetStudioUtility/ShaderConverter.cs)
- [AssetStudioUtility/SpriteHelper.cs](AssetStudioUtility/SpriteHelper.cs)

</details>



## Purpose and Scope

This page documents the core asset classes in AssetStudio that represent different Unity asset types. These classes define the structure and format of the deserialized data from Unity asset files. Each asset class corresponds to a specific asset type in Unity (such as textures, meshes, animations) and provides mechanisms to read, interpret, and access the asset data.

For information about loading and processing these assets from files, see [Asset Loading System](#3). For details on how assets are converted to standard formats for export, see [Asset Conversion System](#5).

## Class Hierarchy

The AssetStudio asset classes follow a hierarchical inheritance structure that mirrors Unity's own asset organization:

```mermaid
classDiagram
    class Object {
        +string m_Name
        +Object(ObjectReader reader)
    }
    class NamedObject {
        +NamedObject(ObjectReader reader)
    }
    class EditorExtension {
        +EditorExtension(ObjectReader reader)
    }
    class Component {
        +PPtr~GameObject~ m_GameObject
        +Component(ObjectReader reader)
    }
    class Behaviour {
        +bool m_Enabled
        +Behaviour(ObjectReader reader)
    }
    
    Object <|-- NamedObject
    Object <|-- EditorExtension
    EditorExtension <|-- Component
    Component <|-- Behaviour
    
    NamedObject <|-- Texture
    NamedObject <|-- Mesh
    NamedObject <|-- AnimationClip
    NamedObject <|-- Shader
    NamedObject <|-- TextAsset
    NamedObject <|-- AudioClip
    
    Texture <|-- Texture2D
    Texture <|-- MovieTexture
    
    EditorExtension <|-- GameObject
    
    Component <|-- Transform
    Component <|-- Renderer
    
    Renderer <|-- MeshRenderer
    Renderer <|-- SkinnedMeshRenderer
```

All asset classes ultimately derive from a base `Object` class. The primary branches include:

- `NamedObject`: Base class for most content assets (textures, meshes, audio)
- `EditorExtension`: Base class for scene structure elements (GameObjects)
- `Component`: Base class for components that can be attached to GameObjects

Sources: [AssetStudio/Classes/Mesh.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Mesh.cs), [AssetStudio/Classes/Texture.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Texture.cs), [AssetStudio/Classes/GameObject.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/GameObject.cs)

## Common Asset Class Patterns

All asset classes in AssetStudio follow several common patterns:

1. **Versioned Reading**: Asset classes handle different Unity versions by conditionally reading different data structures based on the asset version.

2. **Object Reader Construction**: All asset classes take an `ObjectReader` in their constructor to read data from the binary asset file.

3. **Resource References**: Many assets use `ResourceReader` to handle external data (textures, audio data, mesh data).

4. **Cross-References**: Assets reference other assets using `PPtr<T>` (Persistent Pointer) template.

```mermaid
sequenceDiagram
    participant AssetFile as "Asset File"
    participant ObjectReader as "ObjectReader"
    participant AssetClass as "Asset Class"
    participant ResourceReader as "ResourceReader"
    
    AssetFile->>ObjectReader: Create reader for object data
    ObjectReader->>AssetClass: Construct with reader
    AssetClass->>ObjectReader: Read version info
    AssetClass->>ObjectReader: Read properties based on version
    AssetClass->>ResourceReader: Request external resource data
    ResourceReader->>AssetFile: Read from main or external file
    ResourceReader->>AssetClass: Return resource data
```

Sources: [AssetStudio/Classes/Texture2D.cs:65-144](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Texture2D.cs), [AssetStudio/ResourceReader.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/ResourceReader.cs)

## Key Asset Types

### Visual Assets

#### Texture2D

Represents a 2D texture asset used for materials, sprites, and UI elements.

```mermaid
classDiagram
    class Texture2D {
        +int m_Width
        +int m_Height
        +TextureFormat m_TextureFormat
        +bool m_MipMap
        +int m_MipCount
        +GLTextureSettings m_TextureSettings
        +ResourceReader image_data
        +StreamingInfo m_StreamData
    }
    
    class StreamingInfo {
        +long offset
        +uint size
        +string path
    }
    
    class GLTextureSettings {
        +int m_FilterMode
        +int m_Aniso
        +float m_MipBias
        +int m_WrapMode
    }
    
    Texture2D --> StreamingInfo
    Texture2D --> GLTextureSettings
```

The `Texture2D` class handles various texture formats and compression types used by Unity. It can read from either embedded data or external resource files referenced by `StreamingInfo`.

Sources: [AssetStudio/Classes/Texture2D.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Texture2D.cs)

#### Mesh

Represents 3D geometry data with vertices, normals, UVs, and triangles.

```mermaid
classDiagram
    class Mesh {
        +SubMesh[] m_SubMeshes
        +BlendShapeData m_Shapes
        +Matrix4x4[] m_BindPose
        +int m_VertexCount
        +float[] m_Vertices
        +float[] m_Normals
        +float[] m_UV0, m_UV1, m_UV2, m_UV3
        +float[] m_Tangents
        +List~uint~ m_Indices
        +ProcessData()
    }
    
    class SubMesh {
        +uint firstByte
        +uint indexCount
        +GfxPrimitiveType topology
        +uint triangleCount
    }
    
    class BlendShapeData {
        +BlendShapeVertex[] vertices
        +MeshBlendShape[] shapes
        +MeshBlendShapeChannel[] channels
    }
    
    Mesh --> SubMesh : "contains"
    Mesh --> BlendShapeData : "contains"
```

The `Mesh` class handles complex geometry data including support for:
- Multiple submeshes with different material assignments
- Vertex formats for different Unity versions
- Blend shapes for facial animations and deformations
- Bone weights for skinned meshes

Sources: [AssetStudio/Classes/Mesh.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Mesh.cs)

#### Sprite

Represents 2D game elements that reference texture data with specific regions and properties.

```mermaid
classDiagram
    class Sprite {
        +Rectf m_Rect
        +Vector2 m_Offset
        +Vector4 m_Border
        +float m_PixelsToUnits
        +Vector2 m_Pivot
        +PPtr~SpriteAtlas~ m_SpriteAtlas
        +SpriteRenderData m_RD
    }
    
    class SpriteRenderData {
        +PPtr~Texture2D~ texture
        +PPtr~Texture2D~ alphaTexture
        +Rectf textureRect
        +Vector2 textureRectOffset
        +SpriteSettings settingsRaw
    }
    
    class SpriteAtlas {
        +PPtr~Sprite~[] m_PackedSprites
        +Dictionary~KeyValuePair~Guid,long~,SpriteAtlasData~ m_RenderDataMap
    }
    
    Sprite --> SpriteRenderData : "contains"
    Sprite --> SpriteAtlas : "references"
    SpriteRenderData --> "Texture2D" : "references"
```

Sprites may be individual or part of a sprite atlas. The `SpriteHelper` class provides functionality to extract sprite images from texture data.

Sources: [AssetStudio/Classes/Sprite.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Sprite.cs), [AssetStudio/Classes/SpriteAtlas.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/SpriteAtlas.cs), [AssetStudioUtility/SpriteHelper.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudioUtility/SpriteHelper.cs)

### Audio Assets

#### AudioClip

Represents sound data that may be compressed in various formats.

```mermaid
classDiagram
    class AudioClip {
        +int m_Format
        +FMODSoundType m_Type
        +AudioCompressionFormat m_CompressionFormat
        +int m_Frequency
        +int m_Channels
        +float m_Length
        +string m_Source
        +ResourceReader m_AudioData
    }
    
    class AudioClipConverter {
        +AudioClip m_AudioClip
        +byte[] ConvertToWav()
        +string GetExtensionName()
        +bool IsSupport
    }
    
    AudioClipConverter --> AudioClip : "converts"
```

The `AudioClip` class supports various audio formats and compression types, with the `AudioClipConverter` providing functionality to convert to standard formats like WAV.

Sources: [AssetStudio/Classes/AudioClip.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/AudioClip.cs), [AssetStudioUtility/AudioClipConverter.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudioUtility/AudioClipConverter.cs)

### Shader Assets

#### Shader

Represents GPU programs used for rendering materials with complex properties.

```mermaid
classDiagram
    class Shader {
        +byte[] m_Script
        +SerializedShader m_ParsedForm
        +byte[] compressedBlob
        +byte[] m_SubProgramBlob
        +ShaderCompilerPlatform[] platforms
    }
    
    class SerializedShader {
        +string m_Name
        +SerializedProperties m_PropInfo
        +SerializedSubShader[] m_SubShaders
        +string m_FallbackName
    }
    
    class SerializedSubProgram {
        +uint m_BlobIndex
        +ParserBindChannels m_Channels
        +ShaderGpuProgramType m_GpuProgramType
    }
    
    class ShaderConverter {
        +string Convert(Shader shader)
    }
    
    Shader --> SerializedShader : "contains"
    SerializedShader --> "SerializedSubShader[]" : "contains"
    "SerializedSubShader[]" --> "SerializedSubProgram[]" : "contains"
    ShaderConverter --> Shader : "converts"
```

The `Shader` class represents complex rendering programs with multiple sub-shaders and variants. The `ShaderConverter` provides functionality to convert Unity shader bytecode to human-readable shader code.

Sources: [AssetStudio/Classes/Shader.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Shader.cs), [AssetStudioUtility/ShaderConverter.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudioUtility/ShaderConverter.cs)

### Animation Assets

#### AnimationClip

Represents keyframe-based animations for properties of game objects.

```mermaid
classDiagram
    class AnimationClip {
        +AnimationType m_AnimationType
        +bool m_Legacy
        +QuaternionCurve[] m_RotationCurves
        +Vector3Curve[] m_PositionCurves
        +Vector3Curve[] m_ScaleCurves
        +FloatCurve[] m_FloatCurves
        +PPtrCurve[] m_PPtrCurves
        +AnimationClipBindingConstant m_ClipBindingConstant
        +AnimationEvent[] m_Events
    }
    
    class AnimationCurve~T~ {
        +Keyframe~T~[] m_Curve
        +int m_PreInfinity
        +int m_PostInfinity
    }
    
    class Keyframe~T~ {
        +float time
        +T value
        +T inSlope
        +T outSlope
    }
    
    class CompressedAnimationCurve {
        +string m_Path
        +PackedIntVector m_Times
        +PackedQuatVector m_Values
        +PackedFloatVector m_Slopes
    }
    
    AnimationClip --> "AnimationCurve~Vector3~[]" : "contains position curves"
    AnimationClip --> "AnimationCurve~Quaternion~[]" : "contains rotation curves"
    AnimationClip --> "CompressedAnimationCurve[]" : "contains compressed curves"
    "AnimationCurve~T~" --> "Keyframe~T~[]" : "contains"
```

The `AnimationClip` class supports various animation types and formats, including legacy and generic animations, humanoid animations, and compressed animations.

Sources: [AssetStudio/Classes/AnimationClip.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/AnimationClip.cs)

### Scene Structure Assets

#### GameObject

Represents objects in a Unity scene that can have components attached.

```mermaid
classDiagram
    class GameObject {
        +PPtr~Component~[] m_Components
        +string m_Name
        +Transform m_Transform
    }
    
    class Transform {
        +Quaternion m_LocalRotation
        +Vector3 m_LocalPosition
        +Vector3 m_LocalScale
        +PPtr~Transform~[] m_Children
        +PPtr~Transform~ m_Father
    }
    
    class Renderer {
        +PPtr~Material~[] m_Materials
        +StaticBatchInfo m_StaticBatchInfo
    }
    
    class MeshRenderer {
    }
    
    class MeshFilter {
        +PPtr~Mesh~ m_Mesh
    }
    
    GameObject --> "Transform" : "has component"
    GameObject --> "Renderer" : "has component"
    GameObject --> "MeshFilter" : "has component"
    Renderer <|-- MeshRenderer
```

The `GameObject` class represents Unity scene objects with a hierarchy defined by `Transform` components. Various components like `MeshRenderer` and `MeshFilter` provide functionality to the GameObject.

Sources: [AssetStudio/Classes/GameObject.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/GameObject.cs), [AssetStudio/Classes/Transform.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Transform.cs), [AssetStudio/Classes/Renderer.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Renderer.cs)

## Cross-References Between Asset Types

The asset classes in AssetStudio form a complex network of relationships that reflect how Unity's assets reference each other:

```mermaid
graph TB
    GameObject --> |"has"| Transform
    GameObject --> |"has"| MeshFilter
    GameObject --> |"has"| MeshRenderer
    
    MeshFilter --> |"references"| Mesh
    
    MeshRenderer --> |"references"| Material
    
    Material --> |"references"| Shader
    Material --> |"references"| Texture2D
    
    Sprite --> |"references"| Texture2D
    Sprite --> |"may be in"| SpriteAtlas
    
    AnimationClip --> |"animates"| GameObject
    AnimationClip --> |"may reference"| Sprite
    
    AudioSource --> |"references"| AudioClip
```

This network of references is managed through `PPtr<T>` objects, which are persistent pointers that can resolve to actual objects during asset loading.

Sources: [AssetStudio/Classes/GameObject.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/GameObject.cs), [AssetStudio/Classes/Material.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Material.cs)

## Version Handling

A key feature of the asset classes is their ability to handle different Unity versions. Most classes contain version-specific reading logic:

```
if (version[0] >= 2018) // Unity 2018 and newer
{
    // Read newer format
}
else if (version[0] >= 5) // Unity 5.x
{
    // Read Unity 5 format
}
else
{
    // Read legacy format
}
```

This allows AssetStudio to support a wide range of Unity versions from older projects to the latest releases.

Sources: [AssetStudio/Classes/Mesh.cs:476-680](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Mesh.cs), [AssetStudio/Classes/Texture2D.cs:65-144](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Texture2D.cs)

## Resource Management

Many asset types contain both embedded data and references to external resources. The `ResourceReader` class handles accessing this data:

```mermaid
classDiagram
    class ResourceReader {
        +string path
        +SerializedFile assetsFile
        +long offset
        +long size
        +byte[] GetData()
        +void WriteData(string path)
    }
    
    class Texture2D {
        +ResourceReader image_data
        +StreamingInfo m_StreamData
    }
    
    class AudioClip {
        +ResourceReader m_AudioData
        +string m_Source
    }
    
    ResourceReader <-- Texture2D : "uses"
    ResourceReader <-- AudioClip : "uses"
```

The `ResourceReader` can read data from:
1. The main asset file (embedded data)
2. External resource files (referenced by path)
3. Split files (for large assets)

Sources: [AssetStudio/ResourceReader.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/ResourceReader.cs), [AssetStudio/Classes/Texture2D.cs:134-143](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Texture2D.cs), [AssetStudio/Classes/AudioClip.cs:82-91](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/AudioClip.cs)

## Common Data Structures

Several common data structures are used across multiple asset classes:

### Vector and Matrix Types

- `Vector2`, `Vector3`, `Vector4`: Store coordinate data
- `Matrix4x4`: Used for transformations
- `Quaternion`: Used for rotations

### Binary Data Readers

- `BinaryReaderExtensions`: Provides methods to read common data types
- Custom methods for reading arrays, aligned strings, and structures

### Serialized Data Types

- `PackedFloatVector` and `PackedIntVector`: Compressed numeric data
- `SerializedProperties`: Shader and material properties

Sources: [AssetStudio/Extensions/BinaryReaderExtensions.cs](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Extensions/BinaryReaderExtensions.cs), [AssetStudio/Classes/AnimationClip.cs:72-176](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/AnimationClip.cs)

---

