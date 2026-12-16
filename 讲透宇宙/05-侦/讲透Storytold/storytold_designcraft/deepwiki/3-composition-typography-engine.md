<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/designcraft · page 3 Composition & Typography Engine · fetched 2026-11-16 -->

# Composition & Typography Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compose/src/breaker.rs](crates/compose/src/breaker.rs)
- [crates/compose/src/lib.rs](crates/compose/src/lib.rs)
- [crates/compose/src/shape.rs](crates/compose/src/shape.rs)
- [crates/compose/src/tests.rs](crates/compose/src/tests.rs)
- [crates/doc/src/attrs.rs](crates/doc/src/attrs.rs)
- [crates/engine/src/cmd/text.rs](crates/engine/src/cmd/text.rs)

</details>



The `designcraft-compose` crate (`crates/compose/src/lib.rs`) is the core layout and typography engine for the DesignCraft publishing platform. Its primary responsibility is transforming raw document stories—collections of text, runs, paragraphs, and anchored objects—into fully styled, shaped, line-broken, and positioned glyph structures mapped across threaded text frames, columns, and pages. 

As a parent page, this document provides a high-level architectural overview of the composition pipeline and data models. For comprehensive technical details on specific sub-domains, refer to the child pages:
- [Text Shaping and Fonts](#3.1)
- [Line Breaking and Frame Composition](#3.2)
- [CJK and Bidirectional Typography](#3.3)

---

## 3.1 The Composition Pipeline

When a document story changes or is initially rendered, the high-level entry point `compose_story` coordinates style resolution, shaping, line breaking, frame placement, and overset calculations [crates/compose/src/lib.rs:3-9]. 

The pipeline bridges high-level semantic text representation in Natural Language Space to concrete coordinate-space layout entities in Code Entity Space.

### Pipeline Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Story Text & Styles"]
    end

    subgraph "Code Entity Space"
        A --> B["compose_story() / crates/compose/src/lib.rs"]
        B --> C["Style Resolution"]
        C --> D["shape::shape_para() / crates/compose/src/shape.rs"]
        D --> E["breaker::KnuthPlass / crates/compose/src/breaker.rs"]
        E --> F["Frame & Column Placement"]
        F --> G["ComposedStory / PlacedGlyph"]
    end
```
Sources: `crates/compose/src/lib.rs:1-9`, `crates/compose/src/shape.rs:1-10`, `crates/compose/src/breaker.rs:1-5`

---

## 3.2 Text Shaping, Styles, and Fonts

Text shaping converts unicode code points into positioned glyph runs with appropriate OpenType features, optical kerning, and fallback handling. 

The composition engine maintains distinct style attribution models:
- **`RunStyle`**: Shared visual attributes such as fill/stroke swatches, tints, weights, underlining/strikethroughs, skew, warichu configurations, and kenten settings [crates/compose/src/lib.rs:58-107].
- **`Glyph`**: The pre-break shaped glyph container carrying font face references, raw advancements, scaling parameters (`sx`, `sy`), ascents/descents, and CJK/bidi structural flags [crates/compose/src/shape.rs:13-82].
- **`PlacedGlyph`**: The final positioned output entity containing absolute inner-frame coordinates (`x`), relative baseline offsets (`y`), advancement values, and visibility flags [crates/compose/src/lib.rs:139-165].

For deep dives into `shape_para`, word caching, OpenType feature application, and font database scopes (`FontDb`), see [Text Shaping and Fonts](#3.1).

### Core Typographic Entities

```mermaid
classDiagram
    class RunStyle {
        +String fill
        +f32 fill_tint
        +bool underline
        +bool strikethrough
        +f64 size
        +Option<KentenMark> kenten_mark
        +Option<Shatai> shatai
    }

    class Glyph {
        +FaceRef face
        +u32 gid
        +f64 adv
        +f64 size
        +u32 style
        +bool upright
    }

    class PlacedGlyph {
        +char rendered_char
        +f64 x
        +f64 y
        +f64 adv
        +u32 style
        +bool visible
    }

    RunStyle <-- Glyph : references
    Glyph --> PlacedGlyph : transforms into
```
Sources: `crates/compose/src/lib.rs:58-165`, `crates/compose/src/shape.rs:13-82`

---

## 3.3 Line Breaking and Frame Distribution

Once paragraphs are shaped into linear sequences of glyphs and spaces, the breaking subsystem determines optimal line boundaries and distributes them across columns and threaded text frames.

- **Paragraph Breakers**: Supports both Knuth-Plass total-fit paragraph optimization and single-line greedy breakers [crates/compose/src/breaker.rs:1-4].
- **H&J Tiers (Hyphenation & Justification)**: Prioritizes elastic material across tiers—word spaces first, then letter spacing, followed by glyph horizontal scaling—using cost functions defined in `tiered_ratio` [crates/compose/src/breaker.rs:6-128].
- **Frame Threading & Overset**: Flows text across linked frames, computing geometry constraints, baseline grids, and overset conditions [crates/compose/src/lib.rs:3-9].

For further details on Knuth-Plass parameters, H&J tiers, exclusions, text wrap contour modes, baseline grids, and footnotes/endnotes composition, see [Line Breaking and Frame Composition](#3.2).

Sources: `crates/compose/src/lib.rs:1-9`, `crates/compose/src/breaker.rs:1-166`

---

## 3.4 CJK, Ruby, and Bidirectional Typography

DesignCraft provides robust support for East Asian typographic conventions and complex scripts:
- **Mojikumi & Kinsoku**: Spacing rules between punctuation, kana, and ideographs, alongside line-start/line-end character restriction handling.
- **Advanced Annotation**: Vertical-in-horizontal (`tate-chu-yoko`), Ruby annotations, Warichu stacked lines, Kenten emphasis marks, Shatai scaling, and Jidori justification [crates/compose/src/lib.rs:13-33].
- **Bidirectional Support**: RTL script layout and bidi level ordering integrated directly into the shaping pipeline.

For detailed explanations of layout modules (`mojikumi`, `kenten`, `ruby`, `warichu`, `shatai`), grid composition, and RTL text handling, see [CJK and Bidirectional Typography](#3.3).

Sources: `crates/compose/src/lib.rs:13-34`

---

