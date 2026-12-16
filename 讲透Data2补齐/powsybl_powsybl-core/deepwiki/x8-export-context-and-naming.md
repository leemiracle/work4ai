<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · extra page Export Context and Naming · fetched 2026-11-22 -->

# Export Context and Naming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCConversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportUtil.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportUtil.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/LoadGroups.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/LoadGroups.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/AcDcConversionTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/AcDcConversionTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/ConversionUtil.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/ConversionUtil.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CgmesExportContextTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CgmesExportContextTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CgmesTopologyKindTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CgmesTopologyKindTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CommonGridModelExportTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CommonGridModelExportTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/TopologyExportTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/TopologyExportTest.java)
- [docs/grid_exchange_formats/cgmes/export.md](docs/grid_exchange_formats/cgmes/export.md)
- [iidm/iidm-test/src/main/java/com/powsybl/iidm/network/test/DcDetailedNetworkFactory.java](iidm/iidm-test/src/main/java/com/powsybl/iidm/network/test/DcDetailedNetworkFactory.java)

</details>



## Purpose and Scope

This page explains how `CgmesExportContext` supplies shared state to CGMES profile exporters, how naming strategies produce CGMES identifiers, and how identifiers are associated with IIDM objects during export. The available implementation details here cover context defaults and constructors, model-ID generation, and identifier use in EQ and TP export. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:40-93](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportUtil.java:127-140](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:59-85](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:44-69]()

## Overview

`CgmesExportContext` is the shared object passed to export operations. It holds the network and export configuration alongside a `NamingStrategy`, reference-data provider, and maps used to retain export-time information. Its defaults include CIM 16, node-breaker topology kind, the default business process `"1D"`, and an identity naming strategy. The context’s network-based constructors create a naming strategy through `NamingStrategyFactory`, using the identity strategy and a UUID namespace. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:40-93](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:117-131]()

The exporters use the context for different parts of the output. `EquipmentExport.write` initializes EQUIPMENT metadata, writes the RDF root and optional model description, then invokes writers for equipment classes. `TopologyExport.write` initializes TOPOLOGY metadata and writes topological nodes and terminals. Both expose overloads that accept a caller-provided context; their simpler overloads construct one themselves. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:59-85](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:44-69]()

**Diagram: Export context in the profile-writing path**

```mermaid
graph LR
    Network["Network"]
    EquipmentWrite["EquipmentExport.write"]
    TopologyWrite["TopologyExport.write"]
    Context["CgmesExportContext"]
    Strategy["NamingStrategy"]
    EqMetadata["CgmesSubset.EQUIPMENT"]
    TpMetadata["CgmesSubset.TOPOLOGY"]
    EqWriter["writeConnectivityNodes and writeTerminals"]
    TpWriter["writeTopologicalNodes and writeTerminals"]
    Xml["XMLStreamWriter"]

    Network --> EquipmentWrite
    Network --> TopologyWrite
    Context --> EquipmentWrite
    Context --> TopologyWrite
    Context --> Strategy
    EquipmentWrite --> EqMetadata
    TopologyWrite --> TpMetadata
    EquipmentWrite --> EqWriter
    TopologyWrite --> TpWriter
    EqWriter --> Xml
    TpWriter --> Xml
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:59-85](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:44-69](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:40-93]()

## CgmesExportContext Class

### Core Responsibilities

The context’s fields fall into a few practical groups:

| Concern | Examples in the context |
|---|---|
| Export settings | `cim`, `topologyKind`, `scenarioTime`, `businessProcess`, and profile-related fields |
| Naming | `namingStrategy` |
| Reference data and model identity | `referenceDataProvider`, `modelingAuthoritySet`, `boundaryEqId`, `boundaryTpId` |
| Per-export maps | Base-voltage mapping, regions, substation-to-subregion mapping, fictitious containers, and topological nodes |
| Network association | `network`, retained for naming strategy use involving operational-limit types and load groups |

The context declares these fields and their defaults directly. Its maps and network reference are state held by the context; this page does not infer their population rules beyond behavior shown in the cited exporter code. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:40-94]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:40-94]()

### Constructor Patterns

Network-based constructors accept the network, and optionally a `ReferenceDataProvider` or UUID namespace. The constructors shown delegate to a constructor that creates the identity naming strategy through `NamingStrategyFactory`. A deprecated no-argument constructor remains in the class, but its documentation says that contexts without a network are no longer supported and that constructors will require at least the network being exported. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:104-131]()

| Constructor form | Role evidenced by the implementation |
|---|---|
| `CgmesExportContext(Network)` | Creates a context for a network using the default UUID namespace and identity naming strategy. |
| `CgmesExportContext(Network, ReferenceDataProvider)` | Adds a reference-data provider while using the default UUID namespace and identity naming strategy. |
| `CgmesExportContext(Network, UUID)` | Uses the supplied UUID namespace with the identity naming strategy. |
| `CgmesExportContext(Network, ReferenceDataProvider, UUID)` | Combines a reference-data provider and supplied UUID namespace. |
| `CgmesExportContext()` | Deprecated; documented as no longer supported for contexts without a network. |

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:104-131]()

### Key Configuration Properties

The shown context fields establish these defaults and configuration values. Other settings declared in the class include export flags and mismatch thresholds; the table is limited to values visible in the supplied source excerpt. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:42-85]()

| Property | Initial value | Notes |
|---|---|---|
| `cim` | `CgmesNamespace.CIM_16` | Initial CIM namespace selection. |
| `topologyKind` | `CgmesTopologyKind.NODE_BREAKER` | Initial topology kind. |
| `scenarioTime` | `ZonedDateTime.now()` | Initial value before any other context setup. |
| `businessProcess` | `DEFAULT_BUSINESS_PROCESS` (`"1D"`) | Default business-process identifier. |
| `namingStrategy` | `new IdentityNamingStrategy()` | Field initializer; network constructors also use `NamingStrategyFactory`. |
| `modelingAuthoritySet` | `null` | No field-initialized value. |
| `exportBoundaryPowerFlows` | `true` | Default export flag. |
| `exportFlowsForSwitches` | `true` | Default export flag. |
| `exportEquipment` | `false` | Initial context state. |
| `encodeIds` | `true` | Default identifier-encoding flag. |
| `maxPMismatchConverged`, `maxQMismatchConverged` | `0.1` | Default mismatch thresholds. |

The context test verifies that construction from a network uses CIM 16, takes the network case date as the scenario time, and has `"1D"` as the business process for its tested network. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CgmesExportContextTest.java:37-48]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:42-85](), [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/CgmesExportContextTest.java:37-48]()

## NamingStrategy System

### Purpose and Interface

`CgmesExportContext` holds a `NamingStrategy`, and its network-based constructors obtain one from `NamingStrategyFactory`. Export code calls `getCgmesId` to obtain identifiers for objects and composite references. For example, `CgmesExportUtil.initializeModelId` passes a sequence of `CgmesObjectReference` values to the strategy, while `TopologyExport` uses it to name fictitious-injection terminals and topological nodes. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:12-15](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:117-131](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportUtil.java:127-140](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:94-120]()

**Diagram: Naming API as used by export code**

```mermaid
graph LR
    NetworkObject["Network or IIDM object"]
    CompositeReference["CgmesObjectReference"]
    ExportContext["CgmesExportContext"]
    Strategy["NamingStrategy"]
    GetId["getCgmesId"]
    CgmesId["CGMES identifier"]
    ModelId["initializeModelId"]
    TerminalId["TopologyExport terminal identifier"]

    NetworkObject --> CompositeReference
    CompositeReference --> GetId
    ExportContext --> Strategy
    Strategy --> GetId
    GetId --> CgmesId
    CgmesId --> ModelId
    CgmesId --> TerminalId
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:12-15](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:117-131](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportUtil.java:127-140](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:94-120]()

### Identity and UUID Namespace

The context’s field initializer sets `namingStrategy` to `IdentityNamingStrategy`. Its network-based constructors call `NamingStrategyFactory.create` with the identity strategy constant and a UUID namespace. The default namespace is generated from the default modeling-authority-set value, `"powsybl.org"`. Separately, `CgmesExportUtil.initializeModelId` prefixes the strategy result with `"urn:uuid:"`; the cited code establishes that model-ID construction, not a general rule for every generated identifier. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:12-15](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:49-50](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:69-71](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:117-131](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportUtil.java:127-140]()

The supplied source excerpts do not include the `NamingStrategy` implementations or their full contract. Accordingly, the identity strategy’s detailed fallback behavior and any UUID-generation algorithm are not specified here.

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:12-15](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:49-50](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:69-71](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:117-131](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportUtil.java:127-140]()

### ID Generation Patterns

The available implementation shows two naming patterns:

| Output object | Reference components or input | Use |
|---|---|---|
| Full-model identifier | `refTyped(network)`, subset, formatted scenario time, version, business process, and `Part.FULL_MODEL` | Builds the model ID, then prefixes the strategy result with `"urn:uuid:"`. |
| Node-breaker fictitious terminal | `refTyped(vl)`, `FICTITIOUS`, `TERMINAL`, and `ref(node)` | Names a terminal for a node with non-zero fictitious P or Q. |
| Bus-branch fictitious terminal | `refTyped(bus)`, `FICTITIOUS`, and `TERMINAL` | Names a terminal for a bus with non-zero fictitious P or Q. |
| Topological node | `bus` | Obtains the identifier used for the bus’s topological node. |

These calls demonstrate that references can combine an IIDM object with typed parts and additional values; the exact serialization or hashing of those reference parts is determined by the selected naming strategy. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportUtil.java:127-140](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:94-120]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportUtil.java:127-140](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:94-120]()

## IIDM-to-CGMES ID Mapping

Export uses the context’s naming strategy to obtain CGMES identifiers from IIDM objects and structured references. In EQ export, the context is passed through the ordered writer calls for connectivity nodes, terminals, switches, regions, substations, voltage levels, and equipment. In TP export, the same context is used to identify topological nodes and terminals. These are export-time identifier lookups; the supplied source excerpts do not show the implementation of a general `addIidmMappings()` traversal or establish that all identifiers are persisted as IIDM aliases. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:63-117](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:48-82]()

**Diagram: IIDM objects connected to CGMES identifier lookups**

```mermaid
graph LR
    IidmNetwork["Network"]
    IidmVoltageLevel["VoltageLevel"]
    IidmBus["Bus"]
    NamingContext["CgmesExportContext"]
    Strategy["context.getNamingStrategy"]
    EqCall["EquipmentExport.writeConnectivityNodes"]
    TpCall["TopologyExport.writeFictitiousInjectionTerminals"]
    TopologicalNode["TopologicalNode identifier"]
    Terminal["Terminal identifier"]
    Xml["XMLStreamWriter"]

    IidmNetwork --> EqCall
    IidmNetwork --> IidmVoltageLevel
    IidmVoltageLevel --> IidmBus
    NamingContext --> Strategy
    IidmVoltageLevel --> TpCall
    IidmBus --> TpCall
    Strategy --> TopologicalNode
    Strategy --> Terminal
    EqCall --> Xml
    TpCall --> Xml
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:79-85](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:59-117](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:48-82](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:94-120]()

### Terminal and Topological-Node References

`TopologyExport` chooses a fictitious-terminal naming reference based on topology representation:

- For a node-breaker voltage level, it iterates the node-breaker view’s nodes and creates a terminal only when that node’s fictitious active or reactive injection is non-zero. The reference includes the voltage level, `FICTITIOUS`, `TERMINAL`, and node number. The terminal is written against the bus’s topological-node identifier. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:94-108]()
- For bus-branch topology, it iterates buses and applies the same non-zero-injection condition. The terminal reference includes the bus, `FICTITIOUS`, and `TERMINAL`; the bus identifier is also used as the topological-node identifier. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:110-120]()

The TP exporter also writes connectable, boundary, switch, and DC terminals, and has a separate path to write busbar-section terminals from a bus-branch CGMES model when the export is updated. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:71-82]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:71-82](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:94-120]()

### Full-Model Identifier

`CgmesExportUtil.initializeModelId` constructs a composite reference from the network, model subset, scenario time formatted by `DATE_TIME_FORMATTER`, model version, business process, and `Part.FULL_MODEL`. It passes that reference to `context.getNamingStrategy().getCgmesId`, prefixes the result with `"urn:uuid:"`, and sets it on the metadata model. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportUtil.java:127-140]()

This makes the model ID sensitive to the listed reference components as inputs to the naming strategy. The source comment specifically describes them as the parts needed to make a unique model ID; the generation algorithm itself is outside the supplied excerpt. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportUtil.java:127-140]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportUtil.java:127-140]()

## Context Usage in Exporters

### Exporter Call Flow

Both `EquipmentExport` and `TopologyExport` provide overloads that accept a `CgmesExportContext`. Their context-taking overloads initialize metadata for their respective subsets, then delegate to a writer overload that receives the metadata model. The final overload writes the RDF root and, for CIM version 16 or later, a model description before writing profile content. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:59-76](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:44-63]()

**Diagram: Context and metadata through EQ and TP writers**

```mermaid
sequenceDiagram
    participant Caller
    participant Context as "CgmesExportContext"
    participant Exporter as "EquipmentExport or TopologyExport"
    participant Initializer as "CgmesExport.initializeModelForExport"
    participant Util as "CgmesExportUtil"
    participant Writer as "XMLStreamWriter"

    Caller->>Exporter: "write(Network, XMLStreamWriter, context)"
    Exporter->>Initializer: "initializeModelForExport with subset"
    Initializer-->>Exporter: "CgmesMetadataModel"
    Exporter->>Util: "writeRdfRoot"
    alt "CIM version >= 16"
        Exporter->>Util: "writeModelDescription"
    end
    Exporter->>Writer: "write profile elements"
    Exporter->>Writer: "writeEndDocument"
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:63-76](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:69-123](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:48-69]()

### Export Work Performed with the Context

The EQ writer uses its context while writing connectivity nodes, terminals, switches, regions, substations, voltage levels, busbar sections, loads, generators, lines, transformers, boundary lines, and DC equipment. It also creates local per-write collections for node-key mappings, regulating controls, limit types, and load groups. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:63-117]()

The TP writer uses its context to write topological nodes and several kinds of terminals. Its terminal-writing path includes connectable, boundary, switch, and DC terminals, with additional handling for fictitious injections and, for updated exports, busbar-section terminals obtained from a bus-branch CGMES model. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:54-82]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:63-117](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:54-82]()

### Identifier Encoding and mRID Validation

`CgmesExportContext` declares identifier encoding enabled by default. `CgmesExportUtil` provides `isValidCimMasterRID`, which accepts strings matching one of four patterns: a UUID-like mRID, a `urn:uuid:` UUID, or either of two ENTSO-E boundary exception forms. It also provides `getUniqueRandomId`, which returns a random UUID string. These utilities are distinct from the deterministic or identity-based behavior selected through `NamingStrategy`; the supplied excerpts do not show the full identifier-encoding call path. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:61-62](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportUtil.java:65-68](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportUtil.java:104-113]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportContext.java:61-62](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportUtil.java:65-68](), [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportUtil.java:104-113]()

---

