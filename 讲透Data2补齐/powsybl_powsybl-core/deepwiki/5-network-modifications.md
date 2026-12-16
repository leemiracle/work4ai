<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · page 5 Network Modifications · fetched 2026-11-22 -->

# Network Modifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/topology/TopologyModificationUtils.java](iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/topology/TopologyModificationUtils.java)
- [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/util/ModificationReports.java](iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/util/ModificationReports.java)
- [iidm/iidm-modification/src/test/java/com/powsybl/iidm/modification/topology/RemoveFeederBayTest.java](iidm/iidm-modification/src/test/java/com/powsybl/iidm/modification/topology/RemoveFeederBayTest.java)
- [iidm/iidm-modification/src/test/resources/reportNode/revert-create-line-on-line-keeping-vl-with-branches.txt](iidm/iidm-modification/src/test/resources/reportNode/revert-create-line-on-line-keeping-vl-with-branches.txt)
- [iidm/iidm-modification/src/test/resources/reportNode/revert-create-line-on-line-keeping-vl.txt](iidm/iidm-modification/src/test/resources/reportNode/revert-create-line-on-line-keeping-vl.txt)

</details>



## Purpose and scope

The `iidm-modification` module provides programmatic operations on IIDM networks. This parent page gives a high-level map of the modification system, its builder-based usage, validation and reporting concerns, and its main topic areas. Detailed implementation guidance belongs on the child pages linked below. [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/topology/TopologyModificationUtils.java:8-16]()

Sources: [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/topology/TopologyModificationUtils.java:8-16]()

## Architecture overview

Modifications operate on IIDM objects such as `Network`, `VoltageLevel`, and connectable equipment. Topology-focused helpers are collected in `TopologyModificationUtils`; reporting helpers are collected in `ModificationReports`. The diagram connects these user-facing concepts to code entities that can be searched in the repository. [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/topology/TopologyModificationUtils.java:8-16,36-41](), [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/util/ModificationReports.java:8-21]()

**Diagram: Network-modification concepts and code entities**

```mermaid
flowchart LR
    User["Programmatic network change"] --> Modification["NetworkModification"]
    Modification --> Network["Network"]
    Modification --> Topology["TopologyModificationUtils"]
    Modification --> Reporting["ModificationReports"]
    Topology --> Position["BusbarSectionPosition"]
    Topology --> Connectable["ConnectablePosition"]
    Reporting --> ReportNode["ReportNode"]
```

Sources: [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/topology/TopologyModificationUtils.java:8-16,36-41](), [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/util/ModificationReports.java:8-21,47-55]()

## Modification lifecycle

The available tests show a builder-based pattern for at least some operations: configure a `RemoveFeederBayBuilder`, call `build()`, then apply the resulting modification to a `Network`. A `ReportNode` can also be supplied to an application path. Exact configuration and validation behavior varies by modification; consult its child page for details. [iidm/iidm-modification/src/test/java/com/powsybl/iidm/modification/topology/RemoveFeederBayTest.java:63-83,149-160]()

**Diagram: Builder and application path**

```mermaid
flowchart LR
    Intent["Request a network change"] --> Builder["RemoveFeederBayBuilder"]
    Builder --> Build["build()"]
    Build --> Apply["apply(network)"]
    Apply --> Network["Network"]
    Apply --> Report["ReportNode"]
```

Sources: [iidm/iidm-modification/src/test/java/com/powsybl/iidm/modification/topology/RemoveFeederBayTest.java:63-83,149-160]()

## Validation and reporting

Modification operations may report information through `ReportNode`. `ModificationReports` defines standardized report helpers, including messages for created connectables and lines and removed lines. The `RemoveFeederBay` tests also demonstrate an input that is rejected with a `PowsyblException` when exception-throwing validation is enabled. For operation-specific validation rules, see the relevant child page. [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/util/ModificationReports.java:47-103](), [iidm/iidm-modification/src/test/java/com/powsybl/iidm/modification/topology/RemoveFeederBayTest.java:149-160]()

Sources: [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/util/ModificationReports.java:47-103](), [iidm/iidm-modification/src/test/java/com/powsybl/iidm/modification/topology/RemoveFeederBayTest.java:149-160]()

## Topic map

| Topic | Role in the modification system |
|---|---|
| [TopologyModificationUtils](#5.1) | Shared helpers for topology operations, positions, and cleanup. |
| [Feeder Bay Creation](#5.2) | Adding and removing equipment connections at busbar sections. |
| [Position Extensions](#5.3) | Position metadata and related validation concepts. |
| [Line Operations](#5.4) | Line splitting, reconnection, and reversal operations. |
| [Symmetrical Topology Creation](#5.5) | Structured voltage-level topology and coupling devices. |
| [Naming Strategies](#5.6) | Naming customization for generated network elements. |
| [Equipment Replacement and Utilities](#5.7) | Equipment replacement and other non-topology utilities. |

These areas share the broader modification concerns illustrated above: changing the IIDM network, working with topology or equipment metadata, and reporting outcomes. The table is a navigation guide; consult each child page for implementation detail. [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/topology/TopologyModificationUtils.java:8-16,36-41](), [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/util/ModificationReports.java:8-21]()

Sources: [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/topology/TopologyModificationUtils.java:8-16,36-41](), [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/util/ModificationReports.java:8-21]()

## Child pages

### 5.1. TopologyModificationUtils

`TopologyModificationUtils` is a central utility class in the topology package. For details on its helper operations, see [TopologyModificationUtils](#5.1). [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/topology/TopologyModificationUtils.java:8-16,36-41]()

Sources: [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/topology/TopologyModificationUtils.java:8-16,36-41]()

### 5.2. Feeder Bay Creation

Feeder-bay operations add or remove equipment connections. A test demonstrates applying `RemoveFeederBay` to a network and checking which objects are removed. For creation and removal behavior, see [Feeder Bay Creation](#5.2). [iidm/iidm-modification/src/test/java/com/powsybl/iidm/modification/topology/RemoveFeederBayTest.java:63-99]()

Sources: [iidm/iidm-modification/src/test/java/com/powsybl/iidm/modification/topology/RemoveFeederBayTest.java:63-99]()

### 5.3. Position Extensions

`TopologyModificationUtils` imports the `BusbarSectionPosition` and `ConnectablePosition` extensions, indicating their role in topology-related operations. For position metadata and validation details, see [Position Extensions](#5.3). [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/topology/TopologyModificationUtils.java:14-16]()

Sources: [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/topology/TopologyModificationUtils.java:14-16]()

### 5.4. Line Operations

The utility class includes line-adder helpers that construct a `LineAdder` using network and line data. For line splitting, reconnection, and reversal workflows, see [Line Operations](#5.4). [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/topology/TopologyModificationUtils.java:132-158]()

Sources: [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/topology/TopologyModificationUtils.java:132-158]()

### 5.5. Symmetrical Topology Creation

Structured topology creation is part of the topology-modification area. For voltage-level topology, sections, and coupling-device operations, see [Symmetrical Topology Creation](#5.5). [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/topology/TopologyModificationUtils.java:8-16]()

Sources: [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/topology/TopologyModificationUtils.java:8-16]()

### 5.6. Naming Strategies

Generated identifiers are a concern shared by topology modifications. For the `NamingStrategy` API and customization mechanism, see [Naming Strategies](#5.6). [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/topology/TopologyModificationUtils.java:8-16]()

Sources: [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/topology/TopologyModificationUtils.java:8-16]()

### 5.7. Equipment Replacement and Utilities

Not all modifications are topology operations. For equipment replacement and utility operations, including three-windings transformer replacement, `RegulatedTerminalControllers`, and `iidm-reducer`, see [Equipment Replacement and Utilities](#5.7). [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/topology/TopologyModificationUtils.java:8-16]() (This reference identifies the module context; detailed coverage is on the child page.)

Sources: [iidm/iidm-modification/src/main/java/com/powsybl/iidm/modification/topology/TopologyModificationUtils.java:8-16]()

---

