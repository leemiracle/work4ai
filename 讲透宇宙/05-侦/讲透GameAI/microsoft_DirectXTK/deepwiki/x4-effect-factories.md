<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/DirectXTK · extra page Effect Factories · fetched 2026-11-12 -->

# Effect Factories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Inc/Effects.h
- Inc/PostProcess.h
- Src/BasicPostProcess.cpp
- Src/CommonStates.cpp
- Src/DGSLEffectFactory.cpp
- Src/DualPostProcess.cpp
- Src/EffectFactory.cpp
- Src/PBREffectFactory.cpp
- Src/ToneMapPostProcess.cpp

</details>



Effect Factories in DirectXTK serve as resource managers and creators for shader effects used in rendering. They provide a systematic way to create, configure, and reuse DirectX shader effects while efficiently managing underlying resources like textures and shaders. This page explains the architecture and usage of the Effect Factory system used throughout DirectXTK.

For information about the built-in effects themselves, see [Built-in Effects](#2.3.1). For advanced effects like PBR and DGSL, see [PBR and Advanced Effects](#2.3.3).

## Architecture

The Effect Factory system consists of base and specialized factory classes that create different types of shader effects. The system is designed to efficiently cache and reuse resources for improved performance.

```mermaid
classDiagram
    class IEffectFactory {
        <<interface>>
        +CreateEffect(info, deviceContext)
        +CreateTexture(name, deviceContext, textureView)
    }
    
    class EffectFactory {
        +CreateEffect(info, deviceContext)
        +CreateTexture(name, deviceContext, textureView)
        +SetSharing(enabled)
        +EnableNormalMapEffect(enabled)
        +SetDirectory(path)
    }
    
    class DGSLEffectFactory {
        +CreateEffect(info, deviceContext)
        +CreateDGSLEffect(info, deviceContext)
        +CreateTexture(name, deviceContext, textureView)
        +CreatePixelShader(shader, pixelShader)
    }
    
    class PBREffectFactory {
        +CreateEffect(info, deviceContext)
        +CreateTexture(name, deviceContext, textureView)
    }
    
    IEffectFactory <|.. EffectFactory
    EffectFactory <|-- DGSLEffectFactory
    IEffectFactory <|.. PBREffectFactory
    
    class IEffect {
        <<interface>>
        +Apply(deviceContext)
        +GetVertexShaderBytecode()
    }
    
    EffectFactory --> "creates" BasicEffect
    EffectFactory --> "creates" SkinnedEffect
    EffectFactory --> "creates" DualTextureEffect 
    EffectFactory --> "creates" NormalMapEffect
    DGSLEffectFactory --> "creates" DGSLEffect
    PBREffectFactory --> "creates" PBREffect
```

Sources: [Inc/Effects.h:1-168](), [Src/EffectFactory.cpp:59-117](), [Src/DGSLEffectFactory.cpp:27-74](), [Src/PBREffectFactory.cpp:90-136]()

## Base Effect Factory

The `EffectFactory` class provides the foundation for creating standard effects in DirectXTK. It manages texture loading, caching, and effect creation.

### Implementation Structure

The implementation uses the PIMPL (Pointer to Implementation) pattern with a shared resource pool to manage per-device resources.

```mermaid
classDiagram
    class EffectFactory {
        -pImpl: shared_ptr~Impl~
        +CreateEffect(info, deviceContext)
        +CreateTexture(name, deviceContext, textureView)
        +ReleaseCache()
        +SetSharing(enabled)
        +EnableNormalMapEffect(enabled)
        +EnableForceSRGB(forceSRGB)
        +SetDirectory(path)
        +GetDevice()
    }
    
    class Impl {
        -mPath: wchar_t[MAX_PATH]
        -mDevice: ComPtr~ID3D11Device~
        -mEffectCache: map~wstring, shared_ptr~IEffect~~
        -mEffectCacheSkinning: map~wstring, shared_ptr~IEffect~~
        -mEffectCacheDualTexture: map~wstring, shared_ptr~IEffect~~
        -mEffectNormalMap: map~wstring, shared_ptr~IEffect~~
        -mTextureCache: map~wstring, ComPtr~ID3D11ShaderResourceView~~
        -mSharing: bool
        -mUseNormalMapEffect: bool
        -mForceSRGB: bool
        +CreateEffect(factory, info, deviceContext)
        +CreateTexture(name, deviceContext, textureView)
        +ReleaseCache()
    }
    
    EffectFactory *-- Impl : "contains"
    
    class SharedResourcePool {
        +DemandCreate(device)
    }
    
    SharedResourcePool --> Impl : "manages"
```

Sources: [Src/EffectFactory.cpp:60-116]()

### Key Methods and Features

1. **Effect Creation**:
   - Creates appropriate effects based on material properties
   - Supports various effect types (BasicEffect, SkinnedEffect, DualTextureEffect, NormalMapEffect)
   - Automatically configures the effect with provided material properties

2. **Texture Loading**:
   - Loads textures from files using either DDS or WIC loaders
   - Supports relative and absolute paths
   - Handles texture format conversion (optionally forcing sRGB)

3. **Resource Management**:
   - Optional caching of effects and textures for reuse
   - Shared resource pool for per-device resources
   - Cache control via the `ReleaseCache` and `SetSharing` methods

Sources: [Src/EffectFactory.cpp:120-373](), [Src/EffectFactory.cpp:375-465](), [Src/EffectFactory.cpp:467-545]()

### Usage Example

```cpp
// Create an effect factory
auto device = GetD3DDevice();
EffectFactory factory(device);

// Configure the factory
factory.SetDirectory(L"Media/Textures/");
factory.SetSharing(true);  // Enable resource sharing/caching

// Create an effect
EffectFactory::EffectInfo info;
info.name = L"stone";
info.diffuseTexture = L"stone_diffuse.dds";
info.normalTexture = L"stone_normal.dds";
info.specularTexture = L"stone_specular.dds";

auto effect = factory.CreateEffect(info, deviceContext);
```

Sources: [Src/EffectFactory.cpp:484-505]()

## Specialized Effect Factories

DirectXTK provides specialized effect factories for advanced rendering techniques.

### DGSL Effect Factory

The `DGSLEffectFactory` creates shader effects based on the DirectX Graphics Shader Language (DGSL), which allows for more complex visual effects.

Key features:
- Creates standard and skinned DGSL effects
- Supports custom pixel shaders
- Handles multiple textures (up to 8)
- Specialized DGSL effect information structure

Sources: [Src/DGSLEffectFactory.cpp:29-74](), [Src/DGSLEffectFactory.cpp:144-374]()

### PBR Effect Factory

The `PBREffectFactory` creates Physically-Based Rendering (PBR) effects that provide realistic lighting models.

Key features:
- Creates standard and skinned PBR effects
- Interprets traditional material properties for PBR parameters
- Handles specialized texture sets (albedo, normal, roughness/metalness/ambient occlusion)

Sources: [Src/PBREffectFactory.cpp:90-137](), [Src/PBREffectFactory.cpp:145-202]()

## Effect Factory Integration with Model Loading

Effect factories are particularly important when loading 3D models. The Model class uses effect factories to create appropriate effects for each mesh part.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant ModelLoader as "Model Loader"
    participant Factory as "EffectFactory"
    participant Effect as "Effect"
    participant Textures as "Texture Cache"
    
    App->>Factory: "Create and configure factory"
    App->>ModelLoader: "CreateFromCMO/SDKMESH(device, data, factory)"
    ModelLoader->>ModelLoader: "Parse model data"
    loop for each material
        ModelLoader->>Factory: "CreateEffect(materialInfo)"
        Factory->>Factory: "Determine effect type"
        Factory->>Textures: "Load textures if needed"
        Factory->>Effect: "Create and configure effect"
        Factory->>Factory: "Cache effect if sharing enabled"
        Effect-->>ModelLoader: "Return configured effect"
    end
    ModelLoader-->>App: "Return model with effects"
```

Sources: [Inc/Model.h:315-351]()

## Resource Management

Effect factories implement sophisticated resource management to optimize performance.

### Caching System

The effect factories maintain several caches:
- Effect caches (by material name)
- Texture cache (by texture filename)
- Pixel shader cache (DGSL only)

These caches reduce redundant loading and creation of resources, improving application performance and reducing memory usage.

Sources: [Src/EffectFactory.cpp:98-106](), [Src/DGSLEffectFactory.cpp:61-68](), [Src/PBREffectFactory.cpp:126-131]()

### Shared Resource Pool

The factories use a shared resource pool pattern to ensure only one implementation exists per D3D device, even if multiple factory instances are created:

```mermaid
classDiagram
    class SharedResourcePool {
        +DemandCreate(key)
    }
    
    class FactoryImpl {
        -device: ID3D11Device*
        -caches: various
    }
    
    class EffectFactory {
        -pImpl: shared_ptr~Impl~
    }
    
    SharedResourcePool --> FactoryImpl : "creates/manages"
    EffectFactory --> SharedResourcePool : "uses"
    EffectFactory --> FactoryImpl : "references"
```

This approach ensures efficient resource usage by sharing implementation data between multiple factory instances that reference the same D3D device.

Sources: [Src/EffectFactory.cpp:116-117](), [Src/DGSLEffectFactory.cpp:78](), [Src/PBREffectFactory.cpp:141-142]()

## Common Configuration Options

All effect factories provide common configuration methods:

| Method | Purpose |
|--------|---------|
| `SetSharing(bool)` | Enables/disables resource caching |
| `SetDirectory(path)` | Sets the root directory for texture loading |
| `ReleaseCache()` | Releases all cached resources |
| `EnableForceSRGB(bool)` | Forces textures to be treated as sRGB format |

Additionally, the base `EffectFactory` provides:
- `EnableNormalMapEffect(bool)` - Toggles use of normal mapping effects

Sources: [Src/EffectFactory.cpp:512-545](), [Src/DGSLEffectFactory.cpp:584-621](), [Src/PBREffectFactory.cpp:611-630]()

## Best Practices

1. **Resource Sharing**:
   - Enable sharing when creating multiple models with the same materials
   - Disable sharing if unique instances are needed for each material

2. **Directory Management**:
   - Set the texture directory to simplify texture references in material data
   - Use relative paths in material definitions for better portability

3. **Cache Management**:
   - Call `ReleaseCache()` when changing levels or freeing large resources
   - Consider creating separate factories for different resource sets

4. **Error Handling**:
   - Factories throw exceptions for missing textures and other resource errors
   - Use try/catch blocks to handle potential resource loading failures

Sources: [Src/EffectFactory.cpp:375-465](), [Src/DGSLEffectFactory.cpp:378-465]()

## Integration with Rendering Pipeline

Effect factories are typically used during asset loading rather than in the rendering loop. The created effects are then used during rendering:

```mermaid
flowchart TD
    A["Asset Loading Phase"] --> B["Create Effect Factory"]
    B --> C["Load Model(s)"]
    C --> D["Model uses Factory to create Effects"]
    D --> E["Store Model with Effects"]
    
    F["Rendering Phase"] --> G["For each Model/Mesh"]
    G --> H["Set transformation matrices"]
    H --> I["Call Effect.Apply()"]
    I --> J["Draw mesh geometry"]
```

Sources: [Inc/Model.h:264-287]()

By centralizing effect and texture creation in the Effect Factory system, DirectXTK simplifies resource management and ensures consistent rendering behavior across your application.

---

