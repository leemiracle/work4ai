<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · extra page UCTE Export · fetched 2026-11-22 -->

# UCTE Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commons/src/main/resources/com/powsybl/commons/reports.properties](commons/src/main/resources/com/powsybl/commons/reports.properties)
- [commons/src/main/resources/com/powsybl/commons/reports_fr.properties](commons/src/main/resources/com/powsybl/commons/reports_fr.properties)
- [docs/grid_exchange_formats/ucte/export.md](docs/grid_exchange_formats/ucte/export.md)
- [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExportPostProcessor.java](ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExportPostProcessor.java)
- [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java](ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java)
- [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporterContext.java](ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporterContext.java)
- [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/util/UcteExporterReports.java](ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/util/UcteExporterReports.java)
- [ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/CommentsTestPostProcessor.java](ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/CommentsTestPostProcessor.java)
- [ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/ModificationsTestPostProcessor.java](ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/ModificationsTestPostProcessor.java)
- [ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/UcteExporterReportTest.java](ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/UcteExporterReportTest.java)
- [ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/UcteExporterTest.java](ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/UcteExporterTest.java)
- [ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/UcteExporterTestNetworks.java](ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/UcteExporterTestNetworks.java)
- [ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/UcteExporterTestUtils.java](ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/UcteExporterTestUtils.java)
- [ucte/ucte-converter/src/test/resources/i18n/reports.properties](ucte/ucte-converter/src/test/resources/i18n/reports.properties)
- [ucte/ucte-converter/src/test/resources/postProcessorsTestGrid.uct](ucte/ucte-converter/src/test/resources/postProcessorsTestGrid.uct)
- [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/UcteNetworkImpl.java](ucte/ucte-network/src/main/java/com/powsybl/ucte/network/UcteNetworkImpl.java)
- [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/io/UcteWriter.java](ucte/ucte-network/src/main/java/com/powsybl/ucte/network/io/UcteWriter.java)

</details>



## Purpose and Scope

This page describes `UcteExporter`, which converts an IIDM `Network` into a UCTE-DEF file. It covers export parameters, service-loaded naming strategies and post-processors, and the documented conversion rules and limitations. The exporter writes the result as a `.uct` file through a `DataSource`. [docs/grid_exchange_formats/ucte/export.md:1-5](); [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:76-87]()

---

## Export Architecture

Export has three stages: read parameters and discover extension implementations; convert the IIDM network into a `UcteNetwork`; then apply post-processors and write the result. The exporter creates fresh naming-strategy and post-processor instances for each export, avoiding shared per-export state. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:87-135]()

### Main Export Flow

```mermaid
flowchart TD
    network["IIDM Network"] --> export["UcteExporter.export"]
    params["Properties and PlatformConfig"] --> read["Parameter.readString / readBoolean / readStringList"]
    read --> naming["ServiceLoader.load(NamingStrategy)"]
    read --> processors["ServiceLoader.load(UcteExportPostProcessor)"]
    naming --> context["UcteExporterContext"]
    processors --> context
    export --> create["createUcteNetwork"]
    context --> create
    create --> uctenetwork["UcteNetwork"]
    uctenetwork --> process["UcteExportPostProcessor.process"]
    processors --> process
    process --> comparator["getNodeComparator; chain comparators"]
    comparator --> writer["UcteWriter.write"]
    uctenetwork --> writer
    writer --> datasource["DataSource output stream: .uct"]
```

Sources: [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:87-135]()

---

## Core Classes

### `UcteExporter`

`UcteExporter` implements `Exporter`, is registered as a service with `@AutoService(Exporter.class)`, identifies its format as `"UCTE"`, and reports the comment `"IIDM to UCTE converter"`. Its export method rejects a null network, reads configured parameters, builds an `UcteExporterContext`, creates a `UcteNetwork`, runs post-processors, and writes with `UcteWriter`. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:44-45](); [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:76-87](); [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:112-135]()

| Entity | Role |
|---|---|
| `UcteExporter` | Export entry point, parameter handling, conversion orchestration and serialization call. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:44-45](); [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:87-135]() |
| `UcteExporterContext` | Carries the naming strategy, regulation option and report node into conversion and post-processing. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:112-120]() |
| `NamingStrategy` | Provides the selected identifier-mapping strategy; discovered through `ServiceLoader`. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:92-101]() |
| `UcteExportPostProcessor` | Extension point for modifications to the converted UCTE network and optional node ordering. [docs/grid_exchange_formats/ucte/export.md:49-68]() |
| `UcteWriter` | Serializes the converted network using the comparator assembled by the exporter. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:130-135]() |

Sources: [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:44-45](); [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:76-135](); [docs/grid_exchange_formats/ucte/export.md:49-68]()

### Naming Strategy System

The property `ucte.export.naming-strategy` selects a strategy by name. The exporter discovers available `NamingStrategy` implementations for each export, selects one with `findNamingStrategy`, and calls `initializeNetwork(network)` before conversion. The documented default strategy is named `Default`; it expects identifiers to already comply with UCTE-DEF requirements and does not modify them. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:49-56](); [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:92-101](); [docs/grid_exchange_formats/ucte/export.md:33-39]()

```mermaid
flowchart LR
    parameter["ucte.export.naming-strategy"] --> select["findNamingStrategy"]
    service["ServiceLoader.load(NamingStrategy.class)"] --> select
    select --> initialize["NamingStrategy.initializeNetwork(network)"]
    initialize --> conversion["createUcteNetwork"]
    conversion --> codes["UCTE node and element identifiers"]
```

The available implementation set is loaded anew during each `export` call, rather than cached and reused. This prevents concurrent exports from sharing a naming strategy’s internal identifier-mapping state. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:92-101]()

Sources: [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:49-56](); [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:92-101](); [docs/grid_exchange_formats/ucte/export.md:33-39]()

---

## Bus and Node Conversion

Every bus in the network’s bus/breaker view is converted to a UCTE node. The node code is computed by the selected naming strategy. The bus’s `geographicalName` is used as the geographical name, and fictitiousness determines the UCTE node status: a non-fictitious bus is a real node and a fictitious bus is an equivalent node. [docs/grid_exchange_formats/ucte/export.md:74-89]()

The documented constraints are stricter than aggregation: export fails if a bus has more than one connected load or more than one connected generator. A connected generator’s voltage regulation and whether the bus is the network slack bus contribute to node type; its `targetV` supplies the voltage reference when defined. [docs/grid_exchange_formats/ucte/export.md:18-21](); [docs/grid_exchange_formats/ucte/export.md:74-89]()

### IIDM-to-UCTE Node Mapping

| UCTE node attribute | IIDM source or rule |
|---|---|
| Node code | Bus, converted through the naming strategy. [docs/grid_exchange_formats/ucte/export.md:80-89]() |
| Geographical name | Bus `geographicalName`, used as-is. [docs/grid_exchange_formats/ucte/export.md:83-89]() |
| Node status | Bus fictitiousness: real if not fictitious, equivalent otherwise. [docs/grid_exchange_formats/ucte/export.md:83-89]() |
| Node type | Connected generator’s voltage regulation and whether the bus is the network slack bus. [docs/grid_exchange_formats/ucte/export.md:83-89]() |
| Voltage reference | Connected generator `targetV`, when defined. [docs/grid_exchange_formats/ucte/export.md:83-89]() |
| Load and generation attributes | Subject to the one-load and one-generator-per-bus limitation. [docs/grid_exchange_formats/ucte/export.md:18-21]() |

Sources: [docs/grid_exchange_formats/ucte/export.md:18-21](); [docs/grid_exchange_formats/ucte/export.md:74-89]()

---

## Y-Node Detection and Handling

The provided exporter excerpts establish that conversion is delegated to `createUcteNetwork`, but do not show its Y-node detection implementation. The available documentation excerpt also does not specify the Y-node identification pattern or conversion steps. Consequently, this page does not assert a bus-ID prefix, dangling-line suppression rule, or transformer rewiring behavior. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:112-115]()

Sources: [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:112-115]()

---

## Tie Line Splitting

The export documentation excerpt identifies tie lines as part of UCTE-DEF conversion generally, but does not provide the implementation details for splitting an IIDM `TieLine` into UCTE records. The exporter’s top-level conversion delegates to `createUcteNetwork`; the supplied source excerpt does not expose the tie-line conversion logic. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:112-115]()

Sources: [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:112-115]()

---

## Tap Changer Conversion

The parameter `ucte.export.combine-phase-angle-regulation` controls whether, for a two-winding transformer with both a ratio and phase tap changer, the ratio tap changer’s current step is folded into the exported angle regulation `δu`. This option applies only to `ASYM` angle regulations and defaults to `false`. The exporter reads the parameter and passes its value into `UcteExporterContext`. [docs/grid_exchange_formats/ucte/export.md:41-47](); [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:58-60](); [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:102-114]()

The available source excerpts do not show the tap-position arithmetic or the specific UCTE regulation record fields written for each tap changer. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:102-114]()

Sources: [docs/grid_exchange_formats/ucte/export.md:41-47](); [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:58-60](); [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:102-114]()

---

## Status Mapping

The provided excerpts do not include the exporter’s status-mapping implementation, so specific mappings from IIDM connection state or fictitiousness to UCTE element status are not stated here. The export documentation does specify the node-status mapping: a non-fictitious bus becomes a real node, while a fictitious bus becomes an equivalent node. [docs/grid_exchange_formats/ucte/export.md:83-89]()

Sources: [docs/grid_exchange_formats/ucte/export.md:83-89]()

---

## Switch to Coupler Conversion

The exporter’s conversion stage is `createUcteNetwork`, but the supplied source excerpt does not show how IIDM switches are represented in the UCTE model or which switch attributes are exported. The report API does define a warning entry for a switch with a missing current limit, but the excerpts do not show the conversion call site that emits it. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:112-115](); [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/util/UcteExporterReports.java:73-79]()

Sources: [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:112-115](); [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/util/UcteExporterReports.java:73-79]()

---

## Export Parameters

`UcteExporter` declares three parameters. Each has a default value and is read through the parameter API during export. The options may also be configured through the import/export parameter default-value configuration module. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:49-64](); [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:92-110](); [docs/grid_exchange_formats/ucte/export.md:27-31]()

| Parameter | Type | Default | Effect |
|---|---|---|---|
| `ucte.export.naming-strategy` | String | `Default` | Selects the naming strategy used for UCTE identifiers. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:49-56](); [docs/grid_exchange_formats/ucte/export.md:33-39]() |
| `ucte.export.combine-phase-angle-regulation` | Boolean | `false` | For applicable `ASYM` angle regulation, folds the ratio tap changer’s current step into exported `δu`. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:51-60](); [docs/grid_exchange_formats/ucte/export.md:41-47]() |
| `ucte.export.post-processors` | String list | Empty list | Names the post-processors to apply, in order, after network conversion and before writing. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:53-64](); [docs/grid_exchange_formats/ucte/export.md:49-70]() |

Sources: [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:49-64](); [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:92-110](); [docs/grid_exchange_formats/ucte/export.md:27-70]()

---

## Post-Processors

Post-processors implement `UcteExportPostProcessor`. The exporter discovers implementations using `ServiceLoader`, selects the requested names, and applies `process(network, ucteNetwork, context)` in the configured order. Each post-processor receives a report-node context. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:104-121]()

Post-processors can modify the converted UCTE network, add comments to the first comment block or blocks preceding `##N`, `##L`, `##T`, and `##R`, and optionally define node order within a country block. The exporter requests comparators only after all processors have modified the UCTE network. It chains available comparators in configured order and uses natural ordering as the final tie-break. [docs/grid_exchange_formats/ucte/export.md:56-70](); [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:116-128]()

```mermaid
flowchart TD
    names["ucte.export.post-processors"] --> discover["ServiceLoader.load(UcteExportPostProcessor.class)"]
    discover --> select["findPostProcessors"]
    select --> ordered["Configured processor order"]
    ordered --> process["process(network, ucteNetwork, context)"]
    process --> allDone["All UcteNetwork modifications complete"]
    allDone --> comparator["getNodeComparator for each processor"]
    comparator --> chain["Comparator.thenComparing"]
    chain --> fallback["Comparator.naturalOrder fallback"]
    fallback --> writer["UcteWriter"]
```

Sources: [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:104-128](); [docs/grid_exchange_formats/ucte/export.md:49-70]()

The test post-processors illustrate the extension contract. `CommentsTestPostProcessor` adds comments and supplies an optional comparator; `ModificationsTestPostProcessor` modifies node and line data and returns reverse natural node order. These are test implementations, not built-in production behavior. [ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/CommentsTestPostProcessor.java:31-65](); [ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/ModificationsTestPostProcessor.java:28-63]()

Sources: [ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/CommentsTestPostProcessor.java:31-65](); [ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/ModificationsTestPostProcessor.java:28-63]()

---

## Validation and Limitations

The export documentation lists equipment without UCTE-DEF equivalents. Export fails with `UcteException` if a network contains shunt compensators, static VAR compensators, batteries, LCC or VSC converter stations, HVDC lines, or three-winding transformers. It also fails when a bus has more than one load or more than one generator. [docs/grid_exchange_formats/ucte/export.md:7-21]()

Export is intended to follow UCTE import: exporting a network imported from another format can produce incorrect content or fail. A further limitation is that UCTE-DEF assumes transformer neutral tap position is centered at zero; a model that does not meet this assumption can yield an incorrect file without an export failure or warning. [docs/grid_exchange_formats/ucte/export.md:13-25]()

Sources: [docs/grid_exchange_formats/ucte/export.md:7-25]()

---

## UCTE File Format

The exporter opens a `DataSource` output stream with extension `"uct"`, wraps it in a UTF-8 writer, and passes the `UcteNetwork` and assembled node comparator to `UcteWriter.write`. An `IOException` is rethrown as `UncheckedIOException`. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:130-135]()

```mermaid
flowchart LR
    network["UcteNetwork"] --> writer["UcteWriter.write"]
    comparator["Chained Comparator<UcteNode>"] --> writer
    writer --> stream["DataSource.newOutputStream(null, uct, false)"]
    stream --> utf8["UTF-8 BufferedWriter"]
    utf8 --> file["UCTE-DEF .uct output"]
```

Sources: [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:130-135]()

---

## Reporting

The exporter creates report nodes for network creation and each post-processor. `UcteExporterReports` also defines report entries for conversion stages—buses and switches, boundary lines, lines, tie lines, and transformers—and warnings for a missing switch current limit or transformer nominal power. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:112-120](); [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/util/UcteExporterReports.java:23-88]()

The report test verifies the expected tree shape: a network-creation node with five conversion-step children, followed by the file-written node. It also checks the missing nominal-power and missing switch-current-limit warning cases. [ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/UcteExporterReportTest.java:61-82](); [ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/UcteExporterReportTest.java:85-107](); [ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/UcteExporterReportTest.java:110-152]()

Sources: [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteExporter.java:112-120](); [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/util/UcteExporterReports.java:23-88](); [ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/UcteExporterReportTest.java:61-152]()

---

## Example: Round-Trip Export

Exporter tests exercise import-export round trips: a resource UCTE file is imported with `UcteImporter`, exported through `UcteExporter` to a memory data source, and compared with a reference file. Tests also cover merging separately imported networks before export. [ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/UcteExporterTest.java:53-76](); [ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/UcteExporterTest.java:100-121]()

```mermaid
flowchart LR
    source["UCTE .uct resource"] --> importer["UcteImporter.importData"]
    importer --> network["IIDM Network"]
    network --> merge["Optional Network.merge"]
    merge --> exporter["UcteExporter.export"]
    exporter --> memory["MemDataSource"]
    memory --> compare["Reference text comparison"]
```

The tests verify output against reference resources and demonstrate that independently imported French and Belgian networks can be merged and exported as a combined network. [ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/UcteExporterTest.java:100-121]()

Sources: [ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/UcteExporterTest.java:53-76](); [ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/UcteExporterTest.java:100-121]()

---

