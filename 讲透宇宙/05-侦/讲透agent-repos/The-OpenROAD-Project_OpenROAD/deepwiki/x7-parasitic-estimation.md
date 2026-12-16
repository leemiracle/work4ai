<!-- source: DeepWiki mcp.deepwiki.com · repo The-OpenROAD-Project/OpenROAD · extra page Parasitic Estimation · fetched 2026-11-19 -->

# Parasitic Estimation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/grt/include/grt/GRoute.h](src/grt/include/grt/GRoute.h)
- [src/grt/include/grt/GlobalRouter.h](src/grt/include/grt/GlobalRouter.h)
- [src/grt/include/grt/RoutePt.h](src/grt/include/grt/RoutePt.h)
- [src/grt/src/GlobalRouter.cpp](src/grt/src/GlobalRouter.cpp)
- [src/grt/src/GlobalRouter.i](src/grt/src/GlobalRouter.i)
- [src/grt/src/GlobalRouter.tcl](src/grt/src/GlobalRouter.tcl)
- [src/grt/src/Grid.cpp](src/grt/src/Grid.cpp)
- [src/grt/src/Grid.h](src/grt/src/Grid.h)
- [src/grt/src/Net.cpp](src/grt/src/Net.cpp)
- [src/grt/src/Net.h](src/grt/src/Net.h)
- [src/grt/src/Pin.cpp](src/grt/src/Pin.cpp)
- [src/grt/src/Pin.h](src/grt/src/Pin.h)
- [src/grt/src/RoutingTracks.h](src/grt/src/RoutingTracks.h)
- [src/grt/src/fastroute/include/DataType.h](src/grt/src/fastroute/include/DataType.h)
- [src/grt/src/fastroute/include/FastRoute.h](src/grt/src/fastroute/include/FastRoute.h)
- [src/grt/src/fastroute/include/Graph2D.h](src/grt/src/fastroute/include/Graph2D.h)
- [src/grt/src/fastroute/src/FastRoute.cpp](src/grt/src/fastroute/src/FastRoute.cpp)
- [src/grt/src/fastroute/src/RSMT.cpp](src/grt/src/fastroute/src/RSMT.cpp)
- [src/grt/src/fastroute/src/RipUp.cpp](src/grt/src/fastroute/src/RipUp.cpp)
- [src/grt/src/fastroute/src/graph2d.cpp](src/grt/src/fastroute/src/graph2d.cpp)
- [src/grt/src/fastroute/src/maze.cpp](src/grt/src/fastroute/src/maze.cpp)
- [src/grt/src/fastroute/src/maze3D.cpp](src/grt/src/fastroute/src/maze3D.cpp)
- [src/grt/src/fastroute/src/route.cpp](src/grt/src/fastroute/src/route.cpp)
- [src/grt/src/fastroute/src/utility.cpp](src/grt/src/fastroute/src/utility.cpp)
- [src/rsz/README.md](src/rsz/README.md)
- [src/rsz/include/rsz/Resizer.hh](src/rsz/include/rsz/Resizer.hh)
- [src/rsz/src/BufferedNet.cc](src/rsz/src/BufferedNet.cc)
- [src/rsz/src/BufferedNet.hh](src/rsz/src/BufferedNet.hh)
- [src/rsz/src/Rebuffer.cc](src/rsz/src/Rebuffer.cc)
- [src/rsz/src/Rebuffer.hh](src/rsz/src/Rebuffer.hh)
- [src/rsz/src/RecoverPower.cc](src/rsz/src/RecoverPower.cc)
- [src/rsz/src/RecoverPower.hh](src/rsz/src/RecoverPower.hh)
- [src/rsz/src/RepairDesign.cc](src/rsz/src/RepairDesign.cc)
- [src/rsz/src/RepairDesign.hh](src/rsz/src/RepairDesign.hh)
- [src/rsz/src/RepairHold.cc](src/rsz/src/RepairHold.cc)
- [src/rsz/src/RepairHold.hh](src/rsz/src/RepairHold.hh)
- [src/rsz/src/RepairSetup.cc](src/rsz/src/RepairSetup.cc)
- [src/rsz/src/RepairSetup.hh](src/rsz/src/RepairSetup.hh)
- [src/rsz/src/Resizer.cc](src/rsz/src/Resizer.cc)
- [src/rsz/src/Resizer.i](src/rsz/src/Resizer.i)
- [src/rsz/src/Resizer.tcl](src/rsz/src/Resizer.tcl)

</details>



## Purpose and Scope

Parasitic estimation provides wire resistance and capacitance modeling throughout the OpenROAD design flow. This infrastructure estimates parasitic effects on nets before detailed routing is complete, enabling accurate timing analysis during placement, clock tree synthesis, and optimization stages. The parasitic estimates are consumed by Static Timing Analysis ([3.1](#3.1)) to calculate delays, transition times, and timing slack.

For information about parasitic extraction from detailed routing, see the OpenRCX tool. This page focuses on the estimation infrastructure used during pre-routing optimization stages.

## Architecture Overview

The parasitic estimation system is built around the `est::EstimateParasitics` class, which provides parasitic calculation services to multiple design tools. The system operates in two modes: full parasitic updates and incremental updates for modified nets.

```mermaid
graph TB
    subgraph "Tools Consuming Parasitic Estimates"
        RSZ["Resizer<br/>(rsz)"]
        CTS["TritonCTS<br/>(cts)"]
        GRT["GlobalRouter<br/>(grt)"]
    end
    
    subgraph "Parasitic Estimation Infrastructure"
        EST["EstimateParasitics<br/>est::EstimateParasitics"]
        STT["SteinerTreeBuilder<br/>stt::SteinerTreeBuilder"]
        GUARD["IncrementalParasiticsGuard<br/>est::IncrementalParasiticsGuard"]
    end
    
    subgraph "Timing Analysis"
        STA["Static Timing Analysis<br/>sta::dbSta"]
        PARASITIC["Parasitic Objects<br/>sta::Parasitics"]
    end
    
    subgraph "Database"
        ODB["OpenDB<br/>odb::dbDatabase"]
    end
    
    RSZ --> EST
    CTS --> EST
    GRT --> STT
    
    RSZ --> GUARD
    
    EST --> STT
    EST --> PARASITIC
    EST --> ODB
    
    PARASITIC --> STA
    
    STT --> ODB
```

**Sources:** [src/rsz/include/rsz/Resizer.hh:24](), [src/rsz/src/Resizer.cc:121-132](), [src/grt/src/GlobalRouter.cpp:58]()

### Core Components

| Component | Class | Purpose |
|-----------|-------|---------|
| Parasitic Estimator | `est::EstimateParasitics` | Main parasitic calculation engine |
| Steiner Tree Builder | `stt::SteinerTreeBuilder` | Geometric routing tree construction for wire length estimation |
| Incremental Guard | `est::IncrementalParasiticsGuard` | RAII guard for managing incremental parasitic updates |

**Sources:** [src/rsz/include/rsz/Resizer.hh:24-26](), [src/grt/src/GlobalRouter.cpp:58]()

## Integration with Design Tools

### Resizer Integration

The Resizer tool performs the most intensive use of parasitic estimation, requiring frequent updates during gate sizing, buffer insertion, and timing repair operations.

```mermaid
graph LR
    subgraph "Resizer Operations"
        SIZE["Gate Sizing"]
        BUF["Buffer Insertion"]
        REPAIR["Timing Repair"]
    end
    
    subgraph "Parasitic Update Flow"
        GUARD["IncrementalParasiticsGuard<br/>RAII guard enables<br/>incremental mode"]
        MODIFY["Modify Netlist<br/>resize/insert/remove"]
        UPDATE["updateParasitics()<br/>recompute affected nets"]
        COMMIT["Guard destructor<br/>commits changes"]
    end
    
    subgraph "Timing Analysis"
        STA_CALC["STA Delay Calc<br/>uses updated parasitics"]
    end
    
    SIZE --> GUARD
    BUF --> GUARD
    REPAIR --> GUARD
    
    GUARD --> MODIFY
    MODIFY --> UPDATE
    UPDATE --> COMMIT
    COMMIT --> STA_CALC
```

The `IncrementalParasiticsGuard` follows the RAII pattern to manage incremental parasitic updates:

```cpp
// Typical usage pattern in Resizer operations
est::IncrementalParasiticsGuard guard(estimate_parasitics_);

// Perform netlist modifications (resize gates, insert buffers, etc.)
// ...

// When guard goes out of scope, parasitics are automatically updated
```

**Sources:** [src/rsz/src/Resizer.cc:369](), [src/rsz/src/RepairDesign.cc:369]()

### Clock Tree Synthesis Integration

TritonCTS uses parasitic estimation to model clock network delays during clock tree construction. This enables accurate skew balancing and buffer sizing decisions.

**Sources:** Inferred from architecture diagrams

### Global Routing Integration

While GlobalRouter primarily provides routing topology that *enables* parasitic extraction, it uses the Steiner tree builder for initial wire length estimation during congestion analysis.

**Sources:** [src/grt/src/GlobalRouter.cpp:58]()

## Parasitic Models and Calculation

### Wire Parasitic Models

The parasitic estimation system models wires using per-unit-length resistance and capacitance values obtained from the technology LEF files. The basic wire parasitic calculation follows:

```mermaid
graph TB
    subgraph "Parasitic Calculation Flow"
        NET["Net Topology<br/>from placement"]
        STEINER["Steiner Tree<br/>Construction<br/>stt::SteinerTreeBuilder"]
        LENGTH["Wire Length<br/>Calculation"]
        TECH["Technology<br/>Parameters<br/>R, C per layer"]
        CALC["RC Calculation<br/>R = length × Runit<br/>C = length × Cunit"]
        PARASITIC["Parasitic Network<br/>sta::Parasitics"]
    end
    
    NET --> STEINER
    STEINER --> LENGTH
    LENGTH --> CALC
    TECH --> CALC
    CALC --> PARASITIC
```

The wire resistance and capacitance are calculated based on:
- **Wire Length**: Estimated from Steiner tree spanning pins
- **Layer Parameters**: Per-layer resistance and capacitance from LEF
- **Via Resistance**: Included for layer transitions

**Sources:** Inferred from system architecture and typical parasitic estimation methodology

### Steiner Tree-Based Estimation

Parasitic estimation uses Steiner trees to approximate routing topology before detailed routing. The Steiner tree provides a minimum-length rectilinear spanning tree connecting all net pins, which approximates the actual wire length that will be used.

```mermaid
graph TB
    subgraph "Steiner Tree Construction"
        PINS["Net Pins<br/>physical locations"]
        BUILD["stt::SteinerTreeBuilder<br/>construct RSMT"]
        TREE["Steiner Tree<br/>rectilinear edges"]
        LENGTH["Total Wire Length<br/>sum of edge lengths"]
    end
    
    subgraph "Parasitic Network Generation"
        SEGMENT["For each tree edge"]
        RC["Calculate R, C<br/>based on length"]
        NET_MODEL["Build RC network<br/>sta::makeWireParasitics()"]
    end
    
    PINS --> BUILD
    BUILD --> TREE
    TREE --> LENGTH
    TREE --> SEGMENT
    SEGMENT --> RC
    RC --> NET_MODEL
```

The estimation process:
1. Construct Rectilinear Steiner Minimal Tree (RSMT) connecting all pins
2. Calculate wire length for each tree edge
3. Apply layer-specific resistance and capacitance parameters
4. Build lumped or distributed RC parasitic network
5. Attach parasitics to STA network

**Sources:** [src/grt/src/GlobalRouter.cpp:58](), [src/rsz/include/rsz/Resizer.hh:26]()

## Incremental Parasitic Updates

### The IncrementalParasiticsGuard Pattern

The parasitic estimation system supports incremental updates to avoid recalculating all net parasitics after small netlist changes. This is critical for interactive optimization flows where only a few nets change per iteration.

```mermaid
graph TB
    subgraph "Guard Lifecycle"
        CREATE["Create Guard<br/>est::IncrementalParasiticsGuard"]
        ENABLE["Enable Incremental Mode<br/>mark estimation as dirty"]
        MODIFY["Netlist Modifications<br/>resize, buffer, etc."]
        TRACK["Track Modified Nets<br/>automatically recorded"]
        DESTROY["Guard Destructor<br/>triggered on scope exit"]
        UPDATE["updateParasitics()<br/>recompute only dirty nets"]
    end
    
    subgraph "Optimization Context"
        REPAIR["repair_design()"]
        SETUP["repair_setup()"]
        HOLD["repair_hold()"]
    end
    
    REPAIR --> CREATE
    SETUP --> CREATE
    HOLD --> CREATE
    
    CREATE --> ENABLE
    ENABLE --> MODIFY
    MODIFY --> TRACK
    TRACK --> DESTROY
    DESTROY --> UPDATE
```

The guard ensures:
- **Automatic Tracking**: Modified nets are automatically marked as dirty
- **Deferred Updates**: Parasitic recalculation deferred until guard destruction
- **Exception Safety**: Updates occur even if exceptions are thrown
- **Batch Processing**: Multiple modifications batched into single update

Typical usage in Resizer:

```cpp
void Resizer::removeBuffers(sta::InstanceSeq insts) {
    initBlock();
    est::IncrementalParasiticsGuard guard(estimate_parasitics_);
    
    // Remove buffers - nets automatically marked dirty
    for (const sta::Instance* buffer : insts) {
        if (unbuffer_move_->removeBufferIfPossible(...)) {
            // Net modification tracked automatically
        }
    }
    
    unbuffer_move_->commitMoves();
    // Guard destructor calls estimate_parasitics_->updateParasitics()
    level_drvr_vertices_valid_ = false;
}
```

**Sources:** [src/rsz/src/Resizer.cc:369-398](), [src/rsz/src/RepairDesign.cc:369]()

## Usage Patterns in Optimization Flows

### Pre-Optimization Parasitic Estimation

Before optimization begins, initial parasitic estimates are generated for all nets to enable timing analysis:

```mermaid
sequenceDiagram
    participant Tool as "Optimization Tool"
    participant EST as "EstimateParasitics"
    participant STT as "SteinerTreeBuilder"
    participant STA as "Static Timing"
    
    Tool->>EST: Initial parasitic estimation
    EST->>STT: Build Steiner trees for all nets
    STT-->>EST: Wire length estimates
    EST->>EST: Calculate RC parasitics
    EST->>STA: Set parasitics on timing graph
    STA-->>Tool: Initial timing available
```

**Sources:** Inferred from optimization flow

### Optimization Loop with Incremental Updates

During iterative optimization, parasitics are updated incrementally:

```mermaid
sequenceDiagram
    participant OPT as "Optimization Loop"
    participant GUARD as "IncrementalParasiticsGuard"
    participant EST as "EstimateParasitics"
    participant STA as "Static Timing"
    
    OPT->>GUARD: Create guard (RAII)
    GUARD->>EST: Enable incremental mode
    
    loop Each Optimization Move
        OPT->>OPT: Evaluate move (size/buffer)
        OPT->>OPT: Apply netlist change
        OPT->>EST: Mark affected nets dirty
    end
    
    OPT->>GUARD: Guard destructor (scope exit)
    GUARD->>EST: updateParasitics()
    EST->>EST: Recalculate dirty nets only
    EST->>STA: Update timing graph
    STA-->>OPT: Updated timing for next iteration
```

**Sources:** [src/rsz/src/RepairDesign.cc:170-281](), [src/rsz/src/RepairSetup.cc:64-71]()

### Early Sizing with Slew Annotation

During early sizing phases, parasitic estimation works in conjunction with slew annotation to provide timing estimates before detailed routing guides exist:

```cpp
// From RepairDesign::performEarlySizingRound
// Annotate target slews to enable required time calculation
for (auto rf : {sta::RiseFall::rise(), sta::RiseFall::fall()}) {
    if (!drvr->slewAnnotated(rf, min_) && !drvr->slewAnnotated(rf, max_)) {
        sta_->setAnnotatedSlew(drvr, corner, ..., resizer_->tgt_slews_[...]);
    }
}

// Parasitic estimation provides load capacitance
est::IncrementalParasiticsGuard guard(estimate_parasitics_);
// ... perform sizing ...
// Guard ensures parasitics updated before timing analysis
```

**Sources:** [src/rsz/src/RepairDesign.cc:170-196]()

## Parasitic Sources and Accuracy

The parasitic estimation system provides different levels of accuracy depending on the design stage:

| Stage | Parasitic Source | Accuracy | Usage |
|-------|------------------|----------|-------|
| Early Sizing | Steiner tree + wire models | Low | Initial sizing before placement |
| Post-Placement | Steiner tree on placed locations | Medium | Optimization during placement |
| Post-Global Route | Global routing guides | Higher | Pre-detailed routing optimization |
| Post-Detail Route | Extracted parasitics (OpenRCX) | Highest | Final signoff timing |

The `EstimateParasitics` infrastructure primarily operates in the early-to-medium accuracy range, while OpenRCX provides final extraction after detailed routing.

**Sources:** Inferred from design flow architecture

## Performance Considerations

Parasitic estimation performance is critical for optimization runtime:

- **Incremental Updates**: Only recalculate changed nets (typically <1% of total)
- **Steiner Tree Caching**: Reuse geometric trees when placement unchanged
- **Deferred Calculation**: Batch multiple modifications before recalculation
- **Selective Precision**: Use simpler models during early optimization

The `IncrementalParasiticsGuard` pattern is essential for maintaining reasonable runtimes during iterative optimization, where thousands of netlist modifications may occur.

**Sources:** [src/rsz/src/Resizer.cc:369](), [src/rsz/src/RepairDesign.cc:369]()