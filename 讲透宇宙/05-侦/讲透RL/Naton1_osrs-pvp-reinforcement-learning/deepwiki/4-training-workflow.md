<!-- source: DeepWiki mcp.deepwiki.com · repo Naton1/osrs-pvp-reinforcement-learning · page 4 Training Workflow · fetched 2026-12-07 -->

# Training Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/youtube-thumbnail.png](assets/youtube-thumbnail.png)

</details>



This document explains the step-by-step process of training reinforcement learning models for Old School RuneScape PvP combat, from initial configuration to model evaluation. For information about using trained models in applications, see [Model Serving](#5), and for evaluating trained models, see [Model Evaluation](#6).

## Overview

The training workflow in this system involves coordinating the PvP ML component and the Simulation RSPS to create a reinforcement learning environment where agents can be trained to master PvP combat techniques. This process is primarily orchestrated by the PvP ML system, which launches and manages the simulation during training.

### Training Workflow Overview

```mermaid
flowchart LR
    A["Training Configuration (YAML)"] --> B["PvP ML System"]
    B -- "Launches & Manages" --> C["Simulation RSPS"]
    C -- "Provides Environment" --> B
    D["Environment Contract (JSON)"] --> B
    D --> C
    B -- "Trains" --> E["ML Model (PPO)"]
```

Sources: [README.md:7-13](), [README.md:82-91]()

## Training Configuration

The training process begins with configuration parameters defined in YAML files. These files specify crucial details for the training process, including environment selection, model architecture, and training hyperparameters.

### Configuration Structure

```mermaid
graph TD
    A["YAML Configuration File"] --> B["Training Parameters"]
    B --> C["env-name (Environment Selection)"]
    B --> D["Model Architecture Parameters"]
    B --> E["Learning Rate & Hyperparameters"]
    B --> F["Evaluation Settings"]
```

The system comes with several pre-defined configuration files in the `pvp-ml/config` directory, which can be customized to create new models with different characteristics. The `env-name` parameter is particularly important as it determines which environment contract will be used for training.

Sources: [README.md:84-88](), [README.md:100]()

## Training Job Initialization

Starting a training job involves setting up the PvP ML project according to its installation instructions and then launching the training process with the selected configuration.

### Training Initialization Sequence

```mermaid
sequenceDiagram
    participant "User" as U
    participant "PvpMLTraining" as PML
    participant "YAML Config" as YC
    participant "EnvironmentContract" as EC
    participant "SimulationRSPS" as RSPS
    
    U->>PML: Start training job
    PML->>YC: Load configuration
    PML->>EC: Load environment contract
    Note over EC: JSON file from contracts/environments
    PML->>PML: Initialize PPO algorithm
    PML->>RSPS: Launch simulation server
    RSPS->>EC: Implement environment contract
    RSPS->>RSPS: Initialize game environment
    RSPS->>PML: Ready signal
    PML->>PML: Begin training loop
```

The PvP ML system is responsible for launching and managing the Simulation RSPS during training, establishing a controlled environment where agents can learn PvP tactics through reinforcement learning.

Sources: [README.md:62-64](), [README.md:89-91]()

## Training Execution

During the training process, the system uses Proximal Policy Optimization (PPO) and self-play techniques to develop effective PvP agents.

### Training Process Flow

```mermaid
graph TD
    A["PvP ML System"] -->|"Manages"| B["Simulation RSPS"]
    B -->|"Provides Environment State"| A
    A -->|"Takes Actions"| B
    
    A -->|"Collects"| C["Experience Data"]
    C -->|"Used for"| D["PPO Training"]
    
    D -->|"Updates"| E["Agent Policy"]
    E -->|"Used in"| F["Self-Play Training"]
    
    G["Environment Contract"] --> A
    G --> B
    
    F -->|"Evaluates against"| H["Baseline Agent"]
    H -->|"Calculates"| I["Win Rate Metrics"]
    
    I -->|"Feedback Loop"| D
```

The environment contract defines the action and observation spaces, ensuring consistent interaction between the PvP ML system and the Simulation RSPS. During training, the agent's performance is periodically evaluated against a baseline to track progress.

Sources: [README.md:3-5](), [README.md:38-40]()

## Training Output and Model Evaluation

After sufficient training iterations, the process produces a trained model that can be evaluated and deployed.

### Model Output and Evaluation Paths

```mermaid
graph TD
    A["Training Process"] --> B["Trained Model"]
    
    B --> C["Evaluation Methods"]
    C --> D["Agent Evaluation Session on Simulation"]
    C --> E["Win Rate Metrics Against Baseline"]
    C --> F["LMS Performance in Real Game"]
    
    B --> G["Deployment Options"]
    G --> H["Serve via Socket-based API"]
    G --> I["Use in OSRS Client Plugin"]
```

The training process outputs models like `FineTunedNh` (located in the `pvp-ml/models` directory), which have demonstrated exceptional performance in both the simulation environment and the actual game.

Sources: [README.md:20-22](), [README.md:109-114]()

## Complete End-to-End Workflow

The following diagram illustrates the complete training workflow from configuration to deployment:

### End-to-End Training Workflow

```mermaid
graph TD
    A["Define Training Configuration in YAML"] --> B["Start Training Job"]
    B --> C["Load Environment Contract"]
    C --> D["Launch Simulation RSPS"]
    
    D --> E["Training Loop"]
    E --> F["Collect Experience Data"]
    F --> G["Train Model using PPO"]
    G --> H["Self-Play Training"]
    H --> I["Evaluate Against Baseline"]
    
    I -->|"Continue Training"| E
    I -->|"Training Complete"| J["Trained Model"]
    
    J --> K["Serve Model via Socket API"]
    J --> L["Evaluate on Simulation"]
    J --> M["Optional: Evaluate in Real Game"]
```

The successful execution of this workflow has resulted in models that maintain near-perfect win rates in competitive scenarios like Last Man Standing (LMS) in the actual game.

Sources: [README.md:82-91](), [README.md:20-22]()

## Adding a New Environment

The system supports training on custom environments beyond the pre-existing ones (NH Environment and Dharok Edge-Style Environment). Adding a new environment involves:

1. Creating a new environment contract in `contracts/environments`
2. Implementing the environment in the Simulation RSPS
3. Creating or updating a training configuration to use the new environment

This modular design allows for training agents in various PvP scenarios with different equipment, abilities, and objectives.

Sources: [README.md:94-100]()

---

