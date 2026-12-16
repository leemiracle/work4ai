<!-- source: DeepWiki mcp.deepwiki.com · repo bevyengine/bevy · page 7 Text Rendering · fetched 2026-11-12 -->

# Text Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- _release-content/migration-guides/font_source_resolve_default_source_parameter.md
- crates/bevy_sprite/src/text2d.rs
- crates/bevy_text/src/error.rs
- crates/bevy_text/src/font.rs
- crates/bevy_text/src/font_loader.rs
- crates/bevy_text/src/lib.rs
- crates/bevy_text/src/parley_context.rs
- crates/bevy_text/src/pipeline.rs
- crates/bevy_text/src/text.rs
- crates/bevy_text/src/text_access.rs
- crates/bevy_ui/src/widget/text.rs
- crates/bevy_ui/src/widget/text_input_layout.rs
- examples/ui/text/generic_font_families.rs
- examples/ui/text/system_fonts.rs

</details>



This document provides an overview of Bevy's text rendering system, covering the core text pipeline, font management, and glyph rasterization. For detailed information on text components, styling properties, and font assets, see [Text Components and Fonts](#7.1). For text layout algorithms, shaping, and measurement integration, see [Text Layout and Measurement](#7.2). For glyph rasterization, caching via font atlases, and editable text input, see [Glyph Rasterization and Caching](#7.3). For UI-specific layout integration, see [UI Components and Layout](#6.1).

The text rendering system supports both UI text displayed in screen space and 2D world-space text. Both contexts share the underlying text pipeline (`TextPipeline`) and font management infrastructure (`FontCx` and `FontAtlasSet`), integrating with layout systems and rendering passes through standardized data structures [crates/bevy_text/src/lib.rs:15-31]().

## Text Rendering Architecture

The text system spans across `bevy_text` (core pipeline and font management), `bevy_ui` (UI text integration), and `bevy_sprite` (2D world-space text). Text shaping and layout are handled by the **Parley** library, while glyph rasterization is performed by the **Swash** library [crates/bevy_text/src/lib.rs:15-31]().

### Diagram: Text Rendering Architecture & Data Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UI["UITextComponent"]
        Sprite["Sprite2DTextComponent"]
        Span["ChildTextSpan"]
    end

    subgraph "CodeEntitySpace"
        TextComp["Text (crates/bevy_ui/src/widget/text.rs)"]
        Text2dComp["Text2d (crates/bevy_sprite/src/text2d.rs)"]
        TextSpanComp["TextSpan (crates/bevy_text/src/text.rs)"]
        Pipeline["TextPipeline (crates/bevy_text/src/pipeline.rs)"]
        ComputedBlock["ComputedTextBlock (crates/bevy_text/src/text.rs)"]
        FontContext["FontCx (crates/bevy_text/src/parley_context.rs)"]
    end

    UI --> TextComp
    Sprite --> Text2dComp
    Span --> TextSpanComp

    TextComp --> Pipeline
    Text2dComp --> Pipeline
    TextSpanComp --> Pipeline
    Pipeline --> ComputedBlock
    FontContext --> Pipeline
```

Sources: [crates/bevy_text/src/lib.rs:15-31](), [crates/bevy_ui/src/widget/text.rs:115-129](), [crates/bevy_sprite/src/text2d.rs:33-102](), [crates/bevy_text/src/text.rs:38-69](), [crates/bevy_text/src/pipeline.rs:35-43](), [crates/bevy_text/src/parley_context.rs:36-40]()

---

## 7.1 Text Components and Fonts

Text blocks are composed of root text components (`Text` or `Text2d`) combined with optional child `TextSpan` entities, styling components (`TextFont`, `TextColor`, `LineHeight`, `LetterSpacing`), and `Font` assets loaded via `FontLoader` [crates/bevy_ui/src/widget/text.rs:70-129](), [crates/bevy_sprite/src/text2d.rs:33-102](), [crates/bevy_text/src/font.rs:31-37](), [crates/bevy_text/src/font_loader.rs:6-9]().

For detailed documentation on component definitions, attributes, asset loaders, and font source resolution, see [Text Components and Fonts](#7.1).

Sources: [crates/bevy_ui/src/widget/text.rs:70-129](), [crates/bevy_sprite/src/text2d.rs:33-102](), [crates/bevy_text/src/font.rs:31-37](), [crates/bevy_text/src/font_loader.rs:6-9]()

---

## 7.2 Text Layout and Measurement

The `TextPipeline` resource coordinates text shaping, wrapping, alignment, and sizing [crates/bevy_text/src/pipeline.rs:35-43](). For UI elements, measurement functions integrate with Taffy layout constraints via `TextMeasureInfo`, while 2D text layout updates are executed directly in sprite update loops [crates/bevy_text/src/lib.rs:15-31](), [crates/bevy_sprite/src/text2d.rs:167-191]().

For detailed documentation on Parley integration, text shaping algorithms, measurement methods, and `ComputedTextBlock` management, see [Text Layout and Measurement](#7.2).

Sources: [crates/bevy_text/src/lib.rs:15-31](), [crates/bevy_text/src/pipeline.rs:35-43](), [crates/bevy_sprite/src/text2d.rs:167-191]()

---

## 7.3 Glyph Rasterization and Caching

Rasterized glyphs are packed into texture atlases managed by `FontAtlasSet` and `FontAtlas` [crates/bevy_text/src/font_atlas_set.rs:12-25](). Swash handles individual glyph scaling and rendering on cache misses [crates/bevy_text/src/pipeline.rs:14-25](). Additionally, user input and editable text buffers are processed through specialized text input and editing systems [crates/bevy_text/src/lib.rs:35-50]().

For detailed documentation on atlas lookup, Swash rasterization pipelines, and editable text components, see [Glyph Rasterization and Caching](#7.3).

### Diagram: Glyph Caching Pipeline Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RasterReq["GlyphRasterizationRequest"]
        AtlasCache["TextureAtlasCache"]
    end

    subgraph "CodeEntitySpace"
        SetRes["FontAtlasSet (crates/bevy_text/src/font_atlas_set.rs)"]
        AtlasStruct["FontAtlas (crates/bevy_text/src/font_atlas.rs)"]
        RasterFn["add_glyph_to_atlas (crates/bevy_text/src/font_atlas.rs)"]
    end

    RasterReq --> SetRes
    SetRes --> AtlasStruct
    SetRes -- "Miss" --> RasterFn
    RasterFn --> AtlasStruct
    AtlasStruct --> AtlasCache
```

Sources: [crates/bevy_text/src/font_atlas_set.rs:12-25](), [crates/bevy_text/src/pipeline.rs:14-25](), [crates/bevy_text/src/lib.rs:35-50]()

---

