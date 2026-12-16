<!-- source: DeepWiki mcp.deepwiki.com · repo arrival-ltd/catalyst-rl-tutorial · page 6 Running the System · fetched 2026-12-07 -->

# Running the System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/run-inference.sh](scripts/run-inference.sh)
- [scripts/run-training.sh](scripts/run-training.sh)

</details>



This document explains how to run the Catalyst RL Tutorial system for training and inference. It covers setting up the required environment, configuring parameters, and executing the training and inference processes. For detailed information about the system architecture, see [System Architecture](#2), and for configuration details, see [Configuration](#5).

## Prerequisites

Before running the system, ensure that you have the following prerequisites installed and configured:

1. CoppeliaSim simulator (version 4.1.0)
2. PyRep library
3. Python 3.6 
4. Required Python dependencies

The system uses a virtualized environment to manage dependencies and ensure reproducibility across different setups.

Sources: [README.md:12-15]()

## System Runtime Architecture

The following diagram illustrates the main components involved when running the system and how they interact during execution:

```mermaid
flowchart TD
    subgraph "System Execution"
        direction LR
        C["run-training.sh/\nrun-inference.sh"] --> |"launches"| T["tmux session"]
        T --> |"window 1"| TB["TensorBoard"]
        T --> |"window 2"| MDB["MongoDB"]
        T --> |"window 3"| TR["Trainer"]
        T --> |"window 4"| S["Sampler"]
    end

    subgraph "Process Components"
        S --> |"interacts with"| CS["CoppeliaSim\nEnvironment"]
        S --> |"sends experiences"| MDB
        TR --> |"reads experiences"| MDB
        TR --> |"saves models"| MD["Model Checkpoints"]
        TR --> |"logs metrics"| TB
        S --> |"loads policy from"| MD
    end
```

Diagram: Runtime Component Interactions

Sources: [scripts/run-training.sh:29-40](), [README.md:245-247]()

## Training-Inference Process Flow

The following diagram shows the data flow during training and inference processes:

```mermaid
flowchart TB
    subgraph "Training Process"
        direction TB
        CF["Configuration Files"] --> TRS["run-training.sh"]
        TRS --> |"starts"| RTS[/"Running Training System"\]
        RTS --> |"launches"| SAM["Samplers\n(explore environment)"]
        RTS --> |"launches"| TRA["Trainer\n(update policy)"]
        RTS --> |"launches"| MDB["MongoDB\n(store experiences)"]
        RTS --> |"launches"| TBD["TensorBoard\n(monitor progress)"]
        
        SAM --> |"collect experiences"| MDB
        MDB --> |"provide batches"| TRA
        TRA --> |"save checkpoints"| CHK["Model Checkpoints"]
        TRA --> |"log metrics"| TBD
        CHK --> |"update policy"| SAM
    end
    
    subgraph "Inference Process"
        direction TB
        CFI["config_inference.yml"] --> INF["run-inference.sh"]
        CHK --> |"load model"| INF
        INF --> |"starts"| RIS[/"Running Inference System"\]
        RIS --> |"launches"| ISAM["Samplers\n(execute policy)"]
        ISAM --> |"visualize performance"| VIS["CoppeliaSim\nVisual Output"]
    end
```

Diagram: Training and Inference Process Flow

Sources: [scripts/run-training.sh:1-40](), [scripts/run-inference.sh:1-16](), [README.md:245-262]()

## Setting Up the Environment

The system uses a virtual environment to manage Python dependencies. This environment is created automatically if it doesn't exist when you run the training script.

```mermaid
flowchart LR
    subgraph "Environment Setup"
        direction TB
        Check["Check if\nvirtual environment\nexists"] --> |"No"| Create["Create new\nvirtual environment"]
        Check --> |"Yes"| Skip["Skip creation"]
        Create --> InstallPyRep["Install PyRep\nrequirements"]
        InstallPyRep --> InstallReqs["Install project\nrequirements"]
        Skip --> Activate["Activate\nvirtual environment"]
        InstallReqs --> Activate
    end
```

Diagram: Environment Setup Process

Sources: [scripts/run-training.sh:12-23]()

The virtual environment is created using the following steps:

1. Check if the virtual environment already exists
2. If not, create a new virtual environment using Python 3.6
3. Install PyRep requirements
4. Install project requirements
5. Activate the virtual environment

## Running the Training Process

To train the reinforcement learning agent, you need to execute the `run-training.sh` script, which sets up the environment and launches all required components.

### Configuration

Before running the training, you may want to adjust the following parameters in the script:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `pyrep_src` | Path to PyRep source directory | `"../PyRep"` |
| `env_name` | Name of the virtual environment | `"catalystenv"` |
| `tensorboard_port` | Port for TensorBoard | `6380` |
| `useGPU` | GPU device to use (empty for CPU) | `0` |
| `useDBPORT` | Port for MongoDB | `13013` |
| `logs_folder` | Directory for storing logs | `/home/$USER/Desktop` |
| `series_name` | Name for the experiment | `tutorial_training` |
| `config` | Path to configuration file | `./configs/config.yml` |
| `seed` | Random seed for reproducibility | `42` |

Sources: [scripts/run-training.sh:2-10]()

### Launching Training

To start the training, use the following command:

```bash
./scripts/run-training.sh
```

This command performs the following actions:

1. Creates a virtual environment if it doesn't exist
2. Prepares configuration files
3. Launches a tmux session with multiple windows:
   - TensorBoard for monitoring training metrics
   - MongoDB database for storing experiences
   - Trainer process for updating the policy
   - Sampler process for interacting with the environment

Sources: [scripts/run-training.sh:24-40]()

### Monitoring Training Progress

During training, you can monitor the progress using TensorBoard, which is automatically launched and accessible at `http://localhost:6380` (or the port you specified). TensorBoard displays metrics such as rewards, losses, and other relevant statistics.

The training process uses a distributed architecture where:
- Samplers explore the environment and collect experiences
- Experiences are stored in MongoDB
- The trainer reads experiences from MongoDB and updates the policy
- Updated policies are periodically loaded by samplers

Sources: [README.md:245-255]()

## Running the Inference Process

After training a model, you can run inference to evaluate its performance using the `run-inference.sh` script.

### Configuration

Before running inference, you need to:

1. Edit `configs/config_inference.yml` to specify the path to the trained model checkpoint
2. Adjust the following parameters in the script if needed:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `pyrep_src` | Path to PyRep source directory | `"../PyRep"` |
| `env_name` | Name of the virtual environment | `"catalystenv"` |
| `useGPU` | GPU device to use (empty for CPU) | `0` |
| `logs_folder` | Directory for storing logs | `/home/$USER/Desktop` |
| `config` | Path to inference configuration file | `./configs/config_inference.yml` |
| `seed` | Random seed for reproducibility | `42` |

Sources: [scripts/run-inference.sh:2-7]()

### Launching Inference

To start inference, use the following command:

```bash
./scripts/run-inference.sh
```

This command:
1. Prepares the inference configuration
2. Launches a tmux session with the sampler for executing the trained policy
3. The sampler loads the trained model and executes it in the environment

During inference, you can observe the agent's behavior directly in the CoppeliaSim simulator.

Sources: [scripts/run-inference.sh:9-12](), [README.md:259-262]()

## Troubleshooting

Common issues and their solutions:

1. **CoppeliaSim not found**: Ensure CoppeliaSim is installed and its path is correctly set in the environment variables.

2. **Training not converging**: Due to the asynchronous nature of training, convergence is not guaranteed with the same parameters every time. Try changing:
   - Random seed
   - Noise parameters
   - Action step values

3. **MongoDB connection issues**: Make sure no other MongoDB instance is running on the specified port.

4. **CoppeliaSim visualization issues**: If the simulation visualization is slow, you might want to run with the headless option by modifying the `headless` parameter in `CoppeliaSimEnvWrapper`.

Sources: [README.md:252-255]()

## Real-world Deployment

After verifying that the trained policy performs well in simulation, you can deploy the same policy to a real robot. This requires:

1. Setting up the real robot with the appropriate camera and control systems
2. Configuring the inference script to connect to the real robot instead of the simulator
3. Running inference with the trained model

The sim-to-real transfer may require additional tuning to account for differences between the simulation and the real world.

Sources: [README.md:263-265]()

---

