<!-- source: DeepWiki mcp.deepwiki.com · repo bitsauce/Carla-ppo · page 5 Training Pipeline · fetched 2026-12-07 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/ppo_training_pipeline.jpg](doc/ppo_training_pipeline.jpg)

</details>



This document describes the three-phase training pipeline used to train autonomous driving agents in the Carla-ppo system. The pipeline consists of manual data collection, Variational Autoencoder (VAE) training for state representation learning, and Proximal Policy Optimization (PPO) training for policy learning.

For information about the structure and management of saved model checkpoints, see [Model Checkpoints](#5.1). For details about tools for analyzing trained agents, see [Agent Inspection Tools](#5.2).

## Overview

The training pipeline follows a sequential three-phase approach designed to accelerate deep reinforcement learning training through learned state representations:

1. **Data Collection Phase**: Manual driving in CARLA to collect RGB images
2. **VAE Training Phase**: Training a variational autoencoder to learn compact state representations  
3. **PPO Training Phase**: Training a policy using VAE-encoded states combined with vehicle measurements

```mermaid
graph TD
    subgraph "Phase 1: Data Collection"
        ManualDriving["Manual Driving in CARLA"]
        CollectScript["collect_data.py"]
        RawImages["Raw Images (160x80x3)"]
    end
    
    subgraph "Phase 2: VAE Training"
        VAETraining["train_vae.py"]
        VAEModel["Trained VAE Model"]
        SegMaps["Semantic Segmentation Maps"]
    end
    
    subgraph "Phase 3: PPO Training"
        PPOTraining["train.py"]
        EncodedStates["VAE Encoded States"]
        VehicleMeasurements["Vehicle Measurements"]
        PPOAgent["Trained PPO Agent"]
    end
    
    ManualDriving --> CollectScript
    CollectScript --> RawImages
    RawImages --> VAETraining
    VAETraining --> VAEModel
    SegMaps --> VAETraining
    
    VAEModel --> EncodedStates
    VehicleMeasurements --> EncodedStates
    EncodedStates --> PPOTraining
    PPOTraining --> PPOAgent
```

**Training Pipeline Overview**

Sources: [README.md:55-68]()

## Phase 1: Data Collection

The data collection phase involves manually driving a vehicle in CARLA to capture training images for the VAE. The system uses the `collect_data.py` script to record RGB camera images during manual driving sessions.

### Data Collection Process

| Component | Purpose | Output |
|-----------|---------|---------|
| `collect_data.py` | Main data collection script | Image files in specified directory |
| Manual driving | Human operator controls vehicle | Diverse driving scenarios |
| Camera sensor | Captures RGB images | 160x80x3 pixel images |

The collection process captures 10,000 images by default, which provides sufficient diversity for training the VAE model. Images are stored in the `vae/data/` directory structure.

```mermaid
graph LR
    subgraph "CARLA Environment"
        CarlaSim["CARLA Simulator"]
        Town07["Town07 Map"]
        Vehicle["Manual Vehicle Control"]
    end
    
    subgraph "Data Collection Script"
        CollectDataPy["collect_data.py"]
        CameraWrapper["Camera Sensor Wrapper"]
        ImageSaver["Image File Writer"]
    end
    
    subgraph "Output"
        VAEDataDir["vae/data/ directory"]
        ImageFiles["10k RGB Images (160x80x3)"]
    end
    
    CarlaSim --> Town07
    Town07 --> Vehicle
    Vehicle --> CollectDataPy
    CollectDataPy --> CameraWrapper
    CameraWrapper --> ImageSaver
    ImageSaver --> VAEDataDir
    VAEDataDir --> ImageFiles
```

**Data Collection Architecture**

Sources: [README.md:131-139](), [CarlaEnv/collect_data.py]()

## Phase 2: VAE Training

The VAE training phase creates a compact latent representation of the visual input that the PPO agent will use as part of its state representation. The system supports training on both RGB images and semantic segmentation maps.

### VAE Training Components

```mermaid
graph TD
    subgraph "VAE Training Pipeline"
        TrainVAEPy["train_vae.py"]
        VAEModels["vae/models.py"]
        Dataset["Image Dataset"]
    end
    
    subgraph "VAE Architecture Options"
        MLPModel["MLP-based VAE"]
        CNNModel["CNN-based VAE"]
    end
    
    subgraph "Training Modes"
        RGBMode["RGB Image Reconstruction"]
        SegMode["Semantic Segmentation Reconstruction"]
    end
    
    subgraph "Output"
        TrainedVAE["Trained VAE Model"]
        VAECheckpoints["vae/models/ checkpoints"]
        TensorBoardLogs["TensorBoard logs"]
    end
    
    Dataset --> TrainVAEPy
    TrainVAEPy --> VAEModels
    VAEModels --> MLPModel
    VAEModels --> CNNModel
    
    TrainVAEPy --> RGBMode
    TrainVAEPy --> SegMode
    
    RGBMode --> TrainedVAE
    SegMode --> TrainedVAE
    TrainedVAE --> VAECheckpoints
    TrainedVAE --> TensorBoardLogs
```

**VAE Training Components**

The VAE training supports two reconstruction targets:
- **RGB Reconstruction**: Direct reconstruction of input RGB images
- **Semantic Segmentation Reconstruction**: Reconstruction of semantic segmentation maps (default, provides better results)

Training on semantic segmentation maps is enabled by default as it provides more informative state representations that accelerate agent learning.

Sources: [README.md:141-153](), [vae/train_vae.py](), [vae/models.py]()

## Phase 3: PPO Training

The PPO training phase combines VAE-encoded visual states with vehicle measurements to train the autonomous driving policy. This phase uses the `train.py` script and leverages the PPO algorithm implementation.

### PPO Training Architecture

```mermaid
graph TD
    subgraph "State Representation"
        VAECommon["vae_common.py"]
        VAEEncoder["VAE Encoder"]
        VehicleState["Vehicle Measurements"]
        CombinedState["Combined State Vector"]
    end
    
    subgraph "PPO Training"
        TrainPy["train.py"]
        PPOPy["ppo.py"]
        RewardFunctions["reward_functions.py"]
        CarlaEnv["CarlaLapEnv/CarlaRouteEnv"]
    end
    
    subgraph "Training Components"
        PolicyNetwork["Policy Network"]
        ValueNetwork["Value Network"]
        PPOOptimizer["PPO Optimizer"]
    end
    
    subgraph "Output"
        ModelCheckpoints["models/ directory"]
        TensorBoardLogs2["TensorBoard logs"]
        VideoRecordings["Episode recordings"]
    end
    
    VAEEncoder --> VAECommon
    VehicleState --> CombinedState
    VAECommon --> CombinedState
    
    CombinedState --> TrainPy
    TrainPy --> PPOPy
    TrainPy --> RewardFunctions
    TrainPy --> CarlaEnv
    
    PPOPy --> PolicyNetwork
    PPOPy --> ValueNetwork
    PPOPy --> PPOOptimizer
    
    PolicyNetwork --> ModelCheckpoints
    ValueNetwork --> ModelCheckpoints
    TrainPy --> TensorBoardLogs2
    TrainPy --> VideoRecordings
```

**PPO Training Architecture**

### State Representation Composition

The PPO agent receives a combined state vector consisting of:

| Component | Source | Dimension | Purpose |
|-----------|--------|-----------|---------|
| VAE encoding | `vae_common.py` encoding | Latent vector | Visual scene representation |
| Steering | Vehicle state | Scalar | Current steering input |
| Throttle | Vehicle state | Scalar | Current throttle input |
| Speed | Vehicle state | Scalar | Current vehicle speed |

This combined state representation provides both visual context and vehicle dynamics information to the policy network.

Sources: [README.md:106-128](), [train.py](), [ppo.py](), [vae_common.py]()

## Training Pipeline Execution

### Command Line Interface

The training pipeline provides scripts for each phase:

**Data Collection:**
```bash
python CarlaEnv/collect_data.py --output_dir vae/my_data -start_carla
```

**VAE Training:**
```bash
cd vae
python train_vae.py --model_name my_trained_vae --dataset my_data
```

**PPO Training:**
```bash
python train.py --model_name name_of_your_model -start_carla
```

### Training Parameters and Configuration

```mermaid
graph LR
    subgraph "Training Configuration"
        ModelName["--model_name parameter"]
        StartCarla["--start_carla flag"]
        OutputDir["--output_dir parameter"]
    end
    
    subgraph "Environment Settings"
        Town07Map["Town07 map requirement"]
        SyncMode["Synchronous mode"]
        TargetSpeed["20 km/h target speed"]
    end
    
    subgraph "PPO Hyperparameters"
        LearningRate["Learning rate"]
        BatchSize["Batch size"]
        EpsilonClip["Epsilon clipping"]
        ValueCoeff["Value function coefficient"]
    end
    
    ModelName --> Town07Map
    StartCarla --> SyncMode
    OutputDir --> TargetSpeed
    
    Town07Map --> LearningRate
    SyncMode --> BatchSize
    TargetSpeed --> EpsilonClip
    TargetSpeed --> ValueCoeff
```

**Training Configuration Flow**

The system is designed to work specifically with CARLA's Town07 map, which provides an environment similar to those used in related research papers. Training typically completes in approximately 8 hours on a Nvidia GTX 970 GPU.

Sources: [README.md:84-128](), [README.md:177-202]()

## Performance and Results

The training pipeline produces agents capable of:
- Driving approximately 850 meters along the designated lap in Town07
- Learning to drive reliably in ~8 hours on average
- Following lane center while maintaining target speed
- Generalizing to variations in lighting and weather conditions

The use of VAE-encoded states significantly accelerates training compared to using raw RGB inputs, demonstrating the effectiveness of learned state representations for autonomous driving tasks.

Sources: [README.md:42-44](), [README.md:98-100]()

---

