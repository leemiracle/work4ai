<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · extra page PowerFactory Converter · fetched 2026-11-22 -->

# PowerFactory Converter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java](matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java)
- [matpower/matpower-converter/src/test/java/com/powsybl/matpower/converter/MatpowerImporterTest.java](matpower/matpower-converter/src/test/java/com/powsybl/matpower/converter/MatpowerImporterTest.java)
- [matpower/matpower-converter/src/test/resources/ieee300.xiidm](matpower/matpower-converter/src/test/resources/ieee300.xiidm)
- [powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java](powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java)
- [powerfactory/powerfactory-converter/src/test/java/com/powsybl/powerfactory/converter/PowerFactoryImporterTest.java](powerfactory/powerfactory-converter/src/test/java/com/powsybl/powerfactory/converter/PowerFactoryImporterTest.java)
- [powerfactory/powerfactory-converter/src/test/resources/CapabilityCurveWithInvalidPoint.dgs](powerfactory/powerfactory-converter/src/test/resources/CapabilityCurveWithInvalidPoint.dgs)
- [powerfactory/powerfactory-converter/src/test/resources/CapabilityCurveWithInvalidPoint.xiidm](powerfactory/powerfactory-converter/src/test/resources/CapabilityCurveWithInvalidPoint.xiidm)
- [powerfactory/powerfactory-db/src/main/java/com/powsybl/powerfactory/db/DataObjectBuilder.java](powerfactory/powerfactory-db/src/main/java/com/powsybl/powerfactory/db/DataObjectBuilder.java)
- [powerfactory/powerfactory-dgs/src/main/java/com/powsybl/powerfactory/dgs/DgsParser.java](powerfactory/powerfactory-dgs/src/main/java/com/powsybl/powerfactory/dgs/DgsParser.java)
- [powerfactory/powerfactory-dgs/src/test/java/com/powsybl/powerfactory/dgs/DgsDataTest.java](powerfactory/powerfactory-dgs/src/test/java/com/powsybl/powerfactory/dgs/DgsDataTest.java)
- [powerfactory/powerfactory-dgs/src/test/resources/MatrixOversizedRows.dgs](powerfactory/powerfactory-dgs/src/test/resources/MatrixOversizedRows.dgs)
- [powerfactory/powerfactory-model/src/main/java/com/powsybl/powerfactory/model/DataObject.java](powerfactory/powerfactory-model/src/main/java/com/powsybl/powerfactory/model/DataObject.java)
- [powerfactory/powerfactory-model/src/test/java/com/powsybl/powerfactory/model/DataObjectTest.java](powerfactory/powerfactory-model/src/test/java/com/powsybl/powerfactory/model/DataObjectTest.java)
- [powerfactory/powerfactory-model/src/test/java/com/powsybl/powerfactory/model/StudyCaseTest.java](powerfactory/powerfactory-model/src/test/java/com/powsybl/powerfactory/model/StudyCaseTest.java)
- [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/UcteNode.java](ucte/ucte-network/src/main/java/com/powsybl/ucte/network/UcteNode.java)

</details>



## Purpose and scope

This page documents the PowerFactory conversion path in `powsybl-core`: parsing DGS input, representing PowerFactory objects as `DataObject` instances, building the object index, and converting selected source objects—especially `ElmSym` generators—into IIDM. The supplied code also shows importer metadata and tests that compare imported networks with XIIDM references. [powerfactory/powerfactory-dgs/src/main/java/com/powsybl/powerfactory/dgs/DgsParser.java:32-48]() [powerfactory/powerfactory-model/src/main/java/com/powsybl/powerfactory/model/DataObject.java:29-53]() [powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java:32-87]() [powerfactory/powerfactory-converter/src/test/java/com/powsybl/powerfactory/converter/PowerFactoryImporterTest.java:45-53]()

Sources: `powerfactory/powerfactory-dgs/src/main/java/com/powsybl/powerfactory/dgs/DgsParser.java`; `powerfactory/powerfactory-model/src/main/java/com/powsybl/powerfactory/model/DataObject.java`; `powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java`; `powerfactory/powerfactory-converter/src/test/java/com/powsybl/powerfactory/converter/PowerFactoryImporterTest.java`

## 1. Conversion architecture

The converter is organized around three representations: DGS or JSON input, the PowerFactory model (`StudyCase`, `DataObject`, and related index/reference types), and the IIDM `Network`. `GeneratorConverter` is an element-level converter that consumes a `DataObject` and an `ImportContext`, then adds a generator to a voltage level in the target network. The supplied files do not include the `PowerFactoryImporter` orchestration or the implementation of the database builder, so the exact importer call sequence and builder algorithm cannot be established from this source excerpt. [powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java:32-48]() [powerfactory/powerfactory-model/src/main/java/com/powsybl/powerfactory/model/DataObject.java:29-53]() [powerfactory/powerfactory-model/src/test/java/com/powsybl/powerfactory/model/StudyCaseTest.java:26-44]()

**Diagram: PowerFactory terms mapped to code entities**

```mermaid
flowchart LR
    DGS["DGS object table"] -->|"table header and attribute descriptions"| Parser["DgsParser"]
    Parser -->|"DgsHandler callbacks (declared in parser usage)"| Model["DataObject / DataClass"]
    Model -->|"DataObjectIndex association"| Index["DataObjectIndex"]
    Model -->|"ElmSym DataObject"| Converter["GeneratorConverter.create"]
    Converter -->|"getVoltageLevel / newGenerator"| IIDM["Network / VoltageLevel / Generator"]
```

Sources: `powerfactory/powerfactory-dgs/src/main/java/com/powsybl/powerfactory/dgs/DgsParser.java:32-48`; `powerfactory/powerfactory-dgs/src/main/java/com/powsybl/powerfactory/dgs/DgsParser.java:82-112`; `powerfactory/powerfactory-model/src/main/java/com/powsybl/powerfactory/model/DataObject.java:29-53`; `powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java:32-62`

### 1.1 Importer-facing format contract

`PowerFactoryImporterTest.testBase` asserts that the importer format identifier is `POWER-FACTORY`, its comment is `PowerFactory to IIDM converter`, and its supported extensions are `json`, `dgs`, and `properties`. The test demonstrates the public importer contract; the importer implementation itself is not included in the supplied files. [powerfactory/powerfactory-converter/src/test/java/com/powsybl/powerfactory/converter/PowerFactoryImporterTest.java:47-53]()

Sources: `powerfactory/powerfactory-converter/src/test/java/com/powsybl/powerfactory/converter/PowerFactoryImporterTest.java`

## 2. DGS parser

### 2.1 Parser structure and table headers

`DgsParser` defines a `ParsingContext` that tracks whether parsing is in the general section, the detected DGS version, the current table’s `ElementData` descriptors, and whether comma is being used as the decimal separator. The parser recognizes versions `V5`, `V6`, and `V7`; it also defines patterns for attribute descriptions and quoted text, plus default types for vector and matrix attributes. [powerfactory/powerfactory-dgs/src/main/java/com/powsybl/powerfactory/dgs/DgsParser.java:32-58]()

`readObjectTableHeader` splits a table header on semicolons, derives the class name from the first field, notifies the `DgsHandler` via `onObjectTableHeader`, and creates a fresh list of element descriptors. It then walks the remaining fields, dispatching matrix headers to `readMatrixAttributeHeader`, vector headers to `readVectorAttributeHeader`, and ordinary fields to `readSimpleAttributeHeader`. [powerfactory/powerfactory-dgs/src/main/java/com/powsybl/powerfactory/dgs/DgsParser.java:82-102]()

For simple attributes, `readSimpleAttributeHeader` parses the attribute description. In DGS V5, an attribute named `ID` is represented by an `IdElementData`; otherwise, the parser reports the attribute name and type through `onAttributeDescription` and records a `SimpleElementData` with the field’s offset. [powerfactory/powerfactory-dgs/src/main/java/com/powsybl/powerfactory/dgs/DgsParser.java:104-113]()

### 2.2 Vector and matrix header handling

A vector header is identified by `:SIZEROW`. The shown matrix-header detection requires adjacent `:SIZEROW` and `:SIZECOL` fields. `readMatrixAttributeHeader` extracts the matrix name, scans the following fields for matrix-coordinate headers, derives row and column counts from the maximum indexed coordinates, reports the matrix attribute description, and stores an `ElementDataMatrix` descriptor. The parser assigns a default matrix type of `FLOAT` when no matrix value field supplies another type. [powerfactory/powerfactory-dgs/src/main/java/com/powsybl/powerfactory/dgs/DgsParser.java:36-37]() [powerfactory/powerfactory-dgs/src/main/java/com/powsybl/powerfactory/dgs/DgsParser.java:115-155]() [powerfactory/powerfactory-dgs/src/main/java/com/powsybl/powerfactory/dgs/DgsParser.java:158-167]()

The supplied DGS example illustrates these declarations: `ElmSym` provides generator attributes such as `pgini`, `qgini`, `usetp`, and `av_mode`; `ElmTerm` provides terminal attributes; and `IntQlim` declares vector-like capability-curve data with indexed `cap_P`, `cap_Qmn`, and `cap_Qmx` fields. [powerfactory/powerfactory-converter/src/test/resources/CapabilityCurveWithInvalidPoint.dgs:27-33]() [powerfactory/powerfactory-converter/src/test/resources/CapabilityCurveWithInvalidPoint.dgs:78-79]()

### 2.3 Decimal separator behavior and parsing limits

The `ParsingContext` parses real values using `Float.parseFloat`. If the first attempt fails, it retries after replacing commas with periods and records that comma is the decimal separator for subsequent values. If both attempts fail, it throws `PowerFactoryException` with an invalid-real-value message. `parseDouble` delegates to `parseFloat` and widens the result. [powerfactory/powerfactory-dgs/src/main/java/com/powsybl/powerfactory/dgs/DgsParser.java:60-79]()

The supplied source excerpt ends during vector-header handling. It does not show the parser’s complete row-reading, object-construction, or parse-entry-point behavior; those details should not be inferred from the header routines alone. [powerfactory/powerfactory-dgs/src/main/java/com/powsybl/powerfactory/dgs/DgsParser.java:158-167]()

**Diagram: DGS header recognition mapped to parser routines**

```mermaid
flowchart TD
    Header["DGS object-table header"] --> Split["readObjectTableHeader: split fields"]
    Split --> ClassName["onObjectTableHeader(className)"]
    Split --> Detect["inspect each attribute header"]
    Detect --> Matrix{"SIZEROW followed by SIZECOL?"}
    Matrix -->|"yes"| MatrixRead["readMatrixAttributeHeader"]
    Matrix -->|"no"| Vector{"SIZEROW present?"}
    Vector -->|"yes"| VectorRead["readVectorAttributeHeader"]
    Vector -->|"no"| SimpleRead["readSimpleAttributeHeader"]
    MatrixRead --> Descriptor["ElementDataMatrix"]
    VectorRead --> Descriptor
    SimpleRead --> Descriptor
```

Sources: `powerfactory/powerfactory-dgs/src/main/java/com/powsybl/powerfactory/dgs/DgsParser.java:82-112`; `powerfactory/powerfactory-dgs/src/main/java/com/powsybl/powerfactory/dgs/DgsParser.java:115-167`

## 3. `DataObject` model and object references

### 3.1 Object identity, class, index, and attributes

`DataObject` stores a numeric ID, a `DataClass`, a `DataObjectIndex`, a mutable attribute-value map, an optional parent, and child objects. Its constructor requires a non-null class and index, retains the provided attribute map, and registers the new object with the index through `index.addDataObject(this)`. [powerfactory/powerfactory-model/src/main/java/com/powsybl/powerfactory/model/DataObject.java:29-53]()

The class exposes its ID, data class, data-class name, index, declared attribute names, attribute values, and child list. `getLocName` reads the `loc_name` string attribute and throws a `PowerFactoryException` if it is absent. The declared names come from the associated `DataClass`, while values are stored separately in `attributeValues`. [powerfactory/powerfactory-model/src/main/java/com/powsybl/powerfactory/model/DataObject.java:55-62]() [powerfactory/powerfactory-model/src/main/java/com/powsybl/powerfactory/model/DataObject.java:114-140]()

### 3.2 Parent-child navigation

`setParent` removes the object from its previous parent’s children, if any, adds it to the new parent’s children, and updates the parent reference. Child lookup supports filtering by data-class name, searching by `loc_name`, and walking a path of child names. These operations make the object tree navigable independently of lookup by object ID through the index. [powerfactory/powerfactory-model/src/main/java/com/powsybl/powerfactory/model/DataObject.java:64-105]() [powerfactory/powerfactory-model/src/main/java/com/powsybl/powerfactory/model/DataObject.java:107-112]()

### 3.3 Typed attribute access

`findAttributeValue` returns an optional value from the attribute map; `getAttributeValue` throws when the key has no value. Typed access uses the `DataClass` attribute definition to validate the declared type. The implementation explicitly permits `DOUBLE` attributes to be read as `FLOAT`, and `INTEGER` attributes as `INTEGER64`, to account for API compatibility cases. [powerfactory/powerfactory-model/src/main/java/com/powsybl/powerfactory/model/DataObject.java:134-150]()

Typed readers such as `findStringAttributeValue` and `getStringAttributeValue` delegate to the generic typed lookup and preserve the distinction between optional lookup and required lookup. `GeneratorConverter` uses these optional readers for fields that may not be present in every input, such as `iv_mode`, `av_mode`, and slack indicators. [powerfactory/powerfactory-model/src/main/java/com/powsybl/powerfactory/model/DataObject.java:172-190]() [powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java:89-95]() [powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java:127-133]()

### 3.4 Study-case context

The `StudyCaseTest` constructs a `StudyCase` with a name, instant, a list of `ElmNet` objects, and a `DataObjectIndex`. Its assertions verify that the study case exposes the name and time and that the index contains the expected objects. The test also exercises JSON round-tripping and checks multiple vector attribute types and object references in the restored index. [powerfactory/powerfactory-model/src/test/java/com/powsybl/powerfactory/model/StudyCaseTest.java:26-44]() [powerfactory/powerfactory-model/src/test/java/com/powsybl/powerfactory/model/StudyCaseTest.java:46-60]()

**Diagram: `DataObject` relationship model**

```mermaid
classDiagram
    class DataObject {
        long id
        DataClass dataClass
        DataObjectIndex index
        Map attributeValues
        DataObject parent
        List children
        getLocName()
        getChild()
        findAttributeValue()
    }
    class DataClass
    class DataObjectIndex
    class DataObjectRef
    DataObject --> DataClass : "describes"
    DataObject --> DataObjectIndex : "registers with"
    DataObject --> DataObject : "parent and children"
    DataObjectRef --> DataObject : "reference resolved by model"
```

Sources: `powerfactory/powerfactory-model/src/main/java/com/powsybl/powerfactory/model/DataObject.java:29-53`; `powerfactory/powerfactory-model/src/main/java/com/powsybl/powerfactory/model/DataObject.java:64-105`; `powerfactory/powerfactory-model/src/main/java/com/powsybl/powerfactory/model/DataObject.java:114-140`; `powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java:16-18`

## 4. Database builder boundary

The module includes `powerfactory-db/src/main/java/com/powsybl/powerfactory/db/DataObjectBuilder.java`, identified in the supplied file list as the database-builder implementation. Its contents were not included, so this page cannot describe its methods, how it creates or links objects, or how it interacts with the DGS parser. The model contract visible here is that each `DataObject` retains a `DataObjectIndex` and registers itself with that index at construction. [powerfactory/powerfactory-model/src/main/java/com/powsybl/powerfactory/model/DataObject.java:43-53]()

Sources: `powerfactory/powerfactory-model/src/main/java/com/powsybl/powerfactory/model/DataObject.java`; `powerfactory/powerfactory-db/src/main/java/com/powsybl/powerfactory/db/DataObjectBuilder.java` (file listed; contents not supplied)

## 5. `GeneratorConverter`

### 5.1 Conversion entry and IIDM adder

`GeneratorConverter` extends `AbstractConverter` and is constructed with an `ImportContext` and an IIDM `Network`. Its `create(DataObject elmSym)` method checks that the source object has one valid node, creates a `GeneratorModel`, resolves the target `VoltageLevel` from the node reference, and obtains the generator ID from the source object. [powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java:32-48]()

The converter builds an IIDM generator using `GeneratorAdder`. It sets the ID, enables ID uniqueness, assigns the node, active-power target, local reactive-power target, voltage target, and active-power limits. The voltage target is converted from per-unit form by multiplying `targetVpu` by the voltage level’s nominal voltage. When voltage regulation is enabled, it adds voltage regulation in `RegulationMode.VOLTAGE`; it then adds the generator to the network. [powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java:44-62]()

### 5.2 Source attributes and active-power limits

`GeneratorModel.create` reads the initial active and reactive generation from `pgini_a` and `qgini_a` when those attributes exist, falling back to required `pgini` and `qgini` values. It reads the voltage target from `usetp`. For active-power limits it uses `Pmin_uc` and `Pmax_uc` when available; otherwise, it derives a lower bound as the lesser of target P and zero, and an upper bound as the greater of target P and zero. [powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java:98-124]() [powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java:135-149]()

Voltage-regulator status is determined first from `iv_mode`, when present: the regulator is on if the value is `1`. If `iv_mode` is absent, the converter checks whether `av_mode` equals `constv`. [powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java:127-133]()

### 5.3 Reactive capability and limits

After adding the generator, the converter attempts to create a reactive capability curve from the source object. If a curve is available, it adds each point using its active-power coordinate and reactive limits. When a point has `qMax < qMin`, it logs a warning and swaps the values before adding the point. If no capability curve is available, it attempts to obtain reactive limits and, when present, adds IIDM minimum/maximum reactive limits. [powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java:62-86]()

The test fixture `CapabilityCurveWithInvalidPoint.dgs` contains an `ElmSym` source object and an `IntQlim` capability-curve table. Its XIIDM reference shows the resulting generator with a reactive capability curve and voltage-regulation state, giving a concrete input/output reference for this conversion case. [powerfactory/powerfactory-converter/src/test/resources/CapabilityCurveWithInvalidPoint.dgs:27-29]() [powerfactory/powerfactory-converter/src/test/resources/CapabilityCurveWithInvalidPoint.dgs:78-79]() [powerfactory/powerfactory-converter/src/test/resources/CapabilityCurveWithInvalidPoint.xiidm:11-22]()

### 5.4 Slack-generator detection

`GeneratorConverter.isSlack` returns true when `ip_ctrl` is present and equals `1`; otherwise, it checks whether the string attribute `bustp` is `SL`. This helper identifies a source object’s slack status, although the supplied excerpt does not show where the importer consumes this result. [powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java:89-96]()

**Diagram: generator source attributes mapped to IIDM entities**

```mermaid
flowchart LR
    Source["ElmSym DataObject"] --> Model["GeneratorModel.create"]
    Source --> NodeCheck["AbstractConverter.checkNodes"]
    Model -->|"pgini_a or pgini"| TargetP["GeneratorAdder.setTargetP"]
    Model -->|"qgini_a or qgini"| TargetQ["GeneratorAdder.setLocalTargetQ"]
    Model -->|"usetp multiplied by nominalV"| TargetV["GeneratorAdder.setLocalTargetV"]
    Model -->|"Pmin_uc/Pmax_uc or fallback"| ActiveLimits["GeneratorAdder.setMinP / setMaxP"]
    Model -->|"iv_mode or av_mode"| VoltageControl["GeneratorAdder.newVoltageRegulation"]
    Source --> Capability["CapabilityCurvePoint.create"]
    Capability -->|"valid or swapped Q limits"| Curve["ReactiveCapabilityCurveAdder"]
    Source --> ReactiveLimits["ReactiveLimits.create"]
    ReactiveLimits -->|"when no curve"| MinMax["Generator.newMinMaxReactiveLimits"]
    NodeCheck --> Generator["VoltageLevel.newGenerator"]
    TargetP --> Generator
    TargetQ --> Generator
    TargetV --> Generator
    ActiveLimits --> Generator
    VoltageControl --> Generator
    Curve --> Generator
    MinMax --> Generator
```

Sources: `powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java:40-87`; `powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java:98-149`; `powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java:152-166`

## 6. Input/output example and verification

The `CapabilityCurveWithInvalidPoint.dgs` fixture contains DGS object tables for a line, load, network, generator (`ElmSym`), terminals (`ElmTerm`), transformer, and capability curve (`IntQlim`). Its corresponding XIIDM reference records a `POWER-FACTORY` network with node-breaker voltage levels, a generator, capability-curve points, a load, a transformer, and a line. [powerfactory/powerfactory-converter/src/test/resources/CapabilityCurveWithInvalidPoint.dgs:15-33]() [powerfactory/powerfactory-converter/src/test/resources/CapabilityCurveWithInvalidPoint.dgs:37-53]() [powerfactory/powerfactory-converter/src/test/resources/CapabilityCurveWithInvalidPoint.dgs:78-79]() [powerfactory/powerfactory-converter/src/test/resources/CapabilityCurveWithInvalidPoint.xiidm:1-22]() [powerfactory/powerfactory-converter/src/test/resources/CapabilityCurveWithInvalidPoint.xiidm:34-54]()

`PowerFactoryImporterTest` exercises the importer with both DGS and JSON resources. Its comparison helper imports a resource through `PowerFactoryImporter.importData`, writes the resulting network with `NetworkSerDe`, and compares the output XML against an XIIDM reference. The test class also checks DGS loading through `PowerFactoryDataLoader.load` and importer `exists`/`copy` behavior. [powerfactory/powerfactory-converter/src/test/java/com/powsybl/powerfactory/converter/PowerFactoryImporterTest.java:55-100]()

The tests include generator-specific cases for inputs with or without `iv_mode`, alternate `av_mode`, absent active limits, and different reactive-limit sources. Those test names indicate the conversion cases covered; their detailed assertions and expected values are outside the supplied excerpt. [powerfactory/powerfactory-converter/src/test/java/com/powsybl/powerfactory/converter/PowerFactoryImporterTest.java:133-176]()

Sources: `powerfactory/powerfactory-converter/src/test/resources/CapabilityCurveWithInvalidPoint.dgs`; `powerfactory/powerfactory-converter/src/test/resources/CapabilityCurveWithInvalidPoint.xiidm`; `powerfactory/powerfactory-converter/src/test/java/com/powsybl/powerfactory/converter/PowerFactoryImporterTest.java`

## 7. Source coverage and implementation boundaries

The supplied source supports detailed documentation of DGS table-header handling, the `DataObject` structure and typed lookup pattern, and the generator conversion logic. It does not include the full `DgsParser`, `DataObjectBuilder`, or `PowerFactoryImporter` implementations. Consequently, parser row decoding beyond the shown header methods, builder construction and linking behavior, importer orchestration, and conversions for non-generator elements are not specified here. [powerfactory/powerfactory-dgs/src/main/java/com/powsybl/powerfactory/dgs/DgsParser.java:82-167]() [powerfactory/powerfactory-model/src/main/java/com/powsybl/powerfactory/model/DataObject.java:29-53]() [powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java:32-87]()

Sources: `powerfactory/powerfactory-dgs/src/main/java/com/powsybl/powerfactory/dgs/DgsParser.java`; `powerfactory/powerfactory-model/src/main/java/com/powsybl/powerfactory/model/DataObject.java`; `powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java`

---

