<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · extra page Triple Store and CgmesModel · fetched 2026-11-22 -->

# Triple Store and CgmesModel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java](ampl-converter/src/main/java/com/powsybl/ampl/converter/version/BasicAmplExporter.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/SwitchConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/SwitchConversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/SynchronousMachineConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/SynchronousMachineConversion.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/LoadUpdateTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/LoadUpdateTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/ReliCapGridTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/ReliCapGridTest.java)
- [cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java](cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java)
- [commons/src/main/java/com/powsybl/commons/io/FileUtil.java](commons/src/main/java/com/powsybl/commons/io/FileUtil.java)
- [commons/src/test/java/com/powsybl/commons/io/FileUtilTest.java](commons/src/test/java/com/powsybl/commons/io/FileUtilTest.java)
- [docs/grid_exchange_formats/cgmes/import.md](docs/grid_exchange_formats/cgmes/import.md)
- [iidm/iidm-serde/src/main/java/com/powsybl/iidm/serde/extensions/AbstractVersionableNetworkExtensionSerDe.java](iidm/iidm-serde/src/main/java/com/powsybl/iidm/serde/extensions/AbstractVersionableNetworkExtensionSerDe.java)

</details>



## Purpose and Scope

This page describes the CGMES import data layer: how CIM/XML profile data is read into a triple store and queried through the `CgmesModel` abstraction before conversion to the PowSyBl grid model. The importer separates reading the RDF data from converting query results into network objects. [docs/grid_exchange_formats/cgmes/import.md:3-7]()

Sources: [docs/grid_exchange_formats/cgmes/import.md:3-7]()

## Architecture Overview

The import documentation describes two stages: read input files into a triple store, then retrieve CGMES data using SPARQL requests for conversion. In code, `CgmesImport` uses `TripleStoreFactory` and `TripleStoreOptions`, while `CgmesModelTripleStore` wraps a `TripleStore` and provides model-level behavior. [docs/grid_exchange_formats/cgmes/import.md:3-7]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:15-19]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:39-40]()[cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:43-55]()

**Diagram: From CGMES profiles to model abstraction**

```mermaid
flowchart LR
    EQ["EQ profile"]
    TP["TP profile"]
    SSH["SSH profile"]
    SV["SV profile"]
    DS["DataSource"]
    IMP["CgmesImport"]
    FACTORY["TripleStoreFactory"]
    TS["TripleStore"]
    MODEL["CgmesModelTripleStore"]
    SPARQL["SPARQL requests"]
    IIDM["PowSyBl grid model"]

    EQ --> DS
    TP --> DS
    SSH --> DS
    SV --> DS
    DS --> IMP
    IMP --> FACTORY
    FACTORY --> TS
    TS --> MODEL
    MODEL --> SPARQL
    SPARQL --> IIDM
```

Sources: [docs/grid_exchange_formats/cgmes/import.md:3-7]()[docs/grid_exchange_formats/cgmes/import.md:19-21]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:39-40]()[cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:43-55]()

**Diagram: Mapping CGMES terminology to code entities**

```mermaid
flowchart LR
    CIMXML["CIM/XML RDF triples"]
    TRIPLES["subject predicate object"]
    FACTORY["TripleStoreFactory"]
    OPTIONS["TripleStoreOptions"]
    CGMES_MODEL["CgmesModelTripleStore"]
    PREFIX["defineQueryPrefix"]
    CATALOG["queryCatalogFor"]
    QUERY["namedQuery"]
    RESULTS["PropertyBags"]

    CIMXML --> TRIPLES
    TRIPLES --> FACTORY
    FACTORY --> OPTIONS
    FACTORY --> CGMES_MODEL
    CGMES_MODEL --> PREFIX
    CGMES_MODEL --> CATALOG
    CATALOG --> QUERY
    QUERY --> RESULTS
```

Sources: [docs/grid_exchange_formats/cgmes/import.md:3-7]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:39-40]()[cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:43-55]()[cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:103-116]()

## Triple Store Creation and Loading

CGMES input is RDF expressed in CIM/XML. The importer accepts profile files supplied as an uncompressed folder, a folder of individually zipped profile files, or one zip containing all profile files. Its documented import flow first reads those files into a triple store. [docs/grid_exchange_formats/cgmes/import.md:7-12]()

`CgmesImport` imports the triple-store API’s `TripleStoreFactory` and `TripleStoreOptions`, placing those APIs at the importer boundary. The available source excerpt does not show the importer’s triple-store creation or file-reading call site, so details of that orchestration are not specified here. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:83-85]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:39-40]()

The model implementation’s `read(InputStream, baseName, contextName, reportNode)` resets its cached node-breaker value and delegates input reading to `tripleStore.read(is, baseName, contextName)`. Its `close()` method closes the underlying store. [cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:57-73]()

| Entity or method | Role |
|---|---|
| `CgmesImport` | CGMES importer registered as an `Importer`. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:83-85]() |
| `TripleStoreFactory` | Triple-store API factory referenced by the importer. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:39-40]() |
| `TripleStoreOptions` | Triple-store API options type referenced by the importer. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:39-40]() |
| `CgmesModelTripleStore.read` | Delegates a stream and its base/context names to the underlying store. [cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:68-73]() |
| `CgmesModelTripleStore.close` | Closes the underlying store. [cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:57-60]() |

The provided source identifies the triple-store API integration but does not identify an RDF4J implementation class or its selection mechanism. Therefore, no implementation-specific RDF4J behavior is asserted here. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:39-40]()

Sources: [docs/grid_exchange_formats/cgmes/import.md:7-12]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:39-40]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:83-85]()[cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:57-73]()

## SPARQL Query Catalogs

The CGMES import documentation specifies that the second stage retrieves CGMES data through SPARQL requests against the triple store. `CgmesModelTripleStore` defines `cim`, `entsoe`, and `eu` query prefixes in its constructor and obtains a query catalog using `queryCatalogFor(cimVersion, queryCatalogName)`. [docs/grid_exchange_formats/cgmes/import.md:3-5]()[cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:45-55]()

The implementation exposes `setQueryCatalog(String)`. Changing the catalog invalidates caches before selecting a catalog for the model’s CIM version and the requested catalog name. [cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:62-66]()

The available excerpt does not include the query catalog resources, the `namedQuery` implementation, or the catalog-selection function. Specific query names, resource filenames, catalog contents, and query execution mechanics beyond the documented SPARQL retrieval are therefore not enumerated. [docs/grid_exchange_formats/cgmes/import.md:3-5]()[cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:45-55]()

Sources: [docs/grid_exchange_formats/cgmes/import.md:3-5]()[cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:45-55]()[cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:62-66]()

## CgmesModel Interface

`CgmesModelTripleStore` extends `AbstractCgmesModel`, making it the triple-store-backed model implementation in the supplied source. The documented import process uses the model layer to retrieve CGMES data by SPARQL before conversion to the PowSyBl grid model. [cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:43-45]()[docs/grid_exchange_formats/cgmes/import.md:3-5]()

The implementation shown provides model checks including `hasEquipmentCore()`, `hasBoundary()`, and `isNodeBreaker()`. These methods use model-profile query results, and `isNodeBreaker()` caches its computed result until new data is read or the query catalog changes. [cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:113-131]()[cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:133-165]()

| Method | Behavior |
|---|---|
| `hasEquipmentCore()` | Checks model-profile results for an Equipment Core profile. [cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:113-131]() |
| `hasBoundary()` | Returns true only when model-profile results include both EquipmentBoundary and TopologyBoundary profiles. [cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:133-158]() |
| `isNodeBreaker()` | Computes and caches whether the model is node-breaker. [cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:160-187]() |
| `setQueryCatalog(String)` | Invalidates caches and selects a catalog for the current CIM version. [cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:62-66]() |
| `read(InputStream, String, String, ReportNode)` | Resets the cached node-breaker result and delegates reading to the triple store. [cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:68-73]() |

Sources: [docs/grid_exchange_formats/cgmes/import.md:3-5]()[cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:43-45]()[cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:62-73]()[cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:113-187]()

## Model Profile and Topology Checks

`hasEquipmentCore()` uses the named model-profile query and recognizes profile paths containing `/EquipmentCore/` or `/CIM/CoreEquipment`. If the query returns no result, it returns false. [cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:105-131]()

`hasBoundary()` scans model-profile results and returns true only when both an EquipmentBoundary profile and a TopologyBoundary profile are present. If no model-profile result is available, it returns false. [cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:133-158]()

`isNodeBreaker()` lazily computes and stores its result. For models whose EQ data is CGMES 3 or later, the shown logic returns true when connectivity nodes exist. Otherwise it computes whether models with relevant equipment profiles also have the required operation profiles, and considers the model node-breaker when all such checks pass. [cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:160-187]()

The CGMES import documentation describes the corresponding topology mapping: node/breaker CGMES models map to PowSyBl node/breaker topology, while bus/branch CGMES models map to PowSyBl bus/breaker topology. [docs/grid_exchange_formats/cgmes/import.md:53-68]()

Sources: [docs/grid_exchange_formats/cgmes/import.md:53-68]()[cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:105-187]()

## Reading and Updating Profile Data

CGMES profiles separate equipment and physical characteristics in EQ from operational data in SSH, TP, and SV. The import documentation describes importing all profiles with `Network.read`, or importing EQ first and later applying supported operational profiles through `network.update`; EQ profiles cannot be supplied to that update path. [docs/grid_exchange_formats/cgmes/import.md:19-35]()

For partial SSH updates, `iidm.import.cgmes.use-previous-values-during-update` can be set to `true` so missing values are filled from values already recorded in the model. If updates are applied to the same variant, the final model contains operational data for the last update; separate variants can be used to retain distinct operational states. [docs/grid_exchange_formats/cgmes/import.md:36-50]()

The model implementation supports changing query catalogs and invalidates caches when doing so. The available sources do not show the conversion update call site that selects a catalog, so this page does not specify how the importer coordinates that switch with `network.update`. [cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:62-66]()[docs/grid_exchange_formats/cgmes/import.md:23-25]()

Sources: [docs/grid_exchange_formats/cgmes/import.md:19-50]()[cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:62-66]()

## Data and Identifier Mapping

In RDF, CGMES data is represented as statements in subject-predicate-object form. The import documentation says the conversion uses the resulting data to construct the PowSyBl grid model. [docs/grid_exchange_formats/cgmes/import.md:3-7]()

The documentation states that PowSyBl equipment generally has a unique `Id` and may have a human-readable `Name`, copied from CGMES attributes when possible. CGMES terminals have identifiers, while PowSyBl terminals do not have associated identifiers; the original CGMES terminal identifiers are stored as aliases on PowSyBl objects. [docs/grid_exchange_formats/cgmes/import.md:70-75]()

At node/breaker detail, a `Node` is specified when equipment is added; at bus/breaker detail, a `Bus` is specified. PowSyBl creates a `Terminal` to represent the equipment connection. The documentation also notes that CGMES connectivity nodes can be associated with multiple terminals, so conversion creates internal connections to represent those relationships in PowSyBl. [docs/grid_exchange_formats/cgmes/import.md:53-68]()

Sources: [docs/grid_exchange_formats/cgmes/import.md:3-7]()[docs/grid_exchange_formats/cgmes/import.md:53-75]()

## Model Lifecycle

`CgmesModelTripleStore` delegates `close()` to its underlying `TripleStore`. Its `read()` method resets the cached node-breaker flag before delegating the stream to `TripleStore.read()`. [cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:57-73]()

Calling `setQueryCatalog()` invalidates caches before replacing the catalog. These lifecycle details matter when a model is reused across reads or catalog changes, because cached model state is deliberately cleared at those boundaries. [cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:62-73]()

Sources: [cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:57-73]()

## Scope Limitations of the Available Sources

The supplied code excerpts do not include the `CgmesModel` interface declaration, the full `AbstractCgmesModel` implementation, `CgmesModelFactory`, the body of importer methods that create and populate the store, or the triple-store implementation module. Consequently, this page documents only the factory/API references visible in `CgmesImport` and the behavior visible in `CgmesModelTripleStore`; it does not claim specific RDF4J classes, catalog resource names, or a complete list of model query methods. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:39-40]()[cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:43-73]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:39-40]()[cgmes/cgmes-model/src/main/java/com/powsybl/cgmes/model/triplestore/CgmesModelTripleStore.java:43-73]()

---

