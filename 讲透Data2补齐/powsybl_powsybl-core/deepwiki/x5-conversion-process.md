<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · extra page Conversion Process · fetched 2026-11-22 -->

# Conversion Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cgmes/cgmes-conversion/pom.xml](cgmes/cgmes-conversion/pom.xml)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/Conversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/Conversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractReactiveLimitsOwnerConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractReactiveLimitsOwnerConversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/EquivalentInjectionConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/EquivalentInjectionConversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/ShuntConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/ShuntConversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/StaticVarCompensatorConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/StaticVarCompensatorConversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/TerminalConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/TerminalConversion.java)
- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/AbstractTransformerConversion.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/AbstractTransformerConversion.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/GeneratorUpdateTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/GeneratorUpdateTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/GroundUpdateTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/GroundUpdateTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/VoltageRegulationTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/VoltageRegulationTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/EquipmentExportTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/EquipmentExportTest.java)
- [cgmes/cgmes-conversion/src/test/resources/functional-logs/microGridBaseCaseBE-invalid-voltage-bus.txt](cgmes/cgmes-conversion/src/test/resources/functional-logs/microGridBaseCaseBE-invalid-voltage-bus.txt)
- [cgmes/cgmes-conversion/src/test/resources/functional-logs/microGridBaseCaseBE-target-deadband.txt](cgmes/cgmes-conversion/src/test/resources/functional-logs/microGridBaseCaseBE-target-deadband.txt)
- [cgmes/cgmes-conversion/src/test/resources/functional-logs/microGridBaseCaseBE.txt](cgmes/cgmes-conversion/src/test/resources/functional-logs/microGridBaseCaseBE.txt)
- [cgmes/cgmes-conversion/src/test/resources/functional-logs/miniGridNodeBreaker.txt](cgmes/cgmes-conversion/src/test/resources/functional-logs/miniGridNodeBreaker.txt)
- [cgmes/cgmes-conversion/src/test/resources/issues/voltageRegulation/generator_EQ.xml](cgmes/cgmes-conversion/src/test/resources/issues/voltageRegulation/generator_EQ.xml)
- [cgmes/cgmes-conversion/src/test/resources/issues/voltageRegulation/generator_SSH.xml](cgmes/cgmes-conversion/src/test/resources/issues/voltageRegulation/generator_SSH.xml)
- [cgmes/cgmes-conversion/src/test/resources/update/generator/generator_EQ.xml](cgmes/cgmes-conversion/src/test/resources/update/generator/generator_EQ.xml)
- [cgmes/cgmes-conversion/src/test/resources/update/generator/generator_SSH.xml](cgmes/cgmes-conversion/src/test/resources/update/generator/generator_SSH.xml)

</details>



## Purpose and Scope

This page describes the CGMES-to-IIDM conversion component and the responsibilities visible in the provided implementation: `Conversion` orchestration, pre- and post-processor configuration, element-converter behavior, and shared `Context` use. It also explains how later CGMES data updates relate to initial conversion where the supplied tests demonstrate that distinction. The conversion module is explicitly described as handling conversion between CGMES and IIDM Network definitions. [cgmes/cgmes-conversion/pom.xml:21-23]()

Sources: [cgmes/cgmes-conversion/pom.xml:21-23]()

## Conversion Pipeline Overview

At a high level, `Conversion` accepts a `CgmesModel`, a `Conversion.Config`, optional pre- and post-processors, and a `NetworkFactory`. Its `convert(ReportNode)` entry point starts the conversion and receives a report node; the test report illustrates the named stages executed during an import, including pre-processing, mapping construction, element conversion, post-processing, and subsequent updates. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/Conversion.java:115-150]() [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:53-101]()

**Diagram: CGMES conversion stages and implementation names**

```mermaid
flowchart LR
    Model["CgmesModel"] --> Orchestrator["Conversion.convert(ReportNode)"]
    Config["Conversion.Config"] --> Orchestrator
    Pre["CgmesImportPreProcessor"] --> Orchestrator
    Factory["NetworkFactory"] --> Orchestrator
    Orchestrator --> Mapping["Building mappings"]
    Mapping --> Elements["Element conversion"]
    Elements --> Boundary["Converting equipments at boundaries"]
    Boundary --> DC["Converting DC network"]
    DC --> Controls["Converting RegulatingControl"]
    Controls --> Post["CgmesImportPostProcessor"]
    Post --> Network["IIDM Network"]
    Network --> Update["Update phase: SSH/SV"]
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/Conversion.java:115-150]() [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:53-101]()

The diagram connects the domain stages named in the import report to the conversion entry point and processor types accepted by its constructors. It is a high-level reading aid: the supplied excerpt does not show the full body of `convert(ReportNode)`, so the report’s sequence is used for the stage names rather than inferred call order beyond what that report records. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/Conversion.java:123-150]() [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:53-101]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/Conversion.java:123-150]() [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:53-101]()

## The Conversion Class

`Conversion` is the orchestration class shown for CGMES-to-IIDM conversion. Its constructors require non-null model, configuration, processor lists, and network factory; overloads provide default configuration, empty processor lists, and `NetworkFactory.findDefault()`. The no-argument `convert()` delegates to `convert(ReportNode.NO_OP)`, while the report-aware method checks that its `ReportNode` argument is non-null before proceeding. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/Conversion.java:115-150]()

### Class Structure

| Input or field | Role established by the implementation |
|---|---|
| `CgmesModel cgmes` | Model passed to the conversion constructor. |
| `Conversion.Config config` | Configuration passed to the conversion constructor. |
| `List<CgmesImportPreProcessor>` | Pre-processors accepted by the constructor. |
| `List<CgmesImportPostProcessor>` | Post-processors accepted by the constructor. |
| `NetworkFactory networkFactory` | Factory accepted by the full constructor; shorter overloads use `NetworkFactory.findDefault()`. |
| `ReportNode` | Reporting argument to `convert(ReportNode)`; the no-argument method uses `ReportNode.NO_OP`. |

[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/Conversion.java:115-150]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/Conversion.java:115-150]()

The supplied code excerpt does not include the `Conversion.Config` definition or the complete `convert(ReportNode)` implementation. Consequently, this page does not enumerate configuration options or assert details about network initialization that are not established by the shown lines. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/Conversion.java:115-150]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/Conversion.java:115-150]()

## Main Conversion Method

The visible entry-point behavior is small but important: `convert()` delegates to `convert(ReportNode.NO_OP)`, and `convert(ReportNode)` rejects a null reporting argument before checking for the equipment profile. The remainder of that method is outside the supplied excerpt; the import report provides observed stage names and ordering for a representative conversion. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/Conversion.java:143-150]() [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:53-101]()

**Diagram: Entry point and observed import stages**

```mermaid
flowchart TD
    NoArg["Conversion.convert()"] --> NoOp["ReportNode.NO_OP"]
    NoOp --> ReportAware["Conversion.convert(ReportNode)"]
    ReportAware --> Check["Require non-null ReportNode"]
    Check --> EQ["Check CGMES equipment profile"]
    EQ --> Pre["Applying preprocessors"]
    Pre --> Map["Building mappings"]
    Map --> Convert["Converting CGMES element types"]
    Convert --> Boundary["Converting equipments at boundaries"]
    Boundary --> DC["Converting DC network"]
    DC --> Controls["Converting RegulatingControl"]
    Controls --> Post["Applying postprocessors"]
    Post --> Result["CGMES network imported"]
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/Conversion.java:143-150]() [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:53-101]()

### Element Converters

The conversion module uses element-specific converter classes. The supplied examples show `StaticVarCompensatorConversion` and `ShuntConversion` extending `AbstractConductingEquipmentConversion`, with constructors receiving a CGMES `PropertyBag` and a shared `Context`. The shared conducting-equipment base represents terminal data and provides common validity, topology-node selection, boundary checks, and boundary-conversion hooks. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:40-89]()

**Diagram: Natural-language equipment concepts mapped to converter entities**

```mermaid
flowchart LR
    SVC["Static var compensator"] --> SVCClass["StaticVarCompensatorConversion"]
    SVCClass --> Conducting["AbstractConductingEquipmentConversion"]
    Shunt["Shunt compensator"] --> ShuntClass["ShuntConversion"]
    ShuntClass --> Conducting
    Conducting --> TerminalData["TerminalData"]
    Conducting --> SharedContext["Context"]
    SVCClass --> SVCAdder["StaticVarCompensatorAdder"]
    ShuntClass --> ShuntAdder["ShuntCompensatorAdder"]
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:40-89]() [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/StaticVarCompensatorConversion.java:26-52]() [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/ShuntConversion.java:28-75]()

The base class has constructors for equipment represented by one property bag or multiple terminal property bags. It creates `TerminalData` for each terminal and rejects a terminal count greater than three. The element’s node identifier depends on the topology mode: `nodeIdPropertyName()` selects `"ConnectivityNode"` when `context.nodeBreaker()` is true and `"TopologicalNode"` otherwise; `nodeId(int)` likewise reads the corresponding terminal reference. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:44-89] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:156-178]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:44-89] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:156-178]()

#### Element Conversion Pattern

The concrete examples show converters reading CGMES properties, creating IIDM adders, assigning identifying data, connecting equipment, adding the equipment to the network, and using `Context` for further mapping or conversion state. For instance, `StaticVarCompensatorConversion.convert()` creates a static-var-compensator adder, calls `identify` and `connectWithOnlyEq`, adds the element, attaches aliases and properties, and registers its control data through `context.regulatingControlMapping()`. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/StaticVarCompensatorConversion.java:32-52]()

`ShuntConversion.convert()` selects a linear or nonlinear model from the CGMES shunt type, adds the shunt, attaches aliases and properties, registers control data, and stores normal sections as a property. Its nonlinear model obtains point data through `context.nonlinearShuntCompensatorPoints(id)`. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/ShuntConversion.java:36-76]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/StaticVarCompensatorConversion.java:32-52]() [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/ShuntConversion.java:36-76]()

The common `AbstractConductingEquipmentConversion.valid()` checks that every terminal has a node identifier and a resolvable voltage level. Its `convertInsideBoundary()` calls `convert()` only when boundary conversion is enabled and the equipment is valid. These checks make terminal and boundary context part of the reusable converter behavior rather than solely the responsibility of individual equipment classes. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:109-143]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:109-143]()

## Context Object

Element converters receive a `Context`, and the shown converter implementations use it to resolve conversion state and shared mappings. `AbstractConductingEquipmentConversion` uses it to determine topology mode, resolve whether nodes are within the boundary, and obtain boundary pairing information. `ShuntConversion` uses it to query nonlinear shunt points and register regulating-control data; `StaticVarCompensatorConversion` uses it for regulating-control mapping. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:91-118] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:156-190] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/ShuntConversion.java:51-75] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/StaticVarCompensatorConversion.java:47-52]()

| `Context` use visible in supplied code | Example |
|---|---|
| Topology interpretation | `nodeBreaker()` selects connectivity-node or topological-node terminal references. |
| Boundary lookup | `boundary()` provides node containment and boundary-name pairing. |
| Conversion configuration | `config()` is consulted for boundary conversion and related behavior. |
| Shunt model data | `nonlinearShuntCompensatorPoints(id)` supplies nonlinear shunt points. |
| Control mapping | `regulatingControlMapping()` records equipment-to-control information. |
| Reactive capability data | `reactiveCapabilityCurveData(curveId)` supplies curve points. |

[cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:91-118] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:156-190] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/ShuntConversion.java:51-75] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractReactiveLimitsOwnerConversion.java:76-115]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:91-118] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:156-190] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/ShuntConversion.java:51-75] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractReactiveLimitsOwnerConversion.java:76-115]()

**Diagram: Natural-language conversion state mapped to `Context` operations**

```mermaid
flowchart LR
    Equipment["CGMES conducting equipment"] --> Converter["AbstractConductingEquipmentConversion"]
    Converter --> Topology["Context.nodeBreaker()"]
    Topology --> Node["ConnectivityNode or TopologicalNode"]
    Converter --> BoundaryCheck["Context.boundary()"]
    BoundaryCheck --> BoundaryResult["insideBoundary() and boundaryNode()"]
    ShuntConversion["ShuntConversion"] --> ShuntData["Context.nonlinearShuntCompensatorPoints(id)"]
    ShuntConversion --> RegMapping["Context.regulatingControlMapping()"]
    ReactiveLimits["AbstractReactiveLimitsOwnerConversion"] --> CurveData["Context.reactiveCapabilityCurveData(curveId)"]
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:91-118] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:156-190] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/ShuntConversion.java:51-75] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractReactiveLimitsOwnerConversion.java:76-115]()

## Detailed Conversion Phases

The import report records pre-processing, mapping construction, element-conversion stages, and post-processing. The phase descriptions below are limited to those recorded names and to behavior directly shown in the supplied converter implementations. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:53-101]()

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:53-101]()

### Phase 1: Pre-Processing

`Conversion` accepts a list of `CgmesImportPreProcessor` instances. The import report records an “Applying preprocessors” stage before “Building mappings.” The supplied excerpt does not show the processor invocation code or specify which data transformations a processor performs. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/Conversion.java:123-136]() [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:53-56]()

**Diagram: Processor configuration and reported pre-processing stage**

```mermaid
flowchart LR
    Input["CgmesModel"] --> PreList["List<CgmesImportPreProcessor>"]
    PreList --> Stage["Applying preprocessors"]
    Stage --> Mapping["Building mappings"]
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/Conversion.java:123-136]() [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:53-56]()

### Phase 2: Network Initialization

The full conversion method that initializes the IIDM network is not included in the supplied `Conversion.java` excerpt. The visible constructors establish that a `NetworkFactory` is an input to the full `Conversion` constructor and that shorter overloads use `NetworkFactory.findDefault()`; this page does not infer additional initialization steps. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/Conversion.java:123-136]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/Conversion.java:123-136]()

### Phase 3: Mapping Construction

The import report identifies “Building mappings” as a conversion stage. The supplied converter code demonstrates why shared mappings matter: equipment converters consult `Context` for boundary and regulating-control information, and transformer conversion records regulating data in `context.regulatingControlMapping()`. The specific mapping-construction implementation is not shown in the supplied excerpt. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:53-57] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/StaticVarCompensatorConversion.java:47-52] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/AbstractTransformerConversion.java:104-115]()

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:53-57] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/StaticVarCompensatorConversion.java:47-52] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/transformers/AbstractTransformerConversion.java:104-115]()

### Phase 4: Container Conversion

The representative report records conversions for `Substation` and `VoltageLevel`, followed by topology and equipment classes. These entries establish that container conversion is part of the observed pipeline, but the supplied implementation excerpt does not show the corresponding orchestration code. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:56-61]()

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:56-61]()

### Phase 5: Topology Conversion

The report includes conversion stages for `ConnectivityNode`, `BusbarSection`, and `Switch`. For conducting equipment, the common converter base chooses between connectivity-node and topological-node identifiers according to `Context.nodeBreaker()`. The report’s listed topology stages and the converter’s topology-dependent terminal lookup together show the distinction between CGMES topology representations relevant to conversion. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:58-71] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:156-178]()

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:58-71] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:156-178]()

### Phase 6: Equipment Conversion

The import report names equipment conversion stages including `EnergyConsumer`, `EnergySource`, `EquivalentInjection`, `ExternalNetworkInjection`, `ShuntCompensator`, `EquivalentShunt`, `StaticVarCompensator`, `AsynchronousMachine`, and `SynchronousMachine`. It also records branch and transformer types such as `ACLineSegment`, `EquivalentBranch`, `SeriesCompensator`, and `PowerTransformer`. The listed stages are report evidence; the provided source excerpts do not show the complete dispatch or ordering implementation. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:61-75]()

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:61-75]()

Concrete equipment converters apply type-specific conversion logic. For example, `ShuntConversion` builds linear or nonlinear shunt models, while `StaticVarCompensatorConversion` derives susceptance bounds from ratings and records its regulating-control mapping. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/ShuntConversion.java:36-75] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/StaticVarCompensatorConversion.java:32-52]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/ShuntConversion.java:36-75] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/StaticVarCompensatorConversion.java:32-52]()

### Phase 7: Branch Conversion with Boundary Handling

The import report records “Converting equipments at boundaries” after the listed branch and transformer conversions. `AbstractConductingEquipmentConversion` defines an equipment as inside the boundary when all of its terminal nodes are contained by `context.boundary()`. It also exposes `boundaryNode()` for an endpoint associated with the boundary and a `convertInsideBoundary()` hook that applies the configuration and validity checks before conversion. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:70-76] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:91-125]()

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:70-76] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:91-125]()

### Phase 8: Specialized Equipment

The import report records conversion of the DC network, operational limits, control areas, and tie flows. The provided `Conversion.java` excerpt shows that `Conversion` imports `DCConversion`, but does not include the corresponding orchestration calls; this page therefore treats the report as evidence of those stages, not as a substitute for the unprovided implementation. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:75-80] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/Conversion.java:11-13]()

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:75-80] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/Conversion.java:11-13]()

### Phase 9: Regulating Controls

The import report records conversion of `RegulatingControl`. The converters shown retain and apply related state through `Context.regulatingControlMapping()`. For reactive-limit owners, `convertReactiveLimits()` reads a reactive capability curve when present, constructs an IIDM curve from valid points when it has at least two distinct power values, and otherwise falls back to min/max reactive limits when possible. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:78-81] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractReactiveLimitsOwnerConversion.java:76-115]()

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:78-81] [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractReactiveLimitsOwnerConversion.java:76-115]()

### Phase 10: Post-Processing

`Conversion` accepts a list of `CgmesImportPostProcessor` instances. The representative import report records “Applying postprocessors” after the conversion stages. The supplied excerpt does not show processor invocation details or define the post-processors’ effects. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/Conversion.java:123-136]() [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:78-83]()

**Diagram: Post-processor extension point**

```mermaid
flowchart LR
    Conversion["Conversion"] --> PostList["List<CgmesImportPostProcessor>"]
    PostList --> Stage["Applying postprocessors"]
    Stage --> Imported["CGMES network imported"]
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/Conversion.java:123-136]() [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:78-83]()

## Update Process

The import report distinguishes initial conversion from later update work: after the “CGMES network … is imported” entry, it records conversions during update, equipment updates, boundary-line fixes, voltage and angle setting, and network validation. Tests also demonstrate that an EQ-only import can be followed by reading SSH and SV resources into the existing network, and that the expected equipment values change after those reads. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:81-101]() [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/GeneratorUpdateTest.java:33-65]()

**Diagram: Initial import versus later data updates**

```mermaid
flowchart TD
    EQ["CGMES EQ data"] --> Import["CgmesImport.importData(...)"]
    Import --> Network["IIDM Network"]
    SSH["CGMES SSH data"] --> ReadSSH["readCgmesResources(network, ..., SSH)"]
    Network --> ReadSSH
    SV["CGMES SV data"] --> ReadSV["readCgmesResources(network, ..., SV)"]
    ReadSSH --> ReadSV
    ReadSV --> Updated["Network with updated state"]
```

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/GeneratorUpdateTest.java:33-65] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/GeneratorUpdateTest.java:68-79]()

### Update Methods by Equipment Type

The report shows update stages for `TIE_LINE`, `SvInjection`, `Terminal`, `SWITCH`, `LOAD`, `GENERATOR`, `LINE`, transformers, shunts, `HVDC_LINE`, `BOUNDARY_LINE`, `VOLTAGE_LEVEL`, `GROUND`, and `AREA`; it then records setting voltages and angles and running validation checks. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:83-101]()

| Update stage in report | What the supplied evidence establishes |
|---|---|
| `Updating GENERATOR` | Generator state is updated in the report; the tests verify changes after SSH/SV resources are read. |
| `Updating BOUNDARY_LINE` | Boundary lines have an update stage, followed by “Fixing issues with boundary lines.” |
| `Updating VOLTAGE_LEVEL` | Voltage-level update is reported before voltage/angle setting. |
| `Setting voltages and angles` | This completion stage is reported before network validation. |
| `Running validation checks on IIDM network` | The report records a validation stage after updates. |

[cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:83-101] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/GeneratorUpdateTest.java:50-65]()

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:83-101] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/GeneratorUpdateTest.java:50-65]()

### Terminal Update Process

The supplied report explicitly includes “Converting during update Terminal” and “Converting during update SvInjection.” The detailed terminal-update implementation is not included in the supplied file contents, so no further mechanics are asserted here. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:83-86]()

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:83-86]()

## Network Metadata and Extensions

The supplied conversion test imports `CgmesMetadataModels`, `CimCharacteristics`, and `CgmesModelExtension`, and uses CGMES import/export round trips. These imports establish their presence in the conversion test’s scope, but the supplied excerpt does not show the code that attaches metadata to a network or define the extensions’ full contents. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/EquipmentExportTest.java:18-26]()

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/export/EquipmentExportTest.java:18-26]()

## Equipment at Boundaries

Boundary handling is integrated into conducting-equipment conversion. `boundaryNode()` returns the node identifier for a boundary endpoint when present; `insideBoundary()` checks that all terminals are on nodes contained in the boundary; and `convertInsideBoundary()` performs conversion only when boundary conversion is enabled and the element is valid. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:91-125]()

### Delayed Conversion Strategy

The supplied report records a distinct “Converting equipments at boundaries” stage and, during update, a later “Fixing issues with boundary lines” stage. The supplied code excerpt does not show the full delayed-boundary orchestration, so the diagram describes only those reported stages and the boundary checks implemented by the shared converter base. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:70-76] [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:93-101]()

**Diagram: Boundary checks and reported boundary stages**

```mermaid
flowchart TD
    Equipment["Conducting equipment"] --> Nodes["AbstractConductingEquipmentConversion.nodeId(int)"]
    Nodes --> Check["insideBoundary()"]
    Check --> Boundary["context.boundary().containsNode(...)"]
    Check --> Stage["Converting equipments at boundaries"]
    Stage --> Update["Updating BOUNDARY_LINE"]
    Update --> Fix["Fixing issues with boundary lines"]
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:91-125]() [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:168-190]() [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:70-76]() [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:93-101]()

### DanglingLine Conversion

The `AbstractConductingEquipmentConversion` excerpt declares a `convertToBoundaryLine(...)` method, and the conversion report includes boundary equipment and boundary-line update stages. The method body and the detailed conversion from boundary equipment to `DanglingLine` or `TieLine` are not shown in the supplied excerpt; consult the boundary-handling page for that topic. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:188-192]() [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:75-76]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:188-192]() [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:75-76]()

## Validation and Error Handling

The common conducting-equipment validity check requires each terminal to have a node identifier and a voltage level. Missing values are reported through the converter’s `missing(...)` handling, and invalid equipment returns `false`. Reactive-limit conversion also handles malformed data: invalid points containing `NaN` are ignored, reversed min/max values are corrected, and an empty capability curve falls back to min/max limits. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:128-143]() [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractReactiveLimitsOwnerConversion.java:76-115]() [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractReactiveLimitsOwnerConversion.java:132-148]()

**Diagram: Validation and reactive-limit fallback paths**

```mermaid
flowchart TD
    Valid["AbstractConductingEquipmentConversion.valid()"] --> Node["Check terminal node identifier"]
    Node --> Voltage["Check terminal voltage level"]
    Voltage --> Result["Return valid or report missing data"]
    Curve["ReactiveCapabilityCurve data"] --> Points["Check point values"]
    Points --> Count{"Valid power points"}
    Count -->|"At least two"| Capability["Create ReactiveCapabilityCurve"]
    Count -->|"One"| MinMax["Create MinMaxReactiveLimits"]
    Count -->|"None"| Fallback["Try minQ/maxQ"]
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractConductingEquipmentConversion.java:128-143]() [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractReactiveLimitsOwnerConversion.java:76-115]() [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/elements/AbstractReactiveLimitsOwnerConversion.java:132-148]()

The representative import report records that IIDM network validation checks run after the update stages. The supplied excerpts do not show the validation implementation or enumerate the checks it performs. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:97-101]()

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:97-101]()

## Functional Logging Examples

The multithreaded-import test contains an expected functional report documenting the pipeline. It shows “Applying preprocessors,” “Building mappings,” element conversion stages, “Applying postprocessors,” the imported-network message, and subsequent updates and validation. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:45-101]()

```text
+ Importing CGMES file(s) with basename '20210325T1530Z_1D_BE'
   Applying preprocessors.
   Building mappings.
   Converting Substation.
   Converting VoltageLevel.
   Converting ConnectivityNode.
   Converting BusbarSection.
   Converting EnergyConsumer.
   Converting EnergySource.
   Converting EquivalentInjection.
   Converting ExternalNetworkInjection.
   Converting ShuntCompensator.
   Converting StaticVarCompensator.
   Converting Switch.
   Converting ACLineSegment.
   Converting PowerTransformer.
   Converting equipments at boundaries.
   Converting DC network.
   Converting OperationalLimit.
   Converting ControlArea.
   Converting TieFlow.
   Converting RegulatingControl.
   Applying postprocessors.
   CGMES network ... is imported.
   Updating SWITCH.
   Updating LOAD.
   Updating GENERATOR.
   Updating LINE.
   Updating TWO_WINDINGS_TRANSFORMER.
   Updating BOUNDARY_LINE.
   Fixing issues with boundary lines.
   Setting voltages and angles.
   Running validation checks on IIDM network
```

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/CgmWithSubnetworksMultithreadedImportTest.java:45-101]()

---

