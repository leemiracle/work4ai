<!-- source: DeepWiki mcp.deepwiki.com · repo pixijs/pixijs · page 7 Text System · fetched 2026-11-12 -->

# Text System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/scene/graphics/__tests__/Graphics.Destroy.test.ts
- src/scene/graphics/shared/fill/FillGradient.ts
- src/scene/graphics/shared/fill/FillPattern.ts
- src/scene/text-html/BatchableHTMLText.ts
- src/scene/text/TextStyle.ts
- src/scene/text/canvas/BatchableText.ts
- src/scene/text/canvas/CanvasTextSystem.ts
- src/scene/text/utils/generateTextStyleKey.ts
- src/utils/data/uid.ts

</details>



The Text System provides comprehensive text rendering capabilities in PixiJS, supporting rich typography, styling, and multiple rendering backends. It handles text display objects, style management, texture generation, and efficient rendering through canvas-based, bitmap-based, and HTML/SVG-based approaches.

For information about the broader rendering pipeline that text participates in, see [Rendering Pipeline](#3.1). For details about the graphics fill system used by text styling, see [Graphics and Effects](#8).

## Text System Architecture

The text system consists of several interconnected components that work together to render styled text efficiently across different technologies:

```mermaid
graph TB
    subgraph "Display Objects (Scene Graph)"
        TEXT["Text"]
        HTMLTEXT["HTMLText"]
        BITMAPTEXT["BitmapText"]
    end
    
    subgraph "Styling & Data"
        TEXTSTYLE["TextStyle"]
        BITMAPFONT["BitmapFont / DynamicBitmapFont"]
        METRICS["CanvasTextMetrics"]
    end
    
    subgraph "Systems (Renderer)"
        CANVASSYS["CanvasRendererTextSystem"]
        HTMLSYS["HTMLTextSystem"]
        BITMAPMGR["BitmapFontManager"]
    end
    
    subgraph "Batching & GPU"
        BATCHTEXT["BatchableText"]
        BATCHHTML["BatchableHTMLText"]
        SPRITEBATCH["BatchableSprite (Bitmap)"]
    end

    TEXT --> TEXTSTYLE
    HTMLTEXT --> TEXTSTYLE
    BITMAPTEXT --> TEXTSTYLE
    
    TEXTSTYLE --> METRICS
    
    TEXT -.-> CANVASSYS
    HTMLTEXT -.-> HTMLSYS
    BITMAPTEXT -.-> BITMAPMGR
    
    CANVASSYS --> BATCHTEXT
    HTMLSYS --> BATCHHTML
    BITMAPMGR --> SPRITEBATCH
```

The system supports three primary text rendering approaches:
1. **Canvas-based**: Renders text to a temporary canvas to create a texture.
2. **HTML/SVG-based**: Uses the browser's DOM engine to render complex CSS/HTML as an image.
3. **Bitmap-based**: Uses a texture atlas of pre-rendered (or dynamically rendered) glyphs for high-performance rendering.

Sources: [src/scene/text/canvas/CanvasTextSystem.ts:11-25](), [src/scene/text-html/HTMLTextSystem.ts:30-40](), [src/scene/text-bitmap/BitmapFontManager.ts:71-170]()

## Text Style System

The `TextStyle` class provides comprehensive styling options for text rendering, supporting fonts, colors, effects, and layout properties.

### Styling Options
- **Font**: `fontFamily`, `fontSize`, `fontStyle` (normal/italic/oblique), `fontWeight`, and `fontVariant` [src/scene/text/TextStyle.ts:76-230]().
- **Fill & Stroke**: Supports solid colors, `FillGradient` (linear/radial), and `FillPattern` [src/scene/text/TextStyle.ts:42-74]().
- **Effects**: `dropShadow` (color, blur, distance, angle) and standard PixiJS `filters` [src/scene/text/utils/generateTextStyleKey.ts:94-105]().
- **Layout**: `align` (left/center/right/justify), `lineHeight`, `letterSpacing`, `wordWrap`, and `whiteSpace` handling [src/scene/text/TextStyle.ts:8-22]().

For details on advanced styling, gradients, and patterns, see [Text Styling](#7.1).

Sources: [src/scene/text/TextStyle.ts:1-230](), [src/scene/text/utils/generateTextStyleKey.ts:8-26]()

## Text Rendering Backends

PixiJS provides specialized systems for different rendering strategies:

### Canvas Text Rendering
The `CanvasRendererTextSystem` manages text rendered via the Canvas2D API. It utilizes `CanvasTextMetrics` to calculate precise text bounds and line wrapping before drawing to a `TextureSource`.
- **Metrics**: `CanvasTextMetrics.measureText` handles grapheme segmentation and word wrapping [src/scene/text/canvas/CanvasTextMetrics.ts:154-180]().
- **Caching**: Textures are cached based on a unique `styleKey` generated from the style properties [src/scene/text/utils/generateTextStyleKey.ts:35-54]().

Sources: [src/scene/text/canvas/CanvasTextSystem.ts:11-25](), [src/scene/text/utils/generateTextStyleKey.ts:35-54]()

### HTML Text Rendering
The `HTMLTextSystem` leverages the browser's ability to render HTML/CSS.
- **SVG Pipeline**: Converts text and styles into an SVG string, loads it as an image, and uploads it to the GPU [src/scene/text-html/HTMLTextSystem.ts:167-195]().
- **Platform Compatibility**: Handles WebGPU-specific CORS issues and Safari font loading quirks by using temporary canvases when necessary [src/scene/text-html/HTMLTextSystem.ts:43-60]().

Sources: [src/scene/text-html/HTMLTextSystem.ts:43-60](), [src/scene/text-html/HTMLTextSystem.ts:167-195]()

### Bitmap Text Rendering
Managed by `BitmapFontManager`, this system is the most performant for frequently changing text.
- **Static Fonts**: Uses pre-generated XML or text-based font atlases [src/scene/text-bitmap/asset/bitmapFontXMLParser.ts:1-10]().
- **Dynamic Fonts**: `DynamicBitmapFont` generates glyphs on-the-fly as they are needed in the scene, caching them into a texture atlas [src/scene/text-bitmap/DynamicBitmapFont.ts:37-60]().

For details on metrics, layout, and specific renderer implementations, see [Text Rendering](#7.2).

Sources: [src/scene/text-bitmap/DynamicBitmapFont.ts:37-60](), [src/scene/text-bitmap/asset/bitmapFontXMLParser.ts:1-10]()

## Resource and Memory Management

The text system implements sophisticated caching and cleanup to prevent memory leaks:

| Component | Mechanism | File Reference |
|-----------|-----------|----------------|
| **Texture Caching** | `_activeTextures` map tracks textures by `styleKey` | [src/scene/text-html/HTMLTextSystem.ts:50-54]() |
| **Ref Counting** | `usageCount` increments when a text object uses a style; decrements on destroy | [src/scene/text-html/HTMLTextSystem.ts:123-155]() |
| **Texture Pooling** | `TexturePool` and `CanvasPool` are used to recycle resources | [src/scene/text-html/HTMLTextSystem.ts:3-5]() |
| **GPU Data** | `BatchableText` objects hold temporary GPU state for the batcher | [src/scene/text/canvas/BatchableText.ts:4-7]() |

### Layout and Metrics Flow
When text changes, the system performs a layout pass to determine the geometry:

```mermaid
graph LR
    subgraph "Input"
        STR["String Content"]
        STYLE["TextStyle"]
    end
    
    subgraph "Layout Engine"
        TOKEN["textTokenization"]
        WRAP["wordWrap"]
        METRIC["CanvasTextMetrics"]
    end
    
    subgraph "Output"
        LAYDATA["BitmapTextLayoutData"]
        GLYPHS["Char Positions"]
    end

    STR --> TOKEN
    STYLE --> WRAP
    TOKEN --> WRAP
    WRAP --> METRIC
    METRIC --> LAYDATA
    LAYDATA --> GLYPHS
```

Sources: [src/scene/text-bitmap/utils/getBitmapTextLayout.ts:42-61](), [src/scene/text/canvas/CanvasTextMetrics.ts:59-87](), [src/scene/text/canvas/utils/textTokenization.ts:1-10]()

## Performance Considerations
- **Texture Sizes**: PixiJS often rounds text textures to power-of-two (Po2) dimensions for better GPU compatibility [src/scene/text/utils/getPo2TextureFromSource.ts:10-20]().
- **Batching**: Both `Text` and `HTMLText` produce batchable objects (`BatchableText`, `BatchableHTMLText`) that allow multiple text strings to be drawn in a single GPU call if they share a texture atlas or style [src/scene/text/canvas/BatchableText.ts:1-7](), [src/scene/text-html/BatchableHTMLText.ts:9-12]().
- **Bitmap Scaling**: `BitmapText` is scaled via the `fontSize / baseMeasurementFontSize` ratio, avoiding expensive re-renders when simply resizing text [src/scene/text-bitmap/utils/getBitmapTextLayout.ts:53-54]().

Sources: [src/scene/text/utils/getPo2TextureFromSource.ts:10-59](), [src/scene/text-bitmap/utils/getBitmapTextLayout.ts:49-61](), [src/scene/text/canvas/BatchableText.ts:1-7](), [src/scene/text-html/BatchableHTMLText.ts:9-12]()

---

