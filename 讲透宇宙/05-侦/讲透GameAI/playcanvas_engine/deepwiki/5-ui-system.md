<!-- source: DeepWiki mcp.deepwiki.com · repo playcanvas/engine · page 5 UI System · fetched 2026-11-12 -->

# UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/components/element/component.js
- src/framework/components/element/image-element.js
- src/framework/components/element/system.js
- src/framework/components/element/text-element.js
- src/framework/components/screen/component.js
- src/framework/components/screen/system.js
- src/framework/components/sprite/component.js
- src/framework/components/sprite/sprite-animation-clip.js
- src/framework/components/sprite/system.js
- src/framework/parsers/material/json-standard-material.js
- src/scene/materials/standard-material-validator.js
- src/scene/sprite.js
- src/scene/texture-atlas.js

</details>



The UI System provides 2D user interface functionality for the PlayCanvas Engine. It consists of screen-space and world-space UI rendering capabilities built around the ScreenComponent and ElementComponent hierarchy. The system supports text rendering, image display with 9-slicing, sprite animations, input handling, and sophisticated layout through anchoring and pivot points.

For information about layout components that organize UI elements, see [Layout Components](#4). For information about interactive UI components like buttons and scrollbars, see the respective component documentation.

---

## System Architecture

The UI System is organized around three main component types that work together to create user interfaces:

```mermaid
graph TB
    subgraph "UI Component Hierarchy"
        Screen["ScreenComponent<br/>UI Container"]
        Element["ElementComponent<br/>Core UI Element"]
        Sprite["SpriteComponent<br/>2D Sprite Rendering"]
    end
    
    subgraph "Element Types"
        Group["ELEMENTTYPE_GROUP<br/>Layout Container"]
        Image["ELEMENTTYPE_IMAGE<br/>Image Rendering"]
        Text["ELEMENTTYPE_TEXT<br/>Text Rendering"]
    end
    
    subgraph "Rendering Implementations"
        ImageElement["ImageElement<br/>src/framework/components/element/image-element.js"]
        TextElement["TextElement<br/>src/framework/components/element/text-element.js"]
        ImageRenderable["ImageRenderable<br/>Mesh + Material"]
    end
    
    subgraph "Systems"
        ElementSystem["ElementComponentSystem<br/>src/framework/components/element/system.js"]
        ScreenSystem["ScreenComponentSystem<br/>src/framework/components/screen/system.js"]
        SpriteSystem["SpriteComponentSystem<br/>src/framework/components/sprite/system.js"]
    end
    
    Screen --> Element
    Element --> Group
    Element --> Image
    Element --> Text
    
    Image --> ImageElement
    Text --> TextElement
    ImageElement --> ImageRenderable
    
    ElementSystem -.manages.-> Element
    ScreenSystem -.manages.-> Screen
    SpriteSystem -.manages.-> Sprite
    
    ImageRenderable -.uses.-> Materials["StandardMaterial<br/>UI Shaders"]
```

**Sources:** [src/framework/components/element/component.js:1-89](), [src/framework/components/element/system.js:1-40](), [src/framework/components/screen/component.js:1-56]()

---

## ScreenComponent

The ScreenComponent defines a rectangular area where UI elements are rendered. It acts as the root container for UI hierarchies and controls whether elements render in screen space (2D overlay) or world space (3D).

### Screen Space vs World Space

```mermaid
graph LR
    subgraph "Screen Space (2D)"
        SS["screenSpace: true"]
        SS --> Resolution["Uses device resolution"]
        SS --> DepthTest["depthTest: false"]
        SS --> Priority["priority for ordering"]
    end
    
    subgraph "World Space (3D)"
        WS["screenSpace: false"]
        WS --> Custom["Custom resolution"]
        WS --> Depth["depthTest: true"]
        WS --> Transform["Uses 3D transform"]
    end
```

**Key Properties:**
- `screenSpace` - Boolean determining 2D overlay vs 3D rendering
- `resolution` - Width and height in pixels (auto-set for screen space)
- `referenceResolution` - Design resolution for scaling calculations
- `scaleMode` - How to scale UI (NONE or BLEND)
- `scaleBlend` - Blend between width and height scaling (0-1)
- `priority` - Render order for screen space screens (0-127)

**Sources:** [src/framework/components/screen/component.js:56-383](), [src/framework/components/screen/system.js:19-160]()

### Scale Calculation

The screen scale is computed using logarithmic blending between width and height ratios:

```mermaid
graph TD
    Actual["Actual Resolution<br/>device.width × device.height"]
    Reference["Reference Resolution<br/>referenceResolution"]
    
    Actual --> ScaleX["scaleX = log2(width/refWidth)"]
    Actual --> ScaleY["scaleY = log2(height/refHeight)"]
    
    ScaleX --> Blend["blend = scaleX × (1-scaleBlend)<br/>+ scaleY × scaleBlend"]
    ScaleY --> Blend
    
    Blend --> Final["scale = 2^blend"]
```

**Sources:** [src/framework/components/screen/component.js:154-165]()

---

## ElementComponent

The ElementComponent is the core building block for UI. It can be one of three types: GROUP (container), IMAGE (textured quad), or TEXT (rendered text).

### Element Type System

```mermaid
graph TB
    EC["ElementComponent"]
    
    EC --> SetType["set type(value)"]
    
    SetType --> CheckGroup{value === GROUP?}
    SetType --> CheckImage{value === IMAGE?}
    SetType --> CheckText{value === TEXT?}
    
    CheckGroup -->|Yes| NoImpl["No implementation<br/>Pure container"]
    CheckImage -->|Yes| CreateImage["new ImageElement(this)<br/>this._image"]
    CheckText -->|Yes| CreateText["new TextElement(this)<br/>this._text"]
    
    CreateImage --> DestroyOld["Destroy old _text<br/>if exists"]
    CreateText --> DestroyOld2["Destroy old _image<br/>if exists"]
```

**Sources:** [src/framework/components/element/component.js:950-978]()

### Coordinate Systems

Elements use multiple coordinate systems for positioning and rendering:

| Coordinate System | Description | Properties |
|------------------|-------------|------------|
| **Local** | Element's position relative to parent | `entity.localPosition` |
| **Anchor** | Attachment point to parent (0-1 normalized) | `anchor` (Vec4: left, bottom, right, top) |
| **Pivot** | Element's origin point (0-1 normalized) | `pivot` (Vec2: x, y) |
| **Margin** | Distance from anchor edges | `margin` (Vec4: left, bottom, right, top) |
| **Screen** | Position in screen space coordinates | `screenCorners` |
| **Canvas** | Position in canvas pixel coordinates | `canvasCorners` |
| **World** | Position in 3D world space | `worldCorners` |

**Sources:** [src/framework/components/element/component.js:254-333](), [src/framework/components/element/component.js:446-475]()

### Anchor System

Anchors determine how an element attaches to its parent:

```mermaid
graph TD
    Anchor["anchor: Vec4(left, bottom, right, top)"]
    
    Anchor --> Split{Split anchors?}
    
    Split -->|"left ≠ right<br/>OR bottom ≠ top"| Stretch["Element stretches<br/>with parent"]
    Split -->|"Uniform anchors"| Fixed["Fixed size<br/>uses width/height"]
    
    Stretch --> Margin["margin defines<br/>distance from edges"]
    Fixed --> WH["width/height<br/>define size"]
    
    Margin --> Example1["anchor: [0,0,1,1]<br/>margin: [10,10,10,10]<br/>= 10px from all edges"]
    WH --> Example2["anchor: [0.5,0.5,0.5,0.5]<br/>width: 100, height: 50<br/>= centered, fixed size"]
```

**Sources:** [src/framework/components/element/component.js:431-476](), [src/framework/components/element/component.js:402-412]()

---

## Text Rendering

The TextElement class handles text rendering with support for bitmap and MSDF (multi-channel signed distance field) fonts.

### Text Rendering Pipeline

```mermaid
graph TD
    SetText["setText(text)"]
    
    SetText --> Unicode["Unicode conversion<br/>if unicodeConverter enabled"]
    Unicode --> Normalize["String normalization<br/>text.normalize('NFC')"]
    Normalize --> Symbols["Extract symbols<br/>string.getSymbols()"]
    
    Symbols --> Markup{enableMarkup?}
    
    Markup -->|Yes| ParseMarkup["Markup.evaluate()<br/>Extract tags + colors"]
    Markup -->|No| NoMarkup["symbols as-is"]
    
    ParseMarkup --> RTL{rtlReorder?}
    NoMarkup --> RTL
    
    RTL -->|Yes| Reorder["Reorder for RTL<br/>using bidi algorithm"]
    RTL -->|No| LTR["Keep LTR order"]
    
    Reorder --> BuildMesh["_updateText()<br/>Build mesh geometry"]
    LTR --> BuildMesh
    
    BuildMesh --> VertexData["Positions, UVs, Colors<br/>Normals, Indices"]
    VertexData --> MeshInstance["Create/Update<br/>MeshInstance"]
```

**Sources:** [src/framework/components/element/text-element.js:315-726]()

### Text Mesh Structure

Each character is rendered as a quad with custom vertex attributes:

```mermaid
graph LR
    subgraph "Vertex Attributes"
        Pos["POSITION<br/>3 floats"]
        Norm["NORMAL<br/>3 floats"]
        UV["TEXCOORD0<br/>2 floats"]
        Color["COLOR<br/>4 bytes"]
        Outline["ATTR8 (outline)<br/>3 floats"]
        Shadow["ATTR9 (shadow)<br/>3 floats"]
    end
    
    subgraph "Per-Character Data"
        Glyph["Font glyph data"]
        Glyph --> Position["x,y offset<br/>width, height"]
        Glyph --> TexCoords["UV coordinates<br/>in font atlas"]
        
        Position --> Pos
        TexCoords --> UV
    end
    
    subgraph "Markup Support"
        Tags["Markup tags"]
        Tags --> ColorPalette["Color palette<br/>per-symbol indices"]
        Tags --> OutlinePalette["Outline palette<br/>color + thickness"]
        Tags --> ShadowPalette["Shadow palette<br/>color + offset"]
        
        ColorPalette --> Color
        OutlinePalette --> Outline
        ShadowPalette --> Shadow
    end
```

**Sources:** [src/framework/components/element/text-element.js:23-71](), [src/framework/components/element/text-element.js:387-593]()

### Font Types

| Font Type | Description | Shader | Advantages |
|-----------|-------------|--------|------------|
| **FONT_BITMAP** | Rasterized bitmap font | Uses emissiveMap + opacityMap | Simple, fast |
| **FONT_MSDF** | Multi-channel signed distance field | Uses msdfMap | Scalable, crisp at any size |

**Sources:** [src/framework/components/element/text-element.js:755-774](), [src/framework/components/element/system.js:338-390]()

### Text Layout Properties

```javascript
// Text wrapping and sizing
autoWidth: boolean          // Calculate width from text
autoHeight: boolean         // Calculate height from text
wrapLines: boolean          // Wrap to element width
maxLines: number            // Maximum lines (-1 = unlimited)

// Font sizing
fontSize: number            // Font size in pixels
minFontSize: number         // Minimum for auto-fitting
maxFontSize: number         // Maximum for auto-fitting
autoFitWidth: boolean       // Auto-size font to fit width
autoFitHeight: boolean      // Auto-size font to fit height

// Spacing and alignment
spacing: number             // Character spacing multiplier
lineHeight: number          // Line height in pixels
alignment: Vec2             // Horizontal/vertical (0-1)
```

**Sources:** [src/framework/components/element/text-element.js:148-168](), [src/framework/components/element/component.js:1143-1254]()

---

## Image Rendering

The ImageElement class renders textured quads with support for 9-slicing and tiling.

### Image Rendering Architecture

```mermaid
graph TB
    IE["ImageElement"]
    
    IE --> Renderable["ImageRenderable"]
    
    Renderable --> Model["Model<br/>Contains meshes"]
    Renderable --> Node["GraphNode<br/>Transform node"]
    Renderable --> MeshInst["MeshInstance<br/>Primary render"]
    Renderable --> UnmaskMI["unmaskMeshInstance<br/>For masking"]
    
    Model --> Entity["Added to entity<br/>as child"]
    
    IE --> Assets["Asset References"]
    Assets --> TexAsset["textureAsset"]
    Assets --> MatAsset["materialAsset"]
    Assets --> SpriteAsset["spriteAsset"]
    
    IE --> Mesh["Mesh Creation"]
    Mesh --> Simple["Simple quad<br/>4 vertices, tristrip"]
    Mesh --> NineSlice["9-slice mesh<br/>from sprite"]
    
    Mesh --> Update["_updateMesh()"]
    Update --> FitMode["Apply fit mode<br/>STRETCH/CONTAIN/COVER"]
```

**Sources:** [src/framework/components/element/image-element.js:41-274](), [src/framework/components/element/image-element.js:276-365]()

### 9-Slicing System

9-slicing divides an image into 9 regions that scale independently, preserving corner and edge appearance:

```mermaid
graph TD
    subgraph "9-Slice Regions"
        TL["Top-Left<br/>(no scale)"]
        T["Top<br/>(scale X)"]
        TR["Top-Right<br/>(no scale)"]
        L["Left<br/>(scale Y)"]
        C["Center<br/>(scale X,Y)"]
        R["Right<br/>(scale Y)"]
        BL["Bottom-Left<br/>(no scale)"]
        B["Bottom<br/>(scale X)"]
        BR["Bottom-Right<br/>(no scale)"]
    end
    
    Frame["Sprite Frame"]
    Frame --> Border["border: Vec4<br/>left,bottom,right,top<br/>in pixels"]
    Border --> Inner["innerOffset<br/>normalized border"]
    Border --> Outer["outerScale<br/>target size"]
    
    Inner --> Shader["Shader parameters"]
    Outer --> Shader
    
    Shader --> Material["9-slice material<br/>nineSlicedMode"]
```

**Sources:** [src/framework/components/element/image-element.js:506-563]()

### Render Modes

| Mode | Description | Usage |
|------|-------------|-------|
| **SPRITE_RENDERMODE_SIMPLE** | Single quad with texture | Basic images, icons |
| **SPRITE_RENDERMODE_SLICED** | 9-slice with stretched regions | UI panels, buttons |
| **SPRITE_RENDERMODE_TILED** | 9-slice with tiled regions | Repeating backgrounds |

**Sources:** [src/framework/components/element/image-element.js:406-408]()

### Image Mesh Creation

```mermaid
graph TD
    Create["_createMesh()"]
    
    Create --> VertexFormat["VertexFormat<br/>POSITION, NORMAL, TEXCOORD0"]
    
    VertexFormat --> VertexBuffer["VertexBuffer<br/>4 vertices, tristrip"]
    
    VertexBuffer --> Vertices["Vertex data:<br/>- positions (pivot-adjusted)<br/>- normals (0,0,-1)<br/>- UVs (from rect)"]
    
    Vertices --> Mesh["new Mesh(device)"]
    
    Mesh --> Primitive["primitive[0]:<br/>type: TRISTRIP<br/>base: 0, count: 4<br/>indexed: false"]
    
    Primitive --> AABB["AABB from corners"]
```

**Sources:** [src/framework/components/element/image-element.js:428-479]()

### Fit Modes

```mermaid
graph TD
    FitMode{fitMode}
    
    FitMode -->|FITMODE_STRETCH| Stretch["Use element size<br/>as-is"]
    FitMode -->|FITMODE_CONTAIN| Contain["Scale to fit inside<br/>preserve aspect ratio"]
    FitMode -->|FITMODE_COVER| Cover["Scale to cover<br/>preserve aspect ratio"]
    
    Contain --> CheckRatio{"actual ratio<br/>> target ratio?"}
    CheckRatio -->|Yes| UseHeight["width = height × aspect"]
    CheckRatio -->|No| UseWidth["height = width / aspect"]
    
    Cover --> CheckRatio2{"actual ratio<br/>< target ratio?"}
    CheckRatio2 -->|Yes| UseHeight2["width = height × aspect"]
    CheckRatio2 -->|No| UseWidth2["height = width / aspect"]
```

**Sources:** [src/framework/components/element/image-element.js:486-497]()

---

## Sprite Rendering

The SpriteComponent provides 2D sprite rendering with animation support. While related to the UI system, it can also be used in world space for 2D game objects.

### Sprite Animation System

```mermaid
graph TB
    SC["SpriteComponent"]
    
    SC --> Type{type}
    
    Type -->|SIMPLE| Simple["Single frame<br/>spriteAsset property"]
    Type -->|ANIMATED| Animated["Animation clips<br/>clips dictionary"]
    
    Simple --> DefaultClip["_defaultClip<br/>SpriteAnimationClip"]
    
    Animated --> ClipDict["clips: Object<string, Clip>"]
    ClipDict --> Clip1["Clip: name, fps, loop"]
    ClipDict --> Clip2["Clip: spriteAsset"]
    
    Clip1 --> Current["_currentClip"]
    Current --> Update["_update(dt)<br/>Advance frame"]
    
    Update --> Events["Events:<br/>play, pause, resume<br/>stop, end, loop"]
```

**Sources:** [src/framework/components/sprite/component.js:40-204](), [src/framework/components/sprite/sprite-animation-clip.js:1-100]()

### Sprite vs Element Comparison

| Feature | SpriteComponent | ElementComponent (IMAGE) |
|---------|-----------------|--------------------------|
| **Anchoring** | No | Yes (parent-relative) |
| **Screen Space** | Can use layers | Via ScreenComponent |
| **Animation** | Built-in clips | Manual frame changes |
| **9-Slicing** | Yes | Yes |
| **Batching** | Yes | Yes |
| **Input Events** | No | Yes (via useInput) |

**Sources:** [src/framework/components/sprite/component.js:139-204](), [src/framework/components/element/component.js:89-334]()

---

## Materials and Shaders

The UI System uses specialized StandardMaterial configurations for rendering.

### Material Types

```mermaid
graph TB
    ElementSystem["ElementComponentSystem"]
    
    ElementSystem --> ImageMats["Image Materials"]
    ElementSystem --> TextMats["Text Materials"]
    
    subgraph "Image Material Variants"
        ImageMats --> DefaultImg["defaultImageMaterial"]
        ImageMats --> ScreenImg["defaultScreenSpaceImageMaterial"]
        ImageMats --> Mask["defaultImageMaskMaterial"]
        ImageMats --> Slice9["default9SlicedMaterial"]
        ImageMats --> Tile9["default9TiledMaterial"]
    end
    
    subgraph "Text Material Variants"
        TextMats --> BitmapText["Bitmap font material"]
        TextMats --> MsdfText["MSDF font material"]
        TextMats --> ScreenText["Screen space variants"]
    end
    
    subgraph "Material Properties"
        Props["Common properties:"]
        Props --> Emissive["emissive: (1,1,1)<br/>for color tinting"]
        Props --> Blend["blendType: PREMULTIPLIED"]
        Props --> Lighting["useLighting: false"]
        Props --> Depth["depthWrite: false"]
    end
```

**Sources:** [src/framework/components/element/system.js:59-76](), [src/framework/components/element/system.js:338-408]()

### Material Creation Logic

```javascript
// Image element material selection
getImageElementMaterial(screenSpace, mask, nineSliced, nineSliceTiled)
    if (screenSpace)
        if (mask)
            return nineSliced ? screenSpaceMask9Sliced :
                   nineSliceTiled ? screenSpaceMask9Tiled :
                   screenSpaceMask
        else
            return nineSliced ? screenSpace9Sliced :
                   nineSliceTiled ? screenSpace9Tiled :
                   screenSpaceImage
    else
        if (mask)
            return nineSliced ? mask9Sliced :
                   nineSliceTiled ? mask9Tiled :
                   maskMaterial
        else
            return nineSliced ? image9Sliced :
                   nineSliceTiled ? image9Tiled :
                   defaultImageMaterial
```

**Sources:** [src/framework/components/element/system.js:410-539]()

### Shader Parameters

| Element Type | Key Parameters | Purpose |
|--------------|----------------|---------|
| **Image** | `material_emissive` | RGB color tint |
| | `material_opacity` | Alpha transparency |
| | `texture_emissiveMap` | Main texture |
| | `texture_opacityMap` | Alpha texture |
| | `innerOffset` | 9-slice inner borders |
| | `outerScale` | 9-slice outer size |
| | `atlasRect` | Sprite atlas UV rect |
| **Text** | `material_emissive` | Text color |
| | `material_opacity` | Text alpha |
| | `font_sdfIntensity` | MSDF intensity |
| | `font_pxrange` | MSDF pixel range |
| | `outline_color` | Outline color |
| | `outline_thickness` | Outline thickness |
| | `shadow_color` | Shadow color |
| | `shadow_offset` | Shadow offset |

**Sources:** [src/framework/components/element/image-element.js:26-32](), [src/framework/components/element/text-element.js:26-32]()

---

## Draw Order and Rendering

UI elements are rendered in a specific order determined by their position in the hierarchy and explicit draw order values.

### Draw Order Calculation

```mermaid
graph TD
    DrawOrder["drawOrder calculation"]
    
    DrawOrder --> Priority["Screen priority<br/>(top 8 bits)"]
    DrawOrder --> Hierarchy["Hierarchy position<br/>(bottom 24 bits)"]
    
    Priority --> Shift["priority << 24"]
    Hierarchy --> Sync["syncDrawOrder()"]
    
    Sync --> Traverse["Depth-first traversal<br/>of entity hierarchy"]
    Traverse --> Increment["Increment counter<br/>for each element"]
    
    Shift --> Combine["drawOrder =<br/>(priority << 24) + order"]
    Increment --> Combine
    
    Combine --> MeshInstance["Set on MeshInstance"]
```

**Sources:** [src/framework/components/element/component.js:619-642](), [src/framework/components/screen/component.js:90-133]()

### Draw Order Sync Process

```mermaid
sequenceDiagram
    participant User
    participant Screen
    participant Queue
    participant System
    
    User->>Screen: syncDrawOrder()
    Screen->>Queue: queueDrawOrderSync()
    
    Note over Queue: First queued sync<br/>attaches prerender listener
    
    Queue->>System: app.once('prerender')
    
    Note over System: Before rendering
    
    System->>Queue: processDrawOrderSyncQueue()
    Queue->>Screen: _processDrawOrderSync()
    Screen->>Screen: _recurseDrawOrderSync(entity)
    
    loop For each child
        Screen->>Screen: Set element.drawOrder
        Screen->>Screen: Set particlesystem.drawOrder
    end
    
    Screen->>Screen: fire('syncdraworder')
```

**Sources:** [src/framework/components/screen/component.js:95-133](), [src/framework/components/screen/system.js:132-155]()

---

## Input Handling

Elements can receive mouse and touch input events when `useInput` is enabled.

### Input Event System

```mermaid
graph TB
    Element["ElementComponent<br/>useInput: true"]
    
    Element --> ElementInput["app.elementInput<br/>ElementInput system"]
    
    ElementInput --> Events["Events fired:"]
    
    Events --> Mouse["Mouse events:<br/>mousedown, mouseup<br/>mouseenter, mouseleave<br/>mousemove, mousewheel<br/>click"]
    
    Events --> Touch["Touch events:<br/>touchstart, touchend<br/>touchmove, touchcancel"]
    
    Mouse --> Handlers["Event handlers<br/>receive ElementMouseEvent"]
    Touch --> Handlers2["Event handlers<br/>receive ElementTouchEvent"]
```

**Sources:** [src/framework/components/element/component.js:91-221](), [src/framework/components/element/component.js:985-1016]()

### Input Setup

```javascript
// Enable input on an element
element.useInput = true;

// Listen for events
entity.element.on('click', (event) => {
    console.log('Clicked at', event.x, event.y);
});

entity.element.on('mouseenter', (event) => {
    // Mouse entered element bounds
});

entity.element.on('touchstart', (event) => {
    // Touch began on element
});
```

**Sources:** [src/framework/components/element/component.js:985-1007]()

---

## Masking and Stencil Operations

Elements can act as masks to clip child elements using the stencil buffer.

### Mask System

```mermaid
graph TB
    ImageElement --> Mask{mask property}
    
    Mask -->|true| EnableMask["Element becomes mask"]
    Mask -->|false| NoMask["Normal rendering"]
    
    EnableMask --> StencilRef["Assign _maskRef<br/>(increments per mask)"]
    
    StencilRef --> MaskMaterial["Use mask material<br/>Writes to stencil"]
    
    MaskMaterial --> StencilParams["StencilParameters:<br/>- alphaTest: 1<br/>- color writes: false<br/>- func: ALWAYS<br/>- op: INCREMENT"]
    
    StencilRef --> Children["Child elements"]
    Children --> ChildStencil["StencilParameters:<br/>- func: EQUAL<br/>- ref: parent _maskRef"]
    
    EnableMask --> Unmask["unmaskMeshInstance"]
    Unmask --> UnmaskDraw["Rendered after children<br/>Decrements stencil"]
```

**Sources:** [src/framework/components/element/image-element.js:95-133](), [src/framework/components/element/component.js:6-10]()

### Masking Implementation

```javascript
// Create a mask element
imageElement.mask = true;

// Mask material setup
material.alphaTest = 1;           // Only render opaque pixels
material.redWrite = false;        // Don't write color
material.greenWrite = false;
material.blueWrite = false;
material.alphaWrite = false;
material.stencilFront = new StencilParameters({
    func: FUNC_ALWAYS,            // Always pass test
    ref: maskRef,                 // Stencil reference value
    zfail: STENCILOP_INCREMENT    // Increment on render
});

// Child elements test against mask
childMaterial.stencilFront = new StencilParameters({
    func: FUNC_EQUAL,             // Pass if equal to ref
    ref: maskRef                  // Match parent's ref
});

// Unmask mesh decrements after children
unmaskStencil.zfail = STENCILOP_DECREMENT;
```

**Sources:** [src/framework/components/element/image-element.js:671-678](), [src/framework/components/element/component.js:6-10]()

---

## Performance Considerations

### Batching

Elements can be grouped into batches to reduce draw calls:

```javascript
element.batchGroupId = 1;  // Assign to batch group

// Elements with same material and batch group
// are automatically batched together
```

**Sources:** [src/framework/components/element/component.js:482-514](), [src/framework/components/sprite/component.js:567-587]()

### Culling

Screen space elements support frustum culling and screen-space culling:

```javascript
// Enable culling for screen space
screen.cull = true;

// Elements check visibility per camera
element._isScreenCulled();  // Returns true if screen.cull enabled
element.isVisibleForCamera(camera);  // Custom visibility check
```

**Sources:** [src/framework/components/screen/component.js:82-83](), [src/framework/components/element/image-element.js:217-235]()

### Text Optimization

- Text meshes are only rebuilt when text or formatting changes
- Multiple textures are used when characters exceed atlas capacity
- Mesh info is cached and reused where possible

**Sources:** [src/framework/components/element/text-element.js:599-726]()

---

## Integration with Other Systems

### Layer System

UI elements are assigned to layers for rendering control:

```javascript
element.layers = [LAYERID_UI];  // Default UI layer
sprite.layers = [LAYERID_WORLD];  // World layer for sprites
```

**Sources:** [src/framework/components/element/component.js:321-323](), [src/framework/components/element/component.js:677-703]()

### Asset System

UI components reference assets that are loaded asynchronously:

```javascript
// Font asset for text
element.fontAsset = fontAssetId;

// Texture asset for images  
element.textureAsset = textureAssetId;

// Sprite asset for images/sprites
element.spriteAsset = spriteAssetId;
sprite.spriteAsset = spriteAssetId;

// Material asset for custom materials
element.materialAsset = materialAssetId;
```

**Sources:** [src/framework/components/element/text-element.js:136-141](), [src/framework/components/element/image-element.js:283-300]()

### Localization

Text elements integrate with the i18n system:

```javascript
// Set localization key
element.key = 'ui.welcome_message';

// System automatically updates text when locale changes
this._system.app.i18n.on('locale:set', this._onLocaleSet, this);
```

**Sources:** [src/framework/components/element/text-element.js:217-220](), [src/framework/components/element/text-element.js:288-312]()

---

