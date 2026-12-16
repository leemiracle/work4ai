<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/vectorcraft · page 2 Document Model & Geometry · fetched 2026-11-16 -->

# Document Model & Geometry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/color/src/lib.rs](crates/color/src/lib.rs)
- [crates/doc/src/appearance.rs](crates/doc/src/appearance.rs)
- [crates/doc/src/lib.rs](crates/doc/src/lib.rs)
- [crates/doc/src/node.rs](crates/doc/src/node.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)

</details>



## Purpose and Scope

This section provides a high-level overview of the pure-data and geometry layers in VectorCraft (`vectorcraft-doc`, `vectorcraft-geom`, `vectorcraft-color`, and `vectorcraft-pathops`). These core crates define the foundational data structures for persistent document trees, graphical objects, color management, path boolean operations, typography, and live distortion effects. 

Because this is a parent overview page, deep technical implementations are deferred to the child pages. Each sub-topic below introduces a key architectural component, its high-level role, and a link to its dedicated deep-dive page.

```mermaid
graph TD
  subgraph "Natural Language Space"
    Doc["Persistent Document Tree"]
    Col["Color Spaces & Swatches"]
    Geo["Geometry & Boolean Paths"]
    Txt["Typography & Text Layouts"]
    FX["Live Effects & Strokes"]
  end
  subgraph "Code Entity Space"
    C_Doc["crates/vectorcraft-doc"]
    C_Col["crates/vectorcraft-color"]
    C_Geo["crates/vectorcraft-geom & pathops"]
    C_Txt["crates/vectorcraft-text"]
    C_FX["crates/vectorcraft-effects"]
  end
  Doc --> C_Doc
  Col --> C_Col
  Geo --> C_Geo
  Txt --> C_Txt
  FX --> C_FX
```
*Sources: [crates/doc/src/lib.rs:1-89](), [crates/color/src/lib.rs:1-24]()*

---

## 2.1 Document Tree, Nodes and Appearance

VectorCraft documents are modeled as persistent trees where child nodes are wrapped in `Arc<Node>`, allowing for cheap, copy-on-write (CoW) updates [crates/doc/src/lib.rs:1-5](). Edits traverse through `Document::node_mut`, cloning only the nodes along the path from the root to the edited node, which provides an efficient undo history mechanism [crates/doc/src/lib.rs:3-5](). Nodes encompass artboards, layers, groups, paths, live shapes, and text objects identified by stable `NodeId` values [crates/doc/src/node.rs:14-17]().

The appearance stack manages multiple fills and strokes per object, each carrying distinct opacity, blend modes, and stroke alignments (`StrokeAlign::Center`, `StrokeAlign::Inside`, `StrokeAlign::Outside`) [crates/doc/src/appearance.rs:24-29](). Hit testing, isolation modes, and clipping nests are resolved over this tree structure.

For full technical details, see [Document Tree, Nodes and Appearance](#2.1).

*Sources: [crates/doc/src/lib.rs:1-5](), [crates/doc/src/node.rs:14-17](), [crates/doc/src/appearance.rs:24-29]()*

---

## 2.2 Color, Swatches and Color Management

The `vectorcraft-color` crate handles color models, gamuts, profiles, and swatches [crates/color/src/lib.rs:1-16](). Colors maintain their authoring space (`Color::Rgb`, `Color::Cmyk`, `Color::Gray`, and device-independent CIE `Color::Lab`) to prevent quantization drift during roundtripping [crates/color/src/lib.rs:25-50](). 

Swatches support spot, global, and tint variants organized within `SwatchGroup` collections [crates/doc/src/lib.rs:86-88](). Color management services (CMS) coordinate ICC profiles, soft-proofing, and out-of-gamut warnings for prepress workflows [crates/color/src/lib.rs:102-113]().

For full technical details, see [Color, Swatches and Color Management](#2.2).

*Sources: [crates/color/src/lib.rs:1-50](), [crates/color/src/lib.rs:102-113](), [crates/doc/src/lib.rs:86-88]()*

---

## 2.3 Path Operations & Geometry Utilities

Vector operations and spatial primitives are handled by `vectorcraft-geom` and `vectorcraft-pathops`. This subsystem provides robust geometric primitives (points, rects, oriented boxes, and bezier paths) alongside projective transforms [crates/doc/src/lib.rs:84](). 

Path operations include boolean combinations (union, intersection, difference, exclusion), contour offsetting, planar graph extraction, and automatic shape recognition. These utilities operate entirely on pure data structures without direct rendering side-effects.

For full technical details, see [Path Operations & Geometry Utilities](#2.3).

*Sources: [crates/doc/src/lib.rs:84]()*

---

## 2.4 Text and Typography

Typography within VectorCraft is divided between the `vectorcraft-text` crate—which manages low-level font databases, shaping, glyph metrics, and OpenType feature extraction—and the document text model [crates/doc/src/lib.rs:79-82](). 

Documents represent text via `TextObject` structures containing character runs, paragraph styles, text wrapping boundaries, and path text effects [crates/doc/src/lib.rs:79-82](). Type commands allow interactive layout modification, vertical text formatting, and glyph substitution tracking.

For full technical details, see [Text and Typography](#2.4).

*Sources: [crates/doc/src/lib.rs:79-82]()*

---

## 2.5 Live Effects, Distortion and Stroke Geometry

Live effects and distortions are managed by the `vectorcraft-effects` crate and integrated into object appearance stacks [crates/render/src/lib.rs:36](). This includes live filters (raster effects, blurs, shadows, glows), shape-preserving envelopes and blends, width profile generators, stroke expansion routines, custom dash patterns, and arrowheads [crates/doc/src/appearance.rs:31-101]().

These effects can remain live for non-destructive editing or be explicitly baked down into underlying path geometry via `expand_live` routines [crates/render/src/lib.rs:34]().

For full technical details, see [Live Effects, Distortion and Stroke Geometry](#2.5).

*Sources: [crates/doc/src/appearance.rs:31-101](), [crates/render/src/lib.rs:34-36]()*

---

## Data Pipeline Architecture

```mermaid
graph TD
  subgraph "Document Layer"
    DocRoot["Document Struct"]
    ArcNode["Arc<Node> Tree"]
    NodeKind["NodeKind (Path, Text, Group, Shape)"]
  end
  subgraph "Data & Geometry"
    ColDef["Color (Rgb, Cmyk, Lab)"]
    GeoPrim["BezPath & Affine Transforms"]
    EffStack["Appearance & Effects Stack"]
  end
  subgraph "Rendering Core"
    RenderOpts["RenderOptions"]
    RendererAPI["Renderer / vello_cpu"]
  end
  
  DocRoot --> ArcNode
  ArcNode --> NodeKind
  NodeKind --> ColDef
  NodeKind --> GeoPrim
  NodeKind --> EffStack
  EffStack --> RenderOpts
  RenderOpts --> RendererAPI
```
*Sources: [crates/doc/src/lib.rs:1-39](), [crates/color/src/lib.rs:25-50](), [crates/render/src/lib.rs:68-100]()*

---

