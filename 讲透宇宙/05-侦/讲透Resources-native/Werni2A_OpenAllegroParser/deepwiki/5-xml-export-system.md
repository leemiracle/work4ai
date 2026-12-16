<!-- source: DeepWiki mcp.deepwiki.com · repo Werni2A/OpenAllegroParser · page 5 XML Export System · fetched 2026-11-16 -->

# XML Export System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/pad.md](doc/pad.md)
- [lib/include/XmlGenerator.hpp](lib/include/XmlGenerator.hpp)
- [lib/src/XmlGenerator.cpp](lib/src/XmlGenerator.cpp)

</details>



## Purpose and Scope

The XML Export System converts parsed padstack data from the internal `PadFile` data structure into PXML (Padstack XML) format, which is the XML-based format used by Cadence Allegro's Padstack Editor. This system bridges the binary parsing pipeline to human-readable and tool-compatible XML output.

This page covers the overall XML export architecture and workflow. For detailed information about the `XmlGenerator` class implementation, see [XmlGenerator Class](#5.1). For the PXML format structure and schema, see [PXML Format Specification](#5.2). For information about the input data structures, see [Data Model](#4).

**Sources:** [lib/src/XmlGenerator.cpp:1-518](), [lib/include/XmlGenerator.hpp:1-56]()

---

## System Architecture

The XML Export System is built around the `XmlGenerator` class, which consumes a `PadFile` object and produces PXML output using the TinyXML2 library for XML document construction.

### Component Diagram

```mermaid
graph TB
    subgraph "Input Data"
        PadFile["PadFile<br/>Parsed padstack data"]
        ExportVer["Export Version<br/>unsigned int"]
    end
    
    subgraph "XmlGenerator Class"
        Constructor["XmlGenerator()<br/>Constructor"]
        GenXml["generateXml()<br/>Build XML structure"]
        ExpXml["exportToXml()<br/>Write to file"]
        AppendSym["appendSymbol()<br/>Add Symbol elements"]
        AppendPad["appendPad()<br/>Add Pad elements"]
        FloatFmt["Float Format Methods<br/>getFloatFmt*()"]
    end
    
    subgraph "External Library"
        TinyXML["TinyXML2<br/>XMLDocument<br/>XMLElement<br/>XMLNode"]
    end
    
    subgraph "Formatting Libraries"
        Fmt["fmt library<br/>String formatting"]
    end
    
    subgraph "Output"
        PXML["*.pxml file<br/>XML format"]
    end
    
    PadFile --> Constructor
    ExportVer --> Constructor
    Constructor --> GenXml
    GenXml --> AppendSym
    GenXml --> AppendPad
    GenXml --> FloatFmt
    GenXml --> TinyXML
    FloatFmt --> Fmt
    AppendSym --> TinyXML
    AppendPad --> TinyXML
    TinyXML --> ExpXml
    ExpXml --> PXML
```

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `XmlGenerator` | Class | Orchestrates XML document generation |
| `PadFile` | Data Structure | Contains parsed padstack data |
| `XMLDocument` | TinyXML2 | In-memory XML document representation |
| `mExportVersion` | Member Variable | Controls version-specific XML formatting |
| TinyXML2 | External Library | XML DOM manipulation |
| fmt | External Library | Format string operations |

**Sources:** [lib/include/XmlGenerator.hpp:21-53](), [lib/src/XmlGenerator.cpp:1-18]()

---

## Export Workflow

The XML export process follows a structured pipeline from initialization through file writing.

### Export Process Flow

```mermaid
graph TD
    Start["Start Export"]
    CreateGen["Create XmlGenerator<br/>with PadFile & version"]
    CallGenXml["Call generateXml()"]
    
    subgraph "generateXml() Process"
        CreateDoc["Create XMLDocument<br/>with declaration"]
        AddRoot["Add <padstacks> root"]
        AddPadstack["Add <padstack> element<br/>with version attribute"]
        AddBasic["Add basic properties<br/>name, usage, units, accuracy"]
        CheckDrill{"Has drill<br/>info?"}
        AddDrill["Add <drillinfo> section<br/>slothole, multidrill,<br/>symbols, backdrill"]
        AddPreDef["Add predefined layer pads<br/>from preDefLayers vector"]
        AddUsrDef["Add user-defined layer pads<br/>from usrDefLayers vector"]
        CheckOpts{"Has special<br/>options?"}
        AddOpts["Add <options> section<br/>poly_via, lock_layer_span"]
    end
    
    CallExport["Call exportToXml(path)"]
    WriteFile["TinyXML2 SaveFile()"]
    CheckErr{"XML_SUCCESS?"}
    ThrowErr["Throw runtime_error"]
    Complete["Export Complete"]
    
    Start --> CreateGen
    CreateGen --> CallGenXml
    CallGenXml --> CreateDoc
    CreateDoc --> AddRoot
    AddRoot --> AddPadstack
    AddPadstack --> AddBasic
    AddBasic --> CheckDrill
    CheckDrill -->|Yes| AddDrill
    CheckDrill -->|No| AddPreDef
    AddDrill --> AddPreDef
    AddPreDef --> AddUsrDef
    AddUsrDef --> CheckOpts
    CheckOpts -->|Yes| AddOpts
    CheckOpts -->|No| CallExport
    AddOpts --> CallExport
    CallExport --> WriteFile
    WriteFile --> CheckErr
    CheckErr -->|Yes| Complete
    CheckErr -->|No| ThrowErr
```

**Sources:** [lib/src/XmlGenerator.cpp:213-518]()

---

## Float Formatting Strategy

The XML Export System must convert fixed-point integer coordinates to floating-point decimal strings. The formatting strategy depends on the export version and the type of value being formatted.

### Float Format Decision Logic

```mermaid
graph TD
    FixedPt["Fixed-Point Value<br/>from PadFile"]
    Convert["PadFile.FixedPtToFloatPt()"]
    Float["Floating-Point Value"]
    
    CheckType{"Value is for<br/>Tuple or Scalar?"}
    CallTuple["getFloatFmtForTuple()"]
    CallScalar["getFloatFmtForScalar()"]
    
    CheckVerT{"Export Version?"}
    CheckVerS{"Export Version?"}
    
    FixFmtT["getFloatFmtFixAccuracy()<br/>returns %%.%df"]
    AdjFmtT["getFloatFmtAdjAccuracy()<br/>returns %g"]
    
    FixFmtS["getFloatFmtFixAccuracy()<br/>returns %%.%df"]
    AdjFmtS["getFloatFmtAdjAccuracy()<br/>returns %g"]
    
    UsePrecision["Use accuracy from PadFile<br/>e.g., %.4f"]
    UseGeneral["Use general format<br/>removes trailing zeros"]
    
    FormatStr["fmt::sprintf(format, value)"]
    XMLText["Set as XML element text"]
    
    FixedPt --> Convert
    Convert --> Float
    Float --> CheckType
    CheckType -->|Tuple| CallTuple
    CheckType -->|Scalar| CallScalar
    
    CallTuple --> CheckVerT
    CheckVerT -->|"Version 0"| FixFmtT
    CheckVerT -->|"Version 1+"| AdjFmtT
    
    CallScalar --> CheckVerS
    CheckVerS -->|"Version 0"| FixFmtS
    CheckVerS -->|"Version 1+"| AdjFmtS
    
    FixFmtT --> UsePrecision
    FixFmtS --> UsePrecision
    AdjFmtT --> UseGeneral
    AdjFmtS --> UseGeneral
    
    UsePrecision --> FormatStr
    UseGeneral --> FormatStr
    FormatStr --> XMLText
```

**Format Methods:**

| Method | Purpose | Version 0 | Version 1+ |
|--------|---------|-----------|------------|
| `getFloatFmtFixAccuracy()` | Fixed precision format | `"%.4f"` (example) | Not used |
| `getFloatFmtAdjAccuracy()` | Adjusted precision format | Not used | `"%g"` |
| `getFloatFmtForTuple()` | Format for coordinate pairs | Fixed | Adjusted |
| `getFloatFmtForScalar()` | Format for single values | Fixed | Adjusted |

**Sources:** [lib/src/XmlGenerator.cpp:165-210](), [lib/include/XmlGenerator.hpp:29-34]()

---

## Export Version Differences

The `XmlGenerator` supports multiple export versions corresponding to different versions of Cadence Padstack Editor. Version differences affect XML structure and formatting.

### Version-Dependent Behaviors

| Aspect | Version 0 | Version 1 |
|--------|-----------|-----------|
| Float formatting | Fixed precision (`%.4f`) | General format (`%g`) |
| Tolerance output | Only if non-zero | Always output |
| Element ordering | `counterangle` then `counterdepth` | `counterdepth` then `counterangle` |
| Tuple coordinates | Fixed precision | Removes trailing zeros |

**Version-Specific Code Locations:**

- Float format selection: [lib/src/XmlGenerator.cpp:183-210]()
- Counterbore/sink tolerances: [lib/src/XmlGenerator.cpp:395-422]()
- Counter angle/depth ordering: [lib/src/XmlGenerator.cpp:431-440]()

**Sources:** [lib/src/XmlGenerator.cpp:395-440](), [lib/include/XmlGenerator.hpp:46-48]()

---

## XML Document Structure Generation

The `generateXml()` method constructs the XML document by traversing the `PadFile` data structure and creating corresponding XML elements.

### XML Construction Sequence

```mermaid
graph TD
    Start["generateXml() called"]
    
    subgraph "Document Setup"
        Decl["Create XML declaration<br/>XMLDeclaration"]
        Root["Create <padstacks> root node"]
        Padstack["Create <padstack> element<br/>setAttribute version=1.0"]
    end
    
    subgraph "Basic Properties"
        Name["<padstackname><br/>mPadFile.getPadName()"]
        Usage["<padstackusage><br/>mPadFile.padstackusage"]
        Units["<units><br/>mPadFile.unit"]
        Accuracy["<accuracy><br/>mPadFile.accuracy"]
    end
    
    subgraph "Drill Information"
        CheckD{"holeType != NONE<br/>OR drillSymbol?"}
        DrillInfo["<drillinfo>"]
        Slothole["appendSlothole()<br/>type, plating, dimensions"]
        Multidrill["appendMultidrill()<br/>rows, columns, clearance"]
        DrillSym["appendSymbol()<br/>drillSymbol"]
        BackDrill["appendBackdrill()<br/>diameter, symbol"]
        CounterBS["appendCounterboresink()<br/>diameter, tolerances"]
    end
    
    subgraph "Layer Definitions"
        PreDef["Iterate preDefLayers<br/>find matching exportLayerLst"]
        UsrDef["Iterate usrDefLayers<br/>add user-defined pads"]
        CallAppendPad["Call appendPad()<br/>for each layer"]
    end
    
    subgraph "Special Options"
        CheckO{"isPolyVia OR<br/>lock_layer_span?"}
        Options["<options>"]
        PolyVia["<poly_via>"]
        SuppressNC["<supress_unconnected>"]
        LockSpan["<lock_layer_span>"]
    end
    
    Start --> Decl
    Decl --> Root
    Root --> Padstack
    Padstack --> Name
    Name --> Usage
    Usage --> Units
    Units --> Accuracy
    
    Accuracy --> CheckD
    CheckD -->|Yes| DrillInfo
    DrillInfo --> Slothole
    Slothole --> Multidrill
    Multidrill --> DrillSym
    DrillSym --> BackDrill
    BackDrill --> CounterBS
    CounterBS --> PreDef
    CheckD -->|No| PreDef
    
    PreDef --> UsrDef
    UsrDef --> CallAppendPad
    CallAppendPad --> CheckO
    
    CheckO -->|Yes| Options
    Options --> PolyVia
    PolyVia --> SuppressNC
    SuppressNC --> LockSpan
    LockSpan --> End["End generateXml()"]
    CheckO -->|No| End
```

**Key Element Construction Methods:**

- `appendSymbol()`: Adds drill symbol elements (figure, width, height, characters) - [lib/src/XmlGenerator.cpp:44-67]()
- `appendPad()`: Adds pad layer elements (type, layer, figure, dimensions, geometry) - [lib/src/XmlGenerator.cpp:70-162]()
- `generateXml()`: Main orchestration method - [lib/src/XmlGenerator.cpp:213-506]()

**Sources:** [lib/src/XmlGenerator.cpp:213-506]()

---

## Predefined vs User-Defined Layers

The system handles two types of layer definitions differently when exporting to XML.

### Layer Export Strategy

```mermaid
graph LR
    subgraph "PadFile Data"
        PreDefVec["preDefLayers<br/>vector<Pad>"]
        UsrDefVec["usrDefLayers<br/>vector<Pad>"]
    end
    
    subgraph "Export Logic"
        ExportLst["exportLayerLst<br/>Static layer order definition"]
        IterPreDef["Iterate by exportLayerLst order"]
        FindMatch["std::find_if()<br/>Match layer & type"]
        IterUsrDef["Iterate usrDefLayers"]
        CheckUsrStr{"mUsrStr.empty()?"}
    end
    
    subgraph "Pad Export"
        AppendPreDef["appendPad(pad, false)<br/>Use enum name"]
        AppendUsrDef["appendPad(pad, true)<br/>Use mUsrStr"]
    end
    
    PreDefVec --> IterPreDef
    ExportLst --> IterPreDef
    IterPreDef --> FindMatch
    FindMatch -->|Found| AppendPreDef
    
    UsrDefVec --> IterUsrDef
    IterUsrDef --> CheckUsrStr
    CheckUsrStr -->|No| AppendUsrDef
```

**Predefined Layers:**
- Exported in specific order defined by `exportLayerLst`
- Layer name derived from `Layer` enum via `to_string(aObj.getLayer())`
- Matching performed on both layer type and layer enum value
- Code: [lib/src/XmlGenerator.cpp:444-464]()

**User-Defined Layers:**
- Exported in order they appear in `usrDefLayers` vector
- Layer name taken from `Pad.mUsrStr` string member
- Only exported if `mUsrStr` is non-empty
- Code: [lib/src/XmlGenerator.cpp:466-475]()

**Sources:** [lib/src/XmlGenerator.cpp:70-79](), [lib/src/XmlGenerator.cpp:444-475]()

---

## Coordinate and Dimension Export

Geometric values stored as fixed-point integers in `PadFile` are converted to floating-point strings with appropriate formatting.

### Coordinate Export Patterns

**Scalar Values** (single dimension):
```
width → FixedPtToFloatPt(width) → fmt::sprintf(format) → "0.0254"
```

**Tuple Values** (coordinate pairs):
```
(offsetX, offsetY) → "(%.4f;%.4f)" → "(0.0000;0.0254)"
```

**Implementation Locations:**

| Value Type | Code Location | Format Method |
|------------|---------------|---------------|
| Pad width/height | [lib/src/XmlGenerator.cpp:112-118]() | `getFloatFmtForScalar()` |
| Pad offset | [lib/src/XmlGenerator.cpp:88-96]() | `getFloatFmtForTuple()` |
| Drill dimensions | [lib/src/XmlGenerator.cpp:268-279]() | `getFloatFmtForScalar()` |
| Drill offset | [lib/src/XmlGenerator.cpp:295-303]() | `getFloatFmtForTuple()` |
| Clearances | [lib/src/XmlGenerator.cpp:339-347]() | `getFloatFmtForTuple()` |

**Sources:** [lib/src/XmlGenerator.cpp:88-118](), [lib/src/XmlGenerator.cpp:268-303]()

---

## TinyXML2 Integration

The system uses TinyXML2 for XML DOM construction and serialization.

### TinyXML2 Usage Pattern

```mermaid
graph TD
    XMLDoc["XMLDocument mXml<br/>Member variable"]
    
    subgraph "Element Creation"
        NewElem["mXml.NewElement(name)"]
        SetAttr["element->SetAttribute(name, value)"]
        SetText["element->SetText(text)"]
    end
    
    subgraph "Tree Construction"
        GetParent["Parent XMLElement*"]
        Insert["parent->InsertEndChild(element)"]
    end
    
    subgraph "File Writing"
        SaveFile["mXml.SaveFile(path)"]
        CheckError["XMLError result"]
        ThrowOnFail["throw runtime_error"]
    end
    
    XMLDoc --> NewElem
    NewElem --> SetAttr
    NewElem --> SetText
    SetText --> GetParent
    GetParent --> Insert
    Insert --> SaveFile
    SaveFile --> CheckError
    CheckError -->|"!= XML_SUCCESS"| ThrowOnFail
```

**Key TinyXML2 Types Used:**

| Type | Purpose | Usage |
|------|---------|-------|
| `XMLDocument` | Root document object | `mXml` member variable |
| `XMLDeclaration` | XML declaration header | Created via `NewDeclaration()` |
| `XMLElement` | XML element nodes | Created via `NewElement(name)` |
| `XMLNode` | Base node type | Used for parent references |
| `XMLError` | Error code enum | Returned from `SaveFile()` |

**Sources:** [lib/src/XmlGenerator.cpp:509-518](), [lib/include/XmlGenerator.hpp:50-51](), [lib/src/XmlGenerator.cpp:6-7]()

---

## Integration Points

The XML Export System interfaces with other major components of OpenAllegroParser.

### System Integration Map

```mermaid
graph TB
    subgraph "Binary Parsing"
        Parser["Parser<br/>Reads binary files"]
        PadFile["PadFile<br/>Data structure"]
    end
    
    subgraph "XML Export System"
        XmlGen["XmlGenerator<br/>Converts to XML"]
    end
    
    subgraph "CLI Application"
        MainCLI["main.cpp<br/>Command-line interface"]
        ExportPath["File path handling"]
    end
    
    subgraph "External Tools"
        PadEditor["Cadence Padstack Editor<br/>Can import PXML"]
    end
    
    Parser -->|"Creates"| PadFile
    PadFile -->|"Passed to"| XmlGen
    MainCLI -->|"Instantiates"| XmlGen
    MainCLI -->|"Provides"| ExportPath
    XmlGen -->|"Writes"| PXML["*.pxml file"]
    PXML -->|"Imported by"| PadEditor
```

**Integration with Parser:** The Parser creates and populates a `PadFile` object which is then passed to `XmlGenerator` as a const reference.

**Integration with CLI:** The command-line application orchestrates the export process by:
1. Parsing binary input files to create `PadFile`
2. Constructing `XmlGenerator` with appropriate export version
3. Calling `generateXml()` and `exportToXml()`

**Integration with Cadence Tools:** The generated PXML files can be imported by Cadence Padstack Editor for viewing, editing, or re-exporting to binary format. See [Integration with Cadence Tools](#8.3) for details.

**Sources:** [lib/include/XmlGenerator.hpp:25-27](), [doc/pad.md:18-21]()

---

## Error Handling

The XML Export System employs exception-based error handling for file I/O failures.

**Error Scenarios:**

| Error Type | Detection | Response |
|------------|-----------|----------|
| File write failure | `XMLError != XML_SUCCESS` | `throw std::runtime_error` with path and error code |
| Invalid geometry | `HoleType::NONE` in symmetry check | `throw std::invalid_argument` |
| Unimplemented hole type | Unknown `HoleType` in switch | `throw std::invalid_argument` |

**Error Handling Code:**
- File save error: [lib/src/XmlGenerator.cpp:509-518]()
- Hole type validation: [lib/src/XmlGenerator.cpp:21-42]()

**Sources:** [lib/src/XmlGenerator.cpp:509-518](), [lib/src/XmlGenerator.cpp:21-42]()

---

