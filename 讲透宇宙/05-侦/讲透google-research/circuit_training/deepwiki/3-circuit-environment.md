<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/circuit_training · page 3 Circuit Environment · fetched 2026-11-24 -->

# Circuit Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [circuit_training/environment/environment.py](circuit_training/environment/environment.py)
- [circuit_training/environment/environment_test.py](circuit_training/environment/environment_test.py)
- [circuit_training/environment/observation_config.py](circuit_training/environment/observation_config.py)
- [circuit_training/environment/observation_config_test.py](circuit_training/environment/observation_config_test.py)
- [circuit_training/environment/observation_extractor.py](circuit_training/environment/observation_extractor.py)
- [circuit_training/environment/observation_extractor_test.py](circuit_training/environment/observation_extractor_test.py)

</details>



The Circuit Environment is the reinforcement learning (RL) environment at the core of the Circuit Training system. It allows RL agents to optimize the placement of integrated circuit components, particularly focusing on macro blocks. The environment handles observation construction, action processing, reward calculation, and integration with analytical placers to complete circuit placement.

For information about the Placement Cost API used by this environment, see [Placement Cost and Utilities](#3.1).

```mermaid
graph TD
    subgraph "Circuit Environment Components"
        CEnv["CircuitEnv"]
        ObsExt["ObservationExtractor"]
        ObsCfg["ObservationConfig"]
        PLC["PlacementCost Client"]
        Reward["cost_info_function\n(Reward Function)"]
        
        AnaPlacer["Analytical Placers"]
        AnaPlacer --> FD["Force-Directed"]
        AnaPlacer --> DP["DREAMPlace"]
        AnaPlacer --> CD["Coordinate Descent"]
    end
    
    CEnv -- "uses" --> ObsExt
    CEnv -- "configures" --> ObsCfg
    ObsExt -- "uses" --> ObsCfg
    CEnv -- "manipulates" --> PLC
    CEnv -- "evaluates with" --> Reward
    CEnv -- "calls" --> AnaPlacer
    
    Circuit[/"Circuit Netlist"/] --> CEnv
    Agent[/"RL Agent"/] -- "takes action" --> CEnv
    CEnv -- "provides observation" --> Agent
    CEnv -- "provides reward" --> Agent
    CEnv -- "produces" --> FinalPlacement[/"Optimized Placement"/]
```

Sources: [circuit_training/environment/environment.py:133-175](), [circuit_training/environment/environment.py:586-606]()

## Overview and Key Concepts

The CircuitEnv class implements a Gym-compatible environment for circuit placement optimization. Key concepts include:

- **Macro Placement**: The primary task is placing macro blocks (large circuit components) on a grid
- **Standard Cell Placement**: After macros are placed, analytical placers handle standard cells
- **Reward Function**: Based on circuit quality metrics like wirelength, congestion, and density
- **Action Space**: Discrete grid positions where macros can be placed
- **Observation Space**: Complex feature set representing circuit state and placement constraints

```mermaid
flowchart TB
    subgraph "Circuit Environment Flow"
        direction TB
        Start["initialize(netlist_file, init_placement)"] --> Reset["env.reset()"]
        Reset --> ObsLoop["Get Observation"]
        ObsLoop --> AgentAction["Agent Selects Action"]
        AgentAction --> Step["env.step(action)"]
        Step --> PlaceMacro["Place Current Macro"]
        PlaceMacro --> CheckDone{"All Macros\nPlaced?"}
        CheckDone -- "No" --> ObsLoop
        CheckDone -- "Yes" --> AnalyticalPlace["Run Analytical Placer\nfor Standard Cells"]
        AnalyticalPlace --> CalculateReward["Calculate Final Reward"]
        CalculateReward --> Output["Output Final Placement"]
    end
```

Sources: [circuit_training/environment/environment.py:538-551](), [circuit_training/environment/environment.py:608-659]()

## Environment Initialization

The CircuitEnv class takes several parameters that control its behavior:

| Parameter | Description |
|-----------|-------------|
| netlist_file | Path to the circuit netlist file |
| init_placement | Path to the initial placement file |
| std_cell_placer_mode | Mode for standard cell placement ('fd' or 'dreamplace') |
| cost_info_fn | Function that calculates the reward |
| node_order | Order in which nodes are placed |
| cd_finetune | Whether to run coordinate descent for fine-tuning |
| save_placement | Whether to save final placement |

During initialization, the environment:
1. Creates a PlacementCost object to represent the circuit
2. Extracts macro indices and grid dimensions
3. Determines the sequence of macros to place
4. Sets up observation extraction through ObservationExtractor
5. Initializes the environment state through reset()

Sources: [circuit_training/environment/environment.py:138-302]()

## Observation System

The observation system has three main components:

1. **ObservationConfig**: Defines observation shapes and spaces
2. **ObservationExtractor**: Extracts features from the circuit state
3. **Features**: Both static (unchanging) and dynamic (changing with each step)

```mermaid
graph TD
    subgraph "Observation Construction"
        ObsExtractor["ObservationExtractor"]
        
        subgraph "Static Features"
            NetlistMeta["Netlist Metadata\n- num_edges\n- num_macros\n- routing_resources"]
            GraphAdj["Graph Adjacency\n- sparse_adj_i/j\n- edge_weights\n- edge_counts"]
            NodeStatic["Node Features\n- macros_w/h\n- node_types"]
        end
        
        subgraph "Dynamic Features"
            NodeLoc["Node Locations\n- locations_x/y\n- is_node_placed"]
            CurrNode["Current Node\n- current_node"]
            Heatmaps["Heatmaps\n- fake_net_heatmap\n- packing_heatmap"]
            ActionMask["Action Mask\n- mask"]
        end
    end
    
    PLC["PlacementCost"] --> ObsExtractor
    ObsExtractor --> StaticFeat["get_static_features()"]
    ObsExtractor --> DynamicFeat["get_dynamic_features()"]
    
    StaticFeat --> NetlistMeta
    StaticFeat --> GraphAdj
    StaticFeat --> NodeStatic
    
    DynamicFeat --> NodeLoc
    DynamicFeat --> CurrNode
    DynamicFeat --> Heatmaps
    DynamicFeat --> ActionMask
    
    NetlistMeta --> FinalObs["Final Observation"]
    GraphAdj --> FinalObs
    NodeStatic --> FinalObs
    NodeLoc --> FinalObs
    CurrNode --> FinalObs
    Heatmaps --> FinalObs
    ActionMask --> FinalObs
```

Sources: [circuit_training/environment/observation_config.py:81-216](), [circuit_training/environment/observation_extractor.py:29-646]()

### Static Features

Static features remain constant throughout an episode:

- **Netlist Metadata**: Information about the overall circuit structure
- **Graph Adjacency**: Connectivity between circuit components
- **Node Features**: Properties of each macro (width, height, type)

These features are extracted once during environment initialization.

Sources: [circuit_training/environment/observation_config.py:31-66](), [circuit_training/environment/observation_extractor.py:119-146]()

### Dynamic Features

Dynamic features change with each step:

- **Node Locations**: Current positions of all placed nodes
- **Current Node**: Index of the node currently being placed
- **Heatmaps**: Visual representations of placement considerations
  - **Fake Net Heatmap**: Highlights locations with good connectivity
  - **Packing Heatmap**: Highlights locations near macros of the same size
- **Action Mask**: Binary mask indicating valid placement positions

These features are updated at each environment step.

Sources: [circuit_training/environment/observation_config.py:68-77](), [circuit_training/environment/observation_extractor.py:593-646]()

## Action Space and Placement Mechanism

The action space is a discrete space representing grid positions on the placement canvas:

```python
@property
def action_space(self) -> gym.spaces.Space:
    return gym.spaces.Discrete(self._observation_config.max_grid_size**2)
```

When an agent selects an action, it translates to a grid position. The environment:
1. Checks if the action is valid using the current mask
2. Translates the position from padded to original canvas coordinates
3. Places the current macro at that position
4. Increments to the next macro

```mermaid
graph TD
    Agent[/"Agent"/] -- "action (integer index)" --> Step["env.step(action)"]
    
    subgraph "Action Processing"
        CheckValid{"Is action valid?\n(mask[action] == 1)"}
        CheckValid -- "No" --> RaiseError["Raise InfeasibleActionError"]
        CheckValid -- "Yes" --> Translate["Translate to original canvas"]
        Translate --> PlaceNode["plc.place_node(node_index, action)"]
        PlaceNode --> Increment["current_node += 1"]
        Increment --> CheckDone{"Is episode done?"}
    end
    
    Step --> CheckValid
    CheckDone -- "Yes (all macros placed)" --> AnalyticalPlacer["Run analytical_placer()"]
    CheckDone -- "No (more macros to place)" --> GetObs["Generate new observation"]
    CheckDone -- "Yes (infeasible state)" --> Infeasible["Handle infeasible state"]
    
    AnalyticalPlacer --> CalculateReward["Calculate reward"]
    Infeasible --> CalculateReward
    GetObs --> Return["Return (obs, reward, done, info)"]
    CalculateReward --> Return
    
    Return --> Agent
```

Sources: [circuit_training/environment/environment.py:553-585](), [circuit_training/environment/environment.py:608-659]()

## Reward Mechanism

The reward is calculated based on the quality of the final circuit placement, with three main components:

1. **Wirelength**: Total length of all wires connecting components
2. **Congestion**: Measure of routing congestion in high-density areas
3. **Density**: Distribution of components across the canvas

```mermaid
graph TD
    subgraph "cost_info_function"
        IsDone{"done == True?"}
        IsDone -- "No" --> ZeroReward["Return 0.0"]
        IsDone -- "Yes" --> GetCosts["Calculate costs"]
        
        GetCosts --> WireLength["wirelength = plc.get_cost()"]
        GetCosts --> Congestion["congestion = plc.get_congestion_cost()"]
        GetCosts --> Density["density = plc.get_density_cost()"]
        
        WireLength -- "* wirelength_weight" --> Combine["Weighted sum"]
        Congestion -- "* congestion_weight" --> Combine
        Density -- "* density_weight" --> Combine
    end
    
    Combine --> ProxyCost["proxy_cost"]
    CircuitEnv["CircuitEnv.step()"] -- "Calls" --> cost_info_function
    ProxyCost -- "Negated (-cost)" --> Reward["Final reward"]
    Reward --> Agent[/"Agent"/]
```

The environment uses a sparse reward structure - zero reward for intermediate steps and the final placement quality as the terminal reward.

Sources: [circuit_training/environment/environment.py:83-129]()

## Analytical Placers

After the RL agent places all macros, the environment uses analytical placers to place the standard cells:

### Force-Directed Placement (FD)

A physics-based algorithm that treats connections as springs and places components to minimize spring energy.

### DREAMPlace

An integrated placement optimization tool that uses deep learning techniques to accelerate analytical placement.

### Coordinate Descent (CD)

A fine-tuning algorithm that optimizes macro orientations after initial placement.

```mermaid
flowchart TD
    subgraph "analytical_placer()"
        CheckMode{"std_cell_placer_mode?"}
        CheckMode -- "'dreamplace'" --> DreamPlace["DREAMPlace\n1. Update placedb with fixed macros\n2. Run placement algorithm\n3. Write locations back to plc"]
        CheckMode -- "'fd'" --> FD["Force-Directed\nRun fd_placement_schedule()"]
    end
    
    subgraph "Circuit Environment"
        Step["step()"] -- "When done=True" --> Analytical["analytical_placer()"]
        Cost["Calculate final cost/reward"]
        CD{"cd_finetune?"}
    end
    
    Analytical --> Cost
    Cost -- "If best so far" --> CD
    CD -- "Yes" --> CDFine["Run Coordinate Descent"]
    CD -- "No" --> SavePlace["Save placement"]
    CDFine --> SavePlace
    
    DreamPlace --> Circuit
    FD --> Circuit
    Circuit("Circuit with placed\nmacros and standard cells")
```

Sources: [circuit_training/environment/environment.py:586-606](), [circuit_training/environment/environment.py:438-447]()

## Integration with Training System

The Circuit Environment is designed to work with the TF-Agents reinforcement learning framework:

```mermaid
graph TD
    subgraph "Training System Integration"
        CircuitEnv["CircuitEnv"] --> GymWrapper["suite_gym.wrap_env()"]
        GymWrapper --> ActionClipWrapper["ActionClipWrapper"]
        ActionClipWrapper --> TFPyEnv["TFPyEnvironment"]
        
        TFPyEnv --> PPOCollector["PPO Collector\n(Experience Collection)"]
        TFPyEnv --> Evaluator["Policy Evaluator"]
        
        PPOCollector --> ReverbBuffer["Reverb Replay Buffer"]
        ReverbBuffer --> PPOLearner["PPO Learner\n(Policy Update)"]
        PPOLearner --> Policy["Updated Policy"]
        
        Policy --> PPOCollector
        Policy --> Evaluator
    end
```

The `create_circuit_environment()` function wraps the CircuitEnv in Gym and TF-Agents wrappers for compatibility with the training pipeline.

Sources: [circuit_training/environment/environment.py:663-675]()

## Key Environment Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| std_cell_placer_mode | 'fd' | Analytical placer for standard cells ('fd' or 'dreamplace') |
| wirelength_weight | 1.0 | Weight of wirelength in reward calculation |
| density_weight | 1.0 | Weight of density in reward calculation |
| congestion_weight | 0.5 | Weight of congestion in reward calculation |
| save_placement | False | Whether to save final placements |
| cd_finetune | False | Run coordinate descent fine-tuning |
| max_grid_size | 128 | Maximum grid size for the observation space |

Sources: [circuit_training/environment/environment.py:83-129](), [circuit_training/environment/environment.py:138-175](), [circuit_training/environment/observation_config.py:88-96]()

## Performance Considerations

The environment includes metrics to track performance:
- **DREAMPLACE_RUNTIME**: Time spent in DREAMPlace analytical placement
- **TOTAL_EPISODE_RUNTIME**: Total time for the complete episode

Handling infeasible states is important for performance:
- If an agent takes an invalid action, an `InfeasibleActionError` is raised
- If no valid actions remain during placement, the episode terminates with `INFEASIBLE_REWARD`
- The `mixed_size_dp_at_infeasible` parameter allows running DREAMPlace mixed-size placement when encountering an infeasible state

Sources: [circuit_training/environment/environment.py:42-44](), [circuit_training/environment/environment.py:46-65](), [circuit_training/environment/environment.py:136-137]()

---

