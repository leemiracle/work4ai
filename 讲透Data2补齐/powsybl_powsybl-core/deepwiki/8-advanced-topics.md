<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · page 8 Advanced Topics · fetched 2026-11-22 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Terminal.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Terminal.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BusTerminal.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BusTerminal.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/CalculatedBusImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/CalculatedBusImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/ConfiguredBusImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/ConfiguredBusImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NodeTerminal.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NodeTerminal.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/SwitchImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/SwitchImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/TopologyModel.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/TopologyModel.java)
- [iidm/iidm-impl/src/test/java/com/powsybl/iidm/network/impl/TestAbstractTopologyModel.java](iidm/iidm-impl/src/test/java/com/powsybl/iidm/network/impl/TestAbstractTopologyModel.java)
- [iidm/iidm-serde/src/test/java/com/powsybl/iidm/serde/XMLExporterTest.java](iidm/iidm-serde/src/test/java/com/powsybl/iidm/serde/XMLExporterTest.java)

</details>



## Purpose and scope

This parent page maps advanced implementation topics for contributors. It connects network topology and change handling to performance, reporting, testing, and domain utility topics; the child pages provide the detailed explanations. `Terminal` exposes topology-specific views, while IIDM implementation classes such as `NodeTerminal`, `BusTerminal`, and `TopologyModel` realize those concepts. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Terminal.java:24-42](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NodeTerminal.java:24-38](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BusTerminal.java:28-47](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/TopologyModel.java:15-43]()

Sources: [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Terminal.java:24-42](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NodeTerminal.java:24-38](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BusTerminal.java:28-47](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/TopologyModel.java:15-43]()

## Topology concepts and implementation entities

The model-level idea of a terminal’s topology view maps directly to code entities: `Terminal.NodeBreakerView`, `Terminal.BusBreakerView`, and `Terminal.BusView` are API interfaces; `NodeTerminal` and `BusTerminal` provide implementation-specific behavior. In node-breaker topology, `NodeTerminal` resolves calculated bus views through `NodeBreakerTopologyModel`; in bus-breaker topology, `BusTerminal` resolves configured buses through `BusBreakerTopologyModel`. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Terminal.java:26-94](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NodeTerminal.java:57-115](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BusTerminal.java:28-65]()

**Diagram: Terminal topology concepts mapped to IIDM entities**

```mermaid
flowchart LR
    terminalConcept["Terminal topology views"]
    nodeView["Terminal.NodeBreakerView"]
    busBreakerView["Terminal.BusBreakerView"]
    busView["Terminal.BusView"]
    nodeTerminal["NodeTerminal"]
    busTerminal["BusTerminal"]
    nodeModel["NodeBreakerTopologyModel"]
    busModel["BusBreakerTopologyModel"]
    calculatedTopology["getCalculatedBusTopology()"]
    configuredBus["getBus(getConnectableBusId(), true)"]

    terminalConcept --> nodeView
    terminalConcept --> busBreakerView
    terminalConcept --> busView
    nodeView --> nodeTerminal
    busBreakerView --> nodeTerminal
    busView --> nodeTerminal
    busBreakerView --> busTerminal
    busView --> busTerminal
    nodeTerminal --> nodeModel
    nodeModel --> calculatedTopology
    busTerminal --> busModel
    busModel --> configuredBus
```

Sources: [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Terminal.java:26-94](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/NodeTerminal.java:57-115](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BusTerminal.java:28-65]()

## Change handling and derived state

Network modifications can affect derived topology data. For example, `SwitchImpl.setOpen` invalidates the voltage level’s topology-model cache when switch state changes and sends an update notification through the network’s listeners. `TopologyModel` defines cache invalidation and terminal attach/detach operations, including methods scoped to the current variant. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/SwitchImpl.java:61-77](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/TopologyModel.java:15-43]()

`CalculatedBusImpl` is derived from node-breaker topology and can be invalidated when that topology changes; subsequent access checks validity and rejects use of an invalidated bus. For details on listener and event handling, see [Listener and Event System](#8.1). For caching strategies, see [Caching and Performance](#8.2). [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/CalculatedBusImpl.java:24-38](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/CalculatedBusImpl.java:69-92]()

**Diagram: Switch state change and topology-derived bus lifecycle**

```mermaid
sequenceDiagram
    participant switchImpl as "SwitchImpl.setOpen"
    participant topologyModel as "VoltageLevelExt.getTopologyModel()"
    participant listeners as "NetworkImpl.getListeners()"
    participant calculatedBus as "CalculatedBusImpl"

    switchImpl->>topologyModel: "invalidateCache(isRetained())"
    switchImpl->>listeners: "notifyUpdate(this, open, variantId, oldValue, open)"
    topologyModel-->>calculatedBus: "Topology change may invalidate calculated bus"
    calculatedBus->>calculatedBus: "invalidate() sets valid=false"
    calculatedBus->>calculatedBus: "getVoltageLevel() calls checkValidity()"
```

Sources: [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/SwitchImpl.java:61-77](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/CalculatedBusImpl.java:69-92]()

## Child topics

### Listener and Event System

The listener topic covers network-change notifications and graph-change events. The supplied implementation shows `SwitchImpl` notifying network listeners when its open state changes, while `TopologyModel` defines topology mutation operations. For details, see [Listener and Event System](#8.1). [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/SwitchImpl.java:61-77](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/TopologyModel.java:21-43]()

Sources: [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/SwitchImpl.java:61-77](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/TopologyModel.java:21-43]()

### Caching and Performance

The caching topic connects topology mutations with invalidation of derived state. `TopologyModel` exposes cache invalidation, and `CalculatedBusImpl` maintains validity state and invalidates its cached references. For details, see [Caching and Performance](#8.2). [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/TopologyModel.java:15-19](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/CalculatedBusImpl.java:24-38](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/CalculatedBusImpl.java:69-86]()

Sources: [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/TopologyModel.java:15-19](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/CalculatedBusImpl.java:24-38](), [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/CalculatedBusImpl.java:69-86]()

### Functional Logs and Reporting

This child page covers the `ReportNode` framework, message templates, localization resources, and report-tree production by other modules. For details, see [Functional Logs and Reporting](#8.3).

Sources: Scope and child-page description supplied in the wiki outline; no corresponding source file was included in the provided file contents.

### Testing Infrastructure

This child page covers IIDM TCK and shared test helpers, test network factories, CGMES conformity resources, and round-trip references. The supplied `XMLExporterTest` demonstrates an export-and-compare pattern using a `MemDataSource` and a reference XIIDM stream. For details, see [Testing Infrastructure](#8.4). [iidm/iidm-serde/src/test/java/com/powsybl/iidm/serde/XMLExporterTest.java:41-52]()

Sources: [iidm/iidm-serde/src/test/java/com/powsybl/iidm/serde/XMLExporterTest.java:41-52]()

### ENTSO-E Utilities and Geodata

This child page covers ENTSO-E area and geographical utilities, Xnode extensions, CGMES geographical location, and IIDM geodata. For details, see [ENTSO-E Utilities and Geodata](#8.5).

Sources: Scope and child-page description supplied in the wiki outline; no corresponding source file was included in the provided file contents.

---

