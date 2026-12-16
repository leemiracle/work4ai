<!-- source: DeepWiki mcp.deepwiki.com · repo idreesshaikh/Autonomous-Driving-in-Carla-using-Deep-Reinforcement-Learning · page 3 Installation and Setup · fetched 2026-12-07 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides comprehensive instructions for setting up the autonomous driving system built on CARLA using deep reinforcement learning. You'll learn how to install all necessary components, configure your environment, and prepare the system for training and running autonomous agents.

For information about running the system once installed, see [Driver Scripts](#4). For details on CARLA simulation configuration, see [Simulation Environment](#5).

## System Requirements

Before proceeding with installation, ensure your system meets the following requirements:

- **Operating System**: Windows or Linux (macOS is not officially supported by CARLA)
- **Python**: Version 3.7 or higher (64-bit)
- **Graphics Card**: NVIDIA GPU with at least 4GB VRAM (recommended for optimal performance)
- **RAM**: Minimum 8GB, 16GB or higher recommended
- **Storage**: At least 30GB of free disk space (CARLA + project)

Sources: [README.md:25-26]()

## Installation Overview

The installation process involves several key components that need to be set up in the correct order:

```mermaid
flowchart TD
    A["System Requirements Check"] --> B["CARLA Simulator Installation"]
    B --> C["Repository Setup"]
    C --> D["Virtual Environment Creation"]
    D --> E["Dependency Installation"]
    E --> F["Verification"]
    
    subgraph "CARLA Setup"
        B1["Download CARLA 0.9.8"] --> B2["Download Additional Maps"]
        B2 --> B3["Merge Map Files"]
    end
    
    subgraph "Dependency Management"
        E1["Install from requirements.txt"] --> E2["Install Poetry dependencies"]
    end
    
    B --> B1
    E --> E1
```

Sources: [README.md:28-32]()

## CARLA Simulator Installation

The system is built on CARLA 0.9.8, which needs to be installed before setting up the repository.

1. **Download CARLA 0.9.8** from the [official CARLA releases page](https://github.com/carla-simulator/carla/releases/tag/0.9.8).

2. **Download Additional Maps** package from the same release page.

3. **Merge map files**: Copy the contents from the Additional Maps directory to the main CARLA directory to ensure all required maps are available.

   ```
   # Directory structure should look like:
   CARLA_0.9.8/
   ├── CarlaUE4/
   ├── Engine/
   ├── Import/
   ├── PythonAPI/
   └── ... other files and directories
   ```

4. **Verify installation** by running the CARLA server:
   - On Windows: Double-click `CarlaUE4.exe`
   - On Linux: Run `./CarlaUE4.sh`

> **Important**: The project specifically uses Town02 and Town07 maps, so ensure these are properly installed with the Additional Maps package.

Sources: [README.md:22-26]()

## Repository Setup

After installing CARLA, set up the project repository:

1. **Clone the repository**:
   ```bash
   git clone https://github.com/idreesshaikh/Autonomous-Driving-in-Carla-using-Deep-Reinforcement-Learning.git
   cd Autonomous-Driving-in-Carla-using-Deep-Reinforcement-Learning
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**:
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```
   - On Linux:
     ```bash
     source venv/bin/activate
     ```

Sources: [README.md:28-30]()

## Dependency Installation

The project uses both pip and Poetry for dependency management:

```mermaid
graph LR
    subgraph "Project Dependencies"
        A["Core Dependencies<br>(requirements.txt)"]
        B["Poetry Dependencies<br>(poetry/)"]
    end
    
    subgraph "Key Packages"
        C1["PyTorch"]
        C2["NumPy"]
        C3["CARLA Python API"]
        C4["Pygame"]
        C5["Pillow"]
        C6["Tensorboard"]
    end
    
    A --> C1
    A --> C2
    A --> C3
    A --> C4
    A --> C5
    B --> C6
```

1. **Install requirements.txt dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Install Poetry dependencies**:
   ```bash
   cd poetry/
   poetry update
   cd ..
   ```

Sources: [README.md:30-32](), [requirements.txt:1-5]()

## Project Structure

After installation, your project directory should have the following structure:

```mermaid
graph TD
    Root["Project Root"] --> A["autoencoder/"]
    Root --> B["carla/"]
    Root --> C["checkpoints/"]
    Root --> D["info/"]
    Root --> E["logs/"]
    Root --> F["networks/"]
    Root --> G["poetry/"]
    Root --> H["preTrained_models/"]
    Root --> I["runs/"]
    Root --> J["simulation/"]
    
    J --> J1["connection.py"]
    J --> J2["environment.py"]
    J --> J3["sensors.py"]
    J --> J4["settings.py"]
    
    Root --> K["continuous_driver.py"]
    Root --> L["discrete_driver.py"]
    Root --> M["encoder_init.py"]
    Root --> N["parameters.py"]
```

Sources: [README.md:115-135]()

## Configuration Verification

After completing the installation, verify that everything is working correctly:

1. **Start the CARLA server** first:
   - Navigate to your CARLA installation directory
   - Run `CarlaUE4.exe` (Windows) or `./CarlaUE4.sh` (Linux)

2. **Run a pre-trained agent** to verify the setup:
   ```bash
   python continuous_driver.py --exp-name=ppo --train=False
   ```

If the agent loads and begins navigating in the CARLA environment, your installation is successful.

Sources: [README.md:57-64]()

## Troubleshooting Common Issues

### CARLA Connection Errors

If you encounter connection errors with CARLA:

1. Ensure the CARLA server is running before launching any client scripts
2. Check if the correct CARLA version (0.9.8) is installed
3. Verify that the port settings in `simulation/connection.py` match your CARLA server configuration

### Python Version Conflicts

If you encounter Python version conflicts:

1. Verify you're using Python 3.7+ (64-bit)
2. Ensure your virtual environment is activated
3. Reinstall dependencies within the activated environment

### GPU/CUDA Issues

If you encounter GPU-related errors:

1. Verify your CUDA installation matches the PyTorch version requirements
2. Update your GPU drivers to the latest version
3. Set environment variable `FORCE_CPU=True` to run on CPU if GPU is unavailable

Sources: [README.md:30](), [simulation/connection.py]()

## Additional Setup

### Tensorboard for Monitoring

To monitor training progress:

1. Install Tensorboard (included in Poetry dependencies)
2. Run:
   ```bash
   tensorboard --logdir runs/
   ```
3. Open the displayed URL (typically http://localhost:6006) in your browser

### Testing Variational Autoencoder

To verify the VAE component is working correctly:

```bash
cd autoencoder
python reconstructor.py
```

This will generate reconstructed images from the VAE to verify its functionality.

Sources: [README.md:98-104](), [README.md:138-142]()

## Next Steps

After completing the installation and setup:

1. Explore the pre-trained models by running them with the `--train=False` flag
2. Learn about training your own agent by reviewing [Training and Evaluation](#10)
3. Review the [System Architecture](#2) to understand how the components work together

Sources: [README.md:57-80]()

---

