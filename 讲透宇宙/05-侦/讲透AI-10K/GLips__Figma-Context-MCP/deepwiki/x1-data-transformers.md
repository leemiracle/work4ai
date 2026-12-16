<!-- source: DeepWiki mcp.deepwiki.com · repo GLips/Figma-Context-MCP · extra page Data Transformers · fetched 2026-11-19 -->

# Data Transformers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tests/effects.test.ts](src/tests/effects.test.ts)
- [src/tests/gradient.test.ts](src/tests/gradient.test.ts)
- [src/tests/layout-alignment.test.ts](src/tests/layout-alignment.test.ts)
- [src/tests/rich-text.test.ts](src/tests/rich-text.test.ts)
- [src/transformers/effects.ts](src/transformers/effects.ts)
- [src/transformers/layout.ts](src/transformers/layout.ts)
- [src/transformers/layout/common.ts](src/transformers/layout/common.ts)
- [src/transformers/layout/flex.ts](src/transformers/layout/flex.ts)
- [src/transformers/layout/grid.ts](src/transformers/layout/grid.ts)
- [src/transformers/style.ts](src/transformers/style.ts)
- [src/transformers/style/color.ts](src/transformers/style/color.ts)
- [src/transformers/style/gradient.ts](src/transformers/style/gradient.ts)
- [src/transformers/style/image.ts](src/transformers/style/image.ts)
- [src/transformers/text.ts](src/transformers/text.ts)

</details>



## Purpose and Scope

Data transformers convert raw Figma properties into CSS-compatible and web-friendly formats optimized for AI consumption. While extractors (see [Extraction System:3.4.1]()) determine *which* properties to include in the simplified output, transformers handle the *how* — translating Figma's design-tool-oriented data structures into formats that map directly to web technologies.

The transformer system consists of several specialized modules:
- **Layout Transformers** ([src/transformers/layout.ts](), [src/transformers/layout/flex.ts](), [src/transformers/layout/grid.ts]()): Convert Figma's layout and sizing properties into CSS flexbox and grid equivalents.
- **Style Transformers** ([src/transformers/style.ts](), [src/transformers/style/color.ts](), [src/transformers/style/gradient.ts](), [src/transformers/style/image.ts]()): Convert visual properties (colors, gradients, images, strokes) into CSS-compatible formats.
- **Text Transformers** ([src/transformers/text.ts]()): Handle typography, font metrics, and rich-text markdown conversion.
- **Effects Transformers** ([src/transformers/effects.ts]()): Convert shadows and blurs into CSS `box-shadow`, `filter`, and `backdrop-filter`.

**Sources:** [src/transformers/layout.ts:21-34](), [src/transformers/style.ts:46-76](), [src/transformers/text.ts:58-97](), [src/transformers/effects.ts:18-60]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Input Layer"
        RawFigma["Raw Figma Node<br/>(FigmaDocumentNode)"]
    end
    
    subgraph "Transformer Layer"
        LayoutTrans["Layout Transformers<br/>src/transformers/layout.ts"]
        StyleTrans["Style Transformers<br/>src/transformers/style.ts"]
        TextTrans["Text Transformers<br/>src/transformers/text.ts"]
        EffectTrans["Effect Transformers<br/>src/transformers/effects.ts"]
        
        subgraph "Layout Logic"
            BuildLayout["buildSimplifiedLayout()"]
            GridLogic["layout/grid.ts"]
            FlexLogic["layout/flex.ts"]
        end
        
        subgraph "Style Logic"
            ParsePaint["parsePaint()"]
            Flatten["flattenSolidFills()"]
            Gradient["convertGradientToCss()"]
        end
    end
    
    subgraph "Output Layer"
        SimplifiedLayout["SimplifiedLayout<br/>(mode, gap, sizing)"]
        SimplifiedFill["SimplifiedFill<br/>(Hex, RGBA, Image, Gradient)"]
        SimplifiedText["SimplifiedTextStyle<br/>(fontFamily, markdown text)"]
        SimplifiedEffects["SimplifiedEffects<br/>(boxShadow, filter)"]
    end
    
    RawFigma --> LayoutTrans
    RawFigma --> StyleTrans
    RawFigma --> TextTrans
    RawFigma --> EffectTrans
    
    LayoutTrans --> BuildLayout
    BuildLayout --> GridLogic
    BuildLayout --> FlexLogic
    
    StyleTrans --> ParsePaint
    ParsePaint --> Flatten
    ParsePaint --> Gradient
    
    BuildLayout --> SimplifiedLayout
    ParsePaint --> SimplifiedFill
    TextTrans --> SimplifiedText
    EffectTrans --> SimplifiedEffects
```

**Diagram: Transformer Architecture**

The transformer layer sits between raw Figma API data and the simplified output. It resolves design-tool abstractions (like "Layout Grow") into developer-friendly concepts (like "flex-grow" or "fill").

**Sources:** [src/transformers/layout.ts:21-34](), [src/transformers/style.ts:84-153](), [src/transformers/text.ts:58-97](), [src/transformers/effects.ts:18-60]()

---

## Layout Transformers

Layout transformers convert Figma's layout system into CSS flexbox and grid equivalents. The primary entry point is `buildSimplifiedLayout` ([src/transformers/layout.ts:21-34]()).

### SimplifiedLayout Interface
The `SimplifiedLayout` interface ([src/transformers/layout/common.ts:9-53]()) defines the output structure:

| Property | Type | Description |
|----------|------|-------------|
| `mode` | `"none" \| "row" \| "column" \| "grid"` | Mapped from Figma's `layoutMode` [src/transformers/layout/common.ts:83-99]() |
| `justifyContent` | `string` | Primary axis alignment [src/transformers/layout/flex.ts:32-46]() |
| `alignItems` | `string` | Cross axis alignment [src/transformers/layout/flex.ts:48-81]() |
| `gap` | `string` | CSS shorthand for `itemSpacing` and `counterAxisSpacing` [src/transformers/layout/flex.ts:11-30]() |
| `sizing` | `{horizontal, vertical}` | Maps `FIXED`, `FILL`, `HUG` to simplified strings [src/transformers/layout/common.ts:55-62]() |
| `gridTemplateColumns` | `string` | Direct mapping for CSS Grid containers [src/transformers/layout.ts:70-71]() |

### Grid and Flex Logic
- **Flexbox**: `buildFlexGap` ([src/transformers/layout/flex.ts:11-30]()) handles the conversion of Figma spacing into CSS `gap`. It intelligently collapses equal values and handles wrap-aware spacing.
- **Grid**: `buildGridChildPositioning` ([src/transformers/layout/grid.ts:38-66]()) calculates `grid-column` and `grid-row` spans and offsets. It also supports `computeGridChildOrder` ([src/transformers/layout/grid.ts:102-140]()) to reorder children from Figma's z-order into anchor-based reading order.

**Sources:** [src/transformers/layout.ts:21-87](), [src/transformers/layout/common.ts:9-186](), [src/transformers/layout/flex.ts:11-81](), [src/transformers/layout/grid.ts:38-140]()

---

## Style Transformers

Style transformers handle colors, paints, and strokes. A key feature is `flattenSolidFills` ([src/transformers/style/color.ts:92-111]()), which collapses a stack of multiple solid paints into a single resolved color using source-over alpha compositing ([src/transformers/style/color.ts:68-73]()).

### Paint Dispatcher
The `parsePaint` function ([src/transformers/style.ts:84-153]()) routes raw paints to specialized handlers:
- **Solid**: Converted via `convertColor` ([src/transformers/style/color.ts:17-29]()) or `formatRGBAColor` ([src/transformers/style/color.ts:38-46]()).
- **Image**: Handled by `translateScaleMode` ([src/transformers/style/image.ts:96-154]()) to determine if it should be an `<img>` tag or `background-image`.
- **Gradient**: Processed by `convertGradientToCss` ([src/transformers/style/gradient.ts:240-270]()).

### Gradient Geometry
Figma linear gradients are mapped to CSS using `findExtendedLineIntersections` ([src/transformers/style/gradient.ts:106-159]()). This function finds where the Figma gradient line intersects the element's bounding box to ensure the CSS `linear-gradient` angle and stops match the design exactly.

**Sources:** [src/transformers/style.ts:84-153](), [src/transformers/style/color.ts:92-111](), [src/transformers/style/gradient.ts:43-101](), [src/transformers/style/image.ts:96-154]()

---

## Text Transformers

The text system handles both global node styles and inline rich-text overrides.

### Typography
`extractTextStyle` ([src/transformers/text.ts:58-97]()) converts Figma's `TypeStyle` into a simplified object.
- **Line Height**: `formatLineHeight` ([src/transformers/text.ts:134-155]()) preserves units (px vs em) and handles Figma's `INTRINSIC_%` (Auto) by omitting it.
- **Letter Spacing**: Converted to `em` units for responsiveness [src/transformers/text.ts:67-70]().

### Rich Text and Markdown
`buildFormattedText` ([src/transformers/text.ts:182-256]()) traverses character runs to generate markdown:
- **Bold/Italic**: Mapped to `**` and `*` [src/transformers/text.ts:214-222]().
- **Hyperlinks**: Mapped to `[text](url)` [src/transformers/text.ts:233-237]().
- **Complex Styles**: Styles that cannot be represented in markdown (e.g., color changes, font size shifts) are wrapped in custom tokens like `{ts1}text{/ts1}` [src/transformers/text.ts:240-244](). These refer to style deltas stored in `globalVars`.

**Sources:** [src/transformers/text.ts:58-97](), [src/transformers/text.ts:134-155](), [src/transformers/text.ts:182-256]()

---

## Effects Transformers

The `buildSimplifiedEffects` function ([src/transformers/effects.ts:18-60]()) handles shadows and blurs.

### Shadows
- **Drop Shadows**: Mapped to `box-shadow` (or `text-shadow` for text nodes) [src/transformers/effects.ts:62-64]().
- **Inner Shadows**: Mapped using the `inset` keyword [src/transformers/effects.ts:66-68]().

### Blurs
- **Layer Blur**: Mapped to CSS `filter: blur()` [src/transformers/effects.ts:36-39]().
- **Background Blur**: Mapped to CSS `backdrop-filter: blur()` [src/transformers/effects.ts:42-45]().
- **Radius Scaling**: Figma's blur radius is halved to match CSS rendering [src/transformers/effects.ts:70-75]().

**Sources:** [src/transformers/effects.ts:18-60](), [src/transformers/effects.ts:70-75]()

---

## Data Flow: Node to Simplified Representation

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["'A red button with 16px padding'"]
    end

    subgraph "Code Entity Space"
        FigmaNode["FigmaDocumentNode<br/>(type: 'FRAME')"]
        
        subgraph "Transformers"
            Layout["buildSimplifiedLayout()<br/>src/transformers/layout.ts"]
            Style["buildSimplifiedStrokes()<br/>src/transformers/style.ts"]
            Effect["buildSimplifiedEffects()<br/>src/transformers/effects.ts"]
        end
        
        Simplified["SimplifiedNode<br/>(JSON/YAML)"]
    end

    User -.-> FigmaNode
    FigmaNode --> Layout
    FigmaNode --> Style
    FigmaNode --> Effect
    Layout --> Simplified
    Style --> Simplified
    Effect --> Simplified
```

**Diagram: Transformation Pipeline**

**Sources:** [src/transformers/layout.ts:21-34](), [src/transformers/style.ts:46-57](), [src/transformers/effects.ts:18-60]()

---

