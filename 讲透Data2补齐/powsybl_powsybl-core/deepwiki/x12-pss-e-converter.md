<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · extra page PSS/E Converter · fetched 2026-11-22 -->

# PSS/E Converter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java](matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java)
- [matpower/matpower-converter/src/test/java/com/powsybl/matpower/converter/MatpowerImporterTest.java](matpower/matpower-converter/src/test/java/com/powsybl/matpower/converter/MatpowerImporterTest.java)
- [matpower/matpower-converter/src/test/resources/ieee300.xiidm](matpower/matpower-converter/src/test/resources/ieee300.xiidm)
- [pom.xml](pom.xml)
- [powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java](powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java)
- [powerfactory/powerfactory-converter/src/test/java/com/powsybl/powerfactory/converter/PowerFactoryImporterTest.java](powerfactory/powerfactory-converter/src/test/java/com/powsybl/powerfactory/converter/PowerFactoryImporterTest.java)
- [powerfactory/powerfactory-converter/src/test/resources/CapabilityCurveWithInvalidPoint.dgs](powerfactory/powerfactory-converter/src/test/resources/CapabilityCurveWithInvalidPoint.dgs)
- [powerfactory/powerfactory-converter/src/test/resources/CapabilityCurveWithInvalidPoint.xiidm](powerfactory/powerfactory-converter/src/test/resources/CapabilityCurveWithInvalidPoint.xiidm)
- [time-series/time-series-api/src/main/java/com/powsybl/timeseries/TimeSeries.java](time-series/time-series-api/src/main/java/com/powsybl/timeseries/TimeSeries.java)
- [time-series/time-series-api/src/test/java/com/powsybl/timeseries/TimeSeriesTest.java](time-series/time-series-api/src/test/java/com/powsybl/timeseries/TimeSeriesTest.java)
- [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/UcteNode.java](ucte/ucte-network/src/main/java/com/powsybl/ucte/network/UcteNode.java)

</details>



## Purpose and scope

This page covers the PSS/E converter area in `powsybl-core`. The repository’s root Maven project declares a `psse` module; the supplied source excerpts do not include that module’s model, parser, importer, or exporter implementation. Consequently, implementation details such as RAW/RAWX record classes, version dispatch, and IIDM conversion behavior cannot be verified here and are not inferred. [pom.xml:51-89]()

Sources: [pom.xml:51-89]()

## Module location

The root aggregator lists `psse` alongside other format-oriented modules, including `matpower`, `powerfactory`, and `ucte`. This establishes the module’s place in the Maven project, but the available excerpt does not show the internal Maven submodules or their dependency relationships. [pom.xml:51-89]()

**Diagram: Repository module declaration and PSS/E implementation boundary**

Sources: [pom.xml:51-89]()

```mermaid
flowchart LR
    "powsybl-core" --> "psse"
    "powsybl-core" --> "matpower"
    "powsybl-core" --> "powerfactory"
    "powsybl-core" --> "ucte"
    "psse" -. "implementation files not present in supplied excerpts" .-> "RAW/RAWX model and conversion details"
```

## Intended documentation coverage

The requested scope for this leaf page is the PSS/E RAW/RAWX data model, versioned record parsing, and conversion between PSS/E data and IIDM. The supplied repository evidence confirms only the root-level `psse` module declaration; it does not identify the classes or functions that implement those responsibilities. [pom.xml:51-89]()

| Topic | What can be confirmed from the supplied files |
|---|---|
| Maven module | `psse` is declared in the root project’s module list. [pom.xml:51-89]() |
| RAW/RAWX model classes | Not shown in the supplied excerpts. |
| Version-specific record parsing | Not shown in the supplied excerpts. |
| IIDM import path | Not shown in the supplied excerpts. |
| IIDM export path | Not shown in the supplied excerpts. |

Sources: [pom.xml:51-89]()

**Diagram: Requested PSS/E domain mapped to the confirmed repository entity**

Sources: [pom.xml:51-89]()

```mermaid
flowchart TB
    "PSS/E RAW and RAWX formats" --> "psse module"
    "Versioned record parsing" --> "psse module"
    "IIDM import and export" --> "psse module"
    "psse module" --> "root Maven aggregator"
    "root Maven aggregator" --> "pom.xml modules declaration"
```

## Implementation details not established by the excerpts

The supplied files do not contain PSS/E-specific definitions or call sites. Therefore, they do not support naming RAW/RAWX record classes, describing how file versions select parsers, tracing parsed records into IIDM elements, or documenting export behavior. Those details should be added only after examining the relevant files within the `psse` module; the root module declaration alone cannot establish them. [pom.xml:51-89]()

Sources: [pom.xml:51-89]()

---

