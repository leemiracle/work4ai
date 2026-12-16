<!-- source: DeepWiki mcp.deepwiki.com · repo The-OpenROAD-Project/OpenROAD · extra page Global Placement · fetched 2026-11-19 -->

# Global Placement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gpl/CMakeLists.txt](src/gpl/CMakeLists.txt)
- [src/gpl/README.md](src/gpl/README.md)
- [src/gpl/include/gpl/Replace.h](src/gpl/include/gpl/Replace.h)
- [src/gpl/src/initialPlace.cpp](src/gpl/src/initialPlace.cpp)
- [src/gpl/src/initialPlace.h](src/gpl/src/initialPlace.h)
- [src/gpl/src/nesterovBase.cpp](src/gpl/src/nesterovBase.cpp)
- [src/gpl/src/nesterovBase.h](src/gpl/src/nesterovBase.h)
- [src/gpl/src/nesterovPlace.cpp](src/gpl/src/nesterovPlace.cpp)
- [src/gpl/src/nesterovPlace.h](src/gpl/src/nesterovPlace.h)
- [src/gpl/src/placerBase.cpp](src/gpl/src/placerBase.cpp)
- [src/gpl/src/placerBase.h](src/gpl/src/placerBase.h)
- [src/gpl/src/replace.cpp](src/gpl/src/replace.cpp)
- [src/gpl/src/replace.i](src/gpl/src/replace.i)
- [src/gpl/src/replace.tcl](src/gpl/src/replace.tcl)
- [src/gpl/src/routeBase.cpp](src/gpl/src/routeBase.cpp)
- [src/gpl/src/routeBase.h](src/gpl/src/routeBase.h)
- [src/gpl/src/solver.cpp](src/gpl/src/solver.cpp)
- [src/gpl/src/solver.h](src/gpl/src/solver.h)
- [src/gpl/src/timingBase.cpp](src/gpl/src/timingBase.cpp)
- [src/gpl/src/timingBase.h](src/gpl/src/timingBase.h)

</details>



## Purpose and Scope

This document describes the **Global Placement** module (`gpl`) in OpenROAD, which implements the RePlAce algorithm for analytic global placement. Global placement determines approximate cell locations that minimize wirelength and satisfy density constraints, serving as the first phase of physical design after floorplanning and before detailed placement.

The `gpl` module uses Nesterov's nonlinear optimization method to solve electrostatic force equations, providing:
- Mixed-size placement (standard cells and macros)
- Timing-driven placement with net weighting
- Routability-driven placement with congestion-aware cell inflation
- Hierarchical placement with region constraints
- Incremental placement for ECO flows

For detailed placement and legalization, see [Detailed Placement](#4.2.2). For pin placement, see [IO Placement](#4.1.1).

---

## Architecture Overview

The global placement system consists of multiple layers: user interface, core orchestration, optimization engines, and database integration.

```mermaid
graph TB
    subgraph "User Interface"
        TCL["global_placement<br/>Tcl Command"]
        PYTHON["Replace Class<br/>Python API"]
    end
    
    subgraph "Core Orchestrator"
        REPLACE["Replace<br/>gpl::Replace<br/>Main controller"]
    end
    
    subgraph "Placement Data Structures"
        PBC["PlacerBaseCommon<br/>Instance, Pin, Net"]
        NBC["NesterovBaseCommon<br/>GCell, GPin, GNet"]
    end
    
    subgraph "Placement Engines"
        IP["InitialPlace<br/>BiCGSTAB Solver"]
        NP["NesterovPlace<br/>Nesterov Optimization"]
    end
    
    subgraph "Optimization Modules"
        TB["TimingBase<br/>Timing-Driven"]
        RB["RouteBase<br/>Routability-Driven"]
    end
    
    subgraph "Per-Region Managers"
        PB["PlacerBase<br/>Region-specific data"]
        NB["NesterovBase<br/>Region-specific bins"]
    end
    
    subgraph "Database & Analysis"
        ODB["OpenDB<br/>dbInst, dbNet"]
        STA["OpenSTA<br/>Timing Analysis"]
        GRT["GlobalRouter<br/>RUDY/FastRoute"]
        RSZ["Resizer<br/>Gate Sizing"]
    end
    
    TCL --> REPLACE
    PYTHON --> REPLACE
    
    REPLACE --> PBC
    REPLACE --> NBC
    REPLACE --> IP
    REPLACE --> NP
    REPLACE --> TB
    REPLACE --> RB
    
    PBC --> PB
    NBC --> NB
    
    IP --> PB
    NP --> NB
    NP --> TB
    NP --> RB
    
    TB --> RSZ
    TB --> STA
    RB --> GRT
    
    PBC --> ODB
    PB --> ODB
    NB --> ODB
    
    style REPLACE fill:#e1f5ff
    style NP fill:#cce5ff
    style PBC fill:#fff4e1
    style NBC fill:#ffe1f5
```

**Sources:** [src/gpl/include/gpl/Replace.h:98-182](), [src/gpl/src/replace.cpp:34-393](), [src/gpl/src/nesterovPlace.h:34-142]()

---

## Core Data Structures

### PlacerBase Layer: Physical Instances

The `PlacerBase` layer maintains the original design representation with `Instance`, `Pin`, and `Net` objects that wrap OpenDB entities.

```mermaid
classDiagram
    class PlacerBaseCommon {
        +vector~Instance*~ placeInsts()
        +vector~Instance*~ nonPlaceInsts()
        +vector~Pin*~ getPins()
        +vector~Net*~ getNets()
        +Die& getDie()
        +dbDatabase* db()
        +Instance* dbToPb(dbInst*)
    }
    
    class Instance {
        -dbInst* inst_
        -int lx_ ly_ ux_ uy_
        -vector~Pin*~ pins_
        -bool is_macro_
        -bool is_locked_
        +bool isPlaceInstance()
        +bool isMacro()
        +int cx() cy() dx() dy()
        +void setLocation(int x, int y)
    }
    
    class Pin {
        -void* term_
        -Instance* inst_
        -Net* net_
        -int cx_ cy_
        -int offsetCx_ offsetCy_
        +bool isITerm()
        +bool isBTerm()
        +dbITerm* getDbITerm()
    }
    
    class Net {
        -dbNet* net_
        -vector~Pin*~ pins_
        -int lx_ ly_ ux_ uy_
        +int64_t getHpwl()
        +void updateBox()
    }
    
    PlacerBaseCommon --> Instance
    PlacerBaseCommon --> Pin
    PlacerBaseCommon --> Net
    Instance --> Pin
    Net --> Pin
    Pin --> Instance
    Pin --> Net
```

**Key Characteristics:**

| Class | Purpose | Database Link |
|-------|---------|---------------|
| `PlacerBaseCommon` | Central repository for all design objects | `odb::dbDatabase*` |
| `Instance` | Represents physical cell with location | `odb::dbInst*` |
| `Pin` | Cell or block pin with offset from center | `odb::dbITerm*` or `odb::dbBTerm*` |
| `Net` | Connectivity with bounding box caching | `odb::dbNet*` |

**Sources:** [src/gpl/src/placerBase.h:47-269](), [src/gpl/src/placerBase.cpp:56-628]()

---

### NesterovBase Layer: Placement Cells

The `NesterovBase` layer creates `GCell`, `GPin`, and `GNet` objects that represent placement entities during optimization. A `GCell` may contain one instance (typical) or multiple clustered instances.

```mermaid
classDiagram
    class NesterovBaseCommon {
        +vector~GCell~ gCellStor_
        +vector~GPin~ gPinStor_
        +vector~GNet~ gNetStor_
        +vector~GCell*~ nbc_gcells_
        +GCell* pbToNb(Instance*)
        +GPin* pbToNb(Pin*)
        +GNet* pbToNb(Net*)
        +void updateWireLengthForceWA(float, float)
    }
    
    class GCell {
        -vector~Instance*~ insts_
        -vector~GPin*~ gPins_
        -int lx_ ly_ ux_ uy_
        -int dLx_ dLy_ dUx_ dUy_
        -float densityScale_
        -float gradientX_ gradientY_
        +void setCenterLocation(int, int)
        +void setDensityCenterLocation(int, int)
        +void setSize(int dx, int dy)
        +bool isInstance()
        +bool isFiller()
    }
    
    class GPin {
        -vector~Pin*~ pins_
        -GCell* gCell_
        -GNet* gNet_
        -int cx_ cy_
        -int offsetCx_ offsetCy_
        -float maxExpSumX_ maxExpSumY_
        -float minExpSumX_ minExpSumY_
        +void updateLocation(GCell*)
    }
    
    class GNet {
        -vector~Net*~ nets_
        -vector~GPin*~ gPins_
        -int lx_ ly_ ux_ uy_
        -float timingWeight_
        -float customWeight_
        -float waExpMinSumX_ waXExpMinSumX_
        -float waExpMaxSumX_ waXExpMaxSumX_
        +void updateBox()
        +float getTotalWeight()
    }
    
    NesterovBaseCommon --> GCell
    NesterovBaseCommon --> GPin
    NesterovBaseCommon --> GNet
    GCell --> GPin
    GNet --> GPin
    GPin --> GCell
    GPin --> GNet
```

**Density Coordinates:** `GCell` maintains two coordinate systems:
- **Regular coordinates** (`lx_`, `ly_`, `ux_`, `uy_`): Actual cell dimensions
- **Density coordinates** (`dLx_`, `dLy_`, `dUx_`, `dUy_`): Virtual coordinates for density force calculation, may differ from regular coordinates during optimization

**Sources:** [src/gpl/src/nesterovBase.h:54-521](), [src/gpl/src/nesterovBase.cpp:63-495]()

---

### Bin Grid: Density Representation

The `BinGrid` divides the placement region into uniform bins for density force calculation using FFT-based Poisson solving.

```mermaid
graph LR
    subgraph "BinGrid Structure"
        BG["BinGrid<br/>lx, ly, ux, uy<br/>binCntX, binCntY<br/>binSizeX, binSizeY"]
        
        B00["Bin(0,0)"]
        B01["Bin(0,1)"]
        B10["Bin(1,0)"]
        B11["Bin(1,1)"]
        BNN["Bin(N,M)"]
        
        BG --> B00
        BG --> B01
        BG --> B10
        BG --> B11
        BG --> BNN
    end
    
    subgraph "Bin Properties"
        BINDATA["Bin<br/>x, y, lx, ly, ux, uy<br/>density<br/>targetDensity<br/>instPlacedArea<br/>nonPlaceArea<br/>electroPhi<br/>electroForceX<br/>electroForceY"]
    end
    
    B00 -.-> BINDATA
```

**Bin Calculation:**

| Property | Formula | Purpose |
|----------|---------|---------|
| `density` | `(instPlacedArea + fillerArea + nonPlaceArea) / (binArea * targetDensity)` | Current density |
| `electroPhi` | Computed via FFT from density distribution | Electrostatic potential |
| `electroForceX/Y` | Gradient of `electroPhi` | Density-driven forces |

**Sources:** [src/gpl/src/nesterovBase.h:523-741](), [src/gpl/src/nesterovBase.cpp:532-970]()

---

## Placement Flow

### Overview

Global placement consists of two phases: initial placement for a quick starting point, and iterative Nesterov optimization for convergence to target overflow.

```mermaid
sequenceDiagram
    participant User
    participant Replace
    participant InitialPlace
    participant NesterovPlace
    participant NesterovBase
    participant BinGrid
    
    User->>Replace: doPlace()
    Replace->>InitialPlace: doBicgstabPlace()
    
    loop maxIter (default 20)
        InitialPlace->>InitialPlace: createSparseMatrix()
        InitialPlace->>InitialPlace: cpuSparseSolve(BiCGSTAB)
        InitialPlace->>InitialPlace: updateCoordi()
    end
    
    InitialPlace-->>Replace: Initial locations
    
    Replace->>NesterovPlace: doNesterovPlace()
    NesterovPlace->>NesterovBase: initDensity1()
    NesterovBase->>BinGrid: initBins()
    
    loop Until convergence
        NesterovPlace->>NesterovBase: updateDensityForceBin()
        BinGrid->>BinGrid: updateBinsGCellDensityArea()
        BinGrid->>BinGrid: FFT-based force calculation
        NesterovPlace->>NesterovPlace: updateWireLengthForceWA()
        NesterovPlace->>NesterovBase: updateGradient()
        NesterovPlace->>NesterovPlace: updateNextIter()
        
        alt overflow < target
            NesterovPlace-->>Replace: Converged
        else divergence detected
            NesterovPlace->>NesterovPlace: revertToSnapshot()
        end
    end
```

**Sources:** [src/gpl/src/replace.cpp:157-332](), [src/gpl/src/nesterovPlace.cpp:172-246]()

---

### Initial Placement: BiCGSTAB Solver

`InitialPlace` uses the Biconjugate Gradient Stabilized (BiCGSTAB) method to solve a quadratic placement problem, providing a good starting point for Nesterov optimization.

**Algorithm Steps:**

1. **Center Placement**: Place all movable cells at core center or region center
2. **Sparse Matrix Construction**: Build connectivity matrix from nets
   - For each net with pins `p1, p2, ..., pn`:
     - Add entry `A[pi][pi] += weight`
     - Add entry `A[pi][pj] -= weight` for all pairs
3. **Solve System**: `Ax = b` where `x` is cell x-coordinates, `b` includes fixed cell contributions
4. **Iteration**: Repeat for `maxIter` iterations or until residual error < 1e-5

**Sparse Matrix Structure:**

```mermaid
graph TB
    subgraph "Net Contribution"
        NET["Net with pins p1, p2, p3"]
        
        W1["Weight = 1/fanout"]
    end
    
    subgraph "Matrix Entry Updates"
        D1["Diagonal A[p1][p1] += w"]
        D2["Diagonal A[p2][p2] += w"]
        D3["Diagonal A[p3][p3] += w"]
        
        O12["Off-diag A[p1][p2] -= w"]
        O13["Off-diag A[p1][p3] -= w"]
        O21["Off-diag A[p2][p1] -= w"]
        O23["Off-diag A[p2][p3] -= w"]
        O31["Off-diag A[p3][p1] -= w"]
        O32["Off-diag A[p3][p2] -= w"]
    end
    
    NET --> W1
    W1 --> D1
    W1 --> D2
    W1 --> D3
    W1 --> O12
    W1 --> O13
    W1 --> O21
    W1 --> O23
    W1 --> O31
    W1 --> O32
```

**Sources:** [src/gpl/src/initialPlace.cpp:49-121](), [src/gpl/src/initialPlace.cpp:223-362](), [src/gpl/src/solver.cpp:12-51]()

---

### Nesterov Placement: Iterative Optimization

`NesterovPlace` implements Nesterov's accelerated gradient descent method to minimize the combined wirelength and density penalty objective.

**Objective Function:**

```
Φ(x) = λ * WL(x) + Penalty(x)
```

Where:
- `WL(x)`: Weighted Average wirelength model
- `Penalty(x)`: Density penalty from electrostatic force
- `λ`: Wirelength coefficient (dynamically adjusted)

**Nesterov Update Steps:**

```mermaid
graph TB
    INIT["Initialize:<br/>y₀ = x₀ = initial locations<br/>stepLength α"]
    
    COMPUTE_GRAD["Compute gradient at yₖ:<br/>∇Φ(yₖ) = ∇WL(yₖ) + ∇Penalty(yₖ)"]
    
    UPDATE_X["Update x:<br/>xₖ₊₁ = yₖ - α * ∇Φ(yₖ)"]
    
    COMPUTE_BETA["Compute momentum:<br/>βₖ = (k-1)/(k+2)"]
    
    UPDATE_Y["Update y (with momentum):<br/>yₖ₊₁ = xₖ₊₁ + βₖ * (xₖ₊₁ - xₖ)"]
    
    BACKTRACK["Backtracking line search:<br/>if Φ(xₖ₊₁) > Φ(xₖ) - ε<br/>reduce stepLength by 0.95"]
    
    CHECK["Check convergence:<br/>overflow < target"]
    
    INIT --> COMPUTE_GRAD
    COMPUTE_GRAD --> UPDATE_X
    UPDATE_X --> BACKTRACK
    BACKTRACK --> COMPUTE_BETA
    COMPUTE_BETA --> UPDATE_Y
    UPDATE_Y --> CHECK
    CHECK -->|Not converged| COMPUTE_GRAD
    CHECK -->|Converged| DONE["Done"]
```

**Key Functions:**

| Function | File:Line | Purpose |
|----------|-----------|---------|
| `NesterovPlace::doNesterovPlace()` | [src/gpl/src/nesterovPlace.cpp:856-1104]() | Main iteration loop |
| `NesterovPlace::updateNextIter()` | [src/gpl/src/nesterovPlace.cpp:1106-1313]() | Perform one Nesterov step |
| `NesterovPlace::npUpdateNextGradient()` | [src/gpl/src/nesterovPlace.cpp:139-170]() | Compute gradients |
| `NesterovBase::updateNextIter()` | [src/gpl/src/nesterovBase.cpp:4140-4229]() | Region-specific updates |

**Sources:** [src/gpl/src/nesterovPlace.cpp:856-1313](), [src/gpl/src/nesterovBase.cpp:3920-4229]()

---

## Wirelength Model: Weighted Average

The Weighted Average (WA) model approximates Half-Perimeter Wirelength (HPWL) using log-sum-exp functions for smooth, differentiable optimization.

**Mathematical Formulation:**

For a net with pins at locations `(x₁, y₁), (x₂, y₂), ..., (xₙ, yₙ)`:

```
WL = (1/γ) * ln(Σᵢ xᵢ * exp(-γ * xᵢ)) + (1/γ) * ln(Σᵢ xᵢ * exp(γ * xᵢ))
   + (1/γ) * ln(Σᵢ yᵢ * exp(-γ * yᵢ)) + (1/γ) * ln(Σᵢ yᵢ * exp(γ * yᵢ))
```

Where `γ = 1 / wireLengthCoef` controls approximation accuracy.

**Gradient Calculation:**

```mermaid
graph TB
    subgraph "Per-Net WA Variables"
        NET["GNet"]
        
        EXP_MIN_X["waExpMinSumX<br/>= Σ exp((netLx - pinX) * coefX)"]
        X_EXP_MIN_X["waXExpMinSumX<br/>= Σ pinX * exp((netLx - pinX) * coefX)"]
        
        EXP_MAX_X["waExpMaxSumX<br/>= Σ exp((pinX - netUx) * coefX)"]
        X_EXP_MAX_X["waXExpMaxSumX<br/>= Σ pinX * exp((pinX - netUx) * coefX)"]
    end
    
    subgraph "Per-Pin WA Variables"
        PIN["GPin"]
        
        MIN_EXP_X["minExpSumX<br/>= exp((netLx - pinX) * coefX)"]
        MAX_EXP_X["maxExpSumX<br/>= exp((pinX - netUx) * coefX)"]
    end
    
    subgraph "Gradient Computation"
        GRAD["gradientX = netWeight *<br/>(maxExpSumX / waExpMaxSumX - waXExpMaxSumX / (waExpMaxSumX)²<br/>+ waXExpMinSumX / (waExpMinSumX)² - minExpSumX / waExpMinSumX)"]
    end
    
    NET --> EXP_MIN_X
    NET --> X_EXP_MIN_X
    NET --> EXP_MAX_X
    NET --> X_EXP_MAX_X
    
    PIN --> MIN_EXP_X
    PIN --> MAX_EXP_X
    
    EXP_MIN_X --> GRAD
    X_EXP_MIN_X --> GRAD
    EXP_MAX_X --> GRAD
    X_EXP_MAX_X --> GRAD
    MIN_EXP_X --> GRAD
    MAX_EXP_X --> GRAD
```

**Implementation:**

The WA gradient is computed in two passes:
1. **Forward Pass** ([src/gpl/src/nesterovBase.cpp:1220-1315]()): Update `GNet` WA sums from `GPin` values
2. **Backward Pass** ([src/gpl/src/nesterovBase.cpp:1335-1414]()): Compute per-`GCell` gradients from `GPin` contributions

**Sources:** [src/gpl/src/nesterovBase.cpp:1220-1414](), [src/gpl/src/nesterovBase.h:235-444]()

---

## Density Force Calculation

Density forces prevent cells from overlapping by modeling them as charged particles in an electrostatic field, solved efficiently using FFT.

**Calculation Pipeline:**

```mermaid
graph TB
    UPDATE_BIN["updateBinsGCellDensityArea()<br/>Map GCells to bins<br/>Accumulate area in each bin"]
    
    COMPUTE_DENSITY["Compute bin density:<br/>density = (instArea + nonPlaceArea) / (binArea * targetDensity)"]
    
    FFT_FORWARD["FFT Forward:<br/>Transform density to frequency domain"]
    
    POISSON["Solve Poisson equation:<br/>Φ̂(k) = ρ̂(k) / (-k²)"]
    
    FFT_INVERSE["FFT Inverse:<br/>Transform potential back to spatial domain"]
    
    GRADIENT["Compute electric field:<br/>Ex = -∂Φ/∂x, Ey = -∂Φ/∂y<br/>(numerical derivatives)"]
    
    INTERPOLATE["Interpolate forces to GCell locations:<br/>Use bilinear interpolation"]
    
    UPDATE_BIN --> COMPUTE_DENSITY
    COMPUTE_DENSITY --> FFT_FORWARD
    FFT_FORWARD --> POISSON
    POISSON --> FFT_INVERSE
    FFT_INVERSE --> GRADIENT
    GRADIENT --> INTERPOLATE
```

**Key Data Flow:**

| Stage | Input | Output | Function |
|-------|-------|--------|----------|
| Bin Update | `GCell` locations | Bin densities | [src/gpl/src/nesterovBase.cpp:859-970]() |
| FFT Forward | Density grid | Frequency domain | [src/gpl/src/fft.cpp]() |
| Poisson Solve | Frequency domain | Potential (frequency) | [src/gpl/src/nesterovBase.cpp:3463-3543]() |
| FFT Inverse | Potential (frequency) | Potential grid | [src/gpl/src/fft.cpp]() |
| Force Computation | Potential grid | Force per bin | [src/gpl/src/nesterovBase.cpp:3545-3620]() |
| Interpolation | Bin forces | `GCell` forces | [src/gpl/src/nesterovBase.cpp:3711-3790]() |

**Density Penalty Adjustment:**

The density penalty coefficient `λ_penalty` increases during optimization to enforce density constraints:

```
λ_penalty(k+1) = λ_penalty(k) * φₖ
```

Where `φₖ` (phi coefficient) ranges from `minPhiCoef` (0.95) to `maxPhiCoef` (1.05), adjusted based on overflow improvement.

**Sources:** [src/gpl/src/nesterovBase.cpp:859-970](), [src/gpl/src/nesterovBase.cpp:3463-3790](), [src/gpl/src/fft.cpp:1-200]()

---

## Timing-Driven Mode

Timing-driven placement optimizes critical paths by increasing net weights for timing-critical connections, integrating with the `Resizer` tool for gate sizing.

### Net Weight Calculation

```mermaid
graph TB
    TRIGGER["Overflow reaches threshold<br/>(e.g., 64%, 20%)"]
    
    UPDATE_DB["updateDb()<br/>Write GCell locations to dbInst"]
    
    ESTIMATE_RC["Resizer::estimateWireParasitics()<br/>Estimate RC from placement"]
    
    RUN_STA["OpenSTA::updateTiming()<br/>Compute arrival times and slacks"]
    
    FIND_CRITICAL["TimingBase::getWorstSlackNets()<br/>Extract worst N% of nets"]
    
    WEIGHT["Scale net weights:<br/>weight = 1.0 + (1 - slack/worstSlack) * (maxWeight - 1)"]
    
    UPDATE_WEIGHTS["Update GNet::timingWeight_<br/>for critical nets"]
    
    RESIZE["Resizer::repairDesign()<br/>if overflow < keepResizeBelowOverflow"]
    
    UPDATE_GCELLS["Update GCell sizes<br/>from resized instances"]
    
    TRIGGER --> UPDATE_DB
    UPDATE_DB --> ESTIMATE_RC
    ESTIMATE_RC --> RUN_STA
    RUN_STA --> FIND_CRITICAL
    FIND_CRITICAL --> WEIGHT
    WEIGHT --> UPDATE_WEIGHTS
    UPDATE_WEIGHTS --> RESIZE
    RESIZE --> UPDATE_GCELLS
```

**Configuration Parameters:**

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `timingNetWeightOverflows` | `{64, 20}` | Overflow thresholds to trigger timing updates |
| `timingNetWeightMax` | `5.0` | Maximum net weight multiplier |
| `keepResizeBelowOverflow` | `1.0` | Overflow threshold to keep resize changes (non-virtual) |

**Virtual vs. Non-Virtual TD:**
- **Virtual**: When overflow is high, net weights are updated but `repairDesign` changes are discarded
- **Non-Virtual**: When overflow < `keepResizeBelowOverflow`, `repairDesign` changes (gate sizing, buffering) are kept and `GCell` sizes are updated

**Sources:** [src/gpl/src/nesterovPlace.cpp:381-565](), [src/gpl/src/timingBase.cpp:93-214]()

---

## Routability-Driven Mode

Routability-driven placement inflates cells in congested regions to reduce routing overflow, using either RUDY (fast) or FastRoute (accurate) for congestion estimation.

### Congestion Estimation and Cell Inflation

```mermaid
graph TB
    TRIGGER["Overflow < routabilityCheckOverflow<br/>(default 0.3)"]
    
    SNAPSHOT["Save snapshot if<br/>overflow < routabilitySnapshotOverflow<br/>(default 0.6)"]
    
    ESTIMATE["Estimate congestion:<br/>RUDY: Fast pin density heuristic<br/>FastRoute: Actual global routing"]
    
    TILE_GRID["TileGrid::updateGrtRoute()<br/>or calculateRudyTiles()<br/>Compute per-tile inflation ratio"]
    
    CALC_RC["Calculate RC metric:<br/>RC = k1*avgRUDY + k2*stdRUDY + k3*%overflow + k4*totalOverflow"]
    
    CHECK_TARGET["RC < targetRC?<br/>(default 1.01)"]
    
    INFLATE["For each GCell in congested tiles:<br/>newSize = oldSize * sqrt(inflationRatio)<br/>inflationRatio = (congestion)^inflationCoef"]
    
    CUT_FILLERS["cutFillerCells()<br/>Remove filler to maintain density"]
    
    UPDATE_DENSITY["updateDensitySize()<br/>Update GCell density coordinates"]
    
    REVERT_CHECK["If no improvement for 3 iterations:<br/>revertToMinCongestion()"]
    
    TRIGGER --> SNAPSHOT
    SNAPSHOT --> ESTIMATE
    ESTIMATE --> TILE_GRID
    TILE_GRID --> CALC_RC
    CALC_RC --> CHECK_TARGET
    CHECK_TARGET -->|No| INFLATE
    INFLATE --> CUT_FILLERS
    CUT_FILLERS --> UPDATE_DENSITY
    UPDATE_DENSITY --> REVERT_CHECK
    CHECK_TARGET -->|Yes| DONE["Routability Complete"]
```

**Inflation Calculation:**

For a `GCell` at tile with congestion ratio `r`:

```
inflationRatio = min(maxInflationRatio, r^inflationRatioCoef)
newDx = oldDx * sqrt(inflationRatio)
newDy = oldDy * sqrt(inflationRatio)
```

**RC Metric Formula:**

```
RC = rcK1 * avgRUDY + rcK2 * stdRUDY + rcK3 * percentOverflowTiles + rcK4 * totalOverflow
```

Default coefficients: `rcK1=1.0, rcK2=1.0, rcK3=0.0, rcK4=0.0`

**Sources:** [src/gpl/src/routeBase.cpp:534-800](), [src/gpl/src/nesterovPlace.cpp:708-832]()

---

## Per-Region Placement

OpenROAD supports hierarchical placement where different instance groups are constrained to specific regions, managed through parallel `PlacerBase` and `NesterovBase` objects.

```mermaid
graph TB
    subgraph "Global Data"
        PBC["PlacerBaseCommon<br/>All instances, pins, nets"]
        NBC["NesterovBaseCommon<br/>All GCells, GPins, GNets<br/>WL gradient computation"]
    end
    
    subgraph "Region 1: Top-Level"
        PB1["PlacerBase<br/>group = nullptr"]
        NB1["NesterovBase<br/>BinGrid for core area<br/>Density forces"]
    end
    
    subgraph "Region 2: Group A"
        PB2["PlacerBase<br/>group = A"]
        NB2["NesterovBase<br/>BinGrid for region A<br/>Density forces"]
    end
    
    subgraph "Region 3: Group B"
        PB3["PlacerBase<br/>group = B"]
        NB3["NesterovBase<br/>BinGrid for region B<br/>Density forces"]
    end
    
    PBC --> PB1
    PBC --> PB2
    PBC --> PB3
    
    NBC --> NB1
    NBC --> NB2
    NBC --> NB3
    
    PB1 --> NB1
    PB2 --> NB2
    PB3 --> NB3
```

**Region Management:**

- **PlacerBaseCommon**: Maintains all instances, computes HPWL
- **NesterovBaseCommon**: Handles WA wirelength gradient (shared across regions)
- **PlacerBase**: Filters instances belonging to each region/group
- **NesterovBase**: Maintains region-specific bin grids and density forces

**Convergence:** All regions must individually satisfy the overflow target before global placement completes.

**Sources:** [src/gpl/src/replace.cpp:218-295](), [src/gpl/src/nesterovPlace.cpp:836-851]()

---

## Key Algorithms Summary

### Gradient Computation

At each iteration, the total gradient for a `GCell` is:

```
∇Φ = wireLengthCoef * ∇WL + densityPenalty * ∇Density
```

**Wirelength Gradient:**
- Computed from Weighted Average model using pre-accumulated `GNet` WA variables
- Time complexity: O(pins) per iteration

**Density Gradient:**
- Computed via FFT-based Poisson solving on bin grid
- Interpolated to `GCell` locations using bilinear interpolation
- Time complexity: O(bins * log(bins)) per iteration

**Sources:** [src/gpl/src/nesterovBase.cpp:3920-4229]()

---

### Step Length and Backtracking

The step length `α` determines how far to move cells in the gradient direction. Backtracking line search prevents overshooting:

```mermaid
graph TB
    INIT_STEP["Initial stepLength<br/>from previous iteration"]
    
    COMPUTE_NEXT["xₖ₊₁ = yₖ - stepLength * ∇Φ(yₖ)"]
    
    EVAL["Evaluate objective:<br/>Φ(xₖ₊₁)"]
    
    CHECK["Φ(xₖ₊₁) < Φ(xₖ) - ε?"]
    
    REDUCE["stepLength *= 0.95<br/>backTrackCnt++"]
    
    ACCEPT["Accept step"]
    
    INIT_STEP --> COMPUTE_NEXT
    COMPUTE_NEXT --> EVAL
    EVAL --> CHECK
    CHECK -->|No| REDUCE
    REDUCE --> COMPUTE_NEXT
    CHECK -->|Yes| ACCEPT
```

Maximum backtrack iterations: `maxBackTrack = 10`

**Sources:** [src/gpl/src/nesterovPlace.cpp:1315-1392](), [src/gpl/src/nesterovBase.cpp:4231-4351]()

---

### Divergence Detection and Revert

To prevent divergence in difficult designs, `NesterovPlace` saves snapshots and reverts if the solution quality degrades:

**Divergence Criteria:**
1. Overflow < 0.25 (tracking minimum HPWL)
2. Current HPWL significantly worse than minimum HPWL
3. No routability improvement for multiple iterations

**Snapshot Management:**

| Snapshot Type | Trigger | Purpose |
|---------------|---------|---------|
| Min HPWL | Overflow < 0.25 and HPWL decreased | Revert if divergence detected |
| Routability | Overflow < `routabilitySnapshotOverflow` | Revert if routability worsens |

**Sources:** [src/gpl/src/nesterovPlace.cpp:567-655]()

---

## Database Callbacks for Timing-Driven Mode

During non-virtual timing-driven iterations, the `Resizer` modifies the netlist (gate sizing, buffer insertion). The `nesterovDbCbk` class intercepts OpenDB callbacks to update placement structures in real-time.

```mermaid
sequenceDiagram
    participant RSZ as Resizer
    participant ODB as OpenDB
    participant CBK as nesterovDbCbk
    participant NBC as NesterovBaseCommon
    participant NB as NesterovBase
    
    RSZ->>ODB: resizeInstance()
    ODB->>CBK: inDbInstSwapMasterAfter()
    CBK->>NBC: Look up GCell from dbInst
    CBK->>NB: Update GCell size
    
    RSZ->>ODB: insertBuffer()
    ODB->>CBK: inDbInstCreate()
    CBK->>NBC: Create new GCell
    CBK->>NBC: Create new GPins
    CBK->>NBC: Update GNets
    
    RSZ->>ODB: dbITerm::connect()
    ODB->>CBK: inDbITermPostConnect()
    CBK->>NBC: Create GPin
    CBK->>NBC: Update GNet
```

**Callback Handlers:**

| Callback | Handler | Action |
|----------|---------|--------|
| `inDbInstCreate` | [src/gpl/src/nesterovPlace.cpp:1497-1550]() | Create `GCell` for new instance |
| `inDbInstDestroy` | [src/gpl/src/nesterovPlace.cpp:1552-1609]() | Remove `GCell` and associated `GPin`s |
| `inDbInstSwapMasterAfter` | [src/gpl/src/nesterovPlace.cpp:1401-1421]() | Resize `GCell` for new master |
| `inDbITermPostConnect` | [src/gpl/src/nesterovPlace.cpp:1611-1724]() | Create `GPin` and update `GNet` |
| `inDbITermPreDisconnect` | [src/gpl/src/nesterovPlace.cpp:1726-1818]() | Remove `GPin` from `GNet` |

**Sources:** [src/gpl/src/nesterovPlace.cpp:1394-1818](), [src/gpl/src/nesterovBase.cpp:4742-5103]()

---

## Main Command Interface

The `global_placement` Tcl command provides the primary user interface:

**Basic Usage:**
```tcl
global_placement \
    -timing_driven \
    -routability_driven \
    -density 0.7 \
    -overflow 0.1
```

**Key Options:**

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `-skip_initial_place` | flag | false | Skip BiCGSTAB initial placement |
| `-incremental` | flag | false | Lock placed instances, place unplaced ones |
| `-density` | float | 0.7 | Target density (0-1) |
| `-overflow` | float | 0.1 | Target overflow for convergence |
| `-timing_driven` | flag | false | Enable timing-driven mode |
| `-routability_driven` | flag | false | Enable routability-driven mode |
| `-bin_grid_count` | int | auto | Number of bins (must be power of 2) |
| `-pad_left` / `-pad_right` | int | 0 | Cell padding in sites |

**Internal Flow:**

```mermaid
graph TB
    CMD["global_placement Tcl command"]
    
    PARSE["Parse options<br/>gpl::getOptions()"]
    
    INIT["Replace::doPlace()<br/>or doIncrementalPlace()"]
    
    IP["Replace::doInitialPlace()"]
    
    NP["Replace::doNesterovPlace()"]
    
    UPDATE["updateDb()<br/>Write final locations to OpenDB"]
    
    CMD --> PARSE
    PARSE --> INIT
    INIT --> IP
    IP --> NP
    NP --> UPDATE
```

**Sources:** [src/gpl/src/replace.tcl:41-81](), [src/gpl/src/replace.i:18-192](), [src/gpl/src/replace.cpp:157-332]()

---

## Performance Considerations

### Parallelization

Global placement uses OpenMP parallelization in several hot paths:

| Operation | Parallelization | Benefit |
|-----------|----------------|---------|
| Bin density update | `#pragma omp parallel for` on bins | 30-40% speedup |
| WA gradient computation | Parallel over `GNet`s and `GPin`s | 20-30% speedup |
| Force interpolation | Parallel over `GCell`s | Minor speedup |

**Sources:** [src/gpl/src/nesterovBase.cpp:797-969]() (bin update), [src/gpl/src/nesterovBase.cpp:1224-1314]() (WA gradient)

### Memory Layout

Key data structures use contiguous storage with pointer arrays for cache efficiency:

- `gCellStor_`: `std::vector<GCell>` - contiguous storage
- `nbc_gcells_`: `std::vector<GCell*>` - pointers to active `GCell`s
- `bins_`: `std::vector<Bin>` - row-major bin grid

**Sources:** [src/gpl/src/nesterovBase.h:798-1004]()

---

## Summary

The Global Placement module implements a sophisticated analytic placement algorithm combining:

1. **Initial Placement**: BiCGSTAB quadratic placement for starting point
2. **Nesterov Optimization**: Accelerated gradient descent with momentum
3. **Weighted Average Wirelength**: Smooth, differentiable wirelength approximation
4. **FFT-Based Density Forces**: Efficient electrostatic force computation
5. **Timing Integration**: Net weighting and gate sizing for critical paths
6. **Routability Awareness**: Congestion-driven cell inflation
7. **Hierarchical Support**: Per-region density management

The combination of these techniques enables global placement to handle designs with millions of instances while maintaining solution quality for downstream detailed placement and routing.

**Primary Entry Points:**
- Tcl: `global_placement` command ([src/gpl/src/replace.tcl:41]())
- C++: `Replace::doPlace()` ([src/gpl/src/replace.cpp:157]())
- Python: `gpl.Replace` class bindings ([src/gpl/src/replace.i]())

---

