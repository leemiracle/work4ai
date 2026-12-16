<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/designcraft · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/compose/src/breaker.rs](crates/compose/src/breaker.rs)
- [crates/compose/src/lib.rs](crates/compose/src/lib.rs)
- [crates/compose/src/shape.rs](crates/compose/src/shape.rs)
- [crates/compose/src/tests.rs](crates/compose/src/tests.rs)
- [crates/doc/src/attrs.rs](crates/doc/src/attrs.rs)
- [crates/doc/src/lib.rs](crates/doc/src/lib.rs)
- [crates/doc/src/page.rs](crates/doc/src/page.rs)
- [crates/engine/src/cmd/file.rs](crates/engine/src/cmd/file.rs)
- [crates/engine/src/cmd/text.rs](crates/engine/src/cmd/text.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/engine/src/tests_idml.rs](crates/engine/src/tests_idml.rs)
- [crates/engine/src/tooling.rs](crates/engine/src/tooling.rs)
- [crates/idml/src/export.rs](crates/idml/src/export.rs)
- [crates/idml/src/import.rs](crates/idml/src/import.rs)
- [crates/idml/src/names.rs](crates/idml/src/names.rs)
- [crates/idml/src/tests.rs](crates/idml/src/tests.rs)
- [crates/tools/src/lib.rs](crates/tools/src/lib.rs)
- [crates/tools/src/nav.rs](crates/tools/src/nav.rs)
- [crates/tools/src/select.rs](crates/tools/src/select.rs)
- [crates/tools/src/snap.rs](crates/tools/src/snap.rs)
- [crates/tools/src/tests.rs](crates/tools/src/tests.rs)
- [crates/tools/src/thread.rs](crates/tools/src/thread.rs)
- [crates/tools/src/xform.rs](crates/tools/src/xform.rs)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/dialogs.rs](crates/ui-egui/src/dialogs.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [docs/ui-parity.md](docs/ui-parity.md)

</details>



This page provides technical definitions for Desktop Publishing (DTP) concepts and codebase-specific terms implemented across the `designcraft` workspace. Each entry outlines its functional role, architectural context, and exact code pointers.

---

## 1. DTP Layout & Geometry Terms

* **Overset**: A state where a threaded text story contains more text than can fit within its allocated frame chain. The composition engine calculates overset boundaries using [`crates/compose/src/tests.rs:98-98`] to flag text truncation.
* **Spread**: A collection of one or more facing or non-facing pages treated as a single layout canvas in `designcraft-doc` (`Spread` struct defined in `crates/idml/src/export.rs:114-129`).
* **Pasteboard**: The infinite gray canvas surrounding spreads where unplaced items, bleed guides, and temporary working objects reside, rendered via `crates/ui-egui/src/canvas.rs:1-3`.
* **Slot (`SpreadSlot`)**: A layout wrapper (`SpreadSlot`) mapping spread coordinates to absolute UI canvas positions during interactive rendering (`crates/ui-egui/src/canvas.rs:8-8`).
* **Place Gun**: The interaction state where loaded content (images or text files) is attached to the cursor waiting to be placed into a frame via `app.placeDialog` (`crates/ui-egui/src/menus.rs:22-22`).
* **Primary Text Frame**: A master-spread text frame option automatically mirrored onto new document pages. Configured during document creation via `crates/engine/src/cmd/file.rs:16-16`.
* **Smart Text Reflow**: The automatic addition or removal of pages during typing or overset conditions, dependent on master spread rules.
* **Liquid Layout**: Rules applied to pages (`Scale`, `Reenter`, `Object-based`) that automatically resize or reposition objects when page dimensions change.
* **Flex Layout**: Container model supporting dynamic box spacing and item distribution inside frames (`crates/doc/src/lib.rs`).
* **Content Grabber**: The central circular overlay handle appearing inside image frames, allowing direct manipulation and scaling of the placed graphic independently of its bounding container.
* **Live Corners**: Interactive corner adjustment handles supporting rounded, inverse-rounded, bevel, or inset options (`crates/geom/src/corners.rs`, cited in `ROADMAP.md:6-6`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    NL1["Overset Detection"] --> C1["crates/compose/src/tests.rs:98"]
    NL2["Spread Model"] --> C2["crates/idml/src/export.rs:114"]
    NL3["Pasteboard & Slots"] --> C3["crates/ui-egui/src/canvas.rs:8"]
    NL4["Primary Text Frame"] --> C4["crates/engine/src/cmd/file.rs:16"]
    
    subgraph NaturalLanguage["Natural Language Space"]
        NL1
        NL2
        NL3
        NL4
    end
    subgraph CodeSpace["Code Entity Space"]
        C1
        C2
        C3
        C4
    end
```
**Sources:** `ROADMAP.md:6-6`, `crates/ui-egui/src/canvas.rs:1-11`, `crates/idml/src/export.rs:114-129`, `crates/engine/src/cmd/file.rs:15-17`.

---

## 2. Typography, H&J & CJK Terms

* **Mojikumi**: CJK typesetting spacing system defining standard em-box ratios for punctuation and ideographs.
* **Kinsoku**: Line-breaking rules restricting specific characters from appearing at the start or end of a line (e.g., no opening punctuation at line ends).
* **Tate-chu-yoko**: Horizontal-in-vertical text run formatting used within vertical CJK text columns (`RunStyle::tcy` in `crates/compose/src/lib.rs:158-158`).
* **Kenten**: Emphasis marks (dots or dashes) placed alongside CJK glyphs (`RunStyle::kenten_mark` in `crates/compose/src/lib.rs:104-104`).
* **Warichu**: Two-line nested micro-text blocks set inside a single line em space (`RunStyle::warichu` in `crates/compose/src/lib.rs:93-93`).
* **Shatai**: Scaling transform applied to glyph contours along the baseline axis (`RunStyle::shatai` in `crates/compose/src/lib.rs:106-106`).
* **Jidori**: Character-distribution spacing rule spreading a fixed number of characters evenly across a specified linear span.
* **H&J (Hyphenation & Justification)**: Engine subsystem combining dictionary hyphenation (`crates/compose/src/hyphen.rs`) and Knuth-Plass / greedy line-breaking algorithms (`crates/compose/src/breaker.rs`).
* **Optical Kerning**: Automatic adjustment of spacing between glyph pairs calculated directly from outline vector geometry rather than font metrics tables (`ROADMAP.md:6-6`).
* **Font Scope**: Separation between document-embedded fonts and system-installed fonts managed by `FontDb` and `ScopedFonts` (`crates/compose/src/lib.rs:44-44`).

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL_TCY["Tate-chu-yoko"]
        NL_WAR["Warichu"]
        NL_KEN["Kenten"]
        NL_SHA["Shatai"]
    end
    subgraph CodeSpace["Code Entity Space"]
        C_TCY["RunStyle::tcy (crates/compose/src/lib.rs:158)"]
        C_WAR["RunStyle::warichu (crates/compose/src/lib.rs:93)"]
        C_KEN["RunStyle::kenten_mark (crates/compose/src/lib.rs:104)"]
        C_SHA["RunStyle::shatai (crates/compose/src/lib.rs:106)"]
    end
    NL_TCY --> C_TCY
    NL_WAR --> C_WAR
    NL_KEN --> C_KEN
    NL_SHA --> C_SHA
```
**Sources:** `ROADMAP.md:6-6`, `crates/compose/src/lib.rs:44-165`.

---

## 3. Interchange, Color & Rendering Terms

* **IDML (InDesign Markup Language)**: ZIP-based package format consisting of XML parts used for round-trip document interchange (`crates/idml/src/import.rs:44-46`, `crates/idml/src/export.rs:44-46`).
* **Designmap (`designmap.xml`)**: The root orchestration manifest of an IDML package defining part relationships, spread lists, and structural ordering (`crates/idml/src/import.rs:81-85`).
* **Swatch / Tint**: Named color entries (`Swatch`) and percentage-based brightness variations (`Tint`) managed in color palettes (`crates/idml/src/import.rs:75-80`).
* **Separations**: Color plate preview mode breaking rendered output down into Cyan, Magenta, Yellow, Black, and custom spot plates.
* **Blend Space**: Color space configuration (`DeviceRGB` or `DeviceCMYK`) utilized during transparency blending and compositing.
* **PDF/X-4**: ISO standard for graphic content exchange supporting live transparency, layer structures, and ICC-based color management (`crates/ui-egui/src/lib.rs:149-149`).
* **Overscan**: The rendering padding buffer around the visible canvas viewport used to prevent pop-in during fast panning.
* **Damage Patch**: Canvas invalidation tracking mechanism ensuring only modified screen regions trigger re-rasterization.

**Sources:** `crates/idml/src/import.rs:44-85`, `crates/idml/src/export.rs:44-46`, `crates/ui-egui/src/lib.rs:143-163`.

---

## 4. Engine & Interaction Architecture Terms

* **Quick Apply**: Command-palette popup (`⌘Return`) used for searching and executing style applications and menu commands (`crates/ui-egui/src/menus.rs:81-81`).
* **Action**: Enum representing UI gestures or intent triggers mapped across input handlers (`crates/ui-egui/src/lib.rs`).
* **Session**: The stateful engine container managing active documents, undo/redo stacks, preferences, and transaction boundaries (`crates/engine/src/lib.rs`).
* **CommandSpec**: Declarative metadata record defining a command's ID, human-readable label, shortcut, parameter schema, and execution handler (`crates/engine/src/cmd/text.rs:13-13`).

**Sources:** `crates/ui-egui/src/menus.rs:81-81`, `crates/engine/src/cmd/text.rs:12-76`.