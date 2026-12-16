<!-- source: DeepWiki mcp.deepwiki.com · repo effekseer/Effekseer · page 6 Advanced Features · fetched 2026-11-12 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.h
- Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.cpp
- Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.h
- Dev/Editor/EffekseerCore/Binary/RendererCommonValues.cs
- Dev/Editor/EffekseerCore/Data/IO.cs
- Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs
- Dev/Editor/EffekseerCore/Data/Value/FCurve.cs
- Dev/Editor/EffekseerCore/Data/Value/FCurveColor.cs
- Dev/Editor/EffekseerCore/Data/Value/FCurveVector2D.cs
- Dev/Editor/EffekseerCore/Data/Value/FCurveVector3D.cs
- Dev/release/resources/languages/en/Effekseer_BasicRenderSettings.csv
- Dev/release/resources/languages/es/Effekseer_BasicRenderSettings.csv
- Dev/release/resources/languages/ja/Effekseer_BasicRenderSettings.csv
- Dev/release/resources/languages/zhcn/Effekseer_BasicRenderSettings.csv

</details>



## Overview

This document covers specialized subsystems that enable advanced particle effect behaviors in Effekseer. These features allow artists to create complex time-varying animations and sophisticated material configurations beyond basic particle parameters.

**Scope**: This page provides an overview of F-Curve animation and renderer common values systems. For detailed implementation information, see:
- F-Curve animation system: [F-Curve Animation System](#6.1)
- Renderer parameters and material configuration: [Renderer Common Values and Material Parameters](#6.2)

The editor data model and binary serialization are covered in [Editor Data Model](#3.3) and [Binary Format and Serialization](#3.4).

---

## F-Curve Animation System Overview

The F-Curve (Function Curve) system provides time-varying parameter control through Bezier curve interpolation. This enables smooth, artist-controlled animation of particle properties over their lifetime or absolute time.

### System Architecture

The F-Curve system spans three components: editor data model (C#), visual curve editor (C++ ImGui), and runtime evaluation (C++ engine).

```mermaid
graph TB
    subgraph "Editor Data Model (C#)"
        FCurve["FCurve&lt;T&gt;<br/>Dev/Editor/EffekseerCore/Data/Value/FCurve.cs<br/>• Keys: List&lt;FCurveKey&lt;T&gt;&gt;<br/>• StartType/EndType: FCurveEdge<br/>• OffsetMin/OffsetMax"]
        FCurveKey["FCurveKey&lt;T&gt;<br/>• Frame: int<br/>• Value: T<br/>• LeftX/Y, RightX/Y: float<br/>• InterpolationType"]
        FCurveVector2D["FCurveVector2D<br/>• Timeline: FCurveTimelineMode<br/>• X, Y: FCurve&lt;float&gt;"]
        FCurveColorRGBA["FCurveColorRGBA<br/>• R, G, B, A: FCurve&lt;int&gt;"]
        FCurveVector3D["FCurveVector3D<br/>• X, Y, Z: FCurve&lt;float&gt;"]
    end
    
    subgraph "ImGui Editor Widget (C++)"
        BeginFCurve["BeginFCurve()<br/>Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.cpp:563<br/>• Grid rendering<br/>• Zoom/pan controls<br/>• Mouse interaction"]
        FCurveWidget["FCurve()<br/>fcurve.cpp:59<br/>• Point manipulation<br/>• Bezier handle editing<br/>• Area selection"]
        EndFCurve["EndFCurve()<br/>fcurve.cpp:855"]
        FieldScreenConverter["FieldScreenConverter<br/>fcurve.cpp:172<br/>• F2S: Field to Screen<br/>• S2F: Screen to Field"]
    end
    
    subgraph "Runtime Evaluation (C++)"
        FCurveRuntime["FCurve<br/>Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.h:20<br/>• keys_: vector&lt;float&gt;<br/>• offset_, len_, freq_<br/>• start_, end_: FCurveEdge"]
        FCurveScalar["FCurveScalar<br/>• Timeline: FCurveTimelineType<br/>• S: FCurve"]
        FCurveVector2DRuntime["FCurveVector2D<br/>• X, Y, Z: FCurve"]
        FCurveVectorColor["FCurveVectorColor<br/>• R, G, B, A: FCurve"]
        GetValue["GetValue(living, life)<br/>Effekseer.FCurves.cpp:302<br/>• Edge handling<br/>• Bezier interpolation"]
    end
    
    FCurve --> FCurveKey
    FCurve --> FCurveVector2D
    FCurve --> FCurveColorRGBA
    FCurve --> FCurveVector3D
    
    BeginFCurve --> FCurveWidget
    FCurveWidget --> EndFCurve
    FCurveWidget --> FieldScreenConverter
    
    FCurveRuntime --> FCurveScalar
    FCurveRuntime --> FCurveVector2DRuntime
    FCurveRuntime --> FCurveVectorColor
    FCurveRuntime --> GetValue
    
    FCurve -.Binary Export.-> FCurveRuntime
```

**Sources**: 
- [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:1-683]()
- [Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.cpp:1-1478]()
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.h:1-116]()
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.cpp:1-329]()

### Key Data Structures

| Component | Class | Purpose |
|-----------|-------|---------|
| **Editor** | `FCurve<T>` | Generic curve with type parameter (float, int) |
| **Editor** | `FCurveKey<T>` | Individual keyframe with Bezier handles |
| **Editor** | `FCurveVector2D/3D` | Multi-dimensional curves with timeline mode |
| **Runtime** | `FCurve` | Sampled curve data (no keyframes) |
| **Runtime** | `FCurveScalar/Vector2D/Vector3D` | Typed curve containers |

### Timeline Modes

F-Curves support two timeline evaluation modes defined in `FCurveTimelineMode` [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:8-14]():

- **Time Mode**: Evaluates using absolute frame number
- **Percent Mode**: Evaluates using particle lifetime percentage (0-100%)

### Edge Behavior

Curves define behavior outside the keyframe range via `FCurveEdge` [Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.h:23-28]():

- **Constant**: Hold first/last keyframe value
- **Loop**: Repeat the curve cyclically
- **LoopInversely**: Repeat with alternating direction

**Sources**:
- [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:18-25]()
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.cpp:67-141]()

---

## Renderer Common Values Overview

The `RendererCommonValues` class centralizes rendering configuration shared across particle types (Sprite, Ribbon, Ring, Model, Track). This includes material selection, textures, blend modes, UV animation, and custom shader parameters.

### RendererCommonValues Structure

```mermaid
graph TB
    RendererCommonValues["RendererCommonValues<br/>Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:792"]
    
    subgraph "Material Configuration"
        Material["Material: Enum&lt;MaterialType&gt;<br/>• Default<br/>• BackDistortion<br/>• Lighting<br/>• File"]
        MaterialFile["MaterialFile: MaterialFileParameter<br/>• Path: PathForMaterial<br/>• ValueStatuses: List&lt;ValueStatus&gt;"]
        EmissiveScaling["EmissiveScaling: Float<br/>line:805"]
    end
    
    subgraph "Texture Slots"
        ColorTexture["ColorTexture: PathForImage<br/>line:811"]
        NormalTexture["NormalTexture: PathForImage<br/>line:831"]
        Filter["Filter: Enum&lt;FilterType&gt;<br/>• Nearest<br/>• Linear"]
        Wrap["Wrap: Enum&lt;WrapType&gt;<br/>• Repeat<br/>• Clamp<br/>• Mirror"]
    end
    
    subgraph "Blend and Depth"
        AlphaBlend["AlphaBlend: Enum&lt;AlphaBlendType&gt;<br/>• Opacity<br/>• Blend<br/>• Add<br/>• Sub<br/>• Mul"]
        ZWrite["ZWrite: Boolean<br/>line:861"]
        ZTest["ZTest: Boolean<br/>line:864"]
    end
    
    subgraph "UV Animation"
        UV["UV: Enum&lt;UVType&gt;<br/>line:920<br/>• Default<br/>• Fixed<br/>• Animation<br/>• Scroll<br/>• FCurve"]
        UVDefault["UVDefault: UVDefaultParamater"]
        UVFixed["UVFixed: UVFixedParamater<br/>• Start, Size: Vector2D"]
        UVAnimation["UVAnimation<br/>UVAnimationSupportedFrameBlendParameter<br/>• FrameLength, FrameCountX/Y<br/>• FlipbookInterpolationType"]
        UVScroll["UVScroll: UVScrollParamater<br/>• Speed: Vector2DWithRandom"]
        UVFCurve["UVFCurve: UVFCurveParamater<br/>• Start, Size: FCurveVector2D"]
    end
    
    subgraph "Fade Control"
        FadeIn["FadeIn: FadeInParamater<br/>• Frame: Float<br/>• StartSpeed/EndSpeed: EasingStart/End"]
        FadeOut["FadeOut: FadeOutParamater<br/>• WithinLifetime<br/>• AfterRemoved"]
    end
    
    subgraph "Custom Data"
        CustomData1["CustomData1: CustomDataParameter<br/>line:968"]
        CustomData2["CustomData2: CustomDataParameter<br/>line:973"]
        CustomDataType["CustomDataType enum:<br/>• None<br/>• Fixed2D/4D<br/>• Random2D<br/>• Easing2D<br/>• FCurve2D<br/>• FCurveColor<br/>• DynamicInput"]
    end
    
    RendererCommonValues --> Material
    RendererCommonValues --> MaterialFile
    RendererCommonValues --> EmissiveScaling
    RendererCommonValues --> ColorTexture
    RendererCommonValues --> NormalTexture
    RendererCommonValues --> Filter
    RendererCommonValues --> Wrap
    RendererCommonValues --> AlphaBlend
    RendererCommonValues --> ZWrite
    RendererCommonValues --> ZTest
    RendererCommonValues --> UV
    RendererCommonValues --> FadeIn
    RendererCommonValues --> FadeOut
    RendererCommonValues --> CustomData1
    RendererCommonValues --> CustomData2
    
    UV --> UVDefault
    UV --> UVFixed
    UV --> UVAnimation
    UV --> UVScroll
    UV --> UVFCurve
    
    CustomData1 --> CustomDataType
    CustomData2 --> CustomDataType
```

**Sources**:
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:792-1023]()

### MaterialFileParameter System

When `Material` is set to `MaterialType.File`, the `MaterialFileParameter` class dynamically resolves shader parameters from `.efkmat` material files.

```mermaid
graph TB
    MaterialFileParameter["MaterialFileParameter<br/>RendererCommonValues.cs:138"]
    Path["Path: PathForMaterial<br/>line:145"]
    MaterialInfo["Utils.MaterialInformation<br/>Loaded from .efkmat<br/>line:182"]
    
    subgraph "Value Status System"
        ValueStatus["ValueStatus<br/>line:688<br/>• Key: StatusKey<br/>• Value: object<br/>• Name, Description<br/>• IsShown, Priority"]
        StatusKey["StatusKey<br/>line:698<br/>• Name<br/>• UniformName<br/>• Footer (TYPE_U0-4, TYPE_T, TYPE_G)"]
    end
    
    subgraph "Material Parameters"
        Textures["Textures<br/>• PathForImage values<br/>GetTextures(): line:603"]
        Uniforms["Uniforms<br/>• Float, Vector2D, Vector3D, Vector4D<br/>GetUniforms(): line:628"]
        Gradients["Gradients<br/>• Gradient values<br/>GetGradients(): line:650"]
    end
    
    subgraph "Parameter Matching"
        FindValue["FindValue(key, blacklist, withName)<br/>line:159<br/>Matches by UniformName or Name"]
        ApplyMaterial["ApplyMaterial(MaterialInformation)<br/>line:257<br/>• Create/update ValueStatus<br/>• Set default values<br/>• Update CustomData names"]
    end
    
    MaterialFileParameter --> Path
    Path --> MaterialInfo
    MaterialFileParameter --> ValueStatus
    ValueStatus --> StatusKey
    
    MaterialInfo --> ApplyMaterial
    ApplyMaterial --> Textures
    ApplyMaterial --> Uniforms
    ApplyMaterial --> Gradients
    
    ValueStatus --> FindValue
```

**Sources**:
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:138-790]()

### Custom Data Parameters

`CustomDataParameter` provides shader-accessible data channels with multiple value types [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:49-136]():

| Type | Data Structure | Use Case |
|------|----------------|----------|
| **None** | - | No custom data |
| **Fixed2D** | `Vector2D` | Constant 2D value |
| **Random2D** | `Vector2DWithRandom` | Randomized 2D range |
| **Easing2D** | `Vector2DEasingParamater` | Interpolated 2D |
| **FCurve2D** | `FCurveVector2D` | Curve-driven 2D |
| **Fixed4D** | `Vector4D` | Constant 4D value |
| **FCurveColor** | `FCurveColorRGBA` | Curve-driven color |
| **DynamicInput** | Dynamic parameter | Runtime-controlled value |

Custom data names and descriptions are populated from material metadata when using `MaterialType.File` [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:187-211]().

**Sources**:
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:22-136]()
- [Dev/release/resources/languages/en/Effekseer_BasicRenderSettings.csv:75-89]()

### UV Animation Types

The `UVType` enum supports five UV transformation modes [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:1242-1254]():

| Type | Parameter Class | Description |
|------|----------------|-------------|
| **Default** | `UVDefaultParamater` | Standard UV mapping (0-1) |
| **Fixed** | `UVFixedParamater` | Static offset and size |
| **Animation** | `UVAnimationSupportedFrameBlendParameter` | Sprite sheet animation with frame blending |
| **Scroll** | `UVScrollParamater` | Continuous UV scrolling |
| **FCurve** | `UVFCurveParamater` | F-Curve controlled UV transform |

The `UVAnimationSupportedFrameBlendParameter` supports flipbook interpolation via `FlipbookInterpolationType` [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:1266-1273]():
- **None**: Hard cuts between frames
- **Lerp**: Linear blend between consecutive frames

**Sources**:
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:1085-1189]()
- [Dev/release/resources/languages/en/Effekseer_BasicRenderSettings.csv:69-109]()

### Binary Serialization

The `RendererCommonValues` binary serializer handles material-dependent data layout [Dev/Editor/EffekseerCore/Binary/RendererCommonValues.cs:14-250]():

```mermaid
sequenceDiagram
    participant Exporter as Binary.Exporter
    participant RCV as RendererCommonValues
    participant MatSerializer as MaterialSerializer
    participant TexAggregator as TextureValuesAggregator
    
    Exporter->>RCV: GetBytes(value, indices, converter)
    RCV->>RCV: Write Material enum (int)
    
    alt Material == Default/Lighting
        RCV->>RCV: Write EmissiveScaling (float)
    end
    
    RCV->>TexAggregator: Create aggregator
    RCV->>MatSerializer: AddMaterialData(value, aggregator, indices)
    MatSerializer->>TexAggregator: Add textures based on MaterialType
    TexAggregator-->>RCV: Texture index bytes
    
    RCV->>RCV: Write AlphaBlend, Filter, Wrap enums
    RCV->>RCV: Write ZTest, ZWrite bools
    RCV->>RCV: Write FadeIn/FadeOut with easing
    
    RCV->>RCV: Serialize UV parameters
    Note over RCV: BasicUvSerializer for main UV<br/>AdvancedUvSerializer for Alpha/Distortion/Blend
    
    RCV->>RCV: Write CustomData1 (type + data)
    RCV->>RCV: Write CustomData2 (type + data)
    
    RCV->>RCV: Write AlphaCutoff, Falloff, SoftParticle
    RCV-->>Exporter: Binary byte array
```

**Sources**:
- [Dev/Editor/EffekseerCore/Binary/RendererCommonValues.cs:10-302]()

---

## Integration with Node System

Both F-Curves and `RendererCommonValues` integrate with the effect node hierarchy (see [EffectNode Types and Rendering Pipeline](#2.3)):

- **F-Curves** can control any numeric parameter (position, rotation, scale, color, etc.)
- **RendererCommonValues** instances are owned by rendering nodes (Sprite, Ribbon, Ring, Model, Track)
- Custom data can be referenced in materials via shader uniforms

For material creation workflow, see [Material Editor](#3.2).

**Sources**:
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:792-1023]()
- [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:1-683]()

---

