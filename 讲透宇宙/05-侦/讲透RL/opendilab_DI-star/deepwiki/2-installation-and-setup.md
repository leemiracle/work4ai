<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-star · page 2 Installation and Setup · fetched 2026-12-07 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/installation.md](docs/installation.md)
- [docs/installation.pdf](docs/installation.pdf)

</details>



This document provides comprehensive instructions for installing and configuring the DI-star platform. It covers both the pre-built application for playing against trained AI agents and the development environment setup for researchers and developers.

For information about the overall system architecture, see [Overview](#1). For details on how to run training after installation, see [Training Pipeline](#3).

## Installation Options

DI-star offers two installation approaches depending on your needs:

```mermaid
flowchart TD
    A["Choose Installation Option"] --> B["Pre-built Application"]
    A --> C["Development Environment"]
    
    B --> D["Play against trained AI agents"]
    C --> E["Train new models and modify code"]
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```

## Pre-built Application Installation

The pre-built application allows you to play against trained DI-star AI agents without setting up a development environment.

### System Requirements

- **Operating System**: Windows
- **Graphics**: NVIDIA graphics card GTX 1060 or better
- **Storage**: Space for StarCraft II and DI-star application

### Installation Steps

1. **Download the DI-star package** from one of the following sources:
   - Google Drive: https://drive.google.com/file/d/1re0eJNQxL6OjQZTIq7jeq-6DyIRUB020/view?usp=sharing
   - Tencent Cloud: https://share.weiyun.com/8hERro2k

2. **Extract the package**
   - Unzip `distar.zip` to a location of your choice

3. **Launch the application**
   - Open `distar_play/DI-Star Play.exe`

4. **Configure StarCraft II**
   - Select your StarCraft II installation path when prompted
   - Click "Activate SC2 4.10.0" to ensure the correct game version is installed
   - This will open a replay in version 4.10.0
   - After download completes and the replay starts, close StarCraft II

5. **Start playing**
   - Choose a game mode and AI opponent
   - Click "Start" to begin playing

### Additional Configuration

- **Replay Storage**: Replays are automatically saved within the DI-star folder
- **Custom Hotkeys**: Place your Hotkeys folder in your StarCraft II documents folder to use custom hotkeys

Sources: [docs/installation.md:1-52]()

## Development Environment Setup

For researchers and developers who want to work with the DI-star codebase, the following setup is recommended based on the repository structure.

### Prerequisites

- **Python**: 3.7 or higher
- **CUDA**: 10.1 or higher (for GPU training)
- **StarCraft II**: Version 4.10.0
- **Git**: For cloning the repository

### Installation Process

```mermaid
flowchart TD
    A["Installation Process"] --> B["Clone Repository"]
    B --> C["Install Dependencies"]
    C --> D["Configure StarCraft II"]
    D --> E["Set up Environment Variables"]
    E --> F["Verify Installation"]
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
```

1. **Clone the repository**
   ```bash
   git clone https://github.com/opendilab/DI-star.git
   cd DI-star
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure StarCraft II**
   - Install StarCraft II version 4.10.0
   - Set the StarCraft II path in your configuration files

4. **Verify installation**
   - Run basic tests to ensure the environment is properly set up

## System Component Architecture

The following diagram illustrates the key components of DI-star that need to be set up and configured:

```mermaid
graph TD
    subgraph "Installation Components"
        A["StarCraftII_Installation"]
        B["DI-star_Codebase"]
        C["Python_Environment"]
        D["CUDA_Toolkit"]
    end
    
    subgraph "Runtime Components"
        E["StarCraft_Environment"]
        F["Agent_System"]
        G["Training_System"]
        H["Configuration_Files"]
    end
    
    A --> E
    B --> F
    B --> G
    C --> F
    C --> G
    D --> G
    H --> E
    H --> F
    H --> G
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
```

## Configuration System

DI-star requires proper configuration for both training and inference. The configuration files control various aspects of the system:

| Configuration Category | Description | Typical Location |
|------------------------|-------------|------------------|
| StarCraft II Path | Path to StarCraft II installation | Environment variables or config files |
| Model Parameters | Neural network architecture settings | Configuration files |
| Training Settings | Parameters for SL and RL training | Configuration files |
| League Configuration | Settings for opponent selection | Configuration files |
| Hardware Resources | GPU, CPU, and memory allocation | Environment variables |

## Troubleshooting Common Issues

### StarCraft II Version Compatibility
- DI-star is specifically designed for StarCraft II version 4.10.0
- Using other versions may cause unexpected behavior or errors

### GPU Requirements
- Training requires NVIDIA GPU with adequate VRAM
- For optimal performance, GTX 1060 or better is recommended

### Python Environment
- Using a virtual environment is recommended to avoid dependency conflicts
- Ensure all requirements are properly installed

## Next Steps

After completing installation and setup:

- Learn about the [Training Pipeline](#3) to understand how agents are trained
- Explore [Supervised Learning](#3.1) for initial model training
- Study [Reinforcement Learning](#3.2) for advanced training through self-play
- Try [Small-Scale Training](#6) on your local machine
- Configure [Distributed Training](#7) for large-scale experiments

Sources: [docs/installation.md:1-52]()

---

