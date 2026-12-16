<!-- source: DeepWiki mcp.deepwiki.com · repo kscalelabs/ksim-gym · page 3 Model Conversion and Deployment · fetched 2026-12-07 -->

# Model Conversion and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [convert.py](convert.py)

</details>



This page provides an overview of how trained models in K-Sim Gym are converted from their checkpoint format to a deployable format, and the options available for deploying these models. For detailed explanations of the conversion process, see [Converting Checkpoints to K-Infer](#3.1). For more information about deployment options, see [Deployment Options](#3.2).

## Purpose and Workflow

The model conversion and deployment system serves as the bridge between the training environment and the execution environment, allowing trained policies to run on both simulated and real robots. This system transforms complex JAX models with their training-specific components into optimized, portable formats that can be efficiently executed on different hardware platforms.

```mermaid
flowchart LR
    Training["Training System"] --> Checkpoint["Model Checkpoint (.bin)"]
    Checkpoint --> Conversion["Conversion System"]
    Conversion --> KInferModel["K-Infer Model (.kinfer)"]
    KInferModel --> Deployment["Deployment System"]
    Deployment --> SimulatedRobot["Simulated Robot"]
    Deployment --> PhysicalRobot["Physical Robot"]
```

Sources: [README.md:71-86](). [convert.py:1-104]()

## Model Conversion Process

The conversion process extracts the essential components from the trained neural network policy and transforms them into a standardized format that can be deployed on various platforms. The `convert.py` script handles this process by:

1. Loading the trained checkpoint
2. Extracting the policy model
3. Creating deployable functions
4. Converting to ONNX format
5. Packaging into the K-Infer format

```mermaid
flowchart TD
    subgraph "Conversion Process"
        Checkpoint["Checkpoint (.bin)"] --> LoadTask["HumanoidWalkingTask.load_task()"]
        LoadTask --> LoadModel["task.load_ckpt()"]
        LoadModel --> Model["JAX Policy Model"]
        
        Model --> Functions["Extract Functions"]
        Functions --> InitFn["init_fn()"]
        Functions --> StepFn["step_fn()"]
        
        InitFn --> InitONNX["Convert to ONNX (init)"]
        StepFn --> StepONNX["Convert to ONNX (step)"]
        
        JointNames["Joint Names from MuJoCo Model"] --> Pack["Pack into K-Infer"]
        InitONNX --> Pack
        StepONNX --> Pack
        
        Pack --> KInferModel["K-Infer Model (.kinfer)"]
    end
```

Sources: [convert.py:17-99]()

### Core Components

The conversion process extracts two key functions from the trained model:

1. **Initialization Function (`init_fn`)**: Creates the initial recurrent state (carry) for the policy.
2. **Step Function (`step_fn`)**: Takes sensor inputs and current state, and outputs joint position targets.

These functions are converted to ONNX format for platform independence and then packaged into a single K-Infer model file along with metadata like joint names.

```mermaid
flowchart TD
    subgraph "K-Infer Model Structure"
        KInferModel["K-Infer Model (.kinfer)"]
        KInferModel --> InitFunction["init_fn: Initialize RNN state"]
        KInferModel --> StepFunction["step_fn: Compute actions"]
        KInferModel --> Metadata["Metadata (joint names, etc.)"]
        
        StepFunction --> Inputs["Input Sensors"]
        Inputs --> JointPos["Joint Positions"]
        Inputs --> JointVel["Joint Velocities"]
        Inputs --> ProjGravity["Projected Gravity"]
        Inputs --> Accel["Accelerometer"]
        Inputs --> Gyro["Gyroscope"]
        Inputs --> Time["Time"]
        Inputs --> Carry["RNN Carry State"]
        
        StepFunction --> Outputs["Outputs"]
        Outputs --> Actions["Target Joint Positions"]
        Outputs --> NewCarry["Updated RNN State"]
    end
```

Sources: [convert.py:47-76]()

### Key Code Components

The central conversion functionality is implemented in the following components:

| Component | Purpose |
|-----------|---------|
| `make_export_model()` | Creates a function that extracts deterministic actions from the policy |
| `init_fn()` | Initializes the recurrent state for the policy network |
| `step_fn()` | Processes observations and outputs actions |
| `export_fn()` | Converts JAX functions to ONNX format |
| `pack()` | Packages ONNX models and metadata into K-Infer format |

Sources: [convert.py:17-26](), [convert.py:48-76](), [convert.py:77-94]()

## Deployment Options

Once converted to the K-Infer format, models can be deployed in two primary environments:

```mermaid
flowchart LR
    KInferModel["K-Infer Model (.kinfer)"] --> Deployment["Deployment Options"]
    
    Deployment --> KInferSim["K-Infer Simulator"]
    KInferSim --> Visualization["Interactive Visualization"]
    KInferSim --> VideoRecord["Video Recording"]
    
    Deployment --> RealRobot["Real Robot Deployment"]
    RealRobot --> KBot["K-Bot Physical Robot"]
    RealRobot --> Leaderboard["K-Scale Leaderboard"]
```

### K-Infer Simulator

The K-Infer simulator allows for testing and visualization of the converted models before deploying to physical hardware. It provides:

- Physics simulation of robot dynamics
- Visualization of model behavior
- Ability to record videos for documentation or submission

### Real Robot Deployment

Converted models can be deployed to physical robots like K-Bot. This requires:

1. Converting the model to K-Infer format
2. Submitting the model for evaluation on physical hardware
3. Integration with the robot's control system

Sources: [README.md:77-86]()

## Command-Line Interface

The system provides simple command-line interfaces for both conversion and deployment:

### Converting a Model

```bash
python -m convert /path/to/ckpt.bin /path/to/model.kinfer
```

This command loads the checkpoint file, converts the model, and saves it in K-Infer format.

### Deploying to K-Infer Simulator

```bash
kinfer-sim assets/model.kinfer kbot --start-height 1.2 --save-video video.mp4
```

This command loads the converted model into the K-Infer simulator, specifying:
- The model file path
- The robot type (kbot)
- Initial conditions (starting height)
- Video recording options

Sources: [README.md:71-80]()

## Leaderboard Submission Process

After successfully converting and testing a model, it can be submitted to the K-Scale Leaderboard:

1. Commit the converted K-Infer model to your repository
2. Record a video of the model running in the simulator
3. Make your repository public
4. Submit your repository link to the K-Scale team
5. The K-Scale team will test your model on a physical robot
6. Upon successful deployment, your submission will appear on the leaderboard

Sources: [README.md:82-87]()

## Summary

The model conversion and deployment system transforms complex trained policies into portable, efficient models that can run on both simulated and physical robots. The conversion process extracts the essential components of the policy, converts them to a standardized format, and packages them for deployment. The resulting models can be tested in simulation before being deployed to physical robots, providing a seamless pipeline from training to real-world execution.

---

