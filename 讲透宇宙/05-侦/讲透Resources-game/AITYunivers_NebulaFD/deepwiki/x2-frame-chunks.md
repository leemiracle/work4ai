<!-- source: DeepWiki mcp.deepwiki.com · repo AITYunivers/NebulaFD · extra page Frame Chunks · fetched 2026-11-16 -->

# Frame Chunks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs](Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs)
- [Nebula.Core/Data/Chunks/Chunk.cs](Nebula.Core/Data/Chunks/Chunk.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs](Nebula.Core/Data/Chunks/FrameChunks/Frame.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameEffects.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameEffects.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameInstance.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameInstance.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameLayerEffect.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameLayerEffect.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameLayerEffects.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameLayerEffects.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameRect.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameRect.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameTransitionIn.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameTransitionIn.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameTransitionOut.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameTransitionOut.cs)

</details>



## Purpose and Scope

This document describes the frame-related chunk types in the CTF25.CCN format and their mapping to the MFA format. A frame represents a single scene or level in a Clickteam Fusion 2.5 application. Frame chunks contain metadata (name, dimensions, password), visual properties (palette, layers, shaders), object placement information (instances), and transition effects.

In the NebulaFD architecture, the `Frame` class acts as the central container for these chunks, providing methods for both `ReadCCN` (decompilation) and `ReadMFA`/`WriteMFA` (reconstruction).

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:18-47]()

---

## Frame Container

The `Frame` class manages the lifecycle of frame data. It uses a chunk-based reading loop for CCN files and a sequential field-based reader for MFA files.

### Frame Architecture

```mermaid
graph TD
    Frame["Frame (Chunk)"]
    
    subgraph "Metadata & Config"
        Header["FrameHeader (0x3334)"]
        Name["FrameName (0x3335)"]
        Password["FramePassword (0x3336)"]
        Handle["Handle (0x334C)"]
        Seed["FrameSeed (0x3344)"]
    end
    
    subgraph "Visuals & Rendering"
        Palette["FramePalette (0x3337)"]
        Layers["FrameLayers (0x3341)"]
        Rect["FrameRect (0x3342)"]
        LayerEffects["FrameLayerEffects (0x3345)"]
        Effects["FrameEffects (0x3349)"]
    end
    
    subgraph "Logic & Objects"
        Instances["FrameInstances (0x3338)"]
        Events["FrameEvents (0x333D)"]
        MoveTimer["FrameMoveTimer (0x3347)"]
    end
    
    subgraph "Transitions"
        TransIn["FrameTransitionIn (0x333B)"]
        TransOut["FrameTransitionOut (0x333C)"]
    end
    
    Frame --> Header
    Frame --> Name
    Frame --> Password
    Frame --> Palette
    Frame --> Instances
    Frame --> TransIn
    Frame --> TransOut
    Frame --> Events
    Frame --> Layers
    Frame --> Rect
    Frame --> LayerEffects
    Frame --> Effects
```

**Diagram: Frame container and associated code entities**

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:20-47]()

---

## Object Instance System

### FrameInstances and FrameInstance

The `FrameInstances` chunk contains the initial placement of all objects within the frame. Each placement is represented by a `FrameInstance` object.

| Field | Type | Description |
|-------|------|-------------|
| `Handle` | `uint` | Unique instance identifier |
| `ObjectInfo` | `uint` | Reference to the `ObjectInfo` index in the global bank |
| `PositionX` | `int` | X-coordinate in the frame |
| `PositionY` | `int` | Y-coordinate in the frame |
| `Layer` | `uint` | The layer index this instance resides on |
| `InstanceFlags` | `BitDict` | Flags such as `Locked` or `CreateOnly` |

The `ReadCCN` method handles version-specific coordinate sizes: Fusion 1.5 uses `short` (2 bytes), while Fusion 2.x uses `int` (4 bytes).

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/FrameInstance.cs:5-50](), [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:27-27]()

---

## Layer and Effect System

### FrameLayers and FrameLayer

The `FrameLayers` chunk (0x3341) manages the stack of layers. Each `FrameLayer` defines visibility, scrolling coefficients, and names.

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs:5-13]()

### FrameLayerEffect and FrameEffects

Fusion 2.5 supports complex visual effects via Ink Effects and HLSL/GLSL Shaders.

- **FrameLayerEffect**: Applied to a specific layer via the `FrameLayerEffects` (0x3345) bank.
- **FrameEffects**: Applied globally to the frame (0x3349).

```mermaid
graph LR
    subgraph "Effect Properties"
        Ink["InkEffect (int)"]
        RGB["RGBCoeff (Color)"]
        Blend["BlendCoeff (byte)"]
    end
    
    subgraph "Shader System"
        SH["ShaderHandle (int)"]
        S["Shader (Class)"]
        SP["ShaderParameters (Array)"]
    end

    FrameLayerEffect --> Ink
    FrameLayerEffect --> RGB
    FrameLayerEffect --> SH
    SH --> S
    S --> SP
```

**Diagram: Visual effect data flow in FrameLayerEffect**

The `RGBCoeff` is stored as BGR bytes in the file. `BlendCoeff` is stored as an inverted byte (`255 - value`) representing transparency. If a `ShaderHandle` is valid (>= 0), the system retrieves the `Shader` from the global `ShaderBank`.

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/FrameLayerEffect.cs:8-53](), [Nebula.Core/Data/Chunks/FrameChunks/FrameEffects.cs:8-52]()

---

## Transition Effects

### FrameTransitionIn and FrameTransitionOut

Transitions are used when switching between frames. They inherit from `TransitionChunk` and utilize `CommonTransitionData`.

**Serialization Details:**
- `Duration`: The length of the effect in milliseconds.
- `ModuleHandle`: Reference to the transition module (DLL/plugin).
- `Color`: A target color for fade-to-color effects.

In MFA format, transitions are preceded by a boolean byte (1 if exists, 0 if not).

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/FrameTransitionIn.cs:6-12](), [Nebula.Core/Data/Chunks/FrameChunks/FrameTransitionOut.cs:6-12](), [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:106-110]()

---

## Frame Metadata Chunks

### FrameRect

Defines the virtual size of the frame, which can be larger than the application window.
- `Left`, `Top`, `Right`, `Bottom` (all `int`).

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/FrameRect.cs:5-16]()

### FramePalette

Stores the 256-color palette for the frame. This is primarily used in 8-bit color modes.

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:26-26]()

### FramePassword

A string chunk (0x3336) used to protect frames in the editor. NebulaFD reads this using `ReadAutoYuniversal` to handle both ANSI and Unicode encodings depending on the `NebulaCore.Yunicode` state.

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:25-25](), [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:87-87]()

---

## Serialization Logic

### CCN Reading (Decompilation)
The `ReadCCN` method in `Frame.cs` implements a chunk-routing loop. It uses `InitChunk` to identify sub-chunks by their ID and dispatch them to their respective `ReadCCN` implementations. It also checks `Parameters.DontIncludeFrames` to support partial decompilation.

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:49-82](), [Nebula.Core/Data/Chunks/Chunk.cs:23-76]()

### MFA Writing (Reconstruction)
The `WriteMFA` method reconstructs the sequential MFA frame structure. This includes writing the `Handle`, `FrameName`, `FrameHeader`, and then serializing the layers, transitions, and object instances in a specific order required by the Fusion 2.5 editor.

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:143-170]()

---

