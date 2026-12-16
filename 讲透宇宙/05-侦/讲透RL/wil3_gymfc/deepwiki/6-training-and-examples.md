<!-- source: DeepWiki mcp.deepwiki.com · repo wil3/gymfc · page 6 Training and Examples · fetched 2026-12-07 -->

# Training and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/gymfc_nf/policies/baselinespolicy.py](examples/gymfc_nf/policies/baselinespolicy.py)
- [examples/gymfc_nf/utils/log.py](examples/gymfc_nf/utils/log.py)
- [examples/gymfc_nf/utils/monitor.py](examples/gymfc_nf/utils/monitor.py)
- [examples/plot_flight.py](examples/plot_flight.py)
- [examples/plot_flight_metrics.py](examples/plot_flight_metrics.py)
- [examples/ppo_baselines_train.py](examples/ppo_baselines_train.py)

</details>



This page covers the practical aspects of training neural flight controllers and running example implementations in GymFC. It focuses specifically on the `gymfc_nf` package which provides tools for synthesizing neuro-flight controllers compatible with the Neuroflight firmware platform.

For information about the core environment architecture and digital twin system, see [Core Architecture](#3). For details about deployment to real quadcopters, see [Deployment](#6.3).

## Overview

The training system in GymFC follows a reinforcement learning approach where neural networks learn optimal control policies through interaction with the Gazebo simulation environment. The primary algorithm used is Proximal Policy Optimization (PPO), implemented through a modified version of OpenAI Baselines.

### Training Workflow

```mermaid
graph TD
    subgraph "Training Setup"
        TrainScript["ppo_baselines_train.py"]
        Config["Training Configuration<br/>--timesteps, --seed, --ckpt-freq"]
        DigitalTwin["Digital Twin Model<br/>./gymfc_nf/twins/nf1/model.sdf"]
    end
    
    subgraph "RL Training Loop"
        Environment["gymfc_nf-step-v1<br/>Environment"]
        PPOAgent["PPO Agent<br/>MlpPolicy (32x32 hidden layers)"]
        StepCallback["StepCallback<br/>Progress monitoring"]
    end
    
    subgraph "Checkpoint Management"
        Checkpoints["TensorFlow Checkpoints<br/>../../models/<model_name>/checkpoints"]
        Monitor["CheckpointMonitor<br/>tf_checkpoint_evaluate.py"]
        Evaluations["Evaluation Results<br/>../../models/<model_name>/evaluations"]
    end
    
    subgraph "Analysis Tools"
        FlightMetrics["plot_flight_metrics.py<br/>Training progress visualization"]
        FlightPlots["plot_flight.py<br/>Individual trial analysis"]
    end
    
    TrainScript --> Config
    Config --> Environment
    DigitalTwin --> Environment
    Environment --> PPOAgent
    PPOAgent --> StepCallback
    PPOAgent --> Checkpoints
    
    Checkpoints --> Monitor
    Monitor --> Evaluations
    
    Evaluations --> FlightMetrics
    Evaluations --> FlightPlots
```

Sources: [examples/README.md:64-94](), [examples/ppo_baselines_train.py:1-256]()

## Training Neural Flight Controllers

The primary training script `ppo_baselines_train.py` implements a complete PPO-based training pipeline for neural flight controllers. The training process synthesizes controllers that can be deployed directly to Neuroflight-compatible flight control hardware.

### Training Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--timesteps` | 10,000,000 | Total training timesteps |
| `--ckpt-freq` | 100,000 | Checkpoint save frequency |
| `--seed` | Random | Random seed for reproducibility |
| `--twin` | `./gymfc_nf/twins/nf1/model.sdf` | Digital twin model path |
| `--gym-id` | `gymfc_nf-step-v1` | Environment identifier |

### Training Execution

```bash
python3 ppo_baselines_train.py --timesteps 2000000 --ckpt-freq 50000
```

The training script implements several key components:

- **Policy Network**: 2-layer MLP with 32 hidden units per layer [examples/ppo_baselines_train.py:60-62]()
- **Hyperparameters**: Configurable learning rate (1e-4), horizon (512), batch size (64) [examples/ppo_baselines_train.py:227-234]()
- **Noise Injection**: Experimentally-derived sensor noise for domain randomization [examples/ppo_baselines_train.py:238-244]()

### Training Progress Monitoring

The `StepCallback` class provides real-time monitoring of training progress with detailed logging:

```mermaid
graph LR
    subgraph "Training Metrics"
        Episode["Episode Counter"]
        Progress["Training Progress %"]
        Rewards["Individual Reward Components<br/>r, -ydelta, +ymin, +/-e, -ahigh, -nothing"]
        Error["Angular Rate MAE<br/>pMAE, qMAE, rMAE"]
    end
    
    subgraph "Callback Processing"
        StepCallbackClass["StepCallback"]
        LogFormat["Formatted Log Output"]
        RewardValidation["Reward Component Validation"]
    end
    
    Episode --> StepCallbackClass
    Progress --> StepCallbackClass
    Rewards --> StepCallbackClass
    Error --> StepCallbackClass
    
    StepCallbackClass --> LogFormat
    StepCallbackClass --> RewardValidation
```

Sources: [examples/ppo_baselines_train.py:83-204]()

## Example Controllers

The examples directory provides two baseline controller implementations for comparison and validation purposes.

### PID Controller Example

A traditional PID controller tuned using the Ziegler-Nichols method serves as a baseline for performance comparison. This controller demonstrates poor performance with significant overshoot and should primarily be used for environment validation.

```bash
python3 pid_example.py
```

The PID example displays a step response graph showing the controller's performance characteristics.

### PPO Neural Controller

The trained neural controller represents the primary output of the GymFC training system. The controller evaluation process follows this workflow:

```mermaid
graph TD
    subgraph "Evaluation Pipeline"
        TrainedModel["Trained PPO Model<br/>TensorFlow Checkpoint"]
        PolicyInterface["PpoBaselinesPolicy<br/>Tensor name mapping"]
        Evaluator["tf_checkpoint_evaluate.py<br/>--num-trials parameter"]
    end
    
    subgraph "Evaluation Process"
        RandomSetpoints["Random Setpoint Generation"]
        TrialExecution["Trial Execution<br/>Multiple random scenarios"]
        ResultLogging["CSV Result Logging<br/>trial-X.csv format"]
    end
    
    subgraph "Result Storage"
        EvalDirectory["../../models/<model_name>/evaluations"]
        CheckpointDir["<checkpoint_name>/"]
        TrialFiles["trial-0.csv, trial-1.csv, trial-2.csv"]
    end
    
    TrainedModel --> PolicyInterface
    PolicyInterface --> Evaluator
    Evaluator --> RandomSetpoints
    RandomSetpoints --> TrialExecution
    TrialExecution --> ResultLogging
    
    ResultLogging --> EvalDirectory
    EvalDirectory --> CheckpointDir
    CheckpointDir --> TrialFiles
```

Sources: [examples/README.md:72-81](), [examples/gymfc_nf/policies/baselinespolicy.py:1-15]()

## Checkpoint Monitoring and Evaluation

The `CheckpointMonitor` class provides automated evaluation of newly created checkpoints during training. This enables continuous assessment of training progress without manual intervention.

### Monitor Implementation

The monitor operates by watching the checkpoint directory and triggering evaluation callbacks when new checkpoints are detected:

```python
# Key tensor names for policy extraction
input_tensor = 'pi/ob:0'
output_tensor = 'pi/pol/final/BiasAdd:0'
```

### Evaluation Metrics

The evaluation system computes several key metrics for each checkpoint:

| Metric | Description | Source |
|--------|-------------|---------|
| MAE | Mean Absolute Error of angular rates | [examples/plot_flight_metrics.py:19]() |
| Average δ-action | Control signal smoothness | [examples/plot_flight_metrics.py:23]() |
| Average u | Motor output levels | [examples/plot_flight_metrics.py:25-26]() |
| Average reward | Episode reward accumulation | [examples/plot_flight_metrics.py:21]() |

Sources: [examples/gymfc_nf/utils/monitor.py:6-63](), [examples/plot_flight_metrics.py:10-29]()

## Visualization and Analysis

The analysis tools provide comprehensive visualization capabilities for understanding training progress and controller performance.

### Training Progress Visualization

The `plot_flight_metrics.py` script generates multi-panel plots showing training progression across checkpoints:

```mermaid
graph LR
    subgraph "Input Data"
        EvalDir["Evaluation Directory"]
        CheckpointDirs["Checkpoint Subdirectories"]
        TrialCSVs["Trial CSV Files"]
    end
    
    subgraph "Metric Computation"
        ErrorCalc["Angular Rate Error Calculation"]
        ActionDelta["Control Signal Smoothness"]
        MotorOutput["Motor Command Analysis"]
        RewardAgg["Reward Aggregation"]
    end
    
    subgraph "Plot Generation"
        MAEPlot["MAE vs Checkpoint"]
        ActionPlot["Average u vs Checkpoint"]
        DeltaPlot["Average δ-action vs Checkpoint"]
        RewardPlot["Average Reward vs Checkpoint"]
    end
    
    EvalDir --> CheckpointDirs
    CheckpointDirs --> TrialCSVs
    TrialCSVs --> ErrorCalc
    TrialCSVs --> ActionDelta
    TrialCSVs --> MotorOutput
    TrialCSVs --> RewardAgg
    
    ErrorCalc --> MAEPlot
    ActionDelta --> DeltaPlot
    MotorOutput --> ActionPlot
    RewardAgg --> RewardPlot
```

### Individual Flight Analysis

The `plot_flight.py` script provides detailed analysis of individual evaluation trials with time-series plots of:

- Angular rate tracking (roll, pitch, yaw)
- Motor commands and smoothness
- ESC RPM responses

Sources: [examples/plot_flight_metrics.py:31-63](), [examples/plot_flight.py:7-33]()

## Research Considerations and Challenges

The training system addresses several key challenges in neural flight control synthesis:

### Convergence and Reproducibility

Reinforcement learning training can be sensitive to initialization and hyperparameters. The system addresses this through:

- **Multiple Training Runs**: Train with different random seeds and select the best performer
- **Reward Function Tuning**: Improvements to reward design increase stability and reproducibility
- **Checkpoint Selection**: Use comprehensive evaluation metrics rather than just MAE for model selection

### Oscillation Minimization

A critical challenge in neural flight control is minimizing motor oscillations that can occur in real-world deployment:

- **Smoothness Metrics**: δ-action tracking measures control signal smoothness [examples/plot_flight_metrics.py:23]()
- **Reward Design**: Individual reward components penalize oscillatory behavior
- **Evaluation Focus**: Prioritize controllers with minimal output changes over pure error minimization

### Domain Transfer

The gap between simulation and real-world performance is addressed through:

- **Sensor Noise Injection**: Experimentally-derived noise profiles based on real flight controller data
- **Domain Randomization**: Planned expansion of randomization strategies
- **Digital Twin Fidelity**: High-fidelity aircraft models improve transfer performance

Sources: [examples/README.md:96-131]()

## Logging and Data Format

The training and evaluation system uses a standardized CSV logging format for comprehensive data capture:

### Log Format Structure

The `make_header()` function in the logging utilities defines a standard format that captures:

- Simulation time and observations
- Motor commands (4 channels)
- Angular rates and setpoints (roll, pitch, yaw)
- Motor RPMs and reward signals

This standardized format enables consistent analysis across different training runs and controller types.

Sources: [examples/gymfc_nf/utils/log.py:2-26]()

---

