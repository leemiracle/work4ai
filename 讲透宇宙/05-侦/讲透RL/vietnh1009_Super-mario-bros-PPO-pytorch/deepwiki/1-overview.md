<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Super-mario-bros-PPO-pytorch · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Super Mario Bros PPO (Proximal Policy Optimization) reinforcement learning system. The system implements a complete training and testing pipeline for training AI agents to play Super Mario Bros using PyTorch and the PPO algorithm. This overview covers the system's architecture, core components, achievements, and technical specifications.

For detailed usage instructions and setup procedures, see [Getting Started](#2). For in-depth technical implementation details, see [Core System Architecture](#3). For performance analysis and trained model details, see [Models and Performance](#4).

## System Achievements

The PPO-trained agent demonstrates exceptional performance, successfully completing **31 out of 32 Super Mario Bros levels**. This represents a significant improvement over previous A3C implementations, which could only complete 19/32 levels. The system successfully handles both standard platformer levels and complex puzzle levels that require strategic path selection.

| Metric | Achievement |
|--------|-------------|
| Levels Completed | 31/32 (96.9%) |
| Puzzle Levels Solved | 2/3 (4-4, 7-4 completed; 8-4 unsolved) |
| Algorithm | Proximal Policy Optimization (PPO) |
| Framework | PyTorch 1.5.1 with CUDA support |

The only unsolved level is 8-4, which presents unique puzzle navigation challenges that require multiple correct path choices to progress.

Sources: [README.md:7-8](), [README.md:80-83]()

## High-Level System Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        TrainPy["train.py<br/>Training Controller"]
        TestPy["test.py<br/>Testing Controller"]
    end
    
    subgraph "Core Environment Management"
        EnvManager["src/env.py<br/>Environment Abstraction"]
        CustomReward["CustomReward Wrapper"]
        CustomSkipFrame["CustomSkipFrame Wrapper"]
        MultipleEnvironments["MultipleEnvironments<br/>Parallel Processing"]
    end
    
    subgraph "Game Interface"
        SuperMarioBros["gym-super-mario-bros<br/>Game Environment"]
    end
    
    subgraph "Model Storage"
        TrainedModels["trained_models/<br/>PPO Model Artifacts"]
        ModelFiles["ppo_super_mario_bros_X_Y<br/>Level-Specific Models"]
    end
    
    subgraph "Output Generation"
        DemoVideos["demo/<br/>Performance Demonstrations"]
        OutputVideos["output/<br/>Test Results"]
    end
    
    TrainPy --> EnvManager
    TestPy --> EnvManager
    TrainPy --> TrainedModels
    TestPy --> TrainedModels
    
    EnvManager --> CustomReward
    CustomReward --> CustomSkipFrame
    CustomSkipFrame --> MultipleEnvironments
    MultipleEnvironments --> SuperMarioBros
    
    TrainedModels --> ModelFiles
    TestPy --> DemoVideos
    TestPy --> OutputVideos
```

This architecture diagram maps directly to the codebase structure, showing how the main entry points (`train.py`, `test.py`) interact with the environment management system (`src/env.py`) and produce trained models and demonstration outputs.

Sources: [README.md:57-58](), [README.md:11-43]()

## Core Component Integration

```mermaid
flowchart LR
    subgraph "Command Interface"
        CLIArgs["Command Line Arguments<br/>--world, --stage, --lr"]
    end
    
    subgraph "Training Pipeline"
        PPOAlgorithm["PPO Algorithm<br/>Actor-Critic Networks"]
        EnvironmentWrapper["Environment Wrappers<br/>CustomReward + CustomSkipFrame"]
        ParallelEnvs["MultipleEnvironments<br/>Concurrent Training"]
    end
    
    subgraph "Game Interaction"
        MarioBrosEnv["gym-super-mario-bros<br/>Base Game Environment"]
        StateProcessing["Frame Processing<br/>Observation Handling"]
    end
    
    subgraph "Persistence Layer"
        ModelCheckpoints["Model Checkpoints<br/>ppo_super_mario_bros_*"]
        VideoOutput["Video Generation<br/>MP4 + GIF Output"]
    end
    
    CLIArgs --> PPOAlgorithm
    PPOAlgorithm --> EnvironmentWrapper
    EnvironmentWrapper --> ParallelEnvs
    ParallelEnvs --> MarioBrosEnv
    MarioBrosEnv --> StateProcessing
    StateProcessing --> PPOAlgorithm
    
    PPOAlgorithm --> ModelCheckpoints
    MarioBrosEnv --> VideoOutput
```

This component integration diagram illustrates the data flow through the system's core classes and functions, showing how command-line arguments drive the training process through the PPO algorithm and environment wrappers.

Sources: [README.md:57-58](), [README.md:60-61]()

## Technical Specifications

### Core Dependencies
- **PyTorch**: 1.5.1 with CUDA support for GPU acceleration
- **gym-super-mario-bros**: Nintendo Entertainment System environment
- **OpenCV + FFmpeg**: Video processing and output generation
- **Docker**: Containerized deployment with GPU runtime support

### Training Configuration
- **Algorithm**: Proximal Policy Optimization (PPO) with Actor-Critic architecture
- **Learning Rates**: Adaptive rates (1e-3, 1e-4, 1e-5, 7e-5 for difficult levels)
- **Environment**: Parallel processing with custom reward shaping and frame skipping
- **Model Output**: Level-specific trained models (e.g., `ppo_super_mario_bros_4_4`)

### Performance Characteristics
- **Success Rate**: 96.9% (31/32 levels completed)
- **Training Approach**: Level-specific model training with hyperparameter tuning
- **Special Handling**: Custom learning rates for puzzle levels (4-4, 7-4) and difficult standard levels (1-3)

Sources: [README.md:60-61](), [README.md:68-78]()

## System Outputs and Demonstrations

The system generates multiple forms of output to demonstrate agent performance:

| Output Type | Location | Purpose |
|-------------|----------|---------|
| GIF Demonstrations | `demo/video-X-Y.gif` | Visual performance showcase |
| MP4 Test Videos | `output/video_X_Y.mp4` | Detailed test recordings |
| Trained Models | `trained_models/ppo_super_mario_bros_X_Y` | Reusable model artifacts |

### Notable Achievements
- **Standard Levels**: 29/30 regular platformer levels completed
- **Puzzle Levels**: 2/3 complex navigation levels solved (4-4, 7-4)
- **Unsolved Challenge**: Level 8-4 remains the only incomplete level due to complex multi-path puzzle requirements

### Docker Deployment Considerations
The system includes full Docker support with GPU runtime integration. A known rendering limitation requires commenting out `env.render()` calls in [src/process.py]() and [test.py]() when running in containerized environments, but this does not affect training effectiveness or final video output generation.

Sources: [README.md:11-43](), [README.md:62-78](), [README.md:80-83]()

---

