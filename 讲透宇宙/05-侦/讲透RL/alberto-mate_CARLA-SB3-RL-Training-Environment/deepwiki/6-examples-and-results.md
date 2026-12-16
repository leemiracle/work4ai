<!-- source: DeepWiki mcp.deepwiki.com · repo alberto-mate/CARLA-SB3-RL-Training-Environment · page 6 Examples and Results · fetched 2026-12-07 -->

# Examples and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval.csv)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval.png](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval.png)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval_summary.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval_summary.csv)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval.csv)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval.png](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval.png)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval_summary.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval_summary.csv)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_eval_summary.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_eval_summary.csv)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town02_MidRainyNoon_eval.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town02_MidRainyNoon_eval.csv)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town02_MidRainyNoon_eval.png](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town02_MidRainyNoon_eval.png)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town02_MidRainyNoon_eval_summary.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town02_MidRainyNoon_eval_summary.csv)

</details>



This page demonstrates practical training and evaluation results from the CARLA-SB3-RL-Training-Environment, showcasing how trained reinforcement learning agents perform across different scenarios and weather conditions. The examples include detailed performance metrics, evaluation visualizations, and analysis of agent behavior in various CARLA simulation environments.

For information about the training pipeline that generates these results, see [Training Script](#2.2). For details about the evaluation system that produces these metrics, see [Evaluation Pipeline](#2.4).

## Training Configuration Examples

The results shown are primarily from a Soft Actor-Critic (SAC) agent with the model identifier `SAC_1684397856_idBEST`, trained for 3,200,000 timesteps. This demonstrates a successful long-term training run using the system's experiment orchestration capabilities.

### Model Naming Convention

The evaluation files follow a structured naming pattern:
- `model_{timesteps}_steps_{town}_{weather}_eval.csv` - Detailed step-by-step data
- `model_{timesteps}_steps_{town}_{weather}_eval.png` - Visualization plots  
- `model_{timesteps}_steps_{town}_{weather}_eval_summary.csv` - Aggregated metrics

```mermaid
graph TB
    subgraph "Training Process"
        TrainPy["train.py"]
        ConfigPy["config.py"]
        SB3Algo["SAC Algorithm"]
        
        TrainPy --> ConfigPy
        ConfigPy --> SB3Algo
        SB3Algo --> ModelFile["SAC_1684397856_idBEST-3200000.zip"]
    end
    
    subgraph "Evaluation Process"
        EvalPy["eval.py"]
        ModelFile --> EvalPy
        EvalPy --> DetailedCSV["*_eval.csv"]
        EvalPy --> SummaryCSV["*_eval_summary.csv"]
        EvalPy --> PlotPNG["*_eval.png"]
    end
    
    subgraph "Environment Scenarios"
        Town01Clear["Town01_ClearNoon"]
        Town01Rainy["Town01_MidRainyNoon"]
        Town02Rainy["Town02_MidRainyNoon"]
        
        EvalPy --> Town01Clear
        EvalPy --> Town01Rainy
        EvalPy --> Town02Rainy
    end
```

**Model Performance Workflow**  
*Sources: tensorboard/SAC_1684397856_idBEST/eval/*

## Evaluation Scenarios and Results

The trained agent was evaluated across multiple scenarios to test generalization and robustness:

### Performance Summary by Scenario

| Scenario | Total Distance | Total Reward | Success Rate | Speed Mean (km/h) | Center Deviation |
|----------|---------------|--------------|--------------|-------------------|------------------|
| Town01 ClearNoon | 1194.45m | 2340.42 | 60% | 21.41 | 0.192 |
| Town01 MidRainyNoon | 394.72m | 394.33 | 0% | 19.56 | 0.583 |
| Town02 MidRainyNoon | 961.31m | 1442.49 | 60% | 20.61 | 0.318 |
| Town01 (Average) | 1371.48m | 2697.62 | 100% | 20.49 | 0.159 |

### Detailed Metrics Analysis

The evaluation system captures comprehensive metrics for each timestep:

**Core Performance Metrics:**
- `total_distance` - Distance traveled by the vehicle
- `total_reward` - Cumulative reward from reward functions
- `speed_mean` / `speed_std` - Vehicle velocity statistics
- `center_dev_mean` / `center_dev_std` - Lane centering performance
- `success` - Route completion status

**Step-level Data Fields:**
- `throttle`, `steer` - Control actions from the agent
- `vehicle_location_x`, `vehicle_location_y` - Vehicle position
- `reward` - Instantaneous reward value
- `distance` - Cumulative distance traveled
- `speed` - Current vehicle speed
- `center_dev` - Distance from lane center
- `angle_next_waypoint` - Angular deviation to next waypoint
- `waypoint_x`, `waypoint_y` - Target waypoint coordinates

```mermaid
graph LR
    subgraph "CarlaRouteEnv Data Flow"
        Agent["RL Agent"] --> Actions["throttle, steer"]
        Actions --> CarlaEnv["CarlaRouteEnv"]
        CarlaEnv --> Observations["vehicle_location, speed, etc."]
        CarlaEnv --> RewardFn["reward_functions.py"]
        RewardFn --> Reward["reward, center_dev, distance"]
    end
    
    subgraph "Evaluation Recording"
        Observations --> EvalLogger["eval.py Logger"]
        Reward --> EvalLogger
        EvalLogger --> StepData["Step-by-step CSV"]
        EvalLogger --> SummaryStats["Episode summaries"]
        EvalLogger --> Visualizations["Performance plots"]
    end
```

**Evaluation Data Collection Pipeline**  
*Sources: tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval.csv, tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval_summary.csv*

## Performance Analysis

### Weather Impact on Performance

The results demonstrate significant performance differences across weather conditions:

**Clear Weather Performance (Town01 ClearNoon):**
- High success rate (60-100% depending on episodes)
- Consistent speed maintenance (~21 km/h average)
- Good lane centering (0.192 average deviation)
- Stable reward accumulation

**Rainy Weather Challenges (MidRainyNoon):**
- Reduced performance in Town01 (0% success rate)
- Increased center deviation (0.583 vs 0.192)
- Lower average speeds and more variable control

### Cross-Town Generalization

The agent shows different adaptation patterns across CARLA towns:

**Town01 vs Town02 Comparison:**
- Town02 shows better adaptation to rainy conditions (60% vs 0% success)
- Similar speed profiles (~20.6 km/h average)
- Different route complexity and environmental challenges

```mermaid
graph TD
    subgraph "Performance Factors"
        Weather["Weather Conditions"]
        Town["Town Layout"]
        Route["Route Complexity"]
        
        Weather --> ClearGood["Clear: Good Performance"]
        Weather --> RainyPoor["Rainy: Degraded Performance"]
        
        Town --> Town01["Town01: Familiar"]
        Town --> Town02["Town02: Generalization Test"]
        
        Route --> Waypoints["Waypoint Following"]
        Route --> Centering["Lane Centering"]
    end
    
    subgraph "Evaluation Metrics"
        ClearGood --> HighSuccess["60-100% Success Rate"]
        RainyPoor --> LowSuccess["0-60% Success Rate"]
        
        Town01 --> FamiliarPerf["Consistent Rewards"]
        Town02 --> GenPerf["Variable Performance"]
        
        Waypoints --> AngleError["angle_next_waypoint"]
        Centering --> CenterDev["center_dev measurement"]
    end
```

**Environmental Factors Impact on Agent Performance**  
*Sources: tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_eval_summary.csv, tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town02_MidRainyNoon_eval_summary.csv*

## Evaluation Visualization

The system generates comprehensive visualization plots showing agent behavior over time. These plots typically include:

### Standard Evaluation Plots

The generated `.png` files contain multi-panel visualizations showing:

1. **Vehicle Trajectory** - Top-down view of the vehicle path through the environment
2. **Speed Profile** - Vehicle speed over time during the episode
3. **Control Actions** - Throttle and steering inputs from the agent
4. **Reward Signal** - Instantaneous and cumulative reward progression
5. **Lane Centering** - Distance from lane center throughout the route

### Interpreting Results

**Successful Episodes Characteristics:**
- Smooth trajectory following the planned route
- Consistent speed maintenance around 20-22 km/h
- Low center deviation values (< 0.2m typically)
- Steady positive reward accumulation
- Completion of the full route

**Failed Episodes Indicators:**
- Erratic trajectory or early termination
- Highly variable speed profiles
- Large center deviations (> 0.5m)
- Negative or stagnant reward trends
- Incomplete route coverage

Sources: *tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval.png, tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval.png*

## Model Checkpoint Usage

The evaluation results demonstrate how to use saved model checkpoints with the system:

### Loading and Evaluating Models

Models are saved with timestep information in the filename (`SAC_1684397856_idBEST-3200000`), allowing for:

- **Progressive evaluation** - Testing models at different training stages
- **Checkpoint comparison** - Comparing performance across training duration
- **Reproducible results** - Consistent evaluation using the same model weights

The evaluation system automatically handles model loading and produces standardized output formats for analysis and comparison across different experiments.

Sources: *tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval.csv:306-400*

---

