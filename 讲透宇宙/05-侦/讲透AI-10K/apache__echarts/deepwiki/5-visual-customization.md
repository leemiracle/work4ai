<!-- source: DeepWiki mcp.deepwiki.com · repo apache/echarts · page 5 Visual Customization · fetched 2026-11-19 -->

# Visual Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chart/helper/enableAriaDecalForTree.ts](src/chart/helper/enableAriaDecalForTree.ts)
- [src/chart/sankey/sankeyVisual.ts](src/chart/sankey/sankeyVisual.ts)
- [src/component/aria.ts](src/component/aria.ts)
- [src/component/aria/preprocessor.ts](src/component/aria/preprocessor.ts)
- [src/model/mixin/areaStyle.ts](src/model/mixin/areaStyle.ts)
- [src/model/mixin/itemStyle.ts](src/model/mixin/itemStyle.ts)
- [src/model/mixin/lineStyle.ts](src/model/mixin/lineStyle.ts)
- [src/model/mixin/makeStyleMapper.ts](src/model/mixin/makeStyleMapper.ts)
- [src/model/mixin/palette.ts](src/model/mixin/palette.ts)
- [src/util/decal.ts](src/util/decal.ts)
- [src/visual/aria.ts](src/visual/aria.ts)
- [src/visual/decal.ts](src/visual/decal.ts)
- [src/visual/style.ts](src/visual/style.ts)
- [test/decal.html](test/decal.html)

</details>



This document covers ECharts' visual customization system, focusing on styling, theming, and visual effects. The system provides comprehensive control over colors, fonts, states, animations, and custom visual elements across all chart components.

For component-specific styling, see [Components](#3). For chart-specific visual options, see [Chart Types](#4).

## Visual Styling System

ECharts provides a comprehensive visual styling system that supports colors, gradients, patterns, and complex visual effects. The system is built around flexible type definitions and utility functions that ensure consistent styling across all chart elements. Visual tasks like `seriesStyleTask` and `dataStyleTask` process these styles during the rendering pipeline [src/visual/style.ts:67-171]().

### Color and Visual Types

The core visual types define the foundation for all styling operations in ECharts. 

Title: "Visual Styling and Mapping Architecture"
```mermaid
graph TB
    subgraph "Color and Style Types"
        ColorString["ColorString"]
        ZRColor["ZRColor"]
        LinearGradientObject["LinearGradientObject"]
        RadialGradientObject["RadialGradientObject"]
        PatternObject["PatternObject"]
    end
    
    subgraph "Mapping Utilities"
        ITEM_STYLE_KEY_MAP["ITEM_STYLE_KEY_MAP"]
        LINE_STYLE_KEY_MAP["LINE_STYLE_KEY_MAP"]
        makeStyleMapper["makeStyleMapper()"]
    end
    
    subgraph "Visual Task Handlers"
        seriesStyleTask["seriesStyleTask"]
        dataStyleTask["dataStyleTask"]
    end
    
    ColorString --> ZRColor
    LinearGradientObject --> ZRColor
    RadialGradientObject --> ZRColor
    PatternObject --> ZRColor
    
    ZRColor --> ITEM_STYLE_KEY_MAP
    ZRColor --> LINE_STYLE_KEY_MAP
    
    ITEM_STYLE_KEY_MAP --> makeStyleMapper
    LINE_STYLE_KEY_MAP --> makeStyleMapper
    
    makeStyleMapper --> seriesStyleTask
    makeStyleMapper --> dataStyleTask
```
Sources: [src/util/types.ts:69-86](), [src/visual/style.ts:32-40](), [src/visual/style.ts:67-131](), [src/model/mixin/itemStyle.ts:25-41]()

| Type | Purpose | Examples |
|------|---------|----------|
| `ColorString` | Basic color values | `'#ff0000'`, `'red'`, `'rgba(255,0,0,0.5)'` |
| `LinearGradientObject` | Linear gradients | Directional color transitions |
| `RadialGradientObject` | Radial gradients | Circular color transitions |
| `PatternObject` | Image patterns | Texture fills and backgrounds |

### Visual Properties and Style Mappers

ECharts uses style mappers to translate user options (like `borderColor`) into ZRender-compatible properties (like `stroke`). This logic is encapsulated in `makeStyleMapper` defined in `src/model/mixin/makeStyleMapper.ts` [src/model/mixin/makeStyleMapper.ts:27-53]().

Sources: [src/model/mixin/itemStyle.ts:25-41](), [src/model/mixin/lineStyle.ts:25-37](), [src/visual/style.ts:32-35](), [src/model/mixin/makeStyleMapper.ts:27-53]()

## Graphic Utilities

Low-level primitives for creating and manipulating shapes, paths, symbol factories, and coordinate transformations are handled by graphic utilities wrapping ZRender integration.

For details, see [Graphic Utilities](#5.1).

Sources: [src/util/decal.ts:26](), [src/animation/universalTransition.ts:28]()

## Visual States and Animation

ECharts implements a sophisticated visual states system (`emphasis`, `blur`, `select`) and a universal transition system (`universalTransition`) for complex shape morphing and keyframe animations.

For details, see [Visual States and Animation](#5.2).

### Display States Management

The core states system defines primary display states that trigger visual changes. Styles for these states are often generated automatically via color lifting or opacity adjustments.

| State | Purpose | Trigger |
|-------|---------|---------|
| `normal` | Default appearance | Always active |
| `emphasis` | Hover/highlight state | Mouse hover |
| `blur` | Dimmed appearance | Other elements emphasized |
| `select` | Selection state | Click / API calls |

Sources: [src/model/globalDefault.ts:103-106](), [src/animation/universalTransition.ts:179-191]()

### Universal Transition System

The `universalTransition` system allows for animating between different series types or data levels via ZRender path morphing (`morphPath`).

Sources: [src/animation/universalTransition.ts:20-43](), [src/animation/morphTransitionHelper.ts:110-153]()

## Themes and Internationalization

The theming system manages global defaults, color palettes, accessibility features, and internationalization (i18n).

For details, see [Themes and Internationalization](#5.3).

### ARIA and Decal System

The `ariaVisual` handler applies accessibility labels and decal patterns [src/visual/aria.ts:46-48](). Decals are textures used to distinguish data points without relying solely on color.

Title: "ARIA and Decal Generation Pipeline"
```mermaid
graph TB
    subgraph "Option Source"
        AriaOption["AriaOption"]
        DecalObject["DecalObject"]
    end
    
    subgraph "Visual Handlers"
        ariaVisual["ariaVisual()"]
        decalVisual["decalVisual()"]
        getDecalFromPalette["getDecalFromPalette()"]
    end
    
    subgraph "Pattern Generation"
        createOrUpdatePatternFromDecal["createOrUpdatePatternFromDecal()"]
        decalCache["decalCache (LRU)"]
        brushDecal["brushDecal()"]
    end
    
    AriaOption --> ariaVisual
    ariaVisual --> getDecalFromPalette
    getDecalFromPalette --> createOrUpdatePatternFromDecal
    decalVisual --> createOrUpdatePatternFromDecal
    
    createOrUpdatePatternFromDecal --> decalCache
    createOrUpdatePatternFromDecal --> brushDecal
```
Sources: [src/visual/aria.ts:46-60](), [src/visual/decal.ts:26-51](), [src/util/decal.ts:51-97](), [src/util/decal.ts:146-149]()

---

