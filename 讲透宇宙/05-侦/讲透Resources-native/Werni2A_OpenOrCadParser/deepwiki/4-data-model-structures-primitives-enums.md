<!-- source: DeepWiki mcp.deepwiki.com · repo Werni2A/OpenOrCadParser · page 4 Data Model: Structures, Primitives & Enums · fetched 2026-11-16 -->

# Data Model: Structures, Primitives & Enums

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Primitives/PrimBezier.hpp](src/Primitives/PrimBezier.hpp)
- [src/Primitives/PrimPolygon.hpp](src/Primitives/PrimPolygon.hpp)
- [src/Primitives/PrimPolyline.hpp](src/Primitives/PrimPolyline.hpp)
- [src/Primitives/PrimRect.hpp](src/Primitives/PrimRect.hpp)
- [src/Structures/StructERCSymbol.hpp](src/Structures/StructERCSymbol.hpp)
- [src/Structures/StructGlobalSymbol.hpp](src/Structures/StructGlobalSymbol.hpp)
- [src/Structures/StructOffPageSymbol.hpp](src/Structures/StructOffPageSymbol.hpp)
- [src/Structures/StructPinShapeSymbol.hpp](src/Structures/StructPinShapeSymbol.hpp)
- [src/Structures/StructSthInPages0.hpp](src/Structures/StructSthInPages0.hpp)
- [src/Structures/StructTitleBlockSymbol.hpp](src/Structures/StructTitleBlockSymbol.hpp)

</details>



The domain object model of OpenOrCadParser defines the C++ data structures used to represent parsed OrCAD schematic, design, and library contents. The object model is categorized into **101 Structures**, **23 Primitives**, and **13 Enums**. These components are parsed from binary streams and instantiated via record factories before being traversed by exporters or analysis utilities.

---

## 4.1 Geometric Primitives

Geometric primitives serve as the foundational drawing elements for symbols, shapes, and graphical annotations within schematic pages and library parts. All graphical primitives inherit from the base class `PrimBase` and support standard attributes such as line styles, line widths, fill styles, and coordinate point vectors (`Point`).

Concrete primitives include lines, rectangles [src/Primitives/PrimRect.hpp:22-50](), ellipses, arcs, bezier curves [src/Primitives/PrimBezier.hpp:21-44](), polygons [src/Primitives/PrimPolygon.hpp:22-47](), polylines [src/Primitives/PrimPolyline.hpp:20-43](), bitmaps, comment text, and symbol vectors.

For details, see [Geometric Primitives](#4.1).

### Diagram: Primitive Class Hierarchy

```mermaid
classDiagram
    direction TB
    class PrimBase["PrimBase"] {
        +StreamContext& mCtx
        +read(FileFormatVersion aVersion)
        +getObjectType() Primitive
    }
    class PrimRect["PrimRect"] {
        +int32_t x1
        +int32_t y1
        +int32_t x2
        +int32_t y2
        +getLineStyle() LineStyle
        +getLineWidth() LineWidth
    }
    class PrimPolygon["PrimPolygon"] {
        +FillStyle fillStyle
        +HatchStyle hatchStyle
        +vector<Point> points
    }
    class PrimPolyline["PrimPolyline"] {
        +vector<Point> points
    }
    class PrimBezier["PrimBezier"] {
        +vector<Point> points
    }

    PrimBase <|-- PrimRect
    PrimBase <|-- PrimPolygon
    PrimBase <|-- PrimPolyline
    PrimBase <|-- PrimBezier
```
Sources: `src/Primitives/PrimRect.hpp`, `src/Primitives/PrimPolygon.hpp`, `src/Primitives/PrimPolyline.hpp`, `src/Primitives/PrimBezier.hpp`

---

## 4.2 Symbols, Pins & Library Parts

Symbols and library parts define reusable component templates, pin mappings, and graphical definitions stored in design databases and component libraries (OLB). The symbol family includes specialized variants for electrical rule checking (`StructERCSymbol`) [src/Structures/StructERCSymbol.hpp:17-41](), global connectors (`StructGlobalSymbol`) [src/Structures/StructGlobalSymbol.hpp:20-42](), off-page connectors (`StructOffPageSymbol`) [src/Structures/StructOffPageSymbol.hpp:21-43](), pin shapes (`StructPinShapeSymbol`) [src/Structures/StructPinShapeSymbol.hpp:20-42](), and title blocks (`StructTitleBlockSymbol`) [src/Structures/StructTitleBlockSymbol.hpp:20-42](). These classes inherit from `StructSymbol`, which manages bounding boxes (`StructSymbolBBox`), display properties (`StructSymbolDisplayProp`), and vector pins (`SymbolPin`).

For details, see [Symbols, Pins & Library Parts](#4.2).

### Diagram: Symbol Entity Architecture

```mermaid
classDiagram
    direction TB
    class StructSymbol["StructSymbol"] {
        +string name
        +string sourceLibrary
        +Color color
    }
    class StructERCSymbol["StructERCSymbol"] {
        +StructSymbolBBox symbolBBox
    }
    class StructGlobalSymbol["StructGlobalSymbol"] {
        +vector<unique_ptr<StructSymbolPin>> symbolPins
        +vector<unique_ptr<StructSymbolDisplayProp>> symbolDisplayProps
    }
    class StructOffPageSymbol["StructOffPageSymbol"] {
        +vector<unique_ptr<StructSymbolPin>> symbolPins
    }
    class StructPinShapeSymbol["StructPinShapeSymbol"] {
        +vector<unique_ptr<StructSymbolPin>> symbolPins
    }
    class StructTitleBlockSymbol["StructTitleBlockSymbol"] {
        +vector<unique_ptr<StructSymbolPin>> symbolPins
        +vector<unique_ptr<StructSymbolDisplayProp>> symbolDisplayProps
    }

    StructSymbol <|-- StructERCSymbol
    StructSymbol <|-- StructGlobalSymbol
    StructSymbol <|-- StructOffPageSymbol
    StructSymbol <|-- StructPinShapeSymbol
    StructSymbol <|-- StructTitleBlockSymbol
```
Sources: `src/Structures/StructERCSymbol.hpp`, `src/Structures/StructGlobalSymbol.hpp`, `src/Structures/StructOffPageSymbol.hpp`, `src/Structures/StructPinShapeSymbol.hpp`, `src/Structures/StructTitleBlockSymbol.hpp`

---

## 4.3 Page Objects: Wires, Ports, Instances & Graphics

Schematic page contents consist of electrical connectivity elements and instantiated graphical components. This group covers wires (`Wire`, `WireScalar`, `WireBus`), bus entries, ports, global net markers, off-page connectors, electrical rule check objects (`ERCObject`), placed hierarchical or flat component instances (`PlacedInstance`), title blocks, and graphical annotation instances (`GraphicInst`, `GraphicXxxInst`).

For details, see [Page Objects: Wires, Ports, Instances & Graphics](#4.3).

Sources: `src/Structures/StructSthInPages0.hpp`

---

## 4.4 Hierarchy & Misc Structures

Hierarchical schematic navigation and auxiliary database records are handled by structural block definitions such as `StructSthInHierarchy1`, `StructSthInHierarchy2`, `StructSthInHierarchy3`, and `SomeHierarchyBase`. This category also encompasses database ID mappings (`NetDbIdMapping`), undocumented format structures (`T0x10`, `T0x34`, `T0x35`, `T0x45`, `T0x5b`), general property bags (`GeneralProperties`), and symbol display property records (`StructSymbolDisplayProp`).

For details, see [Hierarchy & Misc Structures](#4.4).

Sources: `src/Structures/StructSthInPages0.hpp`

---

## 4.5 Enums and Win32 Types

The parser utilizes strongly-typed enums for properties such as component types, colors (`Color`) [src/Structures/StructSthInPages0.hpp:14](), fill styles, hatch styles, line styles, line widths, port types, and rotations. Conversions and string mappings are aided by `magic_enum`. Additionally, Win32 compatibility structures such as `LOGFONTA` are used for font metric deserialization.

For details, see [Enums and Win32 Types](#4.5).

Sources: `src/Structures/StructSthInPages0.hpp`

---

