<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · page 3 IIDM Network Model · fetched 2026-11-22 -->

# IIDM Network Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesExport.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesExport.java)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/AcDcConverterAdder.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/AcDcConverterAdder.java)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/BranchAdder.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/BranchAdder.java)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/BusbarSectionAdder.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/BusbarSectionAdder.java)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Connectable.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Connectable.java)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/ConnectableAdder.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/ConnectableAdder.java)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Country.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Country.java)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/InjectionAdder.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/InjectionAdder.java)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/ThreeWindingsTransformerAdder.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/ThreeWindingsTransformerAdder.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractAcDcConverter.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractAcDcConverter.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractAcDcConverterAdder.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractAcDcConverterAdder.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractBranchAdder.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractBranchAdder.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/Substations.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/Substations.java)
- [iidm/iidm-impl/src/test/java/com/powsybl/iidm/network/impl/MergeTest.java](iidm/iidm-impl/src/test/java/com/powsybl/iidm/network/impl/MergeTest.java)
- [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractSubnetworksExplorationTest.java](iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractSubnetworksExplorationTest.java)

</details>



## Purpose and Scope

IIDM is PowSyBl Core’s in-memory model of a power network. The `Network` abstraction is used by converters and analysis components to work with network elements through a common model. This parent page introduces the model’s main concepts and points to child pages for detailed treatment. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java:19-25]()

Sources: [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java:19-25]()

## Core Architecture

A `Network` brings together identifiable network objects, topology views, operational variants, and—when networks are merged—subnetworks. `NetworkImpl` maintains a `NetworkIndex`, a `VariantManagerImpl`, listener state, and references used to update object relationships during a merge. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java:41-70]()

The model’s elements connect through terminals. The `Connectable` API exposes terminals and connection operations; adder APIs provide topology-specific connection fields such as node indexes or bus identifiers. See [Network Structure](#3.1) and [Topology Models](#3.2) for the model details. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Connectable.java:20-27](), [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/InjectionAdder.java:14-23](), [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/BranchAdder.java:14-34]()

### From Network Concepts to Code Entities

This diagram connects common model concepts to code entities visible in the API and implementation.

```mermaid
flowchart LR
    Network["Network"] --> Impl["NetworkImpl"]
    Impl --> Index["NetworkIndex"]
    Impl --> Variants["VariantManagerImpl"]
    Impl --> Listeners["NetworkListenerList"]
    Impl --> Subnetworks["subnetworks"]
    Equipment["AC equipment"] --> Connectable["Connectable"]
    Connectable --> Terminals["getTerminals()"]
    Injection["Injection"] --> InjectionAdder["InjectionAdder"]
    Branch["Branch"] --> BranchAdder["BranchAdder"]
```

Sources: [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java:41-70](), [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Connectable.java:20-27](), [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/InjectionAdder.java:14-23](), [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/BranchAdder.java:14-34]()

### AC and DC Connection Concepts in Code

The API includes adders that associate equipment with AC topology through nodes or buses. The `AcDcConverterAdder` additionally exposes DC node references and connection state; its implementation builds AC terminals and DC terminals and checks the referenced DC nodes. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/AcDcConverterAdder.java:13-65](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractAcDcConverterAdder.java:58-124](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractAcDcConverterAdder.java:172-203]()

```mermaid
flowchart LR
    VoltageLevel["VoltageLevelExt"] --> AcTerminal["TerminalBuilder"]
    AcTerminal --> AcTopology["TopologyModel.attach"]
    ConverterAdder["AbstractAcDcConverterAdder"] --> DcNodeCheck["ValidationUtil.checkAndGetDcNode"]
    DcNodeCheck --> DcTerminal["DcTerminalImpl"]
    ConverterAdder --> Control["controlMode and targetP and targetVdc"]
```

Sources: [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractAcDcConverterAdder.java:31-48](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractAcDcConverterAdder.java:172-203]()

## Network Structure

The network model includes substations, voltage levels, and equipment connected through terminals. Equipment adders define how objects are configured and attached to topology; for example, `InjectionAdder` accepts node or bus connection data, while `BranchAdder` accepts connection data for both ends. For details, see [Network Structure](#3.1). [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/InjectionAdder.java:14-23](), [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/BranchAdder.java:14-34]()

Sources: [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/InjectionAdder.java:14-23](), [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/BranchAdder.java:14-34]()

### Equipment and Adders

Equipment is created through type-specific adder APIs. The available interfaces include `BranchAdder`, `InjectionAdder`, `BusbarSectionAdder`, and `AcDcConverterAdder`. The DC converter implementation also performs control, power-limit, and terminal checks before completing the addition. For details, see [Equipment and Adders](#3.1.1). [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/BranchAdder.java:14-34](), [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/InjectionAdder.java:14-23](), [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/BusbarSectionAdder.java:14-20](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractAcDcConverterAdder.java:172-180]()

Sources: [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/BranchAdder.java:14-34](), [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/InjectionAdder.java:14-23](), [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/BusbarSectionAdder.java:14-20](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractAcDcConverterAdder.java:172-180]()

### Voltage Regulation Framework

Regulation behavior is part of the equipment model. For regulation modes, target handling, and compatibility with legacy setters, see [Voltage Regulation Framework](#3.1.2).

Sources: [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractSubnetworksExplorationTest.java:80-104]()

## Topology Models

Equipment connection APIs expose node-based and bus-based fields, while terminals provide the common connection abstraction. The `Connectable` API also supports connection and disconnection through switch operations. For the Node-Breaker and Bus-Breaker models, calculated buses, and topology selection, see [Topology Models](#3.2). [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Connectable.java:20-55](), [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/InjectionAdder.java:14-23](), [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/BranchAdder.java:14-34]()

Sources: [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Connectable.java:20-55](), [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/InjectionAdder.java:14-23](), [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/BranchAdder.java:14-34]()

## Graph Foundation

Topology views and connected-component calculations are part of how network structure is queried. `NetworkImpl` exposes bus views backed by variant-specific caches and component managers. For the underlying graph, traversal, and pathfinding details, see [Graph Foundation](#3.3). [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java:86-126]()

Sources: [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java:86-126]()

## Network Variants

`NetworkImpl` owns a `VariantManagerImpl` and initializes a `VariantArray`; bus views and connected-component managers are accessed through the current variant. This allows variant-dependent network state to be managed within the network abstraction. For details, see [Network Variants](#3.4). [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java:64-68](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java:128-139]()

Sources: [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java:64-68](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java:128-139]()

## Network Merging and Subnetworks

`NetworkImpl.merge` requires at least two networks, creates a new network, applies validation and case-date handling, and merges the inputs. The implementation tracks subnetworks, and exposes lookup through `getSubnetwork` and enumeration through `getSubnetworks`. For merge behavior, boundary-to-tie conversion, and subnetwork exploration, see [Network Merging and Subnetworks](#3.5). [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java:70-80](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java:141-168]()

Sources: [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java:70-80](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java:141-168]()

## Extensions

Extensions provide additional domain-specific information associated with network elements. For the extension API and the listed extensions—including position, slack-terminal, reference-terminal, and observability data—see [Extensions](#3.6).

Sources: [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java:19-25]()

## DC Grid Modeling

The model includes DC topology and converter concepts alongside the AC network. `NetworkImpl` initializes a `DcTopologyModel`, while `AcDcConverterAdder` and its implementation represent converter connections to AC terminals and DC nodes. For the detailed DC model and the legacy HVDC representation, see [DC Grid Modeling](#3.7). [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java:128-139](), [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/AcDcConverterAdder.java:13-65](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractAcDcConverterAdder.java:186-203]()

Sources: [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NetworkImpl.java:128-139](), [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/AcDcConverterAdder.java:13-65](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/AbstractAcDcConverterAdder.java:186-203]()

## IIDM Serialization (XIIDM/JSON/Binary)

Serialization is a boundary between the in-memory model and persisted network representations. For `NetworkSerDe`, supported formats, schemas, options, and round-trip conventions, see [IIDM Serialization (XIIDM/JSON/Binary)](#3.8).

Sources: [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/AcDcConverterAdder.java:35-49]()

---

