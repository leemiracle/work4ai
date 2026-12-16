<!-- source: DeepWiki mcp.deepwiki.com · repo alberto-mate/CARLA-SB3-RL-Training-Environment · page 4 VAE Visual Processing · fetched 2026-12-07 -->

# VAE Visual Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/envs/collect_data_manual_env.py](carla_env/envs/collect_data_manual_env.py)
- [carla_env/envs/collect_data_rl_env.py](carla_env/envs/collect_data_rl_env.py)
- [train.py](train.py)
- [vae/log_dir/vae_64_augmentation/compare_gt_and_pred_plot.png](vae/log_dir/vae_64_augmentation/compare_gt_and_pred_plot.png)
- [vae/log_dir/vae_64_augmentation/plot_vae.png](vae/log_dir/vae_64_augmentation/plot_vae.png)
- [vae/vae_plots.py](vae/vae_plots.py)

</details>



This document covers the Variational Autoencoder (VAE) system used for compressing visual observations in the CARLA-SB3-RL-Training-Environment. The VAE system enables efficient state representation by encoding high-dimensional RGB camera images into compact latent vectors for reinforcement learning.

For information about state processing and observation space configuration, see [State Processing](#3.3). For data collection workflows outside of VAE training, see [Data Collection](#4.2).

## System Architecture

The VAE visual processing system operates in three main phases: data collection, model training, and integration with RL training.

```mermaid
flowchart TD
    subgraph "Data Collection Phase"
        ManualCollector["CarlaDataCollector<br/>collect_data_manual_env.py"]
        RLCollector["CarlaCollectDataRLEnv<br/>collect_data_rl_env.py"]
        CarlaServer["CARLA Simulator"]
        
        ManualCollector --> CarlaServer
        RLCollector --> CarlaServer
    end
    
    subgraph "Image Storage"
        RGBImages["RGB Images<br/>images/rgb/*.png"]
        SegImages["Segmentation Images<br/>images/segmentation/*.png"]
        
        CarlaServer --> RGBImages
        CarlaServer --> SegImages
    end
    
    subgraph "VAE Training Phase"
        TrainVAE["train_vae.py<br/>VAE Training Script"]
        ImageDataset["ImagePairDataset<br/>RGB + Segmentation pairs"]
        VAEModel["VAE Model<br/>models.VAE"]
        
        RGBImages --> ImageDataset
        SegImages --> ImageDataset
        ImageDataset --> TrainVAE
        TrainVAE --> VAEModel
    end
    
    subgraph "VAE Integration"
        StateCommons["create_encode_state_fn()<br/>carla_env/state_commons.py"]
        LoadVAE["load_vae()<br/>carla_env/state_commons.py"]
        RLTraining["RL Training<br/>train.py"]
        
        VAEModel --> LoadVAE
        LoadVAE --> StateCommons
        StateCommons --> RLTraining
    end
    
    subgraph "Analysis & Visualization"
        VAEPlots["vae_plots.py<br/>VAEVisualizer"]
        PlotVAE["plot_vae.png<br/>Latent space exploration"]
        ComparisonPlot["compare_gt_and_pred_plot.png<br/>Reconstruction quality"]
        
        VAEModel --> VAEPlots
        VAEPlots --> PlotVAE
        VAEPlots --> ComparisonPlot
    end
```

**Sources:** [vae/vae_plots.py:1-140](), [train.py:29-51](), [carla_env/envs/collect_data_manual_env.py:10-297](), [carla_env/envs/collect_data_rl_env.py:27-511]()

## Data Collection Methods

The system provides two approaches for collecting training data for VAE models:

### Manual Data Collection

The `CarlaDataCollector` class enables human-controlled data collection with keyboard input.

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `CarlaDataCollector` | Manual driving interface | WASD/arrow key control, real-time recording |
| RGB Camera | Captures front-facing view | 160x80 resolution, dashboard mount |
| Segmentation Camera | Semantic segmentation | Same viewpoint as RGB camera |
| Recording Control | Image saving logic | Speed threshold (>2.0), space bar toggle |

```mermaid
flowchart LR
    subgraph "Manual Collection Workflow"
        HumanDriver["Human Driver<br/>WASD Controls"] 
        DataCollector["CarlaDataCollector<br/>collect_data_manual_env.py"]
        CameraRGB["RGB Camera<br/>sensor_transforms['dashboard']"]
        CameraSeg["Segmentation Camera<br/>semantic_segmentation"]
        Storage["Image Storage<br/>images/rgb/ & images/segmentation/"]
        
        HumanDriver --> DataCollector
        DataCollector --> CameraRGB
        DataCollector --> CameraSeg
        CameraRGB --> Storage
        CameraSeg --> Storage
    end
```

**Sources:** [carla_env/envs/collect_data_manual_env.py:10-82](), [carla_env/envs/collect_data_manual_env.py:147-178]()

### RL-Based Data Collection

The `CarlaCollectDataRLEnv` class uses a trained RL agent to automatically collect diverse driving scenarios.

```mermaid
flowchart LR
    subgraph "RL Collection Workflow"
        PPOAgent["PPO Agent<br/>MultiInputPolicy"]
        RLEnv["CarlaCollectDataRLEnv<br/>collect_data_rl_env.py"]
        RouteGen["Route Generation<br/>compute_route_waypoints()"]
        ImageSaving["Conditional Saving<br/>speed > 2.0, distance_from_center > 0.75"]
        
        PPOAgent --> RLEnv
        RLEnv --> RouteGen
        RLEnv --> ImageSaving
    end
```

**Sources:** [carla_env/envs/collect_data_rl_env.py:498-511](), [carla_env/envs/collect_data_rl_env.py:287-295]()

## VAE Model Training

The system trains VAE models using the collected image pairs (RGB + segmentation) to learn compressed visual representations.

### Training Configuration

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `LSIZE` | Latent vector dimension | 64 |
| `source_shape` | Input image dimensions | (80, 160, 3) |
| `target_shape` | Output image dimensions | (80, 160, 3) |
| Model variants | Different training approaches | `vae_64`, `vae_64_augmentation` |

```mermaid
flowchart TD
    subgraph "VAE Architecture"
        InputImage["Input Image<br/>(80, 160, 3)"]
        Encoder["VAE Encoder<br/>encode()"]
        LatentSpace["Latent Vector<br/>LSIZE dimensions"]
        Decoder["VAE Decoder<br/>decode()"]
        OutputImage["Reconstructed Image<br/>(80, 160, 3)"]
        
        InputImage --> Encoder
        Encoder --> LatentSpace
        LatentSpace --> Decoder
        Decoder --> OutputImage
    end
    
    subgraph "Training Process"
        Reparameterize["reparameterize()<br/>mu, logvar → z"]
        Loss["VAE Loss<br/>Reconstruction + KL"]
        
        Encoder --> Reparameterize
        Reparameterize --> Decoder
        OutputImage --> Loss
        InputImage --> Loss
    end
```

**Sources:** [vae/vae_plots.py:6-14](), [vae/vae_plots.py:119-131]()

## Integration with RL Training

The trained VAE models are integrated into the RL training pipeline through the state encoding system.

### State Encoding Pipeline

```mermaid
flowchart LR
    subgraph "RL Integration"
        RawImage["RGB Camera Image<br/>(80, 160, 3)"]
        LoadedVAE["Loaded VAE Model<br/>load_vae()"]
        EncodeFunction["encode_state_fn<br/>create_encode_state_fn()"]
        LatentState["Latent Vector<br/>LSIZE dimensions"]
        RLObservation["RL Observation<br/>vae_latent + vehicle_measures"]
        
        RawImage --> EncodeFunction
        LoadedVAE --> EncodeFunction
        EncodeFunction --> LatentState
        LatentState --> RLObservation
    end
```

The integration occurs in the training script where VAE models are conditionally loaded:

| Integration Point | Code Location | Purpose |
|-------------------|---------------|---------|
| VAE Loading | [train.py:49-51]() | Load pre-trained VAE model if specified |
| State Creation | [train.py:51]() | Create encoding function with loaded VAE |
| Environment Setup | [train.py:53-58]() | Pass encoding function to CARLA environment |

**Sources:** [train.py:29-51]()

## VAE Analysis and Visualization

The `VAEVisualizer` class provides comprehensive analysis tools for trained VAE models.

### Latent Space Exploration

```mermaid
flowchart TD
    subgraph "VAE Analysis Pipeline"
        VAEModel["Trained VAE Model<br/>best.tar checkpoint"]
        Visualizer["VAEVisualizer<br/>vae_plots.py"]
        
        subgraph "Analysis Methods"
            LatentExplore["visualize()<br/>Latent dimension exploration"]
            Comparison["compare_gt_and_pred()<br/>GT vs reconstruction"]
        end
        
        subgraph "Outputs"
            PlotVAE["plot_vae.png<br/>Latent space sweep"]
            CompareGT["compare_gt_and_pred_plot.png<br/>Quality comparison"]
        end
        
        VAEModel --> Visualizer
        Visualizer --> LatentExplore
        Visualizer --> Comparison
        LatentExplore --> PlotVAE
        Comparison --> CompareGT
    end
```

### Visualization Features

| Method | Purpose | Output |
|--------|---------|--------|
| `visualize()` | Explore individual latent dimensions | Grid showing effect of varying each z-dimension |
| `compare_gt_and_pred()` | Reconstruction quality analysis | Side-by-side comparison of original vs reconstructed images |
| Latent sweep | Dimension sensitivity analysis | 5-point sweep per dimension (-z_range to +z_range) |

**Sources:** [vae/vae_plots.py:15-108](), [vae/vae_plots.py:110-140]()

## Available VAE Models

The system supports multiple VAE model variants stored in structured directories:

```mermaid
flowchart TD
    subgraph "VAE Model Structure"
        ModelDir["vae/log_dir/"]
        
        subgraph "Model Variants"
            VAE64["vae_64/<br/>Basic VAE model"]
            VAE64Aug["vae_64_augmentation/<br/>Data augmentation variant"]
        end
        
        subgraph "Model Files"
            Checkpoint["best.tar<br/>Model weights"]
            PlotOutput["plot_vae.png<br/>Analysis plots"]
            ComparisonOutput["compare_gt_and_pred_plot.png<br/>Quality plots"]
        end
        
        ModelDir --> VAE64
        ModelDir --> VAE64Aug
        VAE64 --> Checkpoint
        VAE64Aug --> Checkpoint
        VAE64 --> PlotOutput
        VAE64Aug --> PlotOutput
        VAE64 --> ComparisonOutput
        VAE64Aug --> ComparisonOutput
    end
```

| Model Type | Training Approach | Use Case |
|------------|-------------------|----------|
| `vae_64` | Standard VAE training | Basic visual compression |
| `vae_64_augmentation` | Enhanced with data augmentation | More robust visual encoding |

**Sources:** [vae/vae_plots.py:13-14](), [vae/vae_plots.py:121-131]()

---

