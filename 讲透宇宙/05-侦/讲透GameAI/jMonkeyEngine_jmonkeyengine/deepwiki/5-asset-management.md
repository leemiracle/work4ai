<!-- source: DeepWiki mcp.deepwiki.com · repo jMonkeyEngine/jmonkeyengine · page 5 Asset Management · fetched 2026-11-12 -->

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-android/src/main/java/com/jme3/texture/plugins/AndroidBufferImageLoader.java
- jme3-android/src/main/resources/com/jme3/asset/Android.cfg
- jme3-core/src/main/java/com/jme3/asset/AssetConfig.java
- jme3-core/src/main/java/com/jme3/asset/AssetManager.java
- jme3-core/src/main/java/com/jme3/asset/DesktopAssetManager.java
- jme3-core/src/main/java/com/jme3/asset/ImplHandler.java
- jme3-core/src/main/java/com/jme3/asset/StreamAssetInfo.java
- jme3-core/src/main/java/com/jme3/util/IntMap.java
- jme3-core/src/main/resources/com/jme3/asset/Desktop.cfg
- jme3-core/src/main/resources/com/jme3/asset/General.cfg
- jme3-examples/src/main/java/jme3test/asset/TestOnlineJar.java
- jme3-plugins/build.gradle
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/TextureWebpExtensionLoader.java
- jme3-plugins/src/main/java/com/jme3/texture/plugins/WebpImageLoader.java

</details>



The Asset Management system in jMonkeyEngine provides a centralized way to load, manage, and access game resources such as textures, models, audio files, and other assets. It handles file loading, format conversion, and caching, allowing developers to work with assets in a unified manner regardless of their source format.

## System Overview

The asset management system is built around a few core concepts:

- **AssetManager**: The central interface for all asset operations, coordinating locators, loaders, and cache [jme3-core/src/main/java/com/jme3/asset/AssetManager.java:53-88]()
- **AssetLoader**: Interface that format-specific loaders implement (e.g., `GltfLoader`, `TextureLoader`) [jme3-core/src/main/java/com/jme3/asset/AssetManager.java:70-77]()
- **AssetKey**: Base class for keys that specify loading parameters (e.g., `GltfModelKey`, `TextureKey`, `ModelKey`) [jme3-core/src/main/java/com/jme3/asset/AssetManager.java:79-81]()
- **AssetInfo**: Provides access to the asset stream, key, and manager during loading [jme3-core/src/main/java/com/jme3/asset/AssetManager.java:79-81]()
- **AssetLocator**: Resolves asset paths to actual file locations (file system, classpath, URL) [jme3-core/src/main/java/com/jme3/asset/AssetManager.java:57-66]()

Asset Manager Architecture

```mermaid
flowchart TD
    App["Application Code"] --> AM["AssetManager"]
    AM --> Cache["Asset Cache<br/>(Smart/Weak)"]
    AM --> Locators["AssetLocator<br/>ClasspathLocator<br/>FileLocator<br/>UrlLocator"]
    AM --> Loaders["AssetLoader Registry"]
    
    Loaders --> GL["GltfLoader<br/>.gltf, .glb"]
    Loaders --> TL["TextureLoader<br/>.jpg, .png, .dds"]
    Loaders --> ML["J3MLoader<br/>.j3m"]
    Loaders --> AL["AudioLoader<br/>.wav, .ogg"]
    
    GL --> AI["AssetInfo"]
    TL --> AI
    ML --> AI
    AL --> AI
    
    AI --> Stream["InputStream"]
    AI --> AK["AssetKey<br/>GltfModelKey<br/>TextureKey"]
    
    Cache -.-> AM
```

Sources: [jme3-core/src/main/java/com/jme3/asset/AssetManager.java:53-88](), [jme3-core/src/main/java/com/jme3/asset/ImplHandler.java:60-74]()

## AssetManager

The `AssetManager` is the primary interface for loading and managing assets. It maintains registries of `AssetLoader` implementations and `AssetLocator` instances, coordinates caching strategies, and provides the public API for asset loading operations. The default implementation is `DesktopAssetManager` [jme3-core/src/main/java/com/jme3/asset/DesktopAssetManager.java:66]().

Asset Loading Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant AM as AssetManager
    participant Cache as AssetCache
    participant Locator as AssetLocator
    participant Loader as AssetLoader
    participant Stream as InputStream
    
    App->>AM: loadModel("Models/scene.gltf")
    AM->>Cache: Check cache for key
    Cache-->>AM: Cache miss
    AM->>AM: Create GltfModelKey
    AM->>Locator: locate("Models/scene.gltf")
    Locator-->>AM: AssetInfo
    AM->>Loader: GltfLoader.load(AssetInfo)
    Loader->>Stream: openStream()
    Stream-->>Loader: Binary data
    Loader->>Loader: Parse glTF JSON
    Loader->>Loader: Load buffers/meshes/materials
    Loader->>Loader: Build scene graph
    Loader-->>AM: Return Spatial (Node)
    AM->>Cache: Store in cache
    AM-->>App: Return loaded Spatial
```

The loading process follows these steps:

1.  **Cache Check**: `AssetManager` checks if the asset is already in cache using the `AssetKey` as the lookup key [jme3-core/src/main/java/com/jme3/asset/DesktopAssetManager.java:290-292]()
2.  **Location Resolution**: If not cached, an `AssetLocator` resolves the asset path to an actual location via `ImplHandler.tryLocate()` [jme3-core/src/main/java/com/jme3/asset/ImplHandler.java:163-180]()
3.  **Loader Selection**: `AssetManager` selects the appropriate `AssetLoader` based on file extension or key type via `ImplHandler.aquireLoader()` [jme3-core/src/main/java/com/jme3/asset/ImplHandler.java:191-193]()
4.  **Stream Creation**: An `AssetInfo` object is created containing the `InputStream`, `AssetKey`, and `AssetManager` reference [jme3-core/src/main/java/com/jme3/asset/StreamAssetInfo.java:32-46]()
5.  **Loading**: The loader's `load(AssetInfo)` method is invoked to parse and convert the asset [jme3-core/src/main/java/com/jme3/asset/DesktopAssetManager.java:309]()
6.  **Caching**: The loaded asset is stored in the cache (if caching is enabled for the asset type) [jme3-core/src/main/java/com/jme3/asset/DesktopAssetManager.java:316-320]()
7.  **Return**: The final asset object is returned to the caller

Sources: [jme3-core/src/main/java/com/jme3/asset/DesktopAssetManager.java:290-320](), [jme3-core/src/main/java/com/jme3/asset/ImplHandler.java:163-193](), [jme3-core/src/main/java/com/jme3/asset/StreamAssetInfo.java:32-46]()

## Asset Types and Loaders

The asset system supports various types of assets through registered `AssetLoader` implementations. The loader is selected based on file extension or the `AssetKey` type. Loaders and locators are typically configured via `.cfg` files, such as `General.cfg` [jme3-core/src/main/resources/com/jme3/asset/General.cfg:1-26]() and platform-specific configurations like `Desktop.cfg` [jme3-core/src/main/resources/com/jme3/asset/Desktop.cfg:1-5]() or `Android.cfg` [jme3-android/src/main/resources/com/jme3/asset/Android.cfg:1-7]().

| Asset Type | File Extensions | AssetLoader Implementation | Output Class | Module |
|------------|-----------------|----------------------------|--------------|--------|
| Textures | .jpg, .png, .dds, .tga, .hdr, .pfm, .webp, .heic, .heif | `StbImageLoader`, `DDSLoader`, `PFMLoader`, `WebpImageLoader`, `AndroidBufferImageLoader` | `Image` | jme3-core, jme3-plugins, jme3-android |
| glTF Models | .gltf, .glb | `GltfLoader`, `BinLoader` | `Spatial` (Node/Geometry) | jme3-plugins |
| J3O Models | .j3o, .j3f | `BinaryLoader` | `Spatial`, `Material`, `AnimControl` | jme3-core |
| Materials | .j3m | `J3MLoader` | `Material` | jme3-core |
| Material Defs | .j3md | `J3MLoader` | `MaterialDef` | jme3-core |
| Shader Node Defs | .j3sn | `ShaderNodeDefinitionLoader` | `ShaderNodeDefinition` | jme3-core |
| Shaders | .vert, .frag, .geom, .tsctrl, .tseval, .glsl, .glsllib, .comp | `GLSLLoader` | `ShaderSource` | jme3-core |
| Audio | .wav, .ogg | `WAVLoader`, `OGGLoader` | `AudioData`, `AudioStream` | jme3-core, jme3-plugins |
| Fonts | .fnt | `BitmapFontLoader` | `BitmapFont` | jme3-core |
| Ogre Meshes | .meshxml, .mesh.xml | `MeshLoader` | `Mesh` | jme3-plugins |
| Ogre Skeletons | .skeletonxml, .skeleton.xml | `SkeletonLoader` | `Skeleton` | jme3-plugins |
| Ogre Materials | .material | `MaterialLoader` | `Material` | jme3-plugins |
| Ogre Scenes | .scene | `SceneLoader` | `Spatial` | jme3-plugins |
| Cursors | .ani, .cur, .ico | `CursorLoader` | `Image` | jme3-core |

Sources: [jme3-core/src/main/resources/com/jme3/asset/General.cfg:1-26](), [jme3-core/src/main/resources/com/jme3/asset/Desktop.cfg:1-5](), [jme3-android/src/main/resources/com/jme3/asset/Android.cfg:1-7](), [jme3-plugins/build.gradle:1-10]()

## Asset Keys

Asset keys provide additional information about how assets should be loaded. Different asset types have specialized key classes that control format-specific loading options.

### TextureKey

Controls texture loading behavior:
- Flipping (Y-axis inversion) [jme3-core/src/main/java/com/jme3/asset/TextureKey.java:100-103]()
- Mipmap generation [jme3-core/src/main/java/com/jme3/asset/TextureKey.java:108-111]()
- Texture compression [jme3-core/src/main/java/com/jme3/asset/TextureKey.java:116-119]()
- Anisotropic filtering [jme3-core/src/main/java/com/jme3/asset/TextureKey.java:124-127]()

### ModelKey

Controls model loading behavior:
- Loading of animations [jme3-core/src/main/java/com/jme3/asset/ModelKey.java:100-103]()
- Material loading [jme3-core/src/main/java/com/jme3/asset/ModelKey.java:108-111]()
- Scene structure 

### GltfModelKey

Extends ModelKey with glTF-specific options:
- Material adapters for custom material mapping [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfModelKey.java:67-70]()
- Extension loaders for glTF extensions [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfModelKey.java:72-75]()
- Extras loaders for application-specific data [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfModelKey.java:77-80]()

Example of creating a custom key:

```java
// Create a key for a glTF model with custom settings
GltfModelKey key = new GltfModelKey("Models/character.gltf");
key.setKeepSkeletonPose(true);
key.setExtrasLoader(new CustomExtrasLoader());
key.registerExtensionLoader("KHR_lights_punctual", new CustomLightsLoader());

// Load the model with the key
Spatial model = assetManager.loadModel(key);
```

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfModelKey.java:67-104]()

## GLTF Asset Loading

glTF (GL Transmission Format) is a standard file format for 3D scenes and models. The `GltfLoader` class implements the `AssetLoader` interface and handles the complete glTF 2.0 specification. For comprehensive details on glTF loading, refer to the [GLTF Loading](#5.1) child page.

Sources: [jme3-core/src/main/resources/com/jme3/asset/General.cfg:21]()

## Other Asset Formats

jMonkeyEngine supports a variety of other asset formats through dedicated loaders. This includes common image formats, audio files, and engine-specific binary formats. For detailed information on these, refer to the [Other Asset Formats](#5.2) child page.

Sources: [jme3-core/src/main/resources/com/jme3/asset/General.cfg:5-20](), [jme3-core/src/main/resources/com/jme3/asset/General.cfg:24-26]()

## Renderer Capabilities and Texture Support

The asset system works in conjunction with the renderer to determine which texture formats are supported by the current hardware.

```mermaid
flowchart TD
    A["AssetManager"] --> B["TextureLoader"]
    B --> C["Image creation"]
    C --> D["Renderer"]
    D --> E["Check Caps"]
    E --> F["Select appropriate format"]
    F --> G["GLImageFormat"]
```

The `Caps` enum defines renderer capabilities, including texture format support:

```mermaid
classDiagram
    class Caps {
        <<enumeration>>
        TextureCompressionS3TC
        TextureCompressionETC1
        TextureCompressionETC2
        TextureCompressionBPTC
        FloatTexture
        Srgb
        TextureArray
        DepthTexture
        ...
    }
    
    class GLImageFormats {
        +getFormatsForCaps(EnumSet~Caps~)
    }
    
    GLImageFormats --> Caps : uses
```

Sources: [jme3-core/src/main/java/com/jme3/renderer/Caps.java:49-662](), [jme3-core/src/main/java/com/jme3/renderer/opengl/GLImageFormats.java:44-92]()

## Creating Custom Asset Loaders

To extend the asset system with a custom loader:

1.  Implement the `AssetLoader` interface [jme3-core/src/main/java/com/jme3/asset/AssetLoader.java:32-40]()
2.  Register your loader with the `AssetManager` via `registerLoader()` [jme3-core/src/main/java/com/jme3/asset/DesktopAssetManager.java:140-146]()
3.  Optionally create a custom `AssetKey` subclass for your asset type

Example structure of a custom loader:

```java
public class MyCustomLoader implements AssetLoader {
    @Override
    public Object load(AssetInfo assetInfo) throws IOException {
        // Load and parse the asset
        // Convert to appropriate JME object
        // Return the loaded asset
    }
}

// Register the loader
assetManager.registerLoader(MyCustomLoader.class, "mycustom");
```

Sources: [jme3-core/src/main/java/com/jme3/asset/AssetLoader.java:32-40](), [jme3-core/src/main/java/com/jme3/asset/DesktopAssetManager.java:140-146]()

## Performance Considerations

The asset system includes features to optimize performance:

-   **Asset Caching**: Assets are cached by default to avoid redundant loading [jme3-core/src/main/java/com/jme3/asset/DesktopAssetManager.java:316-320]()
-   **Asynchronous Loading**: Assets can be loaded asynchronously to prevent blocking the main thread
-   **Streaming**: Large assets can be streamed to reduce memory pressure
-   **Unloading**: Assets can be explicitly unloaded to free memory

## Usage Examples

### Basic glTF Loading

```java
// Simple loading via AssetManager
Spatial model = assetManager.loadModel("Models/character.gltf");
rootNode.attachChild(model);
```

Sources: [jme3-examples/src/main/java/jme3test/model/TestGltfLoading.java:137]()

### Loading with GltfModelKey

```java
// Create key with custom settings
GltfModelKey key = new GltfModelKey("Models/scene.gltf");
key.setKeepSkeletonPose(true);

// Register custom material adapter
key.registerMaterialAdapter("pbrMetallicRoughness", new CustomPBRAdapter());

// Register custom extension loader
key.registerExtensionLoader("MY_extension", new MyExtensionLoader());

// Set custom extras loader
key.setExtrasLoader(new MyExtrasLoader());

// Load with key
Spatial scene = assetManager.loadModel(key);
```

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfModelKey.java:67-117](), [jme3-examples/src/main/java/jme3test/model/TestGltfLoading.java:232-234]()

### Accessing Animations

```java
// Load model
Spatial model = assetManager.loadModel("Models/animated.gltf");

// Get AnimComposer control
AnimComposer composer = model.getControl(AnimComposer.class);
if (composer != null) {
    // List available animations
    Collection<String> animNames = composer.getAnimClipsNames();
    
    // Play an animation
    composer.setCurrentAction(animNames.iterator().next());
}
```

Sources: [jme3-examples/src/main/java/jme3test/model/TestGltfLoading.java:267-279]()

### Custom Material Adapter

```java
public class MyMaterialAdapter extends PBRMaterialAdapter {
    public MyMaterialAdapter() {
        super();
        // Add custom parameter mappings
        addParamMapping("customParam", "MyParam");
    }
    
    @Override
    protected MatParam adaptMatParam(MatParam param) {
        // Custom parameter adaptation logic
        if (param.getName().equals("MyParam")) {
            // Transform parameter value
            Object value = param.getValue();
            // ... custom logic
        }
        return super.adaptMatParam(param);
    }
}

// Register adapter
GltfModelKey key = new GltfModelKey("model.gltf");
key.registerMaterialAdapter("pbrMetallicRoughness", new MyMaterialAdapter());
```

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/MaterialAdapter.java:51-140](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/PBRMaterialAdapter.java:41-106]()

### Custom Extension Loader

```java
public class MyExtensionLoader implements ExtensionLoader {
    @Override
    public Object handleExtension(GltfLoader loader, String parentName, 
                                  JsonElement parent, JsonElement extension, 
                                  Object input) throws IOException {
        if (input instanceof Material) {
            Material material = (Material) input;
            // Read extension data from JsonElement
            JsonObject extObj = extension.getAsJsonObject();
            float customValue = GltfUtils.getAsFloat(extObj, "customValue");
            // Apply to material
            material.setFloat("CustomParam", customValue);
        }
        return input;
    }
}

// Register extension loader
GltfModelKey key = new GltfModelKey("model.gltf");
key.registerExtensionLoader("MY_custom_extension", new MyExtensionLoader());
```

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/ExtensionLoader.java:42-56](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/PBRSpecGlossExtensionLoader.java:45-72]()

## Summary

The jMonkeyEngine Asset Management system provides a flexible and extensible framework for loading and managing game assets. It supports a wide range of file formats, offers extensive customization options, and integrates deeply with the engine's rendering and scene graph systems.

The system is designed to be extensible, allowing developers to add support for custom file formats, implement specialized loaders, and integrate with the engine's rendering pipeline.

---

