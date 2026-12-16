<!-- source: DeepWiki mcp.deepwiki.com · repo The-OpenROAD-Project/OpenROAD · extra page IO Placement · fetched 2026-11-19 -->

# IO Placement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ppl/CMakeLists.txt](src/ppl/CMakeLists.txt)
- [src/ppl/include/ppl/IOPlacer.h](src/ppl/include/ppl/IOPlacer.h)
- [src/ppl/include/ppl/MakeIoplacer.h](src/ppl/include/ppl/MakeIoplacer.h)
- [src/ppl/include/ppl/Parameters.h](src/ppl/include/ppl/Parameters.h)
- [src/ppl/src/AbstractIOPlacerRenderer.h](src/ppl/src/AbstractIOPlacerRenderer.h)
- [src/ppl/src/Core.cpp](src/ppl/src/Core.cpp)
- [src/ppl/src/Core.h](src/ppl/src/Core.h)
- [src/ppl/src/HungarianMatching.cpp](src/ppl/src/HungarianMatching.cpp)
- [src/ppl/src/HungarianMatching.h](src/ppl/src/HungarianMatching.h)
- [src/ppl/src/IOPlacer-py.i](src/ppl/src/IOPlacer-py.i)
- [src/ppl/src/IOPlacer.cpp](src/ppl/src/IOPlacer.cpp)
- [src/ppl/src/IOPlacer.i](src/ppl/src/IOPlacer.i)
- [src/ppl/src/IOPlacer.tcl](src/ppl/src/IOPlacer.tcl)
- [src/ppl/src/IOPlacerRenderer.cpp](src/ppl/src/IOPlacerRenderer.cpp)
- [src/ppl/src/IOPlacerRenderer.h](src/ppl/src/IOPlacerRenderer.h)
- [src/ppl/src/MakeIoplacer.cpp](src/ppl/src/MakeIoplacer.cpp)
- [src/ppl/src/Netlist.cpp](src/ppl/src/Netlist.cpp)
- [src/ppl/src/Netlist.h](src/ppl/src/Netlist.h)
- [src/ppl/src/SimulatedAnnealing.cpp](src/ppl/src/SimulatedAnnealing.cpp)
- [src/ppl/src/SimulatedAnnealing.h](src/ppl/src/SimulatedAnnealing.h)
- [src/ppl/src/Slots.cpp](src/ppl/src/Slots.cpp)
- [src/ppl/src/Slots.h](src/ppl/src/Slots.h)
- [src/ppl/test/annealing1.defok](src/ppl/test/annealing1.defok)
- [src/ppl/test/annealing1.ok](src/ppl/test/annealing1.ok)
- [src/ppl/test/annealing1.tcl](src/ppl/test/annealing1.tcl)
- [src/ppl/test/annealing2.defok](src/ppl/test/annealing2.defok)
- [src/ppl/test/annealing2.ok](src/ppl/test/annealing2.ok)
- [src/ppl/test/annealing2.tcl](src/ppl/test/annealing2.tcl)
- [src/ppl/test/annealing3.defok](src/ppl/test/annealing3.defok)
- [src/ppl/test/annealing3.ok](src/ppl/test/annealing3.ok)
- [src/ppl/test/annealing3.tcl](src/ppl/test/annealing3.tcl)

</details>



This document covers the IO pin placement system in OpenROAD, which determines optimal positions for I/O pins on the die boundary. The system provides two primary algorithms: Hungarian matching for optimal assignment and simulated annealing for complex optimization scenarios. For information about global and detailed placement of standard cells, see [Placement](#4.2).

## System Overview

The IO placement system operates on the die boundary, placing I/O pins at valid routing track positions while minimizing wire length (HPWL) and satisfying design constraints. The system supports pin grouping, mirrored pin pairs, and both automatic and manual placement modes.

```mermaid
graph TB
    subgraph "IOPlacer System Architecture"
        IOPlacer["IOPlacer<br/>Main Controller"]
        
        subgraph "Data Structures"
            Netlist["Netlist<br/>IO pins & connectivity"]
            Core["Core<br/>Die boundary & tracks"]
            Slots["Slots<br/>Valid pin positions"]
            Sections["Sections<br/>Grouped slots"]
        end
        
        subgraph "Placement Algorithms"
            Hungarian["HungarianMatching<br/>Optimal assignment"]
            Annealing["SimulatedAnnealing<br/>Heuristic optimization"]
        end
        
        subgraph "Configuration"
            Parameters["Parameters<br/>User settings"]
            Constraints["Constraints<br/>Pin restrictions"]
        end
        
        subgraph "External Interfaces"
            TCL["TCL Commands<br/>place_pins, place_pin"]
            ODB["OpenDB<br/>Database access"]
        end
    end
    
    TCL --> IOPlacer
    IOPlacer --> Netlist
    IOPlacer --> Core
    IOPlacer --> Slots
    IOPlacer --> Sections
    IOPlacer --> Hungarian
    IOPlacer --> Annealing
    IOPlacer --> Parameters
    IOPlacer --> Constraints
    IOPlacer --> ODB
    
    Netlist --> Hungarian
    Netlist --> Annealing
    Slots --> Hungarian
    Slots --> Annealing
    Core --> Slots
    Sections --> Hungarian
```

Sources: [src/ppl/include/ppl/IOPlacer.h:83-286](), [src/ppl/src/IOPlacer.cpp:37-52]()

## Core Data Structures

### Slots and Sections

The system discretizes the die boundary into valid pin placement positions called slots. Slots are grouped into sections for efficient assignment processing.

```mermaid
graph TB
    subgraph "Slot Generation Process"
        Core["Core<br/>getBoundary(), tracks"]
        LayerInfo["Layer Information<br/>hor_layers_, ver_layers_"]
        
        FindSlots["findSlots()<br/>Generate slot positions"]
        DefineSlots["defineSlots()<br/>Create slot vector"]
        
        CreateSections["createSections()<br/>Group slots"]
        
        Slots["Slot[]<br/>pos, layer, edge, blocked"]
        Sections["Section[]<br/>pin_indices, begin_slot, end_slot"]
    end
    
    Core --> FindSlots
    LayerInfo --> FindSlots
    FindSlots --> DefineSlots
    DefineSlots --> Slots
    Slots --> CreateSections
    CreateSections --> Sections
    
    subgraph "Slot Properties"
        SlotStruct["Slot {<br/>  blocked: bool<br/>  used: bool<br/>  pos: Point<br/>  layer: int<br/>  edge: Edge<br/>}"]
    end
    
    subgraph "Section Properties" 
        SectionStruct["Section {<br/>  pin_indices: vector<int><br/>  begin_slot: int<br/>  end_slot: int<br/>  num_slots: int<br/>  edge: Edge<br/>}"]
    end
```

Sources: [src/ppl/src/Slots.h:54-80](), [src/ppl/src/IOPlacer.cpp:674-900](), [src/ppl/src/IOPlacer.cpp:1010-1019]()

### IOPin and Netlist Management

The `Netlist` class manages I/O pins and their connectivity information, which drives the HPWL optimization.

```mermaid
graph LR
    subgraph "Pin Data Flow"
        DBTerms["odb::dbBTerm*<br/>Database pins"]
        
        IOPin["IOPin<br/>pos, direction, layer"]
        InstancePin["InstancePin<br/>internal connectivity"]
        
        NetlistClass["Netlist<br/>io_pins_, inst_pins_"]
        
        HPWL["computeIONetHPWL()<br/>Wire length calculation"]
    end
    
    DBTerms --> IOPin
    IOPin --> NetlistClass
    InstancePin --> NetlistClass
    NetlistClass --> HPWL
    
    subgraph "Pin Attributes"
        PinProps["IOPin properties:<br/>• position (x,y)<br/>• direction (I/O/INOUT)<br/>• layer assignment<br/>• group membership<br/>• constraint assignment<br/>• mirrored pair"]
    end
```

Sources: [src/ppl/src/Netlist.h:50-144](), [src/ppl/src/Netlist.cpp:19-26](), [src/ppl/src/Netlist.cpp:100-122]()

## Placement Algorithms

### Hungarian Matching Algorithm

The default algorithm provides optimal pin-to-slot assignment by solving the assignment problem using the Hungarian algorithm (Munkres algorithm).

```mermaid
graph TB
    subgraph "Hungarian Matching Workflow"
        Section["Section<br/>pin_indices, slots"]
        
        CreateMatrix["createMatrix()<br/>Build cost matrix"]
        CostMatrix["hungarian_matrix_<br/>[slots][pins] = HPWL"]
        
        Solve["hungarian_solver_.solve()<br/>Munkres algorithm"]
        Assignment["assignment_<br/>slot assignments"]
        
        GetFinal["getFinalAssignment()<br/>Apply to IOPins"]
        
        section_pins["section.pin_indices"]
        slots_range["begin_slot to end_slot"]
    end
    
    Section --> CreateMatrix
    section_pins --> CreateMatrix
    slots_range --> CreateMatrix
    CreateMatrix --> CostMatrix
    CostMatrix --> Solve
    Solve --> Assignment
    Assignment --> GetFinal
    
    subgraph "Cost Calculation"
        HPWL["netlist_->computeIONetHPWL()<br/>Wire length cost"]
        Mirrored["getMirroredPinCost()<br/>Mirrored pair cost"]
        TotalCost["total_cost = HPWL + mirrored_cost"]
    end
    
    CreateMatrix --> HPWL
    CreateMatrix --> Mirrored
    HPWL --> TotalCost
    Mirrored --> TotalCost
```

Sources: [src/ppl/src/HungarianMatching.cpp:46-94](), [src/ppl/src/HungarianMatching.cpp:101-149](), [src/ppl/src/munkres/src/Hungarian.cpp:26-59]()

### Simulated Annealing Algorithm

For complex scenarios with many constraints or when seeking alternative solutions, the simulated annealing algorithm provides a heuristic approach.

```mermaid
graph TB
    subgraph "Simulated Annealing Process"
        Init["init()<br/>Set temperature, iterations"]
        RandomAssign["randomAssignment()<br/>Initial solution"]
        
        TempLoop["Temperature Loop<br/>max_iterations_"]
        PerturbLoop["Perturbation Loop<br/>perturb_per_iter_"]
        
        Perturb["perturbAssignment()<br/>• swapPins()<br/>• movePinToFreeSlot()<br/>• moveGroup()"]
        
        Accept["Accept/Reject<br/>Metropolis criterion"]
        Cool["Cool temperature<br/>T *= alpha_"]
        
        GetResult["getAssignment()<br/>Final pin positions"]
    end
    
    Init --> RandomAssign
    RandomAssign --> TempLoop
    TempLoop --> PerturbLoop
    PerturbLoop --> Perturb
    Perturb --> Accept
    Accept --> PerturbLoop
    PerturbLoop --> Cool
    Cool --> TempLoop
    TempLoop --> GetResult
    
    subgraph "Perturbation Types"
        SwapPins["swapPins()<br/>Exchange two pins"]
        MoveSingle["movePinToFreeSlot()<br/>Relocate single pin"]
        MoveGroup["moveGroup()<br/>Relocate pin group"]
        ShiftGroup["shiftGroup()<br/>Slide group position"]
    end
    
    Perturb --> SwapPins
    Perturb --> MoveSingle
    Perturb --> MoveGroup
    Perturb --> ShiftGroup
```

Sources: [src/ppl/src/SimulatedAnnealing.cpp:52-126](), [src/ppl/src/SimulatedAnnealing.cpp:363-382](), [src/ppl/src/SimulatedAnnealing.cpp:384-439]()

## Constraint Management

The system supports various constraint types to control pin placement behavior.

| Constraint Type | Description | Implementation |
|----------------|-------------|----------------|
| **Edge Constraints** | Restrict pins to specific die edges | `Interval` with `Edge` enum |
| **Position Constraints** | Define allowed coordinate ranges | `Constraint` with `interval` |
| **Pin Groups** | Keep related pins together | `PinGroupByIndex` in `Netlist` |
| **Mirrored Pairs** | Symmetric pin placement | `IOPin::mirror_pin_idx_` |
| **Layer Restrictions** | Specify routing layers | `hor_layers_`, `ver_layers_` |

```mermaid
graph TB
    subgraph "Constraint Processing"
        DBConstraints["Database Constraints<br/>dbBTerm regions"]
        
        InitConstraints["initConstraints()<br/>Parse DB constraints"]
        Constraints["constraints_<br/>vector<Constraint>"]
        
        CreateConstraintSections["createSectionsPerConstraint()<br/>Map to slots"]
        ConstraintSections["constraint.sections<br/>Valid slot ranges"]
        
        AssignConstrained["assignConstrainedPinsToSections()<br/>Apply constraints"]
    end
    
    DBConstraints --> InitConstraints
    InitConstraints --> Constraints
    Constraints --> CreateConstraintSections
    CreateConstraintSections --> ConstraintSections
    ConstraintSections --> AssignConstrained
    
    subgraph "Constraint Structure"
        ConstraintDef["Constraint {<br/>  pin_list: PinSet<br/>  direction: Direction<br/>  interval: Interval<br/>  sections: vector<Section><br/>  first_slot, last_slot: int<br/>}"]
    end
```

Sources: [src/ppl/src/Slots.h:82-111](), [src/ppl/src/IOPlacer.cpp:1049-1070](), [src/ppl/src/IOPlacer.cpp:936-990]()

## Main Execution Flow

The IO placement process follows a structured workflow from initialization to final pin commitment.

```mermaid
graph TB
    subgraph "IOPlacer Execution Flow"
        Start["place_pins command"]
        
        Init["initNetlistAndCore()<br/>Setup data structures"]
        DefineSlots["defineSlots()<br/>Generate valid positions"]
        
        InitConstraints["initConstraints()<br/>Process user constraints"]
        CreateSections["createSections()<br/>Group slots"]
        
        ChooseAlgorithm{"Algorithm Choice"}
        
        Hungarian["runHungarianMatching()<br/>Optimal assignment"]
        Annealing["runAnnealing()<br/>Heuristic optimization"]
        
        Commit["commitIOPlacementToDB()<br/>Update database"]
        Cleanup["clear()<br/>Reset state"]
    end
    
    Start --> Init
    Init --> DefineSlots
    DefineSlots --> InitConstraints
    InitConstraints --> CreateSections
    CreateSections --> ChooseAlgorithm
    
    ChooseAlgorithm -->|"-annealing flag"| Annealing
    ChooseAlgorithm -->|"default"| Hungarian
    
    Hungarian --> Commit
    Annealing --> Commit
    Commit --> Cleanup
    
    subgraph "Hungarian Details"
        HungInit["assignPinsToSections()"]
        HungGroups["findAssignmentForGroups()"]
        HungSingle["findAssignment()"]
        HungResult["getFinalAssignment()"]
    end
    
    Hungarian --> HungInit
    HungInit --> HungGroups
    HungGroups --> HungSingle
    HungSingle --> HungResult
```

Sources: [src/ppl/src/IOPlacer.tcl:222-369](), [src/ppl/src/IOPlacer.cpp:125-130](), [src/ppl/src/IOPlacer.cpp:1400-1500]()

## Configuration Parameters

The system provides extensive configuration through the `Parameters` class and TCL commands.

| Parameter | TCL Command | Purpose | Default |
|-----------|-------------|---------|---------|
| **Layer Assignment** | `-hor_layers`, `-ver_layers` | Specify routing layers | Required |
| **Minimum Distance** | `-min_distance` | Pin spacing | 2 tracks |
| **Corner Avoidance** | `-corner_avoidance` | Die corner offset | 1μm |
| **Pin Grouping** | `-group_pins` | Group related pins | None |
| **Annealing Config** | `set_simulated_annealing` | Algorithm parameters | Default values |
| **Pin Dimensions** | `set_pin_length`, `set_pin_thick_multiplier` | Physical pin size | Layer defaults |

```mermaid
graph TB
    subgraph "Parameter Flow"
        TCLCommands["TCL Commands<br/>place_pins, set_*"]
        Parameters["Parameters class<br/>Store configuration"]
        
        IOPlacerConfig["IOPlacer<br/>getParameters()"]
        AlgorithmConfig["Algorithm Configuration<br/>Hungarian vs Annealing"]
        
        SlotGeneration["Slot Generation<br/>Apply spacing, avoidance"]
        Placement["Pin Placement<br/>Execute algorithm"]
    end
    
    TCLCommands --> Parameters
    Parameters --> IOPlacerConfig
    IOPlacerConfig --> AlgorithmConfig
    IOPlacerConfig --> SlotGeneration
    AlgorithmConfig --> Placement
    SlotGeneration --> Placement
```

Sources: [src/ppl/include/ppl/Parameters.h:10-94](), [src/ppl/src/IOPlacer.tcl:209-369](), [src/ppl/src/IOPlacer.tcl:61-96]()

---

