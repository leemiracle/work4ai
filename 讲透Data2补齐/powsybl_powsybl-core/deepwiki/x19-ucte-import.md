<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · extra page UCTE Import · fetched 2026-11-22 -->

# UCTE Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/grid_exchange_formats/ucte/import.md](docs/grid_exchange_formats/ucte/import.md)
- [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java](ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java)
- [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/util/UcteConverterConstants.java](ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/util/UcteConverterConstants.java)
- [ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/UcteImporterTest.java](ucte/ucte-converter/src/test/java/com/powsybl/ucte/converter/UcteImporterTest.java)
- [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/UcteBlock.java](ucte/ucte-network/src/main/java/com/powsybl/ucte/network/UcteBlock.java)
- [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/ext/UcteNetworkExt.java](ucte/ucte-network/src/main/java/com/powsybl/ucte/network/ext/UcteNetworkExt.java)

</details>



## Purpose and Scope

This page describes how the UCTE importer turns a UCTE-DEF input into an IIDM `Network`. It focuses on the import pipeline, the consistency corrections documented for UCTE nodes and other elements, substation and voltage-level inference by `UcteNetworkExt`, and conversion of non-X UCTE nodes into IIDM buses. The UCTE format has no explicit substation or voltage-level concepts, so those groupings must be inferred during import. [docs/grid_exchange_formats/ucte/import.md:1-5]()

Sources: [docs/grid_exchange_formats/ucte/import.md:1-5]()

## Import Pipeline

The documented import sequence has three stages: parse the file into an in-memory UCTE model, perform consistency checks, then convert the model into IIDM. The importer is registered as an `Importer` service, supports the `.uct` and `.UCT` extensions, and uses `UcteReader` as its UCTE reader. The documented parser ignores the `##TT` and `##E` blocks. [docs/grid_exchange_formats/ucte/import.md:1-9] [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:32-48] [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:54-55]()

**Diagram: UCTE import stages mapped to implementation entities**

```mermaid
flowchart LR
    Input["UCTE-DEF input"] --> Reader["UcteReader"]
    Reader --> Model["UcteNetwork"]
    Model --> Checks["Consistency checks"]
    Checks --> Grouping["UcteNetworkExt"]
    Grouping --> Conversion["UcteImporter"]
    Conversion --> Output["IIDM Network"]
```

Sources: [docs/grid_exchange_formats/ucte/import.md:1-9] [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:28-32] [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:47-48]()

## `UcteImporter`

`UcteImporter` implements the IIDM `Importer` interface and is registered through `@AutoService(Importer.class)`. Its constructor obtains parameter defaults from `PlatformConfig`; the no-argument constructor uses `PlatformConfig.defaultConfig()`. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:47-48] [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:76-84]()

The importer’s visible conversion helpers establish several behaviors:

- `isFictitious(UcteElement)` treats equivalent elements, whether in or out of operation, as fictitious; real elements and busbar couplers are not fictitious by that rule. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:102-108]()
- `isFictitious(UcteNode)` treats a node with status `EQUIVALENT` as fictitious and `REAL` as non-fictitious. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:110-115]()
- `getConductance` and `getSusceptance` replace `NaN` values with zero. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:86-100]()
- The importer defines `LINE_MIN_Z` as `0.05`, a threshold also used by `UcteNetworkExt` when inferring substation connectivity. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:50-54] [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/ext/UcteNetworkExt.java:162-177]()

### Import options

The importer declares three parameters. Their defaults and documented purposes are summarized below. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:56-74] [docs/grid_exchange_formats/ucte/import.md:11-32]()

| Parameter | Default | Purpose |
|---|---:|---|
| `ucte.import.combine-phase-angle-regulation` | `false` | Controls whether transformer ratio and phase tap changer regulations are combined when both are present. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:56-64] [docs/grid_exchange_formats/ucte/import.md:16-20]() |
| `ucte.import.create-areas` | `true` | Controls whether areas are created in the imported IIDM network. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:65-66] [docs/grid_exchange_formats/ucte/import.md:22-26]() |
| `ucte.import.areas-dc-xnodes` | Empty list | Lists X-nodes to be treated as DC boundaries when creating areas. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:67-74] [docs/grid_exchange_formats/ucte/import.md:28-32]() |

Sources: [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:47-84] [docs/grid_exchange_formats/ucte/import.md:11-32]()

## Consistency Checks and UCTE Node Fixing

After parsing, the importer’s documented consistency-check stage corrects or ignores invalid and missing values before conversion. For generator-bearing nodes, the documented rules include replacing undefined active or reactive generation with zero, supplying default active and reactive power limits, correcting inverted limits, expanding limits to include the reported generation, and resetting degenerate equal min/max limits to the default range. Invalid voltage-regulation data can also cause a node to be treated as PQ. [docs/grid_exchange_formats/ucte/import.md:34-75]()

For lines and two-winding transformers, reactance in the interval `[-0.05, 0.05]` is corrected to `±0.05`, and negative current limits are ignored. For phase and angle regulations, invalid or undefined parameters cause the regulation to be ignored; angle regulation with an undefined type defaults to `ASYM`. [docs/grid_exchange_formats/ucte/import.md:77-101]()

These are documented model consistency rules; the supplied source excerpt does not expose the implementation method names for applying each correction. Accordingly, this page describes their effects rather than attributing them to an unshown `UcteNode` method. [docs/grid_exchange_formats/ucte/import.md:34-101]()

Sources: [docs/grid_exchange_formats/ucte/import.md:34-101]()

## `UcteNetworkExt`: Substation and Voltage-Level Grouping

`UcteNetworkExt` wraps an existing `UcteNetwork` and accepts a `lineMinZ` threshold. It delegates the network’s version, comments, nodes, lines, transformers, and regulations to the wrapped network. Adding a node, line, or transformer invalidates its cached substation and node-to-voltage-level data. [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/ext/UcteNetworkExt.java:25-40] [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/ext/UcteNetworkExt.java:42-123] [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/ext/UcteNetworkExt.java:179-182]()

To infer substations, `createSubstationGraph` creates a JGraphT `Pseudograph` whose vertices are UCTE node codes. It then adds edges for nodes with the same country code and geographical spot, nodes connected by a transformer, and nodes connected by a busbar coupler or a line whose impedance magnitude is less than `lineMinZ`. [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/ext/UcteNetworkExt.java:125-137] [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/ext/UcteNetworkExt.java:139-177]()

The documented grouping rules additionally state that nodes belong to the same voltage level when their codes differ only in the eighth character, the busbar identifier. The graph edges express the documented substation connections, while the supplied code excerpt shows the graph construction and edge rules. [docs/grid_exchange_formats/ucte/import.md:103-113] [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/ext/UcteNetworkExt.java:125-177]()

**Diagram: UCTE grouping rules mapped to `UcteNetworkExt` entities**

```mermaid
flowchart TD
    Nodes["UcteNetwork.getNodes()"] --> Graph["UcteNetworkExt.createSubstationGraph()"]
    Graph --> Vertices["UcteNodeCode vertices"]
    Graph --> SameSpot["addEdgeBetweenSameGeographicalSpotNodes()"]
    Graph --> Transformers["addEdgeBetweenTransformers()"]
    Graph --> Couplers["addEdgeForCouplerOrLowImpedanceLine()"]
    SameSpot --> Components["Connected substation groups"]
    Transformers --> Components
    Couplers --> Components
    Components --> VoltageLevels["UcteVoltageLevel groups"]
    VoltageLevels --> Busbars["Node codes differing only at busbar character"]
```

Sources: [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/ext/UcteNetworkExt.java:125-177] [docs/grid_exchange_formats/ucte/import.md:103-113]()

### Edge rules and threshold

| Graph edge source | Rule |
|---|---|
| Same geographical spot | Nodes are indexed by the concatenation of UCTE country code and geographical spot; nodes in each group are connected pairwise. [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/ext/UcteNetworkExt.java:139-151]() |
| Transformer | An edge is added between the two node codes in each `UcteTransformer` identifier. [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/ext/UcteNetworkExt.java:153-160]() |
| Coupler | An edge is added for either in-operation or out-of-operation busbar-coupler status. [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/ext/UcteNetworkExt.java:162-175]() |
| Low-impedance line | For a non-coupler line, an edge is added when `Math.hypot(resistance, reactance) < lineMinZ`. The importer’s `LINE_MIN_Z` is `0.05`. [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/ext/UcteNetworkExt.java:162-177] [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:50-54]() |

Sources: [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/ext/UcteNetworkExt.java:125-177] [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:50-54]()

## UCTE Nodes to IIDM Buses

The importer’s `createBuses(UcteNetworkExt, UcteVoltageLevel, VoltageLevel)` iterates the node codes assigned to an inferred UCTE voltage level and looks up each `UcteNode`. X-nodes, identified by country code `XX`, are skipped in this bus-creation loop. The documentation confirms that no substation, voltage level, or bus is created for X-nodes; they are handled as boundary lines instead. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:131-139] [docs/grid_exchange_formats/ucte/import.md:106-116]()

For each remaining node, the method creates an IIDM bus in the voltage level’s bus-breaker view. The bus ID is the string form of the `UcteNodeCode`; its fictitious flag is derived from the UCTE node status. The importer also adds the node’s geographical-name property. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:140-150]()

If either active or reactive load is valid, the importer calls `createLoad`. If the UCTE node is a generator, it calls `createGenerator`. A node whose type code is `UT` receives the IIDM `SlackTerminal` extension. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:151-162]()

**Diagram: UCTE node-to-bus conversion mapped to importer functions**

```mermaid
flowchart TD
    NodeCodes["UcteVoltageLevel.getNodes()"] --> Lookup["UcteNetworkExt.getNode()"]
    Lookup --> XCheck{"Country code is XX"}
    XCheck -->|"Yes"| Boundary["Boundary-line handling"]
    XCheck -->|"No"| Bus["VoltageLevel.getBusBreakerView().newBus()"]
    Bus --> BusId["setId(UcteNodeCode.toString())"]
    Bus --> Fictitious["setFictitious(isFictitious(UcteNode))"]
    Bus --> GeoName["addGeographicalNameProperty()"]
    Bus --> LoadCheck{"Valid active or reactive load"}
    LoadCheck -->|"Yes"| CreateLoad["createLoad()"]
    Bus --> GeneratorCheck{"UcteNode.isGenerator()"}
    GeneratorCheck -->|"Yes"| CreateGenerator["createGenerator()"]
    Bus --> SlackCheck{"UcteNodeTypeCode is UT"}
    SlackCheck -->|"Yes"| Slack["SlackTerminal.attach()"]
```

Sources: [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:131-162] [docs/grid_exchange_formats/ucte/import.md:106-116]()

## File Blocks and Comments

The UCTE network model identifies `NODES`, `LINES`, `TRANSFORMERS`, and `REGULATIONS` as top-level blocks. `UcteNetworkExt` delegates both general comments and block-specific comments to the wrapped network. [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/UcteBlock.java:11-21] [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/ext/UcteNetworkExt.java:52-60]()

Sources: [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/UcteBlock.java:11-21] [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/ext/UcteNetworkExt.java:52-60]()

## Implementation Map

| Concern | Code entity | Role |
|---|---|---|
| Importer entry point | `UcteImporter` | Implements `Importer`, is registered as a service, and declares import parameters. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:47-84]() |
| UCTE parsing | `UcteReader` | Named as the UCTE reader used in the importer’s imports; the documented pipeline parses into an in-memory UCTE model. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:28-32] [docs/grid_exchange_formats/ucte/import.md:1-5]() |
| Grouping wrapper | `UcteNetworkExt` | Delegates the UCTE model and builds the graph used for substation inference. [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/ext/UcteNetworkExt.java:25-40] [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/ext/UcteNetworkExt.java:125-177]() |
| Top-level blocks | `UcteBlock` | Enumerates node, line, transformer, and regulation blocks. [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/UcteBlock.java:11-21]() |
| IIDM bus creation | `createBuses` | Skips X-nodes and creates buses plus associated node-derived data for real/equivalent nodes. [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:131-163]() |

Sources: [ucte/ucte-converter/src/main/java/com/powsybl/ucte/converter/UcteImporter.java:28-84] [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/ext/UcteNetworkExt.java:25-40] [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/ext/UcteNetworkExt.java:125-177] [ucte/ucte-network/src/main/java/com/powsybl/ucte/network/UcteBlock.java:11-21]()

---

