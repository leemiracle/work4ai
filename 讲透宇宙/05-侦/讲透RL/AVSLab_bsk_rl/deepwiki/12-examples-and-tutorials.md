<!-- source: DeepWiki mcp.deepwiki.com · repo AVSLab/bsk_rl · page 12 Examples and Tutorials · fetched 2026-12-07 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/conf.py](docs/source/conf.py)
- [examples/_default.rst](examples/_default.rst)
- [examples/training_with_shield.ipynb](examples/training_with_shield.ipynb)

</details>



This page provides an overview of the example notebooks and scripts included with `bsk_rl`. These examples demonstrate various capabilities of the framework, from basic single-satellite scenarios to advanced multi-agent training with safety shields. Examples are organized by complexity and application domain, with complete working code that can be run directly or adapted for custom scenarios.

For detailed API documentation of the components used in these examples, see the following pages:
- Environment configuration: [Environment Configuration](#2.4)
- Satellite design: [Creating Custom Satellites](#3.4)
- Custom observations: [Creating Custom Observations](#4.3)
- Custom actions: [Creating Custom Actions](#5.3)
- Custom rewards: [Creating Custom Rewards](#6.5)
- RLlib integration: [RLlib Integration](#10)

---

## Example Organization

Examples are located in the `examples/` directory and organized into four main categories based on their focus and complexity level.

### Example Categories

| Category | Description | Complexity | Key Topics |
|----------|-------------|------------|------------|
| **Environments** | Basic environment setup and configuration patterns | Beginner | Gymnasium API, satellite configuration, environment wrappers |
| **Earth Observation** | Agile imaging satellite scenarios with cloud cover and visibility constraints | Intermediate | Imaging missions, target prioritization, atmospheric effects |
| **RSO Inspection** | Proximity operations and resident space object inspection | Advanced | Relative motion dynamics, surface coverage, deputy-chief configurations |
| **Training** | RL training configurations with RLlib, including advanced features | Advanced | Distributed training, semi-MDP discounting, safety shields, curriculum learning |

The category organization maps to the documentation structure defined in [examples/_default.rst:1-42]().

```mermaid
graph TB
    subgraph "Example Categories"
        ENV["Environments<br/>examples/simple_environment.ipynb<br/>examples/satellite_configuration.ipynb<br/>examples/multiagent_envs.ipynb"]
        EO["Earth Observation<br/>examples/cloud_environment.ipynb<br/>examples/aeos.ipynb"]
        RSO["RSO Inspection<br/>examples/rso_inspection.ipynb"]
        TRAIN["Training<br/>examples/rllib_training.ipynb<br/>examples/training_with_shield.ipynb"]
    end
    
    subgraph "Core Components Used"
        SAT["Satellite Classes<br/>ImagingSatellite<br/>CustomSatComposed"]
        OBS["Observation Specs<br/>SatProperties<br/>OpportunityProperties<br/>Eclipse"]
        ACT["Action Specs<br/>Charge, Image<br/>Downlink, Desat"]
        SCENARIO["Scenarios<br/>UniformTargets<br/>CityTargets<br/>RSOPoints"]
        REWARD["Rewards<br/>UniqueImageReward<br/>ComposedReward"]
        RLLIB["RLlib Extensions<br/>TimeDiscountedGAEPPOLearner<br/>WrappedEpisodeDataCallbacks"]
    end
    
    ENV --> SAT
    ENV --> OBS
    ENV --> ACT
    ENV --> SCENARIO
    
    EO --> SAT
    EO --> OBS
    EO --> ACT
    EO --> SCENARIO
    EO --> REWARD
    
    RSO --> SAT
    RSO --> OBS
    RSO --> ACT
    RSO --> SCENARIO
    RSO --> REWARD
    
    TRAIN --> SAT
    TRAIN --> OBS
    TRAIN --> ACT
    TRAIN --> SCENARIO
    TRAIN --> REWARD
    TRAIN --> RLLIB
```

**Diagram: Example Categories and Core Components**

Sources: [examples/_default.rst:1-42]()

---

## Common Example Workflow

Most examples follow a consistent workflow pattern that demonstrates the key steps in using `bsk_rl`: satellite definition, environment creation, training/evaluation loop, and metrics collection.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Sat as "Satellite Definition<br/>CustomSatComposed"
    participant Env as "Environment<br/>gym.make('SatelliteTasking-v1')"
    participant Train as "Training Loop<br/>tune.run('PPO')"
    participant Metrics as "Metrics Collection<br/>EpisodeDataLogger"
    
    User->>Sat: Define observation_spec, action_spec
    Note over Sat: Compose from built-in types<br/>or create custom components
    
    User->>Sat: Specify dyn_type, fsw_type
    Note over Sat: Select dynamics/FSW models
    
    User->>Env: gym.make() with satellite, scenario, rewarder
    Note over Env: Initialize environment with config
    
    User->>Env: env.reset()
    Env-->>User: initial_obs
    
    alt Manual Evaluation
        loop Until Done
            User->>Env: env.step(action)
            Env-->>User: obs, reward, done, info
        end
    else RLlib Training
        User->>Train: tune.run(config)
        loop Training Episodes
            Train->>Env: step(action)
            Env-->>Train: obs, reward, done
            Train->>Metrics: Log episode data
        end
        Train-->>User: Trained checkpoint
    end
```

**Diagram: Common Example Workflow Pattern**

Sources: [examples/training_with_shield.ipynb:169-263](), [examples/training_with_shield.ipynb:280-401](), [examples/training_with_shield.ipynb:884-963]()

---

## Running Examples

### Prerequisites

All examples require the `bsk_rl` package with optional dependencies:

```bash
pip install bsk_rl[all]  # Includes RLlib, Ray, plotting tools
```

For RLlib training examples, additional resources are recommended:
- Multi-core CPU for distributed training (examples use 3-32 cores)
- 2+ GB object store memory for Ray
- GPU support is optional but can accelerate training

### Jupyter Notebook Examples

Most examples are provided as Jupyter notebooks (`.ipynb` files) that can be run interactively:

```bash
jupyter notebook examples/simple_environment.ipynb
```

Notebooks include markdown explanations, code cells that can be executed sequentially, and inline visualizations of results.

### Script Conversion

Notebooks can be converted to Python scripts for batch execution:

```bash
jupyter nbconvert --to script examples/rllib_training.ipynb
python examples/rllib_training.py
```

Sources: [examples/training_with_shield.ipynb:1-49]()

---

## Environment Examples

Environment examples demonstrate the basic patterns for creating and configuring `bsk_rl` environments. These examples are ideal starting points for new users.

### Simple Environment Setup

**Covered in:** [Simple Environment Example](#12.1)

Demonstrates the minimal configuration needed to create a single-satellite imaging environment:
- Defining a satellite with `observation_spec` and `action_spec`
- Creating an environment with `gym.make("SatelliteTasking-v1")`
- Running a basic episode loop with `reset()` and `step()`
- Extracting and visualizing episode metrics

**Key Components:**
- `ImagingSatellite` class for satellite definition
- `UniformTargets` or `CityTargets` for scenario generation
- `UniqueImageReward` for reward calculation
- `GroundStationWorldModel` for ground station downlink

### Satellite Configuration Patterns

**Covered in:** [Simple Environment Example](#12.1)

Shows how to customize satellite capabilities:
- Observation space composition with `SatProperties`, `OpportunityProperties`, `Eclipse`
- Action space definition with `Charge`, `Image`, `Downlink`, `Desat`
- Dynamics model selection (`BasicDynamicsModel`, `FullFeaturedDynModel`)
- FSW model selection (`SteeringImagerFSWModel`)

### Multi-Agent Environments

**Covered in:** [Multi-Agent Constellation](#12.2)

Demonstrates the PettingZoo interface for multi-agent scenarios:
- Using `ConstellationTasking` for multiple satellites
- Configuring inter-satellite communication with `CommunicationMethod`
- Handling asynchronous agent control with `requires_retasking`
- Meta-agent groupings for hierarchical control

Sources: [examples/_default.rst:4-14](), [examples/training_with_shield.ipynb:169-263]()

---

## Earth Observation Examples

Earth observation examples focus on agile imaging satellite missions with realistic constraints like cloud cover, atmospheric effects, and target prioritization.

### Cloud-Aware Imaging

**Covered in:** [Simple Environment Example](#12.1) (cloud environment variants)

Demonstrates imaging missions with cloud occlusion:
- Integrating cloud data for target visibility
- Dynamic opportunity calculation based on weather
- Adaptive target selection strategies
- Re-imaging of previously clouded targets

### Advanced Earth Observation Satellite (AEOS)

**Covered in:** [Simple Environment Example](#12.1) (AEOS variant)

High-fidelity modeling of an operational Earth observation satellite:
- Detailed spacecraft dynamics with drag, gravity gradient, solar radiation pressure
- Realistic power and data storage constraints
- Ground station contact windows
- Multi-orbit mission planning

Sources: [examples/_default.rst:16-23]()

---

## RSO Inspection Examples

RSO inspection examples demonstrate proximity operations where a deputy satellite inspects a resident space object (RSO) or chief satellite.

### Surface Coverage Mission

**Covered in:** [RSO Inspection Mission](#12.5)

Shows how to configure an inspection mission:
- Using `RSOPoints` scenario for surface point generation
- Configuring `RSOInspectorDynModel` for relative motion
- Implementing `RSOInspectionReward` for coverage tracking
- Managing proximity constraints and collision avoidance

**Key Features:**
- Hill frame relative dynamics
- Field-of-view constraints for observation
- Surface coverage tracking and visualization
- Safe approach/departure trajectories

Sources: [examples/_default.rst:25-30]()

---

## Training Examples

Training examples demonstrate advanced RL training configurations using Ray RLlib, including semi-MDP handling, curriculum learning, and safety shields.

### Basic RLlib Training

**Covered in:** [Training with RLlib](#12.3)

Shows the standard training configuration:
- Creating a `PPOConfig` for training
- Configuring environment runners and learners
- Using custom callbacks for episode logging
- Checkpointing and model export

### Semi-MDP Training with Variable-Duration Actions

**Covered in:** [Training with RLlib](#12.3)

Demonstrates time-based discounting for satellite tasking:
- Using `TimeDiscountedGAEPPOLearner` for semi-MDP support
- Handling variable-duration actions (`d_ts`)
- Computing time-discounted advantages
- Collecting custom metrics for action durations

The semi-MDP formulation properly handles the fact that satellite actions (charging, imaging, desaturation) have different durations.

### Asynchronous Multi-Agent Training

**Covered in:** [Multi-Agent Constellation](#12.2)

Shows how to train constellations with asynchronous control:
- Using `ContinuePreviousAction` connector to handle `NO_ACTION`
- Implementing `CondenseMultiStepActions` to compress episodes
- Handling `requires_retasking` logic for variable-interval control
- Scaling training across multiple workers

### Curriculum Learning

Training with progressively increasing difficulty:
- Starting with simple scenarios (fewer targets, shorter horizons)
- Gradually increasing complexity (more targets, longer episodes)
- Adapting reward shaping over training
- Monitoring performance metrics to trigger transitions

Sources: [examples/_default.rst:32-41]()

---

## Shielded Training Example

The shielded training example demonstrates how to integrate safety shields into RL training and evaluation, providing safety guarantees while minimizing interference with learned behavior.

### Shield Approaches

Two main approaches are demonstrated in [examples/training_with_shield.ipynb:1-1337]():

**Action Replacement (Post-Posed Shield):**
- Agent selects action, shield checks safety
- If unsafe, action is replaced with safe alternative
- Optional interference penalty can be applied
- Implementation via `WrapperPostPosed` class [examples/training_with_shield.ipynb:470-514]()

**Action Masking:**
- Shield provides mask of allowed actions at each state
- Mask modifies actor network logits to zero out unsafe actions
- Agent can only sample from safe action set
- Safe action used in policy update
- Implementation via `WrapperActionMasking` class [examples/training_with_shield.ipynb:516-556]()

```mermaid
graph TB
    subgraph "Action Replacement Flow"
        A1["Agent Policy<br/>Selects action"]
        A2["WrapperPostPosed<br/>shield_function(obs, action)"]
        A3{"Action Safe?"}
        A4["Execute Original Action"]
        A5["Replace with Safe Action<br/>Apply penalty if configured"]
        A6["Environment Step"]
        
        A1 --> A2
        A2 --> A3
        A3 -->|"Yes"| A4
        A3 -->|"No"| A5
        A4 --> A6
        A5 --> A6
    end
    
    subgraph "Action Masking Flow"
        B1["Observation from Environment"]
        B2["WrapperActionMasking<br/>masking_function(obs)"]
        B3["Action Mask Vector<br/>[1,1,0,1,...]"]
        B4["Agent Policy with Mask<br/>ActionMaskingTorchRLModule"]
        B5["Masked Logits<br/>logits + log(mask)"]
        B6["Sample Safe Action<br/>Softmax over masked logits"]
        B7["Environment Step"]
        
        B1 --> B2
        B2 --> B3
        B3 --> B4
        B4 --> B5
        B5 --> B6
        B6 --> B7
    end
```

**Diagram: Shield Implementation Approaches**

Sources: [examples/training_with_shield.ipynb:405-415](), [examples/training_with_shield.ipynb:470-556]()

### Shield Function Example

The example includes a handmade shield based on heuristics for power management and reaction wheel desaturation:

**Power Shield Logic** [examples/training_with_shield.ipynb:576-639]():
- Forces charging when battery below minimum threshold and not in eclipse
- Considers eclipse timing to compute power requirements
- Forces desaturation when reaction wheel speeds exceed threshold

**Shield Function Signature:**
```python
power_shielding_function(
    obs: Union[list, np.ndarray],
    act: Union[int, None],
    indexes: dict[str, list[int]],
    min_power: float = 0.25,
    charge_rate: float = 1.0,
    discharge_rate: float = 1.0,
    rw_threshold: float = 0.7,
) -> Union[None, int]
```

The function returns `None` if no shielding is needed, or the safe action index if intervention is required.

### Environment Configuration

The example demonstrates three environment configurations [examples/training_with_shield.ipynb:71-155]():

| Configuration | Battery Capacity | Wheel Speed Limit | Failure Penalty | Purpose |
|---------------|-----------------|-------------------|-----------------|---------|
| `no_failure_penalty` | 80 Wh × 2 | 1500 RPM | 0.0 | Baseline training without penalty |
| `failure_penalty` | 80 Wh × 2 | 1500 RPM | -10.0 | Training with failure penalty |
| `inf_power` | 80 kWh × 2 | 15000 RPM | 0.0 | Unconstrained baseline |

### Custom Satellite Definition

The example defines a custom satellite with comprehensive observations [examples/training_with_shield.ipynb:222-262]():

**Observation Components:**
- Satellite properties: attitude rate, attitude, position, velocity, battery, storage, wheel speeds
- Ground station opportunities: next contact window timing
- Eclipse timing: upcoming eclipse start/end
- Target density: binned upcoming target opportunities over 20 intervals
- Target properties: 32 upcoming targets with position, angle, angle rate, window timing

**Action Components:**
- Charge (60s duration)
- Downlink (variable duration)
- Desaturate (60s duration)
- Image (32 target options)

### Training Configuration

Training setup with shield integration [examples/training_with_shield.ipynb:884-963]():

```python
# Key training parameters
training_args = dict(
    lr=0.00003,
    gamma=0.997,
    train_batch_size=128,
    num_sgd_iter=10,
    lambda_=0.95,
)

# RLlib configuration
ppo_config = (
    PPOConfig()
    .training(**training_args, learner_class=TimeDiscountedGAEPPOTorchLearner)
    .environment(env=Env_wrapped, env_config=env_args)
    .callbacks(WrappedEpisodeDataCallbacks)
    .api_stack(enable_rl_module_and_learner=True)
)
```

### Metrics Collection

The example uses `WrapperActionLogging` [examples/training_with_shield.ipynb:424-467]() to track:
- Action counts: charge, downlink, desat, image actions
- Shield interference: count and percentage of shield interventions
- Shield penalties: total interference penalty applied
- Mask activity: percentage of steps where masking was active

Custom `episode_data_callback` [examples/training_with_shield.ipynb:791-871]() collects comprehensive episode-end metrics:
- Performance: reward, images captured, targets missed, success rate
- Survival: alive percentage, orbits completed, battery/wheel validity
- Actions: per-orbit action counts, action distribution
- Shield: interference count, penalty total, mask activity

### Testing with Hidden Targets

The example implements a `HiddenTargetsMask` class [examples/training_with_shield.ipynb:1054-1121]() to maintain constant target density during long evaluation episodes:
- Manages a pool of 15,000 total targets
- Only exposes 100-3000 targets at any time
- As targets are imaged, hidden targets are revealed
- Prevents target depletion in long episodes (90 orbits)

### Loading and Evaluating Policies

The `load_policy` function [examples/training_with_shield.ipynb:1147-1226]() supports:
- Loading checkpoints from RLlib training
- Deterministic or stochastic action selection
- Embedded masking for policies trained with action masking
- External masking function application during evaluation
- Compatibility with both action replacement and masking shields

Sources: [examples/training_with_shield.ipynb:1-1337]()

---

## Example Customization Patterns

### Adapting Examples for Custom Scenarios

Examples can be adapted by modifying key components:

1. **Satellite Definition:**
   - Modify `observation_spec` to add/remove observations
   - Modify `action_spec` to change available actions
   - Change `dyn_type` and `fsw_type` for different spacecraft models

2. **Scenario Configuration:**
   - Replace `UniformTargets` with `CityTargets` or custom scenario
   - Adjust target counts, priorities, and distributions
   - Add ground stations or other infrastructure

3. **Reward Function:**
   - Replace `UniqueImageReward` with custom reward
   - Use `ComposedReward` to combine multiple objectives
   - Adjust reward weights and normalization

4. **Training Configuration:**
   - Modify hyperparameters in `training_args`
   - Adjust neural network architecture in `model_config_dict`
   - Change training duration and checkpoint frequency

### Creating Environment Variants

Examples demonstrate creating environment variants through wrapper classes:
- `WrapperActionLogging` for metrics tracking [examples/training_with_shield.ipynb:424-467]()
- `WrapperPostPosed` for action replacement shields [examples/training_with_shield.ipynb:470-514]()
- `WrapperActionMasking` for action masking [examples/training_with_shield.ipynb:516-556]()
- `EpisodeDataLogger` for custom episode-end callbacks [examples/training_with_shield.ipynb:791-871]()

Wrappers can be stacked to combine functionality:
```python
env = SatelliteTasking(**env_config)
env = WrapperActionLogging(env)
env = WrapperActionMasking(env, masking_function=mask_fn)
```

Sources: [examples/training_with_shield.ipynb:424-556](), [examples/training_with_shield.ipynb:954-961]()

---

## Next Steps

After reviewing the examples:

1. **Basic Usage:** Start with [Simple Environment Example](#12.1) to understand environment setup
2. **Multi-Agent:** Progress to [Multi-Agent Constellation](#12.2) for cooperative scenarios
3. **Training:** Learn distributed training with [Training with RLlib](#12.3)
4. **Safety:** Implement safety constraints with [Shielded Training](#12.4)
5. **Advanced:** Explore proximity operations with [RSO Inspection Mission](#12.5)

For implementation details of components used in examples:
- Satellite design: [Satellite Base Class](#3.1), [Creating Custom Satellites](#3.4)
- Observations: [Built-in Observation Types](#4.2), [Creating Custom Observations](#4.3)
- Actions: [Discrete Actions](#5.1), [Continuous Actions](#5.2)
- Rewards: [GlobalReward](#6.2), [Creating Custom Rewards](#6.5)
- Training: [RLlib Integration](#10), [Training Configuration](#10.1)

Sources: [examples/_default.rst:1-42]()

---

