<!-- source: DeepWiki mcp.deepwiki.com · repo supertuxkart/stk-code · extra page Rendering Pipeline · fetched 2026-11-12 -->

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/graphics/gl_headers.hpp
- src/graphics/glwrap.cpp
- src/graphics/glwrap.hpp
- src/graphics/irr_driver.cpp
- src/graphics/irr_driver.hpp
- src/graphics/post_processing.cpp
- src/graphics/post_processing.hpp
- src/graphics/rtts.cpp
- src/graphics/rtts.hpp
- src/graphics/shaders.cpp
- src/graphics/shaders.hpp

</details>



This page documents the rendering pipeline used in SuperTuxKart, explaining how the game processes 3D scenes from initial geometry to final display. The pipeline implements a modern deferred rendering approach with extensive post-processing effects.

## Overview

SuperTuxKart's rendering system extends the Irrlicht engine with a custom shader-based pipeline. The pipeline is implemented as a series of passes that transform the 3D scene data into the final image displayed to the player.

```mermaid
flowchart TD
    subgraph "Initial Setup"
        init["Initialize System"]
        rtts["Create Render Targets (RTTs)"]
        shaders["Load Shaders"]
    end
    
    subgraph "Geometry Phase"
        shadow["Shadow Map Generation"]
        gbuffer["G-Buffer Creation"]
    end
    
    subgraph "Lighting Phase"
        sun["Sun Light Processing"]
        point["Point Lights"]
        lightscat["Light Scattering"]
    end
    
    subgraph "Post-Processing Phase"
        ssao["Screen Space Ambient Occlusion"]
        bloom["Bloom & Glow"]
        motionblur["Motion Blur"]
        dof["Depth of Field"]
        tonemap["Tone Mapping"]
        mlaa["Anti-aliasing (MLAA)"]
    end
    
    output["Present Final Image"]
    
    init --> rtts
    rtts --> shaders
    shaders --> shadow
    shadow --> gbuffer
    gbuffer --> sun
    sun --> point
    point --> lightscat
    lightscat --> ssao
    ssao --> bloom
    bloom --> motionblur
    motionblur --> dof
    dof --> tonemap
    tonemap --> mlaa
    mlaa --> output
```

Sources: [src/graphics/irr_driver.cpp:123-132](). [src/graphics/irr_driver.cpp:795-802](). [src/graphics/post_processing.cpp:710-730]().

## Key Components

The rendering pipeline consists of several core components that work together to produce the final image:

| Component | Description | Primary File |
|-----------|-------------|--------------|
| IrrDriver | Main driver class that manages the rendering process | irr_driver.cpp/hpp |
| RTT | Manages render targets and frame buffers | rtts.cpp/hpp |
| ShaderBasedRenderer | Modern rendering implementation using shaders | shader_based_renderer.cpp/hpp |
| PostProcessing | Handles post-processing effects | post_processing.cpp/hpp |
| Shaders | Provides shader implementations | shaders.cpp/hpp |

Sources: [src/graphics/irr_driver.hpp:85-87](). [src/graphics/rtts.hpp:100-139](). [src/graphics/post_processing.hpp:41-99]().

## Render Targets and Framebuffers

The RTT (Render To Texture) system creates and manages various render targets used throughout the pipeline. These targets serve as intermediate buffers for different rendering stages.

```mermaid
classDiagram
    class RTT {
        +m_render_target_textures[RTT_COUNT]
        +m_frame_buffers[FBO_COUNT]
        +m_depth_stencil_tex
        +m_shadow_depth_tex
        +getWidth()
        +getHeight()
        +getRenderTarget()
        +getFBO()
    }
    
    class TypeRTT {
        <<enumeration>>
        RTT_COLOR
        RTT_NORMAL_AND_DEPTH
        RTT_DIFFUSE
        RTT_SPECULAR
        RTT_SSAO
        RTT_BLOOM_1024
        ... others
    }
    
    class TypeFBO {
        <<enumeration>>
        FBO_COLORS
        FBO_NORMAL_AND_DEPTHS
        FBO_SSAO
        FBO_HALF1
        ... others
    }
    
    TypeRTT -- RTT
    TypeFBO -- RTT
```

Sources: [src/graphics/rtts.hpp:27-98](). [src/graphics/rtts.cpp:56-312]().

## Deferred Rendering Process

SuperTuxKart employs a deferred rendering approach that separates geometry, lighting, and shading calculations:

1. **G-Buffer Creation**: Renders scene geometry to multiple targets, storing different material properties
2. **Lighting Pass**: Uses G-Buffer data to calculate lighting without re-processing geometry
3. **Material Combination**: Combines lighting with material properties for the final shading

```mermaid
flowchart TD
    subgraph "G-Buffer Pass"
        mesh["Mesh Processing"]
        gbuff["Write To G-Buffer:
            - Color (Diffuse)
            - Normal
            - Depth
            - Specular"]
    end
    
    subgraph "Lighting Pass"
        readGB["Read G-Buffer Data"]
        calcLight["Calculate Lighting:
            - Sun Light
            - Point Lights
            - Shadows"]
    end
    
    subgraph "Material Pass"
        combine["Combine:
            - Lighting
            - Material Properties"]
        result["Final Lit Scene"]
    end
    
    mesh --> gbuff
    gbuff --> readGB
    readGB --> calcLight
    calcLight --> combine
    combine --> result
```

Sources: [src/graphics/rtts.cpp:107-164](). [src/graphics/post_processing.cpp:711-742]().

## Query System for Performance Monitoring

The rendering pipeline includes a performance monitoring system that measures the execution time of different rendering phases:

```mermaid
flowchart LR
    subgraph "GPU Timer Phases"
        shadow0["Shadows Cascade 0"]
        shadow1["Shadows Cascade 1"]
        shadow2["Shadows Cascade 2"]
        shadow3["Shadows Cascade 3"]
        solid["Solid Pass"]
        sunlight["SunLight"]
        pointlight["PointLights"]
        ssao["SSAO"]
        lightscat["Light Scatter"]
        bloom["Glow"]
        combine["Combine Diffuse Color"]
        transp["Transparent"]
        particles["Particles"]
        postproc["Post Processing (DoF, Bloom, etc.)"]
    end
```

Sources: [src/graphics/irr_driver.cpp:133-160](). [src/graphics/glwrap.cpp:174-237]().

## Post-Processing Pipeline

After the main rendering is complete, the post-processing stage applies various effects to enhance the final image:

```mermaid
flowchart TD
    input["Lit Scene"]
    
    subgraph "Post Processing Effects"
        direction TB
        ssao["SSAO (Screen Space Ambient Occlusion)"]
        bloom["Bloom & Glow"]
        dof["Depth of Field"]
        godrays["God Rays"]
        motionblur["Motion Blur"]
        tonemap["Tone Mapping"]
        mlaa["MLAA (Anti-Aliasing)"]
    end
    
    output["Final Image"]
    
    input --> ssao
    ssao --> bloom
    bloom --> dof
    dof --> godrays
    godrays --> motionblur
    motionblur --> tonemap
    tonemap --> mlaa
    mlaa --> output
```

Sources: [src/graphics/post_processing.cpp:58-92](). [src/graphics/post_processing.hpp:56-98]().

### Major Post-Processing Effects

| Effect | Description | Implementation |
|--------|-------------|----------------|
| Bloom | Creates a glow around bright objects | Gaussian blur on bright areas |
| SSAO | Adds subtle shadows in crevices | Screen-space ambient occlusion |
| Motion Blur | Blurs based on camera movement | Velocity-based blurring |
| DoF | Depth of Field blur | Depth-based blurring |
| God Rays | Light scattering effect | Ray marching from light sources |
| MLAA | Anti-aliasing | Morphological Anti-Aliasing |

Sources: [src/graphics/post_processing.cpp:773-777](). [src/graphics/post_processing.cpp:538-548]().

## Shader System

The rendering pipeline relies heavily on shaders for various rendering tasks. Shaders are loaded and managed by a shader system:

```mermaid
classDiagram
    class Shader {
        <<template>>
        #m_program
        #m_uniforms
        #m_sampler_names
        +getInstance()
        +use()
        +loadProgram()
        +assignUniforms()
        +assignSamplerNames()
        +setUniforms()
    }
    
    class TextureShader {
        <<template>>
        +assignTextureUnit()
        +setTextureUnits()
        +drawFullScreenEffect()
    }
    
    class ConcreteShaders {
        GaussianBlurShader
        SSAOShader
        BloomShader
        MotionBlurShader
        ToneMapShader
        ... others
    }
    
    Shader <|-- TextureShader
    TextureShader <|-- ConcreteShaders
```

Sources: [src/graphics/shaders.hpp:29-56](). [src/graphics/post_processing.cpp:59-707]().

## Rendering Profiles and Performance Scaling

The rendering pipeline adapts to different hardware capabilities through performance scaling:

- **High-Quality Mode**: Enables all post-processing effects and uses higher resolution render targets
- **Medium-Quality Mode**: Reduces resolution of some effects and disables more expensive features
- **Low-Quality Mode**: Uses a simplified pipeline with minimal post-processing

The system automatically selects an appropriate quality level based on hardware capabilities but allows manual overrides via user settings.

Sources: [src/graphics/rtts.cpp:85-105](). [src/graphics/central_settings.hpp]().

## Integration with Irrlicht Engine

While SuperTuxKart extends Irrlicht with its own rendering pipeline, it still uses Irrlicht for certain core functions:

```mermaid
flowchart LR
    subgraph "SuperTuxKart Rendering"
        stk_driver["IrrDriver"]
        stk_render["ShaderBasedRenderer"]
        stk_post["PostProcessing"]
    end
    
    subgraph "Irrlicht Core"
        irr_device["IrrlichtDevice"]
        irr_scene["ISceneManager"]
        irr_driver["IVideoDriver"]
    end
    
    stk_driver --> irr_device
    stk_driver --> irr_scene
    stk_driver --> irr_driver
    stk_render --> irr_driver
    stk_post --> irr_driver
```

Sources: [src/graphics/irr_driver.cpp:86-98](). [src/graphics/irr_driver.hpp:86-100]().

## Conclusion

SuperTuxKart's rendering pipeline demonstrates a modern approach to real-time graphics, using deferred rendering and extensive post-processing to achieve high-quality visuals while maintaining good performance across a range of hardware. The modular design allows for selective enabling/disabling of features based on hardware capabilities and user preferences.

For further information on specific rendering components, refer to:
- Graphics System overview: see [Graphics System](#2.1)
- Materials and Particle systems: see [Materials and Particles](#2.1.2)
- Kart Visual Effects: see [Kart Visual Effects](#3.1.2)

---

