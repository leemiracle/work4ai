<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · extra page Model Dependencies · fetched 2026-11-22 -->

# Model Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesExport.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesExport.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/LoadGroups.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/LoadGroups.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/ConversionUtil.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/ConversionUtil.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CgmesExportContextTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CgmesExportContextTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CgmesTopologyKindTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CgmesTopologyKindTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CommonGridModelExportTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CommonGridModelExportTest.java)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Country.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Country.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/Substations.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/Substations.java)
- [iidm/iidm-impl/src/test/java/com/powsybl/iidm/network/impl/MergeTest.java](iidm/iidm-impl/src/test/java/com/powsybl/iidm/network/impl/MergeTest.java)
- [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractSubnetworksExplorationTest.java](iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractSubnetworksExplorationTest.java)

</details>



## Purpose and Scope

This page describes CGMES model metadata and the dependency and supersedes relationships relevant to IGM and CGM exports. It focuses on what can be established from the export entry point, `CgmesExportContext`, and the CGM export tests. The available code excerpts do not include the implementation of profile metadata serialization or the methods that update dependency relationships, so those details are described only where the tests specify the expected CGM behavior.

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesExport.java:70-90](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:40-83](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CommonGridModelExportTest.java:45-58]()

## CGMES Model Metadata Structure

CGMES model metadata identifies an exported model and carries information used to describe it and its relationship to other models. In the supplied export context, metadata-related state includes `scenarioTime`, `businessProcess`, `modelingAuthoritySet`, `modelDescription`, `modelVersion`, `profiles`, and boundary model IDs. The context also holds `updateDependencies`, whose default is `true`. The `CommonGridModelExportTest` identifies `Model.DependentOn`, `Model.Supersedes`, `Model.profile`, `Model.version`, `Model.description`, `Model.scenarioTime`, and `Model.modelingAuthoritySet` as metadata fields examined in exported XML. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:44-83](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CommonGridModelExportTest.java:63-70]()

| Metadata concept | Export-context or test representation |
|---|---|
| Scenario timestamp | `scenarioTime` |
| Business process | `businessProcess`, default `"1D"` |
| Modeling authority | `modelingAuthoritySet` |
| Model description and version | `modelDescription`, `modelVersion` |
| Profiles selected or associated with export | `profiles` |
| Boundary model references | `boundaryEqId`, `boundaryTpId` |
| Dependency-update control | `updateDependencies`, default `true` |
| Serialized metadata checked by tests | `Model.DependentOn`, `Model.Supersedes`, `Model.profile`, `Model.version`, `Model.description`, `Model.scenarioTime`, `Model.modelingAuthoritySet` |

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:44-83](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CommonGridModelExportTest.java:63-70]()

### Metadata: Natural-Language Concepts and Code Entities

The following mapping distinguishes export-context fields from metadata names read by the tests. The available excerpts do not show the code that maps each context field to its serialized XML property.

**Diagram: Metadata concepts mapped to export entities**

```mermaid
flowchart LR
    ScenarioTime["Scenario time"] --> Context["CgmesExportContext.scenarioTime"]
    BusinessProcess["Business process"] --> Context
    Authority["Modeling authority set"] --> Context
    Description["Model description"] --> Context
    Version["Model version"] --> Context
    Profiles["Profiles"] --> Context
    Dependencies["Model.DependentOn"] --> Tests["CommonGridModelExportTest"]
    Supersedes["Model.Supersedes"] --> Tests
    ScenarioXml["Model.scenarioTime"] --> Tests
    ProfileXml["Model.profile"] --> Tests
    VersionXml["Model.version"] --> Tests
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:44-83](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CommonGridModelExportTest.java:63-70]()

## Dependency Relationship Types

The CGM export test describes the meanings and expected uses of two metadata relationships:

- **`Model.DependentOn`**: identifies models required by the referring model. The test’s CGM example requires the CGM SV file to depend on each IGM’s updated SSH and original TP.
- **`Model.Supersedes`**: identifies a model replaced by an updated model. The test describes an updated SSH for an IGM as superseding that IGM’s original SSH.

These are expectations documented by the test’s summary; the supplied production-code excerpts do not show the methods that construct or serialize these relationships. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CommonGridModelExportTest.java:45-58]()

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CommonGridModelExportTest.java:45-58]()

## IGM Export Dependencies

`CgmesExport.export` chooses the IGM path when the `CGM_EXPORT` parameter is false, and calls `exportIGM`. When the parameter is true, it calls `exportCGM`. The supplied production-code excerpt shows this dispatch but not the implementation of `exportIGM` or its dependency-building logic. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesExport.java:77-90]()

The CGM test verifies that a simple IGM export with no pre-existing models or version properties writes SSH and SV files whose `Model.version` is `"1"`. This establishes the observed version in that test case; it does not establish a general IGM version-increment rule. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CommonGridModelExportTest.java:71-85]()

### IGM Export: Natural-Language Flow and Code Entities

**Diagram: IGM export dispatch and test observation**

```mermaid
flowchart LR
    Network["Network"] --> Export["CgmesExport.export"]
    Parameters["CGM_EXPORT = false"] --> Export
    Export --> Branch["IGM branch"]
    Branch --> ExportIgm["exportIGM"]
    ExportIgm --> Output["IGM profile files"]
    Output --> Test["CommonGridModelExportTest"]
    Test --> Version["SSH and SV Model.version = 1 in test case"]
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesExport.java:77-90](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CommonGridModelExportTest.java:71-85]()

The supplied files do not show an IGM dependency graph or an `updateDependenciesIGM` implementation. Do not infer the complete set of IGM profile dependencies from the CGM test summary alone.

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesExport.java:77-90](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CommonGridModelExportTest.java:45-58]()

## CGM Export Dependencies

The CGM export test describes a merging-agent workflow in which a CGM is assembled from IGMs for the same scenario time. In that description:

1. An updated SSH is provided for each IGM.
2. Each updated IGM SSH has a `Model.Supersedes` reference to the original IGM SSH.
3. The CGM has a single SV file containing the power-flow results.
4. The CGM SV has `Model.DependentOn` references to each IGM’s updated SSH and original TP.
5. The CGM-building process creates no new TP file; it uses the IGM TP files as inputs.

These points describe the behavior expected by the test’s summary. They are not a line-by-line description of the production implementation, which is not included in the supplied excerpt. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CommonGridModelExportTest.java:45-58]()

**Diagram: CGM relationships described by the export test**

```mermaid
flowchart LR
    OriginalSSH1["IGM 1 original SSH"] -->| "superseded by" | UpdatedSSH1["IGM 1 updated SSH"]
    OriginalSSH2["IGM 2 original SSH"] -->| "superseded by" | UpdatedSSH2["IGM 2 updated SSH"]
    UpdatedSSH1 -->| "Model.DependentOn" | CGMSV["CGM SV"]
    UpdatedSSH2 -->| "Model.DependentOn" | CGMSV
    OriginalTP1["IGM 1 original TP"] -->| "Model.DependentOn" | CGMSV
    OriginalTP2["IGM 2 original TP"] -->| "Model.DependentOn" | CGMSV
    NoNewTP["No new CGM TP file"] -.-> CGMSV
```

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CommonGridModelExportTest.java:45-58]()

At the implementation entry point, `CGM_EXPORT=true` causes `CgmesExport.export` to obtain `cgmExportWithTp` from the context and pass it to `exportCGM`. The supplied excerpt does not show how that value affects output or how the dependencies in the test summary are implemented. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesExport.java:77-90](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:92-95]()

### CGM Export: Natural-Language Flow and Code Entities

**Diagram: CGM export dispatch**

```mermaid
flowchart LR
    Network["Network"] --> Export["CgmesExport.export"]
    Parameters["CGM_EXPORT = true"] --> Export
    Export --> Context["CgmesExportContext"]
    Context --> TpSetting["getCgmExportWithTp"]
    TpSetting --> ExportCgm["exportCGM"]
    ExportCgm --> Files["CGM export outputs"]
    Files --> Expected["CommonGridModelExportTest expectations"]
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesExport.java:77-90](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:92-95](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CommonGridModelExportTest.java:45-58]()

## Model Initialization and Context Defaults

`CgmesExportContext` stores configuration and metadata used by the exporter. Its field initializers set the default CIM namespace to `CIM_16`, topology kind to `NODE_BREAKER`, business process to `DEFAULT_BUSINESS_PROCESS` (`"1D"`), naming strategy to `IdentityNamingStrategy`, and `updateDependencies` to `true`. The default modeling authority set is `"powsybl.org"`. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:44-83]()

The network-based constructor delegates to a constructor that creates a naming strategy using `NamingStrategyFactory.IDENTITY` and `DEFAULT_UUID_NAMESPACE`. The default UUID namespace is derived from the default modeling authority set. These facts describe context initialization; the supplied excerpt does not show how model IDs are generated for individual profiles. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:69-70](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:117-131]()

**Diagram: Context construction and metadata defaults**

```mermaid
flowchart TD
    Network["Network"] --> Constructor["CgmesExportContext(Network)"]
    Constructor --> Factory["NamingStrategyFactory.create"]
    Factory --> Identity["IdentityNamingStrategy"]
    Constructor --> Context["CgmesExportContext fields"]
    Context --> Cim["CIM_16"]
    Context --> Topology["NODE_BREAKER"]
    Context --> Process["businessProcess = 1D"]
    Context --> Authority["modelingAuthoritySet default = powsybl.org"]
    Context --> Dependencies["updateDependencies default = true"]
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:44-83](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:117-131]()

## Boundary Model References

`CgmesExportContext` has fields for `boundaryEqId` and `boundaryTpId`, representing boundary EQ and TP identifiers in the export context. `CgmesExport` also constructs a `CgmesImport` instance with the stated intent of importing boundaries to enable proper references. The supplied excerpts do not show boundary-ID resolution or the dependency rules that use these fields. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:51-55](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesExport.java:52-59]()

| Context field | Role evidenced by the supplied code |
|---|---|
| `boundaryEqId` | Stores a boundary EQ identifier |
| `boundaryTpId` | Stores a boundary TP identifier |
| `referenceDataProvider` | Held by the context and supplied through constructor overloads |
| `CgmesImport` | Created by `CgmesExport`; its comment notes boundary import may be needed for export references |

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:51-55](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:92-93](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:117-131](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesExport.java:52-59]()

## Version Management and Update Control

`CgmesExportContext` declares `UPDATE_DEPENDENCIES_DEFAULT_VALUE` as `true` and initializes its `updateDependencies` field from that constant. This establishes the default setting, but the available production excerpt does not show how the flag changes dependency processing. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:69-83]()

The CGM export tests provide two concrete version observations:

- For a simple IGM export with no existing models or version properties, exported SSH and SV have version `"1"`. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CommonGridModelExportTest.java:71-85]()
- For a CGM export with existing models at version `0`, the test expects the updated SSH files and CGM SV file to have version `"1"`. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CommonGridModelExportTest.java:87-105]()

These tests establish the outcomes for those fixtures. The supplied code does not establish a general-purpose version-increment algorithm or show which production method applies it.

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:69-83](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CommonGridModelExportTest.java:71-105]()

## Export Parameters and Metadata Controls

`CgmesExport.export` reads the `CGM_EXPORT` parameter and dispatches to `exportCGM` or `exportIGM`. The `CgmesExportContext` fields show additional configurable metadata and export state, including CIM version, topology kind, scenario time, business process, model description and version, authority set, profiles, boundary IDs, and the dependency-update flag. The supplied excerpts do not include the parameter-loading code that maps each external parameter to these fields. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesExport.java:65-90](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:44-83]()

| Context state | Default or initial value evidenced in code |
|---|---|
| `cim` | `CgmesNamespace.CIM_16` |
| `topologyKind` | `CgmesTopologyKind.NODE_BREAKER` |
| `businessProcess` | `DEFAULT_BUSINESS_PROCESS` (`"1D"`) |
| `namingStrategy` | `IdentityNamingStrategy` |
| `modelingAuthoritySet` | `null` field value; default constant is `"powsybl.org"` |
| `modelDescription` / `modelVersion` | `null` |
| `profiles`, `boundaryEqId`, `boundaryTpId` | `null` |
| `updateDependencies` | `true` |

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:44-83]()

## Test Coverage and Practical Interpretation

`CommonGridModelExportTest` documents and checks model metadata across IGM and CGM export scenarios. Its test cases inspect scenario time, description, version, dependency references, supersedes references, profile values, and modeling-authority metadata using XML patterns. The shown test excerpt demonstrates the IGM default version case and the CGM version case; its class-level summary states the intended CGM dependency and supersedes relationships. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CommonGridModelExportTest.java:45-70](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CommonGridModelExportTest.java:71-105]()

For implementation-level tracing, begin at `CgmesExport.export` for the IGM/CGM branch, then inspect `CgmesExportContext` for the metadata state and defaults. The supplied excerpts do not include the exporter methods’ bodies, so exact profile-generation order, XML-writing details, boundary-ID resolution, and dependency-update algorithms are outside the scope of this page’s evidence. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesExport.java:77-90](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:40-95]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesExport.java:77-90](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:40-95](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CommonGridModelExportTest.java:45-105]()

---

