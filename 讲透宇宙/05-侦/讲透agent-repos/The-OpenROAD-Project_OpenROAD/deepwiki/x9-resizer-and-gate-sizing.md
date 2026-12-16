<!-- source: DeepWiki mcp.deepwiki.com · repo The-OpenROAD-Project/OpenROAD · extra page Resizer and Gate Sizing · fetched 2026-11-19 -->

# Resizer and Gate Sizing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



The Resizer is OpenROAD's gate sizing and buffering engine responsible for fixing design rule violations (DRV) and optimizing timing. It performs three primary functions: (1) repairing design violations including max slew, max capacitance, max fanout, and long wires via `repair_design`, (2) fixing setup and hold timing violations via `repair_timing`, and (3) recovering power by downsizing gates with positive slack via `recover_power`. The Resizer operates on a placed or partially-placed design and relies on parasitic estimation or extraction for accurate timing analysis.

For information about other optimization stages, see Clock Tree Synthesis [4.3](#4.3), Global Placement [4.2.1](#4.2.1), and Detailed Placement [4.2.2](#4.2.2).

## Architecture and Core Components

The Resizer system is organized around a central `Resizer` class that coordinates multiple specialized repair engines. Each repair engine implements specific optimization algorithms targeting different design objectives.

```mermaid
graph TB
    subgraph "Resizer Core"
        RESIZER[Resizer<br/>rsz::Resizer<br/>Main orchestrator]
    end
    
    subgraph "Repair Engines"
        REPAIR_DESIGN[RepairDesign<br/>rsz::RepairDesign<br/>DRV fixing]
        REPAIR_SETUP[RepairSetup<br/>rsz::RepairSetup<br/>Setup timing]
        REPAIR_HOLD[RepairHold<br/>rsz::RepairHold<br/>Hold timing]
        RECOVER_POWER[RecoverPower<br/>rsz::RecoverPower<br/>Power recovery]
        REBUFFER[Rebuffer<br/>rsz::Rebuffer<br/>Full rebuffering]
    end
    
    subgraph "Optimization Moves"
        BUFFER_MOVE[BufferMove<br/>Insert buffers]
        SIZE_UP[SizeUpMove<br/>Upsize gates]
        SIZE_DOWN[SizeDownMove<br/>Downsize gates]
        CLONE_MOVE[CloneMove<br/>Clone drivers]
        SWAP_PINS[SwapPinsMove<br/>Swap equivalent pins]
        UNBUFFER[UnbufferMove<br/>Remove buffers]
        VT_SWAP[VTSwapSpeedMove<br/>VT swapping]
        SPLIT_LOAD[SplitLoadMove<br/>Split high fanout]
    end
    
    subgraph "Data Layer"
        ODB[("OpenDB<br/>odb::dbDatabase<br/>Physical design")]
        STA[("OpenSTA<br/>sta::dbSta<br/>Timing analysis")]
        DBNET[dbNetwork<br/>ODB-STA adapter]
    end
    
    subgraph "Supporting Services"
        STT[SteinerTreeBuilder<br/>stt::SteinerTreeBuilder<br/>Wirelength estimation]
        EST[EstimateParasitics<br/>est::EstimateParasitics<br/>RC estimation]
        OPENDP[Opendp<br/>dpl::Opendp<br/>Legalization]
        GRT[GlobalRouter<br/>grt::GlobalRouter<br/>Routing info]
    end
    
    RESIZER --> REPAIR_DESIGN
    RESIZER --> REPAIR_SETUP
    RESIZER --> REPAIR_HOLD
    RESIZER --> RECOVER_POWER
    RESIZER --> REBUFFER
    
    REPAIR_DESIGN --> BUFFER_MOVE
    REPAIR_DESIGN --> SIZE_UP
    
    REPAIR_SETUP --> BUFFER_MOVE
    REPAIR_SETUP --> SIZE_UP
    REPAIR_SETUP --> SIZE_DOWN
    REPAIR_SETUP --> CLONE_MOVE
    REPAIR_SETUP --> SWAP_PINS
    REPAIR_SETUP --> UNBUFFER
    REPAIR_SETUP --> VT_SWAP
    REPAIR_SETUP --> SPLIT_LOAD
    
    REPAIR_HOLD --> BUFFER_MOVE
    RECOVER_POWER --> SIZE_DOWN
    
    RESIZER --> ODB
    RESIZER --> STA
    RESIZER --> DBNET
    RESIZER --> STT
    RESIZER --> EST
    RESIZER --> OPENDP
    RESIZER --> GRT
    
    ODB <--> DBNET
    STA <--> DBNET
    
    style RESIZER fill:#e1f5ff,stroke:#333,stroke-width:4px
    style ODB fill:#fff4e1,stroke:#333,stroke-width:3px
    style STA fill:#ffe1f5,stroke:#333,stroke-width:3px
```

**Resizer Architecture**: The central `Resizer` class coordinates specialized repair engines, each implementing different optimization strategies. All engines share access to OpenDB for physical design data and OpenSTA for timing analysis.

Sources: [src/rsz/include/rsz/Resizer.hh:1-851](), [src/rsz/src/Resizer.cc:146-185]()

### Core Classes and Responsibilities

| Class | File | Purpose |
|-------|------|---------|
| `Resizer` | [src/rsz/include/rsz/Resizer.hh:222-851]() | Main orchestrator, manages buffer/gate libraries, coordinates all repair operations |
| `RepairDesign` | [src/rsz/src/RepairDesign.hh:52-223]() | Fixes max slew, max cap, max fanout, long wire violations |
| `RepairSetup` | [src/rsz/src/RepairSetup.hh:90-172]() | Repairs setup timing violations using multiple optimization moves |
| `RepairHold` | [src/rsz/src/RepairHold.hh:39-124]() | Inserts delay buffers to fix hold timing violations |
| `RecoverPower` | [src/rsz/src/RecoverPower.hh:48-129]() | Downsizes gates on non-critical paths to reduce power |
| `Rebuffer` | [src/rsz/src/Rebuffer.hh:45-188]() | Full net rebuffering using dynamic programming |
| `BufferedNet` | [src/rsz/src/BufferedNet.hh:122-274]() | Tree representation for buffering algorithms |

Sources: [src/rsz/include/rsz/Resizer.hh:222-232](), [src/rsz/src/RepairDesign.hh:52](), [src/rsz/src/RepairSetup.hh:90](), [src/rsz/src/RepairHold.hh:39](), [src/rsz/src/RecoverPower.hh:48](), [src/rsz/src/Rebuffer.hh:45]()

## Main Operations

The Resizer provides four main user-facing operations, each addressing different design optimization goals. These operations are typically invoked in sequence during the physical design flow.

### repair_design

The `repair_design` command fixes design rule violations including max slew, max capacitance, max fanout, and excessive wire length. It operates in two phases: an optional early sizing round that uses aggressive buffering and gate sizing, followed by a DRV repair pass that fixes violations from outputs to inputs.

```mermaid
graph TB
    START[repair_design<br/>invoked]
    INIT[Initialize<br/>RepairDesign::init]
    EARLY{Pre-placement<br/>sizing enabled?}
    EARLY_SIZE[Early Sizing Round<br/>performEarlySizingRound]
    ANNOTATE[Annotate slews<br/>on load pins]
    ITERATE[Iterate drivers<br/>level order reverse]
    CHECK_DRV[Check DRV violations<br/>repairDriver]
    SLEW{Max slew<br/>violation?}
    CAP{Max cap<br/>violation?}
    FANOUT{Max fanout<br/>violation?}
    LENGTH{Wire length<br/>violation?}
    RESIZE[Resize driver<br/>resizeToTargetSlew]
    BUFFER_NET[Buffer net<br/>repairNet]
    BUFFER_INSERT[Insert buffers<br/>makeBufferedNet]
    UPDATE[Update parasitics<br/>estimate_parasitics]
    DONE[Done]
    
    START --> INIT
    INIT --> EARLY
    EARLY -->|Yes| EARLY_SIZE
    EARLY -->|No| ANNOTATE
    EARLY_SIZE --> ANNOTATE
    ANNOTATE --> ITERATE
    ITERATE --> CHECK_DRV
    CHECK_DRV --> SLEW
    SLEW -->|Yes| RESIZE
    SLEW -->|No| CAP
    CAP -->|Yes| BUFFER_NET
    CAP -->|No| FANOUT
    FANOUT -->|Yes| BUFFER_NET
    FANOUT -->|No| LENGTH
    LENGTH -->|Yes| BUFFER_NET
    LENGTH -->|No| ITERATE
    RESIZE --> UPDATE
    BUFFER_NET --> BUFFER_INSERT
    BUFFER_INSERT --> UPDATE
    UPDATE --> ITERATE
    ITERATE -->|All done| DONE
```

**repair_design Flow**: The algorithm processes drivers in reverse level order, checking for DRV violations at each driver and applying resizing or buffering as needed.

The early sizing round performs gain-based buffering where fanout exceeds limits and resizes gates to normalize slews:

```mermaid
graph LR
    DRIVER[Driver pin]
    MEASURE[Measure fanout<br/>and load cap]
    GAIN{Fanout ><br/>max_fanout or<br/>cap > gain*cin?}
    GROUP[Group loads<br/>by required time]
    SELECT_BUF[Select buffer size<br/>for each group]
    INSERT_BUFS[Insert buffers]
    RESIZE_DRV[Resize driver<br/>to cap ratio]
    DONE[Done]
    
    DRIVER --> MEASURE
    MEASURE --> GAIN
    GAIN -->|Yes| GROUP
    GAIN -->|No| RESIZE_DRV
    GROUP --> SELECT_BUF
    SELECT_BUF --> INSERT_BUFS
    INSERT_BUFS --> RESIZE_DRV
    RESIZE_DRV --> DONE
```

**Early Sizing Flow**: Gain buffering reduces fanout and load capacitance, while cap-ratio resizing normalizes driver slews.

Key implementation details:
- Buffer sizes are pre-filtered using `findFastBuffers()` to select a subset of library buffers that are Pareto-optimal for delay vs. area [src/rsz/src/Resizer.cc:678-731]()
- Wire RC factors are computed from library slew thresholds to estimate slew from RC delay [src/rsz/src/RepairDesign.cc:100-143]()
- Buffering uses Steiner tree estimation to determine buffer locations [src/rsz/src/RepairDesign.cc:656-875]()

Sources: [src/rsz/src/RepairDesign.cc:145-439](), [src/rsz/src/RepairDesign.cc:177-288](), [src/rsz/src/Resizer.cc:678-731]()

### repair_timing

The `repair_timing` command optimizes setup and hold timing. Setup repair iterates through violating endpoints in slack order, applying a sequence of optimization moves to each critical path. Hold repair inserts delay buffers on paths with hold violations.

```mermaid
graph TB
    START[repair_timing<br/>invoked]
    SETUP{-setup<br/>flag?}
    HOLD{-hold<br/>flag?}
    POWER{-recover_power<br/>specified?}
    
    SETUP_REPAIR[RepairSetup::repairSetup]
    SORT_ENDS[Sort endpoints<br/>by slack]
    SELECT_ENDS[Select worst<br/>repair_tns percent]
    ITER_END[For each endpoint]
    ITER_PASS[For each pass<br/>max_passes]
    
    GET_PATH[Get worst slack path<br/>sta_->vertexWorstSlackPath]
    EXPAND[Expand path<br/>PathExpanded]
    APPLY_MOVES[Apply move sequence<br/>repairPath]
    
    EVAL_SLACK[Evaluate new slack]
    BETTER{Slack<br/>improved?}
    CHECKPOINT[Save checkpoint<br/>journalEnd]
    RESTORE[Restore checkpoint<br/>journalRestore]
    
    HOLD_REPAIR[RepairHold::repairHold]
    FIND_BUFFER[Find hold buffer<br/>findHoldBuffer]
    ITER_HOLD[For each hold path]
    INSERT_DELAY[Insert delay buffers<br/>makeDelayBuffer]
    
    POWER_RECOVER[RecoverPower::recoverPower]
    
    START --> SETUP
    START --> HOLD
    START --> POWER
    
    SETUP -->|Yes| SETUP_REPAIR
    POWER -->|Yes| POWER_RECOVER
    HOLD -->|Yes| HOLD_REPAIR
    
    SETUP_REPAIR --> SORT_ENDS
    SORT_ENDS --> SELECT_ENDS
    SELECT_ENDS --> ITER_END
    ITER_END --> ITER_PASS
    ITER_PASS --> GET_PATH
    GET_PATH --> EXPAND
    EXPAND --> APPLY_MOVES
    APPLY_MOVES --> EVAL_SLACK
    EVAL_SLACK --> BETTER
    BETTER -->|Yes| CHECKPOINT
    BETTER -->|No| RESTORE
    CHECKPOINT --> ITER_PASS
    RESTORE --> ITER_PASS
    
    HOLD_REPAIR --> FIND_BUFFER
    FIND_BUFFER --> ITER_HOLD
    ITER_HOLD --> INSERT_DELAY
```

**repair_timing Flow**: Setup repair processes endpoints in slack order, applying optimization moves iteratively. Hold repair inserts delay buffers on violating paths.

The setup repair move sequence is configurable via the `-sequence` parameter or defaults to:
1. `UnbufferMove` - Remove unnecessary buffers
2. `VTSwapSpeedMove` - Swap to faster VT (if multiple VTs available)
3. `SizeUpMove` - Upsize gates
4. `SwapPinsMove` - Swap equivalent pins
5. `BufferMove` - Insert buffers
6. `CloneMove` - Clone high-fanout drivers
7. `SplitLoadMove` - Split loads with buffers

Each move type evaluates potential transformations and applies those that improve slack:

```mermaid
graph LR
    PATH[Critical path]
    ITER[Iterate path pins<br/>reverse order]
    PIN[Current pin]
    
    UNBUF{Can remove<br/>buffer?}
    VTSWAP{Can swap<br/>VT?}
    SIZEUP{Can upsize<br/>gate?}
    SWAP{Can swap<br/>pins?}
    BUFFER{Can insert<br/>buffer?}
    CLONE{Can clone<br/>driver?}
    SPLIT{High fanout<br/>to split?}
    
    APPLY[Apply best move]
    EVAL[Evaluate slack<br/>improvement]
    NEXT[Next pin]
    
    PATH --> ITER
    ITER --> PIN
    PIN --> UNBUF
    UNBUF -->|Try| VTSWAP
    VTSWAP -->|Try| SIZEUP
    SIZEUP -->|Try| SWAP
    SWAP -->|Try| BUFFER
    BUFFER -->|Try| CLONE
    CLONE -->|Try| SPLIT
    SPLIT --> APPLY
    APPLY --> EVAL
    EVAL --> NEXT
    NEXT --> ITER
```

**Move Sequence Evaluation**: Each move type is evaluated at each path pin, and the best improvement is applied.

Sources: [src/rsz/src/RepairSetup.cc:88-574](), [src/rsz/src/RepairSetup.cc:113-194](), [src/rsz/src/RepairHold.cc:67-109]()

### Optimization Move Types

Each optimization move is implemented as a class deriving from `BaseMove`, providing a consistent interface for evaluation and application. The move system supports journaling for backtracking when moves worsen timing.

| Move Type | Implementation | Purpose |
|-----------|---------------|---------|
| `BufferMove` | [src/rsz/src/BufferMove.cc]() | Insert buffers to reduce load, split fanout, or reduce wire delay |
| `SizeUpMove` | [src/rsz/src/SizeUpMove.cc]() | Increase gate drive strength to improve timing |
| `SizeDownMove` | [src/rsz/src/SizeDownMove.cc]() | Decrease gate size to save power/area |
| `CloneMove` | [src/rsz/src/CloneMove.cc]() | Duplicate high-fanout drivers to reduce load per driver |
| `SwapPinsMove` | [src/rsz/src/SwapPinsMove.cc]() | Swap equivalent input pins to balance input slews |
| `UnbufferMove` | [src/rsz/src/UnbufferMove.cc]() | Remove buffers that don't improve timing |
| `VTSwapSpeedMove` | [src/rsz/src/VTSwapMove.cc]() | Swap cell VT for speed vs. leakage tradeoff |
| `SplitLoadMove` | [src/rsz/src/SplitLoadMove.cc]() | Insert buffer to split high-fanout loads |
| `SizeUpMatchMove` | [src/rsz/src/SizeUpMove.cc]() | Upsize to match drive vs. previous stage |

Sources: [src/rsz/include/rsz/Resizer.hh:134-146](), [src/rsz/src/RepairSetup.cc:113-194]()

### recover_power

The `recover_power` command downsizes gates on non-critical paths to reduce leakage power. It processes endpoints with positive slack in decreasing slack order, attempting to downsize gates along each path while maintaining timing closure.

```mermaid
graph TB
    START[recover_power<br/>invoked]
    INIT[RecoverPower::init]
    COLLECT[Collect endpoints<br/>with slack > margin]
    SORT[Sort by slack<br/>descending]
    SELECT[Select top<br/>recover_power_percent]
    ITER[For each endpoint]
    JOURNAL_BEGIN[Begin journal<br/>checkpoint]
    GET_PATH[Get path to endpoint]
    EXPAND[Expand path]
    ITER_PIN[For each pin on path]
    TRY_DOWN[Try downsize<br/>downsizeDrvr]
    EVAL{Slack still<br/>positive?}
    KEEP[Keep changes<br/>journalEnd]
    REVERT[Revert changes<br/>journalRestore]
    NEXT_END[Next endpoint]
    DONE[Done]
    
    START --> INIT
    INIT --> COLLECT
    COLLECT --> SORT
    SORT --> SELECT
    SELECT --> ITER
    ITER --> JOURNAL_BEGIN
    JOURNAL_BEGIN --> GET_PATH
    GET_PATH --> EXPAND
    EXPAND --> ITER_PIN
    ITER_PIN --> TRY_DOWN
    TRY_DOWN --> EVAL
    EVAL -->|Yes| KEEP
    EVAL -->|No| REVERT
    KEEP --> ITER_PIN
    REVERT --> NEXT_END
    ITER_PIN -->|More pins| ITER_PIN
    ITER_PIN -->|Done| NEXT_END
    NEXT_END --> ITER
    ITER -->|Done| DONE
```

**recover_power Flow**: Power recovery downsizes gates on paths with positive slack, using journaling to revert changes that violate timing.

Sources: [src/rsz/src/RecoverPower.cc:60-293]()

## Gate Sizing and Buffer Selection

The Resizer maintains curated lists of library cells suitable for sizing and buffering. These lists are filtered to remove cells that are Pareto-dominated or unlikely to be useful.

### Buffer Library Management

The buffer selection process filters the full library to identify a small set of fast buffers:

```mermaid
graph TB
    START[findBuffers]
    ALL_BUFS[Get all library buffers<br/>getBufferList]
    FILTER_FP{Multiple<br/>footprints?}
    SELECT_FP[Select dominant footprint<br/>ratio > 0.5]
    FILTER_VT{Multiple<br/>VT types?}
    SELECT_VT[Select 2nd leakiest VT<br/>sorted_vt_categories]
    FILTER_SITE{Multiple<br/>sites?}
    SELECT_SITES[Select 2 dominant sites]
    
    BUCKETS[Divide into 5 buckets<br/>by drive resistance]
    SELECT_BEST[Select 2 best per bucket<br/>min drive_res * input_cap]
    MATCH_SITE[Match site requirements]
    
    FINAL[Final buffer list<br/>buffer_cells_]
    
    FAST_FILTER[findFastBuffers<br/>Pareto filter]
    COMPARE[Compare buffer pairs<br/>bufferSizeOutmatched]
    TEST_LOADS[Test at cap load points]
    ELIMINATE[Eliminate dominated buffers]
    FAST_LIST[Fast buffer list<br/>buffer_fast_sizes_]
    
    START --> ALL_BUFS
    ALL_BUFS --> FILTER_FP
    FILTER_FP -->|Yes| SELECT_FP
    FILTER_FP -->|No| FILTER_VT
    SELECT_FP --> FILTER_VT
    FILTER_VT -->|Yes| SELECT_VT
    FILTER_VT -->|No| FILTER_SITE
    SELECT_VT --> FILTER_SITE
    FILTER_SITE -->|Yes| SELECT_SITES
    FILTER_SITE -->|No| BUCKETS
    SELECT_SITES --> BUCKETS
    BUCKETS --> SELECT_BEST
    SELECT_BEST --> MATCH_SITE
    MATCH_SITE --> FINAL
    
    FINAL -.-> FAST_FILTER
    FAST_FILTER --> COMPARE
    COMPARE --> TEST_LOADS
    TEST_LOADS --> ELIMINATE
    ELIMINATE --> FAST_LIST
```

**Buffer Selection Process**: Buffers are filtered by footprint, VT, and site, then bucketed by drive strength. Fast buffers are further Pareto-filtered for timing vs. area.

The `findBuffers()` method implements the main filtering logic:
- Analyzes library cells to identify dominant footprints, VT types, and sites [src/rsz/src/Resizer.cc:786-848]()
- Divides buffers into 5 drive strength buckets and selects 2 best per bucket [src/rsz/src/Resizer.cc:882-947]()
- Typical result: ~10 buffers from potentially hundreds in the library

The `findFastBuffers()` method performs Pareto filtering:
- Compares each buffer pair across multiple capacitive load points [src/rsz/src/Resizer.cc:620-676]()
- Eliminates buffers that are strictly dominated (slower at all loads) [src/rsz/src/Resizer.cc:696-723]()
- Accounts for input cap penalty when comparing buffers

Sources: [src/rsz/src/Resizer.cc:786-965](), [src/rsz/src/Resizer.cc:620-731]()

### Gate Sizing Algorithms

Gate sizing uses two primary approaches: target slew sizing and cap ratio sizing.

**Target Slew Sizing** (`resizeToTargetSlew`): Used during `repair_design` DRV fixing, this algorithm resizes a gate to achieve a target output slew. The target slew is computed from the buffer library and represents the slew that a buffer would achieve when driving a load equal to 10× its input capacitance [src/rsz/src/Resizer.cc:1-78]().

**Cap Ratio Sizing** (`resizeToCapRatio`): Used during early sizing, this algorithm sizes a gate based on the ratio of load capacitance to input capacitance. The default ratio is 4.0 for gates and 9.0 for buffers [src/rsz/include/rsz/Resizer.hh:806-809]().

Both algorithms use `getSwappableCells()` to find alternative cell sizes:

```mermaid
graph TB
    CURRENT[Current cell]
    CACHE{In cache?}
    RETURN_CACHE[Return cached list]
    
    ANALYZE[Analyze cell properties<br/>VT, site, footprint]
    ITERATE[Iterate library cells]
    CHECK{Same function<br/>and allowed?}
    
    VT{Keep VT?}
    MATCH_VT{VT matches?}
    SITE{Keep site?}
    MATCH_SITE{Site matches?}
    FP{Match footprint?}
    MATCH_FP{Footprint matches?}
    
    AREA{Area within<br/>limits?}
    LEAK{Leakage within<br/>limits?}
    
    ADD[Add to candidate list]
    SORT[Sort by drive resistance<br/>descending]
    CACHE_RESULT[Cache result]
    RETURN[Return list]
    
    CURRENT --> CACHE
    CACHE -->|Yes| RETURN_CACHE
    CACHE -->|No| ANALYZE
    ANALYZE --> ITERATE
    ITERATE --> CHECK
    CHECK -->|Yes| VT
    CHECK -->|No| ITERATE
    VT -->|Yes| MATCH_VT
    VT -->|No| SITE
    MATCH_VT -->|Yes| SITE
    MATCH_VT -->|No| ITERATE
    SITE -->|Yes| MATCH_SITE
    SITE -->|No| FP
    MATCH_SITE -->|Yes| FP
    MATCH_SITE -->|No| ITERATE
    FP -->|Yes| MATCH_FP
    FP -->|No| AREA
    MATCH_FP -->|Yes| AREA
    MATCH_FP -->|No| ITERATE
    AREA -->|Yes| LEAK
    AREA -->|No| ITERATE
    LEAK -->|Yes| ADD
    LEAK -->|No| ITERATE
    ADD --> ITERATE
    ITERATE -->|Done| SORT
    SORT --> CACHE_RESULT
    CACHE_RESULT --> RETURN
```

**Swappable Cell Selection**: The algorithm filters library cells by function, VT, site, footprint, area, and leakage constraints, caching results for reuse.

Sizing constraints:
- `sizing_area_limit_` - default 4.0×, limits single move area increase [src/rsz/include/rsz/Resizer.hh:797-798]()
- `sizing_leakage_limit_` - default 4.0×, limits single move leakage increase [src/rsz/include/rsz/Resizer.hh:798-799]()
- `sizing_keep_site_` - when true, requires same site (row height) [src/rsz/include/rsz/Resizer.hh:801]()
- `sizing_keep_vt_` - when true, requires same VT type [src/rsz/include/rsz/Resizer.hh:802]()

Sources: [src/rsz/src/Resizer.cc:1-78](), [src/rsz/include/rsz/Resizer.hh:797-809]()

## Buffering Algorithms

The Resizer implements several buffering strategies depending on the context and optimization goal.

### Net Buffering for DRV Repair

During `repair_design`, nets requiring buffering are processed using `makeBufferedNet()`, which creates a `BufferedNet` tree structure representing the routing topology with potential buffer insertion points:

```mermaid
graph TB
    NET[Net requiring buffering]
    MODE{Use global<br/>routing?}
    GROUTE[makeBufferedNetGroute<br/>Use GR guides]
    STEINER[makeBufferedNetSteiner<br/>Build Steiner tree]
    
    TREE[BufferedNet tree<br/>wire/via/junction/load]
    EVAL[Evaluate buffering<br/>repairNet]
    
    RECURSE[Recursively process tree]
    JUNCTION{Node type?}
    LOAD[Load pin<br/>return cap/fanout]
    WIRE[Wire segment<br/>add RC delay]
    VIA[Layer transition<br/>add via RC]
    JUNC[Junction point<br/>merge branches]
    
    CHECK_SLEW{Load slew<br/>violation?}
    CHECK_LENGTH{Wire too<br/>long?}
    INSERT_BUF[Insert buffer<br/>split wire]
    
    DONE[Commit changes]
    
    NET --> MODE
    MODE -->|GR available| GROUTE
    MODE -->|No GR| STEINER
    GROUTE --> TREE
    STEINER --> TREE
    TREE --> EVAL
    EVAL --> RECURSE
    RECURSE --> JUNCTION
    JUNCTION -->|Load| LOAD
    JUNCTION -->|Wire| WIRE
    JUNCTION -->|Via| VIA
    JUNCTION -->|Junction| JUNC
    WIRE --> CHECK_SLEW
    CHECK_SLEW -->|Yes| INSERT_BUF
    CHECK_SLEW -->|No| CHECK_LENGTH
    CHECK_LENGTH -->|Yes| INSERT_BUF
    CHECK_LENGTH -->|No| RECURSE
    INSERT_BUF --> RECURSE
    LOAD --> DONE
    VIA --> RECURSE
    JUNC --> RECURSE
```

**Buffering Tree Construction**: Nets are represented as trees with wire, via, junction, and load nodes. Buffers are inserted where slew or length violations occur.

The `BufferedNet` class hierarchy:

| Type | Purpose | Fields |
|------|---------|--------|
| `load` | Sink load pin | `load_pin_`, `cap_`, `fanout_`, `max_load_slew_` |
| `wire` | Wire segment with RC | `length_`, `layer_`, `ref_` (downstream) |
| `via` | Layer transition | `from_layer_`, `to_layer_`, `ref_` |
| `junction` | Steiner point | `ref_`, `ref2_` (two branches) |
| `buffer` | Inserted buffer | `buffer_cell_`, `ref_` (downstream) |

Sources: [src/rsz/src/BufferedNet.hh:109-274](), [src/rsz/src/BufferedNet.cc:1-1052](), [src/rsz/src/RepairDesign.cc:879-1399]()

### Full Net Rebuffering

The `Rebuffer` class implements a more sophisticated buffering algorithm that performs full net rebuffering using dynamic programming. This is used during `repair_timing` via the `BufferMove` when more aggressive optimization is needed.

The algorithm:
1. Strips existing buffers from the net using `stripTreeBuffers()` [src/rsz/src/Rebuffer.cc:161-199]()
2. Rebuilds Steiner tree using `resteiner()` [src/rsz/src/Rebuffer.cc:201-233]()
3. Annotates load slacks on the tree [src/rsz/src/Rebuffer.cc:104-159]()
4. Performs bottom-up dynamic programming to find optimal buffering [src/rsz/src/Rebuffer.cc:430-1085]()

At each junction, the algorithm considers multiple options:
- No buffering (pass load through)
- Insert buffer of various sizes
- Multiple buffers in sequence

Sources: [src/rsz/src/Rebuffer.cc:1-1341](), [src/rsz/src/Rebuffer.hh:45-188]()

## Integration with OpenDB and OpenSTA

The Resizer operates at the intersection of physical design (OpenDB) and timing analysis (OpenSTA), requiring careful coordination between both domains.

```mermaid
graph TB
    subgraph "Resizer Operations"
        RSZ[Resizer<br/>Orchestration]
        REPAIR[Repair operations<br/>modify design]
    end
    
    subgraph "OpenDB Domain"
        BLOCK[dbBlock<br/>Physical design]
        INST[dbInst<br/>Instances]
        NET[dbNet<br/>Nets]
        ITERM[dbITerm<br/>Instance pins]
        MASTER[dbMaster<br/>Cell library]
        GEO[Geometry<br/>Placement/routing]
    end
    
    subgraph "OpenSTA Domain"
        GRAPH[Timing graph<br/>sta::Graph]
        VERTEX[Vertex<br/>Pin timing]
        EDGE[Edge<br/>Arc timing]
        LIBERTY[Liberty<br/>Cell models]
        PARASITIC[Parasitics<br/>RC networks]
        SEARCH[Search<br/>Path analysis]
    end
    
    subgraph "Adapter Layer"
        DBNET[dbNetwork<br/>Network adapter]
        OBSERVER[Observer callbacks<br/>Sync changes]
    end
    
    subgraph "Parasitic Estimation"
        EST[EstimateParasitics<br/>RC estimation]
        STEINER[SteinerTreeBuilder<br/>Wire estimation]
        GR[GlobalRouter<br/>Routing guides]
    end
    
    RSZ --> REPAIR
    REPAIR --> BLOCK
    REPAIR --> GRAPH
    
    BLOCK --> INST
    BLOCK --> NET
    INST --> ITERM
    INST --> MASTER
    INST --> GEO
    NET --> ITERM
    
    GRAPH --> VERTEX
    GRAPH --> EDGE
    VERTEX --> LIBERTY
    EDGE --> PARASITIC
    GRAPH --> SEARCH
    
    DBNET --> BLOCK
    DBNET --> GRAPH
    RSZ --> DBNET
    
    REPAIR -.->|triggers| OBSERVER
    OBSERVER -.->|updates| GRAPH
    
    RSZ --> EST
    EST --> STEINER
    EST --> GR
    EST --> PARASITIC
    
    style RSZ fill:#e1f5ff,stroke:#333,stroke-width:3px
    style DBNET fill:#e1e1ff,stroke:#333,stroke-width:3px
    style BLOCK fill:#fff4e1,stroke:#333,stroke-width:2px
    style GRAPH fill:#ffe1f5,stroke:#333,stroke-width:2px
```

**OpenDB and OpenSTA Integration**: The Resizer modifies both physical design (OpenDB) and timing graph (OpenSTA) through the `dbNetwork` adapter and observer callbacks.

### Key Integration Points

**Design Modification Flow**:
1. Resizer identifies optimization opportunity from timing analysis (OpenSTA)
2. Modifies physical design through OpenDB API (swap master, create instance, etc.)
3. `dbNetwork` adapter propagates change to timing graph
4. Observer callbacks (`OdbCallBack`) update affected graph nodes [src/rsz/src/Resizer.cc:166-168]()
5. Incremental timing update via `estimate_parasitics_->updateParasitics()` [src/rsz/src/RepairDesign.cc:391-392]()

**Instance Replacement** (`replaceCell`):
- Swaps cell master using `db_inst->swapMaster(new_master)` [src/rsz/src/Resizer.cc:1-78]()
- Preserves placement and connectivity
- Automatically updates timing graph through observer

**Buffer Insertion** (`makeBuffer`):
- Creates new instance with `makeInstance()` [src/rsz/src/Resizer.cc:1-78]()
- Connects to net via `sta::connect()`
- Places at specified location
- Triggers parasitic re-estimation

**Journaling for Backtracking**:
- `journalBegin()` saves checkpoint before modifications [src/rsz/src/Resizer.cc:1-78]()
- `journalEnd()` commits changes
- `journalRestore()` reverts to checkpoint if timing worsens [src/rsz/src/RepairSetup.cc:327-335]()

Sources: [src/rsz/src/Resizer.cc:146-185](), [src/rsz/include/rsz/Resizer.hh:793](), [src/rsz/src/RepairSetup.cc:307-453]()

### Parasitic Estimation

The Resizer relies on parasitic estimation for accurate timing. The `EstimateParasitics` service provides RC values based on design stage:

```mermaid
graph LR
    STAGE{Parasitic<br/>source?}
    GLOBAL[Global placement<br/>estimate_parasitics -placement]
    PLACED[Placed design<br/>estimate_parasitics -placement]
    ROUTED[Routed design<br/>estimate_parasitics -global_routing]
    DETAILED[Detailed routing<br/>extract via RCX]
    
    WIRE_RC[Wire RC per unit<br/>from tech LEF]
    STEINER[Steiner tree<br/>wirelength]
    GR_GUIDES[Global routing<br/>guide lengths]
    SPEF[SPEF parasitics<br/>from extraction]
    
    UPDATE[Update parasitics<br/>incremental]
    STA_TIMING[STA timing update<br/>findDelays/findRequireds]
    
    STAGE -->|Pre-placement| GLOBAL
    STAGE -->|Post-placement| PLACED
    STAGE -->|Post-GR| ROUTED
    STAGE -->|Post-DR| DETAILED
    
    GLOBAL --> WIRE_RC
    GLOBAL --> STEINER
    PLACED --> WIRE_RC
    PLACED --> STEINER
    ROUTED --> WIRE_RC
    ROUTED --> GR_GUIDES
    DETAILED --> SPEF
    
    WIRE_RC --> UPDATE
    STEINER --> UPDATE
    GR_GUIDES --> UPDATE
    SPEF --> UPDATE
    
    UPDATE --> STA_TIMING
```

**Parasitic Estimation Flow**: Different estimation methods are used depending on design stage, from Steiner-based estimation pre-placement to extracted parasitics post-routing.

The `IncrementalParasiticsGuard` RAII wrapper ensures parasitic updates occur automatically after modifications [src/rsz/src/RepairDesign.cc:388-419]().

Sources: [src/rsz/src/RepairDesign.cc:82-98](), [src/rsz/src/RepairSetup.cc:84-86]()

## Configuration and Constraints

The Resizer respects various constraints and configuration settings that control its behavior.

### Liberty Cell Constraints

**Don't Use Cells**: Cells marked as don't-use are excluded from sizing/buffering:
- Set via `set_dont_use` Tcl command [src/rsz/src/Resizer.tcl:26-52]()
- Checked in `dontUse()` method [src/rsz/include/rsz/Resizer.hh:245]()
- Copied from Liberty `dont_use` attribute during initialization

**Don't Touch Instances/Nets**: Marked instances and nets are not modified:
- Set via `set_dont_touch` Tcl command [src/rsz/src/Resizer.tcl:54-77]()
- Stored in OpenDB properties
- Checked before all modifications

### Sizing Constraints

| Property | Default | Purpose | Storage |
|----------|---------|---------|---------|
| `limit_sizing_area` | 4.0 | Max area increase per move | `dbDoubleProperty` on block |
| `limit_sizing_leakage` | 4.0 | Max leakage increase per move | `dbDoubleProperty` on block |
| `keep_sizing_site` | false | Require same row height | `dbBoolProperty` on block |
| `keep_sizing_vt` | false | Require same VT type | `dbBoolProperty` on block |
| `early_sizing_cap_ratio` | 4.0 | Cap ratio for early sizing | `dbDoubleProperty` on block |
| `early_buffer_sizing_cap_ratio` | 9.0 | Cap ratio for buffer sizing | `dbDoubleProperty` on block |

These properties are persisted in the OpenDB database and retrieved in `initBlock()` [src/rsz/src/Resizer.cc:270-381]().

### Utilization Limits

The `-max_utilization` parameter limits total design area:
```cpp
max_area_ = max_utilization * coreArea()
```

Operations stop with an error if utilization exceeds this limit [src/rsz/src/Resizer.cc:206-209]().

Sources: [src/rsz/src/Resizer.cc:270-381](), [src/rsz/src/Resizer.tcl:1-673](), [src/rsz/include/rsz/Resizer.hh:797-809]()

## VT (Voltage Threshold) Analysis and Swapping

When the technology library contains cells with multiple VT flavors (HVT, RVT, LVT, SLVT), the Resizer can swap between them to optimize speed vs. power tradeoffs.

### VT Library Analysis

During initialization, the Resizer analyzes the library to categorize cells by VT type:

```mermaid
graph TB
    INIT[postReadLiberty]
    ITERATE[Iterate library cells]
    EXTRACT[Extract VT info<br/>cellVTType]
    
    PARSE_NAME[Parse cell name]
    HASH_NAME[Hash underscore-separated<br/>tokens except size]
    VT_INDEX[Assign VT index<br/>vt_hash_map_]
    
    COMPUTE_LEAK[Get cell leakage<br/>cellLeakage]
    ACCUM[Accumulate stats<br/>VTLeakageStats]
    
    SORT[Sort VT categories<br/>by average leakage]
    STORE[Store sorted list<br/>sorted_vt_categories]
    
    SELECT_BUFFER{Selecting<br/>buffers?}
    PICK_VT[Pick 2nd leakiest VT<br/>for buffer list]
    
    INIT --> ITERATE
    ITERATE --> EXTRACT
    EXTRACT --> PARSE_NAME
    PARSE_NAME --> HASH_NAME
    HASH_NAME --> VT_INDEX
    VT_INDEX --> COMPUTE_LEAK
    COMPUTE_LEAK --> ACCUM
    ACCUM --> ITERATE
    ITERATE -->|Done| SORT
    SORT --> STORE
    STORE --> SELECT_BUFFER
    SELECT_BUFFER --> PICK_VT
```

**VT Analysis Process**: Cell names are parsed to extract VT type, cells are categorized and sorted by leakage, enabling VT-aware optimization.

The VT extraction heuristic:
1. Tokenize cell name by underscores
2. Skip last token (size indicator like `_1`, `_2`, `_4`)
3. Hash remaining tokens to create VT identifier [src/rsz/src/Resizer.cc:1-78]()
4. Assign unique integer index to each hash
5. Track leakage statistics per VT category

Example: `BUF_X4_RVT` and `BUF_X8_RVT` both map to VT category "BUF_RVT" (index varies by library).

### VT Swapping During Optimization

The `VTSwapSpeedMove` attempts to swap cells to faster (leakier) VT types to improve timing:

```cpp
// Get VT equivalent cells (sorted by increasing leakage)
LibertyCellSeq vt_equiv = resizer_->getVTEquivCells(cell);

// Try faster VTs (more leakage)
for (auto equiv_cell : vt_equiv) {
  if (equiv_cell == cell) continue;  // skip same cell
  if (leakage(equiv_cell) <= leakage(cell)) continue;  // only faster
  // Evaluate timing improvement...
}
```

VT swapping is used in:
- `repair_timing -setup`: Main optimization sequence [src/rsz/src/RepairSetup.cc:173-174]()
- `repair_timing -skip_crit_vt_swap`: Special pass for most critical cells [src/rsz/src/RepairSetup.cc:495-511]()

Sources: [src/rsz/src/Resizer.cc:1-78](), [src/rsz/include/rsz/Resizer.hh:189-218](), [src/rsz/src/RepairSetup.cc:173-174]()

## Command Line Interface

The Resizer exposes its functionality through Tcl commands defined in [src/rsz/src/Resizer.tcl:1-673](). Key commands:

| Command | Purpose | Key Parameters |
|---------|---------|----------------|
| `buffer_ports` | Buffer input/output ports | `-inputs`, `-outputs`, `-buffer_cell` |
| `remove_buffers` | Remove buffers | Optional instance list |
| `repair_design` | Fix DRV violations | `-max_wire_length`, `-slew_margin`, `-cap_margin`, `-pre_placement` |
| `repair_timing` | Fix timing violations | `-setup`, `-hold`, `-sequence`, `-repair_tns`, `-max_passes` |
| `repair_clock_nets` | Buffer clock nets | `-max_wire_length` |
| `repair_tie_fanout` | Replicate tie cells | `-separation`, `lib_port` |
| `set_dont_use` | Mark cells as don't use | `lib_cells` |
| `set_dont_touch` | Mark instances/nets as don't touch | `instances_nets` |

The SWIG interface file [src/rsz/src/Resizer.i:1-651]() provides the C++ to Tcl binding.

Sources: [src/rsz/src/Resizer.tcl:1-673](), [src/rsz/src/Resizer.i:1-651](), [src/rsz/README.md:1-573]()

---

