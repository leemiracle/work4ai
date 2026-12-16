<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · page 4 Data Exchange · fetched 2026-11-22 -->

# Data Exchange

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/LoadUpdateTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/LoadUpdateTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/ReliCapGridTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/ReliCapGridTest.java)
- [docs/grid_exchange_formats/cgmes/import.md](docs/grid_exchange_formats/cgmes/import.md)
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

PowSyBl Core provides converters that translate external power-system data into and out of the IIDM network model. This page summarizes the converter landscape and its shared architecture; the child pages cover individual formats and conversion workflows in detail. `CgmesImport` and `MatpowerImporter` implement the IIDM `Importer` interface, illustrating how format-specific importers connect to the network model.[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:83-84]()[matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:41-42]()

For IIDM’s role as the central network model, see [IIDM Network Model](#3). For network changes after conversion, see [Network Modifications](#5).

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:83-84](); [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:41-42]()

## Converter architecture

A converter hub separates format-specific input and output from the shared IIDM representation. On import, a format importer reads source data and produces a `Network`; on export, a format exporter writes data from a `Network`. The available source excerpts show `CgmesImport` and `MatpowerImporter` registered as `Importer` implementations. The CGMES importer uses `CgmesModelFactory` and `TripleStoreFactory`, while MATPOWER’s importer converts model records into IIDM entities such as substations, voltage levels, buses, loads, shunts, and generators.[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:15-16]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:36-40]()[matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:113-146]()

**Diagram: External data and importer code entities**

```mermaid
flowchart LR
    CGMES["CGMES CIM/XML profiles"] --> CGMES_IMPORT["CgmesImport"]
    CGMES_IMPORT --> CGMES_MODEL["CgmesModelFactory"]
    CGMES_MODEL --> NETWORK["IIDM Network"]
    MATPOWER["MATPOWER input"] --> MATPOWER_IMPORT["MatpowerImporter"]
    MATPOWER_IMPORT --> MATPOWER_MODEL["MatpowerModel"]
    MATPOWER_MODEL --> NETWORK
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:15-16](); [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:36-40](); [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:23-23](); [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:41-42](); [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:113-146]()

The CGMES importer’s documented pipeline illustrates a format-specific path: CIM/XML profiles are read into a triple store, then SPARQL requests retrieve data for conversion to the PowSyBl grid model. CGMES profiles include EQ, SSH, TP, and SV; an imported network can also be updated with operational data using `network.update`.[docs/grid_exchange_formats/cgmes/import.md:3-5]()[docs/grid_exchange_formats/cgmes/import.md:19-25]()

**Diagram: CGMES import concepts mapped to code and API names**

```mermaid
flowchart LR
    FILES["CIM/XML profile files"] --> IMPORTER["CgmesImport"]
    IMPORTER --> STORE["TripleStoreFactory"]
    STORE --> MODEL["CgmesModel"]
    MODEL --> CONVERSION["CGMES to PowSyBl conversion"]
    CONVERSION --> NETWORK["Network"]
    NETWORK --> UPDATE["network.update"]
    PROFILES["EQ / SSH / TP / SV"] --> FILES
```

Sources: [docs/grid_exchange_formats/cgmes/import.md:3-5](); [docs/grid_exchange_formats/cgmes/import.md:19-25](); [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:15-16](); [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:36-40]()

## Supported formats

The converter topics covered by this section are summarized below. Availability and direction are included only where supported by the provided code or documentation excerpts; consult the linked child pages for format-specific coverage.

| Format | Converter topic | Evidence in provided files | Details |
|---|---|---|---|
| CGMES / CIM XML | Import and export | `CgmesImport` implements `Importer`; CGMES documentation describes profile import and network update. | [CGMES Import](#4.1) and [CGMES Export](#4.2) |
| UCTE-DEF | Import and export | UCTE network model includes `UcteNode`. | [UCTE Converter](#4.3) |
| MATPOWER | Import | `MatpowerImporter` implements `Importer`; tests identify format `MATPOWER` and extension `mat`. | [Other Converters](#4.4) |
| PSS/E, IEEE CDF, PowerFactory, AMPL, CIM anonymiser | Other converter topics | These formats are in scope for the other-converters child page. | [Other Converters](#4.4) |

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:83-84](); [docs/grid_exchange_formats/cgmes/import.md:3-5](); [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/UcteNode.java:21-21](); [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:41-42](); [matpower/matpower-converter/src/test/java/com/powsybl/matpower/converter/MatpowerImporterTest.java:48-56]()

## Importer and exporter architecture

`Importer` is the shared IIDM API implemented by the shown CGMES and MATPOWER importers. Both implementations provide format-specific behavior: `CgmesImport` reports its format and supported extension, while `MatpowerImporter` builds IIDM network elements from MATPOWER model data.[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:83-84]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:164-177]()[matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:41-42]()[matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:113-146]()

Export is the reverse conceptual direction: an IIDM network is represented in a target format. The provided files show CGMES export being invoked through `Network.write` in a test, but do not include the general exporter API definition; format-specific export details belong on the child pages.[cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/LoadUpdateTest.java:132-137]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:83-84](); [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:164-177](); [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:41-42](); [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:113-146](); [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/LoadUpdateTest.java:132-137]()

| Child page | Scope |
|---|---|
| [CGMES Import](#4.1) | CGMES/CIM XML input, conversion to IIDM, boundaries, and operational-data updates. |
| [CGMES Export](#4.2) | Exporting IIDM networks to CGMES profiles and managing export metadata. |
| [UCTE Converter](#4.3) | UCTE-DEF conversion, including the UCTE network model and boundary concepts. |
| [Other Converters](#4.4) | MATPOWER, PSS/E, IEEE CDF, PowerFactory, AMPL, and CIM anonymiser topics. |

Sources: [docs/grid_exchange_formats/cgmes/import.md:3-5](); [docs/grid_exchange_formats/cgmes/import.md:19-25](); [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/UcteNode.java:21-21](); [matpower/matpower-converter/src/main/java/com/powsybl/matpower/converter/MatpowerImporter.java:41-42](); [powerfactory/powerfactory-converter/src/main/java/com/powsybl/powerfactory/converter/GeneratorConverter.java:32-40]()

---

