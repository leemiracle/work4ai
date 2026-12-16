<!-- source: DeepWiki mcp.deepwiki.com · repo iBotPeaches/Apktool · extra page Resource Value Types · fetched 2026-11-16 -->

# Resource Value Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptInvoker.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptInvoker.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/ResChunkHeader.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/ResChunkHeader.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/StyledString.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/StyledString.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResEntry.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResEntry.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResAttribute.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResAttribute.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResBag.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResBag.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResEnum.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResEnum.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResFlags.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResFlags.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResPlural.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResPlural.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResPrimitive.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResPrimitive.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResReference.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResReference.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResString.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResString.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResStyle.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResStyle.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResValue.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResValue.java)

</details>



This document details the internal representation and processing of resource values within Apktool's resource table package, specifically exploring the `brut.androlib.res.table.value` hierarchy (`ResValue`, `ResItem`, `ResBag`, `ResPrimitive`, `ResString`, `ResReference`, `ResFileReference`, `ResArray`, `ResStyle`, `ResAttribute`, `ResEnum`, `ResFlags`, `ResPlural`, `ResCustom`) and supporting data structures like `StyledString`.

## Core Hierarchy and Abstract Base Classes

All parsed resource values in Apktool's resource table extend from the abstract base class `ResValue`. Below it, values bifurcate into scalar items (`ResItem`) and composite collections (`ResBag`).

Diagram: Resource Value Hierarchy Mapping to Code Entities (`brut.androlib.res.table.value`)
```mermaid
classDiagram
    direction TB
    class ResValue["ResValue"]
    class ResItem["ResItem"]
    class ResBag["ResBag"]
    class ResPrimitive["ResPrimitive"]
    class ResString["ResString"]
    class ResReference["ResReference"]
    class ResFileReference["ResFileReference"]
    class ResCustom["ResCustom"]
    class ResArray["ResArray"]
    class ResStyle["ResStyle"]
    class ResAttribute["ResAttribute"]
    class ResEnum["ResEnum"]
    class ResFlags["ResFlags"]
    class ResPlural["ResPlural"]

    ResValue <|-- ResItem
    ResValue <|-- ResBag
    ResItem <|-- ResPrimitive
    ResItem <|-- ResString
    ResItem <|-- ResReference
    ResItem <|-- ResFileReference
    ResItem <|-- ResCustom
    ResBag <|-- ResArray
    ResBag <|-- ResStyle
    ResBag <|-- ResAttribute
    ResAttribute <|-- ResEnum
    ResAttribute <|-- ResFlags
    ResBag <|-- ResPlural
```

Sources: `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResBag.java:23-77`

---

## Primitive and Scalar Value Types

Scalar values represent single-typed entries decoded directly from resource table chunks or resource maps.

### ResPrimitive
`ResPrimitive` represents raw primitive values such as integers, booleans, floating-point numbers, dimensions, fractions, and colors [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResPrimitive.java:29-66]. It handles complex unit transformations—such as decoding Android's packed complex dimension/fraction representation into human-readable strings like `dp`, `sp`, `px`, or `%` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResPrimitive.java:73-127].

### ResString
`ResString` encapsulates string resource values [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResString.java:28-41]. It provides serialization routines that check compatibility against resource type specs (`ResTypeSpec`) and handle escape encoding via `ResStringEncoder` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResString.java:44-81].

### ResReference, ResFileReference, and ResCustom
- `ResReference` stores pointers to other resources via a `ResPackage` and `ResId`, distinguishing between normal resource references (`@pkg:type/name`) and theme attribute references (`?pkg:type/name`) [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResReference.java:32-49]. It includes dynamic resource ID remapping for shared libraries [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResReference.java:81-88].
- `ResFileReference` points to external file assets (such as drawables and raw layouts) via string paths.
- `ResCustom` acts as a placeholder or custom value representation (such as dummy IDs injected during lazy resolution [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResEnum.java:64-70]).

Sources: `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResPrimitive.java:29-127`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResString.java:28-81`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResReference.java:32-88`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResEnum.java:64-70`

---

## Complex Bag Value Types

Bags represent composite resources consisting of multiple sub-entries (such as style attributes, arrays, and plurals). The parsing routing logic is centralized in `ResBag.parse()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResBag.java:32-47].

Diagram: Bag Routing Logic and Factory Methods (`brut.androlib.res.table.value.ResBag`)
```mermaid
graph TD
    A["RawItem[] rawItems"] --> B["ResBag.parse(String typeName, ResReference parent, RawItem[] rawItems)"]
    B -->|"typeName == array"| C["ResArray.parse(ResReference parent, RawItem[] rawItems)"]
    B -->|"typeName == attr / ^attr-private"| D["ResAttribute.parse(ResReference parent, RawItem[] rawItems)"]
    B -->|"typeName == plurals"| E["ResPlural.parse(ResReference parent, RawItem[] rawItems)"]
    B -->|"typeName == style"| F["ResStyle.parse(ResReference parent, RawItem[] rawItems)"]
    
    D -->|"Type Flag contains ATTR_TYPE_ENUM"| G["ResEnum"]
    D -->|"Type Flag contains ATTR_TYPE_FLAGS"| H["ResFlags"]
    D -->|"Standard Attribute"| I["ResAttribute"]
```

Sources: `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResBag.java:32-47`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResAttribute.java:78-131`

### ResArray and ResPlural
- `ResArray` parses homogeneous or heterogeneous lists of `ResItem` objects and infers array type wrappers (`string-array`, `integer-array`, or generic `array`) during values XML serialization [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResArray.java:29-77].
- `ResPlural` manages quantity-based strings (`zero`, `one`, `few`, `many`, etc.) [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResPlural.java:30-102].

### ResAttribute, ResEnum, and ResStyle
- `ResAttribute` defines custom attributes, tracking flags, minimum/maximum scalar bounds, and base formatting constraints (`ATTR_TYPE_REFERENCE`, `ATTR_TYPE_STRING`, etc.) [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResAttribute.java:31-76].
- `ResEnum` extends `ResAttribute` to handle mutually exclusive named choice values mapping to integer codes [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResEnum.java:32-43].
- `ResFlags` extends `ResAttribute` to handle bitmask combination flags, utilizing internal priority and bit-count sorting algorithms to reconstitute flag combinations [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResFlags.java:33-45, 103-112].
- `ResStyle` encapsulates style definitions containing parent references and key-value pairs (`ResStyle.Item`) [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResStyle.java:34-84].

Sources: `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResArray.java:29-77`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResAttribute.java:31-131`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResEnum.java:32-43`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResFlags.java:33-112`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResPlural.java:30-102`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResStyle.java:34-84`

---

## Supporting Types and Styled Strings

### StyledString
Located in package `brut.androlib.res.data`, `StyledString` implements Java's `CharSequence` interface to preserve HTML-like span formatting tags (`<b>`, `<i>`, `<font>`) embedded within compiled Android binary string pools [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/StyledString.java:21-37]. Nested `Span` inner records track character offset boundaries (`mFirstChar`, `mLastChar`) and tag names [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/StyledString.java:77-105].

### Symbol and Item Containers
- `ResAttribute.Symbol` pairs a name reference (`ResReference`) with a primitive integer value (`ResPrimitive`) for enums and bitflags [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResAttribute.java:133-150].
- `ResStyle.Item` pairs an attribute key reference with a corresponding `ResItem` value inside style definitions [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResStyle.java:62-79].

Sources: `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/StyledString.java:21-105`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResAttribute.java:133-150`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResStyle.java:62-79`

---

