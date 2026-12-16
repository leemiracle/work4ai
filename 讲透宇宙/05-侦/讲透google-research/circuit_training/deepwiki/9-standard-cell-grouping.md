<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/circuit_training · page 9 Standard Cell Grouping · fetched 2026-11-24 -->

# Standard Cell Grouping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [circuit_training/environment/placement_util_test.py](circuit_training/environment/placement_util_test.py)
- [circuit_training/grouping/README.md](circuit_training/grouping/README.md)
- [circuit_training/grouping/grouper.py](circuit_training/grouping/grouper.py)
- [circuit_training/grouping/grouper_main.py](circuit_training/grouping/grouper_main.py)
- [docs/BLOCKAGE.md](docs/BLOCKAGE.md)

</details>



## Purpose and Scope

Standard cell grouping (also called clustering) is a preprocessing step in the circuit training workflow that reduces placement complexity by clustering standard cells into larger units called "soft macros". This process transforms the placement problem from potentially millions of individual standard cells to hundreds of soft macros, making the optimization more tractable while preserving essential circuit connectivity characteristics.

Standard cell grouping serves as a critical bridge between the raw netlist input and the circuit environment that the reinforcement learning agent interacts with. For information about how this fits into the larger placement workflow, see [Circuit Environment](#3).

## Standard Cell Grouping Workflow

**Standard Cell Grouping Process Flow**

```mermaid
flowchart TD
    A["Original Netlist"] --> B["Create PlacementCost Object"]
    B --> C["Disconnect High-Fanout Nets"]
    C --> D["Add Blockages"]
    D --> E["Select Grid Size"]
    E --> F["Setup Fixed Groups"]
    F --> G["Run hMETIS Partitioning"]
    G --> H["Break Up Widespread Groups"]
    H --> I["Merge Small Adjacent Groups"]
    I --> J["Write New Netlist with Soft Macros"]
    J --> K["Create New PlacementCost Object"]
    K --> L["Legalize Placement"]
    L --> M["Final Netlist & Placement"]

    style A fill:#f9f9f9,stroke:#333
    style M fill:#f9f9f9,stroke:#333
```

Sources: [circuit_training/grouping/grouper.py:492-573](), [circuit_training/grouping/grouper.py:93-162]()

## Key Components

### Grouping Class

The `Grouping` class is the central component that manages the assignment of standard cells to groups and provides methods to manipulate these groups.

```mermaid
classDiagram
    class Grouping {
        +set_cell_area_utilization(float)
        +setup_fixed_groups(int)
        +write_metis_file(string)
        +write_metis_fix_file(string)
        +get_node_group(int)
        +set_node_group(int, int)
        +ungroup_node(int)
        +breakup_groups(float)
        +merge_small_adj_close_groups(int, float)
        +write_grouped_netlist(string)
        +spread_metric(int)
        +group_ids()
        +num_groups()
    }
```

Sources: [circuit_training/grouping/grouper.py:119-121](), [circuit_training/grouping/grouper.py:209-213]()

### hMETIS Integration

The system uses hMETIS (a hypergraph partitioning tool) to partition standard cells into groups based on connectivity.

**hMETIS Partitioning Process**

```mermaid
flowchart TD
    A["Grouping.write_metis_file()"] --> B["metis_input file"]
    C["Grouping.write_metis_fix_file()"] --> D["metis_input.fix file"]
    B --> E["hmetis_util.call_hmetis()"]
    D --> E
    E --> F["metis_output file"]
    F --> G["update_groups_using_metis_output()"]
    G --> H["Grouping object with updated groups"]
```

Sources: [circuit_training/grouping/grouper.py:134-150](), [circuit_training/grouping/grouper.py:309-327]()

### Group Refinement Process

After initial partitioning by hMETIS, groups are refined through two key operations:

**Group Break-up and Merge Process**

```mermaid
flowchart TD
    A["Initial Groups"] --> B["Calculate Break-up Threshold\nget_break_up_threshold()"]
    B --> C["Break Up Widespread Groups\ngrp.breakup_groups()"]
    C --> D["Calculate Merge Threshold\nBased on average nodes per group"]
    D --> E["Merge Small Adjacent Groups\ngrp.merge_small_adj_close_groups()"]
    E --> F["Final Refined Groups"]
```

Sources: [circuit_training/grouping/grouper.py:215-221](), [circuit_training/grouping/grouper.py:377-416](), [circuit_training/grouping/grouper.py:165-172]()

## Configuration Parameters

The standard cell grouping process is controlled by several key parameters:

| Parameter | Description | Default | Reference |
|-----------|-------------|---------|-----------|
| `num_groups` | Number of standard cell groups (soft macros) to create | 500 | [circuit_training/grouping/grouper.py:70]() |
| `fixed_logic_levels` | Levels of logic to traverse for fixed groups assignment | 1 | [circuit_training/grouping/grouper.py:36-39]() |
| `cell_area_utilization` | Target utilization for soft macro areas (e.g., 0.5 means 50% utilization) | 0.5 | [circuit_training/grouping/grouper.py:58-61]() |
| `breakup` | Whether to break up groups after hMETIS partitioning | True | [circuit_training/grouping/grouper.py:45]() |
| `auto_grid_size` | Choose number of columns and rows automatically | True | [circuit_training/grouping/grouper.py:41-44]() |
| `blockage_file` | File specifying floorplan blockages | None | [circuit_training/grouping/grouper.py:64-68]() |
| `macro_boundary_x_spacing` | Macro-to-boundary x spacing in microns | None | [circuit_training/grouping/grouper.py:52-53]() |
| `macro_boundary_y_spacing` | Macro-to-boundary y spacing in microns | None | [circuit_training/grouping/grouper.py:55-56]() |

Sources: [circuit_training/grouping/grouper.py:35-77]()

## Detailed Workflow Components

### 1. Initial Setup and Preprocessing

The process begins with creating a `PlacementCost` object from the input netlist. This object provides an interface to manipulate and evaluate circuit placements.

**PlacementCost Object Creation and Setup**

```mermaid
flowchart TD
    A["Input Netlist"] --> B["create_placement_cost()\nCreates PlacementCost object"]
    B --> C["disconnect_high_fanout_nets()\nRemoves nets with high fan-out"]
    C --> D["add_blockage()\nAdds placement blockages"]
    
    subgraph "If auto_grid_size is True"
        D --> E["select_grid_size()\nSets optimal grid dimensions"]
    end
    
    E --> F["PlacementCost ready for grouping"]
```

Sources: [circuit_training/grouping/grouper.py:515-531](), [circuit_training/grouping/grouper.py:434-471](), [circuit_training/grouping/grouper.py:474-489]()

1. **Create `PlacementCost` Object**: Initializes the placement representation from the netlist file.
2. **Disconnect High-Fanout Nets**: Removes nets with many connections to avoid skewing the grouping.
3. **Add Blockages**: Adds areas where macros cannot be placed, if a blockage file is provided.
4. **Select Grid Size**: Automatically determines the optimal grid dimensions for placement.

### 2. Partitioning with hMETIS

The core of the grouping process uses hMETIS to partition the standard cells into groups based on connectivity.

**Partitioning Process Details**

```mermaid
flowchart TD
    A["MetaNetlist from original netlist"] --> B["Create Grouping object"]
    B --> C["Set cell area utilization"]
    C --> D["Setup fixed groups"]
    D --> E["Write Metis input files"]
    E --> F["Call hMETIS for partitioning"]
    F --> G["Update groups based on Metis output"]
    G --> H["Write new netlist with grouped cells"]
```

Sources: [circuit_training/grouping/grouper.py:93-162](), [circuit_training/grouping/grouper.py:110-120](), [circuit_training/grouping/grouper.py:140-150]()

1. **Create `Grouping` Object**: Initializes the grouping representation from the meta-netlist.
2. **Setup Fixed Groups**: Assigns initial groups based on connectivity (using `fixed_logic_levels`).
3. **Write Metis Files**: Creates input files for hMETIS, including fixed group constraints.
4. **Run hMETIS**: Calls the external hMETIS tool to partition the netlist.
5. **Update Groups**: Updates the group assignments based on hMETIS output.

### 3. Group Refinement

After initial partitioning, groups are refined to improve quality.

**Group Break-up Process**

```mermaid
flowchart LR
    A["Calculate break_up_threshold\nBased on canvas area"] --> B["Identify widespread groups\nUsing spread_metric()"]
    B --> C["Split widespread groups\ninto smaller groups"]
```

Sources: [circuit_training/grouping/grouper.py:165-172](), [circuit_training/grouping/grouper.py:377-402]()

**Group Merge Process**

```mermaid
flowchart LR
    A["Calculate merge_threshold\nBased on average group size"] --> B["Identify small groups\nFewer nodes than threshold"]
    B --> C["Find adjacent close groups\nWithin closeness distance"] 
    C --> D["Merge small groups\nwith adjacent ones"]
```

Sources: [circuit_training/grouping/grouper.py:403-416]()

1. **Break Up Widespread Groups**: Groups that span a large area are split to improve locality.
2. **Merge Small Adjacent Groups**: Small groups are merged with nearby groups to reduce fragmentation.

### 4. Output Generation

The final step creates the output netlist and placement files.

```mermaid
flowchart TD
    A["Refined Groups"] --> B["Write grouped netlist\nwith soft macros"]
    B --> C["Create new PlacementCost\nfrom grouped netlist"]
    C --> D["Legalize placement"]
    D --> E["Save legalized placement"]
```

Sources: [circuit_training/grouping/grouper.py:224-229](), [circuit_training/grouping/grouper.py:234-255](), [circuit_training/grouping/grouper.py:561-571]()

1. **Write Grouped Netlist**: Creates a new netlist with standard cells grouped into soft macros.
2. **Create New PlacementCost**: Initializes a placement representation from the grouped netlist.
3. **Legalize Placement**: Ensures the placement satisfies design rules.
4. **Save Placement**: Writes the final placement to a file.

## Running Standard Cell Grouping

The standard cell grouping process is executed using the `grouper_main.py` script:

```bash
python circuittraining/grouping/grouper_main \
--output_dir=/path/to/output \
--netlist_file=/path/to/netlist.pb.txt \
--block_name=block_name \
--hmetis_dir=/path/to/hmetis \
--plc_wrapper_main=/path/to/plc_wrapper_main \
[additional parameters]
```

Sources: [circuit_training/grouping/grouper_main.py:24-28](), [circuit_training/grouping/README.md:50-61]()

## Output and Metrics

After successful grouping, the system produces:

1. **Grouped Netlist**: A new netlist with standard cells grouped into soft macros
2. **Initial Placement**: Initial placement of the grouped netlist
3. **Legalized Placement**: Placement refined to satisfy design rules
4. **Metrics**: Wirelength, congestion, and density metrics

**Example Output Metrics:**
```
Wirelength: 4066003.636051
Wirelength cost: 0.248466
Congestion cost: 1.662051
Overlap cost: 0.000034
```

Sources: [circuit_training/grouping/README.md:66-77](), [circuit_training/grouping/grouper.py:419-423]()

The metrics of a clustered netlist should be within a small margin of the original unclustered netlist, indicating that the clustering effectively preserves the circuit's characteristics.

## Integration with Circuit Training

The standard cell grouping output provides a simplified netlist for the reinforcement learning environment:

**Standard Cell Grouping in Circuit Training System**

```mermaid
flowchart LR
    A["Raw Netlist\n(Millions of cells)"] --> B["Standard Cell Grouping\ngrouper.py"]
    B --> C["Simplified Netlist\n(Hundreds of soft macros)"]
    C --> D["Circuit Environment\nFor RL training"]
    D --> E["PPO Agent\nOptimizes placement"]
    E --> F["Final Placement"]
```

Sources: [circuit_training/grouping/grouper.py:492-573]()

By reducing the placement problem from millions of standard cells to hundreds of soft macros, the standard cell grouping process makes the placement optimization more tractable for reinforcement learning approaches while preserving essential connectivity properties.