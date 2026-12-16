<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · extra page Profile Exporters · fetched 2026-11-22 -->

# Profile Exporters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ampl-converter/src/main/java/com/powsybl/ampl/converter/DefaultAmplNetworkUpdater.java](ampl-converter/src/main/java/com/powsybl/ampl/converter/DefaultAmplNetworkUpdater.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/DCConversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/HvdcConverterConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/dc/HvdcConverterConversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportUtil.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportUtil.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/elements/EquivalentBranchEq.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/elements/EquivalentBranchEq.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/elements/SeriesCompensatorEq.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/elements/SeriesCompensatorEq.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/AcDcConversionTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/AcDcConversionTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/HvdcUpdateTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/HvdcUpdateTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/SwitchUpdateTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/SwitchUpdateTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/modified/CgmesConformity1ModifiedConversionTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/modified/CgmesConformity1ModifiedConversionTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/SteadyStateHypothesisExportTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/SteadyStateHypothesisExportTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/TopologyExportTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/TopologyExportTest.java)
- [cgmes/cgmes-conversion/src/test/resources/update/switch/switch_EQ.xml](cgmes/cgmes-conversion/src/test/resources/update/switch/switch_EQ.xml)
- [cgmes/cgmes-conversion/src/test/resources/update/switch/switch_SSH.xml](cgmes/cgmes-conversion/src/test/resources/update/switch/switch_SSH.xml)
- [cgmes/cgmes-conversion/src/test/resources/update/switch/switch_SSH_1.xml](cgmes/cgmes-conversion/src/test/resources/update/switch/switch_SSH_1.xml)
- [docs/grid_exchange_formats/cgmes/export.md](docs/grid_exchange_formats/cgmes/export.md)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Battery.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Battery.java)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Generator.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Generator.java)
- [iidm/iidm-test/src/main/java/com/powsybl/iidm/network/test/DcDetailedNetworkFactory.java](iidm/iidm-test/src/main/java/com/powsybl/iidm/network/test/DcDetailedNetworkFactory.java)

</details>



## Purpose and Scope

This page describes the four CGMES profile exporters—`EquipmentExport`, `TopologyExport`, `SteadyStateHypothesisExport`, and `StateVariablesExport`—and the content they write. Together, they export IIDM network information as CGMES profile files: EQ, TP, SSH, and SV. The profile list and output-file naming convention are documented in the CGMES export guide. [docs/grid_exchange_formats/cgmes/export.md:15-28]()

Sources: [docs/grid_exchange_formats/cgmes/export.md:15-28]()

## The Four Profile Exporters

The EQ, TP, and SSH implementations shown here expose static `write` methods that take a `Network`, an `XMLStreamWriter`, and, in overloads, a `CgmesExportContext` and `CgmesMetadataModel`. The profile exporters write RDF/XML; their entry points initialize profile metadata where shown and delegate profile-specific content writing to helper methods. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:59-73]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:44-61]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:58-73]()

### Overview

The diagram links the profiles to their exporter classes. For SV, the provided material establishes the profile name and its dependency on TP and SSH, but does not include the `StateVariablesExport` implementation details. [docs/grid_exchange_formats/cgmes/export.md:18-26]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:53-69]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:37-54]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:44-64]()

```mermaid
graph LR
    Network["IIDM Network"] --> EQ["EquipmentExport.write()"]
    Network --> TP["TopologyExport.write()"]
    Network --> SSH["SteadyStateHypothesisExport.write()"]
    Network --> SV["StateVariablesExport"]
    EQ --> EQFile["EQ profile"]
    TP --> TPFile["TP profile"]
    SSH --> SSHFile["SSH profile"]
    SV --> SVFile["SV profile"]
```

Sources: [docs/grid_exchange_formats/cgmes/export.md:18-26]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:53-69]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:37-54]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:44-64]()

### Profile Exporter Classes

| Exporter | Profile | Content established by the implementation or documentation |
|---|---|---|
| `EquipmentExport` | EQ | Equipment and its related structures, including connectivity nodes, terminals, switches, substations, voltage levels, loads, generators, transformers, boundary lines, and DC equipment. |
| `TopologyExport` | TP | Topological nodes and terminal-to-topological-node relationships, including AC and DC terminals. |
| `SteadyStateHypothesisExport` | SSH | Operating data and status for loads, injections, tap changers, generators, switches, terminals, converters, and control areas. |
| `StateVariablesExport` | SV | Profile is supported; the supplied implementation excerpt does not show which state-variable objects it writes. |

The EQ and SSH content summaries follow their write-method call sequences; TP content follows its topological-node and terminal writes. The export guide identifies EQ, TP, SSH, and SV as supported profile files. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:79-118]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:54-82]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:64-92]()[docs/grid_exchange_formats/cgmes/export.md:18-26]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:79-118]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:54-82]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:64-92]()[docs/grid_exchange_formats/cgmes/export.md:18-26]()

## Common Export Pattern

The shown exporters write an RDF root using `CgmesExportUtil.writeRdfRoot`. For CIM versions 16 and later, they also write a model description using `CgmesExportUtil.writeModelDescription`. The `EquipmentExport` and `SteadyStateHypothesisExport` methods initialize a `CgmesMetadataModel` through `CgmesExport.initializeModelForExport` before calling the overload that writes the profile. `TopologyExport` follows the same context-and-model pattern. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:59-76]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:44-61]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:58-73]()

### Export Workflow

```mermaid
flowchart TD
    Input["Network and XMLStreamWriter"] --> Entry["Profile write() entry point"]
    Entry --> Context["CgmesExportContext"]
    Context --> Metadata["CgmesExport.initializeModelForExport()"]
    Metadata --> RDF["CgmesExportUtil.writeRdfRoot()"]
    RDF --> Description["CgmesExportUtil.writeModelDescription() for CIM version 16 or later"]
    Description --> Profile["Profile-specific write methods"]
    Profile --> End["writer.writeEndDocument()"]
```

This is a high-level view of the paths shown for EQ, TP, and SSH. The specific `TopologyExport.write(Network, XMLStreamWriter)` overload creates a context with equipment export disabled; the supplied excerpts do not establish that all exporters have identical overloads or metadata behavior. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:59-76]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:44-68]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:58-73]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:59-76]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:44-68]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:58-73]()

### XML and Error Handling

The shown EQ, TP, and SSH writers call `writeEndDocument()` after writing profile content and wrap `XMLStreamException` in `UncheckedXmlStreamException`. `CgmesExportUtil.writeRdfRoot` configures the RDF, CIM, metadata, and EU namespaces and starts the RDF root element. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:70-73]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:120-123]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:55-68]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:68-73]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:92-95]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportUtil.java:115-125]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:70-73]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:120-123]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:55-68]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:68-73]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:92-95]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/CgmesExportUtil.java:115-125]()

## Equipment Profile (EQ) Exporter

`EquipmentExport` writes the CGMES Equipment profile from a `Network`. Its main method initializes the EQ metadata model when one is not supplied, writes the RDF root, and conditionally writes a model description for CIM version 16 or later. It then writes the profile’s network objects and ends the document. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:59-76]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:120-123]()

### EQ Write Sequence

The write sequence starts with connectivity nodes, terminals, and switches; writes geographic and voltage-level structure; then writes equipment and related objects. It also prepares helper state for node IDs, regulating controls, exported limit types, and load groups. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:79-118]()

```mermaid
flowchart TD
    Start["EquipmentExport.write()"] --> Connectivity["writeConnectivityNodes()"]
    Connectivity --> Terminals["writeTerminals()"]
    Terminals --> Switches["writeSwitches()"]
    Switches --> Containers["writeGeographicalRegions() and writeSubstations()"]
    Containers --> Voltage["writeBaseVoltages() and writeVoltageLevels()"]
    Voltage --> Injections["writeBusbarSections(), writeLoads(), and writeGenerators()"]
    Injections --> MoreEquipment["writeBatteries(), writeShuntCompensators(), and writeStaticVarCompensators()"]
    MoreEquipment --> AC["writeLines() and transformer writers"]
    AC --> Boundary["writeBoundaryLines() and writeHvdcLines()"]
    Boundary --> DC["writeDcConverterUnits(), writeDcNodes(), and DC equipment writers"]
    DC --> Areas["writeControlAreas()"]
    Areas --> End["writer.writeEndDocument()"]
```

The diagram groups consecutive calls for readability; the actual call order and method names are in `EquipmentExport.write(Network, XMLStreamWriter, CgmesExportContext, CgmesMetadataModel)`. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:79-120]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:79-120]()

### EQ Objects Written

The EQ exporter writes connectivity nodes and terminals, switches, geographic regions and substations, base voltages and voltage levels, busbar sections, loads and load groups, fictitious injections, generators, batteries, shunt compensators, static var compensators, lines, two- and three-winding transformers, boundary lines, HVDC lines, DC converter units, DC nodes, DC switches, DC grounds, DC line segments, AC/DC converters, and control areas. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:84-118]()

For CIM version 16 or later, the exporter calls `writeModelDescription` for the EQ subset. The export guide notes that equipment is exported at CGMES node-breaker detail regardless of the IIDM network’s topology level. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:71-77]()[docs/grid_exchange_formats/cgmes/export.md:15-16]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:71-77]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/EquipmentExport.java:84-118]()[docs/grid_exchange_formats/cgmes/export.md:15-16]()

## Topology Profile (TP) Exporter

`TopologyExport` writes topological nodes and terminal connectivity. Its full writer writes the RDF root, conditionally writes the TP model description for CIM version 16 or later, calls `writeTopologicalNodes` and `writeTerminals`, and closes the document. The no-context overload creates a `CgmesExportContext` with `setExportEquipment(false)`. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:44-68]()

### TP Terminal Writing

`writeTerminals` calls writers for connectable terminals, boundary terminals, switch terminals, and DC terminals. It also writes fictitious-injection terminals and, when `context.isExportEquipment()` is false, busbar-section terminals sourced from a bus-branch CGMES model. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:71-82]()

```mermaid
flowchart TD
    Topology["TopologyExport.write()"] --> Nodes["writeTopologicalNodes()"]
    Nodes --> Connectable["writeConnectableTerminals()"]
    Connectable --> Boundary["writeBoundaryTerminals()"]
    Boundary --> Switches["writeSwitchesTerminals()"]
    Switches --> DC["writeDcTerminals()"]
    DC --> Fictitious["writeFictitiousInjectionTerminals()"]
    Fictitious --> Updated{"context.isExportEquipment() is false"}
    Updated -->|Yes| Busbar["writeBusbarSectionTerminalsFromBusBranchCgmesModel()"]
    Updated -->|No| End["writer.writeEndDocument()"]
    Busbar --> End
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:54-68]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:71-82]()

### Topology-Dependent Fictitious Injection Terminals

For each voltage level, `writeFictitiousInjectionTerminals` selects its node-breaker or bus-branch path. It uses the node-breaker path when the voltage level has `TopologyKind.NODE_BREAKER` and the context is not a bus-branch export; otherwise it uses the bus-branch path. The node-breaker path writes a terminal for a node when its fictitious P or Q is nonzero. The bus-branch path applies the same nonzero check to buses. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:84-121]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/TopologyExport.java:84-121]()

## Steady State Hypothesis (SSH) Profile Exporter

`SteadyStateHypothesisExport` writes SSH operating data. Its writer initializes the SSH metadata model when needed, writes the RDF root, conditionally writes the model description for CIM version 16 or later, invokes the SSH content writers, and closes the document. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:58-73]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:75-95]()

### SSH Write Sequence

The SSH writer creates a map of `RegulatingControlView` lists and passes it to writers for tap changers, generators, shunt compensators, and static var compensators. It then writes the collected regulating controls and the remaining SSH objects. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:64-66]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:75-90]()

```mermaid
flowchart TD
    Start["SteadyStateHypothesisExport.write()"] --> Loads["writeLoads() and writeFictitiousInjections()"]
    Loads --> Equivalent["writeEquivalentInjections()"]
    Equivalent --> Taps["writeTapChangers()"]
    Taps --> Generators["writeGenerators() and writeBatteries()"]
    Generators --> Shunts["writeShuntCompensators() and writeStaticVarCompensators()"]
    Shunts --> Controls["writeRegulatingControls()"]
    Controls --> Participation["writeGeneratingUnitsParticitationFactors()"]
    Participation --> Converters["writeConverters() and writeDCTerminals()"]
    Converters --> Status["writeSwitches() and writeTerminals()"]
    Status --> Areas["writeControlAreas()"]
    Areas --> End["writer.writeEndDocument()"]
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:64-95]()

### SSH Data Written

The top-level sequence writes loads, fictitious and equivalent injections, tap changers, generators, batteries, shunt compensators, static var compensators, regulating controls, generating-unit participation factors, converters, DC terminals, switches, terminals, and control areas. The source also defines constants for rotating-machine P/Q and regulating-equipment control-enabled attributes; the excerpt does not show the helper implementations that serialize those properties. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:47-53]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:75-90]()

### Switch Status and Terminal Status

`writeSwitches` iterates network switches and only writes switches accepted by `context.isExportedEquipment(sw)`. It checks the original CGMES class property and excludes switches imported from `ACLineSegment`, `EquivalentBranch`, or `SeriesCompensator`; other switches are passed to `writeSwitch`. `writeTerminalForSwitches` writes two terminal records for each exported switch, using `isConnected` to determine their connection state. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:98-119]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:121-130]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:47-53]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:75-90]()[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/export/SteadyStateHypothesisExport.java:98-130]()

## State Variables (SV) Profile Exporter

The available material identifies SV as a supported CGMES export profile and states that SV depends on TP and SSH when dependencies are updated automatically. It does not include the `StateVariablesExport` source excerpt, so this page cannot specify its method sequence, state-variable classes, or detailed serialization behavior without going beyond the supplied evidence. [docs/grid_exchange_formats/cgmes/export.md:18-26]()

Sources: [docs/grid_exchange_formats/cgmes/export.md:18-26]()

## Profile Dependencies and Output

The export guide lists EQ, TP, SSH, and SV as supported export files. With automatic dependency updates, TP and SSH depend on EQ, while SV depends on TP and SSH. EQ may depend on EQ_BD, and SV may depend on TP_BD for CGMES 2.4. [docs/grid_exchange_formats/cgmes/export.md:18-28]()

```mermaid
graph LR
    EQBD["EQ_BD when present"] --> EQ["EQ"]
    EQ --> TP["TP"]
    EQ --> SSH["SSH"]
    TP --> SV["SV"]
    SSH --> SV
    TPBD["TP_BD when present in CGMES 2.4"] --> SV
```

Sources: [docs/grid_exchange_formats/cgmes/export.md:22-28]()

## Output Considerations

Output filenames follow the pattern `<baseName>_<profile>.xml`; the basename is obtained from parameters, the export data source basename, or the main network name. If a network has at least one node-breaker voltage level and SSH or SV is requested without TP, the exporter logs an error because references may point to automatically calculated topological nodes absent from the output. [docs/grid_exchange_formats/cgmes/export.md:18-28]()

Sources: [docs/grid_exchange_formats/cgmes/export.md:18-28]()

---

