<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Contra-PPO-pytorch · page 6 Demo & Visualization · fetched 2026-12-07 -->

# Demo & Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/video-1.gif](demo/video-1.gif)
- [output/video_1.mp4](output/video_1.mp4)

</details>



This document covers the demonstration and visualization capabilities of the Contra-PPO-pytorch system, including automated video generation, performance monitoring, and real-time evaluation displays. This page focuses on the visual output and demonstration features of the trained agent.

For information about the underlying training process, see [Training Pipeline](#3.3). For details about saved model artifacts, see [Trained Model Artifacts](#5.1).

## Demo Generation Pipeline

The system provides automated demonstration generation through the testing infrastructure. The primary entry point is the `test.py` script, which loads trained models and generates gameplay videos showing agent performance.

### Test Execution Flow

```mermaid
graph TD
    TESTPY["test.py<br/>Main Demo Script"]
    PROCESS["src/process.py<br/>Test Process Helper"]
    MODEL["trained_models/<br/>Model Loading"]
    ENV["src/env.py<br/>Environment Setup"]
    
    subgraph "Demo Generation"
        MONITOR["Monitor Wrapper<br/>Video Recording"]
        GAMEPLAY["Agent Gameplay<br/>Action Execution"]
        FRAMES["Frame Capture<br/>84x84 RGB Processing"]
    end
    
    subgraph "Output Generation"
        VIDEO["output/video_1.mp4<br/>Performance Video"]
        METRICS["Performance Metrics<br/>Score/Lives/Progress"]
    end
    
    TESTPY --> PROCESS
    TESTPY --> MODEL
    PROCESS --> ENV
    ENV --> MONITOR
    MONITOR --> GAMEPLAY
    GAMEPLAY --> FRAMES
    FRAMES --> VIDEO
    GAMEPLAY --> METRICS
    
    style TESTPY fill:#e1f5fe
    style PROCESS fill:#fff3e0
    style VIDEO fill:#f3e5f5
```

Sources: Based on system architecture diagrams showing test.py, src/process.py, and output/video_1.mp4 components.

### Video Recording Integration

The demonstration system integrates video recording directly into the environment wrapper chain. The `Monitor` wrapper automatically captures gameplay frames and compiles them into MP4 format.

```mermaid
graph LR
    subgraph "Environment Wrapper Chain"
        RETRO["retro.make<br/>Contra-Nes"]
        MONITOR["Monitor<br/>gym.wrappers.Monitor"]
        REWARD["CustomReward<br/>Score Processing"]
        SKIP["CustomSkipFrame<br/>Frame Stacking"]
    end
    
    subgraph "Video Pipeline"
        CAPTURE["Frame Capture<br/>RGB 84x84"]
        ENCODE["Video Encoding<br/>FFmpeg Backend"]
        OUTPUT["MP4 Output<br/>output/ Directory"]
    end
    
    RETRO --> MONITOR
    MONITOR --> REWARD
    REWARD --> SKIP
    
    MONITOR --> CAPTURE
    CAPTURE --> ENCODE
    ENCODE --> OUTPUT
    
    style MONITOR fill:#e8f5e8
    style CAPTURE fill:#fff9c4
    style OUTPUT fill:#f3e5f5
```

Sources: Based on environment processing pipeline showing Monitor wrapper and video recording functionality.

## Performance Visualization Components

The system provides multiple visualization components for monitoring agent performance during both training and testing phases.

### Real-time Evaluation System

During training, a concurrent evaluation process continuously monitors model performance and generates visualization artifacts.

| Component | Purpose | Output Format |
|-----------|---------|---------------|
| `src/process.py` | Test process coordination | Performance metrics |
| Monitor wrapper | Video recording | MP4 files |
| Concurrent evaluation | Real-time feedback | Performance videos |
| Model checkpointing | Progress tracking | Model snapshots |

### Training Progress Monitoring

The system implements concurrent evaluation that runs alongside the main training loop, providing real-time visual feedback on learning progress.

```mermaid
graph TB
    subgraph "Training Loop"
        TRAIN["train.py<br/>Main Training"]
        COLLECT["Experience Collection<br/>num_local_steps"]
        UPDATE["Model Update<br/>PPO Algorithm"]
        SAVE["Model Checkpointing<br/>Every 200 episodes"]
    end
    
    subgraph "Concurrent Evaluation"
        EVAL["Test Process<br/>src/process.py"]
        DEMO["Demo Generation<br/>Performance Video"]
        MONITOR["Performance Monitoring<br/>Score/Lives Tracking"]
    end
    
    subgraph "Visual Outputs"
        VIDEOS["output/<br/>Performance Videos"]
        METRICS["Performance Metrics<br/>Real-time Feedback"]
    end
    
    TRAIN --> COLLECT
    COLLECT --> UPDATE
    UPDATE --> SAVE
    SAVE --> COLLECT
    
    UPDATE --> EVAL
    EVAL --> DEMO
    DEMO --> MONITOR
    
    MONITOR --> VIDEOS
    MONITOR --> METRICS
    
    style EVAL fill:#e8f5e8
    style DEMO fill:#fff9c4
    style VIDEOS fill:#f3e5f5
```

Sources: Based on training pipeline flow showing concurrent evaluation and video recording components.

## Demo Command Interface

The testing system provides a command-line interface for generating demonstrations with configurable parameters.

### Test Script Parameters

The `test.py` script accepts various parameters for controlling demo generation:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--level` | Game level selection | 1 |
| `--model_path` | Trained model location | `trained_models/` |
| `--output_dir` | Video output directory | `output/` |
| `--episodes` | Number of demo episodes | Configurable |

### Demo Generation Process

The demonstration generation follows a structured process that loads trained models and executes gameplay sessions with video recording enabled.

```mermaid
graph TD
    subgraph "Model Loading"
        CHECKPOINT["Model Checkpoint<br/>trained_models/ppo_contra_level1"]
        PARAMS["Model Parameters<br/>Actor-Critic Weights"]
        DEVICE["Device Selection<br/>CUDA/CPU"]
    end
    
    subgraph "Environment Setup"
        GAME["Contra NES<br/>retro.make"]
        WRAPPERS["Environment Wrappers<br/>Monitor + CustomReward"]
        RECORDING["Video Recording<br/>Monitor Configuration"]
    end
    
    subgraph "Demo Execution"
        EPISODES["Episode Loop<br/>Configurable Count"]
        INFERENCE["Model Inference<br/>Action Selection"]
        GAMEPLAY["Game Execution<br/>Environment Steps"]
        CAPTURE["Frame Capture<br/>RGB Processing"]
    end
    
    CHECKPOINT --> PARAMS
    PARAMS --> DEVICE
    DEVICE --> GAME
    GAME --> WRAPPERS
    WRAPPERS --> RECORDING
    RECORDING --> EPISODES
    EPISODES --> INFERENCE
    INFERENCE --> GAMEPLAY
    GAMEPLAY --> CAPTURE
    CAPTURE --> EPISODES
    
    style CHECKPOINT fill:#e1f5fe
    style RECORDING fill:#e8f5e8
    style CAPTURE fill:#f3e5f5
```

Sources: Based on model architecture and testing system components showing checkpoint loading and demo execution flow.

## Video Output Specifications

The system generates standardized video outputs that provide comprehensive visual documentation of agent performance.

### Output Format Standards

| Specification | Value |
|---------------|--------|
| Resolution | 84x84 (processed) |
| Frame Rate | Game-dependent |
| Format | MP4 |
| Encoding | FFmpeg backend |
| Location | `output/` directory |

### Performance Metrics Display

The generated videos include visual indicators and metrics that help evaluate agent performance:

- Game score progression
- Lives remaining
- Level completion status
- Action selection visualization
- Real-time performance indicators

Sources: Based on environment processing pipeline and video output specifications from system architecture diagrams.