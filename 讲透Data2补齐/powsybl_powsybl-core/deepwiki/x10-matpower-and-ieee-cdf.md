<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · extra page MATPOWER and IEEE CDF · fetched 2026-11-22 -->

# MATPOWER and IEEE CDF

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
- [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/UcteNode.java](ucte/ucte-network/src/main/java/com/powsybl/ucte/network/UcteNode.java)

</details>



## Purpose and scope

This page describes the MATPOWER-to-IIDM import path that can be documented from the supplied source excerpts, including the visible parts of `MatpowerImporter` and its tests. The excerpts do not include the MATPOWER exporter, the `matpower-model` class definitions, or IEEE Common Data Format (CDF) implementation files. Consequently, this page does not infer their APIs or behavior.

Sources: [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:38-42](); [matpower/matpower-converter/src/test/java/com/powsybl/matpower/converter/MatpowerImporterTest.java:44-56]()

## MATPOWER importer

### Registration and import configuration

`MatpowerImporter` implements IIDM’s `Importer` interface and is registered as a service with `@AutoService(Importer.class)`. Its visible format metadata is verified by `MatpowerImporterTest`: format name `MATPOWER`, comment `MATPOWER Format to IIDM converter`, and supported extension `mat`. The importer exposes one parameter, `matpower.import.ignore-base-voltage`, a Boolean parameter whose default is `true`. [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:41-61](); [matpower/matpower-converter/src/test/java/com/powsybl/matpower/converter/MatpowerImporterTest.java:48-56]()

`MatpowerImporter` defines a private `Context` to carry the case’s `baseMva`, the base-voltage handling flag, and a list of slack buses. The visible excerpt establishes these fields and accessors, but does not show how the remainder of the importer reads input data or uses the context. [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:63-87]()

| Import concern | Visible code entity | Evidence |
|---|---|---|
| Service registration | `@AutoService(Importer.class)` on `MatpowerImporter` | [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:41-42]() |
| Format and extension contract | `getFormat`, `getComment`, `getSupportedExtensions` as tested | [matpower/matpower-converter/src/test/java/com/powsybl/matpower/converter/MatpowerImporterTest.java:48-56]() |
| Base-voltage option | `IGNORE_BASE_VOLTAGE_PARAMETER` | [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:58-61]() |
| Per-import state | `Context` | [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:63-87]() |
| Input model types referenced by importer | `MatpowerModel`, `MBus`, `MBranch` | [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:23-25](); [matpower/matpower/converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:89-99]() |

Sources: [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:23-25](); [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:41-87](); [matpower/matpower-converter/src/test/java/com/powsybl/matpower/converter/MatpowerImporterTest.java:48-56]()

### Visible conversion flow

The visible bus-conversion routine, `createBuses`, iterates over `MatpowerModel.getBuses()`. For each `MBus`, it asks `ContainersMapping` for a voltage-level ID and then a substation ID, creates or obtains the substation and voltage level, and creates the IIDM bus. A bus whose MATPOWER type is `MBus.Type.REF` is added to `Context.slackBuses`. The routine also delegates voltage-limit, load, shunt-compensator, and generator construction to helper methods, then applies accumulated voltage limits after the bus loop. [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:113-146]()

The visible branch classification distinguishes a line from a transformer using phase shift, tap ratio, and the endpoint buses’ base voltages. A branch with nonzero phase shift is not a line; a zero ratio is a line; otherwise, it is classified as a line only when the ratio is one and the endpoint base voltages match. `isTransformer` is the inverse of `isLine`. [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:89-103]()

**Diagram: MATPOWER bus records mapped to IIDM entities**

```mermaid
flowchart LR
    MATPOWER["MATPOWER case"]
    MODEL["MatpowerModel"]
    BUSES["MatpowerModel.getBuses()"]
    MAP["ContainersMapping"]
    SUB["createSubstation"]
    VL["createVoltageLevel"]
    BUS["createBus"]
    AUX["createLoad / createShuntCompensator / createGenerators"]
    LIMITS["setVoltageLimits"]
    SLACK["Context.slackBuses"]

    MATPOWER --> MODEL
    MODEL --> BUSES
    BUSES --> MAP
    MAP --> SUB
    SUB --> VL
    VL --> BUS
    BUSES --> AUX
    BUSES --> LIMITS
    BUS --> SLACK
```

Sources: [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:63-87](); [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:113-146]()

**Diagram: Natural-language bus conversion concepts associated with code entities**

```mermaid
flowchart TB
    INPUT["Input bus record"]
    RECORD["MBus"]
    NUMBER["MBus.getNumber()"]
    CONTAINERS["ContainersMapping"]
    VOLTAGE_ID["getVoltageLevelId"]
    SUBSTATION_ID["getSubstationId"]
    CREATE_SUB["createSubstation"]
    CREATE_VL["createVoltageLevel"]
    CREATE_BUS["createBus"]
    REF["MBus.Type.REF"]
    SLACK_LIST["Context.getSlackBuses()"]

    INPUT --> RECORD
    RECORD --> NUMBER
    NUMBER --> CONTAINERS
    CONTAINERS --> VOLTAGE_ID
    VOLTAGE_ID --> SUBSTATION_ID
    SUBSTATION_ID --> CREATE_SUB
    CREATE_SUB --> CREATE_VL
    CREATE_VL --> CREATE_BUS
    RECORD --> REF
    REF --> SLACK_LIST
```

Sources: [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:63-87](); [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:113-146]()

### Voltage limits and normalization

`createBuses` accumulates voltage-limit pairs by voltage-level ID and calls `setVoltageLimits` after processing the buses. In the visible implementation, the setter applies both limits when both are present. If the high limit is below the low limit, it logs a warning and swaps the values; if only one limit is present, it sets that limit alone. [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:113-170]()

Sources: [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:113-170]()

## MATPOWER model, exporter, and verification

### `matpower-model`

The visible importer imports `com.powsybl.matpower.model.*` and uses `MatpowerModel`, `MBus`, and `MBranch`. The provided excerpts do not include definitions for those classes or the model module’s parsing, serialization, or validation behavior. [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:23-25]()

The importer tests use `MatpowerModelFactory` to create cases and `MatpowerWriter.write` to write a case file for importer `exists` and `copy` checks. These tests demonstrate use of those APIs, but do not establish the full model schema or writer format options. [matpower/matpower-converter/src/test/java/com/powsybl/matpower/converter/MatpowerImporterTest.java:58-75]()

### `MatpowerExporter`

No `MatpowerExporter` source or test is present in the supplied excerpts. Its class name, export options, supported output behavior, and data flow therefore cannot be documented reliably here.

### Importer test coverage

The visible tests verify importer metadata and exercise named MATPOWER cases, including IEEE 9-, 14-, 30-, 57-, 118-, and 300-bus cases. They also include scenarios for phase shifters, inverted voltage limits, zero-impedance cases, and a DC-line case. A test explicitly sets `matpower.import.ignore-base-voltage` to `false` for the IEEE 30 case. [matpower/matpower-converter/src/test/java/com/powsybl/matpower/converter/MatpowerImporterTest.java:48-56](); [matpower/matpower-converter/src/test/java/com/powsybl/matpower/converter/MatpowerImporterTest.java:77-155]()

The tests also construct a case with inverted generator reactive capability limits and state that the importer should repair the values by swapping them. The visible test excerpt shows the setup and expectation that the resulting case matches the regular case; the implementation of that repair is outside the displayed importer lines. [matpower/matpower-converter/src/test/java/com/powsybl/matpower/converter/MatpowerImporterTest.java:157-175]()

Sources: [matpower/matpower-converter/src/test/java/com/powsybl/matpower/converter/MatpowerImporterTest.java:48-56](); [matpower/matpower-converter/src/test/java/com/powsybl/matpower/converter/MatpowerImporterTest.java:58-75](); [matpower/matpower-converter/src/test/java/com/powsybl/matpower/converter/MatpowerImporterTest.java:77-175]()

## IEEE Common Data Format

The supplied source excerpts contain no IEEE CDF converter or model implementation, nor tests identifying its importer/exporter contract. Its classes, supported files, record model, conversion mapping, options, and verification behavior cannot be established from the available evidence and are not specified here.

Sources: [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:1-171](); [matpower/matpower-converter/src/test/java/com/powsybl/matpower/converter/MatpowerImporterTest.java:1-185]()

---

