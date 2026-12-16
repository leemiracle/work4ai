<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/circuit_training · page 5 DREAMPlace Integration · fetched 2026-11-24 -->

# DREAMPlace Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [circuit_training/dreamplace/dreamplace_core.py](circuit_training/dreamplace/dreamplace_core.py)
- [circuit_training/dreamplace/dreamplace_main.py](circuit_training/dreamplace/dreamplace_main.py)
- [circuit_training/dreamplace/dreamplace_util.py](circuit_training/dreamplace/dreamplace_util.py)
- [circuit_training/dreamplace/dreamplace_util_test.py](circuit_training/dreamplace/dreamplace_util_test.py)
- [circuit_training/dreamplace/placedb_plc.py](circuit_training/dreamplace/placedb_plc.py)
- [circuit_training/dreamplace/plc_converter.py](circuit_training/dreamplace/plc_converter.py)
- [circuit_training/dreamplace/plc_converter_test.py](circuit_training/dreamplace/plc_converter_test.py)
- [circuit_training/environment/plc_client.py](circuit_training/environment/plc_client.py)
- [circuit_training/environment/plc_client_test.py](circuit_training/environment/plc_client_test.py)
- [docs/PLACEMENT_COST.md](docs/PLACEMENT_COST.md)

</details>



This page documents the integration of DREAMPlace, a GPU-accelerated standard cell placement engine, into the Circuit Training framework. DREAMPlace handles the detailed placement of standard cells and soft macros after the reinforcement learning agent places the hard macros. For information about the Circuit Training environment, see [Circuit Environment](#3).

## Overview

DREAMPlace is a deep learning-based placement engine that optimizes standard cell placement to minimize wirelength, routing congestion, and density. In the Circuit Training pipeline, the RL agent places hard macros (large circuit blocks), and then DREAMPlace places the standard cells (smaller components) around those fixed macros.

```mermaid
graph TD
    subgraph "Circuit Training + DREAMPlace Flow"
        RL["RL Agent"] --> |"Places hard macros"| M["Macro Placement"]
        M --> |"Fixed macro positions"| DP["DREAMPlace"]
        DP --> |"Places standard cells"| SC["Standard Cell Placement"]
        SC --> |"Final placement"| Metrics["Evaluate Metrics<br>(wirelength, congestion, density)"]
    end
```

Sources: [circuit_training/dreamplace/dreamplace_core.py:15-16]()

## System Architecture

The DREAMPlace integration consists of three main components that bridge between Circuit Training's PlacementCost (PLC) representation and DREAMPlace's PlaceDB format:

```mermaid
flowchart TD
    subgraph "DREAMPlace Integration Architecture"
        SMP["SoftMacroPlacer<br>(Main Interface)"]
        PC["PlcConverter<br>(Format Conversion)"]
        PPB["PlacedbPlc<br>(Adapter Class)"]
    end
    
    PLC["PlacementCost<br>(Circuit Representation)"]
    DP["DREAMPlace<br>NonLinearPlace"]
    
    PLC --> |"Circuit data"| PC
    PC --> |"Creates"| PlaceDB["PlaceDB<br>(DREAMPlace format)"]
    SMP --> |"Initializes"| PPB
    PPB --> |"Uses"| PC
    SMP --> |"Invokes"| DP
    PlaceDB --> DP
    DP --> |"Optimization results"| PlaceDB
    PPB --> |"Writes back<br>placement results"| PLC
```

Sources: 
- [circuit_training/dreamplace/dreamplace_core.py:28-37]()
- [circuit_training/dreamplace/placedb_plc.py:25-32]()
- [circuit_training/dreamplace/plc_converter.py:423-427]()

## Core Components

### SoftMacroPlacer

The `SoftMacroPlacer` class serves as the main interface for placing soft macros and standard cells using DREAMPlace. It takes a PLC instance, parameters, and an optional hard macro order.

```mermaid
classDiagram
    class SoftMacroPlacer {
        +__init__(plc, params, hard_macro_order, enable_timeout)
        +place() bool
        -_place() bool
    }
    
    SoftMacroPlacer --> PlacedbPlc: uses
    SoftMacroPlacer --> NonLinearPlace: invokes
```

Key methods:
- `__init__`: Initializes the placer with a PLC instance and DREAMPlace parameters
- `place()`: Executes the placement optimization with a timeout mechanism
- `_place()`: Internal method to run the actual DREAMPlace algorithm

Sources:
- [circuit_training/dreamplace/dreamplace_core.py:27-69]()

### PlcConverter

The `PlcConverter` class handles the conversion between PlacementCost and DREAMPlace PlaceDB formats. It converts nodes (macros, standard cells), pins, nets, and other circuit elements.

```mermaid
classDiagram
    class PlcConverter {
        +__init__(regioning)
        +convert(plc, hard_macro_order) PlaceDB
        +update_macro(db, plc, macro_index)
        +update_num_non_movable_macros(db, plc, num_non_movable_macros)
    }
```

Key methods:
- `convert`: Converts a PLC instance to PlaceDB format
- `update_macro`: Updates information about a specific macro
- `update_num_non_movable_macros`: Updates which macros are considered fixed

Sources:
- [circuit_training/dreamplace/plc_converter.py:423-591]()

### PlacedbPlc

The `PlacedbPlc` class serves as a bridge between DREAMPlace's PlaceDB and PlacementCost, managing the conversion and updates between the two formats.

```mermaid
classDiagram
    class PlacedbPlc {
        +__init__(plc, params, hard_macro_order)
        +read_macro_from_plc(plc, macro_index)
        +read_hard_macros_from_plc(plc)
        +update_num_non_movable_macros(plc, num_non_movable_macros)
        +write_movable_locations_to_plc(plc)
        +update_net_weights(plc)
    }
    
    PlacedbPlc --> PlcConverter: uses
```

Key methods:
- `read_hard_macros_from_plc`: Updates hard macro information from PLC to PlaceDB
- `update_num_non_movable_macros`: Configures which macros are fixed vs. movable
- `write_movable_locations_to_plc`: Writes optimized placements back to PLC

Sources:
- [circuit_training/dreamplace/placedb_plc.py:25-91]()

## Data Flow and Conversion Process

The conversion process between PlacementCost and DREAMPlace's PlaceDB format involves several steps:

```mermaid
flowchart TD
    subgraph "Conversion: PLC to PlaceDB"
        A["1. Convert Canvas Information<br>- Width/Height<br>- Grid dimensions"]
        B["2. Convert Nodes<br>- Soft macros<br>- Hard macros<br>- Standard cells<br>- Ports"]
        C["3. Convert Pins and Nets<br>- Pin offsets<br>- Net connections<br>- Net weights"]
        D["4. Convert Blockages<br>- Create dummy nodes<br>for blockage areas"]
        E["5. Setup Regions<br>- Define placement<br>constraints"]
    end
    
    A --> B --> C --> D --> E
```

The conversion handles special cases including:
- Different coordinate representations (center vs. lower-left corner)
- Node classification (movable vs. fixed)
- Virtual pins for signal connections
- Blockage areas restricted for placement

Sources:
- [circuit_training/dreamplace/plc_converter.py:53-63]() (Canvas)
- [circuit_training/dreamplace/plc_converter.py:71-209]() (Nodes)
- [circuit_training/dreamplace/plc_converter.py:304-391]() (Pins and Nets)
- [circuit_training/dreamplace/plc_converter.py:34-43]() (Blockages)
- [circuit_training/dreamplace/plc_converter.py:590-649]() (Regions)

## DREAMPlace Configuration

DREAMPlace requires specific parameters to operate effectively, configured through the `get_dreamplace_params` function:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `iteration` | Number of optimization iterations | 1000 |
| `target_density` | Target cell density (0-1) | 0.425 |
| `learning_rate` | Optimization learning rate | 0.01 |
| `num_bins_x/y` | Grid dimensions for placement | Based on canvas ratio |
| `gpu` | Whether to use GPU acceleration | False |
| `legalize_flag` | Whether to legalize placement | False |
| `stop_overflow` | Overflow threshold to stop | 0.1 |
| `routability_opt_flag` | Enable routing optimization | False |

Sources:
- [circuit_training/dreamplace/dreamplace_util.py:71-149]()

## Usage in Circuit Training

The primary function for using DREAMPlace in Circuit Training is `optimize_using_dreamplace`:

```mermaid
sequenceDiagram
    participant CT as "Circuit Training"
    participant DP as "optimize_using_dreamplace()"
    participant SMP as "SoftMacroPlacer"
    participant NLP as "NonLinearPlace"
    
    CT->>DP: Call with PLC and parameters
    DP->>SMP: Create SoftMacroPlacer
    SMP->>NLP: Run placement optimization
    NLP-->>SMP: Return optimized placement
    SMP->>DP: Placement complete
    DP->>CT: Write results back to PLC
```

This function:
1. Initializes the `SoftMacroPlacer`
2. Configures movable vs. fixed macros
3. Runs the placement optimization
4. Writes the results back to the PLC instance
5. Logs metrics including wirelength, density, and congestion

Sources:
- [circuit_training/dreamplace/dreamplace_core.py:72-112]()

## Command-Line Usage Example

DREAMPlace can be run directly through the `dreamplace_main.py` utility:

```bash
python -m circuit_training.dreamplace.dreamplace_main \
  --netlist_file=path/to/netlist.pb.txt \
  --init_placement=path/to/initial.plc \
  --output_dir=path/to/output \
  --dp_gpu=True \
  --dp_hard_macro_movable=False
```

Key flags:
- `netlist_file`: Path to the circuit netlist
- `init_placement`: Initial placement of macros
- `output_dir`: Where to save results
- `dp_gpu`: Whether to use GPU acceleration
- `dp_hard_macro_movable`: Whether to allow hard macros to move

Sources:
- [circuit_training/dreamplace/dreamplace_main.py:15-90]()

## Integration with Circuit Environment

In the Circuit Training reinforcement learning loop, DREAMPlace is used for standard cell placement after the RL agent places macros:

```mermaid
flowchart TD
    subgraph "RL Environment Loop"
        Agent["RL Agent"] -->|"Action:<br>Place macro"| CE["CircuitEnv"]
        CE -->|"Macro placed"| DP["DREAMPlace<br>Standard Cell Placement"]
        DP -->|"Updated placement"| Reward["Calculate Reward<br>(wirelength, congestion, density)"]
        Reward -->|"Reward"| Agent
    end
```

This separation of concerns allows:
- RL agent to focus on macro placement (fewer, more impactful decisions)
- DREAMPlace to handle detailed standard cell placement (many cells, complex optimization)
- Combined optimization of both placement types

Sources:
- [circuit_training/dreamplace/dreamplace_core.py:72-112]()

## Performance Considerations

Several factors affect DREAMPlace performance and result quality:

1. **Bin size configuration**: The number of bins (grid cells) affects placement granularity and runtime
2. **Target density**: Lower values create more spread-out placements
3. **GPU acceleration**: Significantly improves performance on large designs
4. **Timeout handling**: Prevents hanging on difficult designs
5. **Deterministic mode**: Enables reproducible results

Sources:
- [circuit_training/dreamplace/dreamplace_util.py:59-68]() (Bin size)
- [circuit_training/dreamplace/dreamplace_core.py:60-69]() (Timeout)

## Conclusion

The DREAMPlace integration provides Circuit Training with a powerful standard cell placement engine that complements the reinforcement learning-based macro placement. This hybrid approach leverages the strengths of both techniques, combining reinforcement learning's ability to make strategic macro placement decisions with DREAMPlace's efficient standard cell optimization.

---

