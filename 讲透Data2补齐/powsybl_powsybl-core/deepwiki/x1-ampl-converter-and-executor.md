<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · extra page AMPL Converter and Executor · fetched 2026-11-22 -->

# AMPL Converter and Executor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ampl-converter/src/main/java/com/powsybl/ampl/converter/AmplNetworkWriter.java](ampl-converter/src/main/java/com/powsybl/ampl/converter/AmplNetworkWriter.java)
- [ampl-converter/src/main/java/com/powsybl/ampl/converter/DefaultAmplNetworkUpdater.java](ampl-converter/src/main/java/com/powsybl/ampl/converter/DefaultAmplNetworkUpdater.java)
- [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java](ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/SwitchConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/SwitchConversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/SynchronousMachineConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/SynchronousMachineConversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/HvdcConverterConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/HvdcConverterConversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/HvdcUpdateTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/HvdcUpdateTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/modified/CgmesConformity1ModifiedConversionTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/modified/CgmesConformity1ModifiedConversionTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/SteadyStateHypothesisExportTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/SteadyStateHypothesisExportTest.java)
- [cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java](cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java)
- [commons/src/main/java/com/powsybl/commons/extensions/AbstractExtendable.java](commons/src/main/java/com/powsybl/commons/extensions/AbstractExtendable.java)
- [commons/src/main/java/com/powsybl/commons/extensions/Extendable.java](commons/src/main/java/com/powsybl/commons/extensions/Extendable.java)
- [commons/src/main/java/com/powsybl/commons/io/FileUtil.java](commons/src/main/java/com/powsybl/commons/io/FileUtil.java)
- [commons/src/main/java/com/powsybl/commons/json/JsonUtil.java](commons/src/main/java/com/powsybl/commons/json/JsonUtil.java)
- [commons/src/test/java/com/powsybl/commons/io/FileUtilTest.java](commons/src/test/java/com/powsybl/commons/io/FileUtilTest.java)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Battery.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Battery.java)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Generator.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Generator.java)
- [iidm/iidm-criteria/src/test/java/com/powsybl/iidm/criteria/RegexCriterionTest.java](iidm/iidm-criteria/src/test/java/com/powsybl/iidm/criteria/RegexCriterionTest.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractIdentifiable.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractIdentifiable.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractNetwork.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractNetwork.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractPropertiesHolder.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractPropertiesHolder.java)
- [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/Replace3TwoWindingsTransformersByThreeWindingsTransformers.java](iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/Replace3TwoWindingsTransformersByThreeWindingsTransformers.java)
- [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/ReplaceThreeWindingsTransformersBy3TwoWindingsTransformers.java](iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/ReplaceThreeWindingsTransformersBy3TwoWindingsTransformers.java)
- [iidm/iidm-serde/src/main/java/com/powsybl/iidm/serde/NetworkSerDe.java](iidm/iidm-serde/src/main/java/com/powsybl/iidm/serde/NetworkSerDe.java)
- [iidm/iidm-serde/src/main/java/com/powsybl/iidm/serde/extensions/AbstractVersionableNetworkExtensionSerDe.java](iidm/iidm-serde/src/main/java/com/powsybl/iidm/serde/extensions/AbstractVersionableNetworkExtensionSerDe.java)

</details>



## Purpose and scope

This page documents the AMPL conversion path represented in the available source excerpts: the versioned exporter contract and the legacy `BasicAmplExporter` implementation. The requested `AmplNetworkWriter`, `AmplNetworkUpdater` read-back path, and `ampl-executor` integration cannot be described at implementation level from the supplied contents: their source files are named, but their contents and line ranges are not included. Accordingly, this page does not infer their behavior. [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:28-55]()

Sources: `ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java`

## AMPL conversion entities

The visible exporter is `BasicAmplExporter`, in the `com.powsybl.ampl.converter.version` package. It implements `AmplColumnsExporter` and receives an `AmplExportConfig`, IIDM `Network`, `StringToIntMapper<AmplSubset>`, variant index, fault number, and action number through its constructor. The class comment identifies it as a legacy exporter intended for backward compatibility, with fixes only. [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:8-16](), [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:28-55]()

| Code entity | Role evidenced by the available source |
|---|---|
| `BasicAmplExporter` | Legacy implementation of `AmplColumnsExporter`; stores export configuration, network, subset mapper, and variant/fault/action indices. [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:28-55]() |
| `AmplColumnsExporter` | Interface implemented by `BasicAmplExporter`; the excerpt shows its column-description methods being overridden. [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:35-37](), [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:57-95]() |
| `AmplExportConfig` | Configuration consumed by the exporter, including the ratio-tap-changer voltage-target option and action-type label used in column definitions. [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:38-39](), [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:57-95]() |
| `StringToIntMapper<AmplSubset>` | Mapper supplied to the exporter alongside the network and export indices. [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:38-55]() |

Sources: `ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java`

### Natural-language to code-entity map

**Diagram: Export configuration and exporter entities**

```mermaid
flowchart LR
    Network["IIDM Network"]
    Config["AMPL export configuration"]
    Mapper["AMPL subset integer mapper"]
    Indices["variantIndex faultNum actionNum"]
    Exporter["BasicAmplExporter"]
    Contract["AmplColumnsExporter"]

    Network --> Exporter
    Config --> Exporter
    Mapper --> Exporter
    Indices --> Exporter
    Exporter --> Contract
```

`BasicAmplExporter` is constructed with the network, configuration, mapper, and three integer indices, and implements `AmplColumnsExporter`. [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:35-55]()

Sources: `ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java`

## Exporter column descriptions

`BasicAmplExporter` exposes column-description methods for several AMPL data categories. The methods construct `Column` instances and return lists; the excerpt establishes these schemas but does not show the corresponding row-writing logic. [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:57-95]()

| Method | Column groups visible in the excerpt |
|---|---|
| `getRtcColumns()` | Variant, number, tap/table/load fields, optional `targetV`, fault, configured action label, and ID. `targetV` is included only when `config.isExportRatioTapChangerVoltageTarget()` is true. [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:57-72]() |
| `getPtcColumns()` | Variant, number, tap/table, fault, configured action label, and ID. [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:74-83]() |
| `getCurrentLimitsColumns()` | Variant, number, branch, side, current limit, acceptance duration, fault, and configured action label. [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:85-95]() |
| `getHvdcLinesColumns()` | Variant, number, HVDC type and converter stations, resistance, nominal voltage, converter mode, target power, maximum power, fault/action fields, ID, and description. [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:97-115]() |
| `getLccConverterStationsColumns()` | Variant/number and connection identifiers, substation, loss and power-factor fields, fault/action fields, ID/description, and active/reactive power. [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:117-134]() |
| `getVscConverterStationsColumns()` | Variant/number and connection identifiers, active/reactive limits and targets, voltage-regulation fields, loss factor, fault/action fields, ID/description, and active/reactive power. [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:136-163]() |
| `getSubstationsColumns()` | Variant, number, reserved fields, nominal/minimum/maximum voltage, fault/action fields, country, ID, and description. [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:165-181]() |
| `getLoadsColumns()` | The excerpt begins the load schema with variant, number, bus, substation, active/reactive initial demand, fault/action fields, ID, and description. [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:183-195]() |

Sources: `ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java`

## Data flow visible in the supplied exporter excerpt

The available implementation evidence supports a limited flow: an IIDM `Network` and export-related inputs are passed to `BasicAmplExporter`; callers can then request category-specific column descriptions through its `AmplColumnsExporter` methods. The excerpt does not show a writer calling these methods, table formatting, output-file creation, or the serialization of data rows. [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:35-55](), [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:57-95]()

**Diagram: Known exporter flow and evidence boundary**

```mermaid
flowchart LR
    Input["Network and export inputs"]
    Basic["BasicAmplExporter"]
    Columns["getRtcColumns getPtcColumns getCurrentLimitsColumns"]
    Other["HVDC converter substation and load column methods"]
    Writer["AmplNetworkWriter implementation not included"]
    Output["AMPL file-writing behavior not established by excerpt"]

    Input --> Basic
    Basic --> Columns
    Basic --> Other
    Writer -.-> Basic
    Writer -.-> Output
```

The solid paths represent constructor inputs and column-description methods visible in `BasicAmplExporter`; the dashed writer/output relationships are not established by the supplied source excerpt. [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:35-55](), [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:57-95]()

Sources: `ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java`

## Versioned exporters, read-back, and computation integration

The available source shows the `version` package and the `BasicAmplExporter` class, but does not provide the version-selection mechanism, other exporter implementations, or a call site that selects an exporter. It therefore supports identifying `BasicAmplExporter` as a legacy-compatible implementation, but not documenting the complete versioned-exporter lifecycle. [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:8-10](), [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:28-35]()

The supplied contents do not include the implementation of `AmplNetworkWriter`, `AmplNetworkUpdater` or `DefaultAmplNetworkUpdater`, nor any `ampl-executor` classes. Consequently, the writer’s orchestration and file layout, the updater’s parsing and IIDM mutation behavior, and the executor’s computation-manager or command integration are not described here. The named `DefaultAmplNetworkUpdater` file is only listed among additional files, without source lines available for citation.

Sources: `ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java`

## Diagram: AMPL boundary and code entities

This diagram maps the user-facing concepts in this page to code identifiers that are present in the supplied excerpt. It deliberately does not assert unshown connections to `AmplNetworkWriter`, updater classes, or executor components. [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:8-16](), [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:35-55]()

```mermaid
flowchart TB
    User["Export IIDM network to AMPL"]
    Network["Network"]
    Config["AmplExportConfig"]
    Subsets["StringToIntMapper AmplSubset"]
    Basic["BasicAmplExporter"]
    Columns["AmplColumnsExporter column methods"]
    Writer["AmplNetworkWriter source unavailable"]
    Updater["AmplNetworkUpdater source unavailable"]
    Executor["ampl-executor source unavailable"]

    User --> Network
    Network --> Basic
    Config --> Basic
    Subsets --> Basic
    Basic --> Columns
    Writer -.-> Basic
    Updater -.-> Network
    Executor -.-> Writer
```

`Network`, `AmplExportConfig`, `StringToIntMapper<AmplSubset>`, `BasicAmplExporter`, and `AmplColumnsExporter` are evidenced by the exporter declaration and constructor; the other named entities are shown as requested integration points whose implementation is not present in the supplied source excerpt. [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java:35-55]()

Sources: `ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java`

---

