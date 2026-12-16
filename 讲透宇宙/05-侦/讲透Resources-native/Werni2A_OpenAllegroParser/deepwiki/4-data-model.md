<!-- source: DeepWiki mcp.deepwiki.com · repo Werni2A/OpenAllegroParser · page 4 Data Model · fetched 2026-11-16 -->

# Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/CMakeLists.txt](cli/CMakeLists.txt)
- [lib/include/Exception.hpp](lib/include/Exception.hpp)
- [lib/include/General.hpp](lib/include/General.hpp)
- [lib/include/LayerStuff.hpp](lib/include/LayerStuff.hpp)
- [lib/include/Pad.hpp](lib/include/Pad.hpp)
- [lib/include/PadFile.hpp](lib/include/PadFile.hpp)
- [lib/include/Symbol.hpp](lib/include/Symbol.hpp)
- [lib/include/Units.hpp](lib/include/Units.hpp)
- [lib/src/LayerStuff.cpp](lib/src/LayerStuff.cpp)

</details>



This document provides a complete reference for all data structures representing parsed padstack information in OpenAllegroParser. These structures capture the binary format of Cadence Allegro padstack files after parsing. For information about how these structures are populated during parsing, see [Binary Parsing System](#3). For XML export of these structures, see [XML Export System](#5).

## Overview

The data model consists of three primary layers:

1. **Root Structure**: `PadFile` class aggregates all padstack information
2. **Layer Components**: `Pad` objects define geometric shapes on individual layers
3. **Type System**: Enumerations (`Units`, `Figure`, `HoleType`, `Drillmethod`, `PadstackUsage`, `Type`, `Layer`) provide type-safe classifications

All coordinate values are stored as fixed-point integers rather than floating-point numbers, matching Allegro's native representation. The `PadFile` class provides conversion methods for transforming between these representations.

**Sources:** [lib/include/PadFile.hpp:1-254](), [lib/include/Pad.hpp:1-242]()

## Data Model Hierarchy

The following diagram shows the complete structure of the data model, mapping directly to C++ classes and their relationships:

```mermaid
graph TD
    PadFile["PadFile<br/>(Root Structure)"]
    
    BasicProps["Basic Properties<br/>swVersion: string<br/>accuracy: uint16_t<br/>unit: Units<br/>padstackusage: PadstackUsage"]
    
    StringTable["String Index Table<br/>idxStrPairLst: vector&lt;pair&lt;int,string&gt;&gt;<br/>strIdxPadName: uint32_t<br/>strIdxDrillToolSize: uint32_t"]
    
    DrillConfig["Drill Configuration"]
    DrillBasic["drillmethod: Drillmethod<br/>holeType: HoleType<br/>plated: bool<br/>staggeredDrills: bool"]
    
    DrillDims["Drill Dimensions<br/>finished_size: int32_t<br/>positivetolerance: int32_t<br/>negativetolerance: int32_t<br/>offsetX/Y: int32_t"]
    
    DrillMulti["Multi-Drill Array<br/>drill_rows: uint16_t<br/>drill_columns: uint16_t<br/>clearance_rows/columns: uint32_t"]
    
    DrillSlot["Slot Hole Dimensions<br/>slothole_width: uint32_t<br/>slothole_height: uint32_t<br/>slothole_positive/negativetolerance: int32_t"]
    
    DrillSymbols["drillSymbol: Symbol<br/>backDrillSymbol: Symbol<br/>diameter: uint32_t"]
    
    CounterDrill["Counter Drill<br/>counter_drill_diameter: int32_t<br/>counter_drill_positive/negativetolerance: int32_t<br/>counterangle: int32_t"]
    
    Layers["Layer Collections<br/>preDefLayers: vector&lt;Pad&gt;<br/>usrDefLayers: vector&lt;Pad&gt;"]
    
    Pad["Pad Class"]
    PadCore["Core Properties<br/>mType: Type<br/>mLayer: Layer<br/>mFigure: Figure"]
    
    PadGeom["Geometry<br/>mOffsetX/Y: int32_t<br/>mWidth/Height: int32_t<br/>mCorner: int32_t<br/>mSpecialCorners: uint16_t<br/>mNsides: uint32_t"]
    
    PadRefs["String References<br/>mIdxUsrLayerName: optional&lt;uint32_t&gt;<br/>mIdxShapeSymolNameStr: uint32_t<br/>mIdxFlashStr: uint32_t"]
    
    Symbol["Symbol Class<br/>width: uint32_t<br/>height: uint32_t<br/>figure: Figure<br/>characters: string"]
    
    Metadata["Metadata<br/>dateTime1-6: time_t<br/>username: string<br/>specification: string<br/>programAndVersion: string"]
    
    Flags["Flags<br/>not_suppress_nc_internal_pads: bool<br/>isPolyVia: bool<br/>lock_layer_span: bool"]
    
    PadFile --> BasicProps
    PadFile --> StringTable
    PadFile --> DrillConfig
    PadFile --> Layers
    PadFile --> Metadata
    PadFile --> Flags
    
    DrillConfig --> DrillBasic
    DrillConfig --> DrillDims
    DrillConfig --> DrillMulti
    DrillConfig --> DrillSlot
    DrillConfig --> DrillSymbols
    DrillConfig --> CounterDrill
    
    Layers --> Pad
    Pad --> PadCore
    Pad --> PadGeom
    Pad --> PadRefs
    
    DrillSymbols --> Symbol
```

**Sources:** [lib/include/PadFile.hpp:25-152](), [lib/include/Pad.hpp:17-175](), [lib/include/Symbol.hpp:13-23]()

## PadFile Class

The `PadFile` class is the root container for all padstack data. It is defined in [lib/include/PadFile.hpp:25-152]().

### Key Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `FixedPtToFloatPt<T>(T aFixedPt)` | Convert fixed-point to floating-point | `double` |
| `FloatPtToFixedPt<T>(T aFloatPt)` | Convert floating-point to fixed-point | `int32_t` |
| `getStrLstEntryByIdx(size_t aIdx)` | Retrieve string from index table | `std::string` |
| `getPadName()` | Get padstack name | `std::string` |
| `getDrillToolSize()` | Get drill tool size string | `std::string` |

### String Index System

The `PadFile` uses an indirect string reference system via `idxStrPairLst`:

```mermaid
graph LR
    strIdxPadName["strIdxPadName<br/>(uint32_t)"]
    idxStrPairLst["idxStrPairLst<br/>vector&lt;pair&lt;int, string&gt;&gt;"]
    PadName["Actual Pad Name<br/>(string)"]
    
    strIdxPadName -->|"index lookup"| idxStrPairLst
    idxStrPairLst -->|"finds matching pair.first"| PadName
```

This indirection allows multiple padstack properties to reference the same string without duplication. The `getStrLstEntryByIdx()` method at [lib/include/PadFile.hpp:41-56]() performs the lookup by searching for a matching index in the pair list.

**Sources:** [lib/include/PadFile.hpp:41-71](), [lib/include/PadFile.hpp:81-85]()

### Drill Configuration

The drill configuration spans over 20 distinct fields, organized into several logical groups:

**Basic Drill Properties:**
- `drillmethod`: `Drillmethod` enum (see [Enumerations](#enumerations))
- `holeType`: `HoleType` enum (CIRCLE, SLOT)
- `plated`: Boolean indicating plated vs. non-plated
- `staggeredDrills`: Boolean for staggered drill pattern

**Dimensional Specifications:**
- `finished_size`: Final hole diameter (fixed-point)
- `positivetolerance`, `negativetolerance`: Tolerance values (fixed-point)
- `offsetX`, `offsetY`: Drill pattern offset from origin (fixed-point)

**Multi-Drill Arrays:**
- `drill_rows`, `drill_columns`: Array dimensions
- `clearance_rows`, `clearance_columns`: Spacing between drill holes

**Slot Holes:**
- `slothole_width`, `slothole_height`: Slot dimensions
- `slothole_positivetolerancey`, `slothole_negativetolerancey`: Y-axis tolerances

**Symbols and Back-Drilling:**
- `drillSymbol`: `Symbol` object for drill visualization
- `backDrillSymbol`: `Symbol` object for back-drill visualization
- `diameter`: Additional diameter specification

**Counter-Drilling:**
- `counter_drill_diameter`: Counter-bore diameter
- `counter_drill_positivetolerance`, `counter_drill_negativetolerance`: Counter-bore tolerances
- `counterangle`: Counter-sink angle

**Sources:** [lib/include/PadFile.hpp:87-133]()

### Metadata Fields

Six separate timestamp fields track various events:

```mermaid
graph TD
    dateTime1["dateTime1<br/>(time_t)"]
    dateTime2["dateTime2<br/>(time_t)"]
    dateTime3["dateTime3<br/>(time_t)"]
    dateTime4["dateTime4<br/>(time_t)"]
    dateTime5["dateTime5<br/>(time_t)"]
    dateTime6["dateTime6<br/>(time_t)"]
    
    username["username<br/>(string)"]
    specification["specification<br/>(string)"]
    programAndVersion["programAndVersion<br/>(string)"]
    
    Audit["Audit Trail<br/>Creation, Modification,<br/>Access Times"]
    
    dateTime1 --> Audit
    dateTime2 --> Audit
    dateTime3 --> Audit
    dateTime4 --> Audit
    dateTime5 --> Audit
    dateTime6 --> Audit
    
    username --> Audit
    specification --> Audit
    programAndVersion --> Audit
```

The exact meaning of each timestamp field is determined by the binary format. The `ToTime()` helper function at [lib/include/General.hpp:69-88]() validates timestamp ranges (must be >= 1988 when Cadence was founded).

**Sources:** [lib/include/PadFile.hpp:138-152](), [lib/include/General.hpp:69-88]()

## Pad Class

The `Pad` class represents a single geometric shape on a specific layer. Each `PadFile` contains two collections of `Pad` objects: `preDefLayers` (predefined design and mask layers) and `usrDefLayers` (user-defined mask layers).

### Pad Structure

```mermaid
classDiagram
    class Pad {
        -Type mType
        -Layer mLayer
        -Figure mFigure
        -int32_t mOffsetX
        -int32_t mOffsetY
        -int32_t mWidth
        -int32_t mHeight
        -uint32_t mNsides
        -int32_t mCorner
        -uint16_t mSpecialCorners
        +optional~uint32_t~ mIdxUsrLayerName
        +string mUsrStr
        +uint32_t mIdxFlashStr
        +string mFlashStr
        +uint32_t mIdxShapeSymolNameStr
        +string mShapeSymbolNameStr
        +Pad(Type, Layer)
        +setType(Type)
        +getType() Type
        +setLayer(Layer)
        +getLayer() Layer
        +setFigure(Figure)
        +getFigure() Figure
        +setOffsetX(int32_t)
        +getOffsetX() int32_t
        +getOffsetXfp() double
        +setWidth(int32_t)
        +getWidthFp() double
        +setHeight(int32_t)
        +getHeightFp() double
        +setNsides(uint32_t)
        +getNsides() uint32_t
        +setCorner(int32_t)
        +getCornerFp() double
        +setSpecialCorners(uint16_t)
        +isLowerLeftCornerSpecial() bool
        +isLowerRightCornerSpecial() bool
        +isUpperRightCornerSpecial() bool
        +isUpperLeftCornerSpecial() bool
        +getShapeSymbolName() string
        +getFlashName() string
    }
```

**Sources:** [lib/include/Pad.hpp:17-175]()

### Geometric Properties by Figure Type

The meaning of geometric fields depends on the `mFigure` value:

| Figure Type | mWidth | mHeight | mCorner | mNsides | mSpecialCorners |
|-------------|--------|---------|---------|---------|-----------------|
| `SQUARE` | Side length | = mWidth | Unused | 0 | 0 |
| `CIRCLE` | Diameter | = mWidth | Unused | 0 | 0 |
| `RECTANGLE` | Width | Height | Unused | 0 | 0 |
| `ROUNDED_RECTANGLE` | Width | Height | Corner radius | 0 | Bit flags for corners |
| `CHAMFERED_RECTANGLE` | Width | Height | Chamfer size | 0 | Bit flags for corners |
| `DONUT` | Outer diameter | = mWidth | Inner diameter | 0 | 0 |
| `NSIDED_POLYGON` | Diameter | = mWidth | Unused | Number of sides | 0 |
| `OBLONG` | Width | Height | Unused | 0 | 0 |
| `SHAPE_SYMBOL` | Unused | Unused | Unused | 0 | 0 |
| `FLASH` | Unused | Unused | Unused | 0 | 0 |

**Sources:** [lib/include/Pad.hpp:130-163]()

### Special Corners Bit Field

For `ROUNDED_RECTANGLE` and `CHAMFERED_RECTANGLE`, the `mSpecialCorners` field is a 16-bit field where the lower 4 bits indicate which corners have special treatment:

```
Bit Layout:
MSB 15 14 13 12 11 10  9  8 | 7  6  5  4  3  2  1  0 LSB
     0  0  0  0  0  0  0  0 | 0  0  0  0 ul ur lr ll

ll = Lower Left
lr = Lower Right  
ur = Upper Right
ul = Upper Left
```

Helper methods decode this bit field:
- `isLowerLeftCornerSpecial()` - Checks bit 0
- `isLowerRightCornerSpecial()` - Checks bit 1
- `isUpperRightCornerSpecial()` - Checks bit 2
- `isUpperLeftCornerSpecial()` - Checks bit 3

**Sources:** [lib/include/Pad.hpp:155-163](), [lib/include/Pad.hpp:96-102]()

## Layer Type System

The layer system uses two enumerations to classify each pad: `Type` (pad function) and `Layer` (physical/logical layer).

### Type Enumeration

Defined in [lib/include/LayerStuff.hpp:17-25]():

```cpp
enum class Type {
    REGULAR_PAD,    // Standard conductive pad
    THERMAL_PAD,    // Thermal relief pad
    ANTIPAD_PAD,    // Clearance/antipad area
    KEEPOUT,        // Routing keepout zone
    USER_MASK,      // User-defined mask layer
    UNKNOWN         // Placeholder for unidentified types
};
```

**Sources:** [lib/include/LayerStuff.hpp:17-25]()

### Layer Enumeration

Defined in [lib/include/LayerStuff.hpp:51-70]():

```cpp
enum class Layer {
    BEGIN_LAYER,              // Start layer of padstack
    DEFAULT_INTERNAL,         // Default internal copper layer
    END_LAYER,                // End layer of padstack
    ADJACENT_KEEPOUT,         // Keepout on adjacent layers
    TOP_SOLDER_MASK_PAD,      // Top solder mask opening
    BOTTOM_SOLDER_MASK_PAD,   // Bottom solder mask opening
    TOP_PASTE_MASK_PAD,       // Top paste mask opening
    BOTTOM_PASTE_MASK_PAD,    // Bottom paste mask opening
    TOP_FILM_MASK_PAD,        // Top film mask opening
    BOTTOM_FILM_MASK_PAD,     // Bottom film mask opening
    TOP_COVERLAY_PAD,         // Top coverlay opening
    BOTTOM_COVERLAY_PAD,      // Bottom coverlay opening
    BACKDRILL_SOLDERMASK,     // Back-drill solder mask
    BACKDRILL_START,          // Back-drill start layer
    BACKDRILL_CLEARANCE,      // Back-drill clearance zone
    USER_STR,                 // User-defined layer (name in string table)
    UNKNOWN                   // Placeholder
};
```

**Sources:** [lib/include/LayerStuff.hpp:51-70]()

### PadTypeLayer Structure and Layer Lists

The `PadTypeLayer` struct at [lib/include/LayerStuff.hpp:95-99]() combines `Type` and `Layer`. Three predefined layer lists map indices to type/layer combinations:

**Layer List Selection:**

```mermaid
graph TD
    ParserBool2{unknownParam.bool2}
    
    layerLst1["layerLst1<br/>25 entries<br/>Uses END_LAYER"]
    
    layerLst2["layerLst2<br/>25 entries<br/>Uses BEGIN_LAYER"]
    
    exportLayerLst["exportLayerLst<br/>28 entries<br/>For XML export"]
    
    ParserBool2 -->|false| layerLst1
    ParserBool2 -->|true| layerLst2
    
    layerLst1 -.->|"not used for export"| exportLayerLst
    layerLst2 -.->|"not used for export"| exportLayerLst
```

The key difference between `layerLst1` and `layerLst2` is how they encode the padstack boundary:
- `layerLst1` uses `END_LAYER` at indices 21-24
- `layerLst2` uses `BEGIN_LAYER` at indices 21-24

Both lists are defined in [lib/src/LayerStuff.cpp:10-93]().

**Sources:** [lib/include/LayerStuff.hpp:95-125](), [lib/src/LayerStuff.cpp:10-137]()

### Sample Layer List Entries

Key entries from `layerLst1` (similar structure in `layerLst2`):

| Index | Type | Layer | Purpose |
|-------|------|-------|---------|
| 3 | `REGULAR_PAD` | `DEFAULT_INTERNAL` | Standard internal copper pad |
| 14 | `REGULAR_PAD` | `TOP_SOLDER_MASK_PAD` | Top solder mask opening |
| 15 | `REGULAR_PAD` | `BOTTOM_SOLDER_MASK_PAD` | Bottom solder mask opening |
| 16-17 | `REGULAR_PAD` | `TOP/BOTTOM_PASTE_MASK_PAD` | Paste mask openings |
| 5 | `REGULAR_PAD` | `BACKDRILL_START` | Back-drill start pad |
| 7 | `KEEPOUT` | `BACKDRILL_CLEARANCE` | Back-drill keepout |
| 23 | `REGULAR_PAD` | `END_LAYER` | End layer pad |

**Sources:** [lib/src/LayerStuff.cpp:10-49]()

## Enumerations Reference

### Units

Defined in [lib/include/Units.hpp:16-23]():

```cpp
enum class Units {
    mils = 1,  // Thousandths of an inch
    inch = 2,  // Inches
    mm   = 3,  // Millimeters
    cm   = 4,  // Centimeters
    um   = 5   // Micrometers (microns)
};
```

**Sources:** [lib/include/Units.hpp:16-23]()

### HoleType

Defines drill hole geometry:

```cpp
enum class HoleType {
    CIRCLE = 0,  // Circular hole
    SLOT   = 1   // Slotted hole
};
```

When `HoleType::SLOT` is set, the slot dimension fields in `PadFile` are used (`slothole_width`, `slothole_height`, tolerances).

**Sources:** [lib/include/HoleType.hpp]()

### Drillmethod

Specifies the drilling technique:

```cpp
enum class Drillmethod {
    None    = 0,
    Regular = 1,
    Backdrill = 2,
    Countersink = 3,
    Counterbore = 4
};
```

When set to `Backdrill`, the `backDrillSymbol` field is populated. For `Countersink` or `Counterbore`, the counter-drill fields are used.

**Sources:** [lib/include/Drillmethod.hpp]()

### PadstackUsage

Categorizes the intended use of the padstack:

```cpp
enum class PadstackUsage {
    VIA = 0,          // Via hole
    PIN = 1,          // Component pin
    TESTPOINT = 2,    // Test point
    TOOLHOLE = 3,     // Tooling hole
    EDGE = 4,         // Board edge feature
    GEOMETRY = 5      // Generic geometry
};
```

**Sources:** [lib/include/PadstackUsage.hpp]()

### Figure

Defines geometric shape primitives (comprehensive list):

```cpp
enum class Figure {
    NONE                 = 0,
    SQUARE               = 1,
    CIRCLE               = 2,
    RECTANGLE            = 3,
    ROUNDED_RECTANGLE    = 4,
    CHAMFERED_RECTANGLE  = 5,
    DONUT                = 6,
    NSIDED_POLYGON       = 7,
    OBLONG               = 8,
    OBLONG2              = 9,
    ROUNDED_OBLONG       = 10,
    SQUARE_ROUND         = 11,
    SQUARE_THERMAL       = 12,
    ROUND_THERMAL        = 13,
    RECTANGLE_THERMAL    = 14,
    BULLSEYE             = 15,
    SHAPE_SYMBOL         = 16,
    FLASH                = 17,
    THERMAL1             = 18,
    THERMAL2             = 19,
    THERMAL3             = 20,
    THERMAL4             = 21,
    THERMAL5             = 22,
    THERMAL6             = 23,
    THERMAL7             = 24,
    UNKNOWN              = 255
};
```

**Sources:** [lib/include/Figure.hpp]()

## Fixed-Point Coordinate System

Allegro stores all dimensional values as fixed-point integers rather than IEEE floating-point. This provides exact decimal representation and consistent rounding behavior across platforms.

### Conversion Formula

```mermaid
graph LR
    FixedPoint["Fixed-Point Integer<br/>(int32_t)"]
    
    Accuracy["Accuracy<br/>(uint16_t)<br/>Decimal places"]
    
    FloatingPoint["Floating-Point<br/>(double)"]
    
    FixedPoint -->|"÷ 10^accuracy"| FloatingPoint
    FloatingPoint -->|"× 10^accuracy + 0.5"| FixedPoint
```

### Implementation

The `PadFile` class provides template methods for conversion at [lib/include/PadFile.hpp:29-39]():

```cpp
template<typename T>
double FixedPtToFloatPt(T aFixedPt) const
{
    return static_cast<double>(aFixedPt) / std::pow(10.0, static_cast<double>(accuracy));
}

template<typename T>
int32_t FloatPtToFixedPt(T aFloatPt) const
{
    return static_cast<int32_t>(static_cast<double>(aFloatPt) * 
                                std::pow(10.0, static_cast<double>(accuracy)) + 0.5);
}
```

The `accuracy` field (typically 4 for 4 decimal places) determines the scaling factor. For example, with `accuracy = 4`:
- Fixed-point value `12500` represents `1.2500` (12500 ÷ 10000)
- Floating-point value `1.25` converts to `12500` (1.25 × 10000 + 0.5)

The `+ 0.5` in the float-to-fixed conversion provides proper rounding.

**Sources:** [lib/include/PadFile.hpp:29-39](), [lib/include/PadFile.hpp:76]()

### Usage in Pad Class

The `Pad` class provides convenience methods that use the accuracy field from an external context:

| Method | Fixed-Point Method | Floating-Point Method |
|--------|-------------------|----------------------|
| X Offset | `getOffsetX()` → `int32_t` | `getOffsetXfp()` → `double` |
| Y Offset | `getOffsetY()` → `int32_t` | `getOffsetYfp()` → `double` |
| Width | `getWidth()` → `int32_t` | `getWidthFp()` → `double` |
| Height | `getHeight()` → `int32_t` | `getHeightFp()` → `double` |
| Corner | `getCorner()` → `int32_t` | `getCornerFp()` → `double` |

These floating-point methods are implemented in the corresponding `.cpp` file and delegate to the `PadFile::FixedPtToFloatPt()` method.

**Sources:** [lib/include/Pad.hpp:44-92]()

### Legacy Helper Function

An older conversion function exists in [lib/include/General.hpp:99-103]():

```cpp
template<typename T>
static double ToFP(T point)
{
    return static_cast<double>(point) / 100.0;
}
```

This hardcodes `accuracy = 2`, which is incorrect for most files. Use the `PadFile` methods instead, which respect the file's actual accuracy value.

**Sources:** [lib/include/General.hpp:99-103]()

## Symbol Class

The `Symbol` class represents drill or back-drill symbols used for visualization. Defined in [lib/include/Symbol.hpp:13-23]():

```cpp
class Symbol {
public:
    uint32_t width;       // Symbol width (fixed-point)
    uint32_t height;      // Symbol height (fixed-point)
    Figure figure;        // Geometric shape
    std::string characters; // Text label or additional properties
};
```

Two `Symbol` instances exist in each `PadFile`:
- `drillSymbol` at [lib/include/PadFile.hpp:119]() - Primary drill symbol
- `backDrillSymbol` at [lib/include/PadFile.hpp:123]() - Back-drill symbol (when `drillmethod == Backdrill`)

**Sources:** [lib/include/Symbol.hpp:13-23](), [lib/include/PadFile.hpp:119-123]()

## Data Validation

All enumeration conversions use the `ToEnum<>()` template function at [lib/include/General.hpp:177-188](), which validates that the integer value maps to a defined enum entry. If validation fails, an `InvalidEnumEntry` exception is thrown.

Example usage:
```cpp
Units unit = ToUnits(rawValue);  // Throws if rawValue not in {1,2,3,4,5}
```

The `magic_enum` library provides compile-time enum reflection for this validation.

**Sources:** [lib/include/General.hpp:177-188](), [lib/include/Exception.hpp:11-18]()

## Summary

The OpenAllegroParser data model consists of:

1. **`PadFile`** - Root container with drill configuration, metadata, and layer collections
2. **`Pad`** - Individual geometric shapes with type, layer, figure, and dimensions
3. **Enumerations** - Type-safe classifications (`Units`, `Figure`, `HoleType`, `Drillmethod`, `PadstackUsage`, `Type`, `Layer`)
4. **Fixed-point system** - Consistent integer-based coordinate representation with configurable precision
5. **String indexing** - Indirect string references via `idxStrPairLst` to avoid duplication
6. **Layer lists** - Predefined mappings between indices and type/layer combinations

All structures are designed for direct memory mapping from binary format, with validation and conversion methods for safe access. The `to_string()` functions for each class (defined using `[[maybe_unused]]` at the end of header files) provide human-readable serialization for debugging.

---

