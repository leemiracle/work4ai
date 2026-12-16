<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · extra page Boundary Handling · fetched 2026-11-22 -->

# Boundary Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java](cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/LoadUpdateTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/LoadUpdateTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java)
- [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/ReliCapGridTest.java](cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/ReliCapGridTest.java)
- [docs/grid_exchange_formats/cgmes/import.md](docs/grid_exchange_formats/cgmes/import.md)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Branch.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Branch.java)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Line.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Line.java)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/LineCharacteristics.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/LineCharacteristics.java)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/MutableLineCharacteristics.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/MutableLineCharacteristics.java)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/TieLine.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/TieLine.java)

</details>



## Purpose and Scope

This page explains how boundary-related concepts are represented in CGMES import and IIDM: boundary files and boundary nodes, the role of X-nodes, IIDM `BoundaryLine` and `TieLine` objects, and how matching boundary lines can become tie lines when networks are merged. The supplied implementation excerpts establish the importer’s boundary-file location parameter and the IIDM tie-line model; they do not expose the detailed CGMES boundary-node conversion pipeline. [docs/grid_exchange_formats/cgmes/import.md:3-14](); [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:97-117](); [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/TieLine.java:14-22]()

Sources: [docs/grid_exchange_formats/cgmes/import.md:3-14](); [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:97-117](); [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/TieLine.java:14-22]()

## CGMES Boundary Concept

The CGMES import documentation describes conversion from CIM-CGMES data to the PowSyBl grid model and identifies equipment containment and conversion of relevant CGMES classes as parts of that process. It also distinguishes CGMES node/breaker and bus/branch model detail. [docs/grid_exchange_formats/cgmes/import.md:3-14](); [docs/grid_exchange_formats/cgmes/import.md:53-68]()

An **X-node** is the boundary connection point between network areas. In IIDM’s tie-line model, the boundary is represented by two `BoundaryLine` halves: each corresponds to one side of the interconnection, while the tie line represents the connection between the two network-side nodes. The `TieLine` API describes the boundary node as having no injection and notes that Kron reduction can replace it with an equivalent branch between the network-side nodes. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/TieLine.java:14-22]()

The available `CgmesImport` excerpt shows that the importer has a boundary-file location parameter. Its default is derived from the configured platform directory under the `cgmes/boundary` path when a configuration directory is available; otherwise the default is `null`. The excerpt does not show how boundary files are read or how boundary nodes are identified in the conversion. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:97-117]()

### Natural-language concepts mapped to code entities

**Diagram: Boundary terminology and importer configuration**

```mermaid
flowchart LR
    BoundaryFiles["CGMES boundary files"] --> BoundaryLocation["CgmesImport boundaryLocationParameter"]
    BoundaryLocation --> BoundaryPath["platformConfig.getConfigDir()"]
    BoundaryPath --> BoundaryDirectory["cgmes/boundary"]
    XNode["X-node boundary connection point"] --> BoundaryLine1["TieLine.getBoundaryLine1()"]
    XNode --> BoundaryLine2["TieLine.getBoundaryLine2()"]
    BoundaryLine1 --> TieLine["TieLine"]
    BoundaryLine2 --> TieLine
```

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:97-117](); [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/TieLine.java:14-22]()

### Boundary file configuration

`CgmesImport` builds the boundary location from `PlatformConfig.getConfigDir()` and the format name plus the `boundary` directory. The parameter is deliberately created in the importer constructor, rather than being static, so its default can depend on the supplied platform configuration. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:97-117]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:97-117]()

## BoundaryLine and TieLine Model

A `TieLine` is an IIDM AC branch made of two `BoundaryLine` objects. Its orientation is fixed: the network model node belonging to `boundaryLine1` is at end 1, and the node belonging to `boundaryLine2` is at end 2. The API describes the tie line as sharing power between neighbouring regional grids. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/TieLine.java:14-22]()

`TieLine` extends `Branch<TieLine>` and `LineCharacteristics`. A branch has two terminals, while the line-characteristics interface exposes series resistance and reactance and the two-side shunt conductance and susceptance values. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/TieLine.java:143-143](); [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/Branch.java:58-74](); [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/LineCharacteristics.java:79-109]()

| IIDM concept | Role |
|---|---|
| `BoundaryLine` | One half of the line characteristics represented by a `TieLine`. |
| `TieLine` | The two-terminal AC branch that joins the two boundary-line halves. |
| Pairing key | Identifies matching `BoundaryLine` objects for tie-line creation; `TieLine` exposes `getPairingKey()`. |
| End 1 / end 2 | The network-side endpoints are ordered consistently with `boundaryLine1` / `boundaryLine2`. |

Sources: [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/TieLine.java:14-22](); [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/TieLine.java:123-153](); [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/LineCharacteristics.java:79-109]()

**Diagram: IIDM representation of an inter-TSO connection**

```mermaid
flowchart LR
    GridA["Network-side node A"] --> Terminal1["TieLine end 1"]
    Terminal1 --> BoundaryLine1["boundaryLine1"]
    BoundaryLine1 --> TieLine["TieLine"]
    TieLine --> BoundaryLine2["boundaryLine2"]
    BoundaryLine2 --> Terminal2["TieLine end 2"]
    Terminal2 --> GridB["Network-side node B"]
    BoundaryLine1 -.-> XNode["Boundary connection point"]
    BoundaryLine2 -.-> XNode
```

Sources: [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/TieLine.java:14-22]()

## TieLine Creation and Network Merge

The `TieLine` API describes two matching mechanisms. In the general IIDM model, two `BoundaryLine` objects with the same pairing key form a tie line. For an assembled CGMES model, the documented matching criterion is two links with the same boundary node. The links may be a line, a breaker or disconnector, an equivalent branch, or a transformer with fixed ratio and zero phase-shift angle. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/TieLine.java:123-137]()

A conformity test demonstrates the network-merge case: it imports two CGMES networks, checks that they have equal boundary-line counts, merges them with `Network.merge`, and verifies that the merged network has one tie line for each boundary line in either input. It also checks that each tie line’s boundary-line reference is the same object as the boundary line exposed by that line’s `Boundary`. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:36-65]()

**Diagram: CGMES boundary halves to merged IIDM tie line**

```mermaid
flowchart LR
    CgmesNetworkBE["Network.read(BE)"] --> BoundaryLinesBE["BE BoundaryLines"]
    CgmesNetworkNL["Network.read(NL)"] --> BoundaryLinesNL["NL BoundaryLines"]
    BoundaryLinesBE --> Merge["Network.merge(be,nl)"]
    BoundaryLinesNL --> Merge
    Merge --> TieLines["merge.getTieLines()"]
    TieLines --> PairedHalves["TieLine.boundaryLine1 and boundaryLine2"]
    PairedHalves --> BoundaryReference["Boundary.getBoundaryLine()"]
```

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:36-65](); [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/TieLine.java:123-137]()

### Merge invariants shown by the conformity test

| Check | Observed contract |
|---|---|
| Input boundary-line counts | The two test networks have equal boundary-line counts. |
| Substations after merge | The merged network’s substation count equals the sum of the input counts. |
| Tie-line count | The merged network’s tie-line count equals the boundary-line count of either input. |
| Boundary-line references | Each tie line’s `getBoundaryLine1()` and `getBoundaryLine2()` references agree with the corresponding boundary object’s `getBoundaryLine()`. |
| Remaining boundary lines | The test checks that the merged network retains boundary lines in addition to the tie lines. |

These are assertions in the conformity test, not a full specification of every possible merge scenario. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:49-65]()

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:49-65]()

## TieLine Characteristics and Direction

`TieLine` shares the `LineCharacteristics` contract: `R` and `X` are series resistance and reactance; `G1`, `B1`, `G2`, and `B2` are the shunt conductance and susceptance values on the two sides. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/LineCharacteristics.java:79-109]()

Direction matters when interpreting the two halves. `boundaryLine1` is associated with tie-line end 1, and `boundaryLine2` with end 2. This orientation is part of the `TieLine` API’s documented model. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/TieLine.java:14-20]()

Sources: [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/TieLine.java:14-20](); [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/LineCharacteristics.java:79-109]()

## CGMES State-Variable Export at Boundaries

The conformity test also checks that state-variable export preserves terminal references associated with tie-line boundary halves. It constructs a `CgmesExportContext`, enables boundary power-flow export, writes state variables through `StateVariablesExport.write`, and verifies `SvPowerFlow.Terminal` references for both the boundary-line terminal aliases and equivalent-injection terminal properties. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:107-140]()

This test documents the expected export references; it does not establish the complete import-side handling of boundary terminals or the conversion logic that assigns those aliases and properties. [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:107-140]()

Sources: [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:107-140]()

## Key Code Entities

| Responsibility | Code entity | What the available source establishes |
|---|---|---|
| Boundary-file location | `CgmesImport` | Creates a configurable boundary location parameter with a platform-config-derived default. |
| Tie-line abstraction | `TieLine` | Defines the two-half boundary representation, orientation, pairing key, and assembled-CGMES matching description. |
| Branch terminals | `Branch<T>` | Defines terminal 1 and terminal 2 accessors for a branch. |
| Electrical line characteristics | `LineCharacteristics` | Defines series and two-side shunt electrical values. |
| Merge behavior evidence | `CgmesConformity3ConversionTest` | Exercises `Network.merge` and asserts tie-line counts and boundary-line references. |
| State-variable export evidence | `CgmesConformity3ConversionTest` | Checks exported `SvPowerFlow.Terminal` references for tie-line boundary halves. |

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:97-117](); [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/TieLine.java:14-22](); [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/TieLine.java:123-153](); [iidm/iidm/network/Branch.java:58-74](); [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/LineCharacteristics.java:79-109](); [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:36-65](); [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:107-140]()

## Limits of the Available Implementation Detail

The excerpts available for this page do not include the CGMES boundary SPARQL queries, the boundary registry implementation, conversion methods that create `BoundaryLine` objects, or the implementation of `Network.merge` and tie-line pairing. Consequently, this page documents the importer configuration and the API/tested model contracts without asserting unverified details about boundary-node lookup, X-node identifiers, injection allocation, or conversion order. [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:97-117](); [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/TieLine.java:123-137](); [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:36-65]()

Sources: [cgmes/cgmes-conversion/src/main/java/com/powsybl/cgmes/conversion/CgmesImport.java:97-117](); [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/TieLine.java:123-137](); [cgmes/cgmes-conversion/src/test/java/com/powsybl/cgmes/conversion/test/conformity/CgmesConformity3ConversionTest.java:36-65]()

---

